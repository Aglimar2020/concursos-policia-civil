# Raio-X da banca Cebraspe (concursos policiais)

Gerado por `scripts/gerar_raio_x_cebraspe.py` a partir de `dados/provas/questoes.csv`, `dados/provas/cobranca_cebraspe.csv` e dos editais lidos em 29/11/2026 (base atualizada com 32 provas em 29/11/2026). Versão com gráficos: artefato 'Raio-X Cebraspe Policial'.

## 1 · Como a nota é feita: Quatro modelos de pontuação

- A banca não tem uma regra única. O modelo muda por concurso e por época, e é a primeira coisa a conferir no edital, porque decide se chutar compensa.
| Modelo | Como pontua | Concursos |
|---|---|---|
| Certo/errado líquido | Cada item errado desconta um acerto (+1 / −1) | DF 2026 (120 itens; mínimo de 36 no conjunto) |
| Certo/errado normalizado | Nota líquida convertida por 50÷(50−n) | AL 2021, DF 2019, DF 2020, AL 2022, AL 2026 |
| Múltipla escolha com desconto | Erro desconta 0,25 | SE 2016, GO 2016, GO 2016 Delegado, MT 2017 |
| Múltipla escolha sem desconto | Acerto +1, erro 0 | MA 2017, RO 2022, ES 2022, PE 2023, CE 2025, MA 2026, PE 2026 |

- Fato Os mínimos aparecem por bloco (conhecimentos básicos e específicos) e no conjunto, entre 30% e 50%. No DF 2026 (120 itens, certo/errado líquido) o mínimo no conjunto é de 36 pontos.
- Inferência O desconto em múltipla escolha aparece só nos editais de 2016–17 que li; de 2017 em diante, os de múltipla escolha não descontam. Nos editais certo/errado (DF e AL) o erro continua custando pontos.

## 2 · Funil, cláusula de barreira e cadastro de reserva: Quantos passam e quantos esperam

- A barreira da objetiva é um múltiplo do número de vagas. Quem fica abaixo do corte na classificação é eliminado mesmo com a nota mínima.

### Sem cadastro de reserva

- Aprovados na objetiva (e na correção da discursiva) = 3 a 6 × as vagas .

### Com cadastro de reserva

- Aprovados = 2 a 4 × (vagas + CR) .
- Os quantitativos são calculados por lista: ampla concorrência, PcD, pessoas pretas e pardas, indígenas, quilombolas e hipossuficientes, conforme o edital.

### Fases típicas

- Objetiva (certo/errado ou múltipla escolha) → discursiva (peça e questões; redação até 30 linhas, 20 pontos no MA 2026) → prova oral (Delegado) → exames, TAF, psicológica e investigação social (eliminatórios) → títulos (só onde o edital prevê) → curso de formação.

### Cadastro de reserva nos 28 editais

| Situação do CR | Delegado (15 editais) | Linha OI (13 editais) |
|---|---|---|
| Com quantitativo | MA 2017 (80), AL 2022, CE 2025 (200), MA 2026 (174), DF 2026 (100) | MA 2017 (Inv. 140, Esc. 60), DF 2020 (1.200), MA 2026 (714), AL 2026 (Agente 65, Esc. 85) |
| Sim, sem número fixo | PE 2016 (até 4× as vagas) | PE 2016 (até 4× as vagas) |
| Só no nome do concurso | PB 2021, RO 2022, MT 2017 (só CR) | DF 2019, PB 2021, RO 2022 |
| Exclui expressamente | GO 2016 | GO 2016, AL 2021 |
| Não menciona | SE 2018, RJ 2021, ES 2022, PE 2023, PE 2026 | SE 2021, PE 2023, PE 2026 |

- Fato Nos editais de 2025 e 2026 que li, o CR numérico aparece em CE, MA, DF e AL. PE 2026 não menciona CR. PC-GO 2016 e PC-AL 2021 excluem expressamente.
- Inferência Quando existe CR numérico, a razão CR÷vagas fica entre 1 e 4, e na maioria dos casos recentes é 2 ou 3. Retificações podem alterar os quadros; só conferi AL 2022 e DF 2026.

## 3 · Peso das disciplinas: Onde a banca concentra questões

### Delegado · 1430 questões

- Direito Penal: 12.2%

### Linha OI · 1540 questões

- Língua Portuguesa: 14.5%

### Delegado por período

- Legislação Penal Especial: 12.6%
- Direito Penal: 14.0%
- Legislação Penal Especial: 12.2%

### O que mudou de 2021–24 para 2025–26 (Delegado)

- Direito Ambiental: +4.5 pp
- Fato No Delegado, Direito Penal, Administrativo, Processo Penal, Constitucional e Legislação Penal Especial somam cerca de 54% do total (51% em 2025–26). De 2021–24 para 2025–26 ganharam espaço Ambiental, Empresarial, Processo Civil e Criminologia; saíram Língua Portuguesa, Penal, Informática e Constitucional. O período 2016–18 reúne cinco provas (PE 2016, GO 2016, MT 2017, MA 2018 e SE 2018), com 530 questões.
- Fato Na linha OI, Língua Portuguesa e Informática pesam 25% em conjunto, e o bloco jurídico (Processo Penal, Penal, Leg. Penal Especial, Constitucional, Administrativo) responde por ~41%.

## 4 · Perfil de cobrança: O que a banca cobra: lei, jurisprudência, doutrina ou caso concreto

- Classifiquei 2656 questões (89% da base) pelo que o próprio texto da questão traz: citação de STF, STJ ou súmula, de doutrina ou teoria, de lei (artigo, lei, código, constituição), e se parte de uma situação hipotética. A classificação é automática, por palavras-chave, e conferi por amostra. "Sem marcador" quer dizer que o texto não cita fonte nenhuma; na prática é lei seca ou conceito cobrado sem citar o artigo, e não dá para separar os dois por esse método.

### Disciplinas jurídicas e institucionais

| Disciplina | Questões | Jurisprudência | Doutrina/teoria | Lei citada | Sem marcador | Caso hipotético |
|---|---|---|---|---|---|---|
| Direito Penal | 275 | 15% | 9% | 21% | 56% | 45% |
| Legislação Penal Especial | 272 | 14% | 1% | 42% | 43% | 31% |
| Direito Processual Penal | 269 | 14% | 3% | 18% | 65% | 26% |
| Direito Administrativo | 242 | 11% | 6% | 26% | 57% | 25% |
| Direito Constitucional | 238 | 21% | 3% | 42% | 35% | 16% |
| Conhecimentos Regionais | 113 | 0% | 1% | 24% | 75% | 2% |
| Direito Civil e do Consumidor | 87 | 7% | 6% | 26% | 61% | 22% |
| Legislação Institucional | 84 | 0% | 1% | 43% | 56% | 19% |
| Direito Ambiental | 55 | 7% | 5% | 45% | 42% | 20% |
| Direitos Humanos | 50 | 14% | 2% | 54% | 30% | 10% |
| Direito Financeiro e Tributário | 45 | 16% | 2% | 31% | 51% | 22% |
| Direito Empresarial | 33 | 3% | 3% | 21% | 73% | 24% |
| Direito Processual Civil | 24 | 25% | 4% | 54% | 17% | 29% |

- Fato A jurisprudência explícita aparece em 21% das questões de Constitucional, 15% de Penal e 14% de Legislação Penal Especial, Processo Penal e Direitos Humanos. Doutrina explícita é rara (até 10%) nas disciplinas jurídicas.
- Fato A situação hipotética é a marca da banca em Penal: 45% das questões. Em Processo Penal são 26% e em Legislação Penal Especial 31%.
- Fato Direitos Humanos (54%), Ambiental (45%), Legislação Institucional (43%), Legislação Penal Especial (42%) e Constitucional (42%) são as que mais citam a lei expressamente.

### Delegado, linha OI e evolução

| Recorte (disciplinas jurídicas) | Questões | Jurisprudência | Doutrina/teoria | Lei citada | Sem marcador | Caso hipotético |
|---|---|---|---|---|---|---|
| Delegado | 1036 | 18% | 5% | 33% | 45% | 28% |
| Agente, Investigador e Escrivão | 554 | 6% | 4% | 28% | 62% | 27% |
| Delegado 2016–18 | 360 | 17% | 6% | 25% | 52% | 32% |
| Delegado 2021–24 | 426 | 21% | 3% | 37% | 39% | 27% |
| Delegado 2025–26 | 250 | 15% | 5% | 37% | 43% | 23% |

- Fato O Delegado cobra jurisprudência explícita em 18% das questões jurídicas, contra 6% na linha OI. Nas provas recentes (2025–26), a jurisprudência caiu para 15% e a lei citada subiu para 37%.
- Inferência A prova de Delegado exige acompanhar os informativos do STF e do STJ, mas o grosso continua sendo texto de lei e casos concretos. Para o OI, a lei seca atualizada resolve a maior parte.

### Língua Portuguesa (239 questões)

- Gramática (morfossintaxe, pontuação, reescrita): 50.2%
- Fato A cobrança é predominantemente gramatical. Redação oficial (ofício, endereçamento, pronomes de tratamento) aparece em 11%.
- Inferência Como o critério é por palavras-chave, a gramática pode estar um pouco superestimada, porque questões de interpretação que citam "termo" ou "oração" caem nela.

### Demais disciplinas

| Disciplina | Questões | Jurisprudência | Doutrina/teoria | Lei citada | Sem marcador | Caso hipotético |
|---|---|---|---|---|---|---|
| Informática e Tecnologia | 159 | 0% | 1% | 10% | 89% | 13% |
| Medicina Legal e Ciências Forenses | 124 | 0% | 0% | 4% | 96% | 31% |
| Criminologia | 73 | 1% | 29% | 8% | 62% | 10% |
| Contabilidade | 67 | 0% | 3% | 15% | 82% | 13% |
| Arquivologia | 35 | 0% | 0% | 11% | 89% | 3% |

- Fato Em Informática, 74% das 159 questões citam ferramentas ou ambientes concretos (Windows, Excel, navegador, nuvem, antivírus) e o restante cobra conceito. Em Criminologia, 29% citam doutrina ou teoria explicitamente, a maior taxa de todas.
- Cobertura: Delegado e linha OI de 30 provas. Ficaram de fora o PC-AL 2021 (caderno com fonte ilegível; são as 40 questões de Português que faltam), os itens 1 a 50 do PC-DF 2020 Agente (caderno escaneado, lido só por OCR para classificar o tema), Língua Inglesa (disciplina nova, só em DF 2019 e DF 2020) e a maior parte de Ética e Atualidades. Em questões certo/errado do DF e do AL, a instrução que antecede um bloco de itens pode ter sido atribuída ao item anterior.

## 5 · Gabarito e anulações: Padrões estatísticos

### Certo/Errado

- 493 C × 518 E (48,8% × 51,2%), sem contar anuladas. Quase equilibrado no total.

### Múltipla escolha

- B 383 · A 371 · C 365 · D 360 · E 318. O qui-quadrado (6,8; limite de 9,5 a 5%) não rejeita distribuição uniforme.
- Fato Não há letra nem sinal dominante que sirva de chute informado.

### Anulação por disciplina

- Estatística: 12.7%
- Disciplinas com 40 ou mais questões na base. Total: 162 anuladas em 2.970 (5,5%).
- Inferência Estatística, Direitos Humanos, Contabilidade e Informática lideram as anulações; Legislação Penal Especial aparece em sétimo (6,4%). Em legislação especial, estude o texto legal atualizado.

## 6 · Recorrência de temas: O que a banca repete

- Medi quantas questões caem em subtemas que apareceram em pelo menos 2, 3, 4 ou 5 provas diferentes do mesmo grupo. No Delegado, 20% das questões têm subtema genérico (por exemplo "Direito Penal"), porque algumas provas foram classificadas só por disciplina; elas ficam fora da conta e da tabela.

### Delegado (14 provas)

- em ≥2 provas: 64.8%

### Linha OI (18 provas)

- em ≥2 provas: 96.8%
- Fato Na linha OI, 84,1% das questões estão em subtemas que aparecem em 3 ou mais provas; no Delegado, 51,0%. A comparação não é exata, porque a classificação do Delegado usa subtemas mais finos. Mesmo assim, o OI é muito mais previsível e o Delegado exige cobertura ampla.

### Subtemas mais recorrentes

- Delegado
| Disciplina | Subtema | Provas | Questões |
|---|---|---|---|
| Legislação Penal Especial | Lei de Drogas | 9 | 14 |
| Direito Administrativo | Poderes administrativos e abuso de poder | 7 | 11 |
| Legislação Penal Especial | Lei Maria da Penha | 7 | 11 |
| Direito Administrativo | Improbidade administrativa | 7 | 10 |
| Direito Civil e do Consumidor | Responsabilidade civil | 7 | 9 |
| Direito Processual Penal | Inquérito policial | 6 | 15 |
| Direito Penal | Crimes contra a pessoa | 6 | 14 |
| Direito Administrativo | Organização administrativa | 6 | 10 |
| Direito Administrativo | Agentes públicos e regime disciplinar | 6 | 6 |
| Direito Financeiro e Tributário | Direito Tributário | 5 | 18 |
| Direito Ambiental | Crimes ambientais | 5 | 10 |
| Direito Penal | Crimes contra o patrimônio | 5 | 10 |

- Linha OI
| Disciplina | Subtema | Provas | Questões |
|---|---|---|---|
| Direito Processual Penal | Inquérito policial | 18 | 43 |
| Direito Constitucional | Direitos e garantias individuais | 16 | 36 |
| Direito Processual Penal | Provas | 16 | 28 |
| Direito Processual Penal | Prisões e medidas cautelares | 15 | 41 |
| Informática e Tecnologia | Windows e Linux | 13 | 23 |
| Informática e Tecnologia | Segurança da informação | 12 | 24 |
| Direito Constitucional | Segurança pública (art. 144) | 12 | 21 |
| Informática e Tecnologia | Editores de texto e planilhas | 12 | 18 |
| Informática e Tecnologia | Redes e nuvem | 12 | 18 |
| Direito Penal | Crimes contra o patrimônio | 11 | 23 |
| Raciocínio Lógico e Matemática | Lógica proposicional e argumentação | 10 | 26 |
| Direito Penal | Crimes contra a pessoa | 10 | 25 |

## 7 · Engenharia reversa: Regras de decisão para a preparação

- 1. Leia o modelo de nota antes de tudo. Com certo/errado líquido, só arrisque o item com mais de 50% de chance de acerto; com múltipla escolha sem desconto, responda tudo. Fato
- 2. Mire o corte da barreira, não só a nota mínima. A barreira é de 2 a 6 vezes as vagas; com CR, o múltiplo é sobre vagas + CR. Fato
- 3. Priorize o núcleo penal e de processo. Penal, Processo Penal, Constitucional, Administrativo e Leg. Penal Especial ocupam cerca de 54% do Delegado no total (51% em 2025–26). Fato
- 4. No OI, Português e Informática são pontos de baixo risco. Respondem por 25% da prova e os subtemas se repetem. Fato
- 5. Atualize a legislação especial. Lei de Drogas (9 das 14 provas de Delegado), Maria da Penha (7) e Lavagem de dinheiro (5) voltam em várias provas, e Legislação Penal Especial está entre as disciplinas com mais anulações (6,4%). Inferência
- 6. Treine caso concreto e lei atualizada. Em Penal, 45% das questões partem de situação hipotética; em Constitucional, Legislação Penal Especial e Processo Penal, a jurisprudência explícita fica entre 14% e 21%. Fato
- 6b. Não pesquise padrão de gabarito. C/E e letras são estatisticamente neutros. Fato
- 7. A discursiva pede treino à parte. A redação é limitada a 30 linhas, valendo 20 pontos no MA 2026. Fato
- 8. Para PC-TO 2026, assuma o padrão recente do MA/DF/CE. Hipótese de trabalho: certo/errado ou MC sem desconto, CR de 1 a 3 vezes as vagas, barreira de 2 a 4 vezes (vagas + CR). A previsão tem Delegado com 100 questões e OI com 80, e o total de 452 vagas, que vem do estudo de previsão anterior. Inferência

## 8 · Limites do levantamento: O que ainda falta

- • A base tem 32 provas Cebraspe. As 12 incluídas em 29/11/2026 (Delegado SE 2018, MA 2017/18, MT 2017 e GO 2016; PE 2023/24 nos três cargos; DF 2019 Escrivão; DF 2020 Agente; SE 2021 Agente e Escrivão; RO 2022 Escrivão) foram classificadas item a item pelo modelo, com gabarito definitivo. Nas provas certo/errado e nas de Agente/Escrivão, parte dos subtemas é aproximada. No PC-DF 2020 Agente, os itens 1 a 50 vêm de OCR de um caderno escaneado (leitura menos segura).
- • PC-MA 2026 (OI), PC-AL 2026 e PC-PE 2026 ainda não têm prova na base, e o gabarito definitivo do Delegado MA 2026 está pendente.
- • A classificação por subtema é minha e as medidas de recorrência dependem dela. A base guarda classificação e gabarito, nunca enunciados.
- • O perfil de cobrança vem de uma classificação automática por palavras-chave sobre o texto dos cadernos (que não é guardado), conferida por amostra de cerca de 30 questões. Trate os percentuais como estimativa com margem de alguns pontos.
- • Editais de abertura podem ter sido retificados depois do que li.
