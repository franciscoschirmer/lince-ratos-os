"""Gera a dublagem bloco a bloco com edge-tts e encaixa cada bloco na janela da fala original.

Entrada: roteiro.json {"vozes": {quem: {voz, rate, pitch}}, "blocos": [{ini, fim, quem, pt}]}
Saída:   <pasta>/dub.wav (mono 48 kHz, a trilha inteira) e <pasta>/palavras-pt.json
         [{ini, fim, txt, quem, bloco}] com o tempo de cada palavra já na linha do tempo do vídeo.

Regra de encaixe: o bloco começa no ini original (ou logo depois do bloco anterior, se este
estourou). Se a fala natural cabe até o começo do próximo bloco, fica no ritmo natural; se não,
acelera (atempo) até o teto; passou do teto, estoura e empurra o próximo. Tudo sai no relatório.

Uso: dublar.py roteiro.json <pasta_saida> [--duracao 82.75] [--teto 1.3] [--folga 0.12]
"""
import argparse, asyncio, json, os, subprocess, sys
import numpy as np
import edge_tts

ap = argparse.ArgumentParser()
ap.add_argument("roteiro"); ap.add_argument("pasta")
ap.add_argument("--duracao", type=float, default=82.75)
ap.add_argument("--teto", type=float, default=1.3)
ap.add_argument("--folga", type=float, default=0.12)
ap.add_argument("--refazer", action="store_true", help="sintetiza de novo mesmo os blocos já gerados")
a = ap.parse_args()
SR = 48000
os.makedirs(a.pasta, exist_ok=True)
R = json.load(open(a.roteiro, encoding="utf-8"))


async def tts(texto, cfg, mp3):
    for tentativa in range(8):
        try:
            com = edge_tts.Communicate(texto, cfg["voz"], rate=cfg.get("rate", "+0%"),
                                       pitch=cfg.get("pitch", "+0Hz"), boundary="WordBoundary")
            palavras = []
            with open(mp3, "wb") as f:
                async for ch in com.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        palavras.append([ch["offset"] / 1e7, ch["duration"] / 1e7, ch["text"]])
            if palavras:
                return palavras
        except Exception as e:
            print(f"  tts tentativa {tentativa + 1}: {str(e)[:80]}", file=sys.stderr)
            await asyncio.sleep(2 + tentativa)
    sys.exit(f"tts falhou: {texto[:40]}")


def ler_wav(caminho):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", caminho, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32)


async def main():
    blocos = R["blocos"]
    # 1) síntese (cache pelo texto + voz, não pelo índice: inserir bloco não invalida os outros)
    import hashlib
    chaves = []
    for i, b in enumerate(blocos):
        cfg = R["vozes"][b["quem"]]
        chave = hashlib.md5(json.dumps([b["pt"], cfg], ensure_ascii=False).encode()).hexdigest()[:10]
        chaves.append(chave)
        mp3 = f"{a.pasta}/{chave}.mp3"; meta = f"{a.pasta}/{chave}.json"
        if os.path.exists(meta) and not a.refazer:
            continue
        pal = await tts(b["pt"], cfg, mp3)
        json.dump(pal, open(meta, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  bloco {i:02d} sintetizado ({len(pal)} palavras)", file=sys.stderr)

    # 2) encaixe
    trilha = np.zeros(int(a.duracao * SR) + SR, np.float32)
    palavras_out = []
    fim_anterior = 0.0
    print(f"{'bl':>2} {'quem':4} {'ini':>6} {'janela':>6} {'natural':>7} {'tempo':>5} {'coloc':>6} {'fim':>6}  obs")
    for i, b in enumerate(blocos):
        pal = json.load(open(f"{a.pasta}/{chaves[i]}.json", encoding="utf-8"))
        audio = ler_wav(f"{a.pasta}/{chaves[i]}.mp3")
        # tira o silêncio da frente e de trás (limiar -45 dBFS)
        lim = 10 ** (-45 / 20)
        idx = np.where(np.abs(audio) > lim)[0]
        lead = idx[0] / SR if len(idx) else 0.0
        audio = audio[idx[0]:idx[-1] + int(0.06 * SR)] if len(idx) else audio
        natural = len(audio) / SR
        prox_ini = blocos[i + 1]["ini"] if i + 1 < len(blocos) else a.duracao
        coloc = max(b["ini"], fim_anterior + 0.08)
        disponivel = max(prox_ini - a.folga - coloc, 0.3)
        tempo = natural / disponivel
        obs = ""
        if tempo <= 1.0:
            tempo = 1.0
        elif tempo > a.teto:
            obs = f"ESTOURA {natural / a.teto - disponivel:+.2f}s"
            tempo = a.teto
        if tempo != 1.0:
            wav_in = f"{a.pasta}/b{i:02d}-in.wav"; wav_out = f"{a.pasta}/b{i:02d}-tempo.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                            "-af", f"atempo={tempo:.4f}", "-f", "f32le", wav_out], input=audio.tobytes(), check=True)
            audio = np.fromfile(wav_out, np.float32)
        dur = len(audio) / SR
        ini_s = int(coloc * SR)
        trilha[ini_s:ini_s + len(audio)] += audio[: len(trilha) - ini_s]
        fim_anterior = coloc + dur
        for off, d, txt in pal:
            t0 = coloc + (off - lead) / tempo
            palavras_out.append({"ini": round(max(t0, coloc), 3), "fim": round(max(t0, coloc) + d / tempo, 3),
                                 "txt": txt, "quem": b["quem"], "bloco": i})
        print(f"{i:2d} {b['quem']:4} {b['ini']:6.2f} {b['fim'] - b['ini']:6.2f} {natural:7.2f} {tempo:5.2f} {coloc:6.2f} {fim_anterior:6.2f}  {obs}")

    pico = float(np.abs(trilha).max())
    if pico > 0.98:
        trilha *= 0.98 / pico
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-t", f"{a.duracao:.3f}", f"{a.pasta}/dub.wav"], input=trilha.tobytes(), check=True)
    json.dump(palavras_out, open(f"{a.pasta}/palavras-pt.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"-> {a.pasta}/dub.wav ({len(palavras_out)} palavras, termina em {fim_anterior:.2f}s de {a.duracao}s)")

asyncio.run(main())
