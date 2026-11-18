#!/usr/bin/env python3
"""Gera paineis/painel_editais.html a partir de dados/editais.json.

HTML autossuficiente (sem internet, sem bibliotecas externas). Os dados ficam
embutidos em <script type="application/json"> e são lidos com JSON.parse,
nunca executados. Rode de novo sempre que editais.json mudar.

Uso: py -3 -X utf8 -I scripts/gerar_painel_editais.py
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRADA = os.path.join(RAIZ, "dados", "editais.json")
SAIDA = os.path.join(RAIZ, "paineis", "painel_editais.html")

MODELO = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Painel de editais e bancas · Polícia Civil</title>
<style>
:root{
  --bg:#f4f5f7;--panel:#fff;--ink:#141b2b;--muted:#566070;--line:#dde1e7;--accent:#1f7a52;
  --ok:#2e7d4f;--warn:#b5541c;--info:#1d3a6e;--chip:#eaeef5;--soft-warn:#fbeee4;--soft-ok:#e5f3ea;--soft-info:#e6ecf7;
  --f:"Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif;--mono:ui-monospace,Consolas,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#0f171b;--panel:#162228;--ink:#e4ecef;--muted:#93a4ac;--line:#26353c;--accent:#5cc489;
  --ok:#5cc489;--warn:#f08a4b;--info:#8fb4f0;--chip:#1d2d34;--soft-warn:#33241a;--soft-ok:#173026;--soft-info:#1a2638}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--f);font-size:15px;line-height:1.45}
.wrap{max-width:1200px;margin:0 auto;padding:20px 16px 56px;display:grid;gap:16px}
h1{margin:0;font-size:clamp(22px,4vw,32px)}
h2{margin:0;font-size:18px}
.eyebrow{font:11px var(--mono);text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.muted{color:var(--muted)}
header{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;align-items:flex-end;border-bottom:2px solid var(--ink);padding-bottom:12px}
.big{font-size:34px;font-weight:700;color:var(--accent);line-height:1;text-align:right}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:14px 16px}
.alert{border-left:4px solid var(--warn);background:var(--soft-warn);padding:10px 14px;border-radius:4px}
.filtros{display:flex;flex-wrap:wrap;gap:12px;align-items:end}
.filtros label{display:grid;gap:4px;font-size:13px;color:var(--muted)}
select,input[type=search]{font:inherit;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink);min-width:150px}
.cards{display:grid;gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--info);border-radius:8px;padding:14px 16px;display:grid;gap:10px}
.card.destaque{border-left-color:var(--warn)}
.topo{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline}
.titulo{font-size:17px;font-weight:650}
.badges{display:flex;flex-wrap:wrap;gap:6px}
.b{display:inline-block;font:12px var(--mono);padding:2px 9px;border-radius:999px;border:1px solid var(--line);background:var(--chip);white-space:nowrap}
.b.ok{background:var(--soft-ok);color:var(--ok);border-color:var(--ok)}
.b.warn{background:var(--soft-warn);color:var(--warn);border-color:var(--warn)}
.b.info{background:var(--soft-info);color:var(--info);border-color:var(--info)}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.k{display:grid;gap:1px}
.k span:first-child{font:11px var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.k b{font-size:15px}
.rodape{display:flex;flex-wrap:wrap;gap:10px 18px;font-size:13px}
details summary{cursor:pointer;color:var(--accent);font-size:13px}
details ul{margin:6px 0 0;padding-left:20px;font-size:13px;color:var(--muted)}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:5px 8px;border-bottom:1px solid var(--line);text-align:left}
th{font:11px var(--mono);text-transform:uppercase;color:var(--muted);font-weight:500}
a{color:var(--accent)}
footer{font-size:12px;color:var(--muted)}
.vazio{padding:24px;text-align:center;color:var(--muted)}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="eyebrow">Polícia Civil · Delegado e Oficial Investigador · monitoramento</div>
      <h1>Painel de editais e bancas</h1>
      <div class="muted" id="sub"></div>
    </div>
    <div><div class="big" id="total">–</div><div class="eyebrow">concursos acompanhados</div></div>
  </header>

  <section class="alert" id="proximas" hidden></section>

  <section class="panel">
    <div class="filtros" role="group" aria-label="Filtros">
      <label>Cargo<select id="f-cargo"><option value="">Todos</option><option value="delegado">Delegado</option><option value="oficial_investigador">Oficial Investigador</option></select></label>
      <label>Banca<select id="f-banca"></select></label>
      <label>UF<select id="f-uf"></select></label>
      <label>Situação<select id="f-status"></select></label>
      <label>Caderno<select id="f-caderno"><option value="">Todos</option><option value="nao_aplicada">Prova ainda não aplicada</option><option value="aplicada_nao_confirmado">Aplicada, caderno não confirmado</option><option value="disponivel_confirmado">Caderno confirmado</option></select></label>
      <label style="flex:1;min-width:200px">Buscar<input type="search" id="busca" placeholder="UF, órgão, banca"></label>
    </div>
  </section>

  <section class="cards" id="lista" aria-live="polite"></section>

  <section class="panel">
    <h2>Como ler os selos</h2>
    <table>
      <tbody>
        <tr><td><span class="b ok">edital oficial</span></td><td>O edital foi aberto no site da banca ou do órgão nesta verificação.</td></tr>
        <tr><td><span class="b warn">edital não confirmado</span></td><td>Dado vindo de notícia de preparatório. Pode ter mudado por retificação; conferir no site da banca.</td></tr>
        <tr><td><span class="b info">prova a aplicar</span></td><td>Ainda não há caderno. Depois da prova, incluir o caderno e o gabarito na base (ver COMO_ATUALIZAR.md).</td></tr>
        <tr><td><span class="b warn">caderno não confirmado</span></td><td>A prova já aconteceu, mas não confirmei que o caderno e o gabarito foram publicados.</td></tr>
        <tr><td><span class="b ok">caderno confirmado</span></td><td>Caderno e gabarito localizados e já classificados na base de questões.</td></tr>
      </tbody>
    </table>
  </section>

  <footer id="rodape-geral"></footer>
</div>

<script type="application/json" id="dados">__DADOS__</script>
<script>
const D = JSON.parse(document.getElementById('dados').textContent);
const E = D.editais;
const HOJE = new Date(); HOJE.setHours(0,0,0,0);
const STATUS = {previsto:'Previsto',autorizado:'Autorizado',banca_definida:'Banca definida',edital_publicado:'Edital publicado',inscricoes_abertas:'Inscrições abertas',inscricoes_encerradas:'Inscrições encerradas',prova_marcada:'Prova marcada',prova_realizada:'Prova realizada',homologado:'Homologado',cancelado:'Cancelado'};
const CAD = {nao_aplicada:['prova a aplicar','info'],aplicada_nao_confirmado:['caderno não confirmado','warn'],disponivel_confirmado:['caderno confirmado','ok']};
const CARGO = {delegado:'Delegado',oficial_investigador:'Oficial Investigador',outros:'Outros cargos'};
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const dt = s => { if(!s) return null; const [a,m,d] = s.split('-').map(Number); return new Date(a,m-1,d); };
const fdt = s => { const d = dt(s); return d ? d.toLocaleDateString('pt-BR') : '–'; };
const dias = s => { const d = dt(s); return d ? Math.round((d - HOJE)/86400000) : null; };
const brl = v => v == null ? '–' : v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'});
const n = v => v == null ? '–' : v.toLocaleString('pt-BR');

function textoDias(s){
  const x = dias(s); if(x === null) return '';
  if(x === 0) return 'hoje'; if(x === 1) return 'amanhã'; if(x === -1) return 'ontem';
  return x > 0 ? 'em ' + x + ' dias' : 'há ' + (-x) + ' dias';
}
function resumoVagas(e){
  const v = e.vagas || {}; const p = [];
  if(v.total != null) p.push(n(v.total) + ' no total');
  if(v.delegado != null && e.cargos_painel.includes('delegado')) p.push(n(v.delegado) + ' Delegado');
  if(v.imediatas != null) p.push(n(v.imediatas) + ' imediatas');
  if(v.cadastro_reserva != null) p.push(n(v.cadastro_reserva) + ' cadastro de reserva');
  return p.join(' · ') || '–';
}
function proximaData(e){
  const d = e.datas || {}; const c = [];
  ['inscricao_fim','prova_objetiva','prova_discursiva'].forEach(k => { if(d[k]) c.push([k,d[k]]); });
  return c;
}

// filtros
function opcoes(sel, valores, todos){
  sel.innerHTML = '<option value="">' + todos + '</option>' + valores.map(v => '<option value="'+esc(v[0])+'">'+esc(v[1])+'</option>').join('');
}
const uniq = a => [...new Set(a)].sort((x,y)=>x.localeCompare(y,'pt-BR'));
opcoes(document.getElementById('f-banca'), uniq(E.map(e => e.banca || 'Banca não definida')).map(b => [b,b]), 'Todas');
opcoes(document.getElementById('f-uf'), uniq(E.map(e => e.uf)).map(u => [u,u]), 'Todas');
opcoes(document.getElementById('f-status'), uniq(E.map(e => e.status)).map(s => [s, STATUS[s] || s]), 'Todas');

function card(e){
  const cad = CAD[e.caderno.status] || ['sem informação','warn'];
  const bOk = e.edital_oficial.confirmado ? '<span class="b ok">edital oficial</span>' : '<span class="b warn">edital não confirmado</span>';
  const prova = e.datas && e.datas.prova_objetiva;
  const proximo = prova && dias(prova) !== null && dias(prova) >= 0 && dias(prova) <= 3;
  const datas = proximaData(e).map(([k,v]) => {
    const r = {inscricao_fim:'Fim das inscrições',prova_objetiva:'Prova objetiva',prova_discursiva:'Prova discursiva'}[k];
    return '<div class="k"><span>'+r+'</span><b>'+fdt(v)+'</b><span>'+textoDias(v)+'</span></div>';
  }).join('');
  const link = (u,t) => u ? '<a href="'+esc(u)+'" target="_blank" rel="noopener">'+t+'</a>' : '';
  const links = [link(e.edital_oficial.url, 'página/edital da banca'), ...(e.fontes||[]).filter(f => /^https?:/.test(f)).slice(0,2).map((f,i) => link(f,'fonte '+(i+1)))].filter(Boolean).join(' · ');
  const ress = (e.ressalvas||[]).concat(e.observacao ? [e.observacao] : []);
  return '<article class="card'+(proximo?' destaque':'')+'">'
    + '<div class="topo"><div class="titulo">'+esc(e.orgao)+' · '+esc(e.cargo)+' · '+esc(e.ano)+'</div>'
    + '<div class="badges"><span class="b info">'+esc(STATUS[e.status]||e.status)+'</span>'+bOk+'<span class="b '+cad[1]+'">'+cad[0]+'</span></div></div>'
    + '<div class="grade">'
    + '<div class="k"><span>Banca</span><b>'+esc(e.banca || 'não definida')+'</b></div>'
    + '<div class="k"><span>Vagas</span><b>'+resumoVagas(e)+'</b></div>'
    + '<div class="k"><span>Salário inicial</span><b>'+brl(e.salario_inicial)+'</b></div>'
    + '<div class="k"><span>Taxa</span><b>'+brl(e.taxa)+'</b></div>'
    + datas + '</div>'
    + '<div class="muted" style="font-size:13px">Caderno: '+esc(e.caderno.nota||'')+'</div>'
    + '<div class="rodape">'+links+'<span class="muted">verificado em '+fdt(e.ultima_verificacao)+'</span></div>'
    + (ress.length ? '<details><summary>Ressalvas ('+ress.length+')</summary><ul>'+ress.map(r => '<li>'+esc(r)+'</li>').join('')+'</ul></details>' : '')
    + '</article>';
}

function ordem(a,b){
  const pa = a.datas && a.datas.prova_objetiva, pb = b.datas && b.datas.prova_objetiva;
  const fa = pa && dias(pa) >= 0, fb = pb && dias(pb) >= 0;
  if(fa && fb) return dt(pa) - dt(pb);
  if(fa) return -1; if(fb) return 1;
  return (b.ano - a.ano) || a.uf.localeCompare(b.uf);
}

function render(){
  const c = document.getElementById('f-cargo').value, b = document.getElementById('f-banca').value,
        u = document.getElementById('f-uf').value, s = document.getElementById('f-status').value,
        k = document.getElementById('f-caderno').value, q = document.getElementById('busca').value.trim().toLowerCase();
  const r = E.filter(e =>
    (!c || e.cargos_painel.includes(c)) && (!b || (e.banca || 'Banca não definida') === b) && (!u || e.uf === u) &&
    (!s || e.status === s) && (!k || e.caderno.status === k) &&
    (!q || (e.uf+' '+e.orgao+' '+e.cargo+' '+(e.banca||'')).toLowerCase().includes(q))).sort(ordem);
  document.getElementById('lista').innerHTML = r.length ? r.map(card).join('') : '<div class="vazio panel">Nenhum concurso com esse filtro.</div>';
}
['f-cargo','f-banca','f-uf','f-status','f-caderno'].forEach(id => document.getElementById(id).addEventListener('change', render));
document.getElementById('busca').addEventListener('input', render);

// próximas provas (até 7 dias)
const prox = E.filter(e => e.datas && e.datas.prova_objetiva && dias(e.datas.prova_objetiva) >= 0 && dias(e.datas.prova_objetiva) <= 7)
              .sort((a,b) => dt(a.datas.prova_objetiva) - dt(b.datas.prova_objetiva));
if(prox.length){
  const el = document.getElementById('proximas'); el.hidden = false;
  el.innerHTML = '<b>Provas nos próximos 7 dias:</b> ' + prox.map(e => esc(e.orgao)+' '+esc(e.cargo)+' ('+fdt(e.datas.prova_objetiva)+', '+textoDias(e.datas.prova_objetiva)+')').join(' · ')
               + '. Depois da prova, inclua o caderno e o gabarito na base.';
}

document.getElementById('total').textContent = E.length;
document.getElementById('sub').textContent = 'Base verificada em ' + fdt(D._meta.verificacao_rodada || D._meta.data_consulta) + '. Datas relativas calculadas pela data de hoje do seu computador.';
document.getElementById('rodape-geral').innerHTML = '<b>Ressalvas gerais:</b> ' + (D._meta.ressalvas_gerais || []).map(esc).join(' ') + ' <b>Serviço independente de preparação, sem vínculo com a FGV, o Cebraspe, a Fundação Aroeira, a SES-TO ou a Polícia Civil. Estimativa probabilística, nunca garantia.</b>';
render();
</script>
</body>
</html>
"""


def main():
    with open(ENTRADA, encoding="utf-8") as f:
        dados = json.load(f)
    # evita fechar a tag <script> por acidente se algum texto trouxer "</"
    carga = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    html = MODELO.replace("__DADOS__", carga)
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with open(SAIDA, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(SAIDA, len(html), "bytes,", len(dados["editais"]), "concursos")


if __name__ == "__main__":
    main()
