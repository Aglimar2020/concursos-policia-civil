#!/usr/bin/env python3
"""Corrige os placeholders hardcoded na Bússola."""
import json, math, os, sys
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from gerar_buscola import carregar_json, carregar_template, calcular_datas, encontrar_risco_numero_1, formatar_indice, formatar_intervalo

def gerar_corrigido(cargo):
    cfg_cargo = {
        "delegado": {
            "titulo": "Bússola PC-TO Delegado 2026",
            "eyebrow": "Polícia Civil do Tocantins · Cebraspe (contratado)",
            "link_fila_semana": "fila_semana_delegado.html",
            "link_radar_antigo": "../paineis/radar_pcto_delegado.html",
        },
        "oi": {
            "titulo": "Bússola PC-TO Oficial Investigador 2026",
            "eyebrow": "Polícia Civil do Tocantins · Cebraspe (contratado)",
            "link_fila_semana": "fila_semana_oi.html",
            "link_radar_antigo": "../paineis/radar_pcto_oi.html",
        },
    }[cargo]

    dados = carregar_json(cargo)
    template = carregar_template()
    anel = dados["anel_confianca"]
    risco = encontrar_risco_numero_1(dados["assuntos"])
    datas = calcular_datas()
    contagem_warn = sum(1 for i in dados["incertezas"] if i["tipo"] == "warn")
    circunferencia = 2 * math.pi * 52
    dash = round(anel["pct"] / 100 * circunferencia, 1)
    cor_map = {"Alta confiança": "var(--good)", "Confiança média": "var(--accent)", "Baixa confiança": "var(--warn)"}
    cor_anuel = cor_map.get(anel["label"], "var(--good)")

    substituicoes = {
        "{{CARGO_TXT}}": cfg_cargo["titulo"],
        "{{TITULO}}": cfg_cargo["titulo"],
        "{{EYEBROW}}": cfg_cargo["eyebrow"],
        "{{RISCO_DISC}}": risco["disc"],
        "{{RISCO_SUB}}": risco["sub"],
        "{{RISCO_ACAO}}": risco["acao"],
        "{{RISCO_INDICE}}": formatar_indice(risco["indice"]),
        "{{RISCO_INTERVALO}}": formatar_intervalo(risco.get("intervalo")),
        "{{RISCO_PCT}}": f"{risco['presenca_pct']:.1f}".replace(".", ","),
        "{{RISCO_CAMADA}}": risco["camada"].capitalize(),
        "{{ANEL_PCT}}": str(anel["pct"]),
        "{{ANEL_DASH}}": str(dash),
        "{{ANEL_LABEL}}": anel["label"],
        "{{ANEL_DETALHE}}": anel["detalhe"],
        "{{ANEL_EDT}}": str(anel["componentes"]["edital_oficial"]),
        "{{ANEL_PROV}}": str(anel["componentes"]["provas_recentes"]),
        "{{ANEL_BASE}}": str(anel["componentes"]["base_item_a_item"]),
        **datas,
        "{{LINK_FILA_SEMANA}}": cfg_cargo["link_fila_semana"],
        "{{LINK_RADAR_ANTIGO}}": cfg_cargo["link_radar_antigo"],
        "{{CONTAGEM_WARN}}": str(contagem_warn),
    }

    html = template
    for chave, valor in substituicoes.items():
        html = html.replace(chave, valor)

    # Injetar JSON
    json_inline = json.dumps(dados, ensure_ascii=False, indent=None, separators=(",", ":"))
    html = html.replace("/*{{JSON_DATA}}*/{}", json_inline)

    # Cor do anel
    html = html.replace('class="fill"', f'class="fill" style="stroke:{cor_anuel}"')

    out_dir = os.path.join(AQUI, "..", "static")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"buscola_{cargo}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    # Verificar
    with open(out_path, encoding="utf-8") as f:
        conteudo = f.read()

    print(f"Gerado: {out_path}")
    print(f"  DATA_HOJE substituído: {datas['DATA_HOJE'] in conteudo}")
    print(f"  {{DATA_HOJE}} restante: {'{{DATA_HOJE}}' in conteudo}")
    print(f"  {{23/11/2026}} hardcoded: {'{{23/11/2026}}' in conteudo}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Corrige placeholders hardcoded na Bússola do Radar 2.0.")
    parser.add_argument("cargos", nargs="*", default=["delegado", "oi"],
                        help="Cargos a gerar: delegado, oi (padrão: ambos)")
    args = parser.parse_args()
    for cargo in args.cargos:
        if cargo not in ("delegado", "oi"):
            print(f"Cargo desconhecido: {cargo}. Use 'delegado' ou 'oi'.")
            sys.exit(1)
        gerar_corrigido(cargo)