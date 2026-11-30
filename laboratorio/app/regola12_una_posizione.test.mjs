// v2.2.146 - REGOLA §12 NELLE APERTURE DEMO DELL'APP + sessioni in ora locale.
// Misura il comportamento: una posizione per strategia+asset+direzione, anche se il segnale
// arriva da un altro timeframe o da un'altra finestra; multiple solo con scaletta TP dichiarata.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  window.__c = {ordini: [], modifica: [], chiusure: []};
  window.placeRealMt5Order = (dir, op) => { window.__c.ordini.push([dir, op]); return 70000 + window.__c.ordini.length; };
  window.fetchMt5WithTimeout = async (p, o) => {
    window.__c.modifica.push({path: p, body: JSON.parse((o && o.body) || '{}')});
    return {ok: true, status: 200};
  };
  window.closeMt5PositionReal = async (pos, motivo) => { window.__c.chiusure.push({ticket: pos.mt5Ticket, motivo}); return true; };
  mt5Connected = true; liveModeActive = true; liveReplayActive = false;
  mt5AccountInfo = {login: 123456, server: 'Demo-Demo', reale: false, balance: 10000};
  fblGestioneDemoOn = true;
  fblSaleDemoFatte = {};
  fblGestioneDemoFatte = new Set();
  fblGestioneDemoJournal = [];
  Object.keys(fblSaleDemoTicketMeta).forEach(k => { delete fblSaleDemoTicketMeta[k]; });
  try { localStorage.removeItem('fbl_sale_demo_aperte'); } catch (e) {}
  positions = []; currentAssetKey = 'XAUUSD';
};

const VOCE = (extra = {}) => ({
  id: 'seg-A', ombraId: 'seg-A', confidenza: 'alta', rischio: 0.5,
  formazione: 'Valid BOS Pullback', tf: 'M5', barra: '2026-11-30T15:00:00Z',
  segnale: {strumento: 'XAUUSD', direzione: 'BUY', entrata: 3650,
    stop_loss: 3625, take_profit: [3700]},
  ...extra
});

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const VOCE = ${VOCE.toString()};
`;

test('1. lo stesso indicatore su un altro timeframe non apre una seconda posizione', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var a=fblSaleInviaDemo(VOCE());
      await new Promise(function(res){setTimeout(res,40);});
      // Cio' che fa il ponte dopo la conferma: la posizione compare fra le aperte (tutte le
      // finestre la vedono, perche' arriva da /positions).
      if(window.__c.ordini.length)positions.push({id:'p1',mt5Ticket:70001,asset:'XAUUSD',side:'BUY',
        entry:3650,sl:3625,tp:3700,lots:0.01,demoGestione:true,origine:'demo_sale'});
      var b=fblSaleInviaDemo(VOCE({id:'seg-B',ombraId:'seg-B',tf:'M15',barra:'2026-11-30T15:15:00Z'}));
      return {a:a,b:b,ordini:window.__c.ordini.length,motivo:fblSaleDemoMotivoUltimo};
    })()`);
    assert.equal(r.a, true, JSON.stringify(r));
    assert.equal(r.b, false, 'il secondo ordine deve essere bloccato: ' + r.motivo);
    assert.equal(r.ordini, 1, JSON.stringify(r));
    assert.match(r.motivo, /regola 12/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. la guardia vede anche le aperture delle altre finestre (localStorage condiviso)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      var chiave=fblSaleDemoChiaveStrategia(VOCE(),'XAUUSD','BUY');
      localStorage.setItem('fbl_sale_demo_aperte',JSON.stringify(
        [{chiave:chiave,ticket:600001,asset:'XAUUSD',strategia:'Valid BOS Pullback',at:Date.now()}]));
      var a=fblSaleInviaDemo(VOCE());
      return {a:a,ordini:window.__c.ordini.length,motivo:fblSaleDemoMotivoUltimo};
    })()`);
    assert.equal(r.a, false);
    assert.equal(r.ordini, 0);
    assert.match(r.motivo, /regola 12/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. con posizione gia aperta dello stesso indicatore: nessun doppione', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      positions=[{id:'p1',mt5Ticket:800001,asset:'XAUUSD',side:'BUY',entry:3650,sl:3625,tp:3700,
        lots:0.01,demoGestione:true,origine:'demo_sale'}];
      // Aperta da un'altra finestra: qui non c'e' la meta, ma il registro condiviso la conosce.
      localStorage.setItem('fbl_sale_demo_aperte',JSON.stringify(
        [{chiave:fblSaleDemoChiaveStrategia(VOCE(),'XAUUSD','BUY'),ticket:800001,
          asset:'XAUUSD',strategia:'Valid BOS Pullback',at:Date.now()}]));
      var a=fblSaleInviaDemo(VOCE());
      return {a:a,ordini:window.__c.ordini.length,motivo:fblSaleDemoMotivoUltimo};
    })()`);
    assert.equal(r.a, false);
    assert.equal(r.ordini, 0);
    assert.match(r.motivo, /regola 12/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. scaletta TP dichiarata: la seconda apertura e ammessa', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      positions=[{id:'p1',mt5Ticket:800002,asset:'XAUUSD',side:'BUY',entry:3650,sl:3625,tp:3700,
        lots:0.01,demoGestione:true,origine:'demo_sale'}];
      var voce=VOCE({segnale:{strumento:'XAUUSD',direzione:'BUY',entrata:3650,
        stop_loss:3625,take_profit:[3700],
        tpSteps:[{tp:3700},{tp:3750}]}});
      var a=fblSaleInviaDemo(voce);
      return {a:a,ordini:window.__c.ordini.length,motivo:fblSaleDemoMotivoUltimo};
    })()`);
    assert.equal(r.a, true, JSON.stringify(r));
    assert.equal(r.ordini, 1, JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. strategia DIVERSSA sullo stesso asset non e bloccata (rego la 12 parla di coppia)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      positions=[{id:'p1',mt5Ticket:800003,asset:'XAUUSD',side:'BUY',entry:3650,sl:3625,tp:3700,
        lots:0.01,demoGestione:true,origine:'demo_sale'}];
      fblSaleDemoTicketMeta['800003']={saleDemo:true,strategiaNome:'Sweeps IFVG',asset:'XAUUSD'};
      var a=fblSaleInviaDemo(VOCE());
      return {a:a,ordini:window.__c.ordini.length,motivo:fblSaleDemoMotivoUltimo};
    })()`);
    assert.equal(r.a, true, JSON.stringify(r));
    assert.equal(r.ordini, 1, JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. sessioni di default in ORA LOCALE ROMA, non in UTC', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      try{ localStorage.removeItem(FBL_BOT_IMPOSTAZIONI_CHIAVE); }catch(e){}
      fblBotCache=null;
      var d=fblBotDati();
      return {sydney:d.sessioni.sydney,tokyo:d.sessioni.tokyo,londra:d.sessioni.londra,
        newyork:d.sessioni.newyork,dst:d.sessioni.dst};
    })()`);
    assert.equal(r.sydney, '01:00-08:00');
    assert.equal(r.tokyo, '02:00-09:00');
    assert.equal(r.londra, '09:00-16:00');
    assert.equal(r.newyork, '14:30-00:00');
    assert.match(r.dst, /LOCALE/i);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});