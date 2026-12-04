# Estúdio de edição e motion

Pasta de trabalho pra editar vídeo e fazer motion graphics com dois motores (Remotion e HyperFrames),
transcrição local com Whisper e ferramentas próprias de áudio, frames, legendas e cortes. Montado em
2026-11-25 nesta máquina (Windows 11, i5-12500H, RTX 2050 4 GB, 24 GB de RAM). As regras de produção
estão em `AGENTS.md` desta pasta; o relatório da instalação, com cada teste e seu resultado, em
`RELATORIO-instalacao.md`.

## O que está instalado (versões que funcionaram)

| peça | versão | onde |
|---|---|---|
| Git | 2.56 | PATH |
| Node.js / npm | 22.23.5 / 11.5.2 | PATH |
| FFmpeg / FFprobe | 9.0.2 (gyan.dev, winget) | PATH |
| Python | 3.12.10 | `python` (não existe `python3` nesta máquina) |
| venv do estúdio | `estudio/.venv` | numpy 2.5, scipy 1.18, librosa 1.0.1, soundfile 0.14, Pillow 13, imageio-ffmpeg 0.8, playwright 1.65, faster-whisper 1.2.1, ctranslate2 4.9.1, cuBLAS/cuDNN 12 por pip (`requirements.txt`) |
| Playwright (JS) | 1.65.1, Chromium 159 | `estudio/tools/` (`package.json`), navegador em `%LOCALAPPDATA%\ms-playwright` |
| Remotion | 4.0.547 (React 19.3, TypeScript 5.9) | `estudio/projects/remotion/` |
| HyperFrames CLI | 0.9.67 (pin do projeto; 0.9.96 é a última) | roda pelo launcher da skill, Chrome headless em `~/.cache/hyperframes` |
| Whisper | faster-whisper, modelos `large-v3` (2,9 GB), `medium`, `small`, `base` | `~/.cache/huggingface/hub` |

## Skills oficiais configuradas

| fonte | onde ficou | como foi instalada |
|---|---|---|
| Remotion · https://github.com/remotion-dev/skills (commit a3f4098) | `.claude/skills/remotion-*` (14 skills: best-practices, create, markup, interactivity, captions, render, studio, elements, multimedia, maps, docs, saas, license, upgrade); `skills-lock.json` na raiz | `npx skills add remotion-dev/skills -a claude-code -s '*' -y --copy` |
| HyperFrames · https://github.com/heygen-com/hyperframes | `~/.claude/skills/hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling` (instalação global, já existia) | `npx hyperframes skills update` (o dono roda; o agente não atualiza skill) |

O Codex enxerga as mesmas skills de projeto pela ponte `.agents/skills` → `.claude/skills` (o `/setup` cria).
Nenhuma skill de outro autor foi adicionada neste setup.

## Mapa de pastas

| pasta | o que vai aqui | git |
|---|---|---|
| `originais/` | vídeo e áudio bruto | fora |
| `assets/imagens`, `logos`, `fontes`, `musicas`, `efeitos` | material da peça; `efeitos/` é gerado (`tools/sfx.py gerar`) | fontes, logos e png leves entram; música e wav ficam fora |
| `refs/` | referências visuais e de vídeo | fora |
| `briefs/` | brief, guia visual, storyboard, guia de animação de cada produção (modelos em `briefs/modelos/`) | entra |
| `projects/remotion/`, `projects/hyperframes/` | um projeto por motor, com dependências e lockfile próprios | código entra; `node_modules`, caches e renders ficam fora |
| `tools/` | ferramentas Python e `captura.mjs` | entra |
| `transcricoes/<nome>/` | TXT, SRT, VTT, JSON, meta e correções | entra |
| `previews/` | folhas de contato, frames, prévias | fora |
| `renders/` | MP4 finais | fora |

Mídia pesada nunca sobe pro GitHub (`estudio/.gitignore`). Em outra máquina, `tools/preparar_teste.py`
recria a mídia de teste e copia os assets pros dois projetos.

## Como rodar

Todos os comandos de dentro de `estudio/`, no PowerShell ou no Git Bash. `PY` abaixo é `.venv\Scripts\python.exe`.

### Remotion (`projects/remotion/`)

```
cd projects\remotion
npm run studio            # Remotion Studio em http://localhost:3010 (sem abrir navegador sozinho)
npm run frames:teste      # frames 0, 75 e 149 em out/frames/ (PNG)
npm run still:teste       # um still do frame 75 em out/still.png
npm run trecho:teste      # só os frames 60 a 90 em out/trecho.mp4
npm run render:teste      # MP4 completo da composição de teste em out/teste-estudio.mp4
npm run render:legendas   # amostra de fala com legendas em out/amostra-legendas.mp4
npx remotion render <Composicao> out/x.mp4 --props=./props.json   # qualquer composição, com props
```

Composições registradas em `src/Root.tsx`: `TesteEstudio` (5 s: cena A com headline em mola, anel
animado e imagem de teste; crossfade de 20 quadros centrado no quadro 75; cena B com o vídeo de teste;
whoosh, pop e ding nos quadros 0, 24 e 75, as mesmas constantes dos eventos visuais) e `AmostraLegendas`
(16 s, vídeo da amostra com o elemento oficial `WordHighlightCaptions`). Duração, largura, altura, fps e
os quadros dos eventos ficam em `src/config.ts`. Assets vão em `public/` e entram por `staticFile()`.
Legendas: `scripts/converter-legendas.mjs` converte o JSON da transcrição pro formato `@remotion/captions`
(`src/AmostraLegendas/legendas-amostra-fala-pt.ts`). O Studio também renderiza pelo botão Render.

Dois avisos: as fontes vêm de `@remotion/google-fonts` e baixam da rede no render (sem internet, o render
falha; pra ficar offline, colocar o `.woff2` em `public/` e carregar com `@font-face`); e exportar uma lista
não contígua de frames (`--frames=0,75,149`) com áudio dá erro no Remotion 4.0.547, por isso o script
`frames:teste` leva `--muted` (um intervalo contíguo como `60-90` não tem o problema).

Licença: Remotion é grátis pra pessoa física e empresa de até 3 pessoas; acima disso, uso comercial
pede a Company License (https://www.remotion.dev/license). A Lince tem mais de 3 pessoas: decisão da
Victoria antes de usar o Remotion em peça de cliente. A chave entra em `.env` (`REMOTION_LICENSE_KEY`) e
vai no render com `--license-key`.

### HyperFrames (`projects/hyperframes/`)

O comando `npx hyperframes <x>` das skills, nesta máquina, é:

```
node "$HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs" <x>      # Git Bash
node "$env:USERPROFILE\.claude\skills\hyperframes\scripts\plugin-cli.mjs" <x>   # PowerShell
```

rodado de dentro de `projects/hyperframes/`. Os scripts do `package.json` (`npm run dev`, `check`, `render`)
chamam a mesma CLI pinada em 0.9.67.

```
... lint                              # erros de forma
... check --json                      # lint + runtime + layout + contraste + motion (o portão antes de render)
... snapshot --at 0.5,1.6,2.5,4.5     # PNGs pra olhar (em .hyperframes/artifacts/snapshots/)
... preview --background --port 3002  # Studio no navegador: http://127.0.0.1:3002/#project/hyperframes
... preview --status | --stop
... render --quality looks -o ../../renders/x.mp4                 # draft | looks | delivery
... render -c compositions/amostra-legendas.html -o ../../renders/y.mp4   # uma composição independente
... timeline --json | timeline move "#id" 2.5 | timeline undo receipt.json
```

Composições: `index.html` (raiz `main`, 5 s, 1080×1920, 30 fps: cena `abertura` + cena `midia` + 3 efeitos
sonoros), `compositions/amostra-legendas.html` (16 s, amostra de fala com a cena `legendas.html` gerada
pela transcrição). Duração, tamanho e fps ficam nos atributos `data-*` da raiz de cada composição.
`AGENTS.md`/`CLAUDE.md` dentro do projeto são os do scaffold oficial.

#### HyperFrames Studio: navegador e app desktop

- **No navegador (validado):** `preview --background --port 3002` e abrir
  `http://127.0.0.1:3002/#project/hyperframes`. Painéis: Compositions/Assets/Code à esquerda, Preview no
  centro, Design/Layers/Variables à direita, Timeline embaixo. Clicar num elemento do canvas ou num clipe
  da timeline abre o painel Design (texto por camada, fonte, tamanho, posição); arrastar o clipe muda o
  tempo; arrastar no canvas muda a posição. Tudo grava direto nos arquivos `.html` (o Studio acrescenta
  `data-hf-id` nos elementos; é normal). `Export` renderiza pela interface. Parar: `preview --stop`.
- **App desktop (não instalado, depende de você):** existe pra Windows x64 como zip, sem instalador:
  https://hyperframes.studio/studio/download?os=windows (`HyperFrames-win-x64.zip`). Descompacta, abre a
  pasta `HyperFrames-win32-x64` e roda `HyperFrames.exe`; pede login numa conta HeyGen gratuita. Depois,
  de dentro do projeto: `... open .` (isso para a prévia do navegador). Voltando do app, rodar `... catch-up`
  antes de mexer nos arquivos. Guia: https://hyperframes.heygen.com/studio-app.md

### Transcrição com Whisper (português, local, sem API)

```
PY tools\transcrever.py originais\video.mp4                       # large-v3, GPU se houver, idioma pt
PY tools\transcrever.py originais\video.mp4 --modelo medium --dispositivo cpu   # perfil de CPU
PY tools\transcrever.py a.mp4 b.wav --idioma pt --max-chars 42
```

Sai em `transcricoes/<nome>/`: `<nome>.txt`, `.srt`, `.vtt` (blocos curtos, quebrando em fim de frase),
`.json` (segmentos e palavras com início, fim e probabilidade, mais os blocos de legenda) e
`.meta.json` (modelo, dispositivo, tempos). Parâmetros fixos: `language=pt`, `task=transcribe` (nunca traduz),
`word_timestamps=True`, `vad_filter=True` (Silero), timestamps presos ao arquivo original.
Correção de texto vai em `<nome>.correcoes.json`, nunca por cima do original.

Perfis medidos nesta máquina com a amostra de 16 s:

| perfil | modelo | dispositivo | carga | transcrição |
|---|---|---|---|---|
| padrão | large-v3 | cuda (RTX 2050, int8_float16) | ~17 s | 6,9 s (2,3× tempo real) |
| CPU | medium | cpu (int8) | 5,5 s | 11,3 s (1,4× tempo real) |
| CPU, máxima qualidade | large-v3 | cpu (int8) | lento: cerca de 2,5 min por minuto de vídeo (medido pela skill `edicao-completa`) | |

A GPU funciona porque cuBLAS e cuDNN 12 vieram por pip dentro do venv e o `transcrever.py` põe as DLLs
no PATH antes de carregar o modelo. Se a GPU falhar, ele cai pra CPU sozinho e avisa.
Modelo só de inglês (`.en`) é recusado.

### Legendas nos dois motores

- JSON da transcrição → lista de palavras `{text,start,end,startMs,endMs}`: `PY tools\legendas.py palavras <json> -o palavras.json`.
- **HyperFrames:** `PY tools\legendas_hyperframes.py transcricoes\<n>\<n>.json -o projects\hyperframes\compositions\legendas.html`
  gera a cena com grupos de 2 a 4 palavras e destaque progressivo (cor de acento) palavra a palavra;
  monta-se com um host `data-track-kind="captions"` (exemplo em `compositions/amostra-legendas.html`).
- **Remotion:** `AmostraLegendas` em `src/AmostraLegendas/` lê `public/amostra-fala-pt.json`, converte pro
  formato `@remotion/captions` e usa páginas estilo TikTok com a palavra atual destacada.
- SRT/VTT prontos: `PY tools\legendas.py converter <entrada> -o <saida>` (json ↔ srt ↔ vtt).
- Buscar um trecho pelo assunto: `PY tools\legendas.py buscar <json> "texto"`.

### Cortar fala e manter tudo sincronizado

```
PY tools\cortes.py propor transcricoes\v\v.json -o cortes.json [--pausa-min 0.7 --margem 0.08]
PY tools\cortes.py aplicar originais\v.mp4 cortes.json -o renders\v-cortado.mp4 --transcricao transcricoes\v\v.json --mapa renders\v.mapa.json
PY tools\cortes.py mapear renders\v.mapa.json 15.04
```

`propor` só lista pausas candidatas (início, fim, motivo); quem decide é quem edita, olhando o áudio
(`tools/transicao.py`, `tools/batidas.py`). `aplicar` corta com margem, encaixa no frame, escreve o mapa
original → editado e remapeia a transcrição (JSON, SRT, VTT). Depois do corte, as legendas dos motores
são geradas de novo a partir da transcrição remapeada.

### Ferramentas de apoio (`tools/`)

| ferramenta | faz |
|---|---|
| `inspecionar.py` | duração, resolução, fps, codecs, faixas de áudio (`--json`) |
| `extrair.py audio\|frame\|frames` | áudio wav; frame exato por timestamp; sequência de frames |
| `folha_contato.py` | grade de N frames distribuídos pela timeline, com o tempo em cada um |
| `transicao.py` | tira de frames ao redor de um instante (pra conferir corte ou transição) |
| `batidas.py` | waveform, energia RMS, picos de ataque, bpm e batidas (ponto de partida; conferir) |
| `sfx.py gerar\|tom\|silencio\|mixar` | efeitos sintetizados, mixagem e sincronização por timestamps (JSON de eventos) |
| `loudness.py medir\|normalizar` | LUFS integrado, LRA, true peak, amostras clipadas; normalização em dois passos |
| `legendas.py` | conversões, lista de palavras, deslocamento, busca |
| `cortes.py` | propor, aplicar (com mapa e remapeamento), mapear |
| `legendas_hyperframes.py` | cena de legendas do HyperFrames a partir da transcrição |
| `preparar_teste.py` | recria mídia de teste e copia assets pros projetos |
| `captura.mjs` | `node tools\captura.mjs <url ou .html> -o previews\x.png --largura 1080 --altura 1920` (Playwright) |

Cada uma tem `--help`. Testes de cada ferramenta com números: `tools/TESTES-ferramentas.md`.

## Como escolher o motor

- **HyperFrames** quando a peça é motion, cartão, legenda sobre fala, ou quando alguém vai ajustar no
  Studio depois. HTML e CSS, cada elemento editável, check de layout e contraste de graça.
- **Remotion** quando é componente React reaproveitável, dado dinâmico, render em lote por props, ou a
  referência já veio em Remotion. Lembrar da licença.
- Um motor por vídeo. A edição de fala (corte de erro, pausa, repetição) vem antes, pelas ferramentas.

## Serviços externos

Nenhum é usado pelo setup ou pelos testes. Pontos de integração e placeholders em `.env.example`
(locução, HeyGen, imagem, música, licença do Remotion). Copiar pra `.env` só quando contratado.

## Retomar em outra sessão (sem reinstalar)

1. `cd estudio`; o venv e os `node_modules` já estão lá. Faltando: `python -m venv .venv && .venv\Scripts\pip install -r requirements.txt`, `cd tools && npm install && npx playwright install chromium`, `cd projects\remotion && npm install`.
2. Mídia de teste e assets: `PY tools\preparar_teste.py`. Efeitos: `PY tools\sfx.py gerar`.
3. Prévias: `npm run studio` no Remotion (porta 3010); `... preview --background --port 3002` no HyperFrames.
4. Brief da produção: copiar `briefs/modelos/*.md` pra `briefs/<cliente>-<peça>/` e preencher.
5. Modelos do Whisper já estão no cache; a primeira transcrição de um modelo novo baixa sozinha.

## Exemplos de pedido

**Editar um bruto:** "Edita `originais/dr-walter-fungo.mov` pro Reels: corta erro, pausa e repetição,
legenda palavra a palavra com a ID do Walter, cartão final com o CTA do roteiro. Brief em
`briefs/walter-fungo/BRIEF.md`." O agente transcreve, propõe cortes com motivo, aplica com mapa,
gera as legendas no HyperFrames, confere frames e loudness e entrega o MP4 em `renders/` com a lista de cortes.

**Motion a partir de referências:** "Faz um motion de 12 s, 9:16, pra abrir o lançamento do Luis Henrique,
no estilo de `refs/launch-ref.mp4` (preservar o ritmo e as transições, adaptar paleta pra marca dele).
Texto: 'Core Potência Médica · 10 de dezembro'. Logo em `assets/logos/`." O agente preenche
BRIEF, STYLE_GUIDE, STORYBOARD e ANIMATION_GUIDE, monta no HyperFrames, roda check e snapshots, abre o
Studio pra revisão e renderiza quando aprovado.
