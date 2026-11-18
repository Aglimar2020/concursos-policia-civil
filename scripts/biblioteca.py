"""Lista única dos arquivos da biblioteca de provas (seção 9): de provas.json → partes × (caderno, gabarito).

Usado por baixar_provas.py, mapear_paginas.py, verificar_links.py, espelhar_drive.py e gerar_radar.py.
Registro por arquivo em dados/provas/biblioteca.json (tamanho, SHA-256, datas, situação do link, cópia no Drive).
"""
import json
import os
import re
from urllib.parse import urlparse

import configuracao as cfg

RAIZ = cfg.RAIZ
P = os.path.join(RAIZ, "dados", "provas")
REG = os.path.join(P, "biblioteca.json")


def conf():
    return cfg.carregar("biblioteca")


def provas_lista():
    with open(os.path.join(P, "provas.json"), encoding="utf-8") as f:
        return json.load(f)


def partes(p):
    """Partes do caderno de uma prova: as de provas.json ou, sem elas, um 'Caderno único' com os links da prova."""
    if p.get("partes"):
        return [{"nome": x["nome"], "itens": x["itens"], "n": x["n"],
                 "caderno_url": x["caderno_url"], "gabarito_url": x["gabarito_url"]} for x in p["partes"]]
    if not p.get("url_caderno"):
        return []
    return [{"nome": "Caderno único", "itens": f"1-{p['n_questoes']}", "n": p["n_questoes"],
             "caderno_url": p["url_caderno"], "gabarito_url": p.get("url_gabarito") or ""}]


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def pasta_prova(p):
    """provas/<banca>/<grupo de cargo>/<ano da prova>/<id>/ (relativa à raiz; mesmo desenho da E8)."""
    return "/".join([conf()["pasta_local"], _slug(p["banca"]), p["grupo_cargo"], str(p.get("ano_prova") or p["ano"]), p["id"]])


def arquivos(PV=None):
    """Um registro por arquivo (sem duplicar URL dentro da mesma prova)."""
    out = []
    for p in PV or provas_lista():
        vistos = set()
        for parte in partes(p):
            for tipo, k in (("caderno", "caderno_url"), ("gabarito", "gabarito_url")):
                url = parte[k]
                if not url or url in vistos:
                    continue
                vistos.add(url)
                nome = os.path.basename(urlparse(url).path)
                out.append({"prova_id": p["id"], "parte": parte["nome"], "itens": parte["itens"], "tipo": tipo,
                            "url": url, "arquivo": pasta_prova(p) + "/" + nome})
    return out


def dominio_ok(url):
    return urlparse(url).scheme == "https" and urlparse(url).hostname in conf()["dominios_permitidos"]


def ler_registro():
    if not os.path.exists(REG):
        return {}
    with open(REG, encoding="utf-8") as f:
        return {(r["prova_id"], r["url"]): r for r in json.load(f)}


def gravar_registro(reg):
    lista = sorted(reg.values(), key=lambda r: (r["prova_id"], r["parte"], r["tipo"], r["url"]))
    with open(REG, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)
