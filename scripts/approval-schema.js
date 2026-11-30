(function (global) {
  'use strict';

  const STATUS = Object.freeze({
    pendente: '',
    teoria: 'teoria',
    revisao: 'revisao',
    feito: 'feito'
  });

  function keyOf(disc, sub) {
    return String(disc) + '|' + String(sub);
  }

  function isObject(value) {
    return value !== null && typeof value === 'object' && !Array.isArray(value);
  }

  function readProgress(storage, cargo, defaults) {
    const key = 'pcto_planejador_v1_' + cargo;
    if (!storage) {
      return {key, found: false, error: 'localStorage indisponível.', data: defaults};
    }

    let raw;
    try {
      raw = storage.getItem(key);
    } catch (error) {
      return {key, found: false, error: 'Não foi possível ler localStorage: ' + error.message, data: defaults};
    }
    if (raw === null) return {key, found: false, error: '', data: defaults};

    let saved;
    try {
      saved = JSON.parse(raw);
    } catch (error) {
      return {key, found: true, error: 'O valor salvo não contém JSON válido: ' + error.message, data: defaults};
    }
    if (!isObject(saved)) {
      return {key, found: true, error: 'O valor salvo não tem o formato de estado do Planejador.', data: defaults};
    }

    const states = {};
    if (isObject(saved.estados)) {
      Object.keys(saved.estados).forEach(k => {
        if (Object.values(STATUS).includes(saved.estados[k]) && saved.estados[k]) states[k] = saved.estados[k];
      });
    }

    const scores = {};
    if (isObject(saved.acertos)) {
      Object.keys(saved.acertos).forEach(k => {
        const n = Number(saved.acertos[k]);
        if (saved.acertos[k] !== '' && Number.isFinite(n)) scores[k] = Math.max(0, Math.min(100, n));
      });
    }

    const hours = Array.isArray(saved.horas) && saved.horas.length === 7
      ? saved.horas.map((h, i) => {
        const n = Number(h);
        return Number.isFinite(n) ? Math.max(0, Math.min(16, n)) : defaults.horas[i];
      })
      : defaults.horas.slice();

    const data = Object.assign({}, defaults, saved, {estados: states, acertos: scores, horas: hours});
    return {key, found: true, error: '', data};
  }

  function subjectsFor(cargo, bank, scenario) {
    const codes = new Set((scenario.itens || []).filter(row => Number(row[1]) > 0).map(row => row[0]));
    return (cargo.ass[bank] || [])
      .filter(row => codes.has(row[0]))
      .map(row => {
        const key = keyOf(row[0], row[1]);
        return {
          key,
          disc: row[0],
          sub: row[1],
          nucleo: Number(row[2]),
          rank: Number(row[3]),
          indice: Number(row[4]),
          prio: row[5],
          recortes: row[6]
        };
      });
  }

  global.ApprovalSchema = Object.freeze({STATUS, keyOf, readProgress, subjectsFor});
})(window);
