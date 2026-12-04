"""Card de título em PT no mesmo estilo do original (duas caixas amarelas, texto preto bold).
As caixas usam os retângulos medidos no original, pra cobrir o card em inglês por inteiro.
Saída: PNG 1080x1920 RGBA."""
import sys
from PIL import Image, ImageDraw, ImageFont

saida = sys.argv[1]
import os
FONTE = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts\Helvetica-Bold.ttf")
AMARELO = (243, 229, 32, 255)
PRETO = (16, 16, 16, 255)
# (texto, caixa x0,y0,x1,y1) medidas do original: linha 1 e linha 2
LINHAS = [("Instagram lança", (82, 899, 1004, 1031)),
          ("vídeo longo", (168, 1031, 905, 1165))]

img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
fonte = ImageFont.truetype(FONTE, 100)
for txt, (x0, y0, x1, y1) in LINHAS:
    d.rectangle((x0, y0, x1, y1), fill=AMARELO)
    bb = d.textbbox((0, 0), txt, font=fonte)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    # centraliza pela altura das maiúsculas (ignora descendente) pra ficar como o original
    bb_caps = d.textbbox((0, 0), "I", font=fonte)
    caps = bb_caps[3] - bb_caps[1]
    d.text((cx - tw / 2 - bb[0], cy - caps / 2 - bb_caps[1]), txt, font=fonte, fill=PRETO)
img.save(saida)
print(saida)
