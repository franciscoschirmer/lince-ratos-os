#!/usr/bin/env python
"""Batidas, picos de ataque e curva de energia de um áudio ou vídeo (librosa), com gráfico.

Uso:
  python tools/batidas.py originais/video.mp4
  python tools/batidas.py assets/musicas/trilha.wav --saida-json transcricoes/trilha.batidas.json --grafico previews/trilha_waveform.png
  python tools/batidas.py trilha.wav --sem-grafico

Saídas padrão: transcricoes/<nome>.batidas.json e previews/<nome>_waveform.png.
JSON: {"fonte","duracao","sr","tempo_bpm","pico_dbfs","batidas":[s...],"picos":[s...],
       "energia":{"passo_s":...,"valores":[...]},"aviso":...}
  batidas = tempos das batidas (beat_track), picos = ataques (onset_detect), energia = RMS por janela.
O gráfico usa matplotlib se estiver instalado; senão desenha com PIL (sem dependência nova).
Tudo é detecção automática: ponto de partida, não verdade. Conferir no áudio antes de editar em cima.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, ffmpeg, garantir_pasta, probe, salvar_json

AVISO = "detecção automática: ponto de partida, conferir no áudio antes de editar"


def carregar_mono(caminho: Path) -> tuple[np.ndarray, int]:
    """Decodifica qualquer arquivo (wav, mp3, mp4, mov...) pra float32 mono no sample rate original."""
    info = probe(caminho)
    sr = 48000
    for s in info.get("streams", []):
        if s.get("codec_type") == "audio" and s.get("sample_rate"):
            sr = int(s["sample_rate"])
            break
    else:
        sys.exit(f"{caminho} não tem trilha de áudio")
    cmd = [ffmpeg(), "-v", "error", "-i", str(caminho), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-acodec", "pcm_f32le", "-"]
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode != 0:
        sys.stderr.write(res.stderr.decode("utf-8", "replace")[-2000:])
        sys.exit("ffmpeg não conseguiu decodificar o áudio")
    y = np.frombuffer(res.stdout, dtype=np.float32)
    if len(y) == 0:
        sys.exit("áudio vazio")
    return y, sr


def analisar(y: np.ndarray, sr: int, hop: int = 512) -> dict:
    import librosa

    dur = len(y) / sr
    pico = float(np.max(np.abs(y)))
    pico_db = 20 * np.log10(pico) if pico > 0 else -np.inf
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    forca = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    picos = librosa.onset.onset_detect(onset_envelope=forca, sr=sr, hop_length=hop, units="time")
    try:
        tempo, batidas = librosa.beat.beat_track(onset_envelope=forca, sr=sr, hop_length=hop, units="time")
        bpm = float(np.atleast_1d(tempo)[0])
    except Exception as e:  # áudio muito curto ou sem pulso
        print(f"aviso: beat_track não achou pulso ({type(e).__name__}); seguindo sem batidas", file=sys.stderr)
        bpm, batidas = 0.0, np.array([])
    return {
        "duracao": round(dur, 3),
        "sr": sr,
        "tempo_bpm": round(bpm, 2),
        "pico_dbfs": round(float(pico_db), 2) if np.isfinite(pico_db) else None,
        "batidas": [round(float(t), 3) for t in batidas],
        "picos": [round(float(t), 3) for t in picos],
        "energia": {"passo_s": round(hop / sr, 6), "valores": [round(float(v), 5) for v in rms]},
    }


def grafico_pil(y: np.ndarray, sr: int, dados: dict, saida: Path, largura=1600, altura=420):
    from PIL import Image, ImageDraw
    from _quadros import fonte

    img = Image.new("RGB", (largura, altura), (18, 18, 22))
    d = ImageDraw.Draw(img)
    meio = altura // 2
    amp = (altura // 2) - 30
    n = len(y)
    pico = float(np.max(np.abs(y))) or 1.0
    por_col = max(1, n // largura)
    # forma de onda: min e max de cada coluna de pixels
    for x in range(largura):
        i0 = x * por_col
        i1 = min(n, i0 + por_col)
        if i0 >= n:
            break
        fat = y[i0:i1]
        lo = int(meio - fat.min() / pico * amp)
        hi = int(meio - fat.max() / pico * amp)
        d.line([(x, hi), (x, lo)], fill=(70, 140, 220))
    # RMS por cima (escala própria, do centro pra cima)
    rms = np.array(dados["energia"]["valores"])
    if len(rms) > 1:
        rmax = rms.max() or 1.0
        pts = [(int(i / (len(rms) - 1) * (largura - 1)), int(meio - v / rmax * amp)) for i, v in enumerate(rms)]
        d.line(pts, fill=(255, 190, 60), width=2)
    dur = dados["duracao"] or 1.0
    for t in dados["picos"]:
        x = int(t / dur * (largura - 1))
        d.line([(x, 8), (x, 22)], fill=(120, 255, 120), width=1)
    for t in dados["batidas"]:
        x = int(t / dur * (largura - 1))
        d.line([(x, 24), (x, altura - 24)], fill=(255, 80, 80), width=1)
    f = fonte(13)
    passo = 1.0 if dur <= 30 else (5.0 if dur <= 180 else 30.0)
    t = 0.0
    while t <= dur:
        x = int(t / dur * (largura - 1))
        d.line([(x, altura - 22), (x, altura - 16)], fill=(200, 200, 200))
        d.text((x + 2, altura - 16), f"{t:g}s", font=f, fill=(200, 200, 200))
        t += passo
    d.text((6, altura - 40), f"{Path(dados['fonte']).name}  |  {dados['tempo_bpm']} bpm  |  {len(dados['batidas'])} batidas (vermelho)  |  "
           f"{len(dados['picos'])} picos (verde)  |  RMS laranja  |  pico {dados['pico_dbfs']} dBFS", font=f, fill=(230, 230, 230))
    img.save(saida)


def grafico_mpl(y: np.ndarray, sr: int, dados: dict, saida: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t = np.arange(len(y)) / sr
    fig, ax = plt.subplots(figsize=(16, 4.2), dpi=100)
    ax.plot(t, y, color="#4a8cdc", linewidth=0.4, label="onda")
    rms = np.array(dados["energia"]["valores"])
    tr = np.arange(len(rms)) * dados["energia"]["passo_s"]
    ax.plot(tr, rms / (rms.max() or 1.0) * (np.max(np.abs(y)) or 1.0), color="#ffbe3c", linewidth=1.5, label="RMS (escala relativa)")
    for b in dados["batidas"]:
        ax.axvline(b, color="#ff5050", linewidth=0.8, alpha=0.8)
    for p in dados["picos"]:
        ax.plot(p, 0.98 * (np.max(np.abs(y)) or 1.0), marker="v", color="#78ff78", markersize=4)
    ax.set_xlim(0, dados["duracao"])
    ax.set_xlabel("segundos")
    ax.set_title(f"{Path(dados['fonte']).name}  |  {dados['tempo_bpm']} bpm  |  {len(dados['batidas'])} batidas  |  {len(dados['picos'])} picos  |  pico {dados['pico_dbfs']} dBFS")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(saida)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo", help="audio ou video")
    ap.add_argument("--saida-json", help="JSON de saida (padrao transcricoes/<nome>.batidas.json)")
    ap.add_argument("--grafico", help="PNG de saida (padrao previews/<nome>_waveform.png)")
    ap.add_argument("--sem-grafico", action="store_true", help="não desenha o PNG")
    ap.add_argument("--hop", type=int, default=512, help="passo da análise em amostras (padrao 512)")
    a = ap.parse_args()

    arq = Path(a.arquivo)
    if not arq.exists():
        sys.exit(f"Não achei {arq}")
    y, sr = carregar_mono(arq)
    dados = {"fonte": str(arq), **analisar(y, sr, a.hop), "aviso": AVISO}

    saida_json = Path(a.saida_json) if a.saida_json else ESTUDIO / "transcricoes" / f"{arq.stem}.batidas.json"
    garantir_pasta(saida_json.parent)
    salvar_json(dados, saida_json)

    grafico = None
    if not a.sem_grafico:
        grafico = Path(a.grafico) if a.grafico else ESTUDIO / "previews" / f"{arq.stem}_waveform.png"
        garantir_pasta(grafico.parent)
        try:
            import matplotlib  # noqa: F401
            grafico_mpl(y, sr, dados, grafico)
            motor = "matplotlib"
        except ImportError:
            grafico_pil(y, sr, dados, grafico)
            motor = "PIL"

    print(f"{arq.name}: {dados['duracao']:.2f} s, {sr} Hz, pico {dados['pico_dbfs']} dBFS")
    print(f"  tempo estimado: {dados['tempo_bpm']} bpm | {len(dados['batidas'])} batidas | {len(dados['picos'])} picos de ataque")
    print(f"  json: {saida_json}")
    if grafico:
        print(f"  grafico ({motor}): {grafico}")
    print(f"  {AVISO}")


if __name__ == "__main__":
    main()
