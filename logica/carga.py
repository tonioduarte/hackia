from contratos import Carga, Tarefa


def calcular_carga(tarefas: list[Tarefa]) -> Carga:
    """Horas de cuidado, tarefas só dela, choques e autocuidado adiado."""
    raise NotImplementedError


def detectar_choques(tarefas: list[Tarefa], folga_min: int = 30) -> list[tuple[str, str]]:
    """Pares de ids de tarefas que se sobrepõem, considerando a folga."""
    raise NotImplementedError
