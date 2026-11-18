#!/usr/bin/env python3
"""Constrói os cenários de banca dos dois radares.

Saídas:
  dados/cenarios_banca.json      Radar Delegado
  dados/cenarios_banca_oi.json   Radar Oficial Investigador (agente, investigador, inspetor, oficial)

Cada cenário traz o nº esperado de questões por disciplina (ou por bloco, quando a
banca só publicou blocos), normalizado para 100, com nível de confiança e fontes.
Tipos: historico_provas, estrutura_oficial, estrutura_de_edital, hipotese,
       historico_outra_banca.

Entradas: dados/brutos/*.json (extraídos dos Radares FGV), dados/editais.json,
          dados/disciplinas.json
Uso: py -3 -X utf8 -I scripts/construir_cenarios.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import configuracao as cfg  # noqa: E402  (parâmetros em config/)
import modelo_pcto  # noqa: E402  (regras do PC-TO, seção 5)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")


def params_conferidos(radar):
    """Parâmetros do modelo vêm de config/; confere que as faixas batem com as dos Radares FGV de origem."""
    p = cfg.params_modelo()
    rb = radar["params"]
    if (rb["FAIXA_A"], rb["FAIXA_B"]) != (p["FAIXA_A"], p["FAIXA_B"]):
        print("AVISO: faixas de config/faixas.json diferem das dos brutos FGV:", (p["FAIXA_A"], p["FAIXA_B"]), "×", (rb["FAIXA_A"], rb["FAIXA_B"]))
    return p


def texto_pesos(lista):
    """'2025-26 = 1; 2023 = 0,833; 2022 = 0,75; 2016 = 0,35' a partir dos anos das provas e de config/recencia.json."""
    por_peso = {}
    for _pid, _c, _r, ano, _t, w, _u in lista:
        por_peso.setdefault(w, set()).add(ano)
    partes = []
    for w, anos in sorted(por_peso.items(), key=lambda kv: -max(kv[1])):
        anos = sorted(anos)
        rot = str(anos[0]) if len(anos) == 1 else f"{anos[0]}-{str(anos[-1])[2:]}" if anos[-1] - anos[0] == len(anos) - 1 else ", ".join(map(str, anos))
        partes.append(f"{rot} = {cfg.fmt_peso(w)}")
    return "; ".join(partes)


def carregar(*partes):
    with open(os.path.join(D, *partes), encoding="utf-8") as f:
        return json.load(f)


def faixa(esp100, params):
    if esp100 >= params["FAIXA_A"]:
        return "A"
    if esp100 >= params["FAIXA_B"]:
        return "B"
    return "C"


def itens_disc(esp, total, nomes, params):
    itens = []
    for cod, v in sorted(esp.items(), key=lambda kv: -kv[1]):
        e100 = round(v * 100.0 / total, 2)
        it = {"codigo": cod, "nome": nomes.get(cod, cod), "esp": round(v, 2), "esp100": e100, "faixa": faixa(e100, params)}
        if cod == "OUTRAS":  # várias disciplinas somadas: não entra em ranking nem em faixa
            it["agregado"] = True
            it["faixa"] = "C"
        itens.append(it)
    return itens


def cenario(id_, nome, banca, tipo, total, esp, nomes, params, confianca, resumo, fontes, ressalvas, completo=True):
    return {"id": id_, "nome": nome, "banca": banca, "tipo": tipo, "total": total, "tipo_itens": "disciplinas",
            "completo": completo, "confianca": confianca, "resumo_confianca": resumo,
            "itens": itens_disc(esp, total, nomes, params), "fontes": fontes, "ressalvas": ressalvas}


def contar_prova(prova_id):
    import csv
    c = {}
    with open(os.path.join(D, "provas", "questoes.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["prova_id"] == prova_id:
                c[r["disciplina"]] = c.get(r["disciplina"], 0) + 1
    return c


# Provas do Cebraspe: listas em config/cenarios_delegado.json e config/cenarios_oi.json;
# peso de recência pelo ano de aplicação em config/recencia.json.
# Tupla: (id da prova, id do cenário, rótulo, ano da prova, total, peso de recência, URL do caderno)
def _tuplas(cargo, filtro=lambda p: True):
    return [(p["id"], p["cenario"], p["rotulo"], p["ano_prova"], p["total"], cfg.recencia("Cebraspe", p["ano_prova"]), p["url"])
            for p in cfg.cenarios(cargo)["provas_cebraspe"] if filtro(p)]


CEB_DEL = _tuplas("delegado")
# agente/investigador e escrivão com cenário próprio padrão (MA 2017/2018 tem cenário com texto especial)
CEB_OI_LISTA = _tuplas("oi", lambda p: not p.get("cenario_proprio_especial"))
CEB_OI_MA17 = _tuplas("oi", lambda p: p.get("cenario_proprio_especial"))
CEB_OI_TODAS = CEB_OI_LISTA + CEB_OI_MA17


def media_cebraspe(lista, extra=()):
    """Média ponderada (recência) do perfil por disciplina, em % da prova."""
    acc, pesos = {}, 0.0
    for pid, _i, _r, _a, total, w, _u in list(lista) + list(extra):
        c = contar_prova(pid)
        if not c:
            continue
        pesos += w
        for cod, n in c.items():
            acc[cod] = acc.get(cod, 0.0) + w * n * 100.0 / total
    return {k: v / pesos for k, v in acc.items()}


def locais_cebraspe(lista):
    saida = []
    for pid, _i, rot, ano, total, _w, _u in lista:
        c = contar_prova(pid)
        if not c:
            continue
        li, reg = c.get("LI", 0), c.get("REG", 0)
        saida.append({"uf": rot.split("-")[1][:2].strip().upper() if rot.startswith("PC-") else "PE", "prova": rot + " (prova aplicada)", "banca": "Cebraspe",
                      "total": total, "li": li, "reg": reg, "pct": round((li + reg) * 100.0 / total, 1), "origem": f"prova aplicada ({ano})"})
    return saida


def locais_de(radar, prov):
    saida = []
    for k, mapa in radar["heat"].items():
        p = prov[k]
        tot = sum(mapa.values())
        li, reg = mapa.get("LI", 0), mapa.get("REG", 0)
        saida.append({"uf": p["uf"], "prova": f"{p['nome']} {p['ano']}", "banca": p.get("banca", "FGV"), "total": tot,
                      "li": li, "reg": reg, "pct": round((li + reg) * 100.0 / tot, 1),
                      "origem": "prova de 2014" if p.get("banca") else ("prova parcial" if p.get("uso") == "parcial" else "prova aplicada")})
    return saida


def situacao_de(editais, tag):
    saida = []
    for e in editais["editais"]:
        if tag in e.get("cargos_painel", []):
            saida.append({"id": e["id"], "uf": e["uf"], "orgao": e["orgao"], "ano": e["ano"], "banca": e.get("banca"), "status": e["status"],
                          "edital_confirmado": e["edital_oficial"]["confirmado"], "caderno": e["caderno"]["status"],
                          "prova": (e.get("datas") or {}).get("prova_objetiva"), "ressalvas": e.get("ressalvas", [])})
    return saida


def cenarios_pcto(cargo, cen, nomes, params):
    """Cenários do PC-TO (seção 5): CEBRASPE_RECENTE, CEBRASPE (previsão 50/50 com presença) e PCTO_HIPOTESE
    (mistura Cebraspe × FGV com presença). Disciplinas retiradas viram ressalvas visíveis (fora_do_numero)."""
    C = cfg.cenarios(cargo)
    h, pv = C["hipotese_pcto"], C["previsao"]
    total = C["total_prova_pcto"]
    suf = "" if cargo == "delegado" else "_OI"
    perfis = {c["id"]: {i["codigo"]: i["esp100"] for i in c["itens"] if not i.get("agregado")} for c in cen}
    r = modelo_pcto.hipotese(cargo, perfis, contar_prova)
    ini, fim = h["janela_presenca"]
    n_rec = sum(1 for p in C["provas_cebraspe"] if p["ano_prova"] >= cfg.carregar("faixas")["selo_confianca"]["ano_minimo"])
    selo = modelo_pcto.selo(n_rec, edital_oficial_pcto=False)
    resalv = h.get("ressalvas_disciplinas", {})

    def fora_do_numero(fora):
        return [{"codigo": k, "nome": nomes.get(k, k), "esp100_retirado": round(v, 2),
                 "ressalva": resalv.get(k, f"{nomes.get(k, k)}: sem presença Cebraspe do cargo em {ini}–{fim}. Aguardando o edital do PC-TO.")}
                for k, v in sorted(fora.items(), key=lambda kv: (-kv[1], kv[0]))]

    def notas(perfil, fora):
        txt = [x["ressalva"] for x in fora_do_numero(fora)]
        txt += [resalv[k] for k in sorted(perfil) if k in resalv and k not in fora and k not in ("LP",)]
        return txt

    def em_total(perfil):
        return {k: v * total / 100.0 for k, v in perfil.items()}

    out = []
    if cargo == "delegado":
        rec = modelo_pcto.media_simples([perfis[i] for i in pv["recentes"]])
        out.append(cenario("CEBRASPE_RECENTE", "Cebraspe, média dos editais e provas de 2025–26", "Cebraspe", "historico_provas", 100, rec, nomes, params, "media",
                           "Média simples de " + ", ".join(pv["recentes"]) + " (provas aplicadas e edital), sem peso de recência. Variação do cenário Cebraspe.",
                           [], ["Mistura prova aplicada e edital; formatos diferentes (DF 2026 em certo/errado)."]))
    base = {"provas": len(C["provas_cebraspe"]), "presenca": ", ".join(r["presenca"])}
    out.append(cenario("CEBRASPE" + suf, f"Cebraspe, previsão do quadro para o PC-TO ({total} questões)", "Cebraspe", "hipotese", total, em_total(r["cebraspe"]), nomes, params, selo,
                       f"Previsão herdada: {cfg.fmt_peso(pv['peso_recentes'] * 100)}% da média dos editais/provas recentes ({', '.join(pv['recentes'])}) + "
                       f"{cfg.fmt_peso((1 - pv['peso_recentes']) * 100)}% da média ponderada por recência ({pv['media']}); regra de presença {ini}–{fim} "
                       f"(só entram disciplinas cobradas pelo Cebraspe no cargo nessa janela). Selo 4.6: {n_rec} provas Cebraspe do cargo desde "
                       f"{cfg.carregar('faixas')['selo_confianca']['ano_minimo']}; limitado a '{selo}' enquanto o edital do PC-TO não sai.",
                       r["fontes_presenca"], ["Hipótese, não é edital."] + notas(r["cebraspe"], r["fora_cebraspe"])))
    out[-1]["fora_do_numero"] = fora_do_numero(r["fora_cebraspe"])
    pc, pf = h["peso_cebraspe"], h["peso_fgv"]
    out.append(cenario("PCTO_HIPOTESE" + suf, f"PC-TO 2026: hipótese Cebraspe {round(pc * 100)}% + FGV {round(pf * 100)}% ({total} questões)", "Cebraspe", "hipotese", total,
                       em_total(r["hipotese"]), nomes, params, selo,
                       f"Cenário-hipótese do PC-TO (seção 5): {round(pc * 100)}% da previsão Cebraspe + {round(pf * 100)}% de {h['cenario_fgv']}, "
                       f"com a regra de presença {ini}–{fim} e renormalização para {total} questões. Mistura adotada pelo usuário em 18/11/2026 após o backtest (docs/backtest.md). "
                       f"Selo 4.6: '{selo}' ({n_rec} provas Cebraspe do cargo desde {cfg.carregar('faixas')['selo_confianca']['ano_minimo']}; edital do PC-TO não publicado).",
                       r["fontes_presenca"] + [h["cenario_fgv"]],
                       ["Hipótese, não é edital: disciplinas e pesos reais só com o edital do PC-TO."] + notas(r["hipotese"], r["fora_hipotese"])
                       + (["Linha OI: nenhuma prova Cebraspe aplicada após 2022; a presença vem dos editais de 2026. Confiança menor que a do Delegado."] if cargo != "delegado" else [])))
    out[-1]["fora_do_numero"] = fora_do_numero(r["fora_hipotese"])
    return out


def gravar(nome_arquivo, cen, locais, situ, params, gerado):
    saida = {"_meta": {"gerado_em": gerado, "params": params,
                       "aviso": "Estimativa, não garantia. Cenários com confiança baixa ou muito baixa servem para orientar, não para prever."},
             "cenarios": cen, "locais": locais, "situacao_uf": situ}
    with open(os.path.join(D, nome_arquivo), "w", encoding="utf-8", newline="\n") as f:
        json.dump(saida, f, ensure_ascii=False, indent=1)
    print(nome_arquivo)
    for c in cen:
        s = sum(i["esp100"] for i in c["itens"])
        print(f"  {c['id']:18} itens={len(c['itens']):2} soma(norm)={s:6.1f} confianca={c['confianca']}")


def delegado(nomes, editais, ed):
    radar = carregar("brutos", "radar_pcto_delegado.json")
    params, v = params_conferidos(radar), radar["views"]
    prov = {p["k"]: p for p in radar["provas"] + radar["outras"]}
    n_prov = len(radar["provas"])
    n_q = sum(1 for b in radar["bank"] if b[0] != "PCTO14_DEL")  # o banco inclui 60 questões da Aroeira
    cen = [
        cenario("FGV_GERAL", "FGV, média das provas de Delegado", "FGV", "historico_provas", 100, v["geral"]["esp"], nomes, params, "media",
                f"{n_prov} provas FGV de Delegado (PR 2026, MG 2025, PI 2025, AM 2022, RN 2021) e {n_q} questões classificadas, com peso por recência.",
                ["Radar PC-TO Delegado (artefato do usuário)"], [v["geral"]["nota"], "Língua Portuguesa não aparece nas provas FGV de Delegado lidas."]),
        cenario("FGV_TO26", "PC-TO 2026 com hipótese FGV (disciplinas de 2014)", "FGV", "hipotese", 100, v["to26"]["esp"], nomes, params, "baixa",
                "Hipótese do modelo: 75% do histórico FGV mais 25% de ênfase igual, aplicada às 9 disciplinas do edital de 2014.",
                ["Radar PC-TO Delegado (artefato do usuário)"], [v["to26"]["nota"]]),
        cenario("FGV_PR26", "FGV, PC-PR 2026 (prova aplicada)", "FGV", "estrutura_oficial", 100, v["pcpr26"]["esp"], nomes, params, "media",
                "Estrutura oficial de uma prova recente (100 questões, gabarito preliminar).",
                ["https://conhecimento.fgv.br/sites/default/files/concursos/cns101-delegado-de-policia-cns101-tipo-1.pdf"], [v["pcpr26"]["nota"]]),
        cenario("AROEIRA_TO14", "PC-TO 2014, Fundação Aroeira (edital anterior)", "Fundação Aroeira", "historico_outra_banca", 60, v["pcto14"]["esp"], nomes, params, "historica",
                "Uma prova de 2014, 12 anos atrás e de outra banca. Útil como referência do conteúdo local e do recorte do Tocantins.",
                ["https://central3.to.gov.br/arquivo/296556/"], [v["pcto14"]["nota"], "60 questões objetivas e discursiva de 20 pontos; 4 alternativas."]),
    ]
    ap = ed["PCAP26_DEL"]
    pd = dict(ap["prova"]["por_disciplina"])
    cen.append(cenario("CESGRANRIO_AP26", "Cesgranrio, PC-AP 2026 (edital oficial)", "Cesgranrio", "estrutura_de_edital", ap["prova"]["objetiva_questoes"], pd, nomes, params, "media",
                       "Estrutura do edital oficial nº 001/2026 (80 questões, 10 itens), lida no portal da Cesgranrio em 12/11/2026. Prova em 06/12/2026, ainda não aplicada.",
                       [u for u in [ap["edital_oficial"]["url"]] + [f for f in ap.get("fontes", []) if f.startswith("http")] if u],
                       ap["ressalvas"] + ["REG soma História do Amapá, Geografia do Amapá e Legislação Institucional (6 questões)."]))
    pe = ed["PCPE26"]
    cen.append(cenario("CEBRASPE_PE26", "Cebraspe, PC-PE 2026 (edital oficial)", "Cebraspe", "estrutura_de_edital", pe["prova"]["objetiva_questoes"], dict(pe["prova"]["por_disciplina"]), nomes, params, "media",
                       "Estrutura do edital oficial nº 1/2026 (100 questões, 12 disciplinas), lida no site do Cebraspe em 12/11/2026. Prova objetiva em 14/03/2027, ainda não aplicada.",
                       [u for u in [pe["edital_oficial"]["url"]] if u],
                       pe["ressalvas"][:2] + ["Legislação Penal e Processual Penal Extravagante está em LPE; Legislação Estadual em LI."]))
    df_esp = contar_prova("PCDF26_DEL")
    cen.append(cenario("CEBRASPE_DF26", "Cebraspe, PC-DF 2026 (prova aplicada em 05/07/2026)", "Cebraspe", "estrutura_oficial", 120, df_esp, nomes, params, "media",
                       "Prova aplicada: 120 itens certo/errado, gabarito definitivo (9 anulados). Os valores foram normalizados para 100 itens. Cebraspe no formato certo/errado, diferente do PC-MA e do PC-PE (múltipla escolha).",
                       ["https://cdn.cebraspe.org.br/concursos/pc_df_26_delegado/arquivos/710BA7293977732DDD213CAE2E329E52507C348D3E446135F8978861CDA880F1.pdf",
                        "https://cdn.cebraspe.org.br/concursos/pc_df_26_delegado/arquivos/793E15AB2B5B357F2DD614A0ACAEE093B9DFE97618931164855D005CDFF89841.pdf"],
                       ["Itens C/E: cada item vale um ponto, comando agrupa de 1 a 6 itens.", "Inclui disciplinas locais do DF (RIDE e política para mulheres) e Direito Empresarial.",
                        "Classificação de disciplina e tema feita pelo modelo."]))
    ma = ed["PCMA26_DEL"]
    esp_ma = contar_prova("PCMA26_DEL")
    cen.append(cenario("CEBRASPE_MA26", "Cebraspe, PC-MA 2026 (prova aplicada em 01/11/2026)", "Cebraspe", "estrutura_oficial", 100, esp_ma, nomes, params, "media",
                       "Prova aplicada: 100 questões classificadas, cinco alternativas, três grupos (20 + 32 + 48). Gabarito preliminar. É a primeira prova de Delegado do Cebraspe na base.",
                       ["https://cdn.cebraspe.org.br/concursos/pc_ma_26_delegado/arquivos/656D00BAE831C932D2309E85E6891E3D78938C176E115A3AFEEF23B66F3D607E.pdf",
                        "https://cdn.cebraspe.org.br/concursos/pc_ma_26_delegado/arquivos/9892AC4A388835CB0E67704806457AFA7174603677B44DF48E96E8DC06C9D10B.pdf"],
                       ["Uma única prova: a distribuição pode mudar em outro concurso do Cebraspe.",
                        "Gabarito preliminar; reprocessar quando sair o definitivo.",
                        "Classificação de disciplina e tema feita pelo modelo a partir do enunciado e do bloco da prova; revise se algum tema parecer fora do lugar."]))
    for pid, cid, rot, ano, total, w, url in [t for t in CEB_DEL if t[0] not in ("PCMA26_DEL", "PCDF26_DEL")]:
        cen.append(cenario(cid, f"Cebraspe, {rot} (prova aplicada)", "Cebraspe", "estrutura_oficial", total, contar_prova(pid), nomes, params, "baixa" if ano < 2020 else "media",
                           f"Prova aplicada de Delegado: {total} questões classificadas, gabarito definitivo. Lida no site do Cebraspe em 17/11/2026.",
                           [url] if url else [],
                           ["Classificação de disciplina e tema feita pelo modelo a partir do caderno; revise se algum tema parecer fora do lugar.",
                            "O desenho de cada edital muda; use junto com a média Cebraspe." ] + (["Prova de 2016: referência histórica, de 10 anos atrás."] if ano < 2020 else [])))
    esp_med = media_cebraspe(CEB_DEL)
    cen.append(cenario("CEBRASPE_MEDIA", f"Cebraspe, média ponderada das provas de Delegado ({len(CEB_DEL)} provas)", "Cebraspe", "historico_provas", 100, esp_med, nomes, params, "media",
                       "Média do perfil por disciplina de 9 provas aplicadas de Delegado (MA 2026, DF 2026, CE 2025, AL 2023, RJ 2022, ES 2022, PB 2022, RO 2022, PE 2016), com peso por recência (" + texto_pesos(CEB_DEL) + ").",
                       [], ["As provas variam de 80 a 120 questões e de 12 a 15 disciplinas; a média mostra o que o Cebraspe repete, não o desenho do edital do Tocantins.",
                            "Disciplinas regionais (REG) e institucionais (LI) refletem o estado de cada prova, não o Tocantins."]))
    ba = ed["PCBA26"]
    cen.append({"id": "AOCP_BA26", "nome": "Instituto AOCP, PC-BA 2026 (blocos do edital)", "banca": "Instituto AOCP", "tipo": "estrutura_de_edital", "total": 100,
                "tipo_itens": "blocos", "completo": False, "confianca": "muito_baixa",
                "resumo_confianca": "Edital lido (Tabela 7.1): 100 questões, 40 gerais (inclui Medicina Legal e Legislação Geral da Bahia) e 60 específicos de 10 disciplinas. O edital não divide as questões por disciplina. Prova em 06/12/2026.",
                "itens": [{"codigo": "GER", "nome": "Conhecimentos Gerais", "esp": 40, "esp100": 40.0, "faixa": "A"},
                          {"codigo": "ESP", "nome": "Conhecimentos Específicos", "esp": 60, "esp100": 60.0, "faixa": "A"}],
                "fontes": ba["fontes"], "ressalvas": ba["ressalvas"] + ["O edital não publica número de questões por disciplina (confirmado na Tabela 7.1), por isso não entra na comparação nem no cenário misto. Específicos: Administrativo, Civil e Empresarial, Constitucional, Penal, Processual Penal, Processual Civil, Tributário, Ambiental, Legislação Extravagante, Criminologia."]})
    locais = locais_de(radar, prov)
    locais.append({"uf": "MA", "prova": "PC-MA Delegado 2026 (prova aplicada)", "banca": "Cebraspe", "total": 100, "li": 0, "reg": 0,
                   "pct": 0.0, "origem": "prova aplicada em 01/11/2026; 2 questões da Constituição do Estado do Maranhão em Constitucional"})
    locais.append({"uf": "PE", "prova": "PC-PE Delegado 2026 (edital oficial)", "banca": "Cebraspe", "total": 100, "li": 5, "reg": 0,
                   "pct": 5.0, "origem": "edital, prova não aplicada (Legislação Estadual: 5 questões)"})
    locais.append({"uf": "DF", "prova": "PC-DF Delegado 2026 (prova aplicada)", "banca": "Cebraspe", "total": 120, "li": 4, "reg": 7,
                   "pct": round(11 * 100 / 120, 1), "origem": "prova aplicada em 05/07/2026; LI 4 itens, REG 7 itens (RIDE e política para mulheres)"})
    locais.append({"uf": "AP", "prova": "PC-AP Delegado 2026 (edital oficial)", "banca": "Cesgranrio", "total": 80, "li": 0, "reg": 6,
                   "pct": round(6 * 100 / 80, 1), "origem": "edital, prova não aplicada"})
    locais += locais_cebraspe([t for t in CEB_DEL if t[0] not in ("PCMA26_DEL", "PCDF26_DEL")])
    cen += cenarios_pcto("delegado", cen, nomes, params)
    gravar("cenarios_banca.json", cen, locais, situacao_de(editais, "delegado"), params, editais["_meta"].get("verificacao_rodada"))


def oficial_investigador(nomes, editais, ed):
    radar = carregar("brutos", "radar_fgv_policia_civil.json")
    params, v = params_conferidos(radar), radar["views"]
    prov = {p["k"]: p for p in radar["provas"] + radar["outras"]}
    fgv_ids = {p["k"] for p in radar["provas"]}
    n_q = sum(1 for b in radar["bank"] if b[0] in fgv_ids)
    cen = [
        cenario("FGV_GERAL_OI", "FGV, média das provas de agente, investigador e inspetor", "FGV", "historico_provas", 100, v["geral"]["esp"], nomes, params, "media",
                f"{len(fgv_ids)} provas FGV (9 completas e 4 parciais) e {n_q} questões classificadas, com peso por recência e por cargo (escrivão 0,7).",
                ["Radar FGV Polícia Civil (artefato do usuário)"], [v["geral"]["nota"]]),
        cenario("FGV_PR26_OI", "FGV, PC-PR 2026 Agente (prova aplicada)", "FGV", "estrutura_oficial", 100, v["pcpr26"]["esp"], nomes, params, "media",
                "Contagem real do caderno de uma prova recente (100 questões, gabarito preliminar).",
                ["https://conhecimento.fgv.br/sites/default/files/concursos/cns201-agente-de-policia-judiciaria-cns201-tipo-1.pdf"], [v["pcpr26"]["nota"]]),
        cenario("FGV_RJ26_OI", "PC-RJ 2026 Oficial (hipótese: estrutura de 2022)", "FGV", "hipotese", 100, v["pcrj26"]["esp"], nomes, params, "baixa",
                "Hipótese: reaproveita a estrutura dos editais FGV de 2021/2022 do RJ; não há edital nem banca confirmada.",
                ["Radar FGV Polícia Civil (artefato do usuário)"], [v["pcrj26"]["nota"]]),
        cenario("AROEIRA_TO14_AGT", "PC-TO 2014 Agente, Fundação Aroeira (edital anterior)", "Fundação Aroeira", "historico_outra_banca", 80, v["pcto14"]["esp"], nomes, params, "historica",
                "Uma prova de 2014 (Agente), 12 anos atrás e de outra banca. Referência do conteúdo local do Tocantins.",
                ["http://www.fundacaoaroeira.com.br/2014/concurso/sspto/aepa/"], [v["pcto14"]["nota"]]),
    ]
    ma = ed["PCMA26_OI"]
    pd = dict(ma["prova"]["por_disciplina"])
    pd["REG"] = pd.pop("REG_LEG", 0)
    cen.append(cenario("CEBRASPE_MA26_OI", "Cebraspe, PC-MA 2026 Oficial Investigador (edital)", "Cebraspe", "estrutura_de_edital", ma["prova"]["objetiva_questoes"], pd, nomes, params, "media",
                       "Estrutura do edital oficial nº 1/2026 (13/07/2026): 100 questões de múltipla escolha, 15 disciplinas, nível superior e CNH. Lido no site do Cebraspe em 17/11/2026. Prova em 06/12/2026, ainda não aplicada.",
                       [u for u in [ma["edital_oficial"]["url"]] + [f for f in ma.get("fontes", []) if f.startswith("http")] if u],
                       ma["ressalvas"] + ["'Legislação e Conhecimentos Regionais' (3 questões) está mapeada em REG.", "Português 10, Informática 12, Raciocínio Lógico 6, Contabilidade 6, Estatística 4, Administração 4."]))
    for pid, nome, tot in (("PCMA17_INV", "PC-MA 2017/2018 Investigador, Cebraspe (prova aplicada)", 60), ("PCMA17_ESC", "PC-MA 2017/2018 Escrivão, Cebraspe (prova aplicada)", 60)):
        cen.append(cenario("CEBRASPE_" + pid[2:], nome, "Cebraspe", "estrutura_oficial", tot, contar_prova(pid), nomes, params, "baixa",
                           f"Prova aplicada em 28/01/2018: {tot} questões (20 de conhecimentos gerais e 40 específicos), cinco alternativas, gabarito definitivo. Referência histórica do Cebraspe no Maranhão, de 8 anos atrás.",
                           ["https://cdn.cebraspe.org.br/concursos/PC_MA_17_APC/arquivos/" + ("373_SSPMA_APC_002_01.PDF" if pid.endswith("INV") else "373_SSPMA_APC_001_01.PDF")],
                           ["Prova de 2018, de outro formato que o edital de 2026 (que tem 100 questões e 15 disciplinas).", "Classificação de disciplina e tema feita pelo modelo."]))
    for pid, cid, rot, ano, total, w, url in CEB_OI_LISTA:
        cen.append(cenario(cid, f"Cebraspe, {rot} (prova aplicada)", "Cebraspe", "estrutura_oficial", total, contar_prova(pid), nomes, params, "baixa",
                           f"Prova aplicada: {total} questões classificadas, gabarito definitivo. Lida no site do Cebraspe em 17/11/2026.",
                           [url], ["Classificação de disciplina e tema feita pelo modelo a partir do caderno.", "Cargo de agente e escrivão: a mistura de disciplinas gerais (Língua Portuguesa, Informática, Estatística, Contabilidade, Administração) varia por concurso."]
                           + (["Prova de 2016: referência histórica, de 10 anos atrás."] if ano < 2020 else [])))
    esp_med_oi = media_cebraspe(CEB_OI_LISTA, extra=CEB_OI_MA17)
    cen.append(cenario("CEBRASPE_MEDIA_OI", f"Cebraspe, média ponderada das provas de agente, investigador e escrivão ({len(CEB_OI_TODAS)} provas)", "Cebraspe", "historico_provas", 100, esp_med_oi, nomes, params, "media",
                       "Média do perfil por disciplina de 11 provas aplicadas: agente e investigador (PB 2022, RO 2022, AL 2021, PE 2016, GO 2016, MA 2018 Investigador) e escrivão (PB 2022, AL 2021, PE 2016, GO 2016, MA 2018), com peso só por recência. O escrivão tem o mesmo peso do agente, pois o Cebraspe cobra conteúdo muito parecido nos dois cargos.",
                       [], ["Os editais de agente do Cebraspe diferem bastante entre si (de 60 a 100 questões).", "Disciplinas regionais (REG) e institucionais (LI) refletem o estado de cada prova, não o Tocantins."]))
    ap = ed["PCAP26_OI"]
    pd_ap = dict(ap["prova"]["por_disciplina"])
    cen.append(cenario("CESGRANRIO_AP26_OI", "Cesgranrio, PC-AP 2026 Oficial Investigador (edital oficial)", "Cesgranrio", "estrutura_de_edital", ap["prova"]["objetiva_questoes"], pd_ap, nomes, params, "media",
                       "Estrutura do edital oficial nº 001/2026 (80 questões, 11 itens), lida no portal da Cesgranrio em 12/11/2026. Prova em 06/12/2026, ainda não aplicada.",
                       [u for u in [ap["edital_oficial"]["url"]] if u],
                       ap["ressalvas"] + ["REG soma História do Amapá, Geografia do Amapá e Legislação Institucional (6 questões)."]))
    locais = locais_de(radar, prov)
    locais.append({"uf": "AP", "prova": "PC-AP Oficial Investigador 2026 (edital)", "banca": "Cesgranrio", "total": 80, "li": 0, "reg": 6,
                   "pct": 7.5, "origem": "edital, prova não aplicada"})
    locais.append({"uf": "MA", "prova": "PC-MA Oficial Investigador 2026 (edital)", "banca": "Cebraspe", "total": 100, "li": 0, "reg": 3,
                   "pct": 3.0, "origem": "edital, prova não aplicada"})
    locais += locais_cebraspe(CEB_OI_LISTA)
    cen += cenarios_pcto("oi", cen, nomes, params)
    gravar("cenarios_banca_oi.json", cen, locais, situacao_de(editais, "oficial_investigador"), params, editais["_meta"].get("verificacao_rodada"))


def main():
    nomes = {x["codigo"]: x["nome"] for x in carregar("disciplinas.json")}
    editais = carregar("editais.json")
    ed = {e["id"]: e for e in editais["editais"]}
    delegado(nomes, editais, ed)
    oficial_investigador(nomes, editais, ed)


if __name__ == "__main__":
    main()
