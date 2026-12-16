#!/usr/bin/env python3
"""Envia questoes_img/questoes_texto.json para a tabela privada questoes_texto no Supabase."""
from __future__ import annotations

import getpass
import json
import os
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOUD_CFG = os.path.join(RAIZ, "config", "cloud.json")
TEXTO_JSON = os.path.join(RAIZ, "questoes_img", "questoes_texto.json")


def carregar_url() -> str:
    with open(CLOUD_CFG, encoding="utf-8") as f:
        url = (json.load(f).get("supabase_url") or "").strip().rstrip("/")
    if not url:
        raise RuntimeError("supabase_url nao encontrado em config/cloud.json")
    return url


def main() -> int:
    if not os.path.exists(TEXTO_JSON):
        print("Arquivo questoes_img/questoes_texto.json nao encontrado. Rode scripts/extrair_textos_questoes.py antes.")
        return 1
    with open(TEXTO_JSON, encoding="utf-8") as f:
        itens = json.load(f)

    base_url = carregar_url()
    service_key = (os.environ.get("SUPABASE_SERVICE_KEY") or "").strip()
    if not service_key:
        service_key = getpass.getpass("Cole a chave service_role (ou sb_secret_...) do Supabase e aperte Enter: ").strip()
    if not service_key:
        print("Chave vazia; abortado.")
        return 1

    print(f"Enviando {len(itens)} questoes (lotes de 200) para {base_url}/rest/v1/questoes_texto ...")
    enviadas = 0
    for i in range(0, len(itens), 200):
        lote = itens[i:i + 200]
        req = urllib.request.Request(
            f"{base_url}/rest/v1/questoes_texto?on_conflict=prova_id,numero",
            data=json.dumps(lote, ensure_ascii=False).encode("utf-8"),
            method="POST",
            headers={
                "apikey": service_key,
                "Authorization": f"Bearer {service_key}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates,return=minimal",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                r.read()
            enviadas += len(lote)
            print(f"  progresso: {enviadas}/{len(itens)}")
        except urllib.error.HTTPError as e:
            print(f"ERRO no lote {i}: HTTP {e.code} -> {e.read().decode('utf-8', 'replace')}")
            return 2

    print(f"Concluido: {enviadas} questoes enviadas com sucesso.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
