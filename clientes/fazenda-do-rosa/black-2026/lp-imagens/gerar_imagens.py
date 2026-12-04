"""Gera as três imagens da LP da Black 2026 (RD Station) no mesmo layout das originais de 2024:
texto branco sobre fundo transparente, Neue Montreal. Saída em novas/ e uma prévia sobre verde em previa/.

Uso: python gerar_imagens.py
"""
import os, re
from PIL import Image, ImageDraw, ImageFont

U = "C:/Users/ASUSB/AppData/Local/Microsoft/Windows/Fonts/NeueMontreal-%s.otf"
F = {k: U % k for k in ("Light", "Regular", "Medium", "Bold")}
BRANCO = (255, 255, 255, 255)
VERDE_CAIXA = (58, 80, 51, 255)
BEGE = (173, 161, 146, 255)
AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(AQUI, "novas"), exist_ok=True); os.makedirs(os.path.join(AQUI, "previa"), exist_ok=True)
_f = {}
def fonte(peso, tam):
    if (peso, tam) not in _f: _f[(peso, tam)] = ImageFont.truetype(F[peso], tam)
    return _f[(peso, tam)]

def pecas(marcado, base="Light", forte="Bold"):
    """'texto **negrito** texto' -> [(palavra, peso)] palavra a palavra (espaço colado no fim)."""
    out = []
    for i, trecho in enumerate(re.split(r"\*\*", marcado)):
        peso = forte if i % 2 else base
        m = re.match(r"\s+", trecho)
        if m and out: out[-1] = (out[-1][0] + m.group(0), out[-1][1])   # espaço que abre o trecho fica colado na palavra anterior
        for w in re.findall(r"\S+\s*", trecho): out.append((w, peso))
    return out

def linhas(marcado, tam, largura, base="Light", forte="Bold"):
    if "\n" in marcado: return [l for par in marcado.split("\n") for l in linhas(par, tam, largura, base, forte)]
    ls, atual, larg = [], [], 0
    for w, peso in pecas(marcado, base, forte):
        lw = fonte(peso, tam).getlength(w)
        if atual and larg + fonte(peso, tam).getlength(w.rstrip()) > largura:
            ls.append(atual); atual, larg = [], 0
        atual.append((w, peso)); larg += lw
    if atual: ls.append(atual)
    return ls

def escreve(d, xy, marcado, tam, largura, cor=BRANCO, base="Light", forte="Bold", entrelinha=1.12, alinhar="esq"):
    x0, y = xy
    for ln in linhas(marcado, tam, largura, base, forte):
        total = sum(fonte(p, tam).getlength(w) for w, p in ln) - fonte(ln[-1][1], tam).getlength(ln[-1][0]) + fonte(ln[-1][1], tam).getlength(ln[-1][0].rstrip())
        x = x0 if alinhar == "esq" else x0 + (largura - total) / 2
        for w, p in ln:
            d.text((x, y), w, font=fonte(p, tam), fill=cor); x += fonte(p, tam).getlength(w)
        y += tam * entrelinha
    return y

# ---------- dobra 2 · a oferta (1080x1350) ----------
def dobra2():
    """v2 (28/10, pedido do Francisco): a maioria abre no celular, onde a imagem cai pra ~375 px. Texto grande,
    tudo centralizado, painel escuro translúcido atrás pra ler sobre a água, sem área vazia."""
    orig = Image.open(os.path.join(AQUI, "originais", "dobra2-oferta.png")).convert("RGBA")
    W, H = 1080, 1500
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, W - 20, H - 20), radius=36, fill=(28, 38, 24, 150))   # painel de leitura
    logo = orig.crop((160, 85, 310, 150)); logo = logo.resize((int(logo.width * 1.5), int(logo.height * 1.5)))
    im.alpha_composite(logo, ((W - logo.width) // 2, 70))
    C = 70; L = W - 2 * C
    y = escreve(d, (C, 190), "Quer viver a\n**Praia do Rosa**\npagando **metade**?", 118, L, entrelinha=1.02, alinhar="centro")
    y = escreve(d, (C, y + 36), "Essa é a sua chance de se reconectar com o essencial à beira-mar, aproveitando o melhor da Fazenda do Rosa.", 46, L, entrelinha=1.2, alinhar="centro")
    d.line([(W / 2 - 160, y + 34), (W / 2 + 160, y + 34)], fill=BRANCO, width=3)
    y = escreve(d, (C, y + 74), "**No dia 11/11, por 24 horas,**\nvocê reserva com:", 52, L, entrelinha=1.18, alinhar="centro")
    y += 22
    for item in ["**50% OFF** em todas as cabanas", "**50% OFF nas Eco Suítes** em dezembro e janeiro, inclusive na virada do ano", "Sujeito à disponibilidade de datas"]:
        y = escreve(d, (C, y), item, 46, L, entrelinha=1.18, alinhar="centro") + 12
    # caixa de aviso
    cy0 = H - 60 - 180; cy1 = H - 60
    d.rectangle((C, cy0, W - C, cy1), fill=VERDE_CAIXA)
    ic = orig.crop((175, 1185, 265, 1270)); ic = ic.resize((int(ic.width * 1.25), int(ic.height * 1.25)))
    im.alpha_composite(ic, (C + 34, cy0 + (cy1 - cy0 - ic.height) // 2))
    escreve(d, (C + 170, cy0 + 36), "**PROMOÇÃO RELÂMPAGO:** VALE SÓ PRA RESERVAS FEITAS EM 11/11, ENQUANTO HOUVER CABANAS DISPONÍVEIS.", 30, W - 2 * C - 200, cor=(233, 217, 205, 255), entrelinha=1.28)
    return im

# ---------- dobra 4 · por que reservar agora (1920x1080) ----------
def dobra4():
    """v2 (28/10): vertical, tipo grande, pra ler também no celular (a mesma imagem serve desktop e mobile no RD)."""
    orig = Image.open(os.path.join(AQUI, "originais", "dobra4-porque.png")).convert("RGBA")
    W, H = 1080, 1130
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    C = 60; L = W - 2 * C
    y = escreve(d, (C, 40), "Por que\n**reservar agora**?", 132, L, entrelinha=0.98, alinhar="centro")
    y = escreve(d, (C, y + 26), "NÃO DEIXE PARA DEPOIS. A BLACK DA FAZENDA\nDURA 24 HORAS E AS CABANAS SÃO LIMITADAS!", 36, L, entrelinha=1.4, alinhar="centro")
    icone = orig.crop((940, 325, 1005, 390)); icone = icone.resize((78, 78))
    itens = ["Garanta as **cabanas mais exclusivas** antes que esgotem.", "Aproveite o **maior desconto do ano** na Fazenda: **50% OFF**.",
             "Reserve agora e **escolha suas datas** com calma.", "Acesso antecipado **só pra quem está no Grupo VIP**."]
    y += 56
    for it in itens:
        im.alpha_composite(icone, (C + 10, int(y) + 4))
        fim = escreve(d, (C + 120, y), it, 54, L - 120, entrelinha=1.08)
        y = fim + 44
    return im

# ---------- galeria 3 · legenda (2052x808) ----------
def galeria3():
    im = Image.new("RGBA", (2052, 808), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    txt = "**Eco Suítes com 50% OFF** em dezembro e janeiro: a virada do ano à beira-mar, pela metade."
    tam = 44; larg = sum(fonte(p, tam).getlength(w) for w, p in pecas(txt)) - fonte("Light", tam).getlength(" ") * 0
    x0 = (2052 - larg) / 2 - 20
    d.rectangle((x0, 670, x0 + larg + 40, 738), fill=BEGE)
    escreve(d, (x0 + 20, 684), txt, tam, 2000)
    return im

for nome, fn in (("dobra2-oferta", dobra2), ("dobra4-porque", dobra4), ("galeria3-ecosuites", galeria3)):
    im = fn(); im.save(os.path.join(AQUI, "novas", nome + ".png"))
    bg = Image.new("RGBA", im.size, (60, 70, 45, 255)); bg.alpha_composite(im)
    bg.convert("RGB").save(os.path.join(AQUI, "previa", nome + ".jpg"), quality=85)
    print(nome, im.size)
