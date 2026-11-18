// Testes dos filtros vinculados (seção 10.4), injetados numa cópia do radar e rodados no Chrome sem janela por testes.py.
// Saída: JSON num elemento pre (id teste-filtros) com [nome, ok, detalhe] por verificação.
(function(){
  const R = window.RADAR, res = [];
  const add = (nome, ok, det) => res.push([nome, !!ok, det || '']);
  const fim = () => { const d = document.createElement('pre'); d.id = 'teste-filtros'; d.textContent = JSON.stringify({erros: window.__err || [], res}); document.body.appendChild(d); };
  if (!R) { add('página carregou (window.RADAR)', false, JSON.stringify(window.__err || [])); return fim(); }
  try {
    const limpo = {faixa:'', disc:'', prio:'', nuc:'', prova:'', sub:'', busca:'', pmodo:'global', vinc:true};
    const linhasAss = () => [...document.querySelectorAll('#asstab tbody tr')];
    const linhasBase = () => [...document.querySelectorAll('#bco tbody tr')].filter(tr => !tr.querySelector('td[colspan]'));
    // retrato do que nunca pode mudar com filtro: núcleo, estrela e índice por assunto; faixa por disciplina
    const retratoAss = () => Object.fromEntries(linhasAss().filter(tr => tr.dataset.rank).map(tr => { const td = tr.children; return [tr.dataset.rank, td[3].textContent + '|' + td[4].textContent + '|' + td[7].textContent]; }));
    const retratoFaixa = () => Object.fromEntries([...document.querySelectorAll('#rank .row')].map(b => [b.dataset.c, b.querySelector('.bar i').className]));
    const bancas = ['Cebraspe', 'FGV'];
    const base = {};
    bancas.forEach(b => { R.mudar(Object.assign({}, limpo, {banca: b})); base[b] = {ass: retratoAss(), faixa: retratoFaixa()}; });
    const discs = Object.keys(base.Cebraspe.faixa);
    const combos = [
      {banca:'Cebraspe', faixa:'A'}, {banca:'Cebraspe', faixa:'B'}, {banca:'FGV', faixa:'C'},
      {banca:'Cebraspe', disc: discs[0]}, {banca:'FGV', disc: discs[1]}, {banca:'Cebraspe', nuc:'1'}, {banca:'FGV', nuc:'2'},
      {banca:'Cebraspe', prio:'★★★'}, {banca:'Cebraspe', faixa:'A', nuc:'1'}, {banca:'Cebraspe', prova:'0'},
      {banca:'FGV', busca:'pris'}, {banca:'Comparar', faixa:'A'}, {banca:'Cebraspe', disc: discs[0], pmodo:'interno'},
      {banca:'Cebraspe', faixa:'B', vinc:false}
    ];
    let cont = [], inv = [], fx = [], ok_base = [];
    combos.forEach(cb => {
      R.mudar(Object.assign({}, limpo, cb));
      const k = R.contagens(), tag = JSON.stringify(cb);
      if (linhasAss().length !== k.assuntos[0]) cont.push(tag + ': tabela ' + linhasAss().length + ' × contador ' + k.assuntos[0]);
      const txt = document.getElementById('a-n').textContent;
      if (!txt.startsWith(k.assuntos[0] + ' de ')) cont.push(tag + ': texto “' + txt + '”');
      if (linhasBase().length !== k.base[0]) ok_base.push(tag + ': base ' + linhasBase().length + ' × ' + k.base[0]);
      if (!document.getElementById('g-cont').textContent.startsWith(k.assuntos[0] + ' de ' + k.assuntos[1])) cont.push(tag + ': barra “' + document.getElementById('g-cont').textContent + '”');
      if (cb.banca !== 'Comparar') {
        const r = retratoAss(), b0 = base[cb.banca].ass;
        Object.entries(r).forEach(([rk, v]) => { if (b0[rk] !== v) inv.push(tag + ' #' + rk + ': ' + v + ' × ' + b0[rk]); });
      }
      const f = retratoFaixa(), f0 = base.Cebraspe.faixa;
      Object.entries(f).forEach(([c, v]) => { if (f0[c] !== v) fx.push(tag + ' ' + c + ': ' + v + ' × ' + f0[c]); });
    });
    add('linhas exibidas = contador (assuntos e barra)', !cont.length, cont.slice(0, 4).join(' ; '));
    add('linhas da base = contador da base', !ok_base.length, ok_base.slice(0, 4).join(' ; '));
    add('filtro não altera núcleo, estrela nem índice', !inv.length, inv.slice(0, 4).join(' ; '));
    add('filtro não altera a faixa das disciplinas', !fx.length, fx.slice(0, 4).join(' ; '));
    // Pareto com disciplina: só assuntos da disciplina, núcleos globais
    R.mudar(Object.assign({}, limpo, {banca:'Cebraspe', disc: discs[0]}));
    const titulos = [...document.querySelectorAll('#p-svg rect title')].map(t => t.textContent);
    add('Pareto com disciplina mostra só os assuntos dela', titulos.length > 0 && titulos.every(t => t.includes('(' + discs[0] + ',')), titulos.length + ' barras');
    add('mapa de calor com disciplina: uma linha + detalhe assunto × prova', document.querySelectorAll('#heat tbody tr').length === 1 && !!document.querySelector('#heat-det table'), '');
    // hash restaura o mesmo estado
    const alvo = Object.assign({}, limpo, {banca:'FGV', faixa:'A', nuc:'1', prio:'★★★', busca:'pena', prova:'1', vinc:false});
    R.mudar(alvo);
    const h = R.hashDe(), campos = ['cen','banca','faixa','disc','nuc','prio','prova','sub','busca','pmodo','vinc'];
    const antes = JSON.stringify(campos.map(c => String(R.S[c])));
    R.lerHash(''); R.aplicar();
    const zerado = JSON.stringify(campos.map(c => String(R.S[c])));
    R.lerHash(h); R.aplicar();
    const depois = JSON.stringify(campos.map(c => String(R.S[c])));
    add('o hash restaura o mesmo estado', antes === depois && antes !== zerado, h);
    add('hash sem dados pessoais (só filtros conhecidos)', [...new URLSearchParams(h.slice(1)).keys()].every(k => ['cenario','banca','faixa','disciplina','nucleo','prioridade','prova','assunto','busca','pareto','vinculo'].includes(k)), h);
    // troca de cenário que não tem a disciplina: limpa e avisa
    const semDisc = X_semDisc();
    if (semDisc) {
      R.mudar(Object.assign({}, limpo, {disc: semDisc[1]}));
      document.querySelector('#views button[data-v="' + semDisc[0] + '"]').click();
      add('cenário sem a disciplina filtrada: limpa e avisa', R.S.disc === '' && !document.getElementById('g-aviso').hidden, semDisc.join(' / '));
    } else add('cenário sem a disciplina filtrada: limpa e avisa', true, 'nenhum par cenário × disciplina para testar');
    // vínculo desligado: plano de horas ignora a disciplina; ligado: filtra
    R.mudar(Object.assign({}, limpo, {disc: discs[0], vinc:false}));
    const nOff = document.querySelectorAll('#plan tbody tr').length;
    R.mudar(Object.assign({}, limpo, {disc: discs[0], vinc:true}));
    const nOn = document.querySelectorAll('#plan tbody tr').length;
    add('botão Vincular liga e desliga o filtro nas abas', nOff > 1 && nOn === 1, 'desligado ' + nOff + ' linhas, ligado ' + nOn);
    R.mudar(Object.assign({}, limpo));
  } catch (e) { add('execução dos testes', false, 'EXC ' + e.message); }
  fim();
  function X_semDisc(){
    const vs = [...document.querySelectorAll('#views button')].map(b => b.dataset.v);
    const ds = [...document.querySelectorAll('#g-disc option')].map(o => o.value).filter(Boolean);
    for (const v of vs) { R.mudar({cen: v}); const tem = new Set([...document.querySelectorAll('#rank .row')].map(b => b.dataset.c));
      for (const d of ds) if (!tem.has(d)) { R.mudar({cen: R.estadoInicial().cen}); return [v, d]; } }
    R.mudar({cen: R.estadoInicial().cen}); return null;
  }
})();
