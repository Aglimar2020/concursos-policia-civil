(function (global) {
  'use strict';

  const PRIORITY_FACTOR = {'★★★': 1.25, '★★': 1.1, '★': 1};
  const CORE_FACTOR = {1: 1.2, 2: 1.1, 3: 1, 4: 0.9};
  const PROTOCOLS = {
    fundamentos: {
      nome: 'Estudo guiado',
      tecnica: 'Estude um bloco curto do conteúdo, feche o material e escreva de memória os conceitos e regras principais.',
      para: 'Primeiro contato com o assunto; base para iniciar do zero.'
    },
    recuperacao: {
      nome: 'Recuperação ativa',
      tecnica: 'Antes de reler, tente explicar o tema sem consultar o material; depois confira e corrija as lacunas.',
      para: 'Fixar conceitos e regras de alta prioridade.'
    },
    questoes: {
      nome: 'Prática por questões',
      tecnica: 'Resolva questões do assunto após o estudo inicial e classifique os erros para orientar a revisão.',
      para: 'Aplicar o conteúdo e consolidar a aprendizagem.'
    },
    espacada: {
      nome: 'Revisão espaçada',
      tecnica: 'Agende retomadas curtas após o primeiro estudo, priorizando a recuperação de memória.',
      para: 'Manutenção da aprendizagem ao longo do período.'
    },
    intercalada: {
      nome: 'Prática intercalada',
      tecnica: 'Alterne o assunto com outro da disciplina e compare os critérios para decidir qual regra se aplica.',
      para: 'Variar a prática e distinguir conteúdos próximos.'
    }
  };

  function score(subject) {
    const base = Math.max(Number(subject.indice) || 0, 0.1);
    return base * (PRIORITY_FACTOR[subject.prio] || 1) * (CORE_FACTOR[subject.nucleo] || 1);
  }

  function protocolsFor(subject) {
    const codes = ['fundamentos'];
    if (subject.nucleo === 1 || subject.prio === '★★★') codes.push('recuperacao', 'questoes');
    else codes.push('questoes', 'intercalada');
    codes.push('espacada');
    return codes.map(code => Object.assign({codigo: code}, PROTOCOLS[code]));
  }

  function forActivity(subject, activity) {
    const highPriority = subject.nucleo === 1 || subject.prio === '★★★';
    const codes = {
      teoria: highPriority ? ['fundamentos', 'recuperacao'] : ['fundamentos'],
      questoes: highPriority ? ['questoes'] : ['questoes', 'intercalada'],
      revisao: highPriority ? ['recuperacao', 'espacada'] : ['espacada']
    }[activity] || [];
    return codes.map(code => Object.assign({codigo: code}, PROTOCOLS[code]));
  }

  global.ApprovalTechniques = Object.freeze({score, protocolsFor, forActivity, PROTOCOLS});
})(window);
