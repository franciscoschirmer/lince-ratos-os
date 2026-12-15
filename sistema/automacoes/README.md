# lince-automacoes

Automações da Lince & Co que rodam sozinhas na nuvem (rotinas do Claude na conta Lince & Co do claude.ai).
Repositório da empresa: nada aqui depende de conta pessoal.

| rotina | instruções | quando |
|---|---|---|
| Legendas automáticas no ClickUp | `ROTINA-LEGENDAS.md` | seg a sex, 8h e 13h30 (Brasília) |

## O que tem aqui
- `operacao/clickup/cu.mjs` · acesso à API do ClickUp. Token na variável `CLICKUP_API_TOKEN` do ambiente da rotina (nunca no repositório).
- `operacao/clickup/legendas/` · `pendentes.cjs` (acha as peças sem legenda), `gravar.cjs` (grava sem sobrescrever, tag `legenda-ia`), `clientes.json` (opção do campo 👔 Clientes → pasta do cliente).
- `clientes/<cliente>/marca/legendas.md` · guia de legenda de cada cliente (voz, assinatura, hashtags, checklist).

## De onde vem
É um espelho gerado a partir do sistema interno (RatosOS) pelo script `sistema/scripts/publicar-automacoes.sh`.
Não editar à mão aqui: a próxima publicação sobrescreve. Mudou um guia, roda o script de lá.
