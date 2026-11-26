// Testes do planejador (seção 10.3), injetados numa cópia de paineis/planejador.html e rodados no Chrome sem janela por
// testes.py. Saída: JSON num elemento pre (id teste-plan) com [nome, ok, detalhe].
(function(){
  const PL = window.PLAN, res = [];
  const add = (n, ok, det) => res.push([n, !!ok, det || '']);
  const fim = () => { const d = document.createElement('pre'); d.id = 'teste-plan'; d.textContent = JSON.stringify({erros: window.__err || [], res}); document.body.appendChild(d); };
  if (!PL) { add('página carregou (window.PLAN)', false, JSON.stringify(window.__err || [])); return fim(); }
  try {
    const P0 = JSON.parse(document.getElementById('dados').textContent).params;
    const minQ = Math.round(P0.bloco_min_h * 4), maxQ = Math.round(P0.bloco_max_h * 4);
    ['delegado', 'oi'].forEach(cargo => {
      const tag = cargo + ': ';
      const base = () => Object.assign(PL.padrao(cargo), {inicio: '2026-12-01', prova: '2027-05-30'});
      const P = PL.planejar(base());
      add(tag + 'gera plano sem erro', !P.erro && P.blocos.length > 0, P.erro || P.blocos.length + ' blocos');
      // capacidade diária
      const estouro = P.dias.filter(d => d.blocos.reduce((s,b) => s + b.q, 0) > d.cap).map(d => d.data);
      add(tag + 'nenhum dia passa das horas disponíveis', !estouro.length, estouro.slice(0,3).join(', '));
      // máx. disciplinas por dia derivado das horas (ciclo intercalado: maxDiscDia = round(horas), min 1, max 4)
      const maxDiscDia = cap => Math.max(1, Math.min(4, Math.round(cap / 4)));
      const mais = P.dias.filter(d => { const n = new Set(d.blocos.filter(b => b.tipo === 'teoria' || b.tipo === 'questoes').map(b => b.disc)).size; return n > maxDiscDia(d.cap); }).map(d => d.data);
      add(tag + 'disciplinas por dia dentro do limite derivado das horas', !mais.length, mais.slice(0,3).join(', '));
      // tamanho dos blocos
      const ruins = P.blocos.filter(b => (b.tipo === 'teoria' || b.tipo === 'questoes') && (b.q < minQ || b.q > maxQ));
      add(tag + 'blocos de teoria/questões entre o mínimo e o máximo', !ruins.length, ruins.slice(0,3).map(b => b.id + ' ' + b.q/4 + 'h').join('; '));
      // revisões espaçadas
      const fimT = {}; P.blocos.forEach(b => { if (b.tipo === 'teoria' || b.tipo === 'questoes') fimT[b.key] = Math.max(fimT[b.key] ?? -1, b.dia); });
      const teoriaFim = {}; P.tarefas.forEach(t => { if (t.fimTeoria !== undefined) teoriaFim[t.key] = t.fimTeoria; });
      let cedo = [], exatas = 0, nrev = 0, maxAtr = 0;
      P.blocos.filter(b => b.tipo === 'revisao').forEach(b => { nrev++; const alvo = teoriaFim[b.key] + P0.revisoes_dias[b.n - 1];
        if (b.dia < alvo) cedo.push(b.id); if (b.dia === alvo) exatas++; maxAtr = Math.max(maxAtr, b.dia - alvo); });
      add(tag + 'revisões nunca antes de +1/+7/+30 dias da teoria', nrev > 0 && !cedo.length, nrev + ' revisões, ' + exatas + ' no dia exato' + (cedo.length ? '; cedo: ' + cedo.slice(0,3).join(', ') : ''));
      add(tag + 'revisões com atraso de no máximo 3 dias (dia sem horas ou cheio)', nrev > 0 && maxAtr <= 3, 'atraso máximo ' + maxAtr + ' d; ' + (exatas / Math.max(nrev,1) * 100).toFixed(0) + '% no dia exato');
      // ciclo intercalado: núcleo 1 deve começar antes ou junto com os demais (prioridade preservada dentro de cada disciplina)
      const primeiro = {};
      P.blocos.filter(b => b.tipo === 'teoria' || b.tipo === 'questoes').forEach(b => { primeiro[b.nuc] = Math.min(primeiro[b.nuc] ?? 1e9, b.dia); });
      const n1ComecaPrimeiro = primeiro[1] === undefined || [2,3,4].every(k => primeiro[k] === undefined || primeiro[1] <= primeiro[k]);
      add(tag + 'núcleo 1 começa antes ou junto com os demais (ciclo intercalado)', n1ComecaPrimeiro, JSON.stringify({primeiro}));
      // horas por disciplina proporcionais às questões esperadas
      const cg = JSON.parse(document.getElementById('dados').textContent).cargos[cargo], cen = cg.cen[P.dias.length ? PL.padrao(cargo).cen : ''];
      const soma = cen.itens.filter(i => i[1] > 0).reduce((s,i) => s + i[1], 0);
      const dif = cen.itens.filter(i => i[1] > 0).map(i => [i[0], Math.abs(P.alvoDisc[i[0]] / (P.C / 4) - i[1] / soma)]).filter(x => x[1] > 1e-9);
      add(tag + 'horas-alvo por disciplina = proporção das questões esperadas', !dif.length, dif.slice(0,3).join('; '));
      const somaAlvo = P.tarefas.reduce((s,t) => s + t.alvo, 0), semAss = Object.entries(P.alvoDisc).filter(([c]) => !P.tarefas.some(t => t.disc === c)).reduce((s,[,h]) => s + h, 0);
      add(tag + 'soma dos assuntos = horas de conteúdo (± arredondamento)', Math.abs(somaAlvo - (P.C - 4 * semAss)) <= P.tarefas.length, (somaAlvo/4).toFixed(1) + ' h × ' + (P.C/4 - semAss).toFixed(1) + ' h');
      // simulados nas semanas finais
      const sims = P.blocos.filter(b => b.tipo === 'simulado'), lim = PL.addD('2027-05-30', -7 * P0.simulado.semanas_finais);
      add(tag + 'simulados só nas ' + P0.simulado.semanas_finais + ' semanas finais', sims.length > 0 && sims.length <= P0.simulado.semanas_finais && sims.every(b => b.data >= lim), sims.map(b => b.data).join(', '));
      add(tag + 'bloco semanal de discursiva', P.blocos.filter(b => b.tipo === 'discursiva').length >= Math.floor(P.dias.length / 7) - 1, P.blocos.filter(b => b.tipo === 'discursiva').length + ' blocos');
      // .ics
      PL.E = base(); const txt = PL.ics(P);
      const nev = (txt.match(/BEGIN:VEVENT/g) || []).length;
      add(tag + '.ics: um evento por bloco, CRLF, DTSTART válido', nev === P.blocos.length && txt.includes('\r\n') && !/\r?\n(?!\r)/.test(txt.replace(/\r\n/g, '')) && /DTSTART:\d{8}T\d{6}/.test(txt) && txt.startsWith('BEGIN:VCALENDAR'), nev + ' eventos × ' + P.blocos.length + ' blocos');
      // PDF do cronograma (única exportação): cabeçalho %PDF, uma página por quebra, todos os blocos presentes, sem dados pessoais
      PL.E = base(); const pdf = PL.pdfBytes(PL.montarPDF(P)); let pdft = ''; for (let i = 0; i < pdf.length; i++) pdft += String.fromCharCode(pdf[i]);
      const npg = (pdft.match(/\/Type \/Page /g) || []).length, mp = PL.montarPDF(P), nbl = mp.nDet, tit = ['Horas por disciplina', 'Calendário semanal', 'Cronograma detalhado', 'Checklist por assunto'].every(h => pdft.indexOf(h) >= 0);
      add(tag + 'PDF: arquivo válido com páginas e um item por bloco', pdft.startsWith('%PDF-1.4') && pdft.trimEnd().endsWith('%%EOF') && npg >= 5 && tit && nbl === P.blocos.length, 'páginas ' + npg + ', linhas ' + nbl + ' de ' + P.blocos.length);
      add(tag + 'PDF: só o botão de PDF fica visível entre as exportações', !document.getElementById('b-pdf').hidden && ['b-ics', 'b-print', 'b-exp'].every(id => document.getElementById(id).hidden), '');
      // estado "feito" tira o assunto; replanejar converte blocos marcados
      const k0 = P.tarefas[0].key, E1 = base(); E1.estados[k0] = 'feito';
      add(tag + 'assunto “feito” sai do plano', !PL.planejar(E1).blocos.some(b => b.key === k0), k0);
      const E2 = base(); P.blocos.filter(b => b.key === k0 && (b.tipo === 'teoria' || b.tipo === 'questoes')).forEach(b => E2.feitos[b.id] = 1);
      PL.E = E2; PL.replanejar(P); const E3 = PL.E;
      const P3 = PL.planejar(Object.assign(E3, {inicio: '2026-12-01'}));
      add(tag + 'replanejar: assunto concluído vira “em revisão” (só revisões)', E3.estados[k0] === 'revisao' && !P3.blocos.some(b => b.key === k0 && b.tipo !== 'revisao') && P3.blocos.some(b => b.key === k0 && b.tipo === 'revisao'), E3.estados[k0]);
      // reforço de assunto fraco: mais horas para ele, mesmo total no núcleo da disciplina
      const t1 = P.tarefas.find(t => P.tarefas.filter(x => x.disc === t.disc && x.nuc === t.nuc).length > 1);
      const E4 = base(); E4.acertos[t1.key] = 30; const P4 = PL.planejar(E4);
      const g = (PP) => PP.tarefas.filter(x => x.disc === t1.disc && x.nuc === t1.nuc).reduce((s,x) => s + x.alvo, 0);
      const a4 = P4.tarefas.find(x => x.key === t1.key);
      add(tag + 'acerto baixo dá mais horas ao assunto sem mudar o total do núcleo', a4 && a4.alvo > t1.alvo && Math.abs(g(P4) - g(P)) <= 2, t1.alvo/4 + ' h → ' + (a4 ? a4.alvo/4 : '?') + ' h; núcleo ' + g(P)/4 + ' × ' + g(P4)/4);
      // troca de cenário recalcula
      const outro = cg.vistas.find(v => v.id !== cg.padrao && v.cor !== 'to' && cg.cen[v.id].itens.length);
      const P5 = PL.planejar(Object.assign(base(), {cen: outro.id}));
      add(tag + 'trocar o cenário recalcula as horas', JSON.stringify(P5.alvoDisc) !== JSON.stringify(P.alvoDisc), outro.id);
      // recorte por faixa (mesmo hash dos radares)
      const P6 = PL.planejar(Object.assign(base(), {faixa: 'A'}));
      add(tag + 'recorte faixa A: só disciplinas da faixa A', P6.discs.length > 0 && P6.discs.every(c => cen.itens.find(i => i[0] === c)[2] === 'A'), P6.discs.join(','));
    });
    // hash do radar abre o planejador já filtrado
    location.hash = '#cargo=oi&faixa=A&nucleo=1';
    PL.lerHash(); PL.render();
    add('hash: cargo, faixa e núcleo restaurados', PL.E.cargo === 'oi' && PL.E.faixa === 'A' && PL.E.nuc === '1', JSON.stringify({c: PL.E.cargo, f: PL.E.faixa, n: PL.E.nuc}));
    PL.vista('lista');
    add('tela (lista clássica): cronograma e resumo renderizados', document.querySelectorAll('#crono details.sem').length > 0 && !!document.querySelector('#resumo .stats') && !document.getElementById('classica').hidden && document.getElementById('visual-p').hidden, document.querySelectorAll('#crono details.sem').length + ' semanas');
    // ---- cronograma visual (aba "Visual" e HTML exportado)
    PL.vista('visual');
    const R = document.getElementById('vis-root'), PV = PL.ultimo(), tab = n => R.querySelector('#tb-' + n).click();
    add('visual: aba padrão com 5 seções e indicadores', R.querySelectorAll('[role=tab]').length === 5 && R.querySelectorAll('.kpi').length >= 4 && !document.getElementById('visual-p').hidden && document.getElementById('classica').hidden, R.querySelectorAll('.kpi').length + ' indicadores');
    add('visual: gráfico de carga com uma coluna por semana', R.querySelectorAll('.carga button').length === Math.ceil(PV.dias.length / 7), R.querySelectorAll('.carga button').length + ' colunas');
    tab('disc'); add('visual: uma linha por disciplina do plano', R.querySelectorAll('.disc-lin').length === PV.discs.length, R.querySelectorAll('.disc-lin').length + ' linhas');
    tab('cal'); add('visual: calendário com um bloco por item do cronograma', R.querySelectorAll('.cel .chip').length === PV.blocos.length && R.querySelectorAll('.cel').length === PV.dias.length, R.querySelectorAll('.cel .chip').length + ' de ' + PV.blocos.length);
    tab('crono'); add('visual: cronograma com uma linha por bloco', R.querySelectorAll('.lin').length === PV.blocos.length, R.querySelectorAll('.lin').length + ' de ' + PV.blocos.length);
    const cod = PV.blocos.find(b => b.disc).disc, sel = R.querySelector('#f-disc'); sel.value = cod; sel.dispatchEvent(new Event('change', {bubbles: true}));
    add('visual: filtro de disciplina vale para o cronograma', R.querySelectorAll('.lin').length === PV.blocos.filter(b => b.disc === cod).length && R.querySelector('#v-cont').textContent.startsWith(String(PV.blocos.filter(b => b.disc === cod).length)), R.querySelector('#v-cont').textContent);
    R.querySelector('[data-act=limpar]').click();
    const ck0 = R.querySelector('.lin input[type=checkbox]'), id0 = ck0.dataset.v; ck0.click();
    const marcou = !!PL.E.feitos[id0]; R.querySelector('.lin input[type=checkbox]').click();
    add('visual: caixa de feito grava e desfaz no progresso', marcou && !PL.E.feitos[id0], id0);
    tab('check'); const sf0 = '.st[data-act=fase][data-f="0"]', fb = R.querySelector(sf0), nb = PV.blocos.filter(b => b.key === fb.dataset.k && b.tipo === 'teoria').length;
    fb.click(); const nf = PV.blocos.filter(b => b.key === fb.dataset.k && b.tipo === 'teoria' && PL.E.feitos[b.id]).length; R.querySelector(sf0).click();
    add('visual: checklist marca a fase inteira do assunto', nb > 0 && nf === nb && !PV.blocos.some(b => PL.E.feitos[b.id]), nf + ' de ' + nb + ' | k=' + fb.dataset.k + ' f=' + fb.dataset.f + ' feitos=' + Object.keys(PL.E.feitos).length);
    // exportação em HTML: arquivo único, sem dados pessoais, que abre e renderiza sozinho
    const doc = PL.docHTML(PL.ultimo()), m = doc.match(/id="v-dados">([^<]*)</);
    let V2 = null; try { V2 = JSON.parse(m[1]); } catch (e) {}
    add('exportar HTML: documento completo com dados embutidos', doc.startsWith('<!doctype html>') && doc.trimEnd().endsWith('</html>') && !!V2 && V2.blocos.length === PV.blocos.length && !doc.includes('__VISUAL') && !/https?:/.test(doc), 'blocos ' + (V2 && V2.blocos.length));
    add('exportar HTML: sem progresso, acertos nem estados pessoais', !!V2 && !('feitos' in V2) && !('acertos' in V2) && !('estados' in V2), Object.keys(V2 || {}).join(','));
    const dv = document.createElement('div'); document.body.appendChild(dv); window.VIS.montarExportado(dv, V2, 'teste_vis_' + Date.now());
    add('exportar HTML: o módulo exportado renderiza as 5 seções', dv.querySelectorAll('[role=tab]').length === 5 && dv.querySelectorAll('.kpi').length >= 4 && !!dv.querySelector('.v-rod') && dv.querySelector('.v-rod').textContent.includes('sem vínculo com a FGV'), dv.querySelectorAll('[role=tab]').length + ' abas');
    dv.remove();
    add('exportar HTML: botão disponível ao lado do PDF', !document.getElementById('b-html').hidden && !document.getElementById('b-pdf').hidden, '');
  } catch (e) { add('execução dos testes', false, 'EXC ' + e.message + ' ' + (e.stack || '').split('\n')[1]); }
  fim();
})();
