#!/usr/bin/env python3
"""Baixa os cadernos e gabaritos listados na biblioteca (seção 9.5), só de domínios oficiais (config/biblioteca.json).

- Destino: provas/<banca>/<grupo de cargo>/<ano da prova>/<prova>/ (fora do git).
- Arquivo já presente não é baixado de novo (só tem tamanho e hash registrados).
- Confere que o conteúdo é PDF (%PDF) antes de gravar; grava em .part e renomeia.
- Registra em dados/provas/biblioteca.json: bytes, sha256, baixado_em; relata o que não conseguiu.

Uso: py -3 -X utf8 -I scripts/baixar_provas.py [--simular] [--prova ID ...]
"""
import datetime
import hashlib
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca as bib  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def baixar(url):
    c = bib.conf()
    req = urllib.request.Request(url, headers={"User-Agent": c["user_agent"]})
    with urllib.request.urlopen(req, timeout=c["timeout_s"]) as r:
        return r.read()


def main():
    simular = "--simular" in sys.argv
    filtro = set(sys.argv[sys.argv.index("--prova") + 1:]) if "--prova" in sys.argv else None
    hoje = datetime.date.today().isoformat()
    reg = bib.ler_registro()
    cache, falhas, novos, ja = {}, [], 0, 0
    for a in bib.arquivos():
        if filtro and a["prova_id"] not in filtro:
            continue
        r = reg.get((a["prova_id"], a["url"]), {})
        r.update(a)
        destino = os.path.join(bib.RAIZ, a["arquivo"])
        if not bib.dominio_ok(a["url"]):
            falhas.append((a["prova_id"], a["url"], "domínio fora da lista oficial"))
            continue
        if os.path.exists(destino):
            ja += 1
        elif simular:
            print("baixaria:", a["arquivo"], "<-", a["url"])
            continue
        else:
            try:
                dados = cache.get(a["url"]) or baixar(a["url"])
            except Exception as e:  # noqa: BLE001 (relatar e seguir)
                falhas.append((a["prova_id"], a["url"], str(e)[:80]))
                continue
            if not dados.startswith(b"%PDF"):
                falhas.append((a["prova_id"], a["url"], "conteúdo não é PDF"))
                continue
            cache[a["url"]] = dados
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            with open(destino + ".part", "wb") as f:
                f.write(dados)
            os.replace(destino + ".part", destino)
            r["baixado_em"] = hoje
            novos += 1
            print(f"baixado: {a['arquivo']} ({len(dados) / 1e3:.0f} kB)")
        r["bytes"] = os.path.getsize(destino)
        r["sha256"] = sha256(destino)
        r.setdefault("baixado_em", "anterior à E10 (E8, 18/11/2026)")
        reg[(a["prova_id"], a["url"])] = r
    if not simular:
        if not filtro:  # tira do registro o que a base não lista mais (o PDF local fica)
            atuais = {(a["prova_id"], a["url"]) for a in bib.arquivos()}
            for k in [k for k in reg if k not in atuais]:
                print("fora da base (registro removido):", *k)
                del reg[k]
        bib.gravar_registro(reg)
    print(f"\nNovos: {novos} · já presentes: {ja} · falhas: {len(falhas)}")
    for f in falhas:
        print("  FALHA", *f)
    sem = [p["id"] for p in bib.provas_lista() if not bib.partes(p)]
    if sem:
        print("Sem link de caderno na base (colocar à mão, se houver fonte):", ", ".join(sem))


if __name__ == "__main__":
    main()
