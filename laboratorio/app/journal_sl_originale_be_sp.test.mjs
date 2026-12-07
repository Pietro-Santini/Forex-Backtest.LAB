import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Posizione chiusa: SL originale visibile in logica, BE/SP distinto, R/R finale su ultimo SL se resta SL', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const r = await valuta(pagina, `(() => {
      // Caso 1: SL spostato a BE (stop profit / break even) -> RR usa rrSl originale, ma livelli distinti
      const beTrade = { entry:100, sl:100.02, slIniziale:99.5, rrSl:99.5, tp:101, result:'BE', beMarkerSl:100.02, side:'BUY' };
      const rrBe = fblRrSlEffettivo(beTrade);
      // Caso 2: SL spostato ma resta stop loss (non BE/SP) -> RR finale usa ultimo SL
      const slMovedTrade = { entry:100, sl:99.8, slIniziale:99.5, rrSl:99.5, tp:101, result:'SL', side:'BUY' };
      const rrSlMoved = fblRrSlEffettivo(slMovedTrade);
      // Caso 3: SL mai mosso
      const plain = { entry:100, sl:99.5, slIniziale:99.5, rrSl:99.5, tp:101, result:'SL', side:'BUY' };
      const rrPlain = fblRrSlEffettivo(plain);
      return { rrBe, rrSlMoved, rrPlain };
    })()`);
    console.log('misura:', JSON.stringify(r));
    assert.equal(r.rrBe, 99.5, 'BE/SP: riferimento RR resta SL originale');
    assert.equal(r.rrSlMoved, 99.8, 'SL spostato ma ancora SL: R/R finale usa ultimo SL');
    assert.equal(r.rrPlain, 99.5, 'SL non mosso: usa originale');
  } finally {
    await browser.close();
  }
});
