/* Cronograma visual (seção 10.3). Mesmo código na aba "Visual" do planejador e no HTML exportado (window.VIS.render).
   Entrada V: instantâneo do plano (sem dados pessoais); progresso e acertos vêm dos ganchos hk (navegador de quem usa). */
(function(){
'use strict';
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

// Sanitização para innerHTML: escapa caracteres especiais antes de injetar HTML dinâmico
const sanitizar = s => esc(s);

// Criptografia simples via Web Crypto API (AES-GCM) com senha derivada
const CRYPTO_KEY = 'pcto_v1_key';
async function gerarChave(senha) {
  const enc = new TextEncoder();
  const keyMaterial = await crypto.subtle.importKey('raw', enc.encode(senha), 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey(
    {name: 'PBKDF2', salt: enc.encode('pcto_salt'), iterations: 100000, hash: 'SHA-256'},
    keyMaterial, {name: 'AES-GCM', length: 256}, false, ['encrypt', 'decrypt']
  );
}
async function criptografar(dados, senha = 'pcto_default') {
  try {
    const key = await gerarChave(senha);
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const enc = new TextEncoder();
    const cifrado = await crypto.subtle.encrypt({name: 'AES-GCM', iv}, key, enc.encode(JSON.stringify(dados)));
    const buffer = new Uint8Array(iv.length + cifrado.byteLength);
    buffer.set(iv, 0);
    buffer.set(new Uint8Array(cifrado), iv.length);
    return btoa(String.fromCharCode(...buffer));
  } catch(e) { return btoa(JSON.stringify(dados)); } // fallback sem cripto
}
async function descriptografar(base64, senha = 'pcto_default') {
  try {
    const key = await gerarChave(senha);
    const buffer = Uint8Array.from(atob(base64), c => c.charCodeAt(0));
    const iv = buffer.slice(0, 12);
    const dados = buffer.slice(12);
    const decifrado = await crypto.subtle.decrypt({name: 'AES-GCM', iv}, key, dados);
    return JSON.parse(new TextDecoder().decode(decifrado));
  } catch(e) {
    try { return JSON.parse(atob(base64)); } catch(e2) { return null; } // fallback sem cripto
  }
}
const lerStorage = k => { try { const v = localStorage.getItem(k); return v ? descriptografar(v) : null; } catch(e) { return null; } };
const gravarStorage = async (k, v) => { try { const cifrado = await criptografar(v); localStorage.setItem(k, cifrado); return true; } catch(e) { return false; } };
const DIAS = ['seg','ter','qua','qui','sex','sáb','dom'];
const TIPO = {teoria:'TEORIA', questoes:'QUESTÕES', revisao:'REVISÃO', simulado:'SIMULADO', discursiva:'DISCURSIVA'};
const LET = {teoria:'T', questoes:'Q', revisao:'R', simulado:'SIMULADO', discursiva:'DISCURSIVA'};
const CORT = ['teoria','questoes','revisao','simulado','discursiva'];
// Paleta Sólido × Claro Suave para máxima distinção visual entre disciplinas no mesmo dia
const DISC_ESTILO = {
  LP:  {bg:'#1D4ED8',fg:'#FFFFFF',bd:'#1E40AF'},
  DP:  {bg:'#B91C1C',fg:'#FFFFFF',bd:'#991B1B'},
  DPP: {bg:'#EDE9FE',fg:'#4C1D95',bd:'#A78BFA'},
  DC:  {bg:'#059669',fg:'#FFFFFF',bd:'#047857'},
  DA:  {bg:'#B45309',fg:'#FFFFFF',bd:'#92400E'},
  LPE: {bg:'#EA580C',fg:'#FFFFFF',bd:'#C2410C'},
  INF: {bg:'#0F172A',fg:'#FFFFFF',bd:'#334155'},
  CONT:{bg:'#78350F',fg:'#FFFFFF',bd:'#451A03'},
  LI:  {bg:'#0E7490',fg:'#FFFFFF',bd:'#155E75'},
  RLM: {bg:'#FAE8FF',fg:'#86198F',bd:'#E879F9'},
  DH:  {bg:'#FCE7F3',fg:'#9D174D',bd:'#F472B6'},
  EST: {bg:'#FEF3C7',fg:'#92400E',bd:'#FBBF24'},
  ARQ: {bg:'#F1F5F9',fg:'#334155',bd:'#94A3B8'},
  ETI: {bg:'#4D7C0F',fg:'#FFFFFF',bd:'#3F6212'},
  ML:  {bg:'#CCFBF1',fg:'#115E59',bd:'#2DD4BF'},
  CRIM:{bg:'#7E22CE',fg:'#FFFFFF',bd:'#6B21A8'},
  DCIV:{bg:'#E0F2FE',fg:'#0369A1',bd:'#38BDF8'},
  DPC: {bg:'#E0E7FF',fg:'#3730A3',bd:'#818CF8'},
  DAMB:{bg:'#D1FAE5',fg:'#065F46',bd:'#34D399'},
  DEMP:{bg:'#FFEDD5',fg:'#9A3412',bd:'#FB923C'},
  DFT: {bg:'#ECFCCB',fg:'#3F6212',bd:'#A3E635'},
  DEL: {bg:'#0369A1',fg:'#FFFFFF',bd:'#075985'},
  DAGR:{bg:'#3F6212',fg:'#FFFFFF',bd:'#365314'},
  DDIG:{bg:'#CFFAFE',fg:'#155E75',bd:'#22D3EE'},
  ING: {bg:'#DBEAFE',fg:'#1E3A8A',bd:'#60A5FA'},
  ATU: {bg:'#FEF9C3',fg:'#854D0E',bd:'#FACC15'},
  ADM: {bg:'#F3E8FF',fg:'#6B21A8',bd:'#C084FC'},
  REG: {bg:'#DCFCE7',fg:'#166534',bd:'#4ADE80'}
};
const estD = c => DISC_ESTILO[c] || {bg:'#475569',fg:'#FFFFFF',bd:'#334155'};
const corD = c => { const e = estD(c); return e.fg === '#FFFFFF' ? e.bg : e.fg; };
const DISC_CURTO = {LP:'Português',DP:'Direito Penal',DPP:'Proc. Penal',DC:'Constitucional',DA:'Administrativo',LPE:'Leg. Penal Esp.',INF:'Informática',CONT:'Contabilidade',LI:'Leg. Instituc.',RLM:'Rac. Lógico',DH:'Dir. Humanos',EST:'Estatística',ARQ:'Arquivologia',ETI:'Ética Púb.',ML:'Medicina Legal',CRIM:'Criminologia',DCIV:'Dir. Civil',DPC:'Proc. Civil',DAMB:'Dir. Ambiental',DEMP:'Empresarial',DFT:'Fin. e Tribut.',DEL:'Dir. Eleitoral',DAGR:'Direito Agrário',DDIG:'Direito Digital',ING:'Inglês',ATU:'Atualidades',ADM:'Administração',REG:'Conh. Regionais'};
const curtoD = c => DISC_CURTO[c] || c || '';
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
  const S0 = {aba: 'resumo', disc: '', tipo: '', nuc: '', sem: '', calSem: '', calTipo: '', ckDisc: '', ckNuc: '', ckBusca: '', ckExp: null, busca: '', pend: false, atr: false, dia: ''}, S = hk.estado || S0;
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
    const alunoTxt = V.aluno ? ' · Plano de ' + esc(V.aluno) : '';
    const ritmoTxt = V.ritmo ? ' · Ritmo: ' + esc(V.ritmo) : '';
    root.querySelector('.v-top').innerHTML = '<div class="eyebrow">Cronograma visual · ' + esc(V.banca) + alunoTxt + '</div><h2>' + esc(V.titulo) + '</h2><div class="note">' + esc(V.cenario) + ritmoTxt + ' · ' + fdt(V.inicio) + ' a ' + fdt(V.prova) + (V.hip ? ' (data da prova hipotética)' : ' (data oficial)') + ' · recorte: ' + esc(V.recorte) + ' · ' + esc(V.gerado) + '</div>';
  }
  function barra(){
    const el = root.querySelector('#v-barra'), ativo = document.activeElement && document.activeElement.id;
    el.innerHTML = '<label>Disciplina <select id="f-disc"><option value="">todas</option>' + V.discs.map(d => '<option value="' + esc(d.c) + '"' + (S.disc === d.c ? ' selected' : '') + '>' + esc(d.n) + '</option>').join('') + '</select></label>'
      + '<button class="v-btn" data-act="limpar">Limpar filtros</button>'
      + (hk.exportarPDF ? '<button class="v-btn" data-act="pdf" title="Baixar cronograma em PDF">📄 Exportar PDF</button>' : '')
      + (hk.exportarProg ? '<button class="v-btn" data-act="exp-prog" title="Salvar progresso em JSON para importar no Planejador online">💾 Exportar progresso</button>' : '')
      + (hk.imprimir ? '<button class="v-btn" data-act="imprimir">🖨️ Imprimir</button>' : '')
      + (hk.tema ? '<button class="v-btn" data-act="tema" aria-label="Alternar tema claro e escuro">🌗 Tema</button>' : '')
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
      + '<div class="kpi" style="--kc:var(--a)"><span class="eyebrow">⏳ Até a prova</span><b class="num">' + (dias < 0 ? 'encerrado' : dias + ' dias') + '</b><span class="note">' + (ant > 0 ? 'o plano começa em ' + ant + ' dias' : semanas.length + ' semanas de plano') + '</span></div>'
      + '<div class="kpi" style="--kc:var(--good)"><div class="anel"><svg width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="' + p + '% concluído"><circle cx="32" cy="32" r="' + R + '" fill="none" stroke="var(--chip)" stroke-width="8"/><circle cx="32" cy="32" r="' + R + '" fill="none" stroke="var(--good)" stroke-width="8" stroke-dasharray="' + (C * p / 100).toFixed(1) + ' ' + C.toFixed(1) + '" transform="rotate(-90 32 32)"/></svg><div><span class="eyebrow">🎯 Concluído</span><b class="num">' + p + '%</b><span class="note">' + fh(feitoQ) + ' de ' + fh(totQ) + '</span></div></div></div>'
      + '<div class="kpi' + (atr.length ? ' warn' : '') + '" style="--kc:' + (atr.length ? 'var(--warn)' : 'var(--good)') + '"><span class="eyebrow">' + (atr.length ? '⚠️ Atrasados' : '✓ Atrasados') + '</span><b class="num">' + atr.length + '</b><span class="note">' + (atr.length ? fh(sum(atr, b => b.q)) + ' para recuperar' : 'nenhum bloco atrasado') + '</span></div>'
      + '<div class="kpi" style="--kc:var(--accent)"><span class="eyebrow">⚡ Horas disponíveis</span><b class="num">' + fh(V.cap) + '</b><span class="note">folga ' + fh(V.folga) + ' · ' + V.tarefas.length + ' assuntos</span></div></div>';
    const totComp = sum(comp, x => x[1]) || 1;
    const corTipo = {teoria:'var(--a)', questoes:'var(--accent)', revisao:'var(--good)', simulado:'var(--ceb)', discursiva:'var(--fgv)', folga:'var(--c)'};
    h += '<div><h3>Como as horas se dividem</h3><div class="comp" role="region" aria-label="Divisão das horas por tipo">'
      + comp.map(x => { const p2 = pct(x[1], totComp), c = corTipo[x[0]] || 'var(--a)', lbl = x[0] === 'folga' ? 'FOLGA' : TIPO[x[0]];
          return '<div class="comp-card" style="--tc:' + c + '"><div><span class="pill" style="background:' + c + '">' + esc(lbl) + '</span></div><b>' + fh(x[1]) + '</b><div class="comp-bar"><i style="width:' + p2 + '%"></i></div><span class="note">' + p2 + '% do período</span></div>'; }).join('')
      + '</div></div>';
    const nCnt = [1, 2, 3, 4].map(n => V.tarefas.filter(t => t.u === n).length);
    const nDesc = [
      ['Núcleo 1', '50%', 'var(--a)', nCnt[0], 'Metade das questões da banca — entra primeiro com maior carga.'],
      ['Núcleo 2', '17% (acum. 67%)', 'var(--good)', nCnt[1], 'Segunda camada de alta recorrência na Cebraspe.'],
      ['Núcleo 3', '13% (acum. 80%)', 'var(--accent)', nCnt[2], 'Completa 80% do peso histórico antes da Cauda.'],
      ['Cauda', '20% diluído', 'var(--c)', nCnt[3], 'Menor retorno por hora; cortada automaticamente se o tempo for curto.']
    ];
    h += '<div><h3>Estratégia de Priorização (Edital × Pareto Cebraspe)</h3>'
      + '<div class="note" style="margin-bottom:8px">Por que isso aumenta sua nota: em vez de diluir o tempo no edital inteiro, o plano concentra suas horas nos <b>80% mais cobrados (Núcleos 1 a 3)</b> para maximizar acertos até a prova.</div>'
      + '<div class="comp" role="region" aria-label="Assuntos no plano por núcleo de Pareto">'
      + nDesc.map(([tit, pTxt, cor, qtd, dsc]) => '<div class="comp-card" style="--tc:' + cor + '"><div><span class="pill" style="background:' + cor + '">' + tit + ' · ' + pTxt + '</span></div><b>' + qtd + ' assuntos</b><span class="note">' + dsc + '</span></div>').join('')
      + '</div></div>';
    h += '<div><h3>Carga por semana</h3><div class="note">Clique em qualquer semana para abrir o Calendário diretamente nela.</div>'
      + '<div class="sem-grid">' + semanas.map((ws, w) => { const bs = ws.flatMap(d => diaBl[d.d] || []), hq = sum(bs, b => b.q) || 1, temSim = B.some(b => b.t === 'simulado' && ws.some(d => d.d === b.d));
          return '<button class="sem-card' + (w === semHoje ? ' hoje' : '') + '" data-act="semana" data-v="' + w + '">'
            + '<div class="sem-card-top"><span>Sem ' + (w + 1) + ' · ' + dd(ws[0].d) + '</span>' + (w === semHoje ? '<span class="pill t-questoes">HOJE</span>' : (temSim ? '<span class="pill t-simulado">SIMULADO</span>' : '')) + '</div>'
            + '<div class="sem-card-h"><span>' + fh(sum(bs, b => b.q)) + '</span><span class="note">' + bs.length + ' bl.</span></div>'
            + '<div class="sem-seg">' + CORT.map(t => { const q = sum(bs.filter(b => b.t === t), b => b.q); return q ? '<span class="t-' + t + '" style="width:' + (100 * q / hq).toFixed(1) + '%"></span>' : ''; }).join('') + '</div></button>'; }).join('') + '</div></div>';
    V.avisos.forEach(a => { h += '<div class="alerta">' + esc(a) + '</div>'; });
    if (V.fora.length) h += '<div class="alerta" style="border-left-color:var(--a)"><b>Priorização automática ativa:</b> seu plano selecionou os <b>' + V.tarefas.length + ' assuntos de maior incidência (N1–N3)</b> para caber nas suas horas até a prova. Os <b>' + V.fora.length + ' itens</b> listados no final do Checklist são de menor recorrência histórica (Cauda) — use a folga semanal para revisão rápida caso avance antes do previsto.</div>';
    return h + '</div>';
  }

  // ---------- disciplinas ----------
  function vDisc(){
    const mx = Math.max.apply(null, V.discs.map(d => d.h).concat([1]));
    return '<div class="v-box"><div><h3>Horas por disciplina</h3><div class="note">Barra clara = horas no plano; escura = já feitas; traço = alvo. Clique para filtrar todas as abas por esta disciplina.</div></div>'
      + V.discs.map(d => { const bs = B.filter(b => b.c === d.c), fq = sum(bs.filter(b => fe(b.id)), b => b.q);
          return '<button class="disc-lin' + (S.disc === d.c ? ' sel' : '') + '" data-act="disc" data-v="' + esc(d.c) + '" data-tip="' + esc(d.n + '\n' + d.e.toLocaleString('pt-BR', {maximumFractionDigits: 1}) + ' questões esperadas\n' + fh(d.h) + ' no plano · ' + fh(fq) + ' feitas\nassuntos N1/N2/N3/cauda: ' + d.k.join(' / ')) + '">'
            + '<span class="d-n" style="display:flex;align-items:center;gap:6px;min-width:0"><span class="disc-tag" style="--dc:' + corD(d.c) + '"><i class="disc-dot"></i>' + esc(d.c) + '</span><b style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + esc(d.n) + '</b></span><span class="d-f"><span class="fx ' + esc(d.f) + '">' + esc(d.f) + '</span></span>'
            + '<span class="d-b barra"><i style="width:' + (100 * d.h / mx).toFixed(1) + '%;background:' + corD(d.c) + ';opacity:.38"></i><i class="f" style="width:' + (100 * fq / mx).toFixed(1) + '%;background:' + corD(d.c) + '"></i></span>'
            + '<span class="d-t num note">' + fh(d.h) + ' · ' + d.e.toLocaleString('pt-BR', {maximumFractionDigits: 1}) + ' q · ' + d.k.join('/') + '</span></button>'; }).join('') + '</div>';
  }

  // ---------- calendário ----------
  const chip = b => {
    const qCls = ' q' + Math.min(6, Math.max(1, Math.round(b.q || 1)));
    const de = b.c ? estD(b.c) : {bg:'var(--a)',fg:'#fff',bd:'transparent'};
    const st = (b.t === 'simulado' || b.t === 'discursiva')
      ? ('--dc-bg:' + (b.t === 'simulado' ? 'var(--ceb)' : 'var(--fgv)') + ';--dc-fg:#fff;--dc-bd:transparent')
      : ('--dc-bg:' + de.bg + ';--dc-fg:' + de.fg + ';--dc-bd:' + de.bd);
    const nome = (b.t === 'simulado' || b.t === 'discursiva') ? TIPO[b.t] : esc(curtoD(b.c));
    const badge = (b.t === 'simulado' || b.t === 'discursiva') ? '' : '<span class="chip-t t-' + b.t + '">' + LET[b.t] + '</span>';
    const vis = okD(b) && (!S.calTipo || b.t === S.calTipo);
    return '<span class="chip' + qCls + (fe(b.id) ? ' feito' : '') + (vis ? '' : ' dim') + (atrasado(b) ? ' atr' : '') + '" style="' + st + '" data-tip="' + esc(tipB(b)) + '">'
      + badge + '<span class="chip-b"><span class="chip-n">' + nome + '</span><span class="chip-h">' + fh(b.q) + '</span></span></span>';
  };
  const tipB = b => TIPO[b.t] + (b.n ? ' ' + b.n : '') + ' · ' + fh(b.q) + '\n' + (b.k ? b.s + ' (' + nomeD(b.c) + ', ' + NUCT(b.u) + ')' : b.r)
    + ((b.p || []).length ? '\nComo estudar:\n' + b.p.map(p => p.nome + ': ' + p.tecnica).join('\n') : '')
    + (fe(b.id) ? '\nfeito' : atrasado(b) ? '\natrasado' : '');
  function vCal(){
    let h = '';
    if (S.dia) { const bs = (diaBl[S.dia] || []), dia = V.dias.find(d => d.d === S.dia) || {cap: 0, fo: 0};
      h += '<div class="detalhe"><div class="sem-h"><b>' + DIAS[wd(S.dia)] + ' ' + fdt(S.dia) + '</b><span class="note">' + fh(dia.cap) + ' disponíveis' + (dia.fo ? ' · folga ' + fh(dia.fo) : '') + '</span><button class="v-btn" data-act="fechar">Fechar</button></div>'
        + (bs.length ? bs.map(linha).join('') : '<div class="note">Dia livre: sem blocos.</div>') + '</div>'; }
    const opt = (v, t, cur) => '<option value="' + v + '"' + (String(cur) === String(v) ? ' selected' : '') + '>' + t + '</option>';
    const ativosWd = new Set();
    V.dias.forEach(d => { if (d.cap > 0 || (diaBl[d.d] || []).length > 0) ativosWd.add(wd(d.d)); });
    const podeCompactar = ativosWd.size > 0 && ativosWd.size < 7;
    const padraoCompacto = ativosWd.size > 0 && ativosWd.size <= 4;
    const filtrarAtivos = podeCompactar && (S.calTodos === undefined ? padraoCompacto : !S.calTodos);
    const nCols = filtrarAtivos ? ativosWd.size : 7;
    h += '<div class="v-box"><div class="sem-h"><div><h3>Calendário</h3><div class="note">Cor do dia = carga. Clique num dia para ver e marcar os blocos. Contorno laranja = hoje.</div></div><div style="display:flex;gap:8px;flex-wrap:wrap">'
      + (podeCompactar ? '<button class="v-btn" data-act="cal-dias">' + (filtrarAtivos ? 'Mostrar 7 dias' : 'Só dias ativos (' + ativosWd.size + ')') + '</button>' : '')
      + '<button class="v-btn" data-act="semana" data-v="' + semHoje + '">Ir para a semana de hoje</button></div></div>'
      + '<div class="v-barra" style="border:0;padding:0"><label>Semana <select id="cal-sem">' + opt('', 'todas', S.calSem) + semanas.map((ws, w) => opt(w, (w + 1) + ' (' + dd(ws[0].d) + ' a ' + dd(ws[ws.length - 1].d) + ')', S.calSem)).join('') + '</select></label>'
      + '<label>Tipo <select id="cal-tipo">' + opt('', 'todos', S.calTipo) + CORT.map(t => opt(t, TIPO[t], S.calTipo)).join('') + '</select></label></div>'
      + '<div class="leg">' + CORT.map(t => '<span><i class="t-' + t + '"></i>' + TIPO[t] + '</span>').join('') + '<span>· Botão esquerdo (T/Q/R) = tipo de estudo · Corpo colorido = disciplina · Altura = duração</span></div>';
    const semVis = semanas.map((ws, w) => ({ws, w})).filter(({w}) => S.calSem === '' || w === +S.calSem);
    const gradeStyle = filtrarAtivos ? ' style="grid-template-columns:repeat(' + nCols + ',minmax(0,1fr))"' : '';
    h += semVis.map(({ws, w}) => { const bs = ws.flatMap(d => diaBl[d.d] || []), fq = sum(bs.filter(b => fe(b.id)), b => b.q), tq = sum(bs, b => b.q);
      const wsExib = filtrarAtivos ? ws.filter(d => ativosWd.has(wd(d.d))) : ws;
      return '<section id="sem-' + w + '"><div class="sem-h"><b>Semana ' + (w + 1) + '</b><span class="note">' + dd(ws[0].d) + ' a ' + dd(ws[ws.length - 1].d) + ' · ' + fh(tq) + ' · ' + pct(fq, tq) + '% feito</span></div><div class="grade"' + gradeStyle + '>'
        + wsExib.map(d => { const bl = diaBl[d.d] || [], q = sum(bl, b => b.q), carga = d.cap ? Math.min(1, q / d.cap) : 0;
            return '<button class="cel' + (d.d === HJ ? ' hoje' : '') + (S.dia === d.d ? ' sel' : '') + '" data-act="dia" data-v="' + d.d + '" style="--hc:color-mix(in srgb,var(--a) ' + Math.round(carga * 18) + '%,transparent)" aria-label="' + DIAS[wd(d.d)] + ' ' + fdt(d.d) + ': ' + (bl.length ? fh(q) : 'livre') + '"><span class="dt"><span>' + DIAS[wd(d.d)] + ' ' + dd(d.d) + '</span><span>' + (q ? fh(q) : '') + '</span></span><span style="display:grid;gap:2px;min-width:0">' + (bl.length ? bl.map(chip).join('') : '<span class="livre">livre</span>') + '</span></button>'; }).join('') + '</div></section>'; }).join('') + '</div>';
    return h;
  }

  // ---------- cronograma ----------
  function linha(b){
    const f = fe(b.id), a = atrasado(b);
    const metodo = (b.p || []).length ? '<details class="metodo"><summary>Como estudar: ' + b.p.map(p => esc(p.nome)).join(' + ') + '</summary><div class="instrucao">' + b.p.map(p => '<div><b>' + esc(p.nome) + ':</b> ' + esc(p.tecnica) + '</div>').join('') + '</div></details>' : '';
    const treinar = (hk && hk.treinarHtml) ? hk.treinarHtml(b) : '';
    return '<div class="lin' + (f ? ' feito' : '') + (a ? ' atr' : '') + '"><span class="l-c"><input type="checkbox" data-act="feito" data-v="' + esc(b.id) + '" ' + (f ? 'checked' : '') + ' aria-label="Concluído: ' + esc(b.k ? b.s : b.r) + '"></span>'
      + '<span class="l-d num">' + dd(b.d) + '</span><span class="l-w note">' + DIAS[wd(b.d)] + '</span><span class="l-t"><span class="pill t-' + b.t + '">' + TIPO[b.t] + (b.n ? ' ' + b.n : '') + '</span></span>'
      + '<div class="l-x tx">' + (b.k ? '<b>' + esc(b.s) + '</b> <span class="disc-tag" style="--dc:' + corD(b.c) + '"><i class="disc-dot"></i>' + esc(nomeD(b.c)) + '</span>' : esc(b.r)) + (b.a ? ' <span class="note">(+' + b.a + ' d)</span>' : '') + metodo + treinar + '</div>'
      + '<span class="l-n">' + (b.k ? '<span class="nuc n' + b.u + '">' + NUCT(b.u) + '</span>' : '') + '</span><span class="l-h num note">' + fh(b.q) + '</span></div>';
  }
  function vCronoList(){
    const q = S.busca.trim().toLowerCase();
    const L = B.filter(b => okD(b) && (!S.tipo || b.t === S.tipo) && (!S.nuc || (b.k && b.u === +S.nuc)) && (S.sem === '' || semDe(b.d) === +S.sem) && (!S.pend || !fe(b.id)) && (!S.atr || atrasado(b)) && (!q || ((b.s || b.r || '') + ' ' + nomeD(b.c)).toLowerCase().includes(q)));
    const grupos = {}; L.forEach(b => { (grupos[semDe(b.d)] = grupos[semDe(b.d)] || []).push(b); });
    const ks = Object.keys(grupos).map(Number).sort((a, b) => a - b);
    cont(L.length, B.length, 'blocos');
    return ks.length ? ks.map(w => { const bs = grupos[w], fq = sum(bs.filter(b => fe(b.id)), b => b.q), tq = sum(bs, b => b.q), ws = semanas[w];
      return '<details class="vsem"' + (S.sem !== '' || w === semHoje || ks.length === 1 ? ' open' : '') + '><summary>Semana ' + (w + 1) + ' <span class="note">' + dd(ws[0].d) + ' a ' + dd(ws[ws.length - 1].d) + ' · ' + fh(tq) + ' · ' + bs.length + ' blocos</span><span class="barra" role="img" aria-label="' + pct(fq, tq) + '% feito"><i class="f" style="width:' + pct(fq, tq) + '%"></i></span></summary>' + bs.map(linha).join('') + '</details>'; }).join('') : '<div class="note">Nenhum bloco com estes filtros.</div>';
  }
  function vCrono(){
    const opt = (v, t, cur) => '<option value="' + v + '"' + (String(cur) === String(v) ? ' selected' : '') + '>' + t + '</option>';
    return '<div class="v-box"><div id="v-crono-hdr" class="v-barra" style="border:0;padding:0"><label>Tipo <select id="f-tipo">' + opt('', 'todos', S.tipo) + CORT.map(t => opt(t, TIPO[t], S.tipo)).join('') + '</select></label>'
      + '<label>Semana <select id="f-sem">' + opt('', 'todas', S.sem) + semanas.map((ws, w) => opt(w, (w + 1) + ' (' + dd(ws[0].d) + ')', S.sem)).join('') + '</select></label>'
      + '<label>Núcleo <select id="f-nuc">' + opt('', 'todos', S.nuc) + [1, 2, 3, 4].map(n => opt(n, NUCT(n), S.nuc)).join('') + '</select></label>'
      + '<input id="f-busca" type="search" placeholder="Buscar assunto" aria-label="Buscar assunto" value="' + esc(S.busca) + '">'
      + '<label><input type="checkbox" id="f-pend"' + (S.pend ? ' checked' : '') + '> só pendentes</label><label><input type="checkbox" id="f-atr"' + (S.atr ? ' checked' : '') + '> só atrasados</label></div>'
      + vCronoList() + '</div>';
  }

  function vProtocolos(){
    const grupos = V.protocolos || [];
    const protMeta = {fundamentos:['📘','var(--a)'], recuperacao:['⚡','var(--accent)'], questoes:['📝','var(--star)'], intercalada:['🔀','var(--fgv)'], espacada:['🔁','var(--good)']};
    let h = '<div class="v-box"><div><h3>Protocolos associados</h3><div class="note">Protocolos usados nos blocos deste cronograma, identificados por cor e agrupados pelos assuntos em que serão aplicados.</div></div>';
    if (!grupos.length) return h + '<div class="note">Nenhum protocolo associado: não há blocos de assunto neste recorte.</div></div>';
    h += grupos.map(g => {
      const [ico, cor] = protMeta[g.codigo] || ['📌', 'var(--a)'];
      return '<details class="vsem" style="border-left:4px solid ' + cor + '"><summary><b>' + ico + ' ' + esc(g.nome) + '</b><span class="note">' + g.assuntos.length + ' assuntos</span></summary>'
        + '<div class="protocol-info"><div><b>Quando usar:</b> ' + esc(g.para) + '</div><div><b>Orientação:</b> ' + esc(g.tecnica) + '</div></div>'
        + '<div class="note" style="padding:0 10px"><b>Assuntos associados</b></div><ul class="protocol-list">'
        + g.assuntos.map(t => '<li><b>' + esc(t.sub) + '</b> <span class="disc-tag" style="--dc:' + corD(t.c) + '"><i class="disc-dot"></i>' + esc(nomeD(t.c)) + '</span> <span class="nuc n' + t.nuc + '">' + NUCT(t.nuc) + '</span> <span class="note">· ' + esc(t.fases.map(f => TIPO[f]).join(', ')) + '</span></li>').join('')
        + '</ul></details>';
    }).join('');
    return h + '</div>';
  }

  // ---------- checklist ----------
  function vCheckList(){
    const fases = [['teoria', 'T', undefined, 'Teoria'], ['questoes', 'Q', undefined, 'Questões']].concat((V.revDias || [1, 7, 30]).map((d, k) => ['revisao', '+' + d, k + 1, 'Revisão +' + d + ' dias']));
    const ph = (key, f) => B.filter(b => b.k === key && b.t === f[0] && (f[2] === undefined || b.n === f[2]));
    const ckD = S.ckDisc || S.disc || '', ckQ = (S.ckBusca || '').trim().toLowerCase();
    let n = 0, h = '';
    V.discs.filter(d => !ckD || d.c === ckD).forEach((d, idxD) => {
      const ts = V.tarefas.filter(t => t.c === d.c && (!S.ckNuc || t.u === +S.ckNuc) && (!ckQ || t.s.toLowerCase().includes(ckQ)));
      if (!ts.length) return;
      const bs = B.filter(b => b.c === d.c), fq = sum(bs.filter(b => fe(b.id)), b => b.q);
      const aberto = S.ckExp !== null ? !!S.ckExp : (!!ckD || !!S.ckNuc || !!ckQ || idxD === 0);
      h += '<details class="vsem"' + (aberto ? ' open' : '') + ' style="--ncols:' + fases.length + ';border-left:4px solid ' + corD(d.c) + '"><summary><span class="disc-tag" style="--dc:' + corD(d.c) + '"><i class="disc-dot"></i>' + esc(d.c) + '</span> ' + esc(d.n) + ' <span class="fx ' + esc(d.f) + '">' + esc(d.f) + '</span> <span class="note">' + ts.length + ' assuntos · ' + fh(fq) + ' de ' + fh(sum(bs, b => b.q)) + '</span><span class="barra" role="img" aria-label="' + pct(fq, sum(bs, b => b.q)) + '% feito"><i class="f" style="width:' + pct(fq, sum(bs, b => b.q)) + '%;background:' + corD(d.c) + '"></i></span></summary>'
        + '<div class="ck cab"><span>Assunto</span><span class="k-h">Horas</span>' + fases.map(f => '<span style="text-align:center">' + f[1] + '</span>').join('') + '<span class="k-a">Acerto %</span></div>'
        + ts.map(t => { n++; const ac = hk.getAcerto ? hk.getAcerto(t.k) : '', cl = ac === '' || ac == null ? '' : (+ac < V.limite ? ' ac-b' : ' ac-ok'), hq = sum(B.filter(b => b.k === t.k), b => b.q);
            return '<div class="ck"><span><b>' + esc(t.s) + '</b> <span class="nuc n' + t.u + '">' + NUCT(t.u) + '</span>' + (hk.renderTaskActions ? hk.renderTaskActions(t) : '') + '</span><span class="k-h num note">' + fh(hq) + '</span>'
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
          + g.assuntos.map(t => '<div class="ck" style="grid-template-columns:minmax(0,1fr) auto"><span><b>' + esc(t.s) + '</b> <span class="note">' + esc(nomeD(t.c)) + '</span>' + (hk.renderTaskActions ? hk.renderTaskActions(t) : '') + '</span><span class="note">' + esc(t.m) + '</span></div>').join('') + '</details>').join('')
        + '</details>';
    }
    cont(n, V.tarefas.length, 'assuntos');
    return h;
  }
  function vCheck(){
    const opt = (v, t, cur) => '<option value="' + v + '"' + (String(cur) === String(v) ? ' selected' : '') + '>' + t + '</option>';
    const ckD = S.ckDisc || S.disc || '';
    return '<div class="v-box"><div><h3>Checklist por assunto</h3><div class="note">Cada botão marca todos os blocos daquela fase. Campo de acerto: abaixo de ' + V.limite + '% fica em alerta' + (hk.acertoReplana ? ' e o planejador dá mais horas ao assunto.' : '.') + '</div></div>'
      + '<div id="v-check-hdr" class="v-barra" style="border:0;padding:0"><label>Disciplina <select id="ck-disc">' + opt('', 'todas', ckD) + V.discs.map(d => opt(d.c, esc(d.n), ckD)).join('') + '</select></label>'
      + '<label>Núcleo <select id="ck-nuc">' + opt('', 'todos', S.ckNuc) + [1, 2, 3, 4].map(k => opt(k, NUCT(k), S.ckNuc)).join('') + '</select></label>'
      + '<input id="ck-busca" type="search" placeholder="Buscar assunto" aria-label="Buscar assunto no checklist" value="' + esc(S.ckBusca) + '">'
      + '<button type="button" class="v-btn" data-act="ck-exp">Expandir todas</button>'
      + '<button type="button" class="v-btn" data-act="ck-rec">Recolher todas</button></div>'
      + vCheckList() + '</div>';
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
    else if (a === 'semana') { S.aba = 'cal'; S.calSem = String(v); tabs(); corpo(); const s = root.querySelector('#sem-' + v); if (s && s.scrollIntoView) s.scrollIntoView({block: 'start', behavior: 'smooth'}); }
    else if (a === 'fase') { const key = t.dataset.k, fases = [['teoria'], ['questoes']].concat((V.revDias || [1, 7, 30]).map((d, k) => ['revisao', k + 1])), f = fases[+t.dataset.f];
      const bl = B.filter(b => b.k === key && b.t === f[0] && (f[1] === undefined || b.n === f[1])); marcar(bl.map(b => b.id), !bl.every(b => fe(b.id))); corpo(); }
    else if (a === 'tema') { const r = document.documentElement, esc2 = r.getAttribute('data-theme') === 'dark' || (!r.getAttribute('data-theme') && matchMedia('(prefers-color-scheme:dark)').matches); r.setAttribute('data-theme', esc2 ? 'light' : 'dark'); }
    else if (a === 'pdf') { if (hk.exportarPDF) hk.exportarPDF(); }
    else if (a === 'imprimir') { window.print(); }
    else if (a === 'exp-prog') { if (hk.exportarProg) hk.exportarProg(); }
    else if (a === 'cal-dias') { const ativosN = new Set(V.dias.filter(d => d.cap > 0 || (diaBl[d.d] || []).length > 0).map(d => wd(d.d))).size; const cur = S.calTodos === undefined ? !(ativosN > 0 && ativosN <= 4) : !!S.calTodos; S.calTodos = !cur; corpo(); }
    else if (a === 'ck-exp') { S.ckExp = true; corpo(); }
    else if (a === 'ck-rec') { S.ckExp = false; corpo(); }
    else if (a === 'zerar') { if (hk.limparMarcas && hk.limparMarcas()) corpo(); }
  });
  ouve('change', e => {
    const t = e.target, id = t.id;
    if (t.dataset && t.dataset.act === 'feito') { marcar([t.dataset.v], t.checked); corpo(); return; }
    if (t.dataset && t.dataset.act === 'acerto') { if (hk.setAcerto) hk.setAcerto(t.dataset.v, t.value === '' ? '' : Math.max(0, Math.min(100, +t.value))); corpo(); return; }
    if (id === 'f-disc') { S.disc = t.value; corpo(); } else if (id === 'f-tipo') { S.tipo = t.value; corpo(); } else if (id === 'f-sem') { S.sem = t.value; corpo(); } else if (id === 'f-nuc') { S.nuc = t.value; corpo(); } else if (id === 'cal-sem') { S.calSem = t.value; corpo(); } else if (id === 'cal-tipo') { S.calTipo = t.value; corpo(); } else if (id === 'ck-disc') { S.ckDisc = t.value; S.ckExp = null; corpo(); } else if (id === 'ck-nuc') { S.ckNuc = t.value; S.ckExp = null; corpo(); }
    else if (id === 'f-pend') { S.pend = t.checked; corpo(); } else if (id === 'f-atr') { S.atr = t.checked; corpo(); }
  });
  const atualizarApos = (hdrId, html) => {
    const hdr = root.querySelector('#' + hdrId);
    if (!hdr) { corpo(); return; }
    while (hdr.nextSibling) hdr.nextSibling.remove();
    hdr.insertAdjacentHTML('afterend', html);
  };
  ouve('input', e => {
    if (e.target.id === 'f-busca') { S.busca = e.target.value; atualizarApos('v-crono-hdr', vCronoList()); }
    else if (e.target.id === 'ck-busca') { S.ckBusca = e.target.value; S.ckExp = null; atualizarApos('v-check-hdr', vCheckList()); }
  });
  const mostra = (e) => { const t = e.target.closest && e.target.closest('[data-tip]'); if (!t) { tip.hidden = true; return; } tip.textContent = t.dataset.tip; tip.hidden = false;
    const r = t.getBoundingClientRect(), x = e.clientX || (r.left + r.width / 2), y = e.clientY || r.top; tip.style.left = Math.max(4, Math.min(innerWidth - tip.offsetWidth - 4, x + 12)) + 'px'; tip.style.top = Math.max(4, Math.min(innerHeight - tip.offsetHeight - 4, y + 14)) + 'px'; };
  ouve('pointermove', mostra); ouve('pointerleave', () => { tip.hidden = true; }); ouve('focusin', mostra); ouve('focusout', () => { tip.hidden = true; });
  ouve('keydown', e => { if (e.key === 'Escape') { tip.hidden = true; if (S.dia) { S.dia = ''; corpo(); } } });

  tudo();
  return {refresh: tudo, estado: S};
}
function montarExportado(root, V, K){
  let st = {f: Object.assign({}, V.feitosInicial || {}), a: Object.assign({}, V.acertosInicial || {})};
  try { const saved = JSON.parse(localStorage.getItem(K) || 'null'); if (saved && typeof saved === 'object') st = saved; } catch (e) {}
  const salva = () => { try { localStorage.setItem(K, JSON.stringify(st)); } catch (e) {} };
  const exportarProg = () => {
    const cargo = V.cargo || 'delegado';
    const payload = {tipo: 'pcto_planejador', versao: 1, exportado_em: new Date().toISOString().slice(0, 10), estado: Object.assign({cargo, inicio: V.inicio, prova: V.prova}, V.estadoBase || {}, {feitos: st.f, acertos: st.a})};
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(payload, null, 1)], {type: 'application/json'}));
    a.download = 'progresso_planejador_' + cargo + '_' + payload.exportado_em + '.json';
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  };
  return render(root, V, {getFeito: id => !!st.f[id], setFeito: (id, v) => { if (v) st.f[id] = 1; else delete st.f[id]; salva(); },
    getAcerto: k => st.a[k] == null ? '' : st.a[k], setAcerto: (k, v) => { if (v === '') delete st.a[k]; else st.a[k] = v; salva(); },
    limparMarcas: () => { st = {f: {}, a: {}}; salva(); return true; }, exportarProg, imprimir: true, tema: true, rodape: true});
}
window.VIS = {render, montarExportado, versao: 1};
})();
