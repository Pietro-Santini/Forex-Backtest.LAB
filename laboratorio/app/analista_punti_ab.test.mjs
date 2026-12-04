// STRUTTURE DELL'ANALISTA CON PUNTO A E PUNTO B + ETICHETTE ANCORATE (3 dicembre 2026).
//
// DIFETTI SEGNALATI DAL PROPRIETARIO (con immagini):
//   1. «le linee, rettangoli, ritracciamenti fibonacci e tutti i disegni devono avere un punto A e
//      un punto B di fine e NON coprire tutto il grafico» — le strutture ICT (BOS, CHoCH,
//      invalidazione) uscivano come LINEE ORIZZONTALI da bordo a bordo;
//   2. le etichette di testo sui disegni, con pan/zoom, scorrevano lungo il BORDO del grafico
//      invece di restare ferme sul disegno, e restavano visibili anche quando il disegno usciva
//      dall'area (dovevano sparire insieme a lui);
//   3. i testi delle analisi erano ammucchiati in verticale sullo stesso asset: il testo deve
//      stare ESATTAMENTE sopra la sua zona;
//   4. mancano le FRECCE fra i tipi di disegno, e il dettaglio di UNA analisi deve mostrare solo
//      quella con i suoi punti chiave precisi.
//
// QUESTO BANCO MISURA PIXEL E POSIZIONI REALI (non il testo del sorgente):
//   - le strutture passano per fblAnalistaCalcola / fblOppGraficoRender (x1,x2 in pixel veri,
//     confrontati con la larghezza di plot vera ricavata da chartGeometry());
//   - le etichette passano per drawingTextAnchor(), la STESSA funzione che posiziona il testo sul
//     canvas e il suggerimento DOM: si misura la posizione prima/dopo pan e zoom, e la scomparsa
//     (null) quando il disegno esce dall'area;
//   - la freccia si crea col percorso VERO dell'utente (strumento attivo + due clic sul canvas);
//   - il fuoco si misura su cio' che l'app HA DISEGNATO (fblOppGraficoRender) e sul pannello
//     dei dettagli (fblOppInfoCorpo).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// 180 candele di un minuto: trend con un order block ribassista (95) e un BOS rialzista (99).
const SERIE = () => {
  const T0 = Date.UTC(2026, 9, 20, 10, 0, 0);
  const R = [];
  for (let i = 0; i < 180; i++) {
    let base = 100 + Math.sin(i / 9) * 1.5;
    let o = base, c = base + 0.2, h = base + 0.6, l = base - 0.6;
    if (i === 95) { o = 102; c = 100.5; h = 102.2; l = 100.2; }
    if (i === 99) { o = 101; c = 104.5; h = 104.8; l = 100.8; }
    R.push({date: new Date(T0 + i * 60000).toISOString(), open: o, high: h, low: l, close: c, volume: 10});
  }
  return R;
};

const PREPARA = () => {
  const R = SERIE();
  rows = R; baseRows = R; idx = 99; viewEnd = 99; visibleCount = 180;
  currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  liveModeActive = false; liveReplayActive = false; mt5Connected = false; followLatest = false;
  document.getElementById('decimals').value = '2'; fblScadeDecimali();
  drawings = []; selectedDrawing = null; pendingDrawing = null; placingStep = 0;
  try {
    localStorage.removeItem('fbl_disegni_persistenti');
    fblDisegniPersistenti = [];
    localStorage.removeItem('fbl_analista_voci');
  } catch (e) {}
  draw();
};

const SORGENTE = `
const SERIE = ${SERIE.toString()};
const PREPARA = ${PREPARA.toString()};
`;

// Punto sicuro dentro l'area di disegno del canvas (come nei banchi dei modelli di disegno).
async function puntoSulGrafico(pagina, fx, fy) {
  await pagina.evaluate(() => document.getElementById('chart').scrollIntoView({block: 'center'}));
  await pagina.waitForTimeout(150);
  const box = await pagina.locator('#chart').boundingBox();
  if (!box) throw new Error('canvas #chart non trovato');
  const x = Math.round(box.x + box.width * fx);
  const y = Math.round(box.y + box.height * fy);
  const sotto = await pagina.evaluate(([px, py]) => {
    const el = document.elementFromPoint(px, py);
    return el ? (el.id || el.className || el.tagName) : null;
  }, [x, y]);
  return {x, y, box, sotto};
}

test('1. ogni struttura dell analista ha un punto A e un punto B diversi (non un istante solo)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE(),99,{finestra:20,minimo:40});
      return a.oggetti.map(function(o){return {f:o.famiglia,e:o.etichetta,tA:o.tA,tB:o.tB};});
    })()`);
    assert.ok(r.length >= 4, JSON.stringify(r));
    for (const o of r) {
      assert.ok(Number.isFinite(o.tA) && Number.isFinite(o.tB), 'tempi assenti: ' + JSON.stringify(o));
      assert.ok(o.tB > o.tA,
        'la struttura "' + o.e + '" (' + o.f + ') ha un punto solo: A=' + o.tA + ' B=' + o.tB);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. a grafico nessuna struttura copre tutta la larghezza: tutte hanno un segmento A-B', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      // Le strutture stanno nelle ultime candele della finestra dell analista (80-99): con la vista
      // FERMA su quel punto restano visibili e misurabili, e con uno spostamento piu' lungo
      // escono dall area (devono sparire, non allungarsi sul bordo).
      var s=SERIE(); idx=99; viewEnd=99; followLatest=false;
      fblOppGraficoAttivo=true;
      visibleCount=180; draw();            // vista larga: tutte le candele
      var g=chartGeometry();
      var larghezza=g.rect.width-g.pad.r-g.pad.l;
      var prima=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';})
        .map(function(x){return {f:x.famiglia,e:x.etichetta,x1:x.x1,x2:x.x2};});
      visibleCount=40; draw();             // vista stretta: stessa struttura, altri pixel
      var dopoZoom=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';})
        .map(function(x){return {f:x.famiglia,e:x.etichetta,x1:x.x1,x2:x.x2};});
      viewEnd=60; draw();                  // spostata via: non deve restare niente a grafico
      var dopoPan=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';}).length;
      return {pad:g.pad, w:g.rect.width, larghezza:larghezza,
              prima:prima, dopoZoom:dopoZoom, dopoPan:dopoPan};
    })()`);
    const PLOT_L = r.pad.l, PLOT_R = r.w - r.pad.r;
    for (const lotto of [r.prima, r.dopoZoom]) {
      assert.ok(lotto.length >= 4, JSON.stringify(lotto));
      for (const o of lotto) {
        assert.ok(o.x2 > o.x1, 'la struttura non ha estensione A-B: ' + JSON.stringify(o));
        assert.ok(o.x2 - o.x1 < r.larghezza,
          'la struttura copre tutto il grafico (' + (o.x2 - o.x1) + ' px su ' + r.larghezza + '): ' + JSON.stringify(o));
        assert.ok(o.x1 >= PLOT_L - 0.5 && o.x2 <= PLOT_R + 0.5,
          'la struttura esce dall area di disegno: ' + JSON.stringify(o));
      }
    }
    assert.equal(r.dopoPan, 0,
      'con le strutture fuori dall area non si deve disegnare niente: ' + r.dopoPan);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. il testo sul disegno resta ancorato con pan/zoom e sparisce quando il disegno esce', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const R = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var s=SERIE();
      // Due disegni con testo, come li farebbe il proprietario: uno visibile, uno con un
      // prezzo fuori scala (deve sparire, non appoggiarsi al bordo).
      drawings.push({id:'t-vis',type:'trendline',text:'DOMAIN',color:'#3ea6ff',lineWidth:2,
        p1:{time:Date.parse(s[60].date),price:100.2},p2:{time:Date.parse(s[78].date),price:101.4}});
      drawings.push({id:'t-fuori',type:'trendline',text:'TARGET',color:'#e0524f',lineWidth:2,
        p1:{time:Date.parse(s[60].date),price:1000},p2:{time:Date.parse(s[78].date),price:1000}});
      selectedDrawing=null;
      var d=drawings[0], dfuori=drawings[1];
      var g0=chartGeometry();
      var x1prima=g0.xFromTime(d.p1.time), x2prima=g0.xFromTime(d.p2.time);
      var a1=drawingTextAnchor(d);
      // SPOSTAMENTO: il disegno (candele 60-78) esce dall'area visibile.
      viewEnd=50; followLatest=false; draw();
      var g1=chartGeometry();
      var x1dopo=g1.xFromTime(d.p1.time), x2dopo=g1.xFromTime(d.p2.time);
      var a2=drawingTextAnchor(d);
      var hint=drawTextHintEl?drawTextHintEl.style.display:'nessun elemento';
      // ZOOM tornando a vedere il disegno (vista più larga, ma non quella di partenza).
      viewEnd=SERIE().length-1; visibleCount=120; followLatest=false; draw();
      var g2=chartGeometry();
      var x1zoom=g2.xFromTime(d.p1.time), x2zoom=g2.xFromTime(d.p2.time);
      var a3=drawingTextAnchor(d);
      var fuori=drawingTextAnchor(dfuori);
      return {a1:a1,a2:a2,a3:a3,hint:hint,fuoriScala:fuori,
        x1prima:x1prima,x2prima:x2prima,x1dopo:x1dopo,x2dopo:x2dopo,x1zoom:x1zoom,x2zoom:x2zoom,
        pad:g1.pad, w:g1.rect.width, h:g1.rect.height};
    })()`);
    // 1) Il testo c'e' ed e' ancorato al centro del segmento (nessuno spostamento a mano).
    assert.ok(R.a1, 'il testo deve avere una posizione: ' + JSON.stringify(R.a1));
    assert.ok(Math.abs(R.a1.x - (R.x1prima + R.x2prima) / 2) < 1.5,
      'il testo non sta sul disegno: ' + JSON.stringify(R.a1) + ' contro ' + (R.x1prima + R.x2prima) / 2);
    // 2) Dopo lo spostamento il disegno è fuori dall'area: il testo SPARISCE con lui.
    assert.equal(R.a2, null,
      'con il disegno fuori area il testo deve sparire, invece sta a ' + JSON.stringify(R.a2));
    assert.equal(R.hint, 'none', 'anche il suggerimento deve nascondersi: ' + R.hint);
    // 3) Di nuovo visibile (dopo lo zoom) il testo torna sullo stesso punto del disegno.
    assert.ok(R.a3, 'il testo deve ricomparire col disegno: ' + JSON.stringify(R.a3));
    assert.ok(Math.abs(R.a3.x - (R.x1zoom + R.x2zoom) / 2) < 1.5,
      'dopo lo zoom il testo non è più sul disegno: ' + JSON.stringify(R.a3));
    assert.ok(Math.abs(R.a3.y - R.a1.y) < 1.5,
      'lo zoom non deve muovere il testo in verticale: ' + JSON.stringify({prima: R.a1, dopo: R.a3}));
    // Il disegno col prezzo fuori scala: il suo testo non si appoggia al bordo, sparisce.
    assert.equal(R.fuoriScala, null,
      'il testo del disegno fuori scala deve sparire, non stare sul bordo: ' + JSON.stringify(R.fuoriScala));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. il testo dell analista sta sopra la sua zona, non in colonna', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      fblOppGraficoAttivo=true;
      draw();
      var g=chartGeometry();
      return {minimoTesto:g.pad.t+11,
              voci:fblOppGraficoRender.filter(function(x){return x.tipo==='analista';})
        .map(function(x){return {e:x.etichetta,yZona:x.yZona,yEtichetta:x.yEtichetta,
                                 yMotivo:x.yMotivo,x1:x.x1};})};
    })()`);
    assert.ok(r.voci.length >= 4, JSON.stringify(r.voci));
    for (const o of r.voci) {
      assert.ok(Number.isFinite(o.yZona) && Number.isFinite(o.yEtichetta) && Number.isFinite(o.yMotivo),
        'il disegno non dichiara le posizioni reali di testo e zona: ' + JSON.stringify(o));
    }
    let fuoriPosto = 0;
    for (const o of r.voci) {
      // Il testo sta 4 pixel sopra la propria zona (o in cima all'area se la zona è ai bordi):
      // nessuna cascata da 16 px che sposta le etichette l'una sull'altra.
      const atteso = Math.max(r.minimoTesto, o.yZona - 4);
      if (Math.abs(o.yEtichetta - atteso) > 0.5) fuoriPosto++;
    }
    assert.equal(fuoriPosto, 0,
      'etichette staccate dalla propria zona (ammucchiate a cascata): ' + JSON.stringify(r.voci));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. la freccia è un tipo di disegno: si crea con due clic e si afferra', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA(); })()`);
    await pagina.evaluate(() => setDrawTool('arrow'));
    const p1 = await puntoSulGrafico(pagina, 0.35, 0.35);
    const p2 = await puntoSulGrafico(pagina, 0.6, 0.6);
    assert.equal(String(p1.sotto), 'chart', 'sotto il primo clic non c\'è il canvas: ' + p1.sotto);
    assert.equal(String(p2.sotto), 'chart', 'sotto il secondo clic non c\'è il canvas: ' + p2.sotto);
    await pagina.mouse.click(p1.x, p1.y);
    await pagina.waitForTimeout(100);
    const passo = await pagina.evaluate(() => ({placingStep, pendente: !!pendingDrawing}));
    assert.equal(passo.placingStep, 1, 'il primo clic non è stato preso: ' + JSON.stringify(passo));
    await pagina.mouse.click(p2.x, p2.y);
    await pagina.waitForTimeout(150);
    const stato = await pagina.evaluate(([x1, y1, x2, y2]) => {
      const d = drawings.find(d => d.type === 'arrow');
      // hitTestDrawings vuole coordinate SCHERMO: i due clic lo sono già.
      const hit = d ? hitTestDrawings((x1 + x2) / 2, (y1 + y2) / 2) : null;
      draw();
      return {quante: drawings.length, tipi: drawings.map(z => z.type),
        haFreccia: !!d, estremi: d ? [d.p1.time, d.p2.time, d.p1.price, d.p2.price] : null,
        testo: d ? (d.text || '') : null, afferrata: hit ? hit.drawing.type : null};
    }, [p1.x, p1.y, p2.x, p2.y]);
    assert.equal(stato.haFreccia, true, 'la freccia non è stata creata: ' + JSON.stringify(stato));
    assert.equal(stato.quante, 1, 'deve esserci un solo disegno: ' + JSON.stringify(stato));
    assert.notEqual(stato.estremi[0], stato.estremi[1], 'la freccia ha un punto solo');
    assert.notEqual(stato.estremi[2], stato.estremi[3], 'la freccia ha un prezzo solo');
    assert.equal(stato.afferrata, 'arrow', 'la freccia non si afferra sul suo segmento');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. il dettaglio di una analisi mostra solo quella, con i punti chiave (prezzo e istante)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      fblOppGraficoAttivo=true;
      draw();
      var quante=fblAnalistaUltimo.oggetti.length;
      // FUOCO su UNA analisi sola: le altre restano attive ma non sovrapposte.
      var scelta=fblAnalistaUltimo.oggetti[0];
      fblDisegniFoco=fblDisegniFocoId(scelta);
      draw();
      var disegnati=fblOppGraficoRender.filter(function(x){return x.tipo==='analista';});
      // Pannello dei dettagli: solo la voce scelta, con i suoi punti chiave.
      var indice=fblOppInfoVoci.findIndex(function(v){return v.sorgenteId===fblDisegniFoco;});
      fblOppInfoIndice=(indice>=0?indice:0);
      fblOppInfoMostra();
      var corpo=document.getElementById('fblOppInfoCorpo').textContent;
      return {quante:quante, idScelto:fblDisegniFoco,
        disegnati:disegnati.map(function(x){return x.id||null;}),
        quanteDisegnati:disegnati.length,
        inDeposito:fblDisegniPersistentiVoci('analista').length,
        corpo:corpo};
    })()`);
    assert.ok(r.quante >= 4, JSON.stringify(r));
    assert.equal(r.quanteDisegnati, 1, 'col fuoco attivo si disegna UNA analisi sola: ' + r.quanteDisegnati);
    assert.equal(r.disegnati[0], r.idScelto, 'disegnata un analisi diversa da quella scelta');
    assert.ok(r.inDeposito >= r.quante, 'le altre analisi restano attive in deposito: ' + r.inDeposito);
    // Punti chiave PRECISI: prezzo E istante di A e di B.
    assert.match(r.corpo, /Punto A/, 'manca il punto A nel dettaglio: ' + r.corpo.slice(0, 300));
    assert.match(r.corpo, /Punto B/, 'manca il punto B nel dettaglio: ' + r.corpo.slice(0, 300));
    assert.match(r.corpo, /\d{2}:\d{2}/, 'il punto chiave non dice a che ora è: ' + r.corpo.slice(0, 300));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});