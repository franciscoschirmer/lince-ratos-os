"""Trilha de teste cinematográfica e escura (drone grave, pulso, cordas sintéticas crescendo).

Serve pra montar e conferir o ritmo; a trilha de verdade entra no Instagram ou vem do Francisco.

uso: python gerar_trilha.py saida.wav --dur 18.5 --entrada 1.4 --silencio 8.1:8.55 --cartela 15.95
"""
import argparse, wave
import numpy as np

SR = 48000


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    try:
        from scipy.signal import lfilter
        return lfilter([1 - a], [1, -a], x)
    except ImportError:
        pass
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def env(t, pts):
    xs, ys = zip(*pts)
    return np.interp(t, xs, ys)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("saida")
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--entrada", type=float, default=0.0, help="onde o palco entra (sobe a trilha)")
    ap.add_argument("--silencio", action="append", default=[], help="ini:fim de silêncio total")
    ap.add_argument("--cartela", type=float, default=None)
    ap.add_argument("--bpm", type=float, default=68)
    a = ap.parse_args()

    n = int(a.dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)

    # drone em Lá: A1, A2, E3 com batimento lento
    drone = (np.sin(2 * np.pi * 55 * t) * 0.55 + np.sin(2 * np.pi * 110.3 * t) * 0.35
             + np.sin(2 * np.pi * 164.6 * t) * 0.18) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * t))
    drone *= env(t, [(0, 0), (0.6, 0.7), (a.entrada, 0.8), (a.dur, 1.0)])

    # pulso grave (batida dupla, tipo coração) a partir da entrada do palco
    pulso = np.zeros(n)
    beat = 60 / a.bpm
    k = np.arange(int(0.35 * SR)) / SR
    thump = np.sin(2 * np.pi * (48 + 30 * np.exp(-k * 30)) * k) * np.exp(-k * 9)
    tb = a.entrada
    fim_pulso = a.cartela if a.cartela else a.dur
    while tb < fim_pulso - 0.2:
        for off, g in ((0, 1.0), (0.22, 0.55)):
            i = int((tb + off) * SR)
            j = min(n, i + len(thump))
            pulso[i:j] += thump[: j - i] * g
        tb += beat

    # cordas: serras desafinadas em Lá menor, filtradas, crescendo até a cartela
    cordas = np.zeros(n)
    for f in (220.0, 261.63, 329.63, 440.0):
        for d in (-0.6, 0.0, 0.7):
            ph = rng.uniform(0, 1)
            cordas += 2 * (((f + d) * t + ph) % 1.0) - 1
    cordas = lp(lp(cordas / 12, 900), 1400)
    alvo = a.cartela if a.cartela else a.dur
    cordas *= env(t, [(0, 0), (a.entrada, 0.0), (a.entrada + 1.5, 0.35), (alvo, 0.9), (a.dur, 0.6)])

    # sopro de ar (ruído filtrado) pro bastidor
    ar = lp(rng.normal(0, 1, n), 500) * 0.08 * env(t, [(0, 0.6), (a.entrada, 1.0), (a.entrada + 1, 0.3), (a.dur, 0.3)])

    mix = drone * 0.5 + pulso * 0.9 + cordas * 0.8 + ar

    # silêncios totais (com rampa curta)
    g = np.ones(n)
    for s in a.silencio:
        i0, i1 = (float(v) for v in s.split(":"))
        g *= 1 - env(t, [(0, 0), (i0 - 0.06, 0), (i0, 1), (i1, 1), (i1 + 0.04, 0), (a.dur + 1, 0)])
    mix *= g
    mix *= env(t, [(0, 0), (0.05, 1), (a.dur - 0.8, 1), (a.dur, 0)])
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.9

    st = np.stack([mix, mix], 1)
    with wave.open(a.saida, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print("ok", a.saida, f"{a.dur:.2f}s")


if __name__ == "__main__":
    main()
