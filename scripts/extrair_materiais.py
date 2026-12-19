#!/usr/bin/env python3
"""Extrai Teoria (*_Apostila_Simplificada.pdf com fallback para *_Apostila.pdf)
e Questoes Comentadas (secao 'Questoes Comentadas' de *_Apostila.pdf) 100% localmente.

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
from collections import Counter, defaultdict

import pymupdf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAXONOMIA_JSON = os.path.join(RAIZ, "config", "taxonomia.json")
OUT_DIR = os.path.join(RAIZ, "materiais", "extraidos")

RE_BIDI = re.compile(r"[\u202a-\u202e\ufeff\u200b-\u200d\xad]")
RE_AULA_MAPA = re.compile(r"^\s*Aula:\s*(Aula\s+\d+)\s*>\s*(.+)$", re.I)
RE_NUM_LEI = re.compile(r"(\d{1,2}\.?\d{3}/\d{3,4})")

RE_RUIDO_LINHA = re.compile(
    r"^(?:https?://t\.me/\S+|Equipe\s+Legisla|Estrat[eé]gia\s+Concursos|PC-[A-Z]{2}\s*\(|"
    r"Aula\s+\d+\s*-\s*Equipe|Autor:|www\.estrategiaconcursos|\d{1,3}\s*$|"
    r"\.{5,}|Ol[áa],\s*Coruja!?|Índice$|Sum[áa]rio$|@\w+|Ricardo\s+Torques$|"
    r"[\w.+-]+@[\w-]+\.[\w.-]+$)",
    re.I,
)

# Small-caps comuns do Estrategia que chegam separados por espaco apos limpar_bidi
_SMALLCAPS_WORDS = (
    r"(?:Q\s+UEST[ÕO]ES|C\s+OMENTADAS|L\s+ISTA|G\s+ABARITO|C\s+OMENT[ÁA]RIOS?|"
    r"D\s+IREITO|C\s+AP[ÍI]TULO|S\s+E[ÇC][ÃA]O|T\s+[ÍI]TULO|R\s+ESUMO|E\s+SQUEMA)"
)
RE_SMALLCAPS = re.compile(rf"\b{_SMALLCAPS_WORDS}\b")

RE_Q_NUM_SOLO = re.compile(r"^(?:Quest[ãa]o\s+)?0*(\d{1,3})[.)]\s*$", re.I)
RE_Q_INICIO = re.compile(
    r"^(?:Quest[ãa]o\s+)?0*(\d{1,3})[.)]\s+(.+)$", re.I
)
RE_Q_ORIGEM_LINHA = re.compile(
    r"^(?:\(|Prova\s*:|[A-Z]{2,12}\s*[-–/]|(?:CEBRASPE|CESPE|FGV|VUNESP|FCC|IBFC|AOCP|"
    r"QUADRIX|IDECAN|CONSULPLAN|INSTITUTO|MPE|PRF|PF|PC|TJ|TRF|TRT|MP)\b)",
    re.I,
)
RE_FIM_TEORIA = re.compile(
    r"^(?:\d+\)\s*)?(?:quest[õo]es\s*comentadas|quest[õo]es\s+de\s+concurso|"
    r"exerc[íi]cios\s+comentados|lista\s+de\s+quest[õo]es|"
    r"exerc[íi]cios\s+de\s+fixa[çc][ãa]o|hora\s+de\s+praticar)\b",
    re.I,
)
RE_TITULO_ESTRUTURA = re.compile(
    r"^(?:(?:T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|SUBSE[ÇC][ÃA]O)\s+(?:[IVXLCDM]+|\d+)\b|\d+\)\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ])"
)
RE_FALSO_TITULO = re.compile(
    r"^(?:\([A-Z\s]+\)|VETADO|CERTO|ERRADO|GABARITO|COMENT[ÁA]RIOS?|DISPOSITIVO|"
    r"STF|STJ|S[ÚU]MULA\b.*|HABEAS\s+CORPUS\b.*|[IVXLCDM]+\s*[-–]\s*\(VETADO\))",
    re.I,
)
RE_INCISO_INLINE = re.compile(r"(?:(?<=^)|(?<=[:;.\s]))([IVXLCDM]{1,5}\s*[-–—]\s+)")
RE_LEI_LINHA = re.compile(r"^(?:Art\.?\s*\d+|§\s*\d+|Parágrafo único)\b", re.I)
RE_LEI_CONT = re.compile(
    r"^(?:Art\.?\s*\d+|§\s*\d+|Parágrafo\s+único|[IVXLCDM]{1,5}\s*[-–—]|[a-z]\)|Pena\s*[-–:]|Multa\s*[-–:])",
    re.I,
)
RE_DESTAQUE_LINHA = re.compile(
    r"^(?:Atenção|Importante|Cuidado|Súmula|Jurisprudência|STF|STJ|Resumo|Esquema)\b[:\s-]*",
    re.I,
)
RE_Q_NO_MEIO = re.compile(
    r"^(?:\d{1,3}[.)]\s*(?:\(|Prova\s*:|[A-Z]{2,10}\s*[-–/])|"
    r"(?:T[ÉE]CNICO|ANALISTA|DELEGADO|AGENTE|ESCRIV[ÃA]O|PROVA)\b.*(?:IBFC|FGV|CESPE|CEBRASPE|FCC|VUNESP|AOCP))",
    re.I,
)

RE_COMENTARIO = re.compile(r"^Coment[áa]rios?(?:\s*:\s*|\s+|$)(.*)$", re.I)
RE_GABARITO = re.compile(
    r"^Gabarito\s*[:–-]?\s*(?:(?:Letra|Alternativa|Item|Quest[ãa]o|Assertiva|Afirmativa)\s+)*(Certo|Corret[ao]|Errad[ao]|Incorret[ao]|[A-E])\b",
    re.I,
)
RE_ALT_A = re.compile(r"^(?:\(([A-Ea-e])\)|([A-Ea-e])[).–-])\s*(.+)$")
RE_ALT_CONT = re.compile(r"^([A-E])\s+([a-záéíóúâêôãõç0-9\"“‘(].+)$")
RE_ALT_SOLO = re.compile(r"^(?:\(([A-Ea-e])\)|([A-Ea-e])[).–-])$")
RE_CE_OPT = re.compile(r"^(?:\(\s*\)\s*)?(Certo|Errado)$", re.I)

# Mapeamento explicito de leis para nomes canonicos da taxonomia
MAPA_LEIS: dict[str, list[str]] = {
    "11343/2006": ["Lei de Drogas"],
    "13869/2019": ["Abuso de Autoridade"],
    "9455/1997": ["Lei de Tortura", "Tortura"],
    "10826/2003": ["Estatuto do Desarmamento"],
    "9605/1998": ["Crimes ambientais"],
    "11340/2006": ["Lei Maria da Penha"],
    "12830/2013": ["Investigação criminal (Lei 12.830/2013)", "Outras leis especiais"],
    "9613/1998": ["Lavagem de dinheiro"],
    "8072/1990": ["Crimes Hediondos", "Crimes hediondos"],
    "7716/1989": ["Crimes de preconceito (Lei 7.716)", "Lei de Combate ao Racismo"],
    "12037/2009": ["Identificação criminal"],
    "9099/1995": ["Juizados Especiais", "Juizados Especiais Criminais"],
    "9503/1997": ["Crimes de trânsito", "Crimes de trânsito (CTB)"],
    "4737/1965": ["Crimes eleitorais"],
    "12850/2013": ["Organização criminosa e infiltração", "Organizações Criminosas"],
    "15358/2026": ["Organização criminosa e infiltração", "Organizações Criminosas"],
    "9296/1996": ["Interceptação telefônica"],
    "8069/1990": ["ECA", "ECA – crimes"],
    "10741/2003": ["Estatuto do Idoso", "Estatuto da Pessoa Idosa"],
    "10741/203": ["Estatuto do Idoso", "Estatuto da Pessoa Idosa"],
}

STOPWORDS_ASSUNTO = {
    "lei", "n", "no", "de", "da", "do", "das", "dos", "e", "o", "a", "as", "os",
    "em", "para", "sobre", "suas", "seu", "sua", "dispoe", "alteracoes", "parte",
    "estatuto", "criminal", "criminais", "crime", "crimes", "penal", "penais",
    "especial", "especiais", "federal", "combate", "marco", "legal", "i", "ii", "iii",
}


def limpar_bidi(txt: str) -> str:
    """Remove marcadores bidi sem colar artigos maiusculos com a palavra seguinte."""
    t = (txt or "").replace("\u202c\u202d", " ")
    t = RE_BIDI.sub("", t)
    t = RE_SMALLCAPS.sub(lambda m: re.sub(r"\s+", "", m.group(0)), t)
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
    """Casa titulo do mapa com a taxonomia usando mapa explicito de leis e interseccao segura."""
    # 1. Tenta numero da lei (ex.: 8.069/1990 -> 8069/1990)
    t_sem_ponto = re.sub(r"(\d)\.(\d)", r"\1\2", titulo_aula)
    m_lei = RE_NUM_LEI.search(t_sem_ponto) or RE_NUM_LEI.search(titulo_aula)
    if m_lei:
        num = m_lei.group(1).replace(".", "")
        if num in MAPA_LEIS:
            for alvo in MAPA_LEIS[num]:
                if not candidatos or alvo in candidatos:
                    return alvo
            return MAPA_LEIS[num][0]
        for c in candidatos:
            if num in c.replace(".", ""):
                return c

    if not candidatos:
        return titulo_aula

    # 2. Sobreposicao de palavras-chave especificas (excluindo termos genericos)
    pal_a = set(norm(titulo_aula).split()) - STOPWORDS_ASSUNTO
    melhor, score_m, inter_m = "", 0.0, 0
    for c in candidatos:
        pal_c = set(norm(c).split()) - STOPWORDS_ASSUNTO
        if not pal_c:
            continue
        inter = len(pal_a & pal_c)
        if inter == 0:
            continue
        sc = inter / max(1, min(len(pal_a), len(pal_c)))
        if sc > score_m or (sc == score_m and inter > inter_m):
            score_m = sc
            inter_m = inter
            melhor = c
    if inter_m >= 2 or (inter_m == 1 and score_m >= 0.85):
        return melhor
    return titulo_aula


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


def _eh_pagina_sumario(txt: str, pno: int) -> bool:
    if pno > 4:
        return False
    low = txt.lower()
    if "sumário" in low or "índice" in low:
        return True
    dotted = sum(1 for ln in txt.splitlines() if re.search(r"\.{4,}\s*\d+\s*$", ln.strip()))
    return dotted >= 3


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


def _eh_ruido_linha(s: str, cabecalho_curso: str) -> bool:
    if not s or RE_RUIDO_LINHA.match(s):
        return True
    if cabecalho_curso and cabecalho_curso.lower() in s.lower() and len(s) < 120:
        return True
    if "estratégia concursos" in s.lower() and len(s) < 120:
        return True
    return False


RE_ENUM_INLINE = re.compile(r"(?:^|\s)(\d{1,2}[ºª°]?\))\s+")
RE_URL_SOLTA = re.compile(r"(https?://[^\s<>\"']+)")


def _linkar_urls(h: str) -> str:
    def _rep(m: re.Match) -> str:
        raw = m.group(1)
        trail = ""
        while raw and raw[-1] in ".,;:)]}":
            trail = raw[-1] + trail
            raw = raw[:-1]
        if not raw:
            return m.group(0)
        rot = raw if len(raw) <= 64 else (raw[:61] + "...")
        return f'<a href="{raw}" target="_blank" rel="noopener">{rot}</a>{trail}'
    return RE_URL_SOLTA.sub(_rep, h)


def _formatar_incisos(texto_html: str, texto_plain: str) -> str:
    # Se houver >= 2 incisos romanos ("I - ... II - ..."), transforma em lista limpa
    partes = RE_INCISO_INLINE.split(texto_plain)
    if len(partes) >= 5:
        intro = partes[0].strip()
        itens = []
        for i in range(1, len(partes), 2):
            marc = partes[i].strip()
            corpo = partes[i + 1].strip() if i + 1 < len(partes) else ""
            if marc or corpo:
                itens.append(f"<li><strong>{html.escape(marc)}</strong> {_linkar_urls(html.escape(corpo))}</li>")
        pre = f"<p>{_linkar_urls(html.escape(intro))}</p>" if intro else ""
        return pre + "<ul>" + "".join(itens) + "</ul>"
    # Se houver >= 2 itens ordinais inline ("1º) ... 2º) ..."), transforma em lista limpa
    p_enum = RE_ENUM_INLINE.split(texto_plain)
    if len(p_enum) >= 5:
        intro = p_enum[0].strip()
        itens = []
        for i in range(1, len(p_enum), 2):
            marc = p_enum[i].strip()
            corpo = re.sub(r";\s*e\s*$", ";", (p_enum[i + 1] if i + 1 < len(p_enum) else "").strip())
            if marc or corpo:
                itens.append(f"<li><strong>{html.escape(marc)}</strong> {_linkar_urls(html.escape(corpo))}</li>")
        pre = f"<p>{_linkar_urls(html.escape(intro))}</p>" if intro else ""
        return pre + "<ul>" + "".join(itens) + "</ul>"
    return f"<p>{_linkar_urls(texto_html)}</p>"


def _dentro_bbox(cx: float, cy: float, bbox: tuple[float, float, float, float], pad: float = 2.0) -> bool:
    return (bbox[0] - pad) <= cx <= (bbox[2] + pad) and (bbox[1] - pad) <= cy <= (bbox[3] + pad)


def _extrair_linha_dict(ln: dict) -> tuple[str, str, float, bool]:
    """Reconstroi uma linha de page.get_text('dict') preservando espacos reais e bold/italic."""
    spans = sorted(ln.get("spans", []), key=lambda s: s["bbox"][0])
    plain_parts: list[str] = []
    html_parts: list[str] = []
    sizes: list[float] = []
    bold_chars = 0
    total_chars = 0
    prev_x1: float | None = None
    prev_end_ws = True

    for sp in spans:
        raw = limpar_bidi(sp.get("text", ""))
        raw = re.sub(r"==[A-Za-z0-9_-]+==", "", raw)
        if not raw:
            continue
        x0, _, x1, _ = sp["bbox"]
        sz = float(sp.get("size", 12.0))
        flags = int(sp.get("flags", 0))
        is_bold = bool(flags & 16) or "bold" in (sp.get("font") or "").lower()
        is_italic = bool(flags & 2)

        # Insere espaco real se houver gap horizontal entre spans
        need_space = (
            prev_x1 is not None
            and (x0 - prev_x1) > max(1.2, sz * 0.14)
            and not prev_end_ws
            and not raw[0].isspace()
        )
        if need_space:
            plain_parts.append(" ")
            html_parts.append(" ")

        esc = html.escape(raw)
        if is_bold and raw.strip():
            esc = f"<strong>{esc}</strong>"
        elif is_italic and raw.strip():
            esc = f"<em>{esc}</em>"

        plain_parts.append(raw)
        html_parts.append(esc)
        n_vis = len(raw.strip())
        if n_vis:
            sizes.extend([sz] * n_vis)
            total_chars += n_vis
            if is_bold:
                bold_chars += n_vis
        prev_x1 = x1
        prev_end_ws = raw[-1].isspace()

    plain = re.sub(r"\s+", " ", "".join(plain_parts)).strip()
    html_ln = "".join(html_parts).strip()
    html_ln = html_ln.replace("</strong><strong>", "").replace("</em><em>", "")
    html_ln = re.sub(r"\s+", " ", html_ln).strip()
    avg_sz = (sum(sizes) / len(sizes)) if sizes else 12.0
    all_bold = total_chars > 0 and (bold_chars / total_chars) >= 0.85
    return plain, html_ln, avg_sz, all_bold


def _detectar_body_size(doc: pymupdf.Document) -> float:
    cnt: Counter[float] = Counter()
    for pno in range(2, min(len(doc), 15)):
        d = doc[pno].get_text("dict")
        for b in d.get("blocks", []):
            if b.get("type") != 0:
                continue
            for ln in b.get("lines", []):
                for sp in ln.get("spans", []):
                    t = sp.get("text", "").strip()
                    if t:
                        cnt[round(float(sp.get("size", 12.0)), 1)] += len(t)
    return cnt.most_common(1)[0][0] if cnt else 12.0


def _render_tabela_html(tbl) -> str:
    rows = tbl.extract() or []
    clean_rows = []
    for r in rows:
        cells = [re.sub(r"\s+", " ", limpar_bidi(c or "")).strip() for c in r]
        if any(cells):
            clean_rows.append(cells)
    if len(clean_rows) < 2:
        return ""
    # Remove colunas totalmente vazias
    ncols = max(len(r) for r in clean_rows)
    keep_cols = [
        ci for ci in range(ncols)
        if any(ci < len(r) and r[ci] for r in clean_rows)
    ]
    if len(keep_cols) < 2:
        return ""
    out = ['<table class="teo-tabela">']
    for ri, r in enumerate(clean_rows):
        tag = "th" if ri == 0 else "td"
        tds = "".join(f"<{tag}>{html.escape(r[ci] if ci < len(r) else '')}</{tag}>" for ci in keep_cols)
        if ri == 0:
            out.append(f"<thead><tr>{tds}</tr></thead><tbody>")
        else:
            out.append(f"<tr>{tds}</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def extrair_teoria_simplificada(pdf_path: str) -> tuple[str, int]:
    """Extrai teoria com dict/spans, tabelas nativas, caixas, separacao lei/comentario e filtro de questoes."""
    doc = pymupdf.open(pdf_path)
    pags_html: list[str] = []
    cab = ""
    if len(doc) >= 4:
        lns = [x.strip() for x in limpar_bidi(doc[3].get_text()).splitlines() if x.strip()]
        if lns:
            cab = lns[0][:40]

    body_sz = _detectar_body_size(doc)
    seen_blocos: set[str] = set()
    parar = False

    for pno in range(len(doc)):
        if pno in (0, 1) or parar:
            continue
        page = doc[pno]
        if _eh_pagina_sumario(page.get_text(), pno):
            continue

        h_pag = page.rect.height
        w_pag = page.rect.width

        # Tabelas nativas
        tabelas_bboxes: list[tuple[float, float, float, float]] = []
        itens_pag: list[tuple[float, float, str, object]] = []
        try:
            tabs = page.find_tables()
            for t in tabs.tables:
                t_html = _render_tabela_html(t)
                if t_html:
                    tabelas_bboxes.append(t.bbox)
                    itens_pag.append((t.bbox[1], t.bbox[0], "table", t_html))
        except Exception:
            pass

        # Caixas/quadros desenhados (nao-tabela)
        box_bboxes: list[tuple[float, float, float, float]] = []
        try:
            for dr in page.get_drawings():
                r = dr.get("rect")
                if not r:
                    continue
                bw, bh = r.width, r.height
                if 180 <= bw <= w_pag * 0.96 and 28 <= bh <= h_pag * 0.72:
                    cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
                    if not any(_dentro_bbox(cx, cy, tb) for tb in tabelas_bboxes):
                        box_bboxes.append((r.x0, r.y0, r.x1, r.y1))
        except Exception:
            pass

        d = page.get_text("dict")
        for b in d.get("blocks", []):
            if b.get("type") != 0:
                continue
            bx0, by0, bx1, by1 = b["bbox"]
            if by0 < h_pag * 0.04 or by0 > h_pag * 0.94:
                continue
            cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
            if any(_dentro_bbox(cx, cy, tb) for tb in tabelas_bboxes):
                continue
            itens_pag.append((by0, bx0, "block", b))

        itens_pag.sort(key=lambda it: (it[0], it[1]))
        parags: list[str] = []
        buf_plain = ""
        buf_html = ""
        tipo_buf = "p"
        skip_q = False

        def flush_buf():
            nonlocal buf_plain, buf_html, tipo_buf
            if not buf_plain:
                return
            chave_dedup = norm(buf_plain)
            if len(chave_dedup) > 45:
                if chave_dedup in seen_blocos:
                    buf_plain = ""
                    buf_html = ""
                    tipo_buf = "p"
                    return
                seen_blocos.add(chave_dedup)

            if tipo_buf == "lei":
                parags.append(f'<div class="teo-lei">{html.escape(buf_plain)}</div>')
            elif tipo_buf == "dest":
                parags.append(f'<div class="teo-destaque">{buf_html}</div>')
            else:
                parags.append(_formatar_incisos(buf_html, buf_plain))
            buf_plain = ""
            buf_html = ""
            tipo_buf = "p"

        for _, _, kind, payload in itens_pag:
            if parar:
                break
            if kind == "table":
                flush_buf()
                skip_q = False
                parags.append(str(payload))
                continue

            b = payload
            bx0, by0, bx1, by1 = b["bbox"]
            cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
            em_caixa = any(_dentro_bbox(cx, cy, bb) for bb in box_bboxes)

            linhas_b = []
            for ln in b.get("lines", []):
                pl, hl, sz, all_b = _extrair_linha_dict(ln)
                if _eh_ruido_linha(pl, cab):
                    continue
                linhas_b.append((pl, hl, sz, all_b))
            if not linhas_b:
                continue

            # Se estavamos em modo lei e este novo bloco PDF nao continua artigo/inciso, fecha lei
            if tipo_buf == "lei" and not RE_LEI_CONT.match(linhas_b[0][0]):
                flush_buf()

            for pl, hl, sz, all_b in linhas_b:
                if pno >= 3 and RE_FIM_TEORIA.match(pl):
                    parar = True
                    break

                # Filtro de questoes de fixacao no meio da teoria
                if RE_Q_NO_MEIO.match(pl):
                    flush_buf()
                    skip_q = True
                    continue
                if skip_q:
                    if RE_GABARITO.match(pl):
                        skip_q = False
                    elif RE_TITULO_ESTRUTURA.match(pl) or RE_LEI_LINHA.match(pl) or sz >= body_sz + 1.5:
                        skip_q = False
                    else:
                        continue

                # Titulo real: estrutura ou tamanho maior ou negrito curto nao-falso
                eh_titulo = False
                if RE_TITULO_ESTRUTURA.match(pl):
                    eh_titulo = True
                elif sz >= body_sz + 1.4 and 4 < len(pl) <= 120 and not RE_FALSO_TITULO.match(pl):
                    eh_titulo = True
                elif (
                    all_b
                    and 4 < len(pl) <= 90
                    and not pl.endswith((",", ";", ".", ":"))
                    and not RE_FALSO_TITULO.match(pl)
                    and not RE_LEI_LINHA.match(pl)
                    and not RE_DESTAQUE_LINHA.match(pl)
                ):
                    eh_titulo = True

                if eh_titulo:
                    flush_buf()
                    chave_t = norm(pl)
                    if len(chave_t) > 15 and chave_t in seen_blocos:
                        continue
                    if len(chave_t) > 15:
                        seen_blocos.add(chave_t)
                    eh_h2 = bool(RE_TITULO_ESTRUTURA.match(pl)) or sz >= body_sz + 3.0 or (len(pl) >= 8 and pl == pl.upper() and any(c.isalpha() for c in pl))
                    tag_h = "h2" if eh_h2 else "h3"
                    parags.append(f"<{tag_h}>{html.escape(pl)}</{tag_h}>")
                    continue

                if RE_LEI_LINHA.match(pl):
                    flush_buf()
                    tipo_buf = "lei"
                    buf_plain = pl
                    buf_html = hl
                    continue
                if RE_DESTAQUE_LINHA.match(pl) or (em_caixa and tipo_buf != "dest" and not buf_plain):
                    flush_buf()
                    tipo_buf = "dest"
                    buf_plain = pl
                    buf_html = hl
                    continue

                if buf_plain.endswith("-") and len(buf_plain) > 2 and buf_plain[-2].isalpha():
                    buf_plain = buf_plain[:-1] + pl
                    buf_html = buf_html[:-1] + hl if buf_html.endswith("-") else (buf_html + hl)
                else:
                    buf_plain = (buf_plain + " " + pl).strip() if buf_plain else pl
                    buf_html = (buf_html + " " + hl).strip() if buf_html else hl

            if buf_plain and buf_plain.endswith((".", "!", "?", ":")):
                flush_buf()

        flush_buf()
        for frag in parags:
            if (
                pags_html
                and pags_html[-1].startswith("<p>")
                and pags_html[-1].endswith("</p>")
                and frag.startswith("<p>")
                and frag.endswith("</p>")
            ):
                ant_txt = re.sub(r"<[^>]+>", "", pags_html[-1]).strip()
                nov_txt = re.sub(r"<[^>]+>", "", frag).strip()
                if ant_txt and nov_txt and not ant_txt.endswith((".", "!", "?", ":")) and nov_txt[0].islower():
                    pags_html[-1] = pags_html[-1][:-4] + " " + frag[3:]
                    continue
            pags_html.append(frag)
    return "\n".join(pags_html), len(doc)


def _classificar_banca(origem: str, enunciado: str = "") -> str:
    """Classifica a banca normalizada a partir da origem ou inicio do enunciado."""
    alvo = f"{origem or ''} {(enunciado or '')[:140]}".upper()
    if re.search(r"\b(?:CEBRASPE|CESPE)\b", alvo):
        return "CEBRASPE"
    if re.search(r"\bFGV\b", alvo):
        return "FGV"
    if re.search(r"\bVUNESP\b", alvo):
        return "VUNESP"
    if re.search(r"\bFCC\b", alvo):
        return "FCC"
    if re.search(r"\bIN[ÉE]DITA\b", alvo):
        return "INEDITA"
    return "OUTRAS"


def _classificar_formato(alternativas: dict, gabarito: str) -> str:
    """Identifica se a questao e Certo/Errado ('ce') ou multipla escolha ('mc4'/'mc5')."""
    if isinstance(alternativas, dict) and len(alternativas) >= 4:
        return "mc5" if "E" in alternativas else "mc4"
    g = (gabarito or "").strip().upper()
    if g in ("C", "E", "CERTO", "ERRADO"):
        return "ce"
    return "mc5"


def _extrair_origem_balanceada(resto: str) -> tuple[str, str]:
    """Extrai origem entre parenteses balanceados ou prefixo 'Prova: ...'."""
    if resto.startswith("("):
        depth = 0
        for idx, ch in enumerate(resto):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    origem = resto[1:idx].strip()
                    apos = re.sub(r"^\s*[-–.]?\s*", "", resto[idx + 1:]).strip()
                    return origem, apos
    m_pr = re.match(r"^Prova\s*:\s*(.+)$", resto, re.I)
    if m_pr:
        return m_pr.group(1).strip(), ""
    m_bn = re.match(r"^([A-Z]{2,12}(?:\s*[-–/]\s*[^.]{2,60}?))\s*[-–.]\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ].*)$", resto)
    if m_bn and len(m_bn.group(1)) <= 80:
        return m_bn.group(1).strip(), m_bn.group(2).strip()
    return "", resto


def _normalizar_gab(raw_g: str) -> str:
    w = (raw_g or "").strip().lower()
    if w.startswith(("cert", "corret")):
        return "C"
    if w.startswith(("errad", "incorret")):
        return "E"
    return w.upper() if w in ("a", "b", "c", "d", "e") else ""


def _inferir_gabarito_comentario(com: str) -> str:
    if not com:
        return ""
    # 1) Prioridade máxima: último "Gabarito: ..." explícito no comentário
    expl = re.findall(
        r"gabarito\s*[:–-]?\s*(?:é\s*)?(?:a\s+)?(?:(?:letra|alternativa|item|quest[ãa]o|assertiva|afirmativa)\s+)*(certo|corret[ao]|errad[ao]|incorret[ao]|[A-E])\b",
        com,
        re.I,
    )
    if expl:
        g = _normalizar_gab(expl[-1])
        if g:
            return g
    m = re.search(
        r"(?:alternativa\s+([A-E])\s+(?:está\s+correta|é\s+o\s+gabarito)|"
        r"\ba\s+alternativa\s+([A-E])\s+é\s+o\s+gabarito)",
        com,
        re.I,
    )
    if m:
        return (m.group(1) or m.group(2)).upper()
    m_ce = re.findall(
        r"(?:(?:a\s+)?(?:assertiva|quest[ãa]o|afirmativa)\s+(?:está\s+|é\s+)?(correta|errada|incorreta|certa)|"
        r"o\s+item\s+(?:está\s+|é\s+)?(certo|correto|errado|incorreto))",
        com,
        re.I,
    )
    if m_ce:
        last = m_ce[-1]
        return _normalizar_gab(last[0] or last[1])
    return ""


def _extrair_origem_sem_paren(texto: str) -> tuple[str, str]:
    m = re.match(
        r"^((?:CEBRASPE|CESPE|FGV|FCC|VUNESP|IBFC|AOCP)\s*[/–-]\s*[^/\n]{2,55}\s*[/–-]\s*(?:19|20)\d{2})\s+(.+)$",
        texto.strip(),
        re.I | re.S,
    )
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return "", texto


def _extrair_gabarito_final(doc: pymupdf.Document, start_pno: int) -> dict[int, str]:
    """Extrai tabela de gabarito ao final da apostila (fallback)."""
    gabs: dict[int, str] = {}
    in_gab = False
    for pno in range(start_pno, len(doc)):
        lns = limpar_linhas_pagina(doc[pno].get_text(), "")
        for ln in lns:
            if re.match(r"^GABARITO\b", ln.strip(), re.I):
                in_gab = True
                continue
            if not in_gab:
                continue
            for m in re.finditer(r"\b0*(\d{1,3})[.)\s-]+(Certo|Errado|[A-E])\b", ln, re.I):
                num = int(m.group(1))
                val = m.group(2).upper()
                if val.startswith("CERTO"):
                    val = "C"
                elif val.startswith("ERRADO"):
                    val = "E"
                gabs.setdefault(num, val)
    return gabs


def extrair_questoes_comentadas(pdf_path: str) -> list[dict]:
    doc = pymupdf.open(pdf_path)
    ini_pag = None
    fim_pag = len(doc)

    for pno in range(2, len(doc)):
        raw_txt = doc[pno].get_text()
        if _eh_pagina_sumario(raw_txt, pno):
            continue
        txt = limpar_bidi(raw_txt)
        low = txt.lower()
        if ini_pag is None and re.search(
            r"(?:quest[õo]es\s*comentadas|quest[õo]es\s+de\s+concurso|exerc[íi]cios\s*comentados|bateria\s+de\s+quest[õo]es)",
            low,
        ):
            ini_pag = pno
        elif ini_pag is not None and re.search(r"lista\s+de\s+quest[õo]es", low) and "gabarito:" not in low:
            fim_pag = pno
            break

    if ini_pag is None:
        return []

    linhas_all: list[str] = []
    for pno in range(ini_pag, fim_pag):
        pg = doc[pno]
        r = pg.rect
        txt_clip = pg.get_text("text", clip=pymupdf.Rect(0, 56, r.width, max(60, r.height - 66)))
        linhas_all.extend(limpar_linhas_pagina(txt_clip, ""))

    gab_final = _extrair_gabarito_final(doc, fim_pag)

    questoes: list[dict] = []
    q_cur: dict | None = None
    modo = "enun"  # enun | alts | com
    alt_atual = ""
    aguardando_inicio = False
    num_pendente = 0

    def fechar_q():
        nonlocal q_cur, alt_atual
        if q_cur and q_cur["enunciado"]:
            if not q_cur["gabarito"]:
                q_cur["gabarito"] = _inferir_gabarito_comentario(q_cur["comentario"])
            if not q_cur["gabarito"]:
                q_cur["gabarito"] = gab_final.get(q_cur["numero"], "")
            if q_cur["gabarito"]:
                q_cur["enunciado"] = re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", q_cur["enunciado"])).strip()
                if not q_cur.get("origem"):
                    if q_cur["enunciado"].startswith("(") or RE_Q_ORIGEM_LINHA.match(q_cur["enunciado"]):
                        orig2, rest2 = _extrair_origem_balanceada(q_cur["enunciado"])
                        if orig2 and rest2:
                            q_cur["origem"], q_cur["enunciado"] = orig2, rest2
                    if not q_cur.get("origem"):
                        orig3, rest3 = _extrair_origem_sem_paren(q_cur["enunciado"])
                        if orig3 and rest3:
                            q_cur["origem"], q_cur["enunciado"] = orig3, rest3
                # Remove "Gabarito: ..." residual no final do comentário e preserva quebras \n\n
                com_limpo = re.sub(r"\s*\(?Gabarito\s*[:–-]?[^.\n]{0,45}\.?\)?\s*$", "", q_cur["comentario"], flags=re.I)
                q_cur["comentario"] = re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", com_limpo)).strip()
                for k in list(q_cur["alternativas"].keys()):
                    q_cur["alternativas"][k] = re.sub(r"\s+", " ", q_cur["alternativas"][k]).strip()
                q_cur["banca"] = _classificar_banca(q_cur.get("origem", ""), q_cur["enunciado"])
                q_cur["formato"] = _classificar_formato(q_cur["alternativas"], q_cur["gabarito"])
                questoes.append(q_cur)
        q_cur = None
        alt_atual = ""

    for ln in linhas_all:
        if aguardando_inicio:
            aguardando_inicio = False
            ok_solo = bool(RE_Q_ORIGEM_LINHA.match(ln)) if (q_cur is not None and modo == "com") else (bool(RE_Q_ORIGEM_LINHA.match(ln)) or (ln[0].isupper() and len(ln) > 12))
            if ok_solo:
                fechar_q()
                origem, resto = _extrair_origem_balanceada(ln)
                q_cur = {
                    "numero": num_pendente,
                    "origem": origem,
                    "enunciado": resto,
                    "alternativas": {},
                    "gabarito": "",
                    "comentario": "",
                }
                modo = "enun"
                alt_atual = ""
                continue

        m_solo = RE_Q_NUM_SOLO.match(ln)
        if m_solo:
            num_pendente = int(m_solo.group(1))
            aguardando_inicio = True
            continue

        m_q = RE_Q_INICIO.match(ln)
        resto_q = m_q.group(2).strip() if m_q else ""
        eh_inicio_q = bool(m_q) and (
            q_cur is None
            or bool(RE_Q_ORIGEM_LINHA.match(resto_q))
            or ln.lower().startswith("quest")
        ) and int(m_q.group(1)) <= 200
        if eh_inicio_q:
            fechar_q()
            num = int(m_q.group(1))
            origem, resto = _extrair_origem_balanceada(resto_q)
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
            q_cur["gabarito"] = _normalizar_gab(m_gab.group(1))
            fechar_q()
            continue

        m_com = RE_COMENTARIO.match(ln)
        if m_com:
            modo = "com"
            if m_com.group(1).strip():
                q_cur["comentario"] += ("\n\n" if q_cur["comentario"] else "") + m_com.group(1).strip()
            continue

        if modo != "com":
            m_alt_solo = RE_ALT_SOLO.match(ln)
            if m_alt_solo:
                modo = "alts"
                alt_atual = (m_alt_solo.group(1) or m_alt_solo.group(2)).upper()
                q_cur["alternativas"].setdefault(alt_atual, "")
                continue
            m_alt = RE_ALT_A.match(ln)
            if m_alt:
                letra = (m_alt.group(1) or m_alt.group(2)).upper()
                prox_esp = "ABCDE"[len(q_cur["alternativas"])] if len(q_cur["alternativas"]) < 5 else ""
                if letra == "A" or letra == prox_esp or modo == "alts":
                    modo = "alts"
                    alt_atual = letra
                    q_cur["alternativas"][alt_atual] = m_alt.group(3).strip()
                    continue
            # Alternativa estilo CONT sem parêntese/ponto ("A registrar, estimar...")
            m_cont = RE_ALT_CONT.match(ln)
            if m_cont and q_cur["enunciado"]:
                letra = m_cont.group(1)
                prox_esp = "ABCDE"[len(q_cur["alternativas"])] if len(q_cur["alternativas"]) < 5 else ""
                if (letra == "A" and not q_cur["alternativas"]) or (modo == "alts" and letra == prox_esp):
                    modo = "alts"
                    alt_atual = letra
                    q_cur["alternativas"][alt_atual] = m_cont.group(2).strip()
                    continue

        if modo == "enun":
            if not q_cur["enunciado"] and q_cur["origem"] and not ln.startswith("("):
                q_cur["enunciado"] = ln
            else:
                sep = "\n\n" if (q_cur["enunciado"].endswith((".", "!", "?", ":")) and re.match(r"^(?:Julgue|Considerando|Com base|Acerca|A respeito|Com relação|No que|Assinale|Texto\s|I\s*[-–.])", ln)) else " "
                q_cur["enunciado"] += sep + ln
        elif modo == "alts" and alt_atual:
            q_cur["alternativas"][alt_atual] += " " + ln
        elif modo == "com":
            if q_cur["comentario"].endswith((".", "!", "?", ":")) and (
                re.match(r"^(?:\([a-e]\)|[a-e]\)|Alternativa|Letra|Op[çc][ãa]o|Art\.|§|I\s*[-–]|Portanto|Logo,|Dessa forma|Assim,|Conclus[ãa]o|S[úu]mula)", ln, re.I)
                or len(q_cur["comentario"].split("\n\n")[-1]) >= 340
            ):
                q_cur["comentario"] += "\n\n" + ln
            else:
                q_cur["comentario"] += (" " if q_cur["comentario"] else "") + ln

    fechar_q()
    por_num: dict[int, dict] = {}
    for q in questoes:
        n = q["numero"]
        if n not in por_num or (len(q["enunciado"]) + len(q["comentario"])) > (len(por_num[n]["enunciado"]) + len(por_num[n]["comentario"])):
            por_num[n] = q
    return [por_num[n] for n in sorted(por_num)]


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
        info = {
            "aula": aula_id,
            "titulo_mapa": titulo_raw,
            "assunto_taxonomia": assunto,
            "teoria_chars": 0,
            "fonte_teoria": "",
            "questoes": 0,
        }

        teoria_pdf = por_aula[aula_id].get("simplificada") or por_aula[aula_id].get("apostila")
        if teoria_pdf:
            fonte = "simplificada" if "simplificada" in por_aula[aula_id] else "apostila"
            html_txt, npags = extrair_teoria_simplificada(teoria_pdf)
            if len(html_txt) < 1500 and fonte == "simplificada" and "apostila" in por_aula[aula_id]:
                html_fb, npags_fb = extrair_teoria_simplificada(por_aula[aula_id]["apostila"])
                if len(html_fb) > len(html_txt):
                    html_txt, npags = html_fb, npags_fb
                    fonte = "apostila (fallback)"
            info["fonte_teoria"] = fonte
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
    n_apos = sum(1 for a in auditoria["aulas"] if a["fonte_teoria"].startswith("apostila"))
    print(f"[{disc}] Aulas: {len(auditoria['aulas'])} | Teorias: {len(teorias)} (simplificada: {n_simp}, apostila: {n_apos}) | Questoes comentadas: {len(questoes_all)}")


if __name__ == "__main__":
    main()
