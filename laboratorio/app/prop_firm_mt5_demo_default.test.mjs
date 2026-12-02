// MISURATO (2 dicembre 2026): un conto MT5 Demo normale (nessuna Prop Firm) entrava da solo
// nelle regole Prop Firm Live al collegamento (il default era "acceso"). Le sue posizioni/il
// suo journal finivano nel cassetto 'live_propfirm' invece che 'live': con la Prop Firm spenta
// sembrava tutto sparito. Il banco misura il COMPORTAMENTO: senza nessuna preferenza salvata
// (conto mai visto prima), pfWantsRealMt5() deve rispondere false, e la checkbox del pannello
// deve nascere spenta. Nessun POST e nessun ordine escono dal banco.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('conto MT5 mai visto prima: niente Prop Firm finche non la si sceglie', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      localStorage.removeItem('forex_lab_pf_use_real_mt5');
      return {
        default: pfWantsRealMt5(),
        checkboxDopoInit: document.getElementById('pfUseRealMt5Toggle').checked
      };
    })()`);
    assert.equal(r.default, false, 'senza preferenza salvata, un conto nuovo NON deve entrare in automatico nella Prop Firm');
    assert.equal(r.checkboxDopoInit, false, 'la checkbox deve nascere spenta per un conto mai visto');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('scelta esplicita "acceso" resta salvata e rispettata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      localStorage.setItem('forex_lab_pf_use_real_mt5','1');
      return pfWantsRealMt5();
    })()`);
    assert.equal(r, true, 'una scelta esplicita di accendere deve restare rispettata');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('scelta esplicita "spento" resta salvata e rispettata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      localStorage.setItem('forex_lab_pf_use_real_mt5','0');
      return pfWantsRealMt5();
    })()`);
    assert.equal(r, false);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
