#!/usr/bin/env python3
"""Envia os recortes de questoes_img/ para o bucket privado 'questoes' no Supabase Storage."""
from __future__ import annotations

import argparse
import concurrent.futures
import getpass
import json
import os
import sys
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLOUD_CFG = os.path.join(RAIZ, "config", "cloud.json")
IMG_DIR = os.path.join(RAIZ, "questoes_img")
BUCKET = "questoes"


def carregar_url() -> str:
    with open(CLOUD_CFG, encoding="utf-8") as f:
        url = (json.load(f).get("supabase_url") or "").strip().rstrip("/")
    if not url:
        raise RuntimeError("supabase_url nao encontrado em config/cloud.json")
    return url


def garantir_bucket(base_url: str, service_key: str) -> None:
    req = urllib.request.Request(
        f"{base_url}/storage/v1/bucket",
        data=json.dumps({"id": BUCKET, "name": BUCKET, "public": False}).encode("utf-8"),
        method="POST",
        headers={
            "apikey": service_key,
            "Authorization": f"Bearer {service_key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            r.read()
        print(f"Bucket privado '{BUCKET}' criado.")
    except urllib.error.HTTPError as e:
        if e.code in (400, 409):
            print(f"Bucket '{BUCKET}' ja existe.")
        else:
            raise RuntimeError(f"Erro ao criar bucket ({e.code}): {e.read().decode('utf-8', 'replace')}")


def enviar_um(base_url: str, service_key: str, rel_path: str, abs_path: str) -> tuple[str, bool, str]:
    with open(abs_path, "rb") as f:
        data = f.read()
    req = urllib.request.Request(
        f"{base_url}/storage/v1/object/{BUCKET}/{rel_path}",
        data=data,
        method="POST",
        headers={
            "apikey": service_key,
            "Authorization": f"Bearer {service_key}",
            "Content-Type": "image/png",
            "x-upsert": "true",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            r.read()
        return rel_path, True, ""
    except urllib.error.HTTPError as e:
        return rel_path, False, f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:120]}"
    except Exception as e:
        return rel_path, False, str(e)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--provas", nargs="+", help="Opcional: enviar apenas estas pastas (ex.: PCMA26_OI)")
    ap.add_argument("--workers", type=int, default=6, help="Uploads simultaneos (padrao: 6)")
    args = ap.parse_args()

    if not os.path.isdir(IMG_DIR):
        print("Pasta questoes_img/ nao encontrada. Rode scripts/recortar_questoes.py antes.")
        return 1

    base_url = carregar_url()
    service_key = (os.environ.get("SUPABASE_SERVICE_KEY") or "").strip()
    if not service_key:
        service_key = getpass.getpass("Cole a chave service_role (secret) do Supabase e aperte Enter: ").strip()
    if not service_key:
        print("Chave vazia; abortado.")
        return 1
    if service_key.startswith("sb_secret_") or service_key.count(".") != 2:
        print("ERRO: Voce colou uma chave no formato 'sb_secret_...' (ou invalida).")
        print("O Supabase Storage exige a chave JWT 'service_role' (comeca com 'eyJ...').")
        print("No Supabase: Project Settings -> API Keys -> aba 'Legacy anon, service_role API keys' -> copie 'service_role'.")
        return 1

    garantir_bucket(base_url, service_key)

    alvo_provas = set(args.provas) if args.provas else None
    itens = []
    for pid in sorted(os.listdir(IMG_DIR)):
        pasta = os.path.join(IMG_DIR, pid)
        if not os.path.isdir(pasta):
            continue
        if alvo_provas and pid not in alvo_provas:
            continue
        for fn in sorted(os.listdir(pasta)):
            if fn.lower().endswith(".png"):
                itens.append((f"{pid}/{fn}", os.path.join(pasta, fn)))

    if not itens:
        print("Nenhuma imagem PNG encontrada para enviar.")
        return 1

    print(f"Enviando {len(itens)} imagens para {base_url}/storage/v1/object/{BUCKET}/ ...")
    # Testa o primeiro arquivo antes do lote para falhar rapido se houver erro de permissao
    rel0, ok0, err0 = enviar_um(base_url, service_key, itens[0][0], itens[0][1])
    if not ok0:
        print(f"ERRO no teste inicial ({rel0}): {err0}")
        return 2
    ok, falhas = 1, []
    restantes = itens[1:]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(enviar_um, base_url, service_key, rel, abs_p) for rel, abs_p in restantes]
        for idx, fut in enumerate(concurrent.futures.as_completed(futs), 2):
            rel, sucesso, err = fut.result()
            if sucesso:
                ok += 1
            else:
                falhas.append((rel, err))
            if idx % 100 == 0 or idx == len(itens):
                print(f"  progresso: {idx}/{len(itens)} (ok={ok}, erros={len(falhas)})")

    print(f"Concluido: {ok} enviadas, {len(falhas)} erros.")
    for rel, err in falhas[:10]:
        print(f"  [ERRO] {rel}: {err}")
    return 0 if not falhas else 2


if __name__ == "__main__":
    raise SystemExit(main())
