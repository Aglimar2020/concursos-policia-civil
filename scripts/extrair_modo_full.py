#!/usr/bin/env python3
"""Fase 2 (Modo Full): Extrator White-Label orientado pelo catalogo_pcma_pcto26.json.

Extrai por disciplina:
  1. Resumo Direcionado (Passo Estratégico: seção 'Roteiro de Revisão' + 'Aposta Estratégica'
     + Bizu de Reta Final), 100% higienizado (sem cabeçalhos, rodapés, URLs, marcas, autores ou PC-MA).
  2. Questões Comentadas da banca CEBRASPE (das apostilas regulares, reutilizando o parser validado
     de scripts/extrair_materiais.py + filtro white-label).
  3. Gera prévia visual standalone em dados/modo_full/preview_<DISC>.html para auditoria.

Uso:
  py -3 -X utf8 -I scripts/extrair_modo_full.py --disciplina INF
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
    r"bizu\s+estrat[eé]gico|prof\.?\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ]|pc-?ma\b|maranh[aã]o|"
    r"==\s*\d+\s*==|www\.[a-z0-9.-]+|https?://t\.me|@\w+concursos|"
    r"fa+la+\s*,?\s*galera|ol[aá],?\s+prezado\s+aluno|equipe\s+do\s+passo|"
    r"todos\s+os\s+direitos\s+reservados|p[aá]gina\s+\d+\s+de\s+\d+)",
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
    r"quest[oõ]es\s+comentadas|lista\s+de\s+quest[oõ]es",
    re.I,
)


def limpar_texto_wl(txt):
    """Remove marcas, URLs promocionais, códigos ==NNNN== e referências a terceiros."""
    txt = re.sub(r"==\s*\d+\s*==", "", txt)
    txt = re.sub(r"https?://t\.me/\S+", "", txt, flags=re.I)
    txt = re.sub(r"www\.estrategiaconcursos\.com\.br\S*", "", txt, flags=re.I)
    txt = re.sub(r"\bEstrat[eé]gia\s+Concursos\b", "", txt, flags=re.I)
    txt = re.sub(r"\bPasso\s+Estrat[eé]gico\b", "Resumo Direcionado", txt, flags=re.I)
    txt = re.sub(r"\bBizu\s+Estrat[eé]gico\b", "Revisão de Reta Final", txt, flags=re.I)
    txt = re.sub(r"\bAposta\s+Estrat[eé]gica\b", "Aposta para Prova", txt, flags=re.I)
    txt = re.sub(r"\s{2,}", " ", txt)
    return txt.strip()


def normalizar_titulo_espacado(s):
    """Corrige títulos com letras espaçadas de PDF (ex.: 'A POSTA E STRATÉGICA')."""
    s = re.sub(r"\b([A-ZÁÉÍÓÚÂÊÔÃÕÇ])\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,})\b", r"\1\2", s)
    return s


def extrair_resumo_passo(pdf_path):
    """Extrai apenas Roteiro de Revisão + Aposta para Prova de um PDF de Passo, 100% white-label."""
    doc = pymupdf.open(pdf_path)
    em_conteudo = False
    em_aposta = False
    blocos_html = []
    par_buf = []
    lista_buf = []

    def flush_par():
        nonlocal par_buf
        if not par_buf:
            return
        txt = limpar_texto_wl(" ".join(par_buf))
        par_buf = []
        if len(txt) < 4 or RE_LIXO_LINHA.search(txt):
            return
        if re.match(r"^(?:⚠️|💡|ATENÇÃO|IMPORTANTE|FIQUE ATENTO|CUIDADO|OBS\.?:)", txt, re.I):
            blocos_html.append(f'<div class="mf-callout"><strong>💡 Atenção para prova:</strong> {html_lib.escape(txt)}</div>')
        else:
            blocos_html.append(f"<p>{html_lib.escape(txt)}</p>")

    def flush_lista():
        nonlocal lista_buf
        if not lista_buf:
            return
        itens = "".join(f"<li>{html_lib.escape(x)}</li>" for x in lista_buf)
        blocos_html.append(f"<ul>{itens}</ul>")
        lista_buf = []

    for pi in range(1, len(doc)):  # pula capa (página 1)
        page = doc[pi]
        r = page.rect
        # Recorta fisicamente cabeçalho (55pt) e rodapé (65pt) -> zero marcas/URLs/autores
        clip = pymupdf.Rect(0, 56, r.width, max(60, r.height - 66))
        txt_pag = page.get_text("text", clip=clip)
        if not txt_pag.strip():
            continue
        # Pula páginas de Sumário (linhas pontilhadas .... N)
        if re.search(r"\bS\s*U\s*M\s*[ÁA]\s*R\s*I\s*O\b", txt_pag, re.I) or len(re.findall(r"\.{5,}\s*\d+", txt_pag)) >= 2:
            continue

        for raw_line in txt_pag.splitlines():
            line = normalizar_titulo_espacado(raw_line.strip())
            if not line or re.match(r"^\d{1,3}$", line) or re.search(r"\.{5,}", line):
                continue
            if RE_INICIO_ROTEIRO.search(line):
                em_conteudo = True
                continue
            if not em_conteudo:
                # Alguns PDFs mais curtos já começam com tópico numerado após p.2
                if pi >= 2 and re.match(r"^(?:1\.|I\s*[-–])\s+[A-ZÁÉÍÓÚ]", line) and not RE_LIXO_LINHA.search(line):
                    em_conteudo = True
                else:
                    continue
            if RE_FIM_TEORIA.search(line):
                flush_par()
                flush_lista()
                return "\n".join(blocos_html), len(doc)
            if RE_APOSTA.search(line):
                flush_par()
                flush_lista()
                if not em_aposta:
                    blocos_html.append('<h2 class="mf-aposta">🎯 Aposta para Prova (Cebraspe)</h2>')
                    em_aposta = True
                continue
            if RE_LIXO_LINHA.search(line):
                continue

            # Desfaz hifenização de fim de linha
            if par_buf and par_buf[-1].endswith("-") and len(par_buf[-1]) > 2 and line[0].islower():
                par_buf[-1] = par_buf[-1][:-1] + line
                continue

            # Detecta subtítulo (caixa alta curta ou tópico numerado curto)
            eh_bullet = bool(re.match(r"^[•▪▸►\-–\*]\s+", line) or re.match(r"^[a-z]\)\s+", line))
            eh_heading = (
                (line.isupper() and 5 <= len(line) <= 78 and not re.search(r"[.;,]$", line))
                or bool(re.match(r"^\d+(?:\.\d+)*\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][^\n]{3,75}$", line) and not line.endswith("."))
            )
            if eh_heading and not eh_bullet:
                flush_par()
                flush_lista()
                clean_h = limpar_texto_wl(line)
                if clean_h and len(clean_h) >= 4:
                    tag = "h2" if re.match(r"^\d+\s+", clean_h) or len(clean_h) <= 42 else "h3"
                    blocos_html.append(f"<{tag}>{html_lib.escape(clean_h.title() if clean_h.isupper() else clean_h)}</{tag}>")
                continue

            if eh_bullet:
                flush_par()
                item_txt = limpar_texto_wl(re.sub(r"^[•▪▸►\-–\*]\s+", "", line))
                if item_txt and len(item_txt) >= 3:
                    lista_buf.append(item_txt)
                continue

            flush_lista()
            par_buf.append(line)
            if re.search(r"[.!?:;]$", line) and len(" ".join(par_buf)) >= 140:
                flush_par()

    flush_par()
    flush_lista()
    return "\n".join(blocos_html), len(doc)


def extrair_bizu(pdf_path):
    """Extrai revisão de reta final (Bizu), pulando capa, boas-vindas e análise estatística."""
    doc = pymupdf.open(pdf_path)
    em_conteudo = False
    blocos_html = []
    par_buf = []

    def flush():
        nonlocal par_buf
        if not par_buf:
            return
        txt = limpar_texto_wl(" ".join(par_buf))
        par_buf = []
        if len(txt) >= 5 and not RE_LIXO_LINHA.search(txt):
            blocos_html.append(f"<p>{html_lib.escape(txt)}</p>")

    for pi in range(2, len(doc)):
        r = doc[pi].rect
        txt_pag = doc[pi].get_text("text", clip=pymupdf.Rect(0, 56, r.width, max(60, r.height - 66)))
        if re.search(r"\bAN[ÁA]LISE\s+ESTAT[ÍI]STICA\b|\bS\s*U\s*M\s*[ÁA]\s*R\s*I\s*O\b", txt_pag, re.I) or len(re.findall(r"\.{5,}\s*\d+", txt_pag)) >= 2:
            continue
        for raw in txt_pag.splitlines():
            line = normalizar_titulo_espacado(raw.strip())
            if not line or re.match(r"^\d{1,3}$", line) or RE_LIXO_LINHA.search(line) or re.search(r"\.{5,}", line):
                continue
            if not em_conteudo:
                em_conteudo = True
            if line.isupper() and 5 <= len(line) <= 75 and not line.endswith("."):
                flush()
                blocos_html.append(f"<h3>{html_lib.escape(limpar_texto_wl(line).title())}</h3>")
            else:
                par_buf.append(line)
                if re.search(r"[.!?]$", line) and len(" ".join(par_buf)) >= 130:
                    flush()
    flush()
    return "\n".join(blocos_html), len(doc)


def extrair_questoes_cebraspe(pdf_path, disc, subtema):
    """Usa o parser validado de extrair_materiais.py e aplica filtro white-label + banca CEBRASPE."""
    qs = em.extrair_questoes_comentadas(pdf_path)
    cebraspe = []
    for q in qs:
        banca = str(q.get("banca") or "").upper()
        if banca != "CEBRASPE":
            continue
        q["enunciado"] = limpar_texto_wl(q.get("enunciado") or "")
        q["comentario"] = limpar_texto_wl(q.get("comentario") or "")
        if isinstance(q.get("alternativas"), dict):
            q["alternativas"] = {k: limpar_texto_wl(v) for k, v in q["alternativas"].items()}
        if len(q["enunciado"]) < 20:
            continue
        cebraspe.append(q)
    return cebraspe, len(qs)


def gerar_preview_html(disc, teorias, questoes, out_path):
    """Gera página HTML limpa local para conferência visual do piloto White-Label."""
    t_cards = []
    for sub, dados in teorias.items():
        t_cards.append(
            f'<details class="card" open><summary><span>📌 {html_lib.escape(sub)}</span>'
            f'<span class="badge">{dados["origem_count"]} aula(s) · {dados["chars"]:,} chars</span></summary>'
            f'<div class="corpo">{dados["html"][:14000]}'
            f'{"<p class=nota>[prévia truncada em 14.000 chars — JSON completo salvo]</p>" if len(dados["html"]) > 14000 else ""}'
            f'</div></details>'
        )
    q_cards = []
    for i, q in enumerate(questoes[:12], 1):
        alts = ""
        if q.get("formato") == "ce":
            alts = '<div class="alts"><span>( ) CERTO</span> <span>( ) ERRADO</span></div>'
        elif isinstance(q.get("alternativas"), dict):
            alts = '<ol class="alts-mc">' + "".join(
                f"<li><b>{html_lib.escape(k)})</b> {html_lib.escape(v)}</li>"
                for k, v in sorted(q["alternativas"].items())
            ) + "</ol>"
        q_cards.append(
            f'<div class="qcard"><div class="qhd"><b>Q{i} · {html_lib.escape(q.get("banca",""))} · {html_lib.escape(q.get("formato","").upper())}</b>'
            f'<span>{html_lib.escape(q.get("assunto",""))}</span></div>'
            f'<p class="qen">{html_lib.escape(q.get("enunciado",""))}</p>{alts}'
            f'<details class="qgab"><summary>Ver gabarito e comentário</summary>'
            f'<p><b>Gabarito:</b> {html_lib.escape(str(q.get("gabarito","")))}</p>'
            f'<p>{html_lib.escape(q.get("comentario","")[:900])}</p></details></div>'
        )
    page = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prévia Piloto Modo Full · {disc}</title>
<style>
body{{margin:0;background:#F4F6F9;color:#0B1220;font-family:Inter,system-ui,sans-serif;line-height:1.65}}
.wrap{{max-width:980px;margin:0 auto;padding:24px 16px 64px;display:grid;gap:20px}}
header{{background:#1E3A5F;color:#fff;padding:20px 24px;border-radius:12px;border-bottom:4px solid #C27803}}
h1{{margin:0 0 4px;font-size:22px}} .sub{{opacity:.88;font-size:13.5px}}
details.card{{background:#fff;border:1px solid #D6DEE8;border-radius:12px;padding:16px 20px}}
details.card>summary{{cursor:pointer;font-weight:700;font-size:16px;display:flex;justify-content:space-between;align-items:center;gap:10px;color:#1E3A5F}}
.badge{{font-size:12px;font-weight:600;background:#EBF0F5;color:#475569;padding:3px 10px;border-radius:999px}}
.corpo{{margin-top:14px;border-top:1px solid #E2E8F0;padding-top:14px;text-align:justify}}
.corpo h2{{font-size:16px;color:#1E3A5F;margin:18px 0 8px;border-left:4px solid #C27803;padding-left:10px}}
.corpo h2.mf-aposta{{color:#5B21B6;border-left-color:#5B21B6}}
.corpo h3{{font-size:14.5px;color:#0F766E;margin:14px 0 6px}}
.corpo p{{margin:0 0 10px}} .corpo ul{{margin:0 0 12px;padding-left:20px}}
.mf-callout{{background:#FFFBEB;border-left:4px solid #C27803;padding:10px 14px;border-radius:8px;margin:10px 0}}
.qcard{{background:#fff;border:1px solid #D6DEE8;border-radius:12px;padding:16px 20px;display:grid;gap:10px}}
.qhd{{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:12.5px;color:#475569;border-bottom:1px solid #E2E8F0;padding-bottom:8px}}
.qen{{margin:0;text-align:justify}} .alts span{{display:inline-block;padding:4px 12px;border:1px solid #CBD5E1;border-radius:8px;margin-right:8px;font-weight:600;font-size:13px}}
.alts-mc{{margin:0;padding-left:20px;display:grid;gap:4px}} .qgab summary{{cursor:pointer;color:#0F766E;font-weight:600;font-size:13px}}
.nota{{font-size:12px;color:#64748B;font-style:italic}}
</style></head><body><div class="wrap">
<header><h1>Prévia Piloto Modo Full · {disc} (White-Label)</h1>
<div class="sub">{len(teorias)} subtemas com Resumo Direcionado · {len(questoes)} questões CEBRASPE extraídas (exibindo 12 amostras abaixo)</div></header>
<h2>1. Resumos Direcionados por Subtema PC-TO 2026</h2>
{''.join(t_cards)}
<h2>2. Amostra de Questões CEBRASPE (12 de {len(questoes)})</h2>
{''.join(q_cards)}
</div></body></html>"""
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)


def processar_disciplina(disc, cat):
    itens_d = [x for x in cat if x["disciplina"] == disc]
    if not itens_d:
        print(f"Nenhum item encontrado no catálogo para {disc}.")
        return None

    # 1) Resumos Direcionados (Passo Estratégico + Bizu) agrupados por subtema_oi (ou subtema_del)
    teorias = {}
    passos = [x for x in itens_d if x["familia"] == "revisao_direcionada" and x["pdf_teoria_principal"]]
    for item in passos:
        sub = item["subtema_oi"] or item["subtema_del"] or item["titulo_aula"]
        html_txt, _ = extrair_resumo_passo(item["pdf_teoria_principal"])
        if len(html_txt) < 120:
            continue
        slot = teorias.setdefault(sub, {"disciplina": disc, "assunto": sub, "partes": [], "origem_count": 0})
        slot["partes"].append(f'<div class="mf-secao"><h2>{html_lib.escape(item["titulo_aula"])}</h2>\n{html_txt}</div>')
        slot["origem_count"] += 1

    # Bizu de Reta Final (1 por disciplina)
    bizus = [x for x in itens_d if x["familia"] == "bizu_reta_final" and x["pdf_teoria_principal"]]
    for item in bizus:
        html_b, _ = extrair_bizu(item["pdf_teoria_principal"])
        if len(html_b) >= 200:
            teorias["Revisão de Reta Final (Bizu)"] = {
                "disciplina": disc, "assunto": "Revisão de Reta Final (Bizu)",
                "partes": [html_b], "origem_count": 1,
            }

    for sub, slot in teorias.items():
        slot["html"] = "\n".join(slot.pop("partes"))
        slot["chars"] = len(slot["html"])

    # 2) Questões CEBRASPE das apostilas regulares (deduplicadas por prefixo do enunciado)
    questoes = []
    vistas = set()
    total_bruto = 0
    cursos = [x for x in itens_d if x["familia"] == "curso_regular" and x["pdf_questoes"]]
    for item in cursos:
        sub = item["subtema_oi"] or item["subtema_del"] or item["titulo_aula"]
        qs_ceb, n_tot = extrair_questoes_cebraspe(item["pdf_questoes"], disc, sub)
        total_bruto += n_tot
        for q in qs_ceb:
            chave = re.sub(r"\W+", "", q["enunciado"].lower())[:90]
            if chave in vistas:
                continue
            vistas.add(chave)
            q["disciplina"] = disc
            q["assunto"] = sub
            questoes.append(q)

    # Auditoria anti-vazamento White-Label
    vazamentos = 0
    for s in teorias.values():
        if re.search(r"estrategiaconcursos|t\.me/|kakashi|==\d+==", s["html"], re.I):
            vazamentos += 1
    for q in questoes:
        if re.search(r"estrategiaconcursos|t\.me/|kakashi|==\d+==", q["enunciado"] + " " + q["comentario"], re.I):
            vazamentos += 1

    t_path = os.path.join(SAIDA_DIR, f"{disc}_teoria.json")
    q_path = os.path.join(SAIDA_DIR, f"{disc}_questoes.json")
    p_path = os.path.join(SAIDA_DIR, f"preview_{disc}.html")
    json.dump(list(teorias.values()), open(t_path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    json.dump(questoes, open(q_path, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    gerar_preview_html(disc, teorias, questoes, p_path)

    res = {
        "disc": disc, "subtemas": len(teorias),
        "teoria_kb": round(os.path.getsize(t_path) / 1024, 1),
        "questoes_ceb": len(questoes), "questoes_total": total_bruto,
        "questoes_kb": round(os.path.getsize(q_path) / 1024, 1),
        "vazamentos": vazamentos,
    }
    print(f"[{disc:4s}] Teoria: {res['subtemas']:2d} subtemas ({res['teoria_kb']:6.1f} kB) | Questões CEB: {res['questoes_ceb']:4d}/{res['questoes_total']:4d} ({res['questoes_kb']:6.1f} kB) | vaz={vazamentos}", flush=True)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--disciplina", help="Código da disciplina (ex.: INF, DA, DP)")
    ap.add_argument("--todas", action="store_true", help="Extrai todas as 13 disciplinas do catálogo PC-TO 2026")
    args = ap.parse_args()
    os.makedirs(SAIDA_DIR, exist_ok=True)
    cat = json.load(open(CAT_PATH, encoding="utf-8"))["itens"]

    if args.todas:
        discs = ["INF", "LP", "RLM", "DP", "LPE", "DPP", "DA", "DC", "CONT", "EST", "DH", "ML", "CRIM"]
    elif args.disciplina:
        discs = [args.disciplina.upper()]
    else:
        print("Informe --disciplina <COD> ou --todas")
        return

    resumo = []
    for d in discs:
        r = processar_disciplina(d, cat)
        if r:
            resumo.append(r)

    if len(resumo) > 1:
        tot_t = sum(x["subtemas"] for x in resumo)
        tot_tkb = sum(x["teoria_kb"] for x in resumo)
        tot_q = sum(x["questoes_ceb"] for x in resumo)
        tot_qkb = sum(x["questoes_kb"] for x in resumo)
        tot_v = sum(x["vazamentos"] for x in resumo)
        print(f"\n=== RESUMO GERAL FASE 3 ({len(resumo)} disciplinas) ===")
        print(f"Teoria (Passo + Bizu): {tot_t} subtemas | {tot_tkb/1024:.2f} MB")
        print(f"Questões CEBRASPE únicas: {tot_q:,} questões | {tot_qkb/1024:.2f} MB")
        print(f"Auditoria White-Label (total vazamentos): {tot_v}")
        json.dump(resumo, open(os.path.join(SAIDA_DIR, "resumo_extracao.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
