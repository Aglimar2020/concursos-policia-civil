#!/usr/bin/env python3
"""Extrator White-Label v2 (Modo Full) orientado pelo catalogo_pcma_pcto26.json.

Melhorias implementadas após auditoria Swarm:
  - Teoria:
    * Extração de tabelas reais via page.find_tables() -> <table class="teo-tabela"> (exclui bboxes do texto)
    * Smart Title Case preservando siglas (STF, STJ, TCP/IP, DRE, LGPD...) e algarismos romanos (I..LXXIII)
    * HTML plano compatível 100% com #teoria-modal (sem wrapper .mf-secao):
      <h2>, <h3>, <p>, <ul>, <table class="teo-tabela">, .teo-lei, .teo-jur, .teo-destaque, .teo-aposta
    * Parágrafos limitados a ~380 chars + restauração de listas (•, ▪, ➢, a), I -)
    * Bloqueio de Questionário de Revisão, boilerplate e OCR corrompido
  - Questões CEBRASPE:
    * Recorte físico de margens + filtro White-Label ampliado (zero Prof./Aula/Equipe)
    * Preservação de \n\n em enunciados e comentários
    * Quarentena automática de questões que exigem figura ausente, leis revogadas (8.666/93, 4.898/65) ou MC sem alternativas

Uso:
  py -3 -X utf8 scripts/extrair_modo_full.py --disciplina INF
  py -3 -X utf8 scripts/extrair_modo_full.py --todas
"""
import argparse
import html as html_lib
import json
import os
import re
import sys

import pymupdf

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import extrair_materiais as em  # noqa: E402

CAT_PATH = os.path.join(RAIZ, "dados", "catalogo", "catalogo_pcma_pcto26.json")
SAIDA_DIR = os.path.join(RAIZ, "dados", "modo_full")

# Padrões proibidos (white-label total)
RE_LIXO_LINHA = re.compile(
    r"(?:estrategia\s*concursos|estrategiaconcursos|t\.me/|kakashi|passo\s+estrat[eé]gico|"
    r"bizu\s+estrat[eé]gico|prof(?:s|a)?\.?\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]|pc-?ma\b|maranh[aã]o|"
    r"==\s*\d+\s*==|www\.[a-z0-9.-]+|https?://t\.me|@\w+concursos|"
    r"fa+la+\s*,?\s*galera|ol[aá],?\s+prezado\s+aluno|equipe\s+do\s+passo|equipe\s+inform[aá]tica|"
    r"todos\s+os\s+direitos\s+reservados|p[aá]gina\s+\d+\s+de\s+\d+|"
    r"a\s+ideia\s+desta\s+se[çc][ãa]o\s+[ée]\s+apresentar|chegamos\s+ao\s+fim\s+da\s+nossa\s+aula|"
    r"vamos\s+treinar\s+com\s+quest[õo]es|acabou\s+a\s+aula|merecem\s+destaque$|"
    r"aula\s+\d+\s*[-–]\s*prof)",
    re.I,
)

RE_INICIO_ROTEIRO = re.compile(
    r"r\s*o\s*t\s*e\s*i\s*r\s*o\s+de\s+r\s*e\s*v\s*i\s*s\s*[aã]\s*o|"
    r"p\s*o\s*n\s*t\s*o\s*s\s+do\s+a\s*s\s*s\s*u\s*n\s*t\s*o\s+que\s+merecem\s+destaque",
    re.I,
)
RE_APOSTA = re.compile(r"a\s*p\s*o\s*s\s*t\s*a\s+e\s*s\s*t\s*r\s*a\s*t\s*[eé]\s*g\s*i\s*c\s*a", re.I)
RE_FIM_TEORIA = re.compile(
    r"q\s*u\s*e\s*s\s*t\s*[oõ]\s*e\s*s\s+e\s*s\s*t\s*r\s*a\s*t\s*[eé]\s*g\s*i\s*c\s*a\s*s|"
    r"q\s*u\s*e\s*s\s*t\s*i\s*o\s*n\s*[aá]\s*r\s*i\s*o\s+de\s+r\s*e\s*v\s*i\s*s\s*[aã]\s*o|"
    r"quest[oõ]es\s+comentadas|lista\s+de\s+quest[oõ]es|bateria\s+de\s+quest[oõ]es",
    re.I,
)

RE_FIGURA_AUSENTE = re.compile(
    r"(?:figura\s+(?:a\s+seguir|abaixo|acima|mostrada|apresentada)|"
    r"imagem\s+(?:a\s+seguir|abaixo|acima|mostrada)|"
    r"tela\s+(?:a\s+seguir|abaixo|acima|mostrada)|"
    r"barra\s+de\s+endere[çc]os\s+da\s+figura|"
    r"planilha\s+(?:a\s+seguir|abaixo|acima|mostrada)|"
    r"gr[áa]fico\s+(?:a\s+seguir|abaixo|acima)|"
    r"ilustra[çc][ãa]o\s+(?:a\s+seguir|abaixo|acima))",
    re.I,
)
RE_LEI_REVOGADA = re.compile(
    r"(?:lei\s+(?:n[.º°]*\s*)?8\.?666(?:/1993|/93)?\b|"
    r"lei\s+(?:n[.º°]*\s*)?4\.?898(?:/1965|/65)?\b)",
    re.I,
)

SIGLAS_PRESERVAR = {
    "STF", "STJ", "TSE", "TST", "CNJ", "MPU", "MPF", "DPU", "AGU", "TCU", "CGU", "PF", "PRF", "PC", "PM",
    "CF", "CP", "CPP", "CPC", "CTB", "CTN", "CC", "CLT", "ECA", "CDC", "LINDB", "LGPD", "LAI", "LONPC",
    "PAD", "IP", "TCO", "APF", "HC", "MS", "MI", "HD", "ADI", "ADC", "ADPF", "RE", "RESP", "RHC", "SV",
    "DRE", "DFC", "DVA", "DMPL", "BP", "PL", "AC", "ANC", "PNC", "CMV", "CPV", "CSP", "ICMS", "IPI", "ISS",
    "HTTP", "HTTPS", "TCP", "UDP", "DNS", "DHCP", "FTP", "SSH", "SMTP", "POP", "POP3", "IMAP", "SNMP",
    "HTML", "CSS", "XML", "JSON", "SQL", "VPN", "SSL", "TLS", "LAN", "MAN", "WAN", "PAN", "OSI", "ISO",
    "URL", "URI", "IPV4", "IPV6", "ICMP", "ARP", "RARP", "NAT", "CPU", "RAM", "ROM", "SSD", "HDD", "USB",
    "PDF", "DOC", "DOCX", "XLS", "XLSX", "ODS", "ODT", "CSV", "BIOS", "UEFI", "IA", "ML", "IOT", "VOIP",
    "PAF", "IML", "DNA", "RNA", "HIV", "ONU", "OEA", "DUDH", "CADH", "PIDCP", "PIDESC", "TO", "DF", "UF",
    "P2P", "L2", "L3", "TI", "SI", "SGBD", "DDOS", "DOS", "XSS", "CSRF", "RSA", "AES", "SHA", "MD5",
}
PREPOSICOES = {"de", "da", "do", "das", "dos", "e", "em", "no", "na", "nos", "nas", "para", "por", "com", "sem", "a", "o", "as", "os", "ao", "aos", "à", "às", "ou", "um", "uma"}
RE_ROMANO = re.compile(r"^[IVXLCDM]+$", re.I)


def formatar_titulo_pt(s: str) -> str:
    """Smart Title Case preservando siglas, algarismos romanos, Art./§ e preposições."""
    s = limpar_texto_wl(s)
    if not s:
        return ""
    if not s.isupper():
        return s
    palavras = s.split()
    out = []
    for i, w in enumerate(palavras):
        # Separa pontuação ao redor
        m = re.match(r"^([^A-Za-zÀ-ÿ0-9]*)([A-Za-zÀ-ÿ0-9/.-]+)([^A-Za-zÀ-ÿ0-9]*)$", w)
        if not m:
            out.append(w)
            continue
        pre, core, pos = m.group(1), m.group(2), m.group(3)
        up = core.upper()
        # Preserva compostos com barra/hífen (ex.: TCP/IP, MS-EXCEL)
        if "/" in core or "-" in core:
            sep = "/" if "/" in core else "-"
            parts = []
            for pt in core.split(sep):
                ptu = pt.upper()
                if ptu in SIGLAS_PRESERVAR or (len(ptu) <= 4 and RE_ROMANO.match(ptu) and ptu != "E"):
                    parts.append(ptu)
                else:
                    parts.append(pt.capitalize())
            out.append(pre + sep.join(parts) + pos)
            continue
        if up in SIGLAS_PRESERVAR:
            out.append(pre + up + pos)
        elif 1 <= len(up) <= 7 and RE_ROMANO.match(up) and up not in ("E", "A", "O", "EM", "DO", "DA", "DE") and (i > 0 or up in ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")):
            out.append(pre + up + pos)
        elif up in ("ART", "ART.", "INC", "INC.", "PAR"):
            out.append(pre + core.capitalize() + pos)
        elif i > 0 and core.lower() in PREPOSICOES:
            out.append(pre + core.lower() + pos)
        else:
            out.append(pre + core.capitalize() + pos)
    return " ".join(out)


def limpar_texto_wl(txt: str) -> str:
    """Remove marcas, cabeçalhos/professores residuais, URLs promocionais e códigos ==NNNN==."""
    if not txt:
        return ""
    txt = txt.replace("\u200b", "").replace("\ufeff", "")
    txt = re.sub(r"==\s*\d+\s*==", "", txt)
    txt = re.sub(r"https?://t\.me/\S+", "", txt, flags=re.I)
    txt = re.sub(r"www\.estrategiaconcursos\.com\.br\S*", "", txt, flags=re.I)
    txt = re.sub(r"\bEstrat[eé]gia\s+Concursos\b", "", txt, flags=re.I)
    txt = re.sub(r"\bPasso\s+Estrat[eé]gico\b", "Resumo Direcionado", txt, flags=re.I)
    txt = re.sub(r"\bBizu\s+Estrat[eé]gico\b", "Revisão de Reta Final", txt, flags=re.I)
    txt = re.sub(r"\bAposta\s+Estrat[eé]gica\b", "Aposta para Prova", txt, flags=re.I)
    # Remove cabeçalhos vazados de professor/aula no meio do texto
    txt = re.sub(r"(?:[A-ZÁÉÍÓÚ][a-zà-ÿ]+(?:\s+(?:da|de|do|dos|das|e|[A-ZÁÉÍÓÚ][a-zà-ÿ]+)){1,4},\s*)*Aula\s+\d+\s*[-–]\s*Prof(?:s|a)?\.?\s+[^\n.]{3,70}", "", txt)
    txt = re.sub(r"\b(?:Renato da Costa|Diego Carvalho|Herbert Almeida|Renan Araujo|Ricardo Torques|Equipe Inform[aá]tica e TI)\b[^.\n]{0,40}", "", txt, flags=re.I)
    txt = re.sub(r"^\s*(?:Pessoal|Galera|Fala,?\s+pessoal|Ol[aá],?\s+pessoal)[,!.\s]+", "", txt, flags=re.I)
    # Deshifenização segura
    txt = re.sub(r"([a-záéíóúâêôãõç])-\s+([a-záéíóúâêôãõç])", r"\1\2", txt)
    # Preserva \n\n mas limpa espaços duplos dentro de cada linha
    linhas = [re.sub(r"[ \t]{2,}", " ", l).strip() for l in txt.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(linhas)).strip()


def normalizar_titulo_espacado(s: str) -> str:
    return re.sub(r"\b([A-ZÁÉÍÓÚÂÊÔÃÕÇ])\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,})\b", r"\1\2", s)


def _eh_ruido_ocr(txt: str) -> bool:
    if len(txt) < 6:
        return False
    ruins = len(re.findall(r"[£¥¤¦¨¬¯±²³µ¶·¸¹º»¼½¾¿]|(?<=[a-z])\d(?=[a-z])", txt))
    return (ruins / max(1, len(txt))) > 0.06


def _quebrar_paragrafos_longos(txt: str, limite: int = 380) -> list[str]:
    """Divide parágrafos muito longos em blocos legíveis (<= ~380 chars) nas fronteiras de frase."""
    if len(txt) <= limite + 60:
        return [txt]
    frases = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ\"“(\d])", txt)
    blocos, buf = [], ""
    for fr in frases:
        if buf and len(buf) + len(fr) + 1 > limite:
            blocos.append(buf.strip())
            buf = fr
        else:
            buf = (buf + " " + fr).strip() if buf else fr
    if buf:
        blocos.append(buf.strip())
    return blocos or [txt]


def _render_tabela_html(tbl) -> str:
    rows = tbl.extract()
    if not rows or len(rows) < 2:
        return ""
    limpas = []
    for r in rows:
        cells = [limpar_texto_wl(re.sub(r"\s+", " ", (c or "")).strip()) for c in r]
        if any(cells):
            limpas.append(cells)
    if len(limpas) < 2:
        return ""
    ncol = max(len(r) for r in limpas)
    if ncol < 2 or ncol > 7:
        return ""
    # Rejeita tabelas de sumário/análise estatística
    hd_txt = " ".join(limpas[0]).lower()
    if "% de cobrança" in hd_txt or "sumário" in hd_txt:
        return ""
    thead = "<thead><tr>" + "".join(f"<th>{html_lib.escape(c)}</th>" for c in limpas[0]) + "</tr></thead>"
    tbody = "<tbody>" + "".join(
        "<tr>" + "".join(f"<td>{html_lib.escape(c)}</td>" for c in r) + "</tr>"
        for r in limpas[1:]
    ) + "</tbody>"
    return f'<div class="teo-tab-wrap"><table class="teo-tabela">{thead}{tbody}</table></div>'


def _classificar_bloco_html(txt: str, em_aposta: bool = False) -> list[str]:
    """Classifica semanticamente um bloco para o contrato do #teoria-modal (.teo-lei, .teo-jur, .teo-destaque, .teo-aposta, <ul>, <p>)."""
    if not txt or len(txt) < 4 or RE_LIXO_LINHA.search(txt) or _eh_ruido_ocr(txt):
        return []
    # Inline bullets colados (ex.: "• Item 1 • Item 2")
    if len(re.findall(r"[•▪▸►➢➔✓✔]", txt)) >= 2:
        partes = [limpar_texto_wl(p) for p in re.split(r"[•▪▸►➢➔✓✔]\s*", txt) if len(p.strip()) >= 3]
        if len(partes) >= 2:
            out = []
            if not re.match(r"^[•▪▸►➢➔✓✔]", txt.strip()):
                out.append(f"<p>{html_lib.escape(partes[0])}</p>")
                partes = partes[1:]
            out.append("<ul>" + "".join(f"<li>{html_lib.escape(p)}</li>" for p in partes) + "</ul>")
            return out

    # Lei Seca
    if re.match(r"^(?:Art\.?\s*\d+|§\s*\d+|Par[áa]grafo\s+[úu]nico|Caput\b)", txt, re.I):
        fmt = re.sub(r"\s+(?=(?:[IVXLCDM]{1,5}\s*[-–]|[a-z]\)|§\s*\d+|Par[áa]grafo\s+[úu]nico))", "\n", txt)
        body = "<br>".join(html_lib.escape(l.strip()) for l in fmt.split("\n") if l.strip())
        return [f'<div class="teo-lei">{body}</div>']

    # Jurisprudência
    if re.search(r"\b(?:S[úu]mula(?:\s+Vinculante)?\s+n?[º°.]?\s*\d+|STF|STJ|Informativo\s+\d+|Tema\s+\d+|Repercuss[ãa]o\s+Geral)\b", txt):
        return [f'<div class="teo-jur">{html_lib.escape(txt)}</div>']

    # Atenção / Dica / Cuidado
    if re.match(r"^(?:⚠️|💡|‼|ATEN[ÇC][ÃA]O|PRESTE\s+ATEN[ÇC][ÃA]O|IMPORTANTE|FIQUE\s+ATENTO|CUIDADO|DICA|OBS\.?:|GRAVE\s+ASSIM)", txt, re.I):
        return [f'<div class="teo-destaque">{html_lib.escape(txt)}</div>']

    # Aposta para Prova
    if em_aposta:
        return [f'<div class="teo-aposta">{html_lib.escape(txt)}</div>']

    return [f"<p>{html_lib.escape(b)}</p>" for b in _quebrar_paragrafos_longos(txt)]


def _extrair_paginas_estruturado(doc, start_pi: int, exigir_roteiro: bool, max_chars: int = 85000) -> str:
    """Extrator estruturado com find_tables() + get_text('dict') emitindo HTML plano para #teoria-modal."""
    em_conteudo = not exigir_roteiro
    em_aposta = False
    viu_questionario = False
    blocos_html: list[str] = []
    par_buf: list[str] = []
    lista_buf: list[str] = []
    chars_acum = 0

    def flush_par():
        nonlocal par_buf, chars_acum
        if not par_buf:
            return
        txt = limpar_texto_wl(" ".join(par_buf))
        par_buf = []
        for h in _classificar_bloco_html(txt, em_aposta=em_aposta):
            blocos_html.append(h)
            chars_acum += len(h)

    def flush_lista():
        nonlocal lista_buf, chars_acum
        if not lista_buf:
            return
        itens = "".join(f"<li>{html_lib.escape(x)}</li>" for x in lista_buf)
        h = f"<ul>{itens}</ul>"
        blocos_html.append(h)
        chars_acum += len(h)
        lista_buf = []

    for pi in range(start_pi, len(doc)):
        if chars_acum >= max_chars:
            break
        page = doc[pi]
        r = page.rect
        clip = pymupdf.Rect(0, 56, r.width, max(60, r.height - 66))
        txt_pag = page.get_text("text", clip=clip)
        if not txt_pag.strip():
            continue
        # Pula Sumário, Apresentação inicial e Análise Estatística
        if re.search(r"\bS\s*U\s*M\s*[ÁA]\s*R\s*I\s*O\b|\bAN[ÁA]LISE\s+ESTAT[ÍI]STICA\b", txt_pag, re.I):
            continue
        if len(re.findall(r"\.{5,}\s*\d+", txt_pag)) >= 2:
            continue
        if pi <= 3 and re.search(r"\bAPRESENTA[ÇC][ÃA]O\b|\bCRONOGRAMA\b", txt_pag, re.I) and not RE_INICIO_ROTEIRO.search(txt_pag):
            continue

        # 1) Detecta tabelas reais na página (se já em conteúdo)
        tab_bboxes = []
        tab_eventos = []
        try:
            tabs = page.find_tables(clip=clip)
            for tbl in (tabs.tables if tabs else []):
                ht = _render_tabela_html(tbl)
                if ht:
                    tab_bboxes.append(tbl.bbox)
                    tab_eventos.append((tbl.bbox[1], ht))
        except Exception:
            pass

        def dentro_tabela(y0, y1, x0, x1):
            cy = (y0 + y1) / 2
            cx = (x0 + x1) / 2
            for bx0, by0, bx1, by1 in tab_bboxes:
                if bx0 - 3 <= cx <= bx1 + 3 and by0 - 3 <= cy <= by1 + 3:
                    return True
            return False

        # 2) Extrai linhas com metadados de fonte via get_text("dict")
        pdict = page.get_text("dict", clip=clip)
        eventos = []  # (y0, tipo, payload)
        for ty, ht in tab_eventos:
            eventos.append((ty, "table", ht))

        for blk in pdict.get("blocks", []):
            if blk.get("type") != 0:
                continue
            bx0, by0, bx1, by1 = blk["bbox"]
            if dentro_tabela(by0, by1, bx0, bx1):
                continue
            for ln in blk.get("lines", []):
                lx0, ly0, lx1, ly1 = ln["bbox"]
                if dentro_tabela(ly0, ly1, lx0, lx1):
                    continue
                spans = ln.get("spans", [])
                txt = "".join(sp.get("text", "") for sp in spans).strip()
                if not txt:
                    continue
                max_sz = max((sp.get("size", 10.0) for sp in spans), default=10.0)
                bold = any(bool(sp.get("flags", 0) & 16) for sp in spans)
                eventos.append((ly0, "line", (txt, max_sz, bold)))

        eventos.sort(key=lambda e: e[0])

        for _, etipo, payload in eventos:
            if etipo == "table":
                if em_conteudo:
                    flush_par()
                    flush_lista()
                    blocos_html.append(payload)
                    chars_acum += len(payload)
                continue

            raw_line, sz, bold = payload
            line = normalizar_titulo_espacado(raw_line)
            if not line or re.match(r"^\d{1,3}$", line) or re.search(r"\.{5,}", line):
                continue

            if RE_FIM_TEORIA.search(line):
                viu_questionario = True
                flush_par()
                flush_lista()
                return "\n".join(blocos_html)

            if RE_INICIO_ROTEIRO.search(line):
                em_conteudo = True
                continue

            if not em_conteudo:
                # Só ativa fallback de tópico numerado se NÃO for pergunta (?) e NÃO tiver visto questionário
                if not viu_questionario and pi >= 2 and not line.endswith("?") and re.match(r"^(?:1\.|I\s*[-–])\s+[A-ZÁÉÍÓÚ]", line) and not RE_LIXO_LINHA.search(line):
                    em_conteudo = True
                else:
                    continue

            if RE_APOSTA.search(line):
                flush_par()
                flush_lista()
                em_aposta = True
                blocos_html.append('<h3 class="teo-sub">🎯 Aposta para Prova (Cebraspe)</h3>')
                continue

            if RE_LIXO_LINHA.search(line) or _eh_ruido_ocr(line):
                continue

            # Ignora questões comentadas vazadas no meio de apostila regular
            if re.match(r"^\d{1,3}[.)]\s*\((?:CEBRASPE|CESPE|FGV|FCC|VUNESP|IBFC|AOCP)", line, re.I):
                flush_par()
                flush_lista()
                return "\n".join(blocos_html)

            # Desfaz hifenização de fim de linha
            if par_buf and par_buf[-1].endswith("-") and len(par_buf[-1]) > 2 and line[0].islower():
                par_buf[-1] = par_buf[-1][:-1] + line
                continue

            eh_bullet = bool(re.match(r"^(?:[•▪▸►➢➔✓✔\-–\*]\s+|o\s+[A-ZÁÉÍÓÚ])", line))
            eh_heading = (
                not eh_bullet
                and not line.endswith((".", ";", ",", "?"))
                and 4 <= len(line) <= 82
                and (
                    (bold and sz >= 11.5)
                    or (line.isupper() and len(line.split()) >= 2 and len(line) <= 72)
                    or bool(re.match(r"^\d+(?:\.\d+)*\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]", line) and bold)
                )
            )
            if eh_heading:
                # Se for "ATENÇÃO!" isolado, junta com o próximo parágrafo como callout
                if re.match(r"^(?:ATEN[ÇC][ÃA]O|CUIDADO|IMPORTANTE|DICA|FIQUE\s+ATENTO|PRESTE\s+ATEN[ÇC][ÃA]O)[!:\s]*$", line, re.I):
                    flush_par()
                    flush_lista()
                    par_buf.append(line.rstrip(":") + ":")
                    continue
                flush_par()
                flush_lista()
                clean_h = formatar_titulo_pt(line)
                if clean_h and len(clean_h) >= 4 and not RE_LIXO_LINHA.search(clean_h):
                    blocos_html.append(f"<h3>{html_lib.escape(clean_h)}</h3>")
                    chars_acum += len(clean_h) + 10
                continue

            if eh_bullet:
                flush_par()
                it = limpar_texto_wl(re.sub(r"^(?:[•▪▸►➢➔✓✔\-–\*]\s+|o\s+)", "", line))
                if it and len(it) >= 3 and not RE_LIXO_LINHA.search(it):
                    lista_buf.append(it)
                continue

            flush_lista()
            par_buf.append(line)
            if re.search(r"[.!?:;]$", line) and len(" ".join(par_buf)) >= 180:
                flush_par()

    flush_par()
    flush_lista()
    return "\n".join(blocos_html)


def extrair_questoes_cebraspe(pdf_path, disc, subtema):
    """Extrai questões CEBRASPE limpas, aplicando quarentena de figuras ausentes, leis revogadas e MC quebradas."""
    qs = em.extrair_questoes_comentadas(pdf_path)
    cebraspe = []
    quarentena = {"figura": 0, "revogada": 0, "mc_quebrada": 0}
    for q in qs:
        banca = str(q.get("banca") or "").upper()
        if banca != "CEBRASPE":
            continue
        enun = limpar_texto_wl(q.get("enunciado") or "")
        com = limpar_texto_wl(q.get("comentario") or "")
        alts = q.get("alternativas") or {}
        if isinstance(alts, dict):
            alts = {k: limpar_texto_wl(v) for k, v in alts.items() if limpar_texto_wl(v)}
        if len(enun) < 20:
            continue
        if RE_FIGURA_AUSENTE.search(enun):
            quarentena["figura"] += 1
            continue
        if RE_LEI_REVOGADA.search(enun + " " + com):
            quarentena["revogada"] += 1
            continue
        fmt = q.get("formato") or "mc5"
        if fmt != "ce" and len(alts) < 4:
            quarentena["mc_quebrada"] += 1
            continue
        q["enunciado"] = enun
        q["comentario"] = com
        q["alternativas"] = alts
        cebraspe.append(q)
    return cebraspe, len(qs), quarentena


def processar_disciplina(disc, cat):
    itens_d = [x for x in cat if x["disciplina"] == disc]
    if not itens_d:
        return None

    teorias = {}
    passos = [x for x in itens_d if x["familia"] == "revisao_direcionada" and x["pdf_teoria_principal"]]
    for item in passos:
        sub = item["subtema_oi"] or item["subtema_del"] or item["titulo_aula"]
        doc = pymupdf.open(item["pdf_teoria_principal"])
        html_txt = _extrair_paginas_estruturado(doc, start_pi=1, exigir_roteiro=True)
        if len(html_txt) < 120:
            continue
        slot = teorias.setdefault(sub, {"disciplina": disc, "assunto": sub, "partes": [], "origem_count": 0})
        tit_limpo = formatar_titulo_pt(re.sub(r"^\d+(?:\.\d+)*\s+", "", item["titulo_aula"]))
        slot["partes"].append(f"<h2>{html_lib.escape(tit_limpo)}</h2>\n{html_txt}")
        slot["origem_count"] += 1

    # Fallback para disciplinas sem Passo (CRIM, ML)
    if not passos:
        cursos_teo = [x for x in itens_d if x["familia"] == "curso_regular" and x["pdf_teoria_principal"]]
        for item in cursos_teo:
            sub = item["subtema_del"] or item["subtema_oi"] or item["titulo_aula"]
            doc = pymupdf.open(item["pdf_teoria_principal"])
            html_txt = _extrair_paginas_estruturado(doc, start_pi=1, exigir_roteiro=False, max_chars=55000)
            if len(html_txt) < 120:
                continue
            slot = teorias.setdefault(sub, {"disciplina": disc, "assunto": sub, "partes": [], "origem_count": 0})
            tit_limpo = formatar_titulo_pt(item["titulo_aula"])
            slot["partes"].append(f"<h2>{html_lib.escape(tit_limpo)}</h2>\n{html_txt}")
            slot["origem_count"] += 1

    # Bizu de Reta Final
    bizus = [x for x in itens_d if x["familia"] == "bizu_reta_final" and x["pdf_teoria_principal"]]
    for item in bizus:
        doc = pymupdf.open(item["pdf_teoria_principal"])
        html_b = _extrair_paginas_estruturado(doc, start_pi=2, exigir_roteiro=False, max_chars=60000)
        if len(html_b) >= 200:
            teorias["Revisão de Reta Final (Bizu)"] = {
                "disciplina": disc, "assunto": "Revisão de Reta Final (Bizu)",
                "partes": [f"<h2>Revisão de Reta Final · {disc}</h2>\n{html_b}"], "origem_count": 1,
            }

    for sub, slot in teorias.items():
        slot["html"] = "\n".join(slot.pop("partes"))
        slot["chars"] = len(slot["html"])

    questoes = []
    vistas = set()
    total_bruto = 0
    quar_tot = {"figura": 0, "revogada": 0, "mc_quebrada": 0}
    cursos = [x for x in itens_d if x["familia"] == "curso_regular" and x["pdf_questoes"]]
    for item in cursos:
        sub = item["subtema_oi"] or item["subtema_del"] or item["titulo_aula"]
        qs_ceb, n_tot, q_quar = extrair_questoes_cebraspe(item["pdf_questoes"], disc, sub)
        total_bruto += n_tot
        for k in quar_tot:
            quar_tot[k] += q_quar[k]
        for q in qs_ceb:
            chave = re.sub(r"\W+", "", q["enunciado"].lower())[:90]
            if chave in vistas:
                continue
            vistas.add(chave)
            q["disciplina"] = disc
            q["assunto"] = sub
            questoes.append(q)

    t_path = os.path.join(SAIDA_DIR, f"{disc}_teoria.json")
    q_path = os.path.join(SAIDA_DIR, f"{disc}_questoes.json")
    json.dump(list(teorias.values()), open(t_path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    json.dump(questoes, open(q_path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)

    ce_c = sum(1 for x in questoes if x.get("formato") == "ce" and x.get("gabarito") == "C")
    ce_e = sum(1 for x in questoes if x.get("formato") == "ce" and x.get("gabarito") == "E")
    mc_n = sum(1 for x in questoes if x.get("formato") != "ce")
    tabs_n = sum(x["html"].count("teo-tabela") for x in teorias.values())
    res = {
        "disc": disc, "subtemas": len(teorias),
        "teoria_kb": round(os.path.getsize(t_path) / 1024, 1), "tabelas": tabs_n,
        "questoes_ceb": len(questoes), "ce_c": ce_c, "ce_e": ce_e, "mc": mc_n,
        "questoes_kb": round(os.path.getsize(q_path) / 1024, 1), "quarentena": quar_tot,
    }
    print(f"[{disc:4s}] Teoria: {res['subtemas']:2d} sub ({res['teoria_kb']:5.1f} kB, {tabs_n:2d} tabs) | Q CEB: {len(questoes):4d} (C={ce_c:3d}/E={ce_e:3d}/MC={mc_n:3d}) | quar={quar_tot}", flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--disciplina", help="Código da disciplina (ex.: INF)")
    ap.add_argument("--todas", action="store_true", help="Extrai todas as 13 disciplinas")
    args = ap.parse_args()
    os.makedirs(SAIDA_DIR, exist_ok=True)
    cat = json.load(open(CAT_PATH, encoding="utf-8"))["itens"]
    discs = ["INF", "LP", "RLM", "DP", "LPE", "DPP", "DA", "DC", "CONT", "EST", "DH", "ML", "CRIM"] if args.todas else ([args.disciplina.upper()] if args.disciplina else [])
    resumo = []
    for d in discs:
        r = processar_disciplina(d, cat)
        if r:
            resumo.append(r)
    if len(resumo) > 1:
        json.dump(resumo, open(os.path.join(SAIDA_DIR, "resumo_extracao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        tot_t = sum(x["subtemas"] for x in resumo)
        tot_q = sum(x["questoes_ceb"] for x in resumo)
        tot_c = sum(x["ce_c"] for x in resumo)
        tot_e = sum(x["ce_e"] for x in resumo)
        tot_mc = sum(x["mc"] for x in resumo)
        tot_mb = sum(x["teoria_kb"] + x["questoes_kb"] for x in resumo) / 1024
        print(f"\n=== RESUMO V2 ({len(resumo)} disciplinas) ===")
        print(f"Teoria: {tot_t} subtemas | Tabelas reais: {sum(x['tabelas'] for x in resumo)}")
        print(f"Questões CEB: {tot_q:,} (CE: {tot_c} C / {tot_e} E | MC: {tot_mc}) | Total: {tot_mb:.2f} MB")


if __name__ == "__main__":
    main()
