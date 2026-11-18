"""Regras específicas do PC-TO por cima do modelo (seção 5): previsão Cebraspe 50/50, regra de presença
recente, mistura Cebraspe × FGV e selo de confiança (4.6). Usado por construir_cenarios.py e
gerar_previsao_pcto.py, para os dois nunca divergirem. Todos os parâmetros vêm de config/.

Perfis são dicionários {disciplina: questões em 100}.
"""
import configuracao as cfg


def media_simples(perfis):
    ks = sorted(set().union(*perfis))
    return {k: sum(p.get(k, 0) for p in perfis) / len(perfis) for k in ks}


def misturar(a, b, peso_a):
    ks = sorted(set(a) | set(b))
    return {k: peso_a * a.get(k, 0) + (1 - peso_a) * b.get(k, 0) for k in ks}


def renormalizar(perfil, total=100.0):
    s = sum(perfil.values())
    return {k: v * total / s for k, v in perfil.items()} if s else dict(perfil)


def previsao_cebraspe(cargo, perfis_por_id):
    """Previsão herdada: peso_recentes × média simples dos recentes + resto × média ponderada por recência."""
    pv = cfg.cenarios(cargo)["previsao"]
    rec = media_simples([perfis_por_id[i] for i in pv["recentes"]])
    return misturar(rec, perfis_por_id[pv["media"]], pv["peso_recentes"])


def presenca(cargo, contar_prova, perfis_por_id):
    """Disciplinas com presença Cebraspe do cargo na janela (provas aplicadas na janela, editais da janela e,
    na linha OI, os editais de 2026), menos o conteúdo regional de outro estado. Devolve (conjunto, fontes)."""
    c = cfg.cenarios(cargo)
    h = c["hipotese_pcto"]
    ini, fim = h["janela_presenca"]
    pr = h["presenca"]
    pres, fontes = set(), []
    if pr.get("provas_cebraspe_na_janela"):
        for p in c["provas_cebraspe"]:
            if ini <= p["ano_prova"] <= fim:
                pres |= {d for d, n in contar_prova(p["id"]).items() if n}
                fontes.append(p["rotulo"] + " (prova)")
    for cid in pr.get("cenarios_de_edital", []):
        pres |= {d for d, v in perfis_por_id[cid].items() if v > 0}
        fontes.append(cid + " (edital)")
    if pr.get("usar_presenca_editais_2026"):
        ed = c["previsao"]["presenca_editais_2026"]
        for uf, ds in ed.items():
            if not uf.startswith("_"):
                pres |= set(ds)
                fontes.append(f"edital Cebraspe 2026 {uf}")
        pres |= set(c["previsao"].get("manter_mesmo_sem_presenca", []))
    outro = set(h.get("conteudo_de_outro_estado", {}).get("disciplinas", []))
    return pres - outro, fontes


def aplicar_presenca(perfil, pres, total=100.0):
    """Retira as disciplinas sem presença e renormaliza o restante para `total`. Devolve (perfil, retiradas)."""
    dentro = {k: v for k, v in perfil.items() if k in pres and v > 0}
    fora = {k: v for k, v in perfil.items() if k not in pres and v > 0}
    return renormalizar(dentro, total), fora


def hipotese(cargo, perfis_por_id, contar_prova):
    """Cenário-hipótese do PC-TO: (peso_cebraspe × previsão Cebraspe + peso_fgv × FGV), com a regra de presença.
    Devolve dict com perfis (em 100) e o que ficou de fora."""
    h = cfg.cenarios(cargo)["hipotese_pcto"]
    pres, fontes = presenca(cargo, contar_prova, perfis_por_id)
    ceb = previsao_cebraspe(cargo, perfis_por_id)
    ceb_pres, fora_ceb = aplicar_presenca(ceb, pres)
    mix = misturar(ceb, perfis_por_id[h["cenario_fgv"]], h["peso_cebraspe"])
    hip, fora_hip = aplicar_presenca(mix, pres)
    return {"cebraspe": ceb_pres, "fora_cebraspe": fora_ceb, "hipotese": hip, "fora_hipotese": fora_hip,
            "presenca": sorted(pres), "fontes_presenca": fontes}


def selo(n_provas_recentes, edital_oficial_pcto=False):
    """Selo de confiança da seção 4.6, com teto enquanto o edital do PC-TO não é oficial."""
    s = cfg.carregar("faixas")["selo_confianca"]
    nivel = "alta" if n_provas_recentes >= s["alta_min"] else "media" if n_provas_recentes >= s["media_min"] else "baixa"
    ordem = ["baixa", "media", "alta"]
    if not edital_oficial_pcto and ordem.index(nivel) > ordem.index(s["teto_sem_edital_oficial"]):
        nivel = s["teto_sem_edital_oficial"]
    return nivel
