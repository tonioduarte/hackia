# Quem Assume?

Quem cuida de todos raramente pede ajuda. O Quem Assume? mostra o peso da semana de quem cuida de filhos e pais idosos, transforma esse peso em pedidos de ajuda concretos e entrega a quem aceitar um guia testado antes, para que nada se perca na passagem.

Projeto do Hack IA Brasil, eixo Saúde.

## Como rodar

Requer Python 3.11 ou mais novo.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o `pip install` der erro de certificado (`CERTIFICATE_VERIFY_FAILED`), instale usando o pip do Python global, apontando para o ambiente:

```powershell
python -m pip --python .venv\Scripts\python.exe install --upgrade pip
python -m pip --python .venv\Scripts\python.exe install -r requirements.txt
```

### Sem chave de API (modo falso)

As respostas da IA vêm de arquivos fixos em `dados/falso/`. É o jeito de rodar sem gastar créditos.

```powershell
$env:IA_FAKE = "1"
streamlit run streamlit_app.py
```

### Com a IA de verdade

Crie uma chave no Console da Anthropic e salve no Windows (nunca no código):

```powershell
setx ANTHROPIC_API_KEY "sua-chave"
```

Abra um terminal novo, ative o ambiente e rode:

```powershell
streamlit run streamlit_app.py
```

## Estrutura

| Pasta | O que tem | Responsável |
| --- | --- | --- |
| `ia/` | Chamadas ao Claude, instruções e schemas | Pessoa 1 |
| `app/` | Telas do Streamlit | Pessoa 2 |
| `logica/` | Regras: carga da semana, choques, pessoas aptas, guia pronto | Pessoa 3 |
| `dados/` | Semana fictícia da Marina, respostas do modo falso, relatos de teste | Pessoa 4 |

## Ferramentas e modelos

- Claude Opus 5.5 (`claude-opus-5-5`), via API da Anthropic, SDK oficial em Python
- Streamlit para a interface

Todos os dados da demo são fictícios.
