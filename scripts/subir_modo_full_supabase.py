#!/usr/bin/env python3
"""Fase 5 (Modo Full): Envia os JSONs White-Label de dados/modo_full/ para o Supabase.

Uso:
  py -3 -X utf8 -I scripts/subir_modo_full_supabase.py --todas
  py -3 -X utf8 -I scripts/subir_modo_full_supabase.py --disciplina INF
  py -3 -X utf8 -I scripts/subir_modo_full_supabase.py --todas --limpar   # substitui dados antigos
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import urllib.error
import urllib.parse
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOUD_CFG = os.path.join(RAIZ, "config", "cloud.json")
FULL_DIR = os.path.join(RAIZ, "dados", "modo_full")
TODAS_DISCS = ["INF", "LP", "RLM", "DP", "LPE", "DPP", "DA", "DC", "CONT", "EST", "DH", "ML", "CRIM"]


def carregar_url() -> str:
    with open(CLOUD_CFG, encoding="utf-8") as f:
        url = (json.load(f).get("supabase_url") or "").strip().rstrip("/")
    if not url:
        raise RuntimeError("supabase_url não encontrado em config/cloud.json")
    return url


def limpar_disciplina(base_url: str, tabela: str, disc: str, key: str) -> None:
    req = urllib.request.Request(
        f"{base_url}/rest/v1/{tabela}?disciplina=eq.{urllib.parse.quote(disc)}",
        method="DELETE",
        headers={"apikey": key, "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()
    except urllib.error.HTTPError as e:
        print(f"  [aviso limpar {tabela}/{disc}] HTTP {e.code}")


def enviar_lotes(base_url: str, tabela: str, on_conflict: str, itens: list[dict], key: str) -> int:
    if not itens:
        return 0
    env = 0
    for i in range(0, len(itens), 100):
        lote = itens[i:i + 100]
        req = urllib.request.Request(
            f"{base_url}/rest/v1/{tabela}?on_conflict={on_conflict}",
            data=json.dumps(lote, ensure_ascii=False).encode("utf-8"),
            method="POST",
            headers={
                "apikey": key,
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates,return=minimal",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                r.read()
            env += len(lote)
        except urllib.error.HTTPError as e:
            print(f"  ERRO [{tabela}] lote {i}: HTTP {e.code} -> {e.read().decode('utf-8', 'replace')}")
            break
    return env


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--disciplina", help="Código da disciplina (ex.: INF)")
    ap.add_argument("--todas", action="store_true", help="Envia todas as 13 disciplinas extraídas")
    ap.add_argument("--limpar", action="store_true", help="Remove registros anteriores da disciplina antes de enviar")
    args = ap.parse_args()

    discs = TODAS_DISCS if args.todas else ([args.disciplina.upper()] if args.disciplina else [])
    if not discs:
        print("Informe --disciplina <COD> ou --todas")
        return

    base_url = carregar_url()
    key = (os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or "").strip()
    if not key:
        key = getpass.getpass("Cole a SUPABASE_SERVICE_ROLE_KEY (não aparece ao digitar): ").strip()
    if not key:
        print("Chave não informada. Abortado.")
        return

    tot_t, tot_q = 0, 0
    for disc in discs:
        tp = os.path.join(FULL_DIR, f"{disc}_teoria.json")
        qp = os.path.join(FULL_DIR, f"{disc}_questoes.json")
        t_rows, q_rows = [], []
        if os.path.exists(tp):
            for x in json.load(open(tp, encoding="utf-8")):
                t_rows.append({
                    "disciplina": disc,
                    "assunto": x["assunto"],
                    "titulo": f"Resumo Direcionado · {x['assunto']}",
                    "aula_origem": "ModoFull_Passo",
                    "conteudo_html": x["html"],
                    "n_paginas": int(x.get("origem_count") or 1),
                })
        if os.path.exists(qp):
            for idx, q in enumerate(json.load(open(qp, encoding="utf-8")), 1):
                q_rows.append({
                    "disciplina": disc,
                    "assunto": q.get("assunto") or disc,
                    "aula_origem": "ModoFull_CEB",
                    "numero": idx,
                    "origem": str(q.get("origem") or ""),
                    "banca": "CEBRASPE",
                    "formato": str(q.get("formato") or "mc5"),
                    "enunciado": q.get("enunciado") or "",
                    "alternativas": q.get("alternativas") or {},
                    "gabarito": str(q.get("gabarito") or ""),
                    "comentario": str(q.get("comentario") or ""),
                })
        if args.limpar:
            limpar_disciplina(base_url, "materiais_conteudo", disc, key)
            limpar_disciplina(base_url, "questoes_extras", disc, key)
        nt = enviar_lotes(base_url, "materiais_conteudo", "disciplina,assunto,aula_origem", t_rows, key)
        nq = enviar_lotes(base_url, "questoes_extras", "disciplina,assunto,aula_origem,numero", q_rows, key)
        tot_t += nt
        tot_q += nq
        print(f"[{disc:4s}] Enviado: {nt:2d} resumos · {nq:4d} questões CEBRASPE", flush=True)

    print(f"\nCONCLUÍDO! Total enviado ao Supabase: {tot_t} resumos · {tot_q:,} questões CEBRASPE.")


if __name__ == "__main__":
    main()
