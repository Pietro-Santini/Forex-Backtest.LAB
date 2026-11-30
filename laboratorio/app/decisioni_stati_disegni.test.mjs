// v2.2.143 — DECISIONI LIVE: stati significativi al posto di «dato non disponibile» e disegni
// direttamente sul grafico (zone, frecce, linee, trendline spike, Fibonacci gold zone).
// Il banco legge il DOM della tabella e il registro `fblOppGraficoRender` (cio' che l'overlay ha
// davvero disegnato), piu' le operazioni arrivate al contesto 2D del canvas. Nessun POST/ordine.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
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
  currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  document.getElementById('decimals').value = '2'; fblScadeDecimali();
  window.__chiamate = {fetch: [], ordini: [], canvas: []};
  window.fetch = function (u, op) {
    window.__chiamate.fetch.push({url: String(u), metodo: (op && op.method) || 'GET'});
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null},
      json: async () => ({detail: 'banco di prova'})});
  };
  placeRealMt5Order = async (...a) => { window.__chiamate.ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__chiamate.ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__chiamate.ordini.push(['kraken', a]); return {}; };
  const c = document.getElementById('chart').getContext('2d');
  if (!c.__opsOriginali) {
    c.__opsOriginali = {fillText: c.fillText, fillRect: c.fillRect, strokeRect: c.strokeRect,
      moveTo: c.moveTo, lineTo: c.lineTo};
    for (const k of Object.keys(c.__opsOriginali)) {
      c[k] = function () {
        window.__chiamate.canvas.push([k].concat(Array.prototype.slice.call(arguments).map(
          x => typeof x === 'number' ? Math.round(x) : String(x))));
        return c.__opsOriginali[k].apply(this, arguments);
      };
    }
  }
  window.__chiamate.canvas = [];
};

// Voce con dati veri ma volutamente incompleta: deve mostrare STATI, non una raffica di "n/d".
const VOCE = () => ({
  ombraId: 'STATI-1', id: 'STATI-1', timestamp_utc: '2026-11-29T23:50:23Z',
  asset: 'XAUUSD', nome_formazione: 'premium_discount', direzione: 1,
  entry: 41000, stop: 40975, tp: 41035, rr: 3,
  checklist: {passo_01: {esito: 'ok'}, passo_09: {esito: 'attenzione'}},
  motivazione: 'in attesa della conferma di Londra',
  zone: [{nome: 'Liquidity sweep', da: 41020, a: 41035, tipo: 'liquidita'}],
  candela: {open: 41000, high: 41030, low: 40970, close: 41010},
  barra: '2026-11-29T23:49:00Z', t: Date.now()
});

const APRI = (voci) => {
  PREPARA();
  fblOmbraScrivi(voci);
  document.getElementById('fblPannelloDecisioniBtn').click();
  document.getElementById('fblDecisioniDisegnaBtn').click();
  draw();
  return {righe: Array.from(document.querySelectorAll('#fblDecisioniCorpo tr')).map(tr =>
      Array.from(tr.querySelectorAll('td')).map(td => td.textContent.replace(/\s+/g, ' ').trim())),
    render: JSON.parse(JSON.stringify(fblOppGraficoRender || [])),
    canvas: window.__chiamate.canvas.slice(),
    chiamate: window.__chiamate, overlay: fblOppGraficoAttivo};
};

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const VOCE = ${VOCE.toString()};
const APRI = ${APRI.toString()};
`;

test('1. riga con campi mancanti: stati qualitativi e motivazione, non sequenza di «dato non disponibile»', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var v=VOCE(); delete v.asset; delete v.direzione; delete v.confidenza; delete v.rr;
      delete v.lotti_ipotetici; delete v.stato; delete v.esito;
      return APRI([v]);
    })()`);
    assert.equal(r.righe.length, 1);
    const celle = r.righe[0];
    const vocabolario = /non ancora validato|in osservazione|in costruzione|in attesa di conferma|segnale scartato|in corso|confermato|chiuso/i;
    for (const idx of [1, 2, 4, 12, 13])
      assert.match(celle[idx] || '', vocabolario, 'la colonna ' + idx + ' deve dare uno stato: ' + celle[idx]);
    for (const idx of [3, 14, 15]) assert.ok(celle[idx], "le colonne con dati reali devono dare un'informazione");
    const ndisp = celle.filter(x => /dato non disponibile/i.test(x)).length;
    assert.ok(ndisp <= 4, 'solo i numeri assenti possono dire «dato non disponibile»: ' + JSON.stringify(celle));
    assert.match(celle[13], /in attesa di conferma/, 'lo stato deve venire dalla checklist reale: ' + celle[13]);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. legenda degli stati in cima al pannello', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI([VOCE()]);
      var l=document.getElementById('fblDecisioniLegenda');
      return l?l.textContent.replace(/\\s+/g,' ').trim():null;
    })()`);
    for (const stato of ['non ancora validato', 'in osservazione', 'in costruzione',
      'in attesa di conferma', 'segnale scartato', 'in corso', 'confermato', 'chiuso'])
      assert.ok(r && r.indexOf(stato) >= 0, 'manca lo stato "' + stato + '" nella legenda: ' + r);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. dal pannello: rettangolo, freccia e linee entry/stop/target sul grafico', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} return APRI([VOCE()]); })()`);
    assert.equal(r.overlay, true, 'il pulsante del pannello deve accendere l overlay');
    const zone = r.render.filter(x => x.tipo === 'zona');
    assert.ok(zone.some(z => /liquidit/i.test(z.nome || '')), 'rettangolo di liquidità: ' + JSON.stringify(zone));
    assert.ok(r.render.some(x => x.tipo === 'freccia'), 'frecce di direzione');
    for (const nome of ['Entrata', 'Stop loss', 'Take profit'])
      assert.ok(r.render.some(x => x.tipo === 'linea' && x.nome === nome), 'linea ' + nome);
    assert.ok(r.canvas.some(x => x[0] === 'fillRect' && x[3] > 2 && x[4] > 2), 'rettangolo sul canvas');
    assert.deepEqual(r.chiamate.ordini, [], 'nessun ordine');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. trendline collegata alla spike dell ombra dichiarata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var v=VOCE(); v.spike={high:41030,low:40970}; return APRI([v]);
    })()`);
    const spike = r.render.filter(x => x.tipo === 'spike');
    assert.ok(spike.length >= 1, 'la trendline spike deve essere disegnata: ' + JSON.stringify(r.render.map(x=>x.tipo)));
    assert.ok(spike.some(x => x.lato === 'alto' && x.prezzo === 41030), 'prezzo vero della spike: ' + JSON.stringify(spike));
    assert.ok(r.canvas.some(x => x[0] === 'fillText' && /spike/.test(x[1] || '')), 'etichetta spike sul canvas');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. Fibonacci: 0,5 dichiarato gold zone e livelli calcolati dai prezzi reali', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var v=VOCE(); v.candela={open:41000,high:41030,low:40970,close:41010};
      return APRI([v]);
    })()`);
    const fib = r.render.filter(x => x.tipo === 'fib');
    assert.equal(fib.length, 1, 'un solo blocco Fibonacci per segnale');
    const f = fib[0];
    // swing high = max(tp 41035, entry 41000, high 41030) = 41035; low = min(stop 40975, low 40970) = 40970.
    assert.ok(Math.abs(f.gold - (41035 - (41035 - 40970) * 0.5)) < 1e-6,
      'gold zone a metà esatta del ritracciamento: ' + f.gold);
    assert.ok(Math.abs(f.wait - (41035 - (41035 - 40970) * 0.618)) < 1e-6,
      'livello wait calcolato dai dati: ' + f.wait);
    assert.ok(f.livelli.some(x => x.r === 0.5) && f.livelli.some(x => x.r === 0.618));
    const testi = r.canvas.filter(x => x[0] === 'fillText').map(x => x[1]).join(' | ');
    assert.match(testi, /gold zone = metà esatta del ritracciamento \(0,5\)/, 'etichetta gold sul canvas: ' + testi);
    assert.match(testi, /aspetta che ritraccia fino a/, 'etichetta wait sul canvas: ' + testi);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. nessun POST e nessun ordine dal pannello', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} var esito=APRI([VOCE()]);
      fblDecisioniRicarica(); document.getElementById('fblDecisioniDisegnaBtn').click();
      return {chiamate:esito.chiamate}; })()`);
    assert.equal(r.chiamate.ordini.length, 0);
    assert.equal(r.chiamate.fetch.filter(x => x.metodo !== 'GET').length, 0, 'nessun POST');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. refresh e tick ripetuti non accumulano disegni', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} APRI([VOCE()]);
      var n1=fblOppGraficoRender.length;
      draw(); fblDecisioniRicarica(); draw();
      fblDecisioniRicarica(); draw();
      return {n1:n1,n2:fblOppGraficoRender.length,
        righe:document.querySelectorAll('#fblDecisioniCorpo tr').length,
        ordini:window.__chiamate.ordini.length};
    })()`);
    assert.ok(r.n1 > 0, 'prova di controllo: i disegni ci sono');
    assert.equal(r.n2, r.n1, 'i disegni non si accumulano: ' + JSON.stringify(r));
    assert.equal(r.righe, 1, 'nessun doppione nella tabella');
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. con ?pipSlot=1 il pannello disegna senza duplicare e senza ordini', async () => {
  const {browser, pagina, errori} = await apriApp({query: '?pipSlot=1'});
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} var esito=APRI([VOCE()]);
      draw();
      return {n:fblOppGraficoRender.length, zone:esito.render.filter(function(x){return x.tipo==='zona';}).length,
        ordini:esito.chiamate.ordini.length};
    })()`);
    assert.ok(r.n > 0, 'la finestra duplicata deve disegnare');
    assert.equal(r.zone, 1, 'una zona reale, non duplicata');
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
