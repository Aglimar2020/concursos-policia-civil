"""Esquema das questões e provas (seção 9.1 do CLAUDE.md), com as regras de conversão do formato antigo.

questoes.csv: prova_id, banca, uf, ano (= ano da prova), grupo_cargo, numero, disciplina, subtema, assunto,
              gabarito, gabarito_situacao, status, obs
  gabarito_situacao  definitivo | preliminar | oficial
                     ("oficial" = gabarito publicado pela banca sem indicação de definitivo; não verificado)
  status             normal | anulada   (anulada: gabarito X; continua contando no total e na disciplina,
                                         sai só da conferência de gabarito)
  obs                nota de classificação (ex.: "Assunto aproximado (ordem incerta)"); vazio se não houver
"""

CAMPOS_Q = ["prova_id", "banca", "uf", "ano", "grupo_cargo", "numero", "disciplina", "subtema", "assunto",
            "gabarito", "gabarito_situacao", "status", "obs"]
CAMPOS_ENTRADA = ["numero", "disciplina", "subtema", "assunto", "gabarito", "gabarito_situacao", "status", "obs"]
SITUACOES = ("definitivo", "preliminar", "oficial")
STATUS = ("normal", "anulada")
ANULADA_GAB = "X"

# textos antigos que eram notas de classificação, não situação do gabarito
NOTAS_ANTIGAS = ("Assunto aproximado (ordem incerta)",
                 "Regional do Piauí: só referência de estilo, fora do ranking")


def normalizar_situacao(texto):
    """Texto antigo -> definitivo | preliminar | oficial; None se o texto não diz a situação (anulada, nota)."""
    t = (texto or "").strip().lower()
    if t in SITUACOES:
        return t
    if "definitivo" in t:
        return "definitivo"
    if "preliminar" in t:
        return "preliminar"
    if "oficial" in t:
        return "oficial"
    return None


def eh_anulada(gabarito, situacao_antiga=""):
    g = (gabarito or "").strip().upper()
    return g in ("X", "ANULADA") or (situacao_antiga or "").strip().lower() == "anulada"


def migrar_linhas(linhas):
    """Converte linhas no formato antigo (gabarito_situacao textual, sem status/obs) para o novo.
    A situação das linhas que não a informam (anuladas, notas) vem da situação predominante da mesma prova.
    Linhas já no formato novo passam inalteradas."""
    from collections import Counter, defaultdict
    pred = defaultdict(Counter)
    for r in linhas:
        s = normalizar_situacao(r.get("gabarito_situacao"))
        if s:
            pred[r["prova_id"]][s] += 1
    saida = []
    for r in linhas:
        n = dict(r)
        antiga = r.get("gabarito_situacao", "")
        if "status" not in r:
            anulada = eh_anulada(r.get("gabarito"), antiga)
            n["status"] = "anulada" if anulada else "normal"
            if anulada:
                n["gabarito"] = ANULADA_GAB
            n["obs"] = antiga if antiga in NOTAS_ANTIGAS else ""
        s = normalizar_situacao(antiga)
        if s is None:
            if not pred[r["prova_id"]]:
                raise ValueError(f"{r['prova_id']} q{r['numero']}: situação do gabarito indeterminada ({antiga!r})")
            s = pred[r["prova_id"]].most_common(1)[0][0]
        n["gabarito_situacao"] = s
        saida.append({c: n.get(c, "") for c in CAMPOS_Q})
    return saida


def inferir_formato(gabaritos):
    """Formato pela faixa de letras do gabarito (anuladas ignoradas): ce | mc5 | mc4 | None."""
    letras = {(g or "").strip().upper() for g in gabaritos} - {"X", "ANULADA", ""}
    if not letras:
        return None
    if letras <= {"C", "E"} and len(letras) == 2:
        return "ce"
    if letras <= set("ABCDE") and "E" in letras:
        return "mc5"
    if letras <= set("ABCD") and "D" in letras:
        return "mc4"
    return None
