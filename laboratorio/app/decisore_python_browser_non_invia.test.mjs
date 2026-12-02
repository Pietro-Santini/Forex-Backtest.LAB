// PASSO 9 — PARTE B (richiesta R66/PASSO 9, 2 dicembre 2026, via libera del proprietario in
// chat: «ti do il via python verifica ed esegue ordini»).
//
// Il browser (porta unica fblAutoInviaOrdineDemo, dove passano pull back, No-Wick e i 7 motori)
// continua OGGI a inviare l'ordine vero via placeRealMt5Order per tutti i meccanismi, dopo aver
// esportato il candidato al ponte (fblEsportaSegnaleCandidato). Con l'interruttore
// `decisorePython` acceso nella configurazione del motore (FBL_MOTORE_CHIAVE='fbl_motore_auto'),
// il browser deve continuare a fare TUTTE le guardie di oggi e a esportare il candidato come
// sempre, ma NON deve piu' chiamare placeRealMt5Order: l'apertura la fara' Python
// (segnali_browser_decisore.py), che rilegge lo stesso candidato accettato=true.
//
// Zero rete vera: placeRealMt5Order e' sostituito, e window.fetch (usato da
// fblEsportaSegnaleCandidato) e' sostituito per registrare i candidati esportati senza aprire
// nessun socket.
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
  window.__candidati = [];
  placeRealMt5Order = async (side, forz) => { __ordini.push({side, sym: forz.sym, lots: forz.lots,
    sl: forz.sl, tp: forz.tp, prezzo: forz.prezzo}); return 900000 + __ordini.length; };
  window.fetch = async (url, op) => {
    try{
      if (String(url).includes('/segnali/candidato')) {
        __candidati.push(JSON.parse((op && op.body) || '{}'));
      }
    }catch(e){}
    return new Response('{}', {status: 200});
  };
  const prezzo = rows[rows.length - 1].close;          // il prezzo di adesso
  const nuovoSetup = (barra, opz) => ({ops: [Object.assign({nome: 'pullback', setupId: 's1', barra, dir: 1,
    entry: prezzo, sl: prezzo - 3, tp: prezzo + 6, lotto: 0.1}, opz || {})]});
  const p = {autoOpenDemo: true};
`;

test("controllo: senza decisorePython impostato, il browser manda ancora l'ordine vero (comportamento di oggi)", async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      // l'esportazione dei candidati e' dietro il suo interruttore (fblBotDati().generale.
      // segnaliCandidatiAttivo, deposito del pannello Bot automatico, spento di default per
      // non toccare la rete nei banchi che non lo sanno); qui lo si accende apposta, senza
      // decisorePython, per misurare il comportamento di oggi.
      localStorage.setItem('fbl_bot_auto_impostazioni', JSON.stringify({generale: {segnaliCandidatiAttivo: true}}));
      const i = fblIdxPerIndicatori();
      bosAutoApriOpsSetup(nuovoSetup(i), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, candidati: __candidati.length,
              accettato: __candidati[0] && __candidati[0].accettato};
    })()`);
    assert.equal(r.ordini, 1, 'senza l\'interruttore il browser deve continuare a inviare l\'ordine: ' + JSON.stringify(r));
    assert.equal(r.candidati, 1, 'il candidato va comunque esportato al ponte');
    assert.equal(r.accettato, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test("con decisorePython attivo, un segnale valido NON chiama placeRealMt5Order ma il candidato e' esportato accettato=true", async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      localStorage.setItem('fbl_motore_auto', JSON.stringify({decisorePython: true}));
      localStorage.setItem('fbl_bot_auto_impostazioni', JSON.stringify({generale: {segnaliCandidatiAttivo: true}}));
      const i = fblIdxPerIndicatori();
      bosAutoApriOpsSetup(nuovoSetup(i), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, candidati: __candidati.length,
              accettato: __candidati[0] && __candidati[0].accettato};
    })()`);
    assert.equal(r.ordini, 0, 'con il decisore Python attivo il browser NON deve inviare l\'ordine: ' + JSON.stringify(r));
    assert.equal(r.candidati, 1, 'il candidato va esportato comunque: Python deve vederlo');
    assert.equal(r.accettato, true, 'il segnale valido resta accettato=true: lo apre Python, non il browser');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('con decisorePython attivo, un segnale scartato dalle guardie resta scartato ed esportato con motivo, mai un ordine', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      localStorage.setItem('fbl_motore_auto', JSON.stringify({decisorePython: true}));
      localStorage.setItem('fbl_bot_auto_impostazioni', JSON.stringify({generale: {segnaliCandidatiAttivo: true}}));
      const i = fblIdxPerIndicatori();
      const minimo = fblStopMinimoAuto('XAUUSD');
      // stop troppo vicino all'entrata: la guardia esistente deve scartare comunque
      bosAutoApriOpsSetup(nuovoSetup(i, {sl: prezzo - Math.max(0.001, minimo * 0.1)}), p, 's1', i);
      await new Promise(res => setTimeout(res, 0));
      return {ordini: __ordini.length, candidati: __candidati.length,
              accettato: __candidati[0] && __candidati[0].accettato,
              motivo: __candidati[0] && __candidati[0].motivo};
    })()`);
    assert.equal(r.ordini, 0, 'nessun ordine deve partire, con o senza il decisore Python: ' + JSON.stringify(r));
    assert.equal(r.candidati, 1, 'anche lo scarto va esportato, col motivo');
    assert.equal(r.accettato, false);
    assert.ok(r.motivo, 'il motivo dello scarto deve essere dichiarato: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
