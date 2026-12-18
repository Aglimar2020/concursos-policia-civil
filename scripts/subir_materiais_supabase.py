#!/usr/bin/env python3
"""Envia materiais/extraidos/teoria_<DISC>.json e questoes_extras_<DISC>.json para o Supabase."""
from __future__ import annotations

import argparse
import getpass
import json
import os
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOUD_CFG = os.path.join(RAIZ, "config", "cloud.json")
OUT_DIR = os.path.join(RAIZ, "materiais", "extraidos")


def carregar_url() -> str:
    with open(CLOUD_CFG, encoding="utf-8") as f:
        url = (json.load(f).get("supabase_url") or "").strip().rstrip("/")
    if not url:
        raise RuntimeError("supabase_url nao encontrado em config/cloud.json")
    return url


def enviar_lotes(base_url: str, tabela: str, on_conflict: str, itens: list[dict], key: str) -> None:
    if not itens:
        print(f"  [{tabela}] nenhum item para enviar.")
        return
    cols = [c.strip() for c in on_conflict.split(",") if c.strip()]
    if cols:
        dedup: dict[tuple, dict] = {}
        for it in itens:
            k = tuple(it.get(c) for c in cols)
            if k not in dedup or len(json.dumps(it, ensure_ascii=False)) > len(json.dumps(dedup[k], ensure_ascii=False)):
                dedup[k] = it
        if len(dedup) < len(itens):
            print(f"  [{tabela}] aviso: {len(itens) - len(dedup)} chave(s) duplicada(s) removida(s) antes do envio.")
            itens = list(dedup.values())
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
            with urllib.request.urlopen(req, timeout=30) as r:
                r.read()
            env += len(lote)
            print(f"  [{tabela}] {env}/{len(itens)}")
        except urllib.error.HTTPError as e:
            print(f"ERRO [{tabela}] lote {i}: HTTP {e.code} -> {e.read().decode('utf-8', 'replace')}")
            break


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--disciplina", required=True, help="Codigo da disciplina (ex.: LPE)")
    args = ap.parse_args()
    disc = args.disciplina.strip().upper()

    t_path = os.path.join(OUT_DIR, f"teoria_{disc}.json")
    q_path = os.path.join(OUT_DIR, f"questoes_extras_{disc}.json")
    if not os.path.exists(t_path) and not os.path.exists(q_path):
        print(f"Nenhum arquivo extraido encontrado para {disc} em {OUT_DIR}.")
        return 1

    base_url = carregar_url()
    key = (os.environ.get("SUPABASE_SERVICE_KEY") or "").strip()
    if not key:
        key = getpass.getpass("Cole a chave service_role (ou sb_secret_...) do Supabase e aperte Enter: ").strip()
    if not key:
        print("Chave vazia; abortado.")
        return 1

    if os.path.exists(t_path):
        enviar_lotes(base_url, "materiais_conteudo", "disciplina,assunto,aula_origem", json.load(open(t_path, encoding="utf-8")), key)
    if os.path.exists(q_path):
        enviar_lotes(base_url, "questoes_extras", "disciplina,assunto,aula_origem,numero", json.load(open(q_path, encoding="utf-8")), key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
