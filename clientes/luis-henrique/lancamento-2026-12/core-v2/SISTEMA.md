# Peças do Core · sistema de edição v2 (refeitura de 2026-11-25)

Por que refazer: as 13 peças da primeira rodada (18 a 25/11, estúdio em `C:\Users\ASUSB\Documents\Estudio-Motion`)
ficaram abaixo do nível da mentoria. Diagnóstico nas folhas de contato (`estudio/previews/anterior-*.png`) e no
feedback da Marina no ClickUp:

| problema | onde aparece | o que muda na v2 |
|---|---|---|
| tipografia sem sistema: 5 templates de texto por peça (pilha, slam, fita, caixa, stepper 1-2-3, tag de canto, barras de cinema) e 4 famílias (Montserrat, Bebas, Instrument Serif, Outfit) | todas | **uma família e um acento**: Montserrat (legenda, rótulo, número) + Playfair Display Itálico dourado (a palavra-chave). Nada de stepper, tag, fita, mosaico |
| legenda pequena, cinza, com "palavras futuras" apagadas; some atrás de outros textos | trailer, manifesto, 200 médicos | legenda 2 a 4 palavras, branca, 58 px, centro baixo (y 1300), uma palavra-chave em itálico dourado; nunca junto com cartão grande |
| grade inconsistente: P&B lavado com manchas escuras atrás do texto, planos estourados, palco ora quente ora frio | manifesto, trailer (5 s), 200 médicos | **um grade por mundo**: bastidor em P&B denso com grão fino; palco com contraste e saturação leves, sempre o mesmo. Nenhuma mancha escura: o texto grande só entra com a imagem inteira escurecida (45%) |
| efeitos demais: tremor, flash em corte, coração, whoosh em todo corte, SFX em texto | F4, F5, trailer | **três sons por peça**: riser antes da virada, impacto grave no passo no palco (ou no corte pro palco), estouro depois do silêncio. Nenhum som em texto ou número |
| ritmo picotado: planos de 0,8 s, dupla tela e mosaico com corte torto | 200 médicos, pra médicas | planos de 1,5 a 4 s com push-in lento (1,00 → 1,06); a câmera lenta e a caminhada seguram o olho, não o corte |
| mesmas imagens em peças seguidas | F2, trailer, F1 | cada peça usa momentos diferentes dos arquivos; o plano de entrada (IMG_1512) só nas peças longas |
| trilha trocada peça a peça sem família (piano de terror, trap, orquestra) | todas | família única: **escura e cinematográfica** (pulso grave, cordas, piano baixo), uma faixa diferente por peça dentro dessa família; voz 12 a 15 dB acima no celular |
| cartela com palco desfocado atrás, "PRÓXIMO WORKSHOP" genérico | todas | cartela **preta** como pede o briefing: POTÊNCIA MÉDICA · Dr. Luis Henrique Nunes · WORKSHOP AO VIVO · 07.12 · 20h (dourado) · Inscreva-se. Música continua, sem impacto |
| fala "gaga": pausas internas encurtadas pra 0,10 s e trechos acelerados 1,15× | F5 | pausas naturais ficam; só sai vício de linguagem comprovado. Aceleração zero |

O que a primeira rodada acertou e fica: voz restaurada (ClearVoice, conferida palavra a palavra), tempos por palavra
refinados, P&B → cor no palco, meio segundo de silêncio antes da frase forte, loudness -14 LUFS.

## Identidade (do guia visual do Dr. Luis + briefing do ClickUp)
- Dourado da legenda `#C9A96E` (briefing); dourado da marca `#DDB15B` só na cartela. Cinza `#D0D0CE` pra texto secundário. Preto puro no fundo.
- Fontes licenciadas (Garet, Avenir Next) ainda não chegaram: Montserrat + Playfair Display são as substitutas da casa, já usadas nos vídeos da Lince.
- Logo quase não aparece. Nada de "antes e depois", nada de promessa de resultado (CFM 2.336).

## Gramática de uma peça
1. **Gancho (0 a 1,5 s):** um detalhe de bastidor em P&B, som ambiente baixo, trilha entrando. Texto nenhum.
2. **Virada:** corte pro palco com a cor entrando, impacto grave; a fala começa aqui.
3. **Fala:** legenda viva, planos longos, um push-in por plano. A palavra-chave da frase em dourado.
4. **Respiro:** preto e silêncio de 0,5 s antes da frase mais forte.
5. **Frase forte:** imagem escurecida, a frase grande no centro (Montserrat caixa-alta + a palavra em Playfair itálico dourado), 1,5 a 2 s parada.
6. **Cartela:** preta, 2,5 s nas "A Frase" e 4 s nas longas, música por baixo.

Nas peças longas (trailer, manifesto, prova, pra médicas, objeção, números) entram no máximo três inserções: um
número grande em tela preta, a caminhada com speed ramp, e um cartão de frase. Só isso.

## Como montar
`montar.py <peça>/plano.json` (ffmpeg + Pillow + numpy, venv do estúdio). O plano descreve planos, falas, legendas,
cartões, cartela e som. Saída em `<peça>/<nome>-v<N>.mp4` com folha de contato e medição de loudness. Brutos em
`C:\Users\ASUSB\Videos\lince-brutos\luis-henrique-core\`; voz restaurada e tempos por palavra reaproveitados de
`C:\Users\ASUSB\Documents\Estudio-Motion\originais\potencia-medica\` (relatório do híbrido ClearVoice).
