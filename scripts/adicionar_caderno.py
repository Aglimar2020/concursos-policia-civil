#!/usr/bin/env python3
"""Inclui um caderno de prova já classificado na base e atualiza o painel.

Entrada: um CSV com UMA linha por questão (modelo em entrada/modelo_questoes.csv):
  numero, disciplina, subtema, assunto, gabarito, gabarito_situacao (definitivo/preliminar/oficial), status (normal/anulada), obs
Guarde só a classificação e o gabarito. Não cole enunciados.

O script:
  1. valida o CSV (números únicos, disciplinas conhecidas, gabarito preenchido);
  2. troca as linhas dessa prova em dados/provas/questoes.csv, no mesmo lugar do arquivo (pode rodar de novo);
  3. cria/atualiza a prova em dados/provas/provas.json, preservando os campos que já existiam
     (observacao, peso_no_radar, uso, links não informados) e com peso de cargo por banca;
  4. refaz a contagem por disciplina em dados/provas/estrutura.csv;
  5. se --edital-id for dado, marca o caderno como disponivel_confirmado em editais.json;
  6. regera paineis/painel_editais.html.

Exemplo (PC-MA Delegado, depois de 01/11/2026):
  py -3 -X utf8 -I scripts/adicionar_caderno.py entrada/pcma26_delegado.csv `
      --prova-id PCMA26_DEL --banca Cebraspe --uf MA --ano 2026 `
      --cargo Delegado --grupo-cargo delegado --nome "PC-MA – Delegado de Polícia Civil" `
      --url-caderno https://... --url-gabarito https://... `
      --gabarito-situacao preliminar --edital-id PCMA26_DEL
"""
import argparse
import csv
import json
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")
P = os.path.join(D, "provas")
CAMPOS_E = ["prova_id", "banca", "grupo_cargo", "disciplina", "n_questoes", "fonte_oficial"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import configuracao as cfg  # noqa: E402  (pesos de cargo em config/pesos_cargo.json, com exceções por banca)
import esquema  # noqa: E402  (colunas e regras da seção 9.1)

CAMPOS_Q = esquema.CAMPOS_Q


def peso_cargo(banca, grupo):
    return cfg.peso_cargo(banca, grupo)


def substituir_no_lugar(linhas, chave, valor, novas):
    """Troca as linhas com linhas[i][chave] == valor por `novas`, na posição da primeira delas
    (ou no fim, se a prova é nova). Mantém a ordem do arquivo para o diff mostrar só o que mudou."""
    pos = next((i for i, r in enumerate(linhas) if r[chave] == valor), None)
    resto = [r for r in linhas if r[chave] != valor]
    if pos is None:
        return resto + novas
    return resto[:pos] + novas + resto[pos:]


def ler_csv(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def validar(linhas, conhecidas, total_esperado):
    erros, avisos = [], []
    obrig = ["numero", "disciplina", "assunto", "gabarito"]
    if not linhas:
        erros.append("CSV vazio")
        return erros, avisos
    for c in obrig:
        if c not in linhas[0]:
            erros.append(f"coluna ausente: {c}")
    if erros:
        return erros, avisos
    nums = []
    for i, l in enumerate(linhas, start=2):
        try:
            nums.append(int(l["numero"]))
        except ValueError:
            erros.append(f"linha {i}: numero inválido ({l['numero']!r})")
        if l["disciplina"] not in conhecidas:
            avisos.append(f"linha {i}: disciplina nova {l['disciplina']!r} (cadastre em dados/disciplinas.json)")
        if not (l.get("gabarito") or "").strip():
            avisos.append(f"linha {i}: gabarito vazio (questão {l['numero']})")
        sit = l.get("gabarito_situacao") or ""
        if sit and esquema.normalizar_situacao(sit) is None and not esquema.eh_anulada(l.get("gabarito"), sit):
            erros.append(f"linha {i}: gabarito_situacao inválida ({sit!r}); use definitivo, preliminar ou oficial")
        if l.get("status") and l["status"] not in esquema.STATUS:
            erros.append(f"linha {i}: status inválido ({l['status']!r}); use normal ou anulada")
        if l.get("status") == "anulada" and (l.get("gabarito") or "").strip().upper() not in ("X", "ANULADA"):
            erros.append(f"linha {i}: questão anulada deve ter gabarito X")
        if len(l.get("assunto", "")) > 200:
            avisos.append(f"linha {i}: assunto muito longo; parece enunciado colado. Guarde só a classificação.")
    if len(nums) != len(set(nums)):
        erros.append("há números de questão repetidos")
    if total_esperado and len(linhas) != total_esperado:
        avisos.append(f"{len(linhas)} questões no CSV, mas a prova tem {total_esperado}")
    return erros, avisos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--prova-id", required=True)
    ap.add_argument("--banca", required=True)
    ap.add_argument("--uf", required=True)
    ap.add_argument("--ano", type=int, required=True, help="ano de APLICAÇÃO da prova (vira ano e ano_prova)")
    ap.add_argument("--ano-edital", type=int, default=None, help="ano do edital (se conhecido; senão fica como lacuna)")
    ap.add_argument("--formato", choices=["ce", "mc5", "mc4"], default=None, help="padrão: inferido das letras do gabarito")
    ap.add_argument("--cargo", required=True, help="nome do cargo, ex.: Delegado")
    ap.add_argument("--grupo-cargo", required=True, choices=cfg.grupos_cargo())
    ap.add_argument("--nome", required=True)
    ap.add_argument("--total", type=int, default=0, help="nº de questões da prova (para conferir)")
    ap.add_argument("--url-caderno", default="")
    ap.add_argument("--url-gabarito", default="")
    ap.add_argument("--gabarito-situacao", default="preliminar", help="definitivo | preliminar | oficial")
    ap.add_argument("--fonte-oficial", choices=["sim", "nao"], default="sim")
    ap.add_argument("--edital-id", default="")
    ap.add_argument("--sem-painel", action="store_true")
    a = ap.parse_args()
    a.gabarito_situacao = esquema.normalizar_situacao(a.gabarito_situacao)
    if a.gabarito_situacao is None:
        ap.error("--gabarito-situacao deve ser definitivo, preliminar ou oficial")

    with open(os.path.join(D, "disciplinas.json"), encoding="utf-8") as f:
        conhecidas = {x["codigo"] for x in json.load(f)}
    linhas = ler_csv(a.csv)
    erros, avisos = validar(linhas, conhecidas, a.total)
    tax_path = os.path.join(RAIZ, "config", "taxonomia.json")
    if os.path.exists(tax_path):  # seção 7: subtema novo só entra por decisão registrada
        with open(tax_path, encoding="utf-8") as f:
            tx = json.load(f)["disciplinas"]
        for i, l in enumerate(linhas, start=2):
            v = tx.get(l["disciplina"], {}).get("assuntos", {})
            nomes = set(v) | {x for a_ in v.values() for x in a_.get("sinonimos", [])}
            if l.get("subtema") and l["subtema"] not in nomes:
                avisos.append(f"linha {i}: subtema fora de config/taxonomia.json: {l['disciplina']}/{l['subtema']!r} "
                              "(use um existente ou registre a decisão e inclua na taxonomia)")
    for w in avisos:
        print("AVISO:", w)
    if erros:
        for e in erros:
            print("ERRO:", e)
        sys.exit(1)

    # questões: substitui as da mesma prova
    q_path = os.path.join(P, "questoes.csv")
    existentes = ler_csv(q_path)
    novas = []
    for l in sorted(linhas, key=lambda x: int(x["numero"])):
        anulada = l.get("status") == "anulada" or esquema.eh_anulada(l.get("gabarito"), l.get("gabarito_situacao"))
        novas.append({"prova_id": a.prova_id, "banca": a.banca, "uf": a.uf, "ano": a.ano, "grupo_cargo": a.grupo_cargo,
                      "numero": int(l["numero"]), "disciplina": l["disciplina"], "subtema": l.get("subtema", ""),
                      "assunto": l["assunto"], "gabarito": esquema.ANULADA_GAB if anulada else (l.get("gabarito") or "").strip(),
                      "gabarito_situacao": esquema.normalizar_situacao(l.get("gabarito_situacao")) or a.gabarito_situacao,
                      "status": "anulada" if anulada else "normal", "obs": (l.get("obs") or "").strip()})
    formato = a.formato or esquema.inferir_formato(q["gabarito"] for q in novas)
    with open(q_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_Q)
        w.writeheader()
        w.writerows(substituir_no_lugar(existentes, "prova_id", a.prova_id, novas))

    # provas.json: se a prova já existe, parte do registro atual e só atualiza o que veio nos argumentos,
    # preservando observacao, peso_no_radar, uso, radares_de_origem, url_pagina e os links não informados.
    pj = os.path.join(P, "provas.json")
    with open(pj, encoding="utf-8") as f:
        provas = json.load(f)
    antigo = next((p for p in provas if p["id"] == a.prova_id), None)
    if antigo is None:
        reg = {"id": a.prova_id, "banca": a.banca, "uf": a.uf, "ano": a.ano, "ano_prova": a.ano, "ano_edital": a.ano_edital,
               "ano_edital_fonte": "informado em --ano-edital" if a.ano_edital else "não verificado",
               "formato": formato, "formato_fonte": "informado em --formato" if a.formato else "inferido das letras do gabarito",
               "nome": a.nome, "cargo": a.cargo,
               "grupo_cargo": a.grupo_cargo, "n_questoes": len(novas), "uso": "completa",
               "peso_cargo": peso_cargo(a.banca, a.grupo_cargo), "peso_no_radar": {}, "gabarito_situacao": a.gabarito_situacao,
               "url_caderno": a.url_caderno, "url_gabarito": a.url_gabarito, "url_pagina": "",
               "fonte_oficial": a.fonte_oficial == "sim", "radares_de_origem": ["entrada_manual"]}
        provas.append(reg)
    else:
        reg = dict(antigo)
        reg.update({"banca": a.banca, "uf": a.uf, "ano": a.ano, "ano_prova": a.ano, "formato": formato,
                    "nome": a.nome, "cargo": a.cargo, "grupo_cargo": a.grupo_cargo,
                    "n_questoes": len(novas), "peso_cargo": peso_cargo(a.banca, a.grupo_cargo),
                    "gabarito_situacao": a.gabarito_situacao, "fonte_oficial": a.fonte_oficial == "sim"})
        if a.formato:
            reg["formato_fonte"] = "informado em --formato"
        if a.ano_edital:
            reg["ano_edital"], reg["ano_edital_fonte"] = a.ano_edital, "informado em --ano-edital"
        if a.url_caderno:
            reg["url_caderno"] = a.url_caderno
        if a.url_gabarito:
            reg["url_gabarito"] = a.url_gabarito
        mudou = [k for k in reg if reg[k] != antigo.get(k)]
        if mudou:
            print("provas.json:", a.prova_id, "campos alterados:", ", ".join(mudou))
        provas[provas.index(antigo)] = reg
    with open(pj, "w", encoding="utf-8", newline="\n") as f:
        json.dump(provas, f, ensure_ascii=False, indent=1)

    # estrutura por disciplina
    e_path = os.path.join(P, "estrutura.csv")
    cont = {}
    for q in novas:
        cont[q["disciplina"]] = cont.get(q["disciplina"], 0) + 1
    novas_e = [{"prova_id": a.prova_id, "banca": a.banca, "grupo_cargo": a.grupo_cargo, "disciplina": dc,
                "n_questoes": nq, "fonte_oficial": "True" if a.fonte_oficial == "sim" else "False"} for dc, nq in cont.items()]
    est = substituir_no_lugar(ler_csv(e_path), "prova_id", a.prova_id, novas_e)
    with open(e_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_E)
        w.writeheader()
        w.writerows(est)

    # editais.json
    if a.edital_id:
        ej = os.path.join(D, "editais.json")
        with open(ej, encoding="utf-8") as f:
            ed = json.load(f)
        achou = False
        for e in ed["editais"]:
            if e["id"] == a.edital_id:
                achou = True
                e["caderno"] = {"status": "disponivel_confirmado", "url": a.url_caderno,
                                "nota": f"Caderno incluído e classificado na base ({len(novas)} questões). {a.gabarito_situacao}."}
                if e["status"] in ("prova_marcada", "inscricoes_encerradas"):
                    e["status"] = "prova_realizada"
        if not achou:
            print("AVISO: edital-id não encontrado em editais.json:", a.edital_id)
        with open(ej, "w", encoding="utf-8", newline="\n") as f:
            json.dump(ed, f, ensure_ascii=False, indent=1)

    print(f"OK: {a.prova_id}: {len(novas)} questões, {len(cont)} disciplinas")
    if not a.sem_painel:
        subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "scripts", "gerar_painel_editais.py")], check=True)


if __name__ == "__main__":
    main()
