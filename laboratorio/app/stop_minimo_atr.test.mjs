// SECONDO PAVIMENTO ANCORATO ALL'ATR (punto 17 della lista main, 2 dicembre 2026).
//
// SEGNALATO: su XAUUSD lo stop minimo di sempre (3x spread o 10 pip) vale 0,10-0,20 di prezzo,
// una frazione del movimento normale dell'oro: posizioni chiuse a stop in pochi secondi.
//
// Il banco misura il COMPORTAMENTO di fblStopMinimoAuto(asset): con poca volatilita' il minimo
// resta quello di sempre (prova di controllo); con molta volatilita' (ATR alto) il minimo cresce
// sopra il valore fisso; con poche candele o serie assente/vuota si ricade sul pavimento di
// sempre, senza errori; la firma esterna (un solo argomento, `asset`) resta quella di oggi.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Candele a bassissima escursione: ATR minuscolo, il pavimento fisso deve restare il minimo.
const RIGHE_POCA_VOLATILITA = `
  const t0 = Date.UTC(2026, 9, 25, 8, 0, 0);
  rows = []; for (let i = 0; i < 60; i++) { const c = 4000 + i * 0.01;
    rows.push({date: new Date(t0 + i * 60000).toISOString(), open: c, high: c + 0.02, low: c - 0.02, close: c, volume: 10}); }
  currentAssetKey = 'XAUUSD';
`;

// Candele con l'escursione ampia misurata sull'oro: l'ATR vero deve superare il pavimento fisso.
const RIGHE_MOLTA_VOLATILITA = `
  const t0 = Date.UTC(2026, 9, 25, 8, 0, 0);
  rows = []; for (let i = 0; i < 60; i++) { const c = 4000 + (i % 2 === 0 ? 8 : -8);
    rows.push({date: new Date(t0 + i * 60000).toISOString(), open: c, high: c + 9, low: c - 9, close: c, volume: 10}); }
  currentAssetKey = 'XAUUSD';
`;

test('controllo: con poca volatilita il minimo resta quello di sempre (3xspread/10pip)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => { ${RIGHE_POCA_VOLATILITA}
      const minimo = fblStopMinimoAuto('XAUUSD');
      let sp = 0; try { sp = fblSpreadNormalePrezzo('XAUUSD'); } catch (e) {}
      let pip = 0; try { pip = pipSizeForAsset('XAUUSD'); } catch (e) {}
      const pavimento = Math.max(3 * sp, 10 * pip);
      return {minimo, pavimento};
    })()`);
    assert.ok(Number.isFinite(r.minimo) && r.minimo > 0, 'mai zero o NaN: ' + JSON.stringify(r));
    assert.ok(Math.abs(r.minimo - r.pavimento) < 1e-9,
      'con ATR piccolo il minimo non deve crescere: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('con molta volatilita (oro, range ampio) il minimo cresce sopra il pavimento fisso', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => { ${RIGHE_MOLTA_VOLATILITA}
      const minimo = fblStopMinimoAuto('XAUUSD');
      let sp = 0; try { sp = fblSpreadNormalePrezzo('XAUUSD'); } catch (e) {}
      let pip = 0; try { pip = pipSizeForAsset('XAUUSD'); } catch (e) {}
      const pavimento = Math.max(3 * sp, 10 * pip);
      const atr = mssAtr(rows, 14);
      return {minimo, pavimento, atrUltimo: atr[atr.length - 1], frazione: FBL_ATR_STOP_MINIMO_FRAZIONE};
    })()`);
    assert.ok(r.minimo > r.pavimento,
      'con ATR alto il minimo deve crescere sopra il pavimento fisso: ' + JSON.stringify(r));
    assert.ok(Math.abs(r.minimo - r.frazione * r.atrUltimo) < 1e-6,
      'il minimo deve essere la frazione dichiarata dell ATR vero: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('pochissime candele (2): si ricade sul pavimento di sempre, senza errori', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      const t0 = Date.UTC(2026, 9, 25, 8, 0, 0);
      rows = [{date: new Date(t0).toISOString(), open: 4000, high: 4050, low: 3950, close: 4000, volume: 10},
              {date: new Date(t0 + 60000).toISOString(), open: 4000, high: 4050, low: 3950, close: 4000, volume: 10}];
      currentAssetKey = 'XAUUSD';
      const minimo = fblStopMinimoAuto('XAUUSD');
      let sp = 0; try { sp = fblSpreadNormalePrezzo('XAUUSD'); } catch (e) {}
      let pip = 0; try { pip = pipSizeForAsset('XAUUSD'); } catch (e) {}
      return {minimo, pavimento: Math.max(3 * sp, 10 * pip)};
    })()`);
    assert.ok(Number.isFinite(r.minimo) && r.minimo > 0, 'mai zero o NaN con poche candele: ' + JSON.stringify(r));
    assert.ok(Math.abs(r.minimo - r.pavimento) < 1e-9,
      'con 2 candele (ATR non calcolabile su 14 barre) resta il pavimento di sempre: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('rows vuoto o assente: nessun errore, il pavimento resta quello di sempre', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      currentAssetKey = 'XAUUSD';
      rows = [];
      const minimoVuoto = fblStopMinimoAuto('XAUUSD');
      rows = undefined;
      const minimoAssente = fblStopMinimoAuto('XAUUSD');
      let sp = 0; try { sp = fblSpreadNormalePrezzo('XAUUSD'); } catch (e) {}
      let pip = 0; try { pip = pipSizeForAsset('XAUUSD'); } catch (e) {}
      return {minimoVuoto, minimoAssente, pavimento: Math.max(3 * sp, 10 * pip)};
    })()`);
    assert.ok(Number.isFinite(r.minimoVuoto) && r.minimoVuoto > 0, 'rows vuoto: ' + JSON.stringify(r));
    assert.ok(Number.isFinite(r.minimoAssente) && r.minimoAssente > 0, 'rows assente: ' + JSON.stringify(r));
    assert.ok(Math.abs(r.minimoVuoto - r.pavimento) < 1e-9 && Math.abs(r.minimoAssente - r.pavimento) < 1e-9,
      'senza candele resta il pavimento di sempre: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('la firma esterna non cambia: la porta unica continua a chiamarla con un solo argomento', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      ${RIGHE_MOLTA_VOLATILITA}
      baseRows = rows; idx = rows.length - 1; viewEnd = idx;
      liveModeActive = true; liveReplayActive = false; mt5Connected = true;
      mt5AccountInfo = {reale: false, equity: 10000, balance: 10000, margin_free: 10000};
      positions.length = 0; trades.length = 0; equity = [10000]; if ($('capital')) $('capital').value = '10000';
      fblAutoApertureFatte = null; localStorage.removeItem('fbl_auto_aperture');
      window.__ordini = [];
      placeRealMt5Order = async (side, forz) => { __ordini.push({side, sym: forz.sym, lots: forz.lots,
        sl: forz.sl, tp: forz.tp, prezzo: forz.prezzo}); return 900000 + __ordini.length; };
      const prezzo = rows[rows.length - 1].close;
      const minimo = fblStopMinimoAuto('XAUUSD');     // esattamente come la chiama oggi fblAutoInviaOrdineDemo
      // Stop appena dentro il nuovo minimo (piu' ampio del vecchio pavimento): deve rifiutare.
      const chiave = 'XAUUSD|pullback|firma-esterna|' + Date.now();
      const partito = fblAutoInviaOrdineDemo({autoOpenDemo: true}, 'XAUUSD',
        {dir: 1, indicatore: 'pullback', nome: 'pullback'},
        {entry: prezzo, sl: prezzo - minimo * 0.5, tp: prezzo + minimo * 2, lots: 0.1, chiave: chiave});
      return {minimo, partito, ordini: __ordini.length, motivo: fblAutoUltimoMotivo};
    })()`);
    assert.equal(typeof r.minimo, 'number', 'fblStopMinimoAuto(asset) continua a restituire un numero');
    assert.equal(r.partito, false, 'uno stop dentro il nuovo minimo deve essere rifiutato: ' + JSON.stringify(r));
    assert.equal(r.ordini, 0);
    assert.match(r.motivo, /stop troppo vicino/i, 'il motivo deve restare quello di oggi: ' + r.motivo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('un asset diverso da XAUUSD, stessa serie: ottiene lo stesso minimo (comportamento generale)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      const t0 = Date.UTC(2026, 9, 25, 8, 0, 0);
      // Stessa escursione forte usata per l'oro (±8/±9): basta a far dominare l'ATR sul
      // pavimento fisso anche per un asset come EURUSD, dove spread e pip sono molto piu'
      // piccoli - cosi' il minimo finale e' la SOLA quota ATR, uguale per qualunque asset.
      const RIGHE = () => { const out = []; for (let i = 0; i < 60; i++) { const c = 4000 + (i % 2 === 0 ? 8 : -8);
        out.push({date: new Date(t0 + i * 60000).toISOString(), open: c, high: c + 9, low: c - 9, close: c, volume: 10}); }
        return out; };

      currentAssetKey = 'XAUUSD';
      rows = RIGHE();
      const minimoOro = fblStopMinimoAuto('XAUUSD');

      currentAssetKey = 'EURUSD';
      rows = RIGHE();
      const minimoEurusd = fblStopMinimoAuto('EURUSD');

      const atr = mssAtr(rows, 14);
      return {minimoOro, minimoEurusd, atrUltimo: atr[atr.length - 1], frazione: FBL_ATR_STOP_MINIMO_FRAZIONE};
    })()`);
    const contributoAtr = r.frazione * r.atrUltimo;
    assert.ok(Math.abs(r.minimoOro - contributoAtr) < 1e-6,
      'con ATR dominante sull oro il minimo e solo la quota ATR: ' + JSON.stringify(r));
    assert.ok(Math.abs(r.minimoEurusd - contributoAtr) < 1e-6,
      'con la stessa serie, lo stesso minimo su un asset diverso: ' + JSON.stringify(r));
    assert.ok(Math.abs(r.minimoOro - r.minimoEurusd) < 1e-9,
      'il comportamento e generale, non specifico dell oro: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
