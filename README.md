<div align="center">

<img src="app/assets/logo.png" alt="Logo do cuidAI" width="140">

# cuidAI

**Quem cuida de todos raramente pede ajuda.**

O cuidAI mostra o peso da semana de quem cuida de filhos e pais idosos, transforma esse peso em pedidos de ajuda concretos e entrega a quem aceitar um guia **testado antes**, para que nada se perca na passagem.

Hack IA Brasil · Eixo **Saúde** · Todos os dados da demo são fictícios

</div>

---

## Sumário

- [O problema e o impacto](#o-problema-e-o-impacto)
- [Como funciona](#como-funciona)
- [O que é inovador](#o-que-é-inovador)
- [Como seria aplicado na vida real](#como-seria-aplicado-na-vida-real)
- [Rodar em 1 minuto](#rodar-em-1-minuto)
- [App Flutter e API (opcional)](#app-flutter-e-api-opcional)
- [Instalação](#instalação)
- [Configurar a IA](#configurar-a-ia)
- [Roteiro da demo](#roteiro-da-demo)
- [Testes e avaliação da IA](#testes-e-avaliação-da-ia)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Segurança e limites](#segurança-e-limites)
- [Ferramentas, modelos e APIs](#ferramentas-modelos-e-apis)

---

## O problema e o impacto

A **geração sanduíche** cuida dos filhos e dos pais idosos ao mesmo tempo. No Brasil, são **955 mil pessoas**, e **60,2% são mulheres**. Dessas cuidadoras, **33,6% estão fora do mercado de trabalho**, contra 6,1% de quem não cuida. A renda delas é **34,4% menor** (FGV IBRE, Janaína Feijó, com dados da PNAD Contínua do 4º tri. de 2023).

O peso não aparece porque fica na cabeça de uma pessoa só. Quando ela adoece ou precisa faltar, ninguém sabe o horário do remédio, o jejum do exame ou quem pode buscar a criança. A ajuda até existe, mas se perde na passagem.

**Impacto esperado:** a cuidadora vê o próprio peso em números, pede ajuda de um jeito concreto (uma tarefa, um horário) e entrega a quem aceitar um guia que já foi testado. Assim, menos coisas ficam esquecidas, e quem cuida tem mais espaço para trabalhar, descansar e cuidar de si.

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

## O que é inovador

| Apps existentes | O que fazem | O que não fazem |
| --- | --- | --- |
| ianacare, CareCircle | Pedidos de ajuda e agenda compartilhada | Conferir se quem aceitou sabe fazer a tarefa |
| Cuidador APP | Escala de turnos de cuidadores | Ler a rotina como a família fala |

O que o cuidAI tem de novo:

1. **Rotina falada, não formulário.** A cuidadora conta a semana por voz, do jeito que fala (*"meu pai tem exame às oito, em jejum"*). A IA organiza o relato e mostra de qual frase saiu cada tarefa.
2. **Pedido concreto, não "me ajuda".** A IA escreve um pedido para **uma** tarefa, a uma pessoa que as regras dizem que pode assumir.
3. **Substituto simulado.** Antes de enviar, uma IA lê o guia **como se fosse quem vai cobrir** e pergunta o que travaria (*"o exame é em jejum desde que horas?"*). O guia só é liberado depois que essas perguntas são respondidas.
4. **IA onde ela ajuda, regras onde é preciso garantir.** Crise, autorização para buscar criança e choques de horário são decididos por regras testadas, nunca pela IA.

---

## Como seria aplicado na vida real

- **Quem usa:** a cuidadora principal, no celular. Quem cobre (irmão, vizinha, cuidadora contratada) não precisa instalar nada, porque recebe o guia pelo **WhatsApp**.
- **Quando:** na semana normal, para enxergar o peso e dividir tarefas, e na ausência (doença, viagem, plantão), para passar o bastão sem perder informação.
- **Caminhos de chegada:** agentes comunitários e equipes da **Estratégia Saúde da Família (SUS)**, que já acompanham idosos dependentes e suas famílias, além de CRAS, associações de cuidadores e RH de empresas, como apoio a funcionárias que cuidam.
- **Próximos passos:** testar com cuidadoras reais, ligar o envio pelo WhatsApp (o bot já existe em `bot/`) e permitir que quem cobre responda ao guia, atualizando o painel.

---

## Rodar em 1 minuto

O caminho principal de teste é o **site em Streamlit**, que tem o fluxo completo. Abaixo, ele roda sem chave de API, com respostas fixas (modo falso). Para ver a IA de verdade, siga [Configurar a IA](#configurar-a-ia).

Requisitos: **Git** e **Python 3.11 ou 3.12**.

**Windows (PowerShell):**

```powershell
git clone https://github.com/tonioduarte/hackia.git
cd hackia
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:IA_FAKE = "1"
streamlit run streamlit_app.py
```

**Linux ou Mac:**

```bash
git clone https://github.com/tonioduarte/hackia.git
cd hackia
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export IA_FAKE=1
streamlit run streamlit_app.py
```

O navegador abre em **http://localhost:8501**. Na página inicial, clique em **Ver demonstração** para entrar com os dados da Marina, a cuidadora fictícia. Depois, siga o [Roteiro da demo](#roteiro-da-demo).

> Use o `requirements.txt` para rodar localmente. O `pyproject.toml` serve só para o deploy na Vercel e exige Python 3.12.

---

## App Flutter e API (opcional)

Além do site, existe um **app de celular em Flutter** (`mobile/`) que conversa com uma **API em FastAPI** (`api/`). No app estão as telas Início, Pessoas, Rotina por voz, Remédios e Substituição. O app compilado para a web fica em `public/` e é publicado na Vercel junto com a API.

**Versão online:** [hackai-iota.vercel.app](https://hackai-iota.vercel.app). Abre no navegador, sem instalar nada.

**Para rodar localmente** (precisa do [Flutter](https://docs.flutter.dev/get-started/install)), com o ambiente Python ativo:

```bash
# Terminal 1: API (na raiz do repositório)
export GEMINI_API_KEY="sua-chave"        # ou: export IA_FAKE=1
uvicorn api.main:app --host 0.0.0.0 --port 8000

# Terminal 2: app
cd mobile
flutter pub get
flutter run -d chrome
```

No celular físico, ajuste o endereço do servidor em **Perfil** (por exemplo, `http://192.168.0.10:8000/api`). Mais detalhes, como a transcrição de voz com Whisper e a IA local com Ollama, estão em [`mobile/README.md`](mobile/README.md).

---

## Instalação

Requer **Python 3.11 ou 3.12**. Rode os comandos na raiz do repositório, depois do `git clone`.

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
| `WHISPER_MODELO` | `small` | Modelo do Whisper local para transcrever a voz (API) |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` | nenhum | Só para o bot de WhatsApp (`python -m bot.whatsapp`); veja o início de `bot/whatsapp.py` |

Resumo para os jurados: **sem nenhuma variável**, use `IA_FAKE=1`. Para ver a IA de verdade, basta **`GEMINI_API_KEY`**.

---

## Roteiro da demo

No site em Streamlit, depois de clicar em **Ver demonstração**:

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
hackia/
├── streamlit_app.py      # site (Streamlit): entrada e navegação
├── contratos.py          # formatos compartilhados: Pessoa, Tarefa, Guia, Lacuna...
├── app/                  # telas do Streamlit e ponte.py (telas -> regras e IA)
├── ia/                   # chamadas ao Gemini e ao Claude, prompts e schemas
├── logica/               # regras testadas: termômetro, choques, quem pode, crise
├── api/                  # API FastAPI usada pelo app Flutter (e pela Vercel)
├── mobile/               # código do app Flutter
├── public/               # app Flutter já compilado para a web (servido na Vercel)
├── bot/                  # bot de WhatsApp (Twilio Sandbox) e modo console
├── dados/                # cenário fictício, modo falso, relatos e avaliação
└── scripts/              # instalação no Linux
```

Regras para agentes de código (Claude Code, Cursor etc.): [`AGENTS.md`](AGENTS.md).

---

## Segurança e limites

- **Crise:** frases de risco claro param o check-in e mostram o CVV (188) e o SAMU (192). Cansaço comum, como *"não aguento mais"*, só mostra apoio. Lista fixa, sem IA.
- **Criança:** tarefa com criança só é sugerida a quem tem autorização. Sem autorizado, a tela mostra "ninguém apto".
- **Guia:** nada é enviado sem a cuidadora aprovar, e o guia só libera sem pergunta aberta.
- **Não é** terapia, diagnóstico nem orientação médica. O termômetro descreve fatos que a cuidadora contou.
- **Privacidade:** só a cuidadora tem cadastro; quem cobre recebe só o guia da tarefa.

---

## Ferramentas, modelos e APIs

| Uso | Ferramenta |
| --- | --- |
| IA padrão | **Gemini 3.5 Flash-Lite** (organizar o relato, check-in, pedido) e **Gemini 3.5 Flash** (substituto simulado), pela **API do Google AI Studio** com o SDK `google-genai` |
| IA alternativa | **Claude Opus 5.5** (`claude-opus-5-5`), pela **API da Anthropic** com o SDK oficial em Python |
| Transcrição de voz | Whisper local (`faster-whisper`) e, na Vercel, o Gemini |
| IA local sem chave (opcional) | Ollama com `qwen2.5:3b`, para o app Flutter |
| Site | Streamlit |
| App de celular | Flutter (Dart) |
| API | FastAPI + Uvicorn |
| Hospedagem | Vercel (API + app web) |
| WhatsApp | API da Twilio (Sandbox) |
| Ficha em Word | `python-docx` |
| Testes | `pytest` |
| Apoio ao desenvolvimento | Claude Code e Devin |

Na demo, o modelo usado de fato foi o **Gemini** (Flash-Lite e Flash).
