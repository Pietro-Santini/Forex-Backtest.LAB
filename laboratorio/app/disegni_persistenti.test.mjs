// Disegni persistenti dell'overlay e dell'analista + autosave del pannello bot.
//
// Il banco NON legge il sorgente: mette l'app nella situazione, disegna e legge
// `fblOppGraficoRender` (cio' che e' stato davvero disegnato) e la chiave dedicata
// `fbl_disegni_persistenti`. Nessun ordine viene inviato da queste prove.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  const t0 = Date.now() - 200 * 60000;
  let p = 41000;
  const R = [];
  for (let i = 0; i < 200; i++) {
    const o = p, c = p + Math.sin(i / 7) * 20;
    R.push({date: new Date(t0 + i * 60000).toISOString(), open: o,
      high: Math.max(o, c) + 8, low: Math.min(o, c) - 8, close: c, volume: 10});
    p = c;
  }
  rows = R; baseRows = R; idx = R.length - 1; viewEnd = R.length; visibleCount = 200;
  currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  liveModeActive = false; liveReplayActive = false; mt5Connected = false;
  document.getElementById('decimals').value = '2';
  fblScadeDecimali();
  window.__ordini = [];
  placeRealMt5Order = async (...a) => { window.__ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__ordini.push(['kraken', a]); return {}; };
};

const G = () => ({
  pad: {l: 60, t: 20, r: 80, b: 40}, w: 900, h: 500, cw: 760, ch: 440,
  y: function(prezzo) { return 250 - (prezzo - 41000) * 0.5; },
  xDaTempo: function(d) {
    var t = (d instanceof Date) ? d.getTime() : Number(d);
    return 60 + ((t - Date.now() + 12000000) % 80000) / 100;
  },
  chartBg: '#000000', lineColor: '#ffffff', lineSecondary: '#888888'
});

const OPP = (id, nome, zona) => ({
  id: id, ombraId: id, nome: nome,nomeRegola: nome, regola: 'bos_pullback',
  perche: 'BOS confermato e ritest validato',
  zone: [{nome: zona, da: 41000, a: 41020, tipo: 'premio'}],
  entry: 41000, stop: 40975, tp: 41035, dir: 1, direzione: 1,
  tf: 'M5', sessione: 'Londra', rr: 3, confidenza: 'alta',
  formazione: 'BOS + pullback', asset: 'XAUUSD',
  t: Date.now(), barra: new Date().toISOString(),
  candela: {open: 41000, high: 41030, low: 40970, close: 41010},
  storico: {target: 62, stop: 26, laterale: 12}
});

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const G = ${G.toString()};
const OPP = ${OPP.toString()};
const DIS = () => JSON.parse(localStorage.getItem('fbl_disegni_persistenti') || '[]');
`;

test('1. refresh con dati diversi: i disegni vecchi restano sul grafico', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      fblOppGraficoAttivo = true;
      fblOppGraficoImposta([OPP('VECCHIO-A', 'Strategia A', 'Zona A')]);
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'), G());
      var prima = fblOppGraficoRender.filter(function(x){return x.tipo==='box';}).map(function(x){return x.nome;});
      // Refresh della sorgente con un segnale diverso: l'array corrente viene sostituito.
      fblOppGraficoImposta([OPP('NUOVO-B', 'Strategia B', 'Zona B')]);
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'), G());
      return {prima: prima,
        dopo: fblOppGraficoRender.filter(function(x){return x.tipo==='box';}).map(function(x){return x.nome;}),
        zone: fblOppGraficoRender.filter(function(x){return x.tipo==='zona';}).map(function(x){return x.nome;}),
        deposito: DIS().map(function(x){return x.dato.nome;}),
        ordini: window.__ordini.length};
    })()`);
    assert.ok(r.prima.includes('Strategia A'), 'prova di controllo: il primo disegno c’era');
    assert.ok(r.dopo.includes('Strategia A'), 'il disegno vecchio deve restare: ' + JSON.stringify(r.dopo));
    assert.ok(r.dopo.includes('Strategia B'), 'anche il disegno nuovo deve comparire: ' + JSON.stringify(r.dopo));
    assert.ok(r.zone.includes('Zona A') && r.zone.includes('Zona B'),
      'le zone dei due segnali devono essere entrambe a grafico: ' + JSON.stringify(r.zone));
    assert.ok(r.deposito.includes('Strategia A') && r.deposito.includes('Strategia B'),
      'entrambi i disegni vanno nella chiave dedicata: ' + JSON.stringify(r.deposito));
    assert.equal(r.ordini, 0, 'nessun ordine');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. simulazione di riavvio: i disegni tornano dopo il ricaricamento della pagina', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const prima = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      fblOppGraficoAttivo = true;
      fblOppGraficoImposta([OPP('SOPRAVVIVUTO', 'Strategia dopo riavvio', 'Zona dopo riavvio')]);
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'), G());
      var overlay = DIS().filter(function(x){return x.tipo==='overlay';});
      return {n: overlay.length, nome: overlay[0] && overlay[0].dato.nome};
    })()`);
    assert.equal(prima.n, 1, 'prova di controllo: il disegno era stato salvato');
    await pagina.reload({waitUntil: 'domcontentloaded'});
    await pagina.waitForTimeout(2500);
    const dopo = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var voci = fblDisegniPersistentiVoci('overlay').map(function(x){return x.nome;});
      PREPARA();
      fblOppGraficoAttivo = true;
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'), G());
      return {voci: voci,
        disegnati: fblOppGraficoRender.filter(function(x){return x.tipo==='box';}).map(function(x){return x.nome;}),
        zone: fblOppGraficoRender.filter(function(x){return x.tipo==='zona';}).map(function(x){return x.nome;}),
        ordini: window.__ordini.length};
    })()`);
    assert.ok(dopo.voci.includes('Strategia dopo riavvio'),
      'il deposito va ricaricato all avvio: ' + JSON.stringify(dopo.voci));
    assert.ok(dopo.disegnati.includes('Strategia dopo riavvio'),
      'il disegno deve tornare a grafico dopo il riavvio: ' + JSON.stringify(dopo.disegnati));
    assert.ok(dopo.zone.includes('Zona dopo riavvio'), 'anche la zona deve tornare: ' + JSON.stringify(dopo.zone));
    assert.equal(dopo.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. tetto di 300 voci: le piu vecchie si scartano, le nuove restano', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var voci = [];
      // Tempi assoluti DISTINTI: Date.now() nella stessa iterazione collide e il dedup
      // non potrebbe stabilire quale sia la voce piu' recente.
      for (var i = 0; i < 350; i++) {
        var o = OPP('CAP-' + i, 'n' + i, 'z' + i);
        o.t = 1700000000000 + (349 - i) * 1000;
        voci.push(o);
      }
      fblDisegniPersistentiAggiungi('overlay', voci);
      var salvato = DIS();
      return {n: salvato.length, memoria: fblDisegniPersistenti.length,
        prime: salvato.slice(0, 3).map(function(x){return x.dato.id;}),
        ultimo: salvato[salvato.length - 1].dato.id};
    })()`);
    assert.equal(r.n, 300, 'il tetto e 300 voci: ' + r.n);
    assert.equal(r.memoria, 300, 'anche in memoria il tetto va rispettato');
    assert.deepEqual(r.prime, ['CAP-0', 'CAP-1', 'CAP-2'], 'restano le piu recenti');
    assert.equal(r.ultimo, 'CAP-299', 'le piu vecchie vanno scartate: ' + r.ultimo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. la persistenza non invia POST e non tocca gli ordini', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      window.__post = [];
      var fetchVero = window.fetch;
      window.fetch = function(url, opzioni){
        if (opzioni && String(opzioni.method || '').toUpperCase() === 'POST')
          window.__post.push(String(url));
        return fetchVero.apply(this, arguments);
      };
      PREPARA();
      fblOppGraficoAttivo = true;
      fblOppGraficoImposta([OPP('NO-POST', 'Sola lettura', 'Zona sola lettura')]);
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'), G());
      fblOppGraficoImposta([OPP('NO-POST-2', 'Sola lettura 2', 'Zona 2')]);
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'), G());
      fblDisegniPersistentiRicarica();
      return {post: window.__post.slice(), ordini: window.__ordini.length,
        n: DIS().filter(function(x){return x.tipo==='overlay';}).length};
    })()`);
    assert.deepEqual(r.post, [], 'nessun POST da persistenza: ' + JSON.stringify(r.post));
    assert.equal(r.ordini, 0, 'nessun ordine');
    assert.equal(r.n, 2, 'prova di controllo: i disegni sono stati salvati');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. autosave bot: modificare un input del pannello salva senza premere Salva', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const prima = await pagina.evaluate(() => {
      var pannello = document.querySelector('[data-settings-panel="bot"]');
      var nav = document.querySelector('[data-settings-tab="bot"]');
      if (nav) nav.click();
      fblBotSettingsRender();
      var input = document.getElementById('fblBotRischioPct');
      var prima = JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni') || 'null');
      input.value = '2.75';
      input.dispatchEvent(new Event('input', {bubbles: true}));
      input.dispatchEvent(new Event('change', {bubbles: true}));
      return {pannello: !!pannello, valorePrima: prima && prima.generale ? prima.generale.rischioPct : null};
    });
    assert.equal(prima.pannello, true, 'il pannello reale ha data-settings-panel="bot"');
    // Il debounce fblBotAutosave e' di 400 ms: si legge DOPO che e' scattato.
    await pagina.waitForTimeout(700);
    const dopo = await pagina.evaluate(() => {
      const d = JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni') || 'null');
      return {rischio: d && d.generale ? d.generale.rischioPct : null, salvato: !!(d && d.salvato_at)};
    });
    assert.notEqual(prima.valorePrima, 2.75, 'prova di controllo: il valore cambiato non era gia salvato');
    assert.equal(dopo.rischio, 2.75, 'l autosave deve scrivere il valore modificato: ' + JSON.stringify(dopo));
    assert.equal(dopo.salvato, true, 'deve esserci il timestamp del salvataggio automatico');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
