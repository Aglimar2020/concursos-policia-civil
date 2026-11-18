#!/usr/bin/env python3
"""Gera a página da previsão do edital do PC-TO 2026 (Cebraspe) para Delegado e Oficial Investigador.
Não grava em paineis/: o destino é passado como argumento (publicado como artefato separado).
Uso: py -3 -X utf8 -I scripts/gerar_previsao_pcto.py SAIDA.html
Depende de: dados/cenarios_banca.json, dados/cenarios_banca_oi.json, dados/provas/questoes.csv, dados/disciplinas.json
"""
import json, csv, sys, collections, pathlib
R = pathlib.Path(__file__).resolve().parent.parent.as_posix() + "/"  # raiz do projeto (funciona com \ e /)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import configuracao as cfg  # noqa: E402  (parâmetros em config/)
import modelo_pcto  # noqa: E402  (regras do PC-TO, as mesmas do construir_cenarios)
CFG_D, CFG_O = cfg.cenarios("delegado"), cfg.cenarios("oi")
OUT = sys.argv[1]
disc = {d["codigo"]: d["nome"] for d in json.load(open(R + "dados/disciplinas.json", encoding="utf-8"))}

def cen(f):
    d = json.load(open(R + f, encoding="utf-8")); L = d["cenarios"] if isinstance(d, dict) else d
    return {c["id"]: {i["codigo"]: i["esp100"] for i in c["itens"]} for c in L}
CD = cen("dados/cenarios_banca.json"); CO = cen("dados/cenarios_banca_oi.json")

def alloc(pct, T, minq=0.5):
    q = {k: v * T / 100 for k, v in pct.items()}
    big = {k: v for k, v in q.items() if v >= minq}
    tot = sum(big.values()); big = {k: v * T / tot for k, v in big.items()}
    fl = {k: int(v) for k, v in big.items()}; rest = T - sum(fl.values())
    for k in sorted(big, key=lambda k: (-(big[k] - fl[k]), k))[:rest]: fl[k] += 1  # desempate pelo código: mesmo quadro em toda execução
    return fl, {k: round(v, 1) for k, v in q.items() if v < minq}
def blend(a, b, wa):
    ks = sorted(set(a) | set(b)); return {k: wa * a.get(k, 0) + (1 - wa) * b.get(k, 0) for k in ks}
def mean(ds):
    ks = sorted(set().union(*ds)); return {k: sum(d.get(k, 0) for d in ds) / len(ds) for k in ks}

def faixa(p): return cfg.faixa(p)

def tabela(pct, T, cenarios, ALL, rec, presrec=None, nrec=None, minq=0.5):
    fl, peq = alloc(pct, T, minq)
    rows = []
    for k, q in sorted(fl.items(), key=lambda kv: (-kv[1], kv[0])):
        vals = [cenarios[c].get(k, 0) * T / 100 for c in cenarios]
        rows.append(dict(c=k, nome=disc.get(k, k), q=q, pct=round(q * 100 / T, 1), faixa=faixa(q * 100 / T),
                         min=round(min(vals)), max=round(max(vals)),
                         pres=sum(1 for c in cenarios if cenarios[c].get(k, 0) > 0), n=len(cenarios),
                         presrec=(presrec[k] if presrec is not None and k in presrec else (0 if presrec is not None else sum(1 for c in rec if ALL[c].get(k, 0) > 0))), nrec=(nrec or len(rec))))
    return rows, [dict(c=k, nome=disc.get(k, k), q=v) for k, v in sorted(peq.items(), key=lambda kv: (-kv[1], kv[0]))]

# ---------- Delegado (100 questões)
PD = CFG_D["previsao"]
rec_d = PD["recentes"]
T_D = CFG_D["total_prova_pcto"]
hist_d = [k for k in CD if k.startswith("CEBRASPE_") and k != PD["media"]]
_cont = collections.defaultdict(collections.Counter)
for _r in csv.DictReader(open(R + "dados/provas/questoes.csv", encoding="utf-8", newline="")):
    _cont[_r["prova_id"]][_r["disciplina"]] += 1
contar_prova = lambda pid: dict(_cont[pid])
# previsão Cebraspe 50/50 com a regra de presença 2025-26 (disciplinas sem presença saem e viram ressalva)
_presD, _ = modelo_pcto.presenca("delegado", contar_prova, CD)
D_pct, D_fora = modelo_pcto.aplicar_presenca(modelo_pcto.previsao_cebraspe("delegado", CD), _presD)
Drows, Dpeq = tabela(D_pct, T_D, {k: CD[k] for k in hist_d}, CD, rec_d, minq=PD["min_questoes"])
# ---------- Oficial Investigador (80 questões)
PO = CFG_O["previsao"]
T_O = CFG_O["total_prova_pcto"]
hist_o = [k for k in CO if k.startswith("CEBRASPE_") and k != PO["media"]]
_presO, _ = modelo_pcto.presenca("oi", contar_prova, CO)
O_pct, O_fora = modelo_pcto.aplicar_presenca(modelo_pcto.previsao_cebraspe("oi", CO), _presO)
# Presença das disciplinas nos 3 editais de 2026 de nível superior do Cebraspe (lidos em 17/11/2026):
# PC-MA OI (quadro por disciplina), PC-AL Agente/Escrivão (blocos 50+70 itens C/E) e PC-PE Agente/Escrivão (blocos 20+40).
# Legislação institucional e penal especial contam como presentes mesmo quando embutidas em outra disciplina (MA: no Administrativo; PE: no Penal).
ED26_OI = {uf: set(v) for uf, v in PO["presenca_editais_2026"].items() if not uf.startswith("_")}  # config/cenarios_oi.json
pres26 = collections.Counter(k for v in ED26_OI.values() for k in v)
# (filtro de presença já aplicado acima por modelo_pcto)  # ARQ não consta em nenhum edital de 2026: sai e o peso é redistribuído
Orows, Opeq = tabela(O_pct, T_O, {k: CO[k] for k in hist_o}, CO, PO["recentes"], presrec=pres26, nrec=len(ED26_OI), minq=PO["min_questoes"])

def comp(rows, T, cols, S):
    return {"cols": [{"id": i, "rot": r} for i, r in cols],
            "vals": {r["c"]: {i: round(S[i].get(r["c"], 0) * T / 100, 1) for i, _ in cols} for r in rows}}
compD = comp(Drows, T_D, [("CEBRASPE_MA26", "PC-MA 2026 (prova)"), ("CEBRASPE_PE26", "PC-PE 2026 (edital)"), ("CEBRASPE_DF26", "PC-DF 2026 (prova, 120 itens)"), ("CEBRASPE_CE25", "PC-CE 2025 (prova)"), ("AROEIRA_TO14", "PC-TO 2014 (Aroeira)")], CD)
compO = comp(Orows, T_O, [("CEBRASPE_MA26_OI", "PC-MA 2026 OI (edital)"), ("CEBRASPE_MEDIA_OI", "Média de 11 provas"), ("AROEIRA_TO14_AGT", "PC-TO 2014 Agente (Aroeira)")], CO)

# ---------- temas por disciplina
rows = [r for r in csv.DictReader(open(R + "dados/provas/questoes.csv", encoding="utf-8")) if r["banca"].lower().startswith("cebraspe")]
ROT = {"PCMA26_DEL": "MA 2026", "PCDF26_DEL": "DF 2026", "PCCE25_DEL": "CE 2025"}
def temas(prs, grupos, rot, generico):
    c = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, set()]))
    for r in rows:
        if r["grupo_cargo"] in grupos and (prs is None or r["prova_id"] in prs):
            if r["subtema"] in generico: continue
            x = c[r["disciplina"]][r["subtema"]]; x[0] += 1; x[1].add(rot(r))
    return {d: [{"t": k, "q": v[0], "p": sorted(v[1])} for k, v in sorted(s.items(), key=lambda kv: (-len(kv[1][1]), -kv[1][0]))[:9]] for d, s in c.items()}
GEN = {"Direito Penal", "Direito Administrativo", "Direito Constitucional", "Processo penal e investigação", "Criminologia", "Outros temas", "Medicina legal", "Direito Penal, parte geral e especial"}
tD = temas(set(ROT), {"delegado"}, lambda r: ROT[r["prova_id"]], GEN)
tO = temas(None, {"investigador_agente", "escrivao"}, lambda r: r["uf"] + " " + r["ano"], set())

# fontes
base = collections.OrderedDict()
for r in rows:
    b = base.setdefault(r["prova_id"], dict(id=r["prova_id"], uf=r["uf"], ano=r["ano"], g=r["grupo_cargo"], n=0)); b["n"] += 1
def pesoano(a):
    return cfg.recencia("Cebraspe", int(a))  # config/recencia.json
for b in base.values(): b["w"] = pesoano(b["ano"])
provasD = sorted([b for b in base.values() if b["g"] == "delegado"], key=lambda b: -int(b["ano"]))
provasO = sorted([b for b in base.values() if b["g"] != "delegado"], key=lambda b: -int(b["ano"]))

DADOS = {
  "delegado": dict(fora=[dict(c=k, nome=disc.get(k, k), pct=round(v, 2)) for k, v in sorted(D_fora.items(), key=lambda kv: -kv[1])], T=T_D, rows=Drows, peq=Dpeq, comp=compD, temas=tD, provas=provasD, n=len(hist_d), nrec=len(rec_d)),
  "oi": dict(fora=[dict(c=k, nome=disc.get(k, k), pct=round(v, 2)) for k, v in sorted(O_fora.items(), key=lambda kv: -kv[1])], T=T_O, rows=Orows, peq=Opeq, comp=compO, temas=tO, provas=provasO, n=len(hist_o), nrec=len(ED26_OI)),
}
html = open(R + "scripts/previsao_pcto_modelo.html", encoding="utf-8").read().replace("__DADOS__", json.dumps(DADOS, ensure_ascii=False))
open(OUT, "w", encoding="utf-8", newline="\n").write(html)
print("ok", OUT, len(html))
