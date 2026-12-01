// v2.2.144 — PANNELLO IN TEMPO REALE: nota condivisibile via export, disegno automatico
// all'apertura delle Decisioni live, finestra a comparsa trascinabile/ridimensionabile e numeri
// derivati dai dati presenti. Il banco misura il COMPORTAMENTO (DOM, localStorage, canvas, fetch),
// non cerca stringhe nel sorgente.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const VOCE = () => ({
  id: 'LIVE-NUM-1', ombraId: 'LIVE-NUM-1', timestamp_utc: '2026-11-30T08:00:00Z',
  asset: 'XAUUSD', timeframe: 'M5', nome_formazione: 'premium_discount', direzione: 1,
  entry: 41000, stop: 40975, tp: 41035,
  checklist: {passo_01: {esito: 'ok'}},
  zone: [{nome: 'Liquidity sweep', da: 41020, a: 41035, tipo: 'liquidita'}],
  candela: {open: 41000, high: 41030, low: 40970, close: 41010},
  barra: '2026-11-30T07:59:00Z', t: Date.now()
});

const PREPARA = () => {
  const t0 = Date.now() - 200 * 60000;
  const R = [];
  for (let i = 0; i < 200; i++) {
    const o = 41000 + Math.sin(i / 7) * 20;
    R.push({date: new Date(t0 + i * 60000).toISOString(), open: o,
      high: o + 8, low: o - 8, close: o + 1, volume: 10});
  }
  rows = R; baseRows = R; idx = R.length - 1; viewEnd = R.length;
  currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  document.getElementById('decimals').value = '2'; fblScadeDecimali();
  liveModeActive = false; liveReplayActive = false; mt5Connected = false;
  window.__chiamate = {fetch: [], ordini: [], download: []};
  window.fetch = function (u, op) {
    window.__chiamate.fetch.push({url: String(u), metodo: (op && op.method) || 'GET',
      cache: op ? op.cache : null});
    const url = String(u);
    if (url.indexOf('/account') >= 0) return Promise.resolve({ok: true, status: 200,
      headers: {get: () => null}, json: async () => ({ok: true, balance: 10000, equity: 10000})});
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null},
      json: async () => ({detail: 'banco di prova'})});
  };
  fetchMt5Positions = () => {};
  placeRealMt5Order = async (...a) => { window.__chiamate.ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__chiamate.ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__chiamate.ordini.push(['kraken', a]); return {}; };
  const reale = URL.createObjectURL;
  URL.createObjectURL = function (blob) {
    window.__ultimoBlob = blob;
    return 'blob:finto';
  };
  HTMLAnchorElement.prototype.click = function () {
    window.__chiamate.download.push({nome: this.download, href: this.href});
  };
  ['fbl_confronto_note', 'fbl_confronto_finestra', 'fbl_decisioni_disegna_apertura'].forEach(k => {
    try { localStorage.removeItem(k); } catch (e) {}
  });
  fblOmbraScrivi([VOCE()]);
  if (typeof fblConfrontoGeo !== 'undefined') {
    fblConfrontoGeo = {visibile: false, left: 14, top: 14, width: 820, height: 420};
  }
  if (typeof fblDecisioniDisegnaApertura !== 'undefined') fblDecisioniDisegnaApertura = true;
};

const SORGENTE = `
const VOCE = ${VOCE.toString()};
const PREPARA = ${PREPARA.toString()};
`;

test('1. nota salvata con timestamp e autore, riletta a ogni apertura', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var ta=document.getElementById('fblConfrontoNota');
      ta.value='Livello 41000 da rivalutare dopo New York';
      document.getElementById('fblConfrontoSalvaBtn').click();
      var salvato=JSON.parse(localStorage.getItem('fbl_confronto_note')||'{}');
      ta.value='';
      fblConfrontoRender();
      return {salvato:salvato, riletto:ta.value};
    })()`);
    const chiavi = Object.keys(r.salvato);
    assert.equal(chiavi.length, 1, 'una nota per opportunità: ' + JSON.stringify(r.salvato));
    const nota = r.salvato[chiavi[0]];
    assert.match(nota.testo || (typeof nota === 'string' ? nota : ''), /41000/);
    assert.ok(nota.at || nota.timestamp, 'timestamp della nota: ' + JSON.stringify(nota));
    assert.ok(nota.autore, 'autore della nota: ' + JSON.stringify(nota));
    assert.match(r.riletto, /41000/, 'la nota va riletta a ogni apertura: ' + r.riletto);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. il pannello dichiara salvataggio locale e condivisione tramite export separato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var p=document.getElementById('fblConfrontoPanel');
      return p?p.textContent.replace(/\\s+/g,' ').trim():null;
    })()`);
    assert.match(r || '', /salvat|browser/i, 'la nota è salvata nel browser: ' + r);
    assert.match(r || '', /export/i, 'condivisione tramite export separato: ' + r);
    assert.ok(!/\/live\/|http/.test(r || ''), 'nessun endpoint inventato nel pannello: ' + r);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. Esporta osservazioni scarica un .md senza rete', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var ta=document.getElementById('fblConfrontoNota');
      ta.value='Osservazione da passare agli altri agenti';
      document.getElementById('fblConfrontoSalvaBtn').click();
      document.getElementById('fblConfrontoEsportaBtn').click();
      await new Promise(function(ok){setTimeout(ok,40);});
      var testo=window.__ultimoBlob?await window.__ultimoBlob.text():'';
      return {download:window.__chiamate.download, testo:testo,
        fetch:window.__chiamate.fetch.filter(function(c){return !/account/.test(c.url);})};
    })()`);
    assert.equal(r.download.length, 1, 'un solo download: ' + JSON.stringify(r.download));
    assert.match(r.download[0].nome, /\.md$/, 'file markdown: ' + r.download[0].nome);
    assert.match(r.testo, /Osservazione da passare agli altri agenti/);
    assert.equal(r.fetch.length, 0, 'nessuna richiesta di rete per l export');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. apertura Decisioni live: disegno automatico senza premere nulla', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var btn=document.getElementById('fblPannelloDecisioniBtn');
      btn.click();
      return {attivo:fblOppGraficoAttivo,
        tipi:fblOppGraficoRender.map(function(x){return x.tipo;}),
        confronto:getComputedStyle(document.getElementById('fblConfrontoPanel')).display};
    })()`);
    assert.equal(r.attivo, true, 'l app disegna da sola all apertura');
    assert.ok(r.tipi.includes('zona') && r.tipi.includes('freccia') && r.tipi.includes('linea'),
      'rettangoli, frecce e linee disegnati automaticamente: ' + JSON.stringify(r.tipi));
    assert.equal(r.confronto, 'none', 'il confronto NON si apre con Decisioni live: lo apre solo «Visualizza opportunità a grafico»');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. checkbox «Disegna all apertura» default ON, persistita e rispettata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var chk=document.getElementById('fblDecisioniDisegnaAperturaChk');
      var difetto=chk?chk.checked:null;
      if(chk){ chk.checked=false; chk.dispatchEvent(new Event('change',{bubbles:true})); }
      var salvato=JSON.parse(localStorage.getItem('fbl_decisioni_disegna_apertura')||'null');
      document.getElementById('fblPannelloDecisioniBtn').click();
      var spento=fblOppGraficoAttivo;
      if(chk){ chk.checked=true; chk.dispatchEvent(new Event('change',{bubbles:true})); }
      document.getElementById('fblPannelloDecisioniBtn').click();   // chiude
      document.getElementById('fblPannelloDecisioniBtn').click();   // riapre
      return {difetto:difetto,salvato:salvato,spento:spento,acceso:fblOppGraficoAttivo};
    })()`);
    assert.equal(r.difetto, true, 'default ON');
    assert.equal(r.salvato, false, 'scelta salvata nella chiave dedicata');
    assert.equal(r.spento, false, 'se spenta non disegna all apertura');
    assert.equal(r.acceso, true, 'se accesa disegna');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. pannello a comparsa/scomparsa, nascosto di default', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var p=document.getElementById('fblConfrontoPanel');
      var iniziale=getComputedStyle(p).display;
      document.getElementById('fblOppGraficoBtn').click();
      var aperto=getComputedStyle(p).display;
      document.getElementById('fblConfrontoNascondiBtn').click();
      var chiuso=getComputedStyle(p).display;
      return {iniziale:iniziale,aperto:aperto,chiuso:chiuso,overlay:fblOppGraficoAttivo};
    })()`);
    assert.equal(r.iniziale, 'none', 'default nascosto: non copre il grafico');
    assert.notEqual(r.aperto, 'none', 'si apre dal pulsante');
    assert.equal(r.chiuso, 'none', 'il pulsante nasconde');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. trascinamento dalla barra del titolo con posizione persistita', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblOppGraficoBtn').click();
      var p=document.getElementById('fblConfrontoPanel'), t=document.getElementById('fblConfrontoTitolo');
      t.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,clientX:100,clientY:100,pointerId:1}));
      window.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,clientX:180,clientY:150,pointerId:1}));
      window.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,clientX:180,clientY:150,pointerId:1}));
      var geo=JSON.parse(localStorage.getItem('fbl_confronto_finestra')||'{}');
      return {left:p.style.left,top:p.style.top,geo:geo};
    })()`);
    assert.match(r.left, /9[0-9]px/, 'il pannello si e spostato: ' + r.left);
    assert.match(r.top, /6[0-9]px/, 'il pannello si e spostato: ' + r.top);
    assert.ok(r.geo.left > 14 && r.geo.top > 14, 'posizione salvata: ' + JSON.stringify(r.geo));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. ridimensionamento dall estensione in basso a destra, dimensioni persistite', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblOppGraficoBtn').click();
      var p=document.getElementById('fblConfrontoPanel'), h=document.getElementById('fblConfrontoResize');
      h.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,clientX:800,clientY:500,pointerId:2}));
      window.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,clientX:900,clientY:600,pointerId:2}));
      window.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,clientX:900,clientY:600,pointerId:2}));
      var geo=JSON.parse(localStorage.getItem('fbl_confronto_finestra')||'{}');
      return {width:p.style.width,height:p.style.height,geo:geo};
    })()`);
    assert.match(r.width, /9[0-9][0-9]px/, 'larghezza cambiata: ' + r.width);
    assert.match(r.height, /5[0-9][0-9]px/, 'altezza cambiata: ' + r.height);
    assert.ok(r.geo.width > 820 && r.geo.height > 420, 'dimensioni salvate: ' + JSON.stringify(r.geo));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('9. RR nominale calcolato da entry/stop/target reali', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblPannelloDecisioniBtn').click();
      var celle=Array.from(document.querySelectorAll('#fblDecisioniCorpo tr td')).map(function(td){return td.textContent;});
      var th=Array.from(document.querySelectorAll('#fblDecisioniTabella thead th'));
      var rr=celle[th.findIndex(function(x){return /RR nominale/i.test(x.textContent);})];
      return {rr:rr, celle:celle};
    })()`);
    assert.match(r.rr, /1,40/, 'RR = 35 / 25 = 1,40: ' + r.rr);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('10. RR dopo costi calcolato con 1 pip/lato e 1,50 EUR/lotto, formula dichiarata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblPannelloDecisioniBtn').click();
      var celle=Array.from(document.querySelectorAll('#fblDecisioniCorpo tr td')).map(function(td){return td.textContent;});
      var th=Array.from(document.querySelectorAll('#fblDecisioniTabella thead th'));
      var i=th.findIndex(function(x){return /RR dopo costi/i.test(x.textContent);});
      return {valore:celle[i], title:th[i]?th[i].title:null};
    })()`);
    assert.doesNotMatch(r.valore || '', /dato non disponibile/, 'deve essere calcolato: ' + r.valore);
    assert.ok(parseFloat(String(r.valore).replace(',', '.')) < 1.40, 'i costi riducono il RR: ' + r.valore);
    assert.match(r.title || '', /pip|1,50|formula/i, 'formula dichiarata nel tooltip: ' + r.title);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('11. rischio EUR e lotti derivati dal saldo demo e dal contratto', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblPannelloDecisioniBtn').click();
      await new Promise(function(ok){setTimeout(ok,40);});
      var celle=Array.from(document.querySelectorAll('#fblDecisioniCorpo tr td')).map(function(td){return td.textContent;});
      var th=Array.from(document.querySelectorAll('#fblDecisioniTabella thead th'));
      var idxR=th.findIndex(function(x){return /Rischio EUR/i.test(x.textContent);});
      var idxL=th.findIndex(function(x){return /Lotti/i.test(x.textContent);});
      return {rischio:celle[idxR], lotti:celle[idxL], title:th[idxL]?th[idxL].title:null};
    })()`);
    assert.doesNotMatch(r.rischio || '', /dato non disponibile/, 'rischio calcolato: ' + r.rischio);
    assert.doesNotMatch(r.lotti || '', /dato non disponibile/, 'lotti calcolati: ' + r.lotti);
    assert.ok(parseFloat(String(r.lotti).replace(',', '.')) > 0, 'lotti positivi: ' + r.lotti);
    assert.match(r.title || '', /0,50|equity|contratto|formula/i, 'formula dichiarata: ' + r.title);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('12. dati mancanti: «da calcolare: motivo preciso», non generico dato non disponibile', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var v=VOCE(); delete v.stop; delete v.sl; delete v.tp;
      if(v.prezzi){ delete v.prezzi.stop; delete v.prezzi.tp; }
      fblOmbraScrivi([v]);
      document.getElementById('fblPannelloDecisioniBtn').click();
      var celle=Array.from(document.querySelectorAll('#fblDecisioniCorpo tr td')).map(function(td){return td.textContent;});
      var th=Array.from(document.querySelectorAll('#fblDecisioniTabella thead th'));
      return celle.filter(function(t,i){return /RR|Rischio|Lotti/.test(th[i]?th[i].textContent:'');});
    })()`);
    assert.equal(r.length, 4, 'quattro colonne numeriche: ' + JSON.stringify(r));
    for (const testo of r) assert.match(testo || '', /^da calcolare:/, 'motivo preciso: ' + testo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('13. nessun POST e nessun ordine; refresh senza accumulo; pipSlot', async () => {
  const {browser, pagina, errori} = await apriApp({query: '?pipSlot=1'});
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var creati=0; var vero=window.setInterval;
      window.setInterval=function(){creati++;return vero.apply(this,arguments);};
      document.getElementById('fblPannelloDecisioniBtn').click();
      var n1=fblOppGraficoRender.length, prima=creati;
      fblDecisioniRicarica(); draw();
      var n2=fblOppGraficoRender.length;
      return {n1:n1,n2:n2,timerPrima:prima,timerDopo:creati,chiamate:window.__chiamate};
    })()`);
    assert.ok(r.n1 > 0, 'nella duplicata disegna');
    assert.equal(r.n2, r.n1, 'nessun accumulo di disegni al refresh');
    assert.ok(r.timerPrima <= 2, 'al più un timer per pannello e uno per il flusso live: ' + r.timerPrima);
    assert.equal(r.timerDopo, r.timerPrima, 'il refresh non crea altri timer');
    assert.equal(r.chiamate.ordini.length, 0, 'nessun ordine');
    assert.equal(r.chiamate.fetch.filter(c => c.metodo !== 'GET').length, 0, 'nessun POST');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
