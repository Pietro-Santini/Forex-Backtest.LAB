import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function valuta(pagina, expr) {
  const client = await pagina.context().newCDPSession(pagina);
  const r = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: false });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + ' ' + (r.exceptionDetails.exception?.description||''));
  return r.result.value;
}

test('Audio: toggle suono nuovo segnale sala Telegram silenzia il suono ma non il quadrato', async () => {
  const {browser, pagina} = await apriApp();
  try {
    await pagina.waitForTimeout(1500);
    const r = await valuta(pagina, `(() => {
      const cb = document.getElementById('tgSuonoCheckbox');
      const panel = cb && cb.closest('[data-settings-panel="audio"]');
      const beforeKey = localStorage.getItem('fb_tg_suono_on');
      // spy
      let calls = 0;
      const orig = window.fblSuonaAvvenimento;
      window.fblSuonaAvvenimento = function(){ calls++; return orig ? orig.apply(this, arguments) : undefined; };

      // OFF: salva pref, nessun suono
      if(cb){ cb.checked = false; cb.dispatchEvent(new Event('change', {bubbles:true})); }
      localStorage.setItem('fb_tg_suono_on','0');
      calls = 0;
      try { if(typeof tgSuonaSegnale==='function') tgSuonaSegnale(); } catch(e) { return {error:String(e)}; }
      const callsWhenOff = calls;

      // quadrato: indipendente dal suono (tgAggiornaPulsante non legge la pref suono)
      const alertBtn = document.getElementById('tgAlertBtn');
      const btnExists = !!alertBtn;

      // ON: suona
      if(cb){ cb.checked = true; cb.dispatchEvent(new Event('change', {bubbles:true})); }
      localStorage.setItem('fb_tg_suono_on','1');
      calls = 0;
      try { if(typeof tgSuonaSegnale==='function') tgSuonaSegnale(); } catch(e) { return {error:String(e)}; }
      const callsWhenOn = calls;

      // restore
      window.fblSuonaAvvenimento = orig;
      if(beforeKey === null) localStorage.removeItem('fb_tg_suono_on'); else localStorage.setItem('fb_tg_suono_on', beforeKey);
      if(cb){ cb.checked = typeof tgSuonoAttivo === 'function' ? tgSuonoAttivo() : (beforeKey !== '0'); }

      return {
        hasCheckbox: !!cb,
        inAudioPanel: !!panel,
        panelName: panel ? panel.getAttribute('data-settings-panel') : null,
        callsWhenOff,
        callsWhenOn,
        btnExists,
        suonoAttivoFn: typeof tgSuonoAttivo === 'function',
      };
    })()`);
    console.log('misura:', JSON.stringify(r));
    assert.ok(!r.error, 'errore: ' + r.error);
    assert.equal(r.hasCheckbox, true, 'checkbox toggle deve esistere');
    assert.equal(r.inAudioPanel, true, 'toggle deve stare nel pannello Audio');
    assert.equal(r.panelName, 'audio');
    assert.equal(r.callsWhenOff, 0, 'con suono OFF non deve riprodurre il suono');
    assert.equal(r.callsWhenOn >= 1, true, 'con suono ON deve riprodurre il suono');
    assert.equal(r.btnExists, true, 'quadrato segnale deve esistere (indipendente dal suono)');
    assert.equal(r.suonoAttivoFn, true);
  } finally {
    await browser.close();
  }
});
