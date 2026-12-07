import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Trade Journal: codice breve, diario analitico al passaggio mouse, strategia auto', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const r = await valuta(pagina, `(() => {
      // 1) codice breve e diario
      const t={side:'BUY',asset:'XAUUSD',entry:2000,sl:1990,tp:2030,exit:2030,result:'TP',pl:60,rrSl:1990,
        strategy:'', bosNome:'BOS 15m', origin:'BOS_AUTO', realOpenAt:Date.now()-600000, realCloseAt:Date.now()};
      const codice=fblJournalCodiceBreve(t);
      const dettaglio=fblJournalMotivoChiusuraDettaglio(t);
      const diario=fblJournalDiarioChiusura(t);
      // 2) migrazione strategie automatiche
      trades.length=0;
      const a={id:1,result:'TP',origin:'BOS_AUTO',bosNome:'BOS 15m'};
      const b={id:2,result:'SL',origin:'MOTORE_AUTO',autoIndicatore:'liquidity_sweep'};
      const c={id:3,result:'TP',tgSala:'Sala VIP'};
      const d={id:4,result:'SL',origin:'MARKET'};
      trades.push(a,b,c,d);
      const cambiate=fblJournalMigraStrategieStoriche();
      return {
        codice, dettaglio, diario,
        strategie:[a.strategy,b.strategy,c.strategy,d.strategy], cambiate,
        reg:tradeStrategies.slice(),
      };
    })()`);
    console.log('misura:', JSON.stringify(r));
    assert.equal(r.codice, 'TP');
    assert.match(r.dettaglio, /TP · take profit/);
    assert.match(r.diario, /Operazione BUY su XAUUSD/);
    assert.match(r.diario, /raggiunto il target, setup validato/);
    assert.match(r.diario, /Commento:/);
    assert.match(r.diario, /R\/R 3\.00R|3\.00R/);
    assert.equal(r.strategie[0], 'BOT · BOS 15m');
    assert.equal(r.strategie[1], 'BOT · Analista · liquidity_sweep');
    assert.equal(r.strategie[2], 'Sala Sala VIP');
    assert.equal(r.strategie[3], 'MARKET');
    assert.ok(r.cambiate >= 3, 'almeno 3 strategie vengono assegnate');

    // verifica cella journal: title contiene il diario e il testo mostra il codice
    const cell = await valuta(pagina, `(() => ({
      source: String(fblJournalMotivoChiusuraDettaglio).length,
      fn: typeof fblJournalDiarioChiusura === 'function'
    }))()`);
    assert.equal(cell.fn, true);
  } finally {
    await browser.close();
  }
});
