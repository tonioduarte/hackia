#!/usr/bin/env bash
# =============================================================================
# Setup do ambiente no Linux (Ubuntu 22.04) — equivalente ao passo a passo do
# README, que foi escrito para Windows/PowerShell.
#
# POR QUE ESTE SCRIPT EXISTE
# - O projeto pede Python 3.11+ e streamlit>=1.67.
# - O Ubuntu 22.04 vem com Python 3.10, e para o 3.10 o pip só oferece
#   streamlit até 1.65 -> `pip install -r requirements.txt` falha.
# - O python3.11 do apt no 22.04 é só uma versão de teste (3.11.0rc1).
#
# O QUE ELE FAZ (sem sudo, tudo na pasta do usuário)
# 1. Instala o `uv` (gerenciador de Python/pacotes) com o pip do usuário.
# 2. Usa o uv para baixar um Python 3.11 completo em ~/.local/share/uv/python/.
#    Não mexe no Python do sistema.
# 3. Cria o ambiente virtual .venv na raiz do repo (já está no .gitignore).
# 4. Instala o requirements.txt dentro do .venv.
#
# COMO USAR (na raiz do repositório)
#   bash scripts/setup_linux.sh
#   source .venv/bin/activate
#   IA_FAKE=1 streamlit run streamlit_app.py      # sem chave de API
#
# OBS (máquinas com ROS): o ROS coloca pacotes no PYTHONPATH e eles
# atrapalham o .venv. Por isso o script limpa o PYTHONPATH; rode também
# `unset PYTHONPATH` depois de ativar o .venv no seu terminal.
# =============================================================================
set -euo pipefail
unset PYTHONPATH

# Vai para a raiz do repo, de onde quer que o script seja chamado.
cd "$(dirname "$0")/.."

# 1. uv (só instala se ainda não existir)
if ! command -v uv >/dev/null 2>&1 && [ ! -x "$HOME/.local/bin/uv" ]; then
  python3 -m pip install --user uv
fi
UV="$(command -v uv || echo "$HOME/.local/bin/uv")"

# 2. Python 3.11 gerenciado pelo uv
"$UV" python install 3.11

# 3. Ambiente virtual com Python 3.11
"$UV" venv --python 3.11 .venv

# 4. Dependências do projeto
"$UV" pip install --python .venv/bin/python -r requirements.txt

echo
echo "Pronto. Agora rode:  source .venv/bin/activate && unset PYTHONPATH"
