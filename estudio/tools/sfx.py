#!/usr/bin/env python
"""Efeitos sonoros simples, mixagem e sincronização por timestamps (numpy + soundfile).

  python tools/sfx.py gerar [--pasta assets/efeitos]        # cria whoosh, pop, clique, ding, boom, blip, tick
  python tools/sfx.py tom --freq 440 --dur 0.3 -o tom.wav    # um tom qualquer
  python tools/sfx.py silencio --duracao 5 -o base.wav
  python tools/sfx.py mixar eventos.json -o renders/sfx.wav [--base musica.wav] [--duracao 5]
     eventos.json = [{"t": 0.5, "som": "assets/efeitos/whoosh.wav", "ganho_db": -6}, ...]
     "som" pode ser um nome gerado (whoosh, pop...) ou o caminho de um arquivo.
Nada aqui chama serviço externo.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, garantir_pasta

SR = 48000


def _env(n, ataque=0.005, decai=0.2, sr=SR):
    t = np.arange(n) / sr
    a = np.clip(t / max(ataque, 1e-4), 0, 1)
    d = np.exp(-t / max(decai, 1e-4))
    return a * d


def _norm(x, pico=0.8):
    m = np.max(np.abs(x)) or 1.0
    return (x / m * pico).astype(np.float32)


def whoosh(dur=0.45, sr=SR, seed=1):
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    ruido = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    # média móvel com janela que encolhe: o ruído vai de grave pra agudo
    janela = np.linspace(40, 4, n).astype(int)
    acc = np.cumsum(np.concatenate([[0.0], ruido]))
    idx = np.arange(n)
    lo = np.maximum(0, idx - janela)
    out = (acc[idx + 1] - acc[lo]) / (idx + 1 - lo)
    out *= np.sin(np.pi * t) ** 1.5
    return _norm(out)


def pop(dur=0.12, sr=SR):
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = 600 * np.exp(-t * 25) + 120
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, 0.001, 0.04))


def clique(dur=0.05, sr=SR, seed=2):
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    t = np.arange(n) / sr
    return _norm(rng.standard_normal(n) * _env(n, 0.0005, 0.006) + 0.6 * np.sin(2 * np.pi * 2200 * t) * _env(n, 0.0005, 0.01))


def ding(dur=0.9, sr=SR, freq=1320):
    n = int(dur * sr)
    t = np.arange(n) / sr
    x = (np.sin(2 * np.pi * freq * t)
         + 0.4 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t * 6)
         + 0.2 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t * 10))
    return _norm(x * _env(n, 0.002, 0.3))


def boom(dur=0.8, sr=SR, seed=3):
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = 90 * np.exp(-t * 6) + 35
    corpo = np.sin(2 * np.pi * np.cumsum(f) / sr)
    ruido = rng.standard_normal(n) * np.exp(-t * 30) * 0.3
    return _norm((corpo + ruido) * _env(n, 0.003, 0.25))


def blip(dur=0.15, sr=SR, freq=880):
    n = int(dur * sr)
    t = np.arange(n) / sr
    x = np.sign(np.sin(2 * np.pi * freq * t)) * 0.3 + np.sin(2 * np.pi * freq * t)
    return _norm(x * _env(n, 0.002, 0.05))


def tick(dur=0.03, sr=SR):
    n = int(dur * sr)
    t = np.arange(n) / sr
    return _norm(np.sin(2 * np.pi * 3000 * t) * _env(n, 0.0005, 0.005))


def tom(freq=440.0, dur=0.3, sr=SR):
    n = int(dur * sr)
    t = np.arange(n) / sr
    return _norm(np.sin(2 * np.pi * freq * t) * _env(n, 0.01, dur / 2))


GERADORES = {"whoosh": whoosh, "pop": pop, "clique": clique, "ding": ding, "boom": boom, "blip": blip, "tick": tick}


def carregar(caminho: str | Path, sr=SR) -> np.ndarray:
    """Lê wav/flac/ogg como mono float32 no SR do estúdio (reamostra com librosa se precisar)."""
    x, sr_in = sf.read(str(caminho), dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if sr_in != sr:
        import librosa
        x = librosa.resample(x, orig_sr=sr_in, target_sr=sr)
    return x.astype(np.float32)


def mixar(eventos: list[dict], saida: Path, base: Path | None, dur_total: float | None, sr=SR):
    if base:
        mix = carregar(base, sr).copy()
    else:
        if dur_total is None:
            dur_total = max(e["t"] for e in eventos) + 2.0
        mix = np.zeros(int(dur_total * sr), dtype=np.float32)
    for e in eventos:
        som = e["som"]
        x = GERADORES[som]() if som in GERADORES else carregar(som, sr)
        g = 10 ** (e.get("ganho_db", 0) / 20)
        i0 = int(round(e["t"] * sr))
        if i0 + len(x) > len(mix):
            mix = np.concatenate([mix, np.zeros(i0 + len(x) - len(mix), dtype=np.float32)])
        mix[i0:i0 + len(x)] += x * g
    pico = float(np.max(np.abs(mix))) if len(mix) else 0.0
    if pico > 0.98:  # evita clipping mantendo as relações entre os sons
        mix = mix / pico * 0.98
        print(f"aviso: mix abaixada em {20*np.log10(pico/0.98):.1f} dB pra não clipar", file=sys.stderr)
    garantir_pasta(saida.parent)
    sf.write(str(saida), mix, sr, subtype="PCM_16")
    print(f"ok {saida} ({len(mix)/sr:.2f}s, {len(eventos)} eventos)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gerar")
    g.add_argument("--pasta", default=str(ESTUDIO / "assets" / "efeitos"))
    t = sub.add_parser("tom")
    t.add_argument("--freq", type=float, default=440)
    t.add_argument("--dur", type=float, default=0.3)
    t.add_argument("-o", required=True)
    m = sub.add_parser("mixar")
    m.add_argument("eventos")
    m.add_argument("-o", required=True)
    m.add_argument("--base")
    m.add_argument("--duracao", type=float)
    s = sub.add_parser("silencio")
    s.add_argument("--duracao", type=float, required=True)
    s.add_argument("-o", required=True)
    a = ap.parse_args()

    if a.cmd == "gerar":
        pasta = garantir_pasta(a.pasta)
        for nome, fn in GERADORES.items():
            sf.write(str(pasta / f"{nome}.wav"), fn(), SR, subtype="PCM_16")
        print("gerados em", pasta, ":", ", ".join(GERADORES))
    elif a.cmd == "tom":
        garantir_pasta(Path(a.o).parent)
        sf.write(a.o, tom(a.freq, a.dur), SR, subtype="PCM_16")
        print("ok", a.o)
    elif a.cmd == "silencio":
        garantir_pasta(Path(a.o).parent)
        sf.write(a.o, np.zeros(int(a.duracao * SR), dtype=np.float32), SR, subtype="PCM_16")
        print("ok", a.o)
    elif a.cmd == "mixar":
        eventos = json.loads(Path(a.eventos).read_text(encoding="utf-8"))
        mixar(eventos, Path(a.o), Path(a.base) if a.base else None, a.duracao)


if __name__ == "__main__":
    main()
