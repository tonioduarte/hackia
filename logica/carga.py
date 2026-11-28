"""Termômetro da semana e choques de horário.

Convenções em dados/LEIAME.md:
- Compromisso da cuidadora: `pessoa_cuidada` é o nome dela (trabalho, consulta).
  Fica fora das horas de cuidado e do total; o trabalho entra nos choques.
- Tarefa de cuidado: qualquer outra (José, Léo...).
- Só dela: tarefa de cuidado que ninguém assumiu ainda.
- Choque: sobreposição no mesmo dia, com folga, entre tarefas que continuam com ela.
"""

from contratos import Carga, Tarefa

CUIDADORA = "Marina"

# Status em que a tarefa ainda está com a cuidadora. "aguardando" conta como dela
# até a pessoa aceitar: o termômetro só cai quando alguém assume de verdade.
COM_ELA = {"so_dela", "aguardando", "sem_responsavel"}


def minutos(hora: str) -> int:
    """"HH:MM" -> minutos desde a meia-noite."""
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


def eh_dela(tarefa: Tarefa, cuidadora: str = CUIDADORA) -> bool:
    """Compromisso da própria cuidadora (trabalho, consulta), não tarefa de cuidado."""
    return tarefa.pessoa_cuidada.strip().casefold() == cuidadora.casefold()


def continua_com_ela(tarefa: Tarefa, cuidadora: str = CUIDADORA) -> bool:
    return eh_dela(tarefa, cuidadora) or tarefa.status in COM_ELA


def detectar_choques(
    tarefas: list[Tarefa], folga_min: int = 30, cuidadora: str = CUIDADORA
) -> list[tuple[str, str]]:
    """Pares de ids de tarefas que se sobrepõem, considerando a folga.

    Só entram tarefas com horário e que continuam com a cuidadora: uma tarefa
    coberta por outra pessoa não choca com a agenda dela.
    """
    candidatas = [t for t in tarefas if t.inicio and continua_com_ela(t, cuidadora)]
    choques = []
    for i, a in enumerate(candidatas):
        ini_a = minutos(a.inicio)
        fim_a = ini_a + a.duracao_min
        for b in candidatas[i + 1:]:
            if a.dia != b.dia:
                continue
            ini_b = minutos(b.inicio)
            fim_b = ini_b + b.duracao_min
            if ini_a < fim_b + folga_min and ini_b < fim_a + folga_min:
                choques.append((a.id, b.id))
    return choques


def calcular_carga(tarefas: list[Tarefa], cuidadora: str = CUIDADORA) -> Carga:
    """Horas de cuidado, tarefas só dela, choques e autocuidado adiado."""
    cuidado = [t for t in tarefas if not eh_dela(t, cuidadora)]
    dela = [t for t in tarefas if eh_dela(t, cuidadora)]
    return Carga(
        horas_semana=sum(t.duracao_min for t in cuidado) / 60,
        tarefas_so_dela=sum(t.status in COM_ELA for t in cuidado),
        total_tarefas=len(cuidado),
        choques=len(detectar_choques(tarefas, cuidadora=cuidadora)),
        autocuidado_adiado=sum(t.adiada for t in dela),
    )
