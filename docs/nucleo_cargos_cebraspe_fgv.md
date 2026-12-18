# Núcleo de disciplinas por cargo, Cebraspe × FGV (2021 a 2026)

Artefato: https://claude.ai/artifact/4Re2twPLwLg1r5Vq1TgQCj (gerador `scripts/gerar_nucleo_cargos.py`, cálculo `scripts/nucleo_calculo.py`, modelo `scripts/nucleo_cargos_modelo.html`, CSS `scripts/nucleo_cargos.css`, visual compartilhado `scripts/raio_x_visual.py`). Uso: `python3 -I scripts/gerar_nucleo_cargos.py SAIDA.html`.

## Critérios
- Provas completas de Cebraspe e FGV com ano da prova entre 2021 e 2026, três famílias de cargo: investigador (agente, inspetor, oficial investigador), escrivão e delegado. 35 provas (Cebraspe 22, FGV 13); investigador 14, delegado 14, escrivão 7.
- Peso = % das questões da prova (por `questoes.csv`, não por `estrutura.csv`). Legislação institucional (LI) e conhecimentos regionais (REG) somadas como LOC, porque a mesma questão local cai ora numa, ora noutra.
- Faixas por banca: núcleo = presente em 80% ou mais das provas do cargo e peso médio de 5% ou mais; complementar = peso médio de 2% a 5%; eventual = abaixo disso. Núcleo comum = núcleo nas duas bancas.
- Ano: `PCDF19_ESC` (edital 2019, prova aplicada em agosto de 2021 junto com a de Agente) entra como 2021 (`ANO_PROVA` em `nucleo_calculo.py`). O campo `ano` na base continua 2019; não foi alterado para não mexer nos radares.

## Resultados principais
- Investigador: núcleo comum de 8 disciplinas (Português, Informática, Constitucional, Penal, Processual Penal, Legislação institucional e regionais, Administrativo, Legislação Penal Especial) = 69% das questões na Cebraspe e 79% na FGV. Só a Cebraspe tem como núcleo Contabilidade, Raciocínio lógico e Estatística. Português: 20,3% na FGV contra 14,0% na Cebraspe.
- Delegado: núcleo comum de 6 (Penal, Processual Penal, Legislação Penal Especial, Constitucional, Administrativo, Medicina Legal) = 65% (Cebraspe) e 75% (FGV). Civil é núcleo só na Cebraspe, Direitos Humanos só na FGV.
- Escrivão: FGV tem uma única prova (PC-AM 2022), então a coluna da FGV é um retrato, não regra.
- Provas fora do padrão: PC-PR 2026 Agente (FGV) 50% em Português e Informática; PC-RJ 2022 (FGV) 30% em Português e quase sem legislação local.

## Levantamento da base (17/12/2026)
- Não há prova de Polícia Civil da FGV em 2023 e 2024 na base, e as buscas não indicaram nenhuma. O Oficial Investigador do PC-CE 2025 foi da Funece (fora do escopo). PC-PE 2026 e PC-AL 2026 (Cebraspe) ainda não foram aplicados.
- Divergências entre `estrutura.csv` e `questoes.csv` nas provas de 2021 a 2026 (por exemplo PC-AL 2021 LI 4×9 e REG 10×5, PC-PB 2021 Agente Estatística 6×3 e Raciocínio lógico 0×3, PC-RO 2022 Português 18×15 e Raciocínio lógico 2×5, PC-PR 2026 Delegado Criminologia e Medicina Legal): `estrutura.csv` não foi alterado (alimenta os radares); a análise usa `questoes.csv`.
- Possível lacuna não confirmada: FGV PC-RN 2021, cargo de Escrivão (a base tem uma prova "Agente e Escrivão").

## Leis específicas das 8 disciplinas (17/12/2026)
- Seção nova do artefato ("3 · Leis específicas"), gerada por `scripts/nucleo_leis.py` (catálogo norma → subtemas da base) e chamada em `gerar_nucleo_cargos.py`. Cobre Constitucional, Penal, Processual Penal, Legislação institucional (só LI), Administrativo e Legislação Penal Especial. Português e Informática não têm lei específica.
- Contagem: questões das 14 provas de investigador nos subtemas ligados a cada norma (Cebraspe, FGV, nº de provas). Só 42 das 1.310 questões trazem número de lei no assunto; o resto do número vem do edital do PC-PI 2025 (FGV, Oficial Investigador, Anexo I, conferido por leitura da página da FGV) ou do tema da norma. Coluna PI = edital do PC-PI cita a norma ou o tema.
- Leis estaduais só com número quando consta na base (MG: LC 129/2013 e Lei 5.406/1969; PE: LC 137/2008; MA: Leis 8.508/2006 e 6.107/1994, que na PC-MA 2026 caem em Administrativo) ou no edital (PI: LC 37/2004, LC 318/2025, Decreto 22.223/23). Demais UFs: conferir no edital.
- Pendência: edital do PC-MA 2026 não foi relido para esta seção (as leis do MA vêm da análise da prova). `10.238/2015` consta na análise da prova, mas não foi incluída na tabela por falta de conferência no edital.

## Pendências possíveis
- Segunda etapa: assuntos mais cobertos dentro de cada disciplina do Oficial Investigador (a base guarda subtema e assunto).
- Decidir se corrige `ano` de `PCDF19_ESC` na base.
