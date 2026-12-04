#!/usr/bin/env python
"""Regenera a mídia de teste do estúdio e copia os assets pros dois projetos (Remotion e HyperFrames).

  python tools/preparar_teste.py            # gera o que falta e copia
  python tools/preparar_teste.py --forcar   # regenera tudo

Mídia pesada fica fora do git (ver estudio/.gitignore); este script é o jeito de recriá-la
em outra máquina. A amostra de fala é um corte de 16 s de uma gravação bruta interna
(clientes/gabriela-castello/.../bruto-limpo.mp4); se a fonte não existir, avisa e segue.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _comum import ESTUDIO, ffmpeg, garantir_pasta

FONTE_FALA = ESTUDIO.parent / "clientes" / "gabriela-castello" / "conteudos" / "2026-10-14-caixinha" / "bruto-limpo.mp4"
IMAGENS = ESTUDIO / "assets" / "imagens"
EFEITOS = ESTUDIO / "assets" / "efeitos"
ORIGINAIS = ESTUDIO / "originais"


def rodar(cmd):
    subprocess.run(cmd, check=True)


def gerar(forcar: bool):
    garantir_pasta(IMAGENS)
    garantir_pasta(ORIGINAIS)
    ff = ffmpeg()
    midia = IMAGENS / "midia-teste.mp4"
    if forcar or not midia.exists():
        rodar([ff, "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=3",
               "-f", "lavfi", "-i", "sine=frequency=330:duration=3", "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-shortest", str(midia)])
        print("gerado", midia)
    quadro = IMAGENS / "quadro-teste.png"
    if forcar or not quadro.exists():
        rodar([ff, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0x1e2a3a:size=800x800:d=1", "-frames:v", "1", str(quadro)])
        print("gerado", quadro)
    if forcar or not (EFEITOS / "whoosh.wav").exists():
        rodar([sys.executable, str(ESTUDIO / "tools" / "sfx.py"), "gerar"])
    amostra = ORIGINAIS / "amostra-fala-pt.mp4"
    if forcar or not amostra.exists():
        if FONTE_FALA.exists():
            rodar([ff, "-y", "-v", "error", "-ss", "0", "-t", "16", "-i", str(FONTE_FALA), "-c:v", "libx264", "-preset", "fast",
                   "-crf", "18", "-c:a", "aac", "-b:a", "160k", str(amostra)])
            rodar([ff, "-y", "-v", "error", "-i", str(amostra), "-vn", "-ac", "1", "-ar", "48000", str(ORIGINAIS / "amostra-fala-pt.wav")])
            print("gerada a amostra de fala", amostra)
        else:
            print("aviso: fonte da amostra de fala não existe nesta máquina; coloca um vídeo com fala em", amostra)


def copiar():
    destinos = {
        ESTUDIO / "projects" / "hyperframes" / "assets": {
            "efeitos/whoosh.wav": EFEITOS / "whoosh.wav", "efeitos/pop.wav": EFEITOS / "pop.wav", "efeitos/ding.wav": EFEITOS / "ding.wav",
            "midia-teste.mp4": IMAGENS / "midia-teste.mp4", "quadro-teste.png": IMAGENS / "quadro-teste.png",
            "amostra-fala-pt.mp4": ORIGINAIS / "amostra-fala-pt.mp4",
        },
        ESTUDIO / "projects" / "remotion" / "public": {
            "whoosh.wav": EFEITOS / "whoosh.wav", "pop.wav": EFEITOS / "pop.wav", "ding.wav": EFEITOS / "ding.wav",
            "midia-teste.mp4": IMAGENS / "midia-teste.mp4", "quadro-teste.png": IMAGENS / "quadro-teste.png",
            "amostra-fala-pt.mp4": ORIGINAIS / "amostra-fala-pt.mp4",
            "amostra-fala-pt.json": ESTUDIO / "transcricoes" / "amostra-fala-pt" / "amostra-fala-pt.json",
        },
    }
    for raiz, mapa in destinos.items():
        if not raiz.parent.exists():
            print("pulei", raiz.parent, "(projeto não existe)")
            continue
        for rel, fonte in mapa.items():
            if not fonte.exists():
                print("falta", fonte)
                continue
            dest = raiz / rel
            garantir_pasta(dest.parent)
            if not dest.exists() or dest.stat().st_mtime < fonte.stat().st_mtime:
                shutil.copy2(fonte, dest)
                print("copiado", dest.relative_to(ESTUDIO))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--forcar", action="store_true")
    a = ap.parse_args()
    gerar(a.forcar)
    copiar()


if __name__ == "__main__":
    main()
