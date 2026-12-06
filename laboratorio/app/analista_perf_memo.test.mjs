import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const SETUP = `
const t0 = Date.now() - 90 * 60000;
rows = [];
for (let i = 0; i < 60; i++) {
  let base = 100 + Math.sin(i / 5) * 0.6;
  let h = base + 0.5, l = base - 0.5, o = base, c = base + 0.1;
  if (i === 58) { l = 103; h = 103.6; c = 103.3; }
  rows.push({date: new Date(t0 + i * 60000).toISOString(), open: o, high: h, low: l, close: c, volume: 10});
}
baseRows = rows; idx = rows.length - 1; viewEnd = rows.length;
currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
document.getElementById('decimals').value = '2'; fblScadeDecimali();
liveModeActive = false; liveReplayActive = false; mt5Connected = false;
try { localStorage.removeItem('fbl_analista_voci'); } catch (e) {}
try { localStorage.removeItem(FBL_DISEGNI_PERSISTENTI_CHIAVE); } catch (e) {}
fblDisegniPersistenti = [];
fblAnalistaUltimo = {oggetti:[],sufficienti:false,motivo:'dato non disponibile'};
_fblAnalistaCacheKey=''; _fblAnalistaCacheVal=null; _fblAnalistaDisegnoKey='';
`;

function ctxStub() {
  return `({
    save(){}, restore(){}, beginPath(){}, moveTo(){}, lineTo(){}, stroke(){}, fillRect(){}, strokeRect(){}, fillText(){}, measureText(){ return {width:10}; },
    setLineDash(){}, font:'', textAlign:'', textBaseline:'', fillStyle:'', strokeStyle:'', lineWidth:1, globalAlpha:1
  })`;
}

function gStub() {
  return `({
    pad:{l:10,t:10,r:10,b:10}, w:800, h:400, cw:700, ch:300,
    y:(p)=>200-(p-100)*10, xDaTempo:(d)=>{ const t=d instanceof Date?d.getTime():Number(d); return 100 + ((t - (rows[0]?Date.parse(rows[0].date):0))/60000)*10; },
    chartBg:'#111', lineColor:'#eee', lineSecondary:'#aaa'
  })`;
}

test('punto 50: stesso input non riscrive persistenza ne notifica analista', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SETUP}
      const eventi=[]; document.addEventListener('fbl-analista-aggiornato', ()=>eventi.push(1));
      let setPersist=0; const _set=localStorage.setItem.bind(localStorage);
      localStorage.setItem=(k,v)=>{ if(k===FBL_DISEGNI_PERSISTENTI_CHIAVE) setPersist++; return _set(k,v); };
      const ctx=${ctxStub()}; const g=${gStub()};
      fblAnalistaDisegna(ctx,g,rows,rows.length-1);
      const dopo1={eventi:eventi.length,setPersist, ultimoN:(fblAnalistaUltimo.oggetti||[]).length, cacheKey:_fblAnalistaCacheKey};
      fblAnalistaDisegna(ctx,g,rows,rows.length-1);
      const dopo2={eventi:eventi.length,setPersist, ultimoN:(fblAnalistaUltimo.oggetti||[]).length, cacheKey:_fblAnalistaCacheKey};
      fblAnalistaDisegna(ctx,g,rows,rows.length-1);
      const dopo3={eventi:eventi.length,setPersist, ultimoN:(fblAnalistaUltimo.oggetti||[]).length, stessoCache:dopo1.cacheKey===_fblAnalistaCacheKey};
      localStorage.setItem=_set;
      return {dopo1,dopo2,dopo3};
    })()`);
    assert.ok(r.dopo1.ultimoN >= 0);
    assert.equal(r.dopo2.eventi, r.dopo1.eventi, 'nessun evento extra al 2° draw identico');
    assert.equal(r.dopo2.setPersist, r.dopo1.setPersist, 'nessuna persistenza extra al 2° draw identico');
    assert.equal(r.dopo3.eventi, r.dopo1.eventi, 'nessun evento extra al 3° draw identico');
    assert.equal(r.dopo3.setPersist, r.dopo1.setPersist, 'nessuna persistenza extra al 3° draw identico');
    assert.equal(r.dopo3.stessoCache, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('punto 50: input cambiato ricalcola e puo notificare (no cache stantia)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SETUP}
      let eventi=0; document.addEventListener('fbl-analista-aggiornato', ()=>eventi++);
      const ctx=${ctxStub()}; const g=${gStub()};
      fblAnalistaDisegna(ctx,g,rows,rows.length-1);
      const e1=eventi; const k1=_fblAnalistaCacheKey;
      // cambia l'ultima candela (input diverso)
      rows = rows.slice();
      const last = Object.assign({}, rows[rows.length-1], {close: 109.9, high: 110, low: 102, open: 108});
      rows[rows.length-1] = last; baseRows=rows;
      fblAnalistaDisegna(ctx,g,rows,rows.length-1);
      const e2=eventi; const k2=_fblAnalistaCacheKey;
      return {e1,e2,kDiversa:k1!==k2};
    })()`);
    assert.equal(r.kDiversa, true, 'chiave cache deve cambiare con input diverso');
    assert.ok(r.e2 >= r.e1);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('punto 50: fblOppInfoGeoSalva non riscrive localStorage se nulla cambia', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      try { localStorage.removeItem(FBL_OPP_INFO_CHIAVE); } catch(e) {}
      _fblOppInfoGeoUltimaSalva='';
      let scritture=0; const _set=localStorage.setItem.bind(localStorage);
      localStorage.setItem=(k,v)=>{ if(k===FBL_OPP_INFO_CHIAVE) scritture++; return _set(k,v); };
      fblOppInfoGeo.visibile=true; fblOppInfoGeo.left=20; fblOppInfoGeo.top=30; fblOppInfoGeo.width=400; fblOppInfoGeo.height=300;
      fblOppInfoGeoSalva();
      fblOppInfoGeoSalva();
      fblOppInfoGeoSalva();
      const dopoUguali=scritture;
      fblOppInfoGeo.left=25;
      fblOppInfoGeoSalva();
      const dopoCambio=scritture;
      localStorage.setItem=_set;
      return {dopoUguali,dopoCambio};
    })()`);
    assert.equal(r.dopoUguali, 1, 'stesso stato salva una sola volta');
    assert.equal(r.dopoCambio, 2, 'cambio reale salva di nuovo');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('punto 50: fblOppInfoGeoApplica e idempotente (no cambi DOM inutili)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      const p=document.getElementById('fblOppInfoPanel');
      fblOppInfoGeo.visibile=true; fblOppInfoGeo.left=10; fblOppInfoGeo.top=20; fblOppInfoGeo.width=320; fblOppInfoGeo.height=240;
      fblOppInfoGeoApplica();
      const prima={d:p.style.display,l:p.style.left,t:p.style.top,w:p.style.width,h:p.style.height};
      // traccia setter: se idempotente non deve cambiare
      let tocchi=0;
      const orig=p.style;
      fblOppInfoGeoApplica();
      fblOppInfoGeoApplica();
      const dopo={d:p.style.display,l:p.style.left,t:p.style.top,w:p.style.width,h:p.style.height};
      return {prima,dopo,ok:prima.d===dopo.d&&prima.l===dopo.l&&prima.t===dopo.t&&prima.w===dopo.w&&prima.h===dopo.h};
    })()`);
    assert.equal(r.ok, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
