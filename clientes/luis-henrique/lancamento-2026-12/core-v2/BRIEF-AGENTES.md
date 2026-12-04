# Brief pros agentes de montagem · Peças do Core v2 (25/11/2026)

Você monta peças de vídeo (Reels 1080x1920) do lançamento do Dr. Luis Henrique com o sistema desta pasta.
Leia nesta ordem antes de começar: `SISTEMA.md` (o padrão e o diagnóstico), `F2/plano.json` (peça aprovada, o
modelo), os docstrings de `montar.py` e `texto_hf.py`, `../roteiros-edicao-core.md` (a descrição de cada peça no
ClickUp: falas e takes obrigatórios) e `../core-palestra/catalogo-takes.md` (o que cada take mostra).

## Ferramentas (sempre com aspas no caminho, tem espaço)
- Python: `"C:/Users/ASUSB/OneDrive/Área de Trabalho/CLAUDE CODE/ratos-os/estudio/.venv/Scripts/python.exe" -X utf8`
- Montar: `python montar.py <PEÇA>/plano.json [--rascunho]` (rascunho pra iterar, sem flag pra final). Sai `<PEÇA>/<saida>.mp4` + `_folha.png`.
- Texto dinâmico: `python texto_hf.py <PEÇA>/plano.json` (gera e renderiza `<PEÇA>/work/frente.webm` e `atras.webm`; rodar ANTES do montar e de novo a cada mudança em "textos").
- Dados da rodada anterior: `python dados_anteriores.py <nome_antigo> <PEÇA>` (imprime falas, palavras e takes antigos; copia os wavs antigos, que estão DINAMIZADOS: não use esses wavs, só a ordem das palavras).
- Transcrever um wav de voz (tempos por palavra na GPU, uns 10 s): `python "C:/Users/ASUSB/OneDrive/Área de Trabalho/CLAUDE CODE/ratos-os/estudio/tools/transcrever.py" <PEÇA>/voz/x.wav --saida <PEÇA>/voz/transc` → JSON com `palavras` [{palavra, inicio, fim}].
- Frames pra conferir: `ffmpeg -ss T -t 1.5 -i x.mp4 -vf "fps=12,scale=216:-1,tile=6x3:margin=2:padding=2" -frames:v 1 tira.png` e a `_folha.png` do montar. OLHE as imagens (ferramenta Read) antes de dizer que está pronto.

## Voz (nunca dinamizar nem acelerar: a Marina reclamou de "parece gago")
- Trailer e trechos p01 a p09: `C:/Users/ASUSB/Documents/Estudio-Motion/projects/remotion/public/pm01v4/fala/p0X.wav` (voz restaurada, pausas naturais).
- Lote 2 (q01 a q03 prova, m01 a m04 manifesto, f04): `C:/Users/ASUSB/Documents/Estudio-Motion/originais/potencia-medica/02-lote2/voz/clearvoice/<x>.wav`.
- Lote 3 (e01 a e03 objeção, md1 e pg1 médicas, n1 a n3 números, e02+e03 F5, pg1 F6): `C:/Users/ASUSB/Documents/Estudio-Motion/originais/potencia-medica/03-lote3/voz/clearvoice/<x>.wav`. O texto de cada trecho está em `.../0X-loteN/voz/cortes.json`.
- Copie os wavs pra `<PEÇA>/voz/` e transcreva cada um pra ter os tempos por palavra.
- Pausa natural entre frases fica. Meio segundo de preto + silêncio antes da frase mais forte da peça (uma vez por peça).

## Imagem
- Takes só dos brutos locais `C:/Users/ASUSB/Videos/lince-brutos/luis-henrique-core/` (nomes do ClickUp). Use os takes que a descrição pede, em momentos DIFERENTES dos que o trailer e a F2 usam (a Marina reclamou de imagens repetidas): consulte o catálogo pra escolher o trecho dentro do arquivo. `zoom` sempre `[1.0, 1.0]`.
- Planos de 1,5 a 4 s. Bastidor em `"grade": "pb"`, palco em `"cor"`. A cor entra quando ele pisa no palco (IMG_1512: só nas peças longas, uma vez; speed ramp = `"vel": 0.5` no trecho do corredor, 1.0 no passo).
- Nas peças longas: no máximo 3 inserções especiais: um número grande em tela preta (`preto: true` + lockup com o número em `bold` 260 px dourado), a caminhada, um cartão de frase. Nada de stepper, tag, fita, mosaico, dupla tela.
- Um plano de "herói" por peça leva `"recorte": "auto"` e um texto `"atras"` (palavra grande atrás dele, Montserrat 900, 180 a 200 px, dourado #DDB15B): escolha um plano em que ele esteja de corpo inteiro ou de perfil, sem muita gente na frente.

## Texto dinâmico (o que o Francisco aprovou na F2 v3)
- Blocos (`lockups`) alinhados à esquerda (x 80, largura 940), 2 a 4 por "A Frase", 5 a 8 por peça longa. Cada bloco: linha pequena digitada palavra a palavra (`pequeno`, tempos = início de cada palavra na fala), a palavra-chave grande (`serif` 200 a 240 px pra palavra de valor ou promessa; `bold` 150 a 170 px pra termo técnico ou número), opcionalmente uma linha pequena abaixo. Cor branca; dourado #C9A96E só na palavra mais importante da peça (1 ou 2 vezes).
- Posição vertical: entre y 600 e y 1150, fora do rosto dele; alterne entre blocos.
- Enquanto um bloco está na tela a legenda automática é removida sozinha pelo montar: NÃO precisa editar as legendas. Mas as legendas (`legendas`) devem cobrir toda a fala, 2 a 4 palavras por bloco, com `{palavra}` na palavra-chave.
- Cartela: `"cartela": {"ini", "fim"}` dentro de `textos` E na raiz (os dois iguais). 2,5 s nas "A Frase", 4 s nas longas. A trilha segue por baixo; sem impacto.

## Som
- Trilha: uma por peça, da lista abaixo, `"bater_em"` = o instante do corte pro palco (ou do primeiro impacto). `db` -9, `duck_db` -9, `silencio` no preto. Se o `achar_subida` cair num ponto ruim, passe `"inicio": <segundos da faixa>` à mão.
- SFX da pasta `C:/Users/ASUSB/Documents/Estudio-Motion/assets/potencia-medica/sfx/` (e `lote2/`): riser 784 (`fim_em` no corte), impacto 1143 (`bater_em` no corte pro palco), estouro 2908 (`t` logo depois do preto, `dur` 1.8). Nada em texto ou número.
- Som ambiente do bastidor: `ambiente` com o próprio take (stream 1), -22 dB, só no gancho.
- Alvo -14 LUFS (o montar normaliza). Confira no fim que a voz está na frente (o montar imprime o loudness).

## Trilhas por peça (Mixkit, pasta `C:/Users/ASUSB/Documents/Estudio-Motion/assets/potencia-medica/trilha/`)
Trailer 871 Fright Night (candidatas/) · F1 188 Echoes (lote2/) · F2 565 Fallen (feita) · Prova 846 I Won't Surrender ·
Manifesto 587 Discover (orquestral, tom maior: a Marina pediu "instrumental de vitória", nada de terror) · F3 680 Epical Drums 05 ·
F4 184 Vastness · Objeção 73 Torn Threads · Pra médicas 543 A New Life · Números (e 8B) 597 Vertigo · F5 64 Dark Shadows ·
F6 270 Shark Thank · F7 536 Hail Mary. Arquivos `lote2/mixkit-<id>.mp3` ou `candidatas/mixkit-<id>-*.mp3`.

## Feedback da Marina a aplicar (ClickUp, 23 a 25/11)
- Prova "200 médicos": "tá bugado" → nada de dupla tela/mosaico; planos limpos e longos; o "+200" como número grande em tela preta ou bloco bold.
- Pra médicas: "parece versão longa do primeiro, meio bugado… não precisa falar com mulher" → fazer limpa e curta (~30 s), sem a parte "a maioria é feminino"; abrir direto na pergunta "quem deseja ter aumento do paciente masculino", e o argumento "é o homem que faz o pagamento… aumenta o seu faturamento".
- F2: imagens repetidas → já tratado; não repita C690/C713 nos mesmos momentos.
- F5: "sem música no início e parece gago; 'expert nisso' sem sentido" → trilha desde o quadro 0; usar e02 + e03 COMPLETO (termina em "na saúde sexual masculina"); sem dinamizar.
- F6: "não entendi a frase" → usar pg1 inteiro (com "quem sabe, se atraindo esse marido pro seu consultório, aumenta o seu faturamento também"), legenda e blocos deixando a lógica clara: mulheres com público feminino → o homem paga → mais faturamento.
- Manifesto: trilha de "terror" → Discover (vitória). Objeção: aprovada; refazer no sistema novo mantendo a estrutura (espelho P&B, "Mas eu não sou urologista", CFM, expertise na plaquinha, caminhada, protocolo, mentoria, cartela).
- Os números: só orgânico/grupo (CFM); fazer a completa (~50 s) e a versão 8B pra anúncio (do "total" ao fecho, sem "aumento peniano" com valor), duas saídas (dois planos .json na mesma pasta: `plano.json` e `plano-8b.json`, saídas diferentes).

## Entrega de cada peça
`<PEÇA>/<nome>-v1.mp4` (render final, sem --rascunho), `_folha.png`, e no fim um `<PEÇA>/RELATORIO.md` curto: trilha e ponto de batida, lista de blocos de texto com tempos, o que mudou em relação à descrição do ClickUp e por quê, loudness, o que ficou pendente. Não suba nada pro Drive nem toque no ClickUp. Não edite montar.py, texto_hf.py nem arquivos de outras peças; se achar um bug neles, descreva no relatório e contorne no plano.
