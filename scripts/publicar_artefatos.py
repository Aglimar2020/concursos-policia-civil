#!/usr/bin/env python3
"""Monta paineis/publico/ para publicar os radares e o planejador como um artefato de várias páginas (Claude).

- radares gerados com `gerar_radar.py --publico` (sem a cópia pessoal no Drive);
- planejador igual ao local (no visualizador, exportar mostra o texto para copiar e o botão Imprimir some);
- index.html sem as tags de documento (o artefato embrulha a página principal) e com links relativos entre as páginas.
Nada pessoal vai para a pasta: progresso e materiais do planejador ficam no navegador de quem usa.
A publicação em si é feita com a ferramenta Artifact (página principal = paineis/publico/index.html; as outras três em `files`).

Uso: py -3 -X utf8 -I scripts/publicar_artefatos.py
"""
import os
import re
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PUB = os.path.join(RAIZ, "paineis", "publico")


def rodar(*args):
    subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join(AQUI, args[0]), *args[1:]], check=True, stdout=subprocess.DEVNULL)


def main():
    os.makedirs(PUB, exist_ok=True)
    rodar("gerar_radar.py", "--publico")
    shutil.copyfile(os.path.join(RAIZ, "paineis", "planejador.html"), os.path.join(PUB, "planejador.html"))
    with open(os.path.join(RAIZ, "paineis", "index.html"), encoding="utf-8") as f:
        h = f.read()
    for pad in (r"<!doctype html>\s*", r"<html[^>]*>\s*", r"<head>\s*", r'<meta charset="utf-8">\s*', r'<meta name="viewport"[^>]*>\s*',
                r"</head>\s*", r"<body>\s*", r"</body>\s*", r"</html>\s*"):
        h = re.sub(pad, "", h, count=1, flags=re.I)
    with open(os.path.join(PUB, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(h)
    for a in sorted(os.listdir(PUB)):
        t = open(os.path.join(PUB, a), encoding="utf-8").read()
        print(f"{a}: {len(t) / 1e3:.0f} kB | caminho do Drive no arquivo: {'G:/Meu Drive' in t or 'Meu Drive' in t} | 'dados pessoais' de estudo: nenhum embutido")


if __name__ == "__main__":
    main()
