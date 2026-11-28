"""Ficha detalhada de cada pessoa cuidada (dados fictícios da demo).

Cada seção é o que hoje fica espalhado entre caderno, receitas, grupo de
WhatsApp e a cabeça da cuidadora. Não é orientação médica: as orientações
de saúde aparecem atribuídas ao profissional que as deu.
"""

FICHAS = {
    "jose": [
        {"titulo": "Identificação", "itens": [
            "Nome completo: José Antônio Souza",
            "Nascimento: 12/06/1948 (78 anos)",
            "Cartão SUS, RG e cartão do idoso: gaveta da cozinha, pasta amarela",
            "Aposentado; mora com a Marina desde 2022",
        ]},
        {"titulo": "Comunicação", "itens": [
            "Escuta mal do ouvido esquerdo: fale do lado direito, de frente para ele",
            "Usa óculos para ler (ficam no criado-mudo)",
            "Prefere ser chamado de \"seu José\" por quem não é da família",
        ]},
        {"titulo": "Alimentação", "itens": [
            "Pouco açúcar e pouco sal, conforme orientação da Dra. Helena",
            "Café com adoçante; nunca açúcar",
            "Lanche às 10h: uma fruta (gosta de mamão e banana)",
            "Come devagar e prefere comida mais macia (usa prótese dentária superior)",
        ]},
        {"titulo": "Mobilidade e prevenção de quedas", "itens": [
            "Anda sempre com o andador, inclusive dentro de casa",
            "Banheiro tem barra de apoio; tapete antiderrapante no box",
            "Levanta à noite para ir ao banheiro: deixar a luz do corredor acesa",
            "Não deixar objetos no caminho entre o quarto e o banheiro",
        ]},
        {"titulo": "Comportamento e humor", "itens": [
            "Fica agitado e confuso depois das 18h",
            "Acalma com o rádio em samba antigo (Rádio Antena 1 de memória) e conversa sobre o tempo do trabalho na ferrovia",
            "Fica irritado se apressarem: dar tempo para se vestir sozinho",
        ]},
        {"titulo": "Sono", "itens": [
            "Dorme às 21h30, acorda por volta das 6h",
            "Cochila depois do almoço, por até 1 hora",
        ]},
        {"titulo": "Sinais de alerta (orientações registradas)", "itens": [
            "Suor frio, tremor, confusão ou fala enrolada: pode ser glicemia baixa. Medir e seguir a orientação da Dra. Helena anotada no caderno azul; avisar a Marina",
            "Queda: não levantar sozinho; se bater a cabeça ou sentir dor forte, ligar para o SAMU (192)",
            "Dor no peito ou falta de ar: SAMU (192)",
        ]},
        {"titulo": "Preferências", "itens": [
            "Gosta de: futebol (Corinthians), palavras cruzadas, novela das 18h",
            "Não gosta de: banho muito quente, televisão alta",
        ]},
    ],
    "rafael": [
        {"titulo": "Identificação", "itens": [
            "Nome completo: Rafael Souza",
            "Nascimento: 03/09/1992 (34 anos)",
            "Lesão medular C5 após acidente de moto em 2015",
            "Documentos e laudos: pasta azul na estante da sala",
        ]},
        {"titulo": "Autonomia e comunicação", "itens": [
            "Fala normalmente e decide sobre os próprios cuidados: pergunte a ele antes de fazer",
            "Usa o celular com caneta adaptada e comando de voz",
            "Sabe orientar todos os procedimentos; siga o que ele explicar",
        ]},
        {"titulo": "Mobilidade e transferências", "itens": [
            "Cadeira de rodas motorizada (carregar à noite, tomada do quarto)",
            "Transferência cama-cadeira com prancha; precisa de uma pessoa treinada",
            "Mudar de posição a cada 2 horas, na cama ou na cadeira",
        ]},
        {"titulo": "Pele", "itens": [
            "Olhar calcanhares, quadril e região do cóccix no banho: vermelhidão que não some é sinal para avisar a Marina",
            "Sempre usar a almofada própria da cadeira",
        ]},
        {"titulo": "Bexiga e intestino", "itens": [
            "Bexiga neurogênica: cateterismo nos horários que ele orienta (em média a cada 4 a 6 horas)",
            "Material na caixa azul do banheiro; usar só luvas sem látex",
            "Rotina intestinal em dias alternados pela manhã (ele orienta)",
        ]},
        {"titulo": "Alimentação", "itens": [
            "Come sozinho com talher adaptado; cortar a comida em pedaços",
            "Beber bastante água ao longo do dia (garrafa com canudo)",
        ]},
        {"titulo": "Temperatura", "itens": [
            "Não sente calor nem frio abaixo do peito: testar a água do banho no próprio braço",
            "Em dia quente, manter ventilador e oferecer água",
        ]},
        {"titulo": "Sinais de alerta (orientação da equipe de reabilitação)", "itens": [
            "Dor de cabeça forte, suor e rosto vermelho: sinal de alerta. Ligar para o SAMU (192) e avisar a Marina",
            "Febre ou urina com cheiro forte: avisar a Marina",
        ]},
        {"titulo": "Preferências", "itens": [
            "Gosta de: futebol, videogame adaptado, podcasts",
            "Prefere banho à noite",
        ]},
    ],
    "leo": [
        {"titulo": "Identificação", "itens": [
            "Nome completo: Leonardo Souza",
            "Nascimento: 14/03/2019 (7 anos)",
            "Escola: EMEF Jardim, 2º ano, professora Bia; tem acompanhante terapêutica (AT) na escola",
            "Laudo, receitas e cartão SUS: pasta verde na estante",
        ]},
        {"titulo": "Diagnósticos", "itens": [
            "Autismo (TEA, nível 1 de suporte), laudo de 2023 do neuropediatra Dr. Paulo",
            "Seletividade alimentar",
            "Asma leve",
            "Alergia a amendoim",
        ]},
        {"titulo": "Comunicação", "itens": [
            "Fala bem, mas entende tudo ao pé da letra: evite ironia e frases como \"tô morrendo de fome\"",
            "Avise antes de qualquer mudança: \"daqui a 5 minutos vamos tomar banho\"",
            "Quadro de rotina com figuras na porta da geladeira: mostre a próxima atividade",
            "Pergunte antes de abraçar ou tocar",
            "Quando ansioso pode repetir frases de desenho (ecolalia): é o jeito dele se regular",
        ]},
        {"titulo": "Alimentação e seletividade", "itens": [
            "Come: arroz branco, macarrão sem molho, frango empanado, batata frita, banana, pão de forma sem casca, iogurte de morango",
            "Recusa: comida misturada, molhos, verdura aparente, texturas moles",
            "Usa o prato azul com divisórias; os alimentos não podem se encostar",
            "Não force: ofereça um alimento novo pequeno ao lado do que ele já come (orientação da fono)",
            "NADA com amendoim: ler o rótulo de bolachas, chocolates e paçocas",
        ]},
        {"titulo": "Hiperfoco e interesses", "itens": [
            "Dinossauros (sabe nomes e períodos) e trens",
            "Use o interesse para engajar: \"o T-rex também escova os dentes\"",
            "Para tirar o tablet, avise antes e use o timer de areia de 5 minutos",
            "Recompensa que funciona: assistir vídeo de trem ou ganhar adesivo de dinossauro",
        ]},
        {"titulo": "Sensorial", "itens": [
            "Barulho alto incomoda (liquidificador, secador, festa): abafador de ruído fica na mochila",
            "Etiqueta de roupa incomoda: as roupas dele já estão sem etiqueta",
            "Prefere luz baixa à noite",
        ]},
        {"titulo": "Crise e como ajudar", "itens": [
            "Sinais: tapa os ouvidos, balança o corpo, chora alto ou se joga no chão",
            "Leve para um lugar calmo (quarto, luz baixa), fale pouco e com voz baixa",
            "Ofereça o abafador e o dinossauro de pelúcia (Rex)",
            "Não segure à força nem dê bronca; costuma passar em 10 a 20 minutos",
            "Depois da crise ele fica cansado: deixe descansar",
        ]},
        {"titulo": "Asma", "itens": [
            "Bombinha (salbutamol) com espaçador: na mochila e na primeira gaveta do quarto",
            "Uso conforme a receita do pediatra, em crise de tosse, chiado ou falta de ar",
            "Se não melhorar ou os lábios ficarem arroxeados: SAMU (192)",
        ]},
        {"titulo": "Sono e higiene", "itens": [
            "Dorme às 20h30. Ritual: banho, pijama, história de dinossauro, luz noturna",
            "Acorda às 6h40",
            "Pasta de dente sabor morango (menta incomoda)",
            "Banho com o chuveiro fraco; avisar antes de molhar a cabeça",
        ]},
        {"titulo": "Terapias e escola", "itens": [
            "Terapia ocupacional: quarta, 16h, Clínica Crescer",
            "Fonoaudiologia: sexta, 15h, Clínica Crescer",
            "Sai da escola ao meio-dia; podem buscar Ana e João (autorizados)",
        ]},
    ],
}

CONTATOS_EXTRA = {
    "leo": [{"nome": "Dr. Paulo (neuropediatra)", "telefone": "1100000014"},
            {"nome": "Clínica Crescer (TO e fono)", "telefone": "1100000015"}],
}
