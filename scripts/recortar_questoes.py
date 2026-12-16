#!/usr/bin/env python3
"""Recorta questoes de PDFs de provas em imagens individuais para o bucket privado."""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections import defaultdict

import pymupdf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS_DIR = os.path.join(RAIZ, "dados", "provas")
PROVAS_DIR = os.path.join(RAIZ, "provas")
OUT_DIR = os.path.join(RAIZ, "questoes_img")

EXTRA_PDFS = {
    "PCMA26_OI": r"C:\Users\aglim\.gemini\antigravity\brain\cecae4e5-4012-4041-8628-138e84fd581f\.user_uploaded\media_1797276765996_e9271d83.pdf",
}

RE_QUESTAO = re.compile(r"^Quest[aã]o\s+(\d+)\b", re.I)
RE_NUM_SOLO = re.compile(r"^(\d{1,3})$")
RE_NUM_INLINE = re.compile(r"^(\d{1,3})\s+\S")


def carregar_esperadas() -> dict[str, list[int]]:
    por_prova: dict[str, list[int]] = defaultdict(list)
    with open(os.path.join(DADOS_DIR, "questoes.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            por_prova[r["prova_id"]].append(int(r["numero"]))
    for k in por_prova:
        por_prova[k].sort()
    return por_prova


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
    return achados


def detectar_duas_colunas(blocks: list, width: float, height: float) -> bool:
    mid = width / 2.0
    esq, dir_, cruz = 0, 0, 0
    for b in blocks:
        x0, y0, x1, y1, txt, *_ = b
        if y0 < height * 0.08 or y1 > height * 0.92:
            continue
        if not txt.strip():
            continue
        if x1 <= mid + 4:
            esq += 1
        elif x0 >= mid - 4:
            dir_ += 1
        else:
            cruz += 1
    return esq >= 1 and dir_ >= 1 and cruz <= max(2, (esq + dir_) // 8)


def extrair_marcadores(doc: pymupdf.Document, esperadas: list[int]) -> list[dict]:
    esp_set = set(esperadas)
    marcadores = []
    seen = set()
    ultimo_q = 0

    for pno in range(len(doc)):
        page = doc[pno]
        w, h = page.rect.width, page.rect.height
        blocks = page.get_text("blocks")
        duas_col = detectar_duas_colunas(blocks, w, h)
        mid = w / 2.0

        # Ordena por coluna (0=esq/unica, 1=dir) e depois y0
        def col_idx(b):
            if not duas_col:
                return 0
            return 1 if b[0] >= mid - 8 else 0

        ordenados = sorted(blocks, key=lambda b: (col_idx(b), b[1], b[0]))
        for b in ordenados:
            x0, y0, x1, y1, txt, *_ = b
            if y0 < h * 0.05 or y1 > h * 0.94:
                continue
            linhas = [ln.strip() for ln in txt.splitlines() if ln.strip()]
            if not linhas:
                continue
            primeira = linhas[0]
            qnum = None
            m = RE_QUESTAO.match(primeira)
            if m:
                qnum = int(m.group(1))
            else:
                m2 = RE_NUM_SOLO.match(primeira) or RE_NUM_INLINE.match(primeira)
                if m2:
                    cand = int(m2.group(1))
                    col = col_idx(b)
                    margem_ok = (x0 < 95) if (not duas_col or col == 0) else (mid - 10 <= x0 <= mid + 75)
                    if margem_ok and cand in esp_set and cand > ultimo_q and cand <= ultimo_q + 15:
                        qnum = cand
            if qnum is not None and qnum in esp_set and qnum not in seen:
                seen.add(qnum)
                ultimo_q = qnum
                col = col_idx(b)
                cx0 = 16.0 if (not duas_col or col == 0) else (mid + 2.0)
                cx1 = (w - 16.0) if not duas_col else ((mid - 2.0) if col == 0 else (w - 16.0))
                marcadores.append({
                    "q": qnum,
                    "p": pno,
                    "col": col,
                    "duas_col": duas_col,
                    "y0": max(h * 0.05, y0 - 4.0),
                    "cx0": cx0,
                    "cx1": cx1,
                    "h": h,
                })
    return marcadores


def topo_conteudo_coluna(page: pymupdf.Page, cx0: float, cx1: float, y_max: float, h: float) -> float:
    min_y = y_max
    for b in page.get_text("blocks"):
        x0, y0, x1, y1, txt, *_ = b
        if y0 < h * 0.045 or y1 > y_max:
            continue
        if not txt.strip():
            continue
        if x1 >= cx0 and x0 <= cx1:
            min_y = min(min_y, y0 - 3.0)
    return max(h * 0.045, min_y)
def fim_conteudo_coluna(page: pymupdf.Page, cx0: float, cx1: float, y_min: float, h: float) -> float:
    max_y = y_min + 40.0
    just_y = None
    for b in page.get_text("blocks"):
        x0, y0, x1, y1, txt, *_ = b
        if y0 < y_min or y1 > h * 0.93:
            continue
        s = txt.strip()
        if not s:
            continue
        if x1 >= cx0 and x0 <= cx1:
            if s.upper().startswith("JUSTIFICATIVA"):
                just_y = y0 - 4.0 if just_y is None else min(just_y, y0 - 4.0)
                continue
            if just_y is None or y0 < just_y:
                max_y = max(max_y, y1 + 4.0)
    lim = min(h * 0.93, max_y)
    return min(lim, just_y) if just_y is not None else lim


def juntar_pixmaps_vertical(pixmaps: list[pymupdf.Pixmap]) -> pymupdf.Pixmap:
    if len(pixmaps) == 1:
        return pixmaps[0]
    w = max(pm.width for pm in pixmaps)
    h = sum(pm.height for pm in pixmaps)
    out = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, w, h), 0)
    out.set_rect(out.irect, (255, 255, 255))
    y = 0
    for pm in pixmaps:
        if pm.colorspace != pymupdf.csRGB or pm.alpha:
            pm = pymupdf.Pixmap(pymupdf.csRGB, pm)
        pm.set_origin(0, y)
        out.copy(pm, pm.irect)
        y += pm.height
    return out


def recortar_prova(pid: str, pdf_paths: list[str], esperadas: list[int], dpi: int = 150) -> dict:
    pasta = os.path.join(OUT_DIR, pid)
    os.makedirs(pasta, exist_ok=True)
    tamanhos = []
    recortadas_set = set()
    for pdf_path in pdf_paths:
        doc = pymupdf.open(pdf_path)
        faltando = [q for q in esperadas if q not in recortadas_set]
        if not faltando:
            break
        marcadores = extrair_marcadores(doc, faltando)
        for i, m in enumerate(marcadores):
            nxt = marcadores[i + 1] if i + 1 < len(marcadores) else None
            fatias = []
            if nxt and nxt["p"] == m["p"] and nxt["col"] == m["col"]:
                y1 = fim_conteudo_coluna(doc[m["p"]], m["cx0"], m["cx1"], m["y0"], m["h"])
                y1 = min(y1, max(m["y0"] + 20.0, nxt["y0"] - 6.0))
                fatias.append((m["p"], pymupdf.Rect(m["cx0"], m["y0"], m["cx1"], y1)))
            else:
                y1 = fim_conteudo_coluna(doc[m["p"]], m["cx0"], m["cx1"], m["y0"], m["h"])
                fatias.append((m["p"], pymupdf.Rect(m["cx0"], m["y0"], m["cx1"], y1)))
                if nxt and (nxt["p"] > m["p"] or nxt["col"] > m["col"]):
                    if nxt["y0"] > nxt["h"] * 0.10 and (nxt["p"] == m["p"] or nxt["p"] == m["p"] + 1):
                        top_y = topo_conteudo_coluna(doc[nxt["p"]], nxt["cx0"], nxt["cx1"], nxt["y0"] - 4.0, nxt["h"])
                        if nxt["y0"] - top_y > 14.0:
                            fatias.append((nxt["p"], pymupdf.Rect(nxt["cx0"], top_y, nxt["cx1"], nxt["y0"] - 6.0)))
            pixmaps = [doc[pno].get_pixmap(dpi=dpi, clip=rect, alpha=False) for pno, rect in fatias]
            final_pm = juntar_pixmaps_vertical(pixmaps)
            arq = os.path.join(pasta, f"q{m['q']:03d}.png")
            final_pm.save(arq)
            tamanhos.append(os.path.getsize(arq))
            recortadas_set.add(m["q"])

    return {
        "prova_id": pid,
        "pdfs": pdf_paths,
        "esperadas": len(esperadas),
        "recortadas": len(recortadas_set),
        "questoes_ok": sorted(recortadas_set),
        "faltantes": sorted(set(esperadas) - recortadas_set),
        "total_kb": round(sum(tamanhos) / 1024, 1),
        "media_kb": round((sum(tamanhos) / len(tamanhos)) / 1024, 1) if tamanhos else 0.0,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provas", nargs="+", help="Lista de prova_id para recortar")
    ap.add_argument("--todas", action="store_true", help="Recortar todas as provas com PDF disponivel")
    ap.add_argument("--faltantes", action="store_true", help="Recortar apenas provas com questoes faltantes")
    ap.add_argument("--dpi", type=int, default=150)
    args = ap.parse_args()

    esperadas = carregar_esperadas()
    ind_atual = {}
    ind_path = os.path.join(DADOS_DIR, "imagens_disponiveis.json")
    if os.path.exists(ind_path):
        with open(ind_path, encoding="utf-8") as fi:
            ind_atual = json.load(fi)
    if args.faltantes:
        alvo = [pid for pid in sorted(esperadas.keys()) if len(ind_atual.get(pid, [])) < len(esperadas[pid])]
    elif args.todas:
        alvo = sorted(esperadas.keys())
    else:
        alvo = args.provas or []
    if not alvo:
        ap.error("Informe --provas, --todas ou --faltantes")
    pdfs = localizar_pdfs(set(alvo))
    resumo = []
    indice = dict(ind_atual) if args.faltantes else {}
    for pid in alvo:
        if pid not in pdfs:
            print(f"[AVISO] PDF nao encontrado para {pid}")
            continue
        info = recortar_prova(pid, pdfs[pid], esperadas.get(pid, []), dpi=args.dpi)
        indice[pid] = info.pop("questoes_ok")
        resumo.append(info)
        print(f"{pid}: {info['recortadas']}/{info['esperadas']} recortadas | {info['total_kb']} KB | faltantes={len(info['faltantes'])}")

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "lote_resumo.json"), "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DADOS_DIR, "imagens_disponiveis.json"), "w", encoding="utf-8") as f:
        json.dump(indice, f, ensure_ascii=False, separators=(",", ":"))
    tot_q = sum(r["recortadas"] for r in resumo)
    tot_mb = sum(r["total_kb"] for r in resumo) / 1024
    print(f"TOTAL: {len(resumo)} provas | {tot_q} questoes recortadas | {tot_mb:.1f} MB")


if __name__ == "__main__":
    main()
