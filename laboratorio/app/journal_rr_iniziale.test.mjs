import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

test('RR: usa SL iniziale; se SL va a BE/stop profit mantiene RR iniziale; se SL resta in perdita ricalcola', async () => {
  const { browser, pagina } = await apriApp();
  try {
    const out = await pagina.evaluate(() => {
      // setup posizione BUY
      active = { id: 1, side: 'BUY', entry: 100, sl: 99, tp: 102, lots: 1, rrSl: 99 };
      positions = [active];
      previewTradeLevel = null;
      // RR iniziale 1:2
      const rr0 = rrArrotondatoTesto(active.entry, active.rrSl ?? active.sl, active.tp);

      // sposto SL a BE (>= entry) => RR deve restare ancorato a 99
      setTradeLevel('SL', 100);
      const rrBE = rrArrotondatoTesto(active.entry, active.rrSl ?? active.sl, active.tp);
      const slDopoBE = active.sl;
      const rrSlDopoBE = active.rrSl;

      // sposto SL in stop profit (sopra entry) => RR ancora ancorato
      setTradeLevel('SL', 100.5);
      const rrSP = rrArrotondatoTesto(active.entry, active.rrSl ?? active.sl, active.tp);
      const rrSlDopoSP = active.rrSl;

      // sposto SL sotto entry (ancora in perdita, piu stretto) => deve ricalcolare
      setTradeLevel('SL', 99.5);
      const rrLoss = rrArrotondatoTesto(active.entry, active.rrSl ?? active.sl, active.tp);
      const rrSlDopoLoss = active.rrSl;

      return { rr0, rrBE, slDopoBE, rrSlDopoBE, rrSP, rrSlDopoSP, rrLoss, rrSlDopoLoss };
    });
    assert.equal(out.rr0, '1:2');
    assert.equal(out.slDopoBE, 100);
    assert.equal(out.rrSlDopoBE, 99); // mantiene iniziale
    assert.equal(out.rrBE, '1:2');
    assert.equal(out.rrSlDopoSP, 99); // stop profit: mantiene iniziale
    assert.equal(out.rrSP, '1:2');
    assert.equal(out.rrSlDopoLoss, 99.5); // perdita: ricalcola
    assert.equal(out.rrLoss, '1:4');
  } finally { await browser.close(); }
});
