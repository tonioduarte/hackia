from dataclasses import replace

from contratos import Pedido, RespostaPedido, Tarefa

# Resposta do pedido -> novo status da tarefa.
NOVO_STATUS = {
    "pendente": "aguardando",
    "aceito": "coberta",
    "recusado": "sem_responsavel",
}


def registrar_resposta(pedido: Pedido, resposta: RespostaPedido, tarefas: list[Tarefa]) -> list[Tarefa]:
    """Aceito: tarefa coberta pela pessoa. Recusado: tarefa sem responsável.

    Pendente (pedido enviado, sem resposta): tarefa aguardando. Devolve uma lista
    nova, sem alterar a recebida.
    """
    if resposta not in NOVO_STATUS:
        raise ValueError(f"resposta desconhecida: {resposta!r}")
    if not any(t.id == pedido.tarefa_id for t in tarefas):
        raise ValueError(f"tarefa {pedido.tarefa_id!r} do pedido não está na lista")

    responsavel = pedido.pessoa_id if resposta == "aceito" else None
    return [
        replace(t, status=NOVO_STATUS[resposta], responsavel=responsavel) if t.id == pedido.tarefa_id else t
        for t in tarefas
    ]
