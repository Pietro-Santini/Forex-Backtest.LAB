// PULSANTE «Visualizza opportunità a grafico» — overlay in tempo reale sul grafico.
//
// Il proprietario vuole vedere, a grafico, le zone chiave evidenziate, i testi esplicativi,
// un'anteprima dell'andamento possibile, gli ostacoli sul percorso, le frecce spiegate e
// l'evoluzione a ogni disegno/tick. L'anteprima DEVE essere dichiarata simulazione: qui si
// controlla che non inventi probabilita' e che usi il percorso dichiarato nella candela
// (apertura -> minimo/massimo -> chiusura, stop che vince il pareggio).
//
// Il banco NON legge il sorgente: mette l'app nella situazione, clicca il pulsante, disegna e
// legge `fblOppGraficoRender` (cio' che l'overlay ha davvero disegnato) piu' il testo che arriva
// al contesto 2D del canvas. Conta anche le chiamate agli ordini: questo pulsante e' sola lettura.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Storico da 200 candele intorno a 41000, con due decimali: prezzi e etichette leggibili.
const GRAFICO = () => {
  const t0 = Date.now() - 200 * 60000;
  let p = 41000;
  const R = [];
  for (let i = 0; i < 200; i++) {
    const o = p, c = p + Math.sin(i / 7) * 30;
    R.push({date: new Date(t0 + i * 60000).toISOString(), open: o,
      high: Math.max(o, c) + 8, low: Math.min(o, c) - 8, close: c, volume: 10});
    p = c;
  }
  rows = R; baseRows = R; idx = R.length - 1; viewEnd = R.length;
  visibleCount = 200; currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  liveModeActive = false; liveReplayActive = false; mt5Connected = false;
  document.getElementById('decimals').value = '2';
  fblScadeDecimali();
  // Prova di controllo: nessun ordine puo' partire da questo pulsante.
  window.__ordini = [];
  placeRealMt5Order = async (...a) => { window.__ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__ordini.push(['kraken', a]); return {}; };
};

// Intercetta il testo CHE VA DAVVERO SUL CANVAS (non la funzione che lo scrive).
const CATTURA = () => {
  const c = document.getElementById('chart').getContext('2d');
  window.__testoCanvas = [];
  if (!c.__fillTextOriginale) c.__fillTextOriginale = c.fillText;
  c.fillText = function (t) {
    window.__testoCanvas.push(String(t));
    return c.__fillTextOriginale.apply(this, arguments);
  };
};

const OPP = () => ({
  id: 'OPP-CLAUDE-1', ombraId: 'OPP-CLAUDE-1',
  nome: 'Valid BOS Pullback', nomeRegola: 'Valid BOS Pullback', regola: 'bos_pullback',
  perche: 'BOS confermato e ritest validato sul rifiuto della candela',
  checklist: [{nome: 'BOS', esito: 'ok'}, {nome: 'Ritest', esito: 'ok'}, {nome: 'Volume', esito: 'fallito'}],
  zone: [
    {nome: 'Zona di premio', da: 41020, a: 41035, tipo: 'premio'},
    {nome: 'Zona di sconto', da: 40978, a: 40990, tipo: 'sconto'},
    {nome: 'Order block', da: 40988, a: 41000, tipo: 'orderblock'},
    {nome: 'FVG', da: 41000, a: 41012, tipo: 'fvg'},
    {nome: 'IFVG', da: 41012, a: 41018, tipo: 'ifvg'},
    {nome: 'POC', da: 41005, a: 41007, tipo: 'poc'},
    {nome: 'VAH', da: 41015, a: 41016, tipo: 'vah'},
    {nome: 'VAL', da: 40995, a: 40996, tipo: 'val'},
    {nome: 'Massimo di sessione', da: 41030, a: 41031, tipo: 'sessione'},
    {nome: 'Minimo di sessione', da: 40971, a: 40972, tipo: 'sessione'},
    {nome: 'Massimo del giorno precedente', da: 41026, a: 41027, tipo: 'giorno'},
    {nome: 'Minimo del giorno precedente', da: 40982, a: 40983, tipo: 'giorno'}
  ],
  entry: 41000, stop: 40975, tp: 41035, dir: 1, direzione: 1,
  tf: 'M5', sessione: 'Londra', rr: 3, confidenza: 'alta',
  formazione: 'BOS + pullback su order block', asset: 'XAUUSD', canale: 'ombra',
  t: Date.now(),
  candela: {open: 41000, high: 41030, low: 40970, close: 41010},
  storico: {target: 62, stop: 26, laterale: 12},
  ostacoli: ['VAH 41015', 'POC 41005', 'Sessione New York']
});

// Prepara, imposta le opportunita', clicca il pulsante e disegna: restituisce cio' che l'overlay
// ha registrato e cio' che e' finito sul canvas.
const AZZIONE = (opportunita, clicca = true, disegna = true) => {
  (GRAFICO)(); (CATTURA)();
  window.__testoCanvas = [];
  fblOppGraficoImposta(opportunita);
  const btn = document.getElementById('fblOppGraficoBtn');
  if (clicca && btn) btn.click();
  // Il click gia' disegna: chi vuole leggere l'esito del PRIMO disegno passa disegna=false.
  if (disegna) draw();
  return {
    attivo: fblOppGraficoAttivo,
    pulsanteAttivo: btn ? btn.classList.contains('active') : null,
    testoPulsante: btn ? btn.textContent.replace(/\s+/g, ' ').trim() : null,
    render: JSON.parse(JSON.stringify(fblOppGraficoRender || [])),
    testoCanvas: window.__testoCanvas.slice(),
    stato: (document.getElementById('status') || {}).textContent || '',
    ordini: window.__ordini.length,
    n: (typeof fblOppGrafico !== 'undefined' && fblOppGrafico) ? fblOppGrafico.length : -1
  };
};

// Le funzioni sopra girano DENTRO la pagina: le dichiaro tutte in un unico blocco di codice da
// infilare in pagina.evaluate, altrimenti AZZIONE non trova GRAFICO/CATTURA (lo scope di Node
// non attraversa il confine del browser).
const SORGENTE = `
const GRAFICO = ${GRAFICO.toString()};
const CATTURA = ${CATTURA.toString()};
const OPP = ${OPP.toString()};
const AZZIONE = ${AZZIONE.toString()};
`;

test('1. il pulsante esiste, dice «Visualizza opportunità a grafico» ed è spento di default', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      GRAFICO();
      const btn = document.getElementById('fblOppGraficoBtn');
      draw();
      return {testo: btn ? btn.textContent.replace(/\\s+/g, ' ').trim() : null,
        attivo: typeof fblOppGraficoAttivo === 'undefined' ? null : fblOppGraficoAttivo,
        classe: btn ? btn.classList.contains('active') : null,
        render: (fblOppGraficoRender || []).length};
    })()`);
    assert.ok(r.testo, 'il pulsante deve essere nel DOM (vicino agli altri comandi del grafico)');
    assert.match(r.testo, /Visualizza opportunità a grafico/i, 'testo del pulsante: ' + r.testo);
    assert.equal(r.attivo, false, 'di default l overlay deve essere SPENTO');
    assert.equal(r.classe, false, 'di default il pulsante non deve avere la classe active');
    assert.equal(r.render, 0, 'a overlay spento non si disegna niente');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. con l elenco vuoto avvisa in italiano, non disegna e non apre nulla', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} return AZZIONE([]); })()`);
    assert.equal(r.attivo, false, 'senza opportunita il pulsante non si accende');
    const disegnati = r.render.filter(x => x.tipo !== 'avviso');
    assert.equal(disegnati.length, 0, 'senza opportunita non si disegna niente: ' + JSON.stringify(r.render));
    const insieme = r.stato + ' ' + JSON.stringify(r.render);
    assert.match(insieme, /Nessuna opportunità disponibile/, 'deve comparire l avviso italiano: ' + insieme);
    assert.equal(r.ordini, 0, 'nessun ordine puo essere inviato');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. zone, linee etichettate, frecce spiegate e box compaiono con i valori attesi', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} return AZZIONE([OPP()]); })()`);
    assert.equal(r.attivo, true, 'il click deve accendere l overlay');
    assert.equal(r.pulsanteAttivo, true, 'il pulsante deve risultare attivo');
    assert.equal(r.ordini, 0, 'nessun ordine inviato');

    const zone = r.render.filter(x => x.tipo === 'zona').map(x => x.nome);
    for (const nome of ['Zona di premio', 'Zona di sconto', 'Order block', 'FVG', 'IFVG',
      'POC', 'VAH', 'VAL', 'Massimo di sessione', 'Minimo di sessione',
      'Massimo del giorno precedente', 'Minimo del giorno precedente']) {
      assert.ok(zone.includes(nome), 'manca la zona "' + nome + '": ' + JSON.stringify(zone));
    }

    const linee = r.render.filter(x => x.tipo === 'linea');
    for (const [nome, prezzo] of [['Entrata', 41000], ['Stop loss', 40975], ['Take profit', 41035]]) {
      const l = linee.find(x => x.nome === nome && Math.abs(Number(x.prezzo) - prezzo) < 1e-6);
      assert.ok(l, 'manca la linea ' + nome + ' a ' + prezzo + ': ' + JSON.stringify(linee));
      assert.ok(l.testo.includes(prezzo.toFixed(2)), 'l etichetta della linea deve dire il prezzo: ' + l.testo);
    }

    const frecce = r.render.filter(x => x.tipo === 'freccia');
    assert.ok(frecce.length >= 2, 'devono esserci la freccia all ingresso e quella verso il target');
    const did = frecce.map(f => f.didascalia).join(' || ');
    for (const t of ['BOS + pullback su order block', 'M5', 'Londra', 'RR', '3', 'alta']) {
      assert.ok(did.includes(t), 'nella didascalia della freccia manca "' + t + '": ' + did);
    }
    assert.ok(frecce.some(f => f.direzione === 'su'), 'un opportunita BUY deve avere la freccia verso l alto');

    const box = r.render.find(x => x.tipo === 'box');
    assert.ok(box, 'deve esserci il box di testo accanto al grafico');
    const righe = box.righe.join('\n');
    for (const t of ['Valid BOS Pullback', 'BOS confermato', 'checklist parziale: 3 controlli',
      '2 superati', '1 falliti', '0 attenzione', 'VAH 41015', 'POC 41005', 'Sessione New York',
      'SIMULAZIONE']) {
      assert.ok(righe.includes(t), 'nel box manca "' + t + '": ' + righe);
    }
    // Il numero di punti va letto nei dati, non scritto a mano: con 3 controlli dire 22 e' falso.
    assert.ok(!/\b22\b/.test(righe), 'con 3 controlli il box non deve dire "22 punti": ' + righe);
    const canvas = r.testoCanvas.join('\n');
    // Il proprietario non vuole il riquadro di testo sul grafico: solo il pannello popup.
    assert.ok(!canvas.includes('checklist non disponibile'),
      'il box con la checklist non deve essere disegnato sul canvas: ' + canvas);
    assert.ok(!canvas.includes('Ostacoli futuri'),
      'il box con gli ostacoli non deve essere disegnato sul canvas: ' + canvas);
    assert.ok(r.render.some(x => x.tipo === 'box'),
      'il record del box resta nei dati, ma non viene disegnato');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. la preview usa il percorso dichiarato nella candela e dice stop vince il pareggio', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} return AZZIONE([OPP()]); })()`);
    const righe = r.render.find(x => x.tipo === 'box').righe.join('\n');
    assert.match(righe, /SIMULAZIONE non è una previsione/i, 'la simulazione va dichiarata: ' + righe);
    const percorso = righe.split('\n').find(l => /Percorso/i.test(l)) || '';
    for (const t of ['41000', '40970', '41030', '41010']) {
      assert.ok(percorso.includes(t), 'il percorso deve usare OHLC reali della candela (' + t + '): ' + percorso);
    }
    assert.match(percorso, /apertura/i); assert.match(percorso, /minimo/i);
    assert.match(percorso, /massimo/i); assert.match(percorso, /chiusura/i);
    assert.match(percorso, /stop vince il pareggio/i);
    assert.match(righe, /Se tocca target: 62%/);
    assert.match(righe, /Se tocca stop: 26%/);
    assert.match(righe, /Se resta laterale: 12%/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. senza dati storici le percentuali sono «dato non disponibile», non inventate', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var o=OPP(); delete o.storico; return AZZIONE([o]); })()`);
    const righe = r.render.find(x => x.tipo === 'box').righe.join('\n');
    const perc = righe.split('\n').filter(l => /^Se (tocca|resta)/.test(l));
    assert.equal(perc.length, 3, 'devono esserci i tre scenari: ' + righe);
    for (const l of perc) {
      assert.match(l, /dato non disponibile/, 'nessuna probabilita inventata: ' + l);
      assert.ok(!/\d+%/.test(l), 'nessuna percentuale senza dati storici: ' + l);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. spegnendo il pulsante l overlay sparisce e non lascia oggetti', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var acceso=AZZIONE([OPP()]);
      document.getElementById('fblOppGraficoBtn').click();
      draw();
      return {acceso:acceso.render.length, attivo:fblOppGraficoAttivo,
              classe:document.getElementById('fblOppGraficoBtn').classList.contains('active'),
              spento:(fblOppGraficoRender||[]).length, ordini:window.__ordini.length}; })()`);
    assert.ok(r.acceso > 0, 'prova di controllo: con il pulsante acceso l overlay disegna');
    assert.equal(r.attivo, false, 'il secondo click deve spegnere');
    assert.equal(r.classe, false, 'il pulsante deve tornare spento');
    assert.equal(r.spento, 0, 'a overlay spento il registro del disegno deve essere vuoto');
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. le opportunità vecchie restano disegnate, ma non si aggiornano più', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var o=OPP(); o.t=Date.now()-301000; return AZZIONE([o], true, false); })()`);
    const tipi = r.render.map(x => x.tipo);
    // Cambio di comportamento voluto (1 dicembre 2026): la vecchiaia NON cancella un disegno.
    for (const t of ['zona', 'linea', 'freccia', 'box']) {
      assert.ok(tipi.includes(t), 'il disegno vecchio deve restare sul grafico: ' + t + ' ' + JSON.stringify(tipi));
    }
    const fine = r.render.find(x => x.tipo === 'fine');
    assert.ok(fine, 'deve comparire la fine opportunita: ' + JSON.stringify(tipi));
    assert.match(fine.testo, /fine opportunità/i);
    assert.ok(tipi.includes('fermo'), 'va dichiarato che l aggiornamento e sospeso: ' + JSON.stringify(tipi));
    assert.ok(!tipi.includes('prezzo'), 'il prezzo corrente NON va piu aggiornato: ' + JSON.stringify(tipi));
    assert.ok(r.n >= 1, 'la voce vecchia non va scartata dall array: ' + r.n);
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. a ogni disegno l overlay si aggiorna senza accumulare e non rompe la finestra PIP', async () => {
  const {browser, pagina, errori} = await apriApp({query: '?pipSlot=1'});
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var primo=AZZIONE([OPP()]);
      var n1=primo.render.length;
      draw(); var n2=fblOppGraficoRender.length;
      draw(); var n3=fblOppGraficoRender.length;
      return {n1:n1,n2:n2,n3:n3, ordini:window.__ordini.length,
              prezzo:fblOppGraficoRender.some(x=>x.tipo==='prezzo')}; })()`);
    assert.ok(r.n1 > 0, 'prova di controllo: nella finestra duplicata l overlay disegna');
    assert.equal(r.n2, r.n1, 'il secondo disegno non deve accumulare oggetti');
    assert.equal(r.n3, r.n1, 'il terzo disegno non deve accumulare oggetti');
    assert.equal(r.ordini, 0, 'la duplicata non invia ordini');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('9. senza stop o target validi non si simula l esito e non si mostrano percentuali', async () => {
  // Il banco precedente toglieva solo lo storico, quindi passava anche con la guardia mancante:
  // qui si tolgono i LIVELLI, lasciando lo storico pieno. Se il codice confronta comunque il
  // prezzo con uno stop mancante (null -> 0) inventa un esito e stampa percentuali finte.
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      function senza(campi){ var o=OPP(); campi.forEach(function(k){ delete o[k]; });
        // Ogni caso deve partire con il pulsante SPENTO, come una pagina appena aperta.
        fblOppGraficoAttivo=false; fblOppGraficoRender=[];
        var esito=AZZIONE([o]);
        var box=esito.render.find(function(x){return x.tipo==='box';});
        return {tipi:esito.render.map(function(x){return x.tipo;}), attivo:esito.attivo,
                righe:box?box.righe.join('\\n'):null}; }
      return [senza(['stop']), senza(['tp']), senza(['stop','tp'])]; })()`);
    assert.equal(r.length, 3, 'devono esserci i tre casi: senza stop, senza target, senza entrambi');
    for (const item of r) {
      const righe = item.righe;
      assert.ok(righe, 'il box deve esserci anche senza livelli: ' + JSON.stringify(item));
      assert.match(righe, /Esito della simulazione: dato non disponibile/,
        'senza livelli validi l esito non si inventa: ' + righe);
      assert.ok(!/^Esito della simulazione: (stop|target)$/m.test(righe),
        'non deve dire che e' + ' stato toccato stop o target: ' + righe);
      const perc = righe.split('\n').filter(l => /^Se (tocca|resta)/.test(l));
      assert.equal(perc.length, 3, 'devono restare i tre scenari: ' + righe);
      for (const l of perc) {
        assert.match(l, /dato non disponibile/, 'nessuna percentuale senza livelli: ' + l);
        assert.ok(!/\d+%/.test(l), 'nessun numero percentuale: ' + l);
      }
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
