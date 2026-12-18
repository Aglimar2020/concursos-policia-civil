# Concursos Polícia Civil: radares multibanca e painel de editais

Projeto do usuário (preparação para concursos de Polícia Civil, foco no **PC-TO**, Tocantins).
Idioma de trabalho: português do Brasil.

## Objetivo
1. **Radar Delegado multibanca**: análise preditiva de provas de Delegado por banca e por cenário, focada no PC-TO e adaptável a outros estados.
2. **Radar Oficial Investigador**: mesma estrutura, em versão FGV e multibanca.
3. **Painel de monitoramento**: editais, bancas, vagas, datas, status e links. Atualizado só quando o usuário pedir.

## Origem dos dados (artefatos já existentes no Claude)
- "Radar PC-TO Delegado" (FGV, Delegado, comparação com Fundação Aroeira 2014)
- "Radar FGV Polícia Civil" (agente, investigador, inspetor, oficial)
- "Concursos de Delegado de Polícia 2018-2026 (exceto FGV)" (Claude Doc: tabela de bancas, 2026 em andamento, distribuição de questões de PE 2026 e AP 2026, links)
- Radares FGV SES-TO (Enfermeiro, Fisioterapeuta): usados só como **modelo** de layout e metodologia.

## Modelo (herdado dos Radares)
- Peso da questão = recência × tipo de cargo (Delegado = 1; escrivão 0,7; papiloscopista 0,6).
- Disciplinas em faixas A/B/C; assuntos com índice, prioridade (★) e Pareto em núcleos 1 a 4.
- Plano de horas proporcional às questões esperadas no edital escolhido.
- Estimativa probabilística, nunca garantia. Mostrar sempre o nível de confiança (nº de provas e de questões da banca).

## Regras
- Guardar só **classificação e gabarito** das questões (disciplina, assunto, prova, nº, gabarito, situação). Não reproduzir enunciados nem textos de provas.
- Fontes de blog ou preparatório são **não oficiais**: marcar `fonte_oficial = false` e pedir conferência no edital.
- Todo dado precisa de `fonte` (URL) e `data_consulta`. Lacuna é registrada, nunca preenchida por suposição.
- PC-TO 2026: banca e edital ainda não definidos (452 vagas autorizadas, 69 de Delegado). O radar trabalha com **cenários de banca**, não com previsão única.
- Edital de referência do PC-TO: Fundação Aroeira, 2014 (Delegado: 60 questões objetivas + discursiva).

## Estrutura
- `dados/brutos/`: extrações dos artefatos, sem alteração.
- `dados/provas/`: questões classificadas por banca e cargo (CSV/JSON).
- `dados/editais.json`: base do painel de monitoramento.
- `paineis/`: HTMLs autossuficientes (abrem no navegador, sem internet).
- `scripts/`: extração, cálculo do modelo e geração dos painéis.
- `docs/`: metodologia, lacunas e histórico de atualização.

## Bancas da primeira rodada
FGV, Cebraspe, AOCP, Cesgranrio, Vunesp, Idecan.

## Como atualizar
Ver `docs/COMO_ATUALIZAR.md`.
- "atualize o painel de editais": conferir site da banca e notícias, ajustar `dados/editais.json` (campos `edital_oficial`, `caderno`, `ressalvas`), rodar `scripts/gerar_painel_editais.py`.
- "inclua o caderno do <concurso>": ler o caderno e o gabarito, classificar cada questão (sem copiar enunciado) e rodar `scripts/adicionar_caderno.py`.

## Estado em 31/10/2026
- Base de questões classificadas: só FGV (20 provas, 1.486 questões). Cadernos de outras bancas entram conforme as provas forem aplicadas (PC-MA Delegado em 01/11/2026, PC-MA OI, PC-AP, PC-BA em 06/12/2026).
- Edital oficial aberto no site da banca: só PC-DF 2026 (Cebraspe). Os demais vêm de preparatórios e estão marcados como não confirmados.
- Perfil por disciplina das outras bancas vem dos editais (ex.: PC-AP 2026 Cesgranrio, PC-MA OI Cebraspe), não de provas aplicadas.
- Correções ao levantamento "exceto FGV": PC-PE 2026 já tem edital (Cebraspe); PC-MA 2026 já tem edital para Delegado e Oficial Investigador; fim das inscrições do PC-AP é 19/10 (uma fonte).

## Radares (gerados por `scripts/gerar_radar.py`)
- `paineis/radar_delegado_multibanca.html` e `paineis/radar_oficial_investigador_multibanca.html`.
- Seções: estado e cenário, ranking, comparação entre bancas, mapa de calor disciplina x concurso, panorama de temas com frequência em cada concurso, banco de questões por concurso, plano de horas, conteúdo local, cobertura.
- Cenários em `dados/cenarios_banca.json` (Delegado) e `dados/cenarios_banca_oi.json` (OI), criados por `scripts/construir_cenarios.py`.
- Ordem após incluir um caderno: `adicionar_caderno.py` → `construir_cenarios.py` → `gerar_radar.py`.

## Estado em 12/11/2026
- Incluídos: PC-MA Delegado 2026 (Cebraspe, 100 questões, gabarito preliminar, `PCMA26_DEL`) e PC-MA 2017/2018 Investigador e Escrivão (Cebraspe, 60 questões cada, gabarito definitivo, `PCMA17_INV` e `PCMA17_ESC`).
- Disciplinas novas: DDIG (Direito Digital), DPC (Processual Civil), DAGR (Agrário), ATU (Atualidades), ETI (Ética no Serviço Público).
- A classificação de disciplina e tema das provas do Cebraspe foi feita pelo modelo a partir do caderno; revisar se algum tema parecer fora do lugar. Pendente: gabarito definitivo do PC-MA Delegado 2026.
- Para baixar cadernos do Cebraspe: a página do concurso só carrega com JavaScript; usar o navegador do app, e ler os PDFs com pdf.js dentro da página do `cdn.cebraspe.org.br`.

## Rodada de 12/11/2026 (PE, AP, BA, DF, PR), lida nos sites oficiais das bancas
- PE (Cebraspe): edital oficial confirmado; Delegado em 14/03/2027, 100 questões em 12 disciplinas (DC12 DA12 DP15 DPP15 LPE10 LI5 ML5 CRIM5 DCIV6 DH5 DFT5 DAMB5).
- AP (Cesgranrio): edital oficial confirmado no portal (/avaliacoes/26; o endereço /29 redireciona). Provas em 06/12/2026, 80 questões; inscrições até 23/10.
- BA (AOCP): edital oficial confirmado; 100 questões, prova em 06/12/2026; a tabela por disciplina não foi lida no PDF.
- DF (Cebraspe): caderno e gabarito definitivo incluídos (`PCDF26_DEL`, 120 itens certo/errado, 9 anulados).
- PR (FGV): gabarito definitivo de 11/11/2026 aplicado a `PCPR26_DEL` e `PCPR26_AGT`.
- Script da rodada: `scripts/atualizar_verificacao_20261112.py`. Disciplina nova: DEMP (Direito Empresarial).

### PC-BA (AOCP) – edital lido em 12/11/2026
Tabela 7.1 é imagem no PDF (renderizar com pdf.js no navegador). Só 40 gerais + 60 específicos; sem divisão por disciplina (não existe no edital). Medicina Legal e Legislação Geral (4 leis estaduais BA + Estatuto da Advocacia) estão nos gerais. Script: `scripts/atualizar_ba_20261112.py`.

## Rodada de 17/11/2026: Cebraspe e PC-TO
- PC-TO 2026: banca Cebraspe contratada (contrato no DOE de 16/11/2026); 452 vagas (Delegado, Perito Oficial, Oficial Investigador); edital previsto em até 30 dias (imprensa, não oficial).
- Provas do Cebraspe incluídas (todas com gabarito definitivo, classificadas pelo modelo): Delegado PCCE25_DEL, PCRJ21_DEL (aplicada 13/3/2022), PCES22_DEL, PCPB21_DEL (13/2/2022), PCRO22_DEL (cargo 3, 25/9/2022), PCPE16_DEL; agente: PCPB21_AGT, PCRO22_AGT, PCPE16_AGT, PCGO16_AGT. Disciplina nova: DEL (Direito Eleitoral).
- Cebraspe na base: 8 provas de Delegado (780 q) e 6 de agente/investigador/escrivão (MA17 INV e ESC + 4 novas). Sem caderno publicado: PC-PE 2023/24 (só gabaritos). PF, polícia penal e PM ficaram fora.
- Cenários novos: CEBRASPE_MEDIA (Delegado) e CEBRASPE_MEDIA_OI, com peso por recência (2025-26 = 1; 2022 = 0,75; 2018 = 0,5; 2016 = 0,35).
- Painel específico: `scripts/gerar_pcto_cebraspe.py` (modelo `scripts/pcto_cebraspe_modelo.html`) gera `paineis/pcto26_cebraspe.html`.
- Ordem de atualização: adicionar_caderno.py → construir_cenarios.py (listas CEB_DEL/CEB_OI) → gerar_radar.py → gerar_pcto_cebraspe.py.

## Rodada de 17/11/2026 (noite): escrivães e PC-AL 2023
- PC-AL Delegado 2023 (`PCAL22_DEL`, aplicada em 09/07/2023): o concurso está em `cebraspe.org.br/concursos/pc_al_22_delegado` (código 22, não 23). 120 itens certo/errado (30 gerais: LP 1-20 e INF 21-30; 90 específicos), gabarito definitivo oficial com 6 anulados (16, 52, 69, 83, 98, 106). Prova de Delegado com Direito Civil (14 itens) e Medicina Legal (cerca de 12 itens).
- Escrivães do Cebraspe (grupo `escrivao`, peso 0,7): `PCPB21_ESC` (80 q, 2022), `PCPE16_ESC` (60 q, 2016, gerais iguais às do agente), `PCGO16_ESC` (70 q, 2016, gerais iguais às do agente). Por decisão do usuário (17/11/2026), os escrivães do Cebraspe entram na média `CEBRASPE_MEDIA_OI` (11 provas, com MA 2018 Escrivão e as duas do PC-AL 2021) com o mesmo peso do agente/investigador/inspetor (só recência; `peso_cargo` = 1,0 nessas 5 provas). Os escrivães da FGV (AM 2022, MA 2012) seguem com 0,7, porque vêm do artefato original.
- PC-AL 2021 Agente e Escrivão (`PCAL21_AGT`, `PCAL21_ESC`, 120 itens C/E cada, 50 gerais comuns + 70 específicos): aplicada em 29/08/2021, cancelada em 29/10/2021 (Edital 5, fraude) e restabelecida em 2022 (Edital 6 o tornou sem efeito). Gabarito definitivo do Cebraspe. Os PDFs do Cebraspe têm fonte sem mapeamento (texto ilegível no pdf.js), então a classificação usou a cópia legível dos cadernos no QConcursos (`arquivos.qconcursos.com/prova/arquivo_prova/84749` agente e `84266` escrivão, lida via WebFetch). Gabarito lido do PDF do Cebraspe; a correspondência entre o caderno do QConcursos e o do Cebraspe foi checada só por amostra (coerência entre o enunciado e C/E de alguns itens), não item a item. Entram na média `CEBRASPE_MEDIA_OI` (peso de recência 0,7).
- Pendentes: gabarito definitivo do PC-MA Delegado 2026; cadernos do PC-PE 2023/24.

## Rodada de 17/11/2026 (madrugada): reanálise dos temas do grupo Oficial Investigador (Cebraspe)
- Script: `scripts/reclassificar_oi_cebraspe.py` (mapa item a item por prova; reexecutável a partir de `questoes.csv`). Cobre PCPB21_AGT/ESC, PCRO22_AGT, PCPE16_AGT/ESC, PCGO16_AGT/ESC, PCAL21_AGT (nomes), PCMA17_INV/ESC (nomes e 6 itens).
- Vocabulário de subtema harmonizado (DA, DC, DP, DPP, INF, LP...) para que o mesmo tema apareça com o mesmo nome nas 11 provas; `assunto` é descritor curto (nunca enunciado). LP (exceto redação oficial) e PC-AL 2021 seguem com subtema/assunto de bloco, sem leitura item a item.
- Erros de dado corrigidos: RO22 gerais (LP 1-15, RLM 16-20, antes LP 1-18); PB21_AGT gabarito 19-20 (X→A, D); GO16_AGT 51-52 (DA→DC); GO16_AGT 69-70 (DP→DPP, são prisões); GO16 38 (DPP→LPE, Juizados Especiais); PB21_AGT 11 (EST→RLM); MA17_ESC 6 (ETI→LP redação oficial); PE16_AGT 50 (DP→LPE, tortura).
- Autorizado pelo usuário e aplicado (17/11, noite): GO 21 e 25 → LPE; PB_AGT 9-10 → RLM; RO 54 → DA.
- Autorizado e aplicado (17/11, noite, item 4): regime disciplinar do policial PB (agente 18, escrivão 19) → LI; por consistência com o MA, regime jurídico dos servidores estaduais (RO 87, GO 48-50, AL 107-111) passou de REG para LI (subtema "Regime jurídico dos servidores estaduais"); subtemas de LI unificados em "Estatuto e organização da Polícia Civil" e "Regime disciplinar". REG ficou só para história/geografia e Constituição estadual.
- PC-AL 2021: o caderno do Cebraspe (`MATRIZ_600_PCAL_001/002.PDF`) é legível no pdf.js (só a capa tem fonte sem mapeamento); AL agente e escrivão foram reclassificados item a item (LP 1-20 segue por bloco). Itens 31-35 de DH são da Convenção Americana (Pacto de São José, previsto no edital de DH de AL), 36-42 são DH geral; permanecem em DH (subtema Sistema interamericano / Teoria geral). AL agente 97 (maus antecedentes) ficou em DPP por cautela (limite com DP).
- Temas fora do edital PC-MA 2026 conferidos nos editais do Cebraspe: ver `docs/temas_fora_do_edital_ma26.md`. Todos estavam nos editais das provas em que apareceram; classificados pelo conteúdo, sem sinalizador nem redução de peso. Subtema novo "Sistemas de informação e teoria da informação" (PB agente 58 e 66).
- `DETALHADAS` em `gerar_pcto_cebraspe.py` agora inclui as provas reclassificadas (painel PC-TO mostra frequência de subtema por prova).

## Rodada de 17/11/2026 (noite): previsão do edital do PC-TO (artefato separado)
- Pedido: prever o edital do PC-TO 2026 (Cebraspe) para Delegado (100 q) e Oficial Investigador (80 q) a partir de todos os editais e provas do Cebraspe da base; **sem painel novo em `paineis/`**, só artefato publicado.
- Gerador: `scripts/gerar_previsao_pcto.py SAIDA.html` (modelo `scripts/previsao_pcto_modelo.html`). Quadro previsto = mistura 50/50 da média dos editais/provas de 2025-26 com a média ponderada por recência (`CEBRASPE_MEDIA` para Delegado; MA26 OI + `CEBRASPE_MEDIA_OI` para OI), distribuição pelo maior resto. Variação = mín/máx nos cenários Cebraspe, ajustados ao mesmo total.
- Âncoras lidas em 17/11: edital PC-PE 2026 (Agente/Escrivão: Noções de Direito 20 + Conhecimentos Específicos 40, redação 30 linhas; Delegado 100 q em 12 disciplinas), PC-MA 2026 OI (fonte secundária), PC-TO 2014 (Aroeira) só para conteúdo local.
- Fatos do TO (452 vagas, 80 q OI, 100 q Delegado, salários, etapas) vêm da imprensa: não oficiais.
- **Legislação local do TO (decisão do usuário, 17/11/2026):** o estatuto da Polícia Civil do Tocantins é a **Lei nº 3.461/2019** (art. 6º: etapas do concurso). A **Lei nº 1.818/2007 (servidores civis) NÃO entra** na previsão: a PC-TO tem estatuto próprio. O edital de 2014 cobrava o estatuto da época (Lei 1.654/2006). Imprensa: Lei 4.653/2025 unificou escrivão e investigador em Oficial Investigador de Polícia (nível superior e CNH); confirmar no edital.

## Rodada de 17/11/2026 (noite): editais de 2026 do Cebraspe para a linha Oficial Investigador
- Varredura dos editais do Cebraspe dos últimos 2 anos para agente/investigador/escrivão (`cebraspe.org.br/concursos`): só há três, todos de 2026 e todos com **nível superior + CNH**: PC-MA OI, PC-AL Agente/Escrivão e PC-PE Agente/Escrivão. PC-MG 2025 (TPAG, auxiliar de perícia) fica fora; PC-CE 2025 Oficial Investigador é da CEV/UECE (não Cebraspe); PC-ES 2025 OI é da Ibade.
- **PC-MA 2026 OI lido no edital oficial** (edital nº 1, 13/07/2026): quadro por disciplina confere com o preparatório (LP10 INF12 RLM6 CONT6 EST4 ADM4 REG3 | DP10 DPP8 DA8 DC8 LPE8 DH5 ML5 CRIM3), 5 opções, 100 pontos, 5 h; redação de até 30 linhas, 20 pontos; vagas 357 + 714 CR. Estatuto da PC-MA (Lei 8.508/2006) e RJU (Lei 6.107/1994) estão dentro de Direito Administrativo. `CEBRASPE_MA26_OI` passou de confiança baixa para **média** e `editais.json` ficou com `fonte_oficial = true`.
- **PC-AL 2026** (edital nº 1, 02/07/2026): 120 itens certo/errado (50 básicos + 70 específicos), sem número por disciplina; sem ML, Criminologia e Administração; bloco de Legislação Institucional de AL; novidades: Tecnologia da Informação e Segurança Cibernética, Estatística e Análise de Dados, Crimes Cibernéticos e Segurança Digital. **PC-PE 2026 Agente/Escrivão**: 60 questões (Noções de Direito 20 + Específicos 40), redação 30 linhas, sem ML/CRIM/DH/ADM. AL e PE só entram como presença e formato (`ED26_OI` em `gerar_previsao_pcto.py`), não no cálculo numérico.
- Previsão do OI atualizada: Arquivologia saiu do quadro (nenhum edital de 2026 a traz); chance por disciplina do OI = presença nos 3 editais de 2026. Script da rodada: `scripts/atualizar_oi_editais_20261117.py` (idempotente; atualiza `dados/editais.json`). Artefatos republicados: previsão (v2) e radar OI (v10).
- Radar Delegado: a `nota_local` (seção 8) em `scripts/gerar_radar.py` agora cita a Lei 3.461/2019 como estatuto vigente (17/11/2026); Lei 1.818/2007 fora; Lei 1.654/2006 só como referência do edital de 2014.
- Painel PC-TO Cebraspe: a nota sobre legislação local (modelo `scripts/pcto_cebraspe_modelo.html`) cita a Lei 3.461/2019 como estatuto; Lei 1.818/2007 fora (17/11/2026).
- Auditoria de cobertura do Cebraspe (18/11/2026): lista de links e lacunas em `docs/provas_cebraspe_links.md`. Estavam fora da base em 18/11 e foram incluídas em 29/11/2026 (cadernos, gabaritos e editais localizados em 18/11/2026): Delegado PC-SE 2018, PC-MA 2017, PJC-MT 2017, PC-GO 2016 (cadernos no índice `cdn.cebraspe.org.br/concursos/PC_GO_16_DELEGADO/`) e PC-PE 2023; Escrivão PC-DF 2019 e PC-RO 2022; Agente PC-DF 2020; Agente e Escrivão PC-PE 2023; Agente/Escrivão PC-SE 2021 (nível superior).
- Vagas e cadastro de reserva nos editais do Cebraspe (29/11/2026): `docs/editais_cebraspe_vagas_cr.md`. Com CR quantificado: PC-MA 2017, PC-AL 2022, PC-DF 2020, PC-CE 2025, PC-MA 2026 (Delegado e OI), PC-DF 2026, PC-AL 2026. Sem CR: PC-GO 2016, PC-AL 2021, PC-SE 2021, PC-PE 2023 e PC-PE 2026.

## Raio-X Cebraspe (29/11/2026)
- `scripts/gerar_raio_x_cebraspe.py` + `scripts/raio_x_cebraspe_modelo.html` geram o artefato; `docs/raio_x_cebraspe.md` é o resumo em texto. Recorrência do Delegado exclui subtemas genéricos (277 de 900 questões classificadas só por disciplina, na versão com 9 provas; hoje o raio-x calcula isso sobre as 14 provas).

- Perfil de cobrança Cebraspe (29/11/2026): `dados/provas/cobranca_cebraspe.csv` (prova_id, numero, disciplina, grupo, fonte J/D/L/S, hipotetico, lp G/I/O/C, ferramenta) classificava 1.540 questões (18 provas; hoje 2.656, ver rodada de 29/11 à noite) por palavras-chave sobre o texto dos cadernos (enunciados não guardados). Cadernos de básicos têm nome `*_CG1_01.PDF`/`CB1` no cdn. Fora: PC-AL 2021 (fonte ilegível), Ética/Atualidades. Heurística, margem de alguns pontos.

## Rodada de 29/11/2026 (noite): 12 provas do Cebraspe incluídas
- Incluídas e classificadas item a item (modelo), com gabarito definitivo: `PCSE18_DEL` (150 itens C/E), `PCMA17_DEL` (100, prova 28/01/2018), `PCMT17_DEL` (80), `PCGO16_DEL` (100), `PCPE23_DEL` (100), `PCPE23_AGT` e `PCPE23_ESC` (60 cada; prova de 03/03/2024, `ano` = 2024), `PCDF19_ESC` (120 C/E, aplicada em 2021), `PCDF20_AGT` (120 C/E, aplicada em 2021), `PCSE21_AGT` e `PCSE21_ESC` (100 C/E; itens 1-30 comuns), `PCRO22_ESC` (100). Cebraspe na base: 32 provas (14 Delegado, 18 agente/investigador/escrivão).
- Disciplina nova: ING (Língua Inglesa; só em DF 2019 e DF 2020). `PCDF20_AGT` itens 1-50: caderno de básicos escaneado, lido por OCR (tesseract.js no navegador); classificação menos segura e sem perfil de cobrança. Na `PCDF19_ESC` a segmentação do caderno trouxe as instruções da capa nos itens 1-7; foram recuperados à mão.
- Conferência: os 90 itens do Escrivão SE 2021 que repetem itens do Agente têm o mesmo gabarito (checado). Gabarito lido do PDF definitivo de cada prova (X = anulada).
- Pesos de recência nas médias (`construir_cenarios.py`): PE 2024 = 0,9; DF 2021 e SE 2021 = 0,7; RO 2022 = 0,75; SE 2018 e MA 2018 = 0,5; MT 2017 = 0,4; GO 2016 = 0,35. Delegado entra em `CEB_DEL`, agente em `CEB_OI`, escrivão em `CEB_ESC`. Radares e painel PC-TO Cebraspe regenerados; `docs/provas_cebraspe_links.md` e o raio-x (agora com 32 provas) atualizados.
- `cobranca_cebraspe.csv` passou a 2.656 linhas (inclui as novas, menos Ética, Inglês e Atualidades e os itens 1-50 do DF20 agente). O classificador (palavras-chave) fica registrado na transcrição da sessão; para refazê-lo, reaplicar as expressões RX sobre o texto dos cadernos.


## Rodada de 15/12/2026: prova PC-MA 2026 Oficial Investigador (Cebraspe) incluída
- Prova de 06/12/2026, caderno Lisa (PDF enviado pelo usuário, gabarito preliminar), 100 questões. Incluída como `PCMA26_OI` via `scripts/adicionar_caderno.py` com `entrada/pcma26_investigador.csv` (classificação item a item pelo modelo; faixas por disciplina conferidas com o quadro do edital). `editais.json`: caderno `disponivel_confirmado` (sem URL do caderno).
- `construir_cenarios.py`: `PCMA26_OI` entrou em `CEB_OI` (peso 1,0, cenário `CEBRASPE_MA26_OI_PROVA`); texto do cenário de prova diz "gabarito preliminar". Radares OI e Delegado e painel PC-TO Cebraspe regenerados (33 provas no radar OI). `cobranca_cebraspe.csv` +100 linhas (2.756): fonte por palavras-chave, hipotético pela expressão "situação hipotética", `lp` por leitura, `ferramenta` = 1 nos itens 11, 12 e 14.
- Raio-x da prova: `scripts/gerar_raio_x_pcma26.py` + `scripts/raio_x_pcma26_modelo.html` + `dados/provas/analise_pcma26_oi.json` (anotações por questão: item do edital, fonte lida, formato, pegadinhas, nota; estatísticas de tamanho das alternativas e gabarito). Resumo em `docs/raio_x_pcma26_oi.md`. Artefato: https://claude.ai/artifact/RpzdLxgL3BY5zfXFECM6kk (v1, 15/12/2026).
- Conteúdo programático do OI do PC-MA 2026 lido no edital oficial (itens 20.2.2 e 20.2.3) em 15/12/2026 para o comparativo por item (124 itens; REG = História 14 e Geografia 15 do MA; Atualidades só para a discursiva).
- Pendente: o raio-x geral da Cebraspe (artefato `NpjUKSNrVSEi4QMRGgHJdj`) e os artefatos de radar/previsão publicados **não** foram republicados com a nova prova (o raio-x ainda diz 32 provas; ajustar o texto fixo do modelo antes de regenerar). Gabarito preliminar: reconferir após o definitivo.

## Rodada de 15/12/2026 (tarde): raio-x do PC-MA 2026 Delegado
- Pedido do usuário: só Delegado do Maranhão 2026, com os mesmos critérios e códigos de pegadinha do raio-x do OI. Plano anterior (comparativo com outros Delegados, outras provas da linha OI e artefato FGV) ficou **não executado**.
- Prova `PCMA26_DEL` (já na base) lida no caderno via navegador do app (pdf.js; o shell não alcança `cdn.cebraspe.org.br`). Conteúdo programático lido no edital nº 1 (`.../PC_MA_26_DELEGADO/arquivos/EFDB82F2...E8782.pdf`, item 23.2); `editais.json` PCMA26_DEL agora `fonte_oficial` true.
- Artefato: https://claude.ai/artifact/EDSku1wnRWpvbNhgf9cKfs. Gerador `scripts/gerar_raio_x_pcma26_del.py` + `scripts/raio_x_pcma26_del_modelo.html` + `dados/provas/analise_pcma26_del.json` (por questão: item do edital, assunto, fonte lida, formato, pegadinhas, nota, fonte/hipotético automáticos, medidas das alternativas). Resumo em `docs/raio_x_pcma26_del.md`. Uso: `python3 -I scripts/gerar_raio_x_pcma26_del.py SAIDA.html`.
- Achados: edital só fixa total por grupo (20/32/48), a prova dividiu 4/8/12; 75 de 171 itens cobrados; CRIM 12 e DH 8 muito acima da média; jurisprudência 24% (OI MA26: 36%); correta mais longa em 45% (OI: 50%), sem vantagem de tamanho no Grupo III; pegadinha líder TRC (60), depois ABS (45).
- `cobranca_cebraspe.csv` não foi alterado (já tinha as 100 linhas de PCMA26_DEL pelo critério automático). Raio-x geral da Cebraspe e radares publicados continuam sem republicar com as duas provas do MA 2026. Gabarito preliminar: reconferir após o definitivo.

### 15/12/2026 (tarde): redesenho visual dos raio-x do PC-MA 2026 (OI e Delegado)
- Pedido: deixar os dois artefatos mais intuitivos. Novo módulo compartilhado `scripts/raio_x_visual.py` (CSS com paleta "tinta e latão", JS dos filtros e funções que geram os blocos). Os dois geradores (`gerar_raio_x_pcma26.py`, `gerar_raio_x_pcma26_del.py`) importam o módulo (`sys.path.insert(0, P+'scripts')`, porque `python3 -I` não põe a pasta do script no path); os modelos HTML trazem só `{{css}}`/`{{js}}` e os placeholders dos blocos.
- O que mudou: faixa de composição por grupo (azul-aço, âmbar, verde-azulado) e cartões de achado com "Ver detalhe"; edital × prova em barras que divergem da média (tabela completa recolhida em `<details>`); temas com um quadrado por item do edital (cheio com o nº de questões, tracejado se não caiu; barras e lista dos não cobrados dentro de "Ver itens"); mapa 10×10 das 100 questões colorível por grupo, fonte exigida ou 1ª pegadinha, com clique que leva à linha; barra de filtros fixa só em telas ≥700 px; tabela vira cartões no celular; 13 códigos de pegadinha agrupados em 5 famílias (Conceito, Rigidez, Número lei e cálculo, Tribunal e extrapolação, Contexto) com cor própria, matriz disciplina × família e catálogo por família; direcionamento em cartões numerados; tema escuro com os mesmos tokens.
- Artefatos republicados nos mesmos links (Delegado: EDSku1wnRWpvbNhgf9cKfs; OI: RpzdLxgL3BY5zfXFECM6kk). Classe `.b` do CSS é só `div.b` (o ponto de grupo também usa a classe `b`).

### 15/12/2026 (manhã tardia): gabarito definitivo do PC-MA 2026 Delegado
- Gabarito definitivo (https://cdn.cebraspe.org.br/concursos/pc_ma_26_delegado/arquivos/BEC521E94B711EE3ACE839AA60BE52A99AE00C5BAF32FD73CCF3E3499BD291A1.pdf) lido no navegador do app (pdf.js). Anuladas: 1, 7, 19, 22, 23, 31, 46, 51, 52, 58, 76; Q16 mudou de C para A (os três itens ficaram errados). Gabarito: `XCADCEXBACCAADDAACXEEXXCEDBADBXDEEABBABCCDEDCXCEDAXXBEDADXEEABADCCBACEAAECBXCCEBABCBCAEABBCEABECEBEC`.
- Atualizados: `dados/provas/questoes.csv` (X/"Anulada" e "Gabarito definitivo"), `provas.json`, `editais.json` (nota e url_gabarito), `docs/provas_cebraspe_links.md`, `analise_pcma26_del.json` (`gab`, `anulada`, `gabarito_definitivo`, notas de Q1, Q16, Q51 e das anuladas), gerador e modelo do raio-x (anuladas tracejadas no mapa e "Anulada" na tabela; letras, repetições e tamanho só sobre as válidas) e `paineis/painel_editais.html`.
- Efeito nos números: texto com alternativas de 87 para 77 questões; correta mais longa 45% -> 48%; letras A20 B17 C21 D12 E19 (89 válidas). Cobertura do edital, pesos por disciplina e contagem de pegadinhas não mudaram.
- Pendente: raio-x geral da Cebraspe e radares publicados ainda usam o gabarito antigo do PCMA26_DEL e a contagem de 32 provas; regenerar quando for republicá-los.

### 17/12/2026: núcleo de disciplinas por cargo (Cebraspe × FGV, 2021–2026)
- Novo artefato "Núcleo de disciplinas por cargo policial" (https://claude.ai/artifact/4Re2twPLwLg1r5Vq1TgQCj), doc em `docs/nucleo_cargos_cebraspe_fgv.md`. Scripts: `nucleo_calculo.py` (cálculo), `gerar_nucleo_cargos.py` (+ `nucleo_cargos_modelo.html`, `nucleo_cargos.css`), reaproveita `raio_x_visual.py`.
- 17/12/2026: seção "Leis específicas" no artefato do núcleo (`scripts/nucleo_leis.py`): norma × subtemas da base × contagem por banca, com marcação do edital do PC-PI 2025. Detalhes em `docs/nucleo_cargos_cebraspe_fgv.md`. Republicar com `python3 -I scripts/gerar_nucleo_cargos.py SAIDA.html`.
- Regras: peso = % das questões; núcleo = presença ≥80% e peso ≥5%; LI+REG somadas (LOC); ano da prova, com `PCDF19_ESC` tratada como 2021 (override no script; a base segue com 2019).
- Levantamento: base cobre as provas de Cebraspe e FGV do período; sem FGV em 2023–2024; `estrutura.csv` diverge de `questoes.csv` em algumas provas (documentado, não alterado).

### 18/12/2026: editais do PC-TO 2026 (Oficial Investigador e Delegado) lidos e dois raio-x
- Editais nº 1 de 17/12/2026 (Cebraspe) recebidos em PDF (lidos com `pdftotext -layout`). Páginas: `.../concursos/pc_to_26_oficial` e `.../pc_to_26_delegado`. `scripts/atualizar_pcto26_edital.py` (idempotente) grava `dados/provas/edital_pcto26.json` (quadro por disciplina, itens do conteúdo, leis numeradas, vagas, datas, etapas) e ajusta `dados/editais.json`: `PCTO26` removido; `PCTO26_OI` (grupo investigador_agente) e `PCTO26_DEL` (grupo delegado), banca Cebraspe, edital_publicado, fonte_oficial true.
- OI: 80 q (INF 17, LP 10, RLM 10, CONT 5, EST 5, DH 5, REG 4, Legislação especial 4, DA 5, DC 5, DP 5, DPP 5), 323 vagas, prova 25/04/2027, discursiva 20 pts. Delegado: 100 q (DP 25, DPP 15, DC 8, DA 8, LP 8, CRIM 5, DCIV 5, INF 5, REG 4, DEMP 4, DFT 4, ML 3, DAMB 3, LI 3), 69 vagas, prova 18/04/2027, discursiva 100 pts (peça até 60 linhas), oral 10, títulos 25. Sem cadastro de reserva. Perito Oficial Criminal: edital não lido.
- Achados: OI com Informática 21% (histórico Cebraspe 10,5%) e Penal+LPE só 6% (histórico ~13,5%); RLM 12,5%. Delegado com Português (8) e Informática (5), ausentes no Delegado do MA/PE/DF/CE-25, e Medicina Legal só 3 (histórico 8%). A previsão de 17/11 acertou só 4 de 12 disciplinas do OI dentro de 1 questão.
- Artefatos (criados em 18/12/2026): OI https://claude.ai/artifact/W6gQZpgBQ94Xapu9iyUXa6 (slug `eba40665-c1f2-433e-b9cb-05973112130f`); Delegado https://claude.ai/artifact/VwnTWuB5SMBCruwk6H5TwR (slug `ea660f5e-4761-4335-a5fb-8b301782157c`). Mesclam: edital × previsão de 17/11, × média Cebraspe, × PC-MA 2026; núcleo (Cebraspe × FGV); leis do edital com histórico; perfil de cobrança da Cebraspe; fatos do raio-x do MA. Gerar: `python3 -I scripts/gerar_raio_x_pcto26.py oi|del SAIDA.html` (sem SAIDA imprime estatísticas); arquivos `raio_x_pcto26_modelo.html` e `raio_x_pcto26.css`. Resumo em `docs/raio_x_pcto26.md`.
- Atualizados: `paineis/painel_editais.html` (15 concursos), `paineis/pcto26_cebraspe.html`. Pendente: `estrutura.csv`, `construir_cenarios.py` e radares NÃO receberam o quadro do TO (a previsão de 17/11 segue como estava); raio-x geral da Cebraspe não republicado; contagem por lei é aproximada (vínculo por subtema; Leis 12.737, 13.964 e 12.830 ficam fora do ranking).

### 18/12/2026 (tarde): radares com o edital do TO e funil de classificação
- `construir_cenarios.py`: novos cenários `CEBRASPE_TO26` (Delegado, 100 q, 14 disciplinas) e `CEBRASPE_TO26_OI` (80 q, 12 disciplinas), tipo estrutura_de_edital, confiança "alta" (nova chave em `CONF` do `gerar_radar.py`); DP já inclui a legislação penal especial (LPE zerada) conforme o edital. `FGV_TO26` ficou marcada como superada. `locais` ganhou TO (LI+REG: 7% no Delegado, 10% no OI). `gerar_radar.py`: UF TO abre no cenário do edital, textos de nota local, cobertura e rodapé atualizados (antes "sem banca nem edital"). Radares regenerados e republicados (também levam MA 2026 OI/Delegado): OI https://claude.ai/artifact/StvD3mKetn27YVGeHdwyLh (v12), Delegado https://claude.ai/artifact/YLyrmkWAjedk7zydcWpB6b (v9). Ainda NÃO entram em `estrutura.csv` (decisão mantida).
- Funil de classificação (itens 8 a 17 dos editais) dentro de "O edital em números" dos dois raio-x (`funil()` em `gerar_raio_x_pcto26.py`). Só a objetiva tem corte numérico: OI 1.615 corrigidos na discursiva (1.130/165/160/80/80), Delegado 345 (245/35/35/15/15), com empates e sem contar cotista que entra na ampla. Depois: discursiva mín. 10/20 (OI) e 50/100 (Delegado), exames, TAF (25/20 flexões, 35/28 abdominais, shuttle 12 s/14 s, 12 min 2.200/1.800 m), psicológica, investigação social, oral do Delegado (mín. 5/10, convocados todos os indicados na investigação), títulos (25 pts), nota final (OI 100 pts; Delegado 235), desempate, curso (323 e 69 vagas, média 70, nota mín. 50, 90% de frequência). Sem cadastro de reserva; validade e vagas extras não estão no edital. Não há dado de taxa de aprovação da discursiva do Cebraspe na base (busca em 18/12 não achou números do PC-CE 2025 além de 400 corrigidos).

### 18/12/2026 (tarde): núcleo de disciplinas do PC-TO 2026
- Novo artefato "Núcleo de disciplinas do PC-TO 2026" (https://claude.ai/artifact/LcvbDvkPswG6hRK6cedFHw, slug `9ee1b149-ba92-4117-95d6-eeb6894851de`): núcleo histórico (Cebraspe × FGV, 2021–2026, regras de `nucleo_calculo.py`) contra o edital do TO (OI e Delegado) e o PC-MA 2026 (prova aplicada), com conclusão, ordem de estudo e leis. Gerar: `python3 -I scripts/gerar_nucleo_pcto26.py SAIDA.html` (sem SAIDA imprime números); `nucleo_pcto26_modelo.html` e `nucleo_pcto26.css`. O script executa `gerar_raio_x_pcto26.py` até a seção HTML (um namespace por cargo).
- Regra do "núcleo duro" (definida em 18/12): núcleo nas duas bancas (presença ≥80% e peso ≥5%) + ≥5% do edital do TO + presente no PC-MA 2026 do cargo. Demais grupos: núcleo da Cebraspe (≥5% no edital), núcleo histórico com peso baixo no TO (<5%), complementar, quase sem histórico (presença <50% nas duas bancas). Resultado: OI núcleo duro = INF, LP, LOC (LI+REG), DA, DC, DPP, PEN = 55 de 80 (69%); com RLM, CONT e EST (núcleo só Cebraspe) = 75 (94%). Delegado núcleo duro = PEN, DPP, DC, DA = 56 de 100; DCIV (núcleo Cebraspe) 5, ML (núcleo nas duas, só 3 no TO); LP 8, INF 5 e DEMP 4 quase sem histórico no cargo.
- Limites: histórico do OI = investigador/agente/OI (escrivão fora, embora a Lei 4.653/2025 tenha unificado os cargos); PC-MA 2026 também está na média da Cebraspe; gabarito do OI do MA é preliminar.
