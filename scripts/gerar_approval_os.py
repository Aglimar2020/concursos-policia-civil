#!/usr/bin/env python3
"""Gera o painel Approval OS autossuficiente a partir do Planejador gerado."""
import json
import os
import re
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS)
import configuracao as cfg
RAIZ = cfg.RAIZ


def extract(pattern, text, label):
    match = re.search(pattern, text, re.S)
    if not match:
        raise ValueError(f"Não encontrei {label} no arquivo de origem.")
    return match.group(1)


def main():
    planner_path = os.path.join(RAIZ, "paineis", "planejador.html")
    with open(planner_path, encoding="utf-8") as file:
        planner = file.read()

    data = extract(r'<script type="application/json" id="dados">(.*?)</script>', planner, "JSON D do Planejador")
    json.loads(data.replace("<\\/", "</"))
    base_css = extract(r'<style id="base-css">(.*?)</style>', planner, "CSS base do Planejador")

    with open(os.path.join(SCRIPTS, "approval_os_modelo.html"), encoding="utf-8") as file:
        html = file.read()
    replacements = {
        "__DATA__": data,
        "__BASE_CSS__": base_css,
    }
    for marker, filename in (
        ("__APPROVAL_SCHEMA__", "approval-schema.js"),
        ("__APPROVAL_TECHNIQUES__", "approval-techniques.js"),
        ("__APPROVAL_ENGINE__", "approval-engine.js"),
    ):
        with open(os.path.join(SCRIPTS, filename), encoding="utf-8") as file:
            replacements[marker] = file.read()
    for marker, value in replacements.items():
        html = html.replace(marker, value)

    output = os.path.join(RAIZ, "paineis", "approval_os.html")
    with open(output, "w", encoding="utf-8", newline="\n") as file:
        file.write(html)
    print(f"{output} ({os.path.getsize(output)} bytes)")


if __name__ == "__main__":
    main()
