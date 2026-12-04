import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

test('Migrazione strategia storica: assegna solo match certi ed e idempotente', async () => {
  const { browser, pagina } = await apriApp();
  try {
    const out = await pagina.evaluate(() => {
      // prepara ambiente noto
      if (typeof tradeStrategies !== 'undefined') tradeStrategies.length = 0;
      // trade con match certo da meta.nomeStrategia
      const tMeta = { id: 1, result: 'TP', strategy: '', meta: { nomeStrategia: 'Sweep EURUSD' } };
      // trade con match certo da strategiaId noto (regola motore)
      const reg = (typeof FBL_MOTORE_REGOLE !== 'undefined' && Array.isArray(FBL_MOTORE_REGOLE)) ? FBL_MOTORE_REGOLE[0] : null;
      const tId = { id: 2, result: 'SL', strategy: '', strategiaId: reg ? reg.id : 'id_sconosciuto' };
      // trade con bosNome (certo, campo noto)
      const tBos = { id: 3, result: 'TP', strategy: '', bosNome: 'BOS Reversal' };
      // trade ambiguo/senza indizi: non deve essere toccato
      const tAmbiguo = { id: 4, result: 'MANUAL', strategy: '', note: 'chiuso a mano' };
      // trade gia assegnato manualmente: non deve cambiare
      const tManuale = { id: 5, result: 'TP', strategy: 'Mia Strategia' };
      trades.length = 0;
      trades.push(tMeta, tId, tBos, tAmbiguo, tManuale);

      const n1 = fblJournalMigraStrategieStoriche();
      const snap1 = trades.map(t => t.strategy);
      const n2 = fblJournalMigraStrategieStoriche();
      const snap2 = trades.map(t => t.strategy);

      return {
        n1, n2, snap1, snap2,
        regId: reg ? reg.id : null,
        regNome: reg ? reg.nome : null,
        hasSweep: tradeStrategies.includes('Sweep EURUSD'),
        hasBos: tradeStrategies.includes('BOS Reversal')
      };
    });

    assert.equal(out.snap1[0], 'Sweep EURUSD', 'meta.nomeStrategia deve assegnare');
    if (out.regId) {
      assert.equal(out.snap1[1], out.regNome, 'strategiaId noto deve mappare al nome regola');
    } else {
      // senza regole note non deve inventare
      assert.equal(out.snap1[1], '');
    }
    assert.equal(out.snap1[2], 'BOS Reversal', 'bosNome deve assegnare');
    assert.equal(out.snap1[3], '', 'trade ambiguo deve restare vuoto');
    assert.equal(out.snap1[4], 'Mia Strategia', 'strategia gia scelta non va sovrascritta');
    assert.deepEqual(out.snap2, out.snap1, 'idempotente: seconda passata non cambia');
    assert.equal(out.n2, 0, 'seconda passata non deve contare nuove assegnazioni');
    assert.equal(out.hasSweep, true);
    assert.equal(out.hasBos, true);
  } finally {
    await browser.close();
  }
});

test('Bot default: tettoAsset 10 e chiusuraAutomatica ON', async () => {
  const { browser, pagina } = await apriApp();
  try {
    const out = await pagina.evaluate(() => {
      const d = (typeof fblBotDefault === 'function') ? fblBotDefault() : null;
      return {
        tettoAsset: d && d.generale ? d.generale.tettoAsset : null,
        chiusuraAutomatica: d && d.generale ? d.generale.chiusuraAutomatica : null
      };
    });
    assert.equal(out.tettoAsset, 10);
    assert.equal(out.chiusuraAutomatica, true);
  } finally {
    await browser.close();
  }
});
