// Click sul grafico non deve saltare in zona morta quando il confine di autosegui
// non e' disponibile (fblConfineAutosegui()=0) ma la vista e' comunque trattenuta
// da maxViewEnd() (mercato chiuso, followLatest acceso). Punto 31 LISTA MAIN (B1).
//
// Misura: stessa scena del test zona_morta (mercato chiuso, coda dati dopo chiusura),
// ma con fblConfineAutosegui() forzata a 0 per simulare la divergenza tra fonti.
// Prima della cura: freezeViewIfNeeded() non riallineava viewEnd (perche' guardava
// solo fblConfineAutosegui()>0), poi spegneva followLatest e la finestra saltava
// dalla fine visiva (candela aperta) alla fine dati (zona oltre chiusura).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  if (!window.__NOW_VERO) window.__NOW_VERO = Date.now;
  window.__NOW_OFF = Date.UTC(2026, 10, 8, 23, 0, 0) - window.__NOW_VERO.call(Date);
  Date.now = () => window.__NOW_VERO.call(Date) + window.__NOW_OFF;
  const VEN = Date.UTC(2026, 10, 6, 20, 0, 0);
  rows = [];
  baseRows = [];
  let p = 4100;
  for (let i = 0; i < 120; i++) {
    const t = VEN + i * 60000;
    const o = p;
    const c = p + Math.sin(i / 7) * 2;
    rows.push({date: new Date(t).toISOString(), open: o, high: Math.max(o, c) + 1,
      low: Math.min(o, c) - 1, close: c, volume: 10});
    p = c;
  }
  for (let i = 0; i < 60; i++) {
    const t = VEN + 120 * 60000 + (i + 1) * 3600000;
    if (t > Date.UTC(2026, 10, 8, 22, 0, 0)) break;
    rows.push({date: new Date(t).toISOString(), open: 4100, high: 4101, low: 4099, close: 4100, volume: 0});
  }
  baseRows = rows.slice();
  idx = rows.length - 1;
  viewEnd = rows.length;
  currentAssetKey = 'XAUUSD';
  csvLibrary = [{id: 'xau', rows}];
  liveModeActive = true;
  liveReplayActive = false;
  mt5Connected = false;
};

test('click non salta in zona morta quando fblConfineAutosegui() e 0 ma la vista e trattenuta', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      (${PREPARA})();
      // Stessa scena mercato chiuso del test esistente.
      orariAsset['XAUUSD'] = {zona: 'UTC', giorni: {mon: [], tue: [], wed: [], thu: [], fri: ['00:00 - 22:00'], sat: [], sun: []},
        stato: 'CLOSED', letto: Date.now()};
      // Divergenza: il confine autosegui non e' disponibile (ritorna 0), ma maxViewEnd()
      // limita comunque la vista (mercato chiuso + followLatest). Questo e' il caso che
      // prima faceva saltare la vista al click.
      const __origConfine = fblConfineAutosegui;
      fblConfineAutosegui = () => 0;

      followLatest = true;
      viewEnd = idx; // come dopo "torna all'ultima candela"/caricamento
      const prima = getViewWindow().end;
      const maxPrima = maxViewEnd();

      const cv = document.getElementById('chart');
      cv.setPointerCapture = () => {};
      cv.releasePointerCapture = () => {};
      const b = cv.getBoundingClientRect();
      const X = b.left + b.width / 2;
      const Y = b.top + b.height / 2;
      const tocca = (tipo) => cv.dispatchEvent(new PointerEvent(tipo, {
        pointerId: 3, pointerType: 'mouse', bubbles: true, cancelable: true,
        clientX: X, clientY: Y, button: 0, buttons: 1
      }));
      tocca('pointerdown');
      tocca('pointerup');
      const dopo = getViewWindow().end;
      for (let i = 0; i < 5; i++) {
        tocca('pointerdown');
        tocca('pointerup');
      }
      const dopo5 = getViewWindow().end;

      fblConfineAutosegui = __origConfine;
      return {prima, dopo, dopo5, idx, rows: rows.length, viewEnd, maxPrima};
    })()`);
    assert.ok(r.prima < r.idx,
      'precondizione: la vista deve essere trattenuta prima del click: ' + JSON.stringify(r));
    assert.equal(r.dopo, r.prima,
      'click non deve spostare la vista in zona morta: ' + JSON.stringify(r));
    assert.equal(r.dopo5, r.prima,
      'click ripetuti non devono spostare la vista: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally {
    await browser.close();
  }
});
