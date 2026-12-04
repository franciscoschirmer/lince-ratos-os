# Objeção "Preciso ser especialista?" · v1 (sistema v2, 25/11/2026)

**Saída:** `OBJECAO/objecao-v1.mp4` (33,5 s, 1080x1920, 30 fps) + `objecao-v1_folha.png`. Plano: `OBJECAO/plano.json`.
**Loudness:** −14,2 LUFS integrado · pico −1,4 dBTP · 0 amostras clipadas (voz na frente, trilha −9 dB com duck −9).

## Estrutura (a mesma da versão aprovada pela Marina, só o sistema visual mudou)
| t | imagem | grade | som / texto |
|---|---|---|---|
| 0,0–2,8 | C700 (espelho do camarim, src 4,6) | P&B | ambiente do take −22 dB; bloco "Mas eu não sou / **urologista.**" (0,35–2,72) |
| 2,8–5,5 | C692 (visão do espelho, paletó entrando, src 15,3) | P&B | e01 começa em 2,95; bloco "O CFM tem um / **ato médico**" (3,0–4,98) |
| 5,5–8,55 | C694 (abotoando, src 6,6) | P&B | legendas "então não é necessário / o tipo de *especialista* / pra executar os procedimentos" |
| 8,55–9,05 | preto | | silêncio (trilha cortada) |
| 9,05–11,65 | C690 (plaquinha na porta, src 0,9) | P&B | estouro 2908; e02 em 9,15; bloco "O que você tem que ter é / ***expertise*** (dourado) / pra isso." (9,15–11,6) |
| 11,65–14,85 | IMG_1512 elevador (src 0,6) + backstage (src 5,3) | P&B | e03 em 11,75; bloco "o que a gente faz é um / **protocolo** / estruturado" (12,0–14,83) |
| 14,85–16,6 | IMG_1512 passo no palco (src 8,0, câmera lenta `vel 2`) | cor | **batida**: riser 784 termina + impacto 1143 + trilha cai em 14,85 |
| 16,6–19,85 | C716 (de frente, corpo inteiro, src 2,2) · **herói** `recorte auto` | cor | "EXPERT" atrás dele (16,87); bloco "a virar / ***expert*** (dourado) / nesses procedimentos" (16,6–18,15); legenda "na saúde sexual *masculina*" |
| 19,85–21,85 | C713 (câmera lenta, src 7,2) | cor | p08 em 20,0; legenda "A *Potência* Médica" |
| 21,85–25,4 | C734 (plateia, src 25,0) | cor | bloco "é uma / *formação* / uma aceleração de resultados" (21,85–25,38) |
| 25,4–27,7 | C733 (geral inclinada, src 7,0) | cor | legenda "na *saúde sexual* masculina" |
| 27,7–29,5 | C734 (plateia, src 44,5) | cor | legenda "e na estética *íntima*" |
| 29,5–33,5 | cartela preta (4 s) | | trilha segue, fade 1,2 s |

**Trilha:** 73 Torn Threads (`lote2/mixkit-73.mp3`), `bater_em` 14,85 (o passo no palco). O `achar_subida` achou a subida em 85,5 s da faixa → a faixa começa em 70,7 s: os 15 s antes do passo caem na parte baixa da música (−23 dB RMS) e o passo cai no retorno forte (−12 dB). Funcionou sem `inicio` à mão.

**Vozes:** e01, e02, e03 (lote 3, clearvoice, sem dinamizar) + p08 (pm01v4). Nenhum corte dentro das falas.

## O que mudou em relação ao ClickUp e por quê
- C692 entra antes do C694 (e no trecho do espelho, src 15,3, não no 0:08–0:11): era o único enquadramento do camarim com espaço escuro pro bloco "ato médico" sem cobrir o rosto. O momento do microfone (0:08–0:11) já foi usado no trailer.
- C734 e C733 no fecho em vez de só C713 + C734: o C713 tem só 9 s e os trechos 1,0–7,6 já estão na F2; usei 7,2–9,2. O C733 (geral) cobre "na saúde sexual masculina" com ele pequeno em cena e nada em cima de rosto.
- A caminhada: o `vel 0,5` (corredor acelerado) do brief não funciona no `montar.py` (ver bug abaixo); fiz o corredor em velocidade normal, cortado em dois planos (elevador 1,7 s + backstage 1,5 s), e o passo em câmera lenta (`vel 2`), que segura a batida.
- Legenda "pra trazer você" ficou toda branca (sem palavra dourada): ela cai em cima do gobo dourado do piso e o dourado sumia.
- Dourado só em "expertise" e "expert" (a ideia central da peça). "formação" em serif branco.

## Bug encontrado no montar.py (não editei)
`extrair_plano`: para `vel < 1` o `-t` de entrada é `dur*vel+0,5` s de bruto, mas acelerar precisa de `dur/vel` s. Com `vel 0,5` e um plano de 3 s saem só ~1 s de vídeo e a timeline encurta. Contorno: usar `vel` ≥ 1 (câmera lenta) ou cortar o corredor em planos normais.

## Pendente / o que me pareceu fraco
- Legendas sobre o terno claro (C694, 5,5–8,55; e "pra trazer você" sobre o piso dourado): legíveis pela sombra, mas sem o contraste das cenas escuras. Se incomodar, o C694 pode virar o trecho 11,5–14,5 (ele olha pra câmera, mesma luz) — o problema é o terno, não o momento.
- O bloco "a virar / expert" cruza as pernas dele no plano herói (igual ao "potência" da F2 v3). Dá pra tirar o bloco e deixar só o EXPERT atrás + legenda, se preferir mais limpo.
- "ato médico" cruza o tronco dele na visão do espelho (abaixo do rosto). Alternativa seria só legenda nesse trecho.
- A transcrição do e01 ouve "ter especialista"; a legenda segue o texto conferido do lote 3 ("o tipo de especialista").
