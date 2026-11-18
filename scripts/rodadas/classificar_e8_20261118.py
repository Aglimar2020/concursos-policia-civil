#!/usr/bin/env python3
"""Etapa E8 (18/11/2026, autorizada pelo usuário): classificação item a item das 6 provas Cebraspe de Delegado
que estavam classificadas só por bloco (PCRJ21_DEL, PCES22_DEL, PCPB21_DEL, PCRO22_DEL, PCPE16_DEL, PCAL22_DEL;
580 itens).

Fonte: cadernos e gabaritos definitivos oficiais em cdn.cebraspe.org.br, lidos em 18/11/2026 (cópia local em
provas/cebraspe/delegado/, fora do git). Os gabaritos da base conferem 580/580 com os definitivos oficiais.
Nenhum enunciado é guardado: o mapa e8_classificacao_20261118.csv traz só número, disciplina, subtema
(vocabulário de config/taxonomia.json) e um recorte curto.

O que faz:
1. config/taxonomia.json: inclui 4 subtemas de Direito Eleitoral (a disciplina só tinha o nome do bloco);
   torna definitivos os subtemas provisórios usados pela classificação nova; remove os subtemas que
   ficaram sem uso (nomes de bloco).
2. entrada/<prova>.csv: troca disciplina, subtema e assunto pelo mapa (gabarito, situação e status mantidos);
   onde a disciplina mudou, registra em obs.
3. Readiciona cada prova com scripts/adicionar_caderno.py (substitui no lugar; provas.json preserva os campos).
4. provas.json: registra as partes do caderno (conhecimentos gerais em PDF separado em ES, PB, RO e AL).

Uso: py -3 -X utf8 -I scripts/rodadas/classificar_e8_20261118.py [--forcar]
Sem --forcar, recusa rodar se a base já estiver classificada (idempotência protegida).
"""
import csv
import json
import os
import subprocess
import sys
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
P = os.path.join(RAIZ, "dados", "provas")
ENT = os.path.join(RAIZ, "entrada")
TAX = os.path.join(RAIZ, "config", "taxonomia.json")
MAPA = os.path.join(AQUI, "e8_classificacao_20261118.csv")
DATA = "18/11/2026"

ENTRADA = {"PCRJ21_DEL": "pcrj21_delegado", "PCES22_DEL": "pces22_delegado", "PCPB21_DEL": "pcpb21_delegado",
           "PCRO22_DEL": "pcro22_delegado", "PCPE16_DEL": "pcpe16_delegado", "PCAL22_DEL": "pcal22_delegado"}
CDN = "https://cdn.cebraspe.org.br/concursos/"
PARTES = {
    "PCES22_DEL": [("Conhecimentos gerais", "PC_ES_22_DELEGADO/arquivos/729_PC_ES_CG1_01.PDF", 1, 20),
                   ("Conhecimentos específicos", "PC_ES_22_DELEGADO/arquivos/729_PC_ES_001_01.PDF", 21, 80)],
    "PCPB21_DEL": [("Conhecimentos gerais", "pc_pb_21/arquivos/627_PCPB_CG1_01.PDF", 1, 20),
                   ("Conhecimentos específicos", "pc_pb_21/arquivos/627_PCPB_001_01.PDF", 21, 80)],
    "PCRO22_DEL": [("Conhecimentos gerais", "pc_ro_22/arquivos/732_PCRO_CG2_01.PDF", 1, 10),
                   ("Conhecimentos específicos", "pc_ro_22/arquivos/732_PCRO_002_01.PDF", 11, 100)],
    "PCAL22_DEL": [("Conhecimentos básicos", "pc_al_22_delegado/arquivos/705_DELEGADO_PC_AL_CG1_01.PDF", 1, 30),
                   ("Conhecimentos específicos", "pc_al_22_delegado/arquivos/705_DELEGADO_PC_AL_001_01.PDF", 31, 120)],
    "PCRJ21_DEL": [("Caderno único", "pc_rj_21_delegado/arquivos/662_PCRJ_001_01.PDF", 1, 100)],
    "PCPE16_DEL": [("Caderno único", "SDS_PE_16_CIVIL/arquivos/257_SDS_PE_001_01.PDF", 1, 100)],
}
DEL_NOVOS = ["Alistamento eleitoral", "Eleições e registro de candidatura", "Justiça Eleitoral",
             "Partidos políticos e convenções"]


def gab_url(caderno):
    d, f = caderno.rsplit("/", 1)
    return f"{d}/{'Gab_Definitivo_' if f.startswith('257_') else 'GAB_DEFINITIVO_'}{f}"


def ler(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    mapa = {}
    for r in ler(MAPA):
        mapa[(r["prova_id"], int(r["numero"]))] = (r["disciplina"], r["subtema"], r["assunto"])
    base = ler(os.path.join(P, "questoes.csv"))
    ja = sum(1 for q in base if (q["prova_id"], int(q["numero"])) in mapa
             and (q["disciplina"], q["subtema"], q["assunto"]) == mapa[(q["prova_id"], int(q["numero"]))])
    if ja == len(mapa) and "--forcar" not in sys.argv:
        print("Base já classificada pelo mapa da E8; nada a fazer (use --forcar para refazer).")
        return

    # 1. taxonomia: novos (DEL) e provisórios usados viram definitivos
    with open(TAX, encoding="utf-8") as f:
        tax = json.load(f)
    disc = tax["disciplinas"]
    for s in DEL_NOVOS:
        disc["DEL"]["assuntos"].setdefault(s, {"sinonimos": [], "origem": ["Cebraspe"],
                                                "decisao": f"E8 ({DATA}): criado na classificação item a item do SDS/PE 2016"})
    usados_mapa = {(d, s) for d, s, _ in mapa.values()}
    for d, s in sorted(usados_mapa):
        a = disc[d]["assuntos"].get(s)
        if a is None:
            sys.exit(f"ERRO: subtema fora da taxonomia: {d}/{s}")
        if a.pop("provisorio_bloco", None):
            a["decisao"] = f"E8 ({DATA}): deixa de ser provisório (usado na classificação item a item)"
            print("definitivo:", d, "/", s)

    # 2. entrada/: aplica o mapa
    for pid, nome in ENTRADA.items():
        path = os.path.join(ENT, nome + ".csv")
        linhas = ler(path)
        campos = list(linhas[0].keys())
        for l in linhas:
            d, s, a = mapa[(pid, int(l["numero"]))]
            if l["disciplina"] != d:
                nota = f"E8 {DATA}: disciplina era {l['disciplina']}"
                l["obs"] = (l["obs"] + "; " if l.get("obs") else "") + nota
            l["disciplina"], l["subtema"], l["assunto"] = d, s, a
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=campos)
            w.writeheader()
            w.writerows(linhas)

    with open(TAX, "w", encoding="utf-8", newline="\n") as f:
        json.dump(tax, f, ensure_ascii=False, indent=1)

    # 3. readiciona cada prova (preserva campos de provas.json)
    with open(os.path.join(P, "provas.json"), encoding="utf-8") as f:
        provas = {p["id"]: p for p in json.load(f)}
    for pid, nome in ENTRADA.items():
        p = provas[pid]
        cmd = [sys.executable, "-X", "utf8", "-I", os.path.join(RAIZ, "scripts", "adicionar_caderno.py"),
               os.path.join(ENT, nome + ".csv"), "--prova-id", pid, "--banca", p["banca"], "--uf", p["uf"],
               "--ano", str(p["ano"]), "--cargo", p["cargo"], "--grupo-cargo", p["grupo_cargo"], "--nome", p["nome"],
               "--total", str(p["n_questoes"]), "--gabarito-situacao", p["gabarito_situacao"],
               "--fonte-oficial", "sim" if p["fonte_oficial"] else "nao", "--sem-painel"]
        subprocess.run(cmd, check=True)

    # 4. partes do caderno + remoção de subtemas sem uso
    pj = os.path.join(P, "provas.json")
    with open(pj, encoding="utf-8") as f:
        lista = json.load(f)
    for p in lista:
        if p["id"] in PARTES:
            p["partes"] = [{"nome": n, "caderno_url": CDN + c, "gabarito_url": CDN + gab_url(c), "itens": f"{a}-{b}",
                            "n": b - a + 1, "lido_em": "2026-11-18"} for n, c, a, b in PARTES[p["id"]]]
            p["classificacao"] = f"item a item (E8, {DATA}); gabarito conferido com o definitivo oficial"
    with open(pj, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)

    usados = Counter((q["disciplina"], q["subtema"]) for q in ler(os.path.join(P, "questoes.csv")))
    removidos = []
    for d, v in disc.items():
        for s in list(v["assuntos"]):
            if not usados[(d, s)]:
                removidos.append(f"{d}/{s}" + (" (era provisório)" if v["assuntos"][s].get("provisorio_bloco") else ""))
                del v["assuntos"][s]
    with open(TAX, "w", encoding="utf-8", newline="\n") as f:
        json.dump(tax, f, ensure_ascii=False, indent=1)
    print(f"Subtemas removidos por falta de uso ({len(removidos)}):")
    for r in removidos:
        print("  ", r)
    rest = [f"{d}/{s}" for d, v in disc.items() for s, a in v["assuntos"].items() if a.get("provisorio_bloco")]
    print("Provisórios restantes:", rest or "nenhum")


if __name__ == "__main__":
    main()
