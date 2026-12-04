#!/usr/bin/env python
"""Gera uma cena de legendas do HyperFrames (destaque progressivo por palavra) a partir da transcrição.

  python tools/legendas_hyperframes.py transcricoes/<nome>/<nome>.json -o projects/hyperframes/compositions/legendas.html
      [--id legendas] [--max-palavras 4] [--pausa 0.15] [--fonte Montserrat] [--tamanho 64]
      [--cor #ffffff] [--acento #ffd166] [--base 650] [--largura 1080] [--altura 1920]

Saída: um arquivo de cena (<template>) com um grupo por bloco de 2 a N palavras, cada grupo um
`.clip` com data-start/data-duration, e uma timeline GSAP que pinta a palavra atual no acento
no instante em que ela é falada. Monte a cena no index.html com um host
`data-track-kind="captions"` e o mesmo id. Depois de qualquer corte no vídeo, gere de novo a
partir da transcrição remapeada (tools/cortes.py), nunca ajuste os tempos à mão.
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


def agrupar(palavras: list[dict], max_palavras: int, pausa: float) -> list[list[dict]]:
    grupos: list[list[dict]] = []
    atual: list[dict] = []
    for i, w in enumerate(palavras):
        atual.append(w)
        proxima = palavras[i + 1] if i + 1 < len(palavras) else None
        fecha = (
            len(atual) >= max_palavras
            or w["palavra"].rstrip().endswith((".", "?", "!", ":"))
            or (proxima is not None and proxima["inicio"] - w["fim"] >= pausa)
            or proxima is None
        )
        # evita grupo de uma palavra só quando dá pra juntar com o anterior
        if fecha and len(atual) == 1 and grupos and len(grupos[-1]) < max_palavras and proxima is not None:
            fecha = False
        if fecha:
            grupos.append(atual)
            atual = []
    if atual:
        grupos.append(atual)
    return grupos


def gerar(palavras: list[dict], a) -> str:
    grupos = agrupar(palavras, a.max_palavras, a.pausa)
    blocos_html = []
    tweens = []
    for gi, g in enumerate(grupos):
        inicio = max(0.1, g[0]["inicio"] - 0.08)
        fim_falado = g[-1]["fim"]
        proximo = grupos[gi + 1][0]["inicio"] - 0.08 if gi + 1 < len(grupos) else fim_falado + 0.6
        fim = min(fim_falado + 0.35, max(fim_falado + 0.05, proximo))
        dur = round(fim - inicio, 3)
        spans = " ".join(
            f'<span id="{a.id}-g{gi}-w{wi}" class="palavra">{html.escape(w["palavra"])}</span>' for wi, w in enumerate(g)
        )
        blocos_html.append(
            f'    <div id="{a.id}-g{gi}" class="clip grupo" data-start="{inicio:.3f}" data-duration="{dur:.3f}" '
            f'data-track-index="0">\n      <div class="linha">{spans}</div>\n    </div>'
        )
        # entrada do grupo: só opacidade (os filhos recebem a cor)
        tweens.append(f'    tl.fromTo("#{a.id}-g{gi} .linha", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.14, ease: "power3.out" }}, {inicio:.3f});')
        for wi, w in enumerate(g):
            t = max(inicio, w["inicio"])
            tweens.append(
                f'    tl.to("#{a.id}-g{gi}-w{wi}", {{ color: "{a.acento}", scale: 1.04, duration: 0.08, ease: "power2.out" }}, {t:.3f});'
            )
        tweens.append(f'    tl.to("#{a.id}-g{gi} .linha", {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, {max(inicio, fim - 0.12):.3f});')
        tweens.append(f'    tl.set("#{a.id}-g{gi} .linha", {{ opacity: 0, visibility: "hidden" }}, {fim:.3f});')

    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: "{a.fonte}", sans-serif; }}
    #root .grupo {{
      position: absolute; left: 0; right: 0; bottom: {a.base}px;
      text-align: center; overflow: visible;
    }}
    #root .linha {{
      display: inline-block; padding: 0 60px; font-size: {a.tamanho}px; font-weight: 700; line-height: 1.2;
      color: {a.cor}; letter-spacing: -0.01em;
      text-shadow: 0 2px 6px rgba(0,0,0,0.55), 0 0 24px rgba(0,0,0,0.35);
    }}
    #root .palavra {{ display: inline-block; margin: 0 0.14em; transform-origin: 50% 70%; }}
  </style>
  <div id="root" data-composition-id="{a.id}" data-width="{a.largura}" data-height="{a.altura}">
{chr(10).join(blocos_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
    window.__timelines["{a.id}"] = tl;
  </script>
</template>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("transcricao")
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--id", default="legendas")
    ap.add_argument("--max-palavras", type=int, default=4)
    ap.add_argument("--pausa", type=float, default=0.15)
    ap.add_argument("--fonte", default="Montserrat")
    ap.add_argument("--tamanho", type=int, default=64)
    ap.add_argument("--cor", default="#ffffff")
    ap.add_argument("--acento", default="#ffd166")
    ap.add_argument("--base", type=int, default=650, help="distância do fundo em px (portrait: 600 a 700)")
    ap.add_argument("--largura", type=int, default=1080)
    ap.add_argument("--altura", type=int, default=1920)
    a = ap.parse_args()
    dados = json.loads(Path(a.transcricao).read_text(encoding="utf-8"))
    palavras = [w for w in dados["palavras"] if w["palavra"].strip() and not set(w["palavra"]) <= set("♪�")]
    saida = Path(a.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(gerar(palavras, a), encoding="utf-8")
    grupos = agrupar(palavras, a.max_palavras, a.pausa)
    print(f"ok {saida}: {len(grupos)} grupos, {len(palavras)} palavras, de {palavras[0]['inicio']}s a {palavras[-1]['fim']}s")


if __name__ == "__main__":
    main()
