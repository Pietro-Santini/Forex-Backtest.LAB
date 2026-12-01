// v2.2.143 — URGENTE: tre ordini No-Wick sulla STESSA candela delle 04:42.
//
// Il difetto misurato: `noWickAutoApri` chiavava il setup sull'indice relativo `i`; quando
// `compute` ricalcola la serie, lo stesso istante puo' avere indici diversi e stop/target
// leggermente diversi -> tre setupId -> tre ordini (ticket ...204958 / ...205102 / ...205595).
// Il banco non legge il sorgente: chiama la funzione con la stessa data e indici diversi e conta
// gli ordini che arrivano davvero al ponte (sostituito da un finto), poi ripete con data nuova,
// direzione opposta, data mancante e dopo un "refresh" (stAtto nuovo).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  const t0 = Date.UTC(2026, 10, 30, 4, 42, 0);
  const R = [];
  for (let i = 0; i < 60; i++) {
    const o = 3665 + i * 0.1;
    R.push({date: new Date(t0 + i * 60000).toISOString(), open: o,
      high: o + 1.5, low: o - 1.5, close: o + 0.5, volume: 10});
  }
  // La STESSA candela puo' finire su indici diversi dopo un ricalcolo: stessa data, indice nuovo.
  R[50].date = R[51].date = R[52].date = new Date(t0 + 50 * 60000).toISOString();
  rows = R; baseRows = R; idx = R.length - 1; viewEnd = R.length;
  currentAssetKey = 'XAUUSD';
  liveModeActive = true; liveReplayActive = false; mt5Connected = true;
  mt5AccountInfo = {reale: false, balance: 10000, margin_free: 10000, equity: 10000};
  if ($('capital')) $('capital').value = '10000';
  positions.length = 0; trades.length = 0; equity = [10000];
  currentPrice = () => 3670;
  fblIdxPerIndicatori = () => 0;
  window.__ordini = []; window.__fetch = [];
  placeRealMt5Order = async (side, forz) => {
    window.__ordini.push({side, sl: forz.sl, tp: forz.tp,
      setupId: (forz.meta && forz.meta.bosSetupId) || null});
    return 900000 + window.__ordini.length;
  };
  krakenInviaOrdine = async (...a) => { window.__ordini.push(['kraken', a]); return {}; };
  window.fetch = function (u, op) {
    window.__fetch.push({url: String(u), metodo: (op && op.method) || 'GET'});
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null},
      json: async () => ({detail: 'banco di prova'})});
  };
  fblAutoApertureFatte = null;
  try { localStorage.removeItem('fbl_auto_aperture'); } catch (e) {}
  fblNoWickAutoBlocchi.length = 0;
  window.__p = {autoOpenDemo: true, rischioOperazione: 0.5};
  // Livelli sintetici BEN FORMANTI (1 dicembre 2026, richiesta R56 del proprietario): stop a 5
  // dall'entrata e target a 7,5, cioe' RR 1,5 — il minimo dichiarato dalla porta unica. Prima
  // questo banco usava target a 1,47 e stop a 9,6 (RR 0,15): erano i livelli "troppo vicini"
  // che il proprietario ha fatto bloccare, e la porta ora li rifiuta a ragione.
  window.__t = (dir, sl, tp) => ({dir, entry: 3670, stop: sl, target: tp});
};

const SORGENTE = `const PREPARA = ${PREPARA.toString()};`;

test('1. stessa candela, indice e livelli diversi: UN SOLO ordine (le tre delle 04:42 non partono)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var bar=rows[50].date, st={};
      noWickAutoApri(st,__p,__t(1,3665.00,3677.50),50,bar);
      noWickAutoApri(st,__p,__t(1,3665.69,3676.40),51,bar);
      var st2={};
      noWickAutoApri(st2,__p,__t(1,3665.41,3677.20),52,bar);
      return {ordini:__ordini.slice(), setupIds:__ordini.map(function(o){return o.setupId;}),
        fattiPrimo:Object.keys(st._autoFatti||{}), fattiSecondo:Object.keys(st2._autoFatti||{})};
    })()`);
    assert.equal(r.ordini.length, 1,
      'tre ricalcoli della stessa candela devono dare un solo ordine: ' + JSON.stringify(r.ordini));
    assert.equal(new Set(r.setupIds).size, 1, 'un solo setupId per la stessa barra: ' + JSON.stringify(r.setupIds));
    assert.equal(r.fattiPrimo.length, 1,
      'un indice diverso della stessa candela NON deve creare un secondo setup: ' + JSON.stringify(r.fattiPrimo));
    assert.match(r.setupIds[0], /^nowick-\d+-L$/, 'la chiave deve usare il tempo assoluto: ' + r.setupIds[0]);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. candela successiva: nuovo ordine con chiave diversa', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={};
      noWickAutoApri(st,__p,__t(1,3665.00,3677.50),50,rows[50].date);
      noWickAutoApri(st,__p,__t(1,3665.00,3677.50),53,rows[53].date);
      return {ordini:__ordini.slice()};
    })()`);
    assert.equal(r.ordini.length, 2, 'una candela nuova deve poter aprire: ' + JSON.stringify(r.ordini));
    assert.notEqual(r.ordini[0].setupId, r.ordini[1].setupId, 'chiavi diverse per candele diverse');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. direzione opposta sulla stessa candela: due ordini distinti', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var bar=rows[50].date, st={};
      noWickAutoApri(st,__p,__t(1,3665.00,3677.50),50,bar);
      noWickAutoApri(st,__p,__t(-1,3680.00,3655.00),50,bar);
      return {ordini:__ordini.slice()};
    })()`);
    assert.equal(r.ordini.length, 2, 'LONG e SHORT sulla stessa barra sono due setup diversi');
    assert.deepEqual(r.ordini.map(o => o.side), ['BUY', 'SELL']);
    assert.match(r.ordini[0].setupId, /-L$/); assert.match(r.ordini[1].setupId, /-S$/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. data mancante: nessun ordine e motivo «dato non disponibile» dichiarato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      delete rows[50].date;
      var st={};
      noWickAutoApri(st,__p,__t(1,3665.00,3677.50),50,null);
      return {ordini:__ordini.length, blocchi:fblNoWickAutoBlocchi.slice(),
        stato:document.getElementById('status').textContent};
    })()`);
    assert.equal(r.ordini, 0, 'senza tempo assoluto non si apre');
    assert.ok(r.blocchi.length >= 1, 'il rifiuto viene journalato: ' + JSON.stringify(r));
    assert.match((r.blocchi[0]||{}).motivo || '', /dato non disponibile/i);
    assert.match(r.stato, /dato non disponibile/i, 'anche nella barra di stato: ' + r.stato);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. dopo ricaricamento lo stesso setup non riapre (dedup persistito)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var bar=rows[50].date;
      noWickAutoApri({},__p,__t(1,3665.00,3677.50),50,bar);
      var dopoPrimo=__ordini.length;
      // Simula il ricalcolo da zero dopo refresh: nuovo oggetto calc, stessa candela.
      noWickAutoApri({},__p,__t(1,3665.41,3677.20),51,bar);
      noWickAutoApri({},__p,__t(1,3665.00,3677.50),52,bar);
      return {dopoPrimo,dopo:__ordini.length,
        chiavi:(()=>{try{return JSON.parse(localStorage.getItem('fbl_auto_aperture')||'[]');}catch(e){return [];}})()};
    })()`);
    assert.equal(r.dopoPrimo, 1, 'prova di controllo: la prima apre');
    assert.equal(r.dopo, 1, 'dopo il refresh la stessa candela non riapre: ' + JSON.stringify(r));
    assert.ok(r.chiavi.length >= 1, 'la chiave di dedup deve essere persistita');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. conto reale: nessun ordine e nessun POST non autorizzato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      mt5AccountInfo.reale=true;
      noWickAutoApri({},__p,__t(1,3665.00,3677.50),50,rows[50].date);
      var reale={ordini:__ordini.length,fetch:__fetch.length};
      mt5AccountInfo.reale=false;
      noWickAutoApri({},__p,__t(1,3665.00,3677.50),50,rows[50].date);
      var demo={ordini:__ordini.length,fetch:__fetch.filter(function(x){return x.metodo!=='GET';}).length};
      return {reale:reale,demo:demo};
    })()`);
    assert.equal(r.reale.ordini, 0, 'su conto reale nessun ordine');
    assert.equal(r.reale.fetch, 0, 'su conto reale nessuna richiesta');
    assert.equal(r.demo.ordini, 1, 'in demo l ordine passa dal ponte (finto nel banco)');
    assert.equal(r.demo.fetch, 0, 'il banco sostituisce il ponte: nessun POST reale');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
