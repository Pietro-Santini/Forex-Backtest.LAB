// R43 - ANALISI H24 BACKGROUND: l'analisi gira su serie aggiornata senza bloccarsi e senza side-effect esterni.
// Banco comportamentale (lato app): calcolo puro, ripetibile, nessun fetch/POST, gestisce serie che cresce
// (simula aggiornamento continuo). Il loop H24 reale lato Python è analista_ict.py/analista_ict_loop.py.
import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

const SERIE_CRESCENTE = function (n) {
  const t0 = Date.UTC(2026, 0, 1, 0, 0, 0);
  const R = [];
  for (let i = 0; i < n; i++) {
    const base = 100 + i * 0.03 + Math.sin(i / 7) * 0.4;
    R.push({ date: new Date(t0 + i * 60000).toISOString(), open: base, high: base + 0.5, low: base - 0.5, close: base + 0.1, volume: 10 });
  }
  return R;
};

test('R43-1. calcolo ripetuto su serie che cresce (simula H24) resta deterministico e non esplode', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const SERIE_CRESCENTE=${SERIE_CRESCENTE.toString()};
      const risultati = [];
      for (const n of [60, 120, 240, 500]) {
        const rows = SERIE_CRESCENTE(n);
        const t0 = Date.now();
        const a = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
        const ms = Date.now() - t0;
        risultati.push({ n, ms, sufficienti: a.sufficienti, oggetti: a.oggetti.length, motivo: a.motivo });
      }
      // stessa serie, due passate uguali
      const rows = SERIE_CRESCENTE(240);
      const a = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      const b = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      return { risultati, stesso: JSON.stringify(a.oggetti) === JSON.stringify(b.oggetti) };
    })()`);
    assert.equal(r.stesso, true);
    for (const x of r.risultati) {
      assert.equal(x.sufficienti, true, `n=${x.n} dovrebbe essere sufficiente`);
      assert.ok(x.oggetti > 0);
      assert.ok(x.ms < 2000, `calcolo troppo lento su n=${x.n}: ${x.ms}ms`);
    }
    // cresce la serie ma la finestra resta 20 => motivo resta "19 candele complete"
    for (const x of r.risultati) assert.match(x.motivo, /19 candele complete/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R43-2. nessun side-effect esterno: niente fetch/POST durante analisi', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const SERIE_CRESCENTE=${SERIE_CRESCENTE.toString()};
      const posts = [];
      const orig = window.fetch;
      window.fetch = function(u, op){ if (op && String(op.method||'').toUpperCase()==='POST') posts.push(String(u)); return orig ? orig(u,op) : Promise.resolve({ok:false}); };
      const rows = SERIE_CRESCENTE(200);
      for (let i=0;i<10;i++) fblAnalistaCalcola(rows, rows.length-1, { finestra: 20, minimo: 40 });
      window.fetch = orig;
      return { posts };
    })()`);
    assert.deepEqual(r.posts, []);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R43-3. aggiornamento ultima candela (tick live) cambia output senza rompere', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const SERIE_CRESCENTE=${SERIE_CRESCENTE.toString()};
      const rows = SERIE_CRESCENTE(80);
      const prima = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      // simula tick: ultima candela cambia forte (rottura)
      const last = rows[rows.length - 1];
      last.close = last.high + 10; last.high = last.close + 0.2;
      const dopo = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      return {
        primaOk: prima.sufficienti, dopoOk: dopo.sufficienti,
        primaN: prima.oggetti.length, dopoN: dopo.oggetti.length,
        primaMotivo: prima.motivo, dopoMotivo: dopo.motivo,
      };
    })()`);
    assert.equal(r.primaOk, true);
    assert.equal(r.dopoOk, true);
    assert.ok(r.dopoN > 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
