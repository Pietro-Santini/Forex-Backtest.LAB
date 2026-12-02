// «ISTRUIRE» L'APP: le lezioni che la ricerca strategie scrive devono arrivare nel pannello.
//
// RICHIESTA DEL PROPRIETARIO (1 dicembre 2026): «istruire (machine learning)», e poi «non può
// disattivare il ml automatico, quello deve restare; secondo me non serve a nulla quel parametro
// manuale». Le lezioni post-trade stanno in un file di testo
// (laboratorio/ricerca_strategie/risultati/ML_POST_TRADE.md), il pannello del bot le rilegge con
// «Rileggi lezioni ML» e le mostra in SOLA LETTURA: il machine learning gira da sé, nessuna scelta
// manuale, nessuna modifica alle impostazioni, nessun ordine.
//
// Qui si misura il COMPORTAMENTO della pagina: quali righe del file vengono tenute, quante (le
// ultime otto, non tutte), che cosa finisce nella casella a schermo, e che un file vuoto, senza
// lezioni o irraggiungibile dica «dato non disponibile» invece di lasciare una casella muta che
// sembra un guasto.
//
// Il file VERO non viene né letto né toccato: il trasporto è sostituito in pagina, così il banco
// non dipende da ciò che altri stanno scrivendo in laboratorio/ricerca_strategie (e in più il
// browser, aperto da file://, non può leggere un file con fetch()).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const LEZIONI = [
  'titolo della pagina',
  'appunti di lavoro, non un risultato definitivo',
  '- lezione uno',
  'nota a margine',
  '- lezione due',
  '* lezione tre',
  '- lezione quattro',
  '- lezione cinque',
].join('\n');

// Sostituisce il trasporto del file delle lezioni (e nient'altro).
const PREPARA = `
  window.__veri = {fetch: window.fetch};
  window.__ml = {testo: null, errore: false};
  window.fetch = async (u, o) => {
    if (String(u).indexOf('ML_POST_TRADE.md') >= 0) {
      if (window.__ml.errore) throw new Error('rete assente');
      return {ok: true, text: async () => (window.__ml.testo == null ? '' : window.__ml.testo)};
    }
    return window.__veri.fetch ? window.__veri.fetch(u, o) : Promise.reject(new Error('banco di prova'));
  };
  document.getElementById('fblBotSalvaBtn');      // il pannello bot esiste nella pagina
  const locale = fblBotLeggi();
`;

const FINE = `window.fetch = window.__veri.fetch;`;

const leggi = (pagina, testo) => pagina.evaluate(async (t) => {
  window.__ml.testo = t;
  const ritorno = await fblBotMlRicarica();
  return {ritorno, box: document.getElementById('fblBotMlBox').textContent};
}, testo);

test('le lezioni scritte nel file arrivano nel pannello, senza le righe che non lo sono', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__ml.testo = ${JSON.stringify(LEZIONI)};
      const ritorno = await fblBotMlRicarica();
      return {ritorno, box: document.getElementById('fblBotMlBox').textContent,
        impostazioni: {master: fblBotDati().master, rischio: fblBotDati().generale.rischioPct}};
    })()`);
    assert.equal(r.ritorno, '- lezione uno\n- lezione due\n* lezione tre\n- lezione quattro\n- lezione cinque',
      'restano solo le righe di lezione: ' + JSON.stringify(r.ritorno));
    assert.equal(r.box, r.ritorno, 'la casella del pannello mostra esattamente quelle');
    assert.notEqual(r.box, 'dato non disponibile');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('di un file lungo restano le ULTIME otto lezioni, non tutte', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__ml.testo = ${JSON.stringify(Array.from({length: 12}, (_, i) => '- lezione ' + (i + 1)).join('\n'))};
      const ritorno = await fblBotMlRicarica();
      return {quante: ritorno.split('\\n').length, prima: ritorno.split('\\n')[0], ultima: ritorno.split('\\n').slice(-1)[0]};
    })()`);
    assert.equal(r.quante, 8, 'non devono comparire tutte e dodici');
    assert.equal(r.prima, '- lezione 5', 'si parte dalla quinta: le ultime otto');
    assert.equal(r.ultima, '- lezione 12', 'e l ultima è la più recente');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('file vuoto, senza lezioni o irraggiungibile: «dato non disponibile», non una casella muta', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const esiti = [];
      window.__ml.testo = '';                                     // file vuoto
      esiti.push(await fblBotMlRicarica());
      window.__ml.testo = 'appunti di lavoro\\nniente di definitivo\\n';   // nessuna riga di lezione
      esiti.push(await fblBotMlRicarica());
      window.__ml.errore = true;                                  // file che non risponde
      esiti.push(await fblBotMlRicarica());
      window.__ml.errore = false;
      window.__ml.testo = null;                                   // risposta senza testo
      esiti.push(await fblBotMlRicarica());
      return {esiti, box: document.getElementById('fblBotMlBox').textContent};
    })()`);
    for (const e of r.esiti) assert.equal(e, 'dato non disponibile', 'deve dirlo, non restare muto: ' + JSON.stringify(r.esiti));
    assert.equal(r.box, 'dato non disponibile', 'la casella a schermo lo dice');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('rileggere le lezioni non cambia le impostazioni del bot e non manda niente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      // una scelta fatta dall'utente nelle impostazioni
      document.getElementById('fblBotMasterChk').checked = true;
      document.getElementById('fblBotRischioPct').value = '0.75';
      document.getElementById('fblBotSalvaBtn').click();
      const prima = JSON.parse(localStorage.getItem(FBL_BOT_IMPOSTAZIONI_CHIAVE) || '{}');
      window.__chiamate = {fetch: []};
      const veroFetch = window.fetch;
      window.fetch = async (u, o) => { window.__chiamate.fetch.push(String(u)); return veroFetch(u, o); };
      window.__ml.testo = ${JSON.stringify(LEZIONI)};
      await fblBotMlRicarica();
      document.getElementById('fblBotMlRicaricaBtn').click();
      await new Promise(res => setTimeout(res, 50));
      window.fetch = veroFetch;
      const dopo = JSON.parse(localStorage.getItem(FBL_BOT_IMPOSTAZIONI_CHIAVE) || '{}');
      return {prima: {master: prima.master, rischio: prima.generale.rischioPct, ml: Object.keys(prima.ml||{})},
        dopo: {master: dopo.master, rischio: dopo.generale.rischioPct, ml: Object.keys(dopo.ml||{})},
        inMemoria: (fblBotDati().ml || {}).ultimoTesto, inMemoVariabile: fblBotMlTesto,
        chiamate: window.__chiamate.fetch,
        box: document.getElementById('fblBotMlBox').textContent};
    })()`);
    assert.deepEqual(r.dopo.master, r.prima.master, 'leggere le lezioni non accende né spegne niente');
    assert.equal(r.dopo.rischio, r.prima.rischio, 'e non cambia il rischio scelto');
    assert.deepEqual(r.dopo.ml, ['ultimoTesto'],
      'nel blocco ML non resta che il testo: nessuna "scelta manuale" da fare, il pannello è in sola lettura');
    assert.match(r.inMemoria, /lezione uno/, 'l esito resta in memoria per il pannello');
    assert.equal(r.inMemoVariabile, r.inMemoria);
    assert.equal(r.box, r.inMemoria, 'e la casella lo mostra');
    // MISURATO: l esito delle lezioni non viene scritto da solo nel deposito — ci finisce solo se
    // l utente salva le impostazioni (la scrittura porta con sé l intero blocco).
    assert.equal(r.dopo.ml && r.dopo.ml.length, 1, 'il deposito delle impostazioni resta quello salvato');
    assert.ok(r.chiamate.length >= 1, 'il file delle lezioni viene davvero riletto: ' + JSON.stringify(r.chiamate));
    assert.ok(r.chiamate.every(function (u) { return u.indexOf('ML_POST_TRADE.md') >= 0; }),
      'le uniche richieste sono il file delle lezioni: ' + JSON.stringify(r.chiamate));
    assert.ok(!r.chiamate.some(function (u) { return /positions|impostazioni-bot|\/order/.test(u); }),
      'nessuna lettura di posizioni, nessun invio di ordini, nessuna scrittura delle impostazioni');
    assert.deepEqual(errori, []);
  } finally { await pagina.evaluate(`(() => { ${FINE} })()`); await browser.close(); }
});

test('il pannello non ha comandi che applichino le lezioni al posto dell utente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => { ${PREPARA}
      const pannello = document.querySelector('[data-settings-panel="bot"]');
      const bottoni = pannello ? Array.prototype.slice.call(pannello.querySelectorAll('button'))
        .map(function (b) { return (b.id || '') + ' ' + (b.textContent || '').trim(); }) : [];
      return {pannello: !!pannello, bottoni: bottoni,
        applica: bottoni.filter(function (t) { return /applica/i.test(t); }),
        ml: /sola lettura/i.test(pannello ? pannello.textContent : '')};
    })()`);
    assert.equal(r.pannello, true);
    assert.deepEqual(r.applica, [], 'nessun pulsante "applica": il ML non si applica a mano');
    assert.equal(r.ml, true, 'il pannello dice che le lezioni sono in sola lettura');
    assert.ok(r.bottoni.length >= 2, 'i comandi restanti ci sono: ' + JSON.stringify(r.bottoni));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});