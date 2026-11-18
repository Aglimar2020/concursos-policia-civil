"""Leitura única dos parâmetros em config/ (seção 4: nada de número fixo no código).

Uso nos scripts (o -I não põe a pasta do script no sys.path, então ela é incluída explicitamente):
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import configuracao as cfg
"""
import json
import os
from functools import lru_cache

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(RAIZ, "config")


@lru_cache(maxsize=None)
def carregar(nome):
    """Lê config/<nome>.json."""
    with open(os.path.join(CONFIG, nome + ".json"), encoding="utf-8") as f:
        return json.load(f)


def recencia(banca, ano_prova):
    """Peso de recência pelo ANO DE APLICAÇÃO da prova. Ano ausente na tabela = erro (nunca inventar peso)."""
    tab = carregar("recencia")
    if banca not in tab:
        raise KeyError(f"config/recencia.json: banca sem tabela: {banca!r}")
    chave = str(int(ano_prova))
    if chave not in tab[banca]:
        raise KeyError(f"config/recencia.json: {banca} sem peso para {chave}; registre a decisão antes de usar")
    return tab[banca][chave]


def peso_cargo(banca, grupo_cargo):
    p = carregar("pesos_cargo")
    exc = p.get("excecoes_por_banca", {}).get(banca, {})
    if grupo_cargo in exc:
        return exc[grupo_cargo]
    return p["padrao"][grupo_cargo]


def grupos_cargo():
    return sorted(carregar("pesos_cargo")["padrao"])


def cortes_faixa():
    f = carregar("faixas")["faixas"]
    return f["A"], f["B"]


def faixa(esp100):
    a, b = cortes_faixa()
    return "A" if esp100 >= a else "B" if esp100 >= b else "C"


def params_modelo():
    """Mesmo formato do antigo dados/modelo_params.json (REC = tabela FGV), para os painéis e o _meta dos cenários."""
    f = carregar("faixas")
    a, b = cortes_faixa()
    return {"REC": carregar("recencia")["FGV"], "SMOOTH": f["suavizacao_presenca"], "EDITAL_MIX": f["mistura_edital"],
            "FAIXA_A": a, "FAIXA_B": b}


def cenarios(cargo):
    """cargo: 'delegado' ou 'oi'."""
    return carregar("cenarios_delegado" if cargo == "delegado" else "cenarios_oi")


def fmt_peso(v):
    """0.8333 -> '0,833'; 1.0 -> '1'; 0.35 -> '0,35' (texto para as notas dos cenários)."""
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")
