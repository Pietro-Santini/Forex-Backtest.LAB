// L'ERRORE DI SALVATAGGIO NON RESTA PIÙ MUTO (2 dicembre 2026).
//
// Il proprietario: «ho salvato, ma la barra di stato non mi mostra nulla... secondo me c'è
// qualche errore di invio, rimane nel browser ma non gira nel ponte». Trovata la causa:
// `fblBotSettingsSalva` è asincrona (aspetta la POST al ponte), ma sia il pulsante "Salva" sia
// il salvataggio automatico la chiamavano dentro un `try{...}catch(e){}` SINCRONO — che non
// vede nessun errore nato dopo il primo `await`: la promessa resta "unhandled rejection",
// invisibile, nessun avviso. Qui si misura che ORA un errore (anche imprevisto, non solo quello
// dichiarato della POST) finisca comunque nella barra di stato, sia dal pulsante sia
// dall'autosave, invece di sparire nel nulla.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('pulsante "Salva": un errore imprevisto in fblBotSettingsSalva finisce nella barra di stato, non nel nulla', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      $('status').textContent = '';
      fblBotSettingsSalva = async () => { throw new Error('rotto apposta per la prova'); };
      document.getElementById('fblBotSalvaBtn').click();
      await new Promise(res => setTimeout(res, 50));
      return {testo: $('status').textContent};
    })()`);
    assert.ok(r.testo.includes('rotto apposta per la prova'),
      'l errore deve arrivare alla barra di stato: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('autosave: un errore imprevisto dopo il debounce finisce nella barra di stato, non nel nulla', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      $('status').textContent = '';
      fblBotSettingsSalva = async () => { throw new Error('rotto apposta per la prova autosave'); };
      fblBotAutosave();
      await new Promise(res => setTimeout(res, 600));   // oltre il debounce di 400ms
      return {testo: $('status').textContent};
    })()`);
    assert.ok(r.testo.includes('rotto apposta per la prova autosave'),
      'l errore dell autosave deve arrivare alla barra di stato: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('controllo: un salvataggio che riesce mostra ancora il messaggio di successo di sempre', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => {
      $('status').textContent = '';
      fblBotSettingsSalva = async () => { $('status').textContent = 'Impostazioni del bot salvate (browser + ponte): restano dopo il riavvio.'; return true; };
      document.getElementById('fblBotSalvaBtn').click();
      await new Promise(res => setTimeout(res, 50));
      return {testo: $('status').textContent};
    })()`);
    assert.ok(r.testo.includes('salvate'));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
