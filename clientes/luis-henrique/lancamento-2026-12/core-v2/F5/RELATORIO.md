# F5 · protocolo estruturado · v1 (25/11/2026)

**Saída:** `F5/F5-protocolo-estruturado-v1.mp4` (15,20 s, 1080x1920, 30 fps) + `F5-protocolo-estruturado-v1_folha.png`.
**Loudness:** -14,1 LUFS integrado · pico -1,4 dBTP · range 2,0 LU · 0 amostras clipadas. Voz na frente (trilha -9 dB + duck -9 dB).

## Voz
- `voz/e02.wav` (2,36 s) entra em 1,60 s: "o que você tem que ter é expertise pra isso".
- `voz/e03.wav` **completo** (7,96 s, termina em "na saúde sexual masculina") entra em 4,65 s. Não usei e03b.
- Os dois são os clearvoice do lote 3, sem dinamizar nem acelerar; pausas internas como ele falou. Os wavs antigos (dinamizados) copiados pelo `dados_anteriores.py` foram apagados da pasta.

## Trilha e som
- **64 Dark Shadows** (`lote2/mixkit-64.mp3`): subida detectada em 73,17 s da faixa → a faixa começa em 71,67 s, batida em **1,50 s** (corte do backstage pro palco em cor). Como `inicio` fica positivo, a trilha está presente **desde o quadro 0** (fade-in de 0,8 s do montar), que era a queixa da Marina. Silêncio da trilha em 4,05 a 4,55 s (o preto). Fade-out 1,2 s.
- SFX: riser 784 terminando em 1,50 · impacto 1143 batendo em 1,50 · estouro 2908 em 4,55 (1,8 s).
- Ambiente: o próprio C701 (stream 1) a -22 dB, só no gancho.

## Planos
| peça | arquivo | src | grade |
|---|---|---|---|
| 0,00–1,50 | A001_08281818_C701 (recebendo o passador no backstage) | 0,4 | pb |
| 1,50–4,05 | A001_08281913_C716 (palestrando, de frente) | 10,2 | cor |
| 4,05–4,55 | preto + silêncio | | |
| 4,55–7,00 | A001_08281929_C729 (geral do auditório → a plateia) | 9,5 | cor |
| 7,00–10,40 | A001_08281908_C707 (corpo inteiro no palco) · **herói**, `recorte: auto`, "EXPERT" atrás | 4,5 | cor |
| 10,40–12,70 | A001_08281934_C734 (ele em contraluz, no escuro, no fim do take) | 48,3 | cor |
| 12,70–15,20 | cartela preta (2,5 s) | | |

Momentos diferentes: C701 0,4–1,9 (trailer usa 0–3,7: sobrepõe, mas a descrição pede exatamente esse trecho 0:00–0:02), C716 10,2–12,75 (trailer 2–10,2), C729 9,5–12 (trailer 0–3,6), C707 4,5–7,9 (F7 usa 0–2,9), C734 48,3–50,6 (trailer 3–5 e 20–23).

## Blocos de texto (lockups, x 80, largura 940)
| bloco | tempo | y | linhas |
|---|---|---|---|
| 1 | 1,65–4,05 | 640 | "o que você tem que ter é" / *expertise* (serif 200, pop 2,48) / "pra isso" (à direita) |
| 2 | 4,60–7,80 | 640 | "e o que a gente faz é um" / **protocolo** (bold 150, pop 6,63) / **estruturado** (bold 140, pop 7,13) |
| 3 | 7,80–10,40 | 880 | "pra trazer você a virar" / *expert* (serif 230, **dourado**, pop 9,77) |
| 4 | 10,40–12,65 | 700 | "nesses procedimentos na" / *saúde sexual* (serif 150, pop 11,51) / "masculina" (à direita) |
| atrás | 7,00–10,40 | 250 | **EXPERT** (Montserrat 900, 190 px, #DDB15B), pop em 9,77, atrás da pessoa |

Legendas cobrem toda a fala (13 blocos de 2 a 4 palavras, `{expertise}`, `{protocolo}`, `{expert}`, `{saúde}` em dourado) e somem onde há lockup.

## O que mudou em relação ao ClickUp e por quê
- A descrição pedia IMG_1512 (a caminhada, 0:03–0:11) na frase 1. O SISTEMA.md e o brief reservam a entrada (IMG_1512) só pras peças longas, uma vez; segui o brief e usei C716 no lugar. A cor continua entrando no corte pro palco (1,50 s). Se o Francisco preferir a caminhada aqui, é trocar o plano 2 por IMG_1512 src 6,5 (o trecho que o trailer usa em cor é 6,5–9,7; o 3–6 em P&B o trailer também usa).
- Fala "expert nisso" sumiu: e02 + e03 completo, como a Marina pediu; "expertise" e "expert" aparecem uma vez cada, no bloco certo.
- O preto de 0,5 s entra entre e02 e e03 (antes de "e o que a gente faz é um protocolo estruturado").

## Pendências e pontos fracos (honesto)
- O plano 4 (C729, 4,55–7,0) é o auditório visto de longe com ele pequeno; "e o que a gente faz é um" fica sobre a plateia azul, e "protocolo" só aparece 0,37 s antes do corte pro C707. Se parecer solto, trocar por C713 7,6–9,3 (câmera lenta) ou segurar o C707 desde 4,55 (aí ele vira um plano de 5,85 s).
- O fecho (C734 48,3–50,6) começa com ele entrando do escuro e termina quase preto: é intencional (a voz fecha em "masculina" e vai pra cartela), mas é um plano escuro.
- "expertise" branco e "expert" dourado passam sobre o terno branco (sombra segura a leitura, contraste não é o ideal).
- C716 10,2–12,75 é o mesmo trecho usado na F7 (único pedaço do C716 fora do trailer).
- C701 0,4–1,9 coincide com o começo do take que o trailer usa (23,2 s do trailer); a descrição pede esse trecho.
