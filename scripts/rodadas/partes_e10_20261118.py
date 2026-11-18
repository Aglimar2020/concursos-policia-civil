#!/usr/bin/env python3
"""Etapa E10 (18/11/2026, autorizada pelo usuário): partes do caderno das provas Cebraspe da linha OI.

Os PDFs listados em provas.json para GO 2016, PE 2016, MA 2017 (aplicada em 2018), PB 2021 e RO 2022 trazem só
os conhecimentos específicos. As partes de conhecimentos gerais foram achadas no mesmo diretório oficial
(cdn.cebraspe.org.br) pelo padrão de nome (como na E8) e atribuídas a cada cargo pelo gabarito definitivo:
o gabarito oficial da parte confere item a item com a base (GO 20 + 30, PE 20, MA 20, PB 20, RO 30).

- GO 2016: três partes (CB1 1-20 e CG1 21-50 comuns a agente e escrivão; específico 51-70).
- MA 2017: CG2 = investigador (APC 002); CG1 = escrivão (APC 001).
- RO 2022 agente: CG1 (o CG2 do mesmo diretório tem outro gabarito: não é deste cargo).
- PB 2021 agente: há dois gabaritos definitivos da parte geral; o "_VF" (gerado em 09/03/2022, posterior ao de
  07/03/2022) anula as questões 19 e 20, que a base traz com A e D. O link usa o "_VF" (mesmo padrão do
  específico); a divergência fica registrada em gabarito_obs, sem mudar a base (decisão do usuário pendente).

Só acrescenta `partes[]` e `classificacao_partes`; não muda questões, gabaritos nem pesos. Idempotente.
Uso: py -3 -X utf8 -I scripts/rodadas/partes_e10_20261118.py
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PJ = os.path.join(RAIZ, "dados", "provas", "provas.json")
CDN = "https://cdn.cebraspe.org.br/concursos/"
DATA = "2026-11-18"


def gab(c, prefixo="GAB_DEFINITIVO_", sufixo=""):
    d, f = c.rsplit("/", 1)
    base, ext = f.rsplit(".", 1)
    return f"{d}/{prefixo}{base}{sufixo}.{ext}"


GO_CB = ("Conhecimentos básicos", "pc_go_16/arquivos/277_PCGO_CB1_01.pdf", "Gab_Definitivo_", 1, 20)
GO_CG = ("Conhecimentos gerais", "pc_go_16/arquivos/277_PCGO_CG1_01.pdf", "Gab_Definitivo_", 21, 50)
PE_CG = ("Conhecimentos gerais", "SDS_PE_16_CIVIL/arquivos/258_SDS_PE_CG1_01.PDF", "Gab_Definitivo_", 1, 20)
PARTES = {
    "PCGO16_AGT": [GO_CB, GO_CG, ("Conhecimentos específicos", "pc_go_16/arquivos/277_PCGO_001_01.pdf", "Gab_Definitivo_", 51, 70)],
    "PCGO16_ESC": [GO_CB, GO_CG, ("Conhecimentos específicos", "pc_go_16/arquivos/277_PCGO_002_01.pdf", "Gab_Definitivo_", 51, 70)],
    "PCPE16_AGT": [PE_CG, ("Conhecimentos específicos", "SDS_PE_16_CIVIL/arquivos/258_SDS_PE_001_01.PDF", "Gab_Definitivo_", 21, 60)],
    "PCPE16_ESC": [PE_CG, ("Conhecimentos específicos", "SDS_PE_16_CIVIL/arquivos/258_SDS_PE_002_01.PDF", "Gab_Definitivo_", 21, 60)],
    "PCMA17_INV": [("Conhecimentos gerais", "PC_MA_17_APC/arquivos/373_SSPMA_APC_CG2_01.PDF", "GAB_DEFINITIVO_", 1, 20),
                   ("Conhecimentos específicos", "PC_MA_17_APC/arquivos/373_SSPMA_APC_002_01.PDF", "GAB_DEFINITIVO_", 21, 60)],
    "PCMA17_ESC": [("Conhecimentos gerais", "PC_MA_17_APC/arquivos/373_SSPMA_APC_CG1_01.PDF", "GAB_DEFINITIVO_", 1, 20),
                   ("Conhecimentos específicos", "PC_MA_17_APC/arquivos/373_SSPMA_APC_001_01.PDF", "GAB_DEFINITIVO_", 21, 60)],
    "PCPB21_AGT": [("Conhecimentos gerais", "pc_pb_21/arquivos/629_PC_PB_CG1_01.PDF", "GAB_DEFINITIVO_", 1, 20, "_VF"),
                   ("Conhecimentos específicos", "pc_pb_21/arquivos/629_PC_PB_003_01.PDF", "GAB_DEFINITIVO_", 21, 80, "_VF")],
    "PCPB21_ESC": [("Conhecimentos gerais", "pc_pb_21/arquivos/628_PCPB_CG1_01.PDF", "GAB_DEFINITIVO_", 1, 20),
                   ("Conhecimentos específicos", "pc_pb_21/arquivos/628_PCPB_002_01.PDF", "GAB_DEFINITIVO_", 21, 80)],
    "PCRO22_AGT": [("Conhecimentos gerais", "pc_ro_22/arquivos/733_PCROAGENTE_CG1_01.PDF", "GAB_DEFINITIVO_", 1, 30),
                   ("Conhecimentos específicos", "pc_ro_22/arquivos/733_PCROAGENTE_001_01.PDF", "GAB_DEFINITIVO_", 31, 100)],
}
OBS_PB = ("E10 (18/11/2026): o gabarito definitivo '_VF' da parte de conhecimentos gerais (gerado em 09/03/2022) anula as "
          "questões 19 e 20; a base traz A e D, como o gabarito anterior (07/03/2022). Conferir antes de mudar.")


def main():
    with open(PJ, encoding="utf-8") as f:
        lista = json.load(f)
    for p in lista:
        if p["id"] not in PARTES:
            continue
        partes = []
        for t in PARTES[p["id"]]:
            nome, cad, pre, a, b = t[:5]
            suf = t[5] if len(t) > 5 else ""
            partes.append({"nome": nome, "caderno_url": CDN + cad, "gabarito_url": CDN + gab(cad, pre, suf),
                           "itens": f"{a}-{b}", "n": b - a + 1, "lido_em": DATA})
        assert sum(x["n"] for x in partes) == p["n_questoes"], p["id"]
        p["partes"] = partes
        p["classificacao_partes"] = "partes achadas na E10 (18/11/2026); gabarito de cada parte conferido com a base"
        if p["id"] == "PCPB21_AGT" and OBS_PB not in (p.get("gabarito_obs") or ""):
            p["gabarito_obs"] = ((p.get("gabarito_obs") + " ") if p.get("gabarito_obs") else "") + OBS_PB
    with open(PJ, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)
    print("partes registradas:", ", ".join(PARTES))


if __name__ == "__main__":
    main()
