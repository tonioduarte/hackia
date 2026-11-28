#!/usr/bin/env bash
# Prepara o ambiente do projeto no Linux: cria .venv e instala as dependências.
# Uso, na raiz do repositório: bash scripts/setup_linux.sh
set -euo pipefail

cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-python3}"

if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "Erro: $PYTHON não encontrado. Instale o Python 3.11 ou mais novo." >&2
  exit 1
fi

if ! "$PYTHON" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
  echo "Erro: é preciso Python 3.11 ou mais novo (encontrado: $("$PYTHON" --version 2>&1))." >&2
  exit 1
fi

if [ ! -d .venv ]; then
  echo "Criando o ambiente virtual em .venv..."
  if ! "$PYTHON" -m venv .venv; then
    echo "Erro: não foi possível criar o ambiente virtual." >&2
    echo "No Ubuntu ou Debian, instale o pacote python3-venv (sudo apt install python3-venv) e rode de novo." >&2
    exit 1
  fi
fi

echo "Instalando as dependências..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo
echo "Pronto. Para usar o ambiente neste terminal:"
echo "  source .venv/bin/activate"
echo "Para rodar sem chave de API:"
echo "  IA_FAKE=1 streamlit run streamlit_app.py"
