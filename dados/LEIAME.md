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
| `falso/substituto_simulado.json` | As 3 lacunas: jejum, laboratório e pedido médico |
| `falso/ler_foto.json` | O que sai da foto do pedido impresso |

## Convenções que o cálculo precisa seguir

`contratos.py` não tem um campo de tipo, então o cenário usa estas regras. Pessoa 3: confira se `calcular_carga` segue as mesmas.

- **Tarefa de cuidado:** `pessoa_cuidada` é alguém da família que não é a Marina (José ou Léo).
- **Compromisso da própria Marina:** `pessoa_cuidada` é `"Marina"`. Fica fora das horas de cuidado e do total de tarefas. O trabalho entra só nos choques; a consulta, só no autocuidado.
- **Só dela:** tarefa de cuidado com `status` igual a `so_dela` ou `sem_responsavel`. Se ninguém aceitou, a tarefa continua com ela.
- **Autocuidado adiado:** compromisso da Marina com `adiada: true`.
- **Choque:** duas tarefas no mesmo dia que se sobrepõem, com folga de 30 minutos, e que **continuam com a Marina** (os compromissos dela e as tarefas só dela). Tarefa coberta por outra pessoa não choca. Tarefas sem horário (`inicio: null`) não chocam.

## Números que a demo precisa mostrar

Com o cenário e as 3 tarefas extraídas do relato:

| Momento | Horas de cuidado | Tarefas só dela | Choques | Autocuidado adiado |
| --- | --- | --- | --- | --- |
| Depois do relato | 23 h (1.380 min) | 9 de 12 | 2 (trabalho × exame; trabalho × Léo) | 1 |
| João aceita o exame; Ana recusa o Léo | 23 h | 8 de 12 | 1 (trabalho × Léo) | 1 |

Os choques de quinta: o trabalho vai das 7h às 14h, o exame das 8h às 9h30 e a busca do Léo das 12h às 12h30. Nenhuma outra tarefa da semana se sobrepõe.

## Ainda falta

- `relatos/`: 10 relatos bagunçados, cada um com gabarito escrito antes de rodar a IA.
- `avaliacao/`: 5 guias com uma lacuna conhecida e a tabela de resultados.
