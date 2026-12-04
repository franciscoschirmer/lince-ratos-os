#!/usr/bin/env python
"""Mede e normaliza loudness (EBU R128) com ffmpeg.

Uso:
  python tools/loudness.py medir originais/video.mp4            # LUFS integrado, LRA, true peak, amostras clipadas
  python tools/loudness.py medir originais/voz.wav --json
  python tools/loudness.py normalizar originais/video.mp4 -o renders/video-norm.mp4            # -14 LUFS, -1 dBTP, LRA 11
  python tools/loudness.py normalizar voz.wav -o renders/voz-norm.wav --lufs -16 --tp -1.5 --lra 9

normalizar faz loudnorm em duas passagens (mede, depois aplica com linear=true), copia o vídeo sem
reencodar (-c:v copy) e grava o áudio em aac 192k (mp4/mov/m4a) ou pcm_s16le (wav). Imprime antes e depois.
Referências: Instagram/TikTok costumam ficar bem em -14 LUFS / -1 dBTP; podcast -16.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ffmpeg, garantir_pasta, probe

CLIP = 0.999


def _ffmpeg_stderr(args: list[str]) -> str:
    res = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        sys.stderr.write(res.stderr[-3000:])
        sys.exit(f"ffmpeg falhou (código {res.returncode})")
    return res.stderr


def _tem_audio_video(caminho: Path) -> tuple[bool, bool, int]:
    info = probe(caminho)
    tem_a = tem_v = False
    sr = 48000
    for s in info.get("streams", []):
        if s.get("codec_type") == "audio":
            tem_a = True
            sr = int(s.get("sample_rate") or sr)
        elif s.get("codec_type") == "video" and s.get("disposition", {}).get("attached_pic", 0) == 0:
            tem_v = True
    return tem_a, tem_v, sr


def contar_clipadas(caminho: Path) -> tuple[int, int]:
    """Decodifica pra float32 e conta amostras com |x| >= 0.999. Devolve (clipadas, total)."""
    res = subprocess.run([ffmpeg(), "-v", "error", "-i", str(caminho), "-vn", "-f", "f32le", "-acodec", "pcm_f32le", "-"], capture_output=True)
    if res.returncode != 0:
        return 0, 0
    y = np.frombuffer(res.stdout, dtype=np.float32)
    return int(np.count_nonzero(np.abs(y) >= CLIP)), int(len(y))


def medir(caminho: Path) -> dict:
    err = _ffmpeg_stderr(["-i", str(caminho), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    resumo = err[err.rfind("Summary:"):] if "Summary:" in err else err

    def pega(padrao):
        m = re.search(padrao, resumo)
        return float(m.group(1)) if m else None

    lufs = pega(r"I:\s+(-?[\d.]+|-inf) LUFS")
    lra = pega(r"LRA:\s+(-?[\d.]+) LU")
    tp = pega(r"Peak:\s+(-?[\d.]+|-inf) dBFS")
    clip, total = contar_clipadas(caminho)
    return {
        "arquivo": str(caminho),
        "lufs_integrado": lufs,
        "lra_lu": lra,
        "true_peak_dbtp": tp,
        "amostras_clipadas": clip,
        "amostras_total": total,
        "clipadas_pct": round(100 * clip / total, 4) if total else None,
    }


def imprimir(m: dict, titulo: str = ""):
    if titulo:
        print(titulo)
    print(f"  {m['arquivo']}")
    print(f"  loudness integrado : {m['lufs_integrado']} LUFS")
    print(f"  loudness range     : {m['lra_lu']} LU")
    print(f"  true peak          : {m['true_peak_dbtp']} dBTP")
    print(f"  amostras clipadas  : {m['amostras_clipadas']} de {m['amostras_total']} ({m['clipadas_pct']}%)")


def normalizar(entrada: Path, saida: Path, lufs: float, tp: float, lra: float) -> dict:
    tem_a, tem_v, sr = _tem_audio_video(entrada)
    if not tem_a:
        sys.exit(f"{entrada} não tem áudio")
    alvo = f"I={lufs}:TP={tp}:LRA={lra}"
    # passagem 1: medir
    err = _ffmpeg_stderr(["-i", str(entrada), "-vn", "-af", f"loudnorm={alvo}:print_format=json", "-f", "null", "-"])
    ini, fim = err.rfind("{"), err.rfind("}")
    if ini < 0 or fim < 0:
        sys.stderr.write(err[-2000:])
        sys.exit("Não achei o JSON da primeira passagem do loudnorm")
    med = json.loads(err[ini:fim + 1])
    if med.get("input_i") in (None, "-inf"):
        sys.exit("Áudio silencioso ou sem leitura: nada pra normalizar")
    filtro = (f"loudnorm={alvo}:measured_I={med['input_i']}:measured_LRA={med['input_lra']}:measured_TP={med['input_tp']}:"
              f"measured_thresh={med['input_thresh']}:offset={med['target_offset']}:linear=true:print_format=summary")
    ext = saida.suffix.lower()
    if ext == ".wav":
        codec = ["-c:a", "pcm_s16le"]
    elif ext in (".flac",):
        codec = ["-c:a", "flac"]
    else:
        codec = ["-c:a", "aac", "-b:a", "192k"]
    cmd = ["-y", "-i", str(entrada)]
    if tem_v and ext not in (".wav", ".flac", ".m4a", ".mp3", ".aac"):
        cmd += ["-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy"]
    else:
        cmd += ["-map", "0:a:0", "-vn"]
    # loudnorm sobe o áudio pra 192 kHz por dentro; -ar devolve o sample rate original
    cmd += ["-af", filtro, "-ar", str(sr), *codec]
    if ext in (".mp4", ".mov", ".m4a"):
        cmd += ["-movflags", "+faststart"]
    cmd.append(str(saida))
    garantir_pasta(saida.parent)
    _ffmpeg_stderr(cmd)
    return med


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    pm = sub.add_parser("medir", help="mede LUFS, LRA, true peak e amostras clipadas")
    pm.add_argument("arquivo")
    pm.add_argument("--json", action="store_true")
    pn = sub.add_parser("normalizar", help="loudnorm em duas passagens")
    pn.add_argument("entrada")
    pn.add_argument("-o", "--saida", required=True, help="arquivo de saida (.mp4, .mov, .wav, .m4a...)")
    pn.add_argument("--lufs", type=float, default=-14.0, help="alvo integrado em LUFS (padrao -14)")
    pn.add_argument("--tp", type=float, default=-1.0, help="true peak maximo em dBTP (padrao -1.0)")
    pn.add_argument("--lra", type=float, default=11.0, help="loudness range alvo em LU (padrao 11)")
    a = ap.parse_args()

    if a.cmd == "medir":
        p = Path(a.arquivo)
        if not p.exists():
            sys.exit(f"Não achei {p}")
        m = medir(p)
        if a.json:
            print(json.dumps(m, ensure_ascii=False, indent=2))
        else:
            imprimir(m)
    else:
        ent, sai = Path(a.entrada), Path(a.saida)
        if not ent.exists():
            sys.exit(f"Não achei {ent}")
        if ent.resolve() == sai.resolve():
            sys.exit("Saída igual à entrada: escolhe outro nome, o original não se sobrescreve")
        antes = medir(ent)
        imprimir(antes, "ANTES")
        normalizar(ent, sai, a.lufs, a.tp, a.lra)
        depois = medir(sai)
        imprimir(depois, f"DEPOIS (alvo {a.lufs} LUFS, {a.tp} dBTP, LRA {a.lra})")
        print(f"ok {sai}")


if __name__ == "__main__":
    main()
