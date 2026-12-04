# Estúdio Remotion (teste)

Projeto Remotion 4.0.547 (React 19, TypeScript) com duas composições de teste em
1080×1920, 30 fps. Serve pra validar que o estúdio de motion está pronto:
fontes, animação por mola, transição, mídia local, efeitos sonoros sincronizados
e legendas palavra a palavra.

## As duas composições

| id | duração | o que é |
|---|---|---|
| `TesteEstudio` | 5 s (150 quadros) | Cena A (fundo escuro, headline "Estúdio de Motion pronto" entrando com mola, anel orbital animado, imagem de teste no canto) → crossfade em 2,5 s → Cena B (`midia-teste.mp4` cobrindo o quadro, rótulo "mídia de teste local" e texto de encerramento). Efeitos sonoros: `whoosh` quando a headline entra (quadro 0), `pop` quando o anel aparece (quadro 24) e `ding` no centro da transição (quadro 75). |
| `AmostraLegendas` | 16 s (480 quadros) | `amostra-fala-pt.mp4` (720×1280, escalado 1,5× pra cobrir 1080×1920, com o áudio original) e legendas em páginas de ~1,2 s com a palavra falada destacada em azul, no terço inferior dentro da área segura. |

Código em `src/`:

- `config.ts`: `FPS`, `LARGURA`, `ALTURA`, `DURACAO_S` e as marcas de tempo dos efeitos sonoros.
- `fontes.ts`: carrega a Inter via `@remotion/google-fonts` (bloqueia o render até a fonte estar pronta).
- `TesteEstudio/`: `CenaA.tsx`, `CenaB.tsx` e `TesteEstudio.tsx` (TransitionSeries + trilha de efeitos sonoros).
- `AmostraLegendas/`: `AmostraLegendas.tsx`, `word-highlight-captions.element.tsx` (elemento oficial do Remotion, instalado com `remotion elements use`; não editar à mão) e `legendas-amostra-fala-pt.ts` (gerado).
- `Root.tsx`: registra as duas composições.

## Abrir o Studio

```bash
npm run studio
```

Abre em http://localhost:3010 (sem abrir o navegador sozinho: `--no-open`). Pra
ver uma composição direto: http://localhost:3010/TesteEstudio ou
http://localhost:3010/AmostraLegendas. Os textos, cores e animações das cenas são
elementos `Interactive`, então dá pra selecionar, mover e editar no Studio e salvar
de volta no código.

## Exportar

| comando | sai em | o que faz |
|---|---|---|
| `npm run render:teste` | `out/teste-estudio.mp4` | MP4 completo do TesteEstudio (h264 + aac) |
| `npm run render:legendas` | `out/amostra-legendas.mp4` | MP4 completo do AmostraLegendas |
| `npm run frames:teste` | `out/frames/element-000.png`, `-075.png`, `-149.png` | três quadros em PNG (renderiza sem áudio: `--muted`) |
| `npm run trecho:teste` | `out/trecho.mp4` | trecho dos quadros 60 a 90 (~1 s), útil pra conferir a transição |
| `npm run still:teste` | `out/still.png` | um quadro só (75, o centro da transição) |

Qualquer outro quadro ou intervalo: `npx remotion render TesteEstudio out/x.mp4 --frames=30-60`
ou `npx remotion still TesteEstudio out/x.png --frame=42`. A pasta `out/` fica fora do git.

## Mudar duração, resolução e fps

Tudo em `src/config.ts`:

- `FPS`, `LARGURA`, `ALTURA`: valem pras duas composições.
- `DURACAO_S`: duração do TesteEstudio em segundos. As marcas `QUADRO_POP`,
  `QUADRO_TRANSICAO` e `DUR_TRANSICAO` são em quadros; a cena B absorve a diferença.
- `DURACAO_LEGENDAS_S`: duração do AmostraLegendas (igual ao vídeo original, 16 s).

As animações usam `fps` do `useVideoConfig()`, então mudar o `FPS` não quebra o tempo.

## De onde vêm os arquivos de `public/`

Copiados (não movidos) de dentro do estúdio:

- `whoosh.wav`, `pop.wav`, `ding.wav`: `estudio/assets/efeitos/` (efeitos curtos gerados localmente, 48 kHz).
- `midia-teste.mp4`, `quadro-teste.png`: `estudio/assets/imagens/` (vídeo sintético 1080×1920 de 3 s com tom, e um quadro de teste).
- `amostra-fala-pt.mp4`: `estudio/originais/` (16 s de fala em português, 720×1280).

As legendas vêm de `estudio/transcricoes/amostra-fala-pt/amostra-fala-pt.json`
(palavras com `inicio`/`fim` em segundos). O script converte pro formato `Caption`
do `@remotion/captions`:

```bash
node scripts/converter-legendas.mjs            # usa os caminhos padrão
node scripts/converter-legendas.mjs outro.json src/AmostraLegendas/outro.ts
```

Como as legendas são dados externos, o editor de legendas do Studio não grava de
volta nelas: pra mudar, edite o JSON e rode o script de novo.

## Checagens

```bash
npx tsc --noEmit             # tipos
npm run lint                 # eslint + tsc
npx remotion compositions    # lista as composições com fps, tamanho e duração
```

## Licença do Remotion

O Remotion é gratuito pra pessoas físicas e empresas com até 3 funcionários.
Empresas com 4 ou mais funcionários precisam de uma licença de empresa:
https://www.remotion.dev/license
