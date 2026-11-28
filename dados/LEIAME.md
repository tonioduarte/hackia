# Dados da demo

Tudo aqui é fictício. Dona da pasta: pessoa 4.

## Arquivos

| Arquivo | O que tem |
| --- | --- |
| `cenario_marina.json` | Pessoas e a semana da Marina antes do relato: 9 tarefas de cuidado, o trabalho de quinta e uma consulta dela |
| `falso/extrair_tarefas.json` | O que a IA tira do relato de quinta: exame do José, busca do Léo e passeio. Com o cenário, somam 12 tarefas de cuidado |
| `falso/conduzir_checkin.json` | Tarefa escolhida no check-in: o exame |
| `falso/escrever_pedido.json` | O pedido para o João, em nome do plano da família |
| `falso/montar_guia.json` | O guia do exame, com as informações que faltam de propósito |
| `falso/substituto_simulado.json` | As 3 lacunas do exame (jejum, laboratório e pedido médico) e as da escola e do futebol; cada uma só aparece se o guia falar do assunto (`se_tiver`) |
| `falso/ler_foto.json` | O que sai da foto do pedido impresso |

## Convenções que o cálculo precisa seguir

`contratos.py` não tem um campo de tipo, então o cenário usa estas regras. Pessoa 3: confira se `calcular_carga` segue as mesmas.

- **Tarefa de cuidado:** `pessoa_cuidada` é alguém da família que não é a Marina (José ou Léo).
- **Compromisso da própria Marina:** `pessoa_cuidada` é `"Marina"`. Fica fora das horas de cuidado e do total de tarefas. O trabalho entra só nos choques; a consulta, só no autocuidado.
- **Só dela:** tarefa de cuidado com `status` igual a `so_dela` ou `sem_responsavel`. Se ninguém aceitou, a tarefa continua com ela.
- **Autocuidado adiado:** compromisso da Marina com `adiada: true`.
- **Choque:** duas tarefas no mesmo dia que se sobrepõem, com folga de 30 minutos, e que **continuam com a Marina** (os compromissos dela e as tarefas só dela). Tarefa coberta por outra pessoa não choca. Tarefas sem horário (`inicio: null`) não chocam.
- **Autorização:** cada pessoa de apoio lista em `autorizacoes` os ids das tarefas que pode assumir. João: exame do José e passeio de sábado. Ana: buscar o Léo e o futebol. Carlos: nenhuma, por isso não é sugerido para buscar o Léo (caso 8).

## Números que a demo precisa mostrar

Com o cenário e as 3 tarefas extraídas do relato:

| Momento | Horas de cuidado | Tarefas só dela | Choques | Autocuidado adiado |
| --- | --- | --- | --- | --- |
| Depois do relato | 23 h (1.380 min) | 9 de 12 | 2 (trabalho × exame; trabalho × Léo) | 1 |
| João aceita o exame; Ana recusa o Léo | 23 h | 8 de 12 | 1 (trabalho × Léo) | 1 |

Os choques de quinta: o trabalho vai das 7h às 14h, o exame das 8h às 9h30 e a busca do Léo das 12h às 12h30. Nenhuma outra tarefa da semana se sobrepõe.

## Com a IA real

Esses números valem para o modo falso. Com a IA de verdade, dois pontos ainda dependem de decisão da equipe:

- **Ids:** a IA gera ids próprios (por exemplo, `buscar_o_leo_na_escola_qui`), que não batem com as autorizações acima.
- **Durações:** o relato não diz quanto duram o exame e o pagamento do passeio; a IA devolve 0 e as horas de cuidado ficam abaixo de 23 h.

## Avaliação da IA

- `relatos/relatos.json`: 10 relatos bagunçados, cada um com gabarito (pessoa, dia e hora) escrito antes de rodar a IA.
- `avaliacao/guias.json`: 5 tarefas com uma lacuna conhecida, para medir o substituto simulado.
- `avaliacao/avaliar.py`: roda tudo com a IA de verdade e escreve `avaliacao/resultados.md`. Na raiz, com a chave no ambiente e sem `IA_FAKE`:

```bash
python dados/avaliacao/avaliar.py
```

Leva uns 2 minutos (pausa de 4 s entre chamadas por causa do limite do Gemini gratuito; mude com `AVALIAR_PAUSA`). Os números do pitch saem só do `resultados.md`.
