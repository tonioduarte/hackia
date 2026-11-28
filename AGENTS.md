# Regras para agentes de código (Claude Code, Cursor etc.)

1. Leia `PLANO.md` (o plano do hackathon) e `contratos.py` antes de começar.
2. Mexa só na pasta que a pessoa indicar no pedido:
   - `ia/`: pessoa 1
   - `app/` e `streamlit_app.py`: pessoa 2
   - `logica/`: pessoa 3
   - `dados/` e `README.md`: pessoa 4
3. Não altere `contratos.py`. Se precisar de mudança, pare e avise; só as pessoas 1 e 3 mudam, avisando no grupo.
4. A IA interpreta e escreve; as regras em `logica/` calculam e decidem. Não coloque contas, horários ou "quem pode" dentro de prompts.
5. Toda função da IA precisa funcionar com `IA_FAKE=1`, lendo `dados/falso/<nome da função>.json`.
6. Nunca escreva chaves de API no código. Use `ANTHROPIC_API_KEY` do ambiente.
7. Todos os dados são fictícios. Nada de orientação médica, receitas ou diagnóstico.
8. Antes de terminar, rode `pytest` e `IA_FAKE=1 streamlit run streamlit_app.py`.
