# Radares PC-TO 2026: Delegado e Oficial Investigador (FGV × Cebraspe)

Projeto do usuário (Aglimar): preparação para o concurso da **Polícia Civil do Tocantins (PC-TO) 2026**.
Idioma de trabalho: **português do Brasil**. Respostas curtas, sem rodeios; nunca afirmar o que não foi lido ou conferido.

Este arquivo consolida o projeto "Concursos Polícia Civil: radares multibanca e painel de editais" (CLAUDE.md de origem) com os dois artefatos originais ("Radar PC-TO Delegado" e "Radar FGV Polícia Civil") e as decisões tomadas na fase de desenho (18/11/2026). Em caso de conflito, **valem as regras e decisões deste arquivo**; o que ainda é pendência está na seção 14.

---

## 1. Objetivo e entregáveis

1. **Radar PC-TO Delegado 2026**: página HTML própria, dinâmica, com base FGV e Cebraspe.
2. **Radar PC-TO Oficial Investigador 2026**: página HTML própria, mesma estrutura, base FGV e Cebraspe (linha agente/investigador/escrivão/oficial).
3. **Comparativo FGV × Cebraspe** dentro de cada radar (seção 8).
4. **Biblioteca de provas** (aba em cada radar): links oficiais com página da questão, cópia de backup no Drive, situação dos links (seção 9).
5. **Planejador de estudos**: terceira página, separada dos radares, que gera cronograma semanal até a data da prova (seção 10.3).
6. **Painel de monitoramento de editais** (herdado): `dados/editais.json`, atualizado só quando o usuário pedir.

Decisão de arquitetura: **duas páginas independentes (uma por cargo), um único código de construção, um arquivo de configuração por cargo**. Cada página é HTML autossuficiente (dados embutidos, abre offline). O código de cálculo é compartilhado para que os critérios nunca divirjam entre os dois radares.

## 2. Regras invioláveis

- **Nunca reproduzir enunciados, alternativas ou textos de prova.** Guardar só: prova, nº da questão, disciplina, assunto, recorte (descritor curto), gabarito e situação do gabarito.
- **Não usar o brasão nem o símbolo oficial da Polícia Civil.** Identidade visual: emblema original (escudo + radar), cores institucionais genéricas.
- **Aviso permanente em rodapé de cada página**: serviço independente de preparação, **sem vínculo com a FGV, o Cebraspe, a Fundação Aroeira, a SES-TO ou a Polícia Civil**; estimativa probabilística, nunca garantia.
- Todo dado do concurso tem `fonte` (URL), `data_consulta` e `fonte_oficial` (true/false). Fonte de blog, preparatório ou imprensa = `fonte_oficial = false`, com pedido de conferência no edital.
- **Lacuna é registrada, nunca preenchida por suposição.** Hipótese é marcada como hipótese na própria tela.
- Separar sempre **"confirmado"** (termo de referência, contrato, edital) de **"projeção"** (disciplinas e pesos que ainda não existem em documento oficial).
- Classificação de questões e mudanças de critério (pesos, faixas, vocabulário de assuntos) **só com autorização do usuário**; registrar a autorização com data na seção 16.
- Não baixar nem executar arquivos de origem desconhecida; baixar apenas de URLs oficiais das bancas listadas na biblioteca. Avisar nome, origem e tamanho em lotes grandes.
- Dados pessoais de estudo (progresso, notas) ficam só no navegador do usuário e em arquivo local; nada vai para páginas publicadas.
- Mostrar sempre o **nível de confiança** de cada estimativa (nº de provas e de questões da banca, seção 4.6).

## 3. O concurso PC-TO 2026

Banca: **Cebraspe** (contrato noticiado em 16/11/2026, extrato firmado com a SECAD; valor estimado R$ 6.428.748,99, não oficial). **Edital ainda não publicado** (sem prazo oficial). Termo de Referência (TR) assinado em 04/09/2026, conhecido por resumos de imprensa e imagens enviadas pelo usuário; o **documento original ainda não foi conferido**. O edital pode divergir do TR.

### 3.1 Confirmado pelo TR (preliminar, `fonte_oficial = false` até conferir o original)

| Item | Delegado | Oficial Investigador | Perito Oficial |
|---|---|---|---|
| Vagas | 69 | 323 | 60 (14 áreas) |
| Ampla concorrência / PcD / negros / indígenas / quilombolas | 49 / 7 / 7 / 3 / 3 | 227 / 32 / 32 / 16 / 16 | só Medicina Legal tem reserva (40 vagas: 28/4/4/2/2) |
| Cadastro de reserva | não | não | não |
| Prova objetiva | **100 questões, 5 alternativas** (múltipla escolha) | **80 questões, 5 alternativas** | 80 (30 comuns + 50 específicas), 5 alternativas |
| Discursiva | 2 questões de conhecimentos específicos + 1 peça prático-profissional (tarde, mesmo dia da objetiva) | 1 redação sobre conhecimentos específicos (turno único, mesmo dia) | 2 questões da área |
| Discursivas corrigidas | 5× vagas por grupo: 245/35/35/15/15 | 1135/160/160/80/80 | (só Medicina Legal: 140/20/20/10/10) |
| Fases | 8: objetiva+discursiva, psicológica, médica, TAF, **prova oral**, **títulos (10%)**, investigação social, formação ESPOL/TO | 6: objetiva+discursiva, psicológica, médica, TAF, investigação social, formação ESPOL/TO | 6 |
| Taxa estimada | R$ 290 | R$ 210 | R$ 250 |

Outros pontos do TR: 2 etapas; avaliação da língua portuguesa e da expressão escrita na discursiva; banco de itens inéditos maior que o aplicado, com **várias versões de prova** (cadernos de tipos diferentes); critérios para a banca (parque gráfico, sala cofre 24 h, experiência com ≥ 50% dos inscritos estimados); inscrição estimada 35 mil; provas em Palmas, Araguaína e Gurupi; testes físicos (corrida 12 min, flexão de braço, abdominal, Shuttle Run, com filmagem; índices a definir); exame toxicológico.
Prova oral do Delegado: Administrativo, Constitucional, Penal, Processual Penal e Legislação Penal Especial (imprensa). Por lei estadual, o edital deve trazer **História e Geografia do Tocantins** (segundo a Gran Cursos; conferir a lei).

### 3.2 Projeção (hipótese, não é edital)
Disciplinas, número de questões por disciplina, pesos, conteúdo programático, datas, formato Certo/Errado × múltipla escolha (o TR diz 5 alternativas, o que indica múltipla escolha), regras de pontuação e eliminação por disciplina. Tudo isso vem dos cenários (seção 5) até o edital sair.

### 3.3 Divergências conhecidas entre fontes
- Vagas imediatas/cadastro de reserva: algumas reportagens falavam em "381 imediatas + 71 CR" e "60 + 9 CR" para Delegado; o **TR traz 69 e 452 sem cadastro de reserva**. Prevalece o TR.
- Valor do contrato: R$ 6.612.900,00 (TR/estimativa) × R$ 6.428.748,99 (contrato noticiado). Sem efeito nos cálculos.
- "Duas etapas" × lista de 6 fases (Método Policial): a estrutura de 2 etapas do TR contém as 6 ou 8 fases.

### 3.4 Legislação local (atenção)
- **Decisão do usuário (17/11/2026): o estatuto da Polícia Civil do Tocantins é a Lei nº 3.461/2019.** A Lei 1.818/2007 (servidores civis) **não entra**. A Lei 1.654/2006 só vale como referência do edital de 2014.
- **Pendência:** o TR cita, para o cargo de Delegado, a **Lei federal 14.735/2023 (Lei Orgânica Nacional das Polícias Civis)** e a **Lei estadual 2.314/2010 (redação da Lei 4.948/2025)**. Conferir no edital qual conjunto será cobrado em "Legislação institucional" e atualizar `nota_local` dos radares.
- **Decisão do usuário (18/11/2026): Legislação Institucional e Conhecimentos Regionais ficam com a ressalva "se o edital cobrar".** Referência de conteúdo para Legislação Institucional do TO = **Lei 3.461/2019**; as leis do TR (14.735/2023 e 2.314/2010) ficam como candidatas a conferir. O peso numérico de Legislação Institucional vem do histórico Cebraspe (PC-PE 2026 Delegado: LI5; PC-DF 2026 Delegado traz itens sobre a Lei Orgânica das Polícias Civis), sem inventar peso; o conteúdo local do TO aparece como ressalva até o edital sair. O edital Aroeira 2014 (Estatuto da época, Lei 1.654/2006, 6 de 60; Regionais do TO, 6 de 60) só ilustra que o estado já cobrou esses temas.
- Imprensa: Lei 4.653/2025 unificou escrivão e investigador em **Oficial Investigador de Polícia** (nível superior e CNH). Confirmar no edital.

## 4. Modelo de cálculo (parâmetros)

Tudo em `config/` (nunca fixo no código). Estimativa probabilística.

### 4.1 Peso de cada prova
`peso_prova = REC(ano_da_prova, banca) × PESO_CARGO`

- **Usar o ano de aplicação da prova**, não o do edital; guardar os dois (`ano_edital`, `ano_prova`). Exemplos: PC-RJ edital 2021, prova 2022; PC-MA edital 2017, prova 28/01/2018; PC-AL Delegado chave 22, prova 09/07/2023.
- **REC FGV** (herdado do Radar FGV): 2026 = 1; 2025 = 1; 2024 = 0,9; 2023 = 0,75; 2022 = 0,6; 2021 = 0,5; 2015 = 0,25; 2014 = 0,2; 2013 = 0,15; 2012 = 0,12.
- **REC Cebraspe** (herdado do projeto de origem): 2025–26 = 1; 2022 = 0,75; 2018 = 0,5; 2016 = 0,35; PC-AL 2021 = 0,7. Preencher os anos intermediários em `config/recencia.json` por interpolação, **registrando a decisão**.
- **Tabelas por banca ficam em config**; a unificação de tabelas é decisão aberta (seção 14).
- **PESO_CARGO**: Delegado, investigador, inspetor, agente, oficial = 1; escrivão = 0,7; papiloscopista = 0,6; TRT Polícia Judicial = 0,5. **Exceção decidida pelo usuário (17/11/2026):** escrivães **do Cebraspe** entram na média do Oficial Investigador com peso de cargo 1,0 (só recência); escrivães da FGV (AM 2022, MA 2012) seguem com 0,7. Revisar quando o edital do PC-TO definir o cargo unificado.

### 4.2 Participação por disciplina
1. `share(prova, disc) = questões_disc / total_prova`.
2. Média ponderada pelos pesos de prova.
3. Suavização: `0,85 × share + 0,15 × presença / soma(presença)`; presença = fração ponderada das provas em que a disciplina apareceu.
4. Resultado ×100 = **questões esperadas por 100**.
5. **Fontes parciais** (só algumas seções do caderno lidas) alimentam apenas a estatística de assuntos, **não** a participação por disciplina.
6. Prova cuja estrutura vem do edital oficial (ex.: PC-PR 2026: DP20 DPP20 LPE20 DC10 DA10 LI10 DH5 ML5) entra pela estrutura, sem classificação de questões.

### 4.3 Faixas A/B/C
Em % da prova: **A ≥ 7,3%**, **B ≥ 4,0%**, **C abaixo** (derivadas de 2,2/30 e 1,2/30 do Radar Enfermagem). No front-end o % é recalculado sobre o total de cada vista. **Para o Cebraspe, as faixas são recalculadas em % da prova da banca** (comparáveis entre bancas); verificar se os cortes continuam adequados e registrar.

### 4.4 Vistas de edital
`vista = 0,75 × histórico + 0,25 × ênfase igual entre as disciplinas do edital`. Disciplina sem histórico recebe **piso = metade do menor peso positivo** (ex.: Língua Portuguesa no Delegado FGV). Total da vista = total real da prova (100 Delegado, 80 Oficial Investigador no PC-TO).

### 4.5 Intervalos
Em vez de número único, mostrar **faixa de variação** (mín/máx entre cenários da mesma banca, ajustada ao mesmo total). Com poucas provas, o ponto não deve parecer mais exato do que é.

### 4.6 Selo de confiança (proposta, parâmetros em config)
Baseado em nº de provas de 2021+ da banca para o cargo: **alta ≥ 5**, **média 3–4**, **baixa ≤ 2**; e em ter edital oficial lido (`fonte_oficial`). Exibir junto de cada cenário e do comparativo.

### 4.7 Teste de acerto (backtest)
Aplicar o método a um concurso passado (prever com provas anteriores), comparar com a prova real e medir erro por disciplina; guardar em `docs/backtest.md`. É a validação dos pesos de recência (hoje escolhidos por método, não ajustados estatisticamente).

## 5. Cenários e vistas

Arquivos: `config/cenarios_delegado.json`, `config/cenarios_oi.json`.

- **Cenário principal do PC-TO: `CEBRASPE`** (banca contratada), com variações `CEBRASPE_MEDIA` (média ponderada por recência de todas as provas Cebraspe do cargo), `CEBRASPE_RECENTE` (editais/provas de 2025–26) e `CEBRASPE_MA26_OI` (edital oficial do PC-MA 2026 para a linha OI, confiança média).
- Alternativas: `FGV` (histórico FGV do cargo) e `MEDIA` (mistura configurável Cebraspe × FGV, padrão abaixo). O edital **Aroeira 2014 (TO) não entra em nenhum cálculo numérico**: fica só como vista informativa (verde, "outra banca") e como **ressalva para conteúdo local** (ver ajustes abaixo).
- **Previsão do quadro (herdada)**: mistura 50/50 da média dos editais/provas de 2025–26 com a média ponderada por recência; distribuição pelo maior resto até o total (100 ou 80); variação = mín/máx entre cenários Cebraspe ajustados ao mesmo total. **Para o OI, a "chance" por disciplina = presença nos editais de 2026** (PC-MA, PC-AL, PC-PE).
- **Ajustes específicos do Tocantins, como regras explícitas por cima do modelo** (cada uma com fonte e marcada como projeção):
  - **Conhecimentos Regionais (História/Geografia do TO) deve aparecer** (lei estadual, segundo imprensa; conferir a lei). Na base FGV, REG só vem do PC-PI 2025 e não vale para o TO (conteúdo do Piauí fora do ranking). **Ressalva decidida pelo usuário (18/11/2026):** o edital Aroeira 2014 é **referência apenas para a existência e o recorte do conteúdo local** (Conhecimentos Regionais do TO com 6 de 60 questões, 10% daquela prova; Estatuto dos Policiais Civis com 6 de 60, na época a Lei 1.654/2006). Não entra no cálculo de pesos. **Não há peso numérico inventado para o REG**: vale a regra de presença recente abaixo.
  - **Regra de presença recente (decisão do usuário, 18/11/2026):** uma disciplina só entra no cenário numérico de um cargo se aparecer em **pelo menos uma prova ou edital Cebraspe do cargo na janela de 2025–26** (janela em `config/`). Se não apareceu, **fica fora do parâmetro** (sem peso, sem piso, sem "ênfase igual") e vira **ressalva visível** na página ("aguardando o edital do PC-TO"), com a lacuna registrada. As provas mais antigas que a trazem (ex.: PC-AL Delegado 2023) ficam no histórico, mas **o bloco da disciplina é retirado do cálculo e as participações das demais são renormalizadas** sobre o restante da prova. Atualizar só quando o **edital do PC-TO** sair. Nas vistas FGV, o piso de metade do menor peso positivo continua valendo só para a vista FGV.
  - **Língua Portuguesa e Informática no Delegado: fora do parâmetro (verificado em 18/11/2026).** CE 2025 (lido por inteiro, 100 q): sem LP/INF; PC-MA 2026 (leitura parcial, questões 1–70 de 100, Grupos I a III): sem LP/INF; PC-DF 2026 (leitura parcial, itens 1–105 de 120): sem LP/INF; PC-PE 2026 (edital oficial, 12 disciplinas): sem LP/INF. Exceção antiga: PC-AL 2023 tinha 30 itens de gerais (LP 1–20, INF 21–30). **No Oficial Investigador, LP e INF continuam no cenário** (PC-MA 2026 OI: LP10 INF12). Lembrar que a discursiva avalia a língua portuguesa (seção 3).
  - **Conhecimentos Regionais no Delegado**: as provas Cebraspe de Delegado de 2025–26 só trazem REG **de outro estado** (CE 2025, itens 1, 3 e 5: Constituição do Ceará; DF 2026, itens 112–118: RIDE e Plano Distrital para Mulheres). Decisão do usuário (18/11/2026): conteúdo regional de outro estado **não conta como presença** para o TO nem entra no ranking (como o REG do PI na FGV; classificação na base mantida; regra em `config/cenarios_delegado.json`). Logo, REG fica **fora do número, com ressalva** (o TR e a lei estadual indicam História e Geografia do TO; conferir no edital). No Oficial Investigador, REG entra pelo histórico Cebraspe (PC-MA 2026 OI: REG3), sem piso artificial.
  - **Legislação Institucional** conforme seção 3.4.
- **Composição do cenário-hipótese do PC-TO (padrão decidido em 18/11/2026; parâmetros em config):** participação por disciplina = **Delegado: 70% Cebraspe + 30% FGV; Oficial Investigador: 90% Cebraspe + 10% FGV** (adotados em 18/11/2026 pelo backtest da E13; antes 75/25 e 85/15), mais os ajustes locais abaixo. Assuntos e recortes **não misturam as bancas** (seletor FGV/Cebraspe/Comparar; ranking padrão do TO com peso maior no Cebraspe). A calibração saiu do backtest (4.7, `docs/backtest.md`): para cada prova recente do Cebraspe, prever com as anteriores usando combinações, medir o erro e adotar a de menor erro. A diferença entre misturas é pequena (menos de 0,1 ponto), então o resultado não é conclusivo; refazer o teste quando houver provas Cebraspe de 2026 da linha OI e o edital do PC-TO.
- **Modos da página**: `hipotese` (padrão) e `edital_oficial` (ativado quando o edital sair: substitui disciplinas e pesos assumidos pelos reais e registra o que mudou em relação ao TR).
- Vistas disponíveis em cada radar: geral FGV, Cebraspe, comparar, TO 2014 (cor verde, outra banca), PC-PR 2026 (FGV, estrutura real, só Delegado), PC-MA 2026 e PC-PE 2026 (estrutura oficial Cebraspe).

Estruturas de referência já lidas (oficiais):
- **PC-PE 2026 Delegado (Cebraspe, 100 q, 12 disciplinas):** DC12 DA12 DP15 DPP15 LPE10 LI5 ML5 CRIM5 DCIV6 DH5 DFT5 DAMB5.
- **PC-MA 2026 OI (Cebraspe, edital 1 de 13/07/2026, 100 q, 5 opções, redação 30 linhas = 20 pts):** LP10 INF12 RLM6 CONT6 EST4 ADM4 REG3 | DP10 DPP8 DA8 DC8 LPE8 DH5 ML5 CRIM3. Estatuto da PC-MA (Lei 8.508/2006) e RJU (Lei 6.107/1994) dentro de DA.
- **PC-PE 2026 Agente/Escrivão:** 60 q (Noções de Direito 20 + Específicos 40), redação 30 linhas, sem ML, CRIM, DH, ADM.
- **PC-AL 2026:** 120 itens C/E (50 básicos + 70 específicos), sem número por disciplina; sem ML, CRIM e ADM; bloco de Legislação Institucional de AL; temas novos: TI e segurança cibernética, estatística, crimes cibernéticos. Entra só como presença e formato.
- **PC-PR 2026 Delegado (FGV, 100 q):** DP20 DPP20 LPE20 DC10 DA10 LI10 DH5 ML5.
- **PC-TO 2014 Delegado (Aroeira, 60 q objetivas, 4 alternativas):** Prova 1 com 20 (LP8, REG6, Estatuto 6); Prova 2 com 40 (DP10 DPP10 DC5 DA5 DH5 LPE5); Prova 3 discursiva (20 pts).

## 6. Assuntos: índice, prioridade, Pareto e detalhamento

- **Índice do assunto = soma, por questão, de `REC × PESO_CARGO`** (não por prova). O texto antigo "soma dos pesos das provas" estava errado e foi corrigido; as páginas devem dizer: "Índice = soma dos pesos de cada questão do assunto (recência × cargo)". Só questões efetivamente lidas.
- **Estrelas**: ★★★ se provas ≥ 5 ou índice ≥ 5; ★★ se provas ≥ 3 ou índice ≥ 2,5; senão ★.
- **Pareto**: ordenar por índice; **Núcleo 1** enquanto o acumulado antes do item < 50%; **Núcleo 2** < 66,7%; **Núcleo 3** < 80%; **Cauda (4)** no resto.
- **Detalhamento por prova (novo, pedido do usuário)**, para cada assunto exibir: total de questões; nº de provas; **questões em cada prova** ("PR 2026: 3 de 100 · MG 2025: 2 de 80 · AM 2022: 6 de 100"); lista **prova × concurso × ano** e o recorte cobrado em cada uma. Marcador **"recorrente"** (aparece em ≥ 4 das provas da banca/cargo) ou **"pontual"** (1 prova). Mesmo resumo no filtro por assunto da base de questões.
- **Recorte completo, não amostra**: lista expansível com todos os recortes, sem cortar texto (a página antiga truncava no meio da frase). Cada recorte traz prova e número (clicável, seção 9.3).
- **Seletor de banca** acima da tabela: `FGV`, `Cebraspe`, `Comparar`. No modo Comparar cada assunto traz marca **"em ambas / só FGV / só Cebraspe"** e os recortes de cada banca lado a lado.
- **Questões fora do ranking**: conteúdo regional de outro estado (ex.: REG do PC-PI 2025) é excluído do ranking de assuntos; conteúdo local do TO usa apenas fonte do TO.
- Núcleo 1 atual do Delegado FGV: 22 assuntos (50%); do radar PC FGV: 28.

## 7. Taxonomia única de assuntos

Arquivo `config/taxonomia.json`: disciplina → assuntos (vocabulário único) com sinônimos. **FGV e Cebraspe usam a mesma lista**; assunto novo só entra por decisão registrada. O Cebraspe é classificado **na lista FGV existente**, ampliada somente quando surgir tema sem lugar.

Disciplinas: DP, DPP, LPE, DC, DA, DH, DCIV, DAMB, DFT, LI, REG, ML, CRIM, LP, **mais as do Cebraspe/linha OI:** INF, RLM, CONT, EST, ADM, DDIG (Direito Digital), DPC (Processual Civil), DAGR (Agrário), ATU (Atualidades), ETI (Ética no serviço público), DEL (Direito Eleitoral), DEMP (Empresarial), **ARQ** (Arquivologia; só histórico, decisão de 18/11/2026).
- Vocabulário de subtema **harmonizado** (a mesma matéria com o mesmo nome em todas as provas); `assunto` é descritor curto, nunca enunciado.
- Regras de classificação já decididas pelo usuário (17/11/2026): regime disciplinar do policial e regime jurídico dos servidores estaduais → **LI** (subtemas "Estatuto e organização da Polícia Civil" e "Regime disciplinar"); **REG** fica só para história/geografia e Constituição estadual; "Provas e busca e apreensão" etc. segue o vocabulário FGV; PC-AL 2021: itens 31–35 de DH são Convenção Americana (permanecem em DH); AL agente 97 (maus antecedentes) fica em DPP por cautela.
- Mapa item a item de reclassificação: `scripts/reclassificar_oi_cebraspe.py` (reexecutável a partir de `questoes.csv`).
- A classificação das provas do Cebraspe foi feita pelo modelo a partir do caderno: **revisar se algum tema parecer fora do lugar**. Desde a etapa E14 (18/11/2026), as 11 provas Cebraspe da linha OI usam o **vocabulário da FGV** (subtemas harmonizados, ver seção 16). Desde a etapa E8 (18/11/2026), as 9 provas Cebraspe de Delegado estão classificadas **item a item** (mapa das 6 antes classificadas por bloco em `scripts/rodadas/e8_classificacao_20261118.csv`, reaplicável com `classificar_e8_20261118.py`); a taxonomia não tem mais subtemas provisórios.
- Disciplina segue o **conteúdo** do item, não a seção do caderno (ex.: prisão temporária, interceptação, LEP, Estatuto do Desarmamento e colaboração premiada → LPE; arquivamento, busca e apreensão, flagrante e fiança → DPP). Cada mudança fica em `obs` ("E8 18/11/2026: disciplina era X").

## 8. Comparativo FGV × Cebraspe

Seção própria em cada radar, calculada **só em % da prova** (nunca contagem absoluta), sobre a mesma taxonomia.

1. Participação por disciplina nas duas bancas, lado a lado, com a diferença em pontos percentuais.
2. Concordância do ranking de disciplinas: **correlação de ordem (Spearman)** e sobreposição de **top 5 e top 10**.
3. Assuntos em comum, exclusivos da FGV e exclusivos do Cebraspe; **Jaccard** por disciplina.
4. **Assuntos de ouro**: Núcleo 1 nas duas bancas (estudo seguro qualquer que seja a banca).
5. Recortes cobrados por banca em cada assunto (seção 6).
6. Estilo de cobrança (leitura qualitativa): letra de lei × caso aplicado/jurisprudência; formato (múltipla escolha com 5 alternativas × Certo/Errado) e anulações.
7. **Selo de confiança** de cada lado (4.6).
Cada prova do Cebraspe leva a marca de formato (`mc5`, `ce`) e provas em formato diferente do TR (Certo/Errado) entram com a nota "formato diferente".

## 9. Base de provas e biblioteca

### 9.1 Esquema da prova (JSON/CSV por banca e cargo em `dados/provas/`)
`{key, nome, banca, uf, ano_edital, ano_prova, cargo, formato (mc5|mc4|ce), tipo_caderno, partes[{nome, caderno_url, gabarito_url, n, paginas}], gabarito_situacao (preliminar|definitivo), n, uso (completa|parcial|estrutura_edital|outra_banca), peso, fonte, data_consulta, hash_arquivo, bytes_arquivo, obs, questoes:[{q, disc, assunto, recorte, gab, pg, status}]}`.
- **Prova em várias partes** (conhecimentos gerais e específicos em PDFs separados; um específico por cargo) é uma prova com `partes[]`; fica `parcial` até todas as partes estarem lidas. PC-SE, PJC-MT e PC-DF têm esse formato.
- Itens anulados: guardar `status = anulada` e excluir do cálculo de gabarito, mantendo na contagem do total da prova (documentar).
- Chave: `<UF><AA>_<CARGO>` onde AA = ano do **edital**; `ano_prova` separado (ex.: `PCAL22_DEL`, `PCRJ21_DEL`).

### 9.2 Estado atual da base (levantamento de 18/11/2026 em cebraspe.org.br; arquivo `provas_cebraspe_links.md`)
**FGV:**
- **Delegado (5 provas, 460 questões, 100% lidas):** PR 2026 (100, gabarito preliminar, entra pela estrutura do edital), PI 2025 (80), MG 2025 (80), AM 2022 (100), RN 2021 (100). 133 assuntos (REG do PI excluído).
- **Agente/Investigador/Escrivão (Radar FGV Polícia Civil):** 13 provas (9 completas + 4 parciais), 886 questões, 145 assuntos.
- Links oficiais: `conhecimento.fgv.br/sites/default/files/concursos/...` (cadernos e gabaritos; endereços exatos nos JSONs).

**Cebraspe, Delegado (12 provas na base, cadernos e gabaritos em `cdn.cebraspe.org.br`):** `PCSE18_DEL`, `PCMA17_DEL` (prova 28/01/2018), `PJCMT17_DEL` (incluídas na E15, ver abaixo), `PCPE16_DEL`, `PCPB21_DEL`, `PCRJ21_DEL` (prova 2022), `PCES22_DEL`, `PCRO22_DEL`, `PCAL22_DEL` (prova 09/07/2023, 120 itens C/E, 6 anulados), `PCCE25_DEL`, `PCDF26_DEL` (120 itens C/E, 9 anulados), `PCMA26_DEL` (100 q; **gabarito definitivo pendente**). Registro de 17/11: 780 q em 8 provas, mais as 120 do PC-AL. **Todas classificadas item a item desde 18/11/2026 (E8)**; gabaritos de RJ, ES, PB, RO, PE 2016 e AL 2023 conferidos 580/580 com os definitivos oficiais. ES, PB, RO e AL têm caderno em duas partes (conhecimentos gerais em PDF separado, `partes[]` em `provas.json`).
**Cebraspe, linha OI (16 provas na base):** `PCDF19_ESC`, `PCDF20_AGT`, `PCSE21_AGT`, `PCSE21_ESC`, `PCRO22_ESC` (incluídas na E15), `PCGO16_AGT`, `PCGO16_ESC`, `PCPE16_AGT`, `PCPE16_ESC`, `PCMA17_INV`, `PCMA17_ESC` (60 q, prova 28/01/2018), `PCAL21_AGT`, `PCAL21_ESC` (120 itens C/E; **caderno do Cebraspe tem fonte ilegível na capa; a classificação usou cópia legível do QConcursos, conferida só por amostra, item a item pendente**), `PCPB21_AGT`, `PCPB21_ESC`, `PCRO22_AGT`.
**Etapa E15 (18/11/2026): as 8 provas que estavam fora da base foram incluídas** (870 itens, classificação item a item, gabarito definitivo oficial lido do PDF; 38 itens anulados): Delegado PC-SE 2018 (150 itens C/E), PC-MA 2017/18 (100 q) e PJC-MT 2017 (80 q); linha OI PC-DF 2019 escrivão (120 C/E, prova 2021), PC-DF 2020 agente (120 C/E, prova 2021), PC-SE 2021 agente e escrivão (100 C/E cada; aplicação em 19/09/2021 segundo imprensa, fonte_oficial = não) e PC-RO 2022 escrivão (100 q). Nenhuma está fora da base agora.
**Sem caderno utilizável:** PC-PE 2023/24 (só gabaritos), PC-GO 2016 Delegado (nada na página). **Ainda não aplicadas (ficam como `aguardando`):** `PC_MA_26_INVESTIGADOR`, `PC_AL_26`, `PC_PE_26`. **Fora do escopo:** perícia, administrativos, TPAG, PF, polícia penal, PM; provas Cespe anteriores a 2016.
**Partes (E10, 18/11/2026):** GO 2016 (CB1 1–20, CG1 21–50, específico 51–70), PE 2016, MA 2017, PB 2021 e RO 2022 da linha OI também têm conhecimentos gerais em PDF separado (`partes[]` em `provas.json`; atribuição conferida pelo gabarito definitivo de cada parte).
**Recência da linha OI Cebraspe: nenhuma prova após 2022**; a hipótese do OI tem confiança menor e deve ser atualizada quando saírem as provas de 2026.
Editais Cebraspe 2026 lidos (varredura dos últimos 2 anos para agente/investigador/escrivão): só PC-MA OI, PC-AL e PC-PE; PC-CE 2025 OI é da CEV/UECE e PC-ES 2025 OI é da Ibade (outras bancas, fora).

### 9.3 Link direto para a questão no caderno
- Guardar `pg` (página no PDF) por questão e por parte do caderno. Link: `caderno_url#page=N`; exibir sempre o texto **"p. N"** ao lado (celulares ignoram `#page`).
- Calcular `pg` lendo o texto de cada página (pdf.js ou equivalente) e localizando o início de cada questão numerada; **conferir que o total encontrado bate com `n` da prova** e abrir amostras. Mapear apenas o **tipo de caderno** disponível (tipo 1/único) e avisar na tabela.
- Se o PDF tiver fonte sem mapeamento (texto ilegível), registrar o problema e a fonte alternativa usada (ex.: QConcursos), com data e grau de conferência.
- Os links são usados em: base de questões, tabela de assuntos (recortes), comparativo, treino por assunto e planejador.
- Páginas de concurso do Cebraspe só carregam com JavaScript: usar navegador (não `curl`); ler PDFs do `cdn.cebraspe.org.br` com pdf.js na própria página. PDFs de texto longo truncam em ~92 mil caracteres em leitores simples; paginar.

### 9.4 Aba "Biblioteca de provas"
Tabela única (ampliação de "Provas da base"): banca, cargo, concurso, ano do edital e da prova, formato, uso (completa/parcial/estrutura/outra banca), peso, gabarito (preliminar/definitivo), links oficiais do caderno e do gabarito (com página), **cópia no Drive** (link), `ultima_verificacao`, status do link (`ok`/`quebrado`/`mudou_tamanho`). Colunas e comportamento de "Provas da base" e "Base de questões com gabarito" **permanecem como estão** (prova, recorte, mostrar/ocultar gabarito, situação); só se acrescenta a coluna do caderno com "p. N".

### 9.5 Backup no Drive
- Os PDFs ficam em `provas/<banca>/<cargo>/<ano>/` (local, fora do controle de versão); essa pasta fica **dentro da pasta sincronizada do Drive para computador** do usuário (via recomendada: sem credenciais). Alternativa: script com API do Drive (credencial fora do repositório).
- O link oficial é usado no dia a dia; a **cópia do Drive é reserva** (link só abre para o dono; pasta privada, nunca pública; cadernos são material protegido da banca).
- `scripts/verificar_links.py` testa os links oficiais, compara tamanho/hash e lista o que quebrou ou mudou (paginação pode mudar). `scripts/baixar_provas.py` baixa só o que a biblioteca lista e relata o que não conseguiu (o usuário coloca à mão na pasta).

## 10. Páginas

Padrões comuns: HTML autossuficiente (CSS e JS inline, dados em `const D`), tema claro/escuro por tokens CSS, funciona em celular (gutter de 16 px, sem rolagem horizontal), acessível (foco visível, rótulos), emblema original, aviso do rodapé (seção 2). **Identidade visual e fontes: seção 10.0.**

### 10.0 Identidade visual (reaproveitar os painéis já publicados)
- **Base obrigatória:** usar como modelo o HTML e o CSS dos painéis existentes em `dados/brutos/` (ou `paineis/modelo/`): "Radar PC-TO Delegado" como referência principal e "Radar FGV Polícia Civil" como segunda. Não redesenhar do zero; reaproveitar componentes: cabeçalho com contador, KPIs, barras do ranking com selos de faixa, ficha da disciplina, tabelas de assuntos com selos de núcleo, curva de Pareto em SVG, mapa de calor com legenda, simuladores de horas e tabela de base. Os radares SES-TO (Enfermeiro, Fisioterapeuta) servem só como referência de layout e metodologia.
- **Estilo:** "dossiê de investigação". Coluna central de até 1180 px, grade com espaçamento de 20 px, cartões de 6 px de raio com borda fina, cabeçalho com linha de 2 px, rótulos em caixa-alta mono de 11 px. Em telas estreitas, as duas colunas viram uma (breakpoint ~860 px).
- **Tokens (claro):** fundo `#f4f5f7`, painel `#ffffff`, texto `#141b2b`, apagado `#566070`, linha `#dde1e7`, faixa A `#1d3a6e`, B `#9db4d8`, C `#c9cdd3`, destaque `#a8541a`, alerta `#b5541c`, positivo `#2e7d4f`, chip `#eaeef5`, estrela `#b8860b`.
- **Tokens (escuro):** fundo `#0f171b`, painel `#162228`, texto `#e4ecef`, apagado `#93a4ac`, linha `#26353c`, A `#6f9be8`, B `#34507c`, C `#4a5058`, destaque `#f0a066`, alerta `#f08a4b`, positivo `#5cc489`, chip `#1d2d34`. Dar `background` explícito ao `body`; respeitar `prefers-color-scheme` e aceitar `data-theme="light|dark"`.
- **Verde reservado ao Tocantins** (vista do edital TO 2014 e tudo que for "outra banca"/local do TO): claro `#1f7a52` (B `#9fd3b6`, C `#cfd8d2`, chip `#e7f3ec`); escuro `#5cc489` (B `#2f6b4c`, C `#47524c`, chip `#18302a`). Não usar o verde para FGV nem Cebraspe: definir duas cores distintas para as bancas, diferentes do verde e do azul das faixas, e registrar em `config/`.
- **Mapa de calor:** escala `#FFF2B8`, `#FFD84D`, `#FFAE1F`, `#FF7417`, `#D9381E`, `#9E0F45` (menos para mais questões), sempre com legenda.
- **Fontes:** IBM Plex Sans Condensed (títulos, 500–700), Source Sans 3 (texto, 400–600) e IBM Plex Mono (números e rótulos). Como os painéis devem abrir **offline**, **embutir as fontes no HTML (WOFF2 em base64, só os pesos usados)**; se não for possível, usar a pilha de reserva `"Arial Narrow", Arial` (títulos), `"Segoe UI", Arial` (texto) e `ui-monospace, Menlo` (mono). Nunca depender de CDN.
- **Painéis gerados por padrão com estas regras; refinamentos visuais posteriores (por skill ou manualmente) são permitidos**, desde que o tema fique em arquivo próprio (`config/tema.json` + CSS), sem tocar nos cálculos, e que as regras da seção 2, as seções das 10.1 e 10.2, os filtros da 10.4 e os testes da seção 11 continuem passando.
- **Aviso de direitos:** o emblema é original (escudo + radar); não usar brasão nem símbolo oficial da Polícia Civil (seção 2). Estrutura de dados `D`: `disc`, `views`, `provas`, `heat`, `outras`, `out_ass`, `ass`, `bank`, `params`, `concurso` (ficha, seção 3), `comparativo`, `biblioteca`.
Formato das linhas: `ass` = `[disc, sub, prio, n, provas, w, ult, det, ex, rank, cum, nuc]` (acrescentar por-prova e recortes completos); `bank` = `[prova, n, disc, sub, recorte, gab, status, pg]`.

### 10.1 Radar PC-TO Delegado 2026 (`paineis/radar_pcto_delegado.html`)
Cabeçalho com contador de questões lidas; **ficha do concurso** (seção 3, com etiquetas confirmado/projeção/fonte/data); seletor de **cenário/edital**; observações FGV × Cebraspe × Aroeira 2014 (formato, peso das disciplinas, estilo de cobrança, Português, conteúdo local); KPIs (top 3, bloco jurídico, faixa A, Núcleo 1); ranking de disciplinas (filtro por faixa, ficha da disciplina); assuntos recorrentes (seção 6); Pareto; mapa de calor disciplina × prova; comparativo (seção 8); plano de horas (proporcional às questões esperadas); provas da base/biblioteca; base de questões com gabarito.
Números atuais (FGV Delegado, 100 q): faixa A: DP 14,57, LPE 14,31, DPP 13,79, DC 12,23, DA 10,60, DH 7,81 (≈ 73); B: ML 6,81, LI 6,06, CRIM 4,52; C: DCIV 3,61, REG 2,45, DAMB 1,68, DFT 1,56, LP 0 (piso na vista do TO).

### 10.2 Radar PC-TO Oficial Investigador 2026 (`paineis/radar_pcto_oi.html`)
Mesma estrutura, 80 questões, com base FGV (agente/investigador/escrivão/oficial) e Cebraspe (16 provas + edital MA 2026 + presença nos editais 2026). Disciplinas gerais (LP, INF, RLM, CONT, EST, ADM, REG) e jurídicas/técnicas (DP, DPP, DA, DC, LPE, DH, ML, CRIM). Aviso de confiança menor (provas até 2022). Reservar espaço para **redação** (20 pontos no modelo MA; TR do TO: redação sobre conhecimentos específicos).
Números atuais (FGV, linha agente): faixa A: LP 17,3, INF 11,7, DC 9,7, DA 8,2, DP 8,0 (≈ 55).

### 10.3 Planejador de estudos (`paineis/planejador.html`, página separada)
- **Entradas**: cargo e cenário; data da prova (ou estimada, trocável); data de início; horas por semana; dias da semana e horas por dia; estado de cada assunto (feito, em revisão); acertos por assunto (opcional).
- **Regras de geração**: horas divididas por disciplina na mesma regra do plano de horas atual (questões esperadas); dentro da disciplina, ordem **Núcleo 1 de todas → Núcleo 2 → Núcleo 3 → cauda**; bloco por assunto com data, duração e tipo (teoria, questões, revisão); **revisões espaçadas** (1, 7, 30 dias); semanas de **simulado** perto da prova; **máx. 2 disciplinas por dia**; duração mínima de bloco; horas reservadas para **redação/peça prático-profissional** e, no Delegado, **oral e títulos** como etapas posteriores; meta de classificação para a correção da discursiva (5× vagas por grupo, seção 3).
- **Replanejamento**: se atrasar, redistribui o que falta até a prova. **Troca de cenário** (hipótese → edital oficial) recalcula tudo. Deslocar horas para assuntos fracos dentro do mesmo núcleo.
- **Materiais** (`materiais/<disciplina>/<assunto>/` + `materiais/indice.json` ligando assunto → arquivos): cada bloco indica o material; treino por assunto abre as questões com link para a página (seção 9.3). Materiais são do usuário e ficam privados.
- **Marcar como feito**, progresso salvo no navegador (try/catch; pode falhar em janela privada) com **exportar/importar JSON** como backup. Exportar calendário **.ics** e versão para impressão.
- O planejador **lê os mesmos dados** dos radares; qualquer correção nas estatísticas se reflete no cronograma. É estimativa organizada pelos pesos, não garantia.
- **Implementação (E12, 18/11/2026):** `scripts/gerar_planejador.py` lê os dados embutidos nos radares gerados (mesmos cenários, assuntos, núcleos e questões) e grava `paineis/planejador.html` (modelo `scripts/planejador_modelo.html`); o cronograma é calculado no navegador. Parâmetros em `config/planejador.json`. Regras aplicadas: horas de conteúdo = horas disponíveis − simulados (semanas finais) − discursiva (bloco semanal); por disciplina na proporção das questões esperadas do cenário; dentro da disciplina, por índice dentro de cada núcleo; assunto abaixo do mínimo fica "sem tempo" e devolve as horas; fila Núcleo 1 de todas → 2 → 3 → cauda (um núcleo só começa quando o anterior terminou; sobra do dia vira folga); teoria 50%, questões 30%, revisões 20% em 3 blocos (+1, +7, +30 dias da teoria; revisões curtas não contam no limite de 2 disciplinas por dia; revisão grande entra em partes); estados por assunto (pendente, teoria feita, em revisão, feito); acerto abaixo de 60% dá peso × 1,5 dentro do mesmo núcleo e disciplina. "Replanejar a partir de hoje" converte os blocos marcados em estado e redistribui o resto. Data da prova sem fonte oficial: hoje + 180 dias, marcada como hipótese e trocável. Progresso, acertos e índice de materiais só no navegador (localStorage com try/catch) e em JSON exportado; nada pessoal no HTML. `materiais/indice.json` (fora do git) é gerado a partir de `materiais/<disciplina>/<assunto>/` e importado na página.

### 10.4 Filtros vinculados entre abas (parâmetro `config/filtros.json`)
Objetivo: ao escolher o cargo (a página), o cenário/banca e, no ranking de disciplinas, uma **faixa** (A, B ou C), as demais abas passam a mostrar **automaticamente** só o que corresponde à seleção.
- **Estado único da página:** `{cenario, banca (FGV|Cebraspe|Comparar), faixa (todas|A|B|C), disciplina, prioridade, nucleo, prova, busca}`. O cargo é fixo em cada radar; no planejador e no comparativo ele é seletor.
- **Parâmetro de vínculo** (ligado por padrão, editável depois sem mexer no código): `vinculo.global = true|false` e, por painel, `true` (filtra), `"destacar"` (mostra tudo e realça o selecionado) ou `false`. Padrão: `ranking_assuntos: true`, `pareto: true`, `mapa_calor: true`, `plano_horas: true`, `base_questoes: true`, `comparativo: true`, `biblioteca: "destacar"`. Botões visíveis "Vincular filtros" (liga/desliga) e "Limpar filtros".
- **Regras de correlação:**
  - Faixa escolhida no ranking → tabela de assuntos mostra só as disciplinas dessa faixa; o seletor de disciplina da tabela fica restrito a elas.
  - Clique numa disciplina do ranking → define `disciplina`, abre a ficha e leva aos assuntos dela.
  - Clique numa linha de assunto → abre a base de questões já filtrada por disciplina e assunto, com os links "p. N" (seção 9.3).
  - Clique numa célula do mapa de calor → base de questões filtrada por disciplina e prova.
  - Pareto e plano de horas respeitam a faixa/disciplina escolhida. **Núcleos, faixas, índices e estrelas nunca mudam com filtro**: são calculados sobre o conjunto completo do cargo e do cenário; o filtro só decide o que aparece. O plano de horas mostra as horas **sem renormalizar** e avisa quando só parte das disciplinas está visível.
  - No comparativo, a faixa e a disciplina filtram as linhas de assuntos em comum e exclusivos.
- **Página inicial (hub) `paineis/index.html`:** escolher **cargo** (Delegado ou Oficial Investigador), cenário/banca e, opcionalmente, disciplina, faixa e núcleo; ao confirmar, abre o radar do cargo já com esses filtros no `#hash`. Cada radar e o planejador também têm a barra global abaixo, para trocar sem voltar ao hub.
- **Barra global de filtros** (fixa no topo, recolhível no celular): cenário, banca, **disciplina**, faixa, núcleo, prioridade e prova. Ela é a fonte única do estado; os filtros locais de cada tabela passam a ser atalhos que alteram essa mesma barra, para as abas nunca ficarem fora de sincronia.
- **Matriz de vínculo por aba** (o que cada filtro faz; `true` = filtra, `D` = destaca, `-` = não se aplica):

| Aba | cenário/banca | disciplina | faixa | núcleo | prova |
|---|---|---|---|---|---|
| Ranking de disciplinas | true | D | true | - | - |
| Assuntos recorrentes | true | true | true | true | true |
| **Núcleos de estudo (Pareto)** | true | true | true | D | - |
| **Mapa de calor** | true | true | true | - | true |
| Plano de horas | true | true | true | - | - |
| Base de questões | true | true | true | true | true |
| Comparativo FGV × Cebraspe | true | true | true | true | - |
| Biblioteca de provas | D | - | - | - | true |
| Planejador | true | true | true | true | - |

- **Núcleos de estudo e mapa de calor com disciplina selecionada:** o **Pareto** passa a mostrar a curva e os núcleos **só dos assuntos daquela disciplina**, mantendo a numeração de núcleo global (um assunto continua "Núcleo 2" mesmo que, dentro da disciplina, seja o primeiro) e, como opção, um segundo modo "Pareto interno da disciplina" com o acumulado recalculado só nela, rotulado como tal. O **mapa de calor** passa a mostrar a linha daquela disciplina e abre em **detalhe assunto × prova** (quantas questões de cada assunto em cada prova), com legenda e clique que leva à base de questões. Com várias disciplinas selecionadas (por faixa), mostra todas as linhas da faixa.
- **Cabeçalho de estado:** chips dos filtros ativos, contador "N de M assuntos" (região `aria-live`) e botão de limpar. Funciona em tela estreita.
- **Persistência e atalhos:** o estado vai no `#hash` da URL (ex.: `#cenario=CEBRASPE&faixa=A`), **sem dados pessoais**. O planejador (10.3) aceita o mesmo hash para gerar o cronograma só da faixa ou do núcleo escolhido.
- **Mudança de cenário** recalcula as faixas e reaplica os filtros; se a disciplina filtrada deixar de existir naquele cenário, limpar o filtro e avisar.
- **Testes (seção 11):** as linhas exibidas batem com o contador; nenhum filtro altera faixa, núcleo, índice ou estrela; o hash restaura o mesmo estado.
- **Implementação (E11, 18/11/2026):** estado único `S` em `scripts/radar_pcto_modelo.html`, um só caminho de renderização (`aplicar()`), matriz e vínculo lidos de `config/filtros.json` (embutido na página). Prioridade segue a coluna núcleo; "assunto" (botão "questões ›" na linha do assunto ou célula do detalhe do mapa) filtra o ranking de assuntos e a base. Vínculo desligado: cenário e banca valem em todas as abas; os demais filtros só no ranking de assuntos e na base. Base de questões e mapa de calor mostram as provas da banca escolhida ("Comparar" = todas). Hub `paineis/index.html` gerado por `gerar_radar.py` (modelo `scripts/hub_modelo.html`). Testes no navegador: `scripts/testes_filtros.js`, rodado por `testes.py` no Chrome sem janela (PENDENTE se não houver Chrome).

## 11. Qualidade e testes (rodar antes de qualquer publicação)

`scripts/testes.py` (obrigatório em CI local); falha bloqueia a geração. Verificações herdadas e novas:
- Soma das esperadas de cada vista = total da vista (100, 80, 60...); faixas coerentes com os cortes.
- Mapa de calor = base de questões; `n` lido = total da prova (100% lido) nas provas `completa`.
- Pareto chega a 1; acumulado monótono; núcleos conforme os cortes; sem assunto duplicado; sem disciplina `OUT`.
- Toda questão com gabarito e situação; anuladas tratadas; gabarito definitivo × preliminar registrado.
- Número de questões com `pg` = `n`; links oficiais respondem; tamanhos conferem.
- Taxonomia: todo assunto classificado existe em `config/taxonomia.json`.
- Comparativo: percentuais somam 100 por banca; Spearman e Jaccard calculados sobre a mesma lista.
- Nenhum campo de enunciado/alternativa presente nos dados (checagem por tamanho e padrão).

## 12. Estrutura do repositório

```
CLAUDE.md                      este arquivo
config/                        recencia.json, pesos_cargo.json, faixas.json, cenarios_*.json, taxonomia.json, filtros.json, tema.json
dados/brutos/                  extrações dos artefatos originais, sem alteração
dados/provas/                  provas classificadas por banca e cargo (JSON/CSV)
dados/editais.json             painel de monitoramento de editais
dados/concurso_pcto.json       ficha do concurso (confirmado × projeção, com fontes)
provas/                        PDFs de cadernos e gabaritos (sincronizada com o Drive; fora do git)
materiais/                     materiais de estudo do usuário (privado)
paineis/                       radar_pcto_delegado.html, radar_pcto_oi.html, planejador.html (gerado por gerar_planejador.py; modelo scripts/planejador_modelo.html)
paineis/modelo/                HTML dos radares já publicados (referência de layout, seção 10.0)
paineis/index.html             página inicial: escolher cargo, cenário e filtros (seção 10.4; gerada por gerar_radar.py a partir de scripts/hub_modelo.html)
scripts/                       adicionar_caderno.py, biblioteca.py (lista de arquivos), baixar_provas.py, mapear_paginas.py, espelhar_drive.py, construir_cenarios.py, gerar_radar.py (+ motor_radar.py, radar_pcto_modelo.html, gerar_radar_multibanca.py),
                               gerar_planejador.py, verificar_links.py, baixar_provas.py, testes.py (+ testes_filtros.js e testes_planejador.js, testes no navegador)
docs/                          metodologia.md, lacunas.md, backtest.md, COMO_ATUALIZAR.md, historico.md
```

## 13. Como atualizar (ordem obrigatória)

- **"inclua o caderno do <concurso>"**: ler caderno e gabarito, classificar cada questão (sem copiar enunciado) na taxonomia, `adicionar_caderno.py` → `baixar_provas.py` → `mapear_paginas.py` → `construir_cenarios.py` → `gerar_radar.py` (ambos os cargos e a página inicial) → `gerar_planejador.py` → `espelhar_drive.py` → (`backtest.py`, se mudou critério) → `testes.py`.
- **"atualize o painel de editais"**: conferir site da banca e notícias, ajustar `dados/editais.json` (`edital_oficial`, `caderno`, `ressalvas`), rodar o gerador do painel.
- **"saiu o edital do PC-TO"**: ler edital oficial, preencher `dados/concurso_pcto.json` com `fonte_oficial = true`, ativar modo `edital_oficial`, trocar projeção por disciplinas e pesos reais, atualizar seção 3 (incluindo Lei do estatuto) e registrar diferenças em relação ao TR; refazer o teste de cobertura do edital (cada assunto da base marcado dentro/fora do conteúdo programático).
- **"atualize os links"**: `verificar_links.py`, regerar a biblioteca, avisar o que quebrou.
- Provas `aguardando` (PC-MA 2026 OI, PC-AL 2026, PC-PE 2026): ao serem aplicadas, incluir o caderno; considerar tarefa agendada de aviso.
- Após qualquer inclusão: atualizar seção 15 (estado) e seção 16 (registro) deste arquivo.

## 14. Pendências e decisões abertas (aguardam o usuário)

1. ~~Pesos Cebraspe × FGV~~: resolvido em 18/11/2026 (E13): **70/30 Delegado e 90/10 OI**, as melhores do backtest (`docs/backtest.md`); curva quase plana, refazer o teste quando houver mais provas. Aplicados no cálculo em 18/11/2026 (E7), sobre a previsão Cebraspe 50/50. O edital TO 2014 está **fora do cálculo** (só ressalva para REG e legislação local).
2. **Unificar as tabelas de recência** FGV e Cebraspe ou manter por banca. (Anos intermediários do Cebraspe: resolvido em 18/11/2026 por interpolação linear, ver seção 16 e `config/recencia.json`.)
3. **Peso de cargo do escrivão FGV** (0,7) × cargo unificado "Oficial Investigador" no TO; revisar quando o edital sair.
4. **Lei de estatuto/Legislação Institucional** (seção 3.4): Lei 3.461/2019 × Leis 14.735/2023 e 2.314/2010 (red. 4.948/2025).
5. ~~Incluir as 8 provas do Cebraspe fora da base~~: resolvido em 18/11/2026 (E15; ver seção 16).
6. **Conferir o TR original** quando o usuário conseguir o arquivo (números de vagas, fases, discursivas).
7. ~~Formato de cada prova Cebraspe na base~~: resolvido em 18/11/2026 (E5). Campo `formato` em `provas.json`, inferido das letras do gabarito: 34 `mc5`, 4 `ce` (DF 2026, AL 2023, AL 2021 agente e escrivão), 2 `mc4` (Aroeira 2014).
8. Pendências de dados: provas Aroeira 2014 sem caderno na base (sem "p. N"); gabarito definitivo do PC-MA Delegado 2026; cadernos PC-PE 2023/24; conferência item a item do PC-AL 2021 (cópia QConcursos); gabarito do PC-PR 2026: definitivo de 11/11/2026 já consta da base (`gabarito_obs` em `provas.json`). `ano_edital` sem fonte em 15 provas FGV (lacuna; ver `scripts/testes.py`).
9. Provas do FGV com número de **cadernos tipo** diferentes: mapear só o tipo disponível e avisar.

## 15. Estado em 18/11/2026

- Cebraspe contratado para o PC-TO 2026 (noticiado em 16/11/2026); TR preliminar lido por resumos (seção 3); **edital não publicado**.
- **Migração concluída (E0 a E14):** mapa em `docs/historico.md`; cálculo em `docs/metodologia.md`; lacunas em `docs/lacunas.md`; teste de acerto em `docs/backtest.md`.
- **Base:** 48 provas e 4.136 questões em `dados/provas/` (FGV Delegado 5, FGV linha agente 13, Cebraspe Delegado 12, Cebraspe linha OI 16, Aroeira 2014 duas); Cebraspe Delegado todo classificado item a item; 135 PDFs oficiais em `provas/` (fora do git) com cópia em `G:/Meu Drive/concursos-policia-civil/provas`; "p. N" em 3.996 questões.
- **Cenário-hipótese do PC-TO:** Delegado 70% Cebraspe + 30% FGV; Oficial Investigador 90% + 10% (decisão de 18/11/2026); regra de presença 2025–26; Aroeira fora do cálculo.
- **Páginas** em `paineis/`: `index.html` (início), `radar_pcto_delegado.html`, `radar_pcto_oi.html`, `planejador.html` (geradas por `gerar_radar.py` e `gerar_planejador.py`), mais as páginas antigas (`radar_*_multibanca.html`, `pcto26_cebraspe.html`, `painel_editais.html`) e os modelos publicados em `paineis/modelo/`.
- **Testes:** 168 (166 OK, 2 PENDENTE por lacuna de dado: `ano_edital` de 15 provas FGV e provas Aroeira sem caderno).
- Radares originais publicados no Claude (artefatos privados, não oficiais): "Radar PC-TO Delegado" e "Radar FGV Polícia Civil" (22/10/2026); ficam desatualizados em relação aos radares desta pasta e só são republicados se o usuário pedir.
- Fatos de outros concursos usados como referência: PC-PE 2026 (Cebraspe, edital oficial; Delegado em 14/03/2027); PC-MA 2026 (Cebraspe; Delegado aplicado em 01/11/2026); PC-AP 2026 (Cesgranrio, 06/12/2026, 80 q); PC-BA (AOCP, 06/12/2026, 100 q, 40 gerais + 60 específicos, sem divisão por disciplina); PC-RJ 2026 (FGV só Peritos e Piloto; Delegado via Cesgranrio). Cesgranrio, AOCP, Vunesp e Idecan estão previstas para a primeira rodada de bancas, sem provas classificadas ainda.

## 16. Registro de decisões e histórico

- 18/11/2026 (usuário, etapa E15): **inclusão das 8 provas Cebraspe que estavam fora da base** (pendência 14.5). Script `scripts/rodadas/incluir_oito_provas_e15_20261118.py`, mapa em `scripts/rodadas/e15_classificacao_20261118.csv` (reaplicável). 870 itens lidos nos cadernos oficiais (baixados de `cdn.cebraspe.org.br` para `provas/`), classificados item a item, gabarito definitivo lido do PDF (anuladas = X, status anulada; contam no total). Provas: PCSE18_DEL (150), PCMA17_DEL (100; prova 28/01/2018), PJCMT17_DEL (80), PCDF19_ESC (120), PCDF20_AGT (120), PCSE21_AGT e PCSE21_ESC (100 cada), PCRO22_ESC (100). Anos: `ano_prova` pelo caderno ou gabarito (SE 2021 em 19/09/2021 segundo imprensa, não oficial; ano do edital do PC-DF 2020 pelo nome da página, não verificado). **Vocabulário novo (decidido por necessidade da classificação):** disciplina **ING** (Língua Inglesa; 10 itens em cada prova do PC-DF; só histórico, sem presença em 2025–26, fica fora do número) com 2 subtemas; em REG, 4 subtemas regionais (MT: história e geografia, Constituição estadual; SE e DF: história e geografia). Conferência do gabarito com as justificativas oficiais dos cadernos do PC-DF: 169 de 170 itens com justificativa conferem; PC-DF 2019 q70 diverge (definitivo E, justificativa Certo, anterior aos recursos) e ficou anotada em `obs`. PC-DF 2020, itens 1 a 50, vêm em PDF sem camada de texto: classificados pelas imagens das páginas, páginas gravadas em `config/biblioteca.json` (`paginas_manuais`). Efeito: Delegado 12 provas (1.750 questões na base do radar), linha OI 16 provas (2.386); selo da hipótese: Delegado 8 provas desde 2021 (igual), OI de 5 para 10 provas, ainda limitado a "média". Hipótese do OI (80 q) antes → agora: DP 8,46 → 7,60, DPP 7,52 → 6,90, LPE 7,20 → 6,57, DA 6,73 → 6,34, CONT 3,57 → 4,13, RLM 3,50 → 3,99, REG 2,56 → 3,10, EST 2,14 → 2,71, LP 9,92 → 10,05; faixa muda só em DH (C → B). Hipótese do Delegado: DP 13,21 → 13,35, LPE 12,65 → 12,98, DPP 12,50 → 12,43; faixa muda só em DAMB (B → C); ETI entra no cenário Cebraspe médio e fica fora do número (sem presença em 2025–26). Comparativo: Delegado Spearman 0,848 → 0,861, assuntos em comum 99 → 102, ouro 18 → 19; OI Spearman 0,844 → 0,881, assuntos em comum 98 → 108, ouro 12 → 14. **Backtest refeito (nenhum parâmetro mudado):** Delegado 70/30 = 26,91 × melhor 75/25 = 26,89 (curva plana); OI agora com 10 provas-alvo: 90/10 = 29,82 × melhor 70/30 = 29,44 (diferença de 0,4 ponto: **decisão do usuário** se muda a mistura do OI).- 18/11/2026 (usuário, após a E14): **reclassificação das 11 provas Cebraspe da linha OI com o vocabulário fino** (880 questões; `scripts/rodadas/reclassificar_oi_e14_20261118.py`, mapa em `scripts/rodadas/e14_classificacao_20261118.csv`, reaplicável). Problema: subtemas largos ("Interpretação e gramática" em 99 de 122 questões de Português) e nomes diferentes dos da FGV para a mesma matéria ("Inquérito policial" × "Inquérito policial e investigação"), que escondiam o que as bancas têm em comum. Feito em duas passadas. **1ª passada:** (1) 519 questões com subtema novo (renomeações para o nome que a FGV usa na linha OI e divisão de subtemas largos por questão, pelo descritor já gravado; as 107 questões cujo `assunto` era genérico, de Português, Raciocínio Lógico e Estatística de RO, foram lidas nos cadernos oficiais em `provas/` e ganharam descritor novo); (2) **4 mudanças de disciplina** pelo critério de conteúdo da E8: prisão temporária (Lei 7.960) de DPP para LPE (MA 2017 investigador q52, PB 2021 escrivão q40, PE 2016 escrivão q57, GO 2016 escrivão q69); (3) gabarito, situação e status das questões não mudam; (4) taxonomia sem subtema novo; os 33 subtemas que ficaram sem uso saíram (como na E8) e o nome antigo virou sinônimo do novo. **2ª passada (releitura completa, pedida pelo usuário):** as 880 questões foram conferidas item a item contra o texto dos cadernos oficiais em `provas/` (resumo de cada questão e das alternativas, no scratchpad; nada guardado). Achou 33 questões fora do lugar, que viraram `CORRECOES` no script: **3 mudanças de disciplina** (MA 2017 investigador q37: DP → DC, súmula vinculante e reclamação; MA 2017 escrivão q49: DPP → LPE, interceptação telefônica; PE 2016 escrivão q49: DP → LPE, crimes ambientais); GO 2016 itens 16 a 20 de Informática (agente e escrivão) estavam com subtemas trocados (segurança da informação classificada como editores, internet e redes); DP: interpretação analógica (MA escrivão q38), subtração de incapazes é crime contra a família (PB agente q24), lugar do crime (PE agente q42), favorecimento real (MA escrivão q44); LPE: caça ilegal (PB escrivão q47) e ECA e Juizados cíveis fora do campo penal (GO q22, q23, q41; subtemas "ECA" e "Juizados Especiais" voltaram à taxonomia, o nome sai dos sinônimos); DC/DA/LI/LP: 7 ajustes de subtema (MA investigador q30, RO q82, PB escrivão q18, RO q86, q87, q88, MA q1 e q5 de Português). O restante (847 questões) foi confirmado sem mudança. Efeito final no comparativo da linha OI: assuntos em ambas as bancas 33 → 98 (210 → 183 assuntos distintos); assuntos de ouro 3 → 12; Spearman 0,842 → 0,844; Jaccard de Língua Portuguesa 0,00 → 0,82, Direito Administrativo 0,29 → 0,91, Direito Constitucional 0,05 → 0,82, Direito Penal 0,19 → 0,77. Efeito na hipótese do OI (80 questões, antes da reclassificação → agora): DPP 7,74 → 7,52, LPE 6,94 → 7,20, DP 8,55 → 8,46 (nenhuma faixa muda); a melhor mistura do backtest continua 90/10.- 18/11/2026 (usuário, etapa E14): documentação. Criados `docs/metodologia.md` (como cada número é calculado, com os valores vigentes de `config/`), `docs/lacunas.md` (o que não se sabe ou falta, com como fechar) e `docs/historico.md` (etapas E0 a E14 com commits e decisões); `docs/COMO_ATUALIZAR.md` com a ordem completa dos comandos; seção 15 reescrita com o estado atual (a anterior descrevia o espaço de trabalho reiniciado e a migração por fazer).
- 18/11/2026 (usuário, após a E13): mistura Cebraspe × FGV do cenário-hipótese passa de 75/25 para **70/30 no Delegado** e de 85/15 para **90/10 no Oficial Investigador**, as melhores misturas do backtest (erro médio 27,22 e 26,65 contra 27,26 e 26,72: diferença < 0,1 ponto, não conclusiva; registrado). Alterado só `config/cenarios_delegado.json` e `config/cenarios_oi.json` (`hipotese_pcto`); rótulos dos radares passam a ser lidos do config. Efeito na hipótese (questões): Delegado DP 13,1 → 13,2, LPE 12,5 → 12,7, DPP 12,4 → 12,5, DC 10,8 → 10,9, DH 4,4 → 4,6, LI 3,3 → 3,5 (nenhuma faixa muda); OI LP 10,2 → 9,9, DP 8,4 → 8,6, DPP 7,6 → 7,7 (nenhuma faixa muda). Assuntos, núcleos e recortes não dependem da mistura.
- 18/11/2026 (usuário, etapa E13): teste de acerto do método, só diagnóstico, **sem mudar parâmetros** (`scripts/backtest.py` → `docs/backtest.md` e `dados/backtest.json`). Cada prova Cebraspe de 2021+ (Delegado 8, linha OI 5) é prevista só com provas até o seu ano, pelo método do modelo, e comparada com a prova real (questões fora do lugar em 100). Resultado: o erro quase não muda entre misturas (Delegado: 27,3 em 75/25, melhor 27,2 em 70/30; OI: 26,7 em 85/15, melhor 26,7 em 90/10); o método erra menos que copiar a última prova (37,3 e 32,2). Diferenças < 1 ponto não são conclusivas com 5 a 8 alvos: manter 75/25 e 85/15 até decisão do usuário. Sem o peso de recência o erro do Delegado é 27,0 (a recência atual não melhora o resultado de forma mensurável). Mudar mistura ou recência exige autorização.
- 18/11/2026 (usuário, etapa E12): planejador de estudos (seção 10.3) em `paineis/planejador.html`, com seletor de cargo, cenário, banca dos assuntos, recorte (faixa, núcleo, disciplina; aceita o mesmo `#hash` dos radares, que ganharam o link "Planejador" com os filtros atuais), horas por dia da semana, .ics, impressão, exportar/importar progresso e materiais. **Valores iniciais propostos na E12** (`config/planejador.json`, editáveis): 2 h seg–sex e 4 h sáb; blocos de 0,5 a 2 h; assunto mínimo 1 h; teoria/questões/revisão 50/30/20%; revisões +1/+7/+30 dias; máx. 2 disciplinas por dia; 4 simulados de 4 h nas 4 semanas finais; discursiva 10% (Delegado) e 8% (OI); reforço de assunto fraco × 1,5 abaixo de 60% de acerto; data da prova hipotética = hoje + 180 dias. Testes: grupo "Planejador (10.3)" (36 verificações no navegador + sem dados pessoais + mesmos assuntos dos radares).
- 18/11/2026 (usuário): PC-PB 2021 agente, questões 19 e 20 marcadas como **anuladas** (gabarito definitivo `_VF` da parte geral, 09/03/2022, posterior ao de 07/03/2022 que dava A e D). Gabarito X, status anulada, nota em `obs`; continuam contando no total e na disciplina (regra da E5), sem efeito nos cenários. Script: `scripts/rodadas/anular_pb21_agt_20261118.py`.
- 18/11/2026 (usuário, etapa E11): filtros vinculados (seção 10.4) e página inicial. Barra global fixa no topo (recolhível no celular) com cenário, banca, disciplina, faixa, núcleo, prioridade, prova e busca; chips dos filtros ativos, contador "N de M assuntos" (aria-live), botões "Vincular filtros" e "Limpar filtros"; filtros locais viraram atalhos da barra. Correlações: faixa → só as disciplinas da faixa em todas as abas; clique na disciplina → filtra, abre a ficha (botão para os assuntos); "questões ›" no assunto → base filtrada por disciplina e assunto; célula do mapa → base por disciplina e prova; Pareto com disciplina mostra só os assuntos dela com núcleo global e opção "Pareto interno da disciplina"; mapa com disciplina abre o detalhe assunto × prova; troca de cenário sem a disciplina filtrada limpa e avisa. Estado no `#hash` (sem dados pessoais). `config/filtros.json`: estado inicial passa a ser o cenário-hipótese (era `CEBRASPE`, anterior à decisão da E7); colunas `prioridade` (igual a núcleo) e `assunto` na matriz. Núcleos, faixas, índices e estrelas não mudam com filtro (testado). Testes: grupo "Filtros (10.4)", 24 verificações (2 radares).- 18/11/2026 (usuário, etapa E10): biblioteca de provas. Decisões: **baixar todos** os cadernos e gabaritos listados na base (só `conhecimento.fgv.br` e `cdn.cebraspe.org.br`; 86 arquivos novos, 106 no total, 38 MB, em `provas/<banca>/<grupo>/<ano>/<prova>/`, fora do git); **cópia espelhada** em `G:/Meu Drive/concursos-policia-civil/provas` (Drive para computador, privada); **inclusão das 8 provas fora da base fica para depois** (14.5). Partes de conhecimentos gerais da linha OI achadas no diretório oficial e atribuídas pelo gabarito (`scripts/rodadas/partes_e10_20261118.py`). Registro por arquivo em `dados/provas/biblioteca.json` (bytes, SHA-256, datas, situação do link, caminho no Drive); página por questão em `dados/provas/paginas.csv` (3.126 de 3.266; faltam só as 140 das provas Aroeira, sem caderno), por busca em sequência nos dois sentidos com teto de itens por página (`config/biblioteca.json`); 17 divergências ida × volta conferidas à mão (capas do RN 2021 e do PC-MA 2012 investigador). Amostras abertas (PR 2026 p. 4; AL 2023 itens 59–82 na p. 2). Links: 106 ok em 18/11/2026. Radares: "p. N" e link `#page=N` na base e nos recortes; biblioteca com cópia no Drive e situação do link. Divergência registrada, sem mudar a base: PC-PB 2021 agente q19–20 (14.8). Scripts: `biblioteca.py`, `baixar_provas.py`, `mapear_paginas.py`, `verificar_links.py`, `espelhar_drive.py`; testes: grupo "Biblioteca (9.3-9.5)".
- 18/11/2026 (usuário, etapa E9): radares novos `paineis/radar_pcto_delegado.html` e `radar_pcto_oi.html` (seções 10.0–10.2), gerados por `scripts/gerar_radar.py` com o motor comum `scripts/motor_radar.py` (assuntos por banca com índice por questão, estrelas, Pareto, detalhamento por prova, recortes completos e marcador recorrente/pontual; comparativo da seção 8; intervalos 4.5; selo 4.6) e o layout `scripts/radar_pcto_modelo.html`. Decisões do usuário: ler os radares publicados e salvá-los em `paineis/modelo/` (pergunta 8); **fontes na pilha de reserva**, sem download (pergunta 9; `config/tema.json` com `embutidas = false`); cores das bancas confirmadas (FGV roxo, Cebraspe magenta). Validação: o motor reproduz o ranking FGV publicado (Delegado 133 assuntos, Núcleo 1 = 22, índices e estrelas iguais; OI Núcleo 1 = 28, menos os 3 assuntos de REG de outros estados, que a regra da seção 6 tira do ranking). Estrelas decididas pelo índice exibido (2 casas): 3 × 0,8333 conta como 2,50. Conteúdo regional de outro estado fora do ranking inclui subtema "Constituição do Estado ..." de outra UF em qualquer disciplina (caso de MA 2026 em DC). Comparativo: Spearman Delegado 0,85 e OI 0,84 (perfis FGV_GERAL × CEBRASPE_MEDIA); assuntos de ouro 18 (Delegado) e 3 (OI), número baixo no OI porque as provas Cebraspe da linha OI usam subtemas largos. Removido o Google Fonts de `pcto_cebraspe_modelo.html` e `previsao_pcto_modelo.html` (pilha de reserva). O gerador antigo virou `gerar_radar_multibanca.py`. Testes: grupo "Radares PC-TO" (18 verificações). Pendente: "p. N" e cópia no Drive (E10), filtros vinculados e hub (E11).
- 18/11/2026 (usuário, etapa E8): classificação **item a item** das 6 provas Cebraspe de Delegado antes classificadas por bloco (RJ 2022, ES 2022, PB 2022, RO 2022, SDS/PE 2016, AL 2023; 580 itens), lendo cadernos e gabaritos definitivos oficiais do `cdn.cebraspe.org.br` (cópia em `provas/`, fora do git; inclui os PDFs de conhecimentos gerais de ES, PB, RO e AL, achados no mesmo diretório oficial). Gabaritos da base conferem 580/580. Subtema na lista existente (vocabulário FGV quando há equivalente). Taxonomia: 4 subtemas novos em DEL (Alistamento eleitoral; Eleições e registro de candidatura; Justiça Eleitoral; Partidos políticos e convenções); 5 provisórios viraram definitivos (DCIV Negócio jurídico e Prescrição e decadência; DPP Controle externo da atividade policial; REG Constituição de PE e de RO); 58 nomes de bloco removidos (446 → 392). **22 mudanças de disciplina** pelo conteúdo: RJ 2, 10 (DP→LPE), 33 (DPP→LPE), 35, 37, 39, 40 (DP→DPP), 38 (LPE→DPP), 44 (LPE→DA), 57 (DC→DA), 77 (LPE→DPP); ES 21 (LPE→DP, corrupção ativa); RO 29 (DP→LPE, LEP), 51 (DPP→LPE, interceptação), 70 (REG→LI); PE 2016 27 (DP→DPP), 37, 39, 40 (DP→LPE), 92 (DC→DEL); AL 52 (DPP→LPE), 98 (REG→LI). REG→LI aplica a regra de 17/11 (regime jurídico dos servidores estaduais em LI). Efeito: hipótese Delegado DP 13,4 → 13,1, LPE 12,4 → 12,5, DPP 12,2 → 12,4 (faixas iguais); `CEBRASPE_MEDIA` DP 12,5 → 11,7, DPP 11,0 → 11,3, LPE 10,4 → 10,7, REG 2,7 → 2,5; previsão do quadro (Delegado): DP 13 → 12 e DEMP 2 → 3 (maior resto); OI sem mudança. Script: `scripts/rodadas/classificar_e8_20261118.py`.
- 18/11/2026 (usuário, pergunta 4; etapa E7): o lado Cebraspe da mistura do PC-TO é a **previsão 50/50** (recentes × média ponderada). Aplicados: cenários `CEBRASPE`/`CEBRASPE_OI` (previsão com regra de presença 2025–26) e `PCTO_HIPOTESE`/`PCTO_HIPOTESE_OI` (0,75/0,85 × previsão Cebraspe + 0,25/0,15 × `FGV_GERAL`/`FGV_GERAL_OI`, com presença e renormalização), mais `CEBRASPE_RECENTE` (Delegado). Fora do número, com ressalva: Delegado REG, LP, INF, DEL; OI ARQ, DEL, DFT. Hipótese Delegado (100): DP 13,4 LPE 12,4 DPP 12,2 DA 11,2 DC 10,8 ML 8,0 (faixa A) · DCIV 5,9 CRIM 5,8 DH 4,4 DAMB 4,2 (B) · LI 3,3 DFT 3,2 DPC 2,0 DEMP 1,9 DDIG 0,7 DAGR 0,6 (C). Hipótese OI (80): LP 10,2 INF 9,2 DP 8,4 DPP 7,6 DC 7,1 LPE 6,8 DA 6,7 (A) · RLM 3,5 CONT 3,5 (B) · demais C. Previsão do quadro (Delegado) passou a seguir a mesma regra: LP, INF e REG saem e as 5 questões vão para DP, LPE, DPP, DCIV e DPC; OI sem mudança. Radar: TO abre na hipótese; Aroeira fora do cenário misto; `nota_local` com a Lei 3.461/2019 e as leis do TR; aviso de "sem vínculo" e "nunca garantia" no rodapé de todos os painéis. Selo 4.6 limitado a "média" enquanto o edital do PC-TO não sai (interpretação registrada em `config/faixas.json`). Código comum em `scripts/modelo_pcto.py`.
- 18/11/2026 (usuário, etapa E6): `config/taxonomia.json` criada a partir do vocabulário da base (27 disciplinas, 446 subtemas; 63 provisórios, só das 6 provas Cebraspe de Delegado classificadas por bloco, a rever na E8). ARQ mantida como disciplina. PCPE16_DEL q16 de REG para LI ("Regime jurídico dos servidores estaduais"), estendendo ao Delegado a regra de 17/11 (CEBRASPE_MEDIA: LI 1,84 → 1,89; REG 2,78 → 2,73). PCPR26_DEL q98 mantida em CRIM pelo conteúdo, com exceção documentada (`excecoes_estrutura`): a estrutura do edital (ML 5) vale para o peso por disciplina; a base vale para os assuntos. `adicionar_caderno.py` avisa subtema fora da taxonomia.
- 18/11/2026 (usuário, pergunta 3): REG no Delegado **fora do número, com ressalva**. O REG que aparece em CE 2025 (Constituição do CE) e DF 2026 (RIDE, política distrital para mulheres) é conteúdo de outro estado: não conta como presença na janela 2025–26 nem entra no ranking de assuntos; a classificação desses itens não muda. Corrige a afirmação anterior de que nenhuma prova 2025–26 tinha REG (a verificação de 18/11 não tinha lido a cauda do DF). Aplicação no cálculo: etapa E7.
- 18/11/2026 (usuário, etapa E5): base no **esquema da seção 9.1**. `questoes.csv` ganhou `status` (normal/anulada) e `obs`; `gabarito_situacao` = definitivo/preliminar/oficial ("oficial" = publicado sem indicação de definitivo, herdado dos radares FGV). 73 anuladas fora da regra corrigidas (71 do Cebraspe com X e situação "definitivo"; 2 do PC-AM 2022 Delegado com gabarito "ANULADA"); total de 108 anuladas, que continuam contando no total e na disciplina. Notas antes misturadas na situação foram para `obs` (11 do PC-RJ 2022 Inspetor, 8 do PC-PI 2025 Delegado). `provas.json`: `ano_prova`, `ano_edital` (Cebraspe pela chave; FGV só RJ 2022 e PR 2026 Delegado; Aroeira 2014; 15 provas sem fonte = lacuna), `formato`. Nenhuma classificação mudou. `PCTO26` em `editais.json` atualizado (Cebraspe, 69/323/60, sem CR, `fonte_oficial = false`); ficha nova em `dados/concurso_pcto.json`. Migração: `scripts/rodadas/migrar_e5_20261118.py`.
- 18/11/2026 (usuário, etapa E4): recência do Cebraspe nos anos intermediários por **interpolação linear** entre os pontos decididos: 2016 = 0,35; 2017 = 0,425; 2018 = 0,5; 2019 = 0,5625; 2020 = 0,625; 2021 = 0,6875; 2022 = 0,75; 2023 = 0,8333; 2024 = 0,9167; 2025–26 = 1. Substitui AL 2023 = 0,85 e AL 2021 = 0,7, que estavam fixos no código sem registro (a previsão usava ainda outra regra: 2023 → 0,75, 2021 → 0,5). Efeito: `CEBRASPE_MEDIA` e `CEBRASPE_MEDIA_OI` mudam no máximo 0,03 ponto; nenhuma faixa nem questão da previsão muda. Parâmetros passaram para `config/` (recencia, pesos_cargo, faixas, cenarios_delegado, cenarios_oi, filtros, tema); `dados/modelo_params.json` removido. Cores propostas para as bancas (alteráveis): FGV roxo, Cebraspe magenta (`config/tema.json`).

- 18/11/2026 (usuário): 10.4 ampliada: hub inicial por cargo, barra global de filtros, matriz de vínculo por aba (disciplina e faixa filtram Pareto e mapa de calor, com detalhe assunto × prova) e Pareto interno opcional por disciplina.
- 18/11/2026 (usuário): incluída a seção 10.4 (filtros vinculados entre abas, parâmetro em `config/filtros.json`, ligado por padrão e editável depois) e a regra de que o tema visual pode ser refinado depois sem alterar cálculos.
- 18/11/2026 (usuário): incluída a seção 10.0 (identidade visual): reaproveitar o layout e o CSS dos painéis já publicados, tokens de cor, verde reservado ao Tocantins, fontes embutidas para uso offline.
- 18/11/2026 (usuário): regra de presença recente (disciplina sem presença no Cebraspe do cargo em 2025–26 fica fora do parâmetro, com ressalva, até o edital do PC-TO): LP, INF e REG fora do Delegado; LI e REG com ressalva "se o edital cobrar" e Lei 3.461/2019 como referência. Verificação feita em CE 2025 (completa), PC-MA 2026 Delegado e PC-DF 2026 (leituras parciais, 70/100 e 105/120) e no edital PC-PE 2026; **reconferir as caudas dos cadernos de MA e DF e as partes de conhecimentos gerais (cadernos separados) antes de fechar**.
- 18/11/2026 (usuário): cenário do PC-TO = Cebraspe 75% + FGV 25% (Delegado) e 85% + 15% (OI) para disciplinas; edital Aroeira 2014 fora do cálculo, mantido só como ressalva para Conhecimentos Regionais e legislação local; Português e Informática só entram se o Cebraspe as cobrou no cargo.
- 18/11/2026: desenho do projeto novo (duas páginas, motor único configurável, comparativo FGV × Cebraspe, link por questão, biblioteca + backup Drive, planejador). Cebraspe como banca principal (contrato noticiado em 16/11). Formato do PC-TO = múltipla escolha com 5 alternativas (TR). Fonte do TR = resumos e imagens de imprensa, original pendente.
- 17/11/2026 (usuário): Lei 3.461/2019 = estatuto vigente da PC-TO; Lei 1.818/2007 fora; escrivães Cebraspe com peso de cargo 1,0 na média do OI; reclassificações de GO 21/25, PB_AGT 9-10, RO 54 (autorizadas e aplicadas); regime disciplinar e regime jurídico em LI; sem painel novo em `paineis/` para a previsão (somente artefato publicado).
- 22/10/2026: os cinco cadernos FGV de Delegado lidos por inteiro; PC-PI 2025 vira "completa"; REG do PI excluído do ranking.
- Edital TO 2014 (Aroeira) lido por espelhos (o site da fundação bloqueia leitura automática).
- Convenções de dado já em uso: `PCxx<AA>_<CARGO>` (DEL, AGT, ESC, INV); `ano` na chave = ano do edital; gabarito preliminar/definitivo sempre registrado.
