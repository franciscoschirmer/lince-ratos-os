# Monta os e-mails 02 a 05 da Black 11.11 da Fazenda do Rosa (rotina de e-mails, nov/2026).
# Saída: um .html por e-mail nesta pasta. Imagens servidas de emails-fazenda.pages.dev/img/.
# Rodar: python montar_emails.py
import pathlib

AQUI = pathlib.Path(__file__).parent
IMG = "https://emails-fazenda.pages.dev/img/"
TOPO = "https://email-editor-production.s3.amazonaws.com/images/110613/Cabec%CC%A7alho%20e%20Rodape%CC%81%20%20%20Fazenda%20do%20Rosa.png"
RODAPE = "https://email-editor-production.s3.amazonaws.com/images/110613/Cabec%CC%A7alho%20e%20Rodape%CC%81%20%20%20Fazenda%20do%20Rosa_1.png"
VIP = "https://chat.whatsapp.com/D8j9DO0qxvd76TyXgfmoAL"
RESERVA = ("https://hbook.hsystem.com.br/booking?companyId=5d8e6719ab41d42ea08e00d4"
           "&utm_source=rdstation&utm_medium=email&utm_campaign=black-2026")
WHATS = "https://wa.me/554899632985?text=Ol%C3%A1!%20Vim%20pelo%20e-mail%20da%20Black%2011.11."

CREME = "#fff6f1"
TEXTO = "#555555"
ESCURO = "#1d1d1b"
VERDE = "#19b713"
CIANO = "#00f5ff"
FONTE = "Verdana, Geneva, sans-serif"
SERIFA = "Georgia, 'Times New Roman', serif"


def p(texto, extra=""):
    return (f'<p style="margin:0 0 16px;font-family:{FONTE};font-size:15px;line-height:150%;'
            f'color:{TEXTO};{extra}">{texto}</p>')


def bloco(conteudo, pad="0 32px", bg=CREME):
    return (f'<tr><td class="px" style="padding:{pad};background-color:{bg};" bgcolor="{bg}">'
            f'{conteudo}</td></tr>')


def imagem(src, alt, largura=605, href=None, pad="0"):
    img = (f'<img src="{src}" alt="{alt}" width="{largura}" '
           f'style="display:block;width:100%;max-width:{largura}px;height:auto;border:0;margin:0 auto;">')
    if href:
        img = f'<a href="{href}" target="_blank">{img}</a>'
    return f'<tr><td align="center" style="padding:{pad};background-color:{CREME};">{img}</td></tr>'


def botao(rotulo, href, cor=VERDE, tamanho="16px"):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:8px auto 24px;">'
            f'<tr><td bgcolor="{cor}" style="border-radius:15px;">'
            f'<a href="{href}" target="_blank" style="display:inline-block;padding:10px 28px;font-family:{FONTE};'
            f'font-size:{tamanho};font-weight:700;letter-spacing:1px;line-height:180%;color:#ffffff;'
            f'text-decoration:none;border-radius:15px;">{rotulo}</a></td></tr></table>')


def titulo_serifa(texto, cor=ESCURO, tam="24px", align="left"):
    return (f'<p style="margin:0 0 10px;font-family:{SERIFA};font-style:italic;font-size:{tam};'
            f'line-height:125%;color:{cor};text-align:{align};">{texto}</p>')


def ola():
    return (f'<h1 style="margin:0 0 16px;font-family:{FONTE};font-size:23px;font-weight:700;'
            f'line-height:120%;color:{TEXTO};">Olá, *|PRIMEIRO_NOME|*!</h1>')


def assinatura(despedida=None, abertura="Com carinho,", emoji=""):
    return ((p(despedida) if despedida else "") +
            p(f"{abertura}<br><strong>Equipe Fazenda do Rosa</strong> {emoji}", "margin-bottom:6px;") +
            p("<em>Praia do Rosa, Imbituba/SC · Desde 1985</em>", "font-size:13px;"))


def rodape():
    return (imagem(RODAPE, "Fazenda do Rosa no Instagram", href="https://www.instagram.com/fazendadorosa/") +
            bloco(f'<p style="margin:0;font-family:{FONTE};font-size:12px;line-height:150%;color:{TEXTO};text-align:center;">'
                  'Enviado por <strong>Fazenda do Rosa</strong><br>'
                  'Estrada Geral da Praia do Rosa s/n · Imbituba · Santa Catarina · Brasil<br>'
                  '48 3355-7272 e 48 99632-985<br>'
                  'Caso não queira mais receber estes e-mails, '
                  f'<a href="*||UNSUBSCRIBE_LINK||*" target="_blank" style="color:{TEXTO};text-decoration:underline;">cancele sua inscrição</a>.</p>',
                  pad="12px 24px 40px"))


def pagina(titulo, preview, linhas):
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="x-apple-disable-message-reformatting">
<title>{titulo}</title>
<style>
  body {{ margin:0; padding:0; }}
  @media only screen and (max-width:620px) {{
    .wrap {{ width:100% !important; }}
    .px {{ padding-left:20px !important; padding-right:20px !important; }}
    .col {{ display:block !important; width:100% !important; padding:0 0 16px 0 !important; }}
    .num {{ font-size:40px !important; }}
  }}
</style>
</head>
<body style="margin:0;padding:0;background-color:#ffffff;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent;">{preview}&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff">
<tr><td align="center">
<table role="presentation" class="wrap" width="605" cellpadding="0" cellspacing="0" border="0" style="width:605px;max-width:100%;background-color:{CREME};">
{imagem(TOPO, "Fazenda do Rosa", pad="0")}
<tr><td style="height:32px;line-height:32px;font-size:1px;background-color:{CREME};">&nbsp;</td></tr>
{"".join(linhas)}
{rodape()}
</table>
</td></tr>
</table>
</body>
</html>
'''


# ---------- E-MAIL 02 · Um Rosa para cada época (cards de estação) ----------
def cartao_estacao(img, alt, rotulo, titulo, texto):
    return bloco(
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="background-color:#ffffff;border-radius:12px;margin:0 0 20px;">'
        f'<tr><td style="padding:0;"><img src="{IMG}{img}" alt="{alt}" width="541" '
        f'style="display:block;width:100%;height:auto;border:0;border-radius:12px 12px 0 0;"></td></tr>'
        f'<tr><td style="padding:18px 22px 6px;">'
        f'<p style="margin:0 0 4px;font-family:{FONTE};font-size:11px;font-weight:700;letter-spacing:2px;color:#8a8a8a;">{rotulo}</p>'
        f'{titulo_serifa(titulo, tam="21px")}{p(texto)}</td></tr></table>')


def email02():
    inverno = bloco(
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="background-color:{ESCURO};border-radius:12px;margin:0 0 20px;"><tr>'
        f'<td class="col" width="45%" valign="middle" style="padding:0;">'
        f'<img src="{IMG}e02-inverno-baleia.gif" alt="Baleia-franca nadando em frente à Praia do Rosa" width="244" '
        f'style="display:block;width:100%;height:auto;border:0;border-radius:12px 0 0 12px;"></td>'
        f'<td class="col" valign="middle" style="padding:20px 22px;">'
        f'<p style="margin:0 0 4px;font-family:{FONTE};font-size:11px;font-weight:700;letter-spacing:2px;color:{CIANO};">INVERNO</p>'
        f'{titulo_serifa("A temporada das baleias", cor="#ffffff", tam="21px")}'
        f'<p style="margin:0;font-family:{FONTE};font-size:15px;line-height:150%;color:#e8e8e8;">'
        'E tem quem ame o inverno, quando as baleias-francas começam a aparecer na costa e cada visita à janela pode trazer uma surpresa. 🐋</p>'
        '</td></tr></table>')
    linhas = [
        bloco(ola() +
              p("Tem gente que espera o ano inteiro pelo verão no Rosa.", "margin-bottom:24px;")),
        cartao_estacao("e02-verao.jpg", "Mar azul e restinga na Praia do Rosa", "VERÃO", "Dias longos e mergulhos no mar",
                       "Pelos dias longos, pelos mergulhos no mar e por aquela sensação boa de voltar para a cabana "
                       "depois de passar a tarde na praia."),
        cartao_estacao("e02-outono.jpg", "Cavalgada na areia da Praia do Rosa no fim de tarde", "OUTONO",
                       "Quando o movimento diminui",
                       "Outras pessoas preferem quando o movimento diminui. O outono chegando, o café da manhã mais "
                       "demorado, as caminhadas pela areia quase vazia."),
        inverno,
        bloco(
            p("A Fazenda tem um jeito diferente de receber a gente em cada época do ano.", "margin-top:8px;") +
            p("E nesta Black, queremos que você possa escolher a sua favorita.") +
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="border:2px dashed {ESCURO};border-radius:12px;margin:8px 0 24px;"><tr><td align="center" style="padding:22px 20px;">'
            f'<p style="margin:0 0 6px;font-family:{FONTE};font-size:12px;font-weight:700;letter-spacing:3px;color:{ESCURO};">NO DIA 11/11</p>'
            f'<p class="num" style="margin:0 0 6px;font-family:{FONTE};font-size:44px;font-weight:700;line-height:110%;color:{ESCURO};">'
            f'até <span style="background-color:{CIANO};padding:0 6px;">50% OFF</span></p>'
            f'<p style="margin:0;font-family:{FONTE};font-size:14px;line-height:150%;color:{TEXTO};">'
            'em hospedagens selecionadas, com oportunidades para o verão e para diferentes meses de 2027</p>'
            '</td></tr></table>' +
            p("<strong>Já sabe quando gostaria de vir?</strong>") +
            p("Entre no nosso grupo VIP para acompanhar a abertura e as novidades da campanha.") +
            botao("ENTRAR NO GRUPO VIP", VIP) +
            assinatura(emoji="🌊")),
    ]
    return pagina("Qual versão do Rosa você quer viver em 2027?",
                  "Dias de verão, manhãs tranquilas ou a temporada das baleias?", linhas)


# ---------- E-MAIL 03 · Revelação das condições (faixa preta + cupons) ----------
def cupom(emoji, pct, titulo, regra):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background-color:#ffffff;border:2px dashed {ESCURO};border-radius:12px;margin:0 0 14px;"><tr>'
            f'<td class="col" width="150" align="center" valign="middle" style="padding:18px 10px;background-color:{ESCURO};border-radius:10px 0 0 10px;">'
            f'<p class="num" style="margin:0;font-family:{FONTE};font-size:42px;font-weight:700;line-height:100%;color:{CIANO};">{pct}</p>'
            f'<p style="margin:4px 0 0;font-family:{FONTE};font-size:13px;font-weight:700;letter-spacing:3px;color:#ffffff;">OFF</p></td>'
            f'<td class="col" valign="middle" style="padding:16px 20px;">'
            f'<p style="margin:0 0 6px;font-family:{FONTE};font-size:16px;font-weight:700;line-height:130%;color:{ESCURO};">{emoji} {titulo}</p>'
            f'<p style="margin:0;font-family:{FONTE};font-size:13px;line-height:150%;color:{TEXTO};">{regra}</p></td></tr></table>')


def ofertas_cupom():
    return (cupom("🌊", "50%", "Abril a setembro de 2027",
                  "Para hospedagens a partir de 2 diárias, exceto nos feriados prolongados de Corpus Christi "
                  "(27 a 30/05) e 7 de Setembro (04 a 07/09).") +
            cupom("☀️", "30%", "Verão e alta temporada",
                  "Em cabanas selecionadas, respeitando o mínimo de diárias de cada período.") +
            cupom("🤍", "30%", "Réveillon", "Nas unidades remanescentes de Eco Suíte e Praia 1."))


def email03():
    faixa = (f'<tr><td align="center" bgcolor="{ESCURO}" style="background-color:{ESCURO};padding:30px 24px;">'
             f'<p style="margin:0 0 4px;font-family:{FONTE};font-size:12px;font-weight:700;letter-spacing:4px;color:{CIANO};">É AMANHÃ</p>'
             f'<p style="margin:0;font-family:{FONTE};font-size:52px;font-weight:700;line-height:110%;color:#ffffff;">BLACK 11.11</p>'
             f'<p style="margin:6px 0 0;font-family:{SERIFA};font-style:italic;font-size:20px;color:#ffffff;">da Fazenda do Rosa</p>'
             f'</td></tr><tr><td style="height:32px;line-height:32px;font-size:1px;background-color:{CREME};">&nbsp;</td></tr>')
    linhas = [
        faixa,
        bloco(ola() +
              p("<strong>Amanhã começa a Black 11.11 da Fazenda do Rosa!</strong> 🖤") +
              p("E como a gente prometeu, chegou a hora de contar o que preparamos para quem está planejando "
                "os próximos dias por aqui.", "margin-bottom:24px;") +
              ofertas_cupom()),
        bloco(p("Tem oportunidade para quem quer aproveitar o verão, para quem sonha em passar a virada de ano "
                "perto do mar e para quem prefere planejar uma viagem com calma em 2027.", "margin-top:10px;"),
              ),
        imagem(IMG + "e03-cabanas.jpg", "Cabanas da Fazenda do Rosa vistas de cima", pad="0 32px 24px"),
        bloco(
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background-color:#ffffff;border-left:4px solid {CIANO};margin:0 0 20px;"><tr><td style="padding:16px 18px;">'
            f'<p style="margin:0;font-family:{FONTE};font-size:15px;line-height:150%;color:{TEXTO};">'
            '<strong>Amanhã, 11/11</strong>, os descontos estarão disponíveis no site, nas datas e acomodações participantes.<br><br>'
            '<strong>Nossa dica?</strong> Já escolha com quem você gostaria de vir e quais datas funcionam melhor.</p>'
            '</td></tr></table>' +
            p("E fique pertinho da gente no grupo VIP para acompanhar a abertura!") +
            botao("ENTRAR NO GRUPO VIP", VIP) +
            assinatura("Até amanhã! 🌊")),
    ]
    return pagina("É amanhã! Veja os descontos da Black 11.11",
                  "Até 50% OFF em 2027 e condições especiais para verão e Réveillon.", linhas)


# ---------- E-MAIL 04 · Abertura oficial (vídeo + painel de ofertas) ----------
def linha_oferta(emoji, pct, titulo, regra, ultima=False):
    borda = "" if ultima else "border-bottom:1px solid #3a3a38;"
    return (f'<tr><td style="padding:18px 0;{borda}"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td width="120" valign="top" style="font-family:{FONTE};font-size:34px;font-weight:700;line-height:100%;color:{CIANO};">{pct}</td>'
            f'<td valign="top"><p style="margin:0 0 4px;font-family:{FONTE};font-size:16px;font-weight:700;color:#ffffff;">{emoji} {titulo}</p>'
            f'<p style="margin:0;font-family:{FONTE};font-size:13px;line-height:150%;color:#d6d6d6;">{regra}</p></td>'
            '</tr></table></td></tr>')


def email04():
    video = (f'<tr><td align="center" style="padding:0 32px 8px;background-color:{CREME};">'
             f'<a href="{RESERVA}" target="_blank"><img src="{IMG}e04-reel-black.gif" alt="Black 11.11: 50% OFF na Fazenda do Rosa" '
             f'width="320" style="display:block;width:320px;max-width:100%;height:auto;border:0;border-radius:14px;margin:0 auto;"></a>'
             f'<p style="margin:10px 0 24px;font-family:{FONTE};font-size:12px;letter-spacing:2px;color:#8a8a8a;">'
             'A BLACK 11.11 ESTÁ NO AR</p></td></tr>')
    painel = bloco(
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="background-color:{ESCURO};border-radius:14px;margin:4px 0 24px;"><tr><td style="padding:10px 24px;">'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
        f'<tr><td style="padding:16px 0 6px;"><p style="margin:0;font-family:{FONTE};font-size:12px;font-weight:700;letter-spacing:3px;color:#ffffff;">CONFIRA AS OPORTUNIDADES</p></td></tr>'
        + linha_oferta("🐋", "50%", "Abril a setembro de 2027",
                       "Hospedagens a partir de 2 diárias, exceto nos feriados prolongados de Corpus Christi (27 a 30/05) "
                       "e 7 de Setembro (04 a 07/09).")
        + linha_oferta("☀️", "30%", "Verão e alta temporada",
                       "Em cabanas selecionadas, conforme o mínimo de diárias de cada período.")
        + linha_oferta("🌊", "30%", "Réveillon", "Nas unidades remanescentes de Eco Suíte e Praia 1.", ultima=True)
        + '</table></td></tr></table>')
    linhas = [
        video,
        bloco(ola() +
              p("<strong>Chegou o dia! A Black 11.11 da Fazenda do Rosa está oficialmente no ar!</strong> 🖤🌊") +
              p("A partir de agora, você já pode escolher a próxima data para voltar ao Rosa e aproveitar "
                f'<span style="background-color:{CIANO};"><strong>até 50% OFF em hospedagens selecionadas</strong></span>.')),
        painel,
        bloco(p("Pode ser aquela viagem a dois, alguns dias com a família ou a oportunidade de reunir quem você ama "
                "pertinho do mar.") +
              p("<strong>Agora é só escolher a sua data e conferir as acomodações disponíveis!</strong>") +
              botao("APROVEITAR A BLACK 11.11", RESERVA, tamanho="17px") +
              p("Descontos válidos para datas e acomodações participantes, conforme disponibilidade e condições "
                "de cada período.", "font-size:12px;color:#8a8a8a;text-align:center;") +
              p(f'Ficou com alguma dúvida? <a href="{WHATS}" target="_blank" style="color:{VERDE};font-weight:700;">'
                'Fale com a gente no WhatsApp</a>.', "font-size:13px;text-align:center;margin-bottom:28px;") +
              assinatura("Esperamos você por aqui! 🤍")),
    ]
    return pagina("LIBEROU! Até 50% OFF na Black da Fazenda",
                  "A Black 11.11 está no ar. Escolha sua cabana e garanta sua próxima viagem.", linhas)


# ---------- E-MAIL 05 · Reforço (foto em movimento + resumo em 3 colunas) ----------
def coluna_resumo(pct, texto):
    return (f'<td class="col" width="33%" align="center" valign="top" style="padding:0 5px;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="background-color:#ffffff;border-radius:12px;"><tr><td align="center" style="padding:16px 8px;">'
            f'<p style="margin:0;font-family:{FONTE};font-size:30px;font-weight:700;line-height:110%;color:{ESCURO};">{pct}</p>'
            f'<p style="margin:2px 0 8px;font-family:{FONTE};font-size:11px;font-weight:700;letter-spacing:2px;color:{ESCURO};">OFF</p>'
            f'<p style="margin:0;font-family:{FONTE};font-size:13px;line-height:140%;color:{TEXTO};">{texto}</p>'
            '</td></tr></table></td>')


def email05():
    linhas = [
        bloco(ola() +
              p("A gente sabe como é: o dia passa, as mensagens chegam, o trabalho chama e aquela viagem que você "
                "queria planejar acaba ficando para depois.") +
              p("Então estamos passando para deixar um lembrete. 🤍", "margin-bottom:24px;")),
        imagem(IMG + "e05-praia.gif", "Caminhada à beira-mar na Praia do Rosa", pad="0 32px 0"),
        bloco(f'<p style="margin:10px 0 28px;font-family:{SERIFA};font-style:italic;font-size:17px;line-height:140%;'
              f'color:{TEXTO};text-align:center;">O café da manhã olhando para o mar, a caminhada pela praia<br>'
              'e o tempo para aproveitar quem vai estar com você.</p>'),
        bloco(p(f'<strong>A Black 11.11 da Fazenda do Rosa já está no ar, com descontos de '
                f'<span style="background-color:{CIANO};">até 50% OFF</span>!</strong>')),
        bloco(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:4px 0 24px;"><tr>'
              + coluna_resumo("50%", "Hospedagens selecionadas de abril a setembro de 2027")
              + coluna_resumo("30%", "Cabanas participantes do verão e da alta temporada")
              + coluna_resumo("30%", "Unidades remanescentes do Réveillon")
              + '</tr></table>', pad="0 27px"),
        bloco(p("<strong>Já pensou em começar o próximo ano sabendo que aqueles dias no Rosa estão garantidos?</strong>") +
              p("Vale conferir as datas disponíveis e escolher a sua próxima estadia.") +
              botao("CONFERIR DESCONTOS DA BLACK", RESERVA) +
              p("Condições sujeitas à disponibilidade, aos períodos participantes e às regras de cada acomodação.",
                "font-size:12px;color:#8a8a8a;text-align:center;margin-bottom:28px;") +
              assinatura(abertura="Com carinho e até breve nas areias do Rosa,", emoji="🌊")),
    ]
    return pagina("Ainda não escolheu sua próxima data no Rosa?",
                  "Os descontos da Black 11.11 já estão disponíveis no site.", linhas)


for nome, fn in [("email-02-um-rosa-para-cada-epoca", email02),
                 ("email-03-e-amanha-descontos", email03),
                 ("email-04-liberou-black-no-ar", email04),
                 ("email-05-reforco-conversao", email05)]:
    (AQUI / f"{nome}.html").write_text(fn(), encoding="utf-8")
    print("ok", nome)
