(function (global) {
  'use strict';

  const techniques = global.ApprovalTechniques;
  if (!techniques) throw new Error('O módulo de técnicas do Approval OS precisa ser carregado antes do motor.');
  const {score, protocolsFor} = techniques;
  const PROTOCOLS = techniques.PROTOCOLS;

  function enrich(subjects) {
    const ordered = subjects.map(subject => Object.assign({}, subject, {
      score: score(subject),
      protocolos: protocolsFor(subject)
    })).sort((a, b) => b.score - a.score || a.rank - b.rank || a.sub.localeCompare(b.sub, 'pt-BR'));
    ordered.forEach((subject, i) => { subject.prioridadeEngine = i + 1; });
    return ordered;
  }

  function allocate(subjects, totalHours) {
    const units = Math.max(0, Math.round((Number(totalHours) || 0) * 4));
    const total = subjects.reduce((sum, subject) => sum + subject.score, 0);
    if (!units || !total) return subjects.map(subject => Object.assign({}, subject, {unidades: 0, horas: 0, participacao: 0}));

    const portions = subjects.map(subject => {
      const exact = units * subject.score / total;
      return {subject, floor: Math.floor(exact), remainder: exact - Math.floor(exact)};
    });
    const left = units - portions.reduce((sum, part) => sum + part.floor, 0);
    portions.slice().sort((a, b) => b.remainder - a.remainder || a.subject.rank - b.subject.rank)
      .slice(0, left).forEach(part => { part.floor++; });

    return portions.map(part => Object.assign({}, part.subject, {
      unidades: part.floor,
      horas: part.floor / 4,
      participacao: part.floor / units
    })).sort((a, b) => b.unidades - a.unidades || b.score - a.score);
  }

  function diagnosis(subjects) {
    const disciplines = new Set(subjects.map(subject => subject.disc));
    const priority = subjects.filter(subject => subject.prio === '★★★').length;
    const core = subjects.filter(subject => subject.nucleo === 1 || subject.nucleo === 2).length;
    return {total: subjects.length, disciplines: disciplines.size, priority, core};
  }

  function dateAt(iso) {
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    if (!match) return null;
    const date = new Date(Date.UTC(Number(match[1]), Number(match[2]) - 1, Number(match[3]), 12));
    return date.getUTCFullYear() === Number(match[1]) &&
      date.getUTCMonth() === Number(match[2]) - 1 &&
      date.getUTCDate() === Number(match[3]) ? date : null;
  }

  function dateString(date) {
    return date.toISOString().slice(0, 10);
  }

  function plusDays(date, count) {
    const result = new Date(date);
    result.setUTCDate(result.getUTCDate() + Number(count));
    return result;
  }

  function dayCapacity(dailyHours, date) {
    const dayIndex = (date.getUTCDay() + 6) % 7;
    return Math.max(0, Math.round((Number(dailyHours[dayIndex]) || 0) * 4));
  }

  function capacityUnits(dailyHours, startDate, examDate) {
    const start = dateAt(startDate), exam = dateAt(examDate);
    if (!start || !exam || start >= exam) return 0;
    let units = 0;
    for (let date = start; date < exam; date = plusDays(date, 1)) units += dayCapacity(dailyHours, date);
    return units;
  }

  function reviewAgenda(sessions, intervals, examDate) {
    const exam = dateAt(examDate);
    if (!exam) return [];
    const offsets = Array.isArray(intervals) && intervals.length ? intervals : [1, 7, 14, 21, 30];
    const firstSessions = new Map();
    sessions.forEach(session => {
      if (!firstSessions.has(session.subject.key)) firstSessions.set(session.subject.key, session);
    });
    return [...firstSessions.values()].flatMap(session => offsets.map((days, index) => {
      const date = plusDays(dateAt(session.date), days);
      if (date >= exam) return null;
      return {date: dateString(date), sequence: index + 1, day: Number(days), subject: session.subject};
    }).filter(Boolean))
      .sort((a, b) => a.date.localeCompare(b.date) || b.subject.score - a.subject.score);
  }

  function weekStart(date) {
    const day = (date.getUTCDay() + 6) % 7;
    return plusDays(date, -day);
  }

  function splitActivities(units, division) {
    const names = ['teoria', 'questoes', 'revisao'];
    let weights = names.map(name => Math.max(0, Number(division && division[name]) || 0));
    let weightTotal = weights.reduce((sum, weight) => sum + weight, 0);
    if (!weightTotal) {
      weights = [0.5, 0.3, 0.2];
      weightTotal = 1;
    }
    const parts = names.map((name, index) => {
      const exact = units * weights[index] / weightTotal;
      return {name, units: Math.floor(exact), remainder: exact - Math.floor(exact), index};
    });
    const remaining = units - parts.reduce((sum, part) => sum + part.units, 0);
    parts.slice().sort((a, b) => b.remainder - a.remainder || a.index - b.index)
      .slice(0, remaining).forEach(part => { part.units++; });
    return new Map(parts.map(part => [part.name, part.units]));
  }

  function weeklyPlan(allocations, dailyHours, startDate, examDate, options) {
    const start = dateAt(startDate), exam = dateAt(examDate);
    if (!start || !exam || start >= exam) {
      return {weeks: [], sessions: [], capacityUnits: 0, plannedUnits: 0, error: 'A data de início precisa ser anterior à data da prova.'};
    }

    const settings = options || {};
    const maxDisc = Math.max(1, Number(settings.maxDisciplines) || 2);
    const maxSessionUnits = Math.max(1, Math.round((Number(settings.maxSessionHours) || 1.5) * 4));
    const division = settings.division || {teoria: 0.5, questoes: 0.3, revisao: 0.2};
    const left = new Map(allocations.map(subject => [subject.key, subject.unidades]));
    const activityLeft = new Map(allocations.map(subject => [subject.key, splitActivities(subject.unidades, division)]));
    const initial = new Map(allocations.map(subject => [subject.key, Math.max(1, subject.unidades)]));
    const weeks = new Map();
    const sessions = [];
    let capacity = 0, planned = 0;

    for (let date = start; date < exam; date = plusDays(date, 1)) {
      const key = dateString(date);
      const weekKey = dateString(weekStart(date));
      if (!weeks.has(weekKey)) weeks.set(weekKey, {start: weekKey, days: [], capacityUnits: 0, plannedUnits: 0});
      const week = weeks.get(weekKey);
      const dayUnits = dayCapacity(dailyHours, date);
      let available = dayUnits;
      const tasks = [];
      const usedDisciplines = new Set();
      capacity += dayUnits;
      week.capacityUnits += dayUnits;

      while (available > 0) {
        let candidates = allocations.filter(subject => (left.get(subject.key) || 0) > 0 &&
          (usedDisciplines.has(subject.disc) || usedDisciplines.size < maxDisc));
        if (!candidates.length) break;
        if (usedDisciplines.size < maxDisc) {
          const nextDiscipline = candidates.find(subject => !usedDisciplines.has(subject.disc));
          if (nextDiscipline) candidates = candidates.filter(subject =>
            subject.disc === nextDiscipline.disc || usedDisciplines.has(subject.disc));
        }
        candidates.sort((a, b) =>
          (left.get(b.key) / initial.get(b.key)) - (left.get(a.key) / initial.get(a.key)) ||
          b.score - a.score || a.rank - b.rank);
        const subject = candidates[0];
        usedDisciplines.add(subject.disc);
        const remainingByActivity = activityLeft.get(subject.key);
        const activity = ['teoria', 'questoes', 'revisao'].find(name => remainingByActivity.get(name) > 0);
        if (!activity) {
          left.set(subject.key, 0);
          continue;
        }
        const units = Math.min(available, remainingByActivity.get(activity), maxSessionUnits);
        if (!units) break;
        const task = {subject, activity, unidades: units, horas: units / 4};
        tasks.push(task);
        sessions.push({date: key, subject, activity, unidades: units, horas: units / 4});
        remainingByActivity.set(activity, remainingByActivity.get(activity) - units);
        left.set(subject.key, left.get(subject.key) - units);
        available -= units;
        planned += units;
        week.plannedUnits += units;
      }

      week.days.push({date: key, available: dayUnits, tasks});
    }

    return {
      weeks: [...weeks.values()],
      sessions,
      capacityUnits: capacity,
      plannedUnits: planned,
      error: ''
    };
  }

  global.ApprovalEngine = Object.freeze({
    enrich, allocate, diagnosis, protocolsFor, reviewAgenda, weeklyPlan, capacityUnits, PROTOCOLS
  });
})(window);
