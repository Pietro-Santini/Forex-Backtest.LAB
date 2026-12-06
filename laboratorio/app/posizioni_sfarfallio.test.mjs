// POSIZIONI APERTE: refresh senza cambiamenti reali non deve ricreare le righe.
//
// Segnalato (punto 34A): "a ogni aggiornamento le righe spariscono e ricompaiono (pannello che
// salta in continuazione), anche senza cambiamenti reali".
// Misura: mettiamo una posizione finta, chiamiamo update() piu' volte senza cambiare nulla, e
// contiamo quante volte i nodi <tr> del tbody vengono sostituiti (remove/add). Se il morph e'
// stabile il conteggio resta 0 e le stesse identita' DOM restano in posto.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('posizioni forex: refresh senza cambiamenti reali non ricrea le righe', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      // Prepara una sessione backtest minimale con una posizione aperta.
      rows = []; baseRows = []; let p = 1.1000;
      const t0 = Date.UTC(2026, 10, 10, 10, 0, 0);
      for (let i = 0; i < 60; i++) {
        const t = t0 + i * 60000, o = p, c = p + 0.0001;
        rows.push({date: new Date(t).toISOString(), open:o, high:c+0.0002, low:o-0.0002, close:c, volume:10});
        p = c;
      }
      baseRows = rows.slice(); idx = rows.length - 1; viewEnd = rows.length;
      currentAssetKey = 'EURUSD';
      liveModeActive = false; liveReplayActive = false; mt5Connected = false;
      // Una posizione finta, stabile.
      positions.length = 0;
      positions.push({
        id: 'p1', side: 'BUY', entry: 1.1000, sl: 1.0950, tp: 1.1100,
        lots: 0.10, marginUsed: 100, asset: 'EURUSD',
        openTime: t0, startTime: t0, rrSl: 1.0950,
        historical: true
      });
      update();

      const tbody = document.getElementById('openPositions');
      if (!tbody) return {err: 'tbody mancante'};
      const primaRighe = Array.from(tbody.querySelectorAll('tr'));
      if (primaRighe.length < 1) return {err: 'nessuna riga', html: tbody.innerHTML};

      // Marca le righe per identita'.
      primaRighe.forEach((tr, i) => { tr.__marca = 'r' + i; });

      // Osserva mutazioni sul tbody.
      let rimosse = 0, aggiunte = 0;
      const obs = new MutationObserver((list) => {
        for (const m of list) {
          if (m.type === 'childList') { rimosse += m.removedNodes.length; aggiunte += m.addedNodes.length; }
        }
      });
      obs.observe(tbody, {childList: true});

      // 5 refresh senza cambiare nulla.
      for (let k = 0; k < 5; k++) update();

      obs.disconnect();
      const dopo = Array.from(tbody.querySelectorAll('tr'));
      const stesseIdentita = dopo.length === primaRighe.length && dopo.every((tr, i) => tr.__marca === 'r' + i);
      return {righePrima: primaRighe.length, righeDopo: dopo.length, rimosse, aggiunte, stesseIdentita};
    })()`);
    assert.equal(r.err, undefined, 'errore setup: ' + JSON.stringify(r));
    assert.equal(r.righePrima, 1, 'mi aspetto 1 riga: ' + JSON.stringify(r));
    assert.equal(r.righeDopo, 1, 'le righe devono restare 1: ' + JSON.stringify(r));
    assert.equal(r.rimosse, 0, 'nessuna riga deve essere rimossa: ' + JSON.stringify(r));
    assert.equal(r.aggiunte, 0, 'nessuna riga deve essere aggiunta: ' + JSON.stringify(r));
    assert.equal(r.stesseIdentita, true, 'le righe devono essere gli stessi nodi DOM: ' + JSON.stringify(r));
    assert.deepEqual(errori.filter(e => !/favicon/i.test(e)), []);
  } finally { await browser.close(); }
});

test('posizioni MT5: refresh senza cambiamenti reali non ricrea le righe', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      rows = []; baseRows = []; let p = 1.1000;
      const t0 = Date.UTC(2026, 10, 10, 10, 0, 0);
      for (let i = 0; i < 60; i++) {
        const t = t0 + i * 60000, o = p, c = p + 0.0001;
        rows.push({date: new Date(t).toISOString(), open:o, high:c+0.0002, low:o-0.0002, close:c, volume:10});
        p = c;
      }
      baseRows = rows.slice(); idx = rows.length - 1; viewEnd = rows.length;
      currentAssetKey = 'EURUSD';
      liveModeActive = false; liveReplayActive = false;
      mt5Connected = true; mt5MonitorOnly = false; mt5PositionsLastOkAt = Date.now();
      mt5RealPositions = [{
        ticket: 12345, symbol: 'EURUSD', side: 'BUY', price_open: 1.1000,
        sl: 1.0950, tp: 1.1100, volume: 0.10, profit: 5.5, swap: -0.2, commission: -1.0,
        price_current: 1.1010, time: Math.floor(t0/1000)
      }];
      // niente posizioni simulate per evitare interferenze
      positions.length = 0;
      update();

      const tbody = document.getElementById('mt5OpenPositions');
      if (!tbody) return {err: 'tbody mancante'};
      const primaRighe = Array.from(tbody.querySelectorAll('tr'));
      if (primaRighe.length < 1) return {err: 'nessuna riga', html: tbody.innerHTML};

      primaRighe.forEach((tr, i) => { tr.__marca = 'r' + i; });
      let rimosse = 0, aggiunte = 0;
      const obs = new MutationObserver((list) => {
        for (const m of list) { if (m.type === 'childList') { rimosse += m.removedNodes.length; aggiunte += m.addedNodes.length; } }
      });
      obs.observe(tbody, {childList: true});
      for (let k = 0; k < 5; k++) update();
      obs.disconnect();
      const dopo = Array.from(tbody.querySelectorAll('tr'));
      const stesseIdentita = dopo.length === primaRighe.length && dopo.every((tr, i) => tr.__marca === 'r' + i);
      return {righePrima: primaRighe.length, righeDopo: dopo.length, rimosse, aggiunte, stesseIdentita};
    })()`);
    assert.equal(r.err, undefined, 'errore setup: ' + JSON.stringify(r));
    assert.equal(r.righePrima, 1, 'mi aspetto 1 riga: ' + JSON.stringify(r));
    assert.equal(r.righeDopo, 1, 'le righe devono restare 1: ' + JSON.stringify(r));
    assert.equal(r.rimosse, 0, 'nessuna riga deve essere rimossa: ' + JSON.stringify(r));
    assert.equal(r.aggiunte, 0, 'nessuna riga deve essere aggiunta: ' + JSON.stringify(r));
    assert.equal(r.stesseIdentita, true, 'le righe devono essere gli stessi nodi DOM: ' + JSON.stringify(r));
    assert.deepEqual(errori.filter(e => !/favicon/i.test(e)), []);
  } finally { await browser.close(); }
});

test('posizioni forex: refresh con prezzo che cambia aggiorna le celle ma riusa le stesse righe', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      rows = []; baseRows = []; let p = 1.1000;
      const t0 = Date.UTC(2026, 10, 10, 10, 0, 0);
      for (let i = 0; i < 60; i++) {
        const t = t0 + i * 60000, o = p, c = p + 0.0001;
        rows.push({date: new Date(t).toISOString(), open:o, high:c+0.0002, low:o-0.0002, close:c, volume:10});
        p = c;
      }
      baseRows = rows.slice(); idx = rows.length - 1; viewEnd = rows.length;
      currentAssetKey = 'EURUSD';
      liveModeActive = false; liveReplayActive = false; mt5Connected = false;
      positions.length = 0;
      for (let n = 0; n < 3; n++) positions.push({
        id: 'p' + n, side: 'BUY', entry: 1.1000, sl: 1.0950, tp: 1.1100,
        lots: 0.10, marginUsed: 100, asset: 'EURUSD',
        openTime: t0 + n*1000, startTime: t0 + n*1000, rrSl: 1.0950, historical: true
      });
      update();
      const tbody = document.getElementById('openPositions');
      const prima = Array.from(tbody.querySelectorAll('tr'));
      prima.forEach((tr, i) => { tr.__marca = String(positions[i].id); });
      const primaTesto = tbody.innerText;
      let removedTR = 0, addedTR = 0;
      const obs = new MutationObserver((list) => {
        for (const m of list) { if (m.type === 'childList') {
          for (const n of m.removedNodes) if (n.nodeName === 'TR') removedTR++;
          for (const n of m.addedNodes) if (n.nodeName === 'TR') addedTR++;
        }}
      });
      obs.observe(tbody, {childList: true});
      // prezzo cambia (cambia P/L/prezzo) ma le posizioni sono le stesse
      for (let k = 0; k < 5; k++) { rows[rows.length-1].close = 1.1060 + k*0.001; update(); }
      obs.disconnect();
      const dopo = Array.from(tbody.querySelectorAll('tr'));
      const stesseIdentita = dopo.length === 3 && dopo.every((tr, i) => tr.__marca === String(positions[i].id));
      return {removedTR, addedTR, righe: dopo.length, stesseIdentita, testoCambiato: tbody.innerText !== primaTesto};
    })()`);
    assert.equal(r.removedTR, 0, 'nessuna riga rimossa durante aggiornamento prezzo: ' + JSON.stringify(r));
    assert.equal(r.addedTR, 0, 'nessuna riga aggiunta durante aggiornamento prezzo: ' + JSON.stringify(r));
    assert.equal(r.righe, 3, 'restano 3 righe: ' + JSON.stringify(r));
    assert.equal(r.stesseIdentita, true, 'stessi nodi DOM (stessa posizione = stessa riga): ' + JSON.stringify(r));
    assert.equal(r.testoCambiato, true, 'il contenuto deve aggiornarsi (P/L/prezzo): ' + JSON.stringify(r));
    assert.deepEqual(errori.filter(e => !/favicon/i.test(e)), []);
  } finally { await browser.close(); }
});
