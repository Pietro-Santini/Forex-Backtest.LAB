// v2.2.143 — BREAK-EVEN con DUE posizioni aperte insieme dal Valid BOS Pullback.
// Parametri veri letti dal localStorage del proprietario: bePerc1=80, bePips1=10,
// bePerc2=60, bePips2=0, beTp1=true, tickSize=1, stopPullback='struttura',
// autoOpenDemo=true, rischioOperazione=0.5, modoSeconda='insieme'.
//
// CAUSA MISURATA (prima della cura): `bosApplicaBreakEven` era dentro il ciclo incrementale
// `for (i=builtTo+1; i<=upToIdx; i++)`. In diretta la candela si aggiorna senza cambiare
// indice: con `upToIdx=9`, `builtTo=9`, il ciclo non girava, `bosApplicaBreakEven` non veniva
// chiamato (0 chiamate) e, con high 10120 -> 10145 oltre il livello 10141, gli stop restavano
// a 10099 e `be1Fatto=false` su ENTRAMBE le posizioni. Ora la valutazione gira a ogni chiamata.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Stessa forma del banco storico del BOS, in scala XAUUSD (tickSize=1).
const BOS = [
  [10000, 10050,  9950, 10000],
  [10000, 10060,  9960, 10020],
  [10020, 10100, 10000, 10080],
  [10080, 10090, 10030, 10050],
  [10040, 10080, 10020, 10040],
  [10040, 10150, 10030, 10130],
  [10130, 10140, 10110, 10120],
  [10120, 10145, 10105, 10110],
  [10110, 10120, 10095, 10105],
  [10105, 10145, 10100, 10135],
  [10135, 10200, 10130, 10195],
  [10195, 10230, 10190, 10220],
  [10220, 10260, 10210, 10250],
  [10250, 10270, 10230, 10245]
];
const PARAMS = {leftBars: 2, rightBars: 2, touchTicks: 1, minUntouchedBars: 2,
  minExtensionTicks: 1, tickSize: 1, rrTarget: 2, rrTarget2: 2, maxWait: 120,
  modoSeconda: 'insieme', stopPullback: 'struttura',
  bePerc1: 80, bePips1: 10, bePerc2: 60, bePips2: 0, beTp1: true,
  autoOpenDemo: true, rischioOperazione: 0.5};

const SORGENTE = `
const BOS = ${JSON.stringify(BOS)};
const PARAMS = ${JSON.stringify(PARAMS)};
`;

// Prepara le candele, due posizioni REALI finte collegate alle ops e il ponte POST sostituito.
const PREPARA = (opzioni) => {
  realizedBalanceNow = () => 10000;
  const campo = document.getElementById('risk'); if (campo) campo.value = '1';
  liveModeActive = !!(opzioni && opzioni.live);
  liveReplayActive = false;
  mt5Connected = !!(opzioni && opzioni.live);
  mt5AccountInfo = (opzioni && opzioni.reale) ? {reale: true} : {reale: false};
  positions = []; trades = [];
  window.__chiamate = {fetch: [], ordini: [], sync: []};
  window.fetch = function (u, op) {
    window.__chiamate.fetch.push({url: String(u), metodo: (op && op.method) || 'GET',
      corpo: op && op.body ? String(op.body) : ''});
    const fallisci = !!(window.__fallisciModifica && String(u).indexOf('/order/modify') >= 0);
    if (fallisci) return Promise.resolve({ok: false, status: 500,
      headers: {get: () => null}, json: async () => ({detail: 'modifica rifiutata dal ponte'})});
    return Promise.resolve({ok: true, status: 200,
      headers: {get: () => null}, json: async () => ({ok: true, ticket: 1})});
  };
  fetchMt5Positions = () => {};
  placeRealMt5Order = async (...a) => { window.__chiamate.ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__chiamate.ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__chiamate.ordini.push(['kraken', a]); return {}; };
  const def = INDICATOR_DEFS.valid_bos_pullback;
  const ind = hydrateIndicators([{id: 1, key: 'valid_bos_pullback', params: def.defaultParams()}])[0];
  Object.assign(ind.params, PARAMS, (opzioni && opzioni.params) || {});
  const R = BOS.map((a, i) => ({date: new Date(Date.UTC(2024, 0, 1, 0, i, 0)).toISOString(),
    open: a[0], high: a[1], low: a[2], close: a[3], volume: 100}));
  rows = R;
  for (let i = 0; i <= 8; i++) { idx = i; def.compute(R, i, ind); }
  // Collega le due ops del pullback a due posizioni vere (ticket demo).
  let n = 0;
  for (const o of (ind.calc.ops || [])) {
    const pos = {id: 'pos' + (++n), mt5Ticket: 900000 + n, asset: 'XAUUSD',
      side: o.dir === 1 ? 'BUY' : 'SELL', entry: o.entry, sl: o.sl, tp: o.tp,
     lots: 0.01, openTF: 5, startTime: Date.now(), start: idx};
    positions.push(pos); o.autoPosId = pos.id;
  }
  return {def, ind, R};
};
const LEGGI = (ind) => (ind.calc.ops || []).concat(ind.calc.opsFinite || []).map(o => ({nome: o.nome, entry: o.entry,
  sl: o.sl, prima: o.slIniziale, livello: o.beLivello1, livello2: o.beLivello2,
  fatto: !!o.be1Fatto, fatto2: !!o.be2Fatto, inCorso: !!o.be1FattoInCorso}));
const VIA_LEGGI = LEGGI.toString();

// -------------------------------------------------------------------------------------
// 1-2: riproduzione misurata del difetto e sua cura.
// -------------------------------------------------------------------------------------
test('1. due posizioni insieme, tick live oltre l 80%: BE1 sposta ENTRAMBE gli stop', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:true});
      var prima=LEGGI(x.ind);
      x.R[9].high=10120; idx=9; x.def.compute(x.R,9,x.ind);
      var sotto=LEGGI(x.ind);
      x.R[9].high=10145; idx=9; x.def.compute(x.R,9,x.ind);   // stesso upToIdx
      await new Promise(function(ok){setTimeout(ok,60);});     // il POST demo e' asincrono
      var sopra=LEGGI(x.ind);
      return {prima:prima,sotto:sotto,sopra:sopra,
        pos:positions.map(function(p){return {id:p.id,sl:p.sl,ticket:p.mt5Ticket};}),
        builtTo:x.ind.calc.builtTo, passo:bosPassoBreakEven(x.ind.params)};
    })()`);
    assert.equal(r.prima.length, 2, 'premessa: due posizioni aperte insieme');
    assert.deepEqual(r.prima.map(o => o.nome), ['pullback', 'conferma']);
    assert.equal(r.prima[0].livello, 10141, 'BE1 reale: 80% fra 10105 e 10150');
    assert.equal(r.sotto[0].sl, 10099, 'sotto il livello lo stop non si muove');
    for (const o of r.sopra) {
      assert.equal(o.sl, 10115, 'BE1 = entrata 10105 + 10 pip: ' + JSON.stringify(r.sopra));
      assert.equal(o.fatto, true, 'flag BE1 su entrambe');
    }
    assert.deepEqual(r.pos.map(p => p.sl), [10115, 10115], 'anche le posizioni REALI demo');
    assert.equal(r.passo, 1);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. la causa: senza la valutazione post-ciclo lo stop restava a 10099 con 0 chiamate', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:true});
      var vero=bosApplicaBreakEven, chiamate=0;
      bosApplicaBreakEven=function(){chiamate++;return vero.apply(this,arguments);};
      x.R[9].high=10120; idx=9; x.def.compute(x.R,9,x.ind);
      var prima=chiamate;
      x.R[9].high=10145; idx=9; x.def.compute(x.R,9,x.ind);
      var dopo=chiamate;
      bosApplicaBreakEven=vero;
      return {prima:prima,dopo:dopo,sl:LEGGI(x.ind).map(function(o){return o.sl;}),builtTo:x.ind.calc.builtTo};
    })()`);
    assert.ok(r.prima > 0 && r.dopo > r.prima, 'la BE va valutata anche senza barre nuove');
    assert.deepEqual(r.sl, [10115, 10115], 'con la cura il tick live sposta entrambi');
    assert.equal(r.builtTo, 9, 'l indice della barra non e cambiato: e il caso che falliva');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. una sola posizione: il BE sposta lei, senza cercare una conferma inesistente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:true,params:{rrTarget2:2}});
      x.ind.calc.ops=x.ind.calc.ops.filter(function(o){return o.nome==='pullback';});
      positions=positions.slice(0,1);
      x.R[9].high=10145; idx=9; x.def.compute(x.R,9,x.ind);
      await new Promise(function(ok){setTimeout(ok,60);});
      return LEGGI(x.ind);
    })()`);
    assert.equal(r.length, 1);
    assert.equal(r[0].sl, 10115);
    assert.equal(r[0].fatto, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. BE2 separato sulla conferma dopo rottura confermata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:false});
      // Stato di due operazioni gia' aperte, con rottura confermata e BE2 noto (dati veri
      // dell'indicatore): il livello 2 e' 60% fra entrata 10105 e target 10295 = 10219.
      var st={ops:[{nome:'pullback',setupId:'S',dir:1,entry:10105,sl:10099,tp:10150,
                    beLivello1:10141,be1Fatto:false,be2Fatto:false},
                   {nome:'conferma',setupId:'S',dir:1,entry:10105,sl:10099,tp:10295,
                    beLivello1:null,beLivello2:10219,be2Fatto:false,be1Fatto:false,
                    livelloRotturaConfermata:10200}],setups:[],snaps:[{id:'S',extConfirmed:true}],builtTo:12};
      var p=Object.assign({},PARAMS,{bePerc2:60,bePips2:0});
      var prima=LEGGI({calc:st});
      bosApplicaBreakEven(st,p,{high:10145,low:10100});
      var dopo=LEGGI({calc:st});
      bosApplicaBreakEven(st,p,{high:10220,low:10200});
      var dopo2=LEGGI({calc:st});
      return {prima:prima,dopo:dopo,dopo2:dopo2};
    })()`);
    assert.equal(r.prima[1].fatto2, false, 'BE2 non e ancora scattato');
    assert.equal(r.dopo[1].fatto2, false, 'prezzo sotto il livello 2: nessun BE2');
    assert.equal(r.dopo2[1].fatto2, true, 'BE2 scatta oltre 10219 con rottura confermata');
    assert.equal(r.dopo2[1].sl, 10200, 'BE2 = livello rottura 10200 + 0 pip');
    assert.equal(r.dopo2[0].fatto2, false, 'BE2 non tocca il pullback');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. conto NON demo: nessuna modifica e nessun POST', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:true,reale:true});
      x.R[9].high=10145; idx=9; x.def.compute(x.R,9,x.ind);
      return {ops:LEGGI(x.ind),chiamate:window.__chiamate};
    })()`);
    for (const o of r.ops) assert.equal(o.sl, 10099, 'su conto reale nessuno stop viene toccato');
    assert.equal(r.chiamate.fetch.length, 0, 'nessun POST /order/modify: ' + JSON.stringify(r.chiamate.fetch));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. POST di modifica fallito: flag non segnato, stop ripristinato e ritento', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:true});
      window.__fallisciModifica=true;
      x.R[9].high=10145; x.R[9].low=10120;   // non chiude lo stop dopo il BE
      idx=9; x.def.compute(x.R,9,x.ind);
      await new Promise(function(ok){setTimeout(ok,60);});
      var fallito=LEGGI(x.ind);
      var journal=(typeof fblGestioneDemoJournal!=='undefined')?fblGestioneDemoJournal.slice():[];
      window.__fallisciModifica=false;
      x.def.compute(x.R,9,x.ind);
      await new Promise(function(ok){setTimeout(ok,60);});
      return {fallito:fallito,dopo:LEGGI(x.ind),journal:journal,
        post:window.__chiamate.fetch.filter(function(c){return /order\\/modify/.test(c.url);}).length};
    })()`);
    assert.ok(r.fallito.every(o => o.fatto === false), 'il fallimento NON segna il BE: ' + JSON.stringify(r.fallito));
    assert.deepEqual(r.fallito.map(o => o.sl), [10099, 10099], 'lo stop torna indietro se il POST fallisce');
    assert.ok(r.journal.some(j => /fallito/i.test(j.esito || '') && /MODIFICA_LIVELLI/.test(j.azione || '')),
      'l errore va journalato con il motivo: ' + JSON.stringify(r.journal));
    assert.ok(r.dopo.every(o => o.fatto === true && o.sl === 10115), 'al ritento il BE si applica');
    assert.ok(r.post >= 4, 'due tentativi per due posizioni: ' + r.post);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. nessun peggioramento di stop e nessun POST non autorizzato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:true});
      var prima=LEGGI(x.ind).map(function(o){return o.sl;});
      x.R[9].high=10145; idx=9; x.def.compute(x.R,9,x.ind);
      var dopo=LEGGI(x.ind);
      x.R[9].low=9000; idx=9; x.def.compute(x.R,9,x.ind);  // candela che peggiora
      var ancora=LEGGI(x.ind);
      return {prima:prima,dopo:dopo.map(function(o){return o.sl;}),ancora:ancora.map(function(o){return o.sl;}),
        fetch:window.__chiamate.fetch,ordini:window.__chiamate.ordini};
    })()`);
    assert.deepEqual(r.dopo, [10115, 10115]);
    assert.deepEqual(r.ancora, r.dopo, 'lo stop non torna indietro nemmeno con una candela peggiore');
    assert.ok(r.fetch.every(c => /order\/modify/.test(c.url)), 'solo la modifica dei livelli: ' + JSON.stringify(r.fetch));
    assert.equal(r.ordini.length, 0, 'nessun nuovo ordine');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. funziona con ?pipSlot=1 senza duplicare il BE', async () => {
  const {browser, pagina, errori} = await apriApp({query: '?pipSlot=1'});
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var PREPARA=${PREPARA.toString()}, LEGGI=${VIA_LEGGI};
      var x=PREPARA({live:true});
      x.R[9].high=10145; idx=9; x.def.compute(x.R,9,x.ind);
      x.def.compute(x.R,9,x.ind);
      return {ops:LEGGI(x.ind),post:window.__chiamate.fetch.length,ordini:window.__chiamate.ordini.length};
    })()`);
    assert.equal(r.ops.length, 2);
    assert.deepEqual(r.ops.map(o => o.sl), [10115, 10115]);
    assert.equal(r.post, 2, 'una modifica per posizione, non una per tick: ' + r.post);
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
