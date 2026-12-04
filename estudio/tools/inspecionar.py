#!/usr/bin/env python
"""Mostra o que tem dentro de um arquivo de mídia: duração, resolução, fps, codecs, áudio, container.

Uso:
  python tools/inspecionar.py originais/video.mp4
  python tools/inspecionar.py a.mp4 b.wav c.mov          # vários de uma vez
  python tools/inspecionar.py originais/video.mp4 --json  # saída pra máquina

Só lê (ffprobe). Não escreve nada em disco.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import probe


def _fps(txt: str | None) -> float | None:
    if not txt or txt in ("0/0", "N/A"):
        return None
    if "/" in txt:
        n, d = txt.split("/")
        return float(n) / float(d) if float(d) else None
    return float(txt)


def inspecionar(caminho: Path) -> dict:
    info = probe(caminho)
    fmt = info.get("format", {})
    dur = float(fmt.get("duration") or 0.0)
    saida = {
        "arquivo": str(caminho),
        "tamanho_bytes": int(fmt.get("size") or caminho.stat().st_size),
        "container": fmt.get("format_name"),
        "duracao": round(dur, 3),
        "bitrate_kbps": round(int(fmt["bit_rate"]) / 1000) if fmt.get("bit_rate") else None,
        "video": None,
        "audios": [],
    }
    for s in info.get("streams", []):
        if s.get("codec_type") == "video" and saida["video"] is None:
            saida["video"] = {
                "codec": s.get("codec_name"),
                "largura": s.get("width"),
                "altura": s.get("height"),
                "fps_r": _fps(s.get("r_frame_rate")),
                "fps_medio": _fps(s.get("avg_frame_rate")),
                "pix_fmt": s.get("pix_fmt"),
                "bitrate_kbps": round(int(s["bit_rate"]) / 1000) if s.get("bit_rate") else None,
                "quadros": int(s["nb_frames"]) if str(s.get("nb_frames", "")).isdigit() else None,
            }
        elif s.get("codec_type") == "audio":
            saida["audios"].append({
                "indice": s.get("index"),
                "codec": s.get("codec_name"),
                "canais": s.get("channels"),
                "sample_rate": int(s["sample_rate"]) if s.get("sample_rate") else None,
                "bitrate_kbps": round(int(s["bit_rate"]) / 1000) if s.get("bit_rate") else None,
            })
    return saida


def imprimir(d: dict):
    print(f"\n{d['arquivo']}")
    print(f"  container : {d['container']}   tamanho: {d['tamanho_bytes'] / 1_048_576:.2f} MB   bitrate: {d['bitrate_kbps'] or '?'} kbps")
    print(f"  duracao   : {d['duracao']:.3f} s")
    v = d["video"]
    if v:
        fps_r = f"{v['fps_r']:.3f}" if v["fps_r"] else "?"
        fps_m = f"{v['fps_medio']:.3f}" if v["fps_medio"] else "?"
        print(f"  video     : {v['codec']}  {v['largura']}x{v['altura']}  fps {fps_r} (r) / {fps_m} (medio)  {v['pix_fmt']}  "
              f"{(str(v['bitrate_kbps']) + ' kbps') if v['bitrate_kbps'] else ''}  {('quadros ' + str(v['quadros'])) if v['quadros'] else ''}")
    else:
        print("  video     : (sem video)")
    if d["audios"]:
        for a in d["audios"]:
            print(f"  audio #{a['indice']}  : {a['codec']}  {a['canais']} canal(is)  {a['sample_rate']} Hz  "
                  f"{(str(a['bitrate_kbps']) + ' kbps') if a['bitrate_kbps'] else ''}")
    else:
        print("  audio     : (sem audio)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivos", nargs="+", help="videos ou audios")
    ap.add_argument("--json", action="store_true", help="imprime JSON em vez de tabela")
    a = ap.parse_args()

    resultados = []
    for f in a.arquivos:
        p = Path(f)
        if not p.exists():
            sys.exit(f"Não achei {p}")
        resultados.append(inspecionar(p))
    if a.json:
        print(json.dumps(resultados if len(resultados) > 1 else resultados[0], ensure_ascii=False, indent=2))
    else:
        for d in resultados:
            imprimir(d)


if __name__ == "__main__":
    main()
