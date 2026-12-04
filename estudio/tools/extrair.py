#!/usr/bin/env python
"""Extrai áudio ou quadros de um vídeo com ffmpeg.

Uso:
  python tools/extrair.py audio originais/video.mp4                       # -> transcricoes/video.wav
  python tools/extrair.py audio originais/video.mp4 -o renders/voz.wav --mono --sr 48000
  python tools/extrair.py frame originais/video.mp4 -t 3.5 -t 01:02 -t 00:00:07,250
      # -> previews/video_3.500s.png, previews/video_62.000s.png, previews/video_7.250s.png
  python tools/extrair.py frames originais/video.mp4 --de 2 --ate 4 --fps 10 -o previews/seq/
      # sequencia video_000001.png ... a 10 quadros por segundo

Tempos aceitam segundos (3.5), mm:ss (1:02) ou hh:mm:ss,mmm (00:01:02,500).
O seek do "frame" é exato (-ss antes do -i, decodifica até o quadro certo), não o quadro-chave mais perto.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, duracao, ffmpeg, garantir_pasta, ler_tempo, rodar
from _quadros import extrair_quadro


def cmd_audio(a):
    entrada = Path(a.video)
    saida = Path(a.saida) if a.saida else ESTUDIO / "transcricoes" / (entrada.stem + ".wav")
    garantir_pasta(saida.parent)
    cmd = [ffmpeg(), "-y", "-v", "error", "-i", str(entrada), "-vn"]
    if a.mono:
        cmd += ["-ac", "1"]
    if a.sr:
        cmd += ["-ar", str(a.sr)]
    if saida.suffix.lower() == ".wav":
        cmd += ["-c:a", "pcm_s16le"]
    cmd.append(str(saida))
    rodar(cmd)
    print(f"ok {saida} ({duracao(saida):.3f} s)")


def cmd_frame(a):
    entrada = Path(a.video)
    pasta = garantir_pasta(a.saida or ESTUDIO / "previews")
    for txt in a.tempo:
        t = ler_tempo(txt)
        destino = pasta / f"{entrada.stem}_{t:.3f}s.png"
        extrair_quadro(entrada, t, destino)
        print(f"ok {destino}")


def cmd_frames(a):
    entrada = Path(a.video)
    t0 = ler_tempo(a.de)
    t1 = ler_tempo(a.ate)
    if t1 <= t0:
        sys.exit("--ate precisa ser maior que --de")
    pasta = garantir_pasta(a.saida or ESTUDIO / "previews" / f"{entrada.stem}_quadros")
    padrao = pasta / f"{entrada.stem}_%06d.png"
    rodar([ffmpeg(), "-y", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(entrada),
           "-vf", f"fps={a.fps}", str(padrao)])
    n = len(list(pasta.glob(f"{entrada.stem}_*.png")))
    print(f"ok {n} quadros em {pasta} ({t0:.3f}s a {t1:.3f}s, {a.fps} por segundo)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("audio", help="extrai a trilha de audio (wav por padrao)")
    pa.add_argument("video")
    pa.add_argument("-o", "--saida", help="arquivo de saida (padrao transcricoes/<nome>.wav)")
    pa.add_argument("--mono", action="store_true", help="mistura pra um canal")
    pa.add_argument("--sr", type=int, help="taxa de amostragem, ex. 48000")
    pa.set_defaults(fn=cmd_audio)

    pf = sub.add_parser("frame", help="um PNG por tempo pedido")
    pf.add_argument("video")
    pf.add_argument("-t", "--tempo", action="append", required=True, help="tempo do quadro (repetir pra varios)")
    pf.add_argument("-o", "--saida", help="pasta de saida (padrao previews/)")
    pf.set_defaults(fn=cmd_frame)

    ps = sub.add_parser("frames", help="sequencia de PNGs entre dois tempos")
    ps.add_argument("video")
    ps.add_argument("--de", required=True, help="tempo inicial")
    ps.add_argument("--ate", required=True, help="tempo final")
    ps.add_argument("--fps", type=float, default=10, help="quadros por segundo da sequencia (padrao 10)")
    ps.add_argument("-o", "--saida", help="pasta de saida (padrao previews/<nome>_quadros/)")
    ps.set_defaults(fn=cmd_frames)

    a = ap.parse_args()
    if not Path(a.video).exists():
        sys.exit(f"Não achei {a.video}")
    a.fn(a)


if __name__ == "__main__":
    main()
