#!/usr/bin/env python3
"""Normaliza os dados extraídos dos Radares FGV para o esquema multibanca.

Entrada: dados/brutos/radar_pcto_delegado.json e radar_fgv_policia_civil.json
Saída (em dados/):
  disciplinas.json            códigos e nomes de disciplinas (união dos radares)
  (parâmetros do modelo: em config/, não mais gerados aqui)
  provas/provas.json          metadados de cada prova (banca, UF, ano, cargo)
  provas/questoes.csv         questões classificadas + gabarito (sem enunciado)
  provas/estrutura.csv        nº de questões por disciplina em cada prova
  provas/assuntos_<radar>.json ranking de assuntos por radar (campos nomeados)
Uso: py -3 -X utf8 -I scripts/normalizar.py

ATENÇÃO: este script recria a base só com as provas dos brutos (FGV e Aroeira).
Se a base já tiver provas de outra origem (ex.: Cebraspe, incluídas por
adicionar_caderno.py), ele se recusa a rodar, porque apagaria essas provas.
Só use --forcar se quiser mesmo reconstruir a base do zero.
"""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esquema  # noqa: E402  (seção 9.1)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRUTOS = os.path.join(RAIZ, "dados", "brutos")
SAIDA = os.path.join(RAIZ, "dados")
PROVAS = os.path.join(SAIDA, "provas")

RADARES = {
    "delegado": "radar_pcto_delegado.json",
    "policia_civil": "radar_fgv_policia_civil.json",
}

# sufixo do código da prova -> grupo de cargo usado pelos radares
GRUPOS = {
    "DEL": ("Delegado", "delegado"),
    "AGT": ("Agente", "investigador_agente"),
    "INV": ("Investigador", "investigador_agente"),
    "OI": ("Oficial Investigador", "investigador_agente"),
    "INSP": ("Inspetor", "investigador_agente"),
    "ESC": ("Escrivão", "escrivao"),
    "PAP": ("Papiloscopista", "papiloscopista"),
    "APJ": ("Agente de Polícia Judicial", "policia_judicial"),
    "PJ": ("Técnico Judiciário, Polícia Judicial", "policia_judicial"),
}


def carregar(nome):
    with open(os.path.join(BRUTOS, nome), encoding="utf-8") as f:
        return json.load(f)


def grupo_do_codigo(k):
    sufixo = k.split("_")[-1]
    return GRUPOS.get(sufixo, (sufixo, "outros"))


def provas_fora_dos_brutos(dados):
    """Ids de provas já na base (questoes.csv ou provas.json) que não vêm dos brutos."""
    dos_brutos = {p["k"] for d in dados.values() for p in d["provas"] + d["outras"]}
    na_base = set()
    q_path = os.path.join(PROVAS, "questoes.csv")
    if os.path.exists(q_path):
        with open(q_path, encoding="utf-8", newline="") as f:
            na_base |= {r["prova_id"] for r in csv.DictReader(f)}
    p_path = os.path.join(PROVAS, "provas.json")
    if os.path.exists(p_path):
        with open(p_path, encoding="utf-8") as f:
            na_base |= {p["id"] for p in json.load(f)}
    return sorted(na_base - dos_brutos)


def main():
    dados = {r: carregar(a) for r, a in RADARES.items()}
    extras = provas_fora_dos_brutos(dados)
    if extras and "--forcar" not in sys.argv[1:]:
        print("RECUSADO: a base tem", len(extras), "prova(s) que não vêm dos brutos e seriam apagadas:")
        print("  " + ", ".join(extras))
        print("Nada foi gravado. Para incluir ou atualizar uma prova, use scripts/adicionar_caderno.py.")
        sys.exit(2)
    os.makedirs(PROVAS, exist_ok=True)

    # ---- disciplinas (união; nomes do radar de Delegado têm prioridade)
    disc = {}
    for r in ("delegado", "policia_civil"):
        for d in dados[r]["disc"]:
            c = d["c"]
            if c not in disc:
                disc[c] = {"codigo": c, "nome": d["nome"], "bloco": d["bloco"], "nomes_alternativos": []}
            elif d["nome"] != disc[c]["nome"] and d["nome"] not in disc[c]["nomes_alternativos"]:
                disc[c]["nomes_alternativos"].append(d["nome"])
    # disciplinas que só aparecem em provas de outras bancas (ex.: Cebraspe PC-MA 2026)
    for c, nome in (("DDIG", "Direito Digital"), ("DPC", "Direito Processual Civil"), ("DAGR", "Direito Agrário"), ("DEMP", "Direito Empresarial"), ("DEL", "Direito Eleitoral"), ("ATU", "Atualidades"), ("ETI", "Ética no Serviço Público")):
        disc.setdefault(c, {"codigo": c, "nome": nome, "bloco": "Jurídicas", "nomes_alternativos": []})
    with open(os.path.join(SAIDA, "disciplinas.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(list(disc.values()), f, ensure_ascii=False, indent=1)

    # ---- parâmetros do modelo (idênticos nos dois radares; confere)
    p1, p2 = dados["delegado"]["params"], dados["policia_civil"]["params"]
    assert p1 == p2, "parâmetros divergem entre os radares"
    # Desde 18/11/2026 os parâmetros vivem em config/ (recencia.json, faixas.json); dados/modelo_params.json foi removido.
    with open(os.path.join(RAIZ, "config", "recencia.json"), encoding="utf-8") as f:
        rec_fgv = json.load(f)["FGV"]
    if rec_fgv != p1["REC"]:
        print("AVISO: a recência FGV dos brutos difere de config/recencia.json; a config prevalece.")

    # ---- provas (sem duplicar a mesma prova que aparece nos dois radares)
    provas = {}
    for r in ("delegado", "policia_civil"):
        for p in dados[r]["provas"] + dados[r]["outras"]:
            k = p["k"]
            cargo, grupo = grupo_do_codigo(k)
            reg = {
                "id": k,
                "banca": p.get("banca", "FGV"),
                "uf": p["uf"],
                "ano": p["ano"],
                "nome": p["nome"],
                "cargo": cargo,
                "grupo_cargo": grupo,
                "n_questoes": p["n"],
                "uso": p["uso"],
                "peso_cargo": p["tipo"],
                "peso_no_radar": {r: p["peso"]},
                "gabarito_situacao": p.get("gabsit", ""),
                "url_caderno": p.get("caderno", ""),
                "url_gabarito": p.get("gabarito", ""),
                "url_pagina": p.get("pagina", ""),
                "fonte_oficial": True,
                "radares_de_origem": [r],
            }
            if k in provas:
                provas[k]["peso_no_radar"].update(reg["peso_no_radar"])
                provas[k]["radares_de_origem"].append(r)
                for campo in ("url_caderno", "url_gabarito", "url_pagina", "gabarito_situacao"):
                    if not provas[k][campo] and reg[campo]:
                        provas[k][campo] = reg[campo]
            else:
                provas[k] = reg
    with open(os.path.join(PROVAS, "provas.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(list(provas.values()), f, ensure_ascii=False, indent=1)

    # ---- questões classificadas (dedupe por prova+nº; guarda só classificação e gabarito)
    vistos, linhas = set(), []
    for r in ("delegado", "policia_civil"):
        for prova, num, dc, subtema, assunto, gab, sit in dados[r]["bank"]:
            chave = (prova, num)
            if chave in vistos:
                continue
            vistos.add(chave)
            pv = provas[prova]
            linhas.append({
                "prova_id": prova, "banca": pv["banca"], "uf": pv["uf"], "ano": pv["ano"],
                "grupo_cargo": pv["grupo_cargo"], "numero": num,
                "disciplina": dc, "subtema": subtema, "assunto": assunto,
                "gabarito": gab or "", "gabarito_situacao": sit,
            })
    linhas = esquema.migrar_linhas(linhas)  # status, obs e situação padronizada (seção 9.1)
    campos = esquema.CAMPOS_Q
    with open(os.path.join(PROVAS, "questoes.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)

    # ---- estrutura por disciplina de cada prova (mapa de calor)
    est, vistos_e = [], set()
    for r in ("delegado", "policia_civil"):
        for prova, mapa in dados[r]["heat"].items():
            if prova in vistos_e:
                continue
            vistos_e.add(prova)
            pv = provas.get(prova)
            for dc, n in mapa.items():
                est.append({"prova_id": prova, "banca": pv["banca"] if pv else "", "grupo_cargo": pv["grupo_cargo"] if pv else "",
                            "disciplina": dc, "n_questoes": n, "fonte_oficial": True})
    with open(os.path.join(PROVAS, "estrutura.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(est[0].keys()))
        w.writeheader()
        w.writerows(est)

    # ---- assuntos por radar (campos nomeados)
    for r in ("delegado", "policia_civil"):
        itens = []
        for a in dados[r]["ass"]:
            itens.append({
                "disciplina": a[0], "assunto": a[1], "prioridade": a[2], "questoes": a[3],
                "provas": a[4], "indice": a[5], "ultima_ano": a[6], "recorte_cobrado": a[7],
                "referencias": a[8], "ranking": a[9], "acumulado": a[10], "nucleo": a[11],
            })
        with open(os.path.join(PROVAS, f"assuntos_{r}.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(itens, f, ensure_ascii=False, indent=1)

    print("disciplinas:", len(disc))
    print("provas:", len(provas))
    print("questões classificadas:", len(linhas))
    print("linhas de estrutura:", len(est))


if __name__ == "__main__":
    main()
