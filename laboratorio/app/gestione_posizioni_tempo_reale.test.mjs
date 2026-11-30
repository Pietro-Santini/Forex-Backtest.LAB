// v2.2.146 — GESTIONE DELLE POSIZIONI IN TEMPO REALE (Fase 3).
// Il banco misura il comportamento: chiusura solo in profitto, scaletta TP dichiarata,
// stop-profit, break-even, trailing, dedup e journal con motivi numerici. Nessun POST vero.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  window.__c = {fetch: [], modifica: [], chiusure: []};
  window.fetchMt5WithTimeout = async (path, op) => {
    window.__c.modifica.push({path, body: JSON.parse((op && op.body) || '{}')});
    return {ok: true, status: 200};
  };
  window.closeMt5PositionReal = async (pos, motivo, opz) => {
    window.__c.chiusure.push({ticket: pos.mt5Ticket, motivo, opz});
    return true;
  };
  mt5Connected = true; liveModeActive = true; liveReplayActive = false;
  mt5AccountInfo = {login: 123456, server: 'Demo-Demo', reale: false, balance: 10000};
  fblGestioneDemoOn = true;
  fblGestioneDemoFatte = new Set();
  fblGestioneDemoJournal = [];
  Object.keys(fblSaleDemoTicketMeta).forEach(k => { delete fblSaleDemoTicketMeta[k]; });
  positions = []; currentAssetKey = 'XAUUSD';
};

const POSIZIONE = (extra = {}) => ({
  id: 'pos-1', mt5Ticket: 555001, asset: 'XAUUSD', side: 'BUY', entry: 41000,
  sl: 40975, tp: 41200, lots: 0.1, demoGestione: true, origine: 'demo_sale',
  prezzo: 41050, profit: 50, swap: 0, commission: 0,
  controlliFalliti: 0, controlliTotali: 22, strutturaValida: true,
  ...extra
});

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const POSIZIONE = ${POSIZIONE.toString()};
`;

async function esegui(pagina, pos, dueGiri = false) {
  return await pagina.evaluate(`(async()=>{ ${SORGENTE}
    PREPARA();
    positions=[POSIZIONE(${JSON.stringify(pos)})];
    var n=await fblGestioneDemoGiro();
    if(${dueGiri ? 'true' : 'false'})n+=await fblGestioneDemoGiro();
    return {n:n, modifica:window.__c.modifica, chiusure:window.__c.chiusure,
      journal:fblGestioneDemoJournal, pl:(typeof fblGestioneDemoPlNetto==='function')?
        fblGestioneDemoPlNetto(positions[0]):null};
  })()`);
}

test('1. P/L netto include swap e doppia commissione, dato mancante resta mancante', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=POSIZIONE({profit:50,swap:-2,commission:-3});
      var b=POSIZIONE({profit:null});
      return {a:fblGestioneDemoPlNetto(a),b:fblGestioneDemoPlNetto(b)};
    })()`);
    assert.equal(r.a, 42, JSON.stringify(r));
    assert.equal(r.b, null);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. struttura rotta in perdita: zero chiusure e proposta journalata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {strutturaValida: false, controlliFalliti: 3, profit: -20, prezzo: 41100});
    assert.equal(r.chiusure.length, 0, JSON.stringify(r));
    assert.equal(r.modifica.length, 0);
    assert.ok(r.journal.some(x => x.azione === 'PROPOSTA_CHIUSURA' && /VIETATA/.test(x.motivoNumerico)), JSON.stringify(r.journal));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. struttura rotta in profitto: una chiusura con motivo numerico', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {strutturaValida: false, controlliFalliti: 3, profit: 60, prezzo: 41100});
    assert.equal(r.chiusure.length, 1, JSON.stringify(r));
    assert.match(r.chiusure[0].motivo, /3\/22/);
    assert.ok(r.journal.some(x => x.azione === 'CHIUSURA_ANTICIPATA'));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. profitto non disponibile: nessuna chiusura automatica', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {strutturaValida: false, controlliFalliti: 3, profit: null, prezzo: 41100});
    assert.equal(r.chiusure.length, 0);
    assert.ok(r.journal.some(x => /dato non disponibile/.test(x.motivoNumerico)), JSON.stringify(r.journal));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. scaletta TP1 dichiarata porta lo stop a break-even', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {prezzo: 41020, profit: 20,
      tpSteps: [{tp: 41010}, {tp: 41030}, {tp: 41060}]});
    assert.equal(r.modifica.length, 1, JSON.stringify(r));
    assert.equal(r.modifica[0].body.sl, 41000);
    assert.ok(r.journal.some(x => x.azione === 'SCALLETA_TP1' && /TP1/.test(x.motivoNumerico)), JSON.stringify(r.journal));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. scaletta TP2 dichiarata porta lo stop a mezzo R', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {prezzo: 41040, profit: 40,
      tpSteps: [{tp: 41010}, {tp: 41030}, {tp: 41060}]});
    assert.equal(r.modifica.length, 1, JSON.stringify(r));
    assert.equal(r.modifica[0].body.sl, 41012.5);
    assert.ok(r.journal.some(x => x.azione === 'SCALLETA_TP2'));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. scaletta letta dal registro del segnale che ha aperto la posizione', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      fblSaleDemoTicketMeta['555001']={tpSteps:[{tp:41010},{tp:41030}]};
      positions=[POSIZIONE({prezzo:41020,profit:20})];
      await fblGestioneDemoGiro();
      return {modifica:window.__c.modifica,journal:fblGestioneDemoJournal};
    })()`);
    assert.equal(r.modifica.length, 1, JSON.stringify(r));
    assert.equal(r.modifica[0].body.sl, 41000);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. un solo target non e una scaletta: nessuna modifica prima di 1R', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {prezzo: 41010, profit: 10, tpSteps: [{tp: 41005}]});
    assert.equal(r.modifica.length, 0, JSON.stringify(r));
    assert.equal(r.chiusure.length, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('9. trailing dichiarato insegue il prezzo a 4R senza allargare lo stop', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {prezzo: 41100, profit: 100, trailing: true});
    assert.equal(r.modifica.length, 1, JSON.stringify(r));
    // R=4, stop = prezzo - (R-1)*r = 41100 - 75 = 41025, sopra il vecchio 40975.
    assert.equal(r.modifica[0].body.sl, 41025);
    assert.ok(r.journal.some(x => x.azione === 'TRAILING_STOP' && /senza allargarlo/.test(x.motivoNumerico)));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('10. trailing non attivo non tocca lo stop', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {prezzo: 41100, profit: 100});
    // A 4R scatta comunque lo stop-profit a 2R (che e' una modifica lecita).
    assert.equal(r.modifica.length, 1, JSON.stringify(r));
    assert.equal(r.modifica[0].body.sl, 41025);
    assert.ok(!r.journal.some(x => x.azione === 'TRAILING_STOP'));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('11. dedup: due giri consecutivi fanno una sola modifica', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {prezzo: 41050, profit: 50}, true);
    assert.equal(r.modifica.length, 1, JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('12. ogni azione ha motivo numerico e P/L nel journal', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await esegui(pagina, {prezzo: 41050, profit: 50,
      tpSteps: [{tp: 41010}, {tp: 41030}]});
    const azioni = r.journal.filter(x => /SCALLETA|STOP_PROFIT|BREAK_EVEN|TRAILING|CHIUSURA/.test(x.azione));
    assert.ok(azioni.length >= 1, JSON.stringify(r.journal));
    for (const a of azioni) {
      assert.ok(a.motivoNumerico && a.motivoNumerico.length > 10, 'motivo mancante: ' + JSON.stringify(a));
      assert.ok(a.at > 0);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
