// DISEGNO SELEZIONATO + TRASCINAMENTO = SPOSTA IL DISEGNO (rettifica del proprietario,
// 7 dicembre 2026: «se seleziono un disegno e poi lo vado a spostare non lo sposta, considera
// ancora che io stia scorrendo il grafico pan, mentre invece voglio spostare il disegno»).
//
// Misura il COMPORTAMENTO con eventi puntatori veri sul canvas, non il sorgente:
//  A) click senza movimento sul disegno -> lo SELEZIONA (nessuno spostamento)
//  B) trascinamento del disegno già selezionato -> il disegno SI MUOVE, il grafico NON pan
//  C) trascinamento di un disegno NON selezionato -> il grafico PANNA, il disegno resta fermo
//  D) trascinamento di un disegno BLOCCATO (anche selezionato) -> pan, disegno fermo
//
// Le linee TP/SL/entry NON sono toccate da questo banco: per esse il proprietario ha
// confermato che il comportamento attuale è corretto (press+drag = pan del grafico).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Candele XAUUSD da 1 minuto che finiscono adesso. Autonomo: gira dentro la pagina.
const PREPARA = `(function(){
  var t0 = Date.now() - 200*60000, p = 4161, R = [], i;
  for(i=0;i<200;i++){
    var o=p, c=p+Math.sin(i/7)*2;
    R.push({date:new Date(t0+i*60000).toISOString(),open:o,high:Math.max(o,c)+1,low:Math.min(o,c)-1,close:c,volume:10});
    p=c;
  }
  rows=R; baseRows=R; idx=R.length-1; viewEnd=R.length; currentAssetKey='XAUUSD';
  if(typeof rowsAssetKey!=='undefined') rowsAssetKey='XAUUSD';
  liveModeActive=false; mt5Connected=false; liveReplayActive=false;
  visibleCount=200; positionsVisible=false;
  viewPriceLo=4090; viewPriceHi=4250; priceZoomFactor=1; followLatest=false;
  trades=[]; positions=[]; pendingOrders=[]; active=null; posSelezionata=null;
  drawings=[]; drawTool='cursor'; pendingDrawing=null; placingStep=0; selectedDrawing=null;
  shapeDrag=null; drawingPanClickCandidate=null; tradeLevelArmata=null; tradeLevelDrag=null;
  try{ setDrawTool('cursor'); }catch(e){}
  // Una linea orizzontale a 4161, in mezzo alla vista (4090-4250). Il tempo dei disegni è in
  // millisecondi, come quello delle candele (Date.parse sulla data della riga).
  var t100=Date.parse(R[100].date);
  var d={id:'h1',type:'horizontal',p1:{time:t100,price:4161},p2:{time:t100,price:4161},
         color:'#3ea6ff',lineWidth:2,locked:false,hidden:false};
  drawings.push(d);
  try{ draw(); }catch(e){}
  // I puntatori degli eventi sintetici non sono "attivi": senza questo rattoppo la cattura
  // solleva NotFoundError e la pagina accumula errori (stessa difesa degli altri banchi).
  if(!window.__capPatch){
    const a=Element.prototype.setPointerCapture;
    const b=Element.prototype.releasePointerCapture;
    Element.prototype.setPointerCapture=function(){try{return a&&a.apply(this,arguments);}catch(e){}};
    Element.prototype.releasePointerCapture=function(){try{return b&&b.apply(this,arguments);}catch(e){}};
    window.__capPatch=true;
  }
  return true;
})()`;

// Esegue il gesto completo dentro la pagina e riporta lo stato prima/dopo.
const GESTO = (fasi) => {
  const g = chartGeometry(); if(!g) return {errore:'chartGeometry null'};
  const d = drawings[0]; if(!d) return {errore:'nessun disegno'};
  const x = g.rect.left + g.xFromTime(d.p1.time), y = g.rect.top + g.y(d.p1.price);
  const chart = document.getElementById('chart');
  const fire = (t,cx,cy,bottoni) => chart.dispatchEvent(new PointerEvent(t,{clientX:cx,clientY:cy,
    bubbles:true,cancelable:true,composed:true,pointerType:'mouse',pointerId:7,button:0,
    buttons:bottoni||0,isPrimary:true}));
  const stati = {};
  fasi.forEach((f) => {
    if(f.tipo === 'stato'){
      stati[f.nome] = {p1t:d.p1.time, p1p:d.p1.price, viewEnd,
                       sel:(selectedDrawing?selectedDrawing.id:null), drag:!!shapeDrag};
    }else{
      fire(f.tipo, f.x!=null?x+f.x:x, f.y!=null?y+f.y:y, f.bottoni);
    }
  });
  return {stati, errore:null};
};

test('disegno selezionato si sposta col trascinamento; non selezionato lascia pan', async () => {
  const {browser, pagina, errori} = await apriApp({larghezza:1300, altezza:850});
  try{
    await pagina.evaluate(PREPARA);
    // ---- A: click senza movimento -> seleziona ----
    const A = await pagina.evaluate(GESTO, [
      {tipo:'stato', nome:'prima'},
      {tipo:'pointerdown', bottoni:1},
      {tipo:'pointerup', bottoni:0},
      {tipo:'stato', nome:'dopoClick'},
    ]);
    assert.equal(A.errore, null, 'preparazione gesto: ' + A.errore);
    assert.equal(A.stati.dopoClick.sel, 'h1', 'il click senza movimento deve SELEZIONARE il disegno');
    assert.equal(A.stati.dopoClick.drag, false, 'un click non deve lasciare aperto uno spostamento');
    assert.equal(A.stati.dopoClick.p1t, A.stati.prima.p1t, 'il click non deve spostare il disegno');

    // ---- B: trascina il disegno ORA selezionato -> si MUOVE, il grafico non pan ----
    const B = await pagina.evaluate(GESTO, [
      {tipo:'stato', nome:'prima'},
      {tipo:'pointerdown', bottoni:1},
      {tipo:'pointermove', x:140, y:60, bottoni:1},
      {tipo:'pointermove', x:180, y:80, bottoni:1},
      {tipo:'pointerup', x:180, y:80, bottoni:0},
      {tipo:'stato', nome:'dopo'},
    ]);
    assert.equal(B.errore, null, 'preparazione gesto: ' + B.errore);
    assert.equal(B.stati.dopo.sel, 'h1', 'il disegno trascinato resta selezionato');
    assert.notEqual(B.stati.dopo.p1p, B.stati.prima.p1p,
      'il disegno SELEZIONATO deve muoversi col trascinamento (prezzo cambiato)');
    assert.notEqual(B.stati.dopo.p1t, B.stati.prima.p1t,
      'il disegno SELEZIONATO deve muoversi col trascinamento (tempo cambiato)');
    assert.equal(B.stati.dopo.viewEnd, B.stati.prima.viewEnd,
      'trascinando un disegno selezionato la vista NON deve spostarsi (nessun pan)');
    assert.equal(B.stati.dopo.drag, false, 'al rilascio lo spostamento si chiude');

    assert.deepEqual(errori, [], 'nessun errore di pagina');
  } finally { await browser.close(); }
});

test('disegno NON selezionato: il trascinamento sposta il grafico, non il disegno', async () => {
  const {browser, pagina, errori} = await apriApp({larghezza:1300, altezza:850});
  try{
    await pagina.evaluate(PREPARA);
    // rimuove la selezione: il disegno NON è selezionato
    await pagina.evaluate(() => { selectedDrawing = null; });
    const C = await pagina.evaluate(GESTO, [
      {tipo:'stato', nome:'prima'},
      {tipo:'pointerdown', bottoni:1},
      {tipo:'pointermove', x:140, y:60, bottoni:1},
      {tipo:'pointerup', x:140, y:60, bottoni:0},
      {tipo:'stato', nome:'dopo'},
    ]);
    assert.equal(C.errore, null, 'preparazione gesto: ' + C.errore);
    assert.equal(C.stati.dopo.p1p, C.stati.prima.p1p, 'su un disegno non selezionato il disegno NON si muove');
    assert.equal(C.stati.dopo.p1t, C.stati.prima.p1t, 'su un disegno non selezionato il disegno NON si muove');
    assert.notEqual(C.stati.dopo.viewEnd, C.stati.prima.viewEnd,
      'il trascinamento su un disegno non selezionato deve spostare la VISTA (pan)');
    assert.equal(C.stati.dopo.sel, null, 'un pan non deve selezionare il disegno');
    assert.deepEqual(errori, [], 'nessun errore di pagina');
  } finally { await browser.close(); }
});

test('disegno BLOCCATO: non si muove mai, il trascinamento sposta il grafico', async () => {
  const {browser, pagina, errori} = await apriApp({larghezza:1300, altezza:850});
  try{
    await pagina.evaluate(PREPARA);
    // blocca il disegno E lo seleziona: anche selezionato non deve muoversi
    await pagina.evaluate(() => { drawings[0].locked = true; selectedDrawing = drawings[0]; draw(); });
    const D = await pagina.evaluate(GESTO, [
      {tipo:'stato', nome:'prima'},
      {tipo:'pointerdown', bottoni:1},
      {tipo:'pointermove', x:140, y:60, bottoni:1},
      {tipo:'pointerup', x:140, y:60, bottoni:0},
      {tipo:'stato', nome:'dopo'},
    ]);
    assert.equal(D.errore, null, 'preparazione gesto: ' + D.errore);
    assert.equal(D.stati.dopo.p1p, D.stati.prima.p1p, 'un disegno bloccato non si sposta');
    assert.equal(D.stati.dopo.p1t, D.stati.prima.p1t, 'un disegno bloccato non si sposta');
    assert.notEqual(D.stati.dopo.viewEnd, D.stati.prima.viewEnd,
      'trascinando un disegno bloccato la vista si sposta (pan)');
    assert.deepEqual(errori, [], 'nessun errore di pagina');
  } finally { await browser.close(); }
});

// Trendline con due estremi distinti: la MANIGLIA di un estremo ridimensiona (l'altro estremo
// resta dov'è), il CORPO sposta tutto. Richiesta del proprietario del 7 dicembre 2026: «le
// maniglie dei disegni per il ridimensionamento non funzionano più».
const PREPARA_TREND = `(function(){
  var t0 = Date.now() - 200*60000, p = 4161, R = [], i;
  for(i=0;i<200;i++){
    var o=p, c=p+Math.sin(i/7)*2;
    R.push({date:new Date(t0+i*60000).toISOString(),open:o,high:Math.max(o,c)+1,low:Math.min(o,c)-1,close:c,volume:10});
    p=c;
  }
  rows=R; baseRows=R; idx=R.length-1; viewEnd=R.length; currentAssetKey='XAUUSD';
  if(typeof rowsAssetKey!=='undefined') rowsAssetKey='XAUUSD';
  liveModeActive=false; liveReplayActive=false;
  visibleCount=200; positionsVisible=false;
  viewPriceLo=4090; viewPriceHi=4250; priceZoomFactor=1; followLatest=false;
  trades=[]; positions=[]; pendingOrders=[]; active=null; posSelezionata=null;
  drawings=[]; drawTool='cursor'; pendingDrawing=null; placingStep=0; selectedDrawing=null;
  shapeDrag=null; drawingPanClickCandidate=null; tradeLevelArmata=null;
  try{ setDrawTool('cursor'); }catch(e){}
  var t20=Date.parse(R[20].date), t100=Date.parse(R[100].date);
  var d={id:'t1',type:'trendline',p1:{time:t20,price:4095},p2:{time:t100,price:4205},
         color:'#3ea6ff',lineWidth:2,locked:false,hidden:false};
  drawings.push(d);
  try{ draw(); }catch(e){}
  if(!window.__capPatch){
    const a=Element.prototype.setPointerCapture;
    const b=Element.prototype.releasePointerCapture;
    Element.prototype.setPointerCapture=function(){try{return a&&a.apply(this,arguments);}catch(e){}};
    Element.prototype.releasePointerCapture=function(){try{return b&&b.apply(this,arguments);}catch(e){}};
    window.__capPatch=true;
  }
  return true;
})()`;

test('maniglia di un estremo: ridimensiona (l\'altro estremo resta fermo)', async () => {
  const {browser, pagina, errori} = await apriApp({larghezza:1300, altezza:850});
  try{
    await pagina.evaluate(PREPARA_TREND);
    const r = await pagina.evaluate(() => {
      const g = chartGeometry();
      const d = drawings[0];
      const chart = document.getElementById('chart');
      const fire = (t,cx,cy,bottoni) => chart.dispatchEvent(new PointerEvent(t,{clientX:cx,clientY:cy,
        bubbles:true,cancelable:true,composed:true,pointerType:'mouse',pointerId:7,button:0,
        buttons:bottoni||0,isPrimary:true}));
      // click sul CORPO: seleziona (senza muovere niente)
      const xCorpo=g.rect.left+(g.xFromTime(d.p1.time)+g.xFromTime(d.p2.time))/2;
      const yCorpo=g.rect.top+(g.y(d.p1.price)+g.y(d.p2.price))/2;
      fire('pointerdown',xCorpo,yCorpo,1); fire('pointerup',xCorpo,yCorpo,0);
      const dopoSelezione = {sel:(selectedDrawing?selectedDrawing.id:null),
                             p1t:d.p1.time,p1p:d.p1.price,p2t:d.p2.time,p2p:d.p2.price};
      // ora la maniglia dell'estremo p2: si afferra e si trascina
      const xM=g.rect.left+g.xFromTime(d.p2.time), yM=g.rect.top+g.y(d.p2.price);
      fire('pointerdown',xM,yM,1);
      fire('pointermove',xM-60,yM+70,1);
      fire('pointerup',xM-60,yM+70,0);
      return {dopoSelezione,
              handle:{p1t:d.p1.time,p1p:d.p1.price,p2t:d.p2.time,p2p:d.p2.price},
              drag:!!shapeDrag};
    });
    assert.equal(r.dopoSelezione.sel, 't1', 'il click sul corpo seleziona la trendline');
    assert.equal(r.handle.p1t, r.dopoSelezione.p1t, 'trascinando la maniglia di p2, p1 resta fermo');
    assert.equal(r.handle.p1p, r.dopoSelezione.p1p, 'trascinando la maniglia di p2, p1 resta fermo');
    assert.notEqual(r.handle.p2p, r.dopoSelezione.p2p,
      'la maniglia di p2 deve RIDIMENSIONARE il disegno (prezzo di p2 cambiato)');
    assert.equal(r.drag, false, 'al rilascio il trascinamento si chiude');
    assert.deepEqual(errori, [], 'nessun errore di pagina');
  } finally { await browser.close(); }
});

test('Ctrl+Z annulla lo spostamento del disegno e Ctrl+Y lo ripristina', async () => {
  const {browser, pagina, errori} = await apriApp({larghezza:1300, altezza:850});
  try{
    await pagina.evaluate(PREPARA);
    const r = await pagina.evaluate(() => {
      const g = chartGeometry();
      const d = drawings[0];
      const x = g.rect.left + g.xFromTime(d.p1.time), y = g.rect.top + g.y(d.p1.price);
      const chart = document.getElementById('chart');
      const fire = (t,cx,cy,bottoni) => chart.dispatchEvent(new PointerEvent(t,{clientX:cx,clientY:cy,
        bubbles:true,cancelable:true,composed:true,pointerType:'mouse',pointerId:7,button:0,
        buttons:bottoni||0,isPrimary:true}));
      const tasto = (tasto,ctrl) => document.dispatchEvent(new KeyboardEvent('keydown',
        {key:tasto,ctrlKey:!!ctrl,bubbles:true,cancelable:true}));
      const leggi = () => ({p1t:drawings[0].p1.time, p1p:drawings[0].p1.price});
      fire('pointerdown',x,y,1); fire('pointerup',x,y,0);            // seleziona
      const prima = leggi();
      fire('pointerdown',x,y,1); fire('pointermove',x+120,y+40,1); fire('pointerup',x+120,y+40,0);
      const spostato = leggi();
      tasto('z',true);   const annullato = leggi();
      tasto('y',true);   const ripetuto = leggi();
      return {prima, spostato, annullato, ripetuto};
    });
    assert.notEqual(r.spostato.p1t, r.prima.p1t, 'il disegno si deve essere spostato');
    assert.equal(r.annullato.p1t, r.prima.p1t, 'Ctrl+Z deve riportare il disegno dov\'era');
    assert.equal(r.annullato.p1p, r.prima.p1p, 'Ctrl+Z deve riportare il disegno dov\'era');
    assert.equal(r.ripetuto.p1t, r.spostato.p1t, 'Ctrl+Y deve riapplicare lo spostamento');
    assert.equal(r.ripetuto.p1p, r.spostato.p1p, 'Ctrl+Y deve riapplicare lo spostamento');
    assert.deepEqual(errori, [], 'nessun errore di pagina');
  } finally { await browser.close(); }
});