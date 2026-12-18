#!/usr/bin/env python3
"""Fase 1 (Modo Full): Triagem offline de D:\\PCMA via mapa.txt e cruzamento com ass_pcto26.

Gera:
  - dados/catalogo/catalogo_pcma_pcto26.csv  (UTF-8-SIG, pronto para abrir no Excel)
  - dados/catalogo/catalogo_pcma_pcto26.json (estrutura para Fases 2, 3 e 4)

Não altera nenhum arquivo em D:\\PCMA nem em paineis/web/.
"""
import csv
import json
import os
import re
import unicodedata
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEM = r"D:\PCMA"
SAIDA_DIR = os.path.join(RAIZ, "dados", "catalogo")

DISC_PASTAS = {
    "Contabilidade": "CONT",
    "Criminologia": "CRIM",
    "Dir. Administrativo": "DA",
    "Dir. Constitucional": "DC",
    "Dir. Penal": "DP",
    "Dir. Processual Penal": "DPP",
    "Direitos Humanos": "DH",
    "Estatística": "EST",
    "Informática": "INF",
    "Legislação Penal Especial": "LPE",
    "Língua Portuguesa": "LP",
    "Medicina Legal": "ML",
    "Raciocício Lógico": "RLM",
}

PASSO_PASTAS = {
    "Passo Estratégico de Contabilidade": "CONT",
    "Passo Estratégico de Dir. Administrativo": "DA",
    "Passo Estratégico de Dir. Constitucional": "DC",
    "Passo Estratégico de Dir. Penal": "DP",
    "Passo Estratégico de Dir. Processual Penal": "DPP",
    "Passo Estratégico de Direitos Humanos": "DH",
    "Passo Estratégico de Estatística": "EST",
    "Passo Estratégico de Informática": "INF",
    "Passo Estratégico de Legislação Penal Especial": "LPE",
    "Passo Estratégico de Língua Portuguesa": "LP",
    "Passo Estratégico de Raciocínio Lógico": "RLM",
}

BIZU_MAPA = {
    "medicina legal": "ML",
    "lingua portuguesa": "LP",
    "informatica": "INF",
    "matematica": "RLM",
    "raciocinio logico": "RLM",
    "estatistica": "EST",
    "contabilidade": "CONT",
    "direito penal": "DP",
    "direito processual penal": "DPP",
    "direito administrativo": "DA",
    "direito constitucional": "DC",
}

CARGOS_POR_DISC = {
    "INF": ["oi", "delegado"],
    "LP": ["oi", "delegado"],
    "RLM": ["oi"],
    "CONT": ["oi"],
    "DH": ["oi"],
    "EST": ["oi"],
    "DA": ["oi", "delegado"],
    "DC": ["oi", "delegado"],
    "DPP": ["oi", "delegado"],
    "DP": ["oi", "delegado"],
    "LPE": ["oi", "delegado"],
    "CRIM": ["delegado"],
    "ML": ["delegado"],
    "DCIV": ["delegado"],
    "DEMP": ["delegado"],
    "DFT": ["delegado"],
    "DAMB": ["delegado"],
}

STOPWORDS = {
    "de", "da", "do", "das", "dos", "e", "em", "na", "no", "nas", "nos", "a", "o", "as", "os",
    "para", "por", "com", "sem", "sobre", "ao", "aos", "ou", "um", "uma", "parte", "aula",
    "nocoes", "conceito", "conceitos", "basicos", "principais", "gerais", "geral", "teoria",
    "lei", "leis", "decreto", "art", "artigo", "codigo", "federal", "estadual",
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def tokens(s):
    return {t for t in norm(s).split() if len(t) > 1 and t not in STOPWORDS}


def carregar_subtemas_pcto26():
    p = os.path.join(RAIZ, "paineis", "planejador.html")
    html = open(p, encoding="utf-8").read()
    m = re.search(r'<script type="application/json" id="dados">(.*?)</script>', html, re.S)
    D = json.loads(m.group(1).replace("<\\/", "</"))
    res = {}
    for cargo in ("oi", "delegado"):
        by_d = {}
        for row in D["cargos"][cargo].get("ass_pcto26", []):
            by_d.setdefault(row[0], []).append({"sub": row[1], "nuc": row[2], "toks": tokens(row[1])})
        res[cargo] = by_d
    return res


def melhor_subtema(titulo, disc, subtemas_cargo):
    cands = subtemas_cargo.get(disc, [])
    if not cands:
        return "", "n/a"
    t_tit = tokens(titulo)
    nt = norm(titulo)
    best_sub, best_score = "", 0.0
    for c in cands:
        sc = 0.0
        inter = t_tit & c["toks"]
        if inter:
            sc = len(inter) / (len(c["toks"]) ** 0.5)
        # Bônus por substring direta de termos-chave (números de leis, siglas)
        for kw in re.findall(r"\b\d{4,5}\b|\b(?:ipv4|ipv6|lgpd|dre|dfc|pad|cf|cp|cpp|word|excel|calc|writer|linux|windows|malware|firewall|nuvem|crase|concordancia|regencia|pontuacao)\b", nt):
            if kw in norm(c["sub"]):
                sc += 1.5
        if sc > best_score:
            best_score = sc
            best_sub = c["sub"]
    if best_score >= 1.2:
        return best_sub, "alta"
    if best_score >= 0.45:
        return best_sub, "media"
    # Fallback: primeiro tema N1 da disciplina (marcando baixa confiança para revisão)
    return cands[0]["sub"], "revisar"


def ler_mapa_txt(pasta):
    for dp, _, fns in os.walk(pasta):
        for fn in fns:
            if fn.lower() == "mapa.txt":
                fp = os.path.join(dp, fn)
                aulas = []
                with open(fp, encoding="utf-8", errors="replace") as f:
                    for line in f:
                        m = re.match(r"^\s*Aula:\s*(Aula\s*\d+)\s*>\s*(.+)$", line.strip(), re.I)
                        if m:
                            aulas.append((m.group(1).strip(), m.group(2).strip()))
                return fp, aulas
    return "", []


def indexar_pdfs_por_aula(pasta):
    """Agrupa PDFs da pasta por número de aula (ex.: 'Aula 01') e categoria."""
    por_aula = {}
    for dp, _, fns in os.walk(pasta):
        for fn in sorted(fns):
            if not fn.lower().endswith(".pdf"):
                continue
            fl = fn.lower()
            if "slide" in fl or "marca" in fl or "grif" in fl:
                continue  # descartados na triagem
            m = re.search(r"aula\s*0*(\d+)", fl)
            if not m:
                continue
            chave = f"Aula {int(m.group(1)):02d}"
            fp = os.path.join(dp, fn)
            slot = por_aula.setdefault(chave, {"simplificada": "", "apostila": "", "resumo": "", "mapa": ""})
            if "simplificad" in fl and not slot["simplificada"]:
                slot["simplificada"] = fp
            elif "mapa" in fl and not slot["mapa"]:
                slot["mapa"] = fp
            elif "resumo" in fl and not slot["resumo"]:
                slot["resumo"] = fp
            elif "apostila" in fl and not slot["apostila"]:
                slot["apostila"] = fp
    return por_aula


def mb(path):
    if not path or not os.path.exists(path):
        return 0.0
    return round(os.path.getsize(path) / (1024 * 1024), 2)


def detectar_disc_nome(nome):
    n = norm(nome)
    # Descartar fora do edital PC-TO 2026
    for fora in ("afo", "administracao", "auditoria", "comercio internacional", "contabilidade publica",
                 "eleitoral", "clt", "trabalho", "previdenciario", "financeiro e orcamentario", "cpc",
                 "processo civil", "processual civil", "econom", "estatuto da cidade", "maranhao", "explicacoes"):
        if fora in n:
            return ""
    regras = [
        ("legislacao penal", "LPE"), ("leis penais", "LPE"), ("extravagante", "LPE"),
        ("processual penal", "DPP"), ("processo penal", "DPP"), ("cpp", "DPP"),
        ("direito penal", "DP"), ("codigo penal", "DP"), ("cp ", "DP"),
        ("administrativo", "DA"),
        ("constitucional", "DC"), ("cf ", "DC"),
        ("direitos humanos", "DH"),
        ("informatica", "INF"),
        ("portugues", "LP"), ("lingua portuguesa", "LP"),
        ("raciocinio", "RLM"), ("matematica", "RLM"),
        ("contabilidade", "CONT"),
        ("estatistica", "EST"),
        ("medicina legal", "ML"),
        ("criminologia", "CRIM"),
        ("direito civil", "DCIV"), ("codigo civil", "DCIV"),
        ("empresarial", "DEMP"),
        ("tributario", "DFT"), ("ctn", "DFT"),
        ("ambiental", "DAMB"),
    ]
    for kw, cod in regras:
        if kw in n:
            return cod
    return ""


def main():
    os.makedirs(SAIDA_DIR, exist_ok=True)
    subtemas = carregar_subtemas_pcto26()
    itens = []
    descartados = Counter()

    # 1) Pastas regulares (13 disciplinas PC-TO 2026)
    for pasta_nome, disc in DISC_PASTAS.items():
        pasta = os.path.join(ORIGEM, pasta_nome)
        if not os.path.isdir(pasta):
            continue
        _, aulas = ler_mapa_txt(pasta)
        pdfs = indexar_pdfs_por_aula(pasta)
        cargos = CARGOS_POR_DISC.get(disc, [])
        for aula_id, titulo in aulas:
            m = re.search(r"(\d+)", aula_id)
            chave_aula = f"Aula {int(m.group(1)):02d}" if m else aula_id
            slot = pdfs.get(chave_aula, {})
            pdf_teo = slot.get("simplificada") or slot.get("apostila") or ""
            pdf_q = slot.get("apostila") or ""
            pdf_m = slot.get("mapa") or ""
            is_sim = "simulado" in norm(titulo)
            sub_oi, c_oi = melhor_subtema(titulo, disc, subtemas["oi"]) if "oi" in cargos else ("", "n/a")
            sub_del, c_del = melhor_subtema(titulo, disc, subtemas["delegado"]) if "delegado" in cargos else ("", "n/a")
            itens.append({
                "familia": "simulado_curso" if is_sim else "curso_regular",
                "disciplina": disc,
                "cargos_pcto26": "+".join(cargos),
                "aula": chave_aula,
                "titulo_aula": titulo,
                "subtema_oi": sub_oi,
                "subtema_del": sub_del,
                "confianca_match": c_oi if c_oi != "n/a" else c_del,
                "pdf_teoria_principal": pdf_teo,
                "pdf_questoes": pdf_q,
                "pdf_mapa": pdf_m,
                "tamanho_mb": round(mb(pdf_teo) + (mb(pdf_q) if pdf_q != pdf_teo else 0) + mb(pdf_m), 2),
                "status_triagem": "aprovado" if (pdf_teo or pdf_q) else "sem_pdf",
            })

    # 2) Passo Estratégico (11 disciplinas — Revisão Direcionada)
    for pasta_nome, disc in PASSO_PASTAS.items():
        pasta = os.path.join(ORIGEM, pasta_nome)
        if not os.path.isdir(pasta):
            continue
        _, aulas = ler_mapa_txt(pasta)
        pdfs = indexar_pdfs_por_aula(pasta)
        cargos = CARGOS_POR_DISC.get(disc, [])
        for aula_id, titulo in aulas:
            m = re.search(r"(\d+)", aula_id)
            chave_aula = f"Aula {int(m.group(1)):02d}" if m else aula_id
            slot = pdfs.get(chave_aula, {})
            pdf_p = slot.get("apostila") or ""
            is_sim = "simulado" in norm(titulo)
            sub_oi, c_oi = melhor_subtema(titulo, disc, subtemas["oi"]) if ("oi" in cargos and not is_sim) else ("", "n/a")
            sub_del, c_del = melhor_subtema(titulo, disc, subtemas["delegado"]) if ("delegado" in cargos and not is_sim) else ("", "n/a")
            itens.append({
                "familia": "simulado_passo" if is_sim else "revisao_direcionada",
                "disciplina": disc,
                "cargos_pcto26": "+".join(cargos),
                "aula": chave_aula,
                "titulo_aula": titulo,
                "subtema_oi": sub_oi,
                "subtema_del": sub_del,
                "confianca_match": "simulado" if is_sim else (c_oi if c_oi != "n/a" else c_del),
                "pdf_teoria_principal": "" if is_sim else pdf_p,
                "pdf_questoes": pdf_p if is_sim else "",
                "pdf_mapa": "",
                "tamanho_mb": mb(pdf_p),
                "status_triagem": "aprovado" if pdf_p else "sem_pdf",
            })

    # 3) Bizu Estratégico (Reta Final)
    bizu_dir = os.path.join(ORIGEM, "Bizu Estratégico")
    if os.path.isdir(bizu_dir):
        _, aulas = ler_mapa_txt(bizu_dir)
        pdfs = indexar_pdfs_por_aula(bizu_dir)
        for aula_id, titulo in aulas:
            nt = norm(titulo)
            disc = ""
            for kw, cod in BIZU_MAPA.items():
                if kw in nt:
                    disc = cod
                    break
            if not disc:
                descartados["bizu_fora_edital"] += 1
                continue
            m = re.search(r"(\d+)", aula_id)
            chave_aula = f"Aula {int(m.group(1)):02d}" if m else aula_id
            pdf_b = pdfs.get(chave_aula, {}).get("apostila", "")
            cargos = CARGOS_POR_DISC.get(disc, [])
            itens.append({
                "familia": "bizu_reta_final",
                "disciplina": disc,
                "cargos_pcto26": "+".join(cargos),
                "aula": chave_aula,
                "titulo_aula": titulo,
                "subtema_oi": "(disciplina inteira)" if "oi" in cargos else "",
                "subtema_del": "(disciplina inteira)" if "delegado" in cargos else "",
                "confianca_match": "alta",
                "pdf_teoria_principal": pdf_b,
                "pdf_questoes": "",
                "pdf_mapa": "",
                "tamanho_mb": mb(pdf_b),
                "status_triagem": "aprovado" if pdf_b else "sem_pdf",
            })

    # 4) Mapas Mentais (LULU) — apenas disciplinas do Edital PC-TO 2026
    mapas_dir = os.path.join(ORIGEM, "CONCURSOS- Mapas Mentais - LULU")
    if os.path.isdir(mapas_dir):
        for dp, _, fns in os.walk(mapas_dir):
            for fn in sorted(fns):
                if not fn.lower().endswith(".pdf"):
                    continue
                disc = detectar_disc_nome(fn)
                if not disc:
                    descartados["mapa_fora_edital"] += 1
                    continue
                fp = os.path.join(dp, fn)
                cargos = CARGOS_POR_DISC.get(disc, [])
                itens.append({
                    "familia": "mapa_mental_visual",
                    "disciplina": disc,
                    "cargos_pcto26": "+".join(cargos),
                    "aula": "PDF Completo",
                    "titulo_aula": os.path.splitext(fn)[0],
                    "subtema_oi": "(biblioteca visual)" if "oi" in cargos else "",
                    "subtema_del": "(biblioteca visual)" if "delegado" in cargos else "",
                    "confianca_match": "alta",
                    "pdf_teoria_principal": "",
                    "pdf_questoes": "",
                    "pdf_mapa": fp,
                    "tamanho_mb": mb(fp),
                    "status_triagem": "aprovado_r2",
                })

    # 5) Legislação 360 — apenas versão mais recente (2025.1) das leis do edital
    leg_dir = os.path.join(ORIGEM, "LEGISLAÇÃO 360 2025 - Abril")
    if os.path.isdir(leg_dir):
        for dp, _, fns in os.walk(leg_dir):
            for fn in sorted(fns):
                if not fn.lower().endswith(".pdf"):
                    continue
                if "2024." in fn:
                    descartados["leg360_versao_2024"] += 1
                    continue
                disc = detectar_disc_nome(fn)
                if not disc:
                    descartados["leg360_fora_edital"] += 1
                    continue
                fp = os.path.join(dp, fn)
                cargos = CARGOS_POR_DISC.get(disc, [])
                itens.append({
                    "familia": "lei_seca_visual",
                    "disciplina": disc,
                    "cargos_pcto26": "+".join(cargos),
                    "aula": "2025.1",
                    "titulo_aula": os.path.splitext(fn)[0],
                    "subtema_oi": "(lei seca)" if "oi" in cargos else "",
                    "subtema_del": "(lei seca)" if "delegado" in cargos else "",
                    "confianca_match": "alta",
                    "pdf_teoria_principal": "",
                    "pdf_questoes": "",
                    "pdf_mapa": fp,
                    "tamanho_mb": mb(fp),
                    "status_triagem": "aprovado_r2",
                })

    # 6) Rodadas Avançadas de Simulados
    sim_dir = os.path.join(ORIGEM, "Rodadas Avançadas de Simulados")
    if os.path.isdir(sim_dir):
        pdfs = indexar_pdfs_por_aula(sim_dir)
        for chave_aula, slot in sorted(pdfs.items()):
            fp = slot.get("apostila", "")
            if not fp:
                continue
            itens.append({
                "familia": "simulado_geral",
                "disciplina": "GERAL",
                "cargos_pcto26": "oi",
                "aula": chave_aula,
                "titulo_aula": f"Rodada Avançada de Simulado · {chave_aula}",
                "subtema_oi": "(simulado completo)",
                "subtema_del": "",
                "confianca_match": "alta",
                "pdf_teoria_principal": "",
                "pdf_questoes": fp,
                "pdf_mapa": "",
                "tamanho_mb": mb(fp),
                "status_triagem": "aprovado",
            })

    # Gravar CSV (UTF-8-SIG para Excel) e JSON
    cols = [
        "familia", "disciplina", "cargos_pcto26", "aula", "titulo_aula",
        "subtema_oi", "subtema_del", "confianca_match",
        "pdf_teoria_principal", "pdf_questoes", "pdf_mapa", "tamanho_mb", "status_triagem",
    ]
    csv_path = os.path.join(SAIDA_DIR, "catalogo_pcma_pcto26.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter=";")
        w.writeheader()
        w.writerows(itens)

    json_path = os.path.join(SAIDA_DIR, "catalogo_pcma_pcto26.json")
    with open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"origem": ORIGEM, "total_itens": len(itens), "descartados": dict(descartados), "itens": itens},
                  f, ensure_ascii=False, indent=2)

    # Relatório resumido
    por_fam = Counter(x["familia"] for x in itens)
    por_disc = Counter(x["disciplina"] for x in itens)
    por_conf = Counter(x["confianca_match"] for x in itens)
    pdfs_unicos = set()
    for x in itens:
        for k in ("pdf_teoria_principal", "pdf_questoes", "pdf_mapa"):
            if x[k]:
                pdfs_unicos.add(x[k])
    total_mb = sum(mb(p) for p in pdfs_unicos)

    print(f"Catálogo gerado: {csv_path}")
    print(f"Total de itens catalogados: {len(itens)} | PDFs únicos selecionados: {len(pdfs_unicos)} ({total_mb:.1f} MB de 5.140 MB originais)")
    print(f"Por família: {dict(por_fam)}")
    print(f"Por disciplina: {dict(sorted(por_disc.items()))}")
    print(f"Confiança do vínculo automático: {dict(por_conf)}")
    print(f"Descartes explícitos em Bizu/Mapas/Leg360: {dict(descartados)}")


if __name__ == "__main__":
    main()
