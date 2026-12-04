# Distribuição de vídeo em lotes · Mateus (interno) × Victor (externo)

> **Atualização 2026-10-30 (tarde), depois da conversa com o Francisco:** vale o formato de **lote corrido** (o lote pega tudo que o cliente tem pra postar a partir da próxima data, sem ponte nem "produzir o mês seguinte"), começando já em 03/11. O Mateus fica com mais clientes e mais lotes que o Victor, por custo, até o limite aparecer. Gabriel saiu da carteira. BTS e Lince têm volume variável. O Victor às vezes trabalha no fim de semana (reserva do plantão, não capacidade fixa). Carteira e primeira semana em `2026-10-30-lotes-semana-03-11.md`; as seções 4 (carteira e transição) e 7 abaixo ficam como histórico do raciocínio.

Feita em 2026-10-30. Só estratégia: nada foi alterado no ClickUp.
Fontes: ClickUp pela API (Calendário Editorial e Lince & Co., 2.583 cards, 931 de vídeo, campo Data de Postagem) e o registro de produtividade no Supabase (projeto "Chico", entregas pra revisão, alterações e aprovações de 31/08 a 30/10). Base anterior: `operacao/capacidade/2026-10-05-capacidade-semana.md`.

Cuidados com os números: o histórico de produtividade é confiável de 31/08 em diante (antes é retroativo e aproximado). O Victor é deduzido pelo comentário "Repassado" e pela regra de vídeo sem Mateus, então pode ter erro de atribuição pequeno. Custo por peça fica de fora (dado financeiro).

## 1. Veredito

1. **A demanda já é maior que o Mateus sozinho por um fator de 2.** Novembro tem 94 vídeos com data (21 a 25 por semana). Mateus entrega ~10 vídeos novos por semana; Victor ~11. Os dois juntos dão ~21: novembro fecha no limite, sem folga.
2. **O Mateus não faz 3 por dia na prática.** Nos dias em que entrega, a média é 2,8 (mediana 3, máximo 7), mas ele entrega em ~4 dias por semana e gasta o resto em alteração: em outubro foram 6, 8, 9 e 11 alterações internas por semana, mais que dobro de setembro. Capacidade real de vídeo novo hoje: **~10 por semana, ~40 a 44 por mês.** Com retrabalho controlado, o teto é ~15 por semana.
3. **A pulverização está medida.** Em 63 dias-editor com entrega, só 9 foram de um cliente só; a média é 1,9 cliente por dia. E a edição chega perto da postagem: mediana de **4 dias** entre a entrega pra revisão e a data de postagem no Mateus, **5** no Victor; 38% das entregas do Mateus e 30% das do Victor chegam a 2 dias ou menos da postagem. Não sobra tempo pra Marina e o cliente aprovarem com calma.
4. **Consequência:** a opção (b) pura (Victor só cobre urgência) não fecha a conta. Com a demanda atual, "urgência" seria metade da produção e o Victor continuaria sendo o editor de tudo que está atrasado, que é exatamente o modelo de hoje. A recomendação é um **híbrido: cada editor com carteira fixa produzida em lote, e uma faixa pequena de plantão do Victor** para o que escapa (seção 4).

## 2. Levantamento

### 2.1 Vazão por editor (entregas pra revisão, peças distintas)

| semana | Mateus | alt. int. Mateus | Victor | alt. int. Victor | total novo |
|---|---|---|---|---|---|
| 31/08 | 6 | 2 | 8 | 2 | 14 |
| 07/09 | 6 | 2 | 13 | 4 | 19 |
| 14/09 | 14 | 6 | 9 | 7 | 23 |
| 21/09 | 11 | 5 | 6 | 5 | 17 |
| 28/09 | 15 | 13 | 16 | 9 | 31 |
| 05/10 | 9 | 6 | 15 | 4 | 24 |
| 12/10 | 8 | 8 | 8 | 5 | 16 |
| 19/10 | 7 | 9 | 13 | 10 | 20 |
| 26/10 (até qui) | 10 | 11 | 5 | 5 | 15 |
| **média** | **~10** | **~7** | **~10,5** | **~6** | **~20** |

Leitura: o Mateus perdeu vazão de vídeo novo em outubro (15 → 7 a 10) enquanto as alterações subiram. A semana de 26/10 teve 9 clientes diferentes em 10 entregas.

### 2.2 Demanda de vídeo por data de postagem

| mês | jun | jul | ago | set | out | nov | dez* | jan* |
|---|---|---|---|---|---|---|---|---|
| vídeos | 24 | 30 | 47 | 60 | 74 | **94** | 46 | 14 |

*dez e jan ainda incompletos (programação não fechada).

Por semana em novembro: 22 · 25 · 22 · 21. Dia da postagem (ago a out): terça 47, sexta 35, sábado 32, quinta 26, quarta 23, segunda 14.

### 2.3 Volume por cliente (vídeos com data em novembro) e quem editou de 31/08 a 30/10

| cliente | nov | Mateus editou | Victor editou | alt. interna por peça | observação |
|---|---|---|---|---|---|
| Aragão Law | 12 | 2 | 15 | 0,76 | maior volume do mês; dez já com 9 |
| Karinna Martoreli | 10 | 8 | 5 | 0,54 | estoque depende de gravação (8 em produção do cliente) |
| Gabi Castello | 9 | 5 | 8 | 0,85 | 14 em estoque pra editar |
| Luis Henrique Nunes | 8 | 3 | 9 | 0,58 | |
| Otorrinos POA | 8 | 5 | 7 | 0,50 | grade fechada até 2028, já com o Mateus |
| Urocenter | 7 | 2 | 9 | 0,82 | Novembro Azul, 11 em estoque |
| Atria | 7 | 3 | 7 | 0,30 | |
| Pamela Dal Canton | 7 | 10 | 0 | 0,80 | |
| Walter Pinto | 5 | 7 | 4 | 0,36 | 62 em "produção do cliente" (roteiros sem gravação) |
| Fazenda do Rosa | 5 | 3 | 8 | 0,82 | Black concentra em novembro |
| BTS Partner | 5 | 3 | 0 | 2,00 | retrabalho alto |
| Cristiano Cruz | 4 | 2 | 7 | 0,78 | |
| Lince & Co. | 4 | 6 | 0 | 0,67 | |
| Gabriel Parede | 3 | 4 | 0 | 1,75 | retrabalho alto |
| Piltcher | 0 (1 em dez) | 6 | 1 | 0,29 | vídeo esporádico |
| Simone | 0 | 1 | 2 | 0 | 21 em estoque sem data, travada na aprovação |

A divisão de fato já existe: o Victor concentra Aragão, Luis Henrique, Urocenter, Atria, Fazenda, Cristiano e Gabi; o Mateus concentra Karinna, Pamela DC, Walter, Lince, Piltcher, Otorrinos. Ninguém decidiu isso: saiu da urgência de cada semana.

### 2.4 Atrasos

- **14 vídeos com data de postagem vencida e não postados** hoje (21/09 a 29/10). 5 estão em "postagem cadastrada" (provável atraso de status ou da postagem automática, não de edição); 6 esperam aprovação do cliente (Simone 2, Aragão, Pamela DC, Urocenter, BTS); 2 em alteração interna (Fazenda, Piltcher); 1 nunca editado (Luis Henrique, CORE e Workshop, desde 21/09).
- Dos 157 vídeos postados com data entre ago e out, 91 viraram "postado/subido" 2 dias ou mais depois da data. **Isso não prova atraso de postagem**: mede quando o status mudou. Serve como sinal de que o status não é confiável pra medir atraso hoje.
- O atraso que mais pesa não é de edição, é de aprovação: 6 dos 14 vencidos estão parados no cliente.

## 3. Capacidade real

| | Mateus | Victor |
|---|---|---|
| vídeo novo por semana (média) | ~10 | ~10,5 |
| pico semanal registrado | 15 | 16 |
| por dia de entrega | 2,8 (mediana 3) | 3,2 (mediana 3) |
| alteração interna por semana (out) | 6 a 11 | 4 a 10 |
| por mês, sustentável | **40 a 44** | **42 a 46** |
| clientes que cabem por mês em lote | **5 a 6** (média 7 vídeos por cliente) | 6 a 7 |

Conta do lote do Mateus: 3 vídeos por dia é o ritmo de dia puro de edição. Com as alterações dentro da semana, um lote de 6 leva 2 dias e um de 8 leva 3. Cabem **2 lotes por semana (seg-ter e qua-qui) com a sexta reservada para alterações e ajustes**, ou seja ~8 lotes por mês. Cliente acima de 8 vídeos no mês vira 2 lotes (quinzena).

## 4. As duas abordagens

### (a) Victor também produz lotes completos (carteira fixa pros dois)

- **Vantagens:** previsibilidade dos dois lados; cada editor fica com a linha de edição dos seus clientes; o custo do Victor fica previsível (volume fixo por mês, sabido no início do mês); o cliente pode aprovar o mês de vídeo de uma vez.
- **Custos:** o Victor segue com ~45% do volume, que é o que já faz hoje. Não economiza, só organiza.
- **Riscos:** sem folga, qualquer imprevisto (material atrasado, pauta quente, alteração grande) volta a ser apagado no braço. Depende de o Victor aceitar prazos de lote e não só pedidos avulsos.
- **Faz sentido quando:** a demanda está acima da capacidade do Mateus, que é o caso hoje.

### (b) Victor só cobre postagem próxima sem lote pronto

- **Vantagens:** custo do Victor só no urgente; o Mateus fica dono da linha de todos.
- **Custos e riscos:** com a demanda de hoje (~22 por semana contra ~10 do Mateus), a "urgência" vira metade da produção. O Victor passa a pegar o que está mais perto de ir ao ar de 10 a 12 clientes ao mesmo tempo, sem linha nenhuma, e o lote do Mateus nunca alcança a frente porque sempre há buraco pra tapar. É o modelo atual com outro nome. Também deixa o Victor com volume imprevisível, o que costuma encarecer e piorar a disponibilidade de um externo.
- **Faz sentido quando:** a demanda cabe quase toda no interno (Mateus a 15 por semana e demanda até ~18) e o externo só cobre 10 a 20%.

### Recomendação: híbrido

1. **Carteira fixa em lote para cada editor**, decidida por você (proposta abaixo, que segue o histórico).
2. **Plantão do Victor**: uma faixa de 2 a 3 vídeos por semana fora da carteira dele, acionada só pela regra da seção 5 (pauta quente, material que chegou tarde, lote do Mateus que estourou).
3. **Gatilho de revisão do modelo:** se o Mateus sustentar 14 a 15 por semana por um mês (com retrabalho controlado), um cliente da carteira do Victor migra pro Mateus e o modelo anda em direção à opção (b). O custo do externo cai pelo ganho do interno, não por decreto.

**Proposta de carteira (decisão sua):**

| Mateus · ~39 vídeos/mês | Victor · ~55 em novembro, ~45 em mês normal |
|---|---|
| Otorrinos 8 (grade pronta) · Karinna 10 · Pamela DC 7 · Walter 5 · BTS 5 · Lince 4 | Aragão 12 · Gabi 9 · Luis Henrique 8 · Urocenter 7 · Atria 7 · Fazenda 5 · Cristiano 4 · Gabriel 3 |
| Piltcher e Simone quando tiverem vídeo | + plantão de 2 a 3 por semana |

Novembro fica acima da média do Victor por causa da Black, do Novembro Azul e do Aragão com 12. Se ele não absorver, o primeiro a mover é o Gabriel (3) ou o Cristiano (4) pro Mateus.

**Calendário do Mateus (modelo):** seg-ter lote A, qua-qui lote B, sexta alterações e o que voltou da Marina. Cada lote é produzido para o mês seguinte, pronto até o dia 20 do mês anterior, o que dá ~10 dias pra revisão da Marina e aprovação do cliente antes do dia 1.

**Transição (o ponto em que as tentativas anteriores provavelmente quebraram):** pra o lote andar na frente, o Mateus precisa de ~1 a 2 semanas em que produz o mês seguinte enquanto alguém cobre o mês corrente. Esse alguém é o Victor, com volume extra temporário (~10 vídeos a mais, uma vez só). Sem essa ponte, o lote é engolido pela semana corrente na primeira semana. Sugestão: novembro já está programado e cheio; usar a segunda quinzena de novembro como ponte e começar dezembro em lote.

## 5. Regra de priorização e de acionamento do externo

**Ordem de prioridade (vale pros dois editores):**
1. Alteração de peça com postagem nos próximos 3 dias úteis.
2. Peça com data de postagem fixa (data comemorativa, campanha, lançamento, Black) dentro da janela de alerta.
3. Lote do mês seguinte, na ordem do calendário de lotes.
4. Estoque sem data.

**Prazos de referência por peça** (contados para trás a partir da data de postagem, em dias úteis):
- D-3: aprovado pelo cliente (agendamento de postagem)
- D-5: aprovado pela Marina e enviado ao cliente
- D-7: entregue pra revisão de social media

**Acionamento do Victor (plantão), todos os critérios juntos:**
- data de postagem em 7 dias úteis ou menos;
- peça ainda em "disponível para edição" ou "design / edição" sem previsão de lote antes de D-7;
- material bruto completo (sem material não aciona ninguém: vira cobrança ao cliente);
- **você confirma** a passagem (a regra propõe, quem divide é você, como já está decidido).

Pauta quente e trend vão direto pro plantão, porque não dá pra prever em lote.

**Mecanismo de alerta (simples, em três camadas):**
1. **Semáforo diário** (uma visão no ClickUp ou uma linha na mensagem das filas das 10h, que já roda no Worker): vídeos com postagem nos próximos 10 dias úteis por status. Amarelo = D-7 e não entregue. Vermelho = D-5 e não aprovado pela Marina, ou D-3 e não aprovado pelo cliente.
2. **Checagem do lote na Planning de segunda:** cada lote da semana tem material completo? O lote do mês seguinte de cada cliente está no calendário? Lote que perde a data vira decisão na hora (empurra outro lote ou aciona o plantão), nunca silêncio.
3. **Termômetro semanal** (já existe no fechamento de quinta): entregas novas, alterações e quantas peças passaram pelo plantão. Plantão acima de 3 por semana por duas semanas seguidas = o lote não está andando na frente, rever carteira.

## 6. Pontos de atenção

- **Retrabalho é a maior alavanca.** As alterações internas do Mateus mais que dobraram em outubro. Cada alteração come capacidade de lote. Vale entender o porquê com a Marina antes de fixar metas de lote. A hipótese é que o lote reduz retrabalho (mesmo cliente em sequência, o ajuste de um vídeo vale pro próximo), mas isso precisa ser medido no piloto.
- **Lote depende de material.** Walter tem 62 roteiros sem gravação; Karinna 8. Sem calendário de gravação por cliente, o lote do mês fica vazio e o modelo vira reativo de novo. A janela de gravação tem de entrar no combinado com o cliente.
- **Aprovação do cliente é o gargalo real dos vencidos** (6 de 14). Se o cliente aprovar o lote do mês de uma vez, o ganho é maior que o da edição.
- **Status pouco confiável:** 5 vencidos estão em "postagem cadastrada" e o "postado/subido" chega dias depois. O alerta só funciona se o status andar no dia.
- **Linha de edição documentada.** Pra carteira fixa valer e o plantão do Victor pegar um cliente do Mateus sem quebrar a linha, cada cliente precisa de um padrão curto (fonte, legenda, ritmo, abertura, o que não pode).
- **Otorrinos já é um lote:** 178 vídeos com prazo do Mateus de 7 a 28 dias antes da postagem. Bom piloto de como o Mateus rende quando a fila está à frente.
- **Novembro está no limite** (94 vídeos para ~90 de capacidade). A transição não pode começar pela semana mais cheia.

## 7. Perguntas pra responder antes de levar ao ClickUp

Decisões que dependem de você:
1. Qual abordagem: híbrido (recomendado), (a) pura ou (b) pura?
2. A carteira de cada editor (a tabela da seção 4 é proposta).
3. Teto mensal de vídeos do Victor e se a ponte da transição (~10 vídeos extras uma vez) cabe no orçamento.
4. Quando começa: dezembro em lote com ponte na segunda quinzena de novembro, ou janeiro?
5. Os prazos D-7 / D-5 / D-3 servem, ou a Marina e os clientes precisam de mais folga?

Perguntas de fato, pra confirmar com as pessoas:
6. Mateus: o que mais ocupa a semana além de vídeo novo e alteração (capas, cortes, Lince, Victoria)? O "3 por dia" é de vídeo de qual duração?
7. Victor: aceita trabalhar com lote mensal e prazo fixo? Tem limite de volume por semana? O preço muda com volume garantido?
8. Quem faz as alterações das peças do Victor, ele ou o Mateus?
9. Marina: o que está gerando o aumento de alteração interna em outubro?
10. Clientes: dá pra combinar aprovação do lote do mês de uma vez e uma data de gravação/entrega de material por mês?
11. O que derrubou as tentativas anteriores de lote? (Se foi falta de ponte, a seção 4 cobre; se foi outra coisa, precisa entrar aqui.)

## 8. O que levar ao ClickUp depois das decisões (não feito)

- Campo ou tag "LOTE <cliente> <mês>" nas peças de vídeo e editor marcado (Mateus ou "Repassado VH")
- Visão do semáforo (postagem nos próximos 10 dias úteis × status)
- Calendário de lotes do Mateus como tarefa recorrente na Planning
- Linha no fechamento semanal com o volume do plantão
