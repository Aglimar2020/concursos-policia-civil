#!/usr/bin/env python3
"""Gera paineis/tutorial.html (guia dinâmico e interativo para os alunos)."""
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
        "whatsapp": cloud.get("whatsapp_suporte", ""),
        "gerado_em": date.today().strftime("%d/%m/%Y"),
    }
    carga = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(os.path.join(AQUI, "tutorial_modelo.html"), encoding="utf-8") as f:
        html = f.read().replace("__DADOS__", carga)
    saida = os.path.join(RAIZ, "paineis", "tutorial.html")
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"{saida} {os.path.getsize(saida)} bytes")


if __name__ == "__main__":
    main()
