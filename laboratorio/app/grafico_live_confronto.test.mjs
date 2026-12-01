// v2.2.143 — OPPORTUNITA LIVE A GRAFICO, CONCETTI ICT, CONFRONTO E ORA DI ROMA.
//
// Banco ROSO scritto PRIMA della cura: non cerca stringhe nel sorgente, mette l'app nella
// situazione (candele finte, fetch della rotta /live/opportunita sostituito, pulsante cliccato)
// e legge cio' che l'app HA FATTO: righe del DOM, registro `fblOppGraficoRender`, operazioni
// arrivate al contesto 2D del canvas, chiamate fetch/ordini e chiavi di localStorage.
//
// La fonte dati e' la rotta che il ponte sta aggiungendo: GET /live/opportunita con
// Cache-Control: no-store e corpo {ok,fonte,aggiornato_utc,conteggio,opportunita}. Se la rotta
// manca (404) o sbaglia, l'app deve cadere sui dati localStorage gia' usati da fblOppGrafico
// e DICHIARARE la fonte nella barra di stato. Nessun dato inventato, nessun ordine.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// ------------------------------------------------------------------------------------
// Codice che gira DENTRO la pagina. Serializzato e ricomposto con SORGENTE per non far
// attraversare al browser lo scope di Node (stessa tecnica di opportunita_grafico_overlay).
// ------------------------------------------------------------------------------------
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
  visibleCount = 200; currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  liveModeActive = false; liveReplayActive = false; mt5Connected = false;
  document.getElementById('decimals').value = '2';
  fblScadeDecimali();
  window.__ordini = []; window.__fetchChiamate = []; window.__canvasOps = [];
  placeRealMt5Order = async (...a) => { window.__ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__ordini.push(['kraken', a]); return {}; };
  const c = document.getElementById('chart').getContext('2d');
  if (!c.__opsOriginali) {
    c.__opsOriginali = {fillText: c.fillText, fillRect: c.fillRect,
      strokeRect: c.strokeRect, moveTo: c.moveTo, lineTo: c.lineTo};
    for (const k of Object.keys(c.__opsOriginali)) {
      c[k] = function () {
        window.__canvasOps.push([k].concat(Array.prototype.slice.call(arguments).map(
          x => typeof x === 'number' ? Math.round(x) : String(x))));
        return c.__opsOriginali[k].apply(this, arguments);
      };
    }
  }
  window.__canvasOps = [];
};

const STUB_FETCH = (corpo, stato) => {
  window.fetch = function (u, op) {
    window.__fetchChiamate.push({url: String(u), metodo: (op && op.method) || 'GET',
      cache: op ? op.cache : null, corpo: (op && op.body) ? String(op.body) : null});
    return Promise.resolve({ok: stato === 200, status: stato,
      headers: {get: () => null}, json: async () => corpo});
  };
};

// Opportunita con TUTTI i concetti ICT richiesti e una checklist VERa di 22 controlli.
const OPP_LIVE = () => {
  const controlli = [];
  for (let i = 1; i <= 22; i++) controlli.push({nome: 'controllo ' + i, esito: 'ok'});
  return {
    id: 'LIVE-ICT-1', ombraId: 'LIVE-ICT-1', asset: 'XAUUSD',
    nome: 'ICT Liquidity Sweep + MSS', nomeStrategia: 'ICT Liquidity Sweep + MSS',
    nome_formazione: 'liquidity_sweep_mss', formazione: 'Sweep + Cambio di struttura',
    perche: 'sweep dei massimi uguali seguito da displacement e ritest del breaker',
    motivoValidazione: 'sweep dei massimi uguali seguito da displacement e ritest del breaker',
    concetti: ['liquidity_sweep', 'choch_mss', 'displacement', 'order_block', 'fvg_ifvg',
      'breaker', 'rejection_wick', 'premium_discount', 'session_hl', 'prev_day_hl', 'poc_vah_val'],
    ict: ['equal highs-lows', 'MSS'],
    checklist: controlli,
    zone: [{nome: 'Liquidity sweep / equal highs', da: 41020, a: 41035, tipo: 'liquidita', colore: '#3ea6ff'},
      {nome: 'Order block', da: 40988, a: 41000, tipo: 'orderblock'},
      {nome: 'FVG', da: 41000, a: 41012, tipo: 'fvg'}],
    entry: 41000, stop: 40975, tp: 41035, dir: 1, direzione: 1,
    tf: 'M5', sessione: 'Londra', rr: 3, confidenza: 'alta',
    t: Date.now(), barra: new Date(Date.now() - 60000).toISOString(),
    candela: {open: 41000, high: 41030, low: 40970, close: 41010},
    storico: {target: 62, stop: 26, laterale: 12},
    ostacoli: ['VAH 41015', 'POC 41005']
  };
};

const PAYLOAD = (opps) => ({ok: true, fonte: 'OPPORTUNITA_LIVE.json',
  aggiornato_utc: new Date().toISOString(), conteggio: opps.length,
  opportunita: opps});

// Apre l overlay come fa il pulsante. Se il modulo live non esiste, imposta direttamente
// l elenco: i banci del disegno devono comunque misurare il comportamento dell overlay.
const APRI = (opps) => {
  PREPARA();
  if (typeof fblOppGraficoImposta === 'function') fblOppGraficoImposta(opps);
  const btn = document.getElementById('fblOppGraficoBtn');
  if (btn && !fblOppGraficoAttivo) btn.click();
  draw();
  return {attivo: fblOppGraficoAttivo,
    render: JSON.parse(JSON.stringify(fblOppGraficoRender || [])),
    canvas: window.__canvasOps.slice(), ordini: window.__ordini.length,
    stato: (document.getElementById('status') || {}).textContent || ''};
};

const AGGIORNA_LIVE = async (corpo, stato) => {
  STUB_FETCH(corpo, stato);
  if (typeof fblLiveOppAggiorna !== 'function') return {assente: true};
  return await fblLiveOppAggiorna();
};

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const STUB_FETCH = ${STUB_FETCH.toString()};
const OPP_LIVE = ${OPP_LIVE.toString()};
const PAYLOAD = ${PAYLOAD.toString()};
const APRI = ${APRI.toString()};
const AGGIORNA_LIVE = ${AGGIORNA_LIVE.toString()};
`;

// ------------------------------------------------------------------------------------
// 1 — ORA DI ROMA NELLA TABELLA DELLE DECISIONI
// ------------------------------------------------------------------------------------
test('1. tabella decisioni: colonna in ora locale Roma, UTC solo nel tooltip', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var v={ombraId:'ROMA-1',id:'ROMA-1',timestamp_utc:'2026-11-29T23:50:23Z',
        asset:'XAUUSD',timeframe:'M5',nome_formazione:'premium_discount',direzione:1,
        entry:41000,stop:40975,tp:41035,rr:3,stato:'osservata'};
      fblOmbraScrivi([v]);
      document.getElementById('fblPannelloDecisioniBtn').click();
      var th=document.querySelector('#fblDecisioniTabella thead th');
      var td=document.querySelector('#fblDecisioniCorpo tr td');
      var atteso=new Intl.DateTimeFormat('it-IT',{timeZone:'Europe/Rome',hour:'2-digit',
        minute:'2-digit',second:'2-digit',hour12:false}).format(new Date('2026-11-29T23:50:23Z'));
      return {testata:th?th.textContent.replace(/\\s+/g,' ').trim():null,
        titoloTestata:th?(th.title||''):null,
        cella:td?td.textContent.replace(/\\s+/g,' ').trim():null,
        titleCella:td?(td.title||''):null, atteso:atteso,
        righe:document.querySelectorAll('#fblDecisioniCorpo tr').length};
    })()`);
    assert.equal(r.righe, 1, 'la riga reale deve esserci');
    assert.match(r.testata, /roma/i, 'l intestazione deve dire Roma: ' + r.testata);
    assert.match((r.testata || '') + (r.titoloTestata || ''), /locale/i,
      'deve essere dichiarata come ora locale: ' + r.testata + ' / ' + r.titoloTestata);
    assert.ok(r.cella && r.cella.indexOf(r.atteso) === 0,
      'la cella deve cominciare con l ora di Roma (' + r.atteso + '): ' + r.cella);
    assert.match(r.titleCella, /23:50:23|2026-11-29T23:50:23Z/,
      'l UTC va tenuto nel tooltip, non come orario principale: ' + r.titleCella);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// ------------------------------------------------------------------------------------
// 2 — FETCH DELLA ROTTA LIVE, no-store
// ------------------------------------------------------------------------------------
test('2. la rotta /live/opportunita e richiesta in GET con cache no-store', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var opp=OPP_LIVE(); var esito=await AGGIORNA_LIVE(PAYLOAD([opp]),200);
      return {esito:esito, chiamate:window.__fetchChiamate,
        n:(typeof fblOppGrafico!=='undefined'&&fblOppGrafico)?fblOppGrafico.length:-1,
        stato:document.getElementById('status').textContent};
    })()`);
    assert.ok(!r.esito || !r.esito.assente, 'deve esistere il modulo che legge la rotta live');
    assert.equal(r.chiamate.length, 1, 'una sola richiesta live: ' + JSON.stringify(r.chiamate));
    assert.match(r.chiamate[0].url, /\/live\/opportunita/, 'rotta sbagliata: ' + r.chiamate[0].url);
    assert.equal(r.chiamate[0].metodo, 'GET');
    assert.equal(r.chiamate[0].cache, 'no-store', 'la risposta non va messa in cache');
    assert.equal(r.n, 1, 'l opportunita del JSON deve essere caricata, non inventata');
    assert.match(r.stato, /OPPORTUNITA_LIVE\.json|\/live\/opportunita/,
      'la fonte va dichiarata nella barra di stato: ' + r.stato);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. 404 della rotta: ripiego su localStorage con fonte dichiarata, nessun dato inventato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var locale={id:'LOCALE-1',ombraId:'LOCALE-1',asset:'XAUUSD',nome:'Solo dal deposito',
        entry:41000,stop:40975,tp:41035,dir:1,t:Date.now()};
      fblOmbraScrivi([locale]);
      var esito=await AGGIORNA_LIVE({detail:'Not Found'},404);
      return {esito:esito, n:(typeof fblOppGrafico!=='undefined'&&fblOppGrafico)?fblOppGrafico.length:-1,
        nomi:(typeof fblOppGrafico!=='undefined'&&fblOppGrafico)?fblOppGrafico.map(x=>x.nome):[],
        stato:document.getElementById('status').textContent};
    })()`);
    assert.ok(!r.esito || !r.esito.assente, 'il modulo live deve gestire il 404');
    assert.equal(r.n, 1, 'col 404 si usano i dati LOCALI gia presenti: ' + JSON.stringify(r));
    assert.deepEqual(r.nomi, ['Solo dal deposito'], 'nessun dato inventato al ripiego');
    assert.match(r.stato, /localStorage|deposito/i, 'il ripiego va dichiarato: ' + r.stato);
    assert.match(r.stato, /404|non disponibile/i, 'anche l errore va dichiarato: ' + r.stato);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// ------------------------------------------------------------------------------------
// 3-8 — DISEGNI DIRETTAMENTE SUL CANVAS
// ------------------------------------------------------------------------------------
test('4. rettangolo di zona di liquidita disegnato sul canvas', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var esito=APRI([OPP_LIVE()]);
      var zone=esito.render.filter(function(x){return x.tipo==='zona';});
      return {zone:zone, fillRect:esito.canvas.filter(function(x){return x[0]==='fillRect'&&x[3]>2&&x[4]>2;}).length,
       Attivo:esito.attivo, ordini:esito.ordini};
    })()`);
    const liq = r.zone.find(z => /liquidit/i.test(z.nome || ''));
    assert.ok(liq, 'deve esserci la zona di liquidita: ' + JSON.stringify(r.zone));
    assert.ok(liq.da > 0 && liq.a > 0 && liq.colore, 'la zona deve avere prezzi e colore veri');
    assert.ok(r.fillRect > 0, 'il rettangolo deve arrivare al contesto 2D del canvas');
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. casella di testo con formazione, motivo e 22 controlli reali (nei dati e nel pannello, NON dipinta sul canvas)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var esito=APRI([OPP_LIVE()]);
      var box=esito.render.filter(function(x){return x.tipo==='box';})[0];
      var pannello=document.getElementById('fblOppInfoPanel');
      var apertoConOverlay=pannello?getComputedStyle(pannello).display:null;
      var contatore=document.getElementById('fblOppInfoContatore');
      var testoContatore=contatore?contatore.textContent:'';
      // Si gira fra TUTTE le voci del pannello (◀ / ▶), come fa il proprietario.
      var voci=[];
      for(var k=0;k<8;k++){
        voci.push(pannello?pannello.textContent.replace(/\\s+/g,' ').trim():'');
        var succ=document.getElementById('fblOppInfoSuccBtn');
        if(succ)succ.click();
      }
      var nascondi=document.getElementById('fblOppInfoNascondiBtn');
      if(nascondi)nascondi.click();
      var nascosto=pannello?getComputedStyle(pannello).display:null;
      if(typeof fblOppInfoMostra==='function')fblOppInfoMostra();
      var riaperto=pannello?getComputedStyle(pannello).display:null;
      return {righe:box?box.righe:null,
        canvas:esito.canvas.filter(function(x){return x[0]==='fillText';}).map(function(x){return x[1];}).join(' | '),
        apertoConOverlay:apertoConOverlay, testoContatore:testoContatore, voci:voci,
        nascosto:nascosto, riaperto:riaperto, ordini:esito.ordini};
    })()`);
    assert.ok(r.righe, 'la casella di testo deve esserci nei dati');
    const testo = r.righe.join('\n');
    assert.match(testo, /Sweep \+ Cambio di struttura/, 'la formazione deve venire dai dati: ' + testo);
    assert.match(testo, /sweep dei massimi uguali/, 'il motivo deve venire dai dati: ' + testo);
    assert.match(testo, /Checklist 22 punti.*22 superati/, 'i 22 controlli vanno contati nei dati: ' + testo);
    // Il proprietario non vuole il riquadro di testo sul grafico (30 novembre 2026): i dettagli
    // vivono nel pannello a comparsa, e il record resta nei dati per i banchi e per il pannello.
    assert.ok(!/ICT Liquidity Sweep \+ MSS/.test(r.canvas),
      'il riquadro con i dettagli non va dipinto sul canvas: ' + r.canvas);
    assert.ok(!/Checklist 22 punti/.test(r.canvas),
      'la checklist non va scritta sul canvas: ' + r.canvas);
    // Il pannello dei dettagli si apre insieme al pulsante «Visualizza opportunità a grafico»
    // (app.html 51909-51924): è il comportamento scelto, misurabile.
    assert.equal(r.apertoConOverlay, 'block', 'il pannello dei dettagli si apre con l overlay: ' + r.apertoConOverlay);
    assert.match(r.testoContatore, /^1 \/ [4-9]$/,
      'il pannello naviga piu voci (analista + segnali): ' + r.testoContatore);
    assert.ok(r.voci.some(function(v){ return /ICT Liquidity Sweep/.test(v); }),
      'fra le voci del pannello deve esserci quella della opportunità: ' + JSON.stringify(r.voci.map(function(v){return v.slice(0,60);})));
    assert.equal(r.nascosto, 'none', 'il tasto Nascondi chiude il pannello');
    assert.equal(r.riaperto, 'block', 'il pannello si può riaprire');
    assert.equal(r.ordini, 0, 'nessun ordine dai dettagli');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. freccia di direzione coerente con il segnale (su per BUY, giu per SELL)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      function prova(dir){ PREPARA(); var o=OPP_LIVE(); o.dir=dir; o.direzione=dir;
        if(typeof fblOppGraficoImposta==='function')fblOppGraficoImposta([o]);
        var b=document.getElementById('fblOppGraficoBtn'); if(b&&!fblOppGraficoAttivo)b.click();
        draw(); return fblOppGraficoRender.filter(function(x){return x.tipo==='freccia';}).map(function(x){return x.direzione;}); }
      var giu=prova(-1); var su=prova(1);
      return {giu:giu,su:su};
    })()`);
    assert.ok(r.su.length >= 1 && r.su.every(d => d === 'su'), 'BUY deve dare frecce su: ' + JSON.stringify(r));
    assert.ok(r.giu.length >= 1 && r.giu.every(d => d === 'giu'), 'SELL deve dare frecce giu: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. linee entry/stop/target etichettate con i prezzi reali', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var esito=APRI([OPP_LIVE()]);
      return {linee:esito.render.filter(function(x){return x.tipo==='linea';}),
        canvas:esito.canvas.filter(function(x){return x[0]==='fillText';}).map(function(x){return x[1];}).join(' | ')};
    })()`);
    for (const [nome, prezzo] of [['Entrata', 41000], ['Stop loss', 40975], ['Take profit', 41035]]) {
      const l = r.linee.find(x => x.nome === nome && Math.abs(Number(x.prezzo) - prezzo) < 1e-6);
      assert.ok(l, 'manca la linea ' + nome + ': ' + JSON.stringify(r.linee));
      assert.ok(l.testo.indexOf(prezzo.toFixed(2)) >= 0, 'etichetta con prezzo: ' + l.testo);
      assert.ok(r.canvas.indexOf(nome) >= 0, 'la linea deve essere etichettata sul canvas: ' + r.canvas);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. tag dei concetti ICT letti dai dati, non inventati', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var esito=APRI([OPP_LIVE()]);
      var ict=esito.render.filter(function(x){return x.tipo==='ict';});
      var senza=OPP_LIVE();
      ['concetti','ict','tags','concettiIct','formazione','nome_formazione',
       'nomeRegola','perche','motivoValidazione','zone'].forEach(function(k){ delete senza[k]; });
      PREPARA(); fblOppGraficoImposta([senza]);
      var b=document.getElementById('fblOppGraficoBtn'); if(b&&!fblOppGraficoAttivo)b.click();
      draw();
      return {concetti:ict.length?ict[0].concetti:[],
        canvas:esito.canvas.filter(function(x){return x[0]==='fillText';}).map(function(x){return x[1];}).join(' | '),
        senza:(fblOppGraficoRender||[]).filter(function(x){return x.tipo==='ict';}).length};
    })()`);
    const attesi = ['Liquidity sweep', 'ChoCH', 'MSS', 'Displacement', 'Order Block',
      'FVG', 'IFVG', 'Breaker', 'Rejection wick', 'Premium', 'Discount',
      'Session H/L', 'Prev-day H/L', 'POC', 'VAH', 'VAL'];
    for (const t of attesi)
      assert.ok(r.concetti.some(c => c.indexOf(t) >= 0), 'manca il concetto ICT "' + t + '": ' + JSON.stringify(r.concetti));
    assert.ok(r.canvas.indexOf('ICT') >= 0, 'i tag ICT vanno disegnati sul grafico: ' + r.canvas);
    assert.equal(r.senza, 0, 'senza concetti nei dati non si inventano tag ICT');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// ------------------------------------------------------------------------------------
// 9 — PANNELLO DI CONFRONTO
// ------------------------------------------------------------------------------------
test('9. lo stesso pulsante apre il confronto a due colonne (agente / proprietario)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(); var o=OPP_LIVE();
      if(typeof fblOppGraficoImposta==='function')fblOppGraficoImposta([o]);
      var b=document.getElementById('fblOppGraficoBtn');
      if(b)b.click();
      var p=document.getElementById('fblConfrontoPanel');
      var a=document.getElementById('fblConfrontoAnalisi');
      var u=document.getElementById('fblConfrontoOsservazioni');
      var aperto=p?getComputedStyle(p).display:null;
      if(b)b.click();
      var chiuso=p?getComputedStyle(p).display:null;
      return {esistePannello:!!p, aperto:aperto, chiuso:chiuso,
        analisi:a?a.textContent.replace(/\\s+/g,' ').trim():null,
        osservazioni:!!u, overlay:fblOppGraficoAttivo, ordini:window.__ordini.length};
    })()`);
    assert.ok(r.esistePannello, 'deve esserci il pannello di confronto');
    assert.notEqual(r.aperto, 'none', 'lo stesso pulsante deve aprire il confronto');
    assert.equal(r.chiuso, 'none', 'il secondo click deve chiuderlo insieme all overlay');
    assert.ok(r.analisi && r.analisi.indexOf('ICT Liquidity Sweep + MSS') >= 0,
      'la colonna analisi deve contenere l analisi dell agente: ' + r.analisi);
    assert.ok(r.osservazioni, 'deve esserci la colonna osservazione proprietario');
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('10. il confronto salva SOLO una nota locale in una chiave dedicata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(); STUB_FETCH(PAYLOAD([OPP_LIVE()]),200);
      if(typeof fblOppGraficoImposta==='function')fblOppGraficoImposta([OPP_LIVE()]);
      document.getElementById('fblOppGraficoBtn').click();
      var prima=Object.keys(localStorage).sort();
      var note=document.getElementById('fblConfrontoNota');
      if(note){ note.value='Il livello 41000 va rivisto dopo la sessione di New York';
        note.dispatchEvent(new Event('input',{bubbles:true})); }
      var salva=document.getElementById('fblConfrontoSalvaBtn');
      if(salva)salva.click();
      var dopo=Object.keys(localStorage).sort();
      var nuove=dopo.filter(function(k){return prima.indexOf(k)<0;});
      var dedicata=(typeof FBL_CONFRONTO_NOTA_CHIAVE!=='undefined')?FBL_CONFRONTO_NOTA_CHIAVE:'fbl_confronto_note';
      return {nuove:nuove, dedicata:dedicata,
        testo:localStorage.getItem(dedicata)||'', chiamate:window.__fetchChiamate,
        ordini:window.__ordini.length};
    })()`);
    assert.deepEqual(r.nuove, [r.dedicata], 'solo la chiave dedicata puo comparire: ' + JSON.stringify(r.nuove));
    assert.match(r.testo, /41000/, 'la nota va salvata per davvero: ' + r.testo);
    assert.equal(r.chiamate.filter(x => x.metodo !== 'GET').length, 0, 'nessun POST');
    assert.equal(r.ordini, 0, 'nessun ordine');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('11. nessun POST e nessuna funzione ordine da pulsante, fetch e disegni', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA(); await AGGIORNA_LIVE(PAYLOAD([OPP_LIVE()]),200);
      document.getElementById('fblOppGraficoBtn').click();
      draw(); draw();
      return {fetch:window.__fetchChiamate, ordini:window.__ordini};
    })()`);
    assert.equal(r.fetch.filter(x => x.metodo !== 'GET').length, 0, 'solo GET: ' + JSON.stringify(r.fetch));
    assert.deepEqual(r.ordini, [], 'nessuna funzione ordine puo essere chiamata');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('12. nessun accumulo di timer o disegni a ogni tick, anche con pipSlot', async () => {
  const {browser, pagina, errori} = await apriApp({query: '?pipSlot=1'});
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var creati=0, puliti=0;
      var veroSet=window.setInterval, veroClear=window.clearInterval;
      window.setInterval=function(){creati++;return veroSet.apply(this,arguments);};
      window.clearInterval=function(){puliti++;return veroClear.apply(this,arguments);};
      await AGGIORNA_LIVE(PAYLOAD([OPP_LIVE()]),200);
      document.getElementById('fblOppGraficoBtn').click();
      draw();
      var n1=fblOppGraficoRender.length, o1=fblOppGrafico.length, t1=creati;
      for(var i=0;i<4;i++){ draw(); await AGGIORNA_LIVE(PAYLOAD([OPP_LIVE()]),200); draw(); }
      return {n1:n1,n2:fblOppGraficoRender.length,o1:o1,o2:fblOppGrafico.length,
        timerPrima:t1,timerDopo:creati, ordini:window.__ordini.length};
    })()`);
    assert.ok(r.n1 > 0, 'prova di controllo: la duplicata disegna');
    assert.equal(r.n2, r.n1, 'i disegni non si accumulano: ' + JSON.stringify(r));
    assert.equal(r.o2, r.o1, 'le opportunita non si accumulano: ' + JSON.stringify(r));
    assert.equal(r.timerDopo, r.timerPrima, 'nessun timer nuovo a ogni aggiornamento: ' + JSON.stringify(r));
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('13. stop/target mancanti: «dato non disponibile», nessun esito falso', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var casi=[];
      [['stop'],['tp'],['stop','tp']].forEach(function(campi){
        PREPARA(); var o=OPP_LIVE(); campi.forEach(function(k){delete o[k];});
        fblOppGraficoImposta([o]);
        var b=document.getElementById('fblOppGraficoBtn'); if(b&&!fblOppGraficoAttivo)b.click();
        draw();
        var box=fblOppGraficoRender.filter(function(x){return x.tipo==='box';})[0];
        casi.push({righe:box?box.righe.join('\\n'):'',
          linee:fblOppGraficoRender.filter(function(x){return x.tipo==='linea';}).map(function(x){return x.nome;})});
      });
      return casi;
    })()`);
    assert.equal(r.length, 3);
    for (const c of r) {
      assert.match(c.righe, /Esito della simulazione: dato non disponibile/,
        'senza livelli l esito non si inventa: ' + c.righe);
      assert.ok(!/Esito della simulazione: (stop|target)/.test(c.righe), 'nessun esito falso: ' + c.righe);
      assert.ok(c.linee.indexOf('Stop loss') < 0 || c.linee.indexOf('Take profit') < 0,
        'non si disegnano linee per livelli assenti: ' + JSON.stringify(c.linee));
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('14. dati live cambiati: il grafico si aggiorna senza duplicare i disegni', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var a=OPP_LIVE();
      await AGGIORNA_LIVE(PAYLOAD([a]),200);
      document.getElementById('fblOppGraficoBtn').click();
      // Il click avvia una lettura live in background: la si lascia finire prima di cambiare
      // i dati, altrimenti la risposta vecchia arriva dopo la nuova e il test misura la corsa.
      await new Promise(function(r){ setTimeout(r,60); });
      draw();
      var prima=fblOppGraficoRender.filter(function(x){return x.tipo==='box';}).map(function(x){return x.nome;});
      var n1=fblOppGraficoRender.length;
      var b=OPP_LIVE(); b.id='LIVE-ICT-2'; b.ombraId='LIVE-ICT-2'; b.nome='Nuova analisi dalla rotta live';
      await AGGIORNA_LIVE(PAYLOAD([b]),200);
      draw();
      var dopo=fblOppGraficoRender.filter(function(x){return x.tipo==='box';}).map(function(x){return x.nome;}).sort();
      // Gli stessi dati un'altra volta: nessun disegno in piu'.
      await AGGIORNA_LIVE(PAYLOAD([b]),200);
      draw();
      var ripetuto=fblOppGraficoRender.filter(function(x){return x.tipo==='box';}).map(function(x){return x.nome;}).sort();
      return {prima:prima,dopo:dopo,ripetuto:ripetuto,
        zone:fblOppGraficoRender.filter(function(x){return x.tipo==='zona';}).length};
    })()`);
    assert.deepEqual(r.prima, ['ICT Liquidity Sweep + MSS']);
    // REGOLA DEL PROPRIETARIO (1 dicembre 2026): i disegni NON devono sparire. Quello vecchio
    // resta a grafico e il nuovo si aggiunge accanto.
    assert.ok(r.dopo.indexOf('ICT Liquidity Sweep + MSS') >= 0,
      'il disegno vecchio deve restare: ' + JSON.stringify(r.dopo));
    assert.ok(r.dopo.indexOf('Nuova analisi dalla rotta live') >= 0,
      'il nuovo dato dalla rotta live deve comparire: ' + JSON.stringify(r.dopo));
    assert.equal(r.dopo.length, 2, 'ogni segnale una volta sola, senza doppioni: ' + JSON.stringify(r.dopo));
    assert.deepEqual(r.ripetuto, r.dopo,
      'ripetere gli stessi dati non deve duplicare i disegni: ' + JSON.stringify(r.ripetuto));
    assert.equal(r.zone, 6, 'tre zone per ognuno dei due segnali reali, non una per ogni refresh');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
