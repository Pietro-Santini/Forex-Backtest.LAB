// INTERRUTTORE VISIBILE "periodo di osservazione" (2 dicembre 2026).
//
// Il proprietario ha chiesto come si accorge del confronto Python/browser senza leggere un
// JSON a mano: ora c'e' un controllo nel pannello delle impostazioni dell'indicatore
// (fblMotoreAutoSezione) che accende/spegne `fblMotoreConfig().segnaliCandidatiAttivo`. Qui si
// misura il COMPORTAMENTO del controllo: esiste, parte spento, lo stato si legge e si scrive
// nella stessa configurazione del motore, e sopravvive a una nuova apertura della pagina.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('il controllo esiste, parte spento, e accenderlo scrive segnaliCandidatiAttivo nella configurazione del motore', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      localStorage.removeItem('fbl_motore_auto');
      const box = document.createElement('div');
      fblMotoreAutoSezione({key:'xau_sweep_v2'}, box);
      const inp = box.querySelector('[data-motore-segnali-candidati]');
      if (!inp) return {trovato: false};
      const primaAcceso = inp.checked;
      inp.checked = true;
      inp.dispatchEvent(new Event('change'));
      return {trovato: true, primaAcceso, dopo: fblMotoreConfig().segnaliCandidatiAttivo};
    })()`);
    assert.equal(r.trovato, true, 'il controllo deve esistere nel pannello');
    assert.equal(r.primaAcceso, false, 'parte spento per default (nessuna regressione nei banchi esistenti)');
    assert.equal(r.dopo, true, 'accendendolo si scrive la stessa configurazione che legge fblEsportaSegnaleCandidato');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('lo stato acceso sopravvive a una nuova apertura della pagina', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    await pagina.evaluate(`localStorage.setItem('fbl_motore_auto', JSON.stringify({segnaliCandidatiAttivo: true}))`);
    const r = await pagina.evaluate(`(() => {
      const box = document.createElement('div');
      fblMotoreAutoSezione({key:'xau_sweep_v2'}, box);
      const inp = box.querySelector('[data-motore-segnali-candidati]');
      return {acceso: inp && inp.checked};
    })()`);
    assert.equal(r.acceso, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
