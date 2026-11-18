# Teste de acerto do método (backtest)

Gerado em 18/11/2026 por `scripts/backtest.py` (seção 4.7 e calibração da seção 5). Resultados completos em `dados/backtest.json`.
Este script só lê a base e não muda parâmetros. A mistura vigente em config/ é decisão do usuário (18/11/2026: 70/30 no Delegado e, desde a E15, 70/30 também na linha OI, as melhores deste teste); a coluna e o texto "mistura atual" mostram o que estava em config/ ao gerar. Mudar mistura ou recência exige autorização (seção 2).

## Como foi feito

- Prova-alvo: cada prova Cebraspe do cargo aplicada desde 2022 (Delegado) e 2021 (linha OI). A prova real é a distribuição das suas questões por disciplina, em % do total.
- Previsão com o mesmo método do modelo: lado Cebraspe = 50% da média simples das provas/editais recentes (até 1 ano antes do alvo) + 50% da média ponderada por recência; regra de presença (só disciplinas que apareceram nas recentes); lado FGV = método da seção 4.2; mistura `Cebraspe/FGV`.
- Variante principal: só provas aplicadas **até o ano do alvo** (sem a própria). Variante "todas as demais": leitura literal da seção 5 (inclui provas posteriores ao alvo, que na época não existiam).
- Recência deslocada: a idade da prova em relação ao alvo é lida na tabela de `config/recencia.json` como se o alvo fosse 2026; anos sem peso na tabela FGV (2016–2020) por interpolação linear, só neste teste.
- Erro = **questões fora do lugar em 100** = ½ Σ |previsto − real| por disciplina (0 = acerto perfeito; 100 = nada em comum).
- Conferência do recálculo com todas as provas: diferença máxima de 0,005 ponto para `CEBRASPE_MEDIA` e 0,544 ponto para `FGV_GERAL` (a diferença é a exceção registrada do PC-PR 2026 Delegado: no cenário, a estrutura do edital dá ML 5; na base, a questão 98 está em CRIM, então o recálculo dá ML 4 + CRIM 1).

## Delegado

Mistura atual: **70/30** (Cebraspe/FGV). Melhor no teste principal: **75/25** (erro médio 26,89 × 26,91 da mistura atual).

Questões fora do lugar em 100, por mistura Cebraspe/FGV (variante principal):

| Prova-alvo | Ano | Formato | Provas Cebraspe usadas | FGV usadas | 100/0 | 90/10 | 75/25 | 60/40 | 50/50 | 25/75 | 0/100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PCES22_DEL | 2022 | mc5 | 7 | 2 | 31,4 | 32,2 | 33,4 | 34,5 | 35,3 | 37,2 | 39,2 |
| PCPB21_DEL | 2022 | mc5 | 7 | 2 | 23,9 | 22,7 | 21,3 | 20,5 | 20,4 | 20,6 | 22,3 |
| PCRJ21_DEL | 2022 | mc5 | 7 | 2 | 32,0 | 31,3 | 30,2 | 29,2 | 28,5 | 26,7 | 25,5 |
| PCRO22_DEL | 2022 | mc5 | 7 | 2 | 25,9 | 25,1 | 24,0 | 24,0 | 24,0 | 24,4 | 26,8 |
| PCAL22_DEL | 2023 | ce | 8 | 2 | 24,7 | 25,9 | 27,8 | 30,0 | 31,7 | 36,1 | 40,4 |
| PCCE25_DEL | 2025 | mc5 | 9 | 4 | 29,8 | 29,7 | 29,6 | 29,5 | 29,4 | 29,2 | 29,1 |
| PCDF26_DEL | 2026 | ce | 11 | 5 | 26,7 | 26,4 | 26,1 | 26,4 | 26,6 | 27,3 | 28,5 |
| PCMA26_DEL | 2026 | mc5 | 11 | 5 | 24,3 | 23,6 | 22,7 | 22,5 | 22,6 | 22,8 | 23,3 |
| **Média** | | | | | **27,33** | **27,10** | **26,89** | **27,07** | **27,31** | **28,05** | **29,38** |

Comparação de variantes (erro médio; mistura atual × melhor mistura de cada variante):

| Variante | Mistura atual | Melhor mistura | Erro na melhor |
|---|---|---|---|
| Principal (até o ano do alvo; previsão 50/50; presença; recência deslocada) | 26,91 | 75/25 | 26,89 |
| Todas as demais provas (seção 5, literal) | 26,69 | 70/30 | 26,69 |
| Sem a regra de presença | 27,45 | 60/40 | 27,40 |
| Lado Cebraspe só pela média ponderada (sem os 50% de recentes) | 26,53 | 80/20 | 26,45 |
| Sem peso de recência (todas as provas com o mesmo peso) | 26,73 | 75/25 | 26,71 |
| Recência pelo ano absoluto (sem deslocar para o alvo) | 26,98 | 75/25 | 26,96 |

Para comparar: copiar a última prova Cebraspe anterior ao alvo erra **37,27**; duas provas Cebraspe recentes do cargo diferem entre si, em média, **34,26** (de 21,2 a 44,0). O erro do método (mistura atual) fica abaixo das duas referências.

Disciplinas com maior erro médio na mistura atual (pontos em 100; positivo = previu mais do que caiu):

| Disciplina | Erro absoluto médio | Viés médio |
|---|---|---|
| LP | 5,06 | -1,31 |
| CRIM | 4,45 | +0,46 |
| DA | 3,86 | +0,08 |
| REG | 3,77 | -0,17 |
| DC | 3,74 | +1,27 |
| DH | 3,60 | +0,65 |
| DAMB | 3,40 | -0,17 |
| DCIV | 3,19 | -2,06 |

## Oficial Investigador (linha agente/investigador/escrivão)

Mistura atual: **70/30** (Cebraspe/FGV). Melhor no teste principal: **70/30** (erro médio 29,44 × 29,44 da mistura atual).

Questões fora do lugar em 100, por mistura Cebraspe/FGV (variante principal):

| Prova-alvo | Ano | Formato | Provas Cebraspe usadas | FGV usadas | 100/0 | 90/10 | 75/25 | 60/40 | 50/50 | 25/75 | 0/100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PCAL21_AGT | 2021 | ce | 11 | 2 | 27,1 | 27,0 | 27,0 | 27,6 | 28,3 | 30,9 | 33,9 |
| PCAL21_ESC | 2021 | ce | 11 | 2 | 25,4 | 25,2 | 25,3 | 26,1 | 27,1 | 30,0 | 33,5 |
| PCDF19_ESC | 2021 | ce | 11 | 2 | 28,9 | 28,1 | 26,9 | 25,7 | 24,9 | 23,0 | 24,3 |
| PCDF20_AGT | 2021 | ce | 11 | 2 | 30,5 | 28,8 | 26,3 | 24,7 | 24,5 | 25,7 | 27,0 |
| PCSE21_AGT | 2021 | ce | 11 | 2 | 25,9 | 25,8 | 26,2 | 26,6 | 26,9 | 28,3 | 30,4 |
| PCSE21_ESC | 2021 | ce | 11 | 2 | 31,0 | 31,1 | 31,9 | 32,7 | 33,2 | 34,9 | 37,2 |
| PCPB21_AGT | 2022 | mc5 | 15 | 6 | 37,8 | 38,2 | 38,8 | 39,4 | 39,7 | 40,7 | 41,7 |
| PCPB21_ESC | 2022 | mc5 | 15 | 6 | 40,7 | 41,1 | 41,6 | 42,2 | 42,6 | 43,5 | 44,4 |
| PCRO22_AGT | 2022 | mc5 | 15 | 6 | 27,5 | 26,5 | 25,2 | 24,8 | 24,5 | 24,9 | 26,3 |
| PCRO22_ESC | 2022 | mc5 | 15 | 6 | 27,5 | 26,5 | 25,2 | 25,1 | 25,2 | 25,9 | 27,3 |
| **Média** | | | | | **30,23** | **29,82** | **29,45** | **29,48** | **29,70** | **30,78** | **32,61** |

Comparação de variantes (erro médio; mistura atual × melhor mistura de cada variante):

| Variante | Mistura atual | Melhor mistura | Erro na melhor |
|---|---|---|---|
| Principal (até o ano do alvo; previsão 50/50; presença; recência deslocada) | 29,44 | 70/30 | 29,44 |
| Todas as demais provas (seção 5, literal) | 30,06 | 40/60 | 29,91 |
| Sem a regra de presença | 30,19 | 80/20 | 30,09 |
| Lado Cebraspe só pela média ponderada (sem os 50% de recentes) | 29,63 | 70/30 | 29,63 |
| Sem peso de recência (todas as provas com o mesmo peso) | 29,55 | 75/25 | 29,53 |
| Recência pelo ano absoluto (sem deslocar para o alvo) | 29,43 | 70/30 | 29,43 |

Para comparar: copiar a última prova Cebraspe anterior ao alvo erra **29,72**; duas provas Cebraspe recentes do cargo diferem entre si, em média, **37,31** (de 2,0 a 55,0). O erro do método (mistura atual) fica abaixo das duas referências.

Disciplinas com maior erro médio na mistura atual (pontos em 100; positivo = previu mais do que caiu):

| Disciplina | Erro absoluto médio | Viés médio |
|---|---|---|
| LPE | 5,83 | +0,19 |
| CONT | 5,36 | -1,24 |
| DP | 4,87 | +0,70 |
| ARQ | 3,92 | -1,34 |
| DA | 3,52 | +1,79 |
| EST | 3,43 | -1,85 |
| REG | 3,36 | -1,56 |
| INF | 3,22 | -0,67 |

## Leitura e limites

- Poucas provas-alvo (Delegado 8, linha OI 5) e formatos diferentes (C/E × múltipla escolha): diferenças de menos de 1 ponto entre misturas não são conclusivas.
- Linha OI: nenhuma prova Cebraspe depois de 2022; o teste não mede o efeito dos editais de 2026.
- A classificação Cebraspe da linha OI usa subtemas largos, mas isso não afeta o teste (que é por disciplina).
- A prova do PC-TO será de outro estado e de 2026/27: o teste mede o método, não garante o acerto no TO.
