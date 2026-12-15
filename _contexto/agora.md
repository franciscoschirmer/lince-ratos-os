<!-- quem alimenta: o /setup semeia; o /atualizar reescreve no fim de cada sessão. Lido em toda conversa (boot). Teto: 40 linhas; estourou, vira ponteiro pra arquivo próprio. -->
# Agora · onde paramos

> O contexto que muda toda semana (diferente de `estrategia.md`, que é o foco de fundo).
> Mantenha curto: o que passou de ~30 dias sai daqui. Decisão não mora aqui: mora em `_memoria/decisoes.md`.
> Pendência que sai desta lista sai com motivo (feito, virou projeto, mandaram soltar), nunca em silêncio.

## Onde paramos
2026-12-15: LP Aragão Law de volta, agora na VPS em aragaolaw.linceco.com.br (o briolab redireciona); painel do formulário do LH voltou (variável da senha estava com nome errado). Detalhes em `_contexto/infra.md`.
2026-12-14: Cristiano Cruz com pasta, guia de legendas e lote dez/jan (10 legendas) nas tarefas do ClickUp; as 9 caixinhas foram escritas pela pergunta, sem transcrição.
2026-12-04: Manual Geral de Edição v1 pro editor novo (edições.ag) pronto em `operacao/edicao/` (PDF + HTML); checklist v2 na tarefa 86aj5apdt com o PDF anexo; aba "Manual e projetos" na planilha da edições.ag com o manual novo, o anterior e a pasta dos projetos Premiere.
2026-11-25: estúdio de edição e motion pronto em `estudio/` (Remotion + HyperFrames + Whisper na GPU + ferramentas de corte e áudio); prévias em localhost:3010 (Remotion) e 127.0.0.1:3002 (HyperFrames); relatório em `estudio/RELATORIO-instalacao.md`, regras em `estudio/AGENTS.md`.
2026-11-04: Fazenda Black: LP no ar redirecionando o formulário pro Grupo VIP 2 (o 1 lotou); BF09 v2 ("família" sem DEMO, "até 50% OFF") no Drive e em revisão da Marina na 5.4; BF07 e BF08 em campanha de tráfego; estáticos ajustados pela Pâmela (5.1) entregues desde 27/10.
2026-11-02: Mariana: F3 · Opus (17trfwhnu97, Giovanna) com todo o material na descrição (drive da cliente, diagnóstico, Opus Executivo de 30/10, transcrição de 14/10, Banco de Ativos e fotos de estúdio).
2026-10-30: Otorrinos POA com grade completa no ClickUp: 178 vídeos de 27/10/2026 a 03/05/2028 (Mateus e capas da Pâmela cadastrados, link do arquivo nos vídeos) e 13 carrosséis semana sim, semana não, de 11/11/2026 a 28/04/2027. PDF em `clientes/otorrinos-poa/2026-10-22-grade-videos-otorrinos-poa.pdf`.
2026-10-28: LP da Black da Fazenda refeita no RD (copy nova, dobras em PNG vertical, contador 11/11, versão celular corrigida) e publicada pelo Francisco em materiais.fazendadorosa.com.br/black-friday; formulário → Grupo VIP 1, botão verde → formulário, GTM fora da LP. Redação em `black-2026/Black-2026-Fazenda-LP-redacao.pdf`.
2026-10-27: vídeos do Dr. Walter no Drive transcritos e cruzados com o documento de roteiros de testes de perfil; 4 roteiros gravados (fungo, ereção matinal, preenchimento, insulina), os takes curtos de 02/10 e os bastidores do evento de 09/10 cadastrados no Calendário Editorial dele (86akbndg2), em "disponível para edição", sem data de postagem nem editor.

## Pendências
- Aragão: conferir se os secrets PORTAINER_BASIC_USER e PORTAINER_BASIC_PASS foram criados no repo `operacional-briolab/lp-aragaolaw`; sem eles a atualização automática falha (o site segue no ar). Trocar nos anúncios ativos o link do briolab pelo aragaolaw.linceco.com.br e, se o Pixel tiver lista de domínios, incluir linceco.com.br (2026-12-15)
- Formulário LH: trocar GIT_TOKEN, SUPABASE_SERVICE_KEY e a senha do admin, que apareceram em print; exportar o CSV dos leads pro Drive como backup (2026-12-15)
- briolab.com.br: decidir o que fazer com os 20 subdomínios que apontam pra Vercel morta (apagar os de LPs que já estão no linceco, redirecionar ou subir de novo os que ainda importam) (2026-12-15)
- LP da Maysa: falta o domínio (dramaysa.com.br é de outra pessoa); código em `SITES BRIO/dramaysa`, ainda no GitHub pessoal do Abraão (2026-12-15)
- Cristiano: conferir as 9 legendas de caixinha contra o vídeo (baixar os brutos pelo Chrome logado e transcrever no estúdio); a primeira é a de 17/12 (17trfwj1wf0, já em agendamento) (2026-12-14)
- Cristiano: decidir as 7 divergências do fim de `clientes/cristiano-cruz/marca/legendas.md`; a que mais pesa é nome comercial vs molécula (2026-12-14)
- Edição: liberar o PDF do Manual Geral no Drive (id 1gZmgWUFg2xfTSdTOnpnD8Z6gz0yTUQZ8) como "Qualquer pessoa com o link: leitor"; sem isso o link da planilha da edições.ag não abre (2026-12-04)
- Edição: avisar o editor da edições.ag do manual e da aba "Manual e projetos" na planilha deles (2026-12-04)
- Edição: conflito no Luis Henrique: o manual do cliente pede legenda em caixa alta, a regra de revisão pede maiúscula só no começo da frase; decidir e ajustar um dos dois (2026-12-04)
- Edição: clientes sem vídeo na amostra do manual (Lince/Vic, Simone, Walter, Mariana, Cavalheiros); conferir se o Manual Geral serve pra eles quando o primeiro vídeo voltar (2026-12-04)
- Estúdio: baixar e abrir o app desktop do HyperFrames Studio (zip Windows x64 em hyperframes.studio/studio/download?os=windows, login HeyGen), depois `open .` no projeto (2026-11-25)
- Estúdio: Victoria decidir a Company License do Remotion antes de usar em peça de cliente (empresa com 4+ pessoas) (2026-11-25)
- Estúdio: atualizar o HyperFrames 0.9.67 → 0.9.96 (`npx hyperframes skills update` e o launcher com `--cli-version latest upgrade --project .`) (2026-11-25)
- Estúdio: decidir se o venv e os node_modules saem do OneDrive (ex. `C:\estudio-env`) por causa do sync de arquivos pequenos (2026-11-25)
- Otorrinos: 37 capas com headline provisória (vídeo sem pergunta no roteiro); conferir com a Marina (2026-10-30)
- Otorrinos: os carrosséis concluídos do Geraldo (Pigarro 17trfwhm2kc, Laser 17trfwhm2kh) foram apagados do ClickUp entre 29 e 30/10; ver se foi engano (lixeira) e, se voltarem, encaixar na grade (2026-10-30)
- Otorrinos: avisar a equipe que o carrossel da conexina (Miura) saiu de 31/10 pra 27/11 (2026-10-30)
- Otorrinos: carrosséis acabam em 28/04/2027, produzir leva nova antes; vídeos de prioritário acabam (Miura fev, Geraldo mar, Lubianca jun, Otávio out/2027), pedir gravação nova (2026-10-30)
- Fazenda Black: subir o master do BF09 v2 (47 MB, `reels-black/BF09-fim-de-semana-em-familia-v2.mp4`) na pasta BF09 do Drive e renomear ou apagar a v1 de nome aleatório (`zxhNnTjTs84PdBzBqTv8Yw.mp4`) pra Marina não abrir a errada (2026-11-04)
- Fazenda Black: Jenifer pausar no GTM-P9NDB6DN (site da Fazenda) as 2 tags de Lead por URL e deixar uma só no clique de WhatsApp como Contact; ligar a API de Conversões no RD (Integrações > Eventos do Facebook Ads, token do Gerenciador de Eventos); depois testar com o Pixel Helper: 1 PageView ao abrir, 1 Lead só no formulário (2026-10-28)
- Fazenda Black: atualizar os outros canais pro Grupo VIP 2 (bio, stories, e-mail, mensagem fixada no grupo 1): tarefa 17trfwhthja, prazo 06/11 (2026-11-04)
- Fazenda Black: BF09 com cenas da Regina e da Erika só se o Francisco abrir os dois arquivos restritos no Chrome (v3) (2026-10-29)
- Walter: dar data de postagem e editor às 6 tarefas novas de vídeo (17trfwhqtgk, tgm, tgp, tgt, tgx, th6); confirmar com ele que evento foi o de 09/10 e se os bastidores podem ir ao ar (aparecem outros médicos e paciente coberto) (2026-10-27)
- Walter: cobrar a gravação dos roteiros 19 (disfunção erétil) e 41 (aumento peniano), os temas que ficaram sem vídeo (2026-10-27)
- Fazenda Black: a Marina pediu "até 50% OFF" no BF09 (03/11); decidir se BF07, BF08 e a LP alinham pra "até" ou se fica só no BF09 (a LP eu troco em minutos) (2026-11-04)
- Trocar a senha do painel do diagnóstico (apareceu em print) com `node operacao/diagnostico/configurar.mjs` (2026-10-06)
- Entrar em diagnostico-lince.pages.dev/painel, marcar "Mostrar arquivados" e abrir a planilha do "TESTE CLAUDE revisão final" (2026-10-14)
- ClickUp: ligar "Múltiplos responsáveis" em Performance & Tráfego e Administrativo & Financeiro, com a conta Admin Lince & Co (2026-10-20)
- Fazenda Black: assistir os vídeos do Drive "a conferir" (Teka, Jupiter, POVs, contagem 2025, vídeos do carrinho de inverno); depende do Chrome conectado (2026-10-20)
- Fazenda Black: decidir se a subtarefa 2 (documento da campanha) também é só interna (2026-10-20)
- Fazenda Black: Marina fechar as condições com o Arthur até 2026-10-22 (períodos, regras, duração do carrinho, oferta secundária, orçamento); todo o cronograma depende disso (2026-10-20)
- Fazenda Black: e-mail marketing (subtarefa 8, Marina) ainda sem disparo definido; o e-mail automático da LP no RD depende de um Fluxo de Automação (boas-vindas com o link do grupo, lembrete dia 10, "é hoje" dia 11) (2026-11-04)
- Fazenda Black: o doc das mensagens do Grupo VIP 2025 (1oXfuWAw...) não abre pelo Drive; pedir acesso ou cópia (2026-10-20)
- Urocenter: 3 carrosséis de novembro sem conteúdo (07, 14 e 21/11); sugestão: perguntas 05, 13 e 15 do Novembro Azul (2026-10-19)
- Urocenter: remarcar a postagem de "Coisas que os homens fazem" (86ak7m6z5, era 23/10) e "Coisas que parecem não ter nada a ver com a sua cirurgia" (86akkx6za, era 24/10); as duas em alteração interna com prazo 26/10 (2026-10-23)
- Pâmela: fechar as capas de vídeos já postados (86akaapu6 Esvaziadores, 86akrev7j LH 25 kg, 17trfwhm9rc Maysa caixinha) e decidir se o Fixado 2 do Otorrinos (86aj5v8y6) refaz ou arquiva (2026-10-23)
- Urocenter: sobram 9 vídeos de Novembro Azul + a reserva; decidir se vão pra dezembro sem o selo (2026-10-19)
- Lince: vídeos acabam em 03/12, gravar pauta de vídeo leve (22, 32, 36 ou 42); 6 carrosséis leves sem data; tema "Não gosto de produzir conteúdo" repete no VGC da Vic (2026-10-19)
- Mariana: criar a opção "Mariana Fontana" no campo 👔 Clientes do ClickUp, à mão (a API não cria opção de lista) (2026-10-19)
- Mariana: compartilhar com a Gio (giovanna.k.campelo@gmail.com) a transcrição de 14/10 e o Opus v0.9, que estão só no Drive do operacional (2026-11-02)
- Mariana: criar a pasta da cliente com /novo-projeto (2026-10-19)
- Onboarding: confirmar com a Júlia onde ficam os contratos assinados (não estão no Drive operacional), pra skill /onboarding ler direto (2026-10-19)
- Simone: Marina decide a V06 (17trfwhndy3, cita Veoza, preço e Mounjaro): versão curta sem nome (3:55–4:16 + 4:44–4:56) ou regravar (2026-10-16)
- Simone: confirmar quem entrevistou em 16/09 pela conta operacional@ (Marina?) e corrigir o falante na transcrição (2026-10-16)
- Simone: colar a seção ClickUp da minutagem.md no Google Doc da minutagem, que ainda diz "não cadastrado" (2026-10-16)
- Simone: criar a pasta do cliente com /novo-projeto; hoje `clientes/simone-do-valle/` só tem a subpasta de extração (2026-10-16)
- Postagem automática: conferir o resultado do teste das 20h de 07/10 (tarefa 17trfwhkv88 deve virar "postado/subido" com o link) e apagar a tarefa de teste (2026-10-07)
- Postagem automática: autorizar o Google com operacional@ (projeto no Cloud, Drive API, tela OAuth Interno, credencial de computador, `google-autorizar.mjs`); depois o Claude sobe GOOGLE_CLIENT_ID / SECRET / REFRESH_TOKEN pro Worker. Sem isso o Worker não lê a pasta do LINK DAS PEÇAS (2026-10-07)
- Postagem automática: enviar o formulário "Application for Basic API Access" do Google Business Profile (demora dias a semanas) (2026-10-07)
- Postagem automática: registrar o app no developers.tiktok.com e pedir a auditoria (sem ela, só posta em privado) (2026-10-07)
- Postagem automática: contas sem Página alcançável no Meta: Walter Pinto, Otorrinos POA, Victoria Clasen, Lince & Co., Carlos Parra, Simone, Atria, Doctor Elite, HT Luis Henrique, Diprohl. Conferir no portfólio de cada um a tarefa Conteúdo na Página e o Instagram ligado à Página; depois rodar `meta-contas.mjs --kv` e `kv-contas.mjs --subir` (2026-10-07)
- Postagem automática: depois do teste com um cliente real, tirar a var `POSTAR_APENAS` do wrangler.toml e publicar pra liberar todos; criar o campo LEGENDA no Calendário Editorial (ou manter o bloco "LEGENDA" na descrição) (2026-10-07)
- Farol: montar o dashboard no ClickUp (passo a passo da conversa de 2026-10-06); encaminhar à Jenifer o pedido do bloco fixo no relatório; cobrar relatório de setembro do Piltcher, Aragão (Logan) e Otorrinos na tarefa [RELATÓRIO]; criar as opções Jan/27 em diante no campo Mês até dez/26 (2026-10-06)
- Piltcher: passar pro ClickUp os conteúdos aprovados na reunião de 02/10 (Francisco faz em outra conversa); ver a alteração do CNPJ na Hotmart do Dr. Luis Henrique (tarefa 86akm4vqc, vencida desde 30/09) (2026-10-05)
- Piltcher: decisão da Vic e da Marina sobre Saúde Bucal, Consciência Negra e Pessoas com Deficiência até 2026-10-09 (tarefa 86akt98hj); pautas novas do Cartão até 2026-11-13 (86akt9hkj); Curiosidades do robô (17/11) depende do OK do Dr. Rodrigo; Outubro Rosa espera gravações, sem data (2026-10-05)
- Karinna gravar os Roteiros 7, 8 e 10 até 2026-10-20: a partir de 28/10 os vídeos dela dependem disso (2026-10-05)
- Fazenda: decidir a troca do Reels do porquê com o Carrossel Saudade do verão na semana de 06/10, e se o Takes Feriadinho é pro feriado de 12/10 ou de 20/11 (2026-10-05)
- Cadastrar no ClickUp os roteiros da Maysa (enviados no grupo) e o conteúdo do Aragão quando o Francisco mandar (2026-10-05)
- Higiene do ClickUp: 61 peças em "design / edição" sem data (55 paradas desde setembro) e 65 vídeos em "disponível para edição" sem editor marcado (2026-10-05)
- Piltcher: conferir a revisão da Marina na tarefa 86akrzb99, confirmar quem da design faz os ajustes (até 2026-10-06) e se a Vitória da reunião é do cliente (2026-10-02)
- Com o Cláudio: subdomínio do formulário de acessos. Primeiro decidir linceco.com.br ou lince.company; depois Custom domain no projeto `acessos-lince` e CNAME `acessos` → `acessos-lince.pages.dev` no DNS (2026-10-02)
- Entrar no painel de acessos, testar mostrar, exportar e arquivar com o envio "TESTE CLAUDE (apagar)" (2026-10-01)
- Guardar no gerenciador de senhas a `ACESSOS_CHAVE` do `.env` e o login do painel do diagnóstico (`DIAGNOSTICO_PAINEL_USUARIO` e `DIAGNOSTICO_PAINEL_SENHA`) (2026-10-01)
- Remover do projeto Supabase antigo do Cláudio ("Lince", axilzquaqtppqjkbqqca) o schema `produtividade` e a função `public.produtividade_dados_painel`: o Cláudio apaga, ou reconectar a conta operacional por um minuto (2026-10-01)
- Passar o link producao-lince.pages.dev e a senha às lideranças (operacional@, criativos@, admin@) por canal privado (2026-09-30)
- Conferir os nomes dos status "alteração interna" e "alteração do cliente" (criados pelo Francisco em 2026-10-01) quando o ClickUp liberar, e orientar a Marina (2026-10-01)
- Conferir o primeiro fechamento semanal de produtividade na Review/Retro, quinta 2026-10-01 19h: é o teste completo com o banco novo (2026-10-01)
- Apagar na web a execução de teste de 14:46 (claude.ai/code/session_01UH8cHRxJP97QzVYuThyD3V, mostra o token do ClickUp) e a rotina "TESTE · token ClickUp na nuvem (apagar)" (2026-10-02)
- Conferir a captura das 19h de 2026-10-06, a primeira com o método novo: leu a transcrição, a conta fecha, "Pra você decidir" numerado (2026-10-06)
- Conferir o primeiro disparo do Worker das filas, segunda 2026-10-05 10h: mensagem nos dois canais (sai como Francisco: notifica a Marina, não ele). Se não chegar, religar as tarefas do Agendador do Windows (2026-10-02)
- Ativar a verificação em duas etapas na Cloudflare (o token do ClickUp mora lá agora), na conta Microsoft do OneDrive (o `.env` sincroniza pra lá) e, se faltar, no ClickUp (2026-10-02)
- Apagar o canal "Fila de Aprovação (antigo)" no ClickUp (2026-10-01)
- Mapear os próximos processos: varredura operacional do ClickUp, programação semanal, fechamento semanal, avanços da semana, WhatsApp para ClickUp, auditoria de setup (2026-09-30)
- Troca geral de senhas expostas nos grupos: Karina (Registro.br, Hostgator, wp-admin), e-mails operacional e criativos, Simone no doc aberto (2026-09-30)
- Restringir o doc de acessos e colar nele os acessos da Átria e dos sócios (2026-09-30)
- Pedir à Jenifer os acessos da Urocenter (2026-09-30)
- Base de contratado versus entregue de setembro para a Júlia (2026-09-30)
- Health Score dos clientes até 2026-10-05 (2026-09-30)
- Conferir a cópia duplicada do kit em .claude/skills/ratos-os/ (rodar /faxina) (2026-09-29)
- Ligar Meta Ads com a Jenifer: token da conta de anúncios, depois `/meta-ads-ratos setup` (2026-09-29)
- Pedir à Pâmela/Victoria os códigos oficiais da marca e o logo em PNG transparente ou SVG (2026-09-29)
- Criar a pasta do Dr. Walter Pinto com /novo-projeto (2026-09-29)

## Quente agora
- LPs: tirar da Vercel e de contas pessoais e levar pra VPS no domínio linceco (Aragão feita; Maysa e o resto do briolab na fila)
- Legendas do Cristiano: conferir caixinhas e fechar as divergências do guia
- Editor novo (edições.ag) trabalhando no padrão do Manual Geral, com autoconferência no checklist v2 antes da revisão Marina + Francisco
- Estúdio: primeira peça real pra validar o fluxo (bruto → transcrição → cortes → legendas → render)
- Black da Fazenda: LP no ar (Grupo VIP 2), BF07 e BF08 em tráfego, BF09 v2 em revisão da Marina, "até 50% OFF" a alinhar
- Black da Fazenda: carrinho em 11/11 (war room, 17trfwhp3ne) e teste de ponta a ponta antes (17trfwhp53e, 09/11)
- Postagem automática: resultado do teste das 20h e autorização do Google
- Fechamento de setembro e Health Score de outubro
- Captura de reuniões: calibrar pelo "Pra você decidir" e pela conta nas primeiras execuções
- Painel de produtividade da equipe de conteúdo
