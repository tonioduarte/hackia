"""Liga o chatbot (bot/fluxo.py) ao WhatsApp pelo Twilio Sandbox, ou ao console.

Sem servidor público e sem túnel: o bot CONSULTA a Twilio a cada 2 s em busca de
mensagens novas (funciona até no Wi-Fi do evento). Não precisa de pacote extra.

Preparar (uma vez):
1. Conta em twilio.com -> Console -> Messaging -> Try it out -> Send a WhatsApp message.
   Lá aparecem o número do sandbox (+1 415 523 8886) e o código "join <palavras>".
2. Cada celular da demo (Marina, João, Ana) manda "join <palavras>" para esse número.
3. Account SID e Auth Token ficam na página inicial do Console.

Rodar (na raiz do repo, .venv ativo), sem pôr nada disso no código:
    export TWILIO_ACCOUNT_SID=AC...  TWILIO_AUTH_TOKEN=...  GEMINI_API_KEY=...
    export BOT_MARINA=83900000001 BOT_JOAO=83900000002 BOT_ANA=83900000003   # celulares reais, com DDD
    python -m bot.whatsapp
Depois, cada celular manda "oi" para o sandbox (o bot aprende o número exato).

Testar sem WhatsApp, digitando no terminal ("marina: texto", "joao: sim"):
    IA_FAKE=1 python -m bot.whatsapp --console
"""

from __future__ import annotations

import base64
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from bot.fluxo import Bot

SANDBOX = os.getenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
PAPEIS = ("marina", "joao", "ana", "carlos")


def _digitos(numero: str) -> str:
    d = re.sub(r"\D", "", numero)
    return "55" + d if len(d) in (10, 11) else d


def _chave(numero: str) -> str:
    """Últimos 8 dígitos: o WhatsApp às vezes guarda celulares do Brasil sem o 9."""
    return _digitos(numero)[-8:]


class Twilio:
    def __init__(self) -> None:
        self.sid = os.environ["TWILIO_ACCOUNT_SID"]
        token = os.environ["TWILIO_AUTH_TOKEN"]
        self.auth = "Basic " + base64.b64encode(f"{self.sid}:{token}".encode()).decode()
        self.base = f"https://api.twilio.com/2010-04-01/Accounts/{self.sid}/Messages.json"
        # papel -> endereço WhatsApp; começa pelo número configurado e é trocado
        # pelo endereço exato quando a pessoa manda a primeira mensagem.
        self.endereco = {p: f"whatsapp:+{_digitos(os.environ[f'BOT_{p.upper()}'])}"
                         for p in PAPEIS if os.getenv(f"BOT_{p.upper()}")}
        self.papel_por_chave = {_chave(e): p for p, e in self.endereco.items()}
        self.vistas: set[str] = set()
        self.desde = datetime.now(timezone.utc)

    def _pedir(self, url: str, dados: dict | None = None) -> dict:
        corpo = urllib.parse.urlencode(dados).encode() if dados else None
        req = urllib.request.Request(url, data=corpo, headers={"Authorization": self.auth})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())

    def enviar(self, papel: str, texto: str) -> None:
        para = self.endereco.get(papel)
        if not para:
            print(f"[sem número para {papel}] {texto}")
            return
        for parte in [texto[i:i + 1500] for i in range(0, len(texto), 1500)]:  # limite do WhatsApp
            self._pedir(self.base, {"From": SANDBOX, "To": para, "Body": parte})
        print(f"-> {papel}: {texto[:100]}")

    def novas(self) -> list[tuple[str, str]]:
        """Mensagens recebidas desde o início, mais antigas primeiro, sem repetir."""
        url = self.base + "?" + urllib.parse.urlencode({"To": SANDBOX, "PageSize": 30})
        saida = []
        for m in reversed(self._pedir(url).get("messages", [])):
            if m["sid"] in self.vistas or m.get("direction") != "inbound":
                continue
            self.vistas.add(m["sid"])
            if parsedate_to_datetime(m["date_created"]) < self.desde:
                continue
            papel = self.papel_por_chave.get(_chave(m["from"]))
            if not papel:
                print(f"[ignorado: número fora da demo {m['from'][-4:]}]")
                continue
            self.endereco[papel] = m["from"]  # endereço exato, com ou sem o 9
            saida.append((papel, m.get("body", "")))
        return saida


def rodar_twilio() -> None:
    canal = Twilio()
    bot = Bot(canal.enviar, contatos=set(canal.endereco))
    print(f"Bot no ar. Papéis: {', '.join(canal.endereco)}. Ctrl+C para sair.")
    while True:
        try:
            for papel, texto in canal.novas():
                print(f"<- {papel}: {texto[:100]}")
                bot.receber(papel, texto)
        except Exception as erro:  # rede instável no evento: tenta de novo
            print(f"[erro, tentando de novo] {type(erro).__name__}: {erro}")
        time.sleep(2)


def rodar_console() -> None:
    bot = Bot(lambda papel, texto: print(f"\n[para {papel}]\n{texto}\n"), contatos={"joao", "ana"})
    print('Digite "papel: mensagem" (papéis: marina, joao, ana). Ctrl+D para sair.')
    for linha in sys.stdin:
        if ":" in linha:
            papel, texto = linha.split(":", 1)
            print(f"<- {papel.strip()}: {texto.strip()}")
            bot.receber(papel.strip().lower(), texto.strip())


if __name__ == "__main__":
    rodar_console() if "--console" in sys.argv else rodar_twilio()
