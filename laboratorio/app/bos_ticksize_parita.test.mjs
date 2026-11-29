// VALID BOS PULLBACK — il passo dei pip deve venire dal parametro tickSize dell indicatore.
// Voce 8.3.8 (parita' app/ricerca): con tickSize=0.01, liqBufferPips=2 e minimo 2034.168,
// la ricerca dà livello di liquidità 2034.168 - 2*0.01 = 2034.148.
// Misurato prima della cura: l app dà 2033.968 con currentAssetKey='XAUUSD' (pipSizeForAsset
// vale 0,1) e 2034.1678 senza chiave (0,0001), perche' bosPassoBreakEven leggeva
// pipSizeForAsset(currentAssetKey) PRIMA di p.tickSize. Stesso errore sul passo BE:
// 10 pip devono valere 0,1 con tickSize 0,01, non 1,0 (XAUUSD) né 0,001.
//
// SOLO MISURA: rete spenta e WebSocket finti da apriApp, nessuna apertura automatica.

import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Candele deterministiche: il minimo della finestra di lookback e' sempre 2034,168 (indice 4).
// La finestra va da max(0, 11-10)=1 a 11, quindi la barra 0 e' fuori e non conta.
const CANDELE = [
  [2034.500, 2034.700, 2034.400, 2034.600], // 0  fuori finestra
  [2034.600, 2034.800, 2034.500, 2034.700], // 1
  [2034.700, 2034.900, 2034.600, 2034.800], // 2
  [2034.800, 2034.950, 2034.700, 2034.900], // 3
  [2034.900, 2034.950, 2034.168, 2034.500], // 4  MINIMO della finestra
  [2034.500, 2034.750, 2034.450, 2034.700], // 5
  [2034.700, 2034.850, 2034.600, 2034.800], // 6
  [2034.800, 2035.000, 2034.700, 2034.900], // 7
  [2034.900, 2035.100, 2034.800, 2035.000], // 8
  [2035.000, 2035.150, 2034.900, 2035.100], // 9
  [2035.100, 2035.200, 2035.000, 2035.150], // 10
  [2035.150, 2035.300, 2035.100, 2035.250]  // 11
];

// Chiama le FUNZIONI VERE della pagina con i parametri dell indicatore, non con costanti
// ricavate dal banco. `pipAsset` e `minimo` sono prove di controllo sulla premessa.
// `tickSize === null` vuol dire che LA CHIAVE NON C'E' nei parametri, non che vale zero:
// la seconda caso si chiama con tickSize: 0. Entrambi devono cadere sul ripiego.
const MISURA = (tickSize, assetKey) => {
  const campo = (tickSize === null) ? '' : `tickSize: ${tickSize}, `;
  return `(() => {
  currentAssetKey = ${JSON.stringify(assetKey)};
  const R = ${JSON.stringify(CANDELE)}.map((a, i) => ({
    date: new Date(Date.UTC(2024, 0, 1, 0, i, 0)).toISOString(),
    open: a[0], high: a[1], low: a[2], close: a[3], volume: 100
  }));
  rows = R;
  const p = {liqLookback: 10, liqBufferPips: 2, ${campo}bePips1: 10, bePips2: 10};
  return {
    livello: bosTrovaLivelloLiquidita(R, R.length - 1, 1, p),
    passo: bosPassoBreakEven(p),
    be10: bosPipsBreakEven(p, 1),
    minimo: Math.min.apply(null, R.map(r => r.low)),
    asset: currentAssetKey,
    pipAsset: (typeof pipSizeForAsset === 'function') ? pipSizeForAsset(currentAssetKey) : null
  };
})()`;
};

test('tickSize 0.01 su XAUUSD: liquidita 2034.148 e 10 pip di BE valgono 0.1', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(MISURA(0.01, 'XAUUSD'));
    assert.equal(r.minimo, 2034.168, 'premessa: il minimo della finestra deve essere 2034.168, trovato ' + r.minimo);
    assert.equal(r.pipAsset, 0.1, 'premessa: pipSizeForAsset(XAUUSD)=0.1 e non 0.01, trovato ' + r.pipAsset);

    assert.ok(Math.abs(r.livello - 2034.148) < 1e-6,
      'livello di liquidita atteso 2034.168 - 2*0.01 = 2034.148, trovato ' + r.livello);
    assert.ok(Math.abs(r.passo - 0.01) < 1e-12,
      'il passo deve essere il tickSize del parametro (0.01), trovato ' + r.passo);
    assert.ok(Math.abs(r.be10 - 0.1) < 1e-9,
      '10 pip di break-even devono valere 10*0.01 = 0.1, trovato ' + r.be10);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('CONTROLLO: con tickSize diverso il valore segue il parametro, non la chiave dell asset', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    // Stessa chiave XAUUSD (che da' 0.1), ma tickSize 0.05: se il valore segue il parametro,
    // il livello e' 2034.168 - 0.1 = 2034.068 e 10 pip valgono 0.5.
    const r = await pagina.evaluate(MISURA(0.05, 'XAUUSD'));
    assert.equal(r.minimo, 2034.168, 'premessa: il minimo della finestra deve essere 2034.168');
    assert.equal(r.pipAsset, 0.1, 'premessa: la chiave dell asset e la stessa della prova precedente');

    assert.ok(Math.abs(r.livello - 2034.068) < 1e-6,
      'con tickSize 0.05 il livello atteso e 2034.068, trovato ' + r.livello);
    assert.ok(Math.abs(r.passo - 0.05) < 1e-12,
      'il passo deve seguire tickSize 0.05, trovato ' + r.passo);
    assert.ok(Math.abs(r.be10 - 0.5) < 1e-9,
      '10 pip con tickSize 0.05 devono valere 0.5, trovato ' + r.be10);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('RIPIEGO: senza tickSize (o a zero) si usa pipSizeForAsset(XAUUSD) = 0.1', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    // Il ripiego non e' fissato da nessun'altra prova: si misura sia la chiave ASSENTE sia
    // un valore non valido (zero), con la stessa chiave d'asset delle prove precedenti.
    for (const [etichetta, ts] of [['assente', null], ['zero', 0]]) {
      const r = await pagina.evaluate(MISURA(ts, 'XAUUSD'));
      const msg = 'tickSize ' + etichetta + ': ';
      assert.equal(r.minimo, 2034.168, msg + 'premessa: minimo finestra 2034.168, trovato ' + r.minimo);
      assert.equal(r.pipAsset, 0.1, msg + 'premessa: pipSizeForAsset(XAUUSD)=0.1, trovato ' + r.pipAsset);

      assert.ok(Math.abs(r.livello - 2033.968) < 1e-6,
        msg + 'livello atteso 2034.168 - 2*0.1 = 2033.968, trovato ' + r.livello);
      assert.ok(Math.abs(r.passo - 0.1) < 1e-12,
        msg + 'il ripiego deve dare il pip dell asset (0.1), trovato ' + r.passo);
      assert.ok(Math.abs(r.be10 - 1) < 1e-9,
        msg + '10 pip di break-even devono valere 10*0.1 = 1, trovato ' + r.be10);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
