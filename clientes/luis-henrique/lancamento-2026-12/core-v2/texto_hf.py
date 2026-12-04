#!/usr/bin/env python
"""Gera e renderiza a camada de texto dinâmico de uma peça no HyperFrames (WebM com alpha).

  <venv>/python.exe texto_hf.py F2/plano.json      # escreve hf-texto/index.html (+ compositions/atras.html) e renderiza
                                                   # F2/work/frente.webm e, se houver "atras", F2/work/atras.webm

No plano, a chave "textos":
  "total": 13.0,
  "lockups": [ {"ini", "fim", "x", "y", "largura", "linhas": [
        {"tipo": "pequeno", "palavras": [["se tornar", 3.37], ["o doutor", 3.65]]},   # digitado palavra a palavra
        {"tipo": "serif" | "bold", "texto": "potência", "t": 4.29, "cor": "#FFFFFF", "tamanho": 150},  # pop de 4 quadros
        {"tipo": "pequeno", "palavras": [["da sua região", 4.83]], "alinhar": "direita"} ] } ],
  "atras": [ {"ini", "fim", "texto": "POTÊNCIA", "tamanho": 300, "cor": "#DDB15B", "y": 300, "pop": true} ],
  "cartela": {"ini", "fim", "linhas": {...}}   # opcional; sem ela a cartela fica fora da camada

Gramática copiada da referência (reel do Dr. Luis, nov/2026): linha pequena em Inter 500 que vai aparecendo por
palavra no tempo da fala; a palavra-chave entra grande (Playfair Display itálico pra valor, Inter 700 pra termo técnico)
com um pop de 4 quadros (escala 1,18 → 1, desfoque 14 px → 0); bloco alinhado à esquerda perto do ombro; a saída é
seca no fim do bloco. Texto "atrás" da pessoa entra grande e some igual (o recorte da pessoa é composto por cima no montar.py).
"""
from __future__ import annotations

import html
import json
import subprocess
import sys
from pathlib import Path

HF_CLI = Path.home() / ".claude" / "skills" / "hyperframes" / "scripts" / "plugin-cli.mjs"
W, H, FPS = 1080, 1920, 30

CSS = """
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: transparent; }
      #root { position: relative; width: 100%; height: 100%; }
      .lockup { position: absolute; left: 0; top: 0; width: 1080px; }
      .linha { display: block; white-space: nowrap; line-height: 1.05; text-shadow: 0 2px 10px rgba(0,0,0,0.55), 0 0 30px rgba(0,0,0,0.25); }
      .pequeno { font-family: "Inter", sans-serif; font-weight: 500; font-size: 60px; color: #fff; letter-spacing: -0.01em; }
      .pequeno .m { display: inline-block; overflow: hidden; vertical-align: bottom; margin-right: 0.28em; padding: 0.06em 0 0.02em; }
      .pequeno .w { display: inline-block; opacity: 0; will-change: transform, opacity; }
      .serif { font-family: "Playfair Display", serif; font-style: italic; font-weight: 400; letter-spacing: -0.02em; }
      .bold { font-family: "Inter", sans-serif; font-weight: 700; letter-spacing: -0.03em; }
      .grande { display: inline-block; opacity: 0; transform-origin: 0% 70%; will-change: transform, filter, opacity, letter-spacing; }
      .lockup .bloco { will-change: transform, opacity; }
      .atras { position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Montserrat", sans-serif; font-weight: 900; letter-spacing: -0.02em; line-height: 1; }
      .atras .g { display: inline-block; opacity: 0; transform-origin: 50% 50%; }
      #cartela { position: absolute; inset: 0; background: #000; font-family: "Inter", sans-serif; color: #fff; text-align: center; }
      #cartela .el { position: absolute; left: 0; width: 1080px; opacity: 0; }
      #cartela .marca { top: 520px; font-size: 32px; font-weight: 500; letter-spacing: 0.42em; color: #D0D0CE; padding-left: 0.42em; }
      #cartela .nome { top: 582px; font-size: 30px; font-weight: 400; color: #D0D0CE; }
      #cartela .fio { top: 720px; left: 480px; width: 120px; height: 2px; background: #DDB15B; transform-origin: 50% 50%; }
      #cartela .workshop { top: 790px; font-size: 150px; font-weight: 700; letter-spacing: 0.01em; line-height: 1; }
      #cartela .aovivo { top: 962px; font-size: 44px; font-weight: 500; letter-spacing: 0.42em; padding-left: 0.42em; }
      #cartela .data { top: 1070px; font-family: "Playfair Display", serif; font-style: italic; font-weight: 700; font-size: 118px; color: #DDB15B; line-height: 1; }
      #cartela .cta { top: 1290px; font-size: 34px; font-weight: 400; letter-spacing: 0.06em; color: #D0D0CE; }
"""

POP = '{ opacity: 1, scale: 1, filter: "blur(0px)", duration: %.3f, ease: "power3.out" }'
POP_FROM = '{ opacity: 0, scale: 1.18, filter: "blur(14px)" }'


def esc(t):
    return html.escape(t, quote=True)


def gerar_frente(tx: dict) -> str:
    total = tx["total"]
    corpo, tl = [], []
    for li, L in enumerate(tx.get("lockups", [])):
        bid = f"lk{li}"
        dur = L["fim"] - L["ini"]
        estilo = f"transform: translate({L.get('x', 110)}px, {L.get('y', 1180)}px);"
        linhas_html = []
        for j, ln in enumerate(L["linhas"]):
            alin = ln.get("alinhar", L.get("alinhar", "esquerda"))
            ta = {"esquerda": "left", "direita": "right", "centro": "center"}[alin]
            larg = L.get("largura", 860)
            if ln["tipo"] == "pequeno":
                spans = []
                for k, (palavra, t) in enumerate(ln["palavras"]):
                    sid = f"{bid}-l{j}-w{k}"
                    spans.append(f'<span class="m"><span id="{sid}" class="w">{esc(palavra)}</span></span>')
                    tl.append(f'    tl.fromTo("#{sid}", {{ opacity: 0, yPercent: 110 }}, {{ opacity: 1, yPercent: 0, duration: 0.26, ease: "power4.out" }}, {t:.3f});')
                linhas_html.append(f'<div class="linha pequeno" style="width:{larg}px;text-align:{ta};{ln.get("css", "")}">{"".join(spans)}</div>')
            else:
                sid = f"{bid}-l{j}-g"
                tam = ln.get("tamanho", 150 if ln["tipo"] == "serif" else 110)
                cor = ln.get("cor", "#FFFFFF")
                linhas_html.append(
                    f'<div class="linha" style="width:{larg}px;text-align:{ta};{ln.get("css", "")}">'
                    f'<span id="{sid}" class="grande {ln["tipo"]}" style="font-size:{tam}px;color:{cor}">{esc(ln["texto"])}</span></div>')
                tl.append(f'    tl.fromTo("#{sid}", {{ opacity: 0, scale: 0.62, filter: "blur(16px)", letterSpacing: "0.18em" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", letterSpacing: "-0.02em", duration: 0.34, ease: "back.out(1.7)" }}, {ln["t"]:.3f});')
        corpo.append(f'      <div id="{bid}" class="clip lockup" data-start="{L["ini"]:.3f}" data-duration="{dur:.3f}" data-track-index="0" style="{estilo}">\n        '
                     + "\n        ".join(linhas_html) + "\n      </div>")
    # imagens (ex.: a LP rolando dentro de um celular): {"ini","fim","src","x","y","w","h","raio","scroll","inclinar"}
    for ii, im in enumerate(tx.get("imagens", [])):
        iid = f"im{ii}"
        dur = im["fim"] - im["ini"]
        raio = im.get("raio", 44)
        corpo.append(
            f'      <div id="{iid}" class="clip" data-start="{im["ini"]:.3f}" data-duration="{dur:.3f}" data-track-index="2" '
            f'style="position:absolute;left:{im.get("x", 560)}px;top:{im.get("y", 560)}px;width:{im.get("w", 440)}px;height:{im.get("h", 900)}px;">'
            f'<div id="{iid}-cel" style="position:absolute;inset:0;border-radius:{raio}px;overflow:hidden;background:#000;'
            f'box-shadow:0 30px 80px rgba(0,0,0,0.6), 0 0 0 10px #111, 0 0 0 12px #2a2a2a;transform:rotate({im.get("inclinar", -4)}deg);opacity:0">'
            f'<img id="{iid}-img" src="{im["src"]}" style="position:absolute;left:0;top:0;width:100%;height:auto;" alt=""></div></div>')
        tl.append(f'    tl.fromTo("#{iid}-cel", {{ opacity: 0, y: 60, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "power3.out" }}, {im["ini"]:.3f});')
        tl.append(f'    tl.fromTo("#{iid}-img", {{ y: 0 }}, {{ y: -{im.get("scroll", 3000)}, duration: {dur - 0.6:.3f}, ease: "power1.inOut" }}, {im["ini"] + 0.5:.3f});')
        tl.append(f'    tl.to("#{iid}-cel", {{ opacity: 0, y: -40, duration: 0.22, ease: "power3.in" }}, {im["fim"] - 0.24:.3f});')
    cart = tx.get("cartela")
    if cart:
        ci, cd = cart["ini"], cart["fim"] - cart["ini"]
        corpo.append(f'''      <div id="cartela" class="clip" data-start="{ci:.3f}" data-duration="{cd:.3f}" data-track-index="1">
        <div id="ct-marca" class="el marca">POTÊNCIA MÉDICA</div>
        <div id="ct-nome" class="el nome">Dr. Luis Henrique Nunes</div>
        <div id="ct-fio" class="el fio"></div>
        <div id="ct-workshop" class="el workshop">WORKSHOP</div>
        <div id="ct-aovivo" class="el aovivo">AO VIVO</div>
        <div id="ct-data" class="el data">07.12 · 20h</div>
        <div id="ct-cta" class="el cta">Inscreva-se</div>
      </div>''')
        t0 = ci
        tl += [
            f'    tl.fromTo("#ct-workshop", {POP_FROM}, {POP % 0.22}, {t0 + 0.10:.3f});',
            f'    tl.fromTo("#ct-aovivo", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.30, ease: "power3.out" }}, {t0 + 0.30:.3f});',
            f'    tl.fromTo("#ct-fio", {{ opacity: 0, scaleX: 0 }}, {{ opacity: 1, scaleX: 1, duration: 0.40, ease: "power3.out" }}, {t0 + 0.30:.3f});',
            f'    tl.fromTo("#ct-marca", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, {t0 + 0.42:.3f});',
            f'    tl.fromTo("#ct-nome", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, {t0 + 0.50:.3f});',
            f'    tl.fromTo("#ct-data", {POP_FROM}, {POP % 0.22}, {t0 + 0.62:.3f});',
            f'    tl.fromTo("#ct-cta", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.40, ease: "power2.out" }}, {t0 + 1.05:.3f});',
        ]
    return f'''<!doctype html>
<html lang="pt-BR" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>{CSS}    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-fps="{FPS}" data-width="{W}" data-height="{H}">
{chr(10).join(corpo)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''


def gerar_atras(tx: dict) -> str:
    total = tx["total"]
    corpo, tl = [], []
    for i, A in enumerate(tx.get("atras", [])):
        bid = f"at{i}"
        dur = A["fim"] - A["ini"]
        corpo.append(f'      <div id="{bid}" class="clip atras" data-start="{A["ini"]:.3f}" data-duration="{dur:.3f}" data-track-index="0" style="top:{A.get("y", 300)}px;font-size:{A.get("tamanho", 300)}px;color:{A.get("cor", "#DDB15B")}">'
                     f'<span id="{bid}-g" class="g">{esc(A["texto"])}</span></div>')
        if A.get("pop", True):
            tl.append(f'    tl.fromTo("#{bid}-g", {POP_FROM}, {POP % 0.16}, {A["ini"] + A.get("atraso", 0.0):.3f});')
        else:
            tl.append(f'    tl.set("#{bid}-g", {{ opacity: 1 }}, {A["ini"]:.3f});')
    return f'''<!doctype html>
<html lang="pt-BR" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>{CSS}    </style>
  </head>
  <body>
    <div id="root" data-composition-id="atras" data-start="0" data-duration="{total:.3f}" data-fps="{FPS}" data-width="{W}" data-height="{H}">
{chr(10).join(corpo)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
      window.__timelines["atras"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''


def render(projeto: Path, comp: str | None, saida: Path):
    cmd = ["node", str(HF_CLI), "render", "--format", "webm", "--quality", "looks", "-o", str(saida)]
    if comp:
        cmd += ["-c", comp]
    r = subprocess.run(cmd, cwd=str(projeto), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not saida.exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit("render do HyperFrames falhou")
    print("ok", saida)


def main(plano_path: str):
    plano = json.loads(Path(plano_path).read_text(encoding="utf-8"))
    pasta = Path(plano_path).resolve().parent
    tx = plano["textos"]
    tx.setdefault("total", max(p["fim"] for p in plano["planos"]))
    # um projeto HyperFrames por peça (<PEÇA>/hf), copiado do esqueleto hf-texto, pra peças renderizarem em paralelo
    projeto = pasta / "hf"
    if not (projeto / "package.json").exists():
        import shutil
        projeto.mkdir(exist_ok=True)
        for f in ("package.json", "hyperframes.json", "AGENTS.md", "CLAUDE.md"):
            shutil.copy2(pasta.parent / "hf-texto" / f, projeto / f)
        (projeto / "meta.json").write_text(json.dumps({"id": pasta.name.lower(), "name": pasta.name.lower()}), encoding="utf-8")
    (projeto / "compositions").mkdir(exist_ok=True)
    (projeto / "index.html").write_text(gerar_frente(tx), encoding="utf-8")
    work = pasta / "work"
    work.mkdir(exist_ok=True)
    render(projeto, None, work / "frente.webm")
    if tx.get("atras"):
        (projeto / "compositions" / "atras.html").write_text(gerar_atras(tx), encoding="utf-8")
        render(projeto, "compositions/atras.html", work / "atras.webm")


if __name__ == "__main__":
    main(sys.argv[1])
