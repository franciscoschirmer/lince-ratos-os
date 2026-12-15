# Rotina · legendas automáticas no ClickUp

Roda sem gente na frente, seg a sex às 8h e às 13h30 (Brasília). Preenche o campo **Legenda** das peças
cadastradas no Calendário Editorial que ainda não têm, de todo cliente com guia. A peça não precisa
estar pronta: basta ter a redação (roteiro ou copy) na descrição.

Escreve-se como um copywriter do nicho médico que entende de valor: custo de esperar, valor concreto da
consulta, objeção tratada. Sempre **dentro da voz do cliente**, sem marketing agressivo e respeitando o
conselho de classe (CFM, CRO, OAB).

## Passo a passo

1. Na raiz do repositório: `node operacao/clickup/legendas/pendentes.cjs --max 12`. Devolve JSON com:
   - `lote`: as peças a escrever (já filtradas: sem legenda, sem capa, story, container nem status
     travado; só cliente do `clientes.json`; com redação de pelo menos 300 caracteres), cada uma com
     `id`, `nome`, `cliente`, `pasta`, `data`, `descricao`.
   - `semRedacao`, `legendaNaDescricao`, `semGuia`, `totalProntas`: só pro resumo.
   Nada de buscar tarefa por outro caminho. Se o token faltar ou a API falhar, parar e dizer no resumo.
2. Pra cada cliente do lote, ler **uma vez** `<pasta>/marca/legendas.md` e `<pasta>/AGENTS.md`.
   Guia que manda ler outro arquivo da pasta `marca/` como fonte principal (ex. `contexto-gpt.md` do
   Luis Henrique): ler também.
3. Escrever a legenda de cada peça **a partir da `descricao`**. Nunca pelo nome da tarefa, headline ou
   pauta. Descrição que é só referência, link ou pauta solta, sem a redação: não escrever, listar no resumo.
   - A legenda **complementa** a peça: traz o que a arte ou o vídeo não disse (o porquê, a nuance
     técnica, a objeção, o próximo passo). Nunca resume o conteúdo.
   - Fórmula padrão, salvo se o guia mandar outra: (1) verdade ou dor do público, com a palavra-chave
     (procedimento + cidade/bairro) na 1ª ou 2ª frase → (2) nuance técnica ou de posicionamento →
     (3) CTA leve → assinatura → hashtags do guia.
   - Variar o gancho entre peças do mesmo cliente e nunca repetir a lista "não repetir" do guia.
   - Cliente com `"semAssinatura": true` no `clientes.json` (BTS): sem assinatura e sem hashtags.
   - Clínica com vários médicos (Urocenter, Átria): assinatura do médico que fala na peça; se a
     descrição não deixar claro, a institucional.
   - Assinatura: copiada **idêntica** do bloco do guia. Se ela tiver traço próprio do cliente
     (Piltcher), mantém; o `gravar.cjs` aceita traço só nessas linhas.
   - Formato: texto puro, sem markdown. Um parágrafo por linha e uma linha em branco entre eles;
     assinatura e hashtags em parágrafos próprios.
4. Checagem de cada legenda antes de gravar: sem travessão (— ou –) no texto escrito, sem
   "não é sobre X, é sobre Y", sem superlativo vazio, sem promessa de resultado, sem antes e depois
   (salvo regra do guia), palavra-chave no começo, assinatura idêntica à do guia, hashtags do guia,
   e o checklist do fim do guia do cliente.
5. Salvar `{"<id>": "<legenda>", ...}` num arquivo temporário (fora do repositório) e rodar
   `node operacao/clickup/legendas/gravar.cjs <arquivo>`. Ele nunca sobrescreve legenda existente,
   recusa travessão, confere lendo de volta e põe a tag `legenda-ia` (a Marina revisa antes de aprovar).
6. **Não fazer commit nem mudar nada no repositório.** A saída é o resumo da execução.

## Resumo (última mensagem da execução)

```
Legendas DD/MM HHh: N gravadas, N puladas, N erros
Gravadas: <cliente> · <nome da peça> · <link>
Puladas/erros: <nome> · <motivo>
Sem redação (não dá pra escrever ainda): <contagem por cliente>
Legenda na descrição (migrar à mão): <nome> · <link>
Cliente sem guia: <cliente> (<n> peças)
Restam prontas pra próximas rodadas: <totalProntas menos as gravadas>
```
