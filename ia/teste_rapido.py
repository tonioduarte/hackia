"""Roda o fluxo da Marina de ponta a ponta, só a parte de IA. Na raiz do repo:
    IA_FAKE=1 python -m ia.teste_rapido     # sem chave (respostas de dados/falso/)
    python -m ia.teste_rapido               # com GEMINI_API_KEY (padrão: Gemini)
    IA_PROVEDOR=claude python -m ia.teste_rapido   # com ANTHROPIC_API_KEY
Mostra o tempo de cada etapa e se ela veio da IA ou do modo falso.
"""
import time

import ia
from contratos import CheckIn, Pessoa, RespostaCheckIn

RELATO = (
    "Quinta eu trabalho das sete às duas. Meu pai tem exame de sangue às oito, em jejum. "
    "O Léo sai meio-dia, minha irmã Ana às vezes busca. A escola pediu cento e cinquenta "
    "reais pro passeio até sexta. E não sei se meu irmão João pode ajudar com o pai."
)


def passo(nome, f, *a):
    n, t = len(ia.avisos), time.time()
    r = f(*a)
    origem = "falso" if ia.modo_falso() or len(ia.avisos) > n else "IA"
    print(f"\n== {nome} [{origem}, {time.time() - t:.1f}s]")
    for aviso in ia.avisos[n:]:
        print("   aviso:", aviso)
    return r


ex = passo("extrair_tarefas", ia.extrair_tarefas, RELATO)
for t in ex.tarefas:
    print(f"   {t.id}: {t.dia} {t.inicio} {t.duracao_min}min {t.titulo} [cuidada={t.pessoa_cuidada}, {t.de_quem}] quem_pode={t.quem_pode}")
print("   pessoas:", [p.id for p in ex.pessoas], "| perguntas:", ex.perguntas)

checkin = CheckIn(respostas=[RespostaCheckIn("O que mais pesa esta semana?", "o exame do meu pai na quinta")])
tid = passo("conduzir_checkin", ia.conduzir_checkin, checkin, ex.tarefas)
tarefa = next((t for t in ex.tarefas if t.id == tid), ex.tarefas[0])
print("   escolhida:", tarefa.titulo)

joao = Pessoa(id="joao", nome="João", papel="apoio")
print("  ", passo("escrever_pedido", ia.escrever_pedido, tarefa, joao).mensagem)

guia = passo("montar_guia", ia.montar_guia, tarefa, joao)
print("   passos:", guia.passos, "\n   checklist:", guia.checklist)

for lac in passo("substituto_simulado", ia.substituto_simulado, guia):
    print("   LACUNA:", lac.pergunta)
