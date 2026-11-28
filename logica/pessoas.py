import re
import unicodedata

from contratos import Pessoa, Tarefa
from logica.carga import minutos

# Crianças da família. Tarefa com criança SEMPRE exige autorização explícita:
# sem ninguém autorizado, ninguém é sugerido (a tela mostra "ninguém apto").
CRIANCAS = frozenset({"leo"})

# Palavras que indicam tarefa com criança mesmo quando o nome não está em
# CRIANCAS (ex.: relato de um jurado com "minha filha"). Na dúvida, protege.
PALAVRAS_DE_CRIANCA = ("escola", "creche", "filho", "filha", "crianca", "neto", "neta", "bebe")


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", sem_acento.lower()).strip()


def tarefa_com_crianca(tarefa: Tarefa, criancas: frozenset[str] = CRIANCAS) -> bool:
    if _normalizar(tarefa.pessoa_cuidada) in criancas:
        return True
    palavras = set(_normalizar(f"{tarefa.titulo} {tarefa.origem}").split())
    return any(p in palavras for p in PALAVRAS_DE_CRIANCA)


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


def pessoas_aptas(
    tarefa: Tarefa, pessoas: list[Pessoa], criancas: frozenset[str] = CRIANCAS
) -> list[Pessoa]:
    """Quem está disponível na janela inteira da tarefa e autorizado a fazê-la.

    Autorização:
    - Tarefa com criança: só quem tem a tarefa em `autorizacoes`. Ninguém
      autorizado = lista vazia, nunca "qualquer um disponível".
    - Outras tarefas: se alguém tem autorização, só essas pessoas; se ninguém
      tem, basta estar disponível.
    A própria cuidadora nunca aparece: ela é quem pede ajuda.
    """
    apoio = [p for p in pessoas if p.papel != "cuidadora"]
    autorizadas = [p for p in apoio if tarefa.id in p.autorizacoes]
    if tarefa_com_crianca(tarefa, criancas):
        candidatas = autorizadas
    else:
        candidatas = autorizadas or apoio
    return [p for p in candidatas if disponivel(p, tarefa)]
