// R42 - ZONE CHIAVE / OPPORTUNITÀ LIVE: ogni zona deve avere motivo, coordinate e confidenza.
// Banco comportamentale: le zone prodotte dall'analista portano il "perché" (motivo) e A/B.
import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

const SERIE = function (tipo) {
  const t0 = Date.now() - 120 * 60000;
  const R = [];
  for (let i = 0; i < 60; i++) {
    let base = 100 + Math.sin(i / 5) * 0.6;
    let h = base + 0.5, l = base - 0.5, o = base, c = base + 0.1;
    // FVG rialzista per generare anche zona Imbalance/IFVG
    if (tipo === 'fvg' && i === 56) { h = 100.2; l = 99.4; o = 99.8; c = 100.0; }
    if (tipo === 'fvg' && i === 57) { h = 101.5; l = 100.3; o = 100.2; c = 101.2; }
    if (tipo === 'fvg' && i === 58) { h = 103.6; l = 103.0; o = 103.1; c = 103.3; }
    // BOS + OB per generare rottura struttura e rimbalzo OB
    if (tipo === 'bosob' && i === 57) { o = 106; c = 104.5; h = 106.2; l = 104.2; }
    if (tipo === 'bosob' && i === 59) { o = 104; c = 108; h = 108.4; l = 103.8; }
    R.push({ date: new Date(t0 + i * 60000).toISOString(), open: o, high: h, low: l, close: c, volume: 10 });
  }
  return R;
};

const PREPARA = function () {
  rows = SERIE('base'); baseRows = rows; idx = rows.length - 1; viewEnd = rows.length;
  currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  document.getElementById('decimals').value = '2'; fblScadeDecimali();
  liveModeActive = false; liveReplayActive = false; mt5Connected = false;
  try { localStorage.removeItem('fbl_analista_voci'); } catch (e) {}
};

const valuta = (tipo) => `(()=>{ const SERIE=${SERIE.toString()}; const PREPARA=${PREPARA.toString()}; PREPARA();
  return fblAnalistaCalcola(SERIE(${JSON.stringify(tipo)}), 59, {finestra:20,minimo:40});
})()`;

const attesoZona = (z) => {
  assert.equal(z.famiglia, 'zone');
  assert.equal(typeof z.etichetta, 'string');
  assert.equal(typeof z.motivo, 'string');
  assert.ok(z.motivo.length > 10, `zona ${z.etichetta} senza motivo vero`);
  assert.equal(typeof z.prezzoA, 'number');
  assert.equal(typeof z.prezzoB, 'number');
  assert.equal(typeof z.tA, 'number');
  assert.equal(typeof z.tB, 'number');
  assert.ok(z.tB >= z.tA);
  assert.equal(typeof z.confidenza, 'number');
};

test('R42-1. ogni zona ha motivo e coordinate A/B (nessuna zona muta)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('bosob'));
    const zone = a.oggetti.filter(o => o.famiglia === 'zone');
    assert.ok(zone.length >= 3, `attese >=3 zone, trovate ${zone.length}`);
    for (const z of zone) attesoZona(z);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R42-2. zone chiave minime presenti: resistenza, supporto, equilibrio', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('base'));
    const zone = a.oggetti.filter(o => o.famiglia === 'zone');
    const nomi = zone.map(z => z.etichetta);
    assert.ok(nomi.some(n => /Resistenza recente/.test(n)), JSON.stringify(nomi));
    assert.ok(nomi.some(n => /Supporto recente/.test(n)), JSON.stringify(nomi));
    assert.ok(nomi.some(n => /Equilibrio/.test(n)), JSON.stringify(nomi));
    // motivo specifico (non generico)
    const res = zone.find(z => /Resistenza recente/.test(z.etichetta));
    assert.match(res.motivo, /massimo|resistenza/i);
    const sup = zone.find(z => /Supporto recente/.test(z.etichetta));
    assert.match(sup.motivo, /minimo|supporto/i);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R42-3. pattern FVG genera zona Imbalance/IFVG con gap nel motivo', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('fvg'));
    const zone = a.oggetti.filter(o => o.famiglia === 'zone');
    const imb = zone.find(z => /Imbalance|IFVG/.test(z.etichetta));
    assert.ok(imb, JSON.stringify(zone.map(z=>z.etichetta)));
    attesoZona(imb);
    assert.match(imb.motivo, /gap|FVG/i);
    assert.ok(imb.prezzoB > imb.prezzoA, 'imbalance deve avere estensione di prezzo');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R42-4. pattern BOS+OB genera zone Rottura struttura e Order Block/Rimbalzo', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('bosob'));
    const zone = a.oggetti.filter(o => o.famiglia === 'zone');
    const nomi = zone.map(z => z.etichetta);
    const rottura = zone.find(z => /Rottura struttura/.test(z.etichetta));
    const ob = zone.find(z => /Order Block \/ Rimbalzo/.test(z.etichetta));
    assert.ok(rottura, JSON.stringify(nomi));
    assert.ok(ob, JSON.stringify(nomi));
    attesoZona(rottura);
    attesoZona(ob);
    assert.match(rottura.motivo, /BOS|rottura/i);
    assert.match(ob.motivo, /rimbalzo|Order Block/i);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
