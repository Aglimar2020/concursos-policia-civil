#!/usr/bin/env python3
"""Gera a página Mapa de Apostas (Trilha B do Radar 2.0).

Uso:
 py -3 -X utf8 -I radar2/scripts/gerar_mapa_apostas.py # ambos os cargos
 py -3 -X utf8 -I radar2/scripts/gerar_mapa_apostas.py delegado
 py -3 -X utf8 -I radar2/scripts/gerar_mapa_apostas.py oi
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))

CARGOS = {
    "delegado": {
        "titulo": "Mapa de Apostas — PC-TO Delegado 2026",
        "link_buscola": "buscola_delegado.html",
        "link_fila_semana": "fila_semana_delegado.html",
        "link_linha_tempo": "linha_tempo_delegado.html",
        "link_radar_antigo": "../paineis/radar_pcto_delegado.html",
    },
    "oi": {
        "titulo": "Mapa de Apostas — PC-TO Oficial Investigador 2026",
        "link_buscola": "buscola_oi.html",
        "link_fila_semana": "fila_semana_oi.html",
        "link_linha_tempo": "linha_tempo_oi.html",
        "link_radar_antigo": "../paineis/radar_pcto_oi.html",
    },
}

def carregar_json(cargo):
    caminho = os.path.join(AQUI, "..", "static", f"{cargo}_fase1.json")
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)

def carregar_template():
    caminho = os.path.join(AQUI, "..", "templates", "mapa_apostas_modelo.html")
    with open(caminho, encoding="utf-8") as f:
        return f.read()

def gerar(cargo):
    cfg_cargo = CARGOS[cargo]
    dados = carregar_json(cargo)
    template = carregar_template()

    substituicoes = {
        "{{CARGO_TXT}}": cfg_cargo["titulo"],
        "{{TITULO}}": cfg_cargo["titulo"],
        "{{LINK_BUSCOLA}}": cfg_cargo["link_buscola"],
        "{{LINK_FILA_SEMANA}}": cfg_cargo["link_fila_semana"],
        "{{LINK_LINHA_TEMPO}}": cfg_cargo["link_linha_tempo"],
        "{{LINK_RADAR_ANTIGO}}": cfg_cargo["link_radar_antigo"],
    }

    html = template
    for chave, valor in substituicoes.items():
        html = html.replace(chave, valor)

    # Injetar JSON completo no const D
    json_inline = json.dumps(dados, ensure_ascii=False, indent=None, separators=(",", ":"))
    html = html.replace("/*{{JSON_DATA}}*/{}", json_inline)

    out_dir = os.path.join(AQUI, "..", "static")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"mapa_apostas_{cargo}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Gerado: {out_path}")
    print(f" Disciplinas no mapa: {len(dados.get('mapa_apostas', []))}")
    return out_path

def main():
    alvos = sys.argv[1:] if len(sys.argv) > 1 else ["delegado", "oi"]
    for cargo in alvos:
        if cargo not in CARGOS:
            print(f"Cargo desconhecido: {cargo}. Use 'delegado' ou 'oi'.")
            sys.exit(1)
        gerar(cargo)

if __name__ == "__main__":
    main()