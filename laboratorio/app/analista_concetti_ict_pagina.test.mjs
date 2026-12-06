// R39 - CONCETTI ICT DELLA PAGINA: verifica che i concetti ICT applicati nel live
// (FVG, BOS, CHoCH, Order Block, Tunnel, zone chiave) siano prodotti con struttura completa.
// Banco comportamentale: input candele note => oggetti con famiglia/etichetta/A-B/confidenza/motivo.
import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

const SERIE = function (tipo) {
  const t0 = Date.now() - 120 * 60000;
  const R = [];
  for (let i = 0; i < 60; i++) {
    let base = 100 + Math.sin(i / 5) * 0.6;
    if (tipo === 'trend') base = 100 + i * 0.4 + (i % 4 === 0 ? -0.8 : (i % 4 === 2 ? 0.8 : 0));
    let h = base + 0.5, l = base - 0.5, o = base, c = base + 0.1;
    // FVG rialzista: candele 56-58, gap tra max(56) e min(58)
    if (tipo === 'fvg' && i === 56) { h = 100.2; l = 99.4; o = 99.8; c = 100.0; }
    if (tipo === 'fvg' && i === 57) { h = 101.5; l = 100.3; o = 100.2; c = 101.2; }
    if (tipo === 'fvg' && i === 58) { h = 103.6; l = 103.0; o = 103.1; c = 103.3; } // min 103 > max 100.2
    // BOS rialzista
    if (tipo === 'bos' && i === 59) { o = 104; c = 108; h = 108.4; l = 103.8; }
    // BOS + OB: candela 57 ribassista prima del BOS a 59
    if (tipo === 'bosob' && i === 57) { o = 106; c = 104.5; h = 106.2; l = 104.2; }
    if (tipo === 'bosob' && i === 59) { o = 104; c = 108; h = 108.4; l = 103.8; }
    // Tunnel: alternanza minimi/massimi crescenti
    if (tipo === 'tunnel') {
      const fase = i % 6;
      const baseT = 100 + Math.floor(i / 6) * 1.2;
      if (fase === 0) { l = baseT - 0.2; h = baseT + 0.6; o = baseT + 0.4; c = baseT; }
      if (fase === 1) { l = baseT; h = baseT + 1.0; o = baseT + 0.1; c = baseT + 0.8; }
      if (fase === 2) { l = baseT + 0.3; h = baseT + 1.2; o = baseT + 0.9; c = baseT + 0.5; } // massimo
      if (fase === 3) { l = baseT + 0.1; h = baseT + 0.9; o = baseT + 0.7; c = baseT + 0.3; }
      if (fase === 4) { l = baseT - 0.1; h = baseT + 0.7; o = baseT + 0.5; c = baseT + 0.1; } // minimo
      if (fase === 5) { l = baseT + 0.2; h = baseT + 1.1; o = baseT + 0.2; c = baseT + 0.9; }
    }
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

const attesoCampi = (o) => {
  assert.equal(typeof o.famiglia, 'string');
  assert.equal(typeof o.etichetta, 'string');
  assert.equal(typeof o.prezzoA, 'number');
  assert.equal(typeof o.prezzoB, 'number');
  assert.equal(typeof o.tA, 'number');
  assert.equal(typeof o.tB, 'number');
  assert.equal(typeof o.confidenza, 'number');
  assert.equal(typeof o.motivo, 'string');
  assert.ok(o.motivo.length > 10, 'motivo deve spiegare il perché');
  assert.ok(o.tB >= o.tA, 'tB non può essere prima di tA');
};

test('R39-1. FVG rialzista: gap a 3 candele produce oggetto con A<B e motivo', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('fvg'));
    const fvg = a.oggetti.filter(o => o.famiglia === 'fvg');
    assert.equal(fvg.length, 1, JSON.stringify(fvg));
    attesoCampi(fvg[0]);
    assert.match(fvg[0].etichetta, /FVG rialzista/);
    assert.ok(fvg[0].prezzoB > fvg[0].prezzoA);
    assert.match(fvg[0].motivo, /gap non colmato/i);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R39-2. BOS rialzista: chiusura oltre massimo precedenti produce struttura con A/B', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('bos'));
    const bos = a.oggetti.filter(o => o.famiglia === 'bos');
    assert.ok(bos.length >= 1, JSON.stringify(a.oggetti.map(o=>o.famiglia)));
    const b = bos.find(x => /BOS rialzista/.test(x.etichetta));
    assert.ok(b, JSON.stringify(bos));
    attesoCampi(b);
    assert.match(b.motivo, /chiusura .* sopra il massimo/);
    assert.ok(b.confidenza >= 60);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R39-3. Order Block: candela opposta prima del BOS produce zona domanda/offerta', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('bosob'));
    const ob = a.oggetti.filter(o => o.famiglia === 'ob');
    assert.ok(ob.length >= 1, JSON.stringify(a.oggetti.map(o=>o.famiglia)));
    attesoCampi(ob[0]);
    assert.match(ob[0].etichetta, /Order block/);
    assert.ok(ob[0].prezzoB > ob[0].prezzoA, 'zona OB deve avere estensione');
    assert.match(ob[0].motivo, /ultima candela .* prima del BOS/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R39-4. Tunnel: minimi/massimi ordinati producono due bordi (inferiore+superiore)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('tunnel'));
    const tun = a.oggetti.filter(o => o.famiglia === 'tunnel');
    assert.ok(tun.length >= 2, JSON.stringify(tun));
    const inf = tun.find(x => /bordo inferiore/.test(x.etichetta));
    const sup = tun.find(x => /bordo superiore/.test(x.etichetta));
    assert.ok(inf && sup, JSON.stringify(tun.map(x=>x.etichetta)));
    attesoCampi(inf); attesoCampi(sup);
    assert.ok(inf.tB >= inf.tA);
    assert.ok(sup.tB >= sup.tA);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R39-5. Zone chiave: resistenza/supporto/equilibrio sempre presenti con motivo', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(valuta('trend'));
    const zone = a.oggetti.filter(o => o.famiglia === 'zone');
    const nomi = zone.map(o => o.etichetta);
    assert.ok(nomi.some(n => /Resistenza recente/.test(n)), JSON.stringify(nomi));
    assert.ok(nomi.some(n => /Supporto recente/.test(n)), JSON.stringify(nomi));
    assert.ok(nomi.some(n => /Equilibrio/.test(n)), JSON.stringify(nomi));
    for (const z of zone) attesoCampi(z);
    // supporto <= equilibrio <= resistenza
    const sup = zone.find(z => /Supporto recente/.test(z.etichetta));
    const eq = zone.find(z => /Equilibrio/.test(z.etichetta));
    const res = zone.find(z => /Resistenza recente/.test(z.etichetta));
    assert.ok(sup.prezzoA <= eq.prezzoA);
    assert.ok(eq.prezzoA <= res.prezzoA);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('R39-6. nessun concetto inventato su serie laterale senza pattern (no FVG/BOS/OB/tunnel)', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const a = await pagina.evaluate(`(()=>{ const SERIE=${SERIE.toString()}; const PREPARA=${PREPARA.toString()}; PREPARA();
      // laterale piatto
      const t0 = Date.now() - 60*60000;
      const R = []; for (let i=0;i<60;i++) R.push({date:new Date(t0+i*60000).toISOString(),open:100,high:100.5,low:99.5,close:100,volume:10});
      return fblAnalistaCalcola(R,59,{finestra:20,minimo:40});
    })()`);
    const famiglie = a.oggetti.map(o => o.famiglia);
    assert.ok(!famiglie.includes('fvg'), 'FVG non deve comparire senza gap');
    assert.ok(!famiglie.includes('bos'), 'BOS non deve comparire in laterale piatto');
    assert.ok(!famiglie.includes('ob'), 'OB non deve comparire senza BOS');
    assert.ok(!famiglie.includes('tunnel'), 'Tunnel non deve comparire senza swing ordinati');
    // ma le zone base (supporto/resistenza/equilibrio) esistono perché la struttura base c'è
    assert.ok(famiglie.includes('zone'));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
