// IL CONTROLLO NEL PANNELLO GIUSTO (2 dicembre 2026).
//
// Il proprietario non trovava l'interruttore del periodo di osservazione: era nascosto nelle
// impostazioni di un singolo indicatore, non nel pannello "🤖 Bot automatico" che lui conosce
// (data-settings-panel="bot", vedi fblBotSettingsRender). Qui si misura che il controllo esista
// in QUEL pannello, parta spento, e scriva/legga la STESSA configurazione del motore
// (fblMotoreConfig().segnaliCandidatiAttivo) che fblEsportaSegnaleCandidato legge davvero —
// anche se vive in un deposito diverso da quello delle altre impostazioni del bot
// (FBL_BOT_IMPOSTAZIONI_CHIAVE), apposta per restare il punto unico.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('il controllo e nel pannello "Bot automatico", parte spento, e accenderlo scrive fblMotoreConfig().segnaliCandidatiAttivo', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      localStorage.removeItem('fbl_motore_auto');
      fblBotSettingsRender();
      const box = document.querySelector('[data-settings-panel="bot"]');
      const chk = box && box.querySelector('#fblBotSegnaliCandidatiChk');
      if (!chk) return {trovato: false};
      const primaAcceso = chk.checked;
      chk.checked = true;
      chk.dispatchEvent(new Event('change'));
      return {trovato: true, primaAcceso, dopo: fblMotoreConfig().segnaliCandidatiAttivo};
    })()`);
    assert.equal(r.trovato, true, 'il controllo deve stare nel pannello "Bot automatico", non altrove');
    assert.equal(r.primaAcceso, false);
    assert.equal(r.dopo, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('riaprendo il pannello con la configurazione già accesa, il controllo risulta spuntato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      localStorage.setItem('fbl_motore_auto', JSON.stringify({segnaliCandidatiAttivo: true}));
      fblBotSettingsRender();
      const chk = document.querySelector('#fblBotSegnaliCandidatiChk');
      return {acceso: chk && chk.checked};
    })()`);
    assert.equal(r.acceso, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
