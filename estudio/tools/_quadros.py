"""Ajudantes de imagem compartilhados (extrair quadro, fonte, rótulo). Usa ffmpeg e PIL.

Não é uma ferramenta de linha de comando: é importado por extrair.py, folha_contato.py e transicao.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, ffmpeg, rodar


def extrair_quadro(video: str | Path, t: float, destino: str | Path, largura: int | None = None) -> Path:
    """Salva um PNG do quadro em t segundos. Seek exato: -ss antes do -i e decodifica até o quadro certo."""
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg(), "-y", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(video), "-frames:v", "1"]
    if largura:
        cmd += ["-vf", f"scale={int(largura)}:-2"]
    cmd += ["-update", "1", str(destino)]
    rodar(cmd)
    if not destino.exists():
        sys.exit(f"ffmpeg não gerou quadro em {t:.3f}s (o tempo passa do fim do vídeo?)")
    return destino


def fonte(tamanho: int = 16) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    """Fonte TTF da pasta assets/fontes se houver, senão a padrão do PIL (escalável no Pillow 10+)."""
    pasta = ESTUDIO / "assets" / "fontes"
    if pasta.is_dir():
        for f in sorted(pasta.glob("*.ttf")) + sorted(pasta.glob("*.otf")):
            try:
                return ImageFont.truetype(str(f), tamanho)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=tamanho)
    except TypeError:  # Pillow antigo não aceita tamanho
        return ImageFont.load_default()


def rotular(img: Image.Image, texto: str, tamanho: int = 16) -> Image.Image:
    """Escreve um rótulo no canto superior esquerdo, com fundo escuro pra ler em qualquer imagem."""
    img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    f = fonte(tamanho)
    l, t, r, b = d.textbbox((0, 0), texto, font=f)
    pad = 4
    d.rectangle([2, 2, 2 + (r - l) + 2 * pad, 2 + (b - t) + 2 * pad], fill=(0, 0, 0))
    d.text((2 + pad - l, 2 + pad - t), texto, font=f, fill=(255, 255, 80))
    return img


def fmt_tempo(seg: float) -> str:
    """12.345 -> 00:12.345 (mm:ss.mmm; com horas quando passa de 1 h)."""
    seg = max(0.0, seg)
    h = int(seg // 3600)
    m = int((seg % 3600) // 60)
    s = seg % 60
    if h:
        return f"{h:d}:{m:02d}:{s:06.3f}"
    return f"{m:02d}:{s:06.3f}"
