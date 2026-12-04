"""Corta os trechos da fala do plano, trata a voz e transcreve palavra a palavra.

uso: python preparar_fala.py <pasta>/plano.json

Gera na pasta do plano:
  voz-crua.wav     os trechos colados, sem tratamento (é dele que sai a transcrição)
  voz.wav          a voz tratada que entra no mix (o montar_takes.py usa se existir)
  palavras.json    [{"txt", "ini", "fim"}] já no tempo do vídeo final (soma fala.ini)

Tratamento pensado pra som de palestra captado da plateia (PA + sala): RNNoise, corte de
graves e do "embolado" (200-500 Hz), presença em 3-5 kHz, expansor curto pra encurtar a
cauda da sala, compressor e de-esser. RNNoise cospe NaN no fim: saneado em numpy.
"""
import json, os, subprocess, sys, wave
import numpy as np

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELO_RNN = os.path.join(os.path.dirname(SK), "edicao-completa", "modelos", "sh.rnnn")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8", errors="replace")
    if r.returncode != 0:
        print(r.stderr[-3000:]); sys.exit(1)


def ler(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return a, w.getframerate()


def gravar(path, a, sr):
    a = np.nan_to_num(a, nan=0.0, posinf=0.0, neginf=0.0)
    a = np.clip(a, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def main():
    plano = sys.argv[1]
    pasta = os.path.dirname(os.path.abspath(plano))
    p = json.load(open(plano, encoding="utf8"))
    fl = p["fala"]
    src = os.path.join(p["brutos"], fl["arquivo"])
    fc, partes = [], []
    for k, tr in enumerate(fl["trechos"]):
        if isinstance(tr, dict):
            fc.append(f"aevalsrc=0:c=mono:s=48000:d={tr['silencio']}[s{k}]")
        else:
            fc.append(f"[0:{fl.get('stream', 1)}]atrim={tr[0]}:{tr[1]},asetpts=N/SR/TB,"
                      f"aformat=sample_rates=48000:channel_layouts=mono,afade=t=in:d=0.012,"
                      f"afade=t=out:st={tr[1]-tr[0]-0.015:.3f}:d=0.015[s{k}]")
        partes.append(f"[s{k}]")
    fc.append("".join(partes) + f"concat=n={len(partes)}:v=0:a=1[o]")
    crua = os.path.join(pasta, "voz-crua.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc), "-map", "[o]", crua])

    # tratamento
    rnn = MODELO_RNN.replace("\\", "/").replace(":", "\\:")
    cadeia = (f"highpass=f=110,arnndn=m='{rnn}':mix=0.85,afftdn=nf=-28:nr=10,"
              "equalizer=f=320:t=q:w=1.1:g=-5,equalizer=f=180:t=q:w=1:g=-2,"
              "equalizer=f=3600:t=q:w=1.3:g=4,highshelf=f=8000:g=2,"
              "agate=threshold=0.018:ratio=2.2:attack=3:release=110:range=0.35,"
              "acompressor=threshold=-24dB:ratio=3.5:attack=4:release=80:makeup=3,"
              "deesser=i=0.35,alimiter=limit=0.89")
    bruto_trat = os.path.join(pasta, "_voz-trat-nan.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", crua, "-af", cadeia, "-ar", "48000", "-ac", "1", bruto_trat])
    a, sr = ler(bruto_trat)
    gravar(os.path.join(pasta, "voz.wav"), a, sr)
    os.remove(bruto_trat)

    # transcrição da voz crua (a limpeza confunde o Whisper)
    from faster_whisper import WhisperModel
    c, sr = ler(crua)
    idx = (np.arange(0, len(c), sr / 16000)).astype(int)
    c16 = c[idx[idx < len(c)]]
    m = WhisperModel("large-v3", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(c16, language="pt", word_timestamps=True, vad_filter=False)
    out = []
    dur = len(c) / sr
    for s in segs:
        for w in s.words:
            if w.start > dur:  # alucinação no rabo
                continue
            out.append({"txt": w.word.strip(), "ini": round(w.start + fl["ini"], 3), "fim": round(w.end + fl["ini"], 3)})
    json.dump(out, open(os.path.join(pasta, "palavras.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print(f"ok voz {dur:.2f}s, {len(out)} palavras")
    print(" ".join(f"{w['txt']}@{w['ini']:.2f}" for w in out))


if __name__ == "__main__":
    main()
