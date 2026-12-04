# F3 · +95% · relatório (v1, 25/11/2026)

**Saída:** `F3/F3-95-v1.mp4` · 17,50 s · folha `F3/F3-95-v1_folha.png` · plano `F3/plano.json`
**Loudness:** -14,2 LUFS integrado · LRA 2,9 LU · true peak -1,5 dBTP · 0 amostras clipadas.

## Voz (sem dinamizar)
- `voz/p02.wav` (pm01v4, 6,68 s) entra em 1,45 s: "Está tendo um mercado que está crescendo muito, que é a saúde masculina. Os homens estão cada vez procurando mais tratamento."
- `voz/p03.wav` (pm01v4, 6,24 s) entra em 8,75 s: "Nos últimos seis anos teve um aumento de 95% na procura por procedimentos estéticos do homem."
- Tempos por palavra em `voz/transc/*.json` (faster-whisper).

## Trilha e som
- Trilha **680 Epical Drums 05** (`lote2/mixkit-680.mp3`), `bater_em` 1,3 s (corte do relógio pro palco). O `achar_subida` caiu em 65,04 s da faixa → a faixa começa em 63,74 s. Silêncio no preto 8,2–8,7.
- SFX: riser 784 terminando em 1,3 · impacto 1143 em 1,3 · estouro 2908 em 8,7 (1,8 s). Ambiente do C678 (stream 1, -22 dB) nos 1,3 s do gancho.

## Planos
| peça | arquivo | src | grade |
|---|---|---|---|
| 0,0–1,3 | C678 (relógio) | 0,03 | pb |
| 1,3–5,1 | C716 (palestrando, caminha pra direita) | 8,95 | cor |
| 5,1–8,2 | C734 (plateia atenta, casal com celular) | 36,5 | cor |
| 8,2–8,7 | preto + silêncio | | |
| 8,7–12,6 | C707 (corpo inteiro, **herói com recorte**) | 4,4 | cor |
| 12,6–15,0 | C733 (geral inclinada, plateia azul) | 13,5 | cor |
| 15,0–17,5 | cartela | | |

Momentos diferentes do trailer antigo e da F2 (C716 2–9,4 e C713/C715 ficaram de fora). O C678 tem 1,33 s de arquivo: é o mesmo trecho que o trailer usa, não há outro.

## Blocos de texto
1. 1,8–5,1 (y 1010): "um mercado que está" → **crescendo** (serif 190, branco) → "muito · a saúde masculina"
2. 5,15–8,2 (y 680): "Os homens estão cada vez" → **procurando** (serif 176) → "mais tratamento" (direita)
3. 8,75–12,6 (y 1000): "nos últimos seis anos" / "teve um aumento de" → **+95%** (bold 170, dourado #C9A96E, em 11,09)
4. 12,6–15,0 (y 760): "na procura por procedimentos" → **estéticos** (serif 200) → "do homem"
- Atrás dele (herói C707): **+95%** Montserrat 900, 200 px, #DDB15B, y 300, entra em 11,09 (no "95%").
- Legendas automáticas cobrem toda a fala (o montar remove as que coincidem com bloco).

## O que mudou em relação ao ClickUp
- A descrição pede C716 0:02–0:10: esse trecho é o do trailer; usei 8,95–12,75 do mesmo arquivo. O "+95%" virou bloco bold + palavra atrás dele em vez do contador animado da rodada anterior.

## Pendências / fraco
- O bloco "+95%" (dourado) cai sobre a calça branca dele no C707: legível pela sombra, mas é o ponto mais fraco da peça. Tentei alinhar à direita e o texto estourou a borda; voltei pro esquerdo. Se incomodar, trocar o herói pelo C716 0–2 s (ele de costas, mais à esquerda) ou subir o bloco pra y 600.
- O p03.wav tem um "que" quase inaudível no começo (transcrição marcou 0,00–0,00); a fala entra limpa em "nos últimos".
