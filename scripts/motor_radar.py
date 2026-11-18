"""Cálculos dos radares do PC-TO (seções 4.5, 4.6, 6 e 8 do CLAUDE.md), num só lugar para os dois cargos.

- ranking_assuntos(cargo, banca): índice por assunto = soma, por questão, de REC(ano_prova, banca) × PESO_CARGO;
  estrelas, Pareto (núcleos), detalhamento por prova, recortes completos, marcador recorrente/pontual.
- comparativo(cargo, ...): FGV × Cebraspe em % da prova, Spearman, top 5/10, Jaccard por disciplina,
  assuntos de ouro, estilo de cobrança (aproximação) e selo de cada lado.
- intervalos(...): mín./máx. entre cenários Cebraspe do cargo ajustados ao mesmo total (mesma regra da previsão).
- selo_banca(...): selo 4.6 de uma banca (sem o teto do cenário-hipótese).

Parâmetros em config/ (faixas.json, recencia.json, pesos_cargo.json). Nada de enunciado: só o que está na base.
"""
import csv
import json
import os
import re
from collections import Counter, defaultdict

import configuracao as cfg

RAIZ = cfg.RAIZ
D = os.path.join(RAIZ, "dados")
GRUPOS = {"delegado": ["delegado"], "oi": ["investigador_agente", "escrivao", "papiloscopista", "policia_judicial"]}
BANCAS = ("FGV", "Cebraspe")


def _js(*p):
    with open(os.path.join(D, *p), encoding="utf-8") as f:
        return json.load(f)


def _csv(*p):
    with open(os.path.join(D, *p), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def provas():
    return {p["id"]: p for p in _js("provas", "provas.json")}


def questoes():
    return _csv("provas", "questoes.csv")


def peso_prova(p):
    """REC(ano da prova, banca) × peso de cargo (seção 4.1). Outra banca (Aroeira) = 0: fica fora do cálculo."""
    if p["banca"] not in BANCAS:
        return 0.0
    return cfg.recencia(p["banca"], p.get("ano_prova") or p["ano"]) * p["peso_cargo"]


def fora_do_ranking(q, p):
    """Conteúdo regional de outro estado não entra no ranking (seção 6): REG e Constituição estadual de outra UF."""
    if p["uf"] == "TO":
        return False
    return q["disciplina"] == "REG" or q["subtema"].startswith("Constituição do Estado")


def rotulo(p):
    return f"{p['uf']} {p.get('ano_prova') or p['ano']}"


def _estrelas(n_provas, indice):
    e = cfg.carregar("faixas")["estrelas"]
    if n_provas >= e["tres"]["provas_min"] or indice >= e["tres"]["indice_min"]:
        return "★★★"
    if n_provas >= e["duas"]["provas_min"] or indice >= e["duas"]["indice_min"]:
        return "★★"
    return "★"


def _nucleo(acum_antes):
    c1, c2, c3 = cfg.carregar("faixas")["pareto_nucleos"]
    return 1 if acum_antes < c1 else 2 if acum_antes < c2 else 3 if acum_antes < c3 else 4


def ranking_assuntos(cargo, banca, PV=None, Q=None):
    """Lista de assuntos de uma banca para um cargo, já ordenada, com núcleo e acumulado."""
    PV = PV or provas()
    Q = Q if Q is not None else questoes()
    recorrente = cfg.carregar("faixas")["recorrente_min_provas"]
    g = defaultdict(lambda: {"n": 0, "w": 0.0, "por_prova": Counter(), "recortes": [], "ultima": 0})
    for q in Q:
        p = PV[q["prova_id"]]
        if p["banca"] != banca or q["grupo_cargo"] not in GRUPOS[cargo] or fora_do_ranking(q, p):
            continue
        w = peso_prova(p)
        x = g[(q["disciplina"], q["subtema"])]
        x["n"] += 1
        x["w"] += w
        x["por_prova"][q["prova_id"]] += 1
        x["ultima"] = max(x["ultima"], p.get("ano_prova") or p["ano"])
        x["recortes"].append([q["prova_id"], int(q["numero"]), q["assunto"]])
    lista = sorted(g.items(), key=lambda kv: (-kv[1]["w"], -kv[1]["n"], kv[0]))
    total = sum(v["w"] for _, v in lista) or 1.0
    saida, acum = [], 0.0
    for i, ((d, s), v) in enumerate(lista, 1):
        nprov = len(v["por_prova"])
        ordem = sorted(v["por_prova"], key=lambda pid: (-(PV[pid].get("ano_prova") or PV[pid]["ano"]), pid))
        saida.append({
            "disc": d, "sub": s, "banca": banca, "n": v["n"], "provas": nprov, "indice": round(v["w"], 2),
            "prio": _estrelas(nprov, round(v["w"], 2)),  # decide pelo índice exibido (2 casas): 3 × 0,8333 = 2,4999 aparece e conta como 2,50
"ultima": v["ultima"], "rank": i,
            "acum": round((acum + v["w"]) / total, 4), "nucleo": _nucleo(acum / total),
            "marca": "recorrente" if nprov >= recorrente else "pontual" if nprov == 1 else "",
            "por_prova": [[pid, v["por_prova"][pid], PV[pid]["n_questoes"]] for pid in ordem],
            "recortes": sorted(v["recortes"], key=lambda r: (ordem.index(r[0]), r[1])),
        })
        acum += v["w"]
    return saida


def provas_do_cargo(cargo, PV=None):
    PV = PV or provas()
    return [p for p in PV.values() if p["grupo_cargo"] in GRUPOS[cargo]]


def selo_banca(cargo, banca, PV=None):
    s = cfg.carregar("faixas")["selo_confianca"]
    n = sum(1 for p in provas_do_cargo(cargo, PV) if p["banca"] == banca and p["uso"] == "completa"
            and (p.get("ano_prova") or p["ano"]) >= s["ano_minimo"])
    nivel = "alta" if n >= s["alta_min"] else "media" if n >= s["media_min"] else "baixa"
    return {"nivel": nivel, "n_provas": n, "ano_minimo": s["ano_minimo"]}


def intervalos(cen_por_id, total):
    """Seção 4.5: mín./máx. de cada disciplina entre os cenários Cebraspe do cargo (prefixo CEBRASPE_, exceto as médias),
    ajustados ao mesmo total. Mesma regra da previsão do quadro (gerar_previsao_pcto.py)."""
    ids = [k for k in cen_por_id if k.startswith("CEBRASPE_") and not k.startswith("CEBRASPE_MEDIA")]
    cods = sorted({c for k in ids for c in cen_por_id[k]})
    out = {}
    for c in cods:
        vals = [cen_por_id[k].get(c, 0) * total / 100 for k in ids]
        out[c] = [round(min(vals), 1), round(max(vals), 1)]
    return out, ids


def _ranks(vals):
    """Postos com empates pela média (para Spearman)."""
    ordem = sorted(range(len(vals)), key=lambda i: -vals[i])
    r = [0.0] * len(vals)
    i = 0
    while i < len(ordem):
        j = i
        while j + 1 < len(ordem) and vals[ordem[j + 1]] == vals[ordem[i]]:
            j += 1
        for k in range(i, j + 1):
            r[ordem[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    """Correlação de Spearman (Pearson sobre os postos) entre dois perfis {disc: valor} na mesma lista de disciplinas."""
    cods = sorted(set(a) | set(b))
    ra, rb = _ranks([a.get(c, 0) for c in cods]), _ranks([b.get(c, 0) for c in cods])
    n = len(cods)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra) ** 0.5
    vb = sum((y - mb) ** 2 for y in rb) ** 0.5
    return round(cov / (va * vb), 3) if va and vb else None, cods


JURIS = re.compile(r"\b(STF|STJ|jurisprud|Súmula|súmula|tribunais superiores|Corte IDH|ADI|ADPF)\b")


def comparativo(cargo, perfil_fgv, perfil_ceb, rank_fgv, rank_ceb, PV=None, Q=None):
    """Seção 8. Perfis em % da prova (esp100); rankings vindos de ranking_assuntos."""
    PV = PV or provas()
    Q = Q if Q is not None else questoes()
    cods = sorted(set(perfil_fgv) | set(perfil_ceb), key=lambda c: -(perfil_fgv.get(c, 0) + perfil_ceb.get(c, 0)))
    disc = [{"c": c, "fgv": round(perfil_fgv.get(c, 0), 2), "ceb": round(perfil_ceb.get(c, 0), 2),
             "dif": round(perfil_ceb.get(c, 0) - perfil_fgv.get(c, 0), 2)} for c in cods]
    rho, _ = spearman(perfil_fgv, perfil_ceb)
    top = lambda p, k: [c for c, _ in sorted(p.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]
    t5 = sorted(set(top(perfil_fgv, 5)) & set(top(perfil_ceb, 5)))
    t10 = sorted(set(top(perfil_fgv, 10)) & set(top(perfil_ceb, 10)))
    sf = {(a["disc"], a["sub"]) for a in rank_fgv}
    sc = {(a["disc"], a["sub"]) for a in rank_ceb}
    jac = []
    for d in sorted({x[0] for x in sf | sc}):
        a, b = {x for x in sf if x[0] == d}, {x for x in sc if x[0] == d}
        jac.append({"c": d, "comum": len(a & b), "so_fgv": len(a - b), "so_ceb": len(b - a),
                    "jaccard": round(len(a & b) / len(a | b), 3) if a | b else None})
    n1f = {(a["disc"], a["sub"]) for a in rank_fgv if a["nucleo"] == 1}
    n1c = {(a["disc"], a["sub"]) for a in rank_ceb if a["nucleo"] == 1}
    ouro = sorted(n1f & n1c)
    estilo = {}
    for banca in BANCAS:
        pv = [p for p in provas_do_cargo(cargo, PV) if p["banca"] == banca]
        ids = {p["id"] for p in pv}
        qs = [q for q in Q if q["prova_id"] in ids]
        estilo[banca] = {"provas": len(pv), "formatos": dict(Counter(p.get("formato") for p in pv)),
                         "questoes": len(qs), "anuladas": sum(1 for q in qs if q["status"] == "anulada"),
                         "juris": sum(1 for q in qs if JURIS.search(q["assunto"]))}
    return {"disc": disc, "spearman": rho, "n_disc": len(cods), "top5": t5, "top10": t10,
            "assuntos": {"comum": len(sf & sc), "so_fgv": len(sf - sc), "so_ceb": len(sc - sf)},
            "jaccard": jac, "ouro": [list(x) for x in ouro], "estilo": estilo,
            "selo": {b: selo_banca(cargo, b, PV) for b in BANCAS},
            "soma": {"fgv": round(sum(perfil_fgv.values()), 2), "ceb": round(sum(perfil_ceb.values()), 2)}}
