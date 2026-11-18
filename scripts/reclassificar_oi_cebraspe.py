#!/usr/bin/env python3
"""Reclassificação (disciplina, subtema, assunto) das provas do Cebraspe do grupo
Oficial Investigador (agente/investigador/escrivão), com vocabulário de subtemas
harmonizado, para que os temas que se repetem apareçam sob o mesmo nome.

Rodada de 17/11/2026. Guarda só classificação (nunca enunciado). Os assuntos são
descritores curtos feitos pelo modelo a partir da leitura dos cadernos.

Regras desta rodada:
 - refinamento de subtema/assunto e correção de erro óbvio: aplicado;
 - troca duvidosa de disciplina ou tema fora do edital de referência (PC-MA 2026
   Oficial Investigador): NÃO aplicada; fica listada em PENDENTES_AUTORIZACAO.
"""
import csv, sys, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CSV = RAIZ / "dados/provas/questoes.csv"

# ---------- vocabulário ----------
LP_G, LP_RO = "Interpretação e gramática", "Redação oficial"
DC_DIR, DC_SOC, DC_NAC = "Direitos e garantias individuais", "Direitos sociais", "Nacionalidade e direitos políticos"
DC_REM, DC_ORG, DC_POD = "Remédios constitucionais", "Organização do Estado", "Poderes e processo legislativo"
DC_FUN, DC_ADM, DC_SEG = "Funções essenciais à Justiça", "Administração pública e servidores", "Segurança pública (art. 144)"
DC_TEO, DC_ORD = "Princípios fundamentais e teoria da Constituição", "Ordem social"
DA_ATO, DA_POD, DA_IMP = "Atos administrativos", "Poderes administrativos e abuso de poder", "Improbidade administrativa"
DA_LIC, DA_ORG, DA_RES = "Licitações e contratos", "Organização administrativa", "Responsabilidade civil do Estado"
DA_CON, DA_PROC, DA_SERV = "Controle da administração", "Processo administrativo", "Servidores públicos (regime jurídico)"
DA_SP, DA_FON, DA_BENS = "Serviços públicos", "Fontes e princípios", "Bens públicos e intervenção na propriedade"
DP_APL, DP_TEO, DP_CUL, DP_CON = "Aplicação da lei penal", "Teoria do crime", "Ilicitude e culpabilidade", "Concurso de crimes e de pessoas"
DP_PES, DP_PAT, DP_SEX, DP_ADM = "Crimes contra a pessoa", "Crimes contra o patrimônio", "Crimes contra a dignidade sexual", "Crimes contra a administração pública"
DP_PUN = "Punibilidade e penas"
DPP_IP, DPP_AP, DPP_COM, DPP_PRO = "Inquérito policial", "Ação penal", "Competência", "Provas"
DPP_PRI, DPP_LEI, DPP_HC = "Prisões e medidas cautelares", "Lei processual e princípios", "Habeas corpus e recursos"

MAPA = {}   # prova -> {numero: (disc, subtema, assunto)}


def put(prova, a, b, disc, sub, ass):
    d = MAPA.setdefault(prova, {})
    for n in range(a, b + 1):
        d[n] = (disc, sub, ass if isinstance(ass, str) else ass[n - a])


def one(prova, n, disc, sub, ass):
    put(prova, n, n, disc, sub, ass)


# ======================= PC-PB 2021 (agente) =======================
P = "PCPB21_AGT"
put(P, 1, 6, "LP", LP_G, "Interpretação de texto e gramática (polícia comunitária)")
put(P, 7, 8, "LP", LP_RO, "Manual de Redação da Presidência: correspondência oficial")
one(P, 9, "RLM", "Raciocínio lógico-matemático", "Probabilidade em grupo de suspeitos")
one(P, 10, "RLM", "Raciocínio lógico-matemático", "Probabilidade em tabela de dupla entrada")
one(P, 11, "RLM", "Lógica proposicional e argumentação", "Tabela-verdade")
one(P, 12, "EST", "Inferência estatística", "Amostra aleatória simples")
one(P, 13, "EST", "Regressão e correlação", "Correlação linear de Pearson")
one(P, 14, "EST", "Inferência estatística", "Estimação da média e intervalo")
one(P, 15, "DC", DC_TEO, "Sistemas de governo, formas de governo e de Estado")
one(P, 16, "DC", DC_SEG, "Polícia civil e Constituições estaduais")
one(P, 17, "DC", DC_DIR, "Direitos humanos e direitos fundamentais na CF")
one(P, 18, "LI", "Regime disciplinar", "Regime disciplinar do policial civil (PB): abandono de cargo")
one(P, 19, "DA", DA_ATO, "Classificação de atos (parecer e embargo de obra)")
one(P, 20, "DC", DC_SOC, "Direitos dos trabalhadores aplicáveis aos servidores")
one(P, 21, "DP", DP_TEO, "Crime preterdoloso")
one(P, 22, "DP", DP_ADM, "Corrupção ativa e passiva")
one(P, 23, "DP", DP_ADM, "Peculato")
one(P, 24, "DP", DP_PAT, "Furto: perdão judicial e privilégio")
one(P, 25, "DP", DP_PES, "Induzimento ao suicídio de adolescente")
one(P, 26, "DP", DP_CUL, "Causas de exclusão da imputabilidade")
one(P, 27, "DP", DP_PAT, "Furto/roubo em casa do pai (imunidade)")
one(P, 28, "DP", DP_SEX, "Violação sexual mediante fraude (médico)")
one(P, 29, "DP", DP_SEX, "Consentimento do ofendido no estupro")
one(P, 30, "DP", DP_PES, "Crimes contra a honra")
one(P, 31, "DP", "Crimes contra a fé pública", "Uso de documento falso (atestado)")
one(P, 32, "DP", DP_TEO, "Crime omissivo próprio")
one(P, 33, "DPP", DPP_IP, "Finalidade do inquérito policial")
one(P, 34, "DPP", DPP_PRO, "Acareação")
one(P, 35, "DPP", DPP_PRI, "Prisão preventiva")
one(P, 36, "DPP", DPP_IP, "Notícia anônima e instauração do inquérito")
one(P, 37, "DPP", DPP_IP, "Arquivamento e desarquivamento do inquérito")
one(P, 38, "DPP", DPP_PRO, "Busca e apreensão em órgão público")
one(P, 39, "DPP", DPP_IP, "Valor probatório do inquérito")
one(P, 40, "DPP", DPP_PRI, "Prisão em flagrante (perseguição)")
one(P, 41, "DPP", DPP_PRI, "Prisão cautelar de estrangeiro")
one(P, 42, "DPP", DPP_IP, "Inquérito policial (itens)")
one(P, 43, "DPP", DPP_PRO, "Provas no processo penal (itens)")
one(P, 44, "DPP", DPP_PRI, "Prisão cautelar (itens)")
one(P, 45, "LPE", "Lei de Drogas", "Tráfico de drogas e jurisprudência")
one(P, 46, "LPE", "Crimes de preconceito (Lei 7.716)", "Crimes de racismo")
one(P, 47, "LPE", "Organizações Criminosas", "Organização criminosa e infrações correlatas")
one(P, 48, "LPE", "Organizações Criminosas", "Organização criminosa e infrações correlatas")
one(P, 49, "LPE", "Crimes Hediondos", "Hediondos e equiparados")
one(P, 50, "LPE", "Crimes contra a ordem tributária", "Lei 8.137 e jurisprudência do STJ")
one(P, 51, "LPE", "Estatuto do Desarmamento", "Lei 10.826 e jurisprudência")
one(P, 52, "LPE", "Identificação criminal", "Identificação criminal")
one(P, 53, "LPE", "Abuso de Autoridade", "Lei 13.869/2019")
one(P, 54, "LPE", "Interceptação telefônica", "Lei 9.296 e medidas correlatas")
one(P, 55, "LPE", "ECA", "Crimes contra criança e adolescente e investigação")
one(P, 56, "LPE", "Lei de Drogas", "Procedimento especial da Lei 11.343")

# ======================= PC-PB 2021 (escrivão) =======================
P = "PCPB21_ESC"
put(P, 1, 6, "LP", LP_G, "Interpretação de texto e gramática")
put(P, 7, 8, "LP", LP_RO, "Expediente oficial: forma, finalidade e linguagem")
one(P, 9, "RLM", "Raciocínio lógico-matemático", "Problema de proporção e preços")
one(P, 10, "RLM", "Lógica proposicional e argumentação", "Argumento lógico")
one(P, 11, "RLM", "Lógica proposicional e argumentação", "Tabela-verdade")
one(P, 12, "EST", "Probabilidade e estatística descritiva", "Densidade de variável contínua")
one(P, 13, "EST", "Inferência estatística", "Estimador não viesado")
one(P, 14, "EST", "Inferência estatística", "Amostragem estratificada")
one(P, 15, "DC", DC_NAC, "Perda da nacionalidade por fraude")
one(P, 16, "DC", DC_DIR, "Presunção de inocência")
one(P, 17, "DC", DC_SOC, "Greve, sindicalização e associação")
one(P, 18, "DA", DA_LIC, "Sociedade de economia mista e contratação")
one(P, 19, "LI", "Regime disciplinar", "Regime disciplinar do policial civil (PB): infrações e sanções")
one(P, 20, "DA", DA_SERV, "Invalidação judicial de demissão")
one(P, 21, "DP", DP_PAT, "Roubo e extorsão (simulacro de arma)")
one(P, 22, "DP", DP_PES, "Lesão corporal em violência doméstica")
one(P, 23, "DP", DP_SEX, "Estupro de vulnerável (adolescentes)")
one(P, 24, "DP", DP_PAT, "Roubo com arma de fogo")
one(P, 25, "DP", "Crimes contra a administração da Justiça", "Bem apreendido por mandado cível")
one(P, 26, "DP", DP_TEO, "Tipicidade, ilicitude e culpabilidade")
one(P, 27, "DP", DP_CON, "Sujeito ativo e concurso de agentes")
one(P, 28, "DP", DP_SEX, "Crimes contra a dignidade sexual")
one(P, 29, "DP", DP_PAT, "Crimes contra o patrimônio")
one(P, 30, "DP", DP_CUL, "Culpabilidade")
one(P, 31, "DPP", DPP_IP, "Inquérito policial")
one(P, 32, "DPP", DPP_IP, "Inquérito policial e CPP")
one(P, 33, "DPP", DPP_IP, "Arquivamento do inquérito")
one(P, 34, "DPP", DPP_IP, "Controle externo da atividade policial")
one(P, 35, "DPP", DPP_PRO, "Provas em matéria penal")
one(P, 36, "DPP", DPP_PRO, "Inovações da Lei 13.964/2019")
one(P, 37, "DPP", DPP_PRO, "Exame de corpo de delito")
one(P, 38, "DPP", DPP_PRO, "Busca e apreensão")
one(P, 39, "DPP", DPP_PRI, "Prisão em flagrante")
one(P, 40, "DPP", DPP_PRI, "Prisão temporária")
one(P, 41, "LPE", "Lei de Tortura", "Tortura por policial civil")
one(P, 42, "LPE", "Interceptação telefônica", "Lei 9.296/1996")
one(P, 43, "LPE", "Lei Maria da Penha", "Violência doméstica (caso)")
one(P, 44, "LPE", "Estatuto do Desarmamento", "Lei 10.826/2003")
one(P, 45, "LPE", "Lei de Drogas", "Tráfico e associação (caso)")
one(P, 46, "LPE", "Identificação criminal", "Identificação criminal de preso em flagrante")
one(P, 47, "LPE", "Estatuto do Idoso", "Crimes contra o idoso (caso)")
one(P, 48, "LPE", "Organizações Criminosas", "Lei 12.850/2013")
one(P, 49, "LPE", "Abuso de Autoridade", "Lei 13.869/2019 (itens)")
one(P, 50, "LPE", "ECA", "Pornografia infantil (caso)")
one(P, 51, "LPE", "Lei de Drogas", "Posse de cocaína (caso)")
one(P, 52, "LPE", "Estatuto do Desarmamento", "Posse de arma (caso)")

# ======================= PC-RO 2022 (agente) =======================
P = "PCRO22_AGT"
put(P, 1, 15, "LP", LP_G, "Interpretação de texto e gramática")
put(P, 16, 20, "RLM", "Raciocínio lógico-matemático", "Raciocínio lógico")
put(P, 21, 30, "REG", "História, geografia e economia de Rondônia", "História, geografia e economia de Rondônia")
put(P, 31, 33, "EST", "Estatística", "Estatística descritiva e inferência")
one(P, 34, "EST", "Estatística", "Análise combinatória/probabilidade (caso)")
one(P, 35, "EST", "Estatística", "Amostragem e proporção")
one(P, 36, "INF", "Redes e nuvem", "DMZ e firewall")
one(P, 37, "INF", "Segurança da informação", "Malware (ransomware)")
one(P, 38, "INF", "Windows e Linux", "Compartilhamento na nuvem no Explorador de Arquivos")
one(P, 39, "INF", "Segurança da informação", "Backup incremental")
one(P, 40, "INF", "Editores de texto e planilhas", "Word: orientação de página")
one(P, 41, "INF", "Editores de texto e planilhas", "Word: revisão e controle de alterações")
one(P, 42, "INF", "Editores de texto e planilhas", "Word: botão da barra de ferramentas")
one(P, 43, "INF", "Editores de texto e planilhas", "Word: recurso da barra de ferramentas")
one(P, 44, "INF", "Windows e Linux", "Bloqueio de sessão")
one(P, 45, "INF", "Segurança da informação", "Backup de pastas selecionadas no Windows")
one(P, 46, "ADM", "Funções e teoria da administração", "Abordagens da administração")
one(P, 47, "ADM", "Administração pública gerencial", "Reforma de 1995")
one(P, 48, "ADM", "Funções e teoria da administração", "Planejamento")
one(P, 49, "ADM", "Funções e teoria da administração", "Planejamento: ferramentas permanentes")
one(P, 50, "ADM", "Funções e teoria da administração", "Estrutura organizacional e níveis de autoridade")
one(P, 51, "ADM", "Gestão de pessoas e cultura organizacional", "Captação de pessoas")
one(P, 52, "ADM", "Gestão de pessoas e cultura organizacional", "Gestão de talentos e competências")
one(P, 53, "ADM", "Gestão de pessoas e cultura organizacional", "Cultura organizacional")
one(P, 54, "DA", DA_ORG, "Administração direta e indireta (ANCINE e BACEN)")
one(P, 55, "DA", DA_LIC, "Lei 14.133/2021 (itens)")
one(P, 56, "CONT", "Contabilidade geral", "Estrutura conceitual: características qualitativas")
one(P, 57, "CONT", "Contabilidade geral", "Balanço patrimonial")
one(P, 58, "CONT", "Contabilidade geral", "Fato administrativo permutativo/modificativo")
one(P, 59, "CONT", "Contabilidade geral", "Débitos e créditos")
one(P, 60, "CONT", "Contabilidade geral", "Classificação de contas")
one(P, 61, "CONT", "Contabilidade geral", "Registro de compra de veículo à vista")
one(P, 62, "CONT", "Contabilidade geral", "Conciliação bancária")
one(P, 63, "CONT", "Contabilidade geral", "CPC 26: demonstrações contábeis")
one(P, 64, "CONT", "Contabilidade geral", "Demonstração do resultado")
one(P, 65, "DFT", "Orçamento público", "Estágios da despesa orçamentária")
one(P, 66, "DPP", DPP_PRI, "Prisão preventiva")
one(P, 67, "DPP", DPP_PRI, "Prisão em flagrante")
one(P, 68, "DPP", DPP_PRI, "Cautelares diversas da prisão (extorsão)")
one(P, 69, "DP", DP_CON, "Autoria colateral")
one(P, 70, "DP", DP_CUL, "Excludentes de ilicitude")
one(P, 71, "DPP", DPP_PRI, "Prisão em flagrante e violência doméstica")
one(P, 72, "DPP", DPP_PRI, "Prisão cautelar")
one(P, 73, "DPP", DPP_IP, "Inquérito policial")
one(P, 74, "DP", DP_CON, "Concurso de pessoas")
one(P, 75, "DP", DP_ADM, "Crimes contra a administração pública")
put(P, 76, 77, "DH", "Sistema interamericano", "Convenção Americana de Direitos Humanos")
one(P, 78, "DC", DC_SOC, "Trabalhadores domésticos")
one(P, 79, "DC", DC_DIR, "Aplicação imediata dos direitos fundamentais")
one(P, 80, "DC", DC_TEO, "Símbolos da República")
one(P, 81, "DC", DC_SOC, "Trabalho do menor")
one(P, 82, "DC", DC_ORD, "Ações gratuitas (ordem social)")
one(P, 83, "DC", DC_SOC, "Créditos trabalhistas e prescrição")
one(P, 84, "DC", DC_ORD, "Ordem social (itens)")
one(P, 85, "DC", DC_NAC, "Elegibilidade do militar")
one(P, 86, "LI", "Regime disciplinar", "Estatuto da Polícia Civil de Rondônia")
one(P, 87, "LI", "Regime jurídico dos servidores estaduais", "Regime jurídico dos servidores civis de Rondônia")
one(P, 88, "DA", DA_BENS, "Dever de gerir e conservar bens públicos")
one(P, 89, "DA", DA_ORG, "Descentralização por lei")
one(P, 90, "DA", DA_POD, "Poder regulamentar (decreto)")
one(P, 91, "DA", DA_ATO, "Atos normativos gerais")
one(P, 92, "DA", DA_SERV, "Natureza jurídica do cargo de delegado")
one(P, 93, "DA", DA_POD, "Atributos do poder de polícia")
one(P, 94, "DA", DA_ORG, "Órgão público")
one(P, 95, "LI", "Regime disciplinar", "Estatuto da Polícia Civil de Rondônia: prazos")
one(P, 96, "ML", "Tanatologia", "Cronotanatognose e identificação")
one(P, 97, "ML", "Traumatologia forense", "Traumatologia forense")
one(P, 98, "ML", "Sexologia forense", "Conjunção carnal e perícia")
one(P, 99, "ML", "Asfixias e causa jurídica da morte", "Local de encontro de cadáver")
one(P, 100, "ML", "Infanticídio e aborto", "Infanticídio")

# ======================= PC-PE 2016 (agente) =======================
P = "PCPE16_AGT"
put(P, 1, 8, "LP", LP_G, "Interpretação de texto e gramática")
put(P, 9, 12, "LP", LP_RO, "Manual de Redação: aviso, ofício, vocativo e fecho")
one(P, 13, "INF", "Editores de texto e planilhas", "Excel: compartilhamento de pasta")
one(P, 14, "INF", "Internet, navegadores e e-mail", "Google Chrome")
one(P, 15, "INF", "Windows e Linux", "Windows 8.1: contas de usuário")
one(P, 16, "INF", "Windows e Linux", "Linux: uso de CPU")
one(P, 17, "INF", "Internet, navegadores e e-mail", "Operadores de busca do Google")
one(P, 18, "INF", "Editores de texto e planilhas", "BrOffice Writer")
one(P, 19, "INF", "Redes e nuvem", "Armazenamento em nuvem")
one(P, 20, "INF", "Windows e Linux", "Windows: pastas")
one(P, 21, "DC", DC_TEO, "Poder constituinte")
one(P, 22, "DC", DC_DIR, "Direitos e garantias fundamentais")
one(P, 23, "DC", DC_TEO, "Princípios das relações internacionais")
one(P, 24, "DC", DC_POD, "Responsabilidade do presidente da República")
one(P, 25, "DC", DC_TEO, "Eficácia das normas constitucionais")
one(P, 26, "DC", DC_ORG, "Organização político-administrativa")
one(P, 27, "DC", DC_ADM, "Administração pública (art. 37)")
one(P, 28, "DC", DC_POD, "Processo legislativo")
one(P, 29, "DC", DC_POD, "Conselho Nacional de Justiça")
one(P, 30, "DC", DC_ORG, "CF e Constituição de Pernambuco")
one(P, 31, "DA", DA_FON, "Fontes do direito administrativo")
one(P, 32, "DA", DA_ATO, "Ato administrativo: conceito e elementos")
one(P, 33, "DA", DA_RES, "Responsabilidade civil e direito de regresso")
one(P, 34, "DA", DA_POD, "Poder de polícia e uso da força (prisão em flagrante)")
one(P, 35, "DA", DA_ATO, "Revogação por conveniência (autotutela)")
one(P, 36, "LI", "Regime disciplinar", "Estatuto da Polícia Civil de Pernambuco")
one(P, 37, "DA", DA_LIC, "Licitações, contratos e convênios")
one(P, 38, "DA", DA_SP, "Serviços públicos e organização administrativa")
one(P, 39, "DA", DA_PROC, "Lei 9.784/1999")
one(P, 40, "DA", DA_CON, "Controle da administração")
one(P, 41, "DP", DP_APL, "Princípios do direito penal")
one(P, 42, "DP", DP_PAT, "Estelionato (fraude bancária)")
one(P, 43, "DP", DP_CUL, "Tipicidade, ilicitude e culpabilidade")
one(P, 44, "DP", DP_CUL, "Imputabilidade penal")
one(P, 45, "DP", DP_TEO, "Desistência voluntária e concurso (caso)")
one(P, 46, "DP", DP_PAT, "Crimes contra o patrimônio (caso)")
one(P, 47, "DP", DP_PES, "Crimes contra a pessoa")
one(P, 48, "DP", DP_PES, "Violação de domicílio e lesão (ex-cônjuges)")
one(P, 49, "DP", DP_ADM, "Crimes contra a administração pública")
one(P, 50, "LPE", "Lei de Tortura", "Tortura por policiais militares (confissão)")
one(P, 51, "DPP", DPP_IP, "Cadáver e providências da autoridade policial")
one(P, 52, "DPP", DPP_COM, "Competência: homicídio em navio")
one(P, 53, "DPP", DPP_IP, "Inquérito policial")
one(P, 54, "DPP", DPP_AP, "Ação penal")
one(P, 55, "DPP", DPP_COM, "Competência")
one(P, 56, "DPP", DPP_PRO, "Produção de provas")
one(P, 57, "DPP", DPP_LEI, "Sujeitos processuais")
one(P, 58, "DPP", DPP_PRI, "Prisão, liberdade provisória e cautelares")
one(P, 59, "DPP", DPP_HC, "Habeas corpus")
one(P, 60, "DPP", DPP_IP, "Investigação criminal")

# ======================= PC-PE 2016 (escrivão) =======================
P = "PCPE16_ESC"
put(P, 1, 8, "LP", LP_G, "Interpretação de texto e gramática")
put(P, 9, 12, "LP", LP_RO, "Manual de Redação: aviso, ofício, vocativo e fecho")
for n, s, a in [(13, "Editores de texto e planilhas", "Excel: compartilhamento de pasta"), (14, "Internet, navegadores e e-mail", "Google Chrome"),
                (15, "Windows e Linux", "Windows 8.1: contas de usuário"), (16, "Windows e Linux", "Linux: uso de CPU"),
                (17, "Internet, navegadores e e-mail", "Operadores de busca do Google"), (18, "Editores de texto e planilhas", "BrOffice Writer"),
                (19, "Redes e nuvem", "Armazenamento em nuvem"), (20, "Windows e Linux", "Windows: pastas")]:
    one(P, n, "INF", s, a)
one(P, 21, "DC", DC_REM, "Certidão negada por autoridade (remédio cabível)")
one(P, 22, "DC", DC_TEO, "Aplicabilidade das normas constitucionais")
one(P, 23, "DC", DC_FUN, "Ministério Público: funções institucionais")
one(P, 24, "DC", DC_SEG, "Defesa do Estado e segurança pública (CF e CE-PE)")
one(P, 25, "DC", DC_POD, "Processo legislativo (itens)")
one(P, 26, "DC", DC_FUN, "Defensoria e advocacia pública")
one(P, 27, "DC", DC_POD, "Poder Judiciário e competências")
one(P, 28, "DC", DC_DIR, "Direitos e garantias fundamentais")
one(P, 29, "DC", DC_ADM, "Acumulação de cargos públicos")
one(P, 30, "DC", DC_POD, "Poder Executivo (presidente da República)")
one(P, 31, "DA", DA_FON, "Conceitos de direito e administração pública")
one(P, 32, "DA", DA_ATO, "Atos administrativos")
one(P, 33, "DA", DA_ATO, "Atos administrativos (continuação)")
one(P, 34, "DA", DA_FON, "Administração pública: princípios")
one(P, 35, "DA", DA_CON, "Controle dos atos e contratos")
one(P, 36, "DA", DA_SP, "Serviços públicos")
one(P, 37, "DA", DA_ORG, "Administração direta e indireta")
one(P, 38, "DA", DA_LIC, "Licitação e contratos")
one(P, 39, "DA", DA_IMP, "Improbidade administrativa")
one(P, 40, "DA", DA_FON, "Direito administrativo (geral)")
one(P, 41, "DP", DP_APL, "Crime permanente e lei penal no tempo")
one(P, 42, "DP", DP_TEO, "Consumação e tentativa")
one(P, 43, "DP", DP_CUL, "Imputabilidade penal")
one(P, 44, "DP", DP_CON, "Concurso de pessoas")
one(P, 45, "DP", DP_PES, "Crimes contra a pessoa e imputabilidade")
one(P, 46, "DP", DP_PES, "Crimes contra a pessoa e o patrimônio")
one(P, 47, "DP", DP_SEX, "Dignidade sexual e crimes contra a família")
one(P, 48, "DP", DP_ADM, "Crimes contra a administração pública")
one(P, 49, "DP", DP_PUN, "Penas restritivas de direitos")
one(P, 50, "LPE", "Abuso de Autoridade", "Lei 4.898/1965 (revogada pela Lei 13.869/2019)")
one(P, 51, "DPP", DPP_IP, "Inquérito policial")
one(P, 52, "DPP", DPP_IP, "Arquivamento do inquérito")
one(P, 53, "DPP", DPP_AP, "Ação penal pública incondicionada")
one(P, 54, "DPP", DPP_COM, "Competência pelo lugar da infração")
one(P, 55, "DPP", DPP_PRO, "Exame de corpo de delito")
one(P, 56, "DPP", DPP_PRO, "Confissão")
one(P, 57, "DPP", DPP_PRI, "Prisão temporária")
one(P, 58, "DPP", DPP_PRI, "Prisão preventiva")
one(P, 59, "DPP", DPP_IP, "Lei 12.830/2013 (investigação criminal)")
one(P, 60, "DPP", DPP_PRO, "Interrogatório do acusado")

# ======================= PC-GO 2016 (agente e escrivão): gerais e legislação comuns =======================
GO_COMUM = {}
def go(n, disc, sub, ass):
    GO_COMUM[n] = (disc, sub, ass)
for n in range(1, 9):
    go(n, "LP", LP_G, "Interpretação de texto e gramática")
for n in range(9, 15):
    go(n, "REG", "História, geografia e economia de Goiás", "História, geografia e economia de Goiás")
for n, s, a in [(15, "Windows e Linux", "Informática: sistema operacional"), (16, "Segurança da informação", "Segurança da informação"),
                (17, "Segurança da informação", "Backup"), (18, "Internet, navegadores e e-mail", "Internet e correio eletrônico"),
                (19, "Editores de texto e planilhas", "Editores e planilhas"), (20, "Redes e nuvem", "Redes e nuvem")]:
    go(n, "INF", s, a)
go(21, "LPE", "Outras leis especiais", "Retenção de documento")
go(22, "LPE", "ECA", "ECA: infrações penais")
go(23, "LPE", "ECA", "ECA: infrações penais")
go(24, "LPE", "Estatuto do Idoso", "Estatuto do Idoso")
go(25, "LPE", "Interceptação telefônica", "Lei 9.296/1996")
go(26, "DPP", DPP_PRI, "Fiança")
go(27, "DEL", "Crimes eleitorais", "Crimes eleitorais")
go(28, "LPE", "Estatuto do Idoso", "Estatuto do Idoso")
go(29, "LPE", "Crimes contra o sistema financeiro", "Lei 7.492/1986")
go(30, "LPE", "Crimes contra o sistema financeiro", "Lei 7.492/1986")
go(31, "DEL", "Crimes eleitorais", "Crimes eleitorais")
go(32, "LPE", "ECA", "ECA: infrações penais")
go(33, "DH", "Sistema global (ONU) e tratados", "Declaração Universal dos Direitos Humanos")
for n in (34, 35, 36, 37, 42):
    go(n, "LPE", "Execução Penal (LEP)", "Lei de Execução Penal")
go(38, "LPE", "Juizados Especiais", "Lei 9.099/1995")
for n in (39, 40, 41):
    go(n, "LPE", "Juizados Especiais", "Lei 9.099/1995")
go(43, "LPE", "Outras leis especiais", "Crimes contra a economia popular")
go(44, "LPE", "Outras leis especiais", "Crimes contra as relações de consumo (CDC)")
for n in (45, 46, 47):
    go(n, "LI", "Estatuto e organização da Polícia Civil", "Lei Orgânica da Polícia Civil de Goiás")
for n in (48, 49, 50):
    go(n, "LI", "Regime jurídico dos servidores estaduais", "Regime jurídico dos servidores de Goiás")

GO_AGT = {
    51: ("DC", DC_DIR, "Inviolabilidade de domicílio"),
    52: ("DC", DC_ADM, "Perda do cargo do servidor estável"),
    53: ("DC", DC_ORG, "Competência privativa da União"),
    54: ("DC", DC_POD, "Súmula vinculante"),
    55: ("DC", DC_POD, "Medidas provisórias"),
    56: ("DA", DA_ATO, "Ato de aposentadoria (classificação)"),
    57: ("DA", DA_ORG, "Estado, governo e administração pública"),
    58: ("DA", DA_ORG, "Administração direta da União"),
    59: ("DA", DA_POD, "Poderes administrativos e abuso de poder"),
    60: ("DA", DA_CON, "Controle da administração"),
    61: ("DP", DP_SEX, "Estupro de vulnerável e cárcere (caso)"),
    62: ("DP", DP_APL, "Legalidade e exclusão da culpabilidade"),
    63: ("DP", DP_SEX, "Violação sexual de ex-cônjuge (caso)"),
    64: ("LPE", "Lei de Tortura", "Lei 9.455/1997"),
    65: ("LPE", "Lei Maria da Penha", "Lei 11.340/2006"),
    66: ("DPP", DPP_IP, "Inquérito policial: arquivamento"),
    67: ("DPP", DPP_PRO, "Provas no processo penal"),
    68: ("DPP", DPP_PRO, "Inquérito e instrução: livre convencimento"),
    69: ("DPP", DPP_PRI, "Roubo: flagrante e nota de culpa (caso)"),
    70: ("DPP", DPP_PRI, "Extorsão: preventiva, temporária e cautelares"),
}
GO_ESC = {
    51: ("DC", DC_TEO, "Fundamentos da República"),
    52: ("DC", DC_DIR, "Direitos e garantias fundamentais"),
    53: ("DC", DC_ADM, "Administração pública (art. 37)"),
    54: ("DC", DC_FUN, "Funções essenciais à Justiça e Poder Judiciário"),
    55: ("DC", DC_POD, "Poder Legislativo"),
    56: ("DA", DA_SERV, "Investidura sem concurso (caso)"),
    57: ("DA", DA_ATO, "Invalidação, anulação e revogação de atos"),
    58: ("DA", DA_IMP, "Enriquecimento ilícito (Lei 8.429)"),
    59: ("DA", DA_CON, "Controle da administração"),
    60: ("DA", DA_CON, "Controle administrativo"),
    61: ("DP", DP_APL, "Princípios constitucionais da lei penal"),
    62: ("DP", DP_TEO, "Infração penal, ilicitude e culpabilidade"),
    63: ("DP", DP_PAT, "Tipificação de crimes e processamento"),
    64: ("LPE", "Contravenções penais", "Lei das Contravenções Penais"),
    65: ("LPE", "Organizações Criminosas", "Infiltração de agentes"),
    66: ("DPP", DPP_IP, "Inquérito policial"),
    67: ("DPP", DPP_PRO, "Provas e meios de produção"),
    68: ("DPP", DPP_PRO, "Prova pericial"),
    69: ("DPP", DPP_PRI, "Prisão temporária"),
    70: ("DPP", DPP_PRI, "Espécies de flagrante"),
}
for prova, extra in (("PCGO16_AGT", GO_AGT), ("PCGO16_ESC", GO_ESC)):
    d = MAPA.setdefault(prova, {})
    d.update(GO_COMUM)
    d.update(extra)


# ======================= PC-PB 2021: informática, contabilidade e arquivologia =======================
BD = "Banco de dados, big data e programação"
OSI = "Modelos OSI/TCP-IP"
P = "PCPB21_AGT"
one(P, 57, "INF", BD, "Big data: dados intermediários")
one(P, 58, "INF", "Sistemas de informação e teoria da informação", "Levantamento de dados para sistemas de informação")
one(P, 59, "INF", OSI, "Camada do modelo OSI")
one(P, 60, "INF", BD, "Interface de programação (API)")
one(P, 61, "INF", OSI, "Camadas comuns a OSI e TCP/IP")
one(P, 62, "INF", BD, "Compilador de Python")
one(P, 63, "INF", BD, "Banco relacional: chave estrangeira")
one(P, 64, "INF", "Redes e nuvem", "Tipos de rede de computadores")
one(P, 65, "INF", BD, "Mineração de dados: árvore de decisão")
one(P, 66, "INF", "Sistemas de informação e teoria da informação", "Teoria da informação")
one(P, 67, "INF", "Redes e nuvem", "Computação em nuvem")
one(P, 68, "INF", "Editores de texto e planilhas", "Excel: erro de referência")
for n, a in zip(range(69, 81), ["Teoria contábil e natureza da contabilidade", "Objeto da contabilidade", "Balancete e equação patrimonial",
        "Variação cambial em compra no exterior", "Juros moratórios", "Tributos sobre mercadorias (lucro presumido)",
        "Fatos contábeis modificativos", "Razão: movimento e saldos", "Balanço patrimonial", "DRE: ganho na venda de equipamento",
        "Fluxo de caixa", "Perícia contábil (Resolução CFC 1.328)"]):
    one(P, n, "CONT", "Contabilidade geral", a)

P = "PCPB21_ESC"
for n, s_, a in [(53, "Internet, navegadores e e-mail", "Sítio institucional (intranet/extranet)"), (54, BD, "Python: tipagem dinâmica"),
        (55, OSI, "Camada de aplicação (OSI)"), (56, BD, "Banco de dados: operações CRUD"), (57, BD, "Big data: gestão dos dados"),
        (58, "Redes e nuvem", "Modelo de nuvem (SaaS)"), (59, "Segurança da informação", "Vírus polimórfico"),
        (60, OSI, "Camada de transporte (TCP/IP)"), (61, "Editores de texto e planilhas", "Metadados em arquivos de texto"),
        (62, "Editores de texto e planilhas", "Referência fixa de célula"), (63, BD, "Aprendizado de máquina (agente computacional)"),
        (64, BD, "Banco relacional: normalização"), (65, BD, "Mineração de dados: coleta"),
        (66, "Redes e nuvem", "Intranet/extranet")]:
    one(P, n, "INF", s_, a)
for n, a in zip(range(67, 81), ["Análise tipológica de documentos", "Microfilmagem", "Diagnóstico da situação arquivística",
        "Intervenções arquivísticas", "Gestão de documentos", "NOBRADE", "Normas internacionais de arquivo", "Terminologia arquivística",
        "Funções arquivísticas", "Função de classificação/descrição", "Política nacional de arquivos", "Sistema de arquivos",
        "Protocolo e arquivamento", "Acesso à informação"]):
    one(P, n, "ARQ", "Arquivologia e acesso à informação", a)

# ======================= PC-AL 2021 (agente e escrivão): leitura item a item do caderno do Cebraspe =======================
RJU = "Regime jurídico dos servidores estaduais"
EST_PC = "Estatuto e organização da Polícia Civil"
CADH = "Sistema interamericano"
DH_TG = "Teoria geral e incorporação de tratados"
AL_GER = [  # itens 21-50, comuns aos dois cargos
    *[(n, "ETI", "Ética no serviço público", a) for n, a in zip(range(21, 31), [
        "Objeto da ética", "Ética e regras morais", "Ética e legalidade no serviço público", "Ética, democracia e cidadania",
        "Ética e valores pessoais (Código de Ética do servidor de AL)", "Decoro e princípios morais do servidor",
        "Vedações ao servidor (Código de Ética)", "Serviço excepcional gratuito e conflito de interesses",
        "Comissão de Ética: decisões e sigilo", "Escolha entre opções legais e bem comum"])],
    *[(n, "DH", CADH, a) for n, a in zip(range(31, 36), [
        "Convenção Americana: finalidade da pena privativa de liberdade", "Convenção Americana: pena de morte",
        "Convenção Americana: direitos políticos", "Convenção Americana: liberdade pessoal do réu",
        "Convenção Americana: proibição da apologia ao ódio"])],
    (36, "DH", DH_TG, "Direitos humanos na CF: trabalho noturno do menor"),
    (37, "DH", DH_TG, "Universalidade dos direitos humanos"),
    (38, "DH", "Sistema global (ONU) e tratados", "Declaração Universal dos Direitos Humanos"),
    (39, "DH", DH_TG, "Mecanismos de garantia dos direitos humanos"),
    (40, "DH", DH_TG, "Conceito de direitos humanos"),
    (41, "DH", DH_TG, "Programa Nacional de Direitos Humanos"),
    (42, "DH", DH_TG, "Direitos fundamentais na CF de 1988 e tratados"),
    (43, "INF", "Redes e nuvem", "Tipos de rede (MAN)"),
    (44, "INF", "Redes e nuvem", "Meios de transmissão (cabo coaxial)"),
    (45, "INF", "Internet, navegadores e e-mail", "Pesquisa no Google"),
    (46, "INF", "Redes e nuvem", "Computação em nuvem"),
    (47, "INF", "Windows e Linux", "Windows 10: nomes de arquivos"),
    (48, "INF", "Windows e Linux", "Windows 10: criptografia de arquivo"),
    (49, "INF", "Segurança da informação", "Vírus e worms"),
    (50, "INF", "Segurança da informação", "Detecção heurística em antimalware"),
]
AL_AGT = [
    (51, "DC", DC_SEG, "Funções da polícia civil"), (52, "DA", DA_SERV, "Funções públicas e concurso"),
    (53, "DA", DA_POD, "Abuso de poder e invalidação"), (54, "DA", DA_POD, "Desvio de finalidade"),
    (55, "DA", DA_POD, "Convalidação de conduta abusiva"), (56, "DA", DA_POD, "Poder de polícia: discricionariedade"),
    (57, "DA", DA_POD, "Poder disciplinar"), (58, "DA", DA_LIC, "Dispensa de licitação"),
    (59, "DA", DA_LIC, "Divulgação de aviso de contratação"), (60, "DA", DA_LIC, "Publicidade e sigilo na licitação"),
    (61, "DA", DA_LIC, "Fiscalização de obra"), (62, "DA", DA_ORG, "Desconcentração administrativa"),
    (63, "DA", DA_ORG, "Empresa pública: finalidade"), (64, "DA", DA_RES, "Culpa concorrente da vítima"),
    (65, "DC", DC_DIR, "Liberdade de manifestação do pensamento"), (66, "DC", DC_DIR, "Inviolabilidade de domicílio"),
    (67, "DC", DC_DIR, "Garantias do investigado"), (68, "DC", DC_DIR, "Direito contra a autoincriminação"),
    (69, "DC", DC_DIR, "Prova ilícita"), (70, "DC", DC_NAC, "Opção pela nacionalidade brasileira"),
    (71, "DC", DC_DIR, "Comunicação da prisão"), (72, "DC", DC_ADM, "Greve de policiais civis"),
    (73, "DC", DC_SEG, "Finalidades da segurança pública"), (74, "DC", DC_SEG, "Competência da polícia federal e civil"),
    (75, "DC", DC_SEG, "Competência (caso hipotético com militar)"), (76, "DC", DC_SEG, "Defesa civil e preservação da ordem"),
    (77, "DP", DP_PES, "Homicídio qualificado"), (78, "DP", DP_PES, "Homicídio: conhecimento da idade da vítima"),
    (79, "DP", DP_PES, "Infanticídio: coautoria"), (80, "DP", DP_PES, "Ameaça"), (81, "DP", DP_PES, "Ameaça em violência doméstica: ação penal"),
    (82, "DP", DP_PES, "Induzimento ao suicídio"), (83, "DP", DP_PES, "Lesão corporal gravíssima"),
    (84, "DP", DP_ADM, "Peculato-desvio"), (85, "DP", DP_ADM, "Facilitação de descaminho"),
    (86, "DP", DP_ADM, "Conceito de funcionário público"), (87, "DP", DP_ADM, "Funcionário público de alto escalão"),
    (88, "DP", DP_PAT, "Furto mediante fraude"), (89, "DP", DP_PAT, "Subtração de veículo em perseguição"),
    (90, "DP", DP_PAT, "Furto de energia elétrica"), (91, "DP", DP_PAT, "Latrocínio"),
    (92, "LPE", "Lei Maria da Penha", "Ameaça em contexto doméstico: ação pública"), (93, "LPE", "Juizados Especiais", "Menor potencial ofensivo e termo circunstanciado"),
    (94, "LPE", "Juizados Especiais", "Contravenção e lesão sem materialidade"),
    (95, "DPP", DPP_IP, "Inquérito instaurado por auto de flagrante"), (96, "DPP", DPP_IP, "Inquérito em município sem comarca"),
    (97, "DPP", DPP_AP, "Maus antecedentes e não culpabilidade"), (98, "DPP", DPP_PRO, "Falsa identidade e autodefesa"),
    (99, "DPP", DPP_AP, "Denúncia sem exposição do fato"), (100, "DPP", DPP_AP, "Defensor nomeado e prosseguimento do processo"),
    (101, "DPP", DPP_PRO, "Condenação baseada no inquérito"), (102, "DPP", DPP_IP, "Inquérito em ação privada: requisição"),
    (103, "DPP", DPP_IP, "Inquérito em ação privada: equívoco"), (104, "DPP", DPP_IP, "Dispensa do inquérito"),
    (105, "DPP", DPP_IP, "Diligências requeridas pelo indiciado"), (106, "DPP", DPP_IP, "Lesão leve: representação e inquérito"),
]
AL_ESC = [
    (51, "DA", DA_LIC, "Contratação direta"), (52, "DA", DA_LIC, "Vinculação ao edital"), (53, "DA", DA_LIC, "Contratação de parente e princípios"),
    (54, "DA", DA_LIC, "Modalidade leilão"), (55, "DA", DA_ORG, "Sociedade de economia mista"),
    (56, "DA", DA_POD, "Poder de polícia"), (57, "DA", DA_POD, "Poder hierárquico: ordem ilegal"), (58, "DA", DA_POD, "Poder disciplinar"),
    (59, "DA", DA_CON, "Mandado de segurança contra sanção"), (60, "DA", DA_RES, "Responsabilidade do Estado"),
    (61, "DA", DA_RES, "Requisitos da responsabilidade civil"), (62, "DA", DA_SERV, "Cargo em comissão"),
    (63, "DA", DA_ATO, "Classificação dos atos"), (64, "DA", DA_ATO, "Presunção de legitimidade"),
    (65, "DC", DC_DIR, "Interceptação telefônica e reserva de jurisdição"), (66, "DC", DC_DIR, "Inviolabilidade de domicílio"),
    (67, "DC", DC_DIR, "Prova ilícita"), (68, "DC", DC_DIR, "Direito ao silêncio"), (69, "DC", DC_DIR, "Comunicação da prisão ao juiz"),
    (70, "DC", DC_REM, "Habeas corpus x mandado de segurança"), (71, "DC", DC_SOC, "Segurança como direito social"),
    (72, "DC", DC_NAC, "Perda da nacionalidade"), (73, "DC", DC_NAC, "Improbidade e direitos políticos"),
    (74, "DC", DC_SEG, "Direção das polícias civis"), (75, "DC", DC_SEG, "Competência da polícia civil"),
    (76, "DC", DC_ADM, "Remuneração por subsídio"),
    (77, "DP", DP_PES, "Qualificadora (tipificação)"), (78, "DP", DP_PES, "Lesão corporal em violência doméstica"),
    (79, "DP", DP_PES, "Maus-tratos"), (80, "DP", DP_PES, "Ameaça"), (81, "DP", DP_PES, "Consentimento para o aborto"),
    (82, "DP", DP_PES, "Calúnia"), (83, "DP", DP_PES, "Injúria e retratação"),
    (84, "DP", DP_PUN, "Indulto"), (85, "DP", DP_PUN, "Indulto e crimes comuns"),
    (86, "DP", DP_PAT, "Furto e insignificância"), (87, "DP", DP_PAT, "Furto qualificado (rompimento de obstáculo)"),
    (88, "DP", DP_PAT, "Estelionato contra idoso"), (89, "DP", DP_ADM, "Corrupção ativa"), (90, "DP", DP_ADM, "Corrupção ativa: flagrante"),
    (91, "DP", DP_PAT, "Extorsão"),
    (92, "LPE", "Juizados Especiais", "Menor potencial ofensivo"), (93, "DPP", DPP_PRI, "Prisão e pena abstrata"),
    (94, "DPP", DPP_PRI, "Flagrante forjado"), (95, "DPP", DPP_IP, "Sigilo e interesse público no inquérito"),
    (96, "DPP", DPP_PRI, "Relaxamento da prisão ilegal"), (97, "DPP", DPP_PRI, "Crime hediondo e prisão"),
    (98, "LPE", "Identificação criminal", "Identificação criminal"), (99, "DPP", DPP_PRO, "Confissão e direito ao silêncio"),
    (100, "DPP", DPP_PRO, "Busca domiciliar"), (101, "DPP", DPP_IP, "Prazo do inquérito"),
    (102, "DPP", DPP_LEI, "Lei processual nova mais benéfica"), (103, "DPP", DPP_LEI, "Interpretação da lei processual"),
    (104, "LPE", "Juizados Especiais", "Suspensão condicional do processo"), (105, "LPE", "Juizados Especiais", "Transação penal"),
    (106, "LPE", "Juizados Especiais", "Transação penal: pena restritiva e multa"),
]
AL_COM = [  # itens 107-120, iguais nos dois cargos
    *[(n, "LI", RJU, a) for n, a in zip(range(107, 112), [
        "Requisitos de ingresso no serviço público", "Adicionais de insalubridade e periculosidade",
        "Concessão e interrupção de férias/licenças", "Investidura regular em cargo", "Remoção de ofício"])],
    *[(n, "REG", "Constituição do Estado de Alagoas", a) for n, a in zip(range(112, 117), [
        "Finalidades do Estado", "Iniciativa de leis", "Criação de cargos por lei", "Atribuições indelegáveis do governador",
        "Subordinação dos municípios"])],
    *[(n, "LI", EST_PC, a) for n, a in zip(range(117, 121), [
        "Acumulação e exercício de outra atividade", "Precedência hierárquica na Polícia Civil",
        "Gratificação por serviço extraordinário", "Conselho Superior de Polícia"])],
]
for prova, lista in (("PCAL21_AGT", AL_GER + AL_AGT + AL_COM), ("PCAL21_ESC", AL_GER + AL_ESC + AL_COM)):
    for n, d, sub, ass in lista:
        one(prova, n, d, sub, ass)

# ======================= PC-MA 2018 (escrivão): item 6 =======================
MAPA["PCMA17_ESC"] = {6: ("LP", LP_RO, "Tipo de correspondência oficial (conduta na requisição de materiais)")}

# ---------- renomeação dos subtemas já detalhados do MA 2018 (INV e ESC) ----------
RENOMEAR = {
    ("LP", "Reescrita e correção de frases"): "Reescrita de frases e trechos",
    ("LP", "Pontuação"): "Pontuação e ortografia",
    ("LP", "Sintaxe e orações"): "Morfossintaxe",
    ("INF", "Windows e sistema operacional"): "Windows e Linux",
    ("INF", "Arquivos e extensões"): "Windows e Linux",
    ("INF", "Editores de texto (Word/Writer)"): "Editores de texto e planilhas",
    ("ADM", "Comportamento, motivação e liderança"): "Gestão de pessoas e cultura organizacional",
    ("DA", "Atos e processo administrativo"): DA_ATO,
    ("DA", "Princípios e serviços públicos"): DA_FON,
    ("DA", "Agentes públicos e regime disciplinar"): DA_SERV,
    ("DA", "Processo administrativo disciplinar"): DA_PROC,
    ("DC", "Direitos e garantias fundamentais e remédios"): DC_DIR,
    ("DC", "Segurança pública (art. 144) e defesa do Estado"): DC_SEG,
    ("DC", "Poderes, processo legislativo e controle"): DC_POD,
    ("DC", "Administração pública (arts. 37 a 41)"): DC_ADM,
    ("DC", "Teoria da Constituição"): DC_TEO,
    ("DC", "Princípios fundamentais e outros"): DC_TEO,
    ("DC", "Organização do Estado e competências"): DC_ORG,
    ("DP", "Iter criminis, tentativa e desistência"): DP_TEO,
    ("DP", "Culpabilidade e imputabilidade"): DP_CUL,
    ("DP", "Ilicitude e excludentes"): DP_CUL,
    ("DP", "Lei penal no tempo e no espaço"): DP_APL,
    ("DP", "Princípios penais"): DP_APL,
    ("DP", "Concurso de pessoas"): DP_CON,
    ("DP", "Concurso de crimes"): DP_CON,
    ("DP", "Erro de tipo e de proibição"): DP_TEO,
    ("DP", "Aplicação da pena"): DP_PUN,
    ("DP", "Extinção da punibilidade e prescrição"): DP_PUN,
    ("DP", "Crimes contra a Administração Pública e a Justiça"): DP_ADM,
    ("DPP", "Provas e busca e apreensão"): DPP_PRO,
    ("DPP", "Prisão preventiva, cautelares e liberdade provisória"): DPP_PRI,
    ("DPP", "Prisão em flagrante"): DPP_PRI,
    ("DPP", "Inquérito policial e investigação"): DPP_IP,
    ("DPP", "Lei processual no tempo"): DPP_LEI,
    ("LP", "Interpretação e gramática de textos"): LP_G,
    ("LI", "Estatuto da Polícia Civil de Alagoas"): "Estatuto e organização da Polícia Civil",
    ("LI", "Lei Orgânica da Polícia Civil"): "Estatuto e organização da Polícia Civil",
    ("LI", "Organização e atribuições"): "Estatuto e organização da Polícia Civil",
    ("LI", "Carreira, provimento e promoção"): "Estatuto e organização da Polícia Civil",
    ("LI", "Direitos, vantagens e afastamentos"): "Estatuto e organização da Polícia Civil",
    ("LPE", "Juizados Especiais (sursis e transação)"): "Juizados Especiais",
    ("LPE", "Maria da Penha e Juizados Especiais"): "Lei Maria da Penha",
    ("ARQ", "Gestão documental e ciclo vital"): "Arquivologia e acesso à informação",
    ("INF", "Redes, Windows, nuvem e segurança"): "Redes e nuvem",
}
# exceções por item no MA 2018 ESC (assunto específico)
EXC_MA_ESC = {
    21: ("DA", DA_SERV, None),
    22: ("DA", DA_FON, None),
    29: ("DA", DA_SP, None),
    35: ("DC", DC_FUN, None),
    37: ("DC", DC_REM, None),
}

EXC_MA_INV = {
    32: ("DC", DC_NAC, None),
    40: ("DP", DP_SEX, None),
    44: ("DP", DP_APL, None),
    49: ("DPP", DPP_AP, None),
    54: ("DPP", DPP_HC, None),
    55: ("DPP", "Procedimentos", None),
}

# ---------- erros de dado corrigidos ----------
GAB_FIX = {("PCPB21_AGT", 19): "A", ("PCPB21_AGT", 20): "D"}

OI_PROVAS = ["PCPB21_AGT", "PCRO22_AGT", "PCAL21_AGT", "PCPE16_AGT", "PCGO16_AGT", "PCMA17_INV",
             "PCPB21_ESC", "PCAL21_ESC", "PCPE16_ESC", "PCGO16_ESC", "PCMA17_ESC"]

PENDENTES_AUTORIZACAO = """(ver relatório)"""


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    campos = list(rows[0].keys())
    n_alt = 0
    for r in rows:
        p, n = r["prova_id"], int(r["numero"])
        if p not in OI_PROVAS:
            continue
        ant = (r["disciplina"], r["subtema"], r["assunto"], r["gabarito"])
        m = MAPA.get(p, {}).get(n)
        if m:
            r["disciplina"], r["subtema"], r["assunto"] = m
        else:
            k = (r["disciplina"], r["subtema"])
            if (p == "PCMA17_ESC" and n in EXC_MA_ESC) or (p == "PCMA17_INV" and n in EXC_MA_INV):
                d, s, _ = (EXC_MA_ESC if p == "PCMA17_ESC" else EXC_MA_INV)[n]
                r["disciplina"], r["subtema"] = d, s
            elif k in RENOMEAR and (p in ("PCMA17_INV", "PCMA17_ESC") or k[0] in ("LP", "LPE", "ARQ", "INF", "LI")):
                r["subtema"] = RENOMEAR[k]
        if r["assunto"] == "Prova aplicada":
            r["assunto"] = ant[1]          # sem leitura item a item: assunto = descrição do bloco
        if (p, n) in GAB_FIX:
            r["gabarito"] = GAB_FIX[(p, n)]
        if ant != (r["disciplina"], r["subtema"], r["assunto"], r["gabarito"]):
            n_alt += 1
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(rows)
    print("itens alterados:", n_alt)


if __name__ == "__main__":
    main()
