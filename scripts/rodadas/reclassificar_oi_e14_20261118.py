#!/usr/bin/env python3
"""Reclassificação das 11 provas Cebraspe da linha Oficial Investigador com o vocabulário fino (18/11/2026, autorizada
pelo usuário; pendência apontada ao fim da E9).

Problema: as provas Cebraspe da linha OI usavam subtemas largos ("Interpretação e gramática" para 99 de 122 questões de
Português) e nomes diferentes dos que a FGV usa para a mesma matéria ("Inquérito policial" × "Inquérito policial e
investigação"), o que escondia o que as bancas têm em comum no comparativo (seção 8).

O que faz (somente as provas PCGO16_*, PCPE16_*, PCMA17_*, PCAL21_*, PCPB21_*, PCRO22_AGT):
1. Harmoniza o subtema com o vocabulário que a FGV usa na linha OI (renomeações) e divide subtemas largos por questão
   (regras sobre o descritor `assunto` já gravado e leitura dos cadernos oficiais em provas/ para os itens genéricos:
   Língua Portuguesa, Raciocínio Lógico e Estatística de RO).
2. Aplica o critério de 18/11/2026 (CLAUDE.md, seção 7): a disciplina segue o conteúdo; prisão temporária (Lei 7.960)
   vai para LPE, como na E8. Cada mudança de disciplina fica em `obs`.
3. Troca o descritor `assunto` só onde era genérico ("Interpretação de texto e gramática"); nenhum enunciado é guardado.
4. Grava o mapa em e14_classificacao_20261118.csv, reescreve entrada/*.csv e readiciona cada prova com
   adicionar_caderno.py (mantém `partes`, `formato`, links e demais campos de provas.json).
Gabarito, situação e status das questões não mudam. Taxonomia: nenhum subtema novo; os que ficam sem uso saem (como na E8) e o nome antigo vira sinônimo do novo.

Uso: py -3 -X utf8 -I scripts/rodadas/reclassificar_oi_e14_20261118.py [--forcar]
"""
import csv
import json
import os
import re
import subprocess
import sys
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
P = os.path.join(RAIZ, "dados", "provas")
ENT = os.path.join(RAIZ, "entrada")
TAX = os.path.join(RAIZ, "config", "taxonomia.json")
MAPA = os.path.join(AQUI, "e14_classificacao_20261118.csv")
DATA = "18/11/2026"

ENTRADA = {"PCGO16_AGT": "pcgo16_agente", "PCGO16_ESC": "pcgo16_escrivao", "PCPE16_AGT": "pcpe16_agente", "PCPE16_ESC": "pcpe16_escrivao",
           "PCMA17_INV": "pcma17_investigador", "PCMA17_ESC": "pcma17_escrivao", "PCAL21_AGT": "pcal21_agente", "PCAL21_ESC": "pcal21_escrivao",
           "PCPB21_AGT": "pcpb21_agente", "PCPB21_ESC": "pcpb21_escrivao", "PCRO22_AGT": "pcro22_agente"}

# ---- 1. renomeações (disciplina, subtema antigo) -> subtema com o nome que a FGV usa para a mesma matéria
RENOMEAR = {
    ("LP", "Reescrita de frases e trechos"): "Reescrita e correção de frases",
    ("LP", "Pontuação e ortografia"): "Pontuação",
    ("LP", "Morfossintaxe"): "Sintaxe e orações",
    ("DPP", "Inquérito policial"): "Inquérito policial e investigação",
    ("DP", "Crimes contra a administração pública"): "Crimes contra a Administração Pública e a Justiça",
    ("DP", "Crimes contra a administração da Justiça"): "Crimes contra a Administração Pública e a Justiça",
    ("DP", "Crimes contra a fé pública"): "Crimes contra a fé e a saúde pública",
    ("INF", "Windows e Linux"): "Windows e sistema operacional",
    ("INF", "Modelos OSI/TCP-IP"): "Redes e protocolos",
    ("LPE", "Juizados Especiais"): "Juizados Especiais Criminais",
    ("LPE", "ECA"): "ECA – crimes",
    ("DC", "Direitos e garantias individuais"): "Direitos e garantias fundamentais e remédios",
    ("DC", "Remédios constitucionais"): "Direitos e garantias fundamentais e remédios",
    ("DC", "Direitos sociais"): "Direitos e garantias fundamentais e remédios",
    ("DC", "Segurança pública (art. 144)"): "Segurança pública (art. 144) e defesa do Estado",
    ("DC", "Poderes e processo legislativo"): "Poderes, processo legislativo e controle",
    ("DC", "Administração pública e servidores"): "Administração pública (arts. 37 a 41)",
    ("DC", "Organização do Estado"): "Organização do Estado e competências",
    ("DA", "Atos administrativos"): "Atos e processo administrativo",
    ("DA", "Processo administrativo"): "Atos e processo administrativo",
    ("DA", "Servidores públicos (regime jurídico)"): "Agentes públicos e regime disciplinar",
    ("DA", "Controle da administração"): "Controle da Administração",
    ("DA", "Fontes e princípios"): "Princípios e serviços públicos",
    ("DA", "Serviços públicos"): "Princípios e serviços públicos",
    ("ML", "Traumatologia forense"): "Traumatologia e balística",
}

# ---- divisão de subtemas largos: (disciplina, subtema antigo, regex no assunto, disciplina nova, subtema novo); vale a 1ª que casar
R = re.IGNORECASE
REGRAS = [
    # Processo Penal
    ("DPP", "Prisões e medidas cautelares", r"preventiva, temporária", "DPP", "Prisão preventiva, cautelares e liberdade provisória"),
    ("DPP", "Prisões e medidas cautelares", r"temporária", "LPE", "Prisão temporária"),          # critério da E8: conteúdo (Lei 7.960)
    ("DPP", "Prisões e medidas cautelares", r"flagrante", "DPP", "Prisão em flagrante"),
    ("DPP", "Prisões e medidas cautelares", r".", "DPP", "Prisão preventiva, cautelares e liberdade provisória"),
    ("DPP", "Provas", r"Inovações da Lei 13\.964", "DPP", "Cadeia de custódia"),
    ("DPP", "Provas", r".", "DPP", "Provas e busca e apreensão"),
    ("DPP", "Inquérito policial", r"Controle externo", "DPP", "Controle externo da atividade policial"),
    ("DPP", "Lei processual e princípios", r"mais benéfica", "DPP", "Lei processual no tempo"),
    ("DPP", "Ação penal", r"Maus antecedentes", "DPP", "Princípios processuais"),
    ("DPP", "Ação penal", r"Denúncia sem", "DPP", "Denúncia"),
    ("DPP", "Ação penal", r"Defensor nomeado", "DPP", "Procedimentos"),
    # Direito Penal
    ("DP", "Ilicitude e culpabilidade", r"Legítima defesa|Excludentes|Uso de força", "DP", "Ilicitude e excludentes"),
    ("DP", "Ilicitude e culpabilidade", r"Tipicidade", "DP", "Teoria do crime"),
    ("DP", "Ilicitude e culpabilidade", r".", "DP", "Culpabilidade e imputabilidade"),
    ("DP", "Aplicação da lei penal", r"legalidade|Princípios", "DP", "Princípios penais"),
    ("DP", "Aplicação da lei penal", r"Conflito aparente", "DP", "Concurso aparente de normas"),
    ("DP", "Aplicação da lei penal", r".", "DP", "Lei penal no tempo e no espaço"),
    ("DP", "Teoria do crime", r"tentativa|Desistência|Consumação", "DP", "Iter criminis, tentativa e desistência"),
    ("DP", "Concurso de crimes e de pessoas", r"vários proprietários", "DP", "Concurso de crimes"),
    ("DP", "Concurso de crimes e de pessoas", r".", "DP", "Concurso de pessoas"),
    ("DP", "Punibilidade e penas", r"Indulto", "DP", "Extinção da punibilidade e prescrição"),
    ("DP", "Punibilidade e penas", r"Penas", "DP", "Aplicação da pena"),
    # Informática
    ("INF", "Editores de texto e planilhas", r"Excel|célula", "INF", "Planilhas (Excel/Calc)"),
    ("INF", "Editores de texto e planilhas", r"Word|Writer|Metadados", "INF", "Editores de texto (Word/Writer)"),
    ("INF", "Redes e nuvem", r"DMZ|Tipos de rede|Meios de transmissão|Intranet", "INF", "Redes e protocolos"),
    ("INF", "Banco de dados, big data e programação", r"Python|Compilador|API|programação", "INF", "Programação"),
    ("INF", "Banco de dados, big data e programação", r".", "INF", "Banco de dados, IA e software"),
    # Leis especiais
    ("LPE", "Outras leis especiais", r"Idoso", "LPE", "Estatuto do Idoso"),
    # Constitucional
    ("DC", "Princípios fundamentais e teoria da Constituição", r"Poder constituinte|Eficácia|Aplicabilidade", "DC", "Teoria da Constituição"),
    ("DC", "Princípios fundamentais e teoria da Constituição", r".", "DC", "Princípios fundamentais e outros"),
    ("DC", "Nacionalidade e direitos políticos", r"nacionalidade", "DC", "Nacionalidade"),
    ("DC", "Nacionalidade e direitos políticos", r".", "DC", "Direitos políticos e partidos"),
    # Administrativo
    ("DA", "Licitações e contratos", r"14\.133", "DA", "Licitações (Lei 14.133/2021)"),
]

# ---- itens decididos um a um (leitura do caderno): (prova, nº) -> (disciplina, subtema, assunto novo ou None para manter)
INT, SEM, COE, REE, TIP, MOR, SIN, ARG, VER, PRO, REG_, CON, PON, GRA = (
    "Interpretação e compreensão de texto", "Semântica, vocabulário e figuras", "Coesão, coerência e conectores",
    "Reescrita e correção de frases", "Tipologia e gêneros textuais", "Morfologia e ortografia", "Sintaxe e orações",
    "Argumentação", "Verbos e vozes verbais", "Pronomes", "Regência e crase", "Concordância", "Pontuação", "Gramática – outros")
LP = {
    ("PCPB21_AGT",): {1: (INT, "Ideia central: polícia comunitária"), 2: (TIP, "Tipologia textual predominante"),
                      3: (INT, "Conceito de polícia comunitária no texto"), 4: (REG_, "Crase: uso facultativo"),
                      5: (REE, "Substituição de gerúndio mantendo o sentido"), 6: (PON, "Supressão de vírgula")},
    ("PCRO22_AGT",): {1: (INT, "Posição do autor"), 2: (COE, "Função do termo \"ainda\" na argumentação"), 3: (INT, "Sentido de trecho do texto"),
                      4: (VER, "Tempo e modo de formas verbais"), 5: (COE, "Relações coesivas"), 6: (TIP, "Gênero textual pela linguagem"),
                      7: (SEM, "Sinônimo de vocábulo"), 8: (REE, "Substituição de vocábulos e correção"),
                      9: (INT, "Interdependência entre tempo social e físico"), 10: (INT, "Julgamento de sentidos do texto"),
                      11: (REE, "Substituição de termo e correção gramatical"), 12: (REE, "Proposta de reescrita de trecho"),
                      13: (COE, "Conector \"porquanto\""), 14: (PON, "Emprego de aspas e travessões"),
                      15: (REE, "Reescrita de trecho com \"a despeito de\"")},
    ("PCPE16_AGT", "PCPE16_ESC"): {1: (INT, "Informações do texto sobre crime"), 2: (REE, "Reescritura mantendo correção e sentido"),
                                   3: (PON, "Vírgula de aposto explicativo"), 4: (SIN, "Oração subordinada completiva nominal"),
                                   5: (INT, "Pacto pela Vida: razão do êxito"), 6: (SIN, "Partícula \"se\" como índice de indeterminação"),
                                   7: (COE, "Locução \"não só... como também\""), 8: (MOR, "Classificação morfossintática de advérbio")},
    ("PCGO16_AGT", "PCGO16_ESC"): {1: (INT, "Poder de polícia no texto"), 2: (GRA, "Aspectos linguísticos do texto (vírgula)"),
                                   3: (COE, "Coesão e tempos verbais"), 4: (GRA, "Termos, ideias e ortografia"),
                                   5: (REE, "Reescrita de trecho sobre educação e criminalidade"), 6: (SEM, "Sentido de \"aversão\""),
                                   7: (SIN, "Função da oração introduzida por \"que\""), 8: (REE, "Reescrita de período com \"acredita-se\"")},
    ("PCPB21_ESC",): {1: (INT, "Ideias do texto sobre a linguagem"), 2: (COE, "Substituição da conjunção \"como\""),
                      3: (SIN, "Classificação da partícula \"se\""), 4: (TIP, "Tipologia textual predominante"),
                      5: (INT, "Ideias do texto sobre o herói"), 6: (SEM, "Significado de advérbio de intensidade")},
    ("PCAL21_AGT", "PCAL21_ESC"): {1: (PON, "Vírgula após adjunto adverbial"), 2: (TIP, "Tipologia dissertativo-expositiva"),
                                   3: (INT, "Consenso e prevenção no policiamento"), 4: (REE, "Reescrita de período"),
                                   5: (REE, "Substituição de trecho do texto"), 6: (VER, "Troca de forma verbal e sentido"),
                                   7: (INT, "Efetivo do programa Ronda no Bairro"), 8: (INT, "Resultados do programa"),
                                   9: (SEM, "Escolha lexical e realce de característica"), 10: (SIN, "Função sintática de trechos do primeiro parágrafo"),
                                   11: (REE, "Inserção de vocábulo e coerência"), 12: (PON, "Vírgula e alteração de sentido"),
                                   13: (REE, "Substituição por oração com \"para que\""), 14: (INT, "Folclore: caráter histórico"),
                                   15: (ARG, "Recurso argumentativo: citação de autor"), 16: (SIN, "Função do termo \"sem motivo\""),
                                   17: (CON, "Substituição de \"há\" por \"existe\""), 18: (PON, "Supressão de vírgula e sentidos"),
                                   19: (PRO, "Referente do pronome \"o\""), 20: (SIN, "Função da oração com \"chegar\"")},
}
OVERRIDES = {}
for provas, itens in LP.items():
    for pid in provas:
        for n, (sub, assunto) in itens.items():
            OVERRIDES[(pid, n)] = ("LP", sub, assunto)

LI_ORG, LI_CAR, LI_DIR, LI_DIS = "Organização e atribuições", "Carreira, provimento e promoção", "Direitos, vantagens e afastamentos", "Regime disciplinar"
for (pid, n), sub in {
    ("PCMA17_INV", 27): LI_ORG, ("PCMA17_INV", 28): LI_DIR, ("PCMA17_INV", 29): LI_DIR, ("PCMA17_ESC", 25): LI_DIS,
    ("PCMA17_ESC", 26): LI_DIS, ("PCMA17_ESC", 27): LI_CAR, ("PCPE16_AGT", 36): LI_DIR,
    **{(g, n): s for g in ("PCGO16_AGT", "PCGO16_ESC") for n, s in {45: LI_ORG, 46: LI_ORG, 47: LI_ORG, 48: LI_CAR, 49: LI_DIS, 50: LI_CAR}.items()},
    **{(a, n): s for a in ("PCAL21_AGT", "PCAL21_ESC") for n, s in {107: LI_CAR, 108: LI_DIR, 109: LI_DIR, 110: LI_CAR, 111: LI_CAR,
                                                                       117: LI_DIS, 118: LI_ORG, 119: LI_DIR, 120: LI_ORG}.items()},
}.items():
    OVERRIDES[(pid, n)] = ("LI", sub, None)

C_NORM, C_BAL, C_ESC, C_DRE = "Normas e conceitos contábeis", "Balanço patrimonial e patrimônio", "Escrituração e regime de competência", "DRE e DFC"
for n, sub in {69: C_NORM, 70: C_NORM, 71: C_BAL, 72: C_ESC, 73: C_ESC, 74: C_ESC, 75: C_ESC, 76: C_ESC, 77: C_BAL, 78: C_DRE, 79: C_DRE, 80: C_NORM}.items():
    OVERRIDES[("PCPB21_AGT", n)] = ("CONT", sub, None)
for n, sub in {56: C_NORM, 57: C_BAL, 58: C_ESC, 59: C_ESC, 60: C_ESC, 61: C_ESC, 62: C_ESC, 63: C_NORM, 64: C_DRE}.items():
    OVERRIDES[("PCRO22_AGT", n)] = ("CONT", sub, None)

A_FUN, A_COM, A_EST, A_GES, A_GER = ("Funções e teoria da administração", "Comportamento, motivação e liderança", "Estrutura e organização",
                                     "Gestão de pessoas e cultura organizacional", "Administração pública gerencial")
for pid, n, sub in [("PCMA17_INV", 6, A_FUN), ("PCMA17_ESC", 9, A_FUN), ("PCMA17_INV", 7, A_COM), ("PCMA17_ESC", 10, A_COM),
                    ("PCRO22_AGT", 46, A_FUN), ("PCRO22_AGT", 47, A_GER), ("PCRO22_AGT", 48, A_FUN), ("PCRO22_AGT", 49, A_FUN),
                    ("PCRO22_AGT", 50, A_EST), ("PCRO22_AGT", 51, A_GES), ("PCRO22_AGT", 52, A_GES), ("PCRO22_AGT", 53, A_GES)]:
    OVERRIDES[(pid, n)] = ("ADM", sub, None)

R_LOG, R_COM, R_PRO, R_SEQ, R_PRP = ("Lógica proposicional e argumentação", "Análise combinatória e conjuntos", "Probabilidade",
                                     "Sequências e padrões", "Razão e proporção")
for pid, n, sub, ass in [("PCPB21_AGT", 9, R_PRO, None), ("PCPB21_AGT", 10, R_PRO, None), ("PCPB21_ESC", 9, R_PRP, None),
                         ("PCRO22_AGT", 16, R_COM, "Relação entre conjuntos"), ("PCRO22_AGT", 17, R_LOG, "Proposição que pode ser falsa"),
                         ("PCRO22_AGT", 18, R_LOG, "Negação de proposição"), ("PCRO22_AGT", 19, R_PRO, "Probabilidade de acerto aleatório"),
                         ("PCRO22_AGT", 20, R_SEQ, "Padrão de vendas por dia (progressão)")]:
    OVERRIDES[(pid, n)] = ("RLM", sub, ass)

for pid, n, sub, ass in [("PCPB21_AGT", 12, "Amostragem", None), ("PCPB21_AGT", 13, "Regressão e correlação", None), ("PCPB21_AGT", 14, "Inferência estatística", None),
                         ("PCRO22_AGT", 31, "Medidas de posição", "Moda em amostra"), ("PCRO22_AGT", 32, "Inferência estatística", "Variância do estimador de proporção"),
                         ("PCRO22_AGT", 33, "Medidas de posição", "Média e mediana em distribuição"), ("PCRO22_AGT", 34, "Probabilidade", None),
                         ("PCRO22_AGT", 35, "Amostragem", None), ("PCPB21_ESC", 12, "Probabilidade", None), ("PCPB21_ESC", 13, "Inferência estatística", None),
                         ("PCPB21_ESC", 14, "Amostragem", None)]:
    OVERRIDES[(pid, n)] = ("EST", sub, ass)

A_GES_, A_LEG = "Gestão documental e ciclo vital", "Legislação e preservação"
for n, sub in {67: A_GES_, 68: A_LEG, 69: A_GES_, 70: A_GES_, 71: A_GES_, 72: A_LEG, 73: A_LEG, 74: A_GES_, 75: A_GES_, 76: A_GES_, 77: A_LEG, 78: A_LEG,
               79: A_GES_, 80: A_LEG}.items():
    OVERRIDES[("PCPB21_ESC", n)] = ("ARQ", sub, None)
OVERRIDES[("PCMA17_ESC", 12)] = ("ARQ", A_GES_, None)


# ---- correções da releitura completa dos cadernos (todas as 880 questões conferidas item a item, 18/11/2026) ----
# (prova, nº) -> (disciplina, subtema, assunto). Valem sobre as regras acima.
CORRECOES = {
    ("PCMA17_ESC", 49): ("LPE", "Interceptação telefônica", "Interceptação telefônica como meio de prova (caso)"),
    ("PCMA17_ESC", 38): ("DP", "Interpretação do Código Penal", "Interpretação analógica (qualificadoras do homicídio)"),
    ("PCPB21_AGT", 24): ("DP", "Crimes contra a família", "Subtração de incapazes: perdão judicial"),
    ("PCPE16_AGT", 42): ("DP", "Lei penal no tempo e no espaço", "Lugar do crime (estelionato)"),
    ("PCPE16_ESC", 49): ("LPE", "Crimes ambientais", "Penas restritivas de direitos nos crimes ambientais"),
    ("PCMA17_ESC", 44): ("DP", "Crimes contra a Administração Pública e a Justiça", "Favorecimento real e isenção de pena por parentesco"),
    ("PCMA17_INV", 37): ("DC", "Poderes, processo legislativo e controle", "Súmula vinculante: reclamação (algemas)"),
    ("PCPB21_ESC", 47): ("LPE", "Crimes ambientais", "Caça ilegal e estado de necessidade (Lei 9.605)"),
    ("PCMA17_INV", 30): ("DC", "Direitos e garantias fundamentais e remédios", "Direitos sociais"),
    ("PCRO22_AGT", 82): ("DC", "Direitos e garantias fundamentais e remédios", "Gratuidade de habeas corpus e habeas data"),
    ("PCPB21_ESC", 18): ("DA", "Organização administrativa", "Sociedade de economia mista: natureza e contratação de pessoal"),
    ("PCRO22_AGT", 88): ("DA", "Princípios e serviços públicos", "Princípio da indisponibilidade dos bens públicos"),
    ("PCRO22_AGT", 86): ("LI", "Direitos, vantagens e afastamentos", "Estatuto da PC-RO: servidor preso (garantias)"),
    ("PCRO22_AGT", 87): ("LI", "Carreira, provimento e promoção", "Provimento originário de cargo (RJU de RO)"),
    ("PCMA17_INV", 1): ("LP", "Gramática – outros", "Aspectos gramaticais do texto (concordância e vírgulas)"),
    ("PCMA17_ESC", 1): ("LP", "Gramática – outros", "Aspectos gramaticais do texto (concordância e vírgulas)"),
    ("PCMA17_INV", 5): ("LP", "Coesão, coerência e conectores", "Conector \"já que\" e substituição"),
    ("PCMA17_ESC", 5): ("LP", "Coesão, coerência e conectores", "Conector \"já que\" e substituição"),
}
for g in ("PCGO16_AGT", "PCGO16_ESC"):  # GO 2016: itens 16 a 20 de Informática estavam com subtemas trocados; 22, 23 e 41 não são "crimes"
    CORRECOES[(g, 16)] = ("INF", "Editores de texto e planilhas", "Inserção de seções em textos e planilhas")
    CORRECOES[(g, 17)] = ("INF", "Segurança da informação", "Backup da pasta Meus Documentos (Windows 10)")
    CORRECOES[(g, 18)] = ("INF", "Segurança da informação", "Mecanismos de proteção do ambiente computacional")
    CORRECOES[(g, 19)] = ("INF", "Segurança da informação", "Cavalo de Troia (trojan)")
    CORRECOES[(g, 20)] = ("INF", "Segurança da informação", "Procedimentos de becape")
    CORRECOES[(g, 22)] = ("LPE", "ECA", "ECA: medidas para ato infracional")
    CORRECOES[(g, 23)] = ("LPE", "ECA", "ECA: viagem de criança e adolescente")
    CORRECOES[(g, 41)] = ("LPE", "Juizados Especiais", "Juizado Especial Cível Federal: competência")
OVERRIDES.update(CORRECOES)

# subtemas que a 1ª passada tirou da taxonomia por falta de uso e que a releitura mostrou serem necessários
RESTAURAR = {("LPE", "ECA"): "ECA fora do campo penal (medidas socioeducativas, viagem de menores)",
             ("LPE", "Juizados Especiais"): "Juizados Especiais cíveis (a releitura achou item cível, não criminal)"}


def ler(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def reclassificar(q):
    """Devolve (disciplina, subtema, assunto) novos de uma linha de questoes.csv."""
    k = (q["prova_id"], int(q["numero"]))
    if k in OVERRIDES:
        d, s, a = OVERRIDES[k]
        return d, s, a or q["assunto"]
    for d, s, rx, dn, sn in REGRAS:
        if q["disciplina"] == d and q["subtema"] == s and re.search(rx, q["assunto"], R):
            return dn, sn, q["assunto"]
    s = RENOMEAR.get((q["disciplina"], q["subtema"]), q["subtema"])
    return q["disciplina"], s, q["assunto"]


def restaurar_subtemas():
    """Recria subtemas da taxonomia que a limpeza tirou mas que a releitura voltou a usar (e tira o nome de sinônimos)."""
    with open(TAX, encoding="utf-8") as f:
        raiz = json.load(f)
    tax = raiz["disciplinas"]
    mudou = False
    for (d, sub), motivo in RESTAURAR.items():
        for outro in tax[d]["assuntos"].values():
            if sub in outro.get("sinonimos", []):
                outro["sinonimos"].remove(sub)
                mudou = True
        if sub not in tax[d]["assuntos"]:
            tax[d]["assuntos"][sub] = {"sinonimos": [], "origem": ["Cebraspe"], "decisao": f"E14 ({DATA}): restaurado na releitura completa: {motivo}"}
            mudou = True
    if mudou:
        with open(TAX, "w", encoding="utf-8", newline="\n") as f:
            json.dump(raiz, f, ensure_ascii=False, indent=1)


def limpar_taxonomia():
    """Remove da taxonomia os subtemas que ficaram sem nenhuma questão (como na E8); o nome antigo vira sinônimo do novo
    quando a mudança foi só de nome (RENOMEAR)."""
    with open(TAX, encoding="utf-8") as f:
        raiz = json.load(f)
    tax = raiz["disciplinas"]
    usados = {(q["disciplina"], q["subtema"]) for q in ler(os.path.join(P, "questoes.csv"))}
    removidos = []
    for d, v in tax.items():
        for sub in list(v["assuntos"]):
            if (d, sub) in usados:
                continue
            novo = RENOMEAR.get((d, sub))
            if novo and novo in v["assuntos"]:
                sin = v["assuntos"][novo].setdefault("sinonimos", [])
                if sub not in sin:
                    sin.append(sub)
                v["assuntos"][novo]["decisao"] = (v["assuntos"][novo].get("decisao", "") + f" E14 ({DATA}): nome antigo '{sub}' da linha OI Cebraspe virou sinônimo.").strip()
            removidos.append(f"{d}/{sub}" + (f" → {novo}" if novo else ""))
            del v["assuntos"][sub]
    if removidos:
        with open(TAX, "w", encoding="utf-8", newline="\n") as f:
            json.dump(raiz, f, ensure_ascii=False, indent=1)
    return removidos


def main():
    base = ler(os.path.join(P, "questoes.csv"))
    alvo = [q for q in base if q["prova_id"] in ENTRADA]
    novo = {(q["prova_id"], int(q["numero"])): reclassificar(q) for q in alvo}
    ja = all((q["disciplina"], q["subtema"], q["assunto"]) == novo[(q["prova_id"], int(q["numero"]))] for q in alvo)
    if ja and "--forcar" not in sys.argv:
        print("Base já reclassificada pela E14; nada a fazer (use --forcar para refazer).")
        restaurar_subtemas()
        rem = limpar_taxonomia()
        print(f"Subtemas removidos da taxonomia: {len(rem)}")
        return
    restaurar_subtemas()
    with open(TAX, encoding="utf-8") as f:
        tax = json.load(f)["disciplinas"]
    ruins = sorted({(d, s) for d, s, _ in novo.values() if d not in tax or s not in tax[d]["assuntos"]})
    if ruins:
        sys.exit(f"ERRO: subtemas fora da taxonomia: {ruins}")
    for (pid, n), (d, s, a) in novo.items():
        if len(a) > 80:
            sys.exit(f"ERRO: assunto longo demais em {pid} {n}")

    antes = Counter(q["disciplina"] for q in alvo)
    depois = Counter(d for d, _, _ in novo.values())
    muda_disc = [(pid, n, q["disciplina"], novo[(pid, n)][0], novo[(pid, n)][1]) for q in alvo
                 for pid, n in [(q["prova_id"], int(q["numero"]))] if novo[(pid, n)][0] != q["disciplina"]]
    # mapa
    with open(MAPA, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["prova_id", "numero", "disciplina", "subtema", "assunto"])
        for q in alvo:
            k = (q["prova_id"], int(q["numero"]))
            w.writerow([k[0], k[1], *novo[k]])
    # entrada/: um CSV por prova, a partir da base já reclassificada
    por_prova = {}
    for q in alvo:
        k = (q["prova_id"], int(q["numero"]))
        d, s, a = novo[k]
        obs = q["obs"]
        if d != q["disciplina"]:
            obs = (obs + "; " if obs else "") + f"E14 {DATA}: disciplina era {q['disciplina']}"
        por_prova.setdefault(q["prova_id"], []).append({"numero": q["numero"], "disciplina": d, "subtema": s, "assunto": a, "gabarito": q["gabarito"],
                                                         "gabarito_situacao": q["gabarito_situacao"], "status": q["status"], "obs": obs})
    for pid, linhas in por_prova.items():
        with open(os.path.join(ENT, ENTRADA[pid] + ".csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["numero", "disciplina", "subtema", "assunto", "gabarito", "gabarito_situacao", "status", "obs"])
            w.writeheader()
            w.writerows(linhas)
    # readiciona cada prova (preserva campos de provas.json)
    with open(os.path.join(P, "provas.json"), encoding="utf-8") as f:
        provas = {p["id"]: p for p in json.load(f)}
    for pid, nome in ENTRADA.items():
        p = provas[pid]
        cmd = [sys.executable, "-X", "utf8", "-I", os.path.join(RAIZ, "scripts", "adicionar_caderno.py"), os.path.join(ENT, nome + ".csv"),
               "--prova-id", pid, "--banca", p["banca"], "--uf", p["uf"], "--ano", str(p["ano"]), "--cargo", p["cargo"],
               "--grupo-cargo", p["grupo_cargo"], "--nome", p["nome"], "--total", str(p["n_questoes"]),
               "--gabarito-situacao", p["gabarito_situacao"], "--fonte-oficial", "sim" if p["fonte_oficial"] else "nao", "--sem-painel"]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    # registro em provas.json
    pj = os.path.join(P, "provas.json")
    with open(pj, encoding="utf-8") as f:
        lista = json.load(f)
    for p in lista:
        if p["id"] in ENTRADA:
            p["classificacao_vocabulario"] = f"vocabulário fino da linha OI (E14, {DATA}): subtemas harmonizados com a FGV; gabarito inalterado"
    with open(pj, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)

    n_ren = sum(1 for q in alvo if novo[(q["prova_id"], int(q["numero"]))][1] != q["subtema"])
    print(f"Questões reclassificadas: {len(alvo)} · com subtema novo: {n_ren} · com assunto novo: "
          f"{sum(1 for q in alvo if novo[(q['prova_id'], int(q['numero']))][2] != q['assunto'])}")
    print("Disciplinas (antes → depois):", {d: f"{antes[d]}→{depois[d]}" for d in sorted(set(antes) | set(depois)) if antes[d] != depois[d]} or "sem mudança")
    print(f"Mudanças de disciplina ({len(muda_disc)}):")
    for m in muda_disc:
        print("  ", *m)
    rem = limpar_taxonomia()
    print(f"Subtemas removidos da taxonomia por falta de uso ({len(rem)}):")
    for r in rem:
        print("  ", r)


if __name__ == "__main__":
    main()
