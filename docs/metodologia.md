# Metodologia dos radares PC-TO 2026

Como cada número dos radares e do planejador é calculado. Os valores abaixo são os vigentes em 18/11/2026 e vêm de `config/` (nenhum número do modelo fica no código). Mudar qualquer critério exige autorização do usuário, registrada com data na seção 16 do `CLAUDE.md`. O resultado é uma **estimativa probabilística, nunca garantia**: o edital do PC-TO ainda não saiu.

## 1. O que entra na base

- **Provas lidas** (`dados/provas/provas.json`, `questoes.csv`): 48 provas, 4.136 questões. Cada questão guarda só prova, número, disciplina, subtema, assunto (descritor curto), gabarito, situação do gabarito e status (normal ou anulada). **Nenhum enunciado ou alternativa é guardado.**
- **Taxonomia única** (`config/taxonomia.json`): disciplina → subtemas, a mesma lista para FGV e Cebraspe. Subtema novo só entra por decisão registrada. A disciplina segue o **conteúdo** da questão, não a seção do caderno.
- **Questão anulada** conta no total da prova e na disciplina (gabarito `X`); sai só da conferência de gabarito.
- **Conteúdo regional de outro estado** (REG e "Constituição do Estado ..." de outra UF) não entra no ranking de assuntos nem conta como presença para o TO.
- Prova com `uso = estrutura_edital` (PC-PR 2026) entra pela estrutura do edital, sem classificação de questões. Provas `parcial` alimentam só a estatística de assuntos. A Fundação Aroeira (TO 2014) **não entra em nenhum cálculo**: é referência de conteúdo local.

## 2. Peso de cada prova

`peso_prova = recência(banca, ano de aplicação) × peso do cargo`

| Item | Valores | Arquivo |
|---|---|---|
| Recência FGV | 2026 e 2025 = 1; 2024 = 0,9; 2023 = 0,75; 2022 = 0,6; 2021 = 0,5; 2015 = 0,25; 2014 = 0,2; 2013 = 0,15; 2012 = 0,12 | `recencia.json` |
| Recência Cebraspe | 2025–26 = 1; 2024 = 0,9167; 2023 = 0,8333; 2022 = 0,75; 2021 = 0,6875; 2020 = 0,625; 2019 = 0,5625; 2018 = 0,5; 2017 = 0,425; 2016 = 0,35 (pontos decididos + interpolação linear) | `recencia.json` |
| Peso do cargo | delegado, investigador/agente = 1; escrivão = 0,7; papiloscopista = 0,6; policial judicial = 0,5. Exceção: escrivão **do Cebraspe** = 1,0 | `pesos_cargo.json` |

Usa-se o **ano de aplicação** da prova, não o do edital. Ano sem peso na tabela é erro (o script para; nunca se inventa peso).

## 3. Participação por disciplina e faixas

1. `share(prova, disciplina) = questões da disciplina ÷ total da prova`.
2. Média ponderada pelos pesos de prova.
3. Suavização: `0,85 × share + 0,15 × presença ÷ soma(presença)` (presença = fração ponderada das provas em que a disciplina apareceu).
4. Resultado × 100 = **questões esperadas em 100**; no radar, recalculado para o total real (100 no Delegado, 80 no Oficial Investigador).
5. **Faixas** em % da prova: **A ≥ 7,3%**, **B ≥ 4,0%**, **C** abaixo (`faixas.json`).

## 4. Cenário-hipótese do PC-TO (padrão dos radares)

1. **Previsão Cebraspe** = 50% da média simples das provas e editais Cebraspe recentes + 50% da média ponderada por recência de todas as provas Cebraspe do cargo.
2. **Mistura com a FGV**: **Delegado 70% Cebraspe + 30% FGV; Oficial Investigador 70% + 30%** (decisões de 18/11/2026, pelo backtest; ver seção 8).
3. **Regra de presença recente** (decisão de 18/11/2026): a disciplina só entra no número se aparecer em ao menos uma prova ou edital Cebraspe do cargo em **2025–2026**; senão fica **fora do número, com ressalva visível**, e as demais são renormalizadas. Hoje, fora do número: Delegado REG, LP, INF, DEL; Oficial Investigador ARQ, DEL, DFT. Conteúdo regional de outro estado não conta como presença.
4. **Intervalos**: mínimo e máximo de cada disciplina entre as provas e editais Cebraspe do cargo, no mesmo total. O ponto central não parece mais exato do que é.
5. **Selo de confiança**: provas da banca do cargo desde 2021 → alta ≥ 5, média 3–4, baixa ≤ 2; enquanto não houver edital oficial do PC-TO, o selo da hipótese fica limitado a **média**.

## 5. Assuntos

- **Índice do assunto** = soma, por questão, de `recência × peso do cargo` (não por prova).
- **Estrelas**: ★★★ se 5+ provas ou índice ≥ 5; ★★ se 3+ provas ou índice ≥ 2,5; senão ★. Decide-se pelo índice exibido (2 casas): 3 × 0,8333 conta como 2,50.
- **Pareto**: ordem por índice; **Núcleo 1** enquanto o acumulado antes do item < 50%, **Núcleo 2** < 66,7%, **Núcleo 3** < 80%, **cauda** no resto.
- **Recorrente** = 4+ provas da banca e cargo; **pontual** = 1 prova.
- Assuntos e recortes **não misturam as bancas** (seletor FGV / Cebraspe / Comparar). Núcleos, faixas, índices e estrelas são calculados sobre o conjunto completo do cargo e da banca e **nunca mudam com filtro** (testado em `testes_filtros.js`).

## 6. Comparativo FGV × Cebraspe

Sempre em % da prova, sobre a mesma taxonomia: diferença em pontos percentuais por disciplina; correlação de Spearman (postos com empates pela média); sobreposição de top 5 e top 10; Jaccard por disciplina; **assuntos de ouro** = Núcleo 1 nas duas bancas; estilo de cobrança (formato, anuladas, recortes que citam STF/STJ por aproximação textual); selo de cada lado. Limite: subtemas com nome ou largura diferentes entre as bancas aparecem como "só FGV" ou "só Cebraspe" mesmo sendo a mesma matéria. A linha OI do Cebraspe foi harmonizada com o vocabulário da FGV em 18/11/2026 (assuntos em ambas as bancas de 33 para 98, após conferir os cadernos item a item).

## 7. Planejador

Lê os dados dos radares. Horas de conteúdo = horas disponíveis − simulados (4 nas semanas finais) − discursiva (um bloco por semana, 10% no Delegado e 8% no Oficial Investigador). Por disciplina, na proporção das questões esperadas; dentro dela, por índice, respeitando os núcleos (Núcleo 1 de todas → 2 → 3 → cauda). Cada assunto: 50% teoria, 30% questões, 20% revisões em 3 blocos (+1, +7 e +30 dias da teoria). Máximo de 2 disciplinas por dia. Acerto abaixo de 60% dá peso × 1,5 dentro do mesmo núcleo e disciplina. Valores em `planejador.json`.

## 8. Teste de acerto (backtest)

Cada prova Cebraspe de 2021+ (Delegado 8, linha OI 10) é prevista só com provas anteriores, pelo mesmo método, e comparada com a real (**questões fora do lugar em 100**; detalhes em `docs/backtest.md`). Resultado (refeito na E15, com as 8 provas novas): no Delegado o método erra menos que copiar a última prova (26,9 × 37,3) e a curva é plana (70/30 = 26,91; melhor 75/25 = 26,89). Na linha OI, com 10 provas-alvo, **copiar a última prova (29,72) erra praticamente o mesmo que o método com 90/10 (29,82)**; a mistura 70/30 fica um pouco melhor (29,44). Ou seja, na linha OI o método quase não supera a regra ingênua e a mistura vigente deixou de ser a melhor do teste. Por isso o usuário mudou a mistura do OI de 90/10 para 70/30 (18/11/2026, depois da E15); a do Delegado já era 70/30. Refazer quando houver provas Cebraspe de 2026 na linha OI e o edital do PC-TO.

## 9. Limites que valem para tudo

- Poucas provas por cargo e formatos diferentes (certo/errado × múltipla escolha); o TR do PC-TO prevê múltipla escolha com 5 alternativas.
- O Termo de Referência foi lido por resumos de imprensa e imagens; o original não foi conferido. O edital pode divergir.
- Disciplinas, pesos e conteúdo programático são **projeção** até o edital sair; quando sair, o modo `edital_oficial` substitui a projeção e registra as diferenças.
- Dados pessoais de estudo (progresso, notas) ficam só no navegador do usuário e em arquivo local.
