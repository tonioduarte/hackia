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
