#!/usr/bin/env python3
"""Gera a página Fila da Semana (Camada 2 do Radar 2.0) para cada cargo.

Uso:
    py -3 -X utf8 -I radar2/scripts/gerar_fila_semana.py            # ambos os cargos
    py -3 -X utf8 -I radar2/scripts/gerar_fila_semana.py delegado   # só Delegado
    py -3 -X utf8 -I radar2/scripts/gerar_fila_semana.py oi         # só Oficial Investigador

Lê radar2/static/<cargo>_fase1.json + radar2/templates/fila_semana_modelo.html
e grava radar2/static/fila_semana_<cargo>.html (autossuficiente, abre offline).
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))

CARGOS = {
    "delegado": {
        "titulo": "Fila da Semana — PC-TO Delegado 2026",
        "link_buscola": "buscola_delegado.html",
        "link_radar_antigo": "../paineis/radar_pcto_delegado.html",
        "link_mapa_apostas": "mapa_apostas_delegado.html",
        "link_linha_tempo": "linha_tempo_delegado.html",
    },
    "oi": {
        "titulo": "Fila da Semana — PC-TO Oficial Investigador 2026",
        "link_buscola": "buscola_oi.html",
        "link_radar_antigo": "../paineis/radar_pcto_oi.html",
        "link_mapa_apostas": "mapa_apostas_oi.html",
        "link_linha_tempo": "linha_tempo_oi.html",
    },
}


def carregar_json(cargo):
    caminho = os.path.join(AQUI, "..", "static", f"{cargo}_fase1.json")
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def carregar_template():
    caminho = os.path.join(AQUI, "..", "templates", "fila_semana_modelo.html")
    with open(caminho, encoding="utf-8") as f:
        return f.read()


def calcular_resumo(fila):
    dias_ativos = sum(1 for d in fila if d.get("blocos"))
    total_horas = round(sum(d.get("horas", 0) for d in fila), 1)
    total_blocos = sum(len(d.get("blocos", [])) for d in fila)
    disciplinas = set()
    for d in fila:
        for b in d.get("blocos", []):
            disciplinas.add(b["disc"])
    return {
        "{{DIAS_ATIVOS}}": str(dias_ativos),
        "{{TOTAL_HORAS}}": f"{total_horas:.1f}".replace(".", ","),
        "{{TOTAL_BLOCOS}}": str(total_blocos),
        "{{TOTAL_DISCIPLINAS}}": str(len(disciplinas)),
    }


def gerar(cargo):
    cfg_cargo = CARGOS[cargo]
    dados = carregar_json(cargo)
    template = carregar_template()

    resumo = calcular_resumo(dados.get("fila_semana", []))

    substituicoes = {
        "{{CARGO_TXT}}": cfg_cargo["titulo"],
        "{{TITULO}}": cfg_cargo["titulo"],
        "{{LINK_BUSCOLA}}": cfg_cargo["link_buscola"],
        "{{LINK_MAPA_APOSTAS}}": cfg_cargo["link_mapa_apostas"],
        "{{LINK_LINHA_TEMPO}}": cfg_cargo["link_linha_tempo"],
        "{{LINK_RADAR_ANTIGO}}": cfg_cargo.get("link_radar_antigo", ""),
        **resumo,
    }

    html = template
    for chave, valor in substituicoes.items():
        html = html.replace(chave, valor)

    # Injetar JSON completo no const D
    json_inline = json.dumps(dados, ensure_ascii=False, indent=None, separators=(",", ":"))
    html = html.replace("/*{{JSON_DATA}}*/{}", json_inline)

    out_dir = os.path.join(AQUI, "..", "static")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"fila_semana_{cargo}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Gerado: {out_path}")
    print(f"  Dias ativos: {resumo['{{DIAS_ATIVOS}}']} · Horas: {resumo['{{TOTAL_HORAS}}']} · "
          f"Blocos: {resumo['{{TOTAL_BLOCOS}}']} · Disciplinas: {resumo['{{TOTAL_DISCIPLINAS}}']}")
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