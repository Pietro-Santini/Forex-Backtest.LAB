// v2.2.143 — STRATEGIA DEL TRADE JOURNAL VALORIZZATA DAL SEGNALE (comportamento, non stringhe).
//
// Il campo esiste gia' (`trades[].strategy`, il select `journalStrategySelect` in update() e il
// listener che salva con scheduleSave()). Qui si controlla che venga RIEMPITO da solo con il nome
// REALE presente nei dati del segnale (canale ombra, registro motore, sale, gestione demo), che
// entri nel filtro e nel select, che resti dopo la chiusura e che NON sovrascriva una scelta
// fatta a mano. Nessun nome inventato: senza nome nei dati il campo resta vuoto ed e' dichiarato.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  const t0 = Date.now() - 200 * 60000;
  const R = [];
  for (let i = 0; i < 200; i++)
    R.push({date: new Date(t0 + i * 60000).toISOString(),
      open: 100, high: 100.5, low: 99.5, close: 100.2, volume: 5});
  rows = R; baseRows = R; idx = R.length - 1; viewEnd = R.length - 1;
  currentAssetKey = 'EURUSD'; rowsAssetKey = 'EURUSD';
  liveModeActive = false; liveReplayActive = false; mt5Connected = false;
  trades = []; tradeStrategies = []; journalStrategyOptionsDirty = true;
  journalStrategyFilter = 'all'; journalCurrentPage = 1;
  positions = []; active = null;
  window.__chiamate = {fetch: [], ordini: []};
  window.syncFullStatusToFirebaseVero = syncFullStatusToFirebase;
  syncFullStatusToFirebase = () => {};
  window.fetch = function (u, op) {
    window.__chiamate.fetch.push({url: String(u), metodo: (op && op.method) || 'GET'});
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null},
      json: async () => ({detail: 'banco di prova'})});
  };
  placeRealMt5Order = async (...a) => { window.__chiamate.ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__chiamate.ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__chiamate.ordini.push(['kraken', a]); return {}; };
  window.__prima = Object.keys(localStorage).sort();
};

// Segnale del canale ombra con il nome VERO della regola/regola di formazione.
const SEGNALE = () => ({
  id: 'OMBRA-ICT-1', ombraId: 'OMBRA-ICT-1', canale: 'ombra',
  asset: 'EURUSD', nome: 'ICT Liquidity Sweep + MSS',
  nomeRegola: 'ICT Liquidity Sweep + MSS', regola: 'liquidity_sweep_mss',
  nome_formazione: 'premium_discount', entry: 100, sl: 99, tp: 102,
  direzione: 1, stato: 'osservato', confidenza: 'alta'
});

const LEGGI = () => ({
  strategie: tradeStrategies.slice(),
  righe: trades.map(t => ({strategy: t.strategy == null ? null : String(t.strategy),
    nota: t.strategyNota == null ? null : String(t.strategyNota),
    ticket: t.mt5Ticket == null ? null : String(t.mt5Ticket)})),
  filtro: Array.from(document.querySelectorAll('#journalStrategyFilterSelect option')).map(o => o.textContent),
  selectRiga: Array.from(document.querySelectorAll('#journal .journalStrategySelect option')).map(o => o.textContent),
  light: (() => { try {
    const s = collectLightSessionState();
    return {trades: (s.trades || []).map(t => t.strategy || null), strategie: (s.tradeStrategies || []).slice()};
  } catch (e) { return {errore: String(e)}; } })(),
  dirty: journalStrategyOptionsDirty,
  chiamate: window.__chiamate
});

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const SEGNALE = ${SEGNALE.toString()};
const LEGGI = ${LEGGI.toString()};
`;

test('1. trade nato da un segnale con nome reale: campo strategy valorizzato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var s=SEGNALE();
      fblRegistraTradeMt5({id:'T1',mt5Ticket:10101,asset:'EURUSD',side:'BUY',entry:100,exit:100.3,
        pl:30,result:'TP',mode:'live',closedAt:new Date().toISOString(),
        nome:s.nomeRegola,regola:s.regola,ombraId:s.ombraId});
      return LEGGI();
    })()`);
    assert.equal(r.righe.length, 1, 'il trade deve essere nel Journal');
    assert.equal(r.righe[0].strategy, 'ICT Liquidity Sweep + MSS',
      'la strategia deve essere il nome vero del segnale: ' + JSON.stringify(r.righe));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. il nome nuovo appare nel filtro Strategia e nel select della riga', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var s=SEGNALE();
      fblRegistraTradeMt5({id:'T2',mt5Ticket:10102,asset:'EURUSD',side:'BUY',entry:100,exit:100.3,
        pl:30,result:'TP',mode:'live',closedAt:new Date().toISOString(),nome:s.nomeRegola});
      update();
      return LEGGI();
    })()`);
    assert.ok(r.strategie.indexOf('ICT Liquidity Sweep + MSS') >= 0,
      'la lista di strategie deve contenere il nome: ' + JSON.stringify(r.strategie));
    assert.ok(r.filtro.some(x => x.indexOf('ICT Liquidity Sweep + MSS') >= 0),
      'il filtro deve mostrare il nome: ' + JSON.stringify(r.filtro));
    assert.ok(r.selectRiga.some(x => x.indexOf('ICT Liquidity Sweep + MSS') >= 0),
      'il select della riga deve mostrare il nome: ' + JSON.stringify(r.selectRiga));
    assert.equal(r.dirty, false, 'dopo il render le opzioni non vanno ricostruite a ogni tick');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. posizione chiusa: la strategia resta associata e va nello stato light', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var s=SEGNALE();
      var pos={id:'P1',asset:'EURUSD',side:'BUY',entry:100,sl:99,rrSl:99,tp:102,lots:0.1,
        marginUsed:10,start:10,startTime:Date.now()-60000,
        nomeRegola:s.nomeRegola, regola:s.regola, ombraId:s.ombraId};
      positions=[pos]; active=pos;
      var chiusePrima=trades.length;
      closeTrade('TP',100.3,pos);
      var esito=LEGGI();
      esito.chiusePrima=chiusePrima;
      esito.aperte=positions.length;
      return esito;
    })()`);
    assert.equal(r.aperte, 0, 'la posizione deve essere chiusa');
    assert.equal(r.righe.length, r.chiusePrima + 1, 'una riga sola nel Journal');
    assert.equal(r.righe[r.righe.length - 1].strategy, 'ICT Liquidity Sweep + MSS',
      'la strategia deve sopravvivere alla chiusura: ' + JSON.stringify(r.righe));
    assert.deepEqual(r.light.trades, r.righe.map(x => x.strategy),
      'la strategia deve essere nello stato light salvato');
    assert.ok(r.light.strategie.indexOf('ICT Liquidity Sweep + MSS') >= 0,
      'anche l elenco delle strategie va salvato: ' + JSON.stringify(r.light));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. scelta manuale dell utente: NON viene sovrascritta dal segnale', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var riga={id:'T4',mt5Ticket:10404,asset:'EURUSD',side:'BUY',entry:100,exit:100.3,
        pl:30,result:'TP',mode:'live',closedAt:new Date().toISOString(),strategy:'Scelta a mano'};
      fblRegistraTradeMt5(riga);
      // Seconda scrittura per lo STESSO ticket, questa volta con il nome del segnale.
      var s=SEGNALE();
      fblRegistraTradeMt5(Object.assign({},riga,{nome:s.nomeRegola,nomeRegola:s.nomeRegola,
        ombraId:s.ombraId,pl:31}));
      return LEGGI();
    })()`);
    assert.equal(r.righe.length, 1, 'lo stesso ticket non deve creare doppioni');
    assert.equal(r.righe[0].strategy, 'Scelta a mano',
      'la scelta dell utente vince sempre: ' + JSON.stringify(r.righe));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. segnale senza nome strategia: campo vuoto e «dato non disponibile» dichiarato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var s=SEGNALE(); delete s.nome; delete s.nomeRegola; delete s.regola; delete s.nome_formazione;
      fblRegistraTradeMt5({id:'T5',mt5Ticket:10505,asset:'EURUSD',side:'BUY',entry:100,exit:100.3,
        pl:30,result:'TP',mode:'live',closedAt:new Date().toISOString(),
        ombraId:s.ombraId,canale:'ombra',direzione:1});
      return LEGGI();
    })()`);
    assert.equal(r.righe.length, 1);
    assert.ok(r.righe[0].strategy === '' || r.righe[0].strategy === null,
      'senza nome il campo resta vuoto: ' + JSON.stringify(r.righe));
    assert.match(r.righe[0].nota || '', /dato non disponibile/i,
      'l assenza va dichiarata: ' + JSON.stringify(r.righe));
    assert.ok(!r.strategie.some(x => /sconosciut|manual|senza strategia/i.test(x)),
      'nessun nome inventato: ' + JSON.stringify(r.strategie));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. nessun POST, nessun ordine e nessuna nuova chiave di preferenza', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var s=SEGNALE();
      fblRegistraTradeMt5({id:'T6',mt5Ticket:10606,asset:'EURUSD',side:'BUY',entry:100,exit:100.3,
        pl:30,result:'TP',mode:'live',closedAt:new Date().toISOString(),nomeRegola:s.nomeRegola});
      update();
      var dopo=Object.keys(localStorage).sort();
      window.syncFullStatusToFirebase=window.syncFullStatusToFirebaseVero;
      return {chiamate:window.__chiamate,nuove:dopo.filter(function(k){return window.__prima.indexOf(k)<0;})};
    })()`);
    assert.equal(r.chiamate.ordini.length, 0, 'nessuna funzione ordine chiamata');
    assert.equal(r.chiamate.fetch.filter(x => x.metodo !== 'GET').length, 0, 'nessun POST');
    assert.deepEqual(r.nuove, [], 'nessuna nuova chiave di preferenza: ' + JSON.stringify(r.nuove));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
