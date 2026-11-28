# cuidAI (app Flutter)

App da cuidadora: Início, Pessoas (fichas), Rotina (relato por voz → IA), Remédios e Substituição (guia no WhatsApp + perguntas).
A lógica e a IA continuam em Python: o app chama a API em `api/main.py`.

```bash
# 1. API (na raiz do repo)
pip install -r requirements.txt
IA_FAKE=1 uvicorn api.main:app --host 0.0.0.0 --port 8000

# 2. App
cd mobile
flutter pub get
flutter run -d chrome          # ou um emulador Android / celular
# Web pronto servido pela própria API: flutter build web  → abre em http://localhost:8000
```

No celular físico, ajuste o endereço do servidor em Perfil (ex.: `http://192.168.0.10:8000/api`).
Dados fictícios; não substitui orientação médica.

## Transcrição por voz

No navegador, o app grava o áudio e o servidor transcreve com Whisper local (`api/transcricao.py`, português, sem chave). O modelo `small` (~460 MB) é baixado na primeira gravação; para algo mais leve use `WHISPER_MODELO=base`. No celular, usa o reconhecimento de voz do próprio aparelho.

## IA para organizar o relato

Com `GEMINI_API_KEY` no ambiente da API (gratuita em https://aistudio.google.com/apikey), o Gemini entende o relato falado do jeito que vier: correções, "minha mãe", "ela", "amanhã". Nunca coloque a chave no código.

Sem chave do Gemini/Anthropic, o servidor usa o leitor (`api/leitor.py`) para achar dia, horário e pessoa, e uma IA local gratuita ([Ollama](https://ollama.com)) para escrever título e detalhes:

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:3b
```

Sem o Ollama, os itens saem só do leitor (títulos mais crus).

## Deploy na Vercel

A Vercel roda a API (`api/main.py`, configurada no `pyproject.toml`) e serve o app web da pasta `public/`.
O site Streamlit não roda na Vercel.

1. Na Vercel, em Settings → Environment Variables, crie `GEMINI_API_KEY`.
2. Depois de mudar o app, atualize o `public/` e faça o commit:
   `cd mobile && flutter build web --release && rm -rf ../public && cp -r build/web ../public`

Na Vercel, a transcrição usa o Gemini, porque o Whisper e o Ollama não rodam lá.
