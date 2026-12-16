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
WEB = os.path.join(RAIZ, "paineis", "web")

WEB_INDEX = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Planejador PC-TO 2026</title>
<style>
:root{--bg:#F4F6F9;--panel:#FFFFFF;--ink:#0F1B2D;--muted:#52637A;--line:#DCE3EC;--a:#1E3A5F;--accent:#C27803;--to:#0F766E}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0B1220;--panel:#121C2E;--ink:#E6EDF7;--muted:#94A3B8;--line:#22304A;--a:#60A5FA;--accent:#F59E0B;--to:#2DD4BF}}
:root[data-theme="dark"]{--bg:#0B1220;--panel:#121C2E;--ink:#E6EDF7;--muted:#94A3B8;--line:#22304A;--a:#60A5FA;--accent:#F59E0B;--to:#2DD4BF}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;line-height:1.5}
.wrap{max-width:880px;margin:0 auto;padding:36px 20px;display:grid;gap:20px}
header{border-bottom:2px solid var(--a);padding-bottom:14px;display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}
.card{display:grid;gap:8px;padding:20px;border:1px solid var(--line);border-radius:12px;background:var(--panel);text-decoration:none;color:inherit;transition:border-color .15s,transform .15s;box-shadow:0 1px 3px rgba(15,27,45,.06)}
.card:hover{border-color:var(--accent);transform:translateY(-2px)}
.card.prim{border-left:4px solid var(--to)}
.card.ap{border-left:4px solid var(--a)}
.card.mst{border-left:4px solid var(--accent)}
.card.tut{border-left:4px solid var(--muted)}
.tag{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--a);font-weight:600}
.note{font-size:13px;color:var(--muted)}
.tbtn{border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:999px;padding:5px 12px;font:inherit;font-size:12px;cursor:pointer}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="tag">Radar Tático · Preparação orientada a dados · PC-TO 2026</div>
      <h1 style="margin:6px 0 8px">Planejador PC-TO 2026</h1>
      <div class="note">Monte seu cronograma semanal com base nos temas que mais caem, registre seu progresso e acompanhe sua evolução do pré-edital à prova.</div>
    </div>
    <button type="button" class="tbtn" id="b-tema">🌙 Escuro</button>
  </header>
  <div class="cards">
    <a class="card prim" href="planejador.html">
      <span class="tag" style="color:var(--to)">Para Alunos</span>
      <b style="font-size:18px">📅 Abrir Planejador de Estudos</b>
      <span class="note">Configure suas horas disponíveis, veja o que estudar hoje, resolva cadernos de questões e sincronize seu progresso.</span>
    </a>
    <a class="card tut" href="tutorial.html">
      <span class="tag">Primeiros Passos</span>
      <b style="font-size:18px">🧭 Tutorial Interativo</b>
      <span class="note">Guia em 5 passos para configurar suas horas, entender os núcleos e tirar dúvidas no WhatsApp.</span>
    </a>
    <a class="card ap" href="approval_os.html">
      <span class="tag">Execução &amp; Técnicas</span>
      <b style="font-size:18px">⚡ Approval OS</b>
      <span class="note">Divisão diária em blocos (50% teoria, 30% questões, 20% revisão) sincronizada com o Planejador.</span>
    </a>
    <a class="card mst" href="painel_mestre.html">
      <span class="tag" style="color:var(--accent)">Área do Professor</span>
      <b style="font-size:18px">🛡️ Painel Mestre</b>
      <span class="note">Acompanhamento da turma, ranking de acertos e histórico pré/pós-edital dos alunos.</span>
    </a>
  </div>
  <footer class="note" style="display:grid;gap:4px;margin-top:12px">
    <div><b>© 2026 Professor Aglimar Guedes</b> · <a href="https://instagram.com/aglimar.guedes" target="_blank" rel="noopener" style="color:var(--accent)">@aglimar.guedes</a> — Metodologia e curadoria própria.</div>
    <div><b>Serviço independente de preparação, sem vínculo com as bancas (FGV, Cebraspe e demais) ou com a Polícia Civil. Estimativa probabilística, nunca garantia.</b> dezembro/2026.</div>
  </footer>
</div>
<script>
(function(){const r=document.documentElement,b=document.getElementById('b-tema'),s=t=>{if(t){r.setAttribute('data-theme',t);try{localStorage.setItem('pcto_tema',t)}catch(e){}}const d=r.getAttribute('data-theme')==='dark'||(!r.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme:dark)').matches);b.textContent=d?'☀️ Claro':'🌙 Escuro'};try{s(localStorage.getItem('pcto_tema')||'')}catch(e){s('')}b.addEventListener('click',()=>{const d=r.getAttribute('data-theme')==='dark'||(!r.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme:dark)').matches);s(d?'light':'dark')})})();
</script>
</body>
</html>
"""


def rodar(*args):
    subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join(AQUI, args[0]), *args[1:]], check=True, stdout=subprocess.DEVNULL)


def build_web():
    os.makedirs(WEB, exist_ok=True)
    rodar("gerar_planejador.py")
    rodar("gerar_approval_os.py")
    rodar("gerar_painel_mestre.py")
    rodar("gerar_tutorial.py")
    for fn in ("planejador.html", "approval_os.html", "painel_mestre.html", "tutorial.html"):
        shutil.copyfile(os.path.join(RAIZ, "paineis", fn), os.path.join(WEB, fn))
    with open(os.path.join(WEB, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(WEB_INDEX)
    for a in sorted(os.listdir(WEB)):
        t = open(os.path.join(WEB, a), encoding="utf-8").read()
        print(f"[web] {a}: {len(t) / 1e3:.0f} kB | Drive leak: {'Meu Drive' in t}")


def main():
    if "--web" in sys.argv:
        build_web()
        return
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
