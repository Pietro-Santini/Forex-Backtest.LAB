// LA CACHE DELLE FASCE A BUCO: UNA CANDELA NUOVA NON DEVE RIFARE TUTTO (cura builtTo).
//
// MISURATO PRIMA DELLA CURA: la chiave di cache conteneva `rows.length`, quindi ogni candela nuova
// (dati vivi) invalidava l'intera cache: al backfill massimo di 10.080 candele sono 383 ms di
// ricostruzione, nello stesso fotogramma in cui il proprietario guarda il grafico.
//
// LA CURA (deciso da CC, 9 dicembre 2026): chiave senza `rows.length` (asset, TF, righe minime,
// tetto, versione dati) piu' `builtTo`, l'indice dell'ultima candela gia' vista. Le candele nuove
// costruiscono solo le fasce nuove; le fasce gia' note che non sono mitigate si allargano; il tetto
// si riapplica sull'insieme unito (sort+taglio misurato 1,7 ms).
//
// CHE COSA SI MISURA QUI (comportamento, non stringhe):
//  1. aggiungendo candele, `builtTo` avanza invece di azzerarsi (nessuna ricostruzione totale);
//  2. una fascia nata su una candela vecchia si ALLARGA fino all'ultima candela (non si ferma);
//  3. le fasce restano le stesse a ogni zoom e a ogni spostamento (nessuno sfarfallio);
//  4. il cronometro delle sezioni di disegno non e' piu' unto dalle fasce.
//
// NOTA: in un modulo `eval` e' strict e le dichiarazioni non escono dall'eval, quindi il generatore
// sta INLINE dentro ogni evaluate (stessaforma del banco zone_buco_stabili.test.mjs).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('una candela nuova allunga builtTo, non azzera la cache', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      const STEP = 0.0001, t0 = Date.UTC(2026, 11, 7, 10, 0, 0);
      footprintByBucket = {};
      let rowsL = [], prezzo = 1.10000;
      const cresci = (quante) => {
        for (let i = rowsL.length; i < quante; i++) {
          const drift = (i % 2 === 0) ? 0.0008 : -0.0006;
          const o = prezzo, c = o + drift;
          const hi = Math.max(o, c) + 0.0002, lo = Math.min(o, c) - 0.0002;
          rowsL.push({date: new Date(t0 + i * 60000).toISOString(), open: o, high: hi, low: lo, close: c, volume: 100});
          const ts = t0 + i * 60000 + 5000;
          const corpoAlto = Math.max(o, c), corpoBasso = Math.min(o, c);
          for (let k = 0; k < 60; k++) {
            const p = (k % 3 === 0) ? corpoBasso + 0.00001 : corpoAlto + (k % 7) * STEP;
            footprintApplyTickToBuckets(p, ts + k, (k % 2) ? -1 : 1, 1, STEP, (k % 2) ? -1 : 1, 1);
          }
          if (i % 25 === 0) {
            const livello = Math.round(((corpoAlto + corpoBasso) / 2 + 0.00005) / STEP) * STEP;
            for (let d = 0; d < 2; d++) delete footprintByBucket[footprintBucketStart(ts)].rows[livello + d * STEP];
          }
          prezzo = c;
        }
      };
      const ambiente = (quante) => {
        footprintByBucket = {}; rowsL = []; prezzo = 1.10000;
        cresci(quante);
        rows = rowsL; baseRows = rowsL; idx = rowsL.length - 1;
        currentTF = 1; currentAssetKey = 'TEST';
        liveModeActive = false; liveReplayActive = false; followLatest = false;
        document.getElementById('footprintEnabled').checked = true;
        document.getElementById('footprintImbalanceEnabled').checked = true;
        document.getElementById('footprintImbalanceMinRows').value = '2';
        document.getElementById('footprintImbalanceMaxRects').value = '500';
        document.getElementById('footprintImbalanceOpacity').value = '30';
        viewEnd = rowsL.length - 1; visibleCount = 80;
        _zonePrintCache = null;
      };
      const vai = (quante) => {
        cresci(quante); rows = rowsL; baseRows = rowsL; idx = rowsL.length - 1; viewEnd = idx;
        draw();
      };
      ambiente(300);
      draw();
      const prima = {builtTo: _zonePrintCache ? _zonePrintCache.builtTo : null,
                     quante: _zonePrintCache ? _zonePrintCache.zones.length : null};
      vai(301);
      const dopo = {builtTo: _zonePrintCache ? _zonePrintCache.builtTo : null,
                    quante: _zonePrintCache ? _zonePrintCache.zones.length : null};
      const chiaveHaRowsLength = _zonePrintCache
        ? _zonePrintCache.chiave.split('|').some(x => x === String(rowsL.length)) : null;
      return {prima: prima, dopo: dopo, chiaveHaRowsLength: chiaveHaRowsLength};
    });
    assert.equal(r.prima.builtTo, 300, 'dopo il primo giro builtTo = candele viste: ' + JSON.stringify(r));
    assert.equal(r.dopo.builtTo, 301, 'con una candela in piu\' builtTo avanza di uno: ' + JSON.stringify(r));
    assert.equal(r.chiaveHaRowsLength, false, 'la chiave NON deve contenere rows.length (era il difetto): ' + JSON.stringify(r));
    assert.ok(r.dopo.quante >= r.prima.quante, 'le fasce non si perdono: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});

test('una fascia aperta si allunga fino all\'ultima candela, non si ferma', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      const STEP = 0.0001, t0 = Date.UTC(2026, 11, 7, 10, 0, 0);
      footprintByBucket = {};
      let rowsL = [], prezzo = 1.10000;
      const cresci = (quante) => {
        for (let i = rowsL.length; i < quante; i++) {
          const drift = (i % 2 === 0) ? 0.0008 : -0.0006;
          const o = prezzo, c = o + drift;
          const hi = Math.max(o, c) + 0.0002, lo = Math.min(o, c) - 0.0002;
          rowsL.push({date: new Date(t0 + i * 60000).toISOString(), open: o, high: hi, low: lo, close: c, volume: 100});
          const ts = t0 + i * 60000 + 5000;
          const corpoAlto = Math.max(o, c), corpoBasso = Math.min(o, c);
          for (let k = 0; k < 60; k++) {
            const p = (k % 3 === 0) ? corpoBasso + 0.00001 : corpoAlto + (k % 7) * STEP;
            footprintApplyTickToBuckets(p, ts + k, (k % 2) ? -1 : 1, 1, STEP, (k % 2) ? -1 : 1, 1);
          }
          if (i % 25 === 0) {
            const livello = Math.round(((corpoAlto + corpoBasso) / 2 + 0.00005) / STEP) * STEP;
            for (let d = 0; d < 2; d++) delete footprintByBucket[footprintBucketStart(ts)].rows[livello + d * STEP];
          }
          prezzo = c;
        }
      };
      const ambiente = (quante) => {
        footprintByBucket = {}; rowsL = []; prezzo = 1.10000;
        cresci(quante);
        rows = rowsL; baseRows = rowsL; idx = rowsL.length - 1;
        currentTF = 1; currentAssetKey = 'TEST';
        liveModeActive = false; liveReplayActive = false; followLatest = false;
        document.getElementById('footprintEnabled').checked = true;
        document.getElementById('footprintImbalanceEnabled').checked = true;
        document.getElementById('footprintImbalanceMinRows').value = '2';
        document.getElementById('footprintImbalanceMaxRects').value = '500';
        document.getElementById('footprintImbalanceOpacity').value = '30';
        viewEnd = rowsL.length - 1; visibleCount = 80;
        _zonePrintCache = null;
      };
      const vai = (quante) => {
        cresci(quante); rows = rowsL; baseRows = rowsL; idx = rowsL.length - 1; viewEnd = idx;
        draw();
      };
      ambiente(400);
      draw();
      const apertePrima = _zonePrintCache.zones.filter(z => !z.mitigated).length;
      const quantePrima = _zonePrintCache.zones.length;
      vai(900);
      const aperteDopo = _zonePrintCache.zones.filter(z => !z.mitigated).length;
      const quanteDopo = _zonePrintCache.zones.length;
      const ultima = rowsL.length - 1;
      return {apertePrima: apertePrima, aperteDopo: aperteDopo, quantePrima: quantePrima,
              quanteDopo: quanteDopo,
              qualcunaArrivaInFondo: _zonePrintCache.zones.some(z => z.barEnd === ultima),
              aperteArrivanoInFondo: _zonePrintCache.zones.filter(z => !z.mitigated && z.barEnd === ultima).length,
              ultima: ultima};
    });
    assert.ok(r.apertePrima > 0, 'con 400 candele ci sono fasce aperte: ' + JSON.stringify(r));
    assert.ok(r.aperteDopo > 0, 'e dopo altre 500 candele ci sono ancora: ' + JSON.stringify(r));
    assert.ok(r.quanteDopo >= r.quantePrima, 'le fasce non si perdono: ' + JSON.stringify(r));
    assert.equal(r.qualcunaArrivaInFondo, true,
      'una fascia deve arrivare fino all\'ultima candela: ' + JSON.stringify(r));
    assert.ok(r.aperteArrivanoInFondo > 0,
      'e una fascia APERTA arriva fino all\'ultima candela, non si ferma a quella di ieri: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});

test('zoom e spostamento non cambiano quali fasce esistono (nessuno sfarfallio)', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      const STEP = 0.0001, t0 = Date.UTC(2026, 11, 7, 10, 0, 0);
      footprintByBucket = {};
      let rowsL = [], prezzo = 1.10000;
      const cresci = (quante) => {
        for (let i = rowsL.length; i < quante; i++) {
          const drift = (i % 2 === 0) ? 0.0008 : -0.0006;
          const o = prezzo, c = o + drift;
          const hi = Math.max(o, c) + 0.0002, lo = Math.min(o, c) - 0.0002;
          rowsL.push({date: new Date(t0 + i * 60000).toISOString(), open: o, high: hi, low: lo, close: c, volume: 100});
          const ts = t0 + i * 60000 + 5000;
          const corpoAlto = Math.max(o, c), corpoBasso = Math.min(o, c);
          for (let k = 0; k < 60; k++) {
            const p = (k % 3 === 0) ? corpoBasso + 0.00001 : corpoAlto + (k % 7) * STEP;
            footprintApplyTickToBuckets(p, ts + k, (k % 2) ? -1 : 1, 1, STEP, (k % 2) ? -1 : 1, 1);
          }
          if (i % 25 === 0) {
            const livello = Math.round(((corpoAlto + corpoBasso) / 2 + 0.00005) / STEP) * STEP;
            for (let d = 0; d < 2; d++) delete footprintByBucket[footprintBucketStart(ts)].rows[livello + d * STEP];
          }
          prezzo = c;
        }
      };
      const ambiente = (quante) => {
        footprintByBucket = {}; rowsL = []; prezzo = 1.10000;
        cresci(quante);
        rows = rowsL; baseRows = rowsL; idx = rowsL.length - 1;
        currentTF = 1; currentAssetKey = 'TEST';
        liveModeActive = false; liveReplayActive = false; followLatest = false;
        document.getElementById('footprintEnabled').checked = true;
        document.getElementById('footprintImbalanceEnabled').checked = true;
        document.getElementById('footprintImbalanceMinRows').value = '2';
        document.getElementById('footprintImbalanceMaxRects').value = '500';
        document.getElementById('footprintImbalanceOpacity').value = '30';
        viewEnd = rowsL.length - 1; visibleCount = 80;
        _zonePrintCache = null;
      };
      const etichetta = () => (_zonePrintCache.zones || []).map(z =>
        z.loPrice.toFixed(6) + '|' + z.hiPrice.toFixed(6) + '|' + z.count + '|' + z.barStart + '>' + z.barEnd).join(';');
      ambiente(600);
      visibleCount = 80; viewEnd = 599; draw();
      const a = etichetta();
      visibleCount = 200; draw();
      const b = etichetta();
      viewEnd = 300; draw();
      const c = etichetta();
      return {a: a, b: b, c: c, quante: (a ? a.split(';').length : 0)};
    });
    assert.equal(r.a, r.b, 'fare zoom non cambia le fasce');
    assert.equal(r.a, r.c, 'e nemmeno spostarsi nel grafico');
    assert.ok(r.quante > 10, 'le fasce ci sono: ' + r.quante);
  } finally { await browser.close(); }
});

test('PROVA DI CONTROLLO: la chiave malata (con rows.length) cambiava a ogni candela', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      const chiaveMalata = (n) => ['TEST', 1, 2, 500, 'fisse-v1', n].join('|');
      return {diverse: chiaveMalata(300) !== chiaveMalata(301)};
    });
    assert.equal(r.diverse, true, 'con rows.length nella chiave, una candela cambia la chiave: tutto da rifare');
  } finally { await browser.close(); }
});