#!/usr/bin/env python3
"""Extrai enunciados e alternativas dos PDFs das provas (sem vazar JUSTIFICATIVA)
e audita todos os gabaritos contra dados/provas/questoes.csv."""
from __future__ import annotations

import csv
import json
import os
import re
from collections import defaultdict

import pymupdf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS_DIR = os.path.join(RAIZ, "dados", "provas")
PROVAS_DIR = os.path.join(RAIZ, "provas")
OUT_JSON = os.path.join(RAIZ, "questoes_img", "questoes_texto.json")
AUDIT_JSON = os.path.join(RAIZ, "questoes_img", "auditoria_textos.json")

EXTRA_PDFS = {
    "PCMA26_OI": r"C:\Users\aglim\.gemini\antigravity\brain\cecae4e5-4012-4041-8628-138e84fd581f\.user_uploaded\media_1797276765996_e9271d83.pdf",
}

RE_QUESTAO = re.compile(r"^Quest[aã]o\s+(\d+)\b", re.I)
RE_NUM_SOLO = re.compile(r"^(\d{1,3})$")
RE_NUM_INLINE = re.compile(r"^(\d{1,3})\s+(\S.*)$", re.S)
RE_ALT_PAREN = re.compile(r"(?m)^\(([A-E])\)\s*")
RE_ALT_SOLO = re.compile(r"(?m)^([A-E])\s*\n")
RE_ALT_1SP = re.compile(r"(?m)^([A-E])\s+(?=\S)")
RE_FIGURA = re.compile(r"\b(figura|imagem|tabela|gr[aá]fico|quadro|charge|mapa|ilustra[cç][aã]o|print)\b", re.I)
RE_JUST_HDR = re.compile(r"^JUSTIFICATIVA\s*(?:[-–:.]|$)")
RE_CMD_FIM = re.compile(r"(?:julgue os (?:itens|próximos itens)|itens (?:a seguir|subsequentes|seguintes|abaixo))\b[^.!?]*[.!?:]?$", re.I)


def carregar_csv() -> tuple[dict[str, list[int]], dict[tuple[str, int], dict]]:
    por_prova: dict[str, list[int]] = defaultdict(list)
    qmap: dict[tuple[str, int], dict] = {}
    with open(os.path.join(DADOS_DIR, "questoes.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            pid = r["prova_id"]
            num = int(r["numero"])
            por_prova[pid].append(num)
            qmap[(pid, num)] = r
    for k in por_prova:
        por_prova[k].sort()
    return por_prova, qmap


def localizar_pdfs(pids: set[str]) -> dict[str, list[str]]:
    achados: dict[str, list[str]] = defaultdict(list)
    for pid, path in EXTRA_PDFS.items():
        if pid in pids and os.path.exists(path):
            achados[pid].append(path)
    if not os.path.isdir(PROVAS_DIR):
        return achados
    for root, _, files in os.walk(PROVAS_DIR):
        for fn in sorted(files):
            low = fn.lower()
            if not low.endswith(".pdf"):
                continue
            if any(x in low for x in ("gab", "edital", "definitivo", "preliminar")):
                continue
            full = os.path.join(root, fn)
            for pid in pids:
                if pid in full:
                    achados[pid].append(full)
    for pid in achados:
        achados[pid].sort(key=lambda p: (0 if any(x in os.path.basename(p).lower() for x in ("cg", "cb", "geral", "gerais", "basico")) else 1, p))
    return achados


def detectar_duas_colunas(blocks: list, width: float, height: float) -> bool:
    mid = width / 2.0
    esq, dir_, cruz = 0, 0, 0
    for b in blocks:
        x0, y0, x1, y1, txt, *_ = b
        if y0 < height * 0.08 or y1 > height * 0.92 or not txt.strip():
            continue
        if x1 <= mid + 4:
            esq += 1
        elif x0 >= mid - 4:
            dir_ += 1
        else:
            cruz += 1
    return esq >= 1 and dir_ >= 1 and cruz <= max(2, (esq + dir_) // 8)


def _reagrupar_paragrafos(txt: str) -> str:
    out: list[str] = []
    for ln in txt.splitlines():
        s = ln.strip()
        if not s:
            if out and out[-1] != "":
                out.append("")
            continue
        novo_parag = (
            not out
            or out[-1] == ""
            or bool(re.match(r"^([IVX]+(\s+[–—.-]|\s+[A-ZÁÉÍÓÚ])|[0-9]+[.)]|•|-|Assinale|Julgue|Acerca|Com base|Considerando|No que|Diante|Em relação)\b", s))
            or (out[-1].endswith((":", "?", "!")) and len(out[-1]) < 95)
        )
        if novo_parag:
            out.append(s)
        else:
            if out[-1].endswith("-") and len(out[-1]) > 2 and out[-1][-2].isalpha():
                out[-1] = out[-1][:-1] + s
            else:
                out[-1] = out[-1] + " " + s
    return "\n".join(out).strip()


def limpar_texto(txt: str) -> str:
    linhas = []
    for ln in txt.splitlines():
        s = ln.strip()
        if not s:
            if linhas and linhas[-1] != "":
                linhas.append("")
            continue
        if s.startswith("||") and s.endswith("||"):
            continue
        if re.match(r"^(CESPE|CEBRASPE|FGV Conhecimento|Tipo \d+\s*[–-])", s, re.I):
            continue
        linhas.append(s)
    return "\n".join(linhas).strip()


def _achar_sequencia_abcd(matches: list) -> list:
    # Procura a ultima sequencia contigua A, B, C, D [, E]
    for i in range(len(matches) - 3, -1, -1):
        if matches[i].group(1) == "A":
            seq = [matches[i]]
            esp = ["B", "C", "D", "E"]
            j = i + 1
            for letra in esp:
                while j < len(matches) and matches[j].group(1) != letra:
                    j += 1
                if j < len(matches) and matches[j].group(1) == letra:
                    seq.append(matches[j])
                    j += 1
                else:
                    break
            if len(seq) >= 4 and [m.group(1) for m in seq[:4]] == ["A", "B", "C", "D"]:
                return seq
    return []


def separar_enunciado_alternativas(texto: str) -> tuple[str, dict[str, str]]:
    for rx in (RE_ALT_PAREN, RE_ALT_SOLO, RE_ALT_1SP):
        seq = _achar_sequencia_abcd(list(rx.finditer(texto)))
        if seq:
            enun = texto[:seq[0].start()].strip()
            alts = {}
            for i, m in enumerate(seq):
                letra = m.group(1)
                fim = seq[i + 1].start() if i + 1 < len(seq) else len(texto)
                alts[letra] = re.sub(r"\s+", " ", texto[m.end():fim]).strip()
            return enun, alts
    return texto.strip(), {}


def extrair_prova(pid: str, pdf_paths: list[str], esperadas: list[int]) -> dict[int, dict]:
    esp_set = set(esperadas)
    extraidas: dict[int, dict] = {}

    for pdf_path in pdf_paths:
        if len(extraidas) >= len(esperadas):
            break
        doc = pymupdf.open(pdf_path)
        seq_blocos = []
        for pno in range(len(doc)):
            page = doc[pno]
            w, h = page.rect.width, page.rect.height
            blocks = page.get_text("blocks")
            duas_col = detectar_duas_colunas(blocks, w, h)
            mid = w / 2.0
            n_imgs_pag = len(page.get_images()) > 0

            def col_idx(b):
                if not duas_col:
                    return 0
                return 1 if b[0] >= mid - 8 else 0

            ordenados = sorted(blocks, key=lambda b: (col_idx(b), b[1], b[0]))
            for b in ordenados:
                x0, y0, x1, y1, txt, *_ = b
                if y0 < h * 0.045 or y0 > h * 0.95:
                    continue
                s = txt.strip()
                if not s:
                    continue
                seq_blocos.append((pno, col_idx(b), x0, y0, x1, y1, s, duas_col, mid, n_imgs_pag))

        q_atual = None
        buf: list[str] = []
        just_buf: list[str] = []
        coletando_just = False
        ultimo_q = 0
        pending_cmd: list[str] = []
        active_cmd = ""
        cmd_count = 0

        def fechar_atual():
            nonlocal q_atual, buf, just_buf, coletando_just, active_cmd, cmd_count
            if q_atual is not None and q_atual not in extraidas:
                bruto = limpar_texto("\n".join(buf))
                enun, alts = separar_enunciado_alternativas(bruto)
                enun = _reagrupar_paragrafos(enun)
                if active_cmd and not alts and not enun.startswith(active_cmd[:25]):
                    enun = active_cmd + "\n\n" + enun
                    cmd_count += 1
                    if cmd_count >= 10:
                        active_cmd = ""
                        cmd_count = 0
                just = _reagrupar_paragrafos(limpar_texto("\n".join(just_buf))) if just_buf else ""
                tem_fig = bool(RE_FIGURA.search(enun))
                if enun:
                    extraidas[q_atual] = {
                        "enunciado": enun,
                        "alternativas": alts,
                        "justificativa": just,
                        "tem_imagem": tem_fig,
                    }
            q_atual = None
            buf = []
            just_buf = []
            coletando_just = False

        for pno, col, x0, y0, x1, y1, s, duas_col, mid, pag_img in seq_blocos:
            linhas = [ln.strip() for ln in s.splitlines() if ln.strip()]
            if not linhas:
                continue
            margem_ok = (x0 < 95) if (not duas_col or col == 0) else (mid - 10 <= x0 <= mid + 75)
            for idx_ln, ln in enumerate(linhas):
                novo_q = None
                resto = ln

                m = RE_QUESTAO.match(ln)
                if m:
                    cand = int(m.group(1))
                    if cand in esp_set and cand not in extraidas:
                        novo_q = cand
                        resto = ln[m.end():].strip(" .:-–")
                elif margem_ok:
                    m2 = RE_NUM_SOLO.match(ln)
                    if m2 and idx_ln == 0:
                        cand = int(m2.group(1))
                        if cand in esp_set and cand not in extraidas and cand > ultimo_q and (ultimo_q == 0 or cand <= ultimo_q + 20):
                            novo_q = cand
                            resto = ""
                    else:
                        m3 = RE_NUM_INLINE.match(ln)
                        if m3:
                            cand = int(m3.group(1))
                            txt_after = m3.group(2).strip()
                            seq_ok = (
                                (idx_ln == 0 and (ultimo_q == 0 or cand <= ultimo_q + 20))
                                or (bool(re.match(r"^[A-ZÁÉÍÓÚÂÊÔÃÕÇ\"“'(]", txt_after)) and (ultimo_q == 0 or cand <= ultimo_q + 20))
                            )
                            if seq_ok and cand in esp_set and cand not in extraidas and cand > ultimo_q:
                                novo_q = cand
                                resto = txt_after

                if novo_q is not None:
                    fechar_atual()
                    if pending_cmd:
                        active_cmd = _reagrupar_paragrafos(limpar_texto("\n".join(pending_cmd)))
                        pending_cmd = []
                        cmd_count = 0
                    q_atual = novo_q
                    ultimo_q = novo_q
                    coletando_just = False
                    if resto:
                        buf.append(resto)
                    continue

                if RE_JUST_HDR.match(ln):
                    if q_atual is not None:
                        coletando_just = True
                        just_buf.append(ln)
                    continue

                if q_atual is not None and coletando_just:
                    if RE_CMD_FIM.search(ln) and len(ln) < 220:
                        pending_cmd = [ln]
                        coletando_just = False
                    else:
                        just_buf.append(ln)
                    continue

                if q_atual is None:
                    pending_cmd.append(ln)
                    if len(pending_cmd) > 3:
                        pending_cmd.pop(0)
                elif RE_CMD_FIM.search(ln) and len(ln) < 220 and not re.match(r"^(I|II|III)\b", ln):
                    pending_cmd = [ln]
                else:
                    buf.append(ln)

        fechar_atual()

    return extraidas


def main():
    por_prova, qmap = carregar_csv()
    pdfs = localizar_pdfs(set(por_prova.keys()))
    todos = []
    sem_pdf = []
    curtas = []
    conflitos_gab = []
    por_prova_resumo = {}

    for pid in sorted(por_prova.keys()):
        esps = por_prova[pid]
        if pid not in pdfs:
            sem_pdf.append(pid)
            por_prova_resumo[pid] = {"esperadas": len(esps), "extraidas": 0, "sem_pdf": True}
            continue
        ext = extrair_prova(pid, pdfs[pid], esps)
        por_prova_resumo[pid] = {"esperadas": len(esps), "extraidas": len(ext), "faltantes": len(esps) - len(ext)}
        for qnum, item in sorted(ext.items()):
            row = qmap[(pid, qnum)]
            gab = (row["gabarito"] or "").strip().upper()
            alts = item["alternativas"]
            # Audita gabarito vs formato
            if not gab:
                conflitos_gab.append((pid, qnum, "GABARITO_VAZIO"))
            elif gab in ("A", "B", "D") and not alts:
                conflitos_gab.append((pid, qnum, f"GAB_{gab}_SEM_ALTERNATIVAS"))
            elif gab not in ("A", "B", "C", "D", "E", "X"):
                conflitos_gab.append((pid, qnum, f"GAB_INVALIDO_{gab}"))
            if len(item["enunciado"]) < 15:
                curtas.append((pid, qnum, item["enunciado"][:40]))
            todos.append({
                "prova_id": pid,
                "numero": qnum,
                "enunciado": item["enunciado"],
                "alternativas": alts,
                "justificativa": item.get("justificativa", ""),
                "tem_imagem": item["tem_imagem"],
            })

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False)
    audit = {
        "total_csv": len(qmap),
        "total_extraidas": len(todos),
        "sem_pdf": sem_pdf,
        "curtas_lt_15": curtas[:30],
        "total_curtas": len(curtas),
        "conflitos_gab": conflitos_gab[:30],
        "total_conflitos_gab": len(conflitos_gab),
        "por_prova": por_prova_resumo,
    }
    with open(AUDIT_JSON, "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)

    print(f"Total CSV: {len(qmap)} | Extraidas: {len(todos)} | Sem PDF: {sem_pdf}")
    print(f"Enunciados curtos (<15 chars): {len(curtas)} | Conflitos gabarito vs alternativas: {len(conflitos_gab)}")
    if conflitos_gab:
        print("Amostra conflitos:", conflitos_gab[:10])
    if curtas:
        print("Amostra curtas:", curtas[:5])


if __name__ == "__main__":
    main()
