---
name: legendas
description: Legendas de Instagram pros clientes da Lince no padrão da casa. Monta sozinha o guia de legendas de um cliente (lê as legendas já postadas, acha o manual de posicionamento no Drive, faz o SEO das hashtags) e depois escreve lotes de legendas que complementam cada conteúdo, põe no campo Legenda das tarefas do ClickUp e devolve as mensagens de WhatsApp prontas. Também exporta o guia pra colar num Projeto do ChatGPT. Use quando o usuário chamar /legendas, pedir "faz as legendas do <cliente>", "legenda dos conteúdos até <mês>", "monta o guia de legendas", "manda pro whats da cliente", ou "exporta pro GPT".
---

# /legendas · legendas no padrão da casa

Modos:
- `/legendas guia <cliente>` · monta (ou refaz) o guia do cliente. Roda uma vez por cliente.
- `/legendas <cliente> até <data>` · escreve o lote. Se o cliente ainda não tem guia, roda o `guia` antes.
- `/legendas whats <cliente>` · mensagens de WhatsApp dos conteúdos finalizados.
- `/legendas exportar <cliente>` · um MD só, em formato de prompt, pra colar num Projeto do ChatGPT.

Escreve-se como Alex Hormozi escreveria se fosse um copywriter do nicho médico: custo de esperar, valor concreto da consulta, objeção tratada. Isso tudo **dentro da voz do cliente**, sem marketing agressivo e respeitando o conselho de classe.

## Economia de token (regra de ouro)

O trabalho caro (ler perfil, manual, pesquisar hashtag) acontece **uma vez**, no `guia`. O lote lê só o guia (~2 páginas), as tarefas do ClickUp e o roteiro de cada peça. Nunca reler manual nem perfil num lote. Nunca abrir vídeo quando a tarefa já tem roteiro ou copy na descrição. Transcrever só quando não houver roteiro (ver `estudio/` no mapa).

## Modo `guia <cliente>`

Saída: `clientes/<slug>/marca/legendas.md`. Se a pasta do cliente não existe, criar pelo `/novo-projeto` primeiro. O molde é o guia da Karinna (`clientes/karinna-martoreli/marca/legendas.md`): mesmas seções, conteúdo do cliente.

**1. Legendas já postadas (voz, assinatura, CTA, hashtags).** Pegar 12 a 15 das mais recentes, nesta ordem de fonte, parando na primeira que funcionar:
1. **Meta API:** `node operacao/filas-worker/scripts/legendas-perfil.mjs <nome> 15` (`--listar` mostra as contas). Nunca imprime token. Em 09/12/2026 a Meta devolvia "API access blocked" pro app; se ainda devolver, seguir pra próxima fonte.
2. **Claude in Chrome** (logado no Instagram do Francisco): abrir `instagram.com/<usuario>/`, entrar nos posts e ler as legendas. Só pelo navegador logado. Nada de buscar o perfil por fora (curl ou endpoint sem login).
3. **ClickUp:** legendas que a equipe escreveu nas tarefas já postadas do cliente. Sempre funciona, mas mostra o que foi escrito, não o que foi postado. Uma chamada só traz tudo: `cu.mjs api GET "/v2/list/901325858184/task?include_closed=true&subtasks=true&order_by=updated&statuses[]=postado/subido&custom_fields=<url-encoded [{"field_id":"35443fa6-1e27-466f-9a6b-a2d132237079","operator":"ANY","value":["<id da opção do cliente>"]}]>"`. O id da opção sai de `api GET /v2/list/901325858184/field` (campo 👔 Clientes). Usar o campo **Legenda** (`0171e116-f5c3-412c-9eb3-35a5121c7046`) e, nas tarefas antigas sem ele, o `text_content` das que têm `#`, cortando a partir de "Legenda". Capa e corte de mentoria costumam vir sem legenda.

Extrair: a assinatura exata (copiar, não reescrever), o bloco de hashtags fixas, o CTA, o tamanho médio, a pessoa do verbo, os emojis e o que se repete. **Os ganchos e as frases já usados entram numa lista "não repetir".**

**2. Manual de posicionamento no Drive.** Buscar no conector do Drive com `search_files`, `excludeContentSnippets: true`:
`(title contains 'manual' or title contains 'MPMP' or title contains 'posicionamento') and fullText contains '<sobrenome>'`.
Atalho: achar o drive compartilhado do cliente (o `sharedDriveId` de qualquer arquivo com o nome dele) e buscar com `'<sharedDriveId>' in ancestors and (title contains 'MPMP' or title contains 'posicionamento' or title contains 'KB_')`. Clientes da metodologia Brio têm a base `KB_01…KB_10` em .md: pra legenda bastam a `KB_04_TOM_DE_VOZ` e a `KB_02_POSICIONAMENTO`, sem PDF.
Preferir, nesta ordem: KB_04 + KB_02 > Manual de Posicionamento ou MPMP > Manual de Marca Pessoal > Brandbook. O Manual de Identidade Visual é só visual e não serve pra legenda. Ler **um** arquivo com `read_file_content`. Se vier vazio (PDF de imagem), tentar o próximo da lista.
Guardar só o que serve pra legenda: avatar e dores, posicionamento em uma frase, pilares de conteúdo, tom (é / não é), palavras proibidas, produtos e a escada de consulta, e o compliance do conselho (CFM, CRO, OAB). Anotar no topo do guia **a fonte e a data** (`manual: <título> (<id>), lido em <data>`).

**3. SEO das hashtags.** 5 por post, em minúsculas:
- **4 fixas**: marca (o @ ou o nome) + especialidade + **local** (bairro, cidade). A hashtag local é a que mais traz paciente. Preferir as que o perfil já usa, corrigindo as fracas.
- **1 de tema** por post (o procedimento ou a dor do conteúdo).
- Faixa boa: nicho e local, nem gigante (#dentista, #medico, que afogam) nem morta. Com o Chrome disponível, conferir a contagem de posts da tag (`instagram.com/explore/tags/<tag>/`). Sem ele, decidir pela especificidade (especialidade + cidade > especialidade sozinha).
- A busca do Instagram lê o texto da legenda. Por isso a **palavra-chave (procedimento + cidade ou bairro) vai na 1ª ou 2ª frase**, escrita de forma natural. Isso pesa mais que a hashtag.

**4. Escrever o guia** com as seções do molde: pra quem se escreve, tom, a fórmula, datas comemorativas, assinatura, hashtags (fixas + banco de tema), terminologia, nunca usar, compliance, checklist. No fim, uma seção **"Exemplos aprovados"** com 2 legendas reais postadas (as melhores), pra calibrar o tom. Teto: ~120 linhas.

Divergência entre o manual e o que está postado (assinatura antiga, hashtag diferente): o guia segue o manual mais recente e lista a divergência no fim, pro Francisco decidir. Não decidir sozinho.

## Modo lote `<cliente> até <data>`

1. Ler o guia do cliente e as regras da pasta dele (`AGENTS.md`).
2. Tarefas do período no ClickUp, pelo campo **Data de Postagem** (`d4806a40-74c1-45fb-9c36-972aca497d00`), que manda mais que o due date. Pular as que já têm o campo **Legenda** preenchido ou estão em "postagem cadastrada".
3. Para cada peça, ler o roteiro ou a copy na descrição. **Nunca escrever pela headline, pelo nome da tarefa ou pela pauta** (pedido do Francisco, 14/12/2026): a legenda sai da redação real da peça. Ordem da fonte: roteiro ou copy dos cards na descrição > roteiro no doc linkado > transcrição do vídeo pronto (ver `estudio/` no mapa). Peça que só tem referência, pauta ou headline fica fora do lote e vai pra lista "sem redação" no fim, dizendo o que falta. A legenda **complementa** a peça: traz o que a arte ou o vídeo não disse (o porquê, a nuance técnica, a objeção, o próximo passo). Nunca resume o conteúdo.
4. Fórmula padrão: (1) verdade ou dor do avatar, com a palavra-chave → (2) nuance técnica ou de posicionamento → (3) CTA leve pro link da bio → assinatura → 5 hashtags. Variar o gancho entre peças vizinhas e nunca repetir a lista "não repetir" do guia.
5. Salvar em `clientes/<slug>/conteudos/<AAAA-MM-DD>-legendas-<periodo>.md` (tabela + uma seção por peça, com o id do ClickUp).
6. Gravar no campo **Legenda** de cada tarefa (campo do workspace, id `0171e116-f5c3-412c-9eb3-35a5121c7046`; é dele que o portal do cliente e a postagem automática lêem): `cu.mjs api POST /v2/task/<id>/field/0171e116-f5c3-412c-9eb3-35a5121c7046` com `{"value": "<legenda>"}` no stdin (no Git Bash, `MSYS_NO_PATHCONV=1`). Texto puro, sem markdown: um parágrafo por linha e **uma linha em branco entre eles** (`\n\n`), assinatura e hashtags também em parágrafos próprios. Se o campo já tiver uma legenda da equipe, **não sobrescrever**: guardar a nova na descrição (`* * *` + `### Legenda nova (<data>)`, com o aviso "escolher uma das duas antes de postar") e listar a tarefa no fim pro Francisco. Conferir no fim, lendo o campo de volta (`cu.mjs fields <id>`), que cada tarefa ficou com a legenda certa e com as linhas em branco.
7. Atualizar o `andamento.md` do cliente.

Checagem antes de entregar (cada legenda): sem travessão, sem "não é sobre X, é sobre Y", sem superlativo vazio, sem promessa de resultado, sem antes e depois, palavra-chave no começo, assinatura idêntica à do guia, 5 hashtags.

## Modo `auto` (rotina 2x por dia, sem gente na frente)

Preenche sozinho o campo Legenda de toda peça cadastrada no Calendário Editorial que ainda não tem,
de todo cliente que já tem guia. A peça não precisa estar pronta: basta ter a redação na descrição.

1. `node operacao/clickup/legendas/pendentes.cjs --max 12` devolve o lote em JSON (já filtrado:
   sem legenda, sem capa, story, container nem status travado/stand-by/pendente/concluído, só cliente
   do `operacao/clickup/legendas/clientes.json`, com redação de pelo menos 300 caracteres). Ordem:
   data de postagem mais próxima primeiro, depois as sem data. Nada de buscar tarefa por outro caminho.
2. Pra cada cliente do lote, ler **uma vez** `<pasta>/marca/legendas.md` (e o `AGENTS.md` da pasta).
   Guia que manda ler outro arquivo como fonte principal (ex. `contexto-gpt.md` do LH): ler também.
3. Escrever cada legenda pela regra do modo lote (passos 3 e 4 e a checagem final), a partir da
   `descricao` que veio no JSON. Nunca pela headline. Descrição que é só referência, link ou
   pauta solta, sem a redação da peça: não escrever, listar no resumo.
   Cliente com `"semAssinatura": true` no `clientes.json` (BTS): legenda sem assinatura e sem
   hashtags, como o guia manda. Clínica com vários médicos (Urocenter, Átria): assinatura do médico
   que fala na peça; se a descrição não deixar claro, a institucional. Assinatura com traço próprio
   do cliente (Piltcher) vai copiada do bloco do guia; o `gravar.cjs` só aceita traço nessas linhas.
4. Salvar `{"<id>": "<legenda>"}` num arquivo temporário e rodar
   `node operacao/clickup/legendas/gravar.cjs <arquivo>`. Ele nunca sobrescreve, recusa travessão,
   confere lendo de volta e põe a tag `legenda-ia` (sinal pra Marina revisar antes de aprovar).
5. Não escrever nada no repositório (sem commit). O resumo da execução é a saída: gravadas (link),
   puladas, sem redação, legenda na descrição (migrar à mão) e clientes sem guia com a contagem.

## Modo `whats <cliente>`

Conteúdos com status **"enviado para aprovação"**. O link vem do campo **LINK DAS PEÇAS** (`cu.mjs fields <id>`). Ordem: data de postagem. Uma mensagem por conteúdo, cada uma num bloco de código separado:
- 1ª: `Boa tarde, doutora! Vou começar a lhe mandar por aqui os conteúdos que já estão finalizados:` (ajustar "bom dia" ou "boa noite" pelo horário, e "doutor" pelo cliente)
- as seguintes: `Segue também:`
- depois: `<FORMATO> - <TÍTULO EM CAIXA ALTA>` / `Conteúdo: <link>` / `Legenda:` / a legenda (do campo **Legenda**; se estiver vazio, da descrição).

Avisar antes de entregar: link vazio, **link repetido entre duas peças** e tarefa com duas legendas sem escolha feita.

## Modo `exportar <cliente>`

Gerar `clientes/<slug>/marca/legendas-gpt.md`: um bloco de instruções ("Você escreve legendas de Instagram para <cliente>…") + o guia inteiro + o formato de entrada esperado ("cole o roteiro ou a copy da peça") e de saída. Esse arquivo vai pras instruções ou pros arquivos de um Projeto do ChatGPT. Não tem segredo nem link interno, mas conferir antes de entregar.
