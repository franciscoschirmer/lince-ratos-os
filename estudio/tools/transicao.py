#!/usr/bin/env python
"""Tira de quadros ao redor de um ponto: de t-janela até t+janela, a cada passo segundos.

Uso:
  python tools/transicao.py originais/video.mp4 -t 7.5                       # 1 s pra cada lado, a cada 0,1 s
  python tools/transicao.py originais/video.mp4 -t 01:02 --janela 0.5 --passo 0.05
  python tools/transicao.py originais/video.mp4 -t 7.5 -o previews/corte-7.png

Pra conferir um corte ou transição quadro a quadro. A tira quebra em linhas de 6 quadros e cada
quadro leva o tempo escrito. Padrão de saída: previews/<nome>_transicao_<t>.png.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, duracao, garantir_pasta, ler_tempo
from _quadros import extrair_quadro, fmt_tempo, fonte, rotular

POR_LINHA = 6


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("-t", "--tempo", required=True, help="ponto central (segundos, mm:ss ou hh:mm:ss,mmm)")
    ap.add_argument("--janela", type=float, default=1.0, help="segundos pra cada lado (padrao 1.0)")
    ap.add_argument("--passo", type=float, default=0.1, help="intervalo entre quadros em segundos (padrao 0.1)")
    ap.add_argument("--largura", type=int, default=240, help="largura de cada quadro em px (padrao 240)")
    ap.add_argument("-o", "--saida", help="PNG de saida (padrao previews/<nome>_transicao_<t>.png)")
    a = ap.parse_args()

    video = Path(a.video)
    if not video.exists():
        sys.exit(f"Não achei {video}")
    if a.passo <= 0 or a.janela <= 0:
        sys.exit("--janela e --passo precisam ser maiores que zero")
    t = ler_tempo(a.tempo)
    dur = duracao(video)
    n = int(round(2 * a.janela / a.passo)) + 1
    tempos = [t - a.janela + i * a.passo for i in range(n)]
    tempos = [x for x in tempos if 0 <= x < dur - 0.001]
    if not tempos:
        sys.exit(f"Nenhum tempo entre 0 e {dur:.3f} s ao redor de {t:.3f} s")
    saida = Path(a.saida) if a.saida else ESTUDIO / "previews" / f"{video.stem}_transicao_{t:.3f}s.png"
    garantir_pasta(saida.parent)

    with tempfile.TemporaryDirectory() as tmp:
        imgs = []
        for i, x in enumerate(tempos):
            p = extrair_quadro(video, x, Path(tmp) / f"q{i:03d}.png", largura=a.largura)
            marca = " <" if abs(x - t) < a.passo / 2 else ""
            imgs.append(rotular(Image.open(p), fmt_tempo(x) + marca, tamanho=max(12, a.largura // 16)))
    w = max(i.width for i in imgs)
    h = max(i.height for i in imgs)
    esp = 4
    cab = 26
    linhas = (len(imgs) + POR_LINHA - 1) // POR_LINHA
    cols = min(POR_LINHA, len(imgs))
    tira = Image.new("RGB", (cols * (w + esp) + esp, cab + linhas * (h + esp) + esp), (24, 24, 24))
    d = ImageDraw.Draw(tira)
    d.text((esp, 5), f"{video.name}  |  centro {fmt_tempo(t)}  |  janela {a.janela} s  passo {a.passo} s", font=fonte(15), fill=(230, 230, 230))
    for i, img in enumerate(imgs):
        tira.paste(img, (esp + (i % POR_LINHA) * (w + esp), cab + esp + (i // POR_LINHA) * (h + esp)))
    tira.save(saida)
    print(f"ok {saida} ({len(imgs)} quadros, {tira.width}x{tira.height})")


if __name__ == "__main__":
    main()
