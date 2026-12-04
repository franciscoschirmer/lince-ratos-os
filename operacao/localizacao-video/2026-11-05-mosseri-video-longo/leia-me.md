# Reel do Mosseri sobre vídeo longo · versão PT-BR

Localização (dublagem + legenda) do reel do Colin and Samir com o Adam Mosseri sobre o
Instagram passar a aceitar vídeo longo e horizontal. Feito em 2026-11-05.

- Fonte: https://www.instagram.com/reel/De9qKAvJFKY/ (1080x1920, 82,7 s)
- Resultado: `Mosseri-video-longo-PT-BR.mp4` (fora do git pelo `*.mp4`; vive só nesta máquina)
- Roteiro em PT com falante e janela de tempo: `roteiro.json`
- Legendas prontas: `legendas.ass`
- Metadata do post original: `original.info.json`

## Como foi feito (fluxo, pra repetir noutro vídeo)

1. `yt-dlp -f "bv*+ba/b"` baixa o reel na resolução cheia.
2. `transcrever.py` (skill edicao-completa, faster-whisper medium, CPU) transcreve o inglês com tempo
   por palavra. O whisper pulou uma fala curta; a legenda queimada entregou o que faltava.
3. Falantes separados por plano de câmera (folha de contato dos cortes com `select=gt(scene,0.25)`).
4. Tradução à mão no `roteiro.json`: tom de podcast, frases encurtadas onde o inglês é rápido.
5. `scripts/dublar.py roteiro.json pasta` sintetiza cada bloco com edge-tts (neural, sem chave) e
   encaixa na janela original: ritmo natural se cabe, acelera até 1,3x se não cabe, estoura e avisa
   no relatório se passar disso. Sai `dub.wav` e `palavras-pt.json` (tempo de cada palavra já na
   linha do tempo do vídeo, pelas marcas WordBoundary da síntese).
6. `scripts/apagar_legenda.py` apaga a legenda queimada frame a frame (texto branco/amarelo
   centralizado numa faixa fixa), só nos planos de câmera (`--permitir`) e perto de fala
   (`--palavras`). Dilatação 12, raio 8, Telea. Gravação de tela fica intacta.
7. `scripts/titulo.py` desenha o card de título em PT nas mesmas caixas amarelas do original.
8. `scripts/legendar.py palavras-pt.json legendas.ass --permitir ... --destaque Exato.` monta a ASS no
   estilo original (Helvetica Bold, 1 a 3 palavras, centralizada em y=1385, destaque em amarelo).
9. Áudio: dublagem + cama de ambiente tirada do próprio vídeo, loudnorm em duas passagens
   (-14 LUFS, -1 dBTP). Montagem final com overlay do card (mesma saída deslizante do original,
   3,63 a 3,97 s) e filtro `ass` com `fontsdir`.

## Decisões

- Vozes: Mosseri = pt-BR-AntonioNeural (nativa); Samir = en-US-AndrewMultilingualNeural, porque fala
  PT limpo e pronuncia o título em inglês ("A Wiener Dog Bit My Butt"), que foi mantido como no original.
- "two-by-ones" virou "dois por um": nenhuma grafia fez o Antonio pronunciar o termo de forma aceitável.
- "awareness" virou "dar visibilidade".
- Limite do método: na camiseta branca do Samir junto do microfone o inpainting deixa um borrão leve,
  que a legenda nova cobre. Clonagem de voz (ElevenLabs) deixaria mais nativo, mas precisa de chave.
- Ninguém ouviu o resultado antes de salvar: a conferência de naturalidade e sincronia é do Francisco.
