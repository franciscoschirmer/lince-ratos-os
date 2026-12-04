# Relatório da instalação do estúdio · 2026-11-25

Executado localmente nesta máquina (não é ambiente remoto): Windows 11 Home 10.0.26300, x64,
Intel i5-12500H, NVIDIA GeForce RTX 2050 4 GB (driver 621.24, CUDA 13.5) + Intel Iris Xe, 24 GB de RAM,
115 GB livres no C:. Shell: Git Bash e PowerShell 5.1. Agente: Claude Code. Pasta de trabalho:
`ratos-os/` (OneDrive); o estúdio foi criado em `ratos-os/estudio/` em vez de espalhar dez pastas na
raiz, pra não quebrar o mapa de pastas do sistema. Origem do pedido: `Prompt-Instalacao-Completa (1).pdf`.

## Status por peça

| peça | status | evidência |
|---|---|---|
| Remotion 4.0.547 | **pronto** (prévia e exportação validadas) | 2 composições; Studio HTTP 200 em http://localhost:3010; frames 0/75/149 inspecionados; still do quadro 75 idêntico em duas passagens (diferença 0); MP4 1080×1920 30 fps 5,013 s h264+aac; áudio medido nos quadros 0, 24 e 75 |
| HyperFrames 0.9.67 | **pronto** (prévia e exportação validadas) | `check --json` ok; snapshots em 5 instantes inspecionados; frame 1,6 s idêntico em duas passagens (diferença 0); MP4 1080×1920 30 fps 5,000 s h264+aac; RMS -23,6/-14,1/-12,0 dBFS nos efeitos e silêncio digital fora deles |
| HyperFrames Studio no navegador | **validado, inclusive edição visual** | http://127.0.0.1:3002/#project/hyperframes; mudança de texto ("pronto" → "ligado"), de posição (arrasto no canvas → `style="translate: 0px 263.609px"`) e de tempo (clipe do ding 2,533 → 2,85 s) gravadas nos `.html`, mantidas ao reabrir e exportadas em `renders/hyperframes-teste-editado-no-studio.mp4`; depois revertidas |
| HyperFrames Studio app desktop | **não instalado** (pendente, precisa de você) | existe pra Windows x64 como zip; download e login são ação sua (ver pendências) |
| Transcrição Whisper | **validada com fala real em português** | faster-whisper large-v3 na GPU: 16 s em 6,9 s; texto correto; palavra a palavra conferido ("Gente" em 3,72 s depois da pausa de 3,46 s); perfil de CPU (medium) também validado |
| Skills oficiais | **configuradas** | Remotion: 14 skills em `.claude/skills/remotion-*` (commit a3f4098, `skills-lock.json`); HyperFrames: pacote global já existente em `~/.claude/skills/` |
| Ferramentas de apoio | **prontas e testadas** | `tools/TESTES-ferramentas.md` (uma linha por ferramenta, com números) |
| Playwright | **validado** | JS: `tools/captura.mjs` → PNG 1080×1920; Python: `previews/playwright-python.png`, Chromium 159 |

## O que foi feito, na ordem

1. **Ambiente.** Já existiam e foram mantidos: Git 2.56, Node 22.23.5, npm 11.5.2, FFmpeg/FFprobe 9.0.2,
   Python 3.12.10, faster-whisper no Python do sistema com modelos em cache. Nada reinstalado.
2. **Estrutura.** `estudio/{originais,assets/{imagens,logos,fontes,musicas,efeitos},refs,briefs/modelos,projects,tools,transcricoes,previews,renders}` com `.gitkeep` e `.gitignore` próprio (mídia, venv, node_modules, caches e renders fora do git; `.env.example` dentro).
3. **venv** `estudio/.venv` (`python -m venv`), pacotes: numpy, librosa, soundfile, pillow, imageio-ffmpeg, playwright, faster-whisper (puxou ctranslate2 4.9.1, onnxruntime, scipy, numba). Depois `nvidia-cublas-cu12` e `nvidia-cudnn-cu12` pra GPU. Congelado em `requirements.txt` (54 linhas).
4. **Playwright JS** em `estudio/tools/` (`npm install playwright`, `npx playwright install chromium`).
5. **Skills do Remotion:** `npx skills add remotion-dev/skills -a claude-code -s '*' -y --copy` (projeto, cópia, só Claude Code; o Codex vê pela ponte `.agents/skills`).
6. **Projeto Remotion:** `npx create-video@latest --yes --blank remotion` em `estudio/projects/`; depois `@remotion/transitions`, `google-fonts`, `media`, `captions`, `layout-utils` na mesma versão 4.0.547; elemento oficial `word-highlight-captions` via `npx remotion elements use`.
7. **Projeto HyperFrames:** `init hyperframes --skip-skills --skill=hyperframes --resolution portrait --non-interactive` pelo launcher da skill (`~/.claude/skills/hyperframes/scripts/plugin-cli.mjs`). `doctor`: FFmpeg, FFprobe e Chrome headless ok; whisper.cpp, Kokoro, MusicGen e Docker ausentes (opcionais, não usados).
8. **Ferramentas** em `estudio/tools/` (Python + 1 Node): transcrever, sfx, inspecionar, extrair, folha_contato, transicao, batidas, loudness, legendas, cortes, legendas_hyperframes, preparar_teste, captura.mjs.
9. **Mídia de teste local:** `assets/imagens/midia-teste.mp4` (testsrc2 + tom 330 Hz, 3 s), `quadro-teste.png`, efeitos em `assets/efeitos/` (whoosh, pop, clique, ding, boom, blip, tick, sintetizados em numpy). Amostra de fala: 16 s de `clientes/gabriela-castello/conteudos/2026-10-14-caixinha/bruto-limpo.mp4` (gravação interna, uso só local) → `originais/amostra-fala-pt.mp4/.wav`.
10. **Composições de teste** nos dois motores (5 s, 9:16, texto "Estúdio de Motion pronto", entrada de texto, forma animada, transição, 3 efeitos sincronizados, mídia local) e amostra de fala com legendas palavra a palavra (16 s) em cada um.
11. **Regras e modelos:** `estudio/AGENTS.md` (base comum Claude Code e Codex), `briefs/modelos/{BRIEF,STYLE_GUIDE,STORYBOARD,ANIMATION_GUIDE}.md`, `.env.example`, linhas novas no `AGENTS.md` da raiz (mapa e pastas). `README.md` do estúdio.

## Testes e resultados

### Whisper
- `tools/transcrever.py originais/amostra-fala-pt.mp4` → `transcricoes/amostra-fala-pt/amostra-fala-pt.{txt,srt,vtt,json,meta.json}`. Modelo large-v3, cuda int8_float16, carga 16,9 s, transcrição 6,9 s (2,3× tempo real), idioma pt (prob. 1,0), 4 segmentos, 32 palavras.
- Texto reconhecido: "Doutora, tem alguma medicação que ajude a ter mais disposição? Gente, essa resposta é difícil de dar, né? Porque tem tanta coisa que pode causar cansaço físico, mental, indisposição, tanta coisa. Desidratação." Confere com a fala.
- Sincronia conferida: "disposição?" termina em 3,46 s, "Gente," começa em 3,72 s (pausa real); RMS do áudio confirma fala nas janelas das palavras e silêncio na pausa de 14,40–14,97 s (-26,9 dBFS contra -18/-21 na fala).
- Perfil de CPU: `--modelo medium --dispositivo cpu` → carga 5,5 s, transcrição 11,3 s (1,4× tempo real), mesmo texto.
- Ressalva real: o Whisper esticou "cansaço" (9,56–11,36 s) por cima de uma pausa de ~0,7 s; é por isso que o `cortes.py propor` é só proposta.
- Contratempo resolvido: faster-whisper 1.2.1 chama `av.open(..., metadata_errors=...)` e o PyAV 19 não aceita; o `transcrever.py` decodifica o áudio com soundfile e passa o array, sem tocar nas versões.

### Remotion (rodado pelo agente delegado, conferido por mim no ffprobe e nos frames decodificados)
- `npx tsc --noEmit` e `npm run lint` sem erro. `npx remotion compositions`: TesteEstudio 30 fps 1080×1920 150 quadros; AmostraLegendas 480 quadros.
- Studio: `npx remotion studio --no-open --port 3010` → "Server ready", HTTP 200, HTML do Studio em /TesteEstudio.
- Frames 0/75/149 (`out/frames/`) inspecionados; correção feita: a etiqueta da cena A sobrepunha o rótulo da cena B durante o crossfade, movida pra baixo.
- Determinismo: `still --frame=75` antes e depois de renderizar o quadro 10: 0 pixels diferentes.
- `out/teste-estudio.mp4`: h264 1080×1920 30/1, 5,013 s, aac. Frames decodificados em 0,0/2,5/4,9 s iguais aos stills. Áudio: RMS 0,164 em 0,00–0,45 s (whoosh), 0,233 em 0,80–0,92 s (pop, quadro 24), 0,156 em 2,50–3,40 s (ding, quadro 75), zero fora.
- `out/amostra-legendas.mp4`: 16,000 s, aac; frames em 1,0/5,0/12,0 s com "alguma", "resposta" e "físico," destacadas nos tempos certos.
- `out/trecho.mp4` (quadros 60–90): 1,033 s.
- Cópias em `renders/remotion-teste.mp4` (4,1 MB) e `renders/remotion-amostra-legendas.mp4` (18 MB).

### HyperFrames
- `lint`: 0 erros. `check --json`: ok geral; 1 erro de contraste corrigido (scrim sólido atrás do texto da cena 2); avisos restantes: `timeline_track_too_dense` (5 elementos numa cena), `outside_safe_zone` em dois textos perto do limite inferior, `first_frame_empty` (consequência da entrada de texto pedida; a barra já está no frame 0).
- Snapshots em 0,5/1,6/2,45/2,7/4,5 s inspecionados (folha de contato); frames decodificados do MP4 em 0,0/1,6/2,5/4,9 s conferem.
- Determinismo: snapshot em 1,6 s, outros instantes, snapshot em 1,6 s de novo: diferença máxima 0, 0 pixels diferentes.
- `renders/hyperframes-teste.mp4`: h264 1080×1920 30/1, 5,000 s, aac 48 kHz estéreo, 800 KB, 28,6 s de render (GPU por hardware). Áudio: -23,6 dBFS no whoosh (0,133 s), -14,1 no pop (1,033 s), -12,0 no ding (2,533 s), -180 (silêncio digital) fora; pico -2,9 dBFS.
- `renders/hyperframes-amostra-legendas.mp4`: 16,000 s, 22,2 MB; legendas em grupos de 2–4 palavras com destaque progressivo; correção feita: espaço entre palavras sumia com a escala de ênfase (margem por palavra, escala 1,04).
- Studio no navegador: preview em segundo plano (PID 7400), HTTP 200; edição de texto, posição e tempo pela interface gravada nos arquivos, mantida ao reabrir e exportada (`renders/hyperframes-teste-editado-no-studio.mp4`, 5,0 s). Depois: texto e posição revertidos no arquivo, ding de volta a 2,533 s por `timeline move`, `check` ok.

### Ferramentas e Playwright
- Resumo em `tools/TESTES-ferramentas.md`. Destaques: corte de uma pausa real (14,40→14,9667 s) com mapa e transcrição remapeada, "Desidratação." de 15,04 pra 14,473 s, com fala confirmada no render (-19,2 dBFS) onde antes era pausa; correlação 0,970 da envoltória depois do corte, atraso ≤ 10 ms. Loudness -14,8 LUFS / TP -1,0 dBTP na amostra; normalização -17,8 → -14,2 LUFS no wav. Bibliotecas Python leram e analisaram o áudio do teste (`batidas.py` no midia-teste e na amostra).
- Playwright: `captura.mjs` (JS, Chromium 159) e o pacote Python abriram o Chromium e capturaram PNG 1080×1920.

### Legendas importadas nos dois motores
- Remotion: JSON → `Caption[]` por `scripts/converter-legendas.mjs`, elemento oficial de destaque por palavra.
- HyperFrames: JSON → cena `compositions/legendas.html` por `tools/legendas_hyperframes.py`, host `data-track-kind="captions"`.
- Corte numa pausa com legendas ressincronizadas: feito pelo `cortes.py` (acima); as cenas de legenda se regeneram a partir da transcrição remapeada (`amostra-fala-pt-cortada.transcricao.json`). A amostra original foi preservada.

## Fontes consultadas
- https://www.remotion.dev/docs · https://www.remotion.dev/docs/ai/skills · https://github.com/remotion-dev/skills · https://www.remotion.dev/license
- https://github.com/heygen-com/hyperframes · https://hyperframes.heygen.com/quickstart · https://hyperframes.heygen.com/studio · https://hyperframes.heygen.com/studio-app.md · https://hyperframes.heygen.com/packages/studio · https://hyperframes.studio/studio/download · https://github.com/heygen-com/hyperframes/releases (v0.9.96 em 25/11/2026)
- https://github.com/SYSTRAN/faster-whisper · https://github.com/openai/whisper
- Skills locais: `remotion-*` (14) e `hyperframes`, `hyperframes-cli` e suas referências.

## Pendências reais

1. **App desktop do HyperFrames Studio (ação sua):** baixar `HyperFrames-win-x64.zip` em https://hyperframes.studio/studio/download?os=windows, descompactar, abrir `HyperFrames-win32-x64\HyperFrames.exe`, entrar com uma conta HeyGen gratuita e, de dentro de `estudio/projects/hyperframes`, rodar `... open .` (o agente pode fazer o download e abrir se você autorizar; o login é seu).
2. **Licença do Remotion:** empresa com 4+ pessoas precisa da Company License pra uso comercial. Decisão da Victoria antes de peça de cliente; chave em `.env`.
3. **Versão do HyperFrames:** o projeto pina 0.9.67 (a skill instalada); 0.9.96 é a última. Atualizar é seu passo: `npx hyperframes skills update` e depois o launcher com `--cli-version latest upgrade --project .`.
4. **Render do Remotion precisa de internet** por causa do `@remotion/google-fonts`; pra ficar offline, fontes locais em `public/` com `@font-face`.
5. **OneDrive:** `estudio/` fica dentro da pasta sincronizada; `node_modules` (3 árvores) e `.venv` geram muitos arquivos pequenos no sync. Funciona, mas se incomodar, mover só os ambientes pra fora (ex.: `C:\estudio-env`) é uma troca de caminho no README.
6. **Pasta de prévia aberta:** o preview do HyperFrames (porta 3002) e o Remotion Studio (porta 3010) ficaram no ar nesta sessão; `preview --stop` e fechar o processo do Remotion quando acabar.

## Endereços e arquivos desta sessão

- Remotion Studio: http://localhost:3010 (composições /TesteEstudio e /AmostraLegendas)
- HyperFrames Studio (navegador): http://127.0.0.1:3002/#project/hyperframes
- MP4s de teste: `estudio/renders/remotion-teste.mp4` · `estudio/renders/hyperframes-teste.mp4` (mais `remotion-amostra-legendas.mp4`, `hyperframes-amostra-legendas.mp4`, `hyperframes-teste-editado-no-studio.mp4`, `amostra-fala-pt-cortada.mp4`)
- Transcrição de teste: `estudio/transcricoes/amostra-fala-pt/amostra-fala-pt.{txt,srt,vtt,json}` (modelo large-v3, GPU)
- Frames e folhas: `estudio/previews/` (hyperframes/, remotion-montagem-decodificada.png, folhas e waveforms das ferramentas)
