from contratos import Tarefa


def _mesma_tarefa(a: Tarefa, b: Tarefa) -> bool:
    """Mesmo id, ou mesmo compromisso com outro id (mesmo dia, horário e pessoa)."""
    if a.id == b.id:
        return True
    return (
        a.inicio is not None
        and a.dia == b.dia
        and a.inicio == b.inicio
        and a.pessoa_cuidada.strip().casefold() == b.pessoa_cuidada.strip().casefold()
    )


def juntar_tarefas(semana: list[Tarefa], extraidas: list[Tarefa]) -> list[Tarefa]:
    """Semana já cadastrada + tarefas extraídas do relato, sem duplicar.

    Uma tarefa extraída que já existe na semana (mesmo id, ou mesmo dia, horário
    e pessoa cuidada) é descartada: a versão da semana guarda o estado que a
    família já definiu (quem está cobrindo, autorizações). Ex.: o relato diz
    "quinta eu trabalho das sete às duas", e o trabalho já está no cenário.
    """
    juntas = list(semana)
    for nova in extraidas:
        if not any(_mesma_tarefa(nova, existente) for existente in juntas):
            juntas.append(nova)
    return juntas
