#!/usr/bin/env python
"""Propõe cortes a partir das pausas da transcrição, aplica cortes no vídeo e remapeia os tempos.

Uso:
  python tools/cortes.py propor transcricoes/v/v.json                       # pausas > 0,7 s, 80 ms de ar
  python tools/cortes.py propor transcricoes/v/v.json --pausa-min 0.5 --margem 0.1 -o transcricoes/v/cortes.json
  python tools/cortes.py aplicar originais/v.mp4 transcricoes/v/cortes.json -o renders/v-cortado.mp4 \\
      --transcricao transcricoes/v/v.json --mapa transcricoes/v/v-cortado.mapa.json
  python tools/cortes.py mapear transcricoes/v/v-cortado.mapa.json 12.4      # tempo original -> tempo editado

Arquivo de cortes: lista [{"inicio","fim","motivo"}] em segundos do vídeo ORIGINAL (pode vir dentro de
{"cortes":[...]}). "propor" só sugere: alguém (pessoa ou agente) confere e decide o que fica.

"aplicar" corta com ffmpeg (trim/atrim + concat em filter_complex, reencoda em libx264 crf 18 e aac 192k)
pra áudio e vídeo saírem juntos, confere a duração com ffprobe e grava o mapa da linha do tempo:
  {"fonte","saida","fps","cortes":[...],"segmentos_mantidos":[{"orig_inicio","orig_fim","novo_inicio","novo_fim"}],
   "duracao_original","duracao_nova"}
Com --transcricao, gera <saida>.transcricao.json (+ .srt e .vtt) ao lado do mapa: palavras inteiras dentro
de um corte somem, o resto desloca pelo mapa, palavra que atravessa a borda do corte fica e é aparada.

Regras de projeto:
- Depois de QUALQUER corte, timestamp de legenda, SFX ou motion sincronizado tem que ser recalculado pelo
  mapa ("mapear" ou a transcrição remapeada). Nunca usar os tempos do original no vídeo cortado.
- A margem existe pra não cortar no meio de uma sílaba: o corte começa um pouco depois do fim da palavra
  e termina um pouco antes da próxima. Margem pequena (60 a 120 ms) soa natural; zero soa picotado.
- Os limites dos cortes são ajustados ao quadro mais próximo (1/fps) pra vídeo e mapa baterem.
- Palavra com probabilidade baixa não é erro: é só o modelo inseguro. Não cortar por isso.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, duracao, ffmpeg, garantir_pasta, ler_tempo, probe, rodar, salvar_json, tempo_srt, tempo_vtt
from transcrever import segmentar_legenda

TOLERANCIA_DUR = 0.1


# ---------- utilidades ----------

def ler_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def palavras_da_transcricao(d: dict) -> list[dict]:
    if d.get("palavras"):
        return d["palavras"]
    ws = []
    for s in d.get("segmentos", []):
        ws.extend(s.get("palavras", []))
    return ws


def ler_cortes(p: Path) -> list[dict]:
    d = ler_json(p)
    if isinstance(d, dict):
        d = d.get("cortes", [])
    cortes = []
    for c in d:
        ini, fim = float(c["inicio"]), float(c["fim"])
        if fim <= ini:
            print(f"aviso: corte ignorado (fim <= inicio): {c}", file=sys.stderr)
            continue
        cortes.append({"inicio": ini, "fim": fim, "motivo": c.get("motivo", ""), "tipo": c.get("tipo", "")})
    return sorted(cortes, key=lambda c: c["inicio"])


def fundir_cortes(cortes: list[dict], dur: float, fps: float) -> list[dict]:
    """Ajusta ao quadro, limita a [0, dur] e funde cortes que se sobrepõem."""
    passo = 1.0 / fps if fps else 0.0
    ajust = []
    for c in cortes:
        ini, fim = max(0.0, c["inicio"]), min(dur, c["fim"])
        if passo:
            ini, fim = round(ini / passo) * passo, round(fim / passo) * passo
        if fim - ini < (passo or 0.001):
            continue
        ajust.append({**c, "inicio": round(ini, 4), "fim": round(fim, 4)})
    fundidos: list[dict] = []
    for c in sorted(ajust, key=lambda c: c["inicio"]):
        if fundidos and c["inicio"] <= fundidos[-1]["fim"]:
            fundidos[-1]["fim"] = max(fundidos[-1]["fim"], c["fim"])
            fundidos[-1]["motivo"] = (fundidos[-1]["motivo"] + " + " + c["motivo"]).strip(" +")
        else:
            fundidos.append(dict(c))
    return fundidos


def segmentos_mantidos(cortes: list[dict], dur: float) -> list[dict]:
    segs = []
    cursor = 0.0
    novo = 0.0
    for c in cortes:
        if c["inicio"] > cursor:
            d = c["inicio"] - cursor
            segs.append({"orig_inicio": round(cursor, 4), "orig_fim": round(c["inicio"], 4), "novo_inicio": round(novo, 4), "novo_fim": round(novo + d, 4)})
            novo += d
        cursor = max(cursor, c["fim"])
    if cursor < dur:
        d = dur - cursor
        segs.append({"orig_inicio": round(cursor, 4), "orig_fim": round(dur, 4), "novo_inicio": round(novo, 4), "novo_fim": round(novo + d, 4)})
    return segs


def mapear_tempo(t: float, segs: list[dict]) -> float | None:
    """Tempo original -> tempo editado; None se caiu dentro de um corte."""
    for s in segs:
        if s["orig_inicio"] - 1e-6 <= t <= s["orig_fim"] + 1e-6:
            return round(s["novo_inicio"] + (min(t, s["orig_fim"]) - s["orig_inicio"]), 3)
    return None


def fps_do_video(video: Path) -> tuple[float, bool]:
    info = probe(video)
    fps, tem_audio = 0.0, False
    for s in info.get("streams", []):
        if s.get("codec_type") == "video" and not fps:
            r = s.get("avg_frame_rate") or s.get("r_frame_rate") or "0/1"
            if r in ("0/0", "0/1"):
                r = s.get("r_frame_rate") or "0/1"
            n, d = r.split("/") if "/" in r else (r, "1")
            fps = float(n) / float(d) if float(d) else 0.0
        elif s.get("codec_type") == "audio":
            tem_audio = True
    return fps, tem_audio


# ---------- propor ----------

def cmd_propor(a):
    ent = Path(a.transcricao)
    d = ler_json(ent)
    ws = palavras_da_transcricao(d)
    if not ws:
        sys.exit("Transcrição sem palavras com tempo: não dá pra achar pausas")
    dur = float(d.get("duracao") or ws[-1]["fim"])
    pausa_min, margem = a.pausa_min, a.margem
    if 2 * margem >= pausa_min:
        sys.exit("A margem dobrada precisa ser menor que a pausa mínima, senão nenhum corte sobra")

    propostas = []

    def considerar(g0, g1, onde):
        gap = g1 - g0
        if gap > pausa_min:
            propostas.append({"inicio": round(g0 + margem, 3), "fim": round(g1 - margem, 3),
                              "motivo": f"pausa de {gap:.2f} s {onde}".strip(), "tipo": "pausa",
                              "pausa_s": round(gap, 3)})

    considerar(0.0, ws[0]["inicio"], "antes da primeira palavra")
    for w0, w1 in zip(ws, ws[1:]):
        considerar(w0["fim"], w1["inicio"], f"entre \"{w0['palavra']}\" e \"{w1['palavra']}\"")
    considerar(ws[-1]["fim"], dur, "depois da última palavra")

    sai = Path(a.saida) if a.saida else ent.with_name(ent.stem + ".cortes-propostos.json")
    garantir_pasta(sai.parent)
    salvar_json({"fonte": d.get("fonte", str(ent)), "transcricao": str(ent), "pausa_min": pausa_min, "margem": margem,
                 "aviso": "PROPOSTA: cortes sugeridos por pausa; alguém precisa conferir no vídeo antes de aplicar",
                 "cortes": propostas}, sai)
    total = sum(c["fim"] - c["inicio"] for c in propostas)
    print(f"{len(propostas)} corte(s) proposto(s) em {ent.name} (pausa > {pausa_min} s, margem {margem} s), {total:.2f} s no total")
    for c in propostas:
        print(f"  {c['inicio']:8.3f} -> {c['fim']:8.3f}  ({c['fim'] - c['inicio']:.2f} s)  {c['motivo']}")
    print(f"salvo em {sai}")
    print("Isso é só uma proposta. Conferir cada corte (transicao.py ajuda) antes de rodar 'aplicar'.")


# ---------- aplicar ----------

def montar_filtro(segs: list[dict], tem_audio: bool) -> tuple[str, list[str]]:
    partes, entradas = [], []
    for i, s in enumerate(segs):
        a, b = s["orig_inicio"], s["orig_fim"]
        partes.append(f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[v{i}]")
        entradas.append(f"[v{i}]")
        if tem_audio:
            partes.append(f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS[a{i}]")
            entradas.append(f"[a{i}]")
    n = len(segs)
    if tem_audio:
        partes.append("".join(entradas) + f"concat=n={n}:v=1:a=1[v][a]")
        mapas = ["-map", "[v]", "-map", "[a]"]
    else:
        partes.append("".join(entradas) + f"concat=n={n}:v=1:a=0[v]")
        mapas = ["-map", "[v]"]
    return ";".join(partes), mapas


def remapear_palavra(w: dict, cortes: list[dict], segs: list[dict], dur: float) -> dict | None:
    i, f = max(0.0, float(w["inicio"])), min(dur, float(w["fim"]))
    for c in cortes:
        if i >= c["inicio"] - 1e-6 and f <= c["fim"] + 1e-6:
            return None  # inteira dentro do corte
    for c in cortes:
        if c["inicio"] <= i < c["fim"]:
            i = c["fim"]      # começa dentro do corte: fica só o pedaço depois
        if c["inicio"] < f <= c["fim"]:
            f = c["inicio"]   # termina dentro do corte: fica só o pedaço antes
    ni, nf = mapear_tempo(i, segs), mapear_tempo(f, segs)
    if ni is None or nf is None:
        return None
    if nf < ni:
        nf = ni
    return {**w, "inicio": ni, "fim": nf}


def remapear_transcricao(d: dict, cortes: list[dict], segs: list[dict], dur: float, saida_video: Path, mapa: Path, dur_nova: float) -> dict:
    novos_segs, todas = [], []
    for s in d.get("segmentos", []):
        ws = [x for x in (remapear_palavra(w, cortes, segs, dur) for w in s.get("palavras", [])) if x]
        if s.get("palavras"):
            if not ws:
                continue
            novo = {**s, "inicio": ws[0]["inicio"], "fim": ws[-1]["fim"], "texto": " ".join(w["palavra"] for w in ws), "palavras": ws}
        else:
            r = remapear_palavra({"inicio": s["inicio"], "fim": s["fim"]}, cortes, segs, dur)
            if not r:
                continue
            novo = {**s, "inicio": r["inicio"], "fim": r["fim"], "palavras": []}
        novos_segs.append(novo)
        todas.extend(ws)
    if not d.get("segmentos") and d.get("palavras"):
        todas = [x for x in (remapear_palavra(w, cortes, segs, dur) for w in d["palavras"]) if x]
    if todas:
        legendas = segmentar_legenda(todas, 42, 5.0)
    else:
        legendas = []
        for b in d.get("legendas", []):
            r = remapear_palavra({"inicio": b["inicio"], "fim": b["fim"]}, cortes, segs, dur)
            if r:
                legendas.append({"inicio": r["inicio"], "fim": r["fim"], "texto": b["texto"]})
    return {
        **{k: v for k, v in d.items() if k not in ("segmentos", "palavras", "legendas")},
        "fonte": str(saida_video), "fonte_original": d.get("fonte"), "mapa": str(mapa), "duracao": round(dur_nova, 3),
        "duracao_original": round(dur, 3), "cortes_aplicados": len(cortes),
        "segmentos": novos_segs, "palavras": todas, "legendas": legendas,
    }


def cmd_aplicar(a):
    video, arq_cortes, saida = Path(a.video), Path(a.cortes), Path(a.saida)
    if video.resolve() == saida.resolve():
        sys.exit("Saída igual à entrada: o original não se sobrescreve")
    dur = duracao(video)
    fps, tem_audio = fps_do_video(video)
    cortes = fundir_cortes(ler_cortes(arq_cortes), dur, fps)
    if not cortes:
        sys.exit("Nenhum corte válido no arquivo")
    segs = segmentos_mantidos(cortes, dur)
    if not segs:
        sys.exit("Os cortes cobrem o vídeo inteiro: não sobra nada")
    esperado = sum(s["orig_fim"] - s["orig_inicio"] for s in segs)

    filtro, mapas = montar_filtro(segs, tem_audio)
    garantir_pasta(saida.parent)
    cmd = [ffmpeg(), "-y", "-v", "error", "-i", str(video), "-filter_complex", filtro, *mapas,
           "-c:v", "libx264", "-crf", str(a.crf), "-preset", a.preset, "-pix_fmt", "yuv420p"]
    if tem_audio:
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    if saida.suffix.lower() in (".mp4", ".mov", ".m4v"):
        cmd += ["-movflags", "+faststart"]
    cmd.append(str(saida))
    print(f"cortando {len(cortes)} trecho(s), mantendo {len(segs)} segmento(s), esperado {esperado:.3f} s ...")
    rodar(cmd)

    dur_nova = duracao(saida)
    diff = dur_nova - esperado
    status = "ok" if abs(diff) <= TOLERANCIA_DUR else "ATENÇÃO"
    print(f"{status}: duração nova {dur_nova:.3f} s (esperado {esperado:.3f} s, diferença {diff:+.3f} s, original {dur:.3f} s)")
    if abs(diff) > TOLERANCIA_DUR:
        print("  diferença maior que a tolerância: conferir o render antes de usar", file=sys.stderr)

    mapa = Path(a.mapa) if a.mapa else ESTUDIO / "transcricoes" / f"{saida.stem}.mapa.json"
    garantir_pasta(mapa.parent)
    dados_mapa = {
        "fonte": str(video), "saida": str(saida), "fps": round(fps, 3),
        "cortes": [{"inicio": c["inicio"], "fim": c["fim"], "motivo": c["motivo"]} for c in cortes],
        "segmentos_mantidos": segs,
        "duracao_original": round(dur, 3), "duracao_nova": round(dur_nova, 3), "duracao_esperada": round(esperado, 3),
        "nota": "tempos em segundos; orig_* no vídeo original, novo_* no vídeo cortado. Use 'cortes.py mapear' pra converter.",
    }
    salvar_json(dados_mapa, mapa)
    print(f"mapa: {mapa}")

    if a.transcricao:
        d = ler_json(Path(a.transcricao))
        nova = remapear_transcricao(d, cortes, segs, dur, saida, mapa, dur_nova)
        base = mapa.with_name(saida.stem)
        salvar_json(nova, base.with_suffix(".transcricao.json"))
        legs = nova["legendas"]
        base.with_suffix(".srt").write_text("\n".join(f"{i}\n{tempo_srt(b['inicio'])} --> {tempo_srt(b['fim'])}\n{b['texto']}\n" for i, b in enumerate(legs, 1)), encoding="utf-8")
        base.with_suffix(".vtt").write_text("WEBVTT\n\n" + "\n".join(f"{tempo_vtt(b['inicio'])} --> {tempo_vtt(b['fim'])}\n{b['texto']}\n" for b in legs), encoding="utf-8")
        n_antes = len(palavras_da_transcricao(d))
        print(f"transcrição remapeada: {base.with_suffix('.transcricao.json')} ({len(nova['palavras'])} de {n_antes} palavras, {len(legs)} legendas; .srt e .vtt ao lado)")


# ---------- mapear ----------

def cmd_mapear(a):
    m = ler_json(Path(a.mapa))
    t = ler_tempo(a.tempo)
    novo = mapear_tempo(t, m["segmentos_mantidos"])
    if novo is None:
        c = next((c for c in m["cortes"] if c["inicio"] <= t <= c["fim"]), None)
        print(f"cortado ({t:.3f} s cai no corte {c['inicio']} -> {c['fim']})" if c else f"cortado ({t:.3f} s fora do vídeo)")
    else:
        print(f"{novo:.3f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("propor", help="lista pausas longas como candidatos a corte")
    pp.add_argument("transcricao", help="json do transcrever.py")
    pp.add_argument("--pausa-min", type=float, default=0.7, help="pausa minima em segundos (padrao 0.7)")
    pp.add_argument("--margem", type=float, default=0.08, help="ar deixado de cada lado em segundos (padrao 0.08)")
    pp.add_argument("-o", "--saida", help="json de saida (padrao <nome>.cortes-propostos.json ao lado)")
    pp.set_defaults(fn=cmd_propor)
    pa = sub.add_parser("aplicar", help="corta o video e gera o mapa da linha do tempo")
    pa.add_argument("video")
    pa.add_argument("cortes", help="json com [{inicio, fim, motivo}] em tempo original")
    pa.add_argument("-o", "--saida", required=True, help="video de saida")
    pa.add_argument("--transcricao", help="json da transcricao original pra remapear")
    pa.add_argument("--mapa", help="json do mapa (padrao transcricoes/<saida>.mapa.json)")
    pa.add_argument("--crf", type=int, default=18)
    pa.add_argument("--preset", default="medium")
    pa.set_defaults(fn=cmd_aplicar)
    pm = sub.add_parser("mapear", help="tempo original -> tempo editado")
    pm.add_argument("mapa")
    pm.add_argument("tempo")
    pm.set_defaults(fn=cmd_mapear)
    a = ap.parse_args()
    primeiro = a.transcricao if a.cmd == "propor" else (a.video if a.cmd == "aplicar" else a.mapa)
    if not Path(primeiro).exists():
        sys.exit(f"Não achei {primeiro}")
    if a.cmd == "aplicar" and not Path(a.cortes).exists():
        sys.exit(f"Não achei {a.cortes}")
    a.fn(a)


if __name__ == "__main__":
    main()
