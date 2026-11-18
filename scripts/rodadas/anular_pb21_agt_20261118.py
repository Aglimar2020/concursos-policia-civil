#!/usr/bin/env python3
"""Decisão do usuário (18/11/2026, após a E10): PC-PB 2021 agente (PCPB21_AGT), questões 19 e 20 = anuladas.

Fonte: gabarito definitivo '_VF' da parte de conhecimentos gerais
(cdn.cebraspe.org.br/concursos/pc_pb_21/arquivos/GAB_DEFINITIVO_629_PC_PB_CG1_01_VF.PDF, gerado em 09/03/2022),
posterior ao gabarito de 07/03/2022 que a base seguia (A e D). Gabarito vira X, status = anulada (regra da E5:
continuam contando no total da prova e na disciplina). Aplica em dados/provas/questoes.csv e em
entrada/pcpb21_agente.csv (trava da seção 5 do COMO_ATUALIZAR). Idempotente.

Uso: py -3 -X utf8 -I scripts/rodadas/anular_pb21_agt_20261118.py
"""
import csv
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PID, NUMS = "PCPB21_AGT", {"19", "20"}
NOTA = "anulada no gabarito definitivo _VF (09/03/2022); era {g} (decisão do usuário, 18/11/2026)"


def aplicar(path, filtro):
    with open(path, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f))
    campos = list(linhas[0].keys())
    n = 0
    for l in linhas:
        if filtro(l) and l["status"] != "anulada":
            l["obs"] = (l["obs"] + "; " if l.get("obs") else "") + NOTA.format(g=l["gabarito"])
            l["gabarito"], l["status"] = "X", "anulada"
            n += 1
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    print(os.path.relpath(path, RAIZ), "linhas alteradas:", n)


aplicar(os.path.join(RAIZ, "dados", "provas", "questoes.csv"), lambda l: l["prova_id"] == PID and l["numero"] in NUMS)
aplicar(os.path.join(RAIZ, "entrada", "pcpb21_agente.csv"), lambda l: l["numero"] in NUMS)

pj = os.path.join(RAIZ, "dados", "provas", "provas.json")
with open(pj, encoding="utf-8") as f:
    lista = json.load(f)
for p in lista:
    if p["id"] == PID:
        p["gabarito_obs"] = ("Questões 19 e 20 anuladas pelo gabarito definitivo '_VF' da parte de conhecimentos gerais "
                             "(09/03/2022), posterior ao de 07/03/2022; aplicado em 18/11/2026 por decisão do usuário.")
with open(pj, "w", encoding="utf-8", newline="\n") as f:
    json.dump(lista, f, ensure_ascii=False, indent=1)
