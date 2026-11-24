"""Cálculos da Fase 1 do Radar 2.0: anel de confiança (0–100%) e classificação
Garantia/Aposta/Loteria por assunto. Consome os dados existentes sem modificá-los.

Uso:
    py -3 -X utf8 -I radar2/scripts/calculos_fase1.py delegado
    py -3 -X utf8 -I radar2/scripts/calculos_fase1.py oi

Saída: JSON em radar2/static/<cargo>_fase1.json com:
  - anel_confianca: {pct, componentes: {edital_oficial, provas_recentes, base_item_a_item}, label}
  - assuntos: [{disc, sub, indice, n_provas, camada, presenca_pct, intervalo}]
  - incertezas: lista de config/incertezas.json
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))

import configuracao as cfg  # noqa: E402
import motor_radar as m     # noqa: E402


GRUPOS = {"delegado": ["delegado"], "oi": ["investigador_agente", "escrivao", "papiloscopista", "policia_judicial"]}
BANCAS = ("FGV", "Cebraspe")


def carregar_incertezas():
    caminho = os.path.join(AQUI, "..", "config", "incertezas.json")
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)["itens"]


def calcular_anel_confianca(cargo):
    """Anel 0–100%: 30% edital oficial + 40% provas recentes + 30% base item a item."""
    conc_path = os.path.join(RAIZ, "dados", "concurso_pcto.json")
    conc = None
    if os.path.exists(conc_path):
        with open(conc_path, encoding="utf-8") as f:
            conc = json.load(f)
    edital_oficial = False
    if conc and conc.get("_meta", {}).get("modo") == "edital_oficial":
        edital_oficial = True

    PV = m.provas()
    s = cfg.carregar("faixas")["selo_confianca"]
    provas_recentes = sum(
        1 for p in PV.values()
        if p["grupo_cargo"] in GRUPOS[cargo]
        and p["banca"] in BANCAS
        and p["uso"] == "completa"
        and (p.get("ano_prova") or p["ano"]) >= s["ano_minimo"]
    )
    max_provas = s["alta_min"]  # 5 provas = 100% neste componente
    pct_provas = min(provas_recentes / max_provas, 1.0)

    Q = m.questoes()
    total_q = sum(1 for q in Q if q["prova_id"] in PV
        and PV[q["prova_id"]]["grupo_cargo"] in GRUPOS[cargo]
        and PV[q["prova_id"]]["banca"] in BANCAS
        and PV[q["prova_id"]]["uso"] == "completa")
    max_q = s.get("questoes_min", 500)
    pct_base = min(total_q / max_q, 1.0) if max_q > 0 else (1.0 if total_q > 0 else 0.0)

    pct_edital = 1.0 if edital_oficial else 0.0
    pct_final = round((0.3 * pct_edital + 0.4 * pct_provas + 0.3 * pct_base) * 100)

    if pct_final >= 75:
        label = "Alta confiança"
    elif pct_final >= 40:
        label = "Confiança média"
    else:
        label = "Baixa confiança"

    return {
        "pct": pct_final,
        "componentes": {
            "edital_oficial": round(pct_edital * 100),
            "provas_recentes": round(pct_provas * 100),
            "base_item_a_item": round(pct_base * 100),
        },
        "label": label,
        "detalhe": f"{provas_recentes} provas {list(BANCAS)} desde {s['ano_minimo']}"
                   + (" · Edital oficial lido" if edital_oficial else " · Edital pendente"),
    }


def classificar_camada(n_provas, total_provas_banca):
    """Garantia ≥ 80%, Aposta 40–79%, Loteria < 40%."""
    if not total_provas_banca or total_provas_banca <= 0:
        return "loteria"
    pct = n_provas / total_provas_banca
    if pct >= 0.8:
        return "garantia"
    if pct >= 0.4:
        return "aposta"
    return "loteria"


def calcular_intervalos_por_disciplina(cargo):
    """Calcula mín/máx por disciplina entre cenários Cebraspe do cargo (exclui CEBRASPE_MEDIA).
    Usa a estrutura real dos cenários (itens[].esp100), não um campo 'perfil' que não existe."""
    sufixo = "_oi" if cargo == "oi" else ""
    cen_path = os.path.join(RAIZ, "dados", f"cenarios_banca{sufixo}.json")
    if not os.path.exists(cen_path):
        return {}
    with open(cen_path, encoding="utf-8") as f:
        cen_data = json.load(f)
    # Filtrar cenários Cebraspe exceto a média ponderada
    perfis = []
    for c in cen_data.get("cenarios", []):
        cid = c.get("id", "")
        if cid.startswith("CEBRASPE_") and not cid.startswith("CEBRASPE_MEDIA"):
            # Extrair perfil de itens[].esp100
            itens = c.get("itens", [])
            if itens:
                perfis.append({it["codigo"]: it["esp100"] for it in itens})
    if not perfis:
        return {}
    cods = sorted({k for p in perfis for k in p})
    intervalos = {}
    for c in cods:
        vals = [p.get(c, 0) for p in perfis]
        intervalos[c] = [round(min(vals), 1), round(max(vals), 1)]
    return intervalos


def gerar_fila_semana(cargo, assuntos):
    """Gera os próximos 7 dias de estudo com revisões espaçadas (+1/+7/+30 dias).
    Regras: máx 2 disciplinas/dia, ordem Núcleo 1→2→3→cauda,
    teoria 50% + questões 30% + revisão 20%. Revisões curtas (+1d) não contam
    no limite de 2 disciplinas/dia; revisões longas (+7d, +30d) entram em partes.
    Horas padrão de config/planejador.json."""
    try:
        with open(os.path.join(RAIZ, "config", "planejador.json"), encoding="utf-8") as f:
            pj = json.load(f)
    except Exception:
        pj = {"horas_por_dia_padrao": [2, 2, 2, 2, 2, 4, 0]}

    horas_dia = pj.get("horas_por_dia_padrao", [2, 2, 2, 2, 2, 4, 0])
    dias_nome = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]

    # Ordenar assuntos por núcleo e índice decrescente
    ordenados = sorted(assuntos, key=lambda a: (a["nucleo"], -a["indice"]))
    # Filtrar só garantia e aposta para a fila principal
    prioritarios = [a for a in ordenados if a["camada"] in ("garantia", "aposta")]
    if not prioritarios:
        prioritarios = ordenados[:10]

    # Inicializar fila vazia para 7 dias
    fila = [{"dia": dias_nome[i], "horas": horas_dia[i], "blocos": []} for i in range(7)]

    # Rastrear quando cada assunto teve teoria feita (para agendar revisões)
    # Formato: {chave_assunto: dia_da_teoria}
    teoria_feita_em = {}

    idx = 0
    for dia_i in range(7):
        h = horas_dia[dia_i]
        if h <= 0:
            continue

        blocos = fila[dia_i]["blocos"]
        disciplinas_no_dia = set(b["disc"] for b in blocos if b["tipo"] != "revisao_curta")
        horas_restantes = h - sum(b["horas"] for b in blocos)

        # 1. Inserir revisões agendadas para este dia (+1, +7, +30)
        for chave, dia_origem in list(teoria_feita_em.items()):
            disc, sub = chave.split("::", 1)
            # Revisão +1 dia (curta, 0.25h, não conta no limite de disciplinas)
            if dia_i == dia_origem + 1 and horas_restantes >= 0.25:
                blocos.append({
                    "disc": disc, "sub": sub, "tipo": "revisao_curta",
                    "horas": 0.25, "camada": "revisao", "acao": "Revisão rápida (+1 dia)",
                })
                horas_restantes -= 0.25
            # Revisão +7 dias (média, 0.5h, conta no limite)
            if dia_i == dia_origem + 7 and horas_restantes >= 0.5:
                if disc not in disciplinas_no_dia and len(disciplinas_no_dia) >= 2:
                    continue  # pular se já tem 2 disciplinas e esta é nova
                blocos.append({
                    "disc": disc, "sub": sub, "tipo": "revisao_media",
                    "horas": 0.5, "camada": "revisao", "acao": "Revisão consolidada (+7 dias)",
                })
                disciplinas_no_dia.add(disc)
                horas_restantes -= 0.5
            # Revisão +30 dias (longa, 0.75h, conta no limite) — só aparece se dia_i >= 30
            # Na janela de 7 dias, só entra se a teoria foi feita antes do dia 0 (não ocorre aqui)

        # 2. Preencher tempo restante com novos assuntos (teoria → questões → revisão intra-dia)
        while horas_restantes >= 0.5 and idx < len(prioritarios):
            a = prioritarios[idx]
            chave = f"{a['disc']}::{a['sub']}"

            # Evitar repetir disciplina não-sequencial ou ultrapassar 2 disciplinas/dia
            ja_tem_disciplina = any(b["disc"] == a["disc"] for b in blocos if b["tipo"] != "revisao_curta")
            if ja_tem_disciplina and not (blocos and blocos[-1]["disc"] == a["disc"]):
                idx += 1
                continue
            if a["disc"] not in disciplinas_no_dia and len(disciplinas_no_dia) >= 2:
                idx += 1
                continue

            # Divisão: teoria 50%, questões 30%, revisão 20%
            h_teoria = max(0.5, round(horas_restantes * 0.5 / 0.5) * 0.5) if horas_restantes >= 1 else horas_restantes
            tipo = "teoria"
            if len(blocos) > 0 and blocos[-1]["tipo"] == "teoria" and blocos[-1]["disc"] == a["disc"]:
                tipo = "questoes"
                h_teoria = max(0.5, round(horas_restantes * 0.3 / 0.5) * 0.5)
            elif len(blocos) > 1 and blocos[-1]["tipo"] == "questoes" and blocos[-1]["disc"] == a["disc"]:
                tipo = "revisao"
                h_teoria = max(0.25, round(horas_restantes * 0.2 / 0.25) * 0.25)

            h_bloco = min(h_teoria, horas_restantes)
            if h_bloco < 0.25:
                break

            blocos.append({
                "disc": a["disc"],
                "sub": a["sub"],
                "tipo": tipo,
                "horas": round(h_bloco, 2),
                "camada": a["camada"],
                "acao": a["acao"],
            })
            disciplinas_no_dia.add(a["disc"])
            horas_restantes -= h_bloco

            # Registrar quando teoria foi feita para agendar revisões futuras
            if tipo == "teoria":
                teoria_feita_em[chave] = dia_i

            if tipo == "revisao":
                idx += 1

    # 3. Reservar bloco semanal de redação/peça prático-profissional
    # OI: redação sobre conhecimentos específicos (TR: 1 redação, ~8% das horas)
    # Delegado: peça prático-profissional + oral + títulos (TR: ~10% das horas)
    pct_discursiva = 0.08 if cargo == "oi" else 0.10
    etiqueta = "redacao" if cargo == "oi" else "peca_pratica"
    descricao = "Redação (conhecimentos específicos)" if cargo == "oi" else "Peça prático-profissional / oral / títulos"

    # Encontrar o dia com mais horas disponíveis para inserir o bloco
    melhor_dia = -1
    melhor_sobra = -1
    for dia_i in range(7):
        h = horas_dia[dia_i]
        if h <= 0:
            continue
        usada = sum(b["horas"] for b in fila[dia_i]["blocos"])
        sobra = h - usada
        if sobra > melhor_sobra:
            melhor_sobra = sobra
            melhor_dia = dia_i

    if melhor_dia >= 0:
        h_total_semana = sum(horas_dia)
        h_discursiva = round(max(h_total_semana * pct_discursiva, 0.5), 2)
        # Limitar ao tempo disponível no melhor dia
        h_discursiva = min(h_discursiva, melhor_sobra)
        if h_discursiva >= 0.25:
            fila[melhor_dia]["blocos"].append({
                "disc": etiqueta,
                "sub": descricao,
                "tipo": "discursiva",
                "horas": h_discursiva,
                "camada": "discursiva",
                "acao": descricao,
            })

    return fila


def calcular_tendencia_por_assunto(cargo, banca="Cebraspe"):
    """Calcula anos de aparição e tendência (↑→↓) para cada assunto."""
    rank = m.ranking_assuntos(cargo, banca)
    PV = m.provas()
    # Agrupar anos por assunto
    anos_por_assunto = {}
    for a in rank:
        disc_sub = (a["disc"], a["sub"])
        anos = set()
        for item in a["por_prova"]:
            pid = item[0]
            cnt = item[1]
            p = PV[pid]
            ano = p.get("ano_prova") or p["ano"]
            if cnt > 0:
                anos.add(ano)
        anos_por_assunto[disc_sub] = sorted(anos)

    saida = {}
    for (disc, sub), anos in anos_por_assunto.items():
        chave = f"{disc}::{sub}"
        # Regressão linear simples sobre todos os anos de aparição
        # slope > 0 → ↑ (frequência crescente), < 0 → ↓, ≈ 0 → →
        tendencia = "—"
        coeficiente = 0.0
        if len(anos) >= 2:
            n = len(anos)
            x = list(range(n))  # 0, 1, 2, ... como proxy temporal ordenado
            y = anos
            x_mean = sum(x) / n
            y_mean = sum(y) / n
            num = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
            den = sum((x[i] - x_mean) ** 2 for i in range(n))
            if den != 0:
                coeficiente = num / den
            # Threshold: |slope| < 0.3 é considerado estável
            if coeficiente > 0.3:
                tendencia = "↑"
            elif coeficiente < -0.3:
                tendencia = "↓"
            else:
                tendencia = "→"

        saida[chave] = {
            "anos": anos,
            "tendencia": tendencia,
            "total_aparicoes": len(anos),
        }
    return saida


def gerar_assuntos_fase1(cargo, banca="Cebraspe"):
    """Lista de assuntos com camada, intervalo, linha do tempo e linguagem de decisão."""
    rank = m.ranking_assuntos(cargo, banca)
    PV = m.provas()
    total_provas = sum(
        1 for p in PV.values()
        if p["grupo_cargo"] in GRUPOS[cargo] and p["banca"] == banca and p["uso"] == "completa"
    )
    intervalos = calcular_intervalos_por_disciplina(cargo)
    timeline = calcular_tendencia_por_assunto(cargo, banca)

    saida = []
    for a in rank:
        disc = a["disc"]
        iv = intervalos.get(disc, [None, None])
        camada = classificar_camada(a["provas"], total_provas)
        chave = f"{disc}::{a['sub']}"
        tl = timeline.get(chave, {"anos": [], "tendencia": "—", "total_aparicoes": 0})

        # Linguagem de decisão
        if camada == "garantia":
            acao = f"Aposte forte: cai em {a['provas']} de {total_provas} provas recentes."
        elif camada == "aposta":
            acao = f"Presente em {a['provas']} de {total_provas} provas. Estude após garantir os temas frequentes."
        else:
            acao = f"Apareceu em {a['provas']} prova(s). Só revise se sobrar tempo."

        saida.append({
            "disc": disc,
            "sub": a["sub"],
            "indice": a["indice"],
            "n_provas": a["provas"],
            "camada": camada,
            "presenca_pct": round(a["provas"] / total_provas * 100, 1) if total_provas else 0,
            "intervalo": iv,
            "nucleo": a["nucleo"],
            "marca": a["marca"],
            "acao": acao,
            "timeline": tl,
        })
    return saida


def _estimar_horas_por_assunto(assunto, total_prova=100, n_assuntos_na_disciplina=1):
    """Estima horas de estudo considerando camada (familiaridade) e questões esperadas.

    Modelo refinado (substitui multiplicador fixo 2h/questão):
      - Base: intervalo superior da DISCIPLINA dividido pelo nº de assuntos nela
        (evita multiplicação indevida quando todos os assuntos compartilham o mesmo intervalo)
      - Fator camada: garantia=1.5h/q (já domina, menos teoria), aposta=2.5h/q
        (parcialmente conhecido, precisa consolidar), loteria=3.5h/q (desconhecido,
        mais tempo de teoria inicial)
      - Fator dificuldade da disciplina: jurídicas densas ×1.1, gerais ×0.9
      - Mínimo 0.5h por assunto (para não zerar temas pontuais)
    """
    JURIDICAS_DENSAS = {"DP", "DPP", "LPE", "DC", "DA", "DH", "DCIV", "DAMB", "DFT", "LI", "CRIM", "ML"}
    GERAIS_LEVES = {"LP", "INF", "RLM", "CONT", "EST", "ADM", "REG", "ATU", "ETI"}

    # Intervalo é por disciplina; dividir pelo nº de assuntos para evitar multiplicação
    q_disciplina = assunto["intervalo"][1] if assunto.get("intervalo") and assunto["intervalo"][1] is not None else max(assunto.get("indice", 1.0), 1.0)
    q_esperadas = q_disciplina / max(n_assuntos_na_disciplina, 1)
    camada = assunto.get("camada", "loteria")

    # Horas base por questão absoluta conforme camada
    horas_por_q = {"garantia": 1.5, "aposta": 2.5, "loteria": 3.5}.get(camada, 2.5)

    # Fator de dificuldade da disciplina
    disc = assunto.get("disc", "")
    if disc in JURIDICAS_DENSAS:
        fator_disc = 1.1
    elif disc in GERAIS_LEVES:
        fator_disc = 0.9
    else:
        fator_disc = 1.0

    h = q_esperadas * horas_por_q * fator_disc
    return round(max(h, 0.5), 1)


def gerar_mapa_apostas(assuntos, total_prova=100):
    """Agrupa assuntos por disciplina e calcula horas totais para o Mapa de Apostas.
    Retorna lista [{disc, horas_totais, n_assuntos, camada_dominante, assuntos}]."""
    from collections import Counter, defaultdict
    # Contar assuntos por disciplina ANTES de calcular horas (para normalização)
    contagem_por_disc = Counter(a["disc"] for a in assuntos)
    por_disc = defaultdict(lambda: {"horas": 0.0, "n_assuntos": 0, "camadas": [], "assuntos": []})
    for a in assuntos:
        d = a["disc"]
        n_na_disc = contagem_por_disc[d]
        h_estimadas = _estimar_horas_por_assunto(a, total_prova=total_prova, n_assuntos_na_disciplina=n_na_disc)
        por_disc[d]["horas"] += h_estimadas
        por_disc[d]["n_assuntos"] += 1
        por_disc[d]["camadas"].append(a["camada"])
        por_disc[d]["assuntos"].append({"sub": a["sub"], "horas": h_estimadas, "camada": a["camada"]})

    # Determinar camada dominante por disciplina
    saida = []
    for disc, dados in sorted(por_disc.items(), key=lambda x: -x[1]["horas"]):
        camadas_count = {}
        for c in dados["camadas"]:
            camadas_count[c] = camadas_count.get(c, 0) + 1
        camada_dom = max(camadas_count, key=camadas_count.get)
        saida.append({
            "disc": disc,
            "horas_totais": round(dados["horas"], 1),
            "n_assuntos": dados["n_assuntos"],
            "camada_dominante": camada_dom,
            "assuntos": sorted(dados["assuntos"], key=lambda x: -x["horas"]),
        })
    return saida


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("delegado", "oi"):
        print("Uso: calculos_fase1.py delegado|oi")
        sys.exit(1)
    cargo = sys.argv[1]
    anel = calcular_anel_confianca(cargo)
    assuntos = gerar_assuntos_fase1(cargo)
    incertezas = carregar_incertezas()
    fila = gerar_fila_semana(cargo, assuntos)
    total_prova = 100 if cargo == "delegado" else 80
    mapa = gerar_mapa_apostas(assuntos, total_prova=total_prova)

    out_dir = os.path.join(AQUI, "..", "static")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{cargo}_fase1.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "cargo": cargo,
            "anel_confianca": anel,
            "assuntos": assuntos,
            "fila_semana": fila,
            "mapa_apostas": mapa,
            "incertezas": incertezas,
        }, f, ensure_ascii=False, indent=2)
    # Contar intervalos preenchidos
    n_iv = sum(1 for a in assuntos if a["intervalo"][0] is not None)
    print(f"Gerado: {out_path}")
    print(f"  Anel: {anel['pct']}% ({anel['label']})")
    print(f"  Assuntos: {len(assuntos)} ({sum(1 for a in assuntos if a['camada']=='garantia')} garantia, "
          f"{sum(1 for a in assuntos if a['camada']=='aposta')} aposta, "
          f"{sum(1 for a in assuntos if a['camada']=='loteria')} loteria)")
    print(f"  Intervalos preenchidos: {n_iv}/{len(assuntos)}")
    print(f"  Fila da semana: {sum(len(d['blocos']) for d in fila)} blocos em {sum(1 for d in fila if d['blocos'])} dias")
    print(f"  Mapa de apostas: {len(mapa)} disciplinas")


if __name__ == "__main__":
    main()