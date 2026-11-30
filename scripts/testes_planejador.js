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
      const estadoBase = base(); PL.E = estadoBase;
      const P = PL.planejar(estadoBase);
      add(tag + 'gera plano sem erro', !P.erro && P.blocos.length > 0, P.erro || P.blocos.length + ' blocos');
      const protocolos = PL.protocolosAssociados(P);
      add(tag + 'protocolos associados listam só assuntos do cronograma', protocolos.length > 0 &&
        protocolos.every(g => g.para && g.tecnica && g.assuntos.length > 0 &&
          g.assuntos.every(t => t.fases.length > 0 && t.fases.every(f => ['teoria', 'questoes', 'revisao'].includes(f)))),
        protocolos.map(g => g.nome + ': ' + g.assuntos.length).join('; '));
      const foraFixture = [
        {key: 'fora|cauda', disc: 'DP', sub: 'Assunto cauda', nuc: 4, rank: 1, q: 1},
        {key: 'fora|n3', disc: 'DA', sub: 'Assunto núcleo 3', nuc: 3, rank: 1, q: 1},
        {key: 'fora|n2b', disc: 'DP', sub: 'Núcleo 2 - segundo', nuc: 2, rank: 2, q: 1},
        {key: 'fora|n1', disc: 'DP', sub: 'Assunto núcleo 1', nuc: 1, rank: 1, q: 1},
        {key: 'fora|n2a', disc: 'DP', sub: 'Núcleo 2 - primeiro', nuc: 2, rank: 1, q: 1}
      ];
      const foraOrdenado = PL.ordenarFora(foraFixture, D.cargos[cargo].nomes);
      const gruposFora = PL.agruparNucleos(foraOrdenado);
      add(tag + 'assuntos fora do plano ordenados por núcleo e ranking', foraOrdenado.map(t => t.nuc).join(',') === '1,2,2,3,4' &&
        gruposFora.map(g => g.nuc).join(',') === '1,2,3,4' &&
        gruposFora[1].itens.map(t => t.sub).join('|') === 'Núcleo 2 - primeiro|Núcleo 2 - segundo',
        JSON.stringify(gruposFora.map(g => [g.nuc, g.itens.map(t => t.sub)])));
      const visualFora = foraFixture.map(t => ({s: t.sub, c: t.disc, u: t.nuc, r: t.rank, m: 'sem tempo'}));
      const Vfora = PL.snapshotVisual(P); Vfora.fora = visualFora;
      const foraRoot = document.createElement('div');
      const foraVisual = window.VIS.render(foraRoot, Vfora, {});
      foraVisual.estado.aba = 'check'; foraVisual.refresh();
      const gruposVisuais = [...foraRoot.querySelectorAll('.v-box > details.vsem > details.vsem')];
      add(tag + 'checklist visual separa os assuntos fora do plano por núcleo', gruposVisuais.map(g => g.querySelector('summary .nuc').textContent).join(',') === 'N1,N2,N3,Cauda' &&
        [...gruposVisuais[1].querySelectorAll('.ck b')].map(e => e.textContent).join('|') === 'Núcleo 2 - primeiro|Núcleo 2 - segundo',
        gruposVisuais.map(g => g.querySelector('summary').textContent.trim()).join(' / '));
      const taskByKey = Object.fromEntries(P.tarefas.map(t => [t.key, t]));
      const studyBlocks = P.blocos.filter(b => b.key && ['teoria', 'questoes', 'revisao'].includes(b.tipo));
      const missingProtocols = studyBlocks.filter(b => {
        const t = taskByKey[b.key];
        const expected = window.ApprovalTechniques.forActivity({nucleo: t.nuc, prio: t.prio}, b.tipo).map(p => p.codigo);
        return JSON.stringify((b.protocolos || []).map(p => p.codigo)) !== JSON.stringify(expected);
      });
      add(tag + 'técnicas do Approval OS acompanham a fase de cada assunto', studyBlocks.length > 0 && !missingProtocols.length,
        missingProtocols.slice(0, 3).map(b => b.key + '/' + b.tipo).join(', ') || studyBlocks.length + ' blocos com protocolo');
      const highTask = P.tarefas.find(t => t.nuc === 1 || t.prio === '★★★');
      const lowTask = P.tarefas.find(t => t.nuc !== 1 && t.prio !== '★★★');
      const codes = (key, activity) => {
        const b = P.blocos.find(x => x.key === key && x.tipo === activity);
        return b ? b.protocolos.map(p => p.codigo) : [];
      };
      const lowMethods = activity => window.ApprovalTechniques.forActivity({nucleo: 3, prio: '★'}, activity).map(p => p.codigo);
      const lowQuestion = lowTask && P.blocos.find(b => b.key === lowTask.key && b.tipo === 'questoes');
      const lowReview = lowTask && P.blocos.find(b => b.key === lowTask.key && b.tipo === 'revisao');
      const lowQuestionCodes = lowQuestion ? codes(lowTask.key, 'questoes') : lowMethods('questoes');
      const lowReviewCodes = lowReview ? codes(lowTask.key, 'revisao') : lowMethods('revisao');
      add(tag + 'Núcleo 1 combina estudo guiado e recuperação ativa', !!highTask &&
        JSON.stringify(codes(highTask.key, 'teoria')) === JSON.stringify(['fundamentos', 'recuperacao']),
        highTask ? JSON.stringify(codes(highTask.key, 'teoria')) : 'sem assunto prioritário');
      add(tag + 'assuntos não prioritários usam prática intercalada', !!lowTask &&
        JSON.stringify(lowQuestionCodes) === JSON.stringify(['questoes', 'intercalada']) &&
        JSON.stringify(lowMethods('questoes')) === JSON.stringify(['questoes', 'intercalada']),
        JSON.stringify(lowQuestionCodes));
      add(tag + 'revisões mantêm recuperação e espaçamento conforme prioridade', !!highTask && !!lowTask &&
        JSON.stringify(codes(highTask.key, 'revisao')) === JSON.stringify(['recuperacao', 'espacada']) &&
        JSON.stringify(lowReviewCodes) === JSON.stringify(['espacada']) &&
        JSON.stringify(lowMethods('revisao')) === JSON.stringify(['espacada']),
        JSON.stringify({alta: highTask && codes(highTask.key, 'revisao'), menor: lowReviewCodes}));
      // capacidade diária
      const estouro = P.dias.filter(d => d.blocos.reduce((s,b) => s + b.q, 0) > d.cap).map(d => d.data);
      add(tag + 'nenhum dia passa das horas disponíveis', !estouro.length, estouro.slice(0,3).join(', '));
      // máx. disciplinas por dia derivado das horas (ciclo intercalado: maxDiscDia = round(horas), min 1, max 4)
      const maxDiscDia = cap => Math.max(1, Math.min(P0.max_disciplinas_dia, Math.round(cap / 4)));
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
      add(tag + '.ics: eventos incluem orientação da técnica recomendada', nev === P.blocos.length &&
        txt.includes('Prática por questões:') && txt.includes('\r\n') &&
        !/\r?\n(?!\r)/.test(txt.replace(/\r\n/g, '')) && /DTSTART:\d{8}T\d{6}/.test(txt) &&
        txt.startsWith('BEGIN:VCALENDAR'), nev + ' eventos × ' + P.blocos.length + ' blocos');
      // PDF do cronograma (única exportação): cabeçalho %PDF, uma página por quebra, todos os blocos presentes, sem dados pessoais
      PL.E = base(); const pdf = PL.pdfBytes(PL.montarPDF(P)); let pdft = ''; for (let i = 0; i < pdf.length; i++) pdft += String.fromCharCode(pdf[i]);
      const npg = (pdft.match(/\/Type \/Page /g) || []).length, mp = PL.montarPDF(P), nbl = mp.nDet, tit = ['Horas por disciplina', 'Protocolos associados', 'Calendário semanal', 'Cronograma detalhado', 'Checklist por assunto'].every(h => pdft.indexOf(h) >= 0);
      add(tag + 'PDF: inclui técnicas e um item por bloco', pdft.startsWith('%PDF-1.4') && pdft.trimEnd().endsWith('%%EOF') &&
        npg >= 5 && tit && pdft.includes('Técnica:') && nbl === P.blocos.length,
        'páginas ' + npg + ', linhas ' + nbl + ' de ' + P.blocos.length);
      const pdfFora = PL.montarPDF(Object.assign({}, P, {semTempo: foraFixture.slice(0, 3), naoCoube: foraFixture.slice(3)}))
        .flat().map(line => line.t || '').join('\n');
      const pdfNucleos = ['N1 · 1 assuntos', 'N2 · 2 assuntos', 'N3 · 1 assuntos', 'Cauda · 1 assuntos'].map(label => pdfFora.indexOf(label));
      add(tag + 'PDF organiza os assuntos fora do plano por núcleo', pdfNucleos.every(pos => pos >= 0) &&
        pdfNucleos.every((pos, i) => i === 0 || pos > pdfNucleos[i - 1]), JSON.stringify(pdfNucleos));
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
    const cgSel = JSON.parse(document.getElementById('dados').textContent).cargos.oi;
    const discSel = cgSel.cen[PL.E.cen].itens.find(i => i[1] > 0 && i[2] === 'A')[0];
    Object.assign(PL.E, {disc: discSel, inicio: '2026-12-01', prova: '2027-05-30', horas: [2,3,4,2,3,1,0]});
    PL.render();
    const salvo = JSON.parse(localStorage.getItem('pcto_planejador_v1_oi'));
    const active = JSON.parse(localStorage.getItem('pcto_planejador_ativo'));
    const linkApprovalElement = document.getElementById('lk-approval');
    const linkApproval = new URL(linkApprovalElement.href);
    const hashApproval = new URLSearchParams(linkApproval.hash.slice(1));
    add('salva filtros, período e horas no estado do cargo', salvo.faixa === 'A' && salvo.nuc === '1' && salvo.disc === discSel &&
      salvo.inicio === '2026-12-01' && salvo.prova === '2027-05-30' && JSON.stringify(salvo.horas) === JSON.stringify([2,3,4,2,3,1,0]),
      JSON.stringify({faixa: salvo.faixa, nuc: salvo.nuc, disc: salvo.disc, inicio: salvo.inicio, prova: salvo.prova, horas: salvo.horas}));
    add('Approval OS abre em nova aba com a seleção completa', linkApproval.pathname.endsWith('/approval_os.html') &&
      linkApprovalElement.target === '_blank' && hashApproval.get('cargo') === 'oi' && hashApproval.get('faixa') === 'A' &&
      hashApproval.get('nucleo') === '1' && hashApproval.get('disciplina') === discSel &&
      hashApproval.get('inicio') === '2026-12-01' && hashApproval.get('prova') === '2027-05-30' &&
      hashApproval.get('horas') === '2,3,4,2,3,1,0', linkApproval.hash);
    add('grava o cargo ativo para sincronizar outra página', active === 'oi', String(active));
    PL.vista('lista');
    add('tela (lista clássica): cronograma, resumo, técnicas e protocolos renderizados', document.querySelectorAll('#crono details.sem').length > 0 &&
      !!document.querySelector('#resumo .stats') && !!document.querySelector('#crono details.metodo') &&
      !!document.querySelector('#protocolos tbody tr') && document.querySelector('#protocolos').textContent.includes('Quando usar') &&
      document.querySelector('#crono details.metodo').textContent.includes('Estudo guiado') &&
      !document.getElementById('classica').hidden && document.getElementById('visual-p').hidden,
      document.querySelectorAll('#crono details.sem').length + ' semanas');
    // ---- cronograma visual (aba "Visual" e HTML exportado)
    PL.vista('visual');
    const R = document.getElementById('vis-root'), PV = PL.ultimo(), tab = n => R.querySelector('#tb-' + n).click();
    add('visual: aba padrão com 6 seções e indicadores', R.querySelectorAll('[role=tab]').length === 6 && R.querySelectorAll('.kpi').length >= 4 && !document.getElementById('visual-p').hidden && document.getElementById('classica').hidden, R.querySelectorAll('.kpi').length + ' indicadores');
    add('visual: gráfico de carga com uma coluna por semana', R.querySelectorAll('.carga button').length === Math.ceil(PV.dias.length / 7), R.querySelectorAll('.carga button').length + ' colunas');
    tab('disc'); add('visual: uma linha por disciplina do plano', R.querySelectorAll('.disc-lin').length === PV.discs.length, R.querySelectorAll('.disc-lin').length + ' linhas');
    tab('cal'); add('visual: calendário com um bloco por item do cronograma', R.querySelectorAll('.cel .chip').length === PV.blocos.length && R.querySelectorAll('.cel').length === PV.dias.length, R.querySelectorAll('.cel .chip').length + ' de ' + PV.blocos.length);
    tab('crono');
    const visualLines = [...R.querySelectorAll('.lin')];
    const visualStudyLines = visualLines.filter(line => line.querySelector('.l-x b'));
    const visualInstructions = visualStudyLines.filter(line => line.querySelector('details.metodo .instrucao')).length;
    add('visual: cronograma mostra técnica e instrução por bloco', visualStudyLines.length > 0 &&
      visualInstructions === visualStudyLines.length && PV.blocos.some(b => b.protocolos && b.protocolos.length),
      visualStudyLines.length + ' linhas, ' + visualInstructions + ' com instrução; blocos com técnicas: ' + PV.blocos.filter(b => b.protocolos && b.protocolos.length).length);
    tab('protocolos');
    add('visual: aba de protocolos mostra orientação e assuntos associados', R.querySelectorAll('.protocol-info').length === PL.snapshotVisual(PV).protocolos.length &&
      R.querySelectorAll('.protocol-list li').length > 0 &&
      R.querySelector('.protocol-info').textContent.includes('Quando usar') &&
      R.querySelector('.protocol-list').textContent.includes('blocos:'),
      R.querySelectorAll('.protocol-list li').length + ' associações');
    tab('crono');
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
    add('exportar HTML: documento completo com técnicas e protocolos embutidos', doc.startsWith('<!doctype html>') &&
      doc.trimEnd().endsWith('</html>') && !!V2 && V2.blocos.length === PV.blocos.length &&
      V2.blocos.some(b => b.p && b.p.length) && V2.protocolos.length > 0 &&
      !doc.includes('__VISUAL') && !/https?:/.test(doc),
      'blocos ' + (V2 && V2.blocos.length));
    add('exportar HTML: sem progresso, acertos nem estados pessoais', !!V2 && !('feitos' in V2) && !('acertos' in V2) && !('estados' in V2), Object.keys(V2 || {}).join(','));
    const dv = document.createElement('div'); document.body.appendChild(dv); window.VIS.montarExportado(dv, V2, 'teste_vis_' + Date.now());
    add('exportar HTML: o módulo exportado renderiza os protocolos associados', dv.querySelectorAll('[role=tab]').length === 6 &&
      dv.querySelectorAll('.kpi').length >= 4 && !!dv.querySelector('.v-rod') &&
      dv.querySelector('.v-rod').textContent.includes('sem vínculo com a FGV'),
      dv.querySelectorAll('[role=tab]').length + ' abas');
    dv.querySelector('#tb-protocolos').click();
    add('exportar HTML: a aba de protocolos também renderiza no arquivo offline', dv.querySelectorAll('.protocol-list li').length > 0 &&
      dv.querySelector('.protocol-info').textContent.includes('Orientação'),
      dv.querySelectorAll('.protocol-list li').length + ' associações');
    dv.remove();
    add('exportar HTML: botão disponível ao lado do PDF', !document.getElementById('b-html').hidden && !document.getElementById('b-pdf').hidden, '');
  } catch (e) { add('execução dos testes', false, 'EXC ' + e.message + ' ' + (e.stack || '').split('\n')[1]); }
  fim();
})();
