#!/usr/bin/env python3
"""Fase 4 (Modo Full): Organiza os PDFs visuais (Mapas Mentais e Lei Seca 2025.1) em dados/r2_staging/
com nomes neutros/limpos e gera manifesto_r2.json pronto para upload no Cloudflare R2.

Uso:
  py -3 -X utf8 -I scripts/preparar_r2_biblioteca.py
"""
import json
import os
import re
import shutil
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT_PATH = os.path.join(RAIZ, "dados", "catalogo", "catalogo_pcma_pcto26.json")
R2_DIR = os.path.join(RAIZ, "dados", "r2_staging")


def slug(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"^(?:001\s*-\s*)", "", s)
    s = re.sub(r"\b(?:todos os mapas|legislacao 360|2025\.1|lulu)\b", "", s, flags=re.I)
    s = re.sub(r"-[a-z0-9]{6}$", "", s, flags=re.I)
    s = re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower()
    return s or "material"


def main():
    if not os.path.exists(CAT_PATH):
        raise FileNotFoundError(f"Catálogo não encontrado: {CAT_PATH}. Rode scripts/triar_acervo_pcma.py antes.")
    cat = json.load(open(CAT_PATH, encoding="utf-8"))["itens"]
    visuais = [x for x in cat if x["familia"] in ("mapa_mental_visual", "lei_seca_visual") and x.get("pdf_mapa") and os.path.exists(x["pdf_mapa"])]
    os.makedirs(R2_DIR, exist_ok=True)

    manifesto = []
    tot_bytes = 0
    for idx, item in enumerate(visuais, 1):
        disc = item["disciplina"]
        tipo = "mapas" if item["familia"] == "mapa_mental_visual" else "lei_seca"
        nome_limpo = f"{disc.lower()}_{tipo}_{slug(item['titulo_aula'])}.pdf"
        rel_key = f"{disc}/{tipo}/{nome_limpo}"
        dest = os.path.join(R2_DIR, disc, tipo, nome_limpo)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(item["pdf_mapa"], dest)
        sz = os.path.getsize(dest)
        tot_bytes += sz
        manifesto.append({
            "id": idx,
            "disciplina": disc,
            "cargos": item["cargos_pcto26"].split("+") if item["cargos_pcto26"] else [],
            "tipo": tipo,
            "titulo": ("Mapa Mental · " if tipo == "mapas" else "Lei Seca 2025 · ") + disc,
            "r2_key": rel_key,
            "tamanho_mb": round(sz / (1024 * 1024), 2),
        })

    man_path = os.path.join(R2_DIR, "manifesto_r2.json")
    with open(man_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"total_arquivos": len(manifesto), "total_mb": round(tot_bytes / (1024 * 1024), 2), "itens": manifesto},
                  f, ensure_ascii=False, indent=2)
    print(f"Staging R2 pronto em {R2_DIR}: {len(manifesto)} PDFs ({tot_bytes/(1024*1024):.1f} MB) | manifesto: {man_path}")


if __name__ == "__main__":
    main()
