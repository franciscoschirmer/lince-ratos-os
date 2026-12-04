#!/usr/bin/env python
"""Transcreve vídeo ou áudio com faster-whisper local (português por padrão).

Uso:
  python tools/transcrever.py originais/video.mp4
  python tools/transcrever.py originais/video.mp4 --modelo medium --dispositivo cpu
  python tools/transcrever.py a.mp4 b.wav --saida transcricoes/ --idioma pt

Gera em transcricoes/<nome>/: <nome>.txt, .srt, .vtt, .json (segmentos + palavras com
início, fim e probabilidade) e .meta.json (modelo, dispositivo, tempos).
A transcrição original nunca é sobrescrita por correção: correções vão em <nome>.correcoes.json.
Timestamps ficam presos ao arquivo original, inclusive com o VAD filtrando silêncio.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, duracao, ffmpeg, garantir_pasta, rodar, salvar_json, tempo_srt, tempo_vtt


def _dlls_cuda_no_path():
    """Se as DLLs do CUDA (cuBLAS/cuDNN) vieram por pip no venv, deixa o Windows achá-las."""
    base = Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"
    if not base.is_dir():
        return
    for sub in ("cublas", "cudnn", "cuda_runtime", "cuda_nvrtc"):
        d = base / sub / "bin"
        if d.is_dir():
            os.environ["PATH"] = str(d) + os.pathsep + os.environ.get("PATH", "")
            if hasattr(os, "add_dll_directory"):
                os.add_dll_directory(str(d))


def escolher_dispositivo(pedido: str) -> tuple[str, str]:
    """Devolve (device, compute_type). auto tenta CUDA e cai pra CPU."""
    if pedido == "cpu":
        return "cpu", "int8"
    if pedido == "cuda":
        return "cuda", "int8_float16"
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            return "cuda", "int8_float16"
    except Exception:
        pass
    return "cpu", "int8"


def extrair_wav(entrada: Path, destino: Path) -> Path:
    """Áudio mono 16 kHz, o que o Whisper espera. Mantém o tempo 0 igual ao do vídeo."""
    wav = destino / (entrada.stem + ".16k.wav")
    rodar([ffmpeg(), "-y", "-v", "error", "-i", str(entrada), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
    return wav


def segmentar_legenda(palavras: list[dict], max_chars: int, max_dur: float) -> list[dict]:
    """Quebra a lista de palavras em blocos de legenda curtos, respeitando pontuação."""
    blocos: list[dict] = []
    atual: list[dict] = []

    def fechar():
        if atual:
            blocos.append({"inicio": atual[0]["inicio"], "fim": atual[-1]["fim"], "texto": " ".join(w["palavra"] for w in atual).strip()})
            atual.clear()

    for w in palavras:
        texto_atual = " ".join(x["palavra"] for x in atual)
        if atual and (len(texto_atual) + 1 + len(w["palavra"]) > max_chars or w["inicio"] - atual[0]["inicio"] > max_dur):
            fechar()
        atual.append(w)
        # fim de frase fecha o bloco (com pelo menos 2 palavras, pra não sobrar bloco de uma sílaba)
        if w["palavra"].rstrip().endswith((".", "?", "!")) and len(atual) >= 2:
            fechar()
    fechar()
    return blocos


def transcrever(entrada: Path, saida_raiz: Path, modelo: str, dispositivo: str, idioma: str, max_chars: int, max_dur: float, beam: int) -> dict:
    from faster_whisper import WhisperModel

    nome = entrada.stem
    pasta = garantir_pasta(saida_raiz / nome)
    wav = extrair_wav(entrada, pasta)
    dur = duracao(wav)

    device, compute = escolher_dispositivo(dispositivo)
    t0 = time.time()
    try:
        model = WhisperModel(modelo, device=device, compute_type=compute)
    except Exception as e:  # CUDA sem DLL, memória curta etc.: volta pra CPU e avisa
        if device == "cuda":
            print(f"CUDA indisponível ({type(e).__name__}: {str(e)[:120]}). Usando CPU.", file=sys.stderr)
            device, compute = "cpu", "int8"
            model = WhisperModel(modelo, device=device, compute_type=compute)
        else:
            raise
    t_carga = time.time() - t0

    # O áudio vai decodificado (numpy): o faster-whisper 1.2.1 chama o PyAV 19 com um argumento
    # que não existe mais (metadata_errors). Decodificando aqui, nenhuma versão de PyAV atrapalha.
    import soundfile as sf
    audio, sr = sf.read(str(wav), dtype="float32", always_2d=True)
    audio = audio.mean(axis=1)
    if sr != 16000:
        sys.exit(f"wav intermediário em {sr} Hz, esperava 16000")

    t1 = time.time()
    try:
        segs_iter, info = model.transcribe(
            audio,
            language=idioma,
            task="transcribe",
            beam_size=beam,
            word_timestamps=True,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500},
            condition_on_previous_text=False,
        )
        segmentos: list[dict] = []
        palavras: list[dict] = []
        for s in segs_iter:
            ws = []
            for w in (s.words or []):
                item = {"palavra": w.word.strip(), "inicio": round(w.start, 3), "fim": round(w.end, 3), "probabilidade": round(w.probability, 3)}
                ws.append(item)
                palavras.append(item)
            segmentos.append({
                "id": s.id, "inicio": round(s.start, 3), "fim": round(s.end, 3), "texto": s.text.strip(),
                "prob_sem_fala": round(s.no_speech_prob, 3), "logprob_medio": round(s.avg_logprob, 3), "palavras": ws,
            })
    except RuntimeError as e:
        if device == "cuda":
            print(f"CUDA falhou no meio ({str(e)[:120]}). Refazendo na CPU.", file=sys.stderr)
            return transcrever(entrada, saida_raiz, modelo, "cpu", idioma, max_chars, max_dur, beam)
        raise
    t_transc = time.time() - t1

    texto = "\n".join(s["texto"] for s in segmentos)
    (pasta / f"{nome}.txt").write_text(texto + "\n", encoding="utf-8")

    if palavras:
        blocos = segmentar_legenda(palavras, max_chars, max_dur)
    else:
        blocos = [{"inicio": s["inicio"], "fim": s["fim"], "texto": s["texto"]} for s in segmentos]
    srt = "\n".join(f"{i}\n{tempo_srt(b['inicio'])} --> {tempo_srt(b['fim'])}\n{b['texto']}\n" for i, b in enumerate(blocos, 1))
    (pasta / f"{nome}.srt").write_text(srt, encoding="utf-8")
    vtt = "WEBVTT\n\n" + "\n".join(f"{tempo_vtt(b['inicio'])} --> {tempo_vtt(b['fim'])}\n{b['texto']}\n" for b in blocos)
    (pasta / f"{nome}.vtt").write_text(vtt, encoding="utf-8")

    dados = {
        "fonte": str(entrada), "duracao": round(dur, 3), "idioma": info.language, "prob_idioma": round(info.language_probability, 3),
        "modelo": modelo, "dispositivo": device, "compute_type": compute,
        "segmentos": segmentos, "palavras": palavras, "legendas": blocos,
    }
    salvar_json(dados, pasta / f"{nome}.json")
    meta = {
        "fonte": str(entrada), "modelo": modelo, "dispositivo": device, "compute_type": compute, "idioma": idioma,
        "duracao_audio_s": round(dur, 2), "tempo_carga_s": round(t_carga, 1), "tempo_transcricao_s": round(t_transc, 1),
        "velocidade": f"{dur / max(t_transc, 0.01):.1f}x tempo real", "vad": "silero (faster-whisper), min_silence 500 ms",
        "word_timestamps": True, "saidas": [str(pasta / f"{nome}{ext}") for ext in (".txt", ".srt", ".vtt", ".json")],
        "aviso": "tempos por palavra são estimativas; conferir em trechos reais antes de cortar",
    }
    salvar_json(meta, pasta / f"{nome}.meta.json")
    wav.unlink(missing_ok=True)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="+", help="vídeos ou áudios")
    ap.add_argument("--saida", default=str(ESTUDIO / "transcricoes"), help="pasta raiz das transcrições")
    ap.add_argument("--modelo", default="large-v3", help="tiny | base | small | medium | large-v3 (multilíngues). Padrão: large-v3")
    ap.add_argument("--dispositivo", default="auto", choices=["auto", "cpu", "cuda"])
    ap.add_argument("--idioma", default="pt", help="código do idioma (padrão pt). Nunca traduz.")
    ap.add_argument("--max-chars", type=int, default=42, help="máximo de caracteres por bloco de legenda")
    ap.add_argument("--max-dur", type=float, default=5.0, help="máximo de segundos por bloco de legenda")
    ap.add_argument("--beam", type=int, default=5)
    a = ap.parse_args()

    if a.modelo.endswith(".en"):
        sys.exit("Modelo só de inglês não serve pra vídeo em português. Usa um multilíngue (small, medium, large-v3).")
    _dlls_cuda_no_path()
    for e in a.entradas:
        p = Path(e)
        if not p.exists():
            sys.exit(f"Não achei {p}")
        meta = transcrever(p, Path(a.saida), a.modelo, a.dispositivo, a.idioma, a.max_chars, a.max_dur, a.beam)
        print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
