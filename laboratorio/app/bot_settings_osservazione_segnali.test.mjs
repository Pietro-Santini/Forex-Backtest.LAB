// IL CONTROLLO NEL PANNELLO GIUSTO, CON COPIA VERIFICABILE (2 dicembre 2026).
//
// Prima versione: il proprietario non trovava l'interruttore (era nelle impostazioni di un
// singolo indicatore). Spostato nel pannello "🤖 Bot automatico" — ma viveva SOLO in
// localStorage del motore (fbl_motore_auto), mai sincronizzato sul ponte: acceso dal
// proprietario, impossibile verificare da remoto se fosse davvero attivo (causa misurata del
// difetto «risulta sempre 0 segnali»). Ora vive in fblBotDati().generale.segnaliCandidatiAttivo,
// LO STESSO deposito di tutte le impostazioni del bot (FBL_BOT_IMPOSTAZIONI_CHIAVE), con la
// stessa copia autorevole sul ponte (POST /impostazioni-bot) delle altre. Qui si misura che il
// controllo esista nel pannello giusto, parta spento, e scriva/legga quel deposito.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('il controllo e nel pannello "Bot automatico", parte spento, e accenderlo scrive fblBotDati().generale.segnaliCandidatiAttivo', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      localStorage.removeItem('fbl_bot_auto_impostazioni');
      fblBotSettingsRender();
      const box = document.querySelector('[data-settings-panel="bot"]');
      const chk = box && box.querySelector('#fblBotSegnaliCandidatiChk');
      if (!chk) return {trovato: false};
      const primaAcceso = chk.checked;
      chk.checked = true;
      chk.dispatchEvent(new Event('change', {bubbles:true}));
      await new Promise(res => setTimeout(res, 500));   // debounce dell'autosave (400ms)
      return {trovato: true, primaAcceso, dopo: fblBotDati().generale.segnaliCandidatiAttivo};
    })()`);
    assert.equal(r.trovato, true, 'il controllo deve stare nel pannello "Bot automatico", non altrove');
    assert.equal(r.primaAcceso, false);
    assert.equal(r.dopo, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('accenderlo salva una copia nel deposito del bot (lo stesso che va sul ponte), non in un deposito a parte', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      localStorage.removeItem('fbl_bot_auto_impostazioni');
      fblBotSettingsRender();
      const chk = document.querySelector('#fblBotSegnaliCandidatiChk');
      chk.checked = true;
      chk.dispatchEvent(new Event('change', {bubbles:true}));
      await new Promise(res => setTimeout(res, 500));   // debounce dell'autosave (400ms)
      const salvato = JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni') || 'null');
      return {segnaliCandidatiAttivo: salvato && salvato.generale && salvato.generale.segnaliCandidatiAttivo};
    })()`);
    assert.equal(r.segnaliCandidatiAttivo, true, 'deve salvarsi in fbl_bot_auto_impostazioni, lo stesso deposito sincronizzato col ponte');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('riaprendo il pannello con la configurazione già salvata, il controllo risulta spuntato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      localStorage.setItem('fbl_bot_auto_impostazioni', JSON.stringify({generale: {segnaliCandidatiAttivo: true}}));
      fblBotSettingsRender();
      const chk = document.querySelector('#fblBotSegnaliCandidatiChk');
      return {acceso: chk && chk.checked};
    })()`);
    assert.equal(r.acceso, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// "PYTHON DECIDE ED APRE" (2 dicembre 2026): stesso identico pattern di segnaliCandidatiAttivo,
// stesso deposito sincronizzato col ponte. Il proprietario, dopo aver chiesto il periodo di
// osservazione, ha confermato: «quello deve aprire le posizioni» - niente piu' sola
// osservazione, questo controllo accende anche l'invio reale (demo) dal lato Python.
test('il controllo "Python decide ed apre" e nel pannello, parte spento, e accenderlo scrive fblBotDati().generale.decisorePython', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      localStorage.removeItem('fbl_bot_auto_impostazioni');
      fblBotSettingsRender();
      const box = document.querySelector('[data-settings-panel="bot"]');
      const chk = box && box.querySelector('#fblBotDecisorePythonChk');
      if (!chk) return {trovato: false};
      const primaAcceso = chk.checked;
      chk.checked = true;
      chk.dispatchEvent(new Event('change', {bubbles:true}));
      await new Promise(res => setTimeout(res, 500));
      return {trovato: true, primaAcceso, dopo: fblBotDati().generale.decisorePython};
    })()`);
    assert.equal(r.trovato, true, 'il controllo deve stare nel pannello "Bot automatico"');
    assert.equal(r.primaAcceso, false);
    assert.equal(r.dopo, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('"Python decide ed apre": riaprendo il pannello con la configurazione già salvata, risulta spuntato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      localStorage.setItem('fbl_bot_auto_impostazioni', JSON.stringify({generale: {decisorePython: true}}));
      fblBotSettingsRender();
      const chk = document.querySelector('#fblBotDecisorePythonChk');
      return {acceso: chk && chk.checked};
    })()`);
    assert.equal(r.acceso, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
