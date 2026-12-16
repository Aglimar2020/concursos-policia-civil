#!/usr/bin/env python3
"""Componentes visuais compartilhados pelos raio-x do PC-MA 2026 (Oficial Investigador e Delegado).
Paleta "tinta e latão" com uma cor por função: grupos (azul, âmbar, verde-azulado), sinal (verde sobe, vermelho cai),
famílias de pegadinha (5 cores) e fonte exigida (lei, jurisprudência, doutrina, conceito).
Cada função recebe só dados já classificados (sem enunciados) e devolve HTML."""
import html, collections
E = html.escape

# ---- famílias de pegadinha
FAM = {'TRC': 'conc', 'CLA': 'conc', 'PCE': 'conc', 'INV': 'conc', 'ABS': 'rig', 'EXC': 'rig', 'NUM': 'num', 'LEG': 'num', 'CAL': 'num',
       'JUR': 'tri', 'EXT': 'tri', 'RUI': 'ctx', 'INT': 'ctx'}
FAMNOME = {'conc': 'Conceito', 'rig': 'Rigidez', 'num': 'Número, lei e cálculo', 'tri': 'Tribunal e extrapolação', 'ctx': 'Contexto'}
FAMDESC = {'conc': 'troca de conceito, classificação, inversão, premissa certa', 'rig': 'absoluto, exceção apagada', 'num': 'prazo, lei nova, cálculo',
           'tri': 'tese distorcida, extrapolação', 'ctx': 'caso longo, interdisciplinar'}
FAMORD = ['conc', 'rig', 'num', 'tri', 'ctx']

CSS = r'''
/* Layout: leitura em coluna única. Abertura com faixa de grupos e cartões de achado; depois comparação, mapa de cobertura, mapa das questões e engenharia reversa. */
:root{--bg:#f6f4ef;--fg:#1b2230;--mut:#5d6677;--card:#fffdf8;--line:#dcd7ca;--ink:#14213d;--brass:#a8741a;--brass-soft:#f1e3c6;--pos:#2f6f4f;--neg:#a63d40;--bar:#14213d;--bar-bg:#e8e3d6;--warn-bg:#fbefd5;--gb:#3b6ea5;--gd:#b7791f;--ge:#1f7a7a;--f-conc:#6b5ba8;--f-rig:#b0432b;--f-num:#8a5f10;--f-tri:#3b6ea5;--f-ctx:#6b7280;--src-l:#46556f;--src-j:#a8741a;--src-d:#6b5ba8;--src-s:#8a8473;--cell-fg:#fff}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0f1420;--fg:#e6e8ee;--mut:#9aa3b5;--card:#171e2d;--line:#2a3347;--ink:#e6e8ee;--brass:#e0b05a;--brass-soft:#2c2616;--pos:#6fc79a;--neg:#e58487;--bar:#e0b05a;--bar-bg:#222b3e;--warn-bg:#2c2616;--gb:#7fb0e6;--gd:#e0b05a;--ge:#5fc4c4;--f-conc:#b3a7ee;--f-rig:#f09a85;--f-num:#e0b05a;--f-tri:#7fb0e6;--f-ctx:#a3abb9;--src-l:#8fa0c0;--src-j:#e0b05a;--src-d:#b3a7ee;--src-s:#9a9684;--cell-fg:#0f1420;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0f1420;--fg:#e6e8ee;--mut:#9aa3b5;--card:#171e2d;--line:#2a3347;--ink:#e6e8ee;--brass:#e0b05a;--brass-soft:#2c2616;--pos:#6fc79a;--neg:#e58487;--bar:#e0b05a;--bar-bg:#222b3e;--warn-bg:#2c2616;--gb:#7fb0e6;--gd:#e0b05a;--ge:#5fc4c4;--f-conc:#b3a7ee;--f-rig:#f09a85;--f-num:#e0b05a;--f-tri:#7fb0e6;--f-ctx:#a3abb9;--src-l:#8fa0c0;--src-j:#e0b05a;--src-d:#b3a7ee;--src-s:#9a9684;--cell-fg:#0f1420;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--fg);font:16px/1.6 Inter,system-ui,sans-serif;margin:0;padding-block:0 56px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
.w{max-width:940px;margin:0 auto}
h1,h2,h3{font-family:"Space Grotesk",Inter,sans-serif;color:var(--ink);text-wrap:balance;line-height:1.2;margin:0}
header{padding:40px 0 20px;border-bottom:2px solid var(--ink)}
.eyebrow{font:600 12px/1 Inter;letter-spacing:.14em;text-transform:uppercase;color:var(--brass);margin-bottom:14px}
h1{font-size:clamp(30px,6vw,46px);font-weight:700;letter-spacing:-.02em}
.lede{color:var(--mut);max-width:64ch;margin:14px 0 0;font-size:17px}
nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 0}
nav a{font:500 13px Inter;color:var(--ink);text-decoration:none;border:1px solid var(--line);background:var(--card);border-radius:999px;padding:6px 12px}
nav a:hover,nav a:focus-visible{border-color:var(--brass);outline:none}
section{padding:36px 0 4px}
h2{font-size:clamp(22px,4vw,28px);font-weight:600;margin-bottom:6px}
h2 small{display:block;font:600 12px/1 Inter;letter-spacing:.12em;text-transform:uppercase;color:var(--brass);margin-bottom:8px}
h3{font-size:17px;font-weight:600;margin:0 0 10px}
h3 .sub{font:400 13px Inter}
p{margin:10px 0;max-width:70ch}
.sub{color:var(--mut)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0 0}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}
.k b{display:block;font:700 28px/1.1 "Space Grotesk";color:var(--ink);font-variant-numeric:tabular-nums}
.k span{font-size:13px;color:var(--mut)}
.stack{display:flex;gap:3px;margin:22px 0 6px;height:44px}
.stack div{display:flex;align-items:center;justify-content:center;border-radius:6px;color:var(--cell-fg);font:600 13px Inter;min-width:0;padding:0 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:var(--gc)}
.stackn{font-size:12.5px;color:var(--mut);margin:0}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:14px 0;min-width:0}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}
.grid2>*{min-width:0}
.tw{overflow-x:auto;margin:10px 0;border:1px solid var(--line);border-radius:10px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{font:600 12px Inter;letter-spacing:.06em;text-transform:uppercase;color:var(--mut);background:var(--bar-bg);white-space:nowrap}
tr:last-child td{border-bottom:0}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.hl{background:var(--brass-soft);font-weight:600}
td.pos{color:var(--pos);font-weight:600}td.neg{color:var(--neg);font-weight:600}
.bt{height:9px;background:var(--bar-bg);border-radius:5px;overflow:hidden;display:block;min-width:90px;margin:3px 0}
.bt i{display:block;height:100%;background:var(--bar);border-radius:5px}
.bt.ref i{background:var(--mut);opacity:.55}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;background:var(--gb)}
.dot.d{background:var(--gd)}.dot.e{background:var(--ge)}
.gb{--gc:var(--gb)}.gd{--gc:var(--gd)}.ge{--gc:var(--ge)}
/* cartões de achado */
.fcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:12px;margin:18px 0}
.fc2{background:var(--card);border:1px solid var(--line);border-top:3px solid var(--brass);border-radius:10px;padding:14px 16px;min-width:0}
.fc2 .big{font:700 30px/1 "Space Grotesk";color:var(--ink);font-variant-numeric:tabular-nums}
.fc2 h3{font-size:15px;margin:8px 0 4px}
.fc2 p{font-size:14px;margin:4px 0}
.fc2 details{margin-top:6px;font-size:13.5px}
.fc2 summary,details.dt>summary{cursor:pointer;color:var(--brass);font-weight:600;font-size:13.5px}
.fc2 summary:focus-visible,details.dt>summary:focus-visible{outline:2px solid var(--brass)}
details.dt{margin:12px 0}
details.dt>summary{padding:6px 0}
/* barras que divergem do zero */
.dvh{display:grid;grid-template-columns:minmax(120px,170px) 1fr 150px;gap:8px 12px;font-size:12px;color:var(--mut);margin:12px 0 0}
.dvr{display:grid;grid-template-columns:minmax(120px,170px) 1fr 150px;gap:8px 12px;align-items:center;font-size:13.5px;padding:6px 0;border-top:1px solid var(--line)}
.dvr .nm{min-width:0;display:flex;align-items:center}.dvr .nm .dot{flex:none}
.dvt{position:relative;height:14px;background:var(--bar-bg);border-radius:7px}
.dvt i{position:absolute;top:0;bottom:0}
.dvt i.up{left:50%;background:var(--pos);border-radius:0 7px 7px 0}
.dvt i.dn{background:var(--neg);border-radius:7px 0 0 7px}
.dvt u{position:absolute;left:50%;top:-3px;bottom:-3px;width:2px;background:var(--ink);text-decoration:none;opacity:.6}
.dvv{text-align:right;font-variant-numeric:tabular-nums;min-width:0;overflow-wrap:anywhere}
.dvv b{display:block;font-size:14px}.dvv span{font-size:12px;color:var(--mut)}
.dvv .up{color:var(--pos)}.dvv .dn{color:var(--neg)}
/* mapa de cobertura (um quadrado por item do edital) */
.sq{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0 6px}
.sq a,.sq span{width:28px;height:28px;border-radius:6px;display:flex;align-items:center;justify-content:center;font:600 12px Inter;text-decoration:none;font-variant-numeric:tabular-nums}
.sq a{background:var(--gc);color:var(--cell-fg)}
.sq a:hover,.sq a:focus-visible{outline:2px solid var(--ink);outline-offset:1px}
.sq span{border:1px dashed var(--line);color:var(--mut);background:transparent}
.top1{font-size:13.5px;color:var(--fg);margin:2px 0 0}
.lg{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:var(--mut);margin:8px 0}
.lg i{display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:6px;background:var(--gc,var(--bar))}
.lg i.vz{background:transparent;border:1px dashed var(--mut)}
.br{display:grid;grid-template-columns:minmax(120px,1.1fr) minmax(120px,1.4fr) 84px;gap:4px 12px;align-items:center;padding:7px 0;border-top:1px solid var(--line);font-size:13.5px}
.br:first-of-type{border-top:0}
.bt2{position:relative;height:12px;background:var(--bar-bg);border-radius:6px}
.bt2 i{position:absolute;left:0;top:0;bottom:0;background:var(--gc,var(--bar));border-radius:6px}
.bt2 u{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--neg);text-decoration:none}
.bv{text-align:right;font-variant-numeric:tabular-nums;color:var(--mut);font-size:13px}
.bq{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:5px}
.qc{font:600 11.5px Inter;border:1px solid var(--line);background:var(--bar-bg);color:var(--ink);border-radius:5px;padding:1px 7px;text-decoration:none;font-variant-numeric:tabular-nums}
.qc:hover,.qc:focus-visible{border-color:var(--brass);outline:none}
.unc{font-size:13px;color:var(--mut);margin:10px 0 0;max-width:none}
.leg{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;color:var(--mut);margin:6px 0 0}
.leg u{display:inline-block;width:2px;height:12px;background:var(--neg);vertical-align:-2px;margin-right:6px;text-decoration:none}
.note{background:var(--warn-bg);border-radius:10px;padding:12px 14px;font-size:14px;margin:14px 0}
.find{list-style:none;padding:0;margin:16px 0;display:grid;gap:10px}
.find li{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--brass);border-radius:8px;padding:12px 14px}
.find strong{color:var(--ink)}
.find.num{counter-reset:s}
.find.num li{counter-increment:s;position:relative;padding-left:52px}
.find.num li::before{content:counter(s);position:absolute;left:14px;top:12px;width:26px;height:26px;border-radius:50%;background:var(--ink);color:var(--bg);font:700 13px/26px "Space Grotesk";text-align:center}
/* mapa das 100 questões */
.mm{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 10px;font-size:13px;color:var(--mut)}
.mm button{font:500 12.5px Inter;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:5px 11px;cursor:pointer}
.mm button[aria-pressed="true"]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.map{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;max-width:560px}
.map a{aspect-ratio:1;border-radius:5px;display:flex;align-items:center;justify-content:center;font:600 12px Inter;color:var(--cell-fg);text-decoration:none;font-variant-numeric:tabular-nums;background:var(--cg)}
.map[data-mode="f"] a{background:var(--cf)}.map[data-mode="p"] a{background:var(--cp)}
.map a.x{background:transparent!important;border:1.5px dashed var(--mut);color:var(--mut)}
.map a:hover,.map a:focus-visible{outline:2px solid var(--ink);outline-offset:1px}
.lgs{display:none}.lgs.on{display:flex}
.fbar{background:var(--bg);padding:8px 0 4px;border-bottom:1px solid var(--line);margin-top:10px}
.fbar .filters{margin:0 0 6px;flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px;scrollbar-width:thin}.fbar .filters button{flex:none}
@media(min-width:700px){.fbar{position:sticky;top:0;z-index:5}}
.filters{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}
.filters button{font:500 12.5px Inter;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:999px;padding:5px 11px;cursor:pointer}
.filters button[data-f]::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--fc);margin-right:6px}
.filters button[aria-pressed="true"]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.filters button:focus-visible,.mm button:focus-visible{outline:2px solid var(--brass)}
[data-f="conc"]{--fc:var(--f-conc)}[data-f="rig"]{--fc:var(--f-rig)}[data-f="num"]{--fc:var(--f-num)}[data-f="tri"]{--fc:var(--f-tri)}[data-f="ctx"]{--fc:var(--f-ctx)}
.qtab{min-width:760px}
.qtab td{font-size:13.5px}
.qtab tr{scroll-margin-top:120px}
.as{color:var(--mut);font-size:12.5px;margin-top:2px}
.nt{font-size:12.5px;margin-top:5px;color:var(--fg);border-left:2px solid var(--brass);padding-left:8px}
.pg{display:inline-block;font:600 11px Inter;letter-spacing:.01em;background:color-mix(in srgb,var(--fc) 14%,transparent);color:var(--fc);border:1px solid color-mix(in srgb,var(--fc) 35%,transparent);border-radius:4px;padding:2px 6px;margin:0 4px 4px 0;cursor:pointer}
.fn{display:inline-block;font:600 11.5px Inter;padding:1px 7px;border-radius:4px;color:var(--cell-fg);background:var(--cs)}
tr.an td.n:last-of-type{color:var(--neg)}
tr:target td{background:var(--brass-soft)}
/* matriz de pegadinhas */
.hm{display:grid;grid-template-columns:minmax(86px,170px) repeat(5,minmax(0,1fr));gap:4px;font-size:12px;align-items:center}
.hm .hd{text-align:center;color:var(--mut);font-size:11.5px;line-height:1.25;padding:0 2px}
.hm .c{min-height:30px;border-radius:5px;display:flex;align-items:center;justify-content:center;font:600 12.5px Inter;font-variant-numeric:tabular-nums;background:color-mix(in srgb,var(--fc) var(--a),transparent)}
.hm .rn{font-size:13px;line-height:1.2;overflow-wrap:anywhere}
.fh{display:flex;align-items:baseline;gap:10px;margin:26px 0 6px;border-bottom:2px solid var(--fc);padding-bottom:4px;font-size:16px}
.fh span{font:400 13px Inter;color:var(--mut)}
.pgc{border-left:4px solid var(--fc)}
.pgc p{margin:6px 0}.pgc .how{color:var(--mut);font-size:14px}
.pgh{display:flex;justify-content:space-between;gap:12px;align-items:baseline}
.cnt{font:600 12px Inter;color:var(--brass);white-space:nowrap}
.letters{display:flex;gap:14px;align-items:flex-end;height:140px;margin:10px 0 4px}
.lb{flex:1;display:flex;flex-direction:column;align-items:center;height:100%;justify-content:flex-end;gap:4px;font-variant-numeric:tabular-nums}
.lbar{width:100%;max-width:56px;flex:1;display:flex;align-items:flex-end;background:var(--bar-bg);border-radius:6px 6px 0 0;overflow:hidden}
.lbar i{display:block;width:100%;background:var(--bar)}
div.b{display:grid;grid-template-columns:110px 1fr 70px;gap:10px;align-items:center;font-size:13.5px;margin:4px 0}
.pdisc{display:grid;gap:10px;margin:12px 0}
.pdisc div{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:11px 14px}
.pdisc b{color:var(--ink)}
footer{margin-top:44px;padding-top:16px;border-top:1px solid var(--line);color:var(--mut);font-size:13px}
footer a{color:var(--ink)}
@media(max-width:700px){
.qtab{min-width:0}.qtab thead{display:none}
.qtab,.qtab tbody{display:block}
.qtab tr{display:block;border:1px solid var(--line);border-radius:10px;margin:10px;padding:10px 12px;background:var(--card);scroll-margin-top:12px}
.qtab td{display:block;border:0;padding:3px 0;text-align:left!important;white-space:normal!important}
.qtab td[data-l]::before{content:attr(data-l) ": ";font:600 11px Inter;letter-spacing:.06em;text-transform:uppercase;color:var(--mut)}
.qtab td.n{font-size:15px}
}
@media(max-width:560px){.br{grid-template-columns:1fr 78px}.bt2{grid-column:1/-1;grid-row:2}div.b{grid-template-columns:90px 1fr 64px}.dvh,.dvr{grid-template-columns:minmax(0,1fr) 104px}.dvt{grid-column:1/-1;grid-row:2}.dvh .dh2{display:none}.hm{grid-template-columns:88px repeat(5,minmax(0,1fr))}.hm .rn{font-size:12px}.hm .hd{font-size:10.5px}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
'''

JS = r'''
(function(){
var NOMES={{nomes}};
var PEGS={{pegs}};
var rows=[].slice.call(document.querySelectorAll('#qb tr'));
var fd=document.getElementById('fd'),fp=document.getElementById('fp'),fc=document.getElementById('fc');
var sd='',sp='';
function mk(box,items,kind){
  var all=document.createElement('button');all.type='button';all.textContent='Todas';all.setAttribute('aria-pressed','true');all.dataset.v='';box.appendChild(all);
  items.forEach(function(it){var b=document.createElement('button');b.type='button';b.textContent=it[1];b.dataset.v=it[0];if(it[2])b.dataset.f=it[2];b.setAttribute('aria-pressed','false');box.appendChild(b)});
  box.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
    [].forEach.call(box.children,function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
    if(kind==='d')sd=b.dataset.v;else sp=b.dataset.v;apply();});
}
function apply(){var n=0;rows.forEach(function(r){var ok=(!sd||r.dataset.d===sd)&&(!sp||(' '+r.dataset.p+' ').indexOf(' '+sp+' ')>=0);r.hidden=!ok;if(ok)n++});
  fc.textContent=n+' de 100 questões exibidas.';}
function reset(){sd='';sp='';[].forEach.call(document.querySelectorAll('.filters'),function(b){[].forEach.call(b.children,function(x,i){x.setAttribute('aria-pressed',i===0?'true':'false')})});apply();}
mk(fd,NOMES,'d');mk(fp,PEGS,'p');apply();
rows.forEach(function(r){[].forEach.call(r.querySelectorAll('.pg'),function(t){t.title=t.title||('Filtrar por '+t.dataset.p);t.addEventListener('click',function(){
  var btn=[].filter.call(fp.children,function(x){return x.dataset.v===t.dataset.p})[0];if(btn)btn.click();})})});
window.addEventListener('hashchange',function(){var id=location.hash.slice(1);var el=id&&document.getElementById(id);if(el&&el.hidden){reset();el.scrollIntoView();}});
var mp=document.getElementById('qmap'),mb=document.getElementById('qmode');
if(mp&&mb){mb.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
  [].forEach.call(mb.querySelectorAll('button'),function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
  mp.dataset.mode=b.dataset.m;[].forEach.call(document.querySelectorAll('.lgs'),function(l){l.classList.toggle('on',l.dataset.m===b.dataset.m)});});}
})();
'''

def css(): return CSS

def js(nomes_json, pegs_json): return JS.replace('{{nomes}}', nomes_json).replace('{{pegs}}', pegs_json)

def pegs_filter(PEGN, ordem):
    return [[k, PEGN[k], FAM[k]] for k in ordem]

# ---------------- abertura
def stack_bar(parts):
    """parts: [(rótulo, n, classe b/d/e)]"""
    tot = sum(p[1] for p in parts)
    segs = ''.join(f'<div class="g{c}" style="flex:{n} 1 0;" title="{E(l)}: {n} questões">{E(l)} · {n}</div>' for l, n, c in parts)
    return f'<div class="stack" role="img" aria-label="Composição da prova por grupo: ' + '; '.join(f'{l} {n}' for l, n, _ in parts) + f'">{segs}</div>'

# ---------------- edital × prova: barras que divergem do zero
def div_bars(rows, ref_label):
    """rows: [(nome, classe_grupo, prova, media, ref_ou_None)]"""
    rows = sorted(rows, key=lambda r: -(r[2] - r[3]))
    mx = max(abs(r[2] - r[3]) for r in rows) or 1
    f = lambda x: f'{x:.1f}'.replace('.', ',')
    out = f'<div class="dvh"><span>Disciplina</span><span class="dh2">À esquerda: a prova trouxe menos que a média. À direita: trouxe mais.</span><span style="text-align:right">Prova · média</span></div>'
    for nome, g, a, m, h in rows:
        d = a - m; w = abs(d) / mx * 50
        bar = f'<i class="up" style="width:{w:.1f}%"></i>' if d >= 0 else f'<i class="dn" style="left:{50-w:.1f}%;width:{w:.1f}%"></i>'
        sign = '+' if d > 0.05 else ''
        cls = 'up' if d > 0.5 else 'dn' if d < -0.5 else ''
        ref = f' · {ref_label} {f(h)}' if h else ''
        out += (f'<div class="dvr"><div class="nm"><span class="dot {g}"></span><b>{E(nome)}</b></div><div class="dvt" role="img" aria-label="{E(nome)}: prova {a}, média {f(m)}, diferença {sign}{f(d)}">{bar}<u></u></div>'
                f'<div class="dvv"><b class="{cls}">{sign}{f(d)}</b><span>{a} · {f(m)}{ref}</span></div></div>')
    return out

# ---------------- cobertura do edital: um quadrado por item
def cov_cards(ORDEM, NOME, GRUPO, QED, ED, C):
    html_out = ''; cov_tot = blk_tot = 0
    for d in ORDEM:
        n = QED[d]; blocks = ED[d]; nb = len(blocks); exp = 100 / nb
        qs = collections.defaultdict(list)
        for c in C:
            if c['disc'] == d: qs[c['bloco']].append(c['n'])
        cov = [b for b in blocks if b[0] in qs]; unc = [b for b in blocks if b[0] not in qs]
        cov_tot += len(cov); blk_tot += nb
        sq = ''
        for bid, lab in blocks:
            if bid in qs:
                k = len(qs[bid]); q0 = qs[bid][0]
                sq += f'<a href="#q{q0}" title="{E(lab)}: {k} questão(ões)">{k}</a>'
            else:
                sq += f'<span title="{E(lab)}: não caiu"></span>'
        top = sorted(cov, key=lambda b: -len(qs[b[0]]))
        t1 = (f'<p class="top1">Mais cobrado: <b>{E(top[0][1])}</b> ({len(qs[top[0][0]])} q).</p>' if top and len(qs[top[0][0]]) > 1 else '<p class="top1">Nenhum item se repetiu: cada um que caiu valeu 1 questão.</p>') if top else ''
        rowsb = ''
        for bid, lab in top:
            k = len(qs[bid]); sh = k / n * 100
            chips = ''.join(f'<a class="qc" href="#q{q}">{q}</a>' for q in qs[bid])
            rowsb += f'<div class="br"><div class="bl">{E(lab)}</div><div class="bt2"><i style="width:{sh:.0f}%"></i><u style="left:{exp:.0f}%"></u></div><div class="bv">{k} q · {sh:.0f}%</div><div class="bq">{chips}</div></div>'
        uncl = f'<p class="unc"><b>Não caíram ({len(unc)} de {nb} itens):</b> ' + '; '.join(E(l) for _, l in unc) + '.</p>' if unc else ''
        html_out += (f'<div class="card g{GRUPO[d]}"><h3><span class="dot {GRUPO[d]}"></span>{E(NOME[d])} <span class="sub">· {n} questões · {len(cov)} de {nb} itens do edital cobrados</span></h3>'
                     f'<div class="sq" role="group" aria-label="Itens do edital de {E(NOME[d])}">{sq}</div>{t1}'
                     f'<details class="dt"><summary>Ver itens, percentuais e o que não caiu</summary><p class="sub" style="margin:4px 0">A marca vermelha é o peso uniforme esperado ({exp:.0f}% por item); a barra é a parcela que o item ocupou.</p>{rowsb}{uncl}</details></div>')
    return html_out, cov_tot, blk_tot

# ---------------- mapa das 100 questões e tabela
def qmap(C, GRUPO, FONTE, gnomes):
    cells = ''
    for c in C:
        f = c['fonte'].lower()
        fam = FAM.get(c['peg'][0], 'ctx') if c['peg'] else None
        cp = f'var(--f-{fam})' if fam else 'var(--bar-bg)'
        xx = c['gab'] == 'X'
        gtxt = 'anulada' if xx else 'gabarito ' + c['gab']
        cells += f'<a href="#q{c["n"]}"{" class=\"x\"" if xx else ""} title="Questão {c["n"]} · {c["disc"]} · {E(FONTE[c["fonte"]])} · {gtxt}" style="--cg:var(--g{GRUPO[c["disc"]]});--cf:var(--src-{f});--cp:{cp}">{c["n"]}</a>'
    anu = '<span><i class="vz"></i>Anulada</span>' if any(c['gab'] == 'X' for c in C) else ''
    lg = ''.join(f'<span><i class="g{g}"></i>{E(n)}</span>' for g, n in gnomes) + anu
    lf = ''.join(f'<span><i style="--gc:var(--src-{k})"></i>{n}</span>' for k, n in [('l', 'Lei'), ('j', 'Jurisprudência'), ('d', 'Doutrina'), ('s', 'Conceito')]) + anu
    lp = ''.join(f'<span><i style="--gc:var(--f-{k})"></i>{FAMNOME[k]}</span>' for k in FAMORD) + anu
    return (f'<div class="mm" id="qmode" role="group" aria-label="Colorir o mapa por"><span>Colorir por:</span><button type="button" data-m="g" aria-pressed="true">Grupo</button>'
            f'<button type="button" data-m="f" aria-pressed="false">Fonte exigida</button><button type="button" data-m="p" aria-pressed="false">1ª pegadinha</button></div>'
            f'<div class="map" id="qmap" data-mode="g">{cells}</div>'
            f'<div class="lg lgs on" data-m="g">{lg}</div><div class="lg lgs" data-m="f">{lf}</div><div class="lg lgs" data-m="p">{lp}</div>'
            f'<p class="sub" style="margin:2px 0 0">Clique numa questão para ir à linha dela.</p>')

def qrows(C, GRUPO, bl_label, FONTE, FMT, PEGN):
    qt = ''
    for c in C:
        ch = ''.join(f'<span class="pg" data-p="{p}" data-f="{FAM[p]}" title="{E(PEGN[p])}: clique para filtrar">{E(PEGN[p])}</span>' for p in c['peg'])
        qt += (f'<tr id="q{c["n"]}"{" class=\"an\"" if c["gab"] == "X" else ""} data-d="{c["disc"]}" data-p="{" ".join(c["peg"])}"><td class="n"><b>{c["n"]}</b></td><td data-l="Disciplina"><span class="dot {GRUPO[c["disc"]]}"></span>{c["disc"]}</td>'
               f'<td>{E(bl_label(c))}<div class="as">{E(c["assunto"])}</div><div class="nt">{E(c["nota"])}</div></td>'
               f'<td data-l="Fonte e formato"><span class="fn" style="--cs:var(--src-{c["fonte"].lower()})">{E(FONTE[c["fonte"]])}</span><div class="as">{E(FMT[c["fmt"]])}</div></td><td class="n" data-l="Gabarito">{"<b>Anulada</b>" if c["gab"] == "X" else "<b>" + c["gab"] + "</b>"}</td><td data-l="Pegadinhas">{ch}</td></tr>')
    return qt

# ---------------- pegadinhas
def heat(C, ORDEM, NOME):
    cnt = {d: {k: 0 for k in FAMORD} for d in ORDEM}
    for c in C:
        for k in {FAM[p] for p in c['peg']}: cnt[c['disc']][k] += 1
    mx = max(v for d in cnt.values() for v in d.values()) or 1
    out = '<div class="hm" role="table" aria-label="Pegadinhas por disciplina e família"><span></span>' + ''.join(f'<span class="hd" data-f="{k}"><b style="color:var(--fc)">{FAMNOME[k]}</b></span>' for k in FAMORD)
    for d in ORDEM:
        out += f'<span class="rn" title="{E(NOME[d])}">{E(NOME[d])}</span>'
        for k in FAMORD:
            v = cnt[d][k]; a = 6 if v == 0 else 16 + 70 * v / mx
            out += f'<div class="c" data-f="{k}" style="--a:{a:.0f}%" title="{E(NOME[d])}, {FAMNOME[k]}: {v} questões">{v if v else ""}</div>'
    out += '</div><p class="sub" style="margin:8px 0 0">Número de questões da disciplina com pelo menos uma pegadinha da família. Uma questão pode entrar em mais de uma família.</p>'
    fam_legend = '<div class="lg" style="margin-top:10px">' + ''.join(f'<span data-f="{k}"><i style="--gc:var(--fc)"></i><b>{FAMNOME[k]}</b>: {FAMDESC[k]}</span>' for k in FAMORD) + '</div>'
    return out + fam_legend

def pg_cards(DEF, C, E=E):
    cnt = collections.Counter(p for c in C for p in c['peg'])
    qs = collections.defaultdict(list)
    for c in C:
        for p in c['peg']: qs[p].append(c['n'])
    out = ''
    for k in FAMORD:
        codes = [p for p in DEF if FAM[p] == k and cnt[p]]
        if not codes: continue
        nq = len({c['n'] for c in C if any(FAM[p] == k for p in c['peg'])})
        out += f'<h3 class="fh" data-f="{k}">{FAMNOME[k]} <span>{nq} questões com alguma pegadinha da família</span></h3>'
        for p in sorted(codes, key=lambda p: -cnt[p]):
            t, desc, how = DEF[p]
            chips = ''.join(f'<a class="qc" href="#q{q}">{q}</a>' for q in qs[p][:60])
            out += f'<div class="card pgc" data-f="{k}"><div class="pgh"><b>{E(t)}</b><span class="cnt">{cnt[p]} questões</span></div><p>{E(desc)}</p><p class="how"><b>Como se defender:</b> {E(how)}</p><div class="bq">{chips}</div></div>'
    return out
