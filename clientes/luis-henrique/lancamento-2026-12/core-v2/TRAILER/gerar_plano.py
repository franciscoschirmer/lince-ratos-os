#!/usr/bin/env python
"""Gera TRAILER/plano.json: as 10 partes da descrição do ClickUp no sistema v2.
Palavras com tempo relativo ao wav (voz restaurada v4, sem aceleração)."""
import json, re
from pathlib import Path

BR = "C:/Users/ASUSB/Documents/Estudio-Motion/assets/potencia-medica"
P = {
 "p01": (0.30, "Quem@0.10 de@0.26 vocês@0.58 deseja@0.88 ter@1.46 algum@2.14 aumento@2.82 do@3.78 paciente@4.20 masculino@4.80 no@5.28 seu@5.40 consultório?@5.48", 6.00),
 "p02": (6.80, "Está@0.06 tendo@0.18 um@0.38 mercado@0.62 que@1.04 está@1.24 crescendo@1.30 muito,@1.74 que@2.28 é@2.74 a@2.80 saúde@2.88 masculina.@3.10 Os@3.64 homens@3.86 estão@4.04 cada@4.24 vez@4.70 procurando@4.90 mais@5.36 tratamento.@5.86", 6.68),
 "p03": (13.70, "Nos@0.02 últimos@0.12 seis@0.32 anos@0.56 teve@1.58 um@1.98 aumento@2.10 de@2.28 95%@2.38 na@3.36 procura@3.94 por@4.44 procedimentos@4.58 estéticos@5.08 do@5.66 homem.@5.92", 6.24),
 "p04": (20.10, "Teve@0.08 um@0.24 faturamento@0.50 de@1.64 45@1.74 mil,@2.12 sendo@2.48 que@2.64 teve@2.74 de@2.92 custo@3.06 cerca@3.50 de@3.94 3.500@4.08 reais.@4.56 Então,@5.08 ficou@5.20 41.700.@5.36", 6.58),
 "p05": (27.00, "E@0.10 não@0.50 é@0.68 apenas@0.86 o@1.26 procedimento,@1.38 é@2.06 criar@2.14 um@2.38 ecossistema.@2.50", 3.20),
 "p07": (38.60, "Então,@0.10 são@0.26 procedimentos@0.46 que@0.96 vão@1.12 transformar@1.56 o@2.30 seu@2.68 consultório.@2.82", 3.30),
 "p08": (42.20, "A@0.00 potência@1.14 médica@1.46 é@1.84 uma@2.16 formação,@2.68 uma@4.30 aceleração@4.58 de@5.10 resultados@5.20 na@5.58 saúde@6.12 sexual@6.66 masculina@7.18 e@7.72 na@7.88 estética@7.96 íntima@8.36", 8.74),
 "p09": (51.20, "Pra@0.00 poder@0.58 fazer@0.92 você@1.16 se@1.42 tornar@1.62 o@1.90 doutor@2.16 potência@2.54 da@3.08 sua@3.22 região.@3.38 É@3.84 como@3.90 eu@4.02 sou@4.12 conhecido@4.18 lá@4.74 na@5.30 região,@5.40 o@5.80 doutor@5.82 potência,@6.04", 6.48),
}
CHAVE = {"aumento", "mercado", "crescendo", "masculina.", "procurando", "95%", "estéticos", "45", "3.500", "41.700.", "ecossistema.", "transformar", "potência", "formação,", "aceleração", "resultados", "conhecido", "potência,"}


def palavras(k):
    ini, txt, dur = P[k]
    out = []
    toks = txt.split()
    for i, tok in enumerate(toks):
        w, t = tok.rsplit("@", 1)
        t0 = ini + float(t)
        t1 = ini + (float(toks[i + 1].rsplit("@", 1)[1]) if i + 1 < len(toks) else dur)
        out.append((w, t0, t1))
    return out


def legendas():
    out = []
    for k in P:
        ws = palavras(k)
        grupo = []
        for w, t0, t1 in ws:
            grupo.append((w, t0, t1))
            fecha = len(grupo) >= 4 or w.endswith((".", "?", ",")) and len(grupo) >= 2
            if fecha:
                out.append(grupo); grupo = []
        if grupo:
            out.append(grupo)
    leg = []
    for g in out:
        txt = " ".join(("{" + w + "}") if w in CHAVE else w for w, _, _ in g)
        leg.append({"ini": round(g[0][1], 2), "fim": round(g[-1][2] - 0.04, 2), "txt": txt})
    return leg


def t(k, w):
    for ww, t0, _ in palavras(k):
        if ww == w:
            return round(t0, 2)
    raise KeyError(w)


plano = {
  "nome": "Trailer · Doutor Potência", "versao": 1, "saida": "trailer-doutor-potencia-v1.mp4",
  "brutos": "C:/Users/ASUSB/Videos/lince-brutos/luis-henrique-core",
  "fontes": "C:/Users/ASUSB/OneDrive/Área de Trabalho/CLAUDE CODE/ratos-os/.claude/skills/edicao-completa/fontes",
  "planos": [
    {"arquivo": "A001_08281934_C734.mov", "src": 3.0, "ini": 0.0, "fim": 2.2, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281750_C673.mov", "src": 0.0, "ini": 2.2, "fim": 4.3, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281752_C678.mov", "src": 0.0, "ini": 4.3, "fim": 5.4, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281809_C700.mov", "src": 0.5, "ini": 5.4, "fim": 6.8, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281801_C687.mov", "src": 0.0, "ini": 6.8, "fim": 9.6, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281804_C690.mov", "src": 2.5, "ini": 9.6, "fim": 13.6, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281806_C694.mov", "src": 1.0, "ini": 13.6, "fim": 16.0, "grade": "pb", "zoom": [1, 1]},
    {"preto": True, "ini": 16.0, "fim": 18.3},
    {"arquivo": "A001_08281805_C691.mov", "src": 18.0, "ini": 18.3, "fim": 20.0, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281807_C697.mov", "src": 9.6, "ini": 20.0, "fim": 23.4, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "A001_08281818_C701.mov", "src": 0.0, "ini": 23.4, "fim": 25.3, "grade": "pb", "zoom": [1, 1]},
    {"preto": True, "ini": 25.3, "fim": 27.0},
    {"arquivo": "A001_08281818_C701.mov", "src": 2.5, "ini": 27.0, "fim": 30.2, "grade": "pb", "zoom": [1, 1]},
    {"preto": True, "ini": 30.2, "fim": 30.7},
    {"arquivo": "IMG_1512.MOV", "src": 0.0, "ini": 30.7, "fim": 33.2, "grade": "pb", "zoom": [1, 1]},
    {"arquivo": "IMG_1512.MOV", "src": 2.5, "ini": 33.2, "fim": 35.2, "grade": "pb", "zoom": [1, 1], "vel": 0.5},
    {"arquivo": "IMG_1512.MOV", "src": 6.5, "ini": 35.2, "fim": 38.4, "grade": "cor", "zoom": [1, 1]},
    {"arquivo": "A001_08281929_C729.mov", "src": 0.0, "ini": 38.4, "fim": 42.0, "grade": "cor", "zoom": [1, 1]},
    {"arquivo": "A001_08281912_C713.mov", "src": 3.0, "ini": 42.0, "fim": 45.0, "grade": "cor", "zoom": [1, 1]},
    {"arquivo": "A001_08281913_C716.mov", "src": 2.0, "ini": 45.0, "fim": 51.0, "grade": "cor", "zoom": [1, 1], "recorte": "auto"},
    {"arquivo": "A001_08281934_C734.mov", "src": 20.0, "ini": 51.0, "fim": 54.0, "grade": "cor", "zoom": [1, 1]},
    {"arquivo": "A001_08281913_C716.mov", "src": 8.0, "ini": 54.0, "fim": 56.2, "grade": "cor", "zoom": [1, 1]},
    {"arquivo": "A001_08281907_C702.mov", "src": 2.0, "ini": 56.2, "fim": 58.6, "grade": "cor", "zoom": [1, 1]},
    {"arquivo": "A001_08281937_C736.mov", "src": 5.0, "ini": 58.6, "fim": 59.8, "grade": "cor", "zoom": [1, 1]},
    {"arquivo": "A001_08281802_C689.mov", "src": 2.0, "ini": 59.8, "fim": 61.4, "grade": "cor", "zoom": [1, 1], "fade_out": 0.4},
  ],
  "falas": [{"arquivo": f"voz/{k}.wav", "ini": P[k][0], "db": 0} for k in P],
  "legendas": legendas(),
  "textos": {
    "total": 65.4,
    "lockups": [
      {"ini": 2.7, "fim": 6.3, "x": 80, "y": 1000, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["deseja ter", t("p01", "deseja")], ["algum", t("p01", "algum")]]},
        {"tipo": "bold", "texto": "aumento", "t": t("p01", "aumento"), "tamanho": 160},
        {"tipo": "pequeno", "palavras": [["do paciente", t("p01", "paciente")], ["masculino", t("p01", "masculino")]]}]},
      {"ini": 7.3, "fim": 10.2, "x": 80, "y": 640, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["um mercado", t("p02", "mercado")], ["que está", t("p02", "que")]]},
        {"tipo": "serif", "texto": "crescendo", "t": t("p02", "crescendo"), "tamanho": 210},
        {"tipo": "pequeno", "palavras": [["a saúde", t("p02", "saúde")], ["masculina", t("p02", "masculina.")]], "css": "margin-top:4px"}]},
      {"ini": 16.0, "fim": 18.3, "x": 80, "y": 640, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["aumento de", 16.02]]},
        {"tipo": "bold", "texto": "+95%", "t": 16.08, "tamanho": 290, "cor": "#C9A96E"},
        {"tipo": "pequeno", "palavras": [["na procura por", 16.9], ["procedimentos estéticos", 17.3], ["do homem", 17.9]], "css": "margin-top:10px"}]},
      {"ini": 20.5, "fim": 23.3, "x": 80, "y": 600, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["faturamento de", t("p04", "faturamento")]]},
        {"tipo": "bold", "texto": "R$ 45 mil", "t": t("p04", "45"), "tamanho": 170}]},
      {"ini": 23.4, "fim": 25.3, "x": 80, "y": 640, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["custo de", t("p04", "custo")]]},
        {"tipo": "bold", "texto": "– R$ 3.500", "t": t("p04", "3.500"), "tamanho": 170, "cor": "#D0D0CE"}]},
      {"ini": 25.3, "fim": 27.0, "x": 80, "y": 760, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["ficou", t("p04", "ficou")]]},
        {"tipo": "bold", "texto": "R$ 41.700", "t": t("p04", "41.700."), "tamanho": 190, "cor": "#C9A96E"},
        {"tipo": "pequeno", "palavras": [["líquido", 26.3]], "css": "margin-top:4px"}]},
      {"ini": 28.9, "fim": 30.9, "x": 80, "y": 760, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["é criar um", t("p05", "criar")]]},
        {"tipo": "serif", "texto": "ecossistema", "t": t("p05", "ecossistema."), "tamanho": 196, "cor": "#C9A96E"}]},
      {"ini": 39.5, "fim": 42.0, "x": 80, "y": 700, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["que vão", t("p07", "vão")]]},
        {"tipo": "serif", "texto": "transformar", "t": t("p07", "transformar"), "tamanho": 200},
        {"tipo": "pequeno", "palavras": [["o seu consultório", t("p07", "o")]], "css": "margin-top:4px"}]},
      {"ini": 43.1, "fim": 48.2, "x": 80, "y": 900, "largura": 520, "linhas": [
        {"tipo": "pequeno", "palavras": [["a Potência", t("p08", "potência")], ["Médica é", t("p08", "médica")]]},
        {"tipo": "bold", "texto": "uma formação", "t": t("p08", "formação,"), "tamanho": 96},
        {"tipo": "pequeno", "palavras": [["uma aceleração", t("p08", "aceleração")], ["de resultados", t("p08", "resultados")]], "css": "margin-top:6px"}]},
      {"ini": 56.9, "fim": 59.6, "x": 80, "y": 1000, "largura": 940, "linhas": [
        {"tipo": "pequeno", "palavras": [["o doutor", t("p09", "doutor")]]},
        {"tipo": "serif", "texto": "potência", "t": 57.24, "tamanho": 236, "cor": "#C9A96E"},
        {"tipo": "pequeno", "palavras": [["da sua região", 57.75]], "alinhar": "direita", "css": "width:660px;margin-top:4px"}]}
    ],
    "atras": [{"ini": 45.2, "fim": 51.0, "texto": "POTÊNCIA", "tamanho": 196, "cor": "#DDB15B", "y": 200, "atraso": 0.1}],
    "imagens": [{"ini": 44.6, "fim": 51.0, "src": "assets/lp.jpg", "x": 700, "y": 540, "w": 340, "h": 720, "raio": 36, "scroll": 2000, "inclinar": -4}],
    "cartela": {"ini": 61.4, "fim": 65.4}
  },
  "cartela": {"ini": 61.4, "fim": 65.4},
  "ambiente": [
    {"arquivo": "A001_08281934_C734.mov", "stream": 1, "src": 3.0, "ini": 0.0, "fim": 2.2, "db": -24},
    {"arquivo": "IMG_1512.MOV", "stream": 1, "src": 0.0, "ini": 30.7, "fim": 33.2, "db": -20},
    {"arquivo": "A001_08281937_C736.mov", "stream": 1, "src": 5.0, "ini": 58.6, "fim": 61.4, "db": -14}
  ],
  "trilha": {"arquivo": f"{BR}/trilha/candidatas/mixkit-871-fright-night.mp3", "bater_em": 37.0, "db": -9, "duck_db": -9,
             "silencio": [[6.3, 6.8], [30.2, 30.7]], "fade_out": 1.5},
  "sfx": [
    {"arquivo": f"{BR}/sfx/mixkit-784-impact-reverse-riser.wav", "fim_em": 37.0, "db": -10},
    {"arquivo": f"{BR}/sfx/mixkit-1143-impact-whoosh-deep.mp3", "bater_em": 37.0, "db": -5},
    {"arquivo": f"{BR}/sfx/mixkit-2908-impact-trailer-epic.wav", "t": 30.7, "db": -14, "dur": 1.6},
    {"arquivo": f"{BR}/sfx/mixkit-1490-whoosh-fast-transition.wav", "bater_em": 16.0, "db": -14},
    {"arquivo": f"{BR}/sfx/mixkit-1490-whoosh-fast-transition.wav", "bater_em": 38.4, "db": -14}
  ]
}
plano["textos"]["lockups"] = [L for L in plano["textos"]["lockups"] if abs(L["ini"] - 43.1) > 0.01]
Path(__file__).with_name("plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")
print("plano.json:", len(plano["planos"]), "planos,", len(plano["legendas"]), "legendas,", len(plano["textos"]["lockups"]), "lockups")
