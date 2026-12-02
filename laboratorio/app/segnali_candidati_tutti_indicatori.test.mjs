// ESPORTAZIONE DEI SEGNALI CANDIDATI DI TUTTI I NOVE MECCANISMI DI APERTURA (2 dicembre 2026).
//
// Il proprietario: «non è solo questi due indicatori [pull back, No-Wick] che dobbiamo
// controllare ma tutti i restanti indicatori all'interno dell'applicazione che eseguono ordini
// nessuno escluso... facciamolo analizzare dal codice python per le validazioni e le decisioni
// finali». Passo 1: ogni esito della porta unica (fblAutoInviaOrdineDemo) — accettato o scartato,
// qualunque sia l'indicatore (pull back, No-Wick o una delle sette regole del motore) — deve
// chiamare fblEsportaSegnaleCandidato, cosi' Python potra' leggere i segnali VERI invece di
// riscriverli. Qui si misura il COMPORTAMENTO della chiamata (indicatore giusto, accettato/
// motivo, livelli), non il testo del sorgente. fblEsportaSegnaleCandidato e' sostituito: nessuna
// rete vera esce dal banco.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = `
  const t0 = Date.UTC(2026, 9, 25, 8, 0, 0);
  rows = []; for (let i = 0; i < 120; i++) { const c = 4000 + i * 0.1;
    rows.push({date: new Date(t0 + i * 60000).toISOString(), open: c, high: c + 0.5, low: c - 0.5, close: c, volume: 10}); }
  baseRows = rows; idx = rows.length - 1; viewEnd = idx; currentAssetKey = 'XAUUSD';
  liveModeActive = true; liveReplayActive = false; mt5Connected = true;
  mt5AccountInfo = {reale: false, equity: 10000, balance: 10000, margin_free: 10000};
  positions.length = 0; trades.length = 0; equity = [10000]; if ($('capital')) $('capital').value = '10000';
  fblAutoApertureFatte = null; localStorage.removeItem('fbl_auto_aperture');
  window.__ordini = []; window.__candidati = [];
  placeRealMt5Order = async (side, forz) => { __ordini.push({side, sym: forz.sym}); return 900000 + __ordini.length; };
  fblEsportaSegnaleCandidato = (id, asset, dir, o, accettato, motivo) => {
    __candidati.push({id, asset, dir, entry: o && o.entry, sl: o && o.sl, tp: o && o.tp,
      chiave: o && o.chiave, accettato, motivo});
  };
  const prezzo = rows[rows.length - 1].close;
  const nuovoSetup = (barra, opz) => ({ops: [Object.assign({nome: 'pullback', setupId: 's1', barra, dir: 1,
    entry: prezzo, sl: prezzo - 3, tp: prezzo + 6, lotto: 0.1}, opz || {})]});
  const p = {autoOpenDemo: true};
`;

test('pull back accettato: il candidato esportato porta indicatore, livelli e accettato=true', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      bosAutoApriOpsSetup(nuovoSetup(i), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, candidati: __candidati};
    })()`);
    assert.equal(r.ordini, 1);
    assert.equal(r.candidati.length, 1);
    assert.equal(r.candidati[0].id, 'pullback');
    assert.equal(r.candidati[0].accettato, true);
    assert.equal(r.candidati[0].asset, 'XAUUSD');
    assert.ok(Number.isFinite(r.candidati[0].entry) && Number.isFinite(r.candidati[0].sl));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('No-Wick (indicatore diverso) accettato: l id esportato e il suo, non "pullback" a prescindere', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      bosAutoApriOpsSetup(nuovoSetup(i, {indicatore: 'nowick'}), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, candidati: __candidati};
    })()`);
    assert.equal(r.ordini, 1);
    assert.equal(r.candidati[0].id, 'nowick');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('una regola del motore (sweep) accettata: esportata con il suo id, non "pullback"', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const reg = FBL_MOTORE_REGOLE.find(x => x.id === 'sweep');
      fblMotoreAcceso = () => true;
      fblRischio = () => 25;
      const k = rows.length - 1;
      fblMotoreApri(reg, {dir: 1, stop: prezzo - 3}, rows, k);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, candidati: __candidati};
    })()`);
    assert.equal(r.ordini, 1, JSON.stringify(r));
    assert.equal(r.candidati[0].id, 'sweep');
    assert.equal(r.candidati[0].accettato, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('stop troppo vicino: nessun ordine, ma il candidato scartato viene esportato col motivo', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      const minimo = fblStopMinimoAuto('XAUUSD');
      bosAutoApriOpsSetup(nuovoSetup(i, {sl: prezzo - Math.max(0.001, minimo * 0.1)}), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, candidati: __candidati, motivo: fblAutoUltimoMotivo};
    })()`);
    assert.equal(r.ordini, 0, 'stop troppo vicino: non deve aprire');
    assert.equal(r.candidati.length, 1);
    assert.equal(r.candidati[0].accettato, false);
    assert.ok(r.candidati[0].motivo && r.candidati[0].motivo.length > 0);
    assert.equal(r.candidati[0].motivo, r.motivo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
