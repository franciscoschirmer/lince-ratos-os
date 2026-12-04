# F7 · R$ 10 a 20 mil · 15 minutos · v1 (25/11/2026)

**Saída:** `F7/F7-10-a-20-mil-15-minutos-v1.mp4` (16,70 s, 1080x1920, 30 fps) + `F7-10-a-20-mil-15-minutos-v1_folha.png`.
**Loudness:** -14,0 LUFS integrado · pico -1,5 dBTP · range 1,9 LU · 0 amostras clipadas. Voz na frente (trilha -9 dB + duck -9 dB).

## Voz (atenção: sem a restauração por IA das outras peças)
F7 não tinha voz pronta. Cortei da palestra (`PALESTRA_iPhone16001_08281850_D008-001.mov`, faixa de áudio 1):
- `voz/t1.wav` · 41:48,90 a 41:51,62 (2,72 s): "aumento peniano pode gerar de 10 a 20 mil". O corte começa no vale de 0,15 s entre "Então," e "aumento" (-58 dB) e termina 0,3 s depois de "mil", no silêncio (-64 dB). Fade in 60 ms, fade out 150 ms.
- `voz/t2.wav` · 42:03,10 a 42:12,30 (9,20 s): "vasectomia sem agulha, você faz no consultório em 15 minutos; circuncisão com grampeador, 5 a 10 minutos no consultório também". Entra 0,35 s antes da voz (silêncio a -63 dB) e sai 0,4 s depois de "também". Mantive a pausa natural de 1,35 s entre "minutos" e "circuncisão" (ninguém dinamizou nem acelerou; o bloco "15 minutos" fica na tela cobrindo a pausa).
- Pontos de corte achados pela energia RMS (janelas de 50 ms) antes de cortar; conferido pela transcrição por palavra.
- Tratamento leve no ffmpeg: highpass 80 Hz, afftdn (nf -28, nr 10), compressor 2:1 (threshold -22 dB, attack 8, release 120, makeup +3 dB), limiter 0,9. Volume médio ficou em -22/-23 dB, parecido com os wavs clearvoice.
- **Fica registrado: a F7 está sem a restauração por IA (ClearVoice) que e02/e03/pg1 têm; a voz é a crua da palestra tratada. Se a Marina estranhar o timbre, é isso.**

## Trilha e som
- **536 Hail Mary** (`lote2/mixkit-536.mp3`): subida detectada em 16,07 s da faixa → começa em 14,57 s, batida em **1,50 s** (corte do microfone pro palco em cor). Silêncio da trilha em 4,40 a 4,90 s (o preto antes de "vasectomia sem agulha"). Fade-out 1,2 s.
- SFX: riser 784 terminando em 1,50 · impacto 1143 batendo em 1,50 · estouro 2908 em 4,90 (1,8 s).
- Ambiente: o próprio C692 (stream 1) a -22 dB, só no gancho.

## Planos
| peça | arquivo | src | grade |
|---|---|---|---|
| 0,00–1,50 | A001_08281805_C692 (o técnico põe o microfone) | 8,0 | pb |
| 1,50–4,40 | A001_08281908_C707 (corpo inteiro no palco) · **herói**, `recorte: auto`, "R$ 20 MIL" atrás | 0,0 | cor |
| 4,40–4,90 | preto + silêncio | | |
| 4,90–7,45 | A001_08281913_C716 (palestrando, de frente) | 10,2 | cor |
| 7,45–10,40 | A001_08281907_C702 (perfil, palco escuro) | 9,2 | cor |
| 10,40–14,20 | A001_08281929_C729 (plano geral do auditório, telão ao longe) | 5,0 | cor |
| 14,20–16,70 | cartela preta (2,5 s) | | |

Momentos diferentes das outras peças: C707 0–2,9 (F5 usa 4,5–7,9), C716 10,2–12,75 (trailer usa 2–10,2; F5 usa o mesmo trecho 10,2–12,75 — ver pendências), C702 9,2–12,15 (trailer 2–4,4; F6 5,2–7,95), C729 5–8,8 (trailer 0–3,6; F5 9,5–12; F6 12,2–14,2).

## Blocos de texto (lockups, x 80, largura 940)
| bloco | tempo | y | linhas |
|---|---|---|---|
| 1 | 1,65–4,40 | 640 | "aumento peniano pode gerar de" / **R$ 10 a 20 mil** (bold 130, pop 2,72 no "10") |
| 2 | 5,45–10,35 | 740 | "vasectomia sem agulha" / "você faz no consultório em" / **15 minutos** (bold 150, pop 8,35) — fica na tela durante a pausa de 1,35 s |
| 3 | 10,40–14,15 | 540 | "circuncisão com grampeador" / **5 a 10 minutos** (bold 125, pop 11,57) / "no consultório também" |
| atrás | 1,50–4,40 | 300 | **R$ 20 MIL** (Montserrat 900, 170 px, #DDB15B), pop em 3,32 (no "20"), atrás da pessoa |

Legendas cobrem toda a fala (9 blocos, `{R$ 10 a 20 mil}`, `{15 minutos}`, `{5 a 10 minutos}` em dourado) e somem onde há lockup. Nenhum dourado nos lockups: os valores são bold branco, como pedido ("blocos bold grandes"); o único dourado é o "R$ 20 MIL" atrás dele.

## O que mudou em relação ao ClickUp e por quê
- A descrição pedia C707 (0:00–0:04) e C716 (0:06–0:12). C707 está lá (0–2,9). O trecho 6–10 do C716 já está no trailer, então usei o fim dele (10,2–12,75) e completei com C702 e C729.
- O "Então," antes de "aumento peniano" ficou de fora (corte no vale entre as palavras).
- O preto de 0,5 s entra entre os dois trechos (depois de "10 a 20 mil", antes de "vasectomia").

## Pendências e pontos fracos (honesto)
- **Voz sem restauração por IA** (ver acima): timbre de palestra, com reverb da sala. É o ponto mais fraco da peça; se der tempo, passar t1/t2 pelo mesmo ClearVoice das outras.
- C716 10,2–12,75 é o mesmo trecho usado na F5 (1,5–4,05). É o único pedaço do C716 que o trailer não usa; se for pra diferenciar, trocar numa das duas pelo C733 (câmera inclinada, 6–9 s) ou pelo C713 7,6–9,3.
- O C729 mostra o telão com o slide clínico ao longe (ilegível nesse tamanho; a nota 3 do catálogo aceita "de longe"). Se o Meta implicar, trocar por C733.
- Os blocos 1 e 2 passam por cima do terno branco (texto branco com sombra sobre branco); legível nas tiras, mas não é o contraste ideal.
- "R$ 10 a 20 mil" a 130 px é menor que os 150–170 do padrão bold, pra caber nos 940 px.
