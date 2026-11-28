# Quem Assume?

Quem cuida de todos raramente pede ajuda. O Quem Assume? mostra o peso da semana de quem cuida de filhos e pais idosos, transforma esse peso em pedidos de ajuda concretos e entrega a quem aceitar um guia testado antes, para que nada se perca na passagem.

Projeto do Hack IA Brasil, eixo Saúde.

## Como rodar

Requer Python 3.11 ou mais novo.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux:

```bash
bash scripts/setup_linux.sh
source .venv/bin/activate
```

Mac:

```bash
python3 -m venv .venv
source .venv/bin/activate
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

```bash
IA_FAKE=1 streamlit run streamlit_app.py
```

Se a API falhar durante o uso, as funções da IA voltam sozinhas para o modo falso e registram um aviso em `ia.avisos`.

### Com a IA de verdade (padrão: Gemini)

A IA padrão é o Gemini, do Google AI Studio, porque a chave é gratuita. Crie a chave em [aistudio.google.com/apikey](https://aistudio.google.com/apikey) e salve no Windows (nunca no código nem no grupo):

```powershell
setx GEMINI_API_KEY "sua-chave"
```

Abra um terminal novo, ative o ambiente e rode:

```powershell
streamlit run streamlit_app.py
```

No Mac ou Linux: `export GEMINI_API_KEY="sua-chave"` e depois `streamlit run streamlit_app.py`.

O plano gratuito tem limite de pedidos por minuto: se aparecer o erro 429, espere um minuto. Para trocar o modelo do Gemini sem mexer no código, defina `IA_MODELO_GEMINI` (padrão: `gemini-3.5-flash-lite`).

Para testar só a parte de IA com o relato da Marina, mostrando o tempo de cada etapa:

```bash
python -m ia.teste_rapido
```

### Com o Claude

O Claude continua disponível. Crie uma chave no Console da Anthropic e salve no Windows:

```powershell
setx ANTHROPIC_API_KEY "sua-chave"
```

Abra um terminal novo, ative o ambiente, escolha o provedor e rode:

```powershell
$env:IA_PROVEDOR = "claude"
streamlit run streamlit_app.py
```

No Mac ou Linux: `export ANTHROPIC_API_KEY="sua-chave"` e depois `IA_PROVEDOR=claude streamlit run streamlit_app.py`. Para trocar o modelo, defina `IA_MODELO` (padrão: `claude-opus-5-5`).

### Testes

```bash
pytest
```

## Estrutura

| Pasta | O que tem | Responsável |
| --- | --- | --- |
| `ia/` | Chamadas ao Gemini e ao Claude, instruções e schemas | Pessoa 1 |
| `app/` | Telas do Streamlit | Pessoa 2 |
| `logica/` | Regras: carga da semana, choques, pessoas aptas, guia pronto | Pessoa 3 |
| `dados/` | Semana fictícia da Marina, respostas do modo falso, relatos de teste | Pessoa 4 |
| `contratos.py` | Formatos de Pessoa, Tarefa, CheckIn, Pedido, Guia e Lacuna | Pessoas 1 e 3, mudança só avisando |

Regras para agentes de código: `AGENTS.md`.

## Ferramentas e modelos

- Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`), via Google AI Studio, SDK `google-genai`: IA padrão
- Claude Opus 5.5 (`claude-opus-5-5`), via API da Anthropic, SDK oficial em Python: alternativa com `IA_PROVEDOR=claude`
- Streamlit para a interface

Na submissão, declarar o modelo que for usado de fato na demo.

Todos os dados da demo são fictícios.
