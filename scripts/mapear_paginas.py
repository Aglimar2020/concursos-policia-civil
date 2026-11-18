#!/usr/bin/env python3
"""Página de cada questão no PDF do caderno (seção 9.3) → dados/provas/paginas.csv.

Para cada parte do caderno (biblioteca.partes), lê o texto de cada página com pymupdf e procura o início de cada
questão em sequência estrita, nos dois sentidos (ida: primeira ocorrência depois da anterior; volta: última antes
da seguinte; vale a volta, que não cai na capa nem nas instruções; divergências ficam marcadas). Usa os números
que estão na base (provas parciais não são contínuas) e recusa padrão que ponha mais itens numa página do que o
teto do formato (grade de rascunho). Testa os padrões de
config/biblioteca.json na ordem e fica com o primeiro que acha todos os itens da parte; se nenhum achar, a parte
fica sem página (lacuna relatada). PDF sem camada de texto: páginas em config/biblioteca.json → mapeamento.paginas_manuais. Nada do texto é guardado: só prova, número, parte, página e padrão usado.

Uso: py -3 -X utf8 -I scripts/mapear_paginas.py
"""
import csv
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca as bib  # noqa: E402

SAIDA = os.path.join(bib.P, "paginas.csv")
COMBINADO = r"^\s*0*{n}(?:\s*$|\s+\S)"  # itens C/E: número sozinho (1-9) ou seguido do texto (10+)


def linhas(path):
    import pymupdf
    doc = pymupdf.open(path)
    return [(i, ln) for i, pg in enumerate(doc, 1) for ln in pg.get_text().split("\n")]


def sequencia(L, nums, padrao):
    """Do início para o fim: a questão k é a primeira ocorrência depois da anterior."""
    pos, res = 0, {}
    for k in nums:
        rx = re.compile(padrao.replace("{n}", str(k)))
        j = pos
        while j < len(L) and not rx.match(L[j][1]):
            j += 1
        if j >= len(L):
            break
        res[k] = L[j][0]
        pos = j + 1
    return res


def sequencia_inversa(L, nums, padrao):
    """Do fim para o início: a questão k é a última ocorrência antes da seguinte (evita capa e instruções)."""
    pos, res = len(L) - 1, {}
    for k in reversed(nums):
        rx = re.compile(padrao.replace("{n}", str(k)))
        j = pos
        while j >= 0 and not rx.match(L[j][1]):
            j -= 1
        if j < 0:
            break
        res[k] = L[j][0]
        pos = j - 1
    return res


def main():
    m = bib.conf()["mapeamento"]
    padroes = m["padroes"] + [COMBINADO]
    arqs = bib.arquivos()
    with open(os.path.join(bib.P, "questoes.csv"), encoding="utf-8") as f:
        base = {}
        for q in csv.DictReader(f):
            base.setdefault(q["prova_id"], []).append(int(q["numero"]))
    saida, lacunas, avisos = [], [], []
    for p in bib.provas_lista():
        teto = m["max_por_pagina"].get(p.get("formato") or "", m["max_por_pagina"]["padrao"])
        for parte in bib.partes(p):
            # o arquivo vem do link da parte (um caderno pode servir a duas partes, como no PC-DF 2019)
            cad = next(x for x in arqs if x["prova_id"] == p["id"] and x["url"] == parte["caderno_url"])
            path = os.path.join(bib.RAIZ, cad["arquivo"])
            a, b = map(int, parte["itens"].split("-"))
            if not os.path.exists(path):
                lacunas.append((p["id"], parte["nome"], "PDF ausente (rodar baixar_provas.py)"))
                continue
            nums = sorted(n for n in base.get(p["id"], []) if len(bib.partes(p)) == 1 or a <= n <= b)
            L = linhas(path)
            manual = m.get("paginas_manuais", {}).get(p["id"], {}).get(parte["nome"])
            if manual and not any(t.strip() for _, t in L):  # PDF sem camada de texto: páginas lidas à mão nas imagens
                for faixa, pg in manual.items():
                    x, y = map(int, faixa.split("-"))
                    saida += [{"prova_id": p["id"], "numero": k, "parte": parte["nome"], "pg": pg, "padrao": "manual",
                               "conferencia": "conferida à mão (PDF sem texto)"} for k in nums if x <= k <= y]
                continue
            for i, pad in enumerate(padroes):
                ida, volta = sequencia(L, nums, pad), sequencia_inversa(L, nums, pad)
                if len(ida) < len(nums) or len(volta) < len(nums):
                    continue
                if max(Counter(volta.values()).values()) > teto:
                    continue
                dif = [k for k in nums if ida[k] != volta[k]]
                ok_mao = set(m.get("divergencias_conferidas", {}).get(p["id"], []))
                if set(dif) - ok_mao:
                    avisos.append((p["id"], parte["nome"], f"padrão {i}: ida e volta divergem em {sorted(set(dif) - ok_mao)[:8]}"
                                   f"{'...' if len(dif) > 8 else ''} (vale a volta)"))
                saida += [{"prova_id": p["id"], "numero": k, "parte": parte["nome"], "pg": volta[k], "padrao": i,
                           "conferencia": ("conferida à mão" if k in ok_mao else "divergente") if k in dif else "ok"} for k in nums]
                break
            else:
                lacunas.append((p["id"], parte["nome"], f"nenhum padrão achou os {len(nums)} itens"))
    with open(SAIDA, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["prova_id", "numero", "parte", "pg", "padrao", "conferencia"])
        w.writeheader()
        w.writerows(saida)
    por = {}
    for r in saida:
        por[r["prova_id"]] = por.get(r["prova_id"], 0) + 1
    tot = {p["id"]: p["n_questoes"] for p in bib.provas_lista()}
    for pid, n in tot.items():
        if por.get(pid, 0) != n:
            print(f"  {pid}: {por.get(pid, 0)} de {n} questões com página")
    print(f"Questões com página: {len(saida)} de {sum(tot.values())} · provas completas: "
          f"{sum(1 for k in tot if por.get(k, 0) == tot[k])} de {len(tot)}")
    for l in lacunas:
        print("  LACUNA", *l)
    for l in avisos:
        print("  AVISO", *l)


if __name__ == "__main__":
    main()
