// R41 - ANALISTA ML/APPRENDIMENTO: misura il comportamento reale lato app.
// L'analista JS è deterministico e stateless (nessun apprendimento implicito tra chiamate):
// stesso input => stesso output; non accumula stato nascosto; la confidenza è dichiarata per regola.
// (L'apprendimento ICT reale lato Python è in apprendimento_ict.py + apprendimento_ict_test.py.)
import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

// Il collaudo completo apre decine di browser in parallelo: l'attesa fissa di 2500 ms di
// apriApp() puo' non bastare e la page.evaluate partiva prima che gli script dell'app fossero
// finiti (ReferenceError: fblAnalistaCalcola is not defined). Si attende la funzione, non un
// numero di millisecondi: le asserzioni sul comportamento restano identiche.
async function analistaPronto(pagina) {
  await pagina.waitForFunction(() => typeof fblAnalistaCalcola === 'function', null, {timeout: 30000});
}

const SERIE = function (tipo) {
  const t0 = Date.now() - 90 * 60000;
  const R = [];
  for (let i = 0; i < 60; i++) {
    let base = 100 + Math.sin(i / 5) * 0.6;
    let h = base + 0.5, l = base - 0.5, o = base, c = base + 0.1;
    if (tipo === 'fvg' && i === 56) { h = 100.2; l = 99.4; o = 99.8; c = 100.0; }
    if (tipo === 'fvg' && i === 57) { h = 101.5; l = 100.3; o = 100.2; c = 101.2; }
    if (tipo === 'fvg' && i === 58) { h = 103.6; l = 103.0; o = 103.1; c = 103.3; }
    if (tipo === 'bosob' && i === 57) { o = 106; c = 104.5; h = 106.2; l = 104.2; }
    if (tipo === 'bosob' && i === 59) { o = 104; c = 108; h = 108.4; l = 103.8; }
    R.push({ date: new Date(t0 + i * 60000).toISOString(), open: o, high: h, low: l, close: c, volume: 10 });
  }
  return R;
};

test('R41-1. stesso input produce stesso output (nessun apprendimento implicito/stato nascosto)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    await analistaPronto(pagina);
    const r = await pagina.evaluate(`(()=>{ const SERIE=${SERIE.toString()};
      const s = SERIE('bosob');
      const a = fblAnalistaCalcola(s, 59, { finestra: 20, minimo: 40 });
      const b = fblAnalistaCalcola(s, 59, { finestra: 20, minimo: 40 });
      const c = fblAnalistaCalcola(s, 59, { finestra: 20, minimo: 40 });
      const norm = (x) => JSON.stringify(x.oggetti.map(o => [o.famiglia,o.etichetta,o.prezzoA,o.prezzoB,o.confidenza,o.motivo]));
      return { ab: norm(a)===norm(b), bc: norm(b)===norm(c), n: a.oggetti.length, motivi: a.motivo };
    })()`);
    assert.equal(r.ab, true);
    assert.equal(r.bc, true);
    assert.ok(r.n > 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R41-2. confidenza è valore dichiarato per regola (stabile, non derivato da storico)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    await analistaPronto(pagina);
    const r = await pagina.evaluate(`(()=>{ const SERIE=${SERIE.toString()};
      // due serie diverse: la confidenza di uno stesso tipo di concetto resta quella dichiarata dalla regola
      const a = fblAnalistaCalcola(SERIE('fvg'), 59, { finestra: 20, minimo: 40 });
      const b = fblAnalistaCalcola(SERIE('bosob'), 59, { finestra: 20, minimo: 40 });
      const fvgA = a.oggetti.find(o=>o.famiglia==='fvg');
      const bosB = b.oggetti.find(o=>o.famiglia==='bos');
      // ripetizione: stessa confidenza
      const a2 = fblAnalistaCalcola(SERIE('fvg'), 59, { finestra: 20, minimo: 40 });
      const fvgA2 = a2.oggetti.find(o=>o.famiglia==='fvg');
      return {
        fvgConf: fvgA?.confidenza, bosConf: bosB?.confidenza,
        fvgConf2: fvgA2?.confidenza,
        tutteNumeriche: [...a.oggetti, ...b.oggetti].every(o => typeof o.confidenza === 'number' && o.confidenza >= 0 && o.confidenza <= 100),
      };
    })()`);
    assert.equal(typeof r.fvgConf, 'number');
    assert.equal(typeof r.bosConf, 'number');
    assert.equal(r.fvgConf, r.fvgConf2, 'confidenza deve restare stabile sullo stesso pattern');
    assert.equal(r.tutteNumeriche, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R41-3. nessuna persistenza nascosta tra chiamate: cambiare serie cambia risultato', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    await analistaPronto(pagina);
    const r = await pagina.evaluate(`(()=>{ const SERIE=${SERIE.toString()};
      const a = fblAnalistaCalcola(SERIE('fvg'), 59, { finestra: 20, minimo: 40 });
      const b = fblAnalistaCalcola(SERIE('bosob'), 59, { finestra: 20, minimo: 40 });
      const a2 = fblAnalistaCalcola(SERIE('fvg'), 59, { finestra: 20, minimo: 40 });
      const nomi = (x) => x.oggetti.map(o=>o.famiglia+':'+o.etichetta).sort().join('|');
      return { a: nomi(a), b: nomi(b), a2: nomi(a2) };
    })()`);
    assert.notEqual(r.a, r.b, 'serie diverse devono dare output diversi');
    assert.equal(r.a, r.a2, 'tornare alla prima serie deve ridare lo stesso output (no memoria)');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
