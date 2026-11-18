#!/usr/bin/env python3
"""Etapa E5 (18/11/2026): migra a base para o esquema da seção 9.1 (decisão do usuário).

- questoes.csv: colunas status (normal|anulada) e obs; gabarito_situacao = definitivo|preliminar|oficial;
  anuladas com gabarito X (inclui as 71 do Cebraspe que estavam como "Gabarito definitivo" e as 2 do
  PC-AM 2022 Delegado com gabarito "ANULADA").
- provas.json: ano_prova, ano_edital (+ fonte; vazio quando não há fonte), formato (inferido das letras do
  gabarito: ce | mc5 | mc4), gabarito_situacao padronizada (+ gabarito_obs para datas).
- entrada/*.csv: regenerados a partir da base no formato novo; modelo_questoes.csv atualizado.

Idempotente: linhas já no formato novo passam inalteradas.
Uso: py -3 -X utf8 -I scripts/rodadas/migrar_e5_20261118.py
"""
import csv
import json
import os
import sys
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import esquema  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(AQUI))
P = os.path.join(RAIZ, "dados", "provas")
ENT = os.path.join(RAIZ, "entrada")

CEB_LINKS = "chave (convenção AA = ano do edital) e página do concurso no Cebraspe (docs/provas_cebraspe_links.md)"
ANO_EDITAL = {  # só onde há fonte
    "PCRJ22_INSP": (2021, "CLAUDE.md 4.1: PC-RJ edital 2021, prova 2022"),
    "PCRJ22_INV": (2021, "CLAUDE.md 4.1: PC-RJ edital 2021, prova 2022"),
    "PCPR26_DEL": (2026, "dados/brutos (Radar PC-TO Delegado): edital 01/2026 da FGV"),
    "PCTO14_DEL": (2014, "dados/brutos: edital 2014 da Fundação Aroeira"),
    "PCTO14_AGT": (2014, "dados/brutos: edital 002/2014 da SSP-TO"),
}
ENTRADA = {"pcal21_agente": "PCAL21_AGT", "pcal21_escrivao": "PCAL21_ESC", "pcal22_delegado": "PCAL22_DEL",
           "pcce25_delegado": "PCCE25_DEL", "pcdf26_delegado": "PCDF26_DEL", "pces22_delegado": "PCES22_DEL",
           "pcgo16_agente": "PCGO16_AGT", "pcgo16_escrivao": "PCGO16_ESC", "pcma17_escrivao": "PCMA17_ESC",
           "pcma17_investigador": "PCMA17_INV", "pcma26_delegado": "PCMA26_DEL", "pcpb21_agente": "PCPB21_AGT",
           "pcpb21_delegado": "PCPB21_DEL", "pcpb21_escrivao": "PCPB21_ESC", "pcpe16_agente": "PCPE16_AGT",
           "pcpe16_delegado": "PCPE16_DEL", "pcpe16_escrivao": "PCPE16_ESC", "pcrj21_delegado": "PCRJ21_DEL",
           "pcro22_agente": "PCRO22_AGT", "pcro22_delegado": "PCRO22_DEL"}


def ler_csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def gravar_csv(caminho, campos, linhas):
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(linhas)


def main():
    # 1. questões
    q_path = os.path.join(P, "questoes.csv")
    antes = ler_csv(q_path)
    Q = esquema.migrar_linhas(antes)
    n_anul = sum(1 for a, b in zip(antes, Q) if b["status"] == "anulada" and a.get("gabarito_situacao") != "Anulada" and "status" not in a)
    gravar_csv(q_path, esquema.CAMPOS_Q, Q)
    print(f"questoes.csv: {len(Q)} linhas; anuladas: {sum(1 for r in Q if r['status'] == 'anulada')} "
          f"({n_anul} corrigidas nesta migração); com obs: {sum(1 for r in Q if r['obs'])}")

    # 2. provas
    por = defaultdict(list)
    for r in Q:
        por[r["prova_id"]].append(r)
    pj = os.path.join(P, "provas.json")
    with open(pj, encoding="utf-8") as f:
        provas = json.load(f)
    novas, sem_edital = [], []
    for p in provas:
        rs = por[p["id"]]
        sit_antiga = p.get("gabarito_situacao", "")
        sit = esquema.normalizar_situacao(sit_antiga)
        if sit is None:  # vazio no provas.json: usa a situação predominante das questões
            sit = max(esquema.SITUACOES, key=lambda s: sum(1 for r in rs if r["gabarito_situacao"] == s))
        if p["banca"] == "Cebraspe":
            ano_ed, fonte_ed = 2000 + int(p["id"][4:6]), CEB_LINKS
        else:
            ano_ed, fonte_ed = ANO_EDITAL.get(p["id"], (None, "não verificado"))
        if ano_ed is None:
            sem_edital.append(p["id"])
        fmt = esquema.inferir_formato(r["gabarito"] for r in rs)
        n = {}
        for k, v in p.items():  # mantém a ordem dos campos; insere os novos depois de "ano"
            if k == "gabarito_situacao":
                n[k] = sit
                obs = p.get("gabarito_obs") or (sit_antiga.strip() if sit_antiga.strip() and sit_antiga.strip().lower() != sit else "")
                if obs and normalizado_tem_info(obs, sit):
                    n["gabarito_obs"] = obs  # preserva o que já existia (idempotente)
                continue
            if k in ("ano_prova", "ano_edital", "ano_edital_fonte", "formato", "formato_fonte", "gabarito_obs"):
                continue
            n[k] = v
            if k == "ano":
                n["ano_prova"] = p.get("ano_prova", v)
                n["ano_edital"] = p.get("ano_edital", ano_ed)
                n["ano_edital_fonte"] = p.get("ano_edital_fonte", fonte_ed)
                n["formato"] = p.get("formato", fmt)
                n["formato_fonte"] = p.get("formato_fonte", "inferido das letras do gabarito" if fmt else "não verificado")
        novas.append(n)
    with open(pj, "w", encoding="utf-8", newline="\n") as f:
        json.dump(novas, f, ensure_ascii=False, indent=1)
    print(f"provas.json: {len(novas)} provas; formatos: "
          f"{ {f: sum(1 for p in novas if p['formato'] == f) for f in sorted({str(p['formato']) for p in novas})} }; "
          f"ano_edital sem fonte (lacuna): {', '.join(sem_edital)}")

    # 3. entrada/
    for nome, pid in ENTRADA.items():
        linhas = sorted(por[pid], key=lambda r: int(r["numero"]))
        gravar_csv(os.path.join(ENT, nome + ".csv"), esquema.CAMPOS_ENTRADA, linhas)
    modelo = os.path.join(ENT, "modelo_questoes.csv")
    exemplo = esquema.migrar_linhas([dict(r, prova_id="MODELO") for r in ler_csv(modelo)])
    gravar_csv(modelo, esquema.CAMPOS_ENTRADA, exemplo)
    print(f"entrada/: {len(ENTRADA)} CSVs regenerados e modelo_questoes.csv atualizado")


def normalizado_tem_info(obs, sit):
    """Guarda o texto antigo só se ele tiver informação além da situação (ex.: data do definitivo)."""
    return obs.lower() not in (sit, "gabarito " + sit)


if __name__ == "__main__":
    main()
