// L'ORA DI ROMA NON DIPENDE DAL FUSO DEL BROWSER (8.7.26).
//
// MISURATO: `oraDiRoma(15, 0)` (aiuti.mjs, che dentro la pagina usa `romeOffsetMs` dell'app)
// restituisce 1795788000000 — venerdì 27 novembre 2026, 15:00 Europe/Rome = 14:00 UTC — sia con
// TZ=UTC, sia con TZ=Europe/Rome, sia in un contesto Chromium con `timezoneId:'UTC'`.
// Il vecchio modo di costruire l'istante, `new Date().setHours(15,0)`, dava invece un'ora di
// scarto fra i due fusi: chiedeva «le 15» nell'ora della macchina, non in quella di Roma.
//
// Qui si misurano i NUMERI prodotti dall'app in contesti con fusi diversi. L'orologio si fissa a
// una domenica nota: così il risultato non dipende da che giorno si lancia il collaudo, e si
// verifica che «le 15 di oggi» rigiri al venerdì precedente (giorno di mercato).
import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import {apriApp, oraDiRoma, RADICE} from './aiuti.mjs';

// Istante misurato sul PC del proprietario: 2026-11-27T14:00:00Z = 15:00 a Roma (CET, UTC+1).
const VENERDI_1500 = 1795788000000;
// Domenica 29 novembre 2026, 12:00 UTC — 13:00 a Roma, ancora domenica.
const DOMENICA = new Date('2026-11-29T12:00:00Z');

// I contesti aggiuntivi NON devono collegarsi ai ponte vivi del proprietario (vedi apriApp).
// Basta un WebSocket muto: il banco non apre nessuna connessione reale.
const WS_MUTO = () => {
  class WebSocketMuto {
    constructor(url){ this.url=String(url||''); this.readyState=0; this.bufferedAmount=0;
      this.onopen=this.onmessage=this.onerror=this.onclose=null; }
    send(){} close(){ this.readyState=3; }
    addEventListener(){} removeEventListener(){} dispatchEvent(){ return false; }
  }
  WebSocketMuto.CONNECTING=0; WebSocketMuto.OPEN=1; WebSocketMuto.CLOSING=2; WebSocketMuto.CLOSED=3;
  try{ Object.defineProperty(window,'WebSocket',{configurable:true,writable:true,value:WebSocketMuto}); }catch(e){}
};

// `apriApp` non espone `timezoneId`: si riusa il SUO browser e si dichiara il fuso a parte.
// Un browser per prova, come negli altri banchi.
async function apriConFuso(browser, timezoneId) {
  const contesto = await browser.newContext({viewport:{width:1280, height:800}, timezoneId});
  await contesto.addInitScript(WS_MUTO);
  const pagina = await contesto.newPage();
  await pagina.route('**', r => r.request().url().startsWith('file://') ? r.continue() : r.abort());
  await pagina.goto('file://' + path.join(RADICE, 'app.html'), {waitUntil:'domcontentloaded'});
  await pagina.waitForFunction(() => typeof romeOffsetMs === 'function');
  await pagina.evaluate(() => document.querySelectorAll('#auth-check-overlay,.fbModalOverlay').forEach(el => el.style.display='none'));
  await pagina.clock.setFixedTime(DOMENICA);
  return pagina;
}

// Misura l'istante e, separatamente, che giorno e che ora è a Roma: numeri, non stringhe nel codice.
async function misura(pagina) {
  const t = await oraDiRoma(pagina, 15, 0);
  const r = await pagina.evaluate((istante) => {
    const adesso = Date.now();
    const oggiRoma = new Date(adesso + romeOffsetMs(adesso)).getUTCDay();
    const loc = istante + romeOffsetMs(istante);
    return {
      oggiRoma,
      giornoRoma: new Date(loc).getUTCDay(),
      minutiRoma: Math.floor(((loc % 86400000) + 86400000) % 86400000 / 60000),
      scartoRomaMs: romeOffsetMs(istante)
    };
  }, t);
  return {t, ...r};
}

const vecchioSetHours = pagina => pagina.evaluate(() => {
  const d = new Date(); d.setHours(15, 0, 0, 0); return d.getTime();
});

test('contesto Europe/Rome: da domenica, le 15:00 di Roma sono il venerdì 1795788000000', async () => {
  const {browser} = await apriApp({piattaforma:'Windows'});
  try {
    const m = await misura(await apriConFuso(browser, 'Europe/Rome'));
    assert.equal(m.oggiRoma, 0, 'l\'orologio fissato deve essere domenica a Roma');
    assert.equal(m.t, VENERDI_1500, 'oraDiRoma(15,0) deve dare il numero misurato');
    assert.equal(m.giornoRoma, 5, 'deve essere venerdì, non sabato/domenica');
    assert.equal(m.minutiRoma, 900, 'a Roma devono essere le 15:00');
    assert.equal(m.scartoRomaMs, 3600000, 'a novembre Roma è UTC+1');
  } finally { await browser.close(); }
});

test('contesto UTC: lo stesso millisegno e ancora il venerdì, non le 15 UTC della domenica', async () => {
  const {browser} = await apriApp({piattaforma:'Android'});
  try {
    const m = await misura(await apriConFuso(browser, 'UTC'));
    assert.equal(m.oggiRoma, 0, 'anche in UTC, a Roma è domenica');
    assert.equal(m.t, VENERDI_1500, 'il fuso del browser non deve cambiare l\'istante');
    assert.equal(m.giornoRoma, 5, 'deve essere venerdì a Roma');
    assert.equal(m.minutiRoma, 900, 'deve essere 15:00 a Roma');
  } finally { await browser.close(); }
});

test('i due fusi danno lo stesso numero, mentre setHours(15,0) si scosta di un\'ora', async () => {
  const {browser} = await apriApp({piattaforma:'Windows'});
  try {
    const roma = await apriConFuso(browser, 'Europe/Rome');
    const utc = await apriConFuso(browser, 'UTC');
    const [mr, mu] = [await misura(roma), await misura(utc)];
    assert.equal(mr.t, mu.t, 'Europe/Rome e UTC devono dare lo stesso millisegno');
    assert.equal(mu.t - mr.t, 0, 'scarto misurato: zero millisecondi');
    assert.equal(await vecchioSetHours(utc) - await vecchioSetHours(roma), 3600000,
      'il vecchio pattern dava invece un\'ora di scarto fra i due fusi');
  } finally { await browser.close(); }
});
