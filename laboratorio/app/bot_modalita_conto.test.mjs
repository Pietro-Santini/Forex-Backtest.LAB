import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('pannello bot: modalità conto libero/challenge, campi visibili e config persistita', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      localStorage.removeItem('fbl_bot_auto_impostazioni');
      fblBotSettingsRender();
      const box = document.querySelector('[data-settings-panel="bot"]');
      const modalita = box && box.querySelector('#fblBotContoModalita');
      const challengeBox = box && box.querySelector('#fblBotContoChallengeBox');
      if (!modalita || !challengeBox) return {trovato:false};
      const iniziale = {modalita: modalita.value, visibile: getComputedStyle(challengeBox).display !== 'none'};
      modalita.value = 'challenge';
      modalita.dispatchEvent(new Event('change', {bubbles:true}));
      const dopoChallenge = {modalita: modalita.value, visibile: getComputedStyle(challengeBox).display !== 'none'};
      const set=(id,v)=>{ const el=document.getElementById(id); el.value=String(v); el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); };
      set('fblBotContoTipo','two_step');
      set('fblBotContoTarget',8);
      set('fblBotContoDdGiorno',3);
      set('fblBotContoDdTotale',6);
      set('fblBotContoMaxPos',4);
      set('fblBotContoMargineMax',50);
      set('fblBotContoRischioOp',0.25);
      await new Promise(res=>setTimeout(res, 500));
      const salvato = JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni') || 'null');
      fblBotCache = null;
      fblBotSettingsRender();
      const dopoReload = {
        modalita: document.getElementById('fblBotContoModalita').value,
        tipo: document.getElementById('fblBotContoTipo').value,
        target: Number(document.getElementById('fblBotContoTarget').value),
        ddg: Number(document.getElementById('fblBotContoDdGiorno').value),
        ddt: Number(document.getElementById('fblBotContoDdTotale').value),
        maxPos: Number(document.getElementById('fblBotContoMaxPos').value),
        margine: Number(document.getElementById('fblBotContoMargineMax').value),
        rischio: Number(document.getElementById('fblBotContoRischioOp').value),
        visibile: getComputedStyle(document.getElementById('fblBotContoChallengeBox')).display !== 'none'
      };
      const m2=document.getElementById('fblBotContoModalita'); m2.value='libero'; m2.dispatchEvent(new Event('change',{bubbles:true}));
      const libero = {modalita:m2.value, visibile:getComputedStyle(document.getElementById('fblBotContoChallengeBox')).display !== 'none'};
      return {trovato:true, iniziale, dopoChallenge, salvatoConto: salvato && salvato.conto, dopoReload, libero};
    })()`);
    assert.equal(r.trovato, true, 'sezione modalità conto presente');
    assert.deepEqual(r.iniziale, {modalita:'libero', visibile:false});
    assert.deepEqual(r.dopoChallenge, {modalita:'challenge', visibile:true});
    assert.equal(r.salvatoConto.modalita, 'challenge');
    assert.equal(r.salvatoConto.tipo_challenge, 'two_step');
    assert.equal(Number(r.salvatoConto.max_daily_drawdown_pct), 3);
    assert.equal(Number(r.salvatoConto.max_total_drawdown_pct), 6);
    assert.equal(Number(r.salvatoConto.max_posizioni_aperte), 4);
    assert.equal(Number(r.salvatoConto.max_margine_pct), 50);
    assert.equal(Number(r.salvatoConto.rischio_per_operazione_pct), 0.25);
    assert.equal(r.dopoReload.modalita, 'challenge');
    assert.equal(r.dopoReload.tipo, 'two_step');
    assert.equal(r.dopoReload.target, 8);
    assert.equal(r.dopoReload.ddg, 3);
    assert.equal(r.dopoReload.ddt, 6);
    assert.equal(r.dopoReload.maxPos, 4);
    assert.equal(r.dopoReload.margine, 50);
    assert.equal(r.dopoReload.rischio, 0.25);
    assert.equal(r.dopoReload.visibile, true);
    assert.deepEqual(r.libero, {modalita:'libero', visibile:false});
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('display drawdown prop firm usa limiti attivi (non hardcoded 5/10)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      localStorage.setItem('fbl_bot_auto_impostazioni', JSON.stringify({conto:{modalita:'challenge',tipo_challenge:'one_step',target_profit_pct:10,max_daily_drawdown_pct:3,max_total_drawdown_pct:6,max_posizioni_aperte:null,max_margine_pct:null,rischio_per_operazione_pct:0.5,fasi:null,stato:'in_corso',fase_corrente:0}}));
      fblBotCache = null;
      fblBotSettingsRender();
      const prev=isPropFirmMode;
      isPropFirmMode = true;
      updatePropFirmDrawdownDisplay(1.5, 2.0, 100, 'test', 'EUR');
      const d = document.getElementById('pfDailyDD')?.textContent;
      const m = document.getElementById('pfMaxDD')?.textContent;
      isPropFirmMode = prev;
      updatePropFirmDrawdownDisplay(NaN,NaN,NaN,'','EUR');
      return {d,m};
    })()`);
    assert.equal(r.d, '1.50% / 3%');
    assert.equal(r.m, '2.00% / 6%');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
