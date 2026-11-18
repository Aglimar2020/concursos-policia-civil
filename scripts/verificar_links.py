#!/usr/bin/env python3
"""Testa os links oficiais da biblioteca (seção 9.5) e registra a situação em dados/provas/biblioteca.json.

Situação por arquivo: ok | quebrado (sem resposta 200) | mudou_tamanho (Content-Length ≠ bytes da cópia local)
| mudou_conteudo (com --hash: SHA-256 do arquivo do site ≠ cópia local). Grava `ultima_verificacao` e `situacao`.
Não baixa nada para provas/ (com --hash lê o arquivo do site só para calcular o hash, sem gravar).
Se a paginação mudar (mudou_*), rodar baixar_provas.py com o arquivo removido e mapear_paginas.py de novo.

Uso: py -3 -X utf8 -I scripts/verificar_links.py [--hash]
"""
import concurrent.futures as cf
import datetime
import hashlib
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca as bib  # noqa: E402


def testar(r, com_hash):
    c = bib.conf()
    if not bib.dominio_ok(r["url"]):
        return "quebrado", "domínio fora da lista oficial"
    try:
        req = urllib.request.Request(r["url"], method="GET" if com_hash else "HEAD", headers={"User-Agent": c["user_agent"]})
        with urllib.request.urlopen(req, timeout=c["timeout_s"]) as x:
            if x.status != 200:
                return "quebrado", f"HTTP {x.status}"
            if com_hash:
                h = hashlib.sha256(x.read()).hexdigest()
                return ("ok", "") if h == r.get("sha256") else ("mudou_conteudo", "hash diferente da cópia local")
            tam = x.headers.get("Content-Length")
            if tam and r.get("bytes") and int(tam) != r["bytes"]:
                return "mudou_tamanho", f"site {tam} B × local {r['bytes']} B"
            return "ok", ""
    except Exception as e:  # noqa: BLE001 (relatar e seguir)
        return "quebrado", str(e)[:80]


def main():
    com_hash = "--hash" in sys.argv
    hoje = datetime.date.today().isoformat()
    reg = bib.ler_registro()
    if not reg:
        sys.exit("dados/provas/biblioteca.json vazio: rode baixar_provas.py antes")
    itens = list(reg.values())
    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda r: testar(r, com_hash), itens))
    cont = {}
    for r, (sit, det) in zip(itens, res):
        r["situacao"], r["situacao_detalhe"], r["ultima_verificacao"] = sit, det, hoje
        cont[sit] = cont.get(sit, 0) + 1
        if sit != "ok":
            print(f"  {sit}: {r['prova_id']} {r['tipo']} {r['url']} {det}")
    bib.gravar_registro(reg)
    print("Links verificados:", len(itens), "·", " · ".join(f"{k} {v}" for k, v in sorted(cont.items())),
          "(com hash)" if com_hash else "(tamanho)")


if __name__ == "__main__":
    main()
