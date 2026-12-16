#!/usr/bin/env python3
"""Planejador de estudos (seção 10.3) → paineis/planejador.html.

Lê os dados embutidos nos radares já gerados (paineis/radar_pcto_*.html), para usar exatamente os mesmos cenários,
assuntos, núcleos e questões: qualquer correção nas estatísticas chega ao cronograma ao rodar este script depois de
gerar_radar.py. Parâmetros em config/planejador.json. Página única com seletor de cargo; o cronograma é calculado
no navegador. Progresso, acertos e materiais ficam só no navegador (exportar/importar JSON); nada pessoal é embutido.

Também indexa materiais/<disciplina>/<assunto>/ em materiais/indice.json (pasta local, fora do git), para importar
na página.

Uso: py -3 -X utf8 -I scripts/gerar_planejador.py
"""
import json
import os
import re
import sys
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import configuracao as cfg  # noqa: E402

RAIZ = cfg.RAIZ
RADARES = {"delegado": ("radar_pcto_delegado.html", "delegado"), "oi": ("radar_pcto_oi.html", "oficial_investigador")}


def ler_radar(arq):
    with open(os.path.join(RAIZ, "paineis", arq), encoding="utf-8") as f:
        m = re.search(r'<script type="application/json" id="dados">(.*?)</script>', f.read(), re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


def cargo(chave, arq, ficha):
    X = ler_radar(arq)
    conc = json.load(open(os.path.join(RAIZ, "dados", "concurso_pcto.json"), encoding="utf-8"))["cargos"][ficha]
    usadas = set()
    ass = {}
    for b, L in X["assuntos"].items():
        ass[b] = [[a["disc"], a["sub"], a["nucleo"], a["rank"], a["indice"], a["prio"], a["recortes"]] for a in L]
        for a in L:
            usadas.update(a["recortes"])
    # só as questões que aparecem nos recortes (treino por assunto); índices remapeados
    ordem = sorted(usadas)
    novo = {i: k for k, i in enumerate(ordem)}
    for b in ass:
        for a in ass[b]:
            a[6] = [novo[i] for i in a[6]]
    img_path = os.path.join(RAIZ, "dados", "provas", "imagens_disponiveis.json")
    img_disp = {}
    if os.path.exists(img_path):
        with open(img_path, encoding="utf-8") as fi:
            img_disp = {k: set(v) for k, v in json.load(fi).items()}
    q = [[X["base"][i][0], X["base"][i][1], X["base"][i][4], X["base"][i][8], X["base"][i][5],
          1 if X["base"][i][1] in img_disp.get(X["provas"][X["base"][i][0]]["id"], set()) else 0] for i in ordem]
    provas = [[p["label"], p["banca"], [[x["ini"], x["fim"], x["caderno"]] for x in p["partes"]], p["id"], p.get("formato", "mc5")] for p in X["provas"]]
    cens = {c["id"]: {"nome": c["nome"], "total": c["total"], "itens": [[i["codigo"], i["esp"], i["faixa"]] for i in c["itens"]],
                      "fora": [f["nome"] for f in (c.get("fora_do_numero") or [])]} for c in X["cenarios"]}
    por_banca = {}
    for p in X["provas"]:
        b = p["banca"]
        por_banca[b] = por_banca.get(b, {"provas": 0, "questoes": 0})
        por_banca[b]["provas"] += 1
        por_banca[b]["questoes"] += p.get("n", 0)
    resumo_radar = {
        "n_provas": len(X["provas"]),
        "n_questoes": X.get("n_lidas", len(X["base"])),
        "por_banca": por_banca,
        "selo": X.get("selo_hip", {}),
        "metodo": X.get("metodo", ""),
        "provas_nomes": [f"{p['banca']} · {p['label']} ({p.get('n', 0)} q)" for p in X["provas"]],
        "provas_detalhe": [{"banca": p["banca"], "uf": p.get("uf", ""), "cargo": p.get("cargo", ""), "ano": p.get("ano_prova") or p.get("ano") or ""} for p in X["provas"]],
    }
    return {"id": chave, "titulo": X["titulo"], "radar": arq, "total": X["total"], "padrao": X["padrao"],
            "vistas": [{"id": v["id"], "rotulo": v["rotulo"], "cor": v["cor"]} for v in X["vistas"]], "cen": cens,
            "nomes": X["nomes"], "ass": ass, "q": q, "provas": provas, "discursiva": X["discursiva"],
            "conc": {"vagas": conc["vagas"], "corrigidas": conc.get("discursivas_corrigidas"), "fases": conc["fases"],
                     "discursiva": conc["discursiva"], "status": conc["status"]},
            "local": X["local"], "resumo_radar": resumo_radar}


def indexar_materiais():
    """materiais/<disciplina>/<assunto>/<arquivos> → materiais/indice.json {"itens": {"DISC|assunto": [caminhos]}}."""
    raiz = os.path.join(RAIZ, "materiais")
    os.makedirs(raiz, exist_ok=True)
    itens = {}
    for d in sorted(os.listdir(raiz)):
        pd = os.path.join(raiz, d)
        if not os.path.isdir(pd):
            continue
        for s in sorted(os.listdir(pd)):
            ps = os.path.join(pd, s)
            if os.path.isdir(ps):
                arqs = sorted(f for f in os.listdir(ps) if os.path.isfile(os.path.join(ps, f)))
                if arqs:
                    itens[f"{d}|{s}"] = [f"materiais/{d}/{s}/{f}" for f in arqs]
    ind = {"_doc": "Índice dos materiais de estudo (seção 10.3), privado e fora do git. Gerado por scripts/gerar_planejador.py a partir "
                   "de materiais/<código da disciplina>/<assunto exatamente como no radar>/. Importe na página do planejador "
                   "(botão 'Importar materiais'); os caminhos são relativos à raiz do projeto.",
           "gerado_em": date.today().isoformat(), "itens": itens}
    with open(os.path.join(raiz, "indice.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(ind, f, ensure_ascii=False, indent=1)
    return len(itens)


def main():
    cloud_path = os.path.join(RAIZ, "config", "cloud.json")
    cloud = {}
    if os.path.exists(cloud_path):
        with open(cloud_path, encoding="utf-8") as fc:
            cloud = json.load(fc)
    dados = {"cargos": {k: cargo(k, *v) for k, v in RADARES.items()}, "params": cfg.carregar("planejador"),
             "cloud": {"url": cloud.get("supabase_url", ""), "key": cloud.get("supabase_anon_key", ""), "fase": cloud.get("fase_padrao", "pre_edital")},
             "gerado_em": date.today().strftime("%d/%m/%Y")}
    carga = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(os.path.join(AQUI, "planejador_modelo.html"), encoding="utf-8") as f:
        html = f.read().replace("__DADOS__", carga)
    for marca, arq in (("__VISUAL_CSS__", "visual.css"), ("__VISUAL_JS__", "visual.js"),
                       ("__APPROVAL_TECHNIQUES__", "approval-techniques.js")):
        with open(os.path.join(AQUI, arq), encoding="utf-8") as fv:
            html = html.replace(marca, fv.read())
    saida = os.path.join(RAIZ, "paineis", "planejador.html")
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    n = indexar_materiais()
    print(f"{saida} {os.path.getsize(saida)} bytes | cargos: {', '.join(dados['cargos'])} | materiais indexados: {n} assuntos")


if __name__ == "__main__":
    main()
