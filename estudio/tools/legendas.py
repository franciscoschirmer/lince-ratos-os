#!/usr/bin/env python
"""Converte, desloca, busca e exporta legendas (SRT, VTT e o JSON do transcrever.py).

Uso:
  python tools/legendas.py converter transcricoes/v/v.json -o transcricoes/v/v.srt
  python tools/legendas.py converter legenda.srt -o legenda.vtt
  python tools/legendas.py converter legenda.vtt -o legenda.json          # {"fonte","legendas":[{"inicio","fim","texto"}]}
  python tools/legendas.py palavras transcricoes/v/v.json -o transcricoes/v/v.palavras.json
  python tools/legendas.py deslocar legenda.srt --por 1.5 -o legenda-atrasada.srt   # negativo adianta
  python tools/legendas.py buscar transcricoes/v/v.json "bom dia"

Entrada JSON é o formato do transcrever.py: usa a lista "legendas"; se não tiver, "segmentos".
Horas aceitas: 00:01:02,500 (SRT) e 00:01:02.500 (VTT); internamente tudo vira segundos.

Formato de "palavras" (pensado pra Remotion e HyperFrames lerem direto, lista plana):
  [{"text": "palavra", "start": 1.234, "end": 1.56, "startMs": 1234, "endMs": 1560}, ...]
  start/end em segundos (float), startMs/endMs em milissegundos (int). Tempos relativos ao arquivo
  da transcrição. Depois de um corte, passar pelo cortes.py (que gera a transcrição remapeada) antes.

buscar ignora maiúsculas e acentos e acha palavras soltas e frases (sequência de palavras).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import garantir_pasta, ler_tempo, salvar_json, tempo_srt, tempo_vtt

RE_TEMPO = re.compile(r"(\d{1,2}:\d{2}:\d{2}[,.]\d{1,3}|\d{1,2}:\d{2}[,.]\d{1,3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[,.]\d{1,3}|\d{1,2}:\d{2}[,.]\d{1,3})")


# ---------- leitura ----------

def ler_srt_vtt(texto: str) -> list[dict]:
    blocos = []
    texto = texto.replace("\r\n", "\n").replace("﻿", "")
    for bruto in re.split(r"\n\s*\n", texto.strip()):
        linhas = [l for l in bruto.split("\n")]
        if not linhas or linhas[0].startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        idx = next((i for i, l in enumerate(linhas) if RE_TEMPO.search(l)), None)
        if idx is None:
            continue
        m = RE_TEMPO.search(linhas[idx])
        fala = "\n".join(l for l in linhas[idx + 1:]).strip()
        blocos.append({"inicio": round(ler_tempo(m.group(1)), 3), "fim": round(ler_tempo(m.group(2)), 3), "texto": fala})
    return blocos


def ler_json(caminho: Path) -> dict:
    return json.loads(caminho.read_text(encoding="utf-8"))


def blocos_do_json(d: dict) -> list[dict]:
    if isinstance(d, list):
        return [{"inicio": float(b["inicio"]), "fim": float(b["fim"]), "texto": b["texto"]} for b in d]
    if d.get("legendas"):
        return [{"inicio": float(b["inicio"]), "fim": float(b["fim"]), "texto": b["texto"]} for b in d["legendas"]]
    if d.get("segmentos"):
        return [{"inicio": float(s["inicio"]), "fim": float(s["fim"]), "texto": s["texto"]} for s in d["segmentos"]]
    sys.exit("JSON sem 'legendas' nem 'segmentos'")


def ler_blocos(caminho: Path) -> list[dict]:
    ext = caminho.suffix.lower()
    if ext == ".json":
        return blocos_do_json(ler_json(caminho))
    if ext in (".srt", ".vtt"):
        return ler_srt_vtt(caminho.read_text(encoding="utf-8", errors="replace"))
    sys.exit(f"Extensão não suportada: {ext} (aceito .json, .srt, .vtt)")


def palavras_do_json(d: dict) -> list[dict]:
    if d.get("palavras"):
        return d["palavras"]
    ws = []
    for s in d.get("segmentos", []):
        ws.extend(s.get("palavras", []))
    return ws


# ---------- escrita ----------

def escrever_blocos(blocos: list[dict], saida: Path, fonte: str = ""):
    garantir_pasta(saida.parent)
    ext = saida.suffix.lower()
    if ext == ".srt":
        txt = "\n".join(f"{i}\n{tempo_srt(b['inicio'])} --> {tempo_srt(b['fim'])}\n{b['texto']}\n" for i, b in enumerate(blocos, 1))
        saida.write_text(txt, encoding="utf-8")
    elif ext == ".vtt":
        txt = "WEBVTT\n\n" + "\n".join(f"{tempo_vtt(b['inicio'])} --> {tempo_vtt(b['fim'])}\n{b['texto']}\n" for b in blocos)
        saida.write_text(txt, encoding="utf-8")
    elif ext == ".json":
        salvar_json({"fonte": fonte, "legendas": [{"inicio": round(b["inicio"], 3), "fim": round(b["fim"], 3), "texto": b["texto"]} for b in blocos]}, saida)
    else:
        sys.exit(f"Extensão de saída não suportada: {ext} (aceito .json, .srt, .vtt)")


# ---------- comandos ----------

def cmd_converter(a):
    ent, sai = Path(a.entrada), Path(a.saida)
    blocos = ler_blocos(ent)
    fonte = ler_json(ent).get("fonte", str(ent)) if ent.suffix.lower() == ".json" and not isinstance(ler_json(ent), list) else str(ent)
    escrever_blocos(blocos, sai, fonte)
    print(f"ok {sai} ({len(blocos)} blocos)")


def cmd_palavras(a):
    ent = Path(a.entrada)
    d = ler_json(ent)
    ws = palavras_do_json(d)
    if not ws:
        sys.exit("Transcrição sem palavras (rodou sem word_timestamps?)")
    lista = [{"text": w["palavra"], "start": round(float(w["inicio"]), 3), "end": round(float(w["fim"]), 3),
              "startMs": int(round(float(w["inicio"]) * 1000)), "endMs": int(round(float(w["fim"]) * 1000))} for w in ws]
    sai = Path(a.saida) if a.saida else ent.with_name(ent.stem + ".palavras.json")
    garantir_pasta(sai.parent)
    salvar_json(lista, sai)
    print(f"ok {sai} ({len(lista)} palavras, {lista[0]['start']}s a {lista[-1]['end']}s)")


def _desloca(t: float, por: float) -> float:
    return round(max(0.0, t + por), 3)


def cmd_deslocar(a):
    ent, sai, por = Path(a.entrada), Path(a.saida), a.por
    if ent.suffix.lower() == ".json" and sai.suffix.lower() == ".json":
        d = ler_json(ent)
        if isinstance(d, dict) and ("segmentos" in d or "palavras" in d):
            for s in d.get("segmentos", []):
                s["inicio"], s["fim"] = _desloca(s["inicio"], por), _desloca(s["fim"], por)
                for w in s.get("palavras", []):
                    w["inicio"], w["fim"] = _desloca(w["inicio"], por), _desloca(w["fim"], por)
            # a lista plana pode compartilhar objetos com os segmentos; só desloca o que ainda não foi
            vistos = {id(w) for s in d.get("segmentos", []) for w in s.get("palavras", [])}
            for w in d.get("palavras", []):
                if id(w) not in vistos:
                    w["inicio"], w["fim"] = _desloca(w["inicio"], por), _desloca(w["fim"], por)
            for b in d.get("legendas", []):
                b["inicio"], b["fim"] = _desloca(b["inicio"], por), _desloca(b["fim"], por)
            d["deslocamento_s"] = round(d.get("deslocamento_s", 0.0) + por, 3)
            garantir_pasta(sai.parent)
            salvar_json(d, sai)
            print(f"ok {sai} (transcrição completa deslocada em {por:+.3f} s)")
            return
    blocos = ler_blocos(ent)
    for b in blocos:
        b["inicio"], b["fim"] = _desloca(b["inicio"], por), _desloca(b["fim"], por)
    escrever_blocos(blocos, sai, str(ent))
    print(f"ok {sai} ({len(blocos)} blocos deslocados em {por:+.3f} s)")


def normalizar(txt: str) -> str:
    txt = unicodedata.normalize("NFD", txt)
    txt = "".join(c for c in txt if unicodedata.category(c) != "Mn")
    txt = re.sub(r"[^\w\s]", " ", txt.casefold())
    return re.sub(r"\s+", " ", txt).strip()


def cmd_buscar(a):
    ent = Path(a.entrada)
    alvo = normalizar(a.texto)
    if not alvo:
        sys.exit("Texto de busca vazio")
    n_alvo = len(alvo.split())
    achados = []
    if ent.suffix.lower() == ".json":
        d = ler_json(ent)
        ws = palavras_do_json(d) if isinstance(d, dict) else []
        norm = [normalizar(w["palavra"]) for w in ws]
        # janela de n_alvo até n_alvo+2 palavras: pega frases mesmo com pontuação ou palavra colada.
        # A primeira e a última palavra buscadas precisam estar nas pontas da janela, senão a mesma
        # frase apareceria várias vezes (uma por palavra anterior).
        prim, ult = alvo.split()[0], alvo.split()[-1]
        for i in range(len(ws)):
            if prim not in norm[i]:
                continue
            for n in range(n_alvo, min(n_alvo + 3, len(ws) - i + 1)):
                frase = " ".join(norm[i:i + n])
                if alvo in frase and ult in norm[i + n - 1]:
                    achados.append((ws[i]["inicio"], ws[i + n - 1]["fim"], " ".join(w["palavra"] for w in ws[i:i + n]), "palavras"))
                    break
        blocos = blocos_do_json(d) if isinstance(d, dict) and (d.get("legendas") or d.get("segmentos")) else []
    else:
        blocos = ler_blocos(ent)
    for b in blocos:
        if alvo in normalizar(b["texto"]):
            achados.append((b["inicio"], b["fim"], b["texto"].replace("\n", " "), "bloco"))
    if not achados:
        print(f"nada encontrado pra \"{a.texto}\"")
        return
    achados.sort(key=lambda x: (x[0], x[3] != "palavras"))
    for ini, fim, txt, tipo in achados:
        print(f"{ini:8.3f} -> {fim:8.3f}  [{tipo}]  {txt}")
    print(f"{len(achados)} ocorrência(s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    pc = sub.add_parser("converter", help="json/srt/vtt -> srt/vtt/json")
    pc.add_argument("entrada")
    pc.add_argument("-o", "--saida", required=True)
    pc.set_defaults(fn=cmd_converter)
    pp = sub.add_parser("palavras", help="lista plana de palavras pra Remotion/HyperFrames")
    pp.add_argument("entrada", help="transcricao .json")
    pp.add_argument("-o", "--saida", help="padrao <nome>.palavras.json ao lado da entrada")
    pp.set_defaults(fn=cmd_palavras)
    pd = sub.add_parser("deslocar", help="soma segundos a todos os tempos")
    pd.add_argument("entrada")
    pd.add_argument("--por", type=float, required=True, help="segundos (negativo adianta)")
    pd.add_argument("-o", "--saida", required=True)
    pd.set_defaults(fn=cmd_deslocar)
    pb = sub.add_parser("buscar", help="acha palavra ou frase e mostra os tempos")
    pb.add_argument("entrada", help="transcricao .json (ou .srt/.vtt, só por bloco)")
    pb.add_argument("texto")
    pb.set_defaults(fn=cmd_buscar)
    a = ap.parse_args()
    if not Path(a.entrada).exists():
        sys.exit(f"Não achei {a.entrada}")
    a.fn(a)


if __name__ == "__main__":
    main()
