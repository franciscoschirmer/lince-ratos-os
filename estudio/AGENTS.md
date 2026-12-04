# Estúdio de edição e motion · RatosOS

Pasta de trabalho pra editar vídeo e fazer motion graphics com Remotion e HyperFrames, transcrição
local com Whisper e ferramentas próprias de áudio, frames e cortes. As regras gerais do sistema
continuam valendo (`AGENTS.md` da raiz): marca, CFM, destinos de arquivo, `/atualizar` no fim.
`CLAUDE.md` da raiz aponta pra cá por `@AGENTS.md`; este arquivo é a base comum pro Claude Code e pro Codex.

## Mapa da pasta

| pasta | o que mora |
|---|---|
| `originais/` | vídeo e áudio bruto (fora do git) |
| `assets/` | imagens, logos, fontes, músicas e efeitos (`efeitos/` vem do `tools/sfx.py gerar`) |
| `refs/` | referências visuais e vídeos de referência (fora do git) |
| `briefs/` | roteiros, identidade visual e planejamento; `briefs/modelos/` tem os modelos a preencher |
| `projects/remotion/` | projeto Remotion (React, `npm run studio`, `npx remotion render`) |
| `projects/hyperframes/` | projeto HyperFrames (HTML, `preview`, `check`, `render`) |
| `tools/` | ferramentas Python (venv em `.venv/`) e `captura.mjs` (Playwright) |
| `transcricoes/` | TXT, SRT, VTT e JSON com timestamps, por vídeo |
| `previews/` | folhas de contato, frames e prévias de revisão (fora do git) |
| `renders/` | exportações finais (fora do git) |

Python do estúdio: `estudio/.venv/Scripts/python.exe` (nunca o `python` do sistema). HyperFrames roda
pelo launcher da skill (`node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs <comando>`, de dentro do
projeto), como a skill `/hyperframes-cli` manda. Remotion roda com `npx remotion ...` dentro de `projects/remotion/`.

## Qual motor

- **HyperFrames**: padrão pra motion, cartões, legendas sobre fala, peça que o Francisco ou a Marina
  vão ajustar no Studio (navegador ou app desktop). HTML e CSS, cada elemento editável.
- **Remotion**: quando o pedido é código React, componente reaproveitável, dado dinâmico (gráfico,
  lista que muda por cliente), render em lote por props, ou quando a referência veio em Remotion.
- Um motor por vídeo. Misturar só com motivo concreto, dito na entrega.
- Edição de fala (cortar erro, pausa, repetição) começa nas ferramentas (`tools/cortes.py`) e na
  skill `edicao-completa`; o motor entra depois, pra legenda e motion por cima do corte.

## Antes de produzir

1. Ler o brief e as referências (`briefs/`, `refs/`). Sem brief, preencher `briefs/modelos/BRIEF.md` com o que o pedido diz e perguntar só o que falta.
2. Registrar no brief o que preservar e o que adaptar da referência.
3. Definir paleta, fontes, composição e assets num guia visual (`STYLE_GUIDE.md` do projeto). A marca do cliente vem da pasta dele; sem isso, a da raiz (mapa do `AGENTS.md` da raiz). Nunca inventar identidade definitiva.
4. Usar logo, telas e informações reais fornecidas. Material ausente é sinalizado, nunca inventado.
5. Planejar as cenas em `STORYBOARD.md`: timestamps, estado de entrada e de saída, função narrativa.
6. Formato padrão inicial: 9:16, 1080×1920, 30 fps. Muda por pedido, sem impor. Duração, resolução e fps ficam em um só lugar (`src/config.ts` no Remotion; `data-width/height/fps/duration` na raiz do HyperFrames).

## Durante

- Animação determinística: o mesmo tempo ou frame produz a mesma imagem. Fontes e assets carregados antes do frame 0, aleatoriedade com semente, nada de `Date.now()`, `Math.random()` ou fetch.
- Springs, easing e motion blur conforme o movimento; legibilidade primeiro (chegada longa, saída curta; título parado depois que pousa).
- Prévia leve separada da exportação de qualidade: subframes e blur pesado são opção de acabamento, não padrão.
- Música e efeitos sincronizados com o que acontece na tela (efeito um frame depois da imagem). Efeitos locais em `assets/efeitos/`; `tools/batidas.py` é ponto de partida, conferir no áudio antes de cortar na batida.
- Legendas e edição de fala saem da transcrição com timestamps (`tools/transcrever.py`), sempre conferindo o áudio original. Pausa não é erro; palavra de baixa confiança não se apaga por isso.
- Depois de qualquer corte: recalcular legendas e motions pelo mapa entre a timeline original e a editada (`tools/cortes.py aplicar --transcricao --mapa`). Nunca ajustar tempo à mão depois de cortar; regenerar.
- Stills e uma amostra curta antes de render longo. Inspecionar frames (`snapshot` no HyperFrames, `--frames` no Remotion, `tools/folha_contato.py` no MP4) e corrigir problema concreto: texto cortado, sobreposição, frame vazio, dessincronia.
- Adaptar a composição pra 9:16, 16:9 e 1:1 recompondo, não recortando o centro.

## Revisão e entrega

- Revisão com escopo definido (o que foi pedido pra mudar), decisões salvas no `STORYBOARD.md` ou no `andamento.md` do cliente pra retomar em outra sessão.
- Conferir o arquivo exportado, não só a prévia: `ffprobe` (resolução, fps, duração, codecs, faixa de áudio), frames decodificados, `tools/loudness.py medir`.
- Texto que sai pra cliente passa pela marca e pelo CFM (regra da raiz). O cliente nunca vê a máquina.
- Serviços pagos (voz, música, imagem por IA) só com chave no `.env` e pedido explícito; os pontos de integração estão no `.env.example`.

## Comandos que mais se usam

```
.venv\Scripts\python.exe tools\transcrever.py originais\video.mp4          # TXT/SRT/VTT/JSON em transcricoes/
.venv\Scripts\python.exe tools\cortes.py propor transcricoes\v\v.json -o cortes.json
.venv\Scripts\python.exe tools\cortes.py aplicar originais\v.mp4 cortes.json -o renders\v-cortado.mp4 --transcricao transcricoes\v\v.json --mapa renders\v.mapa.json
.venv\Scripts\python.exe tools\legendas_hyperframes.py transcricoes\v\v.json -o projects\hyperframes\compositions\legendas.html
.venv\Scripts\python.exe tools\folha_contato.py renders\v.mp4
.venv\Scripts\python.exe tools\loudness.py medir renders\v.mp4
```

Setup em máquina nova e lista completa: `README.md` desta pasta.
