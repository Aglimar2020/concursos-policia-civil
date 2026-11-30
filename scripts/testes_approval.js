(function(){
  const res = [];
  const add = (name, ok, detail) => res.push([name, !!ok, detail || '']);
  const finish = () => {
    const node = document.createElement('pre');
    node.id = 'teste-approval';
    node.textContent = JSON.stringify({erros: window.__err || [], res});
    document.body.appendChild(node);
  };
  try {
    const key = 'pcto_planejador_v1_oi';
    const saved = {
      cen: 'PCTO_HIPOTESE_OI', banca: 'FGV', faixa: 'A', nuc: '1', disc: 'LP',
      inicio: '2026-12-01', prova: '2026-12-15', prova_hipotese: false,
      horas: [3,3,3,3,3,3,0],
      estados: {'LP|Semântica, vocabulário e figuras': 'feito'},
      acertos: {'LP|Semântica, vocabulário e figuras': 100},
      feitos: {}
    };
    const raw = JSON.stringify(saved);
    localStorage.setItem(key, raw);
    localStorage.setItem('pcto_planejador_ativo', JSON.stringify('oi'));
    const event = new Event('storage');
    Object.defineProperties(event, {
      key: {value: 'pcto_planejador_ativo'},
      newValue: {value: JSON.stringify('oi')}
    });
    window.dispatchEvent(event);
    const selection = {
      cargo: document.getElementById('cargo').value,
      scenario: document.getElementById('cenario').value,
      bank: document.getElementById('banca').value,
      band: document.getElementById('faixa').value,
      nucleus: document.getElementById('nucleo').value,
      discipline: document.getElementById('disciplina').value
    };
    add('sincroniza cargo e filtros do Planejador', selection.cargo === 'oi' &&
      selection.scenario === saved.cen && selection.bank === saved.banca &&
      selection.band === saved.faixa && selection.nucleus === saved.nuc && selection.discipline === saved.disc,
      JSON.stringify(selection));

    const eventProgress = new Event('storage');
    Object.defineProperties(eventProgress, {
      key: {value: key},
      newValue: {value: raw}
    });
    window.dispatchEvent(eventProgress);
    add('dashboard de início não usa estados ou acertos', document.getElementById('diagnostic-note').textContent.includes('começando do zero') &&
      !document.querySelector('#technique-rows').textContent.includes('100%') &&
      !document.querySelector('#techniques th:nth-child(3)').textContent.includes('Estado'),
      document.getElementById('diagnostic-note').textContent);
    add('datas e horas do Planejador aparecem no período completo', document.getElementById('weekly-note').textContent.includes('01/12/2026') &&
      document.getElementById('weekly-note').textContent.includes('14/12/2026') &&
      document.querySelectorAll('#weekly-days details.week').length >= 2,
      document.getElementById('weekly-note').textContent);
    const reviewDates = [...document.querySelectorAll('#review-rows tr td:first-child')]
      .map(cell => cell.textContent.trim()).filter(Boolean);
    add('agenda de revisão respeita a véspera da prova', reviewDates.every(date => date !== '15/12/2026') &&
      document.getElementById('review-note').textContent.includes('primeiro bloco') &&
      document.getElementById('review-note').textContent.includes('não acrescentam horas'),
      reviewDates.slice(-3).join(', '));
    add('Approval OS não modifica o progresso do Planejador', localStorage.getItem(key) === raw, key);

    const data = JSON.parse(document.getElementById('dados').textContent);
    const oi = data.cargos.oi;
    const bands = new Map(oi.cen[saved.cen].itens.map(row => [row[0], row[2]]));
    const expected = oi.ass[saved.banca].filter(row => row[0] === saved.disc &&
      bands.get(row[0]) === saved.faixa && Number(row[2]) === 2).length;
    const previousCount = document.querySelectorAll('#technique-rows tr').length;
    document.getElementById('nucleo').value = '2';
    document.getElementById('nucleo').dispatchEvent(new Event('change', {bubbles: true}));
    const filteredRows = document.querySelectorAll('#technique-rows tr').length;
    add('filtro de núcleo atualiza assunto e planejamento', expected > 0 && filteredRows === expected &&
      [...document.querySelectorAll('#technique-rows tr td:nth-child(4)')].every(cell => cell.textContent === 'N2') &&
      previousCount >= filteredRows, filteredRows + ' linhas');

    const sessions = ApprovalEngine.weeklyPlan(
      [{key: 'DP|teste', disc: 'DP', unidades: 16, score: 1, rank: 1}],
      [3,3,3,3,3,3,0], '2026-12-01', '2026-12-08',
      {maxDisciplines: 2, maxSessionHours: 1.5, division: {teoria: 0.5, questoes: 0.3, revisao: 0.2}}
    );
    const phaseUnits = sessions.sessions.reduce((sum, session) => {
      sum[session.activity] = (sum[session.activity] || 0) + session.unidades;
      return sum;
    }, {});
    add('plano distribui as horas em 50/30/20 por assunto', sessions.plannedUnits === 16 &&
      phaseUnits.teoria === 8 && phaseUnits.questoes === 5 && phaseUnits.revisao === 3,
      JSON.stringify(phaseUnits));
    add('sessões do Approval OS não passam de 90 minutos', sessions.sessions.every(session => session.horas <= 1.5),
      Math.max.apply(null, sessions.sessions.map(session => session.horas)) + ' h');
    const renderedTasks = [...document.querySelectorAll('#weekly-days .task')];
    add('plano semanal identifica teoria, questões e recuperação', renderedTasks.length > 0 &&
      renderedTasks.every(task => ['teoria', 'questoes', 'revisao'].includes(task.dataset.activity)) &&
      renderedTasks.some(task => task.dataset.activity === 'questoes') &&
      renderedTasks.some(task => task.dataset.activity === 'revisao'),
      [...new Set(renderedTasks.map(task => task.dataset.activity))].join(', '));
    const dayDisciplineCounts = [...document.querySelectorAll('#weekly-days .day')].map(day =>
      new Set([...day.querySelectorAll('.task')].map(task => task.dataset.disc)).size);
    add('plano do Approval OS limita duas disciplinas por dia', dayDisciplineCounts.every(count => count <= 2),
      Math.max.apply(null, dayDisciplineCounts) + ' disciplinas');
  } catch (error) {
    add('execução dos testes Approval OS', false, error.message + ' ' + (error.stack || '').split('\n')[1]);
  }
  finish();
})();
