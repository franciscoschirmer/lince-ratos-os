"""Legenda em PT no estilo da original: 1 a 3 palavras por vez, branca, bold, centralizada
numa faixa fixa, só nos planos de câmera (nunca sobre gravação de tela).

Uso: legendar.py palavras-pt.json legendas.ass --permitir "a-b,c-d" [--destaque Exato.] [--y 1372]
"""
import argparse, json, re

ap = argparse.ArgumentParser()
ap.add_argument("palavras"); ap.add_argument("saida")
ap.add_argument("--permitir", required=True)
ap.add_argument("--destaque", nargs="*", default=[])
ap.add_argument("--y", type=int, default=1372)
ap.add_argument("--fonte", default="Helvetica")
ap.add_argument("--tamanho", type=int, default=62)
ap.add_argument("--max-palavras", type=int, default=3)
ap.add_argument("--max-chars", type=int, default=18)
a = ap.parse_args()
janelas = [tuple(float(v) for v in j.split("-")) for j in a.permitir.split(",")]
P = json.load(open(a.palavras, encoding="utf-8"))

# 1) agrupa em cues
cues = []; atual = []
def fecha():
    global atual
    if atual:
        cues.append(atual); atual = []
for w in P:
    txt = w["txt"].strip()
    if not txt:
        continue
    if atual and (w["bloco"] != atual[-1]["bloco"] or w["ini"] - atual[-1]["fim"] > 0.7):
        fecha()
    if atual and (len(atual) >= a.max_palavras or len(" ".join(x["txt"] for x in atual) + " " + txt) > a.max_chars):
        fecha()
    atual.append(w)
    if re.search(r"[.!?:,;]$", txt):
        fecha()
fecha()

# 2) tempos: cada cue vai até a próxima (se perto) ou até a última palavra + 0.25
eventos = []
for i, c in enumerate(cues):
    ini = c[0]["ini"]
    fim = c[-1]["fim"] + 0.25
    if i + 1 < len(cues):
        fim = min(fim if cues[i + 1][0]["ini"] - c[-1]["fim"] > 0.6 else cues[i + 1][0]["ini"], cues[i + 1][0]["ini"])
    # recorta pelas janelas permitidas
    for ja, jb in janelas:
        s, e = max(ini, ja), min(fim, jb)
        if e - s > 0.08:
            eventos.append((s, e, c))

def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def texto(c):
    partes = []
    for w in c:
        t = w["txt"]
        if t.rstrip(".,!?").lower() in {d.rstrip(".,!?").lower() for d in a.destaque}:
            partes.append("{\\c&H20E5F3&}" + t + "{\\c&HFFFFFF&}")
        else:
            partes.append(t)
    return " ".join(partes)

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Legenda,{a.fonte},{a.tamanho},&H00FFFFFF,&H00FFFFFF,&H70000000,&H70000000,-1,0,0,0,100,100,-1,0,1,2.5,1.5,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for s, e, c in eventos:
    ass += f"Dialogue: 0,{ts(s)},{ts(e)},Legenda,,0,0,0,,{{\\an5\\pos(540,{a.y})\\blur3}}{texto(c)}\n"
open(a.saida, "w", encoding="utf-8-sig").write(ass)
print(f"{len(cues)} cues, {len(eventos)} eventos -> {a.saida}")
