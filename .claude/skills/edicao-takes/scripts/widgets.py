"""Desenha os widgets flutuantes (cards de vidro escuro) em PNG transparente.

uso: python widgets.py <pasta>/widgets.json

widgets.json: {"fontes": "<pasta das fontes>", "dourado": "C9A96E", "cards": [
   {"id": "w1", "tipo": "rotulo", "rotulo": "Consultório", "texto": "Saúde sexual\\nmasculina",
    "x": 40, "y": 300, "ini": 4.9, "fim": 10.4},
   {"id": "w2", "tipo": "check", "texto": "Observar procedimentos", ...},
   {"id": "w3", "tipo": "perfil", "nome": "Dr. Luis Henrique Nunes", "sub": "acesso direto", "foto": "avatar.jpg"},
   {"id": "w4", "tipo": "data", "rotulo": "Aula ao vivo", "grande": "07", "sub": "dezembro · 20h"},
   {"id": "w5", "tipo": "chips", "itens": ["Prática", "Treinamento"]},
   {"id": "w6", "tipo": "selo", "texto": "Workshop Potência Médica"},
   {"id": "w7", "tipo": "grande", "grande": "?", "texto": "Um caso que você\\nainda não domina"}]}

Gera <id>.png (o card) e <id>-mask.png (a forma, pro vidro desfocado) e grava w/h de volta
no widgets.json. O montar_takes.py lê esse arquivo pela chave "widgets" do plano.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2  # desenha em 2x e reduz (borda lisa)


def F(fontes, nome, px):
    return ImageFont.truetype(os.path.join(fontes, nome), px * S)


def hexrgb(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def medir(d, txt, fonte):
    b = d.multiline_textbbox((0, 0), txt, font=fonte, spacing=6 * S)
    return b[2] - b[0], b[3] - b[1], b[1]


def base(w, h, r=30):
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=(12, 11, 16, 150),
                        outline=(255, 255, 255, 58), width=2 * S)
    # brilho de vidro no topo
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle((2 * S, 2 * S, w * S - 3 * S, int(h * S * 0.45)), r * S, fill=(255, 255, 255, 16))
    img = Image.alpha_composite(img, hl)
    mask = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=255)
    return img, mask


def salvar(img, mask, pasta, cid, esc=1.0):
    w, h = int(img.size[0] / S * esc), int(img.size[1] / S * esc)
    img.resize((w, h), Image.LANCZOS).save(os.path.join(pasta, f"{cid}.png"))
    mask.resize((w, h), Image.LANCZOS).save(os.path.join(pasta, f"{cid}-mask.png"))
    return w, h


def check(d, x, y, r, ouro):
    d.ellipse((x, y, x + 2 * r, y + 2 * r), fill=ouro)
    d.line([(x + r * 0.55, y + r * 1.05), (x + r * 0.9, y + r * 1.4), (x + r * 1.5, y + r * 0.65)],
           fill=(14, 12, 10, 255), width=int(r * 0.28), joint="curve")


def main():
    cfg_path = sys.argv[1]
    pasta = os.path.dirname(os.path.abspath(cfg_path))
    cfg = json.load(open(cfg_path, encoding="utf8"))
    fontes = os.path.normpath(os.path.join(pasta, cfg["fontes"]))
    ouro = hexrgb(cfg.get("dourado", "C9A96E"))
    branco, cinza = (255, 255, 255, 255), (200, 196, 190, 255)
    tmp = Image.new("RGBA", (10, 10)); dm = ImageDraw.Draw(tmp)
    P = 26  # padding
    for c in cfg["cards"]:
        t = c["tipo"]
        if t == "rotulo":
            fr, ft = F(fontes, "NunitoSans-SemiBold.ttf", 22), F(fontes, "Outfit-ExtraBold.ttf", c.get("px", 44))
            tw, th, _ = medir(dm, c["texto"], ft)
            w = max(tw // S, 200) + 2 * P + 4; h = th // S + 2 * P + 44
            img, mask = base(w, h); d = ImageDraw.Draw(img)
            d.ellipse((P * S, (P + 7) * S, (P + 12) * S, (P + 19) * S), fill=ouro)
            d.text(((P + 22) * S, P * S), c["rotulo"].upper(), font=fr, fill=cinza)
            d.multiline_text((P * S, (P + 40) * S), c["texto"], font=ft, fill=branco, spacing=6 * S)
        elif t == "check":
            ft = F(fontes, "Outfit-SemiBold.ttf", c.get("px", 34))
            tw, th, oy = medir(dm, c["texto"], ft)
            h = 88; w = tw // S + 2 * P + 62
            img, mask = base(w, h, 26); d = ImageDraw.Draw(img)
            check(d, P * S, (h // 2 - 20) * S, 20 * S, ouro)
            d.text(((P + 58) * S, (h * S - th) // 2 - oy), c["texto"], font=ft, fill=branco)
        elif t == "perfil":
            fn, fs = F(fontes, "Outfit-SemiBold.ttf", 32), F(fontes, "NunitoSans-Regular.ttf", 24)
            nw, _, _ = medir(dm, c["nome"], fn)
            h = 112; av = 72; w = nw // S + 2 * P + av + 20
            img, mask = base(w, h, 56); d = ImageDraw.Draw(img)
            foto = Image.open(os.path.join(pasta, c["foto"])).convert("RGBA").resize((av * S, av * S), Image.LANCZOS)
            m = Image.new("L", foto.size, 0); ImageDraw.Draw(m).ellipse((0, 0, av * S - 1, av * S - 1), fill=255)
            img.paste(foto, (20 * S, (h - av) // 2 * S), m)
            d.ellipse((20 * S, (h - av) // 2 * S, (20 + av) * S, ((h - av) // 2 + av) * S), outline=ouro, width=3 * S)
            x0 = (20 + av + 18) * S
            d.text((x0, 26 * S), c["nome"], font=fn, fill=branco)
            d.ellipse((x0, 72 * S, x0 + 12 * S, 84 * S), fill=(88, 200, 120, 255))
            d.text((x0 + 20 * S, 64 * S), c["sub"], font=fs, fill=cinza)
        elif t == "data":
            fr, fg, fs = F(fontes, "NunitoSans-SemiBold.ttf", 22), F(fontes, "Outfit-ExtraBold.ttf", 132), F(fontes, "NunitoSans-SemiBold.ttf", 26)
            w, h = 300, 300
            img, mask = base(w, h, 34); d = ImageDraw.Draw(img)
            d.text((P * S, P * S), c["rotulo"].upper(), font=fr, fill=cinza)
            d.text((P * S - 6 * S, 52 * S), c["grande"], font=fg, fill=ouro)
            d.text((P * S, (h - P - 32) * S), c["sub"], font=fs, fill=branco)
            d.rounded_rectangle(((w - P - 16) * S, (P + 4) * S, (w - P) * S, (P + 20) * S), 8 * S, fill=(230, 70, 60, 255))
        elif t == "chips":
            fc = F(fontes, "Outfit-SemiBold.ttf", 30)
            ws = [medir(dm, it, fc)[0] // S + 56 for it in c["itens"]]
            w = sum(ws) + 12 * (len(ws) - 1) + 2 * 16; h = 84
            img, mask = base(w, h, 42); d = ImageDraw.Draw(img)
            x = 16
            for it, ww in zip(c["itens"], ws):
                d.rounded_rectangle((x * S, 14 * S, (x + ww) * S, (h - 14) * S), 28 * S, outline=ouro, width=2 * S)
                tw, th, oy = medir(dm, it, fc)
                d.text(((x + (ww - tw // S) / 2) * S, (h * S - th) / 2 - oy), it, font=fc, fill=branco)
                x += ww + 12
        elif t == "selo":
            fs = F(fontes, "Outfit-SemiBold.ttf", 30)
            parte1, parte2 = c["texto"], c.get("destaque", "")
            w1 = medir(dm, parte1 + " ", fs)[0]; w2 = medir(dm, parte2, fs)[0] if parte2 else 0
            w = (w1 + w2) // S + 2 * 34; h = 76
            img, mask = base(w, h, 38); d = ImageDraw.Draw(img)
            _, th, oy = medir(dm, parte1, fs)
            d.text((34 * S, (h * S - th) / 2 - oy), parte1 + " ", font=fs, fill=branco)
            if parte2:
                d.text((34 * S + w1, (h * S - th) / 2 - oy), parte2, font=fs, fill=ouro)
        elif t == "grande":
            fg, ft = F(fontes, "Outfit-ExtraBold.ttf", 120), F(fontes, "NunitoSans-SemiBold.ttf", 28)
            tw, th, _ = medir(dm, c["texto"], ft)
            w = max(tw // S + 2 * P, 260); h = 150 + th // S + P + 10
            img, mask = base(w, h, 32); d = ImageDraw.Draw(img)
            d.text((P * S - 4 * S, 4 * S), c["grande"], font=fg, fill=ouro)
            d.multiline_text((P * S, 150 * S), c["texto"], font=ft, fill=branco, spacing=4 * S)
        else:
            raise SystemExit(f"tipo desconhecido: {t}")
        # sombra suave fica por conta do vidro; reduz e salva
        c["w"], c["h"] = salvar(img, mask, pasta, c["id"], c.get("escala", cfg.get("escala", 1.0)))
        if c.get("direita"):
            c["x"] = 1080 - c["direita"] - c["w"]
        if c.get("centro"):
            c["x"] = (1080 - c["w"]) // 2
        print(c["id"], t, c["w"], "x", c["h"], "em", c["x"], c["y"])
    json.dump(cfg, open(cfg_path, "w", encoding="utf8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
