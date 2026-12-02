// I CONTROLLI IN TEMPO REALE DI CIÒ CHE NON SI VEDE: posizioni e ordini pendenti di un asset che
// NON è sul grafico, e di una sessione Live che non è quella aperta.
//
// RICHIESTA DEL PROPRIETARIO (1 dicembre 2026): «test e verifiche in tempo reale», «aperture
// automatice». Finchè l'app guarda un solo asset, le posizioni aperte su tutti gli altri (e
// quelle della sessione Live "in background", quando si sta usando l'altra) restavano ferme: lo
// stop non scattava, l'ordine pendente non si attivava, il prezzo in tabella non si muoveva.
//
// Qui si misura CIÒ CHE FA il codice, non una stringa del sorgente: si chiamano le funzioni vere
// (evaluateLiveBackgroundAsset, pollBackgroundLiveSession) con prezzi scelti e si guarda che
// cosa cambia davvero — chi viene chiuso, a quale prezzo, con quale avviso, e chi NON va toccato
// (le posizioni REALI: quelle le chiude il broker, non l'app).
//
// Nessuna rete esce dal banco: i prezzi li consegna una fetchLatestPriceRest finta.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Asset a grafico: EURUSD. Quello che l'app controlla "in background" è un altro (XAUUSD).
const PREPARA = `
  liveModeActive = true; liveReplayActive = false; mt5Connected = false; isPropFirmMode = false;
  positions = []; trades = []; pendingOrders = []; equity = [10000];
  currentAssetKey = 'EURUSD';
  // lo spread dell'oro in prova: 0,5 (serve a vedere che una vendita si chiude sull'ask)
  window.__veri = {spread: spreadCostForAsset};
  spreadCostForAsset = () => 0.5;
  window.__pos = (id, extra) => Object.assign({id, asset:'XAUUSD', side:'BUY', entry:2000, sl:1990, tp:2020,
    lots:0.1, marginUsed:10, risk:0, dist:10, hasRiskModel:true, start:10, startTime:Date.now()-120000}, extra||{});
`;

const RIPRISTINA = `
  spreadCostForAsset = window.__veri.spread;
`;

// prova 1: lo stop di una posizione su un asset NON a grafico scatta davvero
test('in background lo stop di una posizione su un altro asset scatta, e la chiude al prezzo dello stop', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      positions.push(window.__pos('S1'));
      // il prezzo attraversa lo stop al ribasso (1990) partendo da sopra
      evaluateLiveBackgroundAsset('XAUUSD', 1985, 1992);
      return {chiuse: trades.length, esito: trades[0] && trades[0].result,
        prezzo: trades[0] && trades[0].exit, rimaste: positions.length,
        sl: trades[0] && trades[0].sl, journal: (trades[0]&&trades[0].pl!=null)};
    })()`);
    assert.equal(r.rimaste, 0, 'la posizione su XAUUSD deve essere chiusa: ' + JSON.stringify(r));
    assert.equal(r.chiuse, 1);
    assert.equal(r.esito, 'SL', 'chiusa per stop, non "a mano": ' + r.esito);
    assert.equal(r.prezzo, 1990, 'chiusa al prezzo dello stop, non al prezzo del tick');
    assert.equal(r.sl, 1990);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} })()`); await browser.close(); }
});

// prova 2 (controllo): senza che il prezzo tocchi lo stop non si chiude niente
test('se il prezzo non tocca lo stop, in background non si chiude niente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      positions.push(window.__pos('S1'));
      evaluateLiveBackgroundAsset('XAUUSD', 1995, 1996);       // resta dentro
      evaluateLiveBackgroundAsset('XAUUSD', 1985, 1986);       // tick sotto lo stop
      const primo = trades.length;
      evaluateLiveBackgroundAsset('XAUUSD', 1984, 1985);       // di nuovo sotto: già chiusa
      return {dopoUno: primo, dopoDue: trades.length, rimaste: positions.length};
    })()`);
    assert.equal(r.dopoUno, 1, 'un solo tick sotto lo stop chiude una volta sola');
    assert.equal(r.dopoDue, 1);
    assert.equal(r.rimaste, 0);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} })()`); await browser.close(); }
});

// prova 3: una vendita si chiude sull'ask (prezzo + spread), non sul prezzo nudo
test('una vendita in background si chiude sull ask: prezzo piu spread', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      positions.push(window.__pos('V1', {side:'SELL', entry:2000, sl:2010, tp:1980}));
      // spread 0,5: a 2009,4 l'ask è 2009,9 — ancora sotto lo stop
      evaluateLiveBackgroundAsset('XAUUSD', 2009.4, 2009.3);
      const prima = trades.length;
      // a 2009,6 l'ask è 2010,1 — lo stop è toccato
      evaluateLiveBackgroundAsset('XAUUSD', 2009.6, 2009.5);
      return {prima, dopo: trades.length, esito: trades[0] && trades[0].result, prezzo: trades[0] && trades[0].exit};
    })()`);
    assert.equal(r.prima, 0, 'senza contare lo spread la vendita non si chiuderebbe: ' + JSON.stringify(r));
    assert.equal(r.dopo, 1, 'con lo spread lo stop scatta');
    assert.equal(r.esito, 'SL');
    assert.equal(r.prezzo, 2010);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} })()`); await browser.close(); }
});

// prova 4: le posizioni REALI non le chiude l'app: decide MT5
test('una posizione reale (con ticket MT5) non viene chiusa dall app in background', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      positions.push(window.__pos('R1', {mt5Ticket: 555777}));      // reale
      evaluateLiveBackgroundAsset('XAUUSD', 1900, 1901);            // ben sotto lo stop
      return {chiuse: trades.length, rimaste: positions.length, ticket: positions[0] && positions[0].mt5Ticket};
    })()`);
    assert.equal(r.chiuse, 0, 'la posizione reale resta aperta: la chiude il broker, non l app');
    assert.equal(r.rimaste, 1);
    assert.equal(r.ticket, 555777);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} })()`); await browser.close(); }
});

// prova 5: ordine pendente attivato per attraversamento, con l avviso in barra
test('un ordine pendente su un altro asset si attiva quando il prezzo lo attraversa', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      pendingOrders.push({id:'P1', asset:'XAUUSD', side:'BUY', kind:'LIMIT', entry:2005, sl:1995, tp:2025,
        lots:0.1, startTime: Date.now()-60000});
      // il prezzo passa da sopra a sotto l entrata? no: da 2004 a 2006 attraversa 2005
      const prima = document.getElementById('status').textContent;
      evaluateLiveBackgroundAsset('XAUUSD', 2006, 2004);
      return {pendenti: pendingOrders.length, aperte: positions.length,
        origine: positions[0] && positions[0].origin, kind: positions[0] && positions[0].kind,
        asset: positions[0] && positions[0].asset, attivazione: positions[0] && positions[0].startTime,
        stato: document.getElementById('status').textContent, prima: prima};
    })()`);
    assert.equal(r.pendenti, 0, 'l ordine pendente non resta in lista: è diventato posizione');
    assert.equal(r.aperte, 1, 'deve essere nata UNA posizione');
    assert.equal(r.origine, 'PENDING');
    assert.equal(r.kind, 'LIMIT');
    assert.equal(r.asset, 'XAUUSD');
    assert.ok(r.attivazione >= 0, 'la posizione porta l istante di attivazione: ' + r.attivazione);
    assert.match(r.stato || '', /attivato in background/i, 'la barra di stato deve dirlo: ' + r.stato);
    assert.notEqual(r.stato, r.prima, 'e non deve essere la frase di prima');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} })()`); await browser.close(); }
});

// prova 6: attraversamento mancato => niente attivazione
test('un ordine pendente che il prezzo non attraversa non si attiva', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      pendingOrders.push({id:'P1', asset:'XAUUSD', side:'BUY', kind:'LIMIT', entry:2005, sl:1995, tp:2025, lots:0.1});
      evaluateLiveBackgroundAsset('XAUUSD', 2003, 2004);      // resta sotto l entrata
      evaluateLiveBackgroundAsset('XAUUSD', 2004.9, 2004.8);  // ci va vicino, non la tocca
      return {pendenti: pendingOrders.length, aperte: positions.length};
    })()`);
    assert.equal(r.pendenti, 1);
    assert.equal(r.aperte, 0);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} })()`); await browser.close(); }
});

// prova 7: margine insufficiente => scartato, con il motivo scritto
// MISURATO oggi: l'ordine attraversato viene consumato e, se il margine non basta, non nasce
// nessuna posizione — la barra di stato è l'unico posto dove si viene a sapere il perché.
test('margine insufficiente: non si apre niente e la barra di stato dice perche', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      // il margine disponibile in prova è zero: QUALSIASI attivazione deve rifiutarsi
      window.__veri.free = freeMargin; freeMargin = () => 0;
      pendingOrders.push({id:'P1', asset:'XAUUSD', side:'BUY', kind:'LIMIT', entry:2005, sl:1995, tp:2025, lots:0.1});
      evaluateLiveBackgroundAsset('XAUUSD', 2006, 2004);
      const stato = document.getElementById('status').textContent;
      freeMargin = window.__veri.free;
      return {pendenti: pendingOrders.length, aperte: positions.length, stato: stato,
        chiuse: trades.length};
    })()`);
    assert.equal(r.aperte, 0, 'senza margine non si apre nessuna posizione');
    assert.equal(r.chiuse, 0);
    assert.match(r.stato || '', /margine insufficiente/i, 'il rifiuto si deve leggere: ' + r.stato);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} })()`); await browser.close(); }
});

// ----------------------------------------------------------------------------------
// LA SESSIONE LIVE "IN BACKGROUND": quella che non è aperta ora, mentre se ne usa un'altra.
// ----------------------------------------------------------------------------------

const SESSIONE = `
  window.__sessOrig = sessionByMode['live_propfirm'];
  sessionByMode['live_propfirm'] = {positions: [], pendingOrders: [], equity: [10000]};
  // l app sta usando l altra sessione: questa è "in background"
  window.__veri.mode = currentMode; currentMode = () => 'live';
  window.__veri.epic = resolveCapitalEpic;
  window.__veri.rest = fetchLatestPriceRest;
  window.__veri.sessione = sessionByMode['live_propfirm'];
  resolveCapitalEpic = async () => 'GOLD';
  // il prezzo dei giri: una sequenza, non un numero fisso — fra un giro e l'altro il prezzo
  // deve poter SCENDERE (è così che un ordine pendente viene attraversato)
  window.__prezzi = [2006, 1985];
  fetchLatestPriceRest = async () => ({price: window.__prezzi.length ? window.__prezzi.shift() : 1985,
    atMs: Date.now()});
  // sessione già aperta su Capital.com: niente popup di login da un controllo in background
  capitalSessionTokens = {cst: 'prova', securityToken: 'prova'};
  const s = sessionByMode['live_propfirm'];
`;

const SESSIONE_FINE = `
  currentMode = window.__veri.mode;
  resolveCapitalEpic = window.__veri.epic;
  fetchLatestPriceRest = window.__veri.rest;
  sessionByMode['live_propfirm'] = window.__sessOrig;
`;

test('la sessione Live non aperta viene controllata lo stesso: stop, prezzo in cache, niente reale', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${SESSIONE}
      window.__prezzi = [1985];        // un giro solo, prezzo sotto lo stop
      s.positions.push(window.__pos('B1'));
      s.positions.push(window.__pos('B2', {mt5Ticket: 909}));   // reale: non la tocca l app
      s.pendingOrders.push({id:'B3', asset:'XAUUSD', side:'BUY', kind:'LIMIT', entry:2004, sl:1994, tp:2024, lots:0.1});
      await pollBackgroundLiveSession('live_propfirm');
      return {rimaste: s.positions.length, chiuse: trades.length, esito: trades[0] && trades[0].result,
        reale: trades.some(t => t.mt5Ticket === 909),
        pendenti: s.pendingOrders.length, attivate: s.positions.filter(p => p.origin === 'PENDING').length,
        prezzo: livePriceByAsset['XAUUSD'], primoPiano: positions.length,
        sfondo: typeof backgroundLastPriceByAsset['live_propfirm|XAUUSD']};
    })()`);
    assert.equal(r.rimaste, 1, 'resta solo la posizione reale: ' + JSON.stringify(r));
    assert.equal(r.reale, false, 'la posizione reale non finisce nel Journal: la chiude il broker');
    assert.equal(r.chiuse, 1, 'quella simulata è chiusa per stop');
    assert.equal(r.esito, 'SL');
    assert.equal(r.pendenti, 1, 'l ordine a 2004 non si attiva: il prezzo parte da sopra');
    assert.equal(r.prezzo, 1985, 'il prezzo nuovo deve finire nella cache CONDIVISA: ' + r.prezzo);
    assert.equal(r.sfondo, 'number');
    assert.equal(r.primoPiano, 0, 'la posizione dell altra sessione non si mescola a quella in primo piano');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} ${SESSIONE_FINE} })()`); await browser.close(); }
});

test('il controllo in background attraversa l entrata fra un giro e l altro e attiva l ordine', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${SESSIONE}
      window.__prezzi = [2006, 1985];   // sopra l entrata, poi sotto: attraversa 2004
      s.pendingOrders.push({id:'B3', asset:'XAUUSD', side:'BUY', kind:'LIMIT', entry:2004, sl:1994, tp:2024, lots:0.1});
      // primo giro: il prezzo è sopra l entrata (2006) — non attraversa nulla
      await pollBackgroundLiveSession('live_propfirm');
      const dopoPrimo = {pendenti: s.pendingOrders.length, pos: s.positions.length};
      // secondo giro: il prezzo scende a 1985 e attraversa 2004
      await pollBackgroundLiveSession('live_propfirm');
      return {dopoPrimo, pendenti: s.pendingOrders.length, pos: s.positions.length,
        origine: s.positions[0] && s.positions[0].origin};
    })()`);
    assert.equal(r.dopoPrimo.pendenti, 1);
    assert.equal(r.dopoPrimo.pos, 0, 'al primo giro niente si attiva');
    assert.equal(r.pendenti, 0, 'al secondo giro l ordine scatta: attraversamento vero');
    assert.equal(r.pos, 1);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${RIPRISTINA} ${SESSIONE_FINE} })()`); await browser.close(); }
});

test('il controllore delle sessioni in background NON guarda quella che si sta usando', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    // Si cattura la funzione che il monitor registra per il battito, e la si fa girare: è il
    // codice di produzione, non una sua copia.
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__veri.mode = currentMode; currentMode = () => 'live';   // aperta: live
      window.__veri.battito = setHeartbeatInterval;
      window.__giri = []; const veroPoll = pollBackgroundLiveSession;
      pollBackgroundLiveSession = async (k) => { window.__giri.push(k); return null; };
      setHeartbeatInterval = (fn, ms) => { window.__callback = fn; window.__ms = ms;
        return {__isHeartbeatHandle: true, listener: () => {}}; };
      backgroundLivePollTimer = null;
      startBackgroundLiveMonitor();
      const seconda = backgroundLivePollTimer;                  // non deve aprirne un altro
      window.__callback();
      window.__giri.length = 0;                                  // via le chiamate di avvio
      window.__callback();
      pollBackgroundLiveSession = veroPoll;
      setHeartbeatInterval = window.__veri.battito;
      currentMode = window.__veri.mode;
      return {giri: [...new Set(window.__giri)], quante: window.__giri.length, ms: window.__ms,
        seconda: !!seconda};
    })()`);
    assert.deepEqual(r.giri, ['live_propfirm'],
      'la sessione APERTA la segue già il motore in primo piano: ' + JSON.stringify(r.giri));
    assert.equal(r.quante, 1, 'un giro controlla UNA sessione, non due');
    assert.equal(r.ms, 8000, 'il giro in background è ogni 8 secondi');
    assert.equal(r.seconda, true, 'il monitor non si avvia due volte');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});