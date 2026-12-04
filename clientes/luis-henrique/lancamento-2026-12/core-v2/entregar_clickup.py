#!/usr/bin/env python
"""Entrega das 13 peças v2 no ClickUp: comentário marcando a Marina, status 'revisão de social media', Marina responsável.

  python entregar_clickup.py            # tudo
  python entregar_clickup.py F7 PROVA   # só essas
Roda na raiz do ratos-os (usa operacao/clickup/cu.mjs). Texto vai por stdin em UTF-8.
"""
import subprocess, sys
from pathlib import Path

RAIZ = Path(r"C:/Users/ASUSB/OneDrive/Área de Trabalho/CLAUDE CODE/ratos-os")
CU = ["node", str(RAIZ / "operacao/clickup/cu.mjs")]
MARINA = "81994084"
M = "[@Marina Rocha](#user_mention#81994084)"

COMUM = ("Refeita do zero no sistema novo (25/11): uma família tipográfica (Inter) com a palavra-chave em Playfair itálico; "
         "texto dinâmico com entrada palavra a palavra e saída animada, sem legenda automática por cima; sem zoom nos planos; "
         "um grade por mundo (bastidor P&B, palco em cor); três sons por peça (riser, impacto no palco, estouro depois do silêncio), "
         "nada em texto; cartela preta com a música seguindo por baixo. Voz restaurada sem acelerar. −14 LUFS, sem clipping. "
         "O arquivo substituiu o anterior na mesma pasta (mesmo link).")

PECAS = {
 "TRAILER": ("17trfwhw4nx", "Trailer Doutor Potência.mp4", "65 s",
   "Trailer refeito inteiro: abertura na plateia em P&B, +95% e os valores (R$ 45 mil, custo, R$ 41.700) em blocos grandes em tela preta, "
   "'ecossistema' no preto com silêncio, caminhada com a cor entrando no palco, a LP rolando num celular ao lado dele com POTÊNCIA atrás, fecho no 'doutor potência'. "
   "Trilha Fright Night. Takes diferentes dos da F1 e da F2 nos mesmos momentos."),
 "F1": ("17trfwhw4p5", "A Frase F1 - ecossistema.mp4", "12,7 s",
   "Paletó em P&B, auditório cheio em cor, 'ecossistema' e 'transformar' em blocos grandes. Trilha Echoes."),
 "F2": ("17trfwhw4p6", "A Frase F2 - doutor potência.mp4", "13 s",
   "Teu feedback (imagens repetidas): plaquinha e câmera lenta em momentos diferentes do trailer, e o C715 de perfil no fecho com POTÊNCIA atrás dele. "
   "Essa foi a peça de teste que o Francisco aprovou (v3). Trilha Fallen."),
 "PROVA": ("17trfwhw4p1", "Prova de palco - 200 médicos.mp4", "~40 s",
   "Teu feedback ('tá bugado'): saiu a dupla tela e o mosaico; planos limpos e longos, ele pra câmera no início sem trilha, '200 médicos' e 'formação' em bloco grande. "
   "Trilha I Won't Surrender."),
 "MANIFESTO": ("17trfwhw4p0", "Manifesto - Ecossistema.mp4", "~51 s",
   "Trilha Discover (orquestral, tom maior), sem os efeitos escuros. Rooftop, esposa, aliança e sapato em P&B; 'esteira', 'ecossistema' e 'potência' em blocos grandes."),
 "F3": ("17trfwhw4p7", "A Frase F3 - +95%.mp4", "17,5 s",
   "Relógio em P&B, 'crescendo' e 'procurando' em blocos, +95% grande atrás dele no palco. Trilha Epical Drums."),
 "F4": ("17trfwhw4p8", "A Frase F4 - infarto.mp4", "15 s",
   "Ele lendo no camarim em P&B, 'investiga', 'orgânica' e INFARTO atrás dele. A descrição pedia a própria palestra em 12:07, mas ali a câmera filma a plateia: "
   "usei takes dele no palco do mesmo evento. Trilha Vastness."),
 "OBJECAO": ("17trfwhw4p3", "Objeção - Preciso ser especialista.mp4", "33,5 s",
   "Tu aprovou a anterior; mantive a estrutura (espelho, 'Mas eu não sou urologista', CFM, expertise na plaquinha, caminhada, protocolo, EXPERT, formação) e troquei só o sistema visual pro mesmo das outras."),
 "MEDICAS": ("17trfwhw4p2", "Pra médicas.mp4", "~33 s",
   "Teu feedback: saiu o 'a maioria é feminino'; abre direto na pergunta do aumento do paciente masculino e vai pro argumento 'é o homem que faz o pagamento… aumenta o seu faturamento'. Mais curta. Trilha A New Life."),
 "NUMEROS": ("17trfwhw4p4", "Os números - a prova em reais.mp4 e a versão 8B", "54 s e 32 s",
   "Só orgânico e grupo, como tu pediu (CFM). Valores entrando um por vez, grandes, quando ele fala; a 8B pro tráfego vai do total ao fecho, sem 'aumento peniano' com valor. Trilha Vertigo."),
 "F5": ("17trfwhw4p9", "A Frase F5 - protocolo estruturado.mp4", "15,2 s",
   "Teu feedback: trilha desde o início (Dark Shadows), fala sem aceleração (o 'gago' era a aceleração), e a frase completa até 'na saúde sexual masculina'."),
 "F6": ("17trfwhw4pa", "A Frase F6 - o homem que faz o pagamento.mp4", "16,5 s",
   "Teu feedback: a frase inteira, com 'quem sabe, se atraindo esse marido pro seu consultório, aumenta o seu faturamento também', e os blocos deixando a lógica: mulheres com público feminino → o homem paga → mais faturamento. Trilha Shark Thank."),
 "F7": ("17trfwhw4pb", "A Frase F7 - R$ 10 a 20 mil · 15 minutos.mp4", "16,7 s",
   "Peça nova (bloco D). 'R$ 10 a 20 mil', '15 minutos' e '5 a 10 minutos' em blocos grandes. A voz veio direto da palestra (sem a restauração por IA das outras), com limpeza leve. Trilha Hail Mary."),
}


def cu(*args, stdin=None):
    r = subprocess.run(CU + list(args), input=stdin, capture_output=True, text=True, encoding="utf-8", cwd=str(RAIZ))
    if r.returncode != 0:
        print("ERRO", args[:2], r.stderr[-400:])
    return r.stdout


def main():
    alvo = sys.argv[1:] or list(PECAS)
    for nome in alvo:
        tid, arquivo, dur, texto = PECAS[nome]
        link = cu("fields", tid)
        url = ""
        for l in link.splitlines():
            if "LINK DAS PE" in l and "http" in l:
                url = l.split("http", 1)[1]
                url = "http" + url.strip()
        comentario = (f"{M} versão nova pra tua revisão: {arquivo} ({dur}).\n"
                      f"Pasta: {url or '(link no campo LINK DAS PEÇAS)'}\n\n{texto}\n\n{COMUM}")
        print("##", nome, tid, "→ comentário", len(comentario), "chars; url:", url[:60])
        cu("comment", tid, stdin=comentario)
        cu("status", tid, "revisão de social media")
        cu("assign", tid, MARINA)
    print("feito")


if __name__ == "__main__":
    main()
