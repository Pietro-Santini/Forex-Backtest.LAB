import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

test('Journal: motivo chiusura ha codice breve e spiegazione separata (tooltip/testo)', async () => {
  const { browser, pagina } = await apriApp();
  try {
    const out = await pagina.evaluate(() => {
      return {
        tp: fblJournalMotivoBreve({ result: 'TP' }),
        sl: fblJournalMotivoBreve({ result: 'SL' }),
        be: fblJournalMotivoBreve({ result: 'BE' }),
        sp: fblJournalMotivoBreve({ result: 'SP' }),
        manual: fblJournalMotivoBreve({ result: 'MANUAL' }),
        dettaglio: fblJournalMotivoChiusuraDettaglio({ result: 'SL', note: 'break struttura' })
      };
    });
    assert.equal(out.tp, 'take profit');
    assert.equal(out.sl, 'stop loss');
    assert.equal(out.be, 'break even');
    assert.equal(out.sp, 'stop profit');
    assert.match(out.manual.toLowerCase(), /manual/);
    assert.match(out.dettaglio, /SL/);
    assert.match(out.dettaglio.toLowerCase(), /stop loss/);
  } finally { await browser.close(); }
});

test('Journal: prepopola strategie bot e registra nome strategia', async () => {
  const { browser, pagina } = await apriApp();
  try {
    const out = await pagina.evaluate(() => {
      tradeStrategies.length = 0;
      journalStrategyOptionsDirty = true;
      fblJournalRegistraStrategia('XAU Liquidity Sweep v2');
      const suggerite = (typeof fblJournalStrategieSuggeriteBot === 'function') ? fblJournalStrategieSuggeriteBot() : [];
      refreshJournalStrategyFilterOptions();
      const opts = Array.from(document.querySelectorAll('#journalStrategyFilterSelect option')).map(o => o.textContent || '');
      return {
        hasSweep: tradeStrategies.includes('XAU Liquidity Sweep v2'),
        suggeriteArray: Array.isArray(suggerite),
        opzioniContengonoSweep: opts.some(s => /Liquidity Sweep v2/i.test(s)),
        count: tradeStrategies.length
      };
    });
    assert.equal(out.hasSweep, true);
    assert.equal(out.suggeriteArray, true);
    assert.equal(out.opzioniContengonoSweep, true);
    assert.ok(out.count >= 1);
  } finally { await browser.close(); }
});
