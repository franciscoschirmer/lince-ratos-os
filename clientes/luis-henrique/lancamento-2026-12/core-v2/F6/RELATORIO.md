# F6 · o homem que faz o pagamento · v1 (25/11/2026)

**Saída:** `F6/F6-o-homem-que-faz-o-pagamento-v1.mp4` (16,50 s, 1080x1920, 30 fps) + `F6-o-homem-que-faz-o-pagamento-v1_folha.png`.
**Loudness:** -14,2 LUFS integrado · pico -1,4 dBTP · range 4,4 LU · 0 amostras clipadas. Voz na frente (trilha -9 dB + duck -9 dB).

## Voz
- `voz/pg1.wav` (clearvoice, lote 3, 11,68 s, sem dinamizar), **inteiro**, com o "quem sabe, se atraindo esse marido pro seu consultório, aumenta o seu faturamento também". Não usei pg2.
- Cortado em dois no silêncio natural do próprio wav (4,34 a 4,60 s, -80 dB): `pg1a.wav` (0 a 4,55 s) entra em 1,60 s; `pg1b.wav` (de 4,50 s) entra em 6,75 s. Só pra caber o meio segundo de preto + silêncio antes de "é o homem que faz o pagamento". Nenhuma pausa interna foi encurtada, nada acelerado.

## Trilha e som
- **270 Shark Thank** (`lote2/mixkit-270.mp3`): subida detectada em 61,05 s da faixa → a faixa começa em 59,55 s, batida em **1,50 s** (corte da aliança pro foyer, a cor entrando). Silêncio da trilha em 6,15 a 6,65 s (o preto). Fade-out 1,2 s.
- SFX: riser 784 terminando em 1,50 · impacto 1143 batendo em 1,50 · estouro 2908 em 6,65 (depois do preto, 1,8 s).
- Ambiente: o próprio IMG_1457 a -22 dB, só no gancho (0 a 1,5 s).

## Planos
| peça | arquivo | src | grade |
|---|---|---|---|
| 0,00–1,50 | IMG_1457 (mãos, aliança, relógio) | 0,3 | pb |
| 1,50–4,00 | A001_08281759_C685 (conversando com médico, painel CORE) | 2,0 | cor |
| 4,00–6,15 | A001_08281758_C683 (conversa com dois médicos, logo CORE) | 0,4 | cor |
| 6,15–6,65 | preto + silêncio | | |
| 6,65–9,40 | A001_08281907_C702 (palco escuro, perfil) · **herói**, `recorte: auto`, "O HOMEM" atrás | 5,2 | cor |
| 9,40–12,00 | A001_08281934_C734 (plateia: as médicas na primeira fila) | 8,0 | cor |
| 12,00–14,00 | A001_08281929_C729 (plano geral do auditório cheio) | 12,2 | cor |
| 14,00–16,50 | cartela preta (2,5 s) | | |

Momentos diferentes do trailer e da F2: C734 em 8–10,6 (trailer usa 3–5 e 20–23), C702 em 5,2–8 (trailer 2–4,4), C729 em 12,2–14,2 (trailer 0–3,6). C685, C683 e IMG_1457 não aparecem em outra peça.

## Blocos de texto (lockups, x 80, largura 940)
| bloco | tempo | y | linhas |
|---|---|---|---|
| 1 | 1,70–6,15 | 640 | "mulheres que desejam" / "ter o aumento do público" / **masculino** (bold 140, pop 4,56) / "no seu consultório" |
| 2 | 6,75–9,40 | 700 | "muitas vezes é" / **o homem** (bold 160, pop 7,39) / "que faz o pagamento" |
| 3 | 9,45–12,00 | 620 | "quem sabe, se atraindo" / **esse marido** (bold 130, pop 10,65) / "pro seu consultório" |
| 4 | 12,05–13,95 | 760 | "aumenta o seu" / *faturamento* (serif 170, **dourado**, pop 12,95) / "também" (à direita) |
| atrás | 6,65–9,40 | 230 | **O HOMEM** (Montserrat 900, 160 px, #DDB15B), pop em 7,39, atrás da pessoa |

A lógica que a Marina não tinha entendido fica em três passos lidos na tela: mulheres com público feminino → o homem é quem paga → trazer o marido pro consultório = mais faturamento. Legendas cobrem toda a fala (15 blocos de 2 a 4 palavras, `{masculino}`, `{o homem}`, `{pagamento}`, `{marido}`, `{faturamento}` em dourado), e somem sozinhas onde há lockup.

## O que mudou em relação ao ClickUp e por quê
- A descrição pedia C685 (0:02–0:06) e C734 (0:08–0:14). Mantive os dois e acrescentei C683 (mesma cena do foyer, outro ângulo, pra não segurar 4,6 s num plano só), o C702 como plano herói (o sistema pede um por peça com texto atrás) e o C729 pro fecho ("aumenta o seu faturamento" sobre o auditório cheio).
- Fala completa (pg1) em vez do trecho que acabava em "ali e tudo", como a Marina pediu.
- O preto de 0,5 s entra antes de "muitas vezes é o homem que faz o pagamento" (a frase-título).

## Pendências e pontos fracos (honesto)
- O plano herói (C702) é de perfil/costas num palco escuro: funciona com o "O HOMEM" atrás, mas ele não olha pra câmera em nenhum momento da peça.
- Bloco 1 tem quatro linhas (é o mais denso das três peças); se parecer pesado, dá pra tirar "no seu consultório" e deixar a legenda cobrir.
- No C683 (4,0 a 6,15 s) o rosto dele fica logo à direita de "masculino", sem sobrepor, mas encostado.
- A transcrição automática pulou o "que" de "mulheres que desejam"; a legenda tem a palavra, os tempos foram ajustados a olho (±0,1 s).
- Sem ajuste de cor extra no foyer (lâmpadas quentes do teto): o grade "cor" padrão deixa o teto bem claro.
