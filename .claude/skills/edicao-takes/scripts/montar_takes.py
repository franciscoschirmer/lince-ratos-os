"""Monta um vídeo de fala por baixo + takes por cima a partir de um plano.json.

uso: python montar_takes.py <pasta>/plano.json [--rascunho]

O plano (todos os tempos em segundos; "ini"/"fim" são do vídeo final, "src" é do arquivo bruto):
{
  "saida": "F3-v1.mp4", "brutos": "C:/.../luis-henrique-core", "fontes": "../fontes", "sons": "<skill>/sons",
  "fala": {"arquivo": "PALESTRA.mov", "stream": 1, "ini": 1.4,
           "trechos": [[2453.06, 2455.38], {"silencio": 0.45}, ...]},
  "clipes": [{"arquivo": "A001_..._C716.mov", "src": 2.0, "ini": 1.4, "fim": 4.9,
              "cor": "pb|palco", "zoom": [1.0, 1.06], "punch": 0.12, "flash": true, "vel": 1.0,
              "fade_out": 0.3}],
  "cartela": {"ini": 15.95, "fim": 18.45, "linhas": [...]},
  "legendas": [{"ini": 1.4, "fim": 2.4, "txt": "Está tendo um {mercado}"}],   # {..} = dourado
  "numeros": [{"ini": 10.65, "fim": 11.9, "txt": "+95%"}],
  "sfx": [{"som": "impacto", "t": 1.4, "db": -4}],
  "trilha": {"arquivo": "trilha.wav", "db": -16},
  "ambiente": [{"arquivo": "A001_..._C678.mov", "stream": 1, "src": 0, "ini": 0, "fim": 1.4, "db": -14}],
  "id": {"dourado": "C9A96E", "leg_fonte": "Outfit SemiBold", "leg_px": 64, "leg_y": 1380,
         "num_fonte": "Outfit ExtraBold", "num_px": 300, "num_y": 820}
}
"""
import json, os, subprocess, sys

W, H, FPS = 1080, 1920, 30


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")
    if r.returncode != 0:
        print(" ".join(map(str, cmd))[:2000])
        print(r.stderr[-3000:])
        sys.exit(1)


def bgr(hexrgb):
    h = hexrgb.lstrip("#")
    return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&".upper()


def ts(s):
    s = max(0.0, s)
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"


def render_clip(c, brutos, out, crf):
    dur = c["fim"] - c["ini"]
    vel = c.get("vel", 1.0)          # >1 = mais lento
    z0, z1 = c.get("zoom", [1.0, 1.05])
    punch = c.get("punch", 0.0)
    Z = f"({z0}+({z1}-{z0})*t/{dur}+{punch}*exp(-t*9))"
    grade = {
        "pb": "hue=s=0,eq=contrast=1.18:brightness=-0.03:gamma=0.95",
        "palco": "eq=contrast=1.06:saturation=1.02:gamma=0.98",
        "neutro": "null",
    }[c.get("cor", "palco")]
    vf = [f"setpts=PTS*{vel}" if vel != 1 else "null", f"fps={FPS}",
          f"scale=w='trunc({W}*{Z}/2)*2':h='trunc({H}*{Z}/2)*2':eval=frame:flags=bicubic",
          f"crop={W}:{H}", grade, "setsar=1"]
    if c.get("flash"):
        vf.append("fade=t=in:st=0:d=0.2:color=white")
    if c.get("fade_out"):
        vf.append(f"fade=t=out:st={dur - c['fade_out']:.3f}:d={c['fade_out']}")
    src_len = dur / vel + 0.2
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["src"]), "-t", f"{src_len:.3f}",
         "-i", os.path.join(brutos, c["arquivo"]), "-an", "-vf", ",".join(vf),
         "-t", f"{dur:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", str(crf),
         "-pix_fmt", "yuv420p", out])


def escrever_ass(p, path):
    i = p.get("id", {})
    gold = bgr(i.get("dourado", "C9A96E"))
    lf, lpx, ly = i.get("leg_fonte", "Outfit SemiBold"), i.get("leg_px", 64), i.get("leg_y", 1380)
    nf, npx, ny = i.get("num_fonte", "Outfit ExtraBold"), i.get("num_px", 300), i.get("num_y", 820)
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         f"Style: Leg,{lf},{lpx},&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0.5,0,1,0,3,5,80,80,0,1",
         f"Style: Num,{nf},{npx},&H00{gold[2:-1]},&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,-4,0,1,0,6,5,0,0,0,1",
         "Style: Card,Outfit ExtraBold,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,0,5,0,0,0,1",
         # legenda dupla: secundária (frase, sans) embaixo-esquerda do bloco; primária (palavra-chave, caixa alta)
         f"Style: Sec,{i.get('sec_fonte', 'Nunito Sans SemiBold')},{i.get('sec_px', 60)},&H00FFFFFF,&H00FFFFFF,&H70000000,&H50000000,0,0,0,0,100,100,0.5,0,1,2.5,3,2,60,60,0,1",
         f"Style: Pri,{i.get('pri_fonte', 'Outfit ExtraBold')},{i.get('pri_px', 116)},&H00FFFFFF,&H00FFFFFF,&H78000000,&H50000000,0,0,0,0,100,100,1,0,1,3,4,8,50,50,0,1",
         # número vazado (só contorno)
         f"Style: Vaz,{nf},{i.get('vaz_px', 380)},&HFFFFFFFF,&HFFFFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,100,100,-6,0,1,{i.get('vaz_borda', 4)},0,5,0,0,0,1",
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    def revela(palavras, t0, ouro=False):
        # cada palavra entra no seu tempo (alpha 100% -> 0 em 120 ms); o layout já nasce completo
        s = ""
        for txt, t in palavras:
            ms = max(0, int((t - t0) * 1000))
            cor = "\\c" + gold if ouro else ""
            s += f"{{\\alpha&HFF&{cor}\\t({ms},{ms + 120},\\alpha&H00&)}}{txt} "
        return s.strip()

    sy, py = i.get("sec_y", 1255), i.get("pri_y", 1268)
    for b in p.get("blocos", []):
        sec, pri = b.get("sec", []), b.get("pri", [])
        fim = b["fim"]
        if sec:
            t0 = sec[0][1]
            L.append(f"Dialogue: 1,{ts(t0)},{ts(fim)},Sec,,0,0,0,,{{\\pos({W//2},{sy})\\fad(0,90)}}{revela(sec, t0)}")
        if pri:
            t0 = pri[0][1]
            # a palavra "/" na lista é quebra de linha
            linhas = " ".join(w for w, _ in pri).split(" / ")
            maior = max(len(x.strip()) for x in linhas)
            px = min(i.get("pri_px", 116), int(960 / (maior * 0.66)))
            txt = ""
            for w, t in pri:
                if w == "/":
                    txt = txt.rstrip() + "\\N"; continue
                ms = max(0, int((t - t0) * 1000))
                cor = "\\c" + gold if b.get("ouro") else ""
                txt += f"{{\\alpha&HFF&{cor}\\t({ms},{ms + 100},\\alpha&H00&)}}{w} "
            pop = f"\\fs{px}\\fscx118\\fscy118\\t(0,170,\\fscx100\\fscy100)"
            L.append(f"Dialogue: 2,{ts(t0)},{ts(fim)},Pri,,0,0,0,,{{\\pos({W//2},{py}){pop}\\fad(0,90)}}{txt.strip()}")
    for v in p.get("vazados", []):
        y = v.get("y", 440)
        L.append(f"Dialogue: 3,{ts(v['ini'])},{ts(v['fim'])},Vaz,,0,0,0,,{{\\move({W//2},{y + 25},{W//2},{y - 15})\\fscx114\\fscy114\\t(0,260,\\fscx100\\fscy100)\\fad(60,200)}}{v['txt']}")

    for l in p.get("legendas", []):
        t = l["txt"]
        # {palavra} -> dourado
        out, k = "", 0
        while k < len(t):
            if t[k] == "{":
                j = t.index("}", k)
                out += "{\\c" + gold + "}" + t[k + 1:j] + "{\\c&HFFFFFF&}"
                k = j + 1
            else:
                out += t[k]; k += 1
        L.append(f"Dialogue: 1,{ts(l['ini'])},{ts(l['fim'])},Leg,,0,0,0,,{{\\pos({W//2},{ly})\\fad(90,70)}}{out}")
    for nmb in p.get("numeros", []):
        # glow por baixo + número com "pop" de escala
        base = f"\\pos({W//2},{ny})\\fad(0,180)"
        L.append(f"Dialogue: 2,{ts(nmb['ini'])},{ts(nmb['fim'])},Num,,0,0,0,,{{{base}\\blur18\\alpha&H90&\\fscx135\\fscy135\\t(0,220,\\fscx102\\fscy102)}}{nmb['txt']}")
        L.append(f"Dialogue: 3,{ts(nmb['ini'])},{ts(nmb['fim'])},Num,,0,0,0,,{{{base}\\fscx135\\fscy135\\t(0,220,\\fscx100\\fscy100)}}{nmb['txt']}")
    c = p.get("cartela")
    if c:
        a, b = c["ini"], c["fim"]
        for ln in c["linhas"]:
            st = a + ln.get("atraso", 0)
            cor = gold if ln.get("dourado") else bgr(ln.get("cor", "FFFFFF"))
            if ln.get("linha"):  # filete
                L.append(f"Dialogue: 4,{ts(st)},{ts(b)},Card,,0,0,0,,{{\\pos({W//2},{ln['y']})\\c{gold}\\fad(260,0)\\p1}}m -{ln['linha']} 0 l {ln['linha']} 0 l {ln['linha']} 2 l -{ln['linha']} 2{{\\p0}}")
            else:
                tags = f"\\pos({W//2},{ln['y']})\\fn{ln['fonte']}\\fs{ln['px']}\\fsp{ln.get('esp', 0)}\\c{cor}\\fad(260,0)"
                L.append(f"Dialogue: 4,{ts(st)},{ts(b)},Card,,0,0,0,,{{{tags}}}{ln['txt']}")
    with open(path, "w", encoding="utf8") as f:
        f.write("\n".join(L) + "\n")


def main():
    plano = sys.argv[1]
    rascunho = "--rascunho" in sys.argv
    pasta = os.path.dirname(os.path.abspath(plano))
    p = json.load(open(plano, encoding="utf8"))
    brutos = p["brutos"]
    tmp = os.path.join(pasta, "_tmp"); os.makedirs(tmp, exist_ok=True)
    crf = 26 if rascunho else 15
    total = p["cartela"]["fim"] if p.get("cartela") else max(c["fim"] for c in p["clipes"])

    # 1. clipes
    segs = []
    for k, c in enumerate(sorted(p["clipes"], key=lambda c: c["ini"])):
        o = os.path.join(tmp, f"c{k:02d}.mp4"); render_clip(c, brutos, o, crf); segs.append(o)
        print("clipe", k, c["arquivo"], f"{c['ini']:.2f}-{c['fim']:.2f}")
    if p.get("cartela"):
        cd = p["cartela"]["fim"] - p["cartela"]["ini"]
        o = os.path.join(tmp, "cartela.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x050507:s={W}x{H}:r={FPS}:d={cd}",
             "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-pix_fmt", "yuv420p", o])
        segs.append(o)
    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w", encoding="utf8") as f:
        f.writelines(f"file '{s.replace(os.sep, '/')}'\n" for s in segs)
    base = os.path.join(tmp, "base.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", base])

    # 2. legenda / números / cartela em ASS
    ass = os.path.join(tmp, "texto.ass"); escrever_ass(p, ass)

    # 3. áudio
    ins, fc, mix = [], [], []
    def add_in(args):
        ins.extend(args); return len([x for x in ins if x == "-i"]) - 1
    fl = p["fala"]
    voz_pronta = os.path.join(pasta, "voz.wav")  # gerada pelo preparar_fala.py (já tratada)
    if os.path.exists(voz_pronta):
        vi0 = add_in(["-i", voz_pronta])
        fc.append(f"[{vi0}:a]aformat=sample_rates=48000:channel_layouts=mono,adelay={int(fl['ini']*1000)}:all=1,"
                  f"apad=whole_dur={total},asplit=2[voz][voz_sc]")
    else:  # sem voz.wav: corta e trata aqui mesmo (tratamento leve)
        fi = add_in(["-i", os.path.join(brutos, fl["arquivo"])])
        partes = []
        for k, tr in enumerate(fl["trechos"]):
            if isinstance(tr, dict):
                fc.append(f"aevalsrc=0:c=mono:s=48000:d={tr['silencio']}[fs{k}]")
            else:
                fc.append(f"[{fi}:{fl.get('stream', 1)}]atrim={tr[0]}:{tr[1]},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=mono,afade=t=in:d=0.012,afade=t=out:st={tr[1]-tr[0]-0.015:.3f}:d=0.015[fs{k}]")
            partes.append(f"[fs{k}]")
        fc.append("".join(partes) + f"concat=n={len(partes)}:v=0:a=1,highpass=f=90,afftdn=nf=-30,"
                  "equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,"
                  f"acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,adelay={int(fl['ini']*1000)}:all=1,"
                  f"apad=whole_dur={total},asplit=2[voz][voz_sc]")
    mix.append("[voz]")
    tr = p.get("trilha")
    if tr:
        ti = add_in(["-i", os.path.join(pasta, tr["arquivo"])])
        fc.append(f"[{ti}:a]aformat=sample_rates=48000:channel_layouts=mono,volume={tr.get('db', -16)}dB[tr0]")
        fc.append("[tr0][voz_sc]sidechaincompress=threshold=0.02:ratio=5:attack=20:release=300[trd]")
        mix.append("[trd]")
    else:
        fc.append("[voz_sc]anullsink")
    for k, s in enumerate(p.get("sfx", [])):
        si = add_in(["-i", os.path.join(p["sons"], s["som"] + ".wav")])
        fc.append(f"[{si}:a]aformat=sample_rates=48000:channel_layouts=mono,volume={s.get('db', -6)}dB,adelay={int(s['t']*1000)}:all=1[sx{k}]")
        mix.append(f"[sx{k}]")
    for k, a in enumerate(p.get("ambiente", [])):
        ai = add_in(["-ss", str(a["src"]), "-i", os.path.join(brutos, a["arquivo"])])
        d = a["fim"] - a["ini"]
        fc.append(f"[{ai}:{a.get('stream', 1)}]atrim=0:{d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=mono,"
                  f"afade=t=out:st={max(0, d-0.25):.3f}:d=0.25,volume={a.get('db', -14)}dB,adelay={int(a['ini']*1000)}:all=1[am{k}]")
        mix.append(f"[am{k}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:{total}[aout]")

    # 4. final
    fontes = os.path.normpath(os.path.join(pasta, p["fontes"])).replace("\\", "/").replace(":", "\\:")
    ass_e = ass.replace("\\", "/").replace(":", "\\:")
    vi = add_in(["-i", base])
    cur = f"[{vi}:v]"
    wcfg = p.get("widgets")
    if wcfg:
        # cards de vidro: o fundo do card é o próprio vídeo desfocado, recortado na forma do card
        wj = json.load(open(os.path.join(pasta, wcfg), encoding="utf8"))
        cards = wj["cards"]
        fc.append(f"{cur}split={len(cards) + 1}" + "".join(f"[g{k}]" for k in range(len(cards))) + "[wb]")
        cur = "[wb]"
        for k, c in enumerate(cards):
            pi = add_in(["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", os.path.join(pasta, c["id"] + ".png")])
            mi = add_in(["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", os.path.join(pasta, c["id"] + "-mask.png")])
            a, b = c["ini"], c["fim"]
            ph = 1.7 * k
            Y = f"({c['y']}+42*exp(-max(t-{a}\\,0)*9)+6*sin(2*PI*t/3.2+{ph}))"
            X = str(c["x"])
            fade = f"fade=t=in:st={a}:d=0.28:alpha=1,fade=t=out:st={b - 0.22:.3f}:d=0.22:alpha=1"
            fc.append(f"[g{k}]format=rgba,crop={c['w']}:{c['h']}:{X}:'{Y}',boxblur=22:2,eq=brightness=-0.06:saturation=0.85,format=rgba[gb{k}]")
            fc.append(f"[{mi}:v]format=gray,setsar=1[gm{k}]")
            fc.append(f"[gb{k}][gm{k}]alphamerge,{fade}[gv{k}]")
            fc.append(f"[{pi}:v]format=rgba,setsar=1,{fade}[gp{k}]")
            en = f"enable='between(t,{a},{b})'"
            fc.append(f"{cur}[gv{k}]overlay=x={X}:y='{Y}':{en}[go{k}]")
            fc.append(f"[go{k}][gp{k}]overlay=x={X}:y='{Y}':{en}[gw{k}]")
            cur = f"[gw{k}]"
    vchain = (f"{cur}noise=alls=5:allf=t,vignette=angle=PI/5:eval=init,"
              f"subtitles=filename='{ass_e}':fontsdir='{fontes}',format=yuv420p[vout]")
    fc.append(vchain)
    saida = os.path.join(pasta, p["saida"] if not rascunho else p["saida"].replace(".mp4", "-rascunho.mp4"))
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
         "-t", f"{total:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "slow" if not rascunho else "fast",
         "-crf", str(17 if not rascunho else 24), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", saida])
    print("ok", saida)


if __name__ == "__main__":
    main()
