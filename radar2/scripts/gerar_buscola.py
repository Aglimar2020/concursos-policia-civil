#!/usr/bin/env python3
"""Gera a página Bússola (Camada 1 do Radar 2.0) para cada cargo.

Uso:
  py -3 -X utf8 -I radar2/scripts/gerar_buscola.py            # ambos os cargos
  py -3 -X utf8 -I radar2/scripts/gerar_buscola.py delegado   # só Delegado
  py -3 -X utf8 -I radar2/scripts/gerar_buscola.py oi         # só Oficial Investigador

Lê radar2/static/<cargo>_fase1.json + radar2/templates/buscola_modelo.html
e grava radar2/static/buscola_<cargo>.html (autossuficiente, abre offline).
"""
import json
import math
import os
import sys
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))

CARGOS = {
    "delegado": {
        "titulo": "Bússola PC-TO Delegado 2026",
        "eyebrow": "Polícia Civil do Tocantins · Cebraspe (contratado)",
        "link_radar_antigo": "../paineis/radar_pcto_delegado.html",
        "link_fila_semana": "fila_semana_delegado.html",
        "link_mapa_apostas": "mapa_apostas_delegado.html",
        "link_linha_tempo": "linha_tempo_delegado.html",
    },
    "oi": {
        "titulo": "Bússola PC-TO Oficial Investigador 2026",
        "eyebrow": "Polícia Civil do Tocantins · Cebraspe (contratado)",
        "link_radar_antigo": "../paineis/radar_pcto_oi.html",
        "link_fila_semana": "fila_semana_oi.html",
        "link_mapa_apostas": "mapa_apostas_oi.html",
        "link_linha_tempo": "linha_tempo_oi.html",
    },
}


def carregar_json(cargo):
    caminho = os.path.join(AQUI, "..", "static", f"{cargo}_fase1.json")
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def carregar_template():
    caminho = os.path.join(AQUI, "..", "templates", "buscola_modelo.html")
    with open(caminho, encoding="utf-8") as f:
        return f.read()


def encontrar_risco_numero_1(assuntos):
    """O assunto de maior índice com camada garantia ou aposta é o risco nº 1.
    Se todos forem loteria, pega o de maior índice."""
    prioritarios = [a for a in assuntos if a["camada"] in ("garantia", "aposta")]
    alvo = prioritarios[0] if prioritarios else assuntos[0]
    return alvo


def formatar_intervalo(iv):
    """Formata intervalo [min, max] como 'min–max' ou '—' se não disponível."""
    if iv and iv[0] is not None and iv[1] is not None:
        return f"{iv[0]:.1f}–{iv[1]:.1f}".replace(".", ",")
    return "—"


def calcular_datas():
    hoje = date.today()
    prova = hoje + timedelta(days=180)
    edital_estimado = hoje + timedelta(days=90)
    dias_prova = (prova - hoje).days
    return {
        "{{DATA_HOJE}}": hoje.strftime("%d/%m/%Y"),
        "{{DATA_EDITAL}}": "sem data oficial",
        "{{DATA_PROVA}}": prova.strftime("%d/%m/%Y"),
        "{{DIAS_PROVA}}": str(dias_prova),
    }


def formatar_indice(valor):
    """Formata índice com vírgula decimal brasileira."""
    return f"{valor:.2f}".replace(".", ",")


def gerar(cargo):
    cfg_cargo = CARGOS[cargo]
    dados = carregar_json(cargo)
    template = carregar_template()

    anel = dados["anel_confianca"]
    risco = encontrar_risco_numero_1(dados["assuntos"])
    datas = calcular_datas()

    # Contagem de avisos no painel de incerteza
    contagem_warn = sum(1 for i in dados["incertezas"] if i["tipo"] == "warn")

    # Anel SVG: circunferência = 2 * pi * r = 2 * 3.14159 * 52 ≈ 326.7
    circunferencia = 2 * math.pi * 52
    dash = round(anel["pct"] / 100 * circunferencia, 1)

    # Cor do anel baseada no nível
    cor_map = {"Alta confiança": "var(--good)", "Confiança média": "var(--accent)", "Baixa confiança": "var(--warn)"}
    cor_anuel = cor_map.get(anel["label"], "var(--good)")

    # Substituições
    substituicoes = {
        "{{CARGO_TXT}}": cfg_cargo["titulo"],
        "{{TITULO}}": cfg_cargo["titulo"],
        "{{EYEBROW}}": cfg_cargo["eyebrow"],
        # Risco nº 1
        "{{RISCO_DISC}}": risco["disc"],
        "{{RISCO_SUB}}": risco["sub"],
        "{{RISCO_ACAO}}": risco["acao"],
        "{{RISCO_INDICE}}": formatar_indice(risco["indice"]),
        "{{RISCO_INTERVALO}}": formatar_intervalo(risco.get("intervalo")),
        "{{RISCO_PCT}}": f"{risco['presenca_pct']:.1f}".replace(".", ","),
        "{{RISCO_CAMADA}}": risco["camada"].capitalize(),
        # Anel de confiança
        "{{ANEL_PCT}}": str(anel["pct"]),
        "{{ANEL_DASH}}": str(dash),
        "{{ANEL_LABEL}}": anel["label"],
        "{{ANEL_DETALHE}}": anel["detalhe"],
        "{{ANEL_EDT}}": str(anel["componentes"]["edital_oficial"]),
        "{{ANEL_PROV}}": str(anel["componentes"]["provas_recentes"]),
        "{{ANEL_BASE}}": str(anel["componentes"]["base_item_a_item"]),
        # Datas
        **datas,
        # Links
        "{{LINK_FILA_SEMANA}}": cfg_cargo["link_fila_semana"],
        "{{LINK_MAPA_APOSTAS}}": cfg_cargo["link_mapa_apostas"],
        "{{LINK_LINHA_TEMPO}}": cfg_cargo["link_linha_tempo"],
        "{{LINK_RADAR_ANTIGO}}": cfg_cargo["link_radar_antigo"],
        # Incertezas
        "{{CONTAGEM_WARN}}": str(contagem_warn),
    }

    html = template
    for chave, valor in substituicoes.items():
        html = html.replace(chave, valor)

    # Injetar JSON completo no const D (para o painel de incertezas dinâmico)
    json_inline = json.dumps(dados, ensure_ascii=False, indent=None, separators=(",", ":"))
    html = html.replace("/*{{JSON_DATA}}*/{}", json_inline)

    # Ajustar cor do anel via style inline no elemento .fill
    html = html.replace(
        'class="fill"',
        f'class="fill" style="stroke:{cor_anuel}"',
    )

    out_dir = os.path.join(AQUI, "..", "static")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"buscola_{cargo}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Gerado: {out_path}")
    print(f"  Risco nº 1: {risco['disc']} · {risco['sub']} ({formatar_indice(risco['indice'])})")
    print(f"  Anel: {anel['pct']}% ({anel['label']})")
    print(f"  Avisos: {contagem_warn}")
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