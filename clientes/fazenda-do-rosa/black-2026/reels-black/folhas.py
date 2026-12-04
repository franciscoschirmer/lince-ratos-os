"""Folha de contato de cada take de uma pasta (pra escolher trechos sem assistir tudo).

Uso: python folhas.py takes/familia [--tiles 4x3] [--juntar 3]
Gera <pasta>/folhas/<nome>.jpg (grade com timecode) e, com --juntar N, imagens _grupoNN.jpg com N folhas
lado a lado pra olhar de uma vez. Imprime duração, resolução e fps de cada arquivo.
"""
import argparse, glob, os, subprocess, json
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("pasta"); ap.add_argument("--tiles", default="4x3")
ap.add_argument("--juntar", type=int, default=3); ap.add_argument("--largura", type=int, default=1400)
a = ap.parse_args()
cols, rows = map(int, a.tiles.split("x")); n = cols * rows
out = os.path.join(a.pasta, "folhas"); os.makedirs(out, exist_ok=True)
arqs = sorted(f for f in glob.glob(os.path.join(a.pasta, "*")) if os.path.splitext(f)[1].lower() in (".mov", ".mp4", ".m4v"))
folhas = []
for f in arqs:
    nome = os.path.splitext(os.path.basename(f))[0]
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,side_data_list:format=duration", "-of", "json", f],
                                  capture_output=True, text=True).stdout)
    st = p["streams"][0]; dur = float(p["format"]["duration"])
    rot = next((sd.get("rotation") for sd in st.get("side_data_list", []) if "rotation" in sd), 0)
    fps = eval(st["r_frame_rate"]) if "/" in st["r_frame_rate"] else float(st["r_frame_rate"])
    passo = max(dur / n, 0.05)
    print(f"{nome}: {dur:.1f} s · {st['width']}x{st['height']} rot {rot} · {fps:.0f} fps · quadro k da folha = {passo:.2f} s * k")
    dest = os.path.join(out, nome + ".jpg")
    if not os.path.exists(dest):
        # sem drawtext (fontconfig não acha fonte nesta máquina): o tempo do quadro k é passo * k
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"fps=1/{passo:.4f},scale=300:-2,tile={cols}x{rows}",
                        "-frames:v", "1", "-q:v", "4", dest], check=False)
    if os.path.exists(dest): folhas.append((nome, dest, dur))
if a.juntar > 1:
    for g in range(0, len(folhas), a.juntar):
        grupo = folhas[g:g + a.juntar]; ims = [Image.open(d) for _, d, _ in grupo]
        w = a.largura // a.juntar; th = [im.resize((w, int(im.height * w / im.width))) for im in ims]
        h = max(t.height for t in th); sheet = Image.new("RGB", (w * len(th), h + 28), (20, 20, 20))
        from PIL import ImageDraw
        d = ImageDraw.Draw(sheet)
        for i, (t, (nome, _, dur)) in enumerate(zip(th, grupo)):
            sheet.paste(t, (i * w, 28)); d.text((i * w + 6, 6), f"{nome} · {dur:.1f}s", fill=(255, 255, 255))
        sheet.save(os.path.join(out, f"_grupo{g // a.juntar + 1:02d}.jpg"), quality=82)
        print("grupo", g // a.juntar + 1, [nome for nome, _, _ in grupo])
