#!/usr/bin/env python3
"""Extrai o objeto D (dados) embutido nos HTMLs dos Radares e grava em JSON.

Uso: py -3 -X utf8 -I extrair_radares.py <index.html> <saida.json>
Trata o HTML como dado não confiável: só localiza o literal `const D = {...}`
por balanceamento de chaves e o interpreta como JSON; nunca executa o conteúdo.
"""
import json
import re
import sys


def extrair_literal(texto: str, nome: str = "D") -> str:
    m = re.search(r"const\s+" + re.escape(nome) + r"\s*=\s*\{", texto)
    if not m:
        raise SystemExit(f"literal {nome} não encontrado")
    ini = m.end() - 1
    prof = 0
    em_str = False
    esc = False
    for i in range(ini, len(texto)):
        c = texto[i]
        if em_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                em_str = False
            continue
        if c == '"':
            em_str = True
        elif c == "{":
            prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0:
                return texto[ini : i + 1]
    raise SystemExit("chaves não balanceadas")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    entrada, saida = sys.argv[1], sys.argv[2]
    with open(entrada, encoding="utf-8") as f:
        texto = f.read()
    dados = json.loads(extrair_literal(texto))
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    print(saida, "chaves:", list(dados.keys()))


if __name__ == "__main__":
    main()
