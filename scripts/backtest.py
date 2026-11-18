#!/usr/bin/env python3
"""Teste de acerto do método (seção 4.7; calibração da mistura Cebraspe × FGV, seção 5) → docs/backtest.md e
dados/backtest.json. Só lê a base; não muda parâmetros (adotar o resultado depende de autorização do usuário).

Para cada prova Cebraspe recente do cargo (prova-alvo T, aplicada no ano y):
- Lado Cebraspe: as demais provas Cebraspe do cargo aplicadas até y (variante "anteriores") ou todas as demais
  (variante "todas as demais", leitura literal da seção 5); estruturas de edital Cebraspe (PE 2026, MA 2026 OI)
  entram só para alvos de 2026. Método do modelo: previsão = peso_recentes × média simples das provas/editais
  "recentes" (ano ≥ y − 1) + resto × média ponderada por recência; regra de presença (só disciplinas presentes nas
  recentes) opcional.
- Lado FGV: provas FGV completas do cargo aplicadas até y, método da seção 4.2 (média ponderada por recência ×
  cargo + suavização por presença).
- Recência deslocada: a idade da prova em relação a T é lida na tabela como se T fosse 2026
  (peso(ano) = REC[2026 − (y − ano)]); anos ausentes na tabela FGV (2016–2020) por interpolação linear só neste teste.
- Mistura w × Cebraspe + (1 − w) × FGV, w de 0 a 1.
- Erro = questões fora do lugar em 100 = ½ Σ |previsto − real| (pontos percentuais); também erro médio por
  disciplina e a disciplina de maior erro. A prova real conta todas as questões (anuladas incluídas), em % do total.
  Conteúdo regional da própria prova conta normalmente (a regra de "outro estado" é do PC-TO, não do teste).

Uso: py -3 -X utf8 -I scripts/backtest.py
"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import configuracao as cfg  # noqa: E402

RAIZ = cfg.RAIZ
D = os.path.join(RAIZ, "dados")
PESOS = [1.0, 0.9, 0.85, 0.8, 0.75, 0.7, 0.6, 0.5, 0.4, 0.25, 0.0]
GRUPOS = {"delegado": {"delegado"}, "oi": {"investigador_agente", "escrivao"}}
ANO_MIN_ALVO = {"delegado": 2022, "oi": 2021}
EDITAIS = {"delegado": [("CEBRASPE_PE26", 2026, "cenarios_banca.json")], "oi": [("CEBRASPE_MA26_OI", 2026, "cenarios_banca_oi.json")]}


def carregar():
    with open(os.path.join(D, "provas", "provas.json"), encoding="utf-8") as f:
        PV = {p["id"]: p for p in json.load(f)}
    cont = defaultdict(Counter)
    with open(os.path.join(D, "provas", "questoes.csv"), encoding="utf-8", newline="") as f:
        for q in csv.DictReader(f):
            cont[q["prova_id"]][q["disciplina"]] += 1
    return PV, cont


def perfil(c, total):
    return {d: n * 100.0 / total for d, n in c.items()}


def rec(banca, ano, ano_alvo, deslocar=True):
    """Peso de recência pela idade da prova em relação ao alvo (tabela lida como se o alvo fosse 2026)."""
    tab = {int(k): v for k, v in cfg.carregar("recencia")[banca].items()}
    a = min(2026, 2026 - (ano_alvo - ano)) if deslocar else ano
    if a in tab:
        return tab[a]
    ks = sorted(tab)
    if a <= ks[0]:
        return tab[ks[0]]
    lo = max(k for k in ks if k < a)
    hi = min(k for k in ks if k > a)
    return tab[lo] + (tab[hi] - tab[lo]) * (a - lo) / (hi - lo)


def media_ponderada(perfis_pesos):
    acc, sw = defaultdict(float), 0.0
    for p, w in perfis_pesos:
        sw += w
        for d, v in p.items():
            acc[d] += w * v
    return {d: v / sw for d, v in acc.items()} if sw else {}


def media_simples(perfis):
    return media_ponderada([(p, 1.0) for p in perfis])


def metodo_42(perfis_pesos):
    """Seção 4.2: 0,85 × média ponderada + 0,15 × presença ponderada normalizada (×100)."""
    s = cfg.carregar("faixas")["suavizacao_presenca"]
    m = media_ponderada(perfis_pesos)
    sw = sum(w for _, w in perfis_pesos) or 1
    pres = defaultdict(float)
    for p, w in perfis_pesos:
        for d, v in p.items():
            if v > 0:
                pres[d] += w / sw
    sp = sum(pres.values()) or 1
    ks = set(m) | set(pres)
    return {d: (1 - s) * m.get(d, 0) + s * 100 * pres.get(d, 0) / sp for d in ks}


def renorm(p):
    s = sum(p.values())
    return {k: v * 100 / s for k, v in p.items()} if s else p


def erro(prev, real):
    ks = set(prev) | set(real)
    difs = {k: prev.get(k, 0) - real.get(k, 0) for k in ks}
    pior = max(difs.items(), key=lambda kv: abs(kv[1]))
    return {"fora_do_lugar": round(sum(abs(v) for v in difs.values()) / 2, 2), "mae": round(sum(abs(v) for v in difs.values()) / len(ks), 3),
            "pior": [pior[0], round(pior[1], 2)], "difs": {k: round(v, 2) for k, v in sorted(difs.items(), key=lambda kv: -abs(kv[1]))}}


def editais(cargo):
    out = []
    for cid, ano, arq in EDITAIS[cargo]:
        with open(os.path.join(D, arq), encoding="utf-8") as f:
            c = next(x for x in json.load(f)["cenarios"] if x["id"] == cid)
        out.append((cid, ano, renorm({i["codigo"]: i["esp100"] for i in c["itens"] if not i.get("agregado")})))
    return out


def prever(cargo, alvo, PV, cont, variante="anteriores", deslocar=True, previsao_5050=True, presenca=True, sem_recencia=False):
    y = alvo["ano_prova"]
    ok = (lambda p: p["ano_prova"] <= y) if variante == "anteriores" else (lambda p: True)
    ceb = [p for p in PV.values() if p["banca"] == "Cebraspe" and p["grupo_cargo"] in GRUPOS[cargo] and p["id"] != alvo["id"]
           and p["uso"] == "completa" and ok(p)]
    fgv = [p for p in PV.values() if p["banca"] == "FGV" and p["grupo_cargo"] in GRUPOS[cargo] and p["uso"] == "completa" and ok(p)]
    if not ceb:
        return None
    pp = lambda p: perfil(cont[p["id"]], p["n_questoes"])
    w = (lambda b, p: 1.0) if sem_recencia else (lambda b, p: rec(b, p["ano_prova"], y, deslocar) * p["peso_cargo"])
    pond = media_ponderada([(pp(p), w("Cebraspe", p)) for p in ceb])
    eds = [e for e in editais(cargo) if e[1] <= y or variante != "anteriores"]
    recentes = [pp(p) for p in ceb if p["ano_prova"] >= y - 1] + [e[2] for e in eds if e[1] >= y - 1]
    peso_rec = cfg.cenarios(cargo)["previsao"]["peso_recentes"]
    lado_ceb = {k: peso_rec * media_simples(recentes).get(k, 0) + (1 - peso_rec) * pond.get(k, 0) for k in set(pond) | set(media_simples(recentes))} \
        if (previsao_5050 and recentes) else pond
    lado_fgv = metodo_42([(pp(p), w("FGV", p)) for p in fgv]) if fgv else {}
    pres = set().union(*[{d for d, v in r.items() if v > 0} for r in recentes]) if (presenca and recentes) else None
    out = {}
    for wc in PESOS:
        mix = {k: wc * lado_ceb.get(k, 0) + (1 - wc) * lado_fgv.get(k, 0) for k in set(lado_ceb) | set(lado_fgv)} if lado_fgv else dict(lado_ceb)
        if pres is not None:
            mix = {k: v for k, v in mix.items() if k in pres}
        out[wc] = renorm({k: v for k, v in mix.items() if v > 0})
    return {"pred": out, "n_ceb": len(ceb), "n_fgv": len(fgv), "n_recentes": len(recentes), "tem_fgv": bool(fgv),
            "ceb_ids": sorted(p["id"] for p in ceb), "fgv_ids": sorted(p["id"] for p in fgv)}


def conferir_reproducao(PV, cont):
    """Com todas as provas e recência sem deslocamento, o recálculo deve reproduzir os cenários do modelo."""
    with open(os.path.join(D, "cenarios_banca.json"), encoding="utf-8") as f:
        C = {c["id"]: {i["codigo"]: i["esp100"] for i in c["itens"]} for c in json.load(f)["cenarios"]}
    pp = lambda p: perfil(cont[p["id"]], p["n_questoes"])
    ceb = [p for p in PV.values() if p["banca"] == "Cebraspe" and p["grupo_cargo"] == "delegado"]
    fgv = [p for p in PV.values() if p["banca"] == "FGV" and p["grupo_cargo"] == "delegado" and p["uso"] == "completa"]
    m_ceb = media_ponderada([(pp(p), cfg.recencia("Cebraspe", p["ano_prova"]) * p["peso_cargo"]) for p in ceb])
    m_fgv = metodo_42([(pp(p), cfg.recencia("FGV", p["ano_prova"]) * p["peso_cargo"]) for p in fgv])
    d1 = max(abs(m_ceb.get(k, 0) - C["CEBRASPE_MEDIA"].get(k, 0)) for k in set(m_ceb) | set(C["CEBRASPE_MEDIA"]))
    d2 = max(abs(m_fgv.get(k, 0) - C["FGV_GERAL"].get(k, 0)) for k in set(m_fgv) | set(C["FGV_GERAL"]))
    return round(d1, 3), round(d2, 3)


def rodar(cargo, PV, cont, **kw):
    alvos = sorted([p for p in PV.values() if p["banca"] == "Cebraspe" and p["grupo_cargo"] in GRUPOS[cargo]
                    and p["ano_prova"] >= ANO_MIN_ALVO[cargo]], key=lambda p: (p["ano_prova"], p["id"]))
    linhas = []
    for a in alvos:
        r = prever(cargo, a, PV, cont, **kw)
        if not r:
            continue
        real = perfil(cont[a["id"]], a["n_questoes"])
        linhas.append({"alvo": a["id"], "ano": a["ano_prova"], "formato": a.get("formato"), "n_ceb": r["n_ceb"], "n_fgv": r["n_fgv"],
                       "n_recentes": r["n_recentes"], "tem_fgv": r["tem_fgv"],
                       "erros": {str(w): erro(r["pred"][w], real) for w in PESOS}})
    media = {str(w): round(sum(l["erros"][str(w)]["fora_do_lugar"] for l in linhas) / len(linhas), 2) for w in PESOS} if linhas else {}
    return {"alvos": linhas, "media": media, "melhor": min(media, key=lambda k: (media[k], -float(k))) if media else None}


def referencias(cargo, PV, cont):
    """Para ler o erro: (a) copiar a última prova Cebraspe anterior ao alvo; (b) diferença entre pares de provas recentes."""
    import itertools
    pp = lambda p: perfil(cont[p["id"]], p["n_questoes"])
    ceb = sorted([p for p in PV.values() if p["banca"] == "Cebraspe" and p["grupo_cargo"] in GRUPOS[cargo]], key=lambda p: (p["ano_prova"], p["id"]))
    alvos = [p for p in ceb if p["ano_prova"] >= ANO_MIN_ALVO[cargo]]
    ult = []
    for a in alvos:
        ant = [p for p in ceb if p["id"] != a["id"] and p["ano_prova"] <= a["ano_prova"]]
        if ant:
            ult.append(erro(pp(max(ant, key=lambda p: (p["ano_prova"], p["id"]))), pp(a))["fora_do_lugar"])
    pares = [erro(pp(x), pp(y))["fora_do_lugar"] for x, y in itertools.combinations(alvos, 2)]
    return {"copiar_ultima": round(sum(ult) / len(ult), 2), "pares_media": round(sum(pares) / len(pares), 2),
            "pares_min": min(pares), "pares_max": max(pares)}


def md_tabela(res, pesos_mostrar):
    cab = "| Prova-alvo | Ano | Formato | Provas Cebraspe usadas | FGV usadas | " + " | ".join(f"{int(float(w) * 100)}/{100 - int(round(float(w) * 100))}" for w in pesos_mostrar) + " |"
    sep = "|" + "---|" * (5 + len(pesos_mostrar))
    L = [cab, sep]
    for l in res["alvos"]:
        L.append(f"| {l['alvo']} | {l['ano']} | {l['formato']} | {l['n_ceb']} | {l['n_fgv']} | "
                 + " | ".join(f"{l['erros'][w]['fora_do_lugar']:.1f}".replace(".", ",") for w in pesos_mostrar) + " |")
    L.append("| **Média** | | | | | " + " | ".join(f"**{res['media'][w]:.2f}**".replace(".", ",") for w in pesos_mostrar) + " |")
    return "\n".join(L)


def main():
    PV, cont = carregar()
    d_ceb, d_fgv = conferir_reproducao(PV, cont)
    atual = {c: cfg.cenarios(c)["hipotese_pcto"]["peso_cebraspe"] for c in ("delegado", "oi")}
    R = {}
    for cargo in ("delegado", "oi"):
        R[cargo] = {
            "principal": rodar(cargo, PV, cont),
            "todas_as_demais": rodar(cargo, PV, cont, variante="todas"),
            "sem_presenca": rodar(cargo, PV, cont, presenca=False),
            "so_media_ponderada": rodar(cargo, PV, cont, previsao_5050=False),
            "sem_recencia": rodar(cargo, PV, cont, sem_recencia=True),
            "recencia_sem_deslocar": rodar(cargo, PV, cont, deslocar=False),
        }
        R[cargo]["referencias"] = referencias(cargo, PV, cont)
    with open(os.path.join(D, "backtest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"gerado_em": date.today().isoformat(), "reproducao": {"CEBRASPE_MEDIA_max_dif": d_ceb, "FGV_GERAL_max_dif": d_fgv},
                   "peso_cebraspe_atual": atual, "resultados": R}, f, ensure_ascii=False, indent=1)

    ws = ["1.0", "0.9", "0.75", "0.6", "0.5", "0.25", "0.0"]
    nome = {"delegado": "Delegado", "oi": "Oficial Investigador (linha agente/investigador/escrivão)"}
    pct = lambda w: f"{round(float(w) * 100)}/{100 - round(float(w) * 100)}"
    L = ["# Teste de acerto do método (backtest)", "",
         f"Gerado em {date.today().strftime('%d/%m/%Y')} por `scripts/backtest.py` (seção 4.7 e calibração da seção 5). Resultados completos em `dados/backtest.json`.",
         "Este script só lê a base e não muda parâmetros. A mistura vigente em config/ é decisão do usuário (18/11/2026: 70/30 no Delegado e, desde a E15, 70/30 também na linha OI, as melhores deste teste); a coluna e o texto \"mistura atual\" mostram o que estava em config/ ao gerar. Mudar mistura ou recência exige autorização (seção 2).", "",
         "## Como foi feito", "",
         "- Prova-alvo: cada prova Cebraspe do cargo aplicada desde " + f"{ANO_MIN_ALVO['delegado']} (Delegado) e {ANO_MIN_ALVO['oi']} (linha OI). A prova real é a distribuição das suas questões por disciplina, em % do total.",
         "- Previsão com o mesmo método do modelo: lado Cebraspe = 50% da média simples das provas/editais recentes (até 1 ano antes do alvo) + 50% da média ponderada por recência; regra de presença (só disciplinas que apareceram nas recentes); lado FGV = método da seção 4.2; mistura `Cebraspe/FGV`.",
         "- Variante principal: só provas aplicadas **até o ano do alvo** (sem a própria). Variante \"todas as demais\": leitura literal da seção 5 (inclui provas posteriores ao alvo, que na época não existiam).",
         "- Recência deslocada: a idade da prova em relação ao alvo é lida na tabela de `config/recencia.json` como se o alvo fosse 2026; anos sem peso na tabela FGV (2016–2020) por interpolação linear, só neste teste.",
         "- Erro = **questões fora do lugar em 100** = ½ Σ |previsto − real| por disciplina (0 = acerto perfeito; 100 = nada em comum).",
         f"- Conferência do recálculo com todas as provas: diferença máxima de {d_ceb} ponto para `CEBRASPE_MEDIA` e {d_fgv} ponto para `FGV_GERAL` "
         + ("(reproduz o modelo)." if max(d_ceb, d_fgv) < 0.05 else "(a diferença é a exceção registrada do PC-PR 2026 Delegado: no cenário, a estrutura do edital dá ML 5; na base, a questão 98 está em CRIM, então o recálculo dá ML 4 + CRIM 1)."), ""]
    for cargo in ("delegado", "oi"):
        r = R[cargo]
        p = r["principal"]
        L += [f"## {nome[cargo]}", "",
              f"Mistura atual: **{pct(atual[cargo])}** (Cebraspe/FGV). Melhor no teste principal: **{pct(p['melhor'])}** "
              f"(erro médio {p['media'][p['melhor']]:.2f} × {p['media'][str(atual[cargo])]:.2f} da mistura atual).".replace(".", ",", 0), "",
              "Questões fora do lugar em 100, por mistura Cebraspe/FGV (variante principal):", "", md_tabela(p, ws), ""]
        L += ["Comparação de variantes (erro médio; mistura atual × melhor mistura de cada variante):", "",
              "| Variante | Mistura atual | Melhor mistura | Erro na melhor |", "|---|---|---|---|"]
        rot = {"principal": "Principal (até o ano do alvo; previsão 50/50; presença; recência deslocada)",
               "todas_as_demais": "Todas as demais provas (seção 5, literal)", "sem_presenca": "Sem a regra de presença",
               "so_media_ponderada": "Lado Cebraspe só pela média ponderada (sem os 50% de recentes)",
               "sem_recencia": "Sem peso de recência (todas as provas com o mesmo peso)",
               "recencia_sem_deslocar": "Recência pelo ano absoluto (sem deslocar para o alvo)"}
        for k, v in r.items():
            if k != "referencias" and v["media"]:
                L.append(f"| {rot[k]} | {v['media'][str(atual[cargo])]:.2f} | {pct(v['melhor'])} | {v['media'][v['melhor']]:.2f} |")
        rf = r["referencias"]
        L += ["", f"Para comparar: copiar a última prova Cebraspe anterior ao alvo erra **{rf['copiar_ultima']:.2f}**; duas provas Cebraspe recentes do cargo diferem "
              f"entre si, em média, **{rf['pares_media']:.2f}** (de {rf['pares_min']:.1f} a {rf['pares_max']:.1f}). " + ("O erro do método (mistura atual) fica abaixo das duas referências." if p["media"][str(atual[cargo])] < min(rf["copiar_ultima"], rf["pares_media"]) else "O erro do método NÃO fica abaixo das duas referências.")]
        # disciplinas que mais erram na mistura atual
        acc = defaultdict(list)
        for l in p["alvos"]:
            for d, v in l["erros"][str(atual[cargo])]["difs"].items():
                acc[d].append(v)
        top = sorted(acc.items(), key=lambda kv: -sum(abs(x) for x in kv[1]) / len(p["alvos"]))[:8]
        L += ["", f"Disciplinas com maior erro médio na mistura atual (pontos em 100; positivo = previu mais do que caiu):", "",
              "| Disciplina | Erro absoluto médio | Viés médio |", "|---|---|---|"]
        for d, xs in top:
            L.append(f"| {d} | {sum(abs(x) for x in xs) / len(p['alvos']):.2f} | {sum(xs) / len(p['alvos']):+.2f} |")
        L.append("")
    L += ["## Leitura e limites", "",
          "- Poucas provas-alvo (Delegado 8, linha OI 5) e formatos diferentes (C/E × múltipla escolha): diferenças de menos de 1 ponto entre misturas não são conclusivas.",
          "- Linha OI: nenhuma prova Cebraspe depois de 2022; o teste não mede o efeito dos editais de 2026.",
          "- A classificação Cebraspe da linha OI usa subtemas largos, mas isso não afeta o teste (que é por disciplina).",
          "- A prova do PC-TO será de outro estado e de 2026/27: o teste mede o método, não garante o acerto no TO.", ""]
    import re
    dec = lambda t: re.sub(r"(?<=\d)\.(?=\d)", ",", t)  # decimal com vírgula nos números (não nas referências de seção)
    L = [dec(x) if x.startswith(("|", "Mistura atual", "Para comparar", "- Conferência")) else x for x in L]
    with open(os.path.join(RAIZ, "docs", "backtest.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    for cargo in R:
        p = R[cargo]["principal"]
        print(cargo, "alvos", len(p["alvos"]), "| atual", atual[cargo], p["media"][str(atual[cargo])], "| melhor", p["melhor"], p["media"][p["melhor"]],
              "| médias", p["media"])
        for k, v in R[cargo].items():
            if k not in ("principal", "referencias") and v["media"]:
                print("   ", k, "atual", v["media"][str(atual[cargo])], "melhor", v["melhor"], v["media"][v["melhor"]])
    print("reprodução: CEBRASPE_MEDIA", d_ceb, "FGV_GERAL", d_fgv)


if __name__ == "__main__":
    main()
