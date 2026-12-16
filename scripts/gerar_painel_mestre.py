#!/usr/bin/env python3
"""Gera paineis/painel_mestre.html (Painel do Professor para acompanhar alunos via Supabase)."""
import json
import os
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)


def main():
    cloud_path = os.path.join(RAIZ, "config", "cloud.json")
    cloud = {}
    if os.path.exists(cloud_path):
        with open(cloud_path, encoding="utf-8") as f:
            cloud = json.load(f)
    dados = {
        "cloud": {"url": cloud.get("supabase_url", ""), "key": cloud.get("supabase_anon_key", "")},
        "gerado_em": date.today().strftime("%d/%m/%Y"),
    }
    carga = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(os.path.join(AQUI, "painel_mestre_modelo.html"), encoding="utf-8") as f:
        html = f.read().replace("__DADOS__", carga)
    saida = os.path.join(RAIZ, "paineis", "painel_mestre.html")
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"{saida} {os.path.getsize(saida)} bytes")


if __name__ == "__main__":
    main()
