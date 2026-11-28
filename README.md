<div align="center">

<img src="app/assets/logo.png" alt="Logo do cuidAI" width="140">

# cuidAI

**Quem cuida de todos raramente pede ajuda.**

O cuidAI mostra o peso da semana de quem cuida de filhos e pais idosos, transforma esse peso em pedidos de ajuda concretos e entrega a quem aceitar um guia **testado antes**, para que nada se perca na passagem.

Hack IA Brasil · Eixo **Saúde** · Todos os dados da demo são fictícios

</div>

---

## Sumário

- [Como funciona](#como-funciona)
- [Rodar em 1 minuto](#rodar-em-1-minuto)
- [Instalação](#instalação)
- [Configurar a IA](#configurar-a-ia)
- [Roteiro da demo](#roteiro-da-demo)
- [Testes e avaliação da IA](#testes-e-avaliação-da-ia)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Segurança e limites](#segurança-e-limites)
- [Ferramentas e modelos](#ferramentas-e-modelos)

---

## Como funciona

| Etapa | Tela | O que acontece |
| --- | --- | --- |
| **1. Ver o peso** | Início | O termômetro mostra horas de cuidado, tarefas só da cuidadora e choques de horário. Fatos, não diagnóstico. |
| **2. Pedir ajuda** | Pedir ajuda | Um check-in curto escolhe **uma** tarefa. As regras mostram quem pode assumir, e a IA escreve um pedido concreto. |
| **3. Passar o bastão** | Substituição | O **substituto simulado** lê o guia como quem vai cobrir e pergunta o que travaria. O envio só libera sem pergunta aberta. |

> **O diferencial:** apps de coordenação organizam tarefas. O cuidAI confere se quem aceitou **sabe** fazê-las.

A IA interpreta e escreve. As contas, os horários e "quem pode assumir" são decididos por regras em `logica/`, testadas e sem IA.

---

## Rodar em 1 minuto

Sem chave de API, com respostas fixas (modo falso):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:IA_FAKE = "1"
streamlit run streamlit_app.py
```

Na página inicial, clique em **Ver demonstração** para entrar com os dados da Marina.

---

## Instalação

Requer **Python 3.11** ou mais novo.

<details open>
<summary><b>Windows (PowerShell)</b></summary>

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o `pip install` der erro de certificado (`CERTIFICATE_VERIFY_FAILED`), instale pelo pip do Python global, apontando para o ambiente:

```powershell
python -m pip --python .venv\Scripts\python.exe install --upgrade pip
python -m pip --python .venv\Scripts\python.exe install -r requirements.txt
```

</details>

<details>
<summary><b>Linux</b></summary>

```bash
bash scripts/setup_linux.sh
source .venv/bin/activate
```

O script instala um Python 3.11 com o `uv`, sem `sudo`. Em máquinas com ROS, rode também `unset PYTHONPATH` depois de ativar o ambiente.

</details>

<details>
<summary><b>Mac</b></summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

</details>

---

## Configurar a IA

| Modo | O que precisa | Como rodar |
| --- | --- | --- |
| **Modo falso** | Nada | `IA_FAKE=1`: respostas fixas de `dados/falso/` |
| **Gemini** (padrão) | `GEMINI_API_KEY` | `streamlit run streamlit_app.py` |
| **Claude** | `ANTHROPIC_API_KEY` | `IA_PROVEDOR=claude` + `streamlit run streamlit_app.py` |

Se a IA falhar durante o uso, as funções voltam sozinhas para o modo falso e registram um aviso em `ia.avisos`.

### Gemini (padrão, chave gratuita)

1. Crie a chave em [aistudio.google.com/apikey](https://aistudio.google.com/apikey).
2. Salve no Windows (nunca no código nem no grupo):

   ```powershell
   setx GEMINI_API_KEY "sua-chave"
   ```

3. Abra um terminal **novo**, ative o ambiente e rode `streamlit run streamlit_app.py`.

No Mac ou Linux: `export GEMINI_API_KEY="sua-chave"`. O plano gratuito tem limite por minuto: se aparecer o erro 429, espere um minuto.

### Claude

```powershell
setx ANTHROPIC_API_KEY "sua-chave"
```

Num terminal novo:

```powershell
$env:IA_PROVEDOR = "claude"
streamlit run streamlit_app.py
```

### Variáveis opcionais

| Variável | Padrão | Para quê |
| --- | --- | --- |
| `IA_MODELO_GEMINI` | `gemini-3.5-flash-lite` | Modelo do Gemini nas funções em geral |
| `IA_MODELO_GEMINI_SUBSTITUTO` | `gemini-3.5-flash` | Modelo do Gemini no substituto simulado |
| `IA_LIMITE_SUBSTITUTO_S` | `20` | Segundos de espera pelo modelo do substituto antes de tentar o Flash-Lite |
| `IA_MODELO` | `claude-opus-5-5` | Modelo do Claude |
| `IA_ESFORCO` | `low` | Esforço do Claude (`low`, `medium` ou `high`) |

---

## Roteiro da demo

1. **Início:** o termômetro da semana e a lista de choques de horário.
2. **Pedir ajuda:** responda *"o exame do meu pai na quinta"*. A IA escolhe a tarefa, as regras mostram quem pode assumir, e o pedido sai pronto. Clique em **Assumiu** e veja o termômetro cair.
3. **Substituição:** combine a cobertura e clique em **Testar o guia**. O substituto simulado aponta o que falta, e o envio pelo WhatsApp fica travado até as respostas.

Teste do jurado: escreva *"não aguento mais"* no check-in (aparece apoio e o check-in segue) ou peça ajuda com a natação do Léo (só pessoas autorizadas podem buscar uma criança).

---

## Testes e avaliação da IA

**Regras** (sem chave):

```bash
pytest
```

**Só a IA**, com o relato da Marina e o tempo de cada etapa:

```bash
python -m ia.teste_rapido
```

**Avaliação com gabarito** (precisa de chave e leva uns 2 minutos): 10 relatos e 5 guias com uma lacuna conhecida. Gera `dados/avaliacao/resultados.md`, de onde saem os números do pitch.

```bash
python dados/avaliacao/avaliar.py
```

---

## Estrutura do projeto

```text
cuidAI/
├── streamlit_app.py      # entrada do app e navegação
├── contratos.py          # formatos compartilhados: Pessoa, Tarefa, Guia, Lacuna...
├── app/                  # telas do Streamlit e ponte.py (telas -> regras e IA)
├── ia/                   # chamadas ao Gemini e ao Claude, prompts e schemas
├── logica/               # regras testadas: termômetro, choques, quem pode, crise
├── dados/                # cenário fictício, modo falso, relatos e avaliação
└── scripts/              # instalação no Linux
```

| Pasta | Responsável |
| --- | --- |
| `ia/` | Pessoa 1 |
| `app/` e `streamlit_app.py` | Pessoa 2 |
| `logica/` | Pessoa 3 |
| `dados/` e `README.md` | Pessoa 4 |
| `contratos.py` | Pessoas 1 e 3, mudança só avisando |

Regras para agentes de código (Claude Code, Cursor etc.): [`AGENTS.md`](AGENTS.md).

---

## Segurança e limites

- **Crise:** frases de risco claro param o check-in e mostram o CVV (188) e o SAMU (192). Cansaço comum, como *"não aguento mais"*, só mostra apoio. Lista fixa, sem IA.
- **Criança:** tarefa com criança só é sugerida a quem tem autorização. Sem autorizado, a tela mostra "ninguém apto".
- **Guia:** nada é enviado sem a cuidadora aprovar, e o guia só libera sem pergunta aberta.
- **Não é** terapia, diagnóstico nem orientação médica. O termômetro descreve fatos que a cuidadora contou.
- **Privacidade:** só a cuidadora tem cadastro; quem cobre recebe só o guia da tarefa.

---

## Ferramentas e modelos

| Uso | Ferramenta |
| --- | --- |
| IA padrão | Gemini 3.5 Flash-Lite e Gemini 3.5 Flash (substituto simulado), via Google AI Studio, SDK `google-genai` |
| IA alternativa | Claude Opus 5.5 (`claude-opus-5-5`), via API da Anthropic, SDK oficial em Python |
| Interface | Streamlit |
| Ficha em Word | `python-docx` |
| Testes | `pytest` |

Na submissão, declarar o modelo usado de fato na demo.
