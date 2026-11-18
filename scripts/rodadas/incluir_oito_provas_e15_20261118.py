#!/usr/bin/env python3
"""Inclusão das 8 provas Cebraspe que estavam fora da base (pendência 14.5; autorizada pelo usuário em 18/11/2026).

Provas: Delegado (PC-SE 2018, PC-MA 2017/18, PJC-MT 2017) e linha OI (PC-DF 2019 escrivão, PC-DF 2020 agente,
PC-SE 2021 agente e escrivão, PC-RO 2022 escrivão); 870 itens. Cadernos e gabaritos definitivos oficiais em
cdn.cebraspe.org.br (baixados para provas/, fora do git); classificação item a item feita lendo os cadernos
(mapa em e15_classificacao_20261118.csv; nenhum enunciado é guardado).

O que faz:
1. baixa os PDFs (só do domínio oficial) para provas/cebraspe/<grupo>/<ano da prova>/<prova>/;
2. lê o gabarito definitivo de cada parte (X = item anulado) e confere a contagem;
3. cria entrada/<prova>.csv e adiciona cada prova com adicionar_caderno.py (esquema 9.1);
4. registra partes[], anos e fontes em provas.json;
5. taxonomia: disciplina nova ING (Língua Inglesa; só histórico, sem presença em 2025–26) e 4 subtemas regionais novos
   (REG: história/geografia de MT, SE e DF; Constituição do Estado de MT); dados/disciplinas.json ganha ING.
Idempotente (recusa rodar de novo se as provas já estão na base; --forcar refaz).

Uso: py -3 -X utf8 -I scripts/rodadas/incluir_oito_provas_e15_20261118.py [--forcar]
"""
import csv
import json
import os
import re
import subprocess
import sys
import urllib.request
import warnings
from collections import Counter

warnings.filterwarnings("ignore")
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
import biblioteca as bib  # noqa: E402

P = os.path.join(RAIZ, "dados", "provas")
ENT = os.path.join(RAIZ, "entrada")
MAPA = os.path.join(AQUI, "e15_classificacao_20261118.csv")
CDN = "https://cdn.cebraspe.org.br/concursos/"
DATA = "18/11/2026"

# (nome da parte, arquivo do caderno, arquivo do gabarito, primeiro item, último item)
PROVAS = [
    {"id": "PCSE18_DEL", "nome": "PC-SE – Delegado de Polícia (2018)", "uf": "SE", "ano_prova": 2018, "ano_edital": 2018, "cargo": "Delegado",
     "grupo": "delegado", "pasta": "PC_SE_18_DELEGADO", "entrada": "pcse18_delegado",
     "partes": [("Conhecimentos gerais", "CONHECIMENTOS_GERAIS_MATRIZ.PDF", "GAB_DEFINITIVO_MATRIZ_414_PCSE_CG1.PDF", 1, 30),
                ("Conhecimentos específicos", "CONHECIMENTOS_ESPECFICOS_MATRIZ.PDF", "GAB_DEFINITIVO_MATRIZ_414_PCSE_001_00.PDF", 31, 150)],
     "fonte_ano": "cabeçalho do caderno (Aplicação: 2018) e página PC_SE_18_DELEGADO"},
    {"id": "PCMA17_DEL", "nome": "PC-MA – Delegado de Polícia Civil (edital 2017, prova 28/01/2018)", "uf": "MA", "ano_prova": 2018, "ano_edital": 2017,
     "cargo": "Delegado", "grupo": "delegado", "pasta": "PC_MA_17_DELEGADO", "entrada": "pcma17_delegado",
     "partes": [("Caderno único", "372_PCMADELEGADO_001_01.PDF", "GAB_DEFINITIVO_372_PCMADELEGADO_001_01.PDF", 1, 100)],
     "fonte_ano": "gabarito definitivo (Aplicação: 28/1/2018)"},
    {"id": "PJCMT17_DEL", "nome": "PJC-MT – Delegado de Polícia (2017)", "uf": "MT", "ano_prova": 2017, "ano_edital": 2017, "cargo": "Delegado",
     "grupo": "delegado", "pasta": "PJC_MT_17_DELEGADO", "entrada": "pjcmt17_delegado",
     "partes": [("Conhecimentos gerais", "320_PJCMT_CG1_01.pdf", "Gab_Definitivo_320_PJCMT_CG1_01.pdf", 1, 30),
                ("Conhecimentos específicos", "320_PJCMT_001_01.pdf", "Gab_Definitivo_320_PJCMT_001_01.pdf", 31, 80)],
     "fonte_ano": "gabarito definitivo (Aplicação: 8/10/2017)"},
    {"id": "PCDF19_ESC", "nome": "PC-DF – Escrivão de Polícia (edital 2019, prova 2021)", "uf": "DF", "ano_prova": 2021, "ano_edital": 2019,
     "cargo": "Escrivão de Polícia", "grupo": "escrivao", "pasta": "PC_DF_19_ESCRIVAO", "entrada": "pcdf19_escrivao",
     "partes": [("Conhecimentos básicos", "MATRIZ_519_PCDF_001_00_BONECA_COMJUSTIFICATIVA.PDF", "GAB_DEFINITIVO_MATRIZ_519_PCDF_CB1_00.PDF", 1, 50),
                ("Conhecimentos específicos", "MATRIZ_519_PCDF_001_00_BONECA_COMJUSTIFICATIVA.PDF", "GAB_DEFINITIVO_MATRIZ_519_PCDF_001_00.PDF", 51, 120)],
     "fonte_ano": "capa do caderno (Aplicação: 2021) e edital nº 1 de 03/12/2019 (cabeçalho do gabarito)"},
    {"id": "PCDF20_AGT", "nome": "PC-DF – Agente de Polícia (edital 2020, prova 2021)", "uf": "DF", "ano_prova": 2021, "ano_edital": 2020,
     "cargo": "Agente de Polícia", "grupo": "investigador_agente", "pasta": "PC_DF_20_AGENTE", "entrada": "pcdf20_agente",
     "partes": [("Conhecimentos básicos", "PCDF_AGENTE_CB1_COMJUSTIFICATIVA.PDF", "GAB_DEFINITIVO_MATRIZ_550_PCDF_AGENTE_CB1_00.PDF", 1, 50),
                ("Conhecimentos específicos", "PCDF_AGENTE_001_COMJUSTIFICATIVA.PDF", "GAB_DEFINITIVO_MATRIZ_550_PCDF_AGENTE_001_00.PDF", 51, 120)],
     "fonte_ano": "capa do caderno (Aplicação: 2021); ano do edital pelo nome da página PC_DF_20_AGENTE (não verificado no edital)"},
    {"id": "PCSE21_AGT", "nome": "PC-SE – Agente de Polícia Judiciária (2021)", "uf": "SE", "ano_prova": 2021, "ano_edital": 2021,
     "cargo": "Agente de Polícia Judiciária", "grupo": "investigador_agente", "pasta": "PC_SE_21", "entrada": "pcse21_agente",
     "partes": [("Conhecimentos gerais", "605_PCSE_CG1_01.PDF", "GAB_DEFINITIVO_605_PCSE_CG1_01.PDF", 1, 30),
                ("Conhecimentos específicos", "605_PCSE_001_01.PDF", "GAB_DEFINITIVO_605_PCSE_001_01.PDF", 31, 100)],
     "fonte_ano": "caderno (Edital: 2021); aplicação em 19/09/2021 segundo imprensa (fonte_oficial = não)"},
    {"id": "PCSE21_ESC", "nome": "PC-SE – Escrivão de Polícia (2021)", "uf": "SE", "ano_prova": 2021, "ano_edital": 2021,
     "cargo": "Escrivão de Polícia", "grupo": "escrivao", "pasta": "PC_SE_21", "entrada": "pcse21_escrivao",
     "partes": [("Conhecimentos gerais", "605_PCSE_CG1_01.PDF", "GAB_DEFINITIVO_605_PCSE_CG1_01.PDF", 1, 30),
                ("Conhecimentos específicos", "605_PCSE_002_01.PDF", "GAB_DEFINITIVO_605_PCSE_002_01.PDF", 31, 100)],
     "fonte_ano": "caderno (Edital: 2021); aplicação em 19/09/2021 segundo imprensa (fonte_oficial = não)"},
    {"id": "PCRO22_ESC", "nome": "PC-RO – Escrivão de Polícia (2022)", "uf": "RO", "ano_prova": 2022, "ano_edital": 2022,
     "cargo": "Escrivão de Polícia", "grupo": "escrivao", "pasta": "PC_RO_22", "entrada": "pcro22_escrivao",
     "partes": [("Conhecimentos gerais", "733_PCROAGENTE_CG2_01.PDF", "GAB_DEFINITIVO_733_PCROAGENTE_CG2_01.PDF", 1, 30),
                ("Conhecimentos específicos", "733_PCROAGENTE_002_01.PDF", "GAB_DEFINITIVO_733_PCROAGENTE_002_01.PDF", 31, 100)],
     "fonte_ano": "gabarito definitivo (Aplicação: 9/10/2022)"},
]
# anotações por item (conferência do gabarito com as justificativas oficiais dos cadernos do PC-DF, 18/11/2026)
OBS = {("PCDF19_ESC", 70): "gabarito definitivo (E) difere da justificativa do caderno (CERTO), anterior aos recursos; vale o definitivo"}
NOVOS_REG = {"História, geografia e economia de Mato Grosso": "PJC-MT 2017 (itens 21 a 30)",
             "Constituição do Estado de Mato Grosso": "PJC-MT 2017 (item 50)",
             "História, geografia e economia de Sergipe": "PC-SE 2018 e 2021",
             "História, geografia e economia do Distrito Federal": "PC-DF 2019 e 2020"}
NOVOS_ING = {"Compreensão de texto em inglês": "interpretação e referência em texto em inglês (PC-DF 2019 e 2020)",
             "Vocabulário e expressões em inglês": "sentido de palavras e expressões em inglês (PC-DF 2019 e 2020)"}


def ler(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def pasta(p):
    return os.path.join(RAIZ, "provas", "cebraspe", p["grupo"], str(p["ano_prova"]), p["id"])


def baixar(url, destino):
    if os.path.exists(destino):
        return False
    if not bib.dominio_ok(url):
        sys.exit(f"ERRO: domínio fora da lista oficial: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": bib.conf()["user_agent"]})
    dados = urllib.request.urlopen(req, timeout=90).read()
    if not dados.startswith(b"%PDF"):
        sys.exit(f"ERRO: não é PDF: {url}")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino + ".part", "wb") as f:
        f.write(dados)
    os.replace(destino + ".part", destino)
    return True


def ler_gabarito(path):
    """Gabarito definitivo {item: letra}. A grade traz linhas de números e, em seguida, as letras; números do cabeçalho
    (ex.: ano do edital) que colem na fila são descartados pelo comprimento das letras."""
    import pymupdf
    tk = pymupdf.open(path)[0].get_text().split()
    g, i = {}, 0
    while i < len(tk):
        if tk[i].isdigit() and tk[i] != "0":
            j, nums = i, []
            while j < len(tk) and tk[j].isdigit() and tk[j] != "0":
                nums.append(int(tk[j]))
                j += 1
            while j < len(tk) and tk[j] == "0":
                j += 1
            let = []
            while j < len(tk) and len(let) < len(nums) and re.fullmatch(r"[A-EX]", tk[j]):
                let.append(tk[j])
                j += 1
            if let and len(let) <= len(nums):
                nums = nums[len(nums) - len(let):]
                g.update(zip(nums, let))
            i = j
        else:
            i += 1
    return g


def main():
    mapa = {}
    for r in ler(MAPA):
        mapa[(r["prova_id"], int(r["numero"]))] = (r["disciplina"], r["subtema"], r["assunto"])
    base = ler(os.path.join(P, "questoes.csv"))
    ja = {q["prova_id"] for q in base}
    if all(p["id"] in ja for p in PROVAS) and "--forcar" not in sys.argv:
        print("As 8 provas já estão na base; nada a fazer (use --forcar para refazer).")
        return

    # 1 e 2. download e gabaritos
    gab = {}
    for p in PROVAS:
        for nome, cad, gb, a, b in p["partes"]:
            for arq in (cad, gb):
                if baixar(CDN + p["pasta"] + "/arquivos/" + arq, os.path.join(pasta(p), arq)):
                    print("baixado:", p["id"], arq)
            g = ler_gabarito(os.path.join(pasta(p), gb))
            falta = [n for n in range(a, b + 1) if n not in g]
            if falta:
                sys.exit(f"ERRO: gabarito de {p['id']} / {nome} sem os itens {falta[:10]}")
            for n in range(a, b + 1):
                gab[(p["id"], n)] = g[n]

    # 3. entrada/ e adicionar_caderno
    novos_vocab = set()
    with open(os.path.join(RAIZ, "config", "taxonomia.json"), encoding="utf-8") as f:
        tax = json.load(f)
    for p in PROVAS:
        n = max(b for *_, b in p["partes"])
        linhas = []
        for k in range(1, n + 1):
            d, s, a = mapa[(p["id"], k)]
            g = gab[(p["id"], k)]
            linhas.append({"numero": k, "disciplina": d, "subtema": s, "assunto": a, "gabarito": g, "gabarito_situacao": "definitivo",
                           "status": "anulada" if g == "X" else "normal", "obs": OBS.get((p["id"], k), "")})
            if d not in tax["disciplinas"] or s not in tax["disciplinas"][d]["assuntos"]:
                novos_vocab.add((d, s))
        with open(os.path.join(ENT, p["entrada"] + ".csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["numero", "disciplina", "subtema", "assunto", "gabarito", "gabarito_situacao", "status", "obs"])
            w.writeheader()
            w.writerows(linhas)

    # 5. vocabulário novo (antes do adicionar_caderno, que avisa subtema fora da taxonomia)
    novos_disc = sorted({d for d, _ in novos_vocab if d not in tax["disciplinas"]})
    for d in novos_disc:
        if d != "ING":
            sys.exit(f"ERRO: disciplina nova inesperada: {d}")
        tax["disciplinas"]["ING"] = {"assuntos": {}}
    for d, s in sorted(novos_vocab):
        if d == "ING":
            tax["disciplinas"]["ING"]["assuntos"][s] = {"sinonimos": [], "origem": ["Cebraspe"], "decisao": f"E15 ({DATA}): criado ao incluir PC-DF 2019 e 2020: {NOVOS_ING[s]}"}
        elif d == "REG" and s in NOVOS_REG:
            tax["disciplinas"]["REG"]["assuntos"][s] = {"sinonimos": [], "origem": ["Cebraspe"], "decisao": f"E15 ({DATA}): criado ao incluir {NOVOS_REG[s]}"}
        else:
            sys.exit(f"ERRO: subtema fora da taxonomia e sem decisão: {d}/{s}")
    if "ING" in novos_disc:
        tax["_decisoes"].append(f"{DATA} (usuário, E15): ING (Língua Inglesa) criada como disciplina ao incluir PC-DF 2019 e 2020; só histórico, sem presença nas provas Cebraspe de 2025–26 (fica fora do número do PC-TO).")
    msg = f"{DATA} (usuário, E15): 4 subtemas regionais novos em REG (MT, SE e DF) e 2 em ING, para as 8 provas incluídas."
    if msg not in tax["_decisoes"]:
        tax["_decisoes"].append(msg)
    with open(os.path.join(RAIZ, "config", "taxonomia.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(tax, f, ensure_ascii=False, indent=1)
    dj = os.path.join(RAIZ, "dados", "disciplinas.json")
    with open(dj, encoding="utf-8") as f:
        disc = json.load(f)
    if not any(x["codigo"] == "ING" for x in disc):
        disc.append({"codigo": "ING", "nome": "Língua Inglesa", "bloco": "Gerais", "nomes_alternativos": []})
        with open(dj, "w", encoding="utf-8", newline="\n") as f:
            json.dump(disc, f, ensure_ascii=False, indent=1)

    for p in PROVAS:
        a0, b0 = p["partes"][0][3], p["partes"][-1][4]
        cad0 = CDN + p["pasta"] + "/arquivos/" + p["partes"][0][1]
        gab0 = CDN + p["pasta"] + "/arquivos/" + p["partes"][0][2]
        cmd = [sys.executable, "-X", "utf8", "-I", os.path.join(RAIZ, "scripts", "adicionar_caderno.py"), os.path.join(ENT, p["entrada"] + ".csv"),
               "--prova-id", p["id"], "--banca", "Cebraspe", "--uf", p["uf"], "--ano", str(p["ano_prova"]), "--ano-edital", str(p["ano_edital"]),
               "--cargo", p["cargo"], "--grupo-cargo", p["grupo"], "--nome", p["nome"], "--total", str(b0), "--url-caderno", cad0, "--url-gabarito", gab0,
               "--gabarito-situacao", "definitivo", "--fonte-oficial", "sim", "--sem-painel"]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)

    # 4. partes e fontes em provas.json
    pj = os.path.join(P, "provas.json")
    with open(pj, encoding="utf-8") as f:
        lista = json.load(f)
    por = {p["id"]: p for p in PROVAS}
    for reg in lista:
        p = por.get(reg["id"])
        if not p:
            continue
        reg["partes"] = [{"nome": n, "caderno_url": CDN + p["pasta"] + "/arquivos/" + c, "gabarito_url": CDN + p["pasta"] + "/arquivos/" + g,
                          "itens": f"{a}-{b}", "n": b - a + 1, "lido_em": "2026-11-18"} for n, c, g, a, b in p["partes"]]
        reg["url_pagina"] = f"https://www.cebraspe.org.br/concursos/{p['pasta']}"
        reg["ano_edital_fonte"] = p["fonte_ano"]
        reg["classificacao"] = f"item a item (E15, {DATA}); gabarito definitivo oficial lido do PDF; ano da prova: {p['fonte_ano']}"
    with open(pj, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)

    q = ler(os.path.join(P, "questoes.csv"))
    por_prova = Counter(r["prova_id"] for r in q if r["prova_id"] in por)
    print("Provas incluídas:", {k: v for k, v in sorted(por_prova.items())}, "· itens:", sum(por_prova.values()))
    anul = Counter(r["prova_id"] for r in q if r["prova_id"] in por and r["status"] == "anulada")
    print("Anuladas:", dict(anul))
    print("Vocabulário novo:", sorted(novos_vocab))


if __name__ == "__main__":
    main()
