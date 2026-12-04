# E-mails do Workshop Potência Médica (09/12) · passo a passo pro RD Station

Preparado em 01/12/2026. Redação da Marina (doc "Potência Médica - E-mails Workshop 07.12", 16/11),
ajustada pra 09/12. Os HTMLs já estão prontos: é colar no RD, trocar os links marcados e agendar.

## 1. Importar os contatos (pasta `leads/`)

| arquivo | quem é | quantos | tag |
|---|---|---|---|
| `rd-inscritos-workshop-0912.csv` | se inscreveu na LP deste lançamento (16/11 a 01/12) | 12 | `workshop-0912-inscrito` |

- Só os inscritos deste lançamento. A base de setembro ficou de fora de propósito.
- RD → Contatos → Importar contatos → subir o CSV. Mapear: `email` = E-mail, `name` = Nome,
  `mobile_phone` = Celular. `instagram`, `crm` e `data_inscricao` podem ir como campos personalizados ou ficar de fora.
- Na importação, aplicar a tag da tabela. Depois, criar o **segmento "Workshop 09/12 · inscritos"** = contatos com a tag `workshop-0912-inscrito`.
- Já tirei: testes, contatos da equipe (Francisco, Henri, Jenifer, Ivan), duplicados. Corrigi `gmaol.com` → `gmail.com` (Carlos Fernando).
- **Atenção:** o Diego Alexandre Batista Paz (`comercial@hoosassessoria.com`, CRM "não se aplica") não é médico. Decidir se fica.
- A LP continua recebendo inscrição até o dia 09. Quem entrar depois de hoje precisa chegar no RD:
  ou um export novo do `/leads` antes de cada disparo, ou integração LP → RD (pedir ao Cláudio).

## 2. Os e-mails (pasta `html/`, separados por fase)

Cada arquivo tem no topo, em comentário, o **assunto**, o **preheader**, o **dia/hora**, o **público** e o que
precisa trocar. No RD: Campanhas de e-mail → Criar → **Editor HTML** → colar o arquivo inteiro.

**Nenhum e-mail de antes do evento leva link do Zoom.** Todos dizem que o link chega pelo WhatsApp e têm o
botão "Falar com a equipe no WhatsApp" (número da mentoria, mensagem pronta: "me inscrevi... quero receber o
link de acesso por aqui"). O link só vai por e-mail quando o workshop já começou.

| pasta | # | e-mail | disparo (Brasília) | trocar antes |
|---|---|---|---|---|
| `1-antecipacao` | 00 | confirmação de inscrição | **hoje, 01/12** pra quem já está na lista + automação a cada nova inscrição | nada |
| `1-antecipacao` | 01 | faltam 3 dias | sáb 06/12, 9h | nada |
| `1-antecipacao` | 02 | véspera | ter 08/12, 10h | nada |
| `1-antecipacao` | 04 | dia do workshop | qua 09/12, 9h | nada |
| `1-antecipacao` | 05 | faltam 2 horas | qua 09/12, 18h | nada |
| `1-antecipacao` | 06 | falta 1 hora | qua 09/12, 19h | nada |
| `1-antecipacao` | 07 | faltam 15 minutos ("o link foi enviado no seu WhatsApp") | qua 09/12, 19h45 | nada |
| `2-ao-vivo` | 08 | estamos ao vivo | qua 09/12, 20h | link do Zoom |
| `3-pos` | 09 | recuperação de audiência | qua 09/12, 20h20 | link do Zoom |
| `3-pos` | 10 | replay 48 h | qui 10/12, 9h · **a confirmar** | link do replay |
| `3-pos` | 11 | convite 1x1 | qui 10/12, 11h · **a confirmar** | link da agenda 1x1 |
| `fora-por-enquanto` | 03 | como entrar no Zoom | **não agendar** (volta quando tiver o link) | — |

**Os 7 da antecipação podem ser agendados já.** O 08 e o 09 ficam pro dia, quando tiver o link.
Importante: o WhatsApp da mentoria precisa mandar o link do Zoom por volta das 19h45 do dia 09, porque o e-mail
das 19h45 diz que ele já foi enviado.

Pra ver todos de uma vez: abrir `conferencia.html` no navegador.

## 3. Trocar antes de agendar

| marcador no HTML | onde | o que entra |
|---|---|---|
| `LINK_DO_ZOOM_AQUI` | 08 e 09 | link da sala (no dia) |
| `LINK_DO_REPLAY_AQUI` | 10 | gravação, depois do evento |
| `LINK_DA_AGENDA_1X1_AQUI` | 11 | agenda da 1x1 (Ivan) |

Remetente: Dr. Luis Henrique de Sá Nunes. O RD coloca o descadastro sozinho.
Antes de agendar, mandar um teste pra si mesmo e clicar em todos os botões.

## 4. O que mudou da redação da Marina

- 07/12 (segunda) → **09/12 (quarta)** em todos.
- Saiu o "grupo do WhatsApp" (regra do lançamento: ninguém entra em grupo).
- Antes do evento, o link vai **só pelo WhatsApp** (pedido do Francisco em 01/12): os e-mails avisam e têm o botão
  "Falar com a equipe no WhatsApp". O "Como entrar no Zoom" saiu da sequência por enquanto.
- "Confirmação de compra" virou **confirmação de inscrição** (não houve venda de ingresso; a base é quem preencheu o formulário).
- Replay: "compradores" → "inscritos"; acesso até 12/12, 9h (a confirmar).
- Caixa "Anote na agenda" cita o Gabriel Almeida junto com o Dr. Luis.
- Para regerar os HTMLs depois de mudar um texto: editar `gerar_emails.py` e rodar `python gerar_emails.py`.
