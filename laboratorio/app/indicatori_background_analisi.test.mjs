// R40 - INDICATORI BACKGROUND ANALISI: uso degli indicatori esistenti come strumento in tempo reale.
// Banco comportamentale: gli indicatori calcolano valori reali sulla serie, reagiscono ai cambi,
// e coesistono con l'analista ICT sulla stessa serie senza mutarla.
import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

const SERIE = function (n, pendenza = 0.1) {
  const t0 = Date.UTC(2026, 0, 1, 0, 0, 0);
  const R = [];
  for (let i = 0; i < n; i++) {
    const base = 100 + i * pendenza;
    R.push({ date: new Date(t0 + i * 60000).toISOString(), open: base, high: base + 0.5, low: base - 0.5, close: base + 0.2, volume: 10 });
  }
  return R;
};

test('R40-1. EMA e ATR producono valori numerici reali sulla serie (non vuoto/non NaN finale)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const SERIE=${SERIE.toString()};
      const rows = SERIE(60, 0.1);
      const closes = rows.map(x => x.close);
      const ema = mssEma(closes, 14);
      const atr = mssAtr(rows, 14);
      const lastEma = ema[ema.length - 1];
      const lastAtr = atr[atr.length - 1];
      const emaNumerici = ema.filter(Number.isFinite).length;
      const atrNumerici = atr.filter(Number.isFinite).length;
      return { len: rows.length, emaLen: ema.length, atrLen: atr.length, lastEma, lastAtr, emaNumerici, atrNumerici };
    })()`);
    assert.equal(r.emaLen, 60);
    assert.equal(r.atrLen, 60);
    assert.ok(Number.isFinite(r.lastEma), 'EMA finale deve essere numerica');
    assert.ok(Number.isFinite(r.lastAtr), 'ATR finale deve essere numerico');
    assert.ok(r.emaNumerici >= 40, 'EMA deve avere valori numerici dopo il warmup');
    assert.ok(r.atrNumerici >= 40, 'ATR deve avere valori numerici dopo il warmup');
    assert.ok(r.lastAtr > 0, 'ATR su serie con range deve essere > 0');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R40-2. indicatori reagiscono al cambiamento della serie (tempo reale)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const SERIE=${SERIE.toString()};
      const su = SERIE(60, 0.2);   // trend rialzista
      const giu = SERIE(60, -0.2); // trend ribassista
      const emaSu = mssEma(su.map(x=>x.close), 14);
      const emaGiu = mssEma(giu.map(x=>x.close), 14);
      const atrSu = mssAtr(su, 14);
      const atrGiu = mssAtr(giu, 14);
      return {
        lastEmaSu: emaSu[emaSu.length - 1],
        lastEmaGiu: emaGiu[emaGiu.length - 1],
        lastAtrSu: atrSu[atrSu.length - 1],
        lastAtrGiu: atrGiu[atrGiu.length - 1],
      };
    })()`);
    assert.ok(r.lastEmaSu > r.lastEmaGiu, 'EMA deve seguire la direzione della serie');
    assert.ok(r.lastAtrSu > 0 && r.lastAtrGiu > 0, 'ATR positivo in entrambe le serie');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R40-3. analista ICT e indicatori coesistono sulla stessa serie senza mutazioni', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const SERIE=${SERIE.toString()};
      const rows = SERIE(80, 0.15);
      const snapshot = JSON.stringify(rows.map(r => r.close));
      const emaPrima = mssEma(rows.map(x=>x.close), 14)[rows.length - 1];
      const analisi = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      const emaDopo = mssEma(rows.map(x=>x.close), 14)[rows.length - 1];
      const snapshotDopo = JSON.stringify(rows.map(r => r.close));
      return {
        emaPrima, emaDopo, snapshotUguale: snapshot === snapshotDopo,
        analisiOk: analisi.sufficienti === true,
        nOggetti: analisi.oggetti.length,
        nSerie: rows.length,
      };
    })()`);
    assert.equal(r.snapshotUguale, true, 'l\'analisi non deve mutare la serie usata dagli indicatori');
    assert.equal(r.emaPrima, r.emaDopo);
    assert.equal(r.analisiOk, true);
    assert.ok(r.nOggetti > 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
