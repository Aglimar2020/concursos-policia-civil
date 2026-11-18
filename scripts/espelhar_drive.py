#!/usr/bin/env python3
"""Cópia de reserva dos PDFs na pasta do Google Drive para computador (seção 9.5; decisão do usuário em 18/11/2026).

Copia provas/... para config/biblioteca.json → pasta_drive (mesma estrutura), só o que falta ou mudou (tamanho ou
SHA-256), e registra em dados/provas/biblioteca.json: `drive` (caminho relativo dentro da pasta do Drive) e
`drive_copiado_em`. O Drive para computador sincroniza sozinho; a pasta fica privada (nunca compartilhar: cadernos
são material da banca). Nada é apagado no Drive.

Uso: py -3 -X utf8 -I scripts/espelhar_drive.py [--simular]
"""
import datetime
import hashlib
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import biblioteca as bib  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def main():
    simular = "--simular" in sys.argv
    c = bib.conf()
    destino_raiz = c["pasta_drive"]
    drive_base = os.path.dirname(os.path.dirname(destino_raiz))  # ex.: G:/Meu Drive
    if not os.path.isdir(drive_base):
        sys.exit(f"Pasta do Drive não encontrada: {drive_base} (Drive para computador aberto?)")
    hoje = datetime.date.today().isoformat()
    reg = bib.ler_registro()
    copiados, iguais, faltam = 0, 0, []
    for r in reg.values():
        orig = os.path.join(bib.RAIZ, r["arquivo"])
        if not os.path.exists(orig):
            faltam.append(r["arquivo"])
            continue
        rel = r["arquivo"].split("/", 1)[1]  # tira o "provas/"
        dest = os.path.join(destino_raiz, *rel.split("/"))
        if os.path.exists(dest) and os.path.getsize(dest) == os.path.getsize(orig) and sha256(dest) == r.get("sha256"):
            iguais += 1
        elif simular:
            print("copiaria:", rel)
            continue
        else:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(orig, dest)
            r["drive_copiado_em"] = hoje
            copiados += 1
        r["drive"] = "concursos-policia-civil/provas/" + rel
    if not simular:
        bib.gravar_registro(reg)
    print(f"Drive ({destino_raiz}): copiados {copiados} · já iguais {iguais} · ausentes no local {len(faltam)}")
    for f in faltam:
        print("  ausente:", f)


if __name__ == "__main__":
    main()
