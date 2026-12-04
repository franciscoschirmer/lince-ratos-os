"""Institucional 15s 16:9 · Pronto Atendimento 24h + Cartão Saúde Piltcher.
Uso: python -I montar.py  (roda da pasta do projeto; gera textos/ e final.mp4)"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
os.chdir(AQUI)
W, H, FPS = 1920, 1080, 30
SKILL_SONS = os.path.abspath(os.path.join(AQUI, "../../../../.claude/skills/edicao-completa/sons"))

NAVY = (13, 19, 30); AZUL = (29, 79, 128); LIMA = (221, 253, 84); CLARO = (237, 236, 234); BRANCO = (255, 255, 255)
F = lambda w, s: ImageFont.truetype(f"fontes/Poppins-{w}.ttf", s)

os.makedirs("textos", exist_ok=True)

def tela():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def sombra_esq(im, larg=1250, alpha=200):
    g = Image.new("L", (W, 1))
    for x in range(W):
        g.putpixel((x, 0), int(alpha * max(0, 1 - x / larg) ** 1.4))
    g = g.resize((W, H))
    camada = Image.new("RGBA", (W, H), NAVY + (0,)); camada.putalpha(g)
    return Image.alpha_composite(im, camada)

def pilula(d, x, y, texto, fonte, fundo=LIMA, cor=NAVY, px=26, py=12):
    l, t, r, b = d.textbbox((0, 0), texto, font=fonte)
    w, h = r - l, b - t
    d.rounded_rectangle([x, y, x + w + 2 * px, y + h + 2 * py], radius=(h + 2 * py) // 2, fill=fundo)
    d.text((x + px - l, y + py - t), texto, font=fonte, fill=cor)
    return x + w + 2 * px

def rodape(d):
    d.text((90, H - 78), "O Pronto-Socorro 24 horas atende exclusivamente adultos em situações clínicas.",
           font=F(400, 26), fill=(255, 255, 255, 230))

# ---------- camadas de texto ----------
# fundo escurecido (estático) + bloco de texto (animado) por cena
def cena_fundo(nome):
    im = sombra_esq(tela())
    d = ImageDraw.Draw(im); rodape(d)
    im.save(f"textos/{nome}-fundo.png")

def cena_texto(nome, rotulo, linhas, destaque=None, y0=330):
    im = tela(); d = ImageDraw.Draw(im)
    pilula(d, 90, y0, rotulo, F(600, 30))
    y = y0 + 100
    for i, ln in enumerate(linhas):
        cor = LIMA if (destaque is not None and i == destaque) else BRANCO
        f = F(700, 112 if i == destaque else 92)
        d.text((86, y), ln, font=f, fill=cor)
        y += (128 if i == destaque else 108)
    # sombra suave pra leitura
    s = im.split()[3].filter(ImageFilter.GaussianBlur(10))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(s.point(lambda v: int(v * 0.45)))
    out = Image.alpha_composite(sh, im)
    out.save(f"textos/{nome}.png")

for n in ["c1", "c2", "c3"]:
    cena_fundo(n)
cena_texto("c1", "HOSPITAL PILTCHER", ["Pronto", "Atendimento 24h"], destaque=1, y0=600)
cena_texto("c2", "PRONTO ATENDIMENTO 24H", ["Todos os dias,", "a qualquer hora."])
cena_texto("c3", "PRONTO ATENDIMENTO 24H", ["Cuidado de verdade,", "quando você precisa."])

# cena 4: painel azul com o cartão numa janela arredondada à direita
FX, FY, FW, FH = 1010, 150, 820, 780
p4 = Image.new("RGBA", (W, H), NAVY + (255,))
d = ImageDraw.Draw(p4)
d.rounded_rectangle([FX - 14, FY - 14, FX + FW + 14, FY + FH + 14], radius=58, fill=LIMA)
mask = Image.new("L", (W, H), 255)
ImageDraw.Draw(mask).rounded_rectangle([FX, FY, FX + FW, FY + FH], radius=46, fill=0)
p4.putalpha(mask)
p4.save("textos/c4-painel.png")
t4 = tela(); d = ImageDraw.Draw(t4)
pilula(d, 110, 250, "CARTÃO SAÚDE PILTCHER", F(600, 30))
y = 360
for ln in ["Consultas, exames", "e cirurgias sem", "pesar no bolso."]:
    d.text((106, y), ln, font=F(700, 80), fill=BRANCO); y += 98
d.text((110, y + 40), "Para você e sua família, sempre que precisar.", font=F(400, 34), fill=(200, 210, 225, 255))
t4.save("textos/c4.png")

# cena 5: cartão final claro
c5 = Image.new("RGBA", (W, H), CLARO + (255,))
logo = Image.open("marca/logo-piltcher.png").convert("RGBA")
lh = 430; logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
c5.alpha_composite(logo, (190, (H - lh) // 2 - 10))
d = ImageDraw.Draw(c5)
d.line([(760, 260), (760, 820)], fill=(29, 79, 128, 90), width=3)
c5.save("textos/c5-fundo.png")
t5 = tela(); d = ImageDraw.Draw(t5)
pilula(d, 850, 250, "CARTÃO SAÚDE PILTCHER", F(600, 30), fundo=NAVY, cor=LIMA)
d.text((848, 345), "Planos a partir de", font=F(500, 64), fill=AZUL)
xr = 848
l, t, r, b = d.textbbox((0, 0), "R$ 30,99", font=F(800, 170))
d.rounded_rectangle([xr - 18, 455, xr + (r - l) + 30, 455 + (b - t) + 70], radius=36, fill=LIMA)
d.text((xr + 6 - l, 490 - t), "R$ 30,99", font=F(800, 170), fill=NAVY)
d.text((850, 730), "Conheça as modalidades do Cartão.", font=F(500, 40), fill=NAVY)
d.text((850, 790), "Pronto Atendimento 24h · @cartaopiltcher", font=F(400, 32), fill=(29, 79, 128, 255))
t5.save("textos/c5.png")

# ---------- vídeo ----------
CENAS = [  # (arquivo, ss, dur, recorte_y em px do vertical 2160x3840)
    ("brutos/hospital/IMG_3546.mov", 0.3, 2.9, 1520),
    ("brutos/hospital/IMG_3532.mov", 0.0, 2.4, 1500),
    ("brutos/hospital/IMG_3517.mov", 0.0, 2.3, 1050),
]
T4 = (9.10, 2.0, 3.0)  # institucional: ss, dur origem, dur final (câmera lenta)
D5 = 4.3
DUR = round(sum(c[2] for c in CENAS) + T4[2] + D5, 3)

args = ["ffmpeg", "-v", "error", "-y"]
filt = []
for i, (arq, ss, dur, cy) in enumerate(CENAS):
    args += ["-ss", str(ss), "-t", str(dur + 0.2), "-i", arq]
    n = int(dur * FPS)
    filt.append(
        f"[{i}:v]fps={FPS},crop=2160:1215:0:{cy},scale=2880:1620,"
        f"zoompan=z='1.0+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
        f"trim=end_frame={n},setpts=N/({FPS}*TB),eq=saturation=1.06:contrast=1.04,setsar=1[v{i}]")
k = len(CENAS)
args += ["-ss", str(T4[0]), "-t", str(T4[1] + 0.1), "-i", "brutos/piltcher-cartao-institucional.mp4"]
n4 = int(T4[2] * FPS)
filt.append(
    f"[{k}:v]crop=1080:860:0:220,setpts=PTS*{T4[2]/T4[1]:.4f},fps={FPS},"
    f"scale=-1:{FH + 60},crop={FW}:{FH},trim=end_frame={n4},setpts=N/({FPS}*TB),setsar=1[card]")
# imagens
imgs = ["c1-fundo", "c1", "c2-fundo", "c2", "c3-fundo", "c3", "c4-painel", "c4", "c5-fundo", "c5"]
base = k + 1
for j, nm in enumerate(imgs):
    args += ["-loop", "1", "-framerate", str(FPS), "-t", str(DUR), "-i", f"textos/{nm}.png"]
I = {nm: base + j for j, nm in enumerate(imgs)}

def anim(src, st, nome, dy=40, d=0.45):
    # entra com fade e sobe dy px
    filt.append(f"[{I[src]}:v]format=rgba,fade=in:st={st}:d={d}:alpha=1[{nome}]")
    return f"y='if(lt(t,{st}),{dy},{dy}*max(0,1-(t-{st})/{d})^2)'"

segs = []
t = 0.0
for i, (_, _, dur, _) in enumerate(CENAS):
    c = f"c{i+1}"
    y = anim(c, 0.25, f"t{i}")
    filt.append(f"[v{i}][{I[c+'-fundo']}:v]overlay=0:0:shortest=1[b{i}];[b{i}][t{i}]overlay=0:{y}:eval=frame:shortest=1,trim=duration={dur},setpts=PTS-STARTPTS[s{i}]")
    segs.append(f"[s{i}]"); t += dur
# cena 4
filt.append(f"color=c=0x0D131E:s={W}x{H}:r={FPS}:d={T4[2]}[bg4]")
filt.append(f"[bg4][card]overlay={FX}:{FY}:shortest=1[c4a]")
filt.append(f"[c4a][{I['c4-painel']}:v]overlay=0:0:shortest=1[c4b]")
y4 = anim("c4", 0.2, "t4")
filt.append(f"[c4b][t4]overlay=0:{y4}:eval=frame:shortest=1,trim=duration={T4[2]},setpts=PTS-STARTPTS[s4]")
segs.append("[s4]")
# cena 5
filt.append(f"[{I['c5-fundo']}:v]trim=duration={D5},setpts=PTS-STARTPTS,format=rgba[c5b]")
y5 = anim("c5", 0.3, "t5", dy=30, d=0.5)
filt.append(f"[c5b][t5]overlay=0:{y5}:eval=frame,trim=duration={D5},setpts=PTS-STARTPTS[s5]")
segs.append("[s5]")
filt.append(f"{''.join(segs)}concat=n={len(segs)}:v=1:a=0,fade=in:st=0:d=0.3,format=yuv420p[vout]")

# áudio: só a trilha institucional (Mixkit "Motivating Mornings", Mixkit Stock Music Free License),
# sem efeito de transição. Do começo: a frase dela fecha em ~14,5s, antes da pausa.
ai = base + len(imgs)
args += ["-i", "musica/mixkit-474.mp3"]
filt.append(f"[{ai}:a]atrim=0:{DUR},asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={DUR-0.9}:d=0.9,"
            f"loudnorm=I=-14:TP=-1.5,aresample=48000[aout]")

graph = ";".join(filt)
open("grafo.txt", "w", encoding="utf-8").write(graph)
saida = sys.argv[1] if len(sys.argv) > 1 else "final.mp4"
args += ["-/filter_complex", "grafo.txt", "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{DUR}", "-movflags", "+faststart", saida]
print(f"duração {DUR:.2f}s")
subprocess.run(args, check=True)
print("ok", saida)
