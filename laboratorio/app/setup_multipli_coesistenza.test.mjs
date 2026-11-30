// v2.2.143 — COESISTENZA DI PIU' SETUP IN FORMAZIONE.
// Prima `st.trade` era uno solo: un nuovo segnale sostituiva il precedente anche se non aveva
// finito di validarsi. Ora ogni setup ha chiave stabile (tempo assoluto + direzione), stato
// proprio, checklist e scadenza dichiarata. Il banco misura la collezione e la navigazione del
// pannello (frecce ◀/▶), non cerca stringhe nel sorgente.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  window.__chiamate = {fetch: [], ordini: []};
  window.fetch = function (u, op) {
    window.__chiamate.fetch.push({url: String(u), metodo: (op && op.method) || 'GET'});
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null},
      json: async () => ({detail: 'banco di prova'})});
  };
  placeRealMt5Order = async (...a) => { window.__chiamate.ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__chiamate.ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__chiamate.ordini.push(['kraken', a]); return {}; };
  fblSetupAttiviRegistro = []; fblSetupIndice = 0;
  document.getElementById('fblPannelloDecisioniBtn').click();
};

const SETUP = (entry, quando,Nome) => ({
  dir: 1, entry, stop: entry - 25, target: entry + 50, entryBar: 100,
  nome: Nome, tf: 'M5', stato: 'in costruzione',
  checklist: Nome === 'Primo' ? {passo_01: {esito: 'ok'}} : {passo_09: {esito: 'fallito'}}
});

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const SETUP = ${SETUP.toString()};
`;

test('1. due setup in formazione su candele diverse coesistono', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={};
      var a=fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
      var b=fblSetupNuovo(st,SETUP(41100,'2026-11-30T04:47:00Z','Secondo'),'2026-11-30T04:47:00Z');
      return {n:st.setupAttivi.length, registro:fblSetupAttiviRegistro.length,
        ida:a&&a.id,idb:b&&b.id,
        contatore:document.getElementById('fblSetupContatore').textContent};
    })()`);
    assert.equal(r.n, 2, 'due setup devono coesistere nello stato dell indicatore');
    assert.equal(r.registro, 2, 'due setup devono essere visibili al pannello');
    assert.notEqual(r.ida, r.idb, 'chiavi distinte per candele distinte');
    assert.equal(r.contatore, '1 / 2');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. il secondo setup NON sovrascrive il primo', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={};
      var a=fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
      st.trade=a;
      fblSetupNuovo(st,SETUP(41100,'2026-11-30T04:47:00Z','Secondo'),'2026-11-30T04:47:00Z');
      st.trade=st.setupAttivi.find(function(x){return x&&!x.closed;})||st.trade;
      return {primo:{entry:st.setupAttivi[0].entry,nome:st.setupAttivi[0].nome,stato:st.setupAttivi[0].stato},
        puntato:st.trade.nome, Registration:st.setupAttivi.length};
    })()`);
    assert.equal(r.primo.nome, 'Primo', 'il primo setup resta intatto');
    assert.equal(r.primo.entry, 41000);
    assert.equal(r.puntato, 'Primo', 'il puntatore resta al setup ancora in validazione');
    assert.equal(r.Registration, 2);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. frecce avanti/indietro: parametri e checklist diversi', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={};
      fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
      fblSetupNuovo(st,SETUP(41100,'2026-11-30T04:47:00Z','Secondo'),'2026-11-30T04:47:00Z');
      fblSetupRender();
      var box=document.getElementById('fblSetupDettaglio');
      var primo=box.textContent;
      document.getElementById('fblSetupSuccBtn').click();
      var secondo=box.textContent;
      var contatore=document.getElementById('fblSetupContatore').textContent;
      document.getElementById('fblSetupPrecBtn').click();
      var diNuovo=box.textContent;
      return {primo:primo,secondo:secondo,contatore:contatore,diNuovo:diNuovo};
    })()`);
    assert.match(r.primo, /41000/); assert.match(r.primo, /Primo/);
    assert.match(r.primo, /1 superati/, 'checklist del primo');
    assert.match(r.secondo, /41100/); assert.match(r.secondo, /Secondo/);
    assert.match(r.secondo, /1 falliti/, 'checklist del secondo');
    assert.equal(r.contatore, '2 / 2');
    assert.equal(r.diNuovo, r.primo, 'la freccia indietro torna al primo');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. con un solo setup le frecce sono disabilitate', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={}; fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
      fblSetupRender();
      return {prec:document.getElementById('fblSetupPrecBtn').disabled,
        succ:document.getElementById('fblSetupSuccBtn').disabled,
        contatore:document.getElementById('fblSetupContatore').textContent};
    })()`);
    assert.equal(r.prec, true); assert.equal(r.succ, true);
    assert.equal(r.contatore, '1 / 1');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. chiusura di uno non cancella l altro', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={};
      var a=fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
      fblSetupNuovo(st,SETUP(41100,'2026-11-30T04:47:00Z','Secondo'),'2026-11-30T04:47:00Z');
      fblSetupChiudi(a.id,'target raggiunto');
      return {registro:fblSetupAttiviRegistro.map(function(x){return x.nome;}),
        primoChiuso:a.closed, stStorico:st.setupAttivi.length,
        dettaglio:document.getElementById('fblSetupDettaglio').textContent};
    })()`);
    assert.equal(r.primoChiuso, true);
    assert.deepEqual(r.registro, ['Secondo'], 'il secondo resta visibile');
    assert.equal(r.stStorico, 2, 'lo storico dei setup non viene cancellato');
    assert.match(r.dettaglio, /Secondo/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. scadenza esplicita dopo 30 barre senza conferma', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={};
      var a=fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
      a.entryBar=10;
      fblSetupApplicaScadenza(st.setupAttivi,10+FBL_SETUP_SCADENZA_BARRE+1);
      return {closed:a.closed,esito:a.exit,stato:a.stato,motivo:a.motivo,
        registro:fblSetupAttiviRegistro.length};
    })()`);
    assert.equal(r.closed, true);
    assert.equal(r.esito, 'SCADENZA');
    assert.equal(r.stato, 'scartato');
    assert.match(r.motivo, /30 barre senza conferma/);
    assert.equal(r.registro, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. nessun POST/ordine e nessun accumulo al refresh', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var st={};
      fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
      fblSetupNuovo(st,SETUP(41100,'2026-11-30T04:47:00Z','Secondo'),'2026-11-30T04:47:00Z');
      var n1=fblSetupAttiviRegistro.length;
      for(var i=0;i<5;i++){
        fblSetupNuovo(st,SETUP(41000,'2026-11-30T04:42:00Z','Primo'),'2026-11-30T04:42:00Z');
        fblSetupRegistroAggiorna(st.setupAttivi);
        fblDecisioniRicarica();
      }
      return {n1:n1,n2:fblSetupAttiviRegistro.length,
        chiamate:window.__chiamate, righe:document.querySelectorAll('#fblDecisioniCorpo tr').length};
    })()`);
    assert.equal(r.n1, 2);
    assert.equal(r.n2, 2, 'refresh e dedup non devono accumulare setup: ' + JSON.stringify(r));
    assert.equal(r.chiamate.ordini.length, 0);
    assert.equal(r.chiamate.fetch.filter(x => x.metodo !== 'GET').length, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
