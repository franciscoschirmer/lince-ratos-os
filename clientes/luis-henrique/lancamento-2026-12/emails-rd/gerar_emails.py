# Gera os HTMLs dos e-mails do Workshop Potência Médica (09/12/2026) pro RD Station.
# Fonte da redação: doc da Marina "Potência Médica - E-mails Workshop 07.12" (16/11/2026),
# https://docs.google.com/document/d/1BRxfoEVfQZBVZHRFubQ0lhfl903WJQQMkuc5Yfz-p6o/edit
# Ajustes: data 07/12 (segunda) -> 09/12 (quarta); sem grupo de WhatsApp; "compra" -> "inscrição".
# Rodar: python gerar_emails.py  (escreve em ./html/)
import os, html
from urllib.parse import quote

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, 'html')
os.makedirs(OUT, exist_ok=True)

# ---------- placeholders que o Henry troca no RD ----------
ZOOM = 'https://us06web.zoom.us/j/82648589465?pwd=YycUAjRNxMxR1DaOGLvbzEAjI2mjEQ.1'
REPLAY = 'LINK_DO_REPLAY_AQUI'
AGENDA_1X1 = 'LINK_DA_AGENDA_1X1_AQUI'

GCAL = ('https://calendar.google.com/calendar/render?action=TEMPLATE'
        '&text=' + quote('Workshop Potência Médica (ao vivo)') +
        '&dates=20261209T230000Z/20261210T003000Z'
        '&details=' + quote('Workshop ao vivo com Dr. Luis Henrique Nunes e Gabriel Almeida. O link de acesso chega pelo WhatsApp no dia.') +
        '&location=Online')
WHATS = 'https://wa.me/5587991129310?text=' + quote('Oi! Me inscrevi no workshop Potência Médica do dia 09/12 e quero receber o link de acesso por aqui.')

# ---------- cores (as da LP potenciamedica.linceco.com.br) ----------
NAVY9, NAVY8, NAVY7 = '#060b14', '#0a1120', '#0e1a2e'
GOLD, GOLD_L, GOLD_D = '#c9a84c', '#ecd9a0', '#9a7b2d'
OFF, TXT, MUTED = '#f8f6f1', '#1a2d44', '#5a6a7a'
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "Arial, Helvetica, sans-serif"

ASSINA = 'Dr. Luis Henrique de Sá Nunes'

AGENDA_BOX = [
    ('📅', 'Quarta-feira, 09 de dezembro de 2026'),
    ('🕗', '20h, horário de Brasília'),
    ('💻', 'Online e ao vivo'),
    ('📲', 'O link de acesso chega no seu WhatsApp'),
    ('🎙️', 'Com Dr. Luis Henrique e Gabriel Almeida'),
]

ZOOM_PASSOS = [
    'Tenha o aplicativo Zoom instalado no celular ou no computador, ou use o acesso pelo navegador.',
    'No horário do workshop, clique no link de acesso abaixo.',
    'Se for pedido, informe seu nome e o código de acesso.',
    'Se aparecer uma sala de espera, aguarde a liberação da entrada.',
]

# cada e-mail: arquivo, assunto, preheader, selo, título, parágrafos, extras, botão, disparo, público
EMAILS = [
    dict(arq='00-confirmacao-inscricao', assunto='Sua inscrição está confirmada · Workshop Potência Médica 09/12',
         pre='Quarta-feira, 09/12, às 20h. Anote na agenda.', selo='INSCRIÇÃO CONFIRMADA',
         titulo='Sua inscrição está confirmada',
         paras=['Doutor(a),',
                'Sua inscrição no <strong>Workshop Potência Médica</strong> está confirmada!',
                'No dia <strong>09 de dezembro</strong>, vamos conversar sobre uma questão que todo médico com consultório deveria considerar:',
                '<strong>Como desenvolver novas oportunidades de faturamento sem depender exclusivamente de aumentar o número de consultas?</strong>',
                'Vou compartilhar minha experiência com os procedimentos de estética íntima masculina e mostrar como essa área pode fazer parte de uma estratégia de crescimento para o consultório.'],
         extra='agenda',
         paras2=['O link de acesso será enviado no seu WhatsApp no dia do workshop. Fique de olho nas mensagens. Se tiver qualquer dúvida, fale direto com a nossa equipe pelo botão abaixo.',
                 'Nos vemos no workshop!'],
         botao=('SALVAR NA MINHA AGENDA', GCAL), botao2=('FALAR COM A EQUIPE NO WHATSAPP', WHATS),
         disparo='Agora (01/12) pra quem já se inscreveu + automação: logo após cada nova inscrição até 09/12, 18h',
         publico='Inscritos do workshop 09/12'),
    dict(arq='01-faltam-3-dias', assunto='Faltam 3 dias para o Workshop Potência Médica',
         pre='Faltam 3 dias para o Workshop Potência Médica.', selo='FALTAM 3 DIAS',
         titulo='Por que seu faturamento seria diferente em 2027?',
         paras=['Doutor(a),',
                'Se você entrar em 2027 oferecendo os mesmos serviços, com a mesma estratégia e dependendo exclusivamente das consultas, por que espera que seu faturamento seja diferente?',
                'É sobre isso que quero conversar com você no dia <strong>09 de dezembro, às 20h</strong>.',
                'No Workshop Potência Médica, vou mostrar como os procedimentos de estética íntima masculina podem representar uma oportunidade para ampliar os serviços e desenvolver novas fontes de receita no consultório.',
                'E, principalmente, por que o médico precisa começar a pensar também como empresário.',
                'Reserve esse horário. Quero que você acompanhe essa conversa com atenção.',
                'O link de acesso será enviado no seu WhatsApp. Fique de olho nas mensagens.',
                'Nos vemos dia 09.'],
         botao=('SALVAR NA MINHA AGENDA', GCAL), botao2=('FALAR COM A EQUIPE NO WHATSAPP', WHATS),
         disparo='Sábado 06/12, 9h', publico='Inscritos do workshop 09/12'),
    dict(arq='02-vespera', assunto='Amanhã, às 20h: Workshop Potência Médica',
         pre='Uma conversa sobre medicina, negócios e novas oportunidades de faturamento.', selo='É AMANHÃ',
         titulo='Amanhã, às 20h, temos um encontro marcado',
         paras=['Doutor(a),',
                'Amanhã, às 20h, temos um encontro marcado.',
                'Quero te fazer uma pergunta:',
                '<strong>Quanto do faturamento do seu consultório depende diretamente das horas que você passa atendendo?</strong>',
                'Muitos médicos passam anos aprimorando a formação técnica, mas dedicam pouco tempo a pensar em como desenvolver novos serviços e estruturar o próprio negócio.',
                'A estética íntima masculina pode ser uma dessas oportunidades.',
                'Amanhã vou compartilhar minha experiência nessa área e mostrar como você pode começar a avaliar esse caminho para o seu consultório.',
                'Separe esse horário na agenda.',
                'O link de acesso chega amanhã no seu WhatsApp. Fique de olho nas mensagens.'],
         botao=('FALAR COM A EQUIPE NO WHATSAPP', WHATS),
         disparo='Terça 08/12, 10h', publico='Inscritos do workshop 09/12'),
    dict(arq='03-como-entrar-no-zoom', assunto='Como entrar no Zoom amanhã · Workshop Potência Médica',
         pre='Confira as orientações para participar do encontro de 09/12.', selo='ORIENTAÇÕES DE ACESSO',
         titulo='Como entrar no Zoom',
         paras=['Doutor(a),',
                'Falta pouco para o nosso encontro!',
                'Na quarta-feira, <strong>09 de dezembro, às 20h</strong>, vamos falar sobre mentalidade empresarial, estética íntima masculina e oportunidades para ampliar os serviços do consultório.',
                'Para você não perder tempo tentando acessar a sala na hora, separei algumas orientações.'],
         extra='zoom',
         paras2=['Minha recomendação é que você entre alguns minutos antes e reserve esse tempo sem interrupções.',
                 'Quero que você acompanhe a conversa desde o início, porque vamos discutir algo que pode influenciar as decisões que você toma para o seu consultório em 2027.',
                 'Até quarta-feira!'],
         botao=('ACESSAR O WORKSHOP', ZOOM),
         disparo='Terça 08/12, 18h', publico='Inscritos do workshop 09/12'),
    dict(arq='04-dia-do-workshop', assunto='Hoje, às 20h: Workshop Potência Médica',
         pre='Hoje, às 20h. O link de acesso chega no seu WhatsApp.', selo='É HOJE · 20H',
         titulo='Hoje, às 20h',
         paras=['Doutor(a),',
                'Hoje, às 20h, acontece o Workshop Potência Médica.',
                'E eu quero falar sobre algo que pode mudar a maneira como você enxerga seu consultório.',
                '<strong>Como desenvolver novas oportunidades de faturamento com procedimentos de estética íntima masculina.</strong>',
                'Vou compartilhar minha experiência clínica e empresarial, explicar as possibilidades dessa área e mostrar por que conhecer um procedimento é apenas parte do caminho para estruturar um novo serviço.',
                'Também vou apresentar a proposta da Mentoria Potência Médica, que combina dezenas de vídeos de procedimentos, encontros online quinzenais, acompanhamento próximo e um dia de imersão prática.',
                '<strong>O link de acesso chega no seu WhatsApp pouco antes das 20h.</strong> Fique de olho nas mensagens.'],
         botao=('FALAR COM A EQUIPE NO WHATSAPP', WHATS), paras2=['Nos vemos às 20h.'],
         disparo='Quarta 09/12, 9h', publico='Inscritos do workshop 09/12'),
    dict(arq='05-faltam-2-horas', assunto='Faltam 2 horas · Workshop Potência Médica',
         pre='Às 20h começa o Workshop Potência Médica.', selo='FALTAM 2 HORAS',
         titulo='Faltam duas horas',
         paras=['Doutor(a),',
                'Faltam duas horas para começarmos.',
                'Se você quer aumentar o faturamento do consultório, precisa começar a olhar além do número de consultas que realiza.',
                'Hoje vou mostrar uma oportunidade dentro da saúde sexual masculina que merece sua atenção.',
                '<strong>Workshop Potência Médica, às 20h.</strong> O link de acesso chega no seu WhatsApp antes de começar.'],
         botao=('FALAR COM A EQUIPE NO WHATSAPP', WHATS), paras2=['Organize sua agenda e participe desde o início.'],
         disparo='Quarta 09/12, 18h', publico='Inscritos do workshop 09/12'),
    dict(arq='06-falta-1-hora', assunto='Falta 1 hora · Workshop Potência Médica',
         pre='O Workshop Potência Médica começa às 20h.', selo='FALTA 1 HORA',
         titulo='Daqui a uma hora',
         paras=['Doutor(a),',
                'Daqui a uma hora, vamos conversar sobre como os procedimentos de estética íntima masculina podem abrir novas possibilidades de atuação e faturamento.',
                'Se você quer construir um 2027 diferente, essa é uma conversa que vale acompanhar.',
                '<strong>Às 20h.</strong> Fique de olho no WhatsApp: o link de acesso chega por lá.'],
         botao=('FALAR COM A EQUIPE NO WHATSAPP', WHATS), paras2=['Até já.'],
         disparo='Quarta 09/12, 19h', publico='Inscritos do workshop 09/12'),
    dict(arq='07-faltam-15-minutos', assunto='Faltam 15 minutos · confira seu WhatsApp',
         pre='O link de acesso foi enviado no seu WhatsApp.', selo='FALTAM 15 MINUTOS',
         titulo='Faltam 15 minutos',
         paras=['Doutor(a),',
                'Faltam 15 minutos.',
                'Hoje vamos falar sobre mentalidade empresarial, procedimentos de estética íntima masculina e oportunidades para desenvolver o faturamento do consultório.',
                '<strong>O link de acesso foi enviado no seu WhatsApp.</strong> Abra suas mensagens e entre alguns minutos antes.',
                'Se não recebeu, fale com a equipe pelo botão abaixo.'],
         botao=('NÃO RECEBI O LINK', WHATS), paras2=['Te espero às 20h.'],
         disparo='Quarta 09/12, 19h45', publico='Inscritos do workshop 09/12'),
    dict(arq='08-estamos-ao-vivo', assunto='Estamos ao vivo · Workshop Potência Médica',
         pre='A conversa sobre o futuro do seu consultório já começou.', selo='AO VIVO AGORA',
         titulo='Já começamos!',
         paras=['Doutor(a),',
                'Já começamos!',
                'Estou ao vivo falando sobre como os procedimentos de estética íntima masculina podem fazer parte de uma estratégia de desenvolvimento do consultório.',
                '<strong>Entre agora:</strong>'],
         botao=('ENTRAR AGORA', ZOOM), paras2=['Ainda dá tempo de acompanhar.'],
         disparo='Quarta 09/12, 20h', publico='Inscritos do workshop 09/12'),
    dict(arq='09-recuperacao-audiencia', assunto='Ainda dá tempo: o workshop já começou',
         pre='Estamos falando sobre novas oportunidades de faturamento para médicos.', selo='AINDA DÁ TEMPO',
         titulo='O workshop já começou, mas você ainda pode participar',
         paras=['Doutor(a),',
                'O workshop já começou, mas você ainda pode participar.',
                'Estou compartilhando minha experiência com procedimentos de estética íntima masculina e como o médico pode avaliar oportunidades para ampliar os serviços do consultório.',
                'Se você se inscreveu, não deixe de acompanhar.',
                '<strong>Acesse agora:</strong>'],
         botao=('ENTRAR AGORA', ZOOM),
         disparo='Quarta 09/12, 20h20', publico='Inscritos do workshop 09/12'),
    dict(arq='10-replay-48h', assunto='Você perdeu o workshop? A gravação fica no ar por 48 horas',
         pre='Seu acesso à gravação do Workshop Potência Médica está disponível por tempo limitado.', selo='GRAVAÇÃO POR 48 HORAS',
         titulo='A gravação está disponível por 48 horas',
         paras=['Doutor(a),',
                'Vi que você não conseguiu participar do Workshop Potência Médica ontem.',
                'Sei que a rotina do consultório nem sempre permite cumprir todos os compromissos. Por isso, disponibilizei <strong>48 horas de acesso à gravação</strong> para quem se inscreveu, mas não conseguiu estar presente.',
                'E quero que você assista com atenção a uma questão:',
                '<strong>Se você continuar dependendo dos mesmos serviços e do mesmo volume de consultas, o que vai fazer seu faturamento crescer em 2027?</strong>',
                'No workshop, compartilhei minha visão sobre a mentalidade de médico empresário e as oportunidades dos procedimentos de estética íntima masculina para quem deseja desenvolver novos serviços no consultório.',
                'É uma conversa importante para quem não quer entrar no próximo ano repetindo exatamente a mesma estratégia.',
                '<strong>Sua gravação está disponível aqui:</strong>'],
         botao=('ASSISTIR À GRAVAÇÃO', REPLAY),
         paras2=['O acesso ficará disponível até <strong>12/12, às 9h (horário de Brasília)</strong>. Depois desse prazo, o link será desativado.',
                 'Reserve um horário e assista enquanto está disponível.'],
         disparo='Quinta 10/12, 9h (A CONFIRMAR: replay ainda não decidido)', publico='Inscritos que não entraram na sala'),
    dict(arq='11-convite-1x1', assunto='Quero conversar com você sobre o próximo passo do seu consultório',
         pre='Quero entender seus objetivos para 2027 e apresentar a Potência Médica.', selo='REUNIÃO INDIVIDUAL',
         titulo='Vamos conversar sobre o seu próximo passo?',
         paras=['Doutor(a),',
                'No workshop, conversamos sobre como os procedimentos de estética íntima masculina podem representar uma oportunidade para desenvolver novos serviços e ampliar o faturamento do consultório.',
                'Mas existe uma diferença entre enxergar uma oportunidade e entender como começar.',
                '<strong>E é justamente sobre isso que quero conversar com você.</strong>',
                'Estou abrindo a possibilidade de uma reunião individual para conhecer melhor seu momento profissional, entender seus objetivos para 2027 e avaliar se a Mentoria Potência Médica faz sentido para o que você busca.',
                'Na mentoria, compartilho minha experiência clínica e empresarial, com acesso a dezenas de vídeos de procedimentos, encontros online quinzenais, acompanhamento próximo e um dia de imersão prática.',
                'A proposta da conversa é entender onde você está hoje, onde deseja chegar e se esse acompanhamento pode contribuir para seu desenvolvimento.',
                '<strong>Quer conversar sobre o próximo passo do seu consultório?</strong>'],
         botao=('AGENDAR MINHA REUNIÃO INDIVIDUAL', AGENDA_1X1),
         paras2=['Escolha um horário disponível e vamos conversar.'],
         disparo='Quinta 10/12, 11h (A CONFIRMAR: janela da 1x1 ainda não redefinida)', publico='Inscritos (presentes; ausentes depois do replay)'),
]


def p(t, cor=TXT, tam=16, extra=''):
    return (f'<p style="margin:0 0 18px 0; font-family:{SANS}; color:{cor}; font-size:{tam}px; line-height:26px;{extra}">{t}</p>\n')


def bloco_texto(paras):
    return (f'<tr><td class="pad" style="padding:30px 40px 6px 40px; background-color:#ffffff;">\n'
            + ''.join(p(x) for x in paras) + '</td></tr>\n')


def bloco_botao(txt, href, secundario=False):
    bg, cor, borda = (NAVY8, GOLD, GOLD) if not secundario else ('#ffffff', NAVY8, NAVY8)
    return f'''<tr><td align="center" class="pad" style="padding:8px 40px 26px 40px; background-color:#ffffff;">
<!-- BOTÃO: troque o texto dentro do <a>. LINK DO BOTÃO: o href abaixo -->
<table role="presentation" cellpadding="0" cellspacing="0" border="0" class="btn"><tr>
<td align="center" bgcolor="{bg}" style="border:2px solid {borda}; border-radius:4px;">
<a href="{html.escape(href, quote=True)}" target="_blank" style="font-family:{SANS}; font-size:14px; font-weight:bold; letter-spacing:1.5px; color:{cor}; text-decoration:none; padding:16px 36px; display:inline-block;">{txt}</a>
</td></tr></table>
</td></tr>
'''


def bloco_agenda():
    linhas = ''.join(
        f'<tr><td width="34" valign="top" style="font-size:18px; line-height:28px;">{i}</td>'
        f'<td style="font-family:{SANS}; color:{TXT}; font-size:15px; line-height:28px;">{t}</td></tr>'
        for i, t in AGENDA_BOX)
    return f'''<tr><td class="pad" style="padding:4px 40px 24px 40px; background-color:#ffffff;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{OFF}; border-left:4px solid {GOLD};">
<tr><td style="padding:18px 22px;">
<p style="margin:0 0 8px 0; font-family:{SERIF}; color:{GOLD_D}; font-size:13px; letter-spacing:2px; font-weight:bold;">ANOTE NA AGENDA</p>
<table role="presentation" cellpadding="0" cellspacing="0" border="0">{linhas}</table>
</td></tr></table>
</td></tr>
'''


def bloco_zoom():
    itens = ''.join(
        f'<tr><td width="30" valign="top" style="font-family:{SERIF}; color:{GOLD_D}; font-size:18px; font-weight:bold; line-height:26px;">{n}.</td>'
        f'<td style="font-family:{SANS}; color:{TXT}; font-size:15px; line-height:24px; padding-bottom:8px;">{t}</td></tr>'
        for n, t in enumerate(ZOOM_PASSOS, 1))
    return f'''<tr><td class="pad" style="padding:4px 40px 18px 40px; background-color:#ffffff;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{OFF}; border-left:4px solid {GOLD};">
<tr><td style="padding:18px 22px;">
<p style="margin:0 0 10px 0; font-family:{SERIF}; color:{GOLD_D}; font-size:13px; letter-spacing:2px; font-weight:bold;">COMO PARTICIPAR</p>
<table role="presentation" cellpadding="0" cellspacing="0" border="0">{itens}</table>
<p style="margin:12px 0 0 0; font-family:{SANS}; color:{TXT}; font-size:14px; line-height:22px;">
<strong>Dados de acesso, se pedir:</strong><br />
ID da reunião: 826 4858 9465<br />
Pelo botão do e-mail você entra direto, sem digitar código.</p>
</td></tr></table>
</td></tr>
'''


def montar(e):
    corpo = bloco_texto(e['paras'])
    if e.get('extra') == 'agenda':
        corpo += bloco_agenda()
    if e.get('extra') == 'zoom':
        corpo += bloco_zoom()
    if e.get('botao'):
        corpo += bloco_botao(*e['botao'])
    if e.get('paras2'):
        corpo += bloco_texto(e['paras2'])
    if e.get('botao2'):
        corpo += bloco_botao(*e['botao2'], secundario=True)
    marc = [m for m in ('LINK_DO_ZOOM_AQUI','ID_DA_REUNIAO_AQUI','SENHA_DO_ZOOM_AQUI','LINK_DO_REPLAY_AQUI','LINK_DA_AGENDA_1X1_AQUI') if m in corpo]
    trocar = ' · '.join(marc) if marc else 'nada, pode agendar como está'
    return f'''<!--
=====================================================================
 E-MAIL: {e['arq']}.html
 Série: Workshop Potência Médica 09/12/2026 · Dr. Luis Henrique de Sá Nunes
 ASSUNTO: {e['assunto']}
 PREHEADER: {e['pre']}
 DISPARO: {e['disparo']}
 PÚBLICO: {e['publico']}
 ---------------------------------------------------------------
 TROCAR ANTES DE AGENDAR: {trocar}
 O RD Station coloca o link de descadastro sozinho ao publicar.
=====================================================================
-->
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" lang="pt-BR">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta http-equiv="X-UA-Compatible" content="IE=edge" />
<title>{html.escape(e['assunto'])}</title>
<style type="text/css">
body, table, td, a {{ -webkit-text-size-adjust:100%; -ms-text-size-adjust:100%; }}
table, td {{ mso-table-lspace:0pt; mso-table-rspace:0pt; }}
img {{ border:0; height:auto; line-height:100%; outline:none; text-decoration:none; }}
body {{ margin:0; padding:0; width:100% !important; background-color:#e9e6df; }}
@media screen and (max-width:600px) {{
  .wrap {{ width:100% !important; max-width:100% !important; }}
  .pad {{ padding-left:22px !important; padding-right:22px !important; }}
  .tit {{ font-size:26px !important; line-height:32px !important; }}
  .btn {{ width:100% !important; }}
  .btn a {{ display:block !important; text-align:center !important; padding-left:12px !important; padding-right:12px !important; }}
}}
</style>
</head>
<body style="margin:0; padding:0; background-color:#e9e6df;">
<div style="display:none; font-size:1px; color:#e9e6df; line-height:1px; max-height:0; max-width:0; opacity:0; overflow:hidden; mso-hide:all;">{e['pre']}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#e9e6df;">
<tr><td align="center" style="padding:24px 12px;">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px; max-width:600px; background-color:#ffffff;">

<!-- TOPO -->
<tr><td bgcolor="{NAVY9}" class="pad" style="padding:26px 40px 22px 40px; border-bottom:1px solid {GOLD_D};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td align="left" valign="middle" style="font-family:{SERIF}; color:{GOLD}; font-size:20px; letter-spacing:4px; font-weight:bold;">POTÊNCIA MÉDICA</td>
<td align="right" valign="middle" style="font-family:{SANS}; color:{GOLD_L}; font-size:12px; letter-spacing:1px;">WORKSHOP · 09.12 · 20H</td>
</tr></table>
</td></tr>

<!-- SELO -->
<tr><td align="center" bgcolor="{GOLD}" style="padding:10px 20px; font-family:{SANS}; color:{NAVY9}; font-size:13px; font-weight:bold; letter-spacing:2px;">{e['selo']}</td></tr>

<!-- TÍTULO -->
<tr><td align="center" bgcolor="{NAVY7}" class="pad" style="padding:38px 44px 36px 44px;">
<p class="tit" style="margin:0; font-family:{SERIF}; color:#ffffff; font-size:30px; line-height:38px; font-weight:normal;">{e['titulo']}</p>
</td></tr>

{corpo}
<!-- ASSINATURA -->
<tr><td class="pad" style="padding:0 40px 30px 40px; background-color:#ffffff;">
<p style="margin:0; font-family:{SERIF}; color:{NAVY8}; font-size:17px; font-style:italic;">{ASSINA}</p>
</td></tr>

<!-- RODAPÉ -->
<tr><td align="center" bgcolor="{NAVY9}" class="pad" style="padding:24px 40px; font-family:{SANS}; color:#a0aebb; font-size:12px; line-height:20px;">
Workshop Potência Médica · Dr. Luis Henrique de Sá Nunes<br />
CRM PE 25358 | CRM BA 22602 | RQE 4158
</td></tr>

</table>
</td></tr>
</table>
</body>
</html>
'''


PASTA = {'00': '1-antecipacao', '01': '1-antecipacao', '02': '1-antecipacao', '04': '1-antecipacao', '05': '1-antecipacao', '06': '1-antecipacao', '07': '1-antecipacao', '08': '2-ao-vivo', '09': '3-pos', '10': '3-pos', '11': '3-pos', '03': '1-antecipacao'}
import shutil
shutil.rmtree(OUT, ignore_errors=True)
cards = []
for e in EMAILS:
    e['pasta'] = PASTA[e['arq'][:2]]
    os.makedirs(os.path.join(OUT, e['pasta']), exist_ok=True)
    caminho = os.path.join(OUT, e['pasta'], e['arq'] + '.html')
    with open(caminho, 'w', encoding='utf-8', newline='\n') as f:
        f.write(montar(e))
    cards.append(e)

# página de conferência com todos os e-mails lado a lado
linhas = ''.join(
    f'<tr><td>{e["pasta"]}<br>{e["arq"][:2]}</td><td>{html.escape(e["disparo"])}</td><td>{html.escape(e["publico"])}</td>'
    f'<td><strong>{html.escape(e["assunto"])}</strong><br><span>{html.escape(e["pre"])}</span></td>'
    f'<td><a href="html/{e["pasta"]}/{e["arq"]}.html" target="_blank">abrir</a></td></tr>' for e in cards)
frames = ''.join(f'<h2>{e["pasta"]} / {e["arq"]}</h2><iframe src="html/{e["pasta"]}/{e["arq"]}.html" loading="lazy"></iframe>' for e in cards)
with open(os.path.join(AQUI, 'conferencia.html'), 'w', encoding='utf-8') as f:
    f.write(f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>E-mails Workshop 09/12</title>
<style>body{{font-family:Arial,sans-serif;background:#f4f2ee;color:#1a2d44;margin:0;padding:24px}}table{{border-collapse:collapse;width:100%;background:#fff}}
td,th{{border:1px solid #ddd;padding:8px;font-size:13px;vertical-align:top;text-align:left}}span{{color:#5a6a7a}}
iframe{{width:100%;max-width:640px;height:900px;border:1px solid #ccc;background:#fff;display:block}}h2{{font-size:15px;margin:28px 0 8px}}</style>
<h1>Workshop Potência Médica 09/12 · e-mails pro RD</h1>
<table><tr><th>#</th><th>disparo</th><th>público</th><th>assunto / preheader</th><th></th></tr>{linhas}</table>{frames}</html>''')
print('ok', len(cards), 'e-mails em', OUT)
