import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Origine posizioni: manuale solo manuale, BOT e Telegram/Syntra distinti (tabella+trade journal)', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const r = await valuta(pagina, `(() => {
      const manuale = {id:1, asset:'EURUSD', side:'BUY', origin:'MARKET'};
      const botBos = {id:2, asset:'EURUSD', side:'BUY', origin:'BOS_AUTO', bosAuto:true, bosNome:'BOS 15m', autoIndicatore:'bos'};
      const botMotore = {id:3, asset:'XAUUSD', side:'SELL', origin:'MOTORE_AUTO', autoIndicatore:'liquidity_sweep', bosNome:'liquidity_sweep'};
      const tg = {id:4, asset:'EURUSD', side:'BUY', origin:'MARKET', tgSala:'Sala VIP', tgSegnaleId:'s1', tgTpIndice:1};
      const syn = {id:5, asset:'EURUSD', side:'BUY', origin:'MARKET', tgSala:'Syntra · Mario', tgSegnaleId:'s2', tgTpIndice:2};
      const breve = (p)=> (typeof fblEtichettaOrigineBreve==='function'?fblEtichettaOrigineBreve(p):null);
      const badge = (p)=> (typeof fblOrigineBadgeHtml==='function'?fblOrigineBadgeHtml(p):null);
      const j = (p)=> (typeof journalOrigineHtml==='function'?journalOrigineHtml(p):null);
      return {
        manualeBreve: breve(manuale),
        manualeBadge: badge(manuale),
        manualeJournal: j(manuale),
        botBosBreve: breve(botBos),
        botBosBadge: badge(botBos),
        botBosJournal: j(botBos),
        botMotoreBreve: breve(botMotore),
        botMotoreBadge: badge(botMotore),
        botMotoreJournal: j(botMotore),
        tgBreve: breve(tg),
        tgBadge: badge(tg),
        tgJournal: j(tg),
        synBreve: breve(syn),
        synBadge: badge(syn),
        synJournal: j(syn),
      };
    })()`);
    console.log('misura:', JSON.stringify(r));
    // manuale
    assert.equal(r.manualeBreve, 'manuale');
    assert.match(r.manualeBadge, /Manuale/);
    assert.match(r.manualeBadge, /Aperta manualmente da te/);
    assert.match(r.manualeJournal, /Manuale/);
    assert.doesNotMatch(r.manualeJournal, /BOT/);

    // BOT BOS
    assert.match(r.botBosBreve, /BOT/);
    assert.match(r.botBosBadge, /BOT/);
    assert.match(r.botBosBadge, /BOS 15m|bos/i);
    assert.doesNotMatch(r.botBosBadge, /Manuale/);
    assert.match(r.botBosJournal, /BOT/);
    assert.match(r.botBosJournal, /automatico/);

    // BOT motore/analista
    assert.match(r.botMotoreBreve, /BOT/);
    assert.match(r.botMotoreBreve, /Analista/i);
    assert.match(r.botMotoreBadge, /BOT/);
    assert.match(r.botMotoreBadge, /Analista/i);
    assert.doesNotMatch(r.botMotoreBadge, /Manuale/);
    assert.match(r.botMotoreJournal, /BOT/);

    // Telegram
    assert.match(r.tgBreve, /Telegram/);
    assert.match(r.tgBreve, /Sala VIP/);
    assert.match(r.tgBadge, /Sala VIP/);
    assert.match(r.tgBadge, /Telegram/);
    assert.doesNotMatch(r.tgBadge, /Manuale/);
    assert.match(r.tgJournal, /Sala VIP/);
    assert.match(r.tgJournal, /Telegram|TG/);

    // Syntra
    assert.match(r.synBreve, /Syntra/);
    assert.match(r.synBadge, /Syntra/);
    assert.doesNotMatch(r.synBadge, /Manuale/);
    assert.match(r.synJournal, /Syntra|SYN/);
  } finally {
    await browser.close();
  }
});
