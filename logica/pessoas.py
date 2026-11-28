from contratos import Pessoa, Tarefa
from logica.carga import minutos


def disponivel(pessoa: Pessoa, tarefa: Tarefa) -> bool:
    """A pessoa tem uma janela livre no dia que cobre a tarefa inteira.

    Tarefa sem horário (`inicio` vazio): basta ter alguma janela livre no dia.
    """
    janelas = [j for j in pessoa.disponibilidade if j.dia == tarefa.dia]
    if not tarefa.inicio:
        return bool(janelas)
    inicio = minutos(tarefa.inicio)
    fim = inicio + tarefa.duracao_min
    return any(minutos(j.inicio) <= inicio and fim <= minutos(j.fim) for j in janelas)


def pessoas_aptas(tarefa: Tarefa, pessoas: list[Pessoa]) -> list[Pessoa]:
    """Quem está disponível na janela inteira da tarefa e autorizado a fazê-la.

    Autorização: se alguém da rede tem a tarefa em `autorizacoes`, só essas
    pessoas podem assumi-la (ex.: buscar o Léo na escola). Se ninguém tem, basta
    estar disponível. A própria cuidadora nunca aparece: ela é quem pede ajuda.
    """
    apoio = [p for p in pessoas if p.papel != "cuidadora"]
    autorizadas = [p for p in apoio if tarefa.id in p.autorizacoes]
    candidatas = autorizadas or apoio
    return [p for p in candidatas if disponivel(p, tarefa)]
