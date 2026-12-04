"""Acha as pausas de um bruto de fala pra câmera e devolve os trechos que ficam.

uso: python cortar_pausas.py bruto.wav palavras-bruto.json --min 0.30 --folga 0.08 [--ini 0] [--fim X] [--offset 0]

Pausa = trecho abaixo de (pico - 30 dB) por pelo menos --min s, medido em janelas de 10 ms.
Cada pausa encolhe pra 2x --folga. Escreve trechos.json com:
  trechos: [[src_ini, src_fim], ...]
  palavras: as palavras do Whisper já no tempo do vídeo final (+ --offset)
"""
import argparse, json, wave
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav"); ap.add_argument("palavras")
    ap.add_argument("--min", type=float, default=0.30)
    ap.add_argument("--folga", type=float, default=0.08)
    ap.add_argument("--ini", type=float, default=0.0)
    ap.add_argument("--fim", type=float, default=None)
    ap.add_argument("--offset", type=float, default=0.0)
    ap.add_argument("-o", default="trechos.json")
    a = ap.parse_args()
    w = wave.open(a.wav); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    if w.getnchannels() > 1:
        x = x.reshape(-1, w.getnchannels()).mean(1)
    h = int(sr * 0.01); n = len(x) // h
    e = np.array([20 * np.log10(np.sqrt((x[i * h:(i + 1) * h] ** 2).mean()) + 1e-9) for i in range(n)])
    thr = np.percentile(e, 95) - 30
    fim = a.fim if a.fim else n / 100
    pausas, i = [], 0
    while i < n:
        if e[i] <= thr:
            j = i
            while j < n and e[j] <= thr: j += 1
            if (j - i) / 100 >= a.min: pausas.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    trechos, cur = [], a.ini
    for p0, p1 in pausas:
        if p1 <= a.ini or p0 >= fim: continue
        c0, c1 = p0 + a.folga, p1 - a.folga
        if c0 > cur: trechos.append([round(cur, 3), round(c0, 3)])
        cur = max(cur, c1)
    if cur < fim: trechos.append([round(cur, 3), round(fim, 3)])

    def mapa(t):
        acc = a.offset
        for s0, s1 in trechos:
            if t < s0: return acc  # caiu numa pausa: encosta no começo do próximo
            if t <= s1: return acc + (t - s0)
            acc += s1 - s0
        return acc
    pal = json.load(open(a.palavras, encoding="utf8"))
    out = [{"txt": p["txt"], "ini": round(mapa(p["ini"]), 2), "fim": round(mapa(p["fim"]), 2)}
           for p in pal if a.ini <= p["ini"] < fim]
    dur = sum(s1 - s0 for s0, s1 in trechos)
    json.dump({"trechos": trechos, "palavras": out, "duracao": round(dur, 3)},
              open(a.o, "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print(f"{len(pausas)} pausas, {len(trechos)} trechos, {n/100:.2f}s -> {dur:.2f}s")
    print(" ".join(f"{p['txt']}@{p['ini']:.2f}" for p in out))


if __name__ == "__main__":
    main()
