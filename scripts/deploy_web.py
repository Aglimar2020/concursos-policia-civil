#!/usr/bin/env python3
"""Gera paineis/web/ e publica na Cloudflare (Workers Static Assets) em um comando.

Antes da primeira vez, autentique-se uma única vez com:
  npx wrangler login

Uso:
  py -3 -X utf8 -I scripts/deploy_web.py
"""
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)


def main():
    subprocess.run(
        [sys.executable, "-X", "utf8", "-I", os.path.join(AQUI, "publicar_artefatos.py"), "--web"],
        cwd=RAIZ,
        check=True,
    )
    ini = os.path.join(RAIZ, "paineis", "web", "desktop.ini")
    if os.path.exists(ini):
        os.remove(ini)
    npx = shutil.which("npx.cmd") or shutil.which("npx") or "npx"
    subprocess.run([npx, "--yes", "wrangler", "deploy"], cwd=RAIZ, check=True)


if __name__ == "__main__":
    main()
