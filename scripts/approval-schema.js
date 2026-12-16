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

  // Sanitização para innerHTML: escapa caracteres especiais antes de injetar HTML dinâmico
  const sanitizar = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  // Criptografia simples via Web Crypto API (AES-GCM)
  async function criptografar(dados, senha = 'pcto_default') {
    try {
      const enc = new TextEncoder();
      const keyMaterial = await crypto.subtle.importKey('raw', enc.encode(senha), 'PBKDF2', false, ['deriveKey']);
      const key = await crypto.subtle.deriveKey(
        {name: 'PBKDF2', salt: enc.encode('pcto_salt'), iterations: 100000, hash: 'SHA-256'},
        keyMaterial, {name: 'AES-GCM', length: 256}, false, ['encrypt', 'decrypt']
      );
      const iv = crypto.getRandomValues(new Uint8Array(12));
      const cifrado = await crypto.subtle.encrypt({name: 'AES-GCM', iv}, key, enc.encode(JSON.stringify(dados)));
      const buffer = new Uint8Array(iv.length + cifrado.byteLength);
      buffer.set(iv, 0);
      buffer.set(new Uint8Array(cifrado), iv.length);
      return btoa(String.fromCharCode(...buffer));
    } catch(e) { return btoa(JSON.stringify(dados)); }
  }
  async function descriptografar(base64, senha = 'pcto_default') {
    try {
      const enc = new TextEncoder();
      const keyMaterial = await crypto.subtle.importKey('raw', enc.encode(senha), 'PBKDF2', false, ['deriveKey']);
      const key = await crypto.subtle.deriveKey(
        {name: 'PBKDF2', salt: enc.encode('pcto_salt'), iterations: 100000, hash: 'SHA-256'},
        keyMaterial, {name: 'AES-GCM', length: 256}, false, ['encrypt', 'decrypt']
      );
      const buffer = Uint8Array.from(atob(base64), c => c.charCodeAt(0));
      const iv = buffer.slice(0, 12);
      const dados = buffer.slice(12);
      const decifrado = await crypto.subtle.decrypt({name: 'AES-GCM', iv}, key, dados);
      return JSON.parse(new TextDecoder().decode(decifrado));
    } catch(e) {
      try { return JSON.parse(atob(base64)); } catch(e2) { return null; }
    }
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

    // Leitura síncrona: localStorage armazena JSON puro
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
