// R38 - ANALISTA STORIA LUNGA: misura la finestra temporale reale usata dall'analista.
// Banco comportamentale: alimenta serie di lunghezza nota e misura quante/candela più vecchia
// vengono usate davvero. Nessuna lettura di stringhe nel sorgente.
import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

const SERIE_LUNGA = function (n) {
  const t0 = Date.UTC(2026, 0, 1, 0, 0, 0);
  const R = [];
  for (let i = 0; i < n; i++) {
    // trend lento + rumore deterministico: massimi/minimi ordinati, niente gap casuale
    const base = 100 + i * 0.05 + (i % 7 === 0 ? 0.3 : 0);
    R.push({
      date: new Date(t0 + i * 60000).toISOString(),
      open: base,
      high: base + 0.4,
      low: base - 0.4,
      close: base + 0.1,
      volume: 10,
    });
  }
  return R;
};

const PREPARA = function () {
  rows = SERIE_LUNGA(N);
  baseRows = rows;
  idx = rows.length - 1;
  viewEnd = rows.length;
  currentAssetKey = 'XAUUSD';
  rowsAssetKey = 'XAUUSD';
  document.getElementById('decimals').value = '2';
  fblScadeDecimali();
  liveModeActive = false;
  liveReplayActive = false;
  mt5Connected = false;
  try { localStorage.removeItem('fbl_analista_voci'); } catch (e) {}
};

test('R38-1. finestra default usa solo le ultime 20 candele (non tutta la storia lunga)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const N=200; const SERIE_LUNGA=${SERIE_LUNGA.toString()}; const PREPARA=${PREPARA.toString()}; PREPARA();
      const out = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      const zone = out.oggetti.filter(o => o.famiglia === 'zone' && /Resistenza recente|Supporto recente|Equilibrio/.test(o.etichetta));
      const tempiA = zone.map(o => o.tA);
      const tempiB = zone.map(o => (o.tB == null ? o.tA : o.tB));
      const minT = Math.min(...tempiA);
      const maxT = Math.max(...tempiB);
      const fine = rows.length - 1; // 199
      return {
        sufficienti: out.sufficienti,
        motivo: out.motivo,
        nOggetti: out.oggetti.length,
        minTiso: new Date(minT).toISOString(),
        maxTiso: new Date(maxT).toISOString(),
        tPrimaSerie: rows[0].date,
        tUltimaSerie: rows[rows.length - 1].date,
        tIndiceFineMeno1: rows[fine - 1].date,
        nSerie: rows.length,
      };
    })()`);
    assert.equal(r.sufficienti, true);
    // la finestra dichiarata nel motivo è sulle candele complete analizzate (finestra-1)
    assert.match(r.motivo, /19 candele complete/);
    // candela più vecchia usata = inizio finestra 20 su 200: deve essere 03:00 (indice 180), NON 00:00 (tutta la storia)
    assert.equal(r.nSerie, 200);
    assert.equal(r.minTiso, '2026-01-01T03:00:00.000Z');
    assert.notEqual(r.minTiso, r.tPrimaSerie);
    // l'estremo alto della zona arriva fino all'ultima candela completa (fine-1)
    assert.equal(r.maxTiso, r.tIndiceFineMeno1);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R38-2. finestra esplicita più ampia usa più storia (candela più vecchia arretra)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const N=500; const SERIE_LUNGA=${SERIE_LUNGA.toString()}; const PREPARA=${PREPARA.toString()}; PREPARA();
      const a20 = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      const a100 = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 100, minimo: 40 });
      const oldest = (out) => {
        const zone = out.oggetti.filter(o => o.famiglia === 'zone' && /Resistenza recente/.test(o.etichetta));
        return Math.min(...zone.map(o => o.tA));
      };
      const fine = rows.length - 1;
      return {
        oldest20: new Date(oldest(a20)).toISOString(),
        oldest100: new Date(oldest(a100)).toISOString(),
        t20: rows[fine - 20 + 1].date,
        t100: rows[fine - 100 + 1].date,
        motivo20: a20.motivo,
        motivo100: a100.motivo,
      };
    })()`);
    assert.equal(r.oldest20, r.t20);
    assert.equal(r.oldest100, r.t100);
    assert.ok(new Date(r.oldest100) < new Date(r.oldest20), 'finestra 100 deve partire prima di finestra 20');
    assert.match(r.motivo20, /19 candele complete/);
    assert.match(r.motivo100, /99 candele complete/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R38-3. con meno di 40 candele totali rifiuta: nessuna analisi inventata', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const N=30; const SERIE_LUNGA=${SERIE_LUNGA.toString()}; const PREPARA=${PREPARA.toString()}; PREPARA();
      const out = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      return { sufficienti: out.sufficienti, motivo: out.motivo, n: out.oggetti.length };
    })()`);
    assert.equal(r.sufficienti, false);
    assert.equal(r.n, 0);
    assert.match(r.motivo, /dati insufficienti: 30 candele, ne servono 40/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R38-4. la candela più vecchia usata è deterministica (stesso input => stesso estremo)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ const N=300; const SERIE_LUNGA=${SERIE_LUNGA.toString()}; const PREPARA=${PREPARA.toString()}; PREPARA();
      const a = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      const b = fblAnalistaCalcola(rows, rows.length - 1, { finestra: 20, minimo: 40 });
      const oldest = (out) => Math.min(...out.oggetti.filter(o=>o.famiglia==='zone'&&/Supporto recente/.test(o.etichetta)).map(o=>o.tA));
      return { oa: oldest(a), ob: oldest(b), stessoNumero: a.oggetti.length === b.oggetti.length, stessoMotivo: a.motivo === b.motivo };
    })()`);
    assert.equal(r.oa, r.ob);
    assert.equal(r.stessoNumero, true);
    assert.equal(r.stessoMotivo, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
