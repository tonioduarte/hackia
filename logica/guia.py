from contratos import Guia


def guia_pronto(guia: Guia) -> bool:
    """Verdadeiro só se não houver lacuna aberta.

    Atenção: um guia recém-montado vem com `lacunas` vazia. A tela só pode
    liberar o envio depois de rodar `ia.substituto_simulado` e colocar as
    lacunas encontradas no guia; senão, um guia nunca testado passaria aqui.
    """
    return not any(lacuna.aberta for lacuna in guia.lacunas)
