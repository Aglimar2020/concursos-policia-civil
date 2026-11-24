#!/usr/bin/env python3
"""Debug: verifica se o template tem os placeholders corretos e testa a geração."""
import json, math, os, sys
from datetime import date, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from gerar_buscola import carregar_template, carregar_json, calcular_datas, encontrar_risco_numero_1, formatar_indice, formatar_intervalo

cargo = "delegado"
template = carregar_template()
dados = carregar_json(cargo)
datas = calcular_datas()

print(f"Template lido: {len(template)} chars")
print(f"DATA_HOJE no template: {{'{{DATA_HOJE}}' in template}}")
print(f"Datas geradas: {datas}")

# Verificar se há valores hardcoded no template
hardcoded_vals = ["{{23/11/2026}}", "{{sem data oficial}}", "{{22/05/2027}}", "{{180}}"]
for val in hardcoded_vals:
    if val in template:
        print(f"ALERTA: Template tem valor hardcoded: {val}")

# Testar substituição
anel = dados["anel_confianca"]
risco = encontrar_risco_numero_1(dados["assuntos"])
circunferencia = 2 * math.pi * 52
dash = round(anel["pct"] / 100 * circunferencia, 1)

substituicoes = {
    "{{CARGO_TXT}}": f"Bússola PC-TO {cargo.capitalize()} 2026",
    "{{TITULO}}": f"Bússola PC-TO {cargo.capitalize()} 2026",
    "{{EYEBROW}}": "Polícia Civil do Tocantins · Cebraspe (contratado)",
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
    "{{LINK_FILA_SEMANA}}": f"fila_semana_{cargo}.html",
    "{{LINK_RADAR_ANTIGO}}": f"../paineis/radar_pcto_{cargo}.html",
    "{{CONTAGEM_WARN}}": str(sum(1 for i in dados["incertezas"] if i["tipo"] == "warn")),
}

html = template
for chave, valor in substituicoes.items():
    html = html.replace(chave, valor)

# Verificar substituição
print(f"\nDATA_HOJE substituído: {datas['DATA_HOJE'] in html}")
print(f"23/11/2026 hardcoded restante: {'{{23/11/2026}}' in html}")

# Gravar para verificação
out_path = os.path.join(AQUI, "..", "static", f"buscola_{cargo}_debug.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html)
print(f"\nDebug HTML gerado: {out_path}")