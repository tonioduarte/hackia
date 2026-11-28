"""Conteúdo HTML da página inicial pública (inspirada em aquarioufpb.com)."""

import base64

CSS_PAGINA = ('<style>.block-container { max-width:100% !important; padding:0 !important; }'
              '[data-testid="stHeader"] { background:transparent; }'
              '[data-testid="stMain"] { overflow-x:hidden; scroll-behavior:smooth; }</style>')

NAV = ('<nav class="lp-nav"><a href="#como">Como funciona</a><a href="#recursos">Recursos</a>'
       '<a href="#sobre">Sobre</a></nav>')

HERO = '''<div class="lp-hero">
  <span class="lp-pill lp-in">Hack IA Brasil · saúde e cuidado</span>
  <h1 class="lp-in" style="animation-delay:.08s">Tudo sobre quem você cuida,<br><em>em um só lugar.</em></h1>
  <p class="lp-in" style="animation-delay:.16s">Fichas, rotina e remédios organizados. E quando você precisar sair,
  quem assume recebe um guia completo no WhatsApp.</p>
</div>'''

HERO_LINKS = ('<div class="lp-hero-links lp-in" style="animation-delay:.32s">'
              '<a href="#recursos">Ver o que dá para fazer ↓</a><span>Precisa de ajuda agora? CVV 188 · SAMU 192</span></div>')

ICONES = {
    "ficha": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
    "audio": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    "remedio": '<rect x="3" y="9" width="18" height="7" rx="3.5" transform="rotate(-35 12 12.5)"/><path d="M9.5 8.7l5 7.2"/>',
    "pessoas": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.2A5 5 0 0 1 21.5 19"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
    "agenda": '<rect x="3.5" y="5" width="17" height="15" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
}


def _icone(nome: str) -> str:
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#0F5132" '
           f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONES[nome]}</svg>')
    return (f'<span class="lp-ic"><img alt="" src="data:image/svg+xml;base64,'
            f'{base64.b64encode(svg.encode()).decode()}"></span>')


CENARIOS = [
    ("Léo, 8 anos", "Ficha", "TEA nível 1, seletividade alimentar e hiperfoco em dinossauros.",
     ["TEA", "Seletividade", "Amendoim"]),
    ("José, 78 anos", "Ficha", "Diabetes tipo 2 e hipertensão. Insulina antes do café.",
     ["Diabetes", "Hipertensão", "Dipirona"]),
    ("Rafael, 34 anos", "Ficha", "Tetraplegia. Mudança de posição a cada 2 horas.",
     ["Tetraplegia", "Látex"]),
    ("“Pode dar dipirona?”", "Guia", "“Não. O José é alérgico a dipirona. Ligue para a Marina.”",
     ["Responde só do cadastro"]),
    ("João assume", "Substituição", "Sábado, das 8h às 18h. Guia enviado pelo WhatsApp.",
     ["Sem criar conta"]),
    ("Insulina 7h30", "Agenda", "Lembrete 10 minutos antes no Google Agenda.",
     ["Google Agenda", ".ics"]),
]


def _cenario(titulo: str, tipo: str, texto: str, tags: list[str]) -> str:
    chips = "".join(f"<i>{t}</i>" for t in tags)
    return (f'<article class="lp-cen"><div class="lp-cen-topo"><span>{tipo}</span><b>{titulo}</b></div>'
            f'<p>{texto}</p><div class="lp-cen-tags">{chips}</div></article>')


def _mock(nome: str) -> str:
    if nome == "ficha":
        return ('<div class="m-ficha"><div class="m-lin"><i></i><b style="width:70%"></b></div>'
                '<div class="m-lin"><i></i><b style="width:52%"></b></div>'
                '<div class="m-chips"><span>TEA</span><span>Seletividade</span><span>Amendoim</span></div></div>')
    if nome == "audio":
        alturas = [30, 55, 80, 45, 95, 60, 35, 70, 90, 50, 30, 65, 85, 40, 75, 55, 30, 60]
        barras = "".join(f'<span style="height:{h}%;animation-delay:-{i * .11:.2f}s"></span>'
                         for i, h in enumerate(alturas))
        return (f'<div class="m-audio"><div class="m-ondas">{barras}</div>'
                '<div class="m-seta">→</div><div class="m-tarefas"><b></b><b></b><b></b></div></div>')
    if nome == "remedio":
        itens = [("Insulina", "7h30"), ("Losartana", "8h00"), ("Bombinha", "20h00")]
        return '<div class="m-remedio">' + "".join(
            f'<div class="m-dose" style="--d:{i * 1.2}s"><span class="m-ok"></span><b>{n}</b><small>{h}</small></div>'
            for i, (n, h) in enumerate(itens)) + '</div>'
    if nome == "pessoas":
        nomes = ["J", "C", "A", "L", "M"]
        return ('<div class="m-pessoas"><div class="m-avatares">' + "".join(
            f'<span class="{"ativo" if n == "J" else ""}">{n}</span>' for n in nomes)
            + '</div><small>João assume · sáb 8h–18h</small></div>')
    if nome == "chat":
        return ('<div class="m-chat"><span class="m-bal eu">Quais as alergias do Léo?</span>'
                '<span class="m-bal ia">Amendoim. Fonte: ficha do Léo.</span></div>')
    return '<div class="m-agenda">' + "".join(
        f'<span class="{c}" style="animation-delay:{i * .35:.2f}s"></span>'
        for i, c in enumerate(["", "on", "", "on2", "", "", "on2", "", "on", ""])) + '</div>'


RECURSOS = [
    ("ficha", "Fichas completas", "Condições, alergias, remédios, comunicação e sinais de alerta. Vira um documento Word."),
    ("audio", "Rotina por áudio", "Você conta a semana do seu jeito e a IA transforma em horários na grade."),
    ("remedio", "Remédios em dia", "Checklist das doses de hoje e aviso quando o estoque está acabando."),
    ("pessoas", "Substituição", "Escolha quem assume, o período e de quem a pessoa vai cuidar."),
    ("chat", "Guia no WhatsApp", "Quem assume pergunta e o guia responde só com o que está no seu cadastro."),
    ("agenda", "Google Agenda", "Leve a rotina e os lembretes para a agenda da família."),
]


def secoes() -> str:
    cenarios = "".join(_cenario(*c) for c in CENARIOS)
    recursos = "".join(
        f'<div class="lp-rec lp-reveal">{_icone(i)}<h3>{t}</h3><p>{d}</p><div class="lp-mock">{_mock(i)}</div></div>'
        for i, t, d in RECURSOS)
    return f'''<div class="lp-onda lp-onda-1"></div>
<section class="lp-verde">
  <div class="lp-wrap lp-reveal" id="como">
    <div class="lp-cab"><div><span class="lp-rot">Como funciona</span>
      <h2>Um cadastro. Uma passagem de cuidado tranquila.</h2></div>
      <p>Você registra uma vez. O cuidAI organiza a rotina e prepara quem vai assumir.</p></div>
  </div>
  <div class="lp-marquee"><div class="lp-track">{cenarios}{cenarios}</div></div>
  <div class="lp-wrap" id="recursos">
    <div class="lp-cab lp-reveal"><div><span class="lp-rot">Recursos</span>
      <h2>Tudo que você precisa, em um só lugar.</h2></div>
      <p>Ferramentas simples para tirar da sua cabeça o que hoje está espalhado em cadernos, receitas e conversas.</p></div>
    <div class="lp-grade">{recursos}</div>
  </div>
</section>'''


def sobre_esquerda(ilustracao: str) -> str:
    return (f'<div class="lp-sobre-esq" id="sobre"><span class="lp-rot">Sobre</span>'
            f'<h2>Você não precisa cuidar sozinha.</h2>'
            f'<img src="{ilustracao}" alt="Cuidadora apoiando uma senhora sentada"></div>')


SOBRE_DIREITA = '''<div class="lp-sobre-dir"><p>O cuidAI é para quem cuida de filhos, pais e pessoas com deficiência ao mesmo
tempo. Ele junta o que só você sabe e transforma isso num guia que outra pessoa consegue seguir.</p>
<div class="lp-stats">
  <div><b>1</b><span>cadastro feito por você</span></div>
  <div><b>3</b><span>saídas: rotina, guia e agenda</span></div>
  <div><b>0</b><span>apps para quem assume instalar</span></div>
</div></div>'''


def rodape(marca: str) -> str:
    return f'''<div class="lp-onda lp-onda-2"></div>
<footer class="lp-rodape"><div class="lp-wrap lp-rodape-in">
  <div>{marca}<p>Feito no Hack IA Brasil para a geração sanduíche.<br>
  Dados fictícios. Não substitui orientação médica.</p></div>
  <nav><a href="#como">Como funciona</a><a href="#recursos">Recursos</a><a href="#sobre">Sobre</a>
  <span>CVV 188 · SAMU 192</span></nav>
</div></footer>'''
