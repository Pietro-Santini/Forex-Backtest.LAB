// IL COMMENTO MT5 NON PORTAVA MAI IL NOME DELLA STRATEGIA.
//
// MISURATO (2 dicembre 2026): segnalato dal proprietario con il suo conto demo aperto nel
// browser - 25 posizioni reali e 316 trade di journal, tutti con la strategia "dato non
// disponibile" in ml_post_trade.py. Causa trovata leggendo il percorso vero: le aperture
// automatiche del browser (fblAutoInviaOrdineDemo -> placeRealMt5Order -> POST
// /order/market) non mandavano mai il campo `comment` al ponte, anche se bridge.py lo
// accetta gia' e lo scrive sul deal MT5 (letto per sempre da /history_deals). Ogni ordine
// reale arrivava al broker con l'etichetta generica "ForexBacktestLAB".
//
// Il banco misura il COMPORTAMENTO: placeRealMt5Order VERO (non sostituito), solo fetch
// finto, per leggere il corpo della POST che parte davvero verso /order/market.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = `
  window.__poste = [];
  window.fetch = function (u, op) {
    const url = String(u);
    window.__poste.push({url, metodo: (op && op.method) || 'GET', corpo: op && op.body ? JSON.parse(op.body) : null});
    if (url.indexOf('/order/market') >= 0) {
      return Promise.resolve({ok: true, status: 200, headers: {get: () => null},
        json: async () => ({ticket: 777001, deal: 1, price: 3600, volume: 0.1})});
    }
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null}, json: async () => ({detail: 'n/d'})});
  };
  liveReplayActive = false; currentAssetKey = 'XAUUSD'; mt5AccountInfo = {reale: false};
`;

test('apertura automatica con strategia nota: il commento MT5 porta il nome della strategia', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      await placeRealMt5Order('BUY', {sym: 'XAUUSD', prezzo: 3600, lots: 0.1, sl: 3590, tp: 3620,
        senzaConferma: true, meta: {strategiaNome: 'choch_mss'}});
      const p = __poste.find(x => x.url.indexOf('/order/market') >= 0 && x.url.indexOf('batch') < 0);
      return {corpo: p && p.corpo};
    })()`);
    assert.equal(r.corpo && r.corpo.comment, 'choch_mss',
      'il commento deve portare il nome della strategia dichiarata in meta.strategiaNome: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('click manuale (nessuna strategia dichiarata): commento "Manuale", mai vuoto o inventato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      await placeRealMt5Order('BUY', {sym: 'XAUUSD', prezzo: 3600, lots: 0.1, sl: 3590, tp: 3620, senzaConferma: true});
      const p = __poste.find(x => x.url.indexOf('/order/market') >= 0 && x.url.indexOf('batch') < 0);
      return {corpo: p && p.corpo};
    })()`);
    assert.equal(r.corpo && r.corpo.comment, 'Manuale');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('nome strategia troppo lungo viene tagliato a 31 caratteri (limite MT5)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const nomeLungo = 'una_strategia_con_un_nome_davvero_lunghissimo_oltre_il_limite';
      await placeRealMt5Order('BUY', {sym: 'XAUUSD', prezzo: 3600, lots: 0.1, sl: 3590, tp: 3620,
        senzaConferma: true, meta: {strategiaNome: nomeLungo}});
      const p = __poste.find(x => x.url.indexOf('/order/market') >= 0 && x.url.indexOf('batch') < 0);
      return {lunghezza: p && p.corpo && p.corpo.comment && p.corpo.comment.length, atteso: nomeLungo.slice(0,31)};
    })()`);
    assert.equal(r.lunghezza, 31);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
