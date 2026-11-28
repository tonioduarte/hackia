"""Login e cadastro simples da cuidadora (só ela tem conta).

Contas e dados ficam num JSON local (.usuarios.json, fora do git), com senha
em PBKDF2-SHA256 + sal. Suficiente para a demo; em produção, trocar por um
banco e um provedor de identidade.
"""

import copy
import hashlib
import json
import os
import re
import secrets
from pathlib import Path

from app.estado import DEMO

ARQUIVO = Path(os.getenv("QA_USUARIOS", Path(__file__).resolve().parent.parent / ".usuarios.json"))
ITERACOES = 200_000


def _ler() -> dict:
    return json.loads(ARQUIVO.read_text(encoding="utf-8")) if ARQUIVO.exists() else {}


def _gravar(contas: dict) -> None:
    tmp = ARQUIVO.with_suffix(".tmp")
    tmp.write_text(json.dumps(contas, ensure_ascii=False), encoding="utf-8")
    tmp.replace(ARQUIVO)


def _hash(senha: str, sal: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(sal), ITERACOES).hex()


def _email(email: str) -> str:
    return email.strip().lower()


def dados_iniciais(nome: str, telefone: str, exemplo: bool) -> dict:
    if exemplo:
        dados = copy.deepcopy(DEMO)
    else:
        dados = {k: copy.deepcopy(v) for k, v in DEMO.items() if k in ("cuidadora", "notificacoes")}
        dados.update(pessoas=[], rotina=[], contatos=[], substituicoes=[], dados_hoje=[])
    tel = re.sub(r"\D", "", telefone)
    if len(tel) in (10, 11):
        tel = "55" + tel
    dados["cuidadora"].update(nome=nome, telefone=tel or dados["cuidadora"]["telefone"])
    return dados


def registrar(nome: str, email: str, telefone: str, senha: str, exemplo: bool = True) -> tuple[dict | None, str]:
    email = _email(email)
    if not nome.strip():
        return None, "Informe seu nome."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return None, "E-mail inválido."
    if len(senha) < 6:
        return None, "A senha precisa ter pelo menos 6 caracteres."
    contas = _ler()
    if email in contas:
        return None, "Já existe uma conta com esse e-mail."
    sal = secrets.token_hex(16)
    contas[email] = {"nome": nome.strip(), "sal": sal, "senha": _hash(senha, sal),
                     "dados": dados_iniciais(nome.strip(), telefone, exemplo)}
    _gravar(contas)
    return {"email": email, "nome": nome.strip()}, ""


def entrar(email: str, senha: str) -> tuple[dict | None, dict | None]:
    conta = _ler().get(_email(email))
    if not conta or not secrets.compare_digest(conta["senha"], _hash(senha, conta["sal"])):
        return None, None
    return {"email": _email(email), "nome": conta["nome"]}, conta["dados"]


def salvar(email: str, dados: dict) -> None:
    contas = _ler()
    if email in contas and contas[email]["dados"] != dados:
        contas[email]["dados"] = dados
        _gravar(contas)
