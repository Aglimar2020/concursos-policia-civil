#!/usr/bin/env python3
"""Gera os radares multibanca (HTML autossuficiente, abre sem internet).

  py -3 -X utf8 -I scripts/gerar_radar_multibanca.py                      # os dois
  py -3 -X utf8 -I scripts/gerar_radar_multibanca.py delegado
  py -3 -X utf8 -I scripts/gerar_radar_multibanca.py oficial_investigador

Rode antes scripts/construir_cenarios.py. Saídas em paineis/.
Seções: estado e cenário, ranking de disciplinas, comparação entre bancas,
mapa de calor disciplina x concurso, panorama de temas com a frequência em cada
concurso, temas cobrados por concurso (banco de questões), plano de horas,
conteúdo local e cobertura.
"""
import csv
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(RAIZ, "dados")


def js(*p):
    with open(os.path.join(D, *p), encoding="utf-8") as f:
        return json.load(f)


def csv_rows(*p):
    with open(os.path.join(D, *p), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


CONFIG = {
    "delegado": {
        "titulo": "Radar Delegado multibanca",
        "eyebrow": "Polícia Civil · Delegado · análise preditiva por banca e cenário",
        "saida": "radar_delegado_multibanca.html",
        "cenarios": "cenarios_banca.json",
        "ranking": "assuntos_delegado.json",
        "grupos": ["delegado"],
        "radar_peso": "delegado",
        "ufs": [["TO", "Tocantins (PC-TO): hipótese Cebraspe 70% + FGV 30%", "PCTO_HIPOTESE"], ["MA", "Maranhão (prova já aplicada)", "CEBRASPE_MA26"], ["AP", "Amapá", "CESGRANRIO_AP26"],
                ["CE", "Ceará (prova já aplicada)", "CEBRASPE_CE25"], ["RJ", "Rio de Janeiro (Cebraspe, aplicada)", "CEBRASPE_RJ22"], ["ES", "Espírito Santo (Cebraspe, aplicada)", "CEBRASPE_ES22"],
                ["PB", "Paraíba (prova já aplicada)", "CEBRASPE_PB22"], ["AL", "Alagoas (prova já aplicada)", "CEBRASPE_AL23"], ["RO", "Rondônia (prova já aplicada)", "CEBRASPE_RO22"],
                ["BA", "Bahia", "AOCP_BA26"], ["PE", "Pernambuco", "CEBRASPE_PE26"], ["PR", "Paraná", "FGV_PR26"],
                ["DF", "Distrito Federal (prova já aplicada)", "CEBRASPE_DF26"], ["MG", "Minas Gerais", "FGV_GERAL"], ["PI", "Piauí", "FGV_GERAL"],
                ["AM", "Amazonas", "FGV_GERAL"], ["RN", "Rio Grande do Norte", "FGV_GERAL"], ["OUT", "Outro estado", "FGV_GERAL"]],
        "completos": ["FGV_GERAL", "CEBRASPE_MEDIA", "CEBRASPE_PE26", "CESGRANRIO_AP26"],
        "comparar": ["PCTO_HIPOTESE", "CEBRASPE", "CEBRASPE_RECENTE", "FGV_GERAL", "FGV_PR26", "CEBRASPE_MEDIA", "CEBRASPE_MA26", "CEBRASPE_DF26", "CEBRASPE_CE25", "CEBRASPE_AL23", "CEBRASPE_RJ22", "CEBRASPE_ES22", "CEBRASPE_PB22", "CEBRASPE_RO22", "CEBRASPE_PE16", "CEBRASPE_PE26", "CESGRANRIO_AP26", "AROEIRA_TO14"],
        "padrao_misto": "Média ponderada das estruturas completas de FGV, Cebraspe (média de 9 provas aplicadas de Delegado; PC-PE 2026, edital) e Cesgranrio (PC-AP, edital). A Aroeira 2014 fica fora de qualquer cálculo (decisão de 18/11/2026) e a AOCP também (sem divisão por disciplina).",
        "nota_local": "No Tocantins, o estatuto vigente da Polícia Civil é a Lei 3.461/2019 (decisão de 17/11/2026); a Lei 1.818/2007 (servidores civis) não entra. O edital de 2014 cobrou o estatuto da época (Lei 1.654/2006, 6 questões) e conhecimentos do TO (6 questões). Para Delegado, o TR cita a Lei federal 14.735/2023 e a Lei estadual 2.314/2010 (red. Lei 4.948/2025): conferir no edital. Legislação Institucional e Conhecimentos Regionais: se o edital cobrar.",
        "cobertura": [
            ["FGV", "PR 2026 (aplicada em 11/10/2026), MG 2025, PI 2025, AM 2022, RN 2021", "5 provas com questões classificadas e gabarito (PR 2026 com gabarito definitivo de 11/11/2026)", "Novas provas"],
            ["Cebraspe", "9 provas aplicadas de Delegado: MA 2026, DF 2026, CE 2025, AL 2023, RJ 2022, ES 2022, PB 2022, RO 2022, PE 2016; PE 2026 (prova 14/03/2027)", "Cadernos completos classificados (80 a 120 questões) com gabarito definitivo, exceto MA 2026 (preliminar). PE 2026: estrutura do edital oficial. PC-AL 2023: caderno e gabarito definitivo lidos na página pc_al_22_delegado (120 itens certo/errado, 6 anulados). Sem caderno publicado: PC-PE 2023/24 (só gabaritos)", "Gabarito definitivo do MA; caderno do PE 2026 e da PC-TO"],
            ["Cesgranrio", "AP 2026 (prova 06/12/2026)", "Estrutura do edital oficial (80 questões, 10 itens), lida no portal da banca", "Caderno após 06/12"],
            ["Instituto AOCP", "BA 2026 (prova 06/12/2026)", "Edital oficial confirmado; 100 questões; divisão por disciplina não lida", "Divisão por disciplina e caderno"],
            ["Idecan", "AC 2026 (banca definida em 22/10/2026)", "Nada", "Edital"],
            ["Vunesp", "Nenhum concurso de Delegado aberto acompanhado", "Nada", "Só se surgir concurso novo"],
            ["Fundação Aroeira (TO)", "TO 2014", "Estrutura e questões classificadas de 1 prova; fora de qualquer cálculo, só referência de conteúdo local", "Banca de 2026: Cebraspe (contratado)"]],
    },
    "oficial_investigador": {
        "titulo": "Radar Oficial Investigador multibanca",
        "eyebrow": "Polícia Civil · Oficial Investigador, agente, investigador e inspetor · por banca e cenário",
        "saida": "radar_oficial_investigador_multibanca.html",
        "cenarios": "cenarios_banca_oi.json",
        "ranking": "assuntos_policia_civil.json",
        "grupos": ["investigador_agente", "escrivao", "papiloscopista", "policia_judicial"],
        "radar_peso": "policia_civil",
        "ufs": [["TO", "Tocantins (PC-TO): hipótese Cebraspe 90% + FGV 10%", "PCTO_HIPOTESE_OI"], ["MA", "Maranhão", "CEBRASPE_MA26_OI"], ["PR", "Paraná (agente)", "FGV_PR26_OI"],
                ["RJ", "Rio de Janeiro", "FGV_RJ26_OI"], ["AP", "Amapá", "CESGRANRIO_AP26_OI"], ["BA", "Bahia", "FGV_GERAL_OI"],
                ["ES", "Espírito Santo", "FGV_GERAL_OI"], ["AC", "Acre", "FGV_GERAL_OI"], ["PI", "Piauí", "FGV_GERAL_OI"],
                ["MG", "Minas Gerais", "FGV_GERAL_OI"], ["AM", "Amazonas", "FGV_GERAL_OI"], ["RN", "Rio Grande do Norte", "FGV_GERAL_OI"],
                ["OUT", "Outro estado", "FGV_GERAL_OI"]],
        "completos": ["FGV_GERAL_OI", "CEBRASPE_MEDIA_OI", "CEBRASPE_MA26_OI", "CESGRANRIO_AP26_OI"],
        "comparar": ["PCTO_HIPOTESE_OI", "CEBRASPE_OI", "FGV_GERAL_OI", "FGV_PR26_OI", "CEBRASPE_MEDIA_OI", "CEBRASPE_MA26_OI", "CEBRASPE_PB22_AGT", "CEBRASPE_RO22_AGT", "CEBRASPE_AL21_AGT", "CEBRASPE_PE16_AGT", "CEBRASPE_GO16_AGT", "CEBRASPE_MA17_INV", "CEBRASPE_MA17_ESC", "CEBRASPE_PB22_ESC", "CEBRASPE_AL21_ESC", "CEBRASPE_PE16_ESC", "CEBRASPE_GO16_ESC", "CESGRANRIO_AP26_OI", "AROEIRA_TO14_AGT"],
        "padrao_misto": "Média ponderada das estruturas completas de FGV, Cebraspe (média de 11 provas aplicadas de agente, investigador e escrivão; PC-MA 2026, edital), Cesgranrio (PC-AP 2026, edital). A Aroeira 2014 fica fora de qualquer cálculo (decisão de 18/11/2026); AOCP, Ibade e Idecan também (sem divisão por disciplina).",
        "nota_local": "No Tocantins, o estatuto vigente da Polícia Civil é a Lei 3.461/2019 (decisão de 17/11/2026); a Lei 1.818/2007 não entra. O edital de 2014 de Agente cobrou 10 questões do estatuto da época e 10 de conhecimentos do TO. Legislação Institucional e Conhecimentos Regionais: se o edital cobrar.",
        "cobertura": [
            ["FGV", "PR 2026 (agente), MG 2025 (investigador), PI 2025 (oficial investigador), AM 2022, RJ 2022, RN 2021, MA 2012, TRTs 13 e 24 (parciais)", "13 provas com questões classificadas e gabarito (9 completas e 4 parciais)", "Gabarito definitivo do PR 2026; provas novas"],
            ["Cebraspe", "Aplicadas: PB 2022, RO 2022 e AL 2021 (agente), PE 2016 e GO 2016 (agente), MA 2018 (Investigador e Escrivão), PB 2022, AL 2021, PE 2016 e GO 2016 (escrivão); MA 2026 Oficial Investigador (prova 06/12/2026)", "11 cadernos classificados com gabarito definitivo (60 a 100 questões; escrivão entra na média com o mesmo peso do agente); MA 2026: estrutura de edital, fonte secundária", "Caderno do MA 2026 após 06/12"],
            ["Cesgranrio", "AP 2026 Oficial Investigador (prova 06/12/2026)", "Estrutura do edital oficial (80 questões, 11 itens)", "Caderno após 06/12"],
            ["Instituto AOCP", "BA 2026 Investigador (prova 06/12/2026)", "Nada", "Estrutura e caderno"],
            ["Ibade", "ES 2025 Oficial Investigador (1.052 vagas)", "Nada", "Estrutura, data e caderno"],
            ["Idecan", "AC 2026 Oficial Investigador (74 vagas, banca definida)", "Nada", "Edital"],
            ["Fundação Aroeira (TO)", "TO 2014 Agente", "Estrutura e questões classificadas de 1 prova; fora de qualquer cálculo, só referência de conteúdo local", "Banca de 2026: Cebraspe (contratado)"]],
    },
}

MODELO = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITULO__</title>
<style>
:root{--bg:#f4f5f7;--panel:#fff;--ink:#141b2b;--muted:#566070;--line:#dde1e7;--a:#1d3a6e;--b:#9db4d8;--c:#c9cdd3;--accent:#1f7a52;
  --ok:#2e7d4f;--warn:#b5541c;--info:#1d3a6e;--chip:#eaeef5;--soft-warn:#fbeee4;--soft-ok:#e5f3ea;--soft-info:#e6ecf7;
  --f:"Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif;--mono:ui-monospace,Consolas,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0f171b;--panel:#162228;--ink:#e4ecef;--muted:#93a4ac;--line:#26353c;
  --a:#6f9be8;--b:#34507c;--c:#4a5058;--accent:#5cc489;--ok:#5cc489;--warn:#f08a4b;--info:#8fb4f0;--chip:#1d2d34;--soft-warn:#33241a;--soft-ok:#173026;--soft-info:#1a2638}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--f);font-size:15px;line-height:1.45}
.wrap{max-width:1240px;margin:0 auto;padding:20px 16px 56px;display:grid;gap:16px}
h1{margin:0;font-size:clamp(22px,4vw,32px)} h2{margin:0;font-size:18px} h3{margin:0;font-size:16px}
.eyebrow{font:11px var(--mono);text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.muted{color:var(--muted)} .note{font-size:13px;color:var(--muted)}
.num{font-family:var(--mono);font-variant-numeric:tabular-nums}
header{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;align-items:flex-end;border-bottom:2px solid var(--ink);padding-bottom:12px}
.big{font-size:34px;font-weight:700;color:var(--accent);line-height:1;text-align:right}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px 16px;display:grid;gap:12px;min-width:0;align-content:start}
.two{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:16px}
@media (max-width:860px){.two{grid-template-columns:1fr}}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;display:grid;gap:2px}
.kpi b{font-size:24px}
.sel{display:flex;flex-wrap:wrap;gap:12px;align-items:end}
.sel label{display:grid;gap:4px;font-size:13px;color:var(--muted);min-width:0;max-width:100%}
.sel select{max-width:100%;min-width:0}
.sel label.chk{display:flex;gap:6px;align-items:center;padding-bottom:8px}
select,input[type=search],input[type=number]{font:inherit;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}
input[type=number]{width:110px}
.b{display:inline-block;font:12px var(--mono);padding:2px 9px;border-radius:999px;border:1px solid var(--line);background:var(--chip);white-space:nowrap}
.b.ok{background:var(--soft-ok);color:var(--ok);border-color:var(--ok)} .b.warn{background:var(--soft-warn);color:var(--warn);border-color:var(--warn)} .b.info{background:var(--soft-info);color:var(--info);border-color:var(--info)}
.alert{border-left:4px solid var(--warn);background:var(--soft-warn);padding:9px 13px;border-radius:4px;font-size:14px}
.rank{display:grid;gap:2px}
.row{display:grid;grid-template-columns:22px minmax(0,1fr) minmax(70px,38%) 48px;align-items:center;gap:8px;padding:5px 6px;border-radius:4px;cursor:pointer;border:1px solid transparent;background:none;font:inherit;color:inherit;text-align:left;width:100%}
.row:hover{background:var(--chip)} .row.on{border-color:var(--accent);background:var(--chip)}
.row .t{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:14px}
.bar{height:14px;background:var(--line);border-radius:2px;position:relative} .bar i{position:absolute;inset:0 auto 0 0;border-radius:2px}
.fA{background:var(--a)} .fB{background:var(--b)} .fC{background:var(--c)}
.pill{display:inline-block;font:11px var(--mono);padding:1px 7px;border-radius:999px;color:#fff}
.pill.A{background:var(--a)} .pill.B{background:var(--b);color:var(--ink)} .pill.C{background:var(--c);color:var(--ink)}
.filters{display:flex;flex-wrap:wrap;gap:6px}
button.f{font:inherit;font-size:13px;border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:999px;padding:4px 12px;cursor:pointer}
button.f[aria-pressed="true"]{background:var(--ink);color:var(--panel);border-color:var(--ink)}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.scroll{overflow:auto;max-height:78vh}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:5px 7px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{font:11px var(--mono);text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:500;background:var(--panel);position:sticky;top:0;z-index:2}
td.h{text-align:center;font-family:var(--mono);min-width:46px}
th.h{text-align:center;white-space:normal;min-width:64px;vertical-align:bottom}
th.h small{display:block;text-transform:none;letter-spacing:0;font-size:10px;color:var(--muted)}
td.st,th.st{position:sticky;left:0;background:var(--panel);z-index:1;min-width:190px;max-width:260px}
th.st{z-index:3}
tr.dest td{background:var(--chip)}
td.rec{max-width:240px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:12px}
#pan td{vertical-align:middle}
.star{color:#b8860b;font-weight:600;white-space:nowrap}
.nuc{font:11px var(--mono);padding:1px 7px;border-radius:999px;border:1px solid var(--line);white-space:nowrap}
.n1{background:var(--a);color:#fff;border-color:var(--a)} .n2{background:var(--b);color:var(--ink)} .n3{background:var(--chip)} .n4{color:var(--muted)}
.mix{display:grid;gap:8px}
.mix label{display:grid;grid-template-columns:minmax(120px,1fr) 2fr 44px;gap:8px;align-items:center;font-size:13px}
.leg{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12px;color:var(--muted)} .leg i{display:inline-block;width:26px;height:14px;border-radius:3px}
ul.l{margin:0;padding-left:20px;font-size:13px;color:var(--muted);display:grid;gap:3px}
.tag{font:10px var(--mono);padding:0 5px;border-radius:4px;border:1px solid var(--line);color:var(--muted);margin-left:4px}
footer{font-size:12px;color:var(--muted)}
a{color:var(--accent)}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <div class="eyebrow" id="eyebrow"></div>
    <h1 id="titulo"></h1>
    <div class="muted" id="sub"></div>
  </div>
  <div><div class="big num" id="k-q">–</div><div class="eyebrow">questões FGV classificadas</div></div>
</header>

<section class="panel" aria-label="Alvo e cenário">
  <h2>1. Escolha o estado e o cenário de banca</h2>
  <div class="sel">
    <label>Estado alvo<select id="uf"></select></label>
    <label>Cenário de banca<select id="cen"></select></label>
  </div>
  <div id="situ" class="note"></div>
  <div id="cen-card"></div>
  <div id="mixer" class="mix" hidden></div>
</section>

<section class="kpis" aria-label="Resumo">
  <div class="kpi"><span class="eyebrow">Top 3 disciplinas</span><b class="num" id="k-top3">–</b><span class="note" id="k-top3n"></span></div>
  <div class="kpi"><span class="eyebrow">Bloco jurídico central</span><b class="num" id="k-jur">–</b><span class="note">Penal, Processo Penal, Legislação Especial, Constitucional e Administrativo (de 100)</span></div>
  <div class="kpi"><span class="eyebrow">Faixa A</span><b class="num" id="k-a">–</b><span class="note" id="k-an"></span></div>
  <div class="kpi"><span class="eyebrow">Confiança do cenário</span><b id="k-conf">–</b><span class="note" id="k-confn"></span></div>
</section>

<section class="two">
  <div class="panel">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center">
      <h2>2. Ranking (questões esperadas em 100)</h2>
      <div class="filters" role="group" aria-label="Filtrar faixa">
        <button class="f" data-f="" aria-pressed="true">Todas</button>
        <button class="f" data-f="A" aria-pressed="false">Faixa A</button>
        <button class="f" data-f="B" aria-pressed="false">Faixa B</button>
        <button class="f" data-f="C" aria-pressed="false">Faixa C</button>
      </div>
    </div>
    <div class="note" id="rank-note"></div>
    <div class="rank" id="rank"></div>
  </div>
  <div class="panel" id="ficha" aria-live="polite"></div>
</section>

<section class="panel">
  <h2>3. Comparar bancas, disciplina por disciplina</h2>
  <div class="note">Questões em uma prova de 100 (provas de outro tamanho foram normalizadas). Edital não é prova aplicada. “–” = a banca não publicou esse número.</div>
  <div class="leg"><span>Menos</span><i style="background:#FFF2B8"></i><i style="background:#FFD84D"></i><i style="background:#FFAE1F"></i><i style="background:#FF7417"></i><i style="background:#D9381E"></i><i style="background:#9E0F45"></i><span>Mais</span></div>
  <div class="scroll"><table id="cmp"></table></div>
</section>

<section class="panel" id="mapa">
  <h2>4. Disciplinas recorrentes: mapa de calor por concurso</h2>
  <div class="note">Número de questões de cada disciplina em cada prova da base. “Presença” = em quantas das provas FGV completas a disciplina apareceu. Colunas “parcial” só têm as seções compatíveis; a prova da Aroeira (2014) é de outra banca e não entra no modelo FGV.</div>
  <div class="leg"><span>Menos</span><i style="background:#FFF2B8"></i><i style="background:#FFD84D"></i><i style="background:#FFAE1F"></i><i style="background:#FF7417"></i><i style="background:#D9381E"></i><i style="background:#9E0F45"></i><span>Mais</span></div>
  <div class="scroll"><table id="heat"></table></div>
</section>

<section class="panel" id="panorama">
  <h2>5. Panorama dos temas recorrentes e frequência em cada concurso</h2>
  <div class="alert" id="ass-aviso" hidden>Estes temas vêm de provas já aplicadas, em sua maioria da FGV. Para as outras bancas ainda não há provas classificadas; use como referência de conteúdo, não como previsão da banca.</div>
  <div class="note">Cada célula mostra quantas questões do tema caíram naquele concurso. Índice = soma dos pesos das questões (recência × cargo). ★★★ = 5+ provas ou índice ≥ 5; ★★ = 3+ provas ou índice ≥ 2,5. Núcleo 1 de Pareto primeiro.</div>
  <div class="sel">
    <label>Disciplina<select id="p-disc"></select></label>
    <label>Prioridade<select id="p-prio"><option value="">Todas</option><option>★★★</option><option>★★</option><option>★</option></select></label>
    <label>Núcleo<select id="p-nuc"><option value="">Todos</option><option value="1">Núcleo 1</option><option value="2">Núcleo 2</option><option value="3">Núcleo 3</option><option value="4">Cauda</option></select></label>
    <label>Buscar tema<input type="search" id="p-q" placeholder="ex.: prisões, SUS, crase"></label>
    <label class="chk"><input type="checkbox" id="p-rec"> só temas que caíram em 3+ provas FGV</label>
    <span class="note" id="p-n"></span>
  </div>
  <div class="leg"><span>1 questão</span><i style="background:#FFF2B8"></i><i style="background:#FFD84D"></i><i style="background:#FFAE1F"></i><i style="background:#FF7417"></i><i style="background:#D9381E"></i><i style="background:#9E0F45"></i><span>10 ou mais</span></div>
  <div class="scroll"><table id="pan"></table></div>
</section>

<section class="panel" id="banco">
  <h2>6. Temas cobrados em cada concurso (banco de questões classificadas)</h2>
  <div class="note">Escolha um concurso para ver o que ele cobrou. A base guarda só a classificação e o gabarito; o enunciado está no caderno oficial. X = anulada; gabarito marcado como preliminar pode mudar.</div>
  <div class="sel">
    <label>Concurso<select id="b-prova"></select></label>
    <label>Disciplina<select id="b-disc"></select></label>
    <label>Tema<select id="b-sub"></select></label>
    <label>Buscar<input type="search" id="b-q" placeholder="assunto ou tema"></label>
    <label class="chk"><input type="checkbox" id="b-gab" checked> mostrar gabaritos</label>
  </div>
  <div id="b-resumo" class="note"></div>
  <div class="scroll"><table id="bco"><thead><tr><th>Concurso</th><th>Q</th><th>Disciplina e tema</th><th>Assunto</th><th>Gab.</th><th>Situação</th></tr></thead><tbody></tbody></table></div>
</section>

<section class="two">
  <div class="panel">
    <h2>7. Plano de horas</h2>
    <div class="sel"><label>Horas por semana<input id="h-total" type="number" min="1" max="80" value="20"></label></div>
    <div class="note">Horas divididas na proporção das questões esperadas no cenário escolhido. Disciplinas fora do cenário não recebem horas: acrescente por conta própria se o edital exigir.</div>
    <div class="scroll"><table id="plan"><thead><tr><th>Item</th><th>Faixa</th><th>Esperadas</th><th>Horas/sem</th></tr></thead><tbody></tbody></table></div>
  </div>
  <div class="panel">
    <h2>8. Conteúdo local por estado</h2>
    <div class="note">Questões de Legislação Institucional (LI) e Conhecimentos Regionais (REG) em cada prova. __NOTA_LOCAL__</div>
    <div class="scroll"><table id="loc"><thead><tr><th>UF</th><th>Prova</th><th>Banca</th><th>LI</th><th>REG</th><th>% da prova</th></tr></thead><tbody></tbody></table></div>
  </div>
</section>

<section class="panel">
  <h2>9. O que há na base e o que falta</h2>
  <div class="scroll"><table id="cob"><thead><tr><th>Banca</th><th>Concursos acompanhados</th><th>O que está na base</th><th>O que falta</th></tr></thead><tbody></tbody></table></div>
  <div class="note">Quando os cadernos forem aplicados, inclua-os com scripts/adicionar_caderno.py e rode de novo construir_cenarios.py e gerar_radar.py. Veja docs/COMO_ATUALIZAR.md.</div>
</section>

<footer>
  Modelo herdado dos Radares FGV: participação ponderada por recência e tipo de cargo, suavizada e ajustada ao edital (75% histórico e 25% ênfase). Faixas: A ≥ __FAIXA_A__ questões, B ≥ __FAIXA_B__, C abaixo, em 100.
  O PC-TO 2026 tem banca contratada (Cebraspe) e ainda não tem edital: o cenário do Tocantins é hipótese (Cebraspe com peso maior que a FGV, regra de presença 2025-26), não edital.
  <b>Serviço independente de preparação, sem vínculo com a FGV, o Cebraspe, a Fundação Aroeira, a SES-TO ou a Polícia Civil. Estimativa probabilística, nunca garantia.</b>
  Gerado em <span id="gerado"></span>.
</footer>
</div>

<script type="application/json" id="dados">__DADOS__</script>
<script>
const X = JSON.parse(document.getElementById('dados').textContent);
const C = Object.fromEntries(X.cenarios.map(c => [c.id, c]));
const NOME = X.nomes, P = X.params, PV = X.provas, Q = X.questoes, CFG = X.cfg;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const f1 = v => v.toLocaleString('pt-BR',{minimumFractionDigits:1,maximumFractionDigits:1});
const CONF = {alta:['confiança alta','info'],media:['confiança média','info'],baixa:['confiança baixa','warn'],muito_baixa:['confiança muito baixa','warn'],historica:['referência histórica','info'],misto:['depende dos pesos','warn']};
const TIPO = {historico_provas:'média de provas aplicadas',estrutura_oficial:'estrutura de prova aplicada',estrutura_de_edital:'estrutura de edital (prova ainda não aplicada)',hipotese:'hipótese do modelo, não é edital',historico_outra_banca:'prova antiga de outra banca',misto:'mistura de cenários'};
const TIPO_CURTO = {estrutura_de_edital:'edital',historico_provas:'média de provas',estrutura_oficial:'prova aplicada',historico_outra_banca:'prova de 2014',hipotese:'hipótese'};
const STATUS = {previsto:'previsto',autorizado:'autorizado',banca_definida:'banca definida',edital_publicado:'edital publicado',inscricoes_abertas:'inscrições abertas',inscricoes_encerradas:'inscrições encerradas',prova_marcada:'prova marcada',prova_realizada:'prova realizada'};
const CADS = {nao_aplicada:'prova ainda não aplicada',aplicada_nao_confirmado:'prova aplicada, caderno não confirmado',disponivel_confirmado:'caderno confirmado'};
const fdt = s => { if(!s) return '–'; const [a,m,d] = s.split('-').map(Number); return new Date(a,m-1,d).toLocaleDateString('pt-BR'); };
const faixaDe = v => v >= P.FAIXA_A ? 'A' : v >= P.FAIXA_B ? 'B' : 'C';
const UFS = CFG.ufs, COMPLETOS = CFG.completos;
const pesos = Object.fromEntries(COMPLETOS.map((id,i) => [id, i === 0 ? 34 : 33]));
let faixaSel = '', discSel = null;

// ---------- cenários ----------
function misto(){
  const soma = COMPLETOS.reduce((s,i) => s + pesos[i], 0) || 1;
  const m = {};
  COMPLETOS.forEach(id => C[id].itens.forEach(it => { m[it.codigo] = (m[it.codigo]||0) + it.esp100 * pesos[id] / soma; }));
  const itens = Object.entries(m).filter(([,v]) => v > 0.005).sort((a,b) => b[1]-a[1])
    .map(([cod,v]) => ({codigo:cod, nome:NOME[cod]||cod, esp:+v.toFixed(2), esp100:+v.toFixed(2), faixa:faixaDe(v)}));
  return {id:'MISTO', nome:'Cenário misto (você define a chance de cada banca)', banca:'Misto', tipo:'misto', total:100, tipo_itens:'disciplinas', completo:true, confianca:'misto',
    resumo_confianca: CFG.padrao_misto + ' Pesos iguais por padrão; ajuste conforme sua aposta sobre a banca. Disciplina ausente na estrutura de uma banca conta como zero nela.',
    itens, fontes:[], ressalvas:['Não é previsão: é a mistura das apostas que você marcar.']};
}
const cenAtual = () => document.getElementById('cen').value === 'MISTO' ? misto() : C[document.getElementById('cen').value];

document.getElementById('uf').innerHTML = UFS.map(u => '<option value="'+u[0]+'">'+esc(u[1])+'</option>').join('');
document.getElementById('cen').innerHTML = '<option value="MISTO">Cenário misto (pesos ajustáveis)</option>' + X.cenarios.map(c => '<option value="'+c.id+'">'+esc(c.nome)+'</option>').join('');
function aplicarUF(){
  const uf = document.getElementById('uf').value;
  document.getElementById('cen').value = UFS.find(u => u[0] === uf)[2];
  const s = X.situacao_uf.filter(e => e.uf === uf);
  const el = document.getElementById('situ');
  if(!s.length) el.textContent = uf === 'OUT' ? 'Escolha o cenário de banca que deseja simular.' : 'Sem concurso deste cargo acompanhado no painel para este estado; o cenário padrão é a média FGV.';
  else el.innerHTML = '<b>Situação do concurso:</b> ' + s.map(e => esc(e.orgao)+' '+e.ano+': banca '+esc(e.banca || 'não definida')+', '+(STATUS[e.status]||e.status)+', edital '+(e.edital_confirmado?'oficial confirmado':'não confirmado')+', '+(CADS[e.caderno]||e.caderno)+(e.prova?', prova '+fdt(e.prova):'')+'.').join(' ');
  discSel = null; renderTudo();
}
document.getElementById('uf').addEventListener('change', aplicarUF);
document.getElementById('cen').addEventListener('change', () => { discSel = null; renderTudo(); });

function renderCard(c){
  const cf = CONF[c.confianca] || ['confiança n/d','warn'];
  const fontes = (c.fontes||[]).filter(f => /^https?:/.test(f)).map(f => '<a href="'+esc(f)+'" target="_blank" rel="noopener">fonte</a>').join(' · ');
  document.getElementById('cen-card').innerHTML = '<div style="display:grid;gap:8px"><div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><h3>'+esc(c.nome)+'</h3><span class="b '+cf[1]+'">'+cf[0]+'</span><span class="b">'+esc(TIPO[c.tipo]||c.tipo)+'</span></div>'
    + '<div class="note">'+esc(c.resumo_confianca)+'</div>'
    + (c.ressalvas && c.ressalvas.length ? '<details><summary class="note" style="cursor:pointer">Ressalvas ('+c.ressalvas.length+')</summary><ul class="l">'+c.ressalvas.map(r => '<li>'+esc(r)+'</li>').join('')+'</ul></details>' : '')
    + (fontes ? '<div class="note">'+fontes+'</div>' : '') + '</div>';
  const mx = document.getElementById('mixer');
  if(c.id === 'MISTO'){
    mx.hidden = false;
    mx.innerHTML = '<div class="note"><b>Chance de cada banca (peso relativo)</b></div>' + COMPLETOS.map(id => '<label><span>'+esc(C[id].nome)+'</span><input type="range" min="0" max="100" value="'+pesos[id]+'" data-id="'+id+'"><span class="num">'+pesos[id]+'</span></label>').join('');
    mx.querySelectorAll('input').forEach(r => r.addEventListener('input', () => { pesos[r.dataset.id] = +r.value; renderTudo(); }));
  } else mx.hidden = true;
}

function renderKpis(c){
  const it = c.itens;
  const top = [...it].filter(i => !i.agregado).sort((a,b) => b.esp100-a.esp100).slice(0,3);
  document.getElementById('k-top3').textContent = top.map(t => t.codigo).join(' · ');
  document.getElementById('k-top3n').textContent = top.map(t => f1(t.esp100)).join(' · ') + ' questões esperadas em 100';
  const jur = ['DP','DPP','LPE','DC','DA'].reduce((s,k) => s + ((it.find(i => i.codigo === k)||{}).esp100||0), 0);
  document.getElementById('k-jur').textContent = c.tipo_itens === 'blocos' ? '–' : f1(jur);
  const a = it.filter(i => i.faixa === 'A' && !i.agregado);
  document.getElementById('k-a').textContent = a.length;
  document.getElementById('k-an').textContent = a.length ? a.map(i => i.codigo).join(', ') : '';
  const cf = CONF[c.confianca] || ['n/d','warn'];
  document.getElementById('k-conf').textContent = cf[0].replace('confiança ','');
  document.getElementById('k-confn').textContent = c.tipo === 'estrutura_de_edital' ? 'Edital, não prova aplicada' : (TIPO[c.tipo] || '');
}

// ---------- contagens a partir do banco de questões ----------
// Q: [indice_da_prova, numero, disciplina, tema, assunto, gabarito, situacao]
const FGV = PV.map(p => p.banca === 'FGV');
const PROV_COMPLETAS = PV.map((p,i) => p.banca === 'FGV' && p.uso === 'completa');
const contDisc = {};   // disc -> array por prova
Q.forEach(q => { (contDisc[q[2]] = contDisc[q[2]] || PV.map(() => 0))[q[0]]++; });
const contTema = {};   // disc|tema -> array por prova
Q.forEach(q => { const k = q[2]+'|'+q[3]; (contTema[k] = contTema[k] || PV.map(() => 0))[q[0]]++; });
const RANK = Object.fromEntries(X.ranking.map(a => [a.disciplina+'|'+a.assunto, a]));

function renderRank(c){
  document.getElementById('rank-note').textContent = c.tipo_itens === 'blocos' ? 'Esta banca publicou só blocos, não disciplinas. A barra mostra questões em 100.' : 'Clique numa disciplina para ver a ficha.';
  const max = Math.max(...c.itens.map(i => i.esp100), 1);
  const lista = c.itens.filter(i => !faixaSel || i.faixa === faixaSel).sort((a,b) => (a.agregado?1:0)-(b.agregado?1:0) || b.esp100-a.esp100);
  if(!discSel || !c.itens.some(i => i.codigo === discSel)) discSel = (c.itens.find(i => !i.agregado)||c.itens[0]||{}).codigo;
  document.getElementById('rank').innerHTML = lista.map((i,k) => '<button class="row'+(i.codigo===discSel?' on':'')+'" data-c="'+esc(i.codigo)+'"><span class="num muted">'+(k+1)+'</span><span class="t" title="'+esc(i.nome)+'">'+esc(i.nome)+'</span><span class="bar"><i class="f'+i.faixa+'" style="width:'+(i.esp100/max*100)+'%"></i></span><span class="num">'+f1(i.esp100)+'</span></button>').join('') || '<div class="note">Nenhum item nessa faixa.</div>';
  document.querySelectorAll('#rank .row').forEach(b => b.addEventListener('click', () => { discSel = b.dataset.c; renderRank(c); renderFicha(c); if(contDisc[discSel]){ document.getElementById('p-disc').value = discSel; renderPanorama(); } }));
}

function renderFicha(c){
  const it = c.itens.find(i => i.codigo === discSel); const el = document.getElementById('ficha');
  if(!it){ el.innerHTML = '<div class="note">Escolha um item no ranking.</div>'; return; }
  let h = '<h2>'+esc(it.nome)+'</h2><div><span class="pill '+it.faixa+'">Faixa '+it.faixa+'</span> <span class="num">'+f1(it.esp100)+' em 100</span>'+(c.total !== 100 ? ' <span class="note">('+f1(it.esp)+' em '+c.total+' na prova original)</span>' : '')+'</div>';
  const cd = contDisc[it.codigo];
  if(cd){
    const linhas = PV.map((p,i) => ({p,i,n:cd[i]})).filter(x => x.n > 0);
    h += '<div class="note">Questões dessa disciplina em cada concurso da base:</div><table><tbody>' + linhas.map(x => '<tr><td>'+esc(x.p.label)+' <span class="muted">'+esc(x.p.cargo)+'</span>'+(x.p.uso==='parcial'?'<span class="tag">parcial</span>':'')+(x.p.banca!=='FGV'?'<span class="tag">'+esc(x.p.banca)+'</span>':'')+'</td><td class="num">'+x.n+' de '+x.p.n+'</td></tr>').join('') + '</tbody></table>';
  } else if(c.tipo_itens === 'blocos') h += '<div class="note">Bloco publicado no edital. Quando o caderno sair, a distribuição por disciplina substituirá este bloco.</div>';
  else h += '<div class="note">Nenhuma prova da base traz esta disciplina com questões classificadas.</div>';
  const top = X.ranking.filter(a => a.disciplina === it.codigo).sort((a,b) => b.indice-a.indice).slice(0,5);
  if(top.length) h += '<div class="note"><b>Temas mais cobrados (FGV):</b></div><ul class="l">' + top.map(a => '<li>'+esc(a.assunto)+' <span class="star">'+a.prioridade+'</span> <span class="muted">'+a.questoes+' questões em '+a.provas+' provas</span></li>').join('') + '</ul>';
  el.innerHTML = h;
}

function corCalor(v){ if(!v) return ''; const k = v<2?0:v<5?1:v<8?2:v<12?3:v<16?4:5; const cores = ['#FFF2B8','#FFD84D','#FFAE1F','#FF7417','#D9381E','#9E0F45']; return 'background:'+cores[k]+';color:'+(k>=3?'#fff':'#141b2b'); }
function corTema(v){ if(!v) return ''; const k = v<2?0:v<3?1:v<5?2:v<7?3:v<10?4:5; const cores = ['#FFF2B8','#FFD84D','#FFAE1F','#FF7417','#D9381E','#9E0F45']; return 'background:'+cores[k]+';color:'+(k>=3?'#fff':'#141b2b'); }
const cabProva = (p,i) => '<th class="h" title="'+esc(p.nome)+' · peso no modelo: '+esc(p.peso)+'">'+esc(p.label)+'<small>'+esc(p.cargo)+(p.uso==='parcial'?' · parcial':'')+(p.banca!=='FGV'?' · '+esc(p.banca):'')+'</small></th>';

function renderCmp(){
  const cols = CFG.comparar;
  const cods = []; cols.forEach(id => C[id].itens.forEach(i => { if(!cods.includes(i.codigo)) cods.push(i.codigo); }));
  const tot = cod => cols.reduce((s,id) => s + ((C[id].itens.find(i => i.codigo === cod)||{}).esp100||0), 0);
  cods.sort((a,b) => (a==='OUTRAS'?1:0)-(b==='OUTRAS'?1:0) || tot(b)-tot(a));
  document.getElementById('cmp').innerHTML = '<thead><tr><th class="st">Disciplina</th>' + cols.map(id => '<th class="h">'+esc(C[id].nome.replace(/ \(.*\)/,''))+'<small>'+esc(TIPO_CURTO[C[id].tipo]||'')+'</small></th>').join('') + '</tr></thead><tbody>'
    + cods.map(cod => '<tr><td class="st">'+esc(NOME[cod] || (C[cols.find(id => C[id].itens.some(i => i.codigo===cod))].itens.find(i => i.codigo===cod)||{}).nome || cod)+'</td>' + cols.map(id => { const i = C[id].itens.find(x => x.codigo === cod); return i ? '<td class="h" style="'+corCalor(i.esp100)+'">'+f1(i.esp100)+'</td>' : '<td class="h muted">–</td>'; }).join('') + '</tr>').join('')
    + '<tr><td class="st muted">Total</td>' + cols.map(() => '<td class="h muted">100</td>').join('') + '</tr></tbody>';
}

function renderHeat(){
  const nComp = PROV_COMPLETAS.filter(Boolean).length;
  const cods = Object.keys(contDisc);
  const pres = c => contDisc[c].reduce((s,n,i) => s + (PROV_COMPLETAS[i] && n > 0 ? 1 : 0), 0);
  const totFgv = c => contDisc[c].reduce((s,n,i) => s + (FGV[i] ? n : 0), 0);
  cods.sort((a,b) => pres(b)-pres(a) || totFgv(b)-totFgv(a));
  document.getElementById('heat').innerHTML = '<thead><tr><th class="st">Disciplina</th><th class="h">Presença<small>provas FGV completas</small></th>' + PV.map(cabProva).join('') + '<th class="h">Total FGV</th></tr></thead><tbody>'
    + cods.map(c => '<tr><td class="st">'+esc(NOME[c]||c)+'</td><td class="h">'+pres(c)+'/'+nComp+(pres(c) === nComp ? ' ✓' : '')+'</td>' + contDisc[c].map(n => '<td class="h" style="'+corCalor(n)+'">'+(n||'')+'</td>').join('') + '<td class="h">'+totFgv(c)+'</td></tr>').join('') + '</tbody>';
}

function renderPanorama(){
  const dc = document.getElementById('p-disc').value, pr = document.getElementById('p-prio').value, nu = document.getElementById('p-nuc').value,
        q = document.getElementById('p-q').value.trim().toLowerCase(), rec = document.getElementById('p-rec').checked;
  const nFgv = FGV.filter(Boolean).length;
  let rows = Object.entries(contTema).map(([k,arr]) => { const [d,t] = k.split('|'); const r = RANK[k];
    const totF = arr.reduce((s,n,i) => s + (FGV[i] ? n : 0), 0), pF = arr.reduce((s,n,i) => s + (FGV[i] && n > 0 ? 1 : 0), 0);
    return {d,t,arr,r,totF,pF}; });
  rows = rows.filter(x => (!dc || x.d === dc) && (!pr || (x.r && x.r.prioridade === pr)) && (!nu || (x.r && x.r.nucleo === +nu)) && (!q || x.t.toLowerCase().includes(q)) && (!rec || x.pF >= 3));
  rows.sort((a,b) => (a.r ? a.r.ranking : 9999) - (b.r ? b.r.ranking : 9999) || b.totF-a.totF);
  document.getElementById('p-n').textContent = rows.length + ' temas';
  document.getElementById('pan').innerHTML = '<thead><tr><th class="st">Tema</th><th>Disciplina</th><th>Prior.</th><th>Núcleo</th>' + PV.map(cabProva).join('') + '<th class="h">Total FGV</th><th class="h">Provas FGV<small>de '+nFgv+'</small></th><th class="h">Índice</th><th class="h">Última</th><th>Recorte cobrado (amostra)</th></tr></thead><tbody>'
    + rows.map(x => '<tr><td class="st">'+esc(x.t)+(x.r?'':'<span class="tag">só prova de outra banca</span>')+'</td><td class="note">'+esc(NOME[x.d]||x.d)+'</td><td class="star">'+(x.r?x.r.prioridade:'')+'</td><td>'+(x.r?'<span class="nuc n'+x.r.nucleo+'">'+(x.r.nucleo===4?'Cauda':'Núcleo '+x.r.nucleo)+'</span>':'')+'</td>'
      + x.arr.map(n => '<td class="h" style="'+corTema(n)+'">'+(n||'')+'</td>').join('') + '<td class="h">'+x.totF+'</td><td class="h">'+x.pF+'</td><td class="h">'+(x.r?f1(x.r.indice):'')+'</td><td class="h">'+(x.r?x.r.ultima_ano:'')+'</td><td class="rec muted" title="'+(x.r?esc(x.r.recorte_cobrado):'')+'">'+(x.r?esc(x.r.recorte_cobrado):'')+'</td></tr>').join('') + '</tbody>';
}

function renderBanco(){
  const pv = document.getElementById('b-prova').value, dc = document.getElementById('b-disc').value, sb = document.getElementById('b-sub').value,
        t = document.getElementById('b-q').value.trim().toLowerCase(), show = document.getElementById('b-gab').checked;
  const r = Q.filter(x => (pv === '' || x[0] === +pv) && (!dc || x[2] === dc) && (!sb || x[3] === sb) && (!t || (x[3]+' '+x[4]+' '+(NOME[x[2]]||x[2])).toLowerCase().includes(t)))
             .sort((a,b) => a[0]-b[0] || a[1]-b[1]);
  if(pv !== ''){
    const p = PV[+pv], todas = Q.filter(x => x[0] === +pv);
    const porTema = {}; todas.forEach(x => { const k = (NOME[x[2]]||x[2])+': '+x[3]; porTema[k] = (porTema[k]||0)+1; });
    const top = Object.entries(porTema).sort((a,b) => b[1]-a[1]).slice(0,6).map(([k,n]) => esc(k)+' ('+n+')').join('; ');
    document.getElementById('b-resumo').innerHTML = '<b>'+esc(p.nome)+' ('+p.ano+')</b>: '+todas.length+' questões classificadas'+(p.uso==='parcial'?' (fonte parcial)':'')+', '+Object.keys(todas.reduce((o,x) => (o[x[2]]=1,o),{})).length+' disciplinas. Temas com mais questões: '+top+'.';
  } else document.getElementById('b-resumo').textContent = r.length + ' questões' + (r.length > 400 ? ' (mostrando 400; use os filtros)' : '') + ' em todos os concursos.';
  document.querySelector('#bco tbody').innerHTML = r.slice(0,400).map(x => { const p = PV[x[0]], warn = !/^Gabarito (oficial|definitivo)$/i.test(x[6]);
    return '<tr><td class="note">'+esc(p.label)+' <span class="muted">'+esc(p.cargo)+'</span></td><td class="num">'+x[1]+'</td><td class="note"><b>'+esc(NOME[x[2]]||x[2])+'</b><br>'+esc(x[3])+'</td><td>'+esc(x[4])+'</td><td class="num" style="font-weight:600;text-align:center">'+(show?esc(x[5]||'–'):'•')+'</td><td class="note"'+(warn?' style="color:var(--warn)"':'')+'>'+esc(x[6])+'</td></tr>'; }).join('') || '<tr><td colspan="6" class="note">Nenhuma questão com esse filtro.</td></tr>';
}
function popularSubtemas(){
  const dc = document.getElementById('b-disc').value;
  const subs = [...new Set(Q.filter(x => !dc || x[2] === dc).map(x => x[3]))].sort((a,b) => a.localeCompare(b,'pt-BR'));
  document.getElementById('b-sub').innerHTML = '<option value="">Todos</option>' + subs.map(s => '<option>'+esc(s)+'</option>').join('');
}

function renderPlano(c){
  const h = +document.getElementById('h-total').value || 0;
  const tot = c.itens.reduce((s,i) => s + i.esp100, 0) || 1;
  document.querySelector('#plan tbody').innerHTML = c.itens.map(i => '<tr><td>'+esc(i.nome)+'</td><td><span class="pill '+i.faixa+'">'+i.faixa+'</span></td><td class="num">'+f1(i.esp100)+'</td><td class="num">'+f1(h*i.esp100/tot)+'</td></tr>').join('');
}
function renderLoc(){
  const uf = document.getElementById('uf').value;
  document.querySelector('#loc tbody').innerHTML = [...X.locais].sort((a,b) => (a.uf===uf?-1:0)-(b.uf===uf?-1:0) || b.pct-a.pct).map(l => '<tr class="'+(l.uf===uf?'dest':'')+'"><td>'+esc(l.uf)+'</td><td>'+esc(l.prova)+'<br><span class="note">'+esc(l.origem)+'</span></td><td>'+esc(l.banca)+'</td><td class="num">'+l.li+'</td><td class="num">'+l.reg+'</td><td class="num">'+f1(l.pct)+'%</td></tr>').join('');
}
function renderCob(){
  document.querySelector('#cob tbody').innerHTML = CFG.cobertura.map(r => '<tr>'+r.map((c,i) => '<td'+(i===0?' style="font-weight:600"':'')+'>'+esc(c)+'</td>').join('')+'</tr>').join('');
}

function renderTudo(){
  const c = cenAtual();
  renderCard(c); renderKpis(c); renderRank(c); renderFicha(c); renderPlano(c); renderLoc();
  document.getElementById('ass-aviso').hidden = c.banca === 'FGV';
}

// ---------- eventos e partida ----------
document.querySelectorAll('button.f').forEach(b => b.addEventListener('click', () => { faixaSel = b.dataset.f; document.querySelectorAll('button.f').forEach(x => x.setAttribute('aria-pressed', x===b)); renderRank(cenAtual()); }));
document.getElementById('h-total').addEventListener('input', () => renderPlano(cenAtual()));
const discs = Object.keys(contDisc).sort((a,b) => (NOME[a]||a).localeCompare(NOME[b]||b,'pt-BR'));
document.getElementById('p-disc').innerHTML = '<option value="">Todas</option>' + discs.map(d => '<option value="'+d+'">'+esc(NOME[d]||d)+'</option>').join('');
document.getElementById('b-disc').innerHTML = '<option value="">Todas</option>' + discs.map(d => '<option value="'+d+'">'+esc(NOME[d]||d)+'</option>').join('');
document.getElementById('b-prova').innerHTML = '<option value="">Todos os concursos</option>' + PV.map((p,i) => '<option value="'+i+'">'+esc(p.label+' · '+p.cargo+(p.banca!=='FGV'?' ('+p.banca+')':'')+(p.uso==='parcial'?' (parcial)':''))+'</option>').join('');
['p-disc','p-prio','p-nuc','p-rec'].forEach(id => document.getElementById(id).addEventListener('change', renderPanorama));
document.getElementById('p-q').addEventListener('input', renderPanorama);
document.getElementById('b-disc').addEventListener('change', () => { popularSubtemas(); renderBanco(); });
['b-prova','b-sub','b-gab'].forEach(id => document.getElementById(id).addEventListener('change', renderBanco));
document.getElementById('b-q').addEventListener('input', renderBanco);

document.getElementById('eyebrow').textContent = CFG.eyebrow;
document.getElementById('titulo').textContent = CFG.titulo;
document.getElementById('k-q').textContent = X.n_questoes;
document.getElementById('sub').textContent = 'Base: ' + X.n_provas_fgv + ' provas FGV classificadas (' + X.n_questoes + ' questões), ' + X.n_outras + ' prova(s) de outras bancas (Cebraspe e Aroeira), estruturas de editais e o edital de 2014 do Tocantins.';
document.getElementById('gerado').textContent = fdt(X.gerado_em);
renderCmp(); renderHeat(); renderPanorama(); popularSubtemas(); renderBanco(); renderCob(); aplicarUF();
</script>
</body>
</html>
"""


def situacao_exibida(r):
    """Texto da coluna Situação: Anulada | Gabarito definitivo/preliminar/oficial, mais a nota (obs), se houver."""
    t = "Anulada" if r["status"] == "anulada" else "Gabarito " + r["gabarito_situacao"]
    return t + (" · " + r["obs"] if r.get("obs") else "")


def rotulo(p):
    return f"{p['uf']} {p['ano']}"


def gerar(chave):
    cfg = CONFIG[chave]
    cen = js(cfg["cenarios"])
    nomes = {x["codigo"]: x["nome"] for x in js("disciplinas.json")}
    todas = {p["id"]: p for p in js("provas", "provas.json")}
    linhas = [r for r in csv_rows("provas", "questoes.csv") if r["grupo_cargo"] in cfg["grupos"]]
    ids = sorted({r["prova_id"] for r in linhas}, key=lambda i: (-todas[i]["ano"], i))
    idx = {i: n for n, i in enumerate(ids)}
    provas = []
    for i in ids:
        p = todas[i]
        peso = p["peso_no_radar"].get(cfg["radar_peso"], p["peso_cargo"])
        provas.append({"id": i, "label": rotulo(p), "nome": p["nome"], "cargo": p["cargo"], "banca": p["banca"], "uf": p["uf"], "ano": p["ano"],
                       "uso": p["uso"], "peso": peso, "n": p["n_questoes"]})
    questoes = [[idx[r["prova_id"]], int(r["numero"]), r["disciplina"], r["subtema"], r["assunto"], r["gabarito"], situacao_exibida(r)]
                for r in sorted(linhas, key=lambda r: (idx[r["prova_id"]], int(r["numero"])))]
    ranking = js("provas", cfg["ranking"])
    n_fgv = [q for q in questoes if provas[q[0]]["banca"] == "FGV"]
    dados = {"cfg": {k: cfg[k] for k in ("titulo", "eyebrow", "ufs", "completos", "comparar", "padrao_misto", "cobertura")},
             "cenarios": cen["cenarios"], "locais": cen["locais"], "situacao_uf": cen["situacao_uf"], "params": cen["_meta"]["params"],
             "nomes": nomes, "provas": provas, "questoes": questoes, "ranking": ranking,
             "n_questoes": len(n_fgv), "n_provas_fgv": len({q[0] for q in n_fgv}), "n_outras": len({q[0] for q in questoes if provas[q[0]]["banca"] != "FGV"}), "gerado_em": cen["_meta"]["gerado_em"]}
    carga = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    fa, fb = (f"{v:.1f}".replace(".", ",") for v in (cen["_meta"]["params"]["FAIXA_A"], cen["_meta"]["params"]["FAIXA_B"]))
    html = (MODELO.replace("__TITULO__", cfg["titulo"] + " · PC-TO").replace("__FAIXA_A__", fa).replace("__FAIXA_B__", fb).replace("__NOTA_LOCAL__", cfg["nota_local"]).replace("__DADOS__", carga))
    saida = os.path.join(RAIZ, "paineis", cfg["saida"])
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(saida, os.path.getsize(saida), "bytes |", len(questoes), "questões classificadas |", len(provas), "provas")


if __name__ == "__main__":
    alvo = sys.argv[1] if len(sys.argv) > 1 else "todos"
    for k in (CONFIG if alvo == "todos" else [alvo]):
        gerar(k)
