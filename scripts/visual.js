/* Cronograma visual (seção 10.3). Mesmo código na aba "Visual" do planejador e no HTML exportado (window.VIS.render).
   Entrada V: instantâneo do plano (sem dados pessoais); progresso e acertos vêm dos ganchos hk (navegador de quem usa). */
(function(){
'use strict';
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const DIAS = ['seg','ter','qua','qui','sex','sáb','dom'];
const TIPO = {teoria:'teoria', questoes:'questões', revisao:'revisão', simulado:'simulado', discursiva:'discursiva'};
const LET = {teoria:'T', questoes:'Q', revisao:'R', simulado:'SIM', discursiva:'DISC'};
const CORT = ['teoria','questoes','revisao','simulado','discursiva'];
const NUCT = n => n === 4 ? 'Cauda' : 'N' + n;
const fh = q => { const h = Math.floor(q / 4), m = (q % 4) * 15; return h + 'h' + (m ? String(m).padStart(2, '0') : ''); };
const toD = s => { const p = s.split('-').map(Number); return new Date(Date.UTC(p[0], p[1] - 1, p[2])); };
const diff = (a, b) => Math.round((toD(a) - toD(b)) / 864e5);
const wd = s => (toD(s).getUTCDay() + 6) % 7;
const fdt = s => s.slice(8, 10) + '/' + s.slice(5, 7) + '/' + s.slice(0, 4);
const dd = s => s.slice(8, 10) + '/' + s.slice(5, 7);
const hojeISO = () => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
const sum = (a, f) => a.reduce((s, x) => s + f(x), 0);
const pct = (a, b) => b ? Math.round(100 * a / b) : 0;

function render(root, V, hk){
  hk = hk || {};
  const HJ = (hk.hoje && hk.hoje()) || hojeISO();
  const fe = id => !!(hk.getFeito && hk.getFeito(id));
  const nomeD = c => (V.discs.find(d => d.c === c) || {}).n || c;
  const S0 = {aba: 'resumo', disc: '', tipo: '', nuc: '', sem: '', busca: '', pend: false, atr: false, dia: ''}, S = hk.estado || S0;
  Object.keys(S0).forEach(k => { if (S[k] === undefined) S[k] = S0[k]; });
  if (S.disc && !V.discs.some(d => d.c === S.disc)) S.disc = '';
  const B = V.blocos.map((b, i) => [b, i]).sort((x, y) => x[0].d < y[0].d ? -1 : x[0].d > y[0].d ? 1 : x[1] - y[1]).map(x => x[0]), byId = Object.fromEntries(B.map(b => [b.id, b]));
  const semanas = []; V.dias.forEach((d, i) => { (semanas[Math.floor(i / 7)] = semanas[Math.floor(i / 7)] || []).push(d); });
  const diaBl = {}; B.forEach(b => { (diaBl[b.d] = diaBl[b.d] || []).push(b); });
  const semDe = d => Math.floor(diff(d, V.inicio) / 7);
  const wd0 = V.dias.length ? wd(V.dias[0].d) : 0;
  const okD = b => !S.disc || b.c === S.disc;
  const atrasado = b => b.d < HJ && !fe(b.id);
  const totQ = sum(B, b => b.q), feitoQ = sum(B.filter(b => fe(b.id)), b => b.q);
  const semHoje = Math.max(0, Math.min(semanas.length - 1, Math.floor(diff(HJ, V.inicio) / 7)));

  if (root._visOff) root._visOff();  // evita ouvintes duplicados quando o plano é redesenhado na mesma raiz
  const offs = [], ouve = (ev, fn) => { root.addEventListener(ev, fn); offs.push(() => root.removeEventListener(ev, fn)); };
  root._visOff = () => offs.forEach(f => f());
  root.classList.add('vis');
  root.innerHTML = '<div class="v-top"></div><div class="v-barra" id="v-barra"></div><div class="v-tabs" role="tablist" aria-label="Seções"></div><div id="v-corpo"></div>' + (hk.rodape ? '<div class="v-rod">' + esc(V.aviso) + '</div>' : '');
  const tip = document.createElement('div'); tip.className = 'tip'; tip.hidden = true; root.appendChild(tip);

  function topo(){
    root.querySelector('.v-top').innerHTML = '<div class="eyebrow">Cronograma visual · ' + esc(V.banca) + '</div><h2>' + esc(V.titulo) + '</h2><div class="note">' + esc(V.cenario) + ' · ' + fdt(V.inicio) + ' a ' + fdt(V.prova) + (V.hip ? ' (data da prova hipotética: o edital ainda não saiu)' : '') + ' · recorte: ' + esc(V.recorte) + ' · ' + esc(V.gerado) + '</div>';
  }
  function barra(){
    const el = root.querySelector('#v-barra'), ativo = document.activeElement && document.activeElement.id;
    el.innerHTML = '<label>Disciplina <select id="f-disc"><option value="">todas</option>' + V.discs.map(d => '<option value="' + esc(d.c) + '"' + (S.disc === d.c ? ' selected' : '') + '>' + esc(d.n) + '</option>').join('') + '</select></label>'
      + '<button class="v-btn" data-act="limpar">Limpar filtros</button>'
      + (hk.tema ? '<button class="v-btn" data-act="tema" aria-label="Alternar tema claro e escuro">Tema</button>' : '')
      + (hk.limparMarcas ? '<button class="v-btn" data-act="zerar">Zerar marcações</button>' : '')
      + '<span class="v-cont" id="v-cont" aria-live="polite"></span>';
    if (ativo === 'f-disc') el.querySelector('#f-disc').focus();
  }
  function tabs(){
    const T = [['resumo', 'Resumo'], ['disc', 'Disciplinas'], ['cal', 'Calendário'], ['crono', 'Cronograma'], ['protocolos', 'Protocolos'], ['check', 'Checklist']];
    root.querySelector('.v-tabs').innerHTML = T.map(t => '<button role="tab" id="tb-' + t[0] + '" aria-selected="' + (S.aba === t[0]) + '" data-act="aba" data-v="' + t[0] + '">' + t[1] + '</button>').join('');
  }
  const cont = (n, m, rot) => { const e = root.querySelector('#v-cont'); if (e) e.textContent = n + ' de ' + m + ' ' + rot; };

  // ---------- resumo ----------
  function vResumo(){
    const tot = t => sum(B.filter(b => b.t === t), b => b.q), atr = B.filter(atrasado);
    const dias = diff(V.prova, HJ), ant = diff(V.inicio, HJ), p = pct(feitoQ, totQ), R = 28, C = 2 * Math.PI * R;
    const comp = CORT.map(t => [t, tot(t)]).concat([['folga', V.folga]]).filter(x => x[1] > 0), tt = sum(comp, x => x[1]) || 1;
    const mx = Math.max.apply(null, semanas.map(ws => sum(ws, d => d.cap)).concat([1]));
    let h = '<div class="v-box"><div class="kpis">'
      + '<div class="kpi"><span class="eyebrow">Até a prova</span><b class="num">' + (dias < 0 ? 'encerrado' : dias + ' dias') + '</b><span class="note">' + (ant > 0 ? 'o plano começa em ' + ant + ' dias' : semanas.length + ' semanas de plano') + '</span></div>'
      + '<div class="kpi"><div class="anel"><svg width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="' + p + '% concluído"><circle cx="32" cy="32" r="' + R + '" fill="none" stroke="var(--chip)" stroke-width="8"/><circle cx="32" cy="32" r="' + R + '" fill="none" stroke="var(--good)" stroke-width="8" stroke-dasharray="' + (C * p / 100).toFixed(1) + ' ' + C.toFixed(1) + '" transform="rotate(-90 32 32)"/></svg><div><span class="eyebrow">Concluído</span><b class="num">' + p + '%</b><span class="note">' + fh(feitoQ) + ' de ' + fh(totQ) + '</span></div></div></div>'
      + '<div class="kpi' + (atr.length ? ' warn' : '') + '"><span class="eyebrow">Atrasados</span><b class="num">' + atr.length + '</b><span class="note">' + (atr.length ? fh(sum(atr, b => b.q)) + ' para recuperar' : 'nenhum bloco atrasado') + '</span></div>'
      + '<div class="kpi"><span class="eyebrow">Horas disponíveis</span><b class="num">' + fh(V.cap) + '</b><span class="note">folga ' + fh(V.folga) + ' · ' + V.tarefas.length + ' assuntos</span></div></div>';
    h += '<div><h3>Como as horas se dividem</h3><div class="comp" role="img" aria-label="Divisão das horas por tipo">' + comp.map(x => '<span class="t-' + x[0] + '" style="width:' + (100 * x[1] / tt).toFixed(2) + '%" data-tip="' + esc((x[0] === 'folga' ? 'folga' : TIPO[x[0]]) + ': ' + fh(x[1]) + ' (' + pct(x[1], tt) + '%)') + '"></span>').join('') + '</div>'
      + '<div class="leg">' + comp.map(x => '<span><i class="t-' + x[0] + '"></i>' + (x[0] === 'folga' ? 'folga' : TIPO[x[0]]) + ' ' + fh(x[1]) + '</span>').join('') + '</div></div>';
    h += '<div><h3>Carga por semana</h3><div class="note">Cada coluna é uma semana; clique para ir ao calendário dela. Losango magenta = semana com simulado; faixa laranja = semana de hoje.</div>'
      + '<div class="carga">' + semanas.map((ws, w) => { const bs = ws.flatMap(d => diaBl[d.d] || []), hq = sum(bs, b => b.q), cap = sum(ws, d => d.cap);
          return '<button data-act="semana" data-v="' + w + '" class="' + (w === semHoje ? 'hoje' : '') + '" aria-label="Semana ' + (w + 1) + ': ' + fh(hq) + '" data-tip="' + esc('Semana ' + (w + 1) + ' (' + dd(ws[0].d) + ' a ' + dd(ws[ws.length - 1].d) + ')\n' + fh(hq) + ' planejadas de ' + fh(cap) + ' disponíveis') + '">'
            + CORT.map(t => { const q = sum(bs.filter(b => b.t === t), b => b.q); return q ? '<span class="t-' + t + '" style="height:' + (100 * q / mx).toFixed(2) + '%"></span>' : ''; }).join('') + '</button>'; }).join('') + '</div>'
      + '<div class="carga-eixo">' + semanas.map((ws, w) => '<span>' + (B.some(b => b.t === 'simulado' && ws.some(d => d.d === b.d)) ? '<i class="sim-mk"></i>' : (w % 4 === 0 ? w + 1 : '')) + '</span>').join('') + '</div></div>';
    V.avisos.forEach(a => { h += '<div class="alerta">' + esc(a) + '</div>'; });
    if (V.fora.length) h += '<div class="alerta">' + V.fora.length + ' assuntos ficaram fora do plano (sem tempo ou não couberam): aumente as horas, adie a data ou reduza o recorte. Veja o Checklist.</div>';
    return h + '</div>';
  }

  // ---------- disciplinas ----------
  function vDisc(){
    const mx = Math.max.apply(null, V.discs.map(d => d.h).concat([1]));
    return '<div class="v-box"><div><h3>Horas por disciplina</h3><div class="note">Barra clara = horas no plano; escura = já feitas; traço = alvo. Clique para filtrar todas as abas por esta disciplina.</div></div>'
      + V.discs.map(d => { const bs = B.filter(b => b.c === d.c), fq = sum(bs.filter(b => fe(b.id)), b => b.q);
          return '<button class="disc-lin' + (S.disc === d.c ? ' sel' : '') + '" data-act="disc" data-v="' + esc(d.c) + '" data-tip="' + esc(d.n + '\n' + d.e.toLocaleString('pt-BR', {maximumFractionDigits: 1}) + ' questões esperadas\n' + fh(d.h) + ' no plano · ' + fh(fq) + ' feitas\nassuntos N1/N2/N3/cauda: ' + d.k.join(' / ')) + '">'
            + '<span class="d-n"><b>' + esc(d.n) + '</b></span><span class="d-f"><span class="fx ' + esc(d.f) + '">' + esc(d.f) + '</span></span>'
            + '<span class="d-b barra"><i style="width:' + (100 * d.h / mx).toFixed(1) + '%"></i><i class="f" style="width:' + (100 * fq / mx).toFixed(1) + '%"></i></span>'
            + '<span class="d-t num note">' + fh(d.h) + ' · ' + d.e.toLocaleString('pt-BR', {maximumFractionDigits: 1}) + ' q · ' + d.k.join('/') + '</span></button>'; }).join('') + '</div>';
  }

  // ---------- calendário ----------
  const chip = b => '<span class="chip t-' + b.t + (fe(b.id) ? ' feito' : '') + (okD(b) ? '' : ' dim') + (atrasado(b) ? ' atr' : '') + '" data-tip="' + esc(tipB(b)) + '">' + LET[b.t] + (b.c ? ' ' + esc(b.c) : '') + ' ' + fh(b.q) + '</span>';
  const tipB = b => TIPO[b.t] + (b.n ? ' ' + b.n : '') + ' · ' + fh(b.q) + '\n' + (b.k ? b.s + ' (' + nomeD(b.c) + ', ' + NUCT(b.u) + ')' : b.r)
    + ((b.p || []).length ? '\nComo estudar:\n' + b.p.map(p => p.nome + ': ' + p.tecnica).join('\n') : '')
    + (fe(b.id) ? '\nfeito' : atrasado(b) ? '\natrasado' : '');
  function vCal(){
    let h = '';
    if (S.dia) { const bs = (diaBl[S.dia] || []), dia = V.dias.find(d => d.d === S.dia) || {cap: 0, fo: 0};
      h += '<div class="detalhe"><div class="sem-h"><b>' + DIAS[wd(S.dia)] + ' ' + fdt(S.dia) + '</b><span class="note">' + fh(dia.cap) + ' disponíveis' + (dia.fo ? ' · folga ' + fh(dia.fo) : '') + '</span><button class="v-btn" data-act="fechar">Fechar</button></div>'
        + (bs.length ? bs.map(linha).join('') : '<div class="note">Dia livre: sem blocos.</div>') + '</div>'; }
    h += '<div class="v-box"><div class="sem-h"><div><h3>Calendário</h3><div class="note">Cor do dia = carga. Clique num dia para ver e marcar os blocos. Contorno laranja = hoje.</div></div><button class="v-btn" data-act="semana" data-v="' + semHoje + '">Ir para a semana de hoje</button></div>'
      + '<div class="leg">' + CORT.map(t => '<span><i class="t-' + t + '"></i>' + TIPO[t] + '</span>').join('') + '<span>· T teoria, Q questões, R revisão; letras = código da disciplina</span></div>';
    h += semanas.map((ws, w) => { const bs = ws.flatMap(d => diaBl[d.d] || []), fq = sum(bs.filter(b => fe(b.id)), b => b.q), tq = sum(bs, b => b.q);
      return '<section id="sem-' + w + '"><div class="sem-h"><b>Semana ' + (w + 1) + '</b><span class="note">' + dd(ws[0].d) + ' a ' + dd(ws[ws.length - 1].d) + ' · ' + fh(tq) + ' · ' + pct(fq, tq) + '% feito</span></div><div class="grade">'
        + ws.map(d => { const bl = diaBl[d.d] || [], q = sum(bl, b => b.q), carga = d.cap ? Math.min(1, q / d.cap) : 0;
            return '<button class="cel' + (d.d === HJ ? ' hoje' : '') + (S.dia === d.d ? ' sel' : '') + '" data-act="dia" data-v="' + d.d + '" style="--hc:color-mix(in srgb,var(--a) ' + Math.round(carga * 18) + '%,transparent)" aria-label="' + DIAS[wd(d.d)] + ' ' + fdt(d.d) + ': ' + (bl.length ? fh(q) : 'livre') + '"><span class="dt"><span>' + DIAS[wd(d.d)] + ' ' + dd(d.d) + '</span><span>' + (q ? fh(q) : '') + '</span></span><span style="display:grid;gap:2px;min-width:0">' + (bl.length ? bl.map(chip).join('') : '<span class="livre">livre</span>') + '</span></button>'; }).join('') + '</div></section>'; }).join('') + '</div>';
    return h;
  }

  // ---------- cronograma ----------
  function linha(b){
    const f = fe(b.id), a = atrasado(b);
    const metodo = (b.p || []).length ? '<details class="metodo"><summary>Como estudar: ' + b.p.map(p => esc(p.nome)).join(' + ') + '</summary><div class="instrucao">' + b.p.map(p => '<div><b>' + esc(p.nome) + ':</b> ' + esc(p.tecnica) + '</div>').join('') + '</div></details>' : '';
    return '<div class="lin' + (f ? ' feito' : '') + (a ? ' atr' : '') + '"><span class="l-c"><input type="checkbox" data-act="feito" data-v="' + esc(b.id) + '" ' + (f ? 'checked' : '') + ' aria-label="Concluído: ' + esc(b.k ? b.s : b.r) + '"></span>'
      + '<span class="l-d num">' + dd(b.d) + '</span><span class="l-w note">' + DIAS[wd(b.d)] + '</span><span class="l-t"><span class="pill t-' + b.t + '">' + TIPO[b.t] + (b.n ? ' ' + b.n : '') + '</span></span>'
      + '<div class="l-x tx">' + (b.k ? '<b>' + esc(b.s) + '</b> <span class="note">' + esc(nomeD(b.c)) + '</span>' : esc(b.r)) + (b.a ? ' <span class="note">(+' + b.a + ' d)</span>' : '') + metodo + '</div>'
      + '<span class="l-n">' + (b.k ? '<span class="nuc n' + b.u + '">' + NUCT(b.u) + '</span>' : '') + '</span><span class="l-h num note">' + fh(b.q) + '</span></div>';
  }
  function vCrono(){
    const q = S.busca.trim().toLowerCase();
    const L = B.filter(b => okD(b) && (!S.tipo || b.t === S.tipo) && (!S.nuc || (b.k && b.u === +S.nuc)) && (S.sem === '' || semDe(b.d) === +S.sem) && (!S.pend || !fe(b.id)) && (!S.atr || atrasado(b)) && (!q || ((b.s || b.r || '') + ' ' + nomeD(b.c)).toLowerCase().includes(q)));
    const opt = (v, t, cur) => '<option value="' + v + '"' + (String(cur) === String(v) ? ' selected' : '') + '>' + t + '</option>';
    let h = '<div class="v-box"><div class="v-barra" style="border:0;padding:0"><label>Tipo <select id="f-tipo">' + opt('', 'todos', S.tipo) + CORT.map(t => opt(t, TIPO[t], S.tipo)).join('') + '</select></label>'
      + '<label>Semana <select id="f-sem">' + opt('', 'todas', S.sem) + semanas.map((ws, w) => opt(w, (w + 1) + ' (' + dd(ws[0].d) + ')', S.sem)).join('') + '</select></label>'
      + '<label>Núcleo <select id="f-nuc">' + opt('', 'todos', S.nuc) + [1, 2, 3, 4].map(n => opt(n, NUCT(n), S.nuc)).join('') + '</select></label>'
      + '<input id="f-busca" type="search" placeholder="Buscar assunto" aria-label="Buscar assunto" value="' + esc(S.busca) + '">'
      + '<label><input type="checkbox" id="f-pend"' + (S.pend ? ' checked' : '') + '> só pendentes</label><label><input type="checkbox" id="f-atr"' + (S.atr ? ' checked' : '') + '> só atrasados</label></div>';
    const grupos = {}; L.forEach(b => { (grupos[semDe(b.d)] = grupos[semDe(b.d)] || []).push(b); });
    const ks = Object.keys(grupos).map(Number).sort((a, b) => a - b);
    h += ks.length ? ks.map(w => { const bs = grupos[w], fq = sum(bs.filter(b => fe(b.id)), b => b.q), tq = sum(bs, b => b.q), ws = semanas[w];
      return '<details class="vsem"' + (S.sem !== '' || w === semHoje || ks.length === 1 ? ' open' : '') + '><summary>Semana ' + (w + 1) + ' <span class="note">' + dd(ws[0].d) + ' a ' + dd(ws[ws.length - 1].d) + ' · ' + fh(tq) + ' · ' + bs.length + ' blocos</span><span class="barra" role="img" aria-label="' + pct(fq, tq) + '% feito"><i class="f" style="width:' + pct(fq, tq) + '%"></i></span></summary>' + bs.map(linha).join('') + '</details>'; }).join('') : '<div class="note">Nenhum bloco com estes filtros.</div>';
    cont(L.length, B.length, 'blocos');
    return h + '</div>';
  }

  function vProtocolos(){
    const grupos = V.protocolos || [];
    let h = '<div class="v-box"><div><h3>Protocolos associados</h3><div class="note">Protocolos usados nos blocos deste cronograma, agrupados pelos assuntos em que serão aplicados.</div></div>';
    if (!grupos.length) return h + '<div class="note">Nenhum protocolo associado: não há blocos de assunto neste recorte.</div></div>';
    h += grupos.map(g => '<details class="vsem"><summary><b>' + esc(g.nome) + '</b><span class="note">' + g.assuntos.length + ' assuntos</span></summary>'
      + '<div class="protocol-info"><div><b>Quando usar:</b> ' + esc(g.para) + '</div><div><b>Orientação:</b> ' + esc(g.tecnica) + '</div></div>'
      + '<div class="note"><b>Assuntos associados</b></div><ul class="protocol-list">'
      + g.assuntos.map(t => '<li><b>' + esc(t.sub) + '</b> <span class="nuc n' + t.nuc + '">' + NUCT(t.nuc) + '</span><span class="note">' + esc(nomeD(t.c)) + ' · blocos: ' + esc(t.fases.map(f => TIPO[f]).join(', ')) + '</span></li>').join('')
      + '</ul></details>').join('');
    return h + '</div>';
  }

  // ---------- checklist ----------
  function vCheck(){
    const fases = [['teoria', 'T', undefined, 'Teoria'], ['questoes', 'Q', undefined, 'Questões']].concat((V.revDias || [1, 7, 30]).map((d, k) => ['revisao', '+' + d, k + 1, 'Revisão +' + d + ' dias']));
    const ph = (key, f) => B.filter(b => b.k === key && b.t === f[0] && (f[2] === undefined || b.n === f[2]));
    let n = 0, h = '<div class="v-box"><div><h3>Checklist por assunto</h3><div class="note">Cada botão marca todos os blocos daquela fase. Campo de acerto: abaixo de ' + V.limite + '% fica em alerta' + (hk.acertoReplana ? ' e o planejador dá mais horas ao assunto.' : '.') + '</div></div>';
    V.discs.filter(d => !S.disc || d.c === S.disc).forEach(d => {
      const ts = V.tarefas.filter(t => t.c === d.c); if (!ts.length) return;
      const bs = B.filter(b => b.c === d.c), fq = sum(bs.filter(b => fe(b.id)), b => b.q);
      h += '<details class="vsem" open><summary>' + esc(d.n) + ' <span class="fx ' + esc(d.f) + '">' + esc(d.f) + '</span> <span class="note">' + ts.length + ' assuntos · ' + fh(fq) + ' de ' + fh(sum(bs, b => b.q)) + '</span><span class="barra" role="img" aria-label="' + pct(fq, sum(bs, b => b.q)) + '% feito"><i class="f" style="width:' + pct(fq, sum(bs, b => b.q)) + '%"></i></span></summary>'
        + '<div class="ck cab"><span>Assunto</span><span class="k-h">Horas</span>' + fases.map(f => '<span style="text-align:center">' + f[1] + '</span>').join('') + '<span class="k-a">Acerto %</span></div>'
        + ts.map(t => { n++; const ac = hk.getAcerto ? hk.getAcerto(t.k) : '', cl = ac === '' || ac == null ? '' : (+ac < V.limite ? ' ac-b' : ' ac-ok'), hq = sum(B.filter(b => b.k === t.k), b => b.q);
            return '<div class="ck"><span><b>' + esc(t.s) + '</b> <span class="nuc n' + t.u + '">' + NUCT(t.u) + '</span></span><span class="k-h num note">' + fh(hq) + '</span>'
              + fases.map((f, i) => { const bl = ph(t.k, f); if (!bl.length) return '<button class="st na" disabled aria-label="' + f[3] + ': sem bloco">-</button>'; const ok = bl.every(b => fe(b.id));
                  return '<button class="st' + (ok ? ' on' : '') + '" data-act="fase" data-k="' + esc(t.k) + '" data-f="' + i + '" aria-pressed="' + ok + '" aria-label="' + f[3] + ': ' + esc(t.s) + '" data-tip="' + esc(f[3] + ' · ' + bl.length + ' bloco(s) · ' + fh(sum(bl, b => b.q))) + '">' + (ok ? '✓' : '') + '</button>'; }).join('')
              + '<span class="k-a"><input type="number" min="0" max="100" step="1" data-act="acerto" data-v="' + esc(t.k) + '" value="' + esc(ac == null ? '' : ac) + '" class="' + cl.trim() + '" aria-label="Acerto em % de ' + esc(t.s) + '"></span></div>'; }).join('') + '</details>'; });
    if (V.fora.length) {
      const grupos = [1, 2, 3, 4].map(nuc => ({
        nuc,
        assuntos: V.fora.filter(t => t.u === nuc).sort((a, b) =>
          nomeD(a.c).localeCompare(nomeD(b.c), 'pt-BR') || (a.r || Number.MAX_SAFE_INTEGER) - (b.r || Number.MAX_SAFE_INTEGER) ||
          a.s.localeCompare(b.s, 'pt-BR'))
      })).filter(g => g.assuntos.length);
      h += '<details class="vsem"><summary>Fora do plano <span class="note">' + V.fora.length + ' assuntos (sem tempo ou não couberam)</span></summary>'
        + grupos.map(g => '<details class="vsem"><summary><span class="nuc n' + g.nuc + '">' + NUCT(g.nuc) + '</span> <span class="note">' + g.assuntos.length + ' assuntos</span></summary>'
          + g.assuntos.map(t => '<div class="ck" style="grid-template-columns:minmax(0,1fr) auto"><span><b>' + esc(t.s) + '</b> <span class="note">' + esc(nomeD(t.c)) + '</span></span><span class="note">' + esc(t.m) + '</span></div>').join('') + '</details>').join('')
        + '</details>';
    }
    cont(n, V.tarefas.length, 'assuntos');
    return h + '</div>';
  }

  function corpo(){
    const ativo = document.activeElement, id = ativo && ativo.id, pos = ativo && ativo.selectionStart;
    const el = root.querySelector('#v-corpo');
    el.setAttribute('role', 'tabpanel'); el.setAttribute('aria-labelledby', 'tb-' + S.aba);
    el.innerHTML = ({resumo: vResumo, disc: vDisc, cal: vCal, crono: vCrono, protocolos: vProtocolos, check: vCheck})[S.aba]();
    if (S.aba === 'resumo' || S.aba === 'disc' || S.aba === 'cal') cont(B.filter(okD).length, B.length, 'blocos');
    if (id) { const e = root.querySelector('#' + id); if (e && e.focus) { e.focus(); try { if (pos != null) e.setSelectionRange(pos, pos); } catch (x) {} } }
  }
  function tudo(){ topo(); barra(); tabs(); corpo(); }

  // ---------- eventos ----------
  const marcar = (ids, v) => { ids.forEach(i => hk.setFeito && hk.setFeito(i, v)); };
  ouve('click', e => {
    const t = e.target.closest('[data-act]'); if (!t || t.tagName === 'INPUT' || t.tagName === 'SELECT') return;
    const a = t.dataset.act, v = t.dataset.v;
    if (a === 'aba') { S.aba = v; tabs(); corpo(); }
    else if (a === 'disc') { S.disc = S.disc === v ? '' : v; barra(); corpo(); }
    else if (a === 'limpar') { Object.assign(S, {disc: '', tipo: '', nuc: '', sem: '', busca: '', pend: false, atr: false}); barra(); corpo(); }
    else if (a === 'dia') { S.dia = S.dia === v ? '' : v; corpo(); if (S.dia) { const d = root.querySelector('.detalhe'); if (d && d.scrollIntoView) d.scrollIntoView({block: 'nearest', behavior: 'smooth'}); } }
    else if (a === 'fechar') { S.dia = ''; corpo(); }
    else if (a === 'semana') { S.aba = 'cal'; tabs(); corpo(); const s = root.querySelector('#sem-' + v); if (s && s.scrollIntoView) s.scrollIntoView({block: 'start', behavior: 'smooth'}); }
    else if (a === 'fase') { const key = t.dataset.k, fases = [['teoria'], ['questoes']].concat((V.revDias || [1, 7, 30]).map((d, k) => ['revisao', k + 1])), f = fases[+t.dataset.f];
      const bl = B.filter(b => b.k === key && b.t === f[0] && (f[1] === undefined || b.n === f[1])); marcar(bl.map(b => b.id), !bl.every(b => fe(b.id))); corpo(); }
    else if (a === 'tema') { const r = document.documentElement, esc2 = r.getAttribute('data-theme') === 'dark' || (!r.getAttribute('data-theme') && matchMedia('(prefers-color-scheme:dark)').matches); r.setAttribute('data-theme', esc2 ? 'light' : 'dark'); }
    else if (a === 'zerar') { if (hk.limparMarcas && hk.limparMarcas()) corpo(); }
  });
  ouve('change', e => {
    const t = e.target, id = t.id;
    if (t.dataset && t.dataset.act === 'feito') { marcar([t.dataset.v], t.checked); corpo(); return; }
    if (t.dataset && t.dataset.act === 'acerto') { if (hk.setAcerto) hk.setAcerto(t.dataset.v, t.value === '' ? '' : Math.max(0, Math.min(100, +t.value))); corpo(); return; }
    if (id === 'f-disc') { S.disc = t.value; corpo(); } else if (id === 'f-tipo') { S.tipo = t.value; corpo(); } else if (id === 'f-sem') { S.sem = t.value; corpo(); } else if (id === 'f-nuc') { S.nuc = t.value; corpo(); }
    else if (id === 'f-pend') { S.pend = t.checked; corpo(); } else if (id === 'f-atr') { S.atr = t.checked; corpo(); }
  });
  ouve('input', e => { if (e.target.id === 'f-busca') { S.busca = e.target.value; corpo(); } });
  const mostra = (e) => { const t = e.target.closest && e.target.closest('[data-tip]'); if (!t) { tip.hidden = true; return; } tip.textContent = t.dataset.tip; tip.hidden = false;
    const r = t.getBoundingClientRect(), x = e.clientX || (r.left + r.width / 2), y = e.clientY || r.top; tip.style.left = Math.max(4, Math.min(innerWidth - tip.offsetWidth - 4, x + 12)) + 'px'; tip.style.top = Math.max(4, Math.min(innerHeight - tip.offsetHeight - 4, y + 14)) + 'px'; };
  ouve('pointermove', mostra); ouve('pointerleave', () => { tip.hidden = true; }); ouve('focusin', mostra); ouve('focusout', () => { tip.hidden = true; });
  ouve('keydown', e => { if (e.key === 'Escape') { tip.hidden = true; if (S.dia) { S.dia = ''; corpo(); } } });

  tudo();
  return {refresh: tudo, estado: S};
}
function montarExportado(root, V, K){
  let st = {f: {}, a: {}}; try { st = JSON.parse(localStorage.getItem(K) || 'null') || st; } catch (e) {}
  const salva = () => { try { localStorage.setItem(K, JSON.stringify(st)); } catch (e) {} };
  return render(root, V, {getFeito: id => !!st.f[id], setFeito: (id, v) => { if (v) st.f[id] = 1; else delete st.f[id]; salva(); },
    getAcerto: k => st.a[k] == null ? '' : st.a[k], setAcerto: (k, v) => { if (v === '') delete st.a[k]; else st.a[k] = v; salva(); },
    limparMarcas: () => { st = {f: {}, a: {}}; salva(); return true; }, tema: true, rodape: true});
}
window.VIS = {render, montarExportado, versao: 1};
})();
