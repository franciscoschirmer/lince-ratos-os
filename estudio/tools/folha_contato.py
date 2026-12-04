#!/usr/bin/env python
"""Folha de contato: N quadros espalhados pela linha do tempo, numa grade com o tempo de cada um.

Uso:
  python tools/folha_contato.py originais/video.mp4                      # 12 quadros, 4 colunas, 320 px
  python tools/folha_contato.py originais/video.mp4 --n 20 --colunas 5 --largura 240
  python tools/folha_contato.py originais/video.mp4 -o previews/olhada.png

Serve pra ver o vídeo inteiro de uma vez antes de decidir onde cortar. Padrão de saída:
previews/<nome>_folha.png. Imprime o caminho gerado.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, duracao, garantir_pasta
from _quadros import extrair_quadro, fmt_tempo, fonte, rotular


def montar_grade(quadros: list[tuple[float, Path]], colunas: int, titulo: str, largura: int) -> Image.Image:
    imgs = [rotular(Image.open(p), fmt_tempo(t), tamanho=max(12, largura // 18)) for t, p in quadros]
    w = max(i.width for i in imgs)
    h = max(i.height for i in imgs)
    espaco = 6
    cab = 28
    linhas = (len(imgs) + colunas - 1) // colunas
    folha = Image.new("RGB", (colunas * (w + espaco) + espaco, cab + linhas * (h + espaco) + espaco), (24, 24, 24))
    d = ImageDraw.Draw(folha)
    d.text((espaco, 6), titulo, font=fonte(16), fill=(230, 230, 230))
    for i, img in enumerate(imgs):
        x = espaco + (i % colunas) * (w + espaco)
        y = cab + espaco + (i // colunas) * (h + espaco)
        folha.paste(img, (x, y))
    return folha


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--n", type=int, default=12, help="quantos quadros (padrao 12)")
    ap.add_argument("--colunas", type=int, default=4, help="colunas da grade (padrao 4)")
    ap.add_argument("--largura", type=int, default=320, help="largura de cada quadro em px (padrao 320)")
    ap.add_argument("-o", "--saida", help="PNG de saida (padrao previews/<nome>_folha.png)")
    a = ap.parse_args()

    video = Path(a.video)
    if not video.exists():
        sys.exit(f"Não achei {video}")
    if a.n < 1 or a.colunas < 1:
        sys.exit("--n e --colunas precisam ser pelo menos 1")
    dur = duracao(video)
    if dur <= 0:
        sys.exit("Não consegui ler a duração do vídeo")
    saida = Path(a.saida) if a.saida else ESTUDIO / "previews" / f"{video.stem}_folha.png"
    garantir_pasta(saida.parent)

    # centro de cada fatia: evita o quadro 0 (muitas vezes preto) e o último (pode não existir)
    tempos = [dur * (i + 0.5) / a.n for i in range(a.n)]
    with tempfile.TemporaryDirectory() as tmp:
        quadros = []
        for i, t in enumerate(tempos):
            quadros.append((t, extrair_quadro(video, t, Path(tmp) / f"q{i:03d}.png", largura=a.largura)))
        folha = montar_grade(quadros, a.colunas, f"{video.name}  |  {dur:.2f} s  |  {a.n} quadros", a.largura)
        folha.save(saida)
    print(f"ok {saida} ({folha.width}x{folha.height})")


if __name__ == "__main__":
    main()
