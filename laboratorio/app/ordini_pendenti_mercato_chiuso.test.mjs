import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Punto 32: linee entry/TP/SL degli ordini pendenti non visibili a mercato chiuso.

function scenario(opts){
  const o = Object.assign({replay:true, mt5:false, createdAt:'now'}, opts||{});
  return `(function(){
    const t0=Date.UTC(2026,3,10,8,0,0);
    const R=[]; let p=1.1000;
    for(let i=0;i<120;i++){
      const o=p,c=p+(i%2===0?0.0005:-0.0003);
      R.push({date:new Date(t0+i*60000).toISOString(),open:o,high:Math.max(o,c)+0.0004,low:Math.min(o,c)-0.0004,close:c,volume:100});
      p=c;
    }
    csvLibrary=[{id:'x',name:'EURUSD',addedAt:Date.now(),rows:R}];
    rebuildBaseRowsFromLibrary();
    currentAssetKey='EURUSD'; rowsAssetKey='EURUSD';
    liveModeActive=true; liveReplayActive=${o.replay?'true':'false'}; mt5Connected=${o.mt5?'true':'false'};
    masterTime=closeTimeOf(baseRows[baseRows.length-1]);
    currentTF=1; rebuildRows();
    idx=rows.length-1; viewEnd=rows.length-1; followLatest=false; autoFitWidth=false; visibleCount=80;
    const ord={id:999,asset:'EURUSD',side:'BUY',kind:'LIMIT',entry:1.1005,sl:1.0985,tp:1.1045,lots:0.10};
    ${o.createdAt==='now' ? "ord.createdAt=Date.now();" : o.createdAt==='none' ? "" : "ord.createdAt="+Number(o.createdAt)+";"}
    pendingOrders=[ord];
    positions=[]; trades=[];

    const proto=CanvasRenderingContext2D.prototype, origStroke=proto.stroke;
    const origMove=proto.moveTo, origLine=proto.lineTo;
    let cur=null; const lines=[];
    proto.moveTo=function(x,y){ cur={x1:x,y1:y}; return origMove.apply(this,arguments); };
    proto.lineTo=function(x,y){ if(cur){ lines.push({x1:cur.x1,y1:cur.y1,x2:x,y2:y,stroke:String(this.strokeStyle),alpha:+(+this.globalAlpha).toFixed(2),dash:(this.getLineDash?this.getLineDash().slice():[]),lw:this.lineWidth}); cur={x1:x,y1:y}; } return origLine.apply(this,arguments); };
    try{ draw(); }finally{ proto.stroke=origStroke; proto.moveTo=origMove; proto.lineTo=origLine; }
    const orizz=lines.filter(l=>Math.abs(l.y1-l.y2)<0.5 && Math.abs(l.x2-l.x1)>50);
    const tratteggiate=orizz.filter(l=>l.dash.length>0 && String(l.stroke)!=='#ffffff');
    return {tratteggiate:tratteggiate.length, campione:tratteggiate.slice(0,10).map(l=>({y:+l.y1.toFixed(1),stroke:l.stroke,alpha:l.alpha,dash:l.dash,lw:l.lw}))};
  })()`;
}

async function conta(pagina, opts){
  return pagina.evaluate((s) => (0,eval)(s), scenario(opts));
}

test('mercato chiuso, replay live: le linee entry/SL/TP del pending sono disegnate', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const r = await conta(pagina, {replay:true, mt5:false, createdAt:'now'});
    assert.ok(r.tratteggiate >= 3, 'attese >=3 linee pending (entry/sl/tp), trovate '+r.tratteggiate+' '+JSON.stringify(r.campione));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('mercato chiuso, live con MT5 collegato: le linee del pending simulato sono disegnate', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const r = await conta(pagina, {replay:false, mt5:true, createdAt:'now'});
    assert.ok(r.tratteggiate >= 3, 'attese >=3 linee pending (entry/sl/tp), trovate '+r.tratteggiate+' '+JSON.stringify(r.campione));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('mercato chiuso, replay live: pending senza createdAt resta visibile', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const r = await conta(pagina, {replay:true, mt5:false, createdAt:'none'});
    assert.ok(r.tratteggiate >= 3, 'attese >=3 linee pending (entry/sl/tp), trovate '+r.tratteggiate+' '+JSON.stringify(r.campione));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
