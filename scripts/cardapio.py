"""Gera o index.html do cardápio a partir dos dados abaixo.

Para mudar preço, sabor ou descrição: edite DADOS e rode
    python3 scripts/cardapio.py
O index.html é sobrescrito. Não é preciso instalar nada.

Na descrição, "*" depois de uma palavra vira o asterisco do
requeijão da casa (a legenda aparece no fim de cada seção que usa).
"""
import html
import json
import os
import re
import unicodedata

VALIDO = "Cardápio válido a partir de janeiro de 2027."
REQUEIJAO = "Requeijão da casa."

# (número, nome, descrição, broto, grande, nova)
DADOS = [
    ("queijos", "Queijos", [
        ("01", "Mussarela", "Mussarela, tomate e azeitonas", 52, 65),
        ("03", "2 Queijos", "Mussarela, catupiry e tomate", 58, 73),
        ("04", "3 Queijos", "Mussarela, catupiry e provolone", 63, 77),
        ("05", "Champignon", "Champignon, mussarela e requeijão*", 58, 73),
        ("06", "4 Queijos", "Mussarela, catupiry, parmesão e provolone", 75, 89),
        ("07", "Marguerita", "Mussarela, parmesão, manjericão e tomate", 58, 73),
        ("08", "Bacon", "Mussarela, bacon e tomate", 55, 69),
        ("09", "Alho", "Mussarela, tomate e alho torrado", 52, 65),
        ("10", "Milho Verde", "Milho verde e mussarela", 52, 65),
        ("11", "Napolitana", "Mussarela, parmesão e tomate", 58, 73),
        ("12", "Americana", "Mussarela, ovos, ervilha e bacon", 55, 69),
    ]),
    ("calabresa", "Calabresa", [
        ("13", "Calabresa", "Calabresa e cebola", 52, 65),
        ("14", "Catubresa", "Calabresa com catupiry", 58, 73),
        ("15", "Baiana", "Calabresa moída, ovos, cebola e pimenta", 52, 65),
        ("16", "Toscana", "Calabresa fatiada, cebola, mussarela e bacon", 58, 73),
        ("17", "Mexicana", "Calabresa, cebola, bacon e pimenta", 52, 65),
        ("18", "Calabresa Especial", "Calabresa fatiada e mussarela", 55, 69),
        ("02", "Calagrete", "Calabresa moída, tomate e cebola picados e requeijão*", 55, 69, True),
    ]),
    ("presunto", "Presunto", [
        ("19", "Portuguesa", "Presunto, ovos, cebola e mussarela", 58, 73),
        ("20", "Francesa", "Presunto, ovos, milho e requeijão*", 58, 73),
        ("21", "Bauru", "Presunto, mussarela e tomate", 55, 69),
    ]),
    ("frango", "Frango", [
        ("22", "Caipira", "Frango, milho, catupiry e bacon", 58, 73),
        ("23", "Carijó", "Frango, ovos, palmito, mussarela e bacon", 58, 73),
        ("24", "Frangaço", "Frango, palmito, tomate seco e mussarela", 58, 73),
        ("25", "Francher", "Frango e cheddar", 55, 69),
        ("26", "Franpiry", "Frango e catupiry", 55, 69),
        ("27", "Oba Oba", "Frango, mussarela e bacon", 58, 73),
        ("32", "Franqueijão", "Frango e requeijão*", 52, 65, True),
    ]),
    ("vegetarianas", "Vegetarianas", [
        ("28", "Palmito", "Palmito e mussarela", 55, 69),
        ("29", "Escarola", "Escarola, mussarela, parmesão e alho frito", 58, 73),
        ("30", "Brócolis", "Brócolis, mussarela e cream cheese", 58, 73),
        ("31", "Rúcula", "Mussarela de búfala, tomate seco e rúcula", 58, 73),
        ("33", "Abobrinha", "Abobrinha, mussarela e parmesão", 55, 69),
        ("34", "Berinjela", "Mussarela, berinjela e parmesão", 55, 69),
        ("49", "Delicata", "Milho, palmito, tomate cereja e mussarela", 55, 69, True),
    ]),
    ("lombo", "Lombo", [
        ("35", "Lombinho", "Lombo, mussarela e tomate", 55, 69),
        ("36", "Nova Milão", "Lombo, palmito e requeijão*", 55, 69),
    ]),
    ("atum", "Atum", [
        ("37", "Atum Especial", "Atum, mussarela e cebola", 63, 77),
        ("38", "Atum à Moda", "Atum, palmito, mussarela e bacon", 75, 89),
        ("39", "Atumpiry", "Atum e catupiry", 63, 77),
        ("40", "Atum", "Atum, cebola e tomate", 58, 73),
    ]),
    ("especiais", "Especiais", [
        ("41", "Nordestina", "Carne seca temperada com cebola e pimentão cores, palmito, pimentão, mussarela ou catupiry", 79, 95),
        ("42", "Peperoni", "Peperoni e mussarela", 63, 77),
        ("43", "Peito de Peru", "Peito de peru e cream cheese", 58, 73),
        ("44", "Peito de Peru à Moda", "Peito de peru, cream cheese, tomate cereja e manjericão", 63, 77),
        ("45", "Maluca", "Mussarela, calabresa, presunto, frango e requeijão*", 63, 77),
        ("46", "Carne Seca", "Carne seca temperada com cebola e pimentão cores, palmito e cebola", 75, 89),
        ("47", "Sabor Tarento", "Mussarela de búfala, tomate seco, parmesão e bacon", 63, 77),
        ("48", "Brócolis com Bacon", "Brócolis, bacon e mussarela", 55, 69, True),
        ("50", "Portuguesa Carioca", "Calabresa, mussarela, ovos, tomate, pimentão e cebola", 63, 77),
        ("51", "Nova Tarento Especial", "Frango ao creme de milho, mussarela e requeijão*", 63, 77),
        ("52", "Monza", "Peito de peru, bacon fatiado, tomate, mussarela e parmesão", 63, 77),
    ]),
    ("doces", "Doces", [
        ("53", "Banana", "Doce de leite, rodelas de banana com canela e açúcar", 52, 65),
        ("54", "Romeu e Julieta", "Goiabada e mussarela", 52, 65),
        ("55", "Sensação", "Chocolate e morango", 52, 65),
        ("56", "Brigadeiro", "Chocolate, granulado e cereja", 52, 65),
        ("57", "M&M's", "Chocolate e confeito de chocolate M&M's", 55, 69),
        ("58", "Dois Amores", "Chocolate ao leite e chocolate branco", 52, 65),
        ("59", "Nutella", "Nutella, morango e Leite Ninho", 75, 89),
        ("60", "Banana Nevada Especial", "Banana, chocolate branco gratinado e um toque de açúcar", 58, 73),
        ("61", "Merengue Tarento", "Chocolate branco, morango e suspiro", 58, 73, True),
    ]),
]

# Promoção da semana (página promocoes.html). Cada item: (nome, descrição, sabores do cardápio).
# O preço "de" é o da grande mais cara entre os sabores (regra do meio a meio).
PROMO_PRECO = "59,99"
PROMO_DIAS = [2, 3, 4]  # 0 = domingo
PROMO_ITENS = [
    ("Calabresa", "Calabresa e cebola", ["Calabresa"]),
    ("Meia calabresa e meia mussarela", "Metade calabresa e cebola, metade mussarela, tomate e azeitonas", ["Calabresa", "Mussarela"]),
    ("Franqueijão", "Frango e requeijão da casa", ["Franqueijão"]),
]
PROMO_REGRAS = [
    "Válida de terça a quinta-feira, só para pizza grande.",
    "Não acumulativa com outras promoções.",
]

NOTAS = {
    "doces": "Todas as pizzas doces são servidas frias.",
}

BORDAS = [
    ("Catupiry Original ou cream cheese", 18),
    ("Requeijão* e cheddar", 16),
    ("Mussarela", 22),
    ("Chocolate (exclusivo para pizzas doces)", 22),
]

# dia da semana (0 = domingo) -> (abre, fecha) em horas; None = fechado
HORARIO = {0: (18, 23), 1: None, 2: (18, 23), 3: (18, 23), 4: (18, 23), 5: (18, 24), 6: (18, 24)}
DIAS = ["Domingo", "Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado"]

MARCA_ATUAL = """    <div class="marca">
      <img class="escudo e" src="./assets/escudo.webp" width="440" height="585" alt="O sabor Tarento">
      <div class="pizza e" style="--d:250">
        <img src="./assets/pizza.webp" width="560" height="401" alt="Pizza">
        <svg class="fumaca" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          <path d="M14 98 C8 86 20 76 14 64 S20 44 14 32"/>
          <path d="M32 92 C26 80 38 70 32 58 S38 38 32 24"/>
          <path d="M50 70 C44 58 56 48 50 36 S56 16 50 4"/>
          <path d="M68 92 C62 80 74 70 68 58 S74 38 68 24"/>
          <path d="M86 98 C80 86 92 76 86 64 S92 44 86 32"/>
        </svg>
      </div>
    </div>
"""

# Logo novo (teste): redesenhado em SVG a partir do guia de estilo de 2026.
ESCUDO = "M150 14C196 14 240 22 278 38C282 120 276 196 246 246C222 286 188 310 150 324C112 310 78 286 54 246C24 196 18 120 22 38C60 22 104 14 150 14Z"
MARCA_NOVA = f"""    <div class="marca logo-novo">
      <svg class="escudo-novo e" viewBox="0 0 300 336" role="img" aria-label="O sabor Tarento">
        <defs>
          <clipPath id="esc-in"><path d="{ESCUDO}" transform="translate(150 172) scale(.92) translate(-150 -172)"/></clipPath>
          <path id="arco-sabor" d="M70 84Q150 50 230 84"/>
        </defs>
        <path d="{ESCUDO}" fill="#D4AF37"/>
        <g clip-path="url(#esc-in)">
          <rect x="0" y="0" width="112" height="340" fill="#008C45"/>
          <rect x="112" y="0" width="76" height="340" fill="#FFFFFF"/>
          <rect x="188" y="0" width="112" height="340" fill="#CD212A"/>
        </g>
        <path d="{ESCUDO}" transform="translate(150 172) scale(.84) translate(-150 -172)" fill="none" stroke="#fff" stroke-width="3.5"/>
        <path d="M46 60Q150 20 254 60L246 100Q150 64 54 100Z" fill="#0B5A33" stroke="#D4AF37" stroke-width="4" stroke-linejoin="round"/>
        <text font-family="Montserrat,sans-serif" font-weight="800" font-size="25" letter-spacing="2.5" fill="#F5F2EA">
          <textPath href="#arco-sabor" startOffset="50%" text-anchor="middle">O SABOR</textPath>
        </text>
        <g class="vapor" fill="none" stroke="#1A1D20" stroke-width="5.5" stroke-linecap="round">
          <path d="M131 150c-9-8 7-13 0-22s7-13 0-21"/>
          <path d="M150 146c-9-8 7-13 0-22s7-13 0-21"/>
          <path d="M169 150c-9-8 7-13 0-22s7-13 0-21"/>
        </g>
        <path d="M94 170L150 292L206 170Q150 150 94 170Z" fill="#fff" stroke="#1A1D20" stroke-width="10" stroke-linejoin="round"/>
        <path d="M92 168Q150 146 208 168" fill="none" stroke="#1A1D20" stroke-width="16" stroke-linecap="round"/>
        <g fill="#1A1D20">
          <circle cx="128" cy="196" r="11"/><circle cx="170" cy="194" r="13"/><circle cx="151" cy="224" r="7"/>
          <circle cx="134" cy="240" r="7"/><circle cx="166" cy="248" r="8"/><circle cx="150" cy="270" r="4.5"/>
        </g>
      </svg>
      <p class="nome-novo e" style="--d:250">TARENTO</p>
      <div class="pizza e" style="--d:400">
        <img src="./assets/pizza.webp" width="560" height="401" alt="Pizza">
        <svg class="fumaca" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          <path d="M14 98 C8 86 20 76 14 64 S20 44 14 32"/>
          <path d="M32 92 C26 80 38 70 32 58 S38 38 32 24"/>
          <path d="M50 70 C44 58 56 48 50 36 S56 16 50 4"/>
          <path d="M68 92 C62 80 74 70 68 58 S74 38 68 24"/>
          <path d="M86 98 C80 86 92 76 86 64 S92 44 86 32"/>
        </svg>
      </div>
    </div>
"""

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)


def esc(t):
    return html.escape(t, quote=True)


def desc_html(t):
    return re.sub(r"\*", '<sup class="ast">*</sup>', esc(t))


def busca(*partes):
    t = " ".join(partes).lower().replace("*", "")
    t = unicodedata.normalize("NFD", t)
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def reais(v):
    return f"{v},00"


PAINEIS = [
    (["queijos", "calabresa", "presunto", "frango"],
     ["Todas as pizzas acompanham orégano, molho de tomate fresco e azeitona, exceto as pizzas doces."],
     ["Taxa de entrega dentro do condomínio de R$ 2,00."]),
    (["vegetarianas", "lombo", "atum", "especiais"],
     ["Para pizzas meio a meio será considerado", "o valor da maior para precificação."],
     []),
    (["doces"], None, None),
]


def item_html(i, it):
    num, nome, desc, broto, grande = it[:5]
    nova = len(it) > 5 and it[5]
    tag = ' <span class="nova">Nova</span>' if nova else ""
    return f"""          <li class="item rv{" tem-nova" if nova else ""}" id="sabor-{num}" data-busca="{esc(busca(nome, desc))}">
            <b class="nome"><span class="nm">{esc(nome)}{tag}</span></b><span class="desc"><span class="tr"> – </span>{desc_html(desc)}</span><i class="pt"></i><span class="p b"><span class="rs">R$</span>{broto}<span class="cent">,00</span></span><i class="pt c"></i><span class="p g"><span class="rs">R$</span>{grande}<span class="cent">,00</span></span>
          </li>"""


def secao_html(sid, titulo, itens, primeira):
    linhas = "\n".join(item_html(i, it) for i, it in enumerate(itens))
    nota = ""
    if sid in NOTAS:
        nota = f'\n        <p class="obs rv">*{esc(NOTAS[sid])}</p>'
    titulo_html = ("*" if sid == "doces" else "") + esc(titulo)
    return f"""      <section class="secao" id="{sid}" aria-labelledby="t-{sid}">
        <header class="cab rv"><h2 id="t-{sid}">{titulo_html}</h2><div class="cols" aria-hidden="true"><span>Brotinho</span><span>Grande</span></div></header>
        <ul class="lista">
{linhas}
        </ul>{nota}
      </section>"""


def painel_html(n, ids, faixa, faixa_dk):
    secs = {s[0]: s for s in DADOS}
    corpo = "\n".join(secao_html(*secs[i], k == 0) for k, i in enumerate(ids))
    usa_req = any("*" in it[2] for i in ids for it in secs[i][2])
    req = f'\n      <p class="obs rv"><sup class="ast">*</sup>{esc(REQUEIJAO).upper()}</p>' if usa_req else ""
    if faixa is None:
        return corpo + req
    linhas = "".join(f"<span>{esc(t)}</span>" for t in faixa)
    dk = "".join(f'<span class="dk">{esc(t)}</span>' for t in faixa_dk)
    return f"""    <article class="painel" id="painel{n}">
      <div class="moldura" aria-hidden="true"><span class="canto a"></span><span class="canto b"></span><span class="canto c"></span><span class="canto d"></span></div>
      <div class="fita"><span>Pizzas</span></div>
{corpo}{req}
      <div class="faixa-lj rv">{linhas}{dk}</div>
    </article>"""


def novidades_html():
    """Itens do modal de novidades: todos os sabores marcados como nova."""
    out = []
    for sid, titulo, itens in DADOS:
        for it in itens:
            if len(it) > 5 and it[5]:
                num, nome, desc, broto, grande = it[:5]
                out.append(f"""        <li><a href="#sabor-{num}" data-sabor="sabor-{num}"><span class="nv-txt"><b>{esc(nome)}</b><small>{esc(desc.replace("*", ""))}</small></span><span class="nv-p"><span class="rs">R$</span>{grande}<small>grande</small></span></a></li>""")
    return "\n".join(out)


def doces_html():
    ids, _, _ = PAINEIS[2]
    secs = {s[0]: s for s in DADOS}
    return "\n".join(secao_html(*secs[i], True) for i in ids)


def bordas_html():
    partes = []
    for n, v in BORDAS:
        partes.append(f'{desc_html(n)}: <span class="nw">R${reais(v)}</span>')
    return "".join(f"<span>{x}</span>" for x in partes)


def horario_html():
    return ("<span>• Terça a quinta-feira: das 18h às 23h • Sexta e sábado: das 18h às 00h</span>"
            "<span>• Domingo: das 18h às 23h •</span>")


def chips_html():
    out = [f'<a href="#{sid}" data-alvo="{sid}">{esc(t)}</a>' for sid, t, _ in DADOS]
    out.append('<a href="#bordas" data-alvo="bordas">Bordas</a>')
    return "\n        ".join(out)


def jsonld():
    dias_en = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    horas = []
    for d, h in HORARIO.items():
        if h:
            horas.append({
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": dias_en[d],
                "opens": f"{h[0]:02d}:00",
                "closes": "23:59" if h[1] == 24 else f"{h[1]:02d}:00",
            })
    sec = []
    for sid, titulo, itens in DADOS:
        sec.append({
            "@type": "MenuSection",
            "name": titulo,
            "hasMenuItem": [{
                "@type": "MenuItem",
                "name": it[1],
                "description": it[2].replace("*", ""),
                "offers": [
                    {"@type": "Offer", "name": "Broto", "price": f"{it[3]}.00", "priceCurrency": "BRL"},
                    {"@type": "Offer", "name": "Grande", "price": f"{it[4]}.00", "priceCurrency": "BRL"},
                ],
            } for it in itens],
        })
    d = {
        "@context": "https://schema.org",
        "@type": "Restaurant",
        "name": "Tarento Pizzaria",
        "servesCuisine": "Pizza",
        "telephone": "+55 11 3591-0133",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Condomínio São Cristóvão",
            "addressLocality": "Osasco",
            "addressRegion": "SP",
            "addressCountry": "BR",
        },
        "openingHoursSpecification": horas,
        "hasMenu": {"@type": "Menu", "name": "Cardápio 2027", "hasMenuSection": sec},
    }
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


def promo_html():
    grande = {it[1]: it[4] for _, _, itens in DADOS for it in itens}
    nova = {it[1] for _, _, itens in DADOS for it in itens if len(it) > 5 and it[5]}
    lis = []
    for nome, desc, sabores in PROMO_ITENS:
        de = max(grande[x] for x in sabores)
        tag = ' <span class="nova">Nova</span>' if sabores == [nome] and nome in nova else ""
        lis.append(f"""          <li><span class="txt"><b>{esc(nome)}{tag}</b><small>{esc(desc)}</small></span><span class="vl"><span class="de">de R$ {reais(de)}</span><span class="por"><span class="rs">R$</span>{PROMO_PRECO}</span></span></li>""")
    dias = "".join(f'<span data-dia="{d}">{DIAS[d][:3]}</span>' for d in PROMO_DIAS)
    regras = "".join(f"<li>{esc(r)}</li>" for r in PROMO_REGRAS)
    return f"""  <nav class="topo-promo" aria-label="Navegação">
    <div class="in">
    <a class="voltar" href="./"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 6-6 6 6 6"/></svg>Cardápio</a>
    <img src="./assets/escudo.webp" width="440" height="585" alt="O sabor Tarento">
    </div>
  </nav>
  <main>
    <article class="painel">
      <div class="moldura" aria-hidden="true"><span class="canto a"></span><span class="canto b"></span><span class="canto c"></span><span class="canto d"></span></div>
      <div class="fita"><span>Promoção</span></div>
      <div class="promo-cab">
        <h1>Pizza grande</h1>
        <p class="preco"><small>R$</small>{PROMO_PRECO}</p>
        <p class="sub">Escolha um destes sabores</p>
        <div class="dias" id="dias">{dias}</div>
        <p class="status" id="status" aria-live="polite"></p>
      </div>
      <ul class="promo-lista">
{chr(10).join(lis)}
      </ul>
      <ul class="promo-regras">{regras}</ul>
      <div class="faixa-lj"><span>Peça pelo WhatsApp ou pelo Menu Dino</span><span class="dk">Taxa de entrega dentro do condomínio de R$ 2,00.</span></div>
    </article>
  </main>
  <script>
  (function(){{
    var DIAS = {json.dumps(PROMO_DIAS)};
    var nomes = ['domingo','segunda-feira','terça-feira','quarta-feira','quinta-feira','sexta-feira','sábado'];
    var hoje;
    try {{ hoje = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(new Intl.DateTimeFormat('en-US', {{weekday: 'short', timeZone: 'America/Sao_Paulo'}}).format(new Date())); }}
    catch (e) {{ hoje = new Date().getDay(); }}
    document.querySelectorAll('#dias span').forEach(function(s){{ if (+s.dataset.dia === hoje) s.classList.add('hoje'); }});
    var st = document.getElementById('status');
    if (DIAS.indexOf(hoje) >= 0) {{ st.textContent = 'Hoje tem promoção!'; st.classList.add('sim'); }}
    else {{
      var d = hoje; do {{ d = (d + 1) % 7; }} while (DIAS.indexOf(d) < 0);
      st.textContent = 'A promoção volta na ' + nomes[d] + '.';
    }}
  }})();
  </script>"""


def promo_pagina(tpl):
    """Monta promocoes.html com o mesmo head, CSS e botões de pedido do cardápio."""
    head = tpl[:tpl.index("</head>")]
    head = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", head)
    head = head.replace("<title>Tarento Pizzaria - Cardápio</title>", "<title>Tarento Pizzaria - Promoções</title>")
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="Promoção da semana da Tarento Pizzaria: pizza grande por R$ {PROMO_PRECO} de terça a quinta-feira.">', head)
    head = head.replace('content="Tarento Pizzaria - Cardápio"', 'content="Tarento Pizzaria - Promoções"')
    pedidos = tpl[tpl.index("  <!--PEDIDOS-->"):tpl.index("<!--/PEDIDOS-->") + len("<!--/PEDIDOS-->")]
    return f"{head}</head>\n<body class=\"pg-promo\">\n{promo_html()}\n\n{pedidos}\n</body>\n</html>\n"


def main():
    tpl = open(os.path.join(AQUI, "template.html"), encoding="utf-8").read()
    p1 = painel_html(1, *PAINEIS[0])
    p2 = painel_html(2, *PAINEIS[1])
    total = sum(len(s[2]) for s in DADOS)
    out = (tpl
           .replace("%%PAINEL1%%", p1)
           .replace("%%PAINEL2%%", p2)
           .replace("%%DOCES%%", doces_html())
           .replace("%%NOVIDADES%%", novidades_html())
           .replace("%%BORDAS%%", bordas_html())
           .replace("%%HORARIO%%", horario_html())
           .replace("%%CHIPS%%", chips_html())
           .replace("%%JSONLD%%", jsonld())
           .replace("%%TOTAL%%", str(total))
           .replace("%%REQUEIJAO%%", esc(REQUEIJAO).upper())
           .replace("%%VALIDO%%", esc(VALIDO)))
    # Para testar o logo novo de novo, acrescente ("novo-logo.html", MARCA_NOVA) na lista abaixo.
    for nome, marca in (("index.html", MARCA_ATUAL),):
        pagina = out.replace("%%MARCA%%", marca)
        if nome != "index.html":
            pagina = pagina.replace("<head>", '<head>\n  <meta name="robots" content="noindex">', 1)
        assert "%%" not in pagina, re.findall(r"%%\w+%%", pagina)
        with open(os.path.join(RAIZ, nome), "w", encoding="utf-8") as f:
            f.write(pagina)
    promo = promo_pagina(tpl)
    assert "%%" not in promo, re.findall(r"%%\w+%%", promo)
    with open(os.path.join(RAIZ, "promocoes.html"), "w", encoding="utf-8") as f:
        f.write(promo)
    print(f"index.html gerado: {total} sabores, {len(BORDAS)} bordas")


if __name__ == "__main__":
    main()
