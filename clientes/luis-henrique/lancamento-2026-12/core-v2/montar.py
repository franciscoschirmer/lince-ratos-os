#!/usr/bin/env python
"""Monta uma peça do Core (fala por baixo, takes por cima) a partir de um plano.json. Sistema v2 (SISTEMA.md).

  <venv>/python.exe montar.py F2/plano.json [--rascunho]

Tempos em segundos da peça final ("ini"/"fim"); "src" é o tempo dentro do bruto. Chaves do plano:
  nome, versao, brutos, fontes, saida
  planos:   [{arquivo, src, ini, fim, grade: pb|cor, zoom:[z0,z1], vel (1=normal, 2=metade), fade_out}] ou {preto:true, ini, fim}
  falas:    [{arquivo, ini, db}]
  legendas: [{ini, fim, txt}]           # {palavra} = dourado em Playfair itálico
  cartoes:  [{ini, fim, escurecer, linhas:[[texto, estilo, tamanho], ...]}]   # estilos: sans, sans_s (espaçado), serif
  cartela:  {ini, fim}
  ambiente: [{arquivo, stream, src, ini, fim, db}]
  trilha:   {arquivo, bater_em, db, duck_db, silencio:[[a,b],...], fade_out}
  sfx:      [{arquivo, t | fim_em, db, dur}]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DOURADO = (201, 169, 110)      # #C9A96E (legenda e palavra-chave)
DOURADO_MARCA = (221, 177, 91)  # #DDB15B (cartela)
CINZA = (208, 208, 206)         # #D0D0CE
BRANCO = (255, 255, 255)


def sh(cmd, quieto=True):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(" ".join(str(c) for c in cmd)[:3000])
        print(r.stderr[-4000:])
        sys.exit(f"falhou: {cmd[0]} (código {r.returncode})")
    return r


def dur_de(caminho):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(caminho)])
    return float(r.stdout.strip())


def pico_de(caminho):
    """Instante (s) do pico de amplitude de um efeito sonoro."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(caminho), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32)
    if not len(x):
        return 0.0
    jan = 160  # 10 ms
    env = np.array([np.abs(x[i:i + jan]).mean() for i in range(0, len(x) - jan, jan)])
    return float(np.argmax(env) * jan / 16000)


# ---------------------------------------------------------------- vídeo

GRADES = {
    # bastidor: preto e branco denso, pretos vivos, grão fino
    "pb": "hue=s=0,eq=contrast=1.20:brightness=-0.015:gamma=0.93:gamma_weight=0.9,curves=m='0/0 0.12/0.08 0.5/0.50 0.88/0.92 1/1',noise=alls=7:allf=t+u,vignette=a=PI/7",
    # palco: contraste e saturação leves, sempre iguais
    "cor": "eq=contrast=1.08:saturation=1.07:gamma=0.98,curves=m='0/0 0.1/0.08 0.5/0.5 0.9/0.92 1/1',noise=alls=4:allf=t+u,vignette=a=PI/8",
    "neutro": "null",
}


def extrair_plano(p, brutos, work, i, rascunho):
    dur = p["fim"] - p["ini"]
    out = work / f"plano_{i:02d}.mp4"
    # cache: o mesmo plano (mesmos parâmetros e qualidade) não é extraído de novo
    chave = json.dumps({k: v for k, v in p.items() if k != "recorte"}, sort_keys=True) + f"|rascunho={rascunho}"
    sidecar = out.with_suffix(".json")
    if out.exists() and sidecar.exists() and sidecar.read_text(encoding="utf-8") == chave:
        return out
    sidecar.write_text(chave, encoding="utf-8")
    for velho in (work / f"recorte_{i:02d}.webm",):
        if velho.exists():
            velho.unlink()  # o recorte era do plano antigo
    if p.get("preto"):
        sh(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={dur:.3f}",
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-t", f"{dur:.3f}", str(out)])
        return out
    vel = p.get("vel", 1.0)
    z0, z1 = p.get("zoom", [1.0, 1.05])
    Z = f"({z0}+({z1}-{z0})*t/{dur:.4f})"
    vf = [
        f"setpts={vel}*PTS" if vel != 1.0 else None,
        f"fps={FPS}",
        f"scale=w='trunc({W}*{Z}/2)*2':h='trunc({H}*{Z}/2)*2':eval=frame:flags=lanczos",
        f"crop={W}:{H}",
        GRADES[p.get("grade", "cor")],
        "setsar=1",
    ]
    if p.get("fade_out"):
        vf.append(f"fade=t=out:st={dur - p['fade_out']:.3f}:d={p['fade_out']}")
    vf = ",".join(v for v in vf if v)
    src = brutos / p["arquivo"]
    sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{p['src']:.3f}", "-t", f"{dur * vel + 0.5:.3f}", "-i", str(src),
        "-map", "0:v:0", "-an", "-vf", vf, "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-crf", "20" if rascunho else "14", "-preset", "veryfast" if rascunho else "medium",
        "-pix_fmt", "yuv420p", str(out)])
    return out


def concatenar(partes, saida):
    lista = saida.with_suffix(".txt")
    lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(saida)])


# ---------------------------------------------------------------- texto (PIL)

class Fontes:
    def __init__(self, pasta: Path):
        self.pasta = pasta

    def __call__(self, estilo, px):
        nome = {
            "sans": "Montserrat-SemiBold.ttf", "sans_s": "Montserrat-Medium.ttf", "sans_r": "Montserrat-Regular.ttf",
            "serif": "PlayfairDisplay-700Italic.ttf", "serif_l": "PlayfairDisplay-Italic.ttf",
        }[estilo]
        return ImageFont.truetype(str(self.pasta / nome), px)


def largura_texto(draw, txt, font, esp):
    return sum(draw.textlength(ch, font=font) for ch in txt) + esp * max(0, len(txt) - 1)


def escrever(draw, txt, font, y, cor, esp=0.0, x=None):
    """Escreve centralizado (ou em x) com espaçamento entre letras; devolve a altura usada."""
    larg = largura_texto(draw, txt, font, esp)
    x0 = (W - larg) / 2 if x is None else x
    for ch in txt:
        draw.text((x0, y), ch, font=font, fill=cor)
        x0 += draw.textlength(ch, font=font) + esp
    bbox = font.getbbox("Ag")
    return bbox[3] - bbox[1]


def png_cartao(cartao, fontes, caminho):
    """Frase grande no centro, imagem por trás escurecida (o escurecimento vai no próprio PNG)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * cartao.get("escurecer", 0.5))))
    d = ImageDraw.Draw(img)
    linhas = cartao["linhas"]
    alturas = []
    for txt, estilo, px in linhas:
        f = fontes(estilo, px)
        bb = f.getbbox(txt)
        alturas.append((bb[3] - bb[1]) + px * 0.18)
    total = sum(alturas)
    y = (H - total) / 2 - 80
    for (txt, estilo, px), alt in zip(linhas, alturas):
        f = fontes(estilo, px)
        cor = DOURADO if estilo.startswith("serif") else (CINZA if estilo == "sans_s" else BRANCO)
        esp = px * 0.28 if estilo == "sans_s" else (px * 0.04 if estilo == "sans" else 0)
        escrever(d, txt, f, y, cor, esp)
        y += alt
    img.save(caminho)


def png_cartela(fontes, caminho):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    y = 500  # bloco entre 500 e 1330 px: dentro da área que os apps não cobrem
    escrever(d, "POTÊNCIA MÉDICA", fontes("sans_s", 34), y, CINZA, esp=14); y += 62
    escrever(d, "Dr. Luis Henrique Nunes", fontes("sans_r", 30), y, CINZA, esp=1); y += 150
    d.rectangle([W / 2 - 60, y, W / 2 + 60, y + 2], fill=DOURADO_MARCA); y += 70
    escrever(d, "WORKSHOP", fontes("sans", 138), y, BRANCO, esp=6); y += 168
    escrever(d, "AO VIVO", fontes("sans_s", 44), y, BRANCO, esp=18); y += 120
    escrever(d, "07.12 · 20h", fontes("serif", 112), y, DOURADO_MARCA); y += 230
    escrever(d, "Inscreva-se", fontes("sans_r", 34), y, CINZA, esp=2)
    img.save(caminho)


# ---------------------------------------------------------------- legendas (ASS)

def ass_tempo(s):
    s = max(0.0, s)
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


def escrever_ass(legendas, caminho):
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Fala,Montserrat SemiBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0.5,0,1,0,3,2,90,90,640,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    linhas = []
    for l in legendas:
        txt = l["txt"].replace("{", "\x01").replace("}", "\x02")
        txt = txt.replace("\x01", "{\\fnPlayfair Display\\i1\\fs92\\c&H6EA9C9&}").replace("\x02", "{\\r}")
        linhas.append(f"Dialogue: 0,{ass_tempo(l['ini'])},{ass_tempo(l['fim'])},Fala,,0,0,0,,{{\\fad(110,70)}}{txt}")
    caminho.write_text(cab + "\n".join(linhas) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- áudio

def achar_subida(trilha, lo=6.0, hi=150.0):
    """Instante da trilha em que a energia mais sobe (ponto pra cair no corte do palco)."""
    import librosa
    y, sr = librosa.load(str(trilha), sr=22050, mono=True)
    hop = 512
    e = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    t = librosa.frames_to_time(np.arange(len(e)), sr=sr, hop_length=hop)
    melhor, tm = -1, lo
    a, b = int(1.5 * sr / hop), int(2.5 * sr / hop)
    for i in range(b, len(e) - a):
        if not (lo <= t[i] <= hi):
            continue
        s = e[i:i + a].mean() - e[i - b:i].mean()
        if s > melhor:
            melhor, tm = s, t[i]
    on = librosa.onset.onset_detect(y=y, sr=sr, hop_length=hop, units="time")
    perto = [o for o in on if abs(o - tm) < 0.2]
    return float(perto[0]) if perto else float(tm)


def montar_audio(plano, pasta, work, total, rascunho):
    entradas, filtros, vozes, outros = [], [], [], []
    n = 0

    def add(caminho, ss=None):
        nonlocal n
        if ss:
            entradas.extend(["-ss", f"{ss:.3f}"])
        entradas.extend(["-i", str(caminho)])
        n += 1
        return n - 1

    # falas
    for f in plano.get("falas", []):
        i = add(pasta / f["arquivo"])
        filtros.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={f.get('db', 0)}dB,adelay={int(f['ini'] * 1000)}|{int(f['ini'] * 1000)}[v{i}]")
        vozes.append(f"[v{i}]")
    # ambiente (faixa do próprio bruto)
    for a in plano.get("ambiente", []):
        i = add(Path(plano["brutos"]) / a["arquivo"], ss=a["src"])
        d = a["fim"] - a["ini"]
        filtros.append(f"[{i}:a:{a.get('stream', 0) if False else 0}]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{d:.3f},afade=t=out:st={max(0, d - 0.4):.3f}:d=0.4,volume={a.get('db', -20)}dB,adelay={int(a['ini'] * 1000)}|{int(a['ini'] * 1000)}[amb{i}]")
        outros.append(f"[amb{i}]")
    # efeitos
    for s in plano.get("sfx", []):
        t = s.get("t")
        if t is None and "fim_em" in s:
            t = s["fim_em"] - dur_de(s["arquivo"])
        if t is None and "bater_em" in s:  # o pico do efeito cai no instante pedido (+1 quadro depois da imagem)
            t = s["bater_em"] + 1 / FPS - pico_de(s["arquivo"])
        t = max(0.0, t)
        i = add(s["arquivo"])
        trim = f",atrim=0:{s['dur']:.3f},afade=t=out:st={max(0, s['dur'] - 0.25):.3f}:d=0.25" if s.get("dur") else ""
        filtros.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo{trim},volume={s.get('db', -8)}dB,adelay={int(t * 1000)}|{int(t * 1000)}[fx{i}]")
        outros.append(f"[fx{i}]")

    # bus de voz (também chave do ducking)
    if vozes:
        # apad até o fim da peça: o sidechaincompress termina na entrada mais curta, e a trilha não pode acabar com a voz
        filtros.append(f"{''.join(vozes)}amix=inputs={len(vozes)}:normalize=0,apad=whole_dur={total:.3f}[vozmix]")
        filtros.append("[vozmix]asplit=2[voz][chave]")
    # trilha
    tr = plano.get("trilha")
    if tr:
        inicio = tr.get("inicio")
        if inicio is None:
            inicio = achar_subida(tr["arquivo"]) - tr.get("bater_em", 0.0)
            print(f"trilha: subida em {inicio + tr.get('bater_em', 0):.2f} s da faixa → começa em {inicio:.2f} s")
        i = add(tr["arquivo"], ss=max(0.0, inicio))
        sil = "*".join(f"(1-between(t,{a:.2f},{b:.2f}))" for a, b in tr.get("silencio", [])) or "1"
        fo = tr.get("fade_out", 1.5)
        cadeia = (f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{total:.3f},volume={tr.get('db', -14)}dB,"
                  f"volume='{sil}':eval=frame,afade=t=in:st=0:d=0.8,afade=t=out:st={total - fo:.3f}:d={fo}[tr0]")
        filtros.append(cadeia)
        if vozes:
            duck = tr.get("duck_db", -10)
            ratio = 1 / (10 ** (duck / 20))  # queda desejada sob a voz
            filtros.append(f"[tr0][chave]sidechaincompress=threshold=0.015:ratio={ratio:.1f}:attack=12:release=420:makeup=1:level_sc=1.6[trilha]")
        else:
            filtros.append("[tr0]acopy[trilha]")
        outros.append("[trilha]")
    busses = (["[voz]"] if vozes else []) + outros
    filtros.append(f"{''.join(busses)}amix=inputs={len(busses)}:normalize=0:dropout_transition=0,atrim=0:{total:.3f}[out]")
    mix = work / "mix.wav"
    sh(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros), "-map", "[out]",
        "-c:a", "pcm_s16le", "-ar", "48000", str(mix)])
    return mix


# ---------------------------------------------------------------- principal

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plano")
    ap.add_argument("--rascunho", action="store_true")
    a = ap.parse_args()
    pasta = Path(a.plano).resolve().parent
    plano = json.loads(Path(a.plano).read_text(encoding="utf-8"))
    brutos = Path(plano["brutos"])
    fontes = Fontes(Path(plano["fontes"]))
    work = pasta / "work"
    work.mkdir(exist_ok=True)
    total = max(plano["cartela"]["fim"], max(p["fim"] for p in plano["planos"]))

    # 1. planos
    partes = [extrair_plano(p, brutos, work, i, a.rascunho) for i, p in enumerate(plano["planos"])]
    # recorte da pessoa ("recorte": "auto"): roda o remove-background local do HyperFrames no plano extraído, uma vez
    hf_cli = Path.home() / ".claude" / "skills" / "hyperframes" / "scripts" / "plugin-cli.mjs"
    for i, p in enumerate(plano["planos"]):
        if p.get("recorte") == "auto":
            rec = work / f"recorte_{i:02d}.webm"
            p["recorte"] = f"work/recorte_{i:02d}.webm"
            if not rec.exists():
                print(f"recortando a pessoa no plano {i} ({partes[i].name})...")
                r = subprocess.run(["node", str(hf_cli), "remove-background", str(partes[i]), "-o", str(rec), "--quality", "best", "--json"],
                                   cwd=str(work), capture_output=True, text=True, encoding="utf-8", errors="replace")
                if not rec.exists():
                    print("aviso: remove-background falhou; segue sem texto atrás da pessoa\n", r.stdout[-500:], r.stderr[-500:])
    base = work / "base.mp4"
    concatenar(partes, base)
    dur_base = dur_de(base)
    if dur_base < plano["cartela"]["fim"] - 0.05:  # completa com preto até o fim da cartela
        extra = work / "preto_fim.mp4"
        sh(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={plano['cartela']['fim'] - dur_base:.3f}",
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(extra)])
        concatenar(partes + [extra], base)

    # 2. camadas de texto
    entradas = ["-i", str(base)]
    cadeia = []
    atual = "[0:v]"
    n = 1
    if plano.get("textos"):
        # camada do HyperFrames (texto_hf.py): atras.webm (texto atrás da pessoa) → recorte da pessoa → frente.webm
        atras = work / "atras.webm"
        tem_recorte = any(p.get("recorte") and (pasta / p["recorte"]).exists() for p in plano["planos"])
        if atras.exists() and not tem_recorte:
            print("aviso: sem recorte da pessoa, o texto 'atrás' fica de fora (senão ficaria na frente dele)")
        if atras.exists() and tem_recorte:
            entradas += ["-c:v", "libvpx-vp9", "-i", str(atras)]
            cadeia.append(f"[{n}:v]format=yuva420p[at]")
            cadeia.append(f"{atual}[at]overlay=0:0:eof_action=pass[o{n}]")
            atual = f"[o{n}]"
            n += 1
        for p in plano["planos"]:
            rec = p.get("recorte")
            if rec and (pasta / rec).exists():
                entradas += ["-c:v", "libvpx-vp9", "-i", str(pasta / rec)]
                cadeia.append(f"[{n}:v]format=yuva420p,setpts=PTS+{p['ini']:.3f}/TB[rec{n}]")
                cadeia.append(f"{atual}[rec{n}]overlay=0:0:enable='between(t,{p['ini']:.3f},{p['fim']:.3f})':eof_action=pass[o{n}]")
                atual = f"[o{n}]"
                n += 1
            elif rec:
                print(f"aviso: recorte {rec} não existe; segue sem texto atrás da pessoa")
        frente = work / "frente.webm"
        entradas += ["-c:v", "libvpx-vp9", "-i", str(frente)]
        cadeia.append(f"[{n}:v]format=yuva420p[fr]")
        cadeia.append(f"{atual}[fr]overlay=0:0:eof_action=pass[o{n}]")
        atual = f"[o{n}]"
        n += 1
    else:
        camadas = []
        for j, c in enumerate(plano.get("cartoes", [])):
            png = work / f"cartao_{j}.png"
            png_cartao(c, fontes, png)
            camadas.append((png, c["ini"], c["fim"], 0.30, 0.25))
        cart = plano["cartela"]
        png = work / "cartela.png"
        png_cartela(fontes, png)
        camadas.append((png, cart["ini"], cart["fim"], 0.45, 0.0))
        for png, ini, fim, fi, fo in camadas:
            d = fim - ini
            entradas += ["-loop", "1", "-t", f"{d:.3f}", "-i", str(png)]
            fades = f"format=rgba,fade=t=in:st=0:d={fi}:alpha=1" + (f",fade=t=out:st={d - fo:.3f}:d={fo}:alpha=1" if fo else "") + f",setpts=PTS+{ini:.3f}/TB"
            cadeia.append(f"[{n}:v]{fades}[c{n}]")
            cadeia.append(f"{atual}[c{n}]overlay=0:0:enable='between(t,{ini:.3f},{fim:.3f})':eof_action=pass[o{n}]")
            atual = f"[o{n}]"
            n += 1
    # 3. legendas
    ass = work / "legendas.ass"
    legendas = plano.get("legendas", [])
    if plano.get("textos"):
        # regra do Francisco (25/11): onde tem texto dinâmico não tem legenda automática junto
        janelas = [(L["ini"], L["fim"]) for L in plano["textos"].get("lockups", [])]
        legendas = [l for l in legendas if not any(l["ini"] < b and l["fim"] > a for a, b in janelas)]
    escrever_ass(legendas, ass)
    ass_path = ass.as_posix().replace(":", "\\:")
    fontsdir = Path(plano["fontes"]).as_posix().replace(":", "\\:")
    cadeia.append(f"{atual}subtitles='{ass_path}':fontsdir='{fontsdir}'[vfinal]")
    video = work / "video.mp4"
    sh(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(cadeia), "-map", "[vfinal]",
        "-c:v", "libx264", "-crf", "20" if a.rascunho else "15", "-preset", "veryfast" if a.rascunho else "medium",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-t", f"{total:.3f}", str(video)])

    # 4. áudio e loudness
    mix = montar_audio(plano, pasta, work, total, a.rascunho)
    estudio = Path(__file__).resolve().parents[4] / "estudio"
    norm = work / "mix_norm.wav"
    sh([str(estudio / ".venv" / "Scripts" / "python.exe"), str(estudio / "tools" / "loudness.py"), "normalizar", str(mix), "-o", str(norm), "--lufs", "-14", "--tp", "-1.5"], quieto=False)

    # 5. mux
    saida = pasta / plano["saida"]
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(norm), "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(saida)])
    print("ok", saida, f"{dur_de(saida):.2f} s")
    # 6. conferência
    r = sh([str(estudio / ".venv" / "Scripts" / "python.exe"), str(estudio / "tools" / "loudness.py"), "medir", str(saida)])
    print(r.stdout.strip())
    r = sh([str(estudio / ".venv" / "Scripts" / "python.exe"), str(estudio / "tools" / "folha_contato.py"), str(saida), "--n", "16", "--colunas", "4", "--largura", "300", "-o", str(pasta / (saida.stem + "_folha.png"))])
    print(r.stdout.strip())


if __name__ == "__main__":
    main()
