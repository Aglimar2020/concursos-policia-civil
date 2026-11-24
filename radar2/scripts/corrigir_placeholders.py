#!/usr/bin/env python3
"""Corrige placeholders hardcoded nas Bússolas geradas."""
import json, math, os, sys
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

def carregar_json(cargo):
    caminho = os.path.join(AQUI, "..", "static", f"{cargo}_fase1.json")
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)

def carregar_template():
    caminho = os.path.join(AQUI, "..", "templates", "buscola_modelo.html")
    with open(caminho, encoding="utf-8") as f:
        return f.read()

def calcular_datas():
    hoje = date.today()
    prova = hoje + timedelta(days=180)
    return {
        "DATA_HOJE": hoje.strftime("%d/%m/%Y"),
        "DATA_EDITAL": "sem data oficial",
        "DATA_PROVA": prova.strftime("%d/%m/%Y"),
        "DIAS_PROVA": str((prova - hoje).days),
    }

def gerar(cargo):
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
    datas = calcular_datas()
    anel = dados["anel_confianca"]

    # Encontrar risco nº 1
    prioritarios = [a for a in dados["assuntos"] if a["camada"] in ("garantia", "aposta")]
    risco = prioritarios[0] if prioritarios else dados["assuntos"][0]

    circunferencia = 2 * math.pi * 52
    dash = round(anel["pct"] / 100 * circunferencia, 1)
    cor_map = {"Alta confiança": "var(--good)", "Confiança média": "var(--accent)", "Baixa confiança": "var(--warn)"}
    cor_anuel = cor_map.get(anel["label"], "var(--good)")

    def fmt_iv(iv):
        if iv and iv[0] is not None:
            return f"{iv[0]:.1f}–{iv[1]:.1f}".replace(".", ",")
        return "—"

    substituicoes = {
        "{{CARGO_TXT}}": cfg_cargo["titulo"],
        "{{TITULO}}": cfg_cargo["titulo"],
        "{{EYEBROW}}": cfg_cargo["eyebrow"],
        "{{RISCO_DISC}}": risco["disc"],
        "{{RISCO_SUB}}": risco["sub"],
        "{{RISCO_ACAO}}": risco["acao"],
        "{{RISCO_INDICE}}": f"{risco['indice']:.2f}".replace(".", ","),
        "{{RISCO_INTERVALO}}": fmt_iv(risco.get("intervalo")),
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
        "{{CONTAGEM_WARN}}": str(sum(1 for i in dados["incertezas"] if i["tipo"] == "warn")),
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
    print(f"  Valor real presente: {datas['DATA_HOJE'] in conteudo}")

if __name__ == "__main__":
    gerar("delegado")
    gerar("oi")