# Teste de acerto do método (backtest)

Gerado em 18/11/2026 por `scripts/backtest.py` (seção 4.7 e calibração da seção 5). Resultados completos em `dados/backtest.json`.
Este script só lê a base e não muda parâmetros. A mistura vigente em config/ é decisão do usuário (18/11/2026: 70/30 no Delegado e 90/10 na linha OI, as melhores deste teste); a coluna e o texto "mistura atual" mostram o que estava em config/ ao gerar. Mudar mistura ou recência exige autorização (seção 2).

## Como foi feito

- Prova-alvo: cada prova Cebraspe do cargo aplicada desde 2022 (Delegado) e 2021 (linha OI). A prova real é a distribuição das suas questões por disciplina, em % do total.
- Previsão com o mesmo método do modelo: lado Cebraspe = 50% da média simples das provas/editais recentes (até 1 ano antes do alvo) + 50% da média ponderada por recência; regra de presença (só disciplinas que apareceram nas recentes); lado FGV = método da seção 4.2; mistura `Cebraspe/FGV`.
- Variante principal: só provas aplicadas **até o ano do alvo** (sem a própria). Variante "todas as demais": leitura literal da seção 5 (inclui provas posteriores ao alvo, que na época não existiam).
- Recência deslocada: a idade da prova em relação ao alvo é lida na tabela de `config/recencia.json` como se o alvo fosse 2026; anos sem peso na tabela FGV (2016–2020) por interpolação linear, só neste teste.
- Erro = **questões fora do lugar em 100** = ½ Σ |previsto − real| por disciplina (0 = acerto perfeito; 100 = nada em comum).
- Conferência do recálculo com todas as provas: diferença máxima de 0,005 ponto para `CEBRASPE_MEDIA` e 0,544 ponto para `FGV_GERAL` (a diferença é a exceção registrada do PC-PR 2026 Delegado: no cenário, a estrutura do edital dá ML 5; na base, a questão 98 está em CRIM, então o recálculo dá ML 4 + CRIM 1).

## Delegado

Mistura atual: **70/30** (Cebraspe/FGV). Melhor no teste principal: **70/30** (erro médio 27,22 × 27,22 da mistura atual).

Questões fora do lugar em 100, por mistura Cebraspe/FGV (variante principal):

| Prova-alvo | Ano | Formato | Provas Cebraspe usadas | FGV usadas | 100/0 | 90/10 | 75/25 | 60/40 | 50/50 | 25/75 | 0/100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PCES22_DEL | 2022 | mc5 | 4 | 2 | 33,3 | 33,9 | 34,8 | 35,7 | 36,3 | 37,7 | 39,2 |
| PCPB21_DEL | 2022 | mc5 | 4 | 2 | 25,0 | 23,9 | 22,8 | 21,6 | 21,1 | 21,0 | 22,3 |
| PCRJ21_DEL | 2022 | mc5 | 4 | 2 | 32,1 | 31,1 | 29,6 | 28,7 | 28,1 | 26,5 | 25,5 |
| PCRO22_DEL | 2022 | mc5 | 4 | 2 | 25,9 | 25,1 | 24,0 | 23,6 | 23,7 | 24,4 | 26,8 |
| PCAL22_DEL | 2023 | ce | 5 | 2 | 24,3 | 25,5 | 27,7 | 30,0 | 31,7 | 36,0 | 40,4 |
| PCCE25_DEL | 2025 | mc5 | 6 | 4 | 31,0 | 30,7 | 30,3 | 29,9 | 29,6 | 29,4 | 29,1 |
| PCDF26_DEL | 2026 | ce | 8 | 5 | 27,2 | 26,8 | 26,4 | 26,5 | 26,7 | 27,4 | 28,5 |
| PCMA26_DEL | 2026 | mc5 | 8 | 5 | 24,6 | 23,6 | 22,5 | 22,3 | 22,4 | 22,7 | 23,3 |
| **Média** | | | | | **27,93** | **27,59** | **27,26** | **27,28** | **27,45** | **28,13** | **29,38** |

Comparação de variantes (erro médio; mistura atual × melhor mistura de cada variante):

| Variante | Mistura atual | Melhor mistura | Erro na melhor |
|---|---|---|---|
| Principal (até o ano do alvo; previsão 50/50; presença; recência deslocada) | 27,22 | 70/30 | 27,22 |
| Todas as demais provas (seção 5, literal) | 26,74 | 70/30 | 26,74 |
| Sem a regra de presença | 27,53 | 60/40 | 27,45 |
| Lado Cebraspe só pela média ponderada (sem os 50% de recentes) | 27,06 | 70/30 | 27,06 |
| Sem peso de recência (todas as provas com o mesmo peso) | 27,00 | 60/40 | 26,99 |
| Recência pelo ano absoluto (sem deslocar para o alvo) | 27,28 | 70/30 | 27,28 |

Para comparar: copiar a última prova Cebraspe anterior ao alvo erra **37,27**; duas provas Cebraspe recentes do cargo diferem entre si, em média, **34,26** (de 21,2 a 44,0). O erro do método (mistura atual) fica abaixo das duas referências.

Disciplinas com maior erro médio na mistura atual (pontos em 100; positivo = previu mais do que caiu):

| Disciplina | Erro absoluto médio | Viés médio |
|---|---|---|
| LP | 5,13 | -1,94 |
| CRIM | 4,53 | +0,35 |
| DC | 3,99 | +1,56 |
| DA | 3,98 | +0,03 |
| DH | 3,71 | +0,74 |
| REG | 3,67 | -0,47 |
| DAMB | 3,48 | -0,04 |
| DCIV | 3,21 | -1,79 |

## Oficial Investigador (linha agente/investigador/escrivão)

Mistura atual: **90/10** (Cebraspe/FGV). Melhor no teste principal: **90/10** (erro médio 26,77 × 26,77 da mistura atual).

Questões fora do lugar em 100, por mistura Cebraspe/FGV (variante principal):

| Prova-alvo | Ano | Formato | Provas Cebraspe usadas | FGV usadas | 100/0 | 90/10 | 75/25 | 60/40 | 50/50 | 25/75 | 0/100 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PCAL21_AGT | 2021 | ce | 7 | 2 | 9,2 | 9,5 | 11,1 | 13,2 | 14,7 | 19,1 | 24,7 |
| PCAL21_ESC | 2021 | ce | 7 | 2 | 9,6 | 10,0 | 11,7 | 13,9 | 15,4 | 19,7 | 24,9 |
| PCPB21_AGT | 2022 | mc5 | 10 | 6 | 38,3 | 38,5 | 38,8 | 39,1 | 39,3 | 40,4 | 41,7 |
| PCPB21_ESC | 2022 | mc5 | 10 | 6 | 39,5 | 39,9 | 40,6 | 41,3 | 41,8 | 43,6 | 45,5 |
| PCRO22_AGT | 2022 | mc5 | 10 | 6 | 37,4 | 35,9 | 33,9 | 33,0 | 32,5 | 31,6 | 32,0 |
| **Média** | | | | | **26,78** | **26,77** | **27,23** | **28,08** | **28,74** | **30,90** | **33,76** |

Comparação de variantes (erro médio; mistura atual × melhor mistura de cada variante):

| Variante | Mistura atual | Melhor mistura | Erro na melhor |
|---|---|---|---|
| Principal (até o ano do alvo; previsão 50/50; presença; recência deslocada) | 26,77 | 90/10 | 26,77 |
| Todas as demais provas (seção 5, literal) | 33,91 | 25/75 | 32,56 |
| Sem a regra de presença | 27,89 | 100/0 | 27,36 |
| Lado Cebraspe só pela média ponderada (sem os 50% de recentes) | 29,32 | 80/20 | 29,17 |
| Sem peso de recência (todas as provas com o mesmo peso) | 26,79 | 100/0 | 26,78 |
| Recência pelo ano absoluto (sem deslocar para o alvo) | 26,64 | 100/0 | 26,64 |

Para comparar: copiar a última prova Cebraspe anterior ao alvo erra **32,20**; duas provas Cebraspe recentes do cargo diferem entre si, em média, **41,37** (de 2,5 a 55,0). O erro do método (mistura atual) fica abaixo das duas referências.

Disciplinas com maior erro médio na mistura atual (pontos em 100; positivo = previu mais do que caiu):

| Disciplina | Erro absoluto médio | Viés médio |
|---|---|---|
| LPE | 7,12 | +0,74 |
| ARQ | 4,79 | -2,21 |
| CONT | 4,71 | -2,90 |
| INF | 3,57 | -1,52 |
| DH | 3,52 | +0,28 |
| REG | 3,45 | -0,29 |
| DA | 3,39 | +2,85 |
| ETI | 3,14 | +0,61 |

## Leitura e limites

- Poucas provas-alvo (Delegado 8, linha OI 5) e formatos diferentes (C/E × múltipla escolha): diferenças de menos de 1 ponto entre misturas não são conclusivas.
- Linha OI: nenhuma prova Cebraspe depois de 2022; o teste não mede o efeito dos editais de 2026.
- A classificação Cebraspe da linha OI usa subtemas largos, mas isso não afeta o teste (que é por disciplina).
- A prova do PC-TO será de outro estado e de 2026/27: o teste mede o método, não garante o acerto no TO.
