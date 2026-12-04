#!/usr/bin/env python
"""Puxa da rodada anterior (C:/Users/ASUSB/Documents/Estudio-Motion) o que já foi conferido pra uma peça:
as falas (voz restaurada ClearVoice) e os tempos por palavra, e copia os .wav pra <PEÇA>/voz/.

  python dados_anteriores.py pm_prova PROVA        # imprime falas + palavras e copia os wavs pra PROVA/voz/
  python dados_anteriores.py pm_manifesto MANIFESTO

Nomes das peças anteriores: pm01v6 (trailer), pmf1v6 (F1), pmf2v6 (F2), pm_prova, pm_manifesto, pm_f3, pm_f4,
pm_especialista (objeção), pm_medicas, pm_numeros, pm_numeros8b, pm_f5, pm_f6. F7 não foi feita.
Os tempos impressos são da timeline ANTIGA (t = início da fala na peça antiga); o que vale é o tempo relativo
dentro de cada wav (coluna "rel"). Os shots antigos são só referência de quais arquivos o ClickUp pede.
"""
import json
import shutil
import sys
from pathlib import Path

ANT = Path("C:/Users/ASUSB/Documents/Estudio-Motion/projects/remotion/public")


def main(nome, destino):
    tl = json.loads((ANT / nome / "timeline.json").read_text(encoding="utf-8"))
    voz = Path(destino) / "voz"
    voz.mkdir(parents=True, exist_ok=True)
    print(f"# {nome} · duração antiga {tl.get('duracao')} s")
    for s in tl.get("speech", []):
        src = ANT / s["src"]
        dst = voz / src.name
        if src.exists():
            shutil.copy2(src, dst)
        print(f"\n## fala {src.name} (antiga t={s['t']:.3f}, dur={s['dur']:.3f}) → {dst}")
        ws = [w for w in tl.get("words", []) if w.get("n") == s.get("n") and s["t"] - 0.05 <= w["s"] <= s["t"] + s["dur"] + 0.05]
        print("   " + " ".join(f"{w['t']}@{w['s'] - s['t']:.2f}" for w in ws))
    print("\n## shots antigos (referência dos arquivos)")
    for sh in tl.get("shots", []):
        print(f"   {Path(sh['src']).name}  in={sh.get('in')}  t={sh.get('t')}  dur={sh.get('dur')}  grade={sh.get('grade')}")
    print("\n## textos antigos")
    for t in tl.get("texts", []):
        print("   ", t)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
