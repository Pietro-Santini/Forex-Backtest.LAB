import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Pan grafico: drag (movimento) non seleziona disegno/linea; click senza movimento seleziona', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const r = await valuta(pagina, `(() => {
      rows=[]; for(let i=0;i<120;i++) rows.push({time:1700000000+i*60,open:1.1,high:1.105,low:1.095,close:1.1010,date:new Date((1700000000+i*60)*1000).toISOString()});
      viewEnd=rows.length; selectedDrawing=null; drawings=[]; followLatest=false;
      const h={id:'h1',type:'hline',p1:{time:rows[20].time,price:1.1010},p2:{time:rows[100].time,price:1.1010},color:'#3ea6ff',lineWidth:2,locked:false};
      drawings.push(h); draw();

      // CASO 1: movimento > soglia => pan, nessuna selezione
      selectedDrawing=null;
      drawingPanClickCandidate={drawing:h,handle:{type:'body'},x:100,y:100,eraGiaSelezionato:false};
      chartDownXY={x:100,y:100};
      const upDrag = new PointerEvent('pointerup',{pointerId:1,pointerType:'mouse',button:0,clientX:220,clientY:100,bubbles:true,cancelable:true});
      chartEl.dispatchEvent(upDrag);
      const afterDrag = {selId:selectedDrawing?selectedDrawing.id:null, cand:!!drawingPanClickCandidate};

      // CASO 2: click senza movimento => seleziona
      selectedDrawing=null;
      drawingPanClickCandidate={drawing:h,handle:{type:'body'},x:100,y:100,eraGiaSelezionato:false};
      chartDownXY={x:100,y:100};
      const upClick = new PointerEvent('pointerup',{pointerId:1,pointerType:'mouse',button:0,clientX:101,clientY:100,bubbles:true,cancelable:true});
      chartEl.dispatchEvent(upClick);
      const afterClick = {selId:selectedDrawing?selectedDrawing.id:null, cand:!!drawingPanClickCandidate};

      // CASO 3: linea trade (SL/TP) - movimento => non arma
      selectedDrawing=null;
      let armed=null;
      const fakeHit={type:'sl',pos:{id:'p1'}};
      // monkeypatch minime
      const _pronta = window.tradeLevelPronta;
      const _arma = window.tradeLevelArma;
      window.tradeLevelPronta = ()=>false;
      window.tradeLevelArma = (hit)=>{ armed=hit; };
      tradeLinePanClickCandidate={hit:fakeHit,x:200,y:200,ready:false};
      chartDownXY={x:200,y:200};
      const upDragLine = new PointerEvent('pointerup',{pointerId:1,pointerType:'mouse',button:0,clientX:320,clientY:200,bubbles:true,cancelable:true});
      chartEl.dispatchEvent(upDragLine);
      const lineDrag = {armed:!!armed, cand:!!tradeLinePanClickCandidate};

      // CASO 4: linea trade click senza movimento => arma
      armed=null;
      tradeLinePanClickCandidate={hit:fakeHit,x:200,y:200,ready:false};
      chartDownXY={x:200,y:200};
      const upClickLine = new PointerEvent('pointerup',{pointerId:1,pointerType:'mouse',button:0,clientX:201,clientY:200,bubbles:true,cancelable:true});
      chartEl.dispatchEvent(upClickLine);
      const lineClick = {armed:!!armed, cand:!!tradeLinePanClickCandidate};

      window.tradeLevelPronta=_pronta; window.tradeLevelArma=_arma;
      return {afterDrag, afterClick, lineDrag, lineClick};
    })()`);
    console.log('r:', JSON.stringify(r));
    assert.equal(r.afterDrag.selId, null, 'drag su disegno non deve selezionare');
    assert.equal(r.afterDrag.cand, false);
    assert.equal(r.afterClick.selId, 'h1', 'click senza movimento deve selezionare disegno');
    assert.equal(r.afterClick.cand, false);
    assert.equal(r.lineDrag.armed, false, 'drag su linea trade non deve armare/spostare');
    assert.equal(r.lineDrag.cand, false);
    assert.equal(r.lineClick.armed, true, 'click senza movimento deve armare linea trade');
    assert.equal(r.lineClick.cand, false);
  } finally {
    await browser.close();
  }
});
