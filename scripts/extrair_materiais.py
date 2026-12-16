#!/usr/bin/env python3
"""Extrai Teoria (somente *_Apostila_Simplificada.pdf) e Questoes Comentadas
(secao 'Questoes Comentadas' de *_Apostila.pdf) 100% localmente, sem gastar tokens.

Uso:
  python -X utf8 scripts/extrair_materiais.py --pasta "C:\\caminho\\da\\pasta" --disciplina LPE
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import unicodedata
from collections import defaultdict

import pymupdf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAXONOMIA_JSON = os.path.join(RAIZ, "config", "taxonomia.json")
OUT_DIR = os.path.join(RAIZ, "materiais", "extraidos")

RE_BIDI = re.compile(r"[\u202a-\u202e\ufeff\u200b-\u200d]")
RE_AULA_MAPA = re.compile(r"^\s*Aula:\s*(Aula\s+\d+)\s*>\s*(.+)$", re.I)
RE_NUM_LEI = re.compile(r"(\d{1,2}\.?\d{3}/\d{4})")
RE_RUIDO_LINHA = re.compile(
    r"^(?:https?://t\.me/\S+|Equipe\s+Legisla|Estrat[eé]gia\s+Concursos|PC-[A-Z]{2}\s*\(|"
    r"Aula\s+\d+\s*-\s*Equipe|Autor:|www\.estrategiaconcursos|\d{1,3}\s*$|"
    r"\.{5,}|Ol[áa],\s*Coruja!?|Índice$)",
    re.I,
)
RE_Q_INICIO = re.compile(r"^(\d{1,3})\.\s*((?:\([^)]+\)|[A-Z]{2,12}\s*[-–/]).*)$")
RE_FIM_TEORIA = re.compile(
    r"^(?:\d+\)\s*)?(?:quest[õo]es\s*comentadas|lista\s+de\s+quest[õo]es|exerc[íi]cios\s+de\s+fixa[çc][ãa]o|hora\s+de\s+praticar)\b",
    re.I,
)
RE_TITULO_ESTRUTURA = re.compile(
    r"^(?:(?:T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|SUBSE[ÇC][ÃA]O)\s+(?:[IVXLCDM]+|\d+)\b|\d+\)\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ])"
)
RE_INCISO_INLINE = re.compile(r"(?:(?<=^)|(?<=[:;.\s]))([IVXLCDM]{1,5}\s*[-–—]\s+)")
RE_LEI_LINHA = re.compile(r"^(?:Art\.?\s*\d+|§\s*\d+|Parágrafo único)\b", re.I)
RE_DESTAQUE_LINHA = re.compile(r"^(?:Atenção|Importante|Cuidado|Súmula|Jurisprudência|STF|STJ|Resumo|Esquema)\b[:\s-]*", re.I)
RE_COMENTARIO = re.compile(r"^Coment[áa]rios?\s*:\s*(.*)$", re.I)
RE_GABARITO = re.compile(r"^Gabarito\s*:\s*(Certo|Errado|Letra\s*([A-E])|([A-E]))\.?$", re.I)
RE_ALT_A = re.compile(r"^(?:\(([A-E])\)|([a-e])\))\s+(.+)$")
RE_CE_OPT = re.compile(r"^\(\s*\)\s*(Certo|Errado)$", re.I)


def limpar_bidi(txt: str) -> str:
    # No Estrategia, spans vem envolvidos em \u202d...\u202c; entre palavras muitas vezes ha apenas \u202c\u202d sem espaco.
    t = (txt or "").replace("\u202c\u202d", " ")
    t = RE_BIDI.sub("", t)
    # Junta inicial maiuscula isolada (small-caps): "Q UESTÕES" -> "QUESTÕES"
    t = re.sub(r"\b([A-ZÁÉÍÓÚÂÊÔÃÕÇ])\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,})\b", r"\1\2", t)
    # Remove espacos indevidos antes de pontuacao e apos parentese de abertura
    t = re.sub(r"\s+([.,;:!?)])", r"\1", t)
    t = re.sub(r"([(])\s+", r"\1", t)
    return t


def norm(txt: str) -> str:
    s = unicodedata.normalize("NFKD", txt or "").encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9/ ]+", " ", s)).strip()


def carregar_taxonomia(disc: str) -> list[str]:
    with open(TAXONOMIA_JSON, encoding="utf-8") as f:
        tax = json.load(f)
    discs = tax.get("disciplinas") or tax
    if isinstance(discs, dict):
        d = discs.get(disc) or {}
        if isinstance(d, dict):
            ass = d.get("assuntos") or d
            if isinstance(ass, dict):
                return list(ass.keys())
            if isinstance(ass, list):
                return ass
        if isinstance(d, list):
            return d
    return []


def casar_assunto(titulo_aula: str, candidatos: list[str]) -> str:
    if not candidatos:
        return titulo_aula
    # 1. Tenta casar pelo numero da lei (ex: 11.343/2006)
    m_lei = RE_NUM_LEI.search(titulo_aula.replace(".", ""))
    if not m_lei:
        m_lei = RE_NUM_LEI.search(titulo_aula)
    if m_lei:
        num = m_lei.group(1).replace(".", "")
        for c in candidatos:
            if num in c.replace(".", ""):
                return c
    # 2. Tenta por sobreposicao de palavras-chave
    pal_a = set(norm(titulo_aula).split()) - {"lei", "n", "no", "de", "da", "do", "das", "dos", "e", "o", "a"}
    melhor, score_m = "", 0.0
    for c in candidatos:
        pal_c = set(norm(c).split()) - {"lei", "n", "no", "de", "da", "do", "das", "dos", "e", "o", "a"}
        if not pal_c:
            continue
        inter = len(pal_a & pal_c)
        sc = inter / max(1, min(len(pal_a), len(pal_c)))
        if sc > score_m:
            score_m = sc
            melhor = c
    return melhor if score_m >= 0.4 else titulo_aula


def ler_mapa(pasta: str) -> dict[str, str]:
    mapa_path = os.path.join(pasta, "mapa.txt")
    aulas: dict[str, str] = {}
    if not os.path.exists(mapa_path):
        return aulas
    with open(mapa_path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            m = RE_AULA_MAPA.match(limpar_bidi(ln))
            if m:
                aulas[m.group(1).strip()] = m.group(2).strip()
    return aulas


def limpar_linhas_pagina(txt: str, cabecalho_curso: str) -> list[str]:
    out = []
    for raw in limpar_bidi(txt).splitlines():
        s = re.sub(r"==[A-Za-z0-9_-]+==", "", raw)
        s = re.sub(r"\s+", " ", s).strip()
        if not s:
            continue
        if RE_RUIDO_LINHA.match(s):
            continue
        if cabecalho_curso and cabecalho_curso.lower() in s.lower() and len(s) < 120:
            continue
        if "estratégia concursos" in s.lower() and len(s) < 120:
            continue
        out.append(s)
    return out


def _formatar_incisos(texto: str) -> str:
    # Se houver >= 2 incisos romanos ("I - ... II - ..."), transforma em lista limpa
    partes = RE_INCISO_INLINE.split(texto)
    if len(partes) >= 5:
        intro = partes[0].strip()
        itens = []
        for i in range(1, len(partes), 2):
            marc = partes[i].strip()
            corpo = partes[i + 1].strip() if i + 1 < len(partes) else ""
            if marc or corpo:
                itens.append(f"<li><strong>{html.escape(marc)}</strong> {html.escape(corpo)}</li>")
        pre = f"<p>{html.escape(intro)}</p>" if intro else ""
        return pre + "<ul>" + "".join(itens) + "</ul>"
    return f"<p>{html.escape(texto)}</p>"


def extrair_teoria_simplificada(pdf_path: str) -> tuple[str, int]:
    doc = pymupdf.open(pdf_path)
    pags_html: list[str] = []
    cab = ""
    if len(doc) >= 4:
        lns = [x.strip() for x in limpar_bidi(doc[3].get_text()).splitlines() if x.strip()]
        if lns:
            cab = lns[0][:40]

    parar = False
    for pno in range(len(doc)):
        if pno in (0, 1) or parar:
            continue
        page = doc[pno]
        h_pag = page.rect.height
        blocks = sorted(page.get_text("blocks"), key=lambda b: (b[1], b[0]))
        parags: list[str] = []
        buf = ""
        tipo_buf = "p"

        def flush_buf():
            nonlocal buf, tipo_buf
            if not buf:
                return
            if tipo_buf == "lei":
                parags.append(f'<div class="teo-lei">{html.escape(buf)}</div>')
            elif tipo_buf == "dest":
                parags.append(f'<div class="teo-destaque">{html.escape(buf)}</div>')
            else:
                parags.append(_formatar_incisos(buf))
            buf = ""
            tipo_buf = "p"

        for b in blocks:
            if parar:
                break
            x0, y0, x1, y1, btxt, *_ = b
            if y0 < h_pag * 0.04 or y0 > h_pag * 0.94:
                continue
            linhas = limpar_linhas_pagina(btxt, cab)
            if not linhas:
                continue
            for ln in linhas:
                if pno >= 2 and RE_FIM_TEORIA.match(ln):
                    parar = True
                    break
                eh_titulo = (
                    (ln.isupper() and len(ln) > 4)
                    or bool(RE_TITULO_ESTRUTURA.match(ln))
                )
                if eh_titulo:
                    flush_buf()
                    parags.append(f"<h3>{html.escape(ln)}</h3>")
                    continue

                novo_tipo = "lei" if RE_LEI_LINHA.match(ln) else ("dest" if RE_DESTAQUE_LINHA.match(ln) else None)
                if novo_tipo:
                    flush_buf()
                    tipo_buf = novo_tipo
                    buf = ln
                    continue

                if buf.endswith("-") and len(buf) > 2 and buf[-2].isalpha():
                    buf = buf[:-1] + ln
                else:
                    buf = (buf + " " + ln).strip() if buf else ln

            # Fecha o bloco ao final do paragrafo real do PDF se terminar com pontuacao
            if buf and buf.endswith((".", "!", "?", ":")):
                flush_buf()

        flush_buf()
        pags_html.extend(parags)
    return "\n".join(pags_html), len(doc)


def extrair_questoes_comentadas(pdf_path: str) -> list[dict]:
    doc = pymupdf.open(pdf_path)
    ini_pag = None
    fim_pag = len(doc)
    for pno in range(2, len(doc)):
        txt = limpar_bidi(doc[pno].get_text())
        low = txt.lower()
        if ini_pag is None and re.search(r"quest[õo]es\s*comentadas", low):
            # Evita falso positivo no sumario (pag 2)
            if "gabarito:" in low or pno >= 4:
                ini_pag = pno
        elif ini_pag is not None and re.search(r"lista\s+de\s+quest[õo]es", low) and "gabarito:" not in low:
            fim_pag = pno
            break
    if ini_pag is None:
        return []

    linhas_all: list[str] = []
    for pno in range(ini_pag, fim_pag):
        linhas_all.extend(limpar_linhas_pagina(doc[pno].get_text(), ""))

    questoes: list[dict] = []
    q_cur: dict | None = None
    modo = "enun"  # enun | alts | com
    alt_atual = ""

    def fechar_q():
        nonlocal q_cur
        if q_cur and q_cur["enunciado"] and q_cur["gabarito"]:
            q_cur["enunciado"] = re.sub(r"\s+", " ", q_cur["enunciado"]).strip()
            q_cur["comentario"] = re.sub(r"\s+", " ", q_cur["comentario"]).strip()
            for k in list(q_cur["alternativas"].keys()):
                q_cur["alternativas"][k] = re.sub(r"\s+", " ", q_cur["alternativas"][k]).strip()
            questoes.append(q_cur)
        q_cur = None

    for ln in linhas_all:
        m_q = RE_Q_INICIO.match(ln)
        if m_q:
            fechar_q()
            num = int(m_q.group(1))
            resto = m_q.group(2).strip()
            origem = ""
            m_or = re.match(r"^\(([^)]+)\)\s*[-–]?\s*(.*)$", resto)
            if m_or:
                origem = m_or.group(1).strip()
                resto = m_or.group(2).strip()
            q_cur = {
                "numero": num,
                "origem": origem,
                "enunciado": resto,
                "alternativas": {},
                "gabarito": "",
                "comentario": "",
            }
            modo = "enun"
            alt_atual = ""
            continue

        if q_cur is None:
            continue

        if RE_CE_OPT.match(ln):
            continue

        m_gab = RE_GABARITO.match(ln)
        if m_gab:
            raw_g = m_gab.group(1).strip()
            if raw_g.lower() == "certo":
                q_cur["gabarito"] = "C"
            elif raw_g.lower() == "errado":
                q_cur["gabarito"] = "E"
            else:
                q_cur["gabarito"] = (m_gab.group(2) or m_gab.group(3) or raw_g).upper()
            fechar_q()
            continue

        m_com = RE_COMENTARIO.match(ln)
        if m_com:
            modo = "com"
            if m_com.group(1).strip():
                q_cur["comentario"] += " " + m_com.group(1).strip()
            continue

        if modo != "com":
            m_alt = RE_ALT_A.match(ln)
            if m_alt:
                modo = "alts"
                letra = (m_alt.group(1) or m_alt.group(2)).upper()
                alt_atual = letra
                q_cur["alternativas"][letra] = m_alt.group(3).strip()
                continue

        if modo == "enun":
            q_cur["enunciado"] += " " + ln
        elif modo == "alts" and alt_atual:
            q_cur["alternativas"][alt_atual] += " " + ln
        elif modo == "com":
            q_cur["comentario"] += " " + ln

    fechar_q()
    return questoes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pasta", required=True, help="Pasta raiz contendo mapa.txt e subpasta PDF/")
    ap.add_argument("--disciplina", required=True, help="Codigo da disciplina (ex.: LPE, DP, DC)")
    args = ap.parse_args()

    pasta = os.path.abspath(args.pasta)
    pdf_dir = os.path.join(pasta, "PDF") if os.path.isdir(os.path.join(pasta, "PDF")) else pasta
    disc = args.disciplina.strip().upper()
    aulas_mapa = ler_mapa(pasta)
    candidatos = carregar_taxonomia(disc)

    arquivos = sorted(os.listdir(pdf_dir))
    por_aula: dict[str, dict[str, str]] = defaultdict(dict)
    for fn in arquivos:
        if not fn.lower().endswith(".pdf"):
            continue
        m = re.match(r"^(Aula\s+\d+)_(.+)\.pdf$", fn, re.I)
        if not m:
            continue
        aula_id, sufixo = m.group(1), m.group(2).lower()
        if sufixo == "apostila_simplificada":
            por_aula[aula_id]["simplificada"] = os.path.join(pdf_dir, fn)
        elif sufixo == "apostila":
            por_aula[aula_id]["apostila"] = os.path.join(pdf_dir, fn)

    teorias = []
    questoes_all = []
    auditoria = {"disciplina": disc, "pasta": pasta, "aulas": []}

    for aula_id in sorted(por_aula.keys()):
        titulo_raw = aulas_mapa.get(aula_id, aula_id)
        assunto = casar_assunto(titulo_raw, candidatos)
        info = {"aula": aula_id, "titulo_mapa": titulo_raw, "assunto_taxonomia": assunto, "teoria_chars": 0, "fonte_teoria": "", "questoes": 0}

        teoria_pdf = por_aula[aula_id].get("simplificada") or por_aula[aula_id].get("apostila")
        if teoria_pdf:
            info["fonte_teoria"] = "simplificada" if "simplificada" in por_aula[aula_id] else "apostila"
            html_txt, npags = extrair_teoria_simplificada(teoria_pdf)
            info["teoria_chars"] = len(html_txt)
            if html_txt:
                teorias.append({
                    "disciplina": disc,
                    "assunto": assunto,
                    "titulo": titulo_raw,
                    "aula_origem": aula_id,
                    "conteudo_html": html_txt,
                    "n_paginas": npags,
                })

        if "apostila" in por_aula[aula_id]:
            qs = extrair_questoes_comentadas(por_aula[aula_id]["apostila"])
            info["questoes"] = len(qs)
            for q in qs:
                questoes_all.append({
                    "disciplina": disc,
                    "assunto": assunto,
                    "aula_origem": aula_id,
                    **q,
                })
        auditoria["aulas"].append(info)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, f"teoria_{disc}.json"), "w", encoding="utf-8") as f:
        json.dump(teorias, f, ensure_ascii=False)
    with open(os.path.join(OUT_DIR, f"questoes_extras_{disc}.json"), "w", encoding="utf-8") as f:
        json.dump(questoes_all, f, ensure_ascii=False)
    with open(os.path.join(OUT_DIR, f"auditoria_{disc}.json"), "w", encoding="utf-8") as f:
        json.dump(auditoria, f, ensure_ascii=False, indent=2)

    n_simp = sum(1 for a in auditoria["aulas"] if a["fonte_teoria"] == "simplificada")
    n_apos = sum(1 for a in auditoria["aulas"] if a["fonte_teoria"] == "apostila")
    print(f"[{disc}] Aulas: {len(auditoria['aulas'])} | Teorias: {len(teorias)} (simplificada: {n_simp}, apostila: {n_apos}) | Questoes comentadas: {len(questoes_all)}")


if __name__ == "__main__":
    main()
