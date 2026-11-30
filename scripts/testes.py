#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes de qualidade da base e dos painéis (seção 11 do CLAUDE.md). Só lê; nunca grava.

Uso:
  py -3 -X utf8 -I scripts/testes.py            # relatório; sai com 0 mesmo com falhas (linha de base)
  py -3 -X utf8 -I scripts/testes.py --estrito  # sai com 1 se houver FALHA (para bloquear a geração)

Status de cada teste:
  OK        verificado e correto
  FALHA     verificado e com problema (detalhe ao lado)
  PENDENTE  ainda não verificável: falta dado ou etapa (diz qual)
"""
import csv
import json
import os
import sys
import io
from collections import Counter, defaultdict

# Force UTF-8 output on Windows to avoid UnicodeEncodeError with special chars
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")
P = os.path.join(D, "provas")
TOL = 0.05            # tolerância para somas em pontos (ex.: 100 ± 0,05)
MAX_TEXTO = 200       # acima disso, um campo de classificação parece enunciado colado
with open(os.path.join(RAIZ, "config", "faixas.json"), encoding="utf-8") as _f:
    _FX = json.load(_f)
PARETO = tuple(_FX["pareto_nucleos"])   # cortes dos núcleos 1, 2 e 3 (seção 6), de config/faixas.json
ESTRELAS = _FX["estrelas"]

resultados = []       # (grupo, nome, status, detalhe)


def reg(grupo, nome, status, detalhe=""):
    resultados.append((grupo, nome, status, detalhe))


def ok_ou_falha(grupo, nome, problemas, amostra=5, ok_msg=""):
    if problemas:
        extra = f" (+{len(problemas) - amostra})" if len(problemas) > amostra else ""
        reg(grupo, nome, "FALHA", f"{len(problemas)}: " + "; ".join(map(str, problemas[:amostra])) + extra)
    else:
        reg(grupo, nome, "OK", ok_msg)


def ler_json(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


def ler_csv(*p):
    with open(os.path.join(*p), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- carga
provas = ler_json(P, "provas.json")
PV = {p["id"]: p for p in provas}
Q = ler_csv(P, "questoes.csv")
EST = ler_csv(P, "estrutura.csv")
DISC = {d["codigo"] for d in ler_json(D, "disciplinas.json")}
cont_prova = Counter(r["prova_id"] for r in Q)
cont_disc = Counter((r["prova_id"], r["disciplina"]) for r in Q)

# ---------------------------------------------------------------- 1. base de provas e questões
G = "Base"
ok_or = sorted(set(cont_prova) - set(PV))
ok_ou_falha(G, "toda prova de questoes.csv está em provas.json", ok_or)
ok_ou_falha(G, "toda prova de provas.json tem questões", sorted(set(PV) - set(cont_prova)))
ok_ou_falha(G, "n lido = total nas provas 'completa'",
            [f"{i}: {cont_prova[i]} de {p['n_questoes']}" for i, p in PV.items()
             if p.get("uso") == "completa" and cont_prova[i] != p["n_questoes"]],
            ok_msg=f"{sum(1 for p in provas if p.get('uso') == 'completa')} provas completas")
dup = [k for k, n in Counter((r["prova_id"], r["numero"]) for r in Q).items() if n > 1]
ok_ou_falha(G, "sem questão duplicada (prova + número)", dup)
ok_ou_falha(G, "disciplina de cada questão existe em disciplinas.json",
            sorted({r["disciplina"] for r in Q} - DISC))
ok_ou_falha(G, "sem disciplina OUT", [f"{r['prova_id']} q{r['numero']}" for r in Q if r["disciplina"] == "OUT"])

# ---------------------------------------------------------------- 2. gabaritos
G = "Gabarito"
ok_ou_falha(G, "toda questão tem gabarito",
            [f"{r['prova_id']} q{r['numero']}" for r in Q if not r["gabarito"].strip()])
ok_ou_falha(G, "toda questão tem situação do gabarito",
            [f"{r['prova_id']} q{r['numero']}" for r in Q if not r["gabarito_situacao"].strip()])
SIT, STA = ("definitivo", "preliminar", "oficial"), ("normal", "anulada")   # seção 9.1 (scripts/esquema.py)
ok_ou_falha(G, "colunas status e obs existem (seção 9.1)", [c for c in ("status", "obs") if Q and c not in Q[0]])
ok_ou_falha(G, "gabarito_situacao ∈ definitivo/preliminar/oficial",
            sorted({r["gabarito_situacao"] for r in Q} - set(SIT)))
ok_ou_falha(G, "status ∈ normal/anulada", sorted({r.get("status", "") for r in Q} - set(STA)))
ok_ou_falha(G, "status anulada ⇔ gabarito X",
            [f"{r['prova_id']} q{r['numero']}" for r in Q if (r.get("status") == "anulada") != (r["gabarito"].strip().upper() == "X")],
            ok_msg=f"{sum(1 for r in Q if r.get('status') == 'anulada')} anuladas")
ok_ou_falha(G, "provas.json: gabarito_situacao ∈ definitivo/preliminar/oficial",
            [f"{i}: {p.get('gabarito_situacao')!r}" for i, p in PV.items() if p.get("gabarito_situacao") not in SIT], amostra=20)
ok_ou_falha(G, "situação da prova = situação das questões",
            [f"{i}: prova {p.get('gabarito_situacao')} × questões {sorted({r['gabarito_situacao'] for r in Q if r['prova_id'] == i})}"
             for i, p in PV.items() if {r["gabarito_situacao"] for r in Q if r["prova_id"] == i} != {p.get("gabarito_situacao")}])

# ---------------------------------------------------------------- 3. sem enunciado (seção 2)
G = "Sem enunciado"
proibidas = [c for c in (Q[0].keys() if Q else []) if c.lower() in ("enunciado", "texto", "alternativas", "alternativa", "comando")]
ok_ou_falha(G, "sem colunas de enunciado/alternativas", proibidas)
longos = [f"{r['prova_id']} q{r['numero']} ({c}, {len(r[c])} car.)" for r in Q for c in ("subtema", "assunto") if len(r[c]) > MAX_TEXTO]
ok_ou_falha(G, f"subtema/assunto com até {MAX_TEXTO} caracteres", longos,
            ok_msg=f"maior assunto: {max((len(r['assunto']) for r in Q), default=0)} car.")
alt = [f"{r['prova_id']} q{r['numero']}" for r in Q if any(m in r["assunto"] for m in ("(A)", "(B)", "(C)", "(D)", "(E)"))]
ok_ou_falha(G, "assunto sem marcadores de alternativa", alt)

# ---------------------------------------------------------------- 4. mapa de calor = base
G = "Mapa de calor"
est = {(r["prova_id"], r["disciplina"]): int(r["n_questoes"]) for r in EST}
_tax_path = os.path.join(RAIZ, "config", "taxonomia.json")
EXC = ler_json(_tax_path).get("excecoes_estrutura", []) if os.path.exists(_tax_path) else []
cont_disc_est = Counter(cont_disc)
for x in EXC:   # exceção documentada: a base classifica pelo conteúdo, a estrutura segue o edital
    cont_disc_est[(x["prova"], x["disciplina_base"])] -= 1
    cont_disc_est[(x["prova"], x["disciplina_estrutura"])] += 1
cont_disc_est = +cont_disc_est
div = sorted(f"{k[0]}/{k[1]}: estrutura {est.get(k, 0)} × base {cont_disc.get(k, 0)}"
             for k in set(est) | set(cont_disc_est) if est.get(k, 0) != cont_disc_est.get(k, 0))
ok_ou_falha(G, "estrutura.csv = contagem do questoes.csv (com exceções documentadas)", div,
            ok_msg=f"{len(EXC)} exceção(ões) em config/taxonomia.json")

# ---------------------------------------------------------------- 5. entrada/ = base (trava da E2)
G = "Entrada"
dif_ent = []
ent_dir = os.path.join(RAIZ, "entrada")
por = defaultdict(dict)
for r in Q:
    por[r["prova_id"]][r["numero"]] = r
for nome in sorted(os.listdir(ent_dir)) if os.path.isdir(ent_dir) else []:
    if not nome.endswith(".csv") or nome == "modelo_questoes.csv":
        continue
    linhas = ler_csv(ent_dir, nome)
    # nome do arquivo -> id da prova: pcal21_escrivao.csv -> PCAL21_ESC
    base_nome, _, cargo = nome[:-4].partition("_")
    SUF = {"delegado": "DEL", "agente": "AGT", "escrivao": "ESC", "investigador": "INV"}
    alvo = base_nome.upper() + "_" + SUF.get(cargo, cargo.upper())
    if alvo not in por:
        dif_ent.append(f"{nome}: prova {alvo} não está na base")
        continue
    if len(linhas) != len(por[alvo]):
        dif_ent.append(f"{nome}: {len(linhas)} linhas × {len(por[alvo])} na base")
    n = sum(1 for l in linhas for c in ("disciplina", "subtema", "assunto", "gabarito", "gabarito_situacao", "status", "obs")
            if por[alvo].get(l["numero"], {}).get(c) != l[c])
    if n:
        dif_ent.append(f"{nome} × {alvo}: {n} campos diferentes")
ok_ou_falha(G, "entrada/*.csv igual à base", dif_ent)

# ---------------------------------------------------------------- 6. cenários e vistas
G = "Cenários"
for arq in ("cenarios_banca.json", "cenarios_banca_oi.json"):
    c = ler_json(D, arq)
    params = c["_meta"]["params"]
    somas, faixas = [], []
    for cen in c["cenarios"]:
        s = sum(i["esp100"] for i in cen["itens"])
        if abs(s - 100) > TOL * len(cen["itens"]):   # arredondamento de 2 casas por item
            somas.append(f"{cen['id']}: {s:.2f}")
        for i in cen["itens"]:
            if i.get("agregado") or cen.get("tipo_itens") == "blocos":
                continue
            esperada = "A" if i["esp100"] >= params["FAIXA_A"] else "B" if i["esp100"] >= params["FAIXA_B"] else "C"
            if i["faixa"] != esperada:
                faixas.append(f"{cen['id']}/{i['codigo']}: {i['faixa']}≠{esperada}")
    ok_ou_falha(G, f"{arq}: soma de cada cenário = 100", somas, ok_msg=f"{len(c['cenarios'])} cenários")
    ok_ou_falha(G, f"{arq}: faixa coerente com os cortes", faixas)

# ---------------------------------------------------------------- 6b. regras do PC-TO (seção 5)
G = "PC-TO (seção 5)"
for arq, cfg_arq, suf in (("cenarios_banca.json", "cenarios_delegado.json", ""), ("cenarios_banca_oi.json", "cenarios_oi.json", "_OI")):
    CEN = {c["id"]: c for c in ler_json(D, arq)["cenarios"]}
    conf = ler_json(RAIZ, "config", cfg_arq)
    total = conf["total_prova_pcto"]
    outro = set(conf["hipotese_pcto"].get("conteudo_de_outro_estado", {}).get("disciplinas", []))
    for cid in ("CEBRASPE" + suf, "PCTO_HIPOTESE" + suf):
        c = CEN.get(cid)
        if c is None:
            reg(G, f"{arq}: cenário {cid} existe", "FALHA", "não encontrado")
            continue
        s = sum(i["esp"] for i in c["itens"])
        ok_ou_falha(G, f"{cid}: soma das esperadas = {total}", [f"{s:.2f}"] if abs(s - total) > 0.05 else [])
        dentro = {i["codigo"] for i in c["itens"]}
        fora = {x["codigo"] for x in c.get("fora_do_numero", [])}
        ok_ou_falha(G, f"{cid}: conteúdo de outro estado fora do número", sorted(dentro & outro))
        ok_ou_falha(G, f"{cid}: retirada não reaparece no número e tem ressalva",
                    sorted(dentro & fora) + [x["codigo"] for x in c.get("fora_do_numero", []) if not x.get("ressalva")])
for h, cargo, padrao in (("radar_delegado_multibanca.html", "delegado", "PCTO_HIPOTESE"), ("radar_oficial_investigador_multibanca.html", "oi", "PCTO_HIPOTESE_OI")):
    caminho = os.path.join(RAIZ, "paineis", h)
    if not os.path.exists(caminho):
        continue
    t = open(caminho, encoding="utf-8").read()
    import re as _re
    X = json.loads(_re.search(r'<script type="application/json" id="dados">(.*?)</script>', t, _re.S).group(1))
    ok_ou_falha(G, f"{h}: Aroeira fora do cenário misto", [c for c in X["cfg"]["completos"] if "AROEIRA" in c])
    _ids = {c["id"] for c in X["cenarios"]}
    ok_ou_falha(G, f"{h}: todo cenário citado em ufs/completos/comparar existe",
                [i for i in [u[2] for u in X["cfg"]["ufs"]] + X["cfg"]["completos"] + X["cfg"]["comparar"] if i != "MISTO" and i not in _ids])
    ok_ou_falha(G, f"{h}: TO abre no cenário {padrao}", [] if [u for u in X["cfg"]["ufs"] if u[0] == "TO"][0][2] == padrao else ["outro cenário"])
    ok_ou_falha(G, f"{h}: nota local cita a Lei 3.461/2019", [] if "3.461/2019" in t else ["ausente"])

# ---------------------------------------------------------------- 7. assuntos: Pareto, núcleos, estrelas
G = "Assuntos"
for arq in ("assuntos_delegado.json", "assuntos_policia_civil.json"):
    A = ler_json(P, arq)
    tot = sum(a["indice"] for a in A) or 1
    A = sorted(A, key=lambda a: a["ranking"])
    mono, nuc, est_, ac = [], [], [], 0.0
    for a in A:
        antes = ac
        ac += a["indice"] / tot
        if abs(ac - a["acumulado"]) > 0.002:
            mono.append(f"#{a['ranking']}: {a['acumulado']} × calc {ac:.4f}")
        esperado = 1 if antes < PARETO[0] else 2 if antes < PARETO[1] else 3 if antes < PARETO[2] else 4
        if a["nucleo"] != esperado:
            nuc.append(f"#{a['ranking']} {a['assunto']}: {a['nucleo']}≠{esperado}")
        e3, e2 = ESTRELAS["tres"], ESTRELAS["duas"]
        e = "★★★" if a["provas"] >= e3["provas_min"] or a["indice"] >= e3["indice_min"] else "★★" if a["provas"] >= e2["provas_min"] or a["indice"] >= e2["indice_min"] else "★"
        if a["prioridade"] != e:
            est_.append(f"{a['assunto']}: {a['prioridade']}≠{e}")
    ok_ou_falha(G, f"{arq}: acumulado de Pareto monótono e chega a 1", mono + ([] if abs(ac - 1) < 0.002 else [f"final {ac:.4f}"]))
    ok_ou_falha(G, f"{arq}: núcleos conforme cortes 50/66,7/80%", nuc)
    ok_ou_falha(G, f"{arq}: estrelas conforme regra", est_)
    ok_ou_falha(G, f"{arq}: sem assunto duplicado",
                [k for k, n in Counter((a["disciplina"], a["assunto"]) for a in A).items() if n > 1])
    ok_ou_falha(G, f"{arq}: sem disciplina OUT", [a["assunto"] for a in A if a["disciplina"] == "OUT"])

# ---------------------------------------------------------------- 7b. config/ (seção 4: parâmetros fora do código)
G = "Config"
CFGD = os.path.join(RAIZ, "config")
if os.path.isdir(CFGD):
    rec = ler_json(CFGD, "recencia.json")
    ok_ou_falha(G, "toda prova FGV/Cebraspe tem peso de recência para o ano da prova",
                [f"{i} ({p['banca']} {p['ano']})" for i, p in PV.items() if p["banca"] in rec and str(p["ano"]) not in rec[p["banca"]]])
    pcg = ler_json(CFGD, "pesos_cargo.json")
    def _pc(b, g):
        return pcg.get("excecoes_por_banca", {}).get(b, {}).get(g, pcg["padrao"].get(g))
    ok_ou_falha(G, "peso_cargo de provas.json = config/pesos_cargo.json",
                [f"{i}: {p['peso_cargo']} × {_pc(p['banca'], p['grupo_cargo'])}" for i, p in PV.items()
                 if p["banca"] in ("FGV", "Cebraspe") and p["peso_cargo"] != _pc(p["banca"], p["grupo_cargo"])])
    lst = []
    for arq in ("cenarios_delegado.json", "cenarios_oi.json"):
        for x in ler_json(CFGD, arq)["provas_cebraspe"]:
            p = PV.get(x["id"])
            if p is None:
                lst.append(f"{x['id']}: não está em provas.json")
            elif (p["ano"], p["n_questoes"]) != (x["ano_prova"], x["total"]):
                lst.append(f"{x['id']}: config {x['ano_prova']}/{x['total']} × provas.json {p['ano']}/{p['n_questoes']}")
    ok_ou_falha(G, "listas de config/cenarios_*.json batem com provas.json (ano e total)", lst)
    fm = []
    for arq in ("cenarios_delegado.json", "cenarios_oi.json"):
        for x in ler_json(CFGD, arq)["provas_cebraspe"]:
            esperado = "ce" if x["formato_rotulo"] == "Certo/errado" else "mc"
            real = (PV.get(x["id"]) or {}).get("formato") or ""
            if not real.startswith(esperado):
                fm.append(f"{x['id']}: config {x['formato_rotulo']} × provas.json {real}")
    ok_ou_falha(G, "formato_rotulo da config = formato de provas.json", fm)
    fx = ler_json(CFGD, "faixas.json")["faixas"]
    ok_ou_falha(G, "cortes de faixa dos cenários gravados = config/faixas.json",
                [arq for arq in ("cenarios_banca.json", "cenarios_banca_oi.json")
                 if (ler_json(D, arq)["_meta"]["params"]["FAIXA_A"], ler_json(D, arq)["_meta"]["params"]["FAIXA_B"]) != (fx["A"], fx["B"])])
else:
    reg(G, "config/ existe", "FALHA", "pasta config/ não encontrada")

# ---------------------------------------------------------------- 8. painéis (seção 2)
G = "Painéis"
pdir = os.path.join(RAIZ, "paineis")
htmls = sorted(f for f in os.listdir(pdir) if f.endswith(".html")) if os.path.isdir(pdir) else []
sem_aviso, cdn = [], []
for h in htmls:
    t = open(os.path.join(pdir, h), encoding="utf-8").read()
    if not ("sem vínculo" in t and "Cebraspe" in t and "garantia" in t):
        sem_aviso.append(h)
    if "fonts.googleapis" in t or "<script src=" in t:
        cdn.append(h)
ok_ou_falha(G, "aviso 'sem vínculo' e 'não é garantia' no rodapé", sem_aviso)
ok_ou_falha(G, "sem dependência de CDN (fontes ou scripts externos)", cdn)

# ---------------------------------------------------------------- 9. ainda não verificáveis
G = "Pendentes"
letras = defaultdict(set)
for r in Q:
    if r.get("status") != "anulada":
        letras[r["prova_id"]].add(r["gabarito"].strip().upper())
def _fmt(ls):
    if ls and ls <= {"C", "E"} and len(ls) == 2: return "ce"
    if ls <= set("ABCDE") and "E" in ls: return "mc5"
    if ls <= set("ABCD") and "D" in ls: return "mc4"
    return None
G = "Provas (9.1)"
ok_ou_falha(G, "formato ∈ ce/mc5/mc4 em todas as provas", [f"{i}: {p.get('formato')!r}" for i, p in PV.items() if p.get("formato") not in ("ce", "mc5", "mc4")])
ok_ou_falha(G, "formato coerente com as letras do gabarito", [f"{i}: {p.get('formato')} × letras {''.join(sorted(letras[i]))}" for i, p in PV.items() if p.get("formato") != _fmt(letras[i])])
ok_ou_falha(G, "ano_prova = ano", [i for i, p in PV.items() if p.get("ano_prova") != p.get("ano")])
ok_ou_falha(G, "ano_edital <= ano_prova", [f"{i}: {p['ano_edital']} > {p['ano_prova']}" for i, p in PV.items() if p.get("ano_edital") and p["ano_edital"] > p.get("ano_prova", 0)])
sem_ed = [i for i, p in PV.items() if not p.get("ano_edital")]
reg(G, "ano_edital com fonte", "PENDENTE" if sem_ed else "OK", (f"{len(sem_ed)} provas sem fonte (lacuna registrada): " + ", ".join(sem_ed)) if sem_ed else "")
G = "Biblioteca (9.3-9.5)"
_pgp = os.path.join(P, "paginas.csv")
_PG = {(r["prova_id"], int(r["numero"])): r for r in ler_csv(_pgp)} if os.path.exists(_pgp) else {}
_com_link = [i for i, p in PV.items() if p.get("url_caderno") or p.get("partes")]
_sem_link = [i for i in PV if i not in _com_link]
ok_ou_falha(G, "nº de questões com pg = n (provas com caderno)", [f"{i}: {sum(1 for r in Q if r['prova_id'] == i and (i, int(r['numero'])) in _PG)} de {cont_prova[i]}" for i in _com_link
                                                                  if sum(1 for r in Q if r["prova_id"] == i and (i, int(r["numero"])) in _PG) != cont_prova[i]])
reg(G, "provas sem caderno na base", "PENDENTE" if _sem_link else "OK", ("lacuna registrada: " + ", ".join(_sem_link)) if _sem_link else "")
ok_ou_falha(G, "página só em questão da base", [k for k in _PG if (k[0], str(k[1])) not in {(r["prova_id"], r["numero"]) for r in Q}])
_mono = []
for (_i, _n), _r in _PG.items():
    _ant = _PG.get((_i, _n - 1))
    if _ant and _ant["parte"] == _r["parte"] and int(_ant["pg"]) > int(_r["pg"]):
        _mono.append(f"{_i} {_n}")
ok_ou_falha(G, "página não decresce dentro da parte", _mono)
ok_ou_falha(G, "ida × volta: divergência só se conferida à mão", [f"{k[0]} {k[1]}" for k, r in _PG.items() if r["conferencia"] == "divergente"])
_bibp = os.path.join(P, "biblioteca.json")
_BIB = ler_json(_bibp) if os.path.exists(_bibp) else []
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
import biblioteca as _bibm  # noqa: E402
_esp = {(a["prova_id"], a["url"]) for a in _bibm.arquivos()}
_tem = {(r["prova_id"], r["url"]) for r in _BIB}
ok_ou_falha(G, "registro da biblioteca = arquivos listados na base", [f"falta {k}" for k in _esp - _tem] + [f"sobra {k}" for k in _tem - _esp])
ok_ou_falha(G, "links só de domínio oficial", [r["url"] for r in _BIB if not _bibm.dominio_ok(r["url"])])
ok_ou_falha(G, "tamanho e SHA-256 registrados", [r["arquivo"] for r in _BIB if not r.get("bytes") or len(r.get("sha256", "")) != 64])
if os.path.isdir(os.path.join(RAIZ, "provas")):
    ok_ou_falha(G, "cópia local confere com o registro (tamanho)", [r["arquivo"] for r in _BIB if not os.path.exists(os.path.join(RAIZ, r["arquivo"]))
                                                                   or os.path.getsize(os.path.join(RAIZ, r["arquivo"])) != r["bytes"]])
_nv = [r["url"] for r in _BIB if not r.get("ultima_verificacao")]
_ruins = [f"{r['situacao']}: {r['url']}" for r in _BIB if r.get("situacao") not in (None, "ok")]
ok_ou_falha(G, "links oficiais respondem e tamanhos conferem (última verificação)", _ruins + [f"não verificado: {u}" for u in _nv],
            ok_msg=f"verificados em {max((r.get('ultima_verificacao', '') for r in _BIB), default='?')}; rodar verificar_links.py para atualizar")
ok_ou_falha(G, "cópia no Drive registrada", [r["arquivo"] for r in _BIB if not r.get("drive")])
if os.path.exists(_tax_path):
    G = "Taxonomia"
    TX = ler_json(_tax_path)["disciplinas"]
    nomes = {d: set(v["assuntos"]) | {s for a in v["assuntos"].values() for s in a.get("sinonimos", [])} for d, v in TX.items()}
    ok_ou_falha(G, "toda disciplina da taxonomia existe em disciplinas.json e vice-versa",
                sorted(set(TX) ^ DISC))
    ok_ou_falha(G, "todo subtema da base existe na taxonomia",
                sorted({f"{r['disciplina']}/{r['subtema']}" for r in Q if r["subtema"] not in nomes.get(r["disciplina"], set())}), amostra=10,
                ok_msg=f"{sum(len(v['assuntos']) for v in TX.values())} subtemas")
    falta_rank = []
    for arq in ("assuntos_delegado.json", "assuntos_policia_civil.json"):
        falta_rank += [f"{arq}: {a['disciplina']}/{a['assunto']}" for a in ler_json(P, arq) if a["assunto"] not in nomes.get(a["disciplina"], set())]
    ok_ou_falha(G, "todo assunto dos rankings existe na taxonomia", falta_rank)
    dup = []
    for d, v in TX.items():
        vistos = Counter(list(v["assuntos"]) + [s for a in v["assuntos"].values() for s in a.get("sinonimos", [])])
        dup += [f"{d}/{k}" for k, n in vistos.items() if n > 1]
    ok_ou_falha(G, "sem nome repetido entre subtemas e sinônimos", dup)
    sem_uso = sorted(f"{d}/{a}" for d, v in TX.items() for a in v["assuntos"] if not any(r["disciplina"] == d and r["subtema"] == a for r in Q))
    ok_ou_falha(G, "todo subtema da taxonomia é usado na base", sem_uso, amostra=10)
    prov = [f"{d}/{a}" for d, v in TX.items() for a, x in v["assuntos"].items() if x.get("provisorio_bloco")]
    G = "Pendentes"
    reg(G, "subtemas sem classificação item a item", "PENDENTE" if prov else "OK",
        f"{len(prov)} provisórios (6 provas Cebraspe de Delegado por bloco; E8)" if prov else "")
else:
    reg(G, "todo assunto existe em config/taxonomia.json", "PENDENTE", "config/taxonomia.json não existe (E6)")

# ---------------------------------------------------------------- radares do PC-TO (E9, seções 6, 8, 10 e 11)
import re as _re2
G = "Radares PC-TO"
_cortes = ler_json(os.path.join(RAIZ, "config", "faixas.json"))
_c1, _c2, _c3 = _cortes["pareto_nucleos"]
_est = _cortes["estrelas"]
for _arq, _grupos, _tot in (("radar_pcto_delegado.html", {"delegado"}, 100),
                            ("radar_pcto_oi.html", {"investigador_agente", "escrivao", "papiloscopista", "policia_judicial"}, 80)):
    _caminho = os.path.join(RAIZ, "paineis", _arq)
    if not os.path.exists(_caminho):
        reg(G, f"{_arq} existe", "FALHA", "rode scripts/gerar_radar.py")
        continue
    _m = _re2.search(r'<script type="application/json" id="dados">(.*?)</script>', open(_caminho, encoding="utf-8").read(), _re2.S)
    X = json.loads(_m.group(1).replace("<\\/", "</"))
    _cen = {c["id"]: c for c in X["cenarios"]}
    _h = _cen[X["hipotese"]]
    ok_ou_falha(G, f"{_arq}: hipótese soma {_tot} questões", [] if abs(sum(i["esp"] for i in _h["itens"]) - _tot) < 0.05 and _h["total"] == _tot else [f"soma {sum(i['esp'] for i in _h['itens']):.2f}"])
    _qc = [r for r in Q if r["grupo_cargo"] in _grupos]
    ok_ou_falha(G, f"{_arq}: base do painel = questões do cargo na base", [] if len(X["base"]) == len(_qc) else [f"{len(X['base'])} × {len(_qc)}"])
    _pv_ids = [pp["id"] for pp in X["provas"]]
    ok_ou_falha(G, f"{_arq}: p. N do painel = paginas.csv", [f"{_pv_ids[b[0]]} {b[1]}: {b[8]}" for b in X["base"]
                                                             if b[8] != (int(_PG[(_pv_ids[b[0]], b[1])]["pg"]) if (_pv_ids[b[0]], b[1]) in _PG else None)])
    _probs = defaultdict(list)
    for _b, _L in X["assuntos"].items():
        _ac = [a["acum"] for a in _L]
        if any(y < x - 1e-9 for x, y in zip(_ac, _ac[1:])) or abs(_ac[-1] - 1) > 1e-3:
            _probs["pareto"].append(_b)
        _ant = 0.0
        for a in _L:
            _n = 1 if _ant < _c1 else 2 if _ant < _c2 else 3 if _ant < _c3 else 4
            if a["nucleo"] != _n: _probs["nucleo"].append(f"{_b}/{a['sub']}")
            _e = "★★★" if a["provas"] >= _est["tres"]["provas_min"] or a["indice"] >= _est["tres"]["indice_min"] else "★★" if a["provas"] >= _est["duas"]["provas_min"] or a["indice"] >= _est["duas"]["indice_min"] else "★"
            if a["prio"] != _e: _probs["estrela"].append(f"{_b}/{a['sub']}")
            if a["n"] != len(a["recortes"]) or a["n"] != sum(x[1] for x in a["por_prova"]): _probs["contagem"].append(f"{_b}/{a['sub']}")
            for i in a["recortes"]:
                r = X["base"][i]
                if r[2] != a["disc"] or r[3] != a["sub"]: _probs["recorte"].append(f"{_b}/{a['sub']}")
                if X["provas"][r[0]]["uf"] != "TO" and r[2] == "REG": _probs["regional"].append(f"{_b}/{a['sub']}")
            _ant = a["acum"]
        _k = [(a["disc"], a["sub"]) for a in _L]
        if len(_k) != len(set(_k)): _probs["duplicado"].append(_b)
    ok_ou_falha(G, f"{_arq}: Pareto monótono e chega a 1, por banca", _probs["pareto"])
    ok_ou_falha(G, f"{_arq}: núcleos conforme cortes e estrelas conforme regra", _probs["nucleo"] + _probs["estrela"], amostra=5)
    ok_ou_falha(G, f"{_arq}: contagens e recortes completos batem com a base", _probs["contagem"] + _probs["recorte"] + _probs["duplicado"])
    ok_ou_falha(G, f"{_arq}: sem conteúdo regional de outro estado no ranking", _probs["regional"])
    _bq = {(r["prova_id"], int(r["numero"])): r["assunto"] for r in Q}
    ok_ou_falha(G, f"{_arq}: recorte sem corte de texto (igual ao da base)",
                [f"{X['provas'][r[0]]['id']} q{r[1]}" for r in X["base"] if _bq.get((X["provas"][r[0]]["id"], r[1])) != r[4]])
    _k = X["comparativo"]
    _cods = {a["disc"] for L in X["assuntos"].values() for a in L}
    ok_ou_falha(G, f"{_arq}: comparativo soma 100 por banca; Spearman e Jaccard sobre a mesma lista",
                ([f"soma {_k['soma']}"] if abs(_k["soma"]["fgv"] - 100) > 0.1 or abs(_k["soma"]["ceb"] - 100) > 0.1 else [])
                + (["Spearman ausente"] if _k["spearman"] is None else [])
                + ([f"Jaccard: {sorted({j['c'] for j in _k['jaccard']} ^ _cods)}"] if {j["c"] for j in _k["jaccard"]} != _cods else []))
    ok_ou_falha(G, f"{_arq}: intervalos com mín ≤ máx", [c for c, v in X["intervalos"].items() if v[0] > v[1]])

# Filtros vinculados (seção 10.4): roda scripts/testes_filtros.js numa cópia de cada radar no Chrome sem janela.
def _chrome():
    import shutil
    for c in (os.environ.get("CHROME", ""), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", shutil.which("chrome") or "",
              shutil.which("google-chrome") or "", shutil.which("chromium") or ""):
        if c and os.path.exists(c):
            return c
    return None


G = "Backtest (4.7)"
_bt = os.path.join(D, "backtest.json")
if not os.path.exists(_bt) or not os.path.exists(os.path.join(RAIZ, "docs", "backtest.md")):
    reg(G, "backtest.json e docs/backtest.md existem", "FALHA", "rode scripts/backtest.py")
else:
    _b = ler_json(_bt)
    ok_ou_falha(G, "recálculo reproduz CEBRASPE_MEDIA (dif. máx. < 0,05 ponto)", [] if _b["reproducao"]["CEBRASPE_MEDIA_max_dif"] < 0.05 else [_b["reproducao"]])
    ok_ou_falha(G, "backtest usa a mistura atual de config/", [c for c in ("delegado", "oi") if _b["peso_cebraspe_atual"][c] != ler_json(os.path.join(RAIZ, "config", f"cenarios_{c}.json"))["hipotese_pcto"]["peso_cebraspe"]])
    ok_ou_falha(G, "erro por mistura entre 0 e 100", [c for c in ("delegado", "oi") for v in _b["resultados"][c]["principal"]["media"].values() if not 0 <= v <= 100])

G = "Filtros (10.4)"
_cr = _chrome()
_hub = os.path.join(RAIZ, "paineis", "index.html")
ok_ou_falha(G, "página inicial paineis/index.html existe e aponta para os dois radares",
            [] if os.path.exists(_hub) and all(a in open(_hub, encoding="utf-8").read() for a in ("radar_pcto_delegado.html", "radar_pcto_oi.html")) else ["rode scripts/gerar_radar.py"])
_fc = ler_json(os.path.join(RAIZ, "config", "filtros.json"))
ok_ou_falha(G, "config/filtros.json: matriz com as 9 abas e os 7 filtros",
            [k for k in ("ranking_disciplinas", "assuntos_recorrentes", "pareto", "mapa_calor", "plano_horas", "base_questoes", "comparativo", "biblioteca", "planejador")
             if set(_fc["matriz"].get(k, {})) != {"cenario_banca", "disciplina", "faixa", "nucleo", "prova", "prioridade", "assunto"}])
if not _cr:
    reg(G, "filtros: linhas = contador; hash restaura estado", "PENDENTE", "Chrome não encontrado (defina CHROME=<caminho>)")
else:
    import subprocess
    import tempfile
    _js = open(os.path.join(RAIZ, "scripts", "testes_filtros.js"), encoding="utf-8").read()
    with tempfile.TemporaryDirectory() as _tmp:
        for _arq in ("radar_pcto_delegado.html", "radar_pcto_oi.html"):
            _t = open(os.path.join(RAIZ, "paineis", _arq), encoding="utf-8").read()
            _t = _t.replace("<head>", "<head><script>window.__err=[];addEventListener('error',e=>__err.push(String(e.message)));</script>", 1)
            _t = _t.replace("</body>", "<script>" + _js + "</script></body>", 1)
            _c = os.path.join(_tmp, _arq)
            open(_c, "w", encoding="utf-8").write(_t)
            try:
                _out = subprocess.run([_cr, "--headless=new", "--disable-gpu", "--dump-dom", "--virtual-time-budget=8000",
                                       "--user-data-dir=" + os.path.join(_tmp, "perfil"), "file:///" + _c.replace("\\", "/")],
                                      capture_output=True, timeout=180).stdout.decode("utf-8", "replace")
            except Exception as _e:  # noqa: BLE001
                reg(G, f"{_arq}: execução no Chrome", "FALHA", str(_e)[:100])
                continue
            _m = _re2.search(r'<pre id="teste-filtros">(.*?)</pre>', _out, _re2.S)
            if not _m:
                reg(G, f"{_arq}: execução no Chrome", "FALHA", "o teste não produziu resultado")
                continue
            import html as _html
            _r = json.loads(_html.unescape(_m.group(1)))
            ok_ou_falha(G, f"{_arq}: sem erro de JavaScript", _r["erros"])
            for _nome, _ok, _det in _r["res"]:
                reg(G, f"{_arq}: {_nome}", "OK" if _ok else "FALHA", "" if _ok else _det)

# Planejador (seção 10.3): scripts/testes_planejador.js numa cópia de paineis/planejador.html
G = "Planejador (10.3)"
_pl = os.path.join(RAIZ, "paineis", "planejador.html")
if not os.path.exists(_pl):
    reg(G, "planejador.html existe", "FALHA", "rode scripts/gerar_planejador.py")
elif not _cr:
    reg(G, "regras do cronograma", "PENDENTE", "Chrome não encontrado (defina CHROME=<caminho>)")
else:
    import html as _html
    import subprocess
    import tempfile
    _t = open(_pl, encoding="utf-8").read()
    _dp = json.loads(_re2.search(r'<script type="application/json" id="dados">(.*?)</script>', _t, _re2.S).group(1).replace("<\\/", "</"))
    _txt = json.dumps(_dp, ensure_ascii=False)
    ok_ou_falha(G, "planejador sem dados pessoais embutidos (progresso e materiais só no navegador)",
                [k for k in ('"estados"', '"acertos"', '"feitos"', '"materiais/') if k in _txt])
    ok_ou_falha(G, "planejador usa os mesmos assuntos e núcleos dos radares",
                [c for c, (arq, _) in {"delegado": ("radar_pcto_delegado.html", 0), "oi": ("radar_pcto_oi.html", 0)}.items()
                 if [[a["disc"], a["sub"], a["nucleo"], a["rank"]] for a in json.loads(_re2.search(r'<script type="application/json" id="dados">(.*?)</script>',
                     open(os.path.join(RAIZ, "paineis", arq), encoding="utf-8").read(), _re2.S).group(1).replace("<\\/", "</"))["assuntos"]["Cebraspe"]]
                 != [x[:4] for x in _dp["cargos"][c]["ass"]["Cebraspe"]]])
    _js2 = open(os.path.join(RAIZ, "scripts", "testes_planejador.js"), encoding="utf-8").read()
    _t = _t.replace("<head>", "<head><script>window.__err=[];addEventListener('error',e=>__err.push(String(e.message)));</script>", 1)
    _t = _t.replace("</body>", "<script>" + _js2 + "</script></body>", 1)
    with tempfile.TemporaryDirectory() as _tmp:
        _c = os.path.join(_tmp, "planejador.html")
        open(_c, "w", encoding="utf-8").write(_t)
        try:
            _out = subprocess.run([_cr, "--headless=new", "--disable-gpu", "--dump-dom", "--virtual-time-budget=10000",
                                   "--user-data-dir=" + os.path.join(_tmp, "perfil"), "file:///" + _c.replace("\\", "/")],
                                  capture_output=True, timeout=240).stdout.decode("utf-8", "replace")
            _m = _re2.search(r'<pre id="teste-plan">(.*?)</pre>', _out, _re2.S)
        except Exception as _e:  # noqa: BLE001
            _m = None
        if not _m:
            reg(G, "execução no Chrome", "FALHA", "o teste não produziu resultado")
        else:
            _r = json.loads(_html.unescape(_m.group(1)))
            ok_ou_falha(G, "sem erro de JavaScript", _r["erros"])
            for _nome, _ok, _det in _r["res"]:
                reg(G, _nome, "OK" if _ok else "FALHA", "" if _ok else _det)

# Approval OS: testa sincronização com o Planejador, diagnóstico inicial e período completo
G = "Approval OS"
_ao = os.path.join(RAIZ, "paineis", "approval_os.html")
if not os.path.exists(_ao):
    reg(G, "approval_os.html existe", "FALHA", "rode scripts/gerar_approval_os.py")
elif not _cr:
    reg(G, "integração com o Planejador", "PENDENTE", "Chrome não encontrado (defina CHROME=<caminho>)")
else:
    import html as _html
    import subprocess
    import tempfile
    _t = open(_ao, encoding="utf-8").read()
    _js = open(os.path.join(RAIZ, "scripts", "testes_approval.js"), encoding="utf-8").read()
    _t = _t.replace("<head>", "<head><script>window.__err=[];addEventListener('error',e=>__err.push(String(e.message)));</script>", 1)
    _t = _t.replace("</body>", "<script>" + _js + "</script></body>", 1)
    with tempfile.TemporaryDirectory() as _tmp:
        _c = os.path.join(_tmp, "approval_os.html")
        open(_c, "w", encoding="utf-8").write(_t)
        try:
            _out = subprocess.run([_cr, "--headless=new", "--disable-gpu", "--dump-dom", "--virtual-time-budget=10000",
                                   "--user-data-dir=" + os.path.join(_tmp, "perfil"), "file:///" + _c.replace("\\", "/")],
                                  capture_output=True, timeout=240).stdout.decode("utf-8", "replace")
            _m = _re2.search(r'<pre id="teste-approval">(.*?)</pre>', _out, _re2.S)
        except Exception as _e:  # noqa: BLE001
            _m = None
        if not _m:
            reg(G, "execução no Chrome", "FALHA", "o teste não produziu resultado")
        else:
            _r = json.loads(_html.unescape(_m.group(1)))
            ok_ou_falha(G, "sem erro de JavaScript", _r["erros"])
            for _nome, _ok, _det in _r["res"]:
                reg(G, _nome, "OK" if _ok else "FALHA", "" if _ok else _det)

# ---------------------------------------------------------------- relatório
largura = max(len(n) for _, n, _, _ in resultados)
grupo_atual = None
for g, n, s, d in resultados:
    if g != grupo_atual:
        print(f"\n[{g}]")
        grupo_atual = g
    print(f"  {s:8} {n:{largura}}  {d}".rstrip())
c = Counter(s for _, _, s, _ in resultados)
print(f"\nResumo: {c['OK']} OK, {c['FALHA']} FALHA, {c['PENDENTE']} PENDENTE (de {len(resultados)} testes)")
if "--estrito" in sys.argv[1:] and c["FALHA"]:
    sys.exit(1)
