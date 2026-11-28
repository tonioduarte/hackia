from contratos import Pedido, RespostaPedido, Tarefa


def registrar_resposta(pedido: Pedido, resposta: RespostaPedido, tarefas: list[Tarefa]) -> list[Tarefa]:
    """Aceito: tarefa coberta pela pessoa. Recusado: tarefa sem responsável."""
    raise NotImplementedError
