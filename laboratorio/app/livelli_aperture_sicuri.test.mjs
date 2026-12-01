// LIVELLI MINIMI DELLE APERTURE AUTOMATICHE (richiesta del proprietario, 1 dicembre 2026, R56).
//
// SEGNALATO: «imposta TP e SL vicinissimi al prezzo di entrata e quindi nemmeno fa in tempo a
// cambiare il prezzo che si chiude subito... i valori devono essere precisi e calcolati su una
// base che regge non a caso». Misurato sul conto: entrate chiuse in 0 secondi e target a 0,02
// dall'entrata.
//
// Il banco misura il COMPORTAMENTO della porta unica (fblAutoInviaOrdineDemo, dove passano
// pull back, No-Wick e motore): con stop o target troppo vicini, o con un rapporto
// rischio/rendimento sotto il minimo dichiarato, NON deve partire nessun ordine e il motivo
// deve essere esplicito. placeRealMt5Order e' sostituito: nessun ordine vero, zero rete.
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
  window.__ordini = [];
  placeRealMt5Order = async (side, forz) => { __ordini.push({side, sym: forz.sym, lots: forz.lots,
    sl: forz.sl, tp: forz.tp, prezzo: forz.prezzo}); return 900000 + __ordini.length; };
  const prezzo = rows[rows.length - 1].close;          // il prezzo di adesso
  const nuovoSetup = (barra, opz) => ({ops: [Object.assign({nome: 'pullback', setupId: 's1', barra, dir: 1,
    entry: prezzo, sl: prezzo - 3, tp: prezzo + 6, lotto: 0.1}, opz || {})]});
  const p = {autoOpenDemo: true};
`;

test('controllo: un segnale con stop e obiettivo sulla distanza dichiarata apre', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      bosAutoApriOpsSetup(nuovoSetup(i), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, primo: __ordini[0] || null};
    })()`);
    assert.equal(r.ordini, 1, 'il segnale fatto bene deve aprire: ' + JSON.stringify(r));
    assert.equal(r.primo.side, 'BUY');
    assert.equal(r.primo.sym, 'XAUUSD');
    assert.ok(Number.isFinite(r.primo.sl) && Number.isFinite(r.primo.tp), 'mai un ordine senza stop e target');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('target a due passi dall entrata: nessun ordine, motivo dichiarato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      const minimo = fblStopMinimoAuto('XAUUSD');
      bosAutoApriOpsSetup(nuovoSetup(i, {tp: prezzo + Math.max(0.01, minimo * 0.1)}), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, motivo: fblAutoUltimoMotivo, minimo: minimo};
    })()`);
    assert.equal(r.ordini, 0, 'con il target a due passi dall entrata non si apre: ' + JSON.stringify(r));
    assert.match(r.motivo, /target troppo vicino/i, 'il motivo deve dirlo: ' + r.motivo);
    assert.ok(r.minimo > 0, 'la distanza minima deve essere un numero positivo, non zero a caso');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('rapporto rischio/rendimento sotto il minimo: nessun ordine', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      const minimo = fblStopMinimoAuto('XAUUSD');
      // Stop e target entrambi sopra la distanza minima, ma target = 1,2 x stop: RR 1,2 < 1,5.
      const stop = Math.max(3, minimo * 1.5), targ = stop * 1.2;
      bosAutoApriOpsSetup(nuovoSetup(i, {sl: prezzo - stop, tp: prezzo + targ}), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, motivo: fblAutoUltimoMotivo, minimo: minimo};
    })()`);
    assert.equal(r.ordini, 0, 'con RR sotto il minimo dichiarato non si apre: ' + JSON.stringify(r));
    assert.match(r.motivo, /rapporto rischio\/rendimento/i, 'il motivo deve essere il rapporto: ' + r.motivo);
    assert.match(r.motivo, /1\.5/, 'il minimo dichiarato va citato: ' + r.motivo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('stop corto sull oro (0,3 di prezzo): rifiutato, la base deve reggere', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      bosAutoApriOpsSetup(nuovoSetup(i, {sl: prezzo - 0.3, tp: prezzo + 6}), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, motivo: fblAutoUltimoMotivo,
        minimo: fblStopMinimoAuto('XAUUSD')};
    })()`);
    assert.equal(r.ordini, 0, 'uno stop da 0,3 sull oro non regge: ' + JSON.stringify(r));
    assert.match(r.motivo, /stop troppo vicino/i, 'il motivo deve essere lo stop: ' + r.motivo);
    assert.ok(r.minimo >= 1, 'la distanza minima deve essere almeno un punto intero sull oro: ' + r.minimo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('senza target la gestione successiva decide: la porta non inventa un obiettivo', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      // Senza target si chiama la PORTA UNICA direttamente: il percorso BOS trasformerebbe un
      // target assente in zero e lo scarterebbe prima di arrivare qui (suo comportamento noto).
      const chiave = 'XAUUSD|pullback|senza-tp|' + Date.now();
      const partito = fblAutoInviaOrdineDemo(p, 'XAUUSD', {dir: 1, indicatore: 'pullback', nome: 'pullback'},
        {entry: prezzo, sl: prezzo - 3, tp: null, lots: 0.1, chiave: chiave});
      await new Promise(res => setTimeout(res, 0));
      return {partito: partito, ordini: __ordini.length, tp: __ordini[0] ? __ordini[0].tp : null,
        motivo: fblAutoUltimoMotivo};
    })()`);
    assert.equal(r.partito, true, 'la porta lascia passare un segnale con stop valido e senza target');
    assert.equal(r.ordini, 1, 'senza target l apertura resta possibile, con lo stop valido');
    assert.ok(r.tp == null || !Number.isFinite(r.tp), 'nessun obiettivo inventato: ' + r.tp);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('nessun ordine esce dal banco: placeRealMt5Order resta sostituito', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const i = fblIdxPerIndicatori();
      bosAutoApriOpsSetup(nuovoSetup(i, {tp: prezzo + 0.01}), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {finta: typeof placeRealMt5Order === 'function', ordini: __ordini.length};
    })()`);
    assert.equal(r.finta, true, 'la funzione ordine resta il finto del banco');
    assert.equal(r.ordini, 0, 'nessun ordine: il rifiuto arriva prima della chiamata');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});