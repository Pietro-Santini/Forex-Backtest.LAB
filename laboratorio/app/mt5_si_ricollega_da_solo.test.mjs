// QUANDO IL COLLEGAMENTO MT5 CADE, L'APP SE NE ACCORGE E SI RICOLLEGA DA SOLA.
//
// SEGNALATO DAL PROPRIETARIO (1 dicembre 2026): «dopo un po' di tempo non risponde piu' il ponte
// di collegamento quando vado a cercare di collegarmi con MT5 non riesco proprio a collegarsi, mi
// da' errore di connessione, devo per forza chiudere l'applicazione e riavviare tutti i processi;
// le aperture automatiche smettono di funzionare».
//
// Il ponte ha la sua cura (test_mt5_riconnessione_automatica.py nel laboratorio del ponte). Questa
// è l'altra metà: la PAGINA che, trovato il collegamento caduto, deve ritrovarlo senza chiedere
// niente a nessuno — prima riprovando il riaggancio silenzioso (il ponte è ancora collegato a un
// conto, non serve la password), poi con le credenziali salvate. Se non ce la fa, lo DICE in barra
// invece di restare muta.
//
// Il banco misura il comportamento: si chiama fblRicollegaContoMt5 / fblRiaperturaMt5 con le
// situazioni possibili e si guarda chi viene chiamato, con quali credenziali, e che cosa finisce
// nella barra di stato. Nessuna stringa del sorgente viene cercata, nessuna rete esce.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// finti dei quattro collaboratori: il riaggancio silenzioso, il login vero, l'interfaccia e il
// recupero dello storico. Registrano soltanto.
const PREPARA = `
  window.__veri = {riaggancia: mt5RiagganciaSilenzioso, connetti: connectToMt5Bridge,
    ui: updateMt5ModeUI, catchUp: runMt5HistoryCatchUp, storico: loadLiveHistoryFromMt5,
    timer: startMt5RefreshTimer, stream: connectMt5Stream, book: connectMt5OrderBook,
    m1: mt5RefreshTimer};
  window.__chiamate = {riaggancia: 0, connetti: [], ui: 0, catchUp: 0, storico: [], stream: [], book: [], timer: 0};
  window.__esito = {riaggancia: false, connetti: {ok: true}};
  // il riaggancio silenzioso VERO, se riesce, è lui a dichiararsi collegato: qui si ripete
  // esattamente quell'effetto, mentre ciò che si misura è la scelta di fblRicollegaContoMt5.
  mt5RiagganciaSilenzioso = async () => { window.__chiamate.riaggancia++;
    if (window.__esito.riaggancia) mt5Connected = true;
    return window.__esito.riaggancia; };
  connectToMt5Bridge = async (creds) => { window.__chiamate.connetti.push(creds); return window.__esito.connetti; };
  updateMt5ModeUI = () => { window.__chiamate.ui++; };
  runMt5HistoryCatchUp = () => { window.__chiamate.catchUp++; };
  loadLiveHistoryFromMt5 = async (a) => { window.__chiamate.storico.push(String(a)); };
  startMt5RefreshTimer = () => { window.__chiamate.timer++; mt5RefreshTimer = 1; };
  connectMt5Stream = (s) => { window.__chiamate.stream.push(String(s)); };
  connectMt5OrderBook = (s) => { window.__chiamate.book.push(String(s)); };
  mt5Connected = false; mt5RefreshTimer = null;
  mt5AccountInfo = {reale: false, equity: 10000, balance: 10000, margin_free: 10000};
  mt5ActiveSymbol = 'XAUUSD'; currentAssetKey = 'XAUUSD';
  mt5SavedAccounts = []; mt5CredsDraft = null;
`;

const FINE = `
  mt5RiagganciaSilenzioso = window.__veri.riaggancia; connectToMt5Bridge = window.__veri.connetti;
  updateMt5ModeUI = window.__veri.ui; runMt5HistoryCatchUp = window.__veri.catchUp;
  loadLiveHistoryFromMt5 = window.__veri.storico; startMt5RefreshTimer = window.__veri.timer;
  connectMt5Stream = window.__veri.stream; connectMt5OrderBook = window.__veri.book;
  mt5RefreshTimer = window.__veri.m1;
`;

test('collegamento vivo: non tocca niente, risponde subito di si', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      mt5Connected = true;
      const esito = await fblRicollegaContoMt5();
      return {esito: esito, chiamate: window.__chiamate};
    })()`);
    assert.equal(r.esito, true);
    assert.equal(r.chiamate.riaggancia, 0, 'se è già collegato non si riprova niente');
    assert.deepEqual(r.chiamate.connetti, [], 'e non si rifà il login');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('il ponte è ancora su un conto: ci si riaggancia in silenzio, senza password', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__esito.riaggancia = true;
      const esito = await fblRicollegaContoMt5();
      return {esito: esito, riaggancia: window.__chiamate.riaggancia,
        connetti: window.__chiamate.connetti.length, collegato: mt5Connected};
    })()`);
    assert.equal(r.esito, true);
    assert.equal(r.riaggancia, 1, 'la prima strada è il riaggancio silenzioso');
    assert.equal(r.connetti, 0, 'riuscendo quello non serve la password: nessun login');
    assert.equal(r.collegato, true);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('riaggancio impossibile ma credenziali salvate: rifà il login e riparte', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__esito.riaggancia = false;
      mt5CredsDraft = {login: 222, server: 'MetaQuotes-Demo'};        // senza password
      mt5SavedAccounts = [{login: 111, password: 'p1', server: 'MetaQuotes-Demo'},
                          {login: 222, password: 'p2', server: 'MetaQuotes-Demo'}];
      const esito = await fblRicollegaContoMt5();
      return {esito: esito, usate: window.__chiamate.connetti, ui: window.__chiamate.ui,
        catchUp: window.__chiamate.catchUp, collegato: mt5Connected};
    })()`);
    assert.equal(r.esito, true);
    assert.deepEqual(r.usate, [{login: 222, password: 'p2', server: 'MetaQuotes-Demo'}],
      'si entra col conto GIUSTO, non col primo che capita: ' + JSON.stringify(r.usate));
    assert.equal(r.ui, 1, 'la barra/conti si aggiornano');
    assert.equal(r.catchUp, 1, 'e lo storico viene recuperato');
    assert.equal(r.collegato, true);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('nessuna credenziale salvata: non inventa un login, risponde di no', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__esito.riaggancia = false;
      mt5CredsDraft = {login: 222, server: 'MetaQuotes-Demo'};
      mt5SavedAccounts = [{login: 111, server: 'MetaQuotes-Demo'}];   // nessuna password
      const esito = await fblRicollegaContoMt5();
      return {esito: esito, connetti: window.__chiamate.connetti.length, collegato: mt5Connected,
        ui: window.__chiamate.ui};
    })()`);
    assert.equal(r.esito, false);
    assert.equal(r.connetti, 0, 'senza password non si tenta nessun login');
    assert.equal(r.collegato, false, 'e non si finge un collegamento riuscito');
    assert.equal(r.ui, 0, 'niente da aggiornare: non è cambiato niente');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('il login fallisce: resta scollegato e non fa finta di niente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__esito.riaggancia = false;
      window.__esito.connetti = {ok: false, message: 'password errata'};
      mt5CredsDraft = {login: 111, password: 'p1', server: 'MetaQuotes-Demo'};
      const esito = await fblRicollegaContoMt5();
      return {esito: esito, collegato: mt5Connected, ui: window.__chiamate.ui,
        catchUp: window.__chiamate.catchUp, provate: window.__chiamate.connetti.length};
    })()`);
    assert.equal(r.esito, false);
    assert.equal(r.collegato, false);
    assert.equal(r.ui, 0, 'l interfaccia non viene aggiornata: non è un successo');
    assert.equal(r.catchUp, 0, 'e non si recupera uno storico su un conto non collegato');
    assert.equal(r.provate, 1, 'il login è stato tentato: uno, non di continuo');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

// ---------------- la riapertura di tutta la sessione (quella che faceva riavviare tutto) ----------

test('riapertura riuscita: storico, timer e canali ripartono, e la barra di stato lo dice', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__esito.riaggancia = true;
      mt5ActiveSymbol = 'XAUUSD';
      const esito = await fblRiaperturaMt5();
      return {esito: esito, stato: document.getElementById('status').textContent,
        storico: window.__chiamate.storico, timer: window.__chiamate.timer,
        stream: window.__chiamate.stream, book: window.__chiamate.book};
    })()`);
    assert.equal(r.esito, true);
    assert.deepEqual(r.storico, ['XAUUSD'], 'lo storico dell asset a schermo viene ricaricato');
    assert.equal(r.timer, 1, 'il timer del refresh riparte');
    assert.deepEqual(r.stream, ['XAUUSD'], 'e il canale dei prezzi viene riaperto');
    assert.deepEqual(r.book, ['XAUUSD'], 'anche quello del book');
    assert.match(r.stato, /Sessione riaperta/i, 'la barra di stato deve dirlo: ' + r.stato);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('riapertura impossibile: la barra di stato dice che ci riprova, e non resta muta', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__esito.riaggancia = false;
      mt5SavedAccounts = []; mt5CredsDraft = null;
      const esito = await fblRiaperturaMt5();
      return {esito: esito, stato: document.getElementById('status').textContent,
        storico: window.__chiamate.storico.length, stream: window.__chiamate.stream.length};
    })()`);
    assert.equal(r.esito, false);
    assert.equal(r.storico, 0, 'non si ricarica uno storico su un conto caduto');
    assert.equal(r.stream, 0);
    assert.match(r.stato, /Riapertura/i, 'il motivo si legge in barra: ' + r.stato);
    assert.match(r.stato, /riprovo fra 30 s/i, 'e si sa che riprova: ' + r.stato);
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});