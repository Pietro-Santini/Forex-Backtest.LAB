// Una risposta TARDIVA del ponte non deve cancellare le impostazioni che l'utente ha appena salvato.
// (7 dicembre 2026: «modifico i parametri e quando clicco salva impostazioni bot non mi salva
// nulla e al prossimo riavvio/aggiornamento torna ai valori precedenti»).
//
// Causa misurata: fblBotCaricaDalPonte() parte all'avvio (GET async). Se l'utente modifica e
// salva mentre quella GET è in volo, e la GET risponde DOPO con dati vecchi ma un salvato_at
// più recente, la risposta sovrascrive localStorage e i campi a schermo. La modifica dell'utente
// sparisce. Il banco simula proprio questa corsa.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('una risposta tardiva del ponte non annulla il salvataggio appena fatto dall\'utente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    // Ponte: la GET resta in sospeso finché la sblocchiamo; la POST conferma il salvataggio.
    let sbloccaGet;
    const gate = new Promise(r => { sbloccaGet = r; });
    await pagina.route('**/impostazioni-bot', async route => {
      const req = route.request();
      if (req.method() === 'GET') {
        await gate;
        await route.fulfill({
          contentType: 'application/json',
          body: JSON.stringify({
            ok: true,
            dati: {master: false, generale: {rischioPct: 0.5, tettoAsset: 10, rrMinimo: 1.5},
                   sessioni: {londra: '08:00-16:00'}, indicatori: {motore_regole: {nomeStrategia: 'Vecchia', tf: 'M5', rischioPct: 0.5, enabled: false}}},
            salvato_at: '2099-01-01T00:00:00.000Z' // più recente di qualunque salvataggio locale
          })
        });
      } else {
        let body = {}; try { body = req.postDataJSON(); } catch (e) {}
        await route.fulfill({contentType: 'application/json', body: JSON.stringify({ok: true, salvato_at: (body && body.salvato_at) || new Date().toISOString()})});
      }
    });

    // Riavvio: la GET parte all'avvio e resta appesa.
    await pagina.reload({waitUntil: 'domcontentloaded'});
    await pagina.waitForTimeout(1500);

    // L'utente apre la scheda Bot e modifica.
    const aperta = await pagina.evaluate(`(async function(){
      document.getElementById('chartSettingsBtn').click();
      await new Promise(r=>setTimeout(r,250));
      const nav=document.querySelector('.fbSettingsNavItem[data-settings-tab="bot"]');
      if(!nav) return {errore:'scheda bot non trovata'};
      nav.click();
      await new Promise(r=>setTimeout(r,250));
      return {errore:null};
    })()`);
    assert.equal(aperta.errore, null, 'apertura scheda bot: ' + JSON.stringify(aperta));

    await pagina.evaluate(`(function(){
      const imposta=(id,val)=>{ const el=document.getElementById(id); if(!el) return; if(el.type==='checkbox'){el.checked=!!val;} else {el.value=String(val);} el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); };
      imposta('fblBotRischioPct','0.9'); imposta('fblBotTettoAsset','7'); imposta('fblBotRrMin','2.4');
      imposta('fblBotSessionLondra','10:00-18:00'); imposta('fblBotMasterChk',true);
      imposta('fblBotInd_motore_regole_enabled',true); imposta('fblBotInd_motore_regole_tf','M15');
      imposta('fblBotInd_motore_regole_rischio','0.8'); imposta('fblBotInd_motore_regole_nome','Regolaprova');
    })()`);

    // L'utente preme Salva.
    await pagina.evaluate(() => { document.getElementById('fblBotSalvaBtn').click(); });
    await pagina.waitForTimeout(800);

    const dopoSalva = await pagina.evaluate(`(function(){
      const d=JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni')||'null');
      return {rischio:document.getElementById('fblBotRischioPct')?.value,
              nome:document.getElementById('fblBotInd_motore_regole_nome')?.value,
              locR:d?.generale?.rischioPct, locNome:d?.indicatori?.motore_regole?.nomeStrategia, locMaster:d?.master};
    })()`);
    assert.equal(dopoSalva.locR, 0.9, 'dopo il click Salva il locale deve contenere il valore nuovo');
    assert.equal(dopoSalva.locNome, 'Regolaprova');

    // ORA arriva la risposta tardiva del GET partito all'avvio (dati vecchi, timestamp futuro).
    sbloccaGet();
    await pagina.waitForTimeout(1000);

    const dopoPonteTardo = await pagina.evaluate(`(function(){
      const d=JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni')||'null');
      return {rischio:document.getElementById('fblBotRischioPct')?.value,
              nome:document.getElementById('fblBotInd_motore_regole_nome')?.value,
              master:document.getElementById('fblBotMasterChk')?.checked,
              locR:d?.generale?.rischioPct, locNome:d?.indicatori?.motore_regole?.nomeStrategia, locMaster:d?.master};
    })()`);

    assert.equal(dopoPonteTardo.rischio, '0.9',
      'una risposta tardiva del ponte NON deve riportare il rischio a 0.5 (trovato ' + dopoPonteTardo.rischio + ')');
    assert.equal(dopoPonteTardo.nome, 'Regolaprova',
      'una risposta tardiva del ponte NON deve riportare il nome strategia a Vecchia');
    assert.equal(dopoPonteTardo.master, true,
      'una risposta tardiva del ponte NON deve spegnere il Master');
    assert.equal(dopoPonteTardo.locR, 0.9, 'il localStorage non deve essere sovrascritto dalla risposta tardiva');
    assert.equal(dopoPonteTardo.locNome, 'Regolaprova');
    assert.equal(dopoPonteTardo.locMaster, true);
    assert.deepEqual(errori, [], 'nessun errore di pagina: ' + errori.join(' | '));
  } finally { await browser.close(); }
});
