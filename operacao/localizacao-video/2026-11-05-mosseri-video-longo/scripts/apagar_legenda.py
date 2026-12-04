"""Apaga legenda queimada que muda palavra a palavra (texto branco, centralizado, numa faixa fixa).

Diferente do apagar_texto.py da casa (texto parado, máscara pela mediana), aqui a máscara é por
frame: dentro da faixa, pega os componentes brancos do tamanho de letra, exige que o conjunto
esteja centralizado como uma linha de legenda, dilata pra cobrir a sombra e preenche com inpainting.
Só mexe nos frames dentro das janelas permitidas (planos de câmera) e perto de fala.

Uso: apagar_legenda.py <entrada> <saida> --faixa y0,y1 --permitir "a-b,c-d" --palavras transcricao.json
     [--branco 235] [--dilatar 7] [--raio 6] [--debug pasta]
"""
import argparse, json, os, subprocess, sys
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument("entrada"); ap.add_argument("saida")
ap.add_argument("--faixa", default="1290,1460")
ap.add_argument("--permitir", required=True, help="janelas em segundos: a-b,c-d")
ap.add_argument("--palavras", required=True)
ap.add_argument("--margem-fala", type=float, default=0.35)
ap.add_argument("--branco", type=int, default=235)
ap.add_argument("--dilatar", type=int, default=7)
ap.add_argument("--raio", type=int, default=6)
ap.add_argument("--centro-tol", type=int, default=70)
ap.add_argument("--debug", default=None, help="pasta pra salvar recortes antes/depois de amostra")
a = ap.parse_args()
y0, y1 = (int(v) for v in a.faixa.split(","))
janelas = [tuple(float(v) for v in j.split("-")) for j in a.permitir.split(",")]
pal = json.load(open(a.palavras, encoding="utf-8"))["palavras"]
fala = np.array([[w["ini"], w["fim"]] for w in pal])

info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                       "stream=width,height,r_frame_rate", "-of", "csv=p=0", a.entrada],
                      capture_output=True, text=True, check=True).stdout.strip().split(",")
W, H, fps_txt = int(info[0]), int(info[1]), info[2]
num, den = (int(v) for v in fps_txt.split("/")); fps = num / den
TAM = W * H * 3
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * a.dilatar + 1, 2 * a.dilatar + 1))
if a.debug:
    os.makedirs(a.debug, exist_ok=True)


def permitido(t):
    if not any(i <= t <= f for i, f in janelas):
        return False
    return bool(((fala[:, 0] - a.margem_fala <= t) & (fala[:, 1] + a.margem_fala >= t)).any())


def mascara(sub):
    # letra branca ou amarela (a legenda original destaca palavras em amarelo); sub é BGR
    branco = sub.min(axis=2) >= a.branco
    amarelo = (sub[:, :, 2] >= 225) & (sub[:, :, 1] >= 205) & (sub[:, :, 0] <= 120)
    branco = (branco | amarelo).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(branco, 8)
    keep = []
    for k in range(1, n):
        x, y, w, h, area = st[k]
        if 5 <= h <= 95 and w <= 300 and 15 <= area <= 14000:
            keep.append(k)
    if not keep:
        return None
    m = np.isin(lab, keep).astype(np.uint8) * 255
    ys, xs = np.where(m > 0)
    cx = (xs.min() + xs.max()) / 2
    if abs(cx - W / 2) > a.centro_tol or (ys.max() - ys.min()) > 115 or (xs.max() - xs.min()) > 820:
        return None
    return cv2.dilate(m, kernel)


dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.entrada, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", fps_txt, "-i", "-", "-i", a.entrada, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                        "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", a.saida],
                       stdin=subprocess.PIPE)
n = apagados = 0
while True:
    buf = dec.stdout.read(TAM)
    if len(buf) < TAM:
        break
    t = n / fps
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    if permitido(t):
        sub = f[y0:y1]
        m = mascara(sub)
        if m is not None:
            f = f.copy()
            novo = cv2.inpaint(sub, m, a.raio, cv2.INPAINT_TELEA)
            if a.debug and apagados % 40 == 0:
                cv2.imwrite(f"{a.debug}/{n:05d}_{t:06.2f}.jpg", np.vstack([sub, novo]))
            f[y0:y1] = novo
            apagados += 1
    enc.stdin.write(f.tobytes())
    n += 1
    if n % 400 == 0:
        print(f"  {n} frames, {apagados} com legenda apagada", file=sys.stderr)
enc.stdin.close(); dec.stdout.close(); dec.wait(); enc.wait()
if enc.returncode:
    sys.exit(f"ffmpeg saiu com {enc.returncode}")
print(f"{n} frames, {apagados} apagados -> {a.saida}", file=sys.stderr)
