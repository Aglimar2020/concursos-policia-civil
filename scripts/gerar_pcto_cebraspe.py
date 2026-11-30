#!/usr/bin/env python3
"""Gera paineis/pcto26_cebraspe.html: direcionamento do PC-TO 2026 com base nas provas do Cebraspe.
Usa só classificação e gabarito (dados/provas/questoes.csv), os cenários e o editais.json."""
import csv, json, os
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")
nomes = {x["codigo"]: x["nome"] for x in json.load(open(os.path.join(D, "disciplinas.json"), encoding="utf-8"))}
curtos = {"DP": "Direito Penal", "DPP": "Processo Penal", "LPE": "Legislação Penal Especial", "DA": "Direito Administrativo", "DC": "Direito Constitucional",
          "ML": "Medicina Legal", "DCIV": "Direito Civil", "CRIM": "Criminologia", "DAMB": "Direito Ambiental", "DFT": "Financeiro e Tributário",
          "REG": "Conhecimentos Regionais", "DH": "Direitos Humanos", "LP": "Língua Portuguesa", "DEMP": "Direito Empresarial", "DPC": "Processual Civil",
          "LI": "Legislação Institucional", "INF": "Informática", "DDIG": "Direito Digital", "DAGR": "Direito Agrário", "DEL": "Direito Eleitoral",
          "CONT": "Contabilidade", "EST": "Estatística", "ADM": "Administração", "RLM": "Raciocínio Lógico", "ETI": "Ética no Serviço Público", "ATU": "Atualidades"}
provas_meta = json.load(open(os.path.join(D, "provas", "provas.json"), encoding="utf-8"))
provas_meta = provas_meta if isinstance(provas_meta, list) else provas_meta.get("provas", provas_meta)
if isinstance(provas_meta, dict):
    provas_meta = [dict(v, id=k) for k, v in provas_meta.items()]
meta = {p.get("id") or p.get("prova_id"): p for p in provas_meta}
Q = list(csv.DictReader(open(os.path.join(D, "provas", "questoes.csv"), encoding="utf-8", newline="")))

# (id da prova, rótulo, ano, peso de recência, formato, situação do gabarito)
DEL = [("PCMA26_DEL", "PC-MA 2026", 2026, 1.0, "Múltipla escolha", "preliminar"), ("PCDF26_DEL", "PC-DF 2026", 2026, 1.0, "Certo/errado", "definitivo"),
       ("PCCE25_DEL", "PC-CE 2025", 2025, 1.0, "Múltipla escolha", "definitivo"), ("PCAL22_DEL", "PC-AL 2023", 2023, 0.85, "Certo/errado", "definitivo"), ("PCRJ21_DEL", "PC-RJ 2022", 2022, 0.75, "Múltipla escolha", "definitivo"),
       ("PCES22_DEL", "PC-ES 2022", 2022, 0.75, "Múltipla escolha", "definitivo"), ("PCPB21_DEL", "PC-PB 2022", 2022, 0.75, "Múltipla escolha", "definitivo"),
       ("PCRO22_DEL", "PC-RO 2022", 2022, 0.75, "Múltipla escolha", "definitivo"), ("PCPE16_DEL", "PC-PE 2016", 2016, 0.35, "Múltipla escolha", "definitivo"),
       ("PCPE23_DEL", "PC-PE 2024", 2024, 0.9, "Múltipla escolha", "definitivo"), ("PCSE18_DEL", "PC-SE 2018", 2018, 0.5, "Certo/errado", "definitivo"), ("PCMA17_DEL", "PC-MA 2018", 2018, 0.5, "Múltipla escolha", "definitivo"),
       ("PCMT17_DEL", "PJC-MT 2017", 2017, 0.4, "Múltipla escolha", "definitivo"), ("PCGO16_DEL", "PC-GO 2016", 2016, 0.35, "Múltipla escolha", "definitivo")]
OI = [("PCPB21_AGT", "PC-PB 2022 Agente", 2022, 0.75, "Múltipla escolha", "definitivo"), ("PCRO22_AGT", "PC-RO 2022 Agente", 2022, 0.75, "Múltipla escolha", "definitivo"),
      ("PCAL21_AGT", "PC-AL 2021 Agente", 2021, 0.7, "Certo/errado", "definitivo"), ("PCPE16_AGT", "PC-PE 2016 Agente", 2016, 0.35, "Múltipla escolha", "definitivo"), ("PCGO16_AGT", "PC-GO 2016 Agente", 2016, 0.35, "Múltipla escolha", "definitivo"),
      ("PCMA17_INV", "PC-MA 2018 Investigador", 2018, 0.5, "Múltipla escolha", "definitivo"),
      ("PCPB21_ESC", "PC-PB 2022 Escrivão", 2022, 0.75, "Múltipla escolha", "definitivo"), ("PCAL21_ESC", "PC-AL 2021 Escrivão", 2021, 0.7, "Certo/errado", "definitivo"), ("PCPE16_ESC", "PC-PE 2016 Escrivão", 2016, 0.35, "Múltipla escolha", "definitivo"),
      ("PCGO16_ESC", "PC-GO 2016 Escrivão", 2016, 0.35, "Múltipla escolha", "definitivo"), ("PCMA17_ESC", "PC-MA 2018 Escrivão", 2018, 0.5, "Múltipla escolha", "definitivo"),
      ("PCPE23_AGT", "PC-PE 2024 Agente", 2024, 0.9, "Múltipla escolha", "definitivo"), ("PCDF20_AGT", "PC-DF 2021 Agente", 2021, 0.7, "Certo/errado", "definitivo"), ("PCSE21_AGT", "PC-SE 2021 Agente", 2021, 0.7, "Certo/errado", "definitivo"),
      ("PCPE23_ESC", "PC-PE 2024 Escrivão", 2024, 0.9, "Múltipla escolha", "definitivo"), ("PCDF19_ESC", "PC-DF 2021 Escrivão", 2021, 0.7, "Certo/errado", "definitivo"), ("PCSE21_ESC", "PC-SE 2021 Escrivão", 2021, 0.7, "Certo/errado", "definitivo"), ("PCRO22_ESC", "PC-RO 2022 Escrivão", 2022, 0.75, "Múltipla escolha", "definitivo")]
DETALHADAS = {"PCMA26_DEL", "PCDF26_DEL", "PCCE25_DEL", "PCMA17_INV", "PCMA17_ESC", "PCPB21_AGT", "PCPB21_ESC", "PCRO22_AGT", "PCPE16_AGT", "PCPE16_ESC", "PCGO16_AGT", "PCGO16_ESC", "PCAL21_AGT", "PCAL21_ESC", "PCPE23_DEL", "PCSE18_DEL", "PCMA17_DEL", "PCMT17_DEL", "PCGO16_DEL", "PCPE23_AGT", "PCDF20_AGT", "PCSE21_AGT", "PCPE23_ESC", "PCDF19_ESC", "PCSE21_ESC", "PCRO22_ESC"}  # provas com subtema específico por questão

por = defaultdict(lambda: defaultdict(int)); tem = defaultdict(list)
for r in Q:
    por[r["prova_id"]][r["disciplina"]] += 1
    tem[r["prova_id"]].append(r)


def faixa(v):
    return "A" if v >= 7.3 else ("B" if v >= 4.0 else "C")


def bloco(lista):
    provas = [(p, rot, ano, w, fmt, sit) for p, rot, ano, w, fmt, sit in lista if por.get(p)]
    tot = {p: sum(por[p].values()) for p, *_ in provas}
    pesos = sum(w for _, _, _, w, _, _ in provas)
    discs = set(d for p, *_ in provas for d in por[p])
    out = []
    for d in discs:
        pct = {p: round(por[p].get(d, 0) * 100.0 / tot[p], 1) for p, *_ in provas}
        med = sum(w * por[p].get(d, 0) * 100.0 / tot[p] for p, _, _, w, _, _ in provas) / pesos
        n = sum(1 for p, *_ in provas if por[p].get(d, 0) > 0)
        out.append({"c": d, "nome": curtos.get(d, nomes.get(d, d)), "med": round(med, 2), "min": min(pct.values()), "max": max(pct.values()),
                    "n": n, "faixa": faixa(med), "pct": pct})
    out.sort(key=lambda x: -x["med"])
    # temas das provas detalhadas
    temas = defaultdict(lambda: defaultdict(lambda: {"q": 0, "p": set()}))
    for p, rot, *_ in provas:
        if p not in DETALHADAS:
            continue
        for r in tem[p]:
            k = r["subtema"].strip()
            temas[r["disciplina"]][k]["q"] += 1
            temas[r["disciplina"]][k]["p"].add(rot)
    tt = {}
    for d, m in temas.items():
        itens = sorted(m.items(), key=lambda kv: (-len(kv[1]["p"]), -kv[1]["q"], kv[0]))[:7]
        tt[d] = [{"t": k, "q": v["q"], "p": sorted(v["p"])} for k, v in itens]
    return {"provas": [{"id": p, "rot": rot, "ano": ano, "total": tot[p], "fmt": fmt, "sit": sit, "url": (meta.get(p) or {}).get("url_caderno", "")} for p, rot, ano, w, fmt, sit in provas],
            "disc": out, "temas": tt, "nq": sum(tot.values())}


dados = {"delegado": bloco(DEL), "oi": bloco(OI)}
ed = {e["id"]: e for e in json.load(open(os.path.join(D, "editais.json"), encoding="utf-8"))["editais"]}
pto = ed.get("PCTO26") or ed.get("PCTO26_DEL") or {}
dados["gerado"] = "17/11/2026"
html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pcto_cebraspe_modelo.html"), encoding="utf-8").read()
html = html.replace("__GERADO__", dados["gerado"]).replace("__DADOS__", json.dumps(dados, ensure_ascii=False).replace("</", "<\\/"))
out = os.path.join(RAIZ, "paineis", "pcto26_cebraspe.html")
open(out, "w", encoding="utf-8").write(html)
print(out, len(html), "bytes;", dados["delegado"]["nq"], "q Delegado;", dados["oi"]["nq"], "q OI")
