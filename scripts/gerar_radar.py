#!/usr/bin/env python3
"""Gera os radares do PC-TO 2026 (seções 10.0 a 10.2 do CLAUDE.md), HTML autossuficiente que abre sem internet:

  py -3 -X utf8 -I scripts/gerar_radar.py            # os dois cargos
  py -3 -X utf8 -I scripts/gerar_radar.py delegado   # paineis/radar_pcto_delegado.html
  py -3 -X utf8 -I scripts/gerar_radar.py oi         # paineis/radar_pcto_oi.html

Rode antes scripts/construir_cenarios.py. Cálculos de assuntos, comparativo, intervalos e selo em motor_radar.py
(o mesmo código para os dois cargos); regras do PC-TO em modelo_pcto.py; parâmetros em config/.
Os radares multibanca antigos (seletor por estado) continuam em gerar_radar_multibanca.py.
"""
import json
import os
import sys
from collections import Counter
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import configuracao as cfg  # noqa: E402
import modelo_pcto  # noqa: E402
import motor_radar as m  # noqa: E402
import biblioteca as bib  # noqa: E402

RAIZ = cfg.RAIZ
D = os.path.join(RAIZ, "dados")

NOTA_LOCAL = ("No Tocantins, o estatuto vigente da Polícia Civil é a Lei 3.461/2019 (decisão de 17/11/2026); a Lei 1.818/2007 "
              "(servidores civis) não entra. O edital de 2014 cobrou o estatuto da época (Lei 1.654/2006) e conhecimentos do TO. "
              "Legislação Institucional e Conhecimentos Regionais: se o edital cobrar.")
def _mix(cargo):
    """Rótulo da mistura Cebraspe × FGV lido de config/cenarios_*.json (nunca fixo no texto)."""
    h = cfg.cenarios(cargo)["hipotese_pcto"]
    return f"Cebraspe {round(h['peso_cebraspe'] * 100)}% + FGV {round(h['peso_fgv'] * 100)}%"


PUBLICO = "--publico" in sys.argv  # build para publicar como artefato: paineis/publico/, sem dados pessoais


CARGOS = {
    "delegado": {
        "cen": "cenarios_banca.json", "saida": "radar_pcto_delegado.html", "ficha": "delegado",
        "titulo": "Radar PC-TO Delegado 2026", "cargo_txt": "Delegado",
        "eyebrow": "Polícia Civil do Tocantins 2026 · Delegado · Edital Oficial Cebraspe (17/12/2026 · prova 18/04/2027)",
        "oficial": "CEBRASPE_PCTO26",
        "hip": "PCTO_HIPOTESE", "perfil_fgv": "FGV_GERAL", "perfil_ceb": "CEBRASPE_MEDIA", "aroeira": "AROEIRA_TO14",
        "vistas": [("CEBRASPE_PCTO26", "Edital Oficial PC-TO 2026 (100q)", "ceb"),
                   ("PCTO_HIPOTESE", "PC-TO 2026: hipótese pré-edital (" + _mix("delegado") + ")", "hip"),
                   ("CEBRASPE", "Cebraspe previsão PC-TO", "ceb"), ("CEBRASPE_RECENTE", "Cebraspe 2025–26", "ceb"),
                   ("CEBRASPE_MEDIA", "Cebraspe: média ponderada", "ceb"), ("FGV_GERAL", "FGV geral", "fgv"),
                   ("CEBRASPE_PE26", "PC-PE 2026 (edital Cebraspe)", "ceb"), ("CEBRASPE_MA26", "PC-MA 2026 (prova Cebraspe)", "ceb"),
                   ("FGV_PR26", "PC-PR 2026 (FGV, estrutura real)", "fgv")],
        "aroeira_txt": {"formato": "4 alternativas; 60 questões objetivas + prova discursiva de 20 pontos",
                        "estilo": "Letra de lei (prazos, percentuais, listas do CP, CPP e Estatuto); jurisprudência do STF em Direitos Humanos, Constitucional e leis especiais",
                        "lp": "8 questões (Prova 1)", "local": "Estatuto dos Policiais Civis do TO (Lei 1.654/2006, na época) com 6 e Regionais do TO com 6"},
        "estilo_txt": {"FGV": "Casos aplicados e jurisprudência (STF/STJ), com ênfase em provas, prisões e cadeia de custódia.",
                       "Cebraspe": "Casos hipotéticos com jurisprudência do STF/STJ (RJ 2022, RO 2022, MA 2026) ao lado de itens de letra de lei; AL 2023 e DF 2026 em certo/errado. Leitura feita na classificação dos cadernos (E8), não medição."},
        "discursiva": "discursiva (2 questões 15L + peça prático-profissional 60L, 100 pts, em 18/04/2027) e, depois, prova oral (10 pts) e títulos (25 pts)",
    },
    "oi": {
        "cen": "cenarios_banca_oi.json", "saida": "radar_pcto_oi.html", "ficha": "oficial_investigador",
        "titulo": "Radar PC-TO Oficial Investigador 2026", "cargo_txt": "agente, investigador e escrivão",
        "eyebrow": "Polícia Civil do Tocantins 2026 · Oficial Investigador · Edital Oficial Cebraspe (17/12/2026 · prova 25/04/2027)",
        "oficial": "CEBRASPE_PCTO26_OI",
        "hip": "PCTO_HIPOTESE_OI", "perfil_fgv": "FGV_GERAL_OI", "perfil_ceb": "CEBRASPE_MEDIA_OI", "aroeira": "AROEIRA_TO14_AGT",
        "vistas": [("CEBRASPE_PCTO26_OI", "Edital Oficial PC-TO 2026 (80q)", "ceb"),
                   ("PCTO_HIPOTESE_OI", "PC-TO 2026: hipótese pré-edital (" + _mix("oi") + ")", "hip"),
                   ("CEBRASPE_OI", "Cebraspe previsão PC-TO", "ceb"), ("CEBRASPE_MEDIA_OI", "Cebraspe: média ponderada", "ceb"),
                   ("FGV_GERAL_OI", "FGV geral", "fgv"),
                   ("CEBRASPE_MA26_OI", "PC-MA 2026 OI (edital Cebraspe)", "ceb"), ("FGV_PR26_OI", "PC-PR 2026 Agente (FGV)", "fgv")],
        "aroeira_txt": {"formato": "4 alternativas; 80 questões (40 básicas + 40 específicas)",
                        "estilo": "Letra de lei: prazos, percentuais e listas do CP, CPP e Estatuto; quase sem jurisprudência",
                        "lp": "10 questões: interpretação, gêneros e ortografia", "local": "Estatuto com 10 e História e Geografia do TO com 10"},
        "estilo_txt": {"FGV": "Casos curtos, interpretação aplicada e jurisprudência (STF/STJ) em Penal, Processo e Constitucional.",
                       "Cebraspe": "Provas de 2016 a 2022 (nenhuma depois de 2022): múltipla escolha e, em AL 2021, certo/errado; classificação mais larga por subtema. Confiança menor."},
        "discursiva": "redação de até 15 linhas (20 pts, mín. 10 pts) em 25/04/2027",
    },
}


def js(*p):
    with open(os.path.join(D, *p), encoding="utf-8") as f:
        return json.load(f)


def top5(itens, total):
    s = sorted(itens, key=lambda i: -i["esp"])[:5]
    return ", ".join(f"{i['codigo']} {i['esp']:.0f}".replace(".", ",") for i in s) + f" (de {total})"


def ficha(conc, chave):
    cg = dict(conc["cargos"][chave])
    extra = []
    if "discursivas_corrigidas" in cg:
        dc = cg["discursivas_corrigidas"]
        extra.append([f"Discursivas corrigidas: {dc['regra']} ({', '.join(f'{k} {v}' for k, v in dc.items() if k != 'regra')})", cg["status"]])
    if "prova_oral" in cg:
        extra.append(["Prova oral: " + ", ".join(cg["prova_oral"]["disciplinas"]), cg["prova_oral"]["status"]])
    if "cargo_unificado" in cg:
        extra.append([cg["cargo_unificado"]["nota"], cg["cargo_unificado"]["status"]])
    li = conc["legislacao_local"]
    br = lambda s: "/".join(reversed(s.split("-")))
    if cg.get("data_prova"):
        extra.insert(0, [f"Data das provas objetiva e discursiva: {cg['data_prova']} · Inscrições: {conc['edital'].get('inscricoes', '')} (pagamento até {conc['edital'].get('pagamento_ate', '')})", cg["status"]])
    if cg.get("remuneracao"):
        extra.insert(1, [f"Remuneração inicial: {cg['remuneracao']}", cg["status"]])
    extra.append([f"Estatuto da PC-TO: {li['estatuto_pc_to']['lei']} (confirmado em {br(li['estatuto_pc_to']['decidido_em'])})", li["estatuto_pc_to"]["status"]])
    if chave == "delegado":
        extra.append(["Legislação Institucional (Edital): " + "; ".join(li["candidatas_tr_delegado"]["leis"]), li["candidatas_tr_delegado"]["status"]])
    extra.append([li["conhecimentos_regionais"]["nota"], li["conhecimentos_regionais"]["status"]])
    cg["extra"] = extra
    meta = conc["_meta"]
    return {"modo": meta["modo"], "banca": conc["banca"]["nome"], "banca_status": conc["banca"]["status"], "cargo": cg,
            "projecao": conc["projecao"]["itens"], "fontes": conc["banca"]["fonte"],
            "tr": conc["termo_de_referencia"]["fonte_descricao"],
            "divergencias": conc["divergencias"], "lacunas": conc["lacunas"], "data_consulta": "/".join(reversed(meta["data_consulta"].split("-"))), "aviso": meta["aviso"]}


def gerar(chave):
    k = CARGOS[chave]
    cargo_cfg = cfg.cenarios("delegado" if chave == "delegado" else "oi")
    total = cargo_cfg["total_prova_pcto"]
    cen = js(k["cen"])
    C = {c["id"]: c for c in cen["cenarios"]}
    nomes = {x["codigo"]: x["nome"] for x in js("disciplinas.json")}
    PV, Q = m.provas(), m.questoes()
    conc = js("concurso_pcto.json")

    # provas do cargo: Cebraspe, FGV, depois outra banca; mais recentes primeiro
    ordem_b = {"Cebraspe": 0, "FGV": 1}
    pv = sorted(m.provas_do_cargo(chave, PV), key=lambda p: (ordem_b.get(p["banca"], 2), -(p.get("ano_prova") or p["ano"]), p["id"]))
    idx = {p["id"]: i for i, p in enumerate(pv)}
    lidas = Counter(q["prova_id"] for q in Q)
    # biblioteca (seção 9): situação dos links e cópia no Drive por arquivo; página de cada questão (9.3)
    reg = bib.ler_registro()
    pags = {}
    pj = os.path.join(bib.P, "paginas.csv")
    if os.path.exists(pj):
        import csv
        with open(pj, encoding="utf-8") as f:
            pags = {(r["prova_id"], int(r["numero"])): int(r["pg"]) for r in csv.DictReader(f)}
    provas = []
    for p in pv:
        partes = []
        for x in bib.partes(p):
            ini, fim = map(int, x["itens"].split("-"))
            arqs = [r for r in reg.values() if r["prova_id"] == p["id"] and r["url"] in (x["caderno_url"], x["gabarito_url"])]
            partes.append({"nome": x["nome"], "caderno": x["caderno_url"], "gabarito": x["gabarito_url"], "ini": ini, "fim": fim,
                           "sit": sorted({r.get("situacao", "não verificado") for r in arqs}) or ["não verificado"],
                           "verif": max((r.get("ultima_verificacao", "") for r in arqs), default=""),
                           "drive": [r["drive"] for r in arqs if r.get("drive")],
                           "kb": round(sum(r.get("bytes", 0) for r in arqs) / 1e3)})
        if len(partes) == 1:  # caderno único: os números da base podem passar de n (provas parciais)
            partes[0]["fim"] = max([partes[0]["fim"]] + [int(q["numero"]) for q in Q if q["prova_id"] == p["id"]])
        provas.append({"id": p["id"], "label": m.rotulo(p) + ("" if chave == "delegado" else " " + {"escrivao": "Esc.", "investigador_agente": "Ag.", "papiloscopista": "Pap.", "policia_judicial": "PJ"}[p["grupo_cargo"]]),
                       "nome": p["nome"], "banca": p["banca"], "cargo": p["cargo"], "uf": p["uf"],
                       "ano_prova": p.get("ano_prova") or p["ano"], "ano_edital": p.get("ano_edital"), "formato": p.get("formato"),
                       "uso": p["uso"], "peso": round(m.peso_prova(p), 4), "n": p["n_questoes"], "lidas": lidas[p["id"]],
                       "gabsit": p["gabarito_situacao"], "caderno": p.get("url_caderno", ""), "gabarito": p.get("url_gabarito", ""), "partes": partes,
                       "pagina": p.get("url_pagina", ""), "gabobs": p.get("gabarito_obs", "")})
    linhas = sorted((q for q in Q if q["prova_id"] in idx), key=lambda q: (idx[q["prova_id"]], int(q["numero"])))
    bidx = {(q["prova_id"], int(q["numero"])): i for i, q in enumerate(linhas)}
    base = [[idx[q["prova_id"]], int(q["numero"]), q["disciplina"], q["subtema"], q["assunto"], q["gabarito"], q["status"], q["obs"],
             pags.get((q["prova_id"], int(q["numero"])))] for q in linhas]

    assuntos = {}
    for banca in m.BANCAS:
        r = m.ranking_assuntos(chave, banca, PV, Q)
        for a in r:
            a["por_prova"] = [[idx[pid], n, tot] for pid, n, tot in a["por_prova"]]
            a["recortes"] = [bidx[(pid, num)] for pid, num, _ in a["recortes"]]
        assuntos[banca] = r

    perf = lambda cid: {i["codigo"]: i["esp100"] for i in C[cid]["itens"]}
    cmp_ = m.comparativo(chave, perf(k["perfil_fgv"]), perf(k["perfil_ceb"]), assuntos["FGV"], assuntos["Cebraspe"], PV, Q)
    interv, _ = m.intervalos({cid: perf(cid) for cid in C if C[cid]["banca"] == "Cebraspe"}, total)
    sc = cmp_["selo"]["Cebraspe"]
    edital_oficial = bool(conc["_meta"].get("fonte_oficial"))
    nivel = modelo_pcto.selo(sc["n_provas"], edital_oficial)
    selo_hip = {"nivel": nivel, "texto": f"{sc['n_provas']} provas Cebraspe do cargo desde {sc['ano_minimo']}"
                + ("" if edital_oficial else "; limitado a “média” enquanto o edital do PC-TO não sai")}

    REFERENCIAS = {"CEBRASPE_PE26", "CEBRASPE_MA26", "FGV_PR26", "CEBRASPE_MA26_OI", "FGV_PR26_OI"}  # editais/provas de outros estados: só referência (18/11/2026)
    vistas = [{"id": i, "rotulo": r, "cor": c, "ref": i in REFERENCIAS} for i, r, c in k["vistas"] if i in C]
    cens = []
    for v in vistas:
        c = C[v["id"]]
        cens.append({x: c.get(x) for x in ("id", "nome", "banca", "tipo", "total", "confianca", "resumo_confianca", "ressalvas", "fora_do_numero")}
                    | {"itens": [{"codigo": i["codigo"], "nome": i["nome"], "esp": i["esp"], "esp100": i["esp100"], "faixa": i["faixa"]} for i in c["itens"]]})

    # observações FGV × Cebraspe × Aroeira (números calculados da base; Aroeira = leitura do edital de 2014)
    def provas_b(b):
        return [p for p in pv if p["banca"] == b]
    def conta(b, disc):
        out = []
        for p in provas_b(b):
            n = sum(1 for q in linhas if q["prova_id"] == p["id"] and q["disciplina"] in disc)
            if n:
                out.append(f"{m.rotulo(p)} {n}")
        return "; ".join(out) or "nenhuma prova lida"
    fm = lambda b: "; ".join(f"{n} {'prova' if n == 1 else 'provas'} {({'mc5': 'com 5 alternativas', 'mc4': 'com 4 alternativas', 'ce': 'em certo/errado'}).get(f, f)}" for f, n in sorted(Counter(p.get("formato") for p in provas_b(b)).items(), key=lambda kv: -kv[1]))
    tam = lambda b: f"{min(p['n_questoes'] for p in provas_b(b))} a {max(p['n_questoes'] for p in provas_b(b))} questões"
    obs = [["Formato", f"{fm('FGV')}; {tam('FGV')}", f"{fm('Cebraspe')}; {tam('Cebraspe')}. TR do PC-TO: {total} questões, 5 alternativas"],
           ["Peso das disciplinas (maiores)", top5(C[k["perfil_fgv"]]["itens"], 100), top5(C[k["perfil_ceb"]]["itens"], 100)],
           ["Estilo de cobrança", k["estilo_txt"]["FGV"], k["estilo_txt"]["Cebraspe"]],
           ["Língua Portuguesa (questões por prova)", conta("FGV", {"LP"}), conta("Cebraspe", {"LP"})],
           ["Conteúdo local (LI + REG por prova)", conta("FGV", {"LI", "REG"}), conta("Cebraspe", {"LI", "REG"})]]

    h = cargo_cfg["hipotese_pcto"]
    notas = dict(h.get("ressalvas_disciplinas", {}))
    par = cfg.carregar("faixas")
    rec = cfg.carregar("recencia")
    metodo = (f"Modelo: peso de cada prova = recência pelo ano de aplicação (Cebraspe: 2016 = {cfg.fmt_peso(rec['Cebraspe']['2016'])}, 2022 = {cfg.fmt_peso(rec['Cebraspe']['2022'])}, 2025–26 = 1; "
              f"FGV: 2021 = {cfg.fmt_peso(rec['FGV']['2021'])}, 2022 = {cfg.fmt_peso(rec['FGV']['2022'])}, 2025–26 = 1) × peso do cargo. Participação por disciplina ponderada e suavizada "
              f"({cfg.fmt_peso(par['suavizacao_presenca'])} pela presença). Hipótese do PC-TO: previsão Cebraspe (50% editais/provas 2025–26 + 50% média ponderada) "
              f"misturada com a FGV ({cfg.fmt_peso(h['peso_cebraspe'])} × Cebraspe + {cfg.fmt_peso(h['peso_fgv'])} × FGV), com a regra de presença 2025–26 e renormalização "
              f"para {total} questões. Faixas em % da prova: A ≥ {cfg.fmt_peso(par['faixas']['A'])}%, B ≥ {cfg.fmt_peso(par['faixas']['B'])}%. "
              "Mistura Cebraspe × FGV adotada em 18/11/2026 com base no backtest (docs/backtest.md; diferença entre misturas pequena, não conclusiva). Parâmetros em config/.")
    n_lidas = sum(1 for q in linhas if PV[q["prova_id"]]["banca"] in m.BANCAS)
    dados = {
        "titulo": k["titulo"], "eyebrow": k["eyebrow"], "cargo_txt": k["cargo_txt"],
        "subtitulo": (f"Base: {len(provas_b('Cebraspe'))} provas Cebraspe e {len(provas_b('FGV'))} provas FGV do cargo, "
                      f"{n_lidas} questões lidas e classificadas; edital Aroeira 2014 só como referência do tema regional (história e geografia do TO)."),
        "n_lidas": n_lidas, "total": total, "padrao": k["oficial"], "hipotese": k["hip"], "vistas": vistas, "cenarios": cens,
        "intervalos": interv, "selo_hip": selo_hip, "nomes": nomes, "provas": provas, "base": base, "assuntos": assuntos,
        "comparativo": cmp_, "cmp_fontes": f"FGV = {C[k['perfil_fgv']]['nome']}; Cebraspe = {C[k['perfil_ceb']]['nome']}",
        "estilo_txt": k["estilo_txt"], "fora_ranking": ["REG"], "notas_disc": notas, "observacoes": obs,
        "local": [NOTA_LOCAL, notas.get("REG", ""), "A discursiva avalia a língua portuguesa e a expressão escrita (TR). Reserve horas próprias para a "
                  + k["discursiva"] + "."],
        "discursiva": k["discursiva"], "concurso": ficha(conc, k["ficha"]), "metodo": metodo,
        "params": {"faixa_a": par["faixas"]["A"], "faixa_b": par["faixas"]["B"], "estrelas": par["estrelas"],
                   "recorrente_min": par["recorrente_min_provas"], "calor": cfg.carregar("tema")["mapa_calor"]},
        "gerado_em": date.today().strftime("%d/%m/%Y"),
        "filtros": {k2: v for k2, v in cfg.carregar("filtros").items() if not k2.startswith("_")},
        "cargo_id": chave,
        "outro_radar": {"delegado": ["radar_pcto_oi.html", "Oficial Investigador"], "oi": ["radar_pcto_delegado.html", "Delegado"]}[chave],
        "biblio": {"drive_raiz": bib.conf()["pasta_drive"].rsplit("/provas", 1)[0], "com_pg": sum(1 for b in base if b[8]),
                   "verif": max((r.get("ultima_verificacao", "") for r in reg.values()), default="")},
    }
    if PUBLICO:  # página publicada: sem a cópia pessoal no Drive (caminho do computador do usuário)
        dados["biblio"]["drive_raiz"] = ""
        for pv in dados["provas"]:
            for pt in pv["partes"]:
                pt["drive"] = []
    carga = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(os.path.join(AQUI, "radar_pcto_modelo.html"), encoding="utf-8") as f:
        html = f.read().replace("__TITULO__", k["titulo"]).replace("__DADOS__", carga)
    pasta = os.path.join(RAIZ, "paineis", "publico") if PUBLICO else os.path.join(RAIZ, "paineis")
    os.makedirs(pasta, exist_ok=True)
    saida = os.path.join(pasta, k["saida"])
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"{saida} {os.path.getsize(saida)} bytes | {len(base)} questões na base ({n_lidas} no cálculo) | "
          f"assuntos FGV {len(assuntos['FGV'])} / Cebraspe {len(assuntos['Cebraspe'])} | Spearman {cmp_['spearman']} | selo {nivel}")
    return saida


def gerar_hub():
    """Página inicial paineis/index.html (seção 10.4): lê os dados embutidos nos dois radares já gerados."""
    import re
    cargos = []
    for chave, k in CARGOS.items():
        arq = os.path.join(RAIZ, "paineis", k["saida"])
        if not os.path.exists(arq):
            continue
        with open(arq, encoding="utf-8") as f:
            X = json.loads(re.search(r'<script type="application/json" id="dados">(.*?)</script>', f.read(), re.S).group(1).replace("<\\/", "</"))
        discs = sorted({b[2] for b in X["base"]}, key=lambda c: X["nomes"].get(c, c))
        cargos.append({"id": chave, "titulo": X["titulo"], "arquivo": k["saida"], "padrao": X["padrao"],
                       "vistas": [{"id": v["id"], "rotulo": v["rotulo"], "cor": v["cor"]} for v in X["vistas"]],
                       "discs": [[c, X["nomes"].get(c, c)] for c in discs], "n_lidas": X["n_lidas"], "total": X["total"],
                       "subtitulo": X["subtitulo"]})
    carga = json.dumps({"cargos": cargos, "gerado_em": date.today().strftime("%d/%m/%Y")}, ensure_ascii=False,
                       separators=(",", ":")).replace("</", "<\\/")
    with open(os.path.join(AQUI, "hub_modelo.html"), encoding="utf-8") as f:
        html = f.read().replace("__DADOS__", carga)
    saida = os.path.join(RAIZ, "paineis", "index.html")
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"{saida} {os.path.getsize(saida)} bytes | cargos: {', '.join(c['id'] for c in cargos)}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    alvo = args[0] if args else "todos"
    for c in (CARGOS if alvo == "todos" else [alvo]):
        gerar(c)
    if not PUBLICO:
        gerar_hub()
