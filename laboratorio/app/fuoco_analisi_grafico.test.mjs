// FUOCO DELL'ANALISI SUL GRAFICO (richiesta del proprietario, 1 dicembre 2026).
//
// «guardare quanti testi e disegni tutti uno sopra l'altro non si capisce nulla... scorrendo le
// varie analisi ci mostra a grafico soltanto l'analisi che abbiamo selezionato... le altre ce le
// nasconde e saranno visualizzate soltanto in ordine una alla volta» e «ovviamente le altre
// rimangono attive in background assolutamente».
//
// Il banco misura il COMPORTAMENTO: accende l'overlay, conta le analisi del pannello, scorre con
// le frecce e legge cio' che l'app HA DISEGNATO (fblOppGraficoRender) e cio' che resta ATTIVO nel
// deposito (fblDisegniPersistenti). Nessun ordine, nessuna rete.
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

// Un'opportunita' semplice:serve per accendere l'overlay (senza dati il pulsante resta spento,
// comportamento gia' misurato da opportunita_grafico_overlay.test.mjs).
const OPP_SEMPLICE = () => ({
  id: 'FUOCO-1', ombraId: 'FUOCO-1', nome: 'Sweep + Cambio di struttura',
  nomeRegola: 'Sweep + Cambio di struttura',
  perche: 'sweep dei massimi uguali seguito da displacement e ritest', motivoValidazione: 'sweep e ritest',
  ict: ['equal highs-lows', 'MSS'],
  zone: [{nome: 'Liquidity sweep / equal highs', da: 41020, a: 41035, tipo: 'liquidita', colore: '#3ea6ff'}],
  entry: 41000, stop: 40975, tp: 41035, dir: 1, direzione: 1,
  tf: 'M5', sessione: 'Londra', rr: 3, confidenza: 'alta', formazione: 'Sweep + Cambio di struttura',
  t: Date.now(), barra: new Date().toISOString(),
  candela: {open: 41000, high: 41030, low: 40970, close: 41010}
});

// Accende l'overlay come fa il proprietario: un click dal pulsante (a overlay spento).
const APRI = () => {
  if (typeof fblOppGraficoImposta === 'function') fblOppGraficoImposta([OPP_SEMPLICE()]);
  const btn = document.getElementById('fblOppGraficoBtn');
  if (btn && !fblOppGraficoAttivo) btn.click();
};

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const OPP_SEMPLICE = ${OPP_SEMPLICE.toString()};
const APRI = ${APRI.toString()};
`;

const analistiDisegnati = (pagina_) => pagina_.evaluate(
  `(()=>fblOppGraficoRender.filter(function(x){return x.tipo==='analista';}).map(function(x){
     return [x.famiglia,x.etichetta].join(' ');}))()`);

test('scorrendo le analisi il grafico mostra solo quella selezionata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(); APRI(); draw();
      var nAnalisi=fblOppInfoVoci.length;
      var voce0=fblOppInfoVoci[0]||null;
      document.getElementById('fblOppInfoSuccBtn').click();
      var voce1=fblOppInfoVoci[fblOppInfoIndice]||null;
      draw();
      var disegnati=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';})
        .map(function(x){return [x.famiglia,x.etichetta,x.daA,x.prezzoA,x.prezzoB].join('|');});
      return {nAnalisi:nAnalisi, voce0:voce0?voce0.sorgenteId:null, voce1:voce1?voce1.sorgenteId:null,
        titoli:[voce0?voce0.titolo:null, voce1?voce1.titolo:null],
        disegnati:disegnati.slice(), fooco:fblDisegniFoco, ordini:window.__ordini.length};
    })()`);
    assert.ok(r.nAnalisi >= 2, 'servono almeno due analisi per misurare la selezione: ' + r.nAnalisi);
    assert.ok(r.voce1, 'la voce scelta deve avere la sua identita'); 
    assert.equal(r.fooco, r.voce1, 'il fuoco segue la voce scelta nel pannello');
    assert.ok(r.disegnati.length >= 1, 'qualcosa si deve disegnare: ' + JSON.stringify(r.disegnati));
    for (const d of r.disegnati)
      assert.equal(d, r.fooco, 'a grafico solo l analisi selezionata: ' + d + ' / ' + r.fooco);
    assert.ok(r.disegnati.length < r.nAnalisi,
      'non si disegnano tutte le analisi insieme: ' + r.disegnati.length + ' su ' + r.nAnalisi);
    assert.equal(r.ordini, 0, 'nessun ordine dal pannello');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('chiudendo il pannello tornano tutte le analisi (il fuoco era solo una vista)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(); APRI(); draw();
      var tutte=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';}).length;
      document.getElementById('fblOppInfoSuccBtn').click();
      draw();
      var selezionato=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';}).length;
      document.getElementById('fblOppInfoNascondiBtn').click();
      draw();
      var dopoChiusura=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';}).length;
      return {tutte:tutte, selezionato:selezionato, dopoChiusura:dopoChiusura,
        fooco:fblDisegniFoco, ordini:window.__ordini.length};
    })()`);
    assert.ok(r.tutte >= 2, 'con tutte le analisi visibili se ne disegnano diverse: ' + r.tutte);
    assert.equal(r.selezionato, 1, 'col fuoco attivo si disegna solo la voce scelta: ' + r.selezionato);
    assert.ok(r.dopoChiusura >= r.tutte, 'chiudendo il pannello tornano tutte: ' + r.dopoChiusura);
    assert.equal(r.fooco, null, 'nessun fuoco a pannello chiuso');
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('le altre analisi restano attive in background (nessuno spegnimento)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(); APRI(); draw();
      var inDepositoPrima=fblDisegniPersistentiVoci('analista').length;
      document.getElementById('fblOppInfoSuccBtn').click();
      draw();
      var inDepositoDopo=fblDisegniPersistentiVoci('analista').length;
      var analista=(typeof fblAnalistaUltimo!=='undefined'&&fblAnalistaUltimo&&fblAnalistaUltimo.oggetti)
        ?fblAnalistaUltimo.oggetti.length:0;
      return {prima:inDepositoPrima, dopo:inDepositoDopo, analista:analista,
        ordini:window.__ordini.length, master:(typeof fblBotDati==='function')?fblBotDati().master:null};
    })()`);
    assert.ok(r.prima > 0, 'le analisi stanno nel deposito: ' + r.prima);
    assert.equal(r.dopo, r.prima, 'il fuoco non cancella nulla dal deposito');
    assert.ok(r.analista >= r.prima, 'l analista continua a calcolare tutte le analisi: ' + r.analista);
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('nessun ordine e nessun POST quando si scorre il pannello', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      window.__post = [];
      var fetchVero = window.fetch;
      window.fetch = function (url, opzioni) {
        if (opzioni && String(opzioni.method || '').toUpperCase() === 'POST') window.__post.push(String(url));
        return fetchVero.apply(this, arguments);
      };
      PREPARA(); APRI(); draw();
      for (var i = 0; i < 5; i++) { draw(); document.getElementById('fblOppInfoSuccBtn').click(); }
      return {post: window.__post.slice(), ordini: window.__ordini.length};
    })()`);
    assert.deepEqual(r.post, [], 'nessun POST dallo scorrimento: ' + JSON.stringify(r.post));
    assert.equal(r.ordini, 0, 'nessun ordine');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});