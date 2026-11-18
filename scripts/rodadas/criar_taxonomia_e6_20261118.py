#!/usr/bin/env python3
"""Etapa E6 (18/11/2026): cria config/taxonomia.json a partir do vocabulário já em uso na base.

A taxonomia é o vocabulário único de subtemas (seção 7) por disciplina, com sinônimos (vazios no início)
e a origem (bancas em que o subtema aparece). Subtemas que só existem nas provas Cebraspe de Delegado
classificadas por bloco (sem leitura item a item) ficam marcados como provisórios até a etapa E8.
Depois de criada, a taxonomia é editada à mão, só por decisão registrada (seção 16 do CLAUDE.md).

Recusa sobrescrever um config/taxonomia.json existente (use --forcar).
Uso: py -3 -X utf8 -I scripts/rodadas/criar_taxonomia_e6_20261118.py
"""
import csv
import json
import os
import sys
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAIDA = os.path.join(RAIZ, "config", "taxonomia.json")
POR_BLOCO = {"PCRJ21_DEL", "PCES22_DEL", "PCPB21_DEL", "PCRO22_DEL", "PCPE16_DEL", "PCAL22_DEL"}

if os.path.exists(SAIDA) and "--forcar" not in sys.argv[1:]:
    sys.exit("config/taxonomia.json já existe; ele é editado à mão. Use --forcar só para recriar do zero.")

with open(os.path.join(RAIZ, "dados", "disciplinas.json"), encoding="utf-8") as f:
    disciplinas = [d["codigo"] for d in json.load(f)]
with open(os.path.join(RAIZ, "dados", "provas", "questoes.csv"), encoding="utf-8", newline="") as f:
    Q = list(csv.DictReader(f))

bancas, provas = defaultdict(set), defaultdict(set)
for r in Q:
    k = (r["disciplina"], r["subtema"])
    bancas[k].add(r["banca"])
    provas[k].add(r["prova_id"])

tax = {
    "_doc": ("Vocabulário único de subtemas por disciplina (seção 7). Nomes e blocos das disciplinas ficam em dados/disciplinas.json. "
             "Cada subtema: sinonimos (nomes equivalentes a harmonizar), origem (bancas onde aparece) e, se for o caso, "
             "provisorio_bloco = true (só existe em prova classificada por bloco; será revisto na classificação item a item, etapa E8). "
             "Assunto novo só entra por decisão registrada."),
    "_decisoes": [
        "18/11/2026: criada a partir dos 447 pares disciplina-subtema da base (scripts/rodadas/criar_taxonomia_e6_20261118.py).",
        "18/11/2026 (usuário): ARQ (Arquivologia) mantida como disciplina (histórico; sem presença nos editais Cebraspe de 2026).",
        "18/11/2026 (usuário): PCPE16_DEL q16 de REG para LI, subtema 'Regime jurídico dos servidores estaduais' (regra de 17/11 estendida ao Delegado).",
    ],
    "disciplinas": {},
    "excecoes_estrutura": [
        {"prova": "PCPR26_DEL", "questao": 98, "disciplina_base": "CRIM", "disciplina_estrutura": "ML",
         "motivo": "Item sobre cifras da criminalidade no bloco de Medicina Legal do caderno (questões 96-100; edital: ML 5). "
                   "Decisão do usuário (18/11/2026): a classificação segue o conteúdo (CRIM, vale para os assuntos); "
                   "o peso por disciplina segue a estrutura do edital (ML 5)."}
    ],
}
codigos = disciplinas + sorted({d for d, _ in bancas} - set(disciplinas))
for d in codigos:
    subs = sorted((s for dd, s in bancas if dd == d), key=lambda s: s.lower())
    ass = {}
    for s in subs:
        item = {"sinonimos": [], "origem": sorted(bancas[(d, s)])}
        if provas[(d, s)] <= POR_BLOCO:
            item["provisorio_bloco"] = True
        ass[s] = item
    tax["disciplinas"][d] = {"assuntos": ass}

with open(SAIDA, "w", encoding="utf-8", newline="\n") as f:
    json.dump(tax, f, ensure_ascii=False, indent=1)
n = sum(len(v["assuntos"]) for v in tax["disciplinas"].values())
prov = sum(1 for v in tax["disciplinas"].values() for a in v["assuntos"].values() if a.get("provisorio_bloco"))
print(f"config/taxonomia.json: {len(codigos)} disciplinas, {n} subtemas ({prov} provisórios por bloco)")
