"""Mede a batida de uma trilha (ou do áudio de um vídeo): BPM, intervalo entre batidas e a grade de cortes.

Uso: python batidas.py trilha.wav [--inicio 0.0]
Saída: BPM estimado, duração da batida em segundos, e os primeiros tempos fortes (pra "in"/"dur" do plano).
Sem librosa: envelope de energia (RMS em janelas de 10 ms), diferença positiva (onset), autocorrelação
entre 50 e 180 BPM, fase pela soma dos onsets na grade.
"""
import argparse, subprocess, numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("arquivo"); ap.add_argument("--inicio", type=float, default=0.0)
a = ap.parse_args()
SR = 22050
raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", a.arquivo, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
dur = len(x) / SR
hop = int(SR * 0.010)
n = len(x) // hop
rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
env = np.log(rms + 1e-6)
onset = np.maximum(0, np.diff(env)); onset -= onset.mean()
lags = np.arange(int(60 / 180 / 0.010), int(60 / 50 / 0.010))
ac = np.array([np.dot(onset[:-l], onset[l:]) / (len(onset) - l) for l in lags])
# prefere o lag com maior autocorrelação, somando o dobro (harmônico) pra estabilizar
pontos = ac.copy()
for i, l in enumerate(lags):
    if 2 * l - lags[0] < len(ac): pontos[i] += 0.5 * ac[2 * l - lags[0]]
lag = lags[int(np.argmax(pontos))]; bat = lag * 0.010
# fase: desloca a grade e vê onde os onsets somam mais
melhor, fase = -1e9, 0.0
for f in np.arange(0, bat, 0.010):
    grade = np.arange(f, dur, bat); idx = (grade / 0.010).astype(int); idx = idx[idx < len(onset)]
    s = onset[idx].sum()
    if s > melhor: melhor, fase = s, f
grade = np.arange(fase, dur, bat)
print(f"{a.arquivo}: {dur:.2f} s · batida {bat:.3f} s ({60 / bat:.1f} BPM) · fase {fase:.2f} s")
print("tempos fortes:", " ".join(f"{t:.2f}" for t in grade[:24]))
print("alternativas (lag, força):", ", ".join(f"{l * 0.010:.2f}s/{v:.2f}" for l, v in sorted(zip(lags, pontos), key=lambda p: -p[1])[:5]))
