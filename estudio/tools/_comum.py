"""Funções compartilhadas pelas ferramentas do estúdio (só biblioteca padrão)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ESTUDIO = Path(__file__).resolve().parent.parent


def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg não encontrado no PATH. Instala com: winget install Gyan.FFmpeg")
    return exe


def ffprobe() -> str:
    exe = shutil.which("ffprobe")
    if not exe:
        sys.exit("ffprobe não encontrado no PATH. Instala com: winget install Gyan.FFmpeg")
    return exe


def rodar(cmd: list[str], quieto: bool = True) -> subprocess.CompletedProcess:
    """Roda um comando e devolve o resultado; falha com a mensagem do ffmpeg legível."""
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        sys.stderr.write(res.stderr[-3000:])
        sys.exit(f"\nFalhou: {' '.join(cmd[:3])} ... (código {res.returncode})")
    if not quieto and res.stderr:
        sys.stderr.write(res.stderr)
    return res


def probe(caminho: str | Path) -> dict:
    """Metadados do arquivo em JSON (streams + format)."""
    res = rodar([ffprobe(), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(caminho)])
    return json.loads(res.stdout)


def duracao(caminho: str | Path) -> float:
    info = probe(caminho)
    return float(info["format"].get("duration", 0.0))


def tempo_srt(seg: float) -> str:
    seg = max(0.0, seg)
    h = int(seg // 3600)
    m = int((seg % 3600) // 60)
    s = int(seg % 60)
    ms = int(round((seg - int(seg)) * 1000))
    if ms == 1000:
        s += 1
        ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def tempo_vtt(seg: float) -> str:
    return tempo_srt(seg).replace(",", ".")


def ler_tempo(txt: str) -> float:
    """Aceita 12.5, 1:02 ou 00:01:02,500 e devolve segundos."""
    txt = txt.strip().replace(",", ".")
    total = 0.0
    for p in txt.split(":"):
        total = total * 60 + float(p)
    return total


def garantir_pasta(p: str | Path) -> Path:
    p = Path(p)
    p.mkdir(parents=True, exist_ok=True)
    return p


def salvar_json(dados, caminho: str | Path):
    Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
