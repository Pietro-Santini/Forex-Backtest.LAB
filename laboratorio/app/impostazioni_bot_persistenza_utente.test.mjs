// LE IMPOSTAZIONI DEL BOT DEVONO RESTARE DOPO LA RIAPERTURA (richiesta del proprietario,
// 7 dicembre 2026: «modifico i parametri e quando clicco salva impostazioni bot non mi salva
// nulla e al prossimo riavvio o aggiornamento del programma mi ritorna ai valori precedenti;
// dobbiamo fare che tutte le impostazioni configurabili dentro le impostazioni rimangono
// salvate dopo la prossima riapertura e dopo gli aggiornamenti»).
//
// Il banco misura il percorso VERO dell'utente: apre Impostazioni dal bottone ingranaggio,
// entra nella scheda Bot, cambia i campi, preme «Salva impostazioni bot», RIAVVIA la pagina e
// ricontrolla i campi. Copre campi generali, sessione, Master e righe degli indicatori.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const APRI_IMPOSTAZIONI_BOT = `(async function(){
  const btn=document.getElementById('chartSettingsBtn');
  if(!btn) return {errore:'chartSettingsBtn non trovato'};
  btn.click();
  await new Promise(r=>setTimeout(r,250));
  const ov=document.getElementById('chartSettingsModalOverlay');
  if(!ov || ov.style.display==='none') return {errore:'modale impostazioni non aperto (display='+(ov?ov.style.display:'mancante')+')'};
  const nav=ov.querySelector('.fbSettingsNavItem[data-settings-tab="bot"]');
  if(!nav) return {errore:'pulsante scheda bot non trovato'};
  nav.click();
  await new Promise(r=>setTimeout(r,250));
  const pannello=ov.querySelector('[data-settings-panel="bot"]');
  const visibile=!!(pannello && pannello.style.display!=='none');
  return {errore: visibile?null:'pannello bot non visibile'};
})()`;

const leggiCampi = `(function(){
  const v=id=>{ const el=document.getElementById(id); return el?(el.type==='checkbox'?el.checked:el.value):null; };
  return {rischio:v('fblBotRischioPct'), tettoAsset:v('fblBotTettoAsset'), rrMin:v('fblBotRrMin'),
          londra:v('fblBotSessionLondra'), finestra:v('fblBotFinestraMin'), master:v('fblBotMasterChk'),
          chiusuraAuto:v('fblBotChiusuraAutomaticaChk'),
          indAbilitato:v('fblBotInd_motore_regole_enabled'), indTf:v('fblBotInd_motore_regole_tf'),
          indRischio:v('fblBotInd_motore_regole_rischio'), indNome:v('fblBotInd_motore_regole_nome')};
})()`;

const scriviCampi = `(function(){
  const imposta=(id,val)=>{ const el=document.getElementById(id); if(!el)return {ok:false, motivo:'mancante'};
    if(el.type==='checkbox'){ el.checked=!!val; } else { el.value=String(val); }
    el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true}));
    return {ok:true}; };
  const pannello=document.querySelector('[data-settings-panel="bot"]');
  if(pannello){ pannello.dispatchEvent(new Event('input',{bubbles:true})); pannello.dispatchEvent(new Event('change',{bubbles:true})); }
  return {rischio:imposta('fblBotRischioPct','0.9'), tettoAsset:imposta('fblBotTettoAsset','7'),
          rrMin:imposta('fblBotRrMin','2.4'), londra:imposta('fblBotSessionLondra','10:00-18:00'),
          finestra:imposta('fblBotFinestraMin','25'), master:imposta('fblBotMasterChk',true),
          chiusuraAuto:imposta('fblBotChiusuraAutomaticaChk',false),
          indAbilitato:imposta('fblBotInd_motore_regole_enabled',true),
          indTf:imposta('fblBotInd_motore_regole_tf','M15'),
          indRischio:imposta('fblBotInd_motore_regole_rischio','0.8'),
          indNome:imposta('fblBotInd_motore_regole_nome','Regolaprova')};
})()`;

const SALVA = `(async function(){
  const btn=document.getElementById('fblBotSalvaBtn');
  if(!btn) return {ok:false, motivo:'bottone salva non trovato'};
  btn.click();
  // il salvataggio è asincrono (aspetta la copia sul ponte, che qui può non rispondere):
  // si aspetta la scrittura reale in localStorage, non un tempo fisso.
  const t0=Date.now();
  while(Date.now()-t0 < 8000){
    try{
      const d = JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni')||'null');
      if(d && d.generale && d.generale.rischioPct===0.9 && d.generale.tettoAsset===7 && d.master===true
         && d.indicatori && d.indicatori.motore_regole && d.indicatori.motore_regole.nomeStrategia==='Regolaprova'){
        return {ok:true};
      }
    }catch(e){}
    await new Promise(r=>setTimeout(r,100));
  }
  let d=null; try{ d=JSON.parse(localStorage.getItem('fbl_bot_auto_impostazioni')||'null'); }catch(e){}
  return {ok:false, motivo:'timeout attesa salvataggio', visto:d};
})()`;

test('modifica, «Salva impostazioni bot» e riapertura: i valori restano (flusso utente reale)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const aperta = await pagina.evaluate(APRI_IMPOSTAZIONI_BOT);
    assert.equal(aperta.errore, null, 'apertura impostazioni/scheda bot: ' + JSON.stringify(aperta));

    const prima = await pagina.evaluate(leggiCampi);
    assert.ok(prima.rischio !== null, 'i campi del bot devono esistere: ' + JSON.stringify(prima));

    const scritti = await pagina.evaluate(scriviCampi);
    for (const [k, v] of Object.entries(scritti)) {
      assert.equal(v && v.ok, true, 'il campo ' + k + ' deve esistere nel pannello: ' + JSON.stringify(v));
    }

    const esitoSalva = await pagina.evaluate(SALVA);
    assert.equal(esitoSalva.ok, true, 'il salvataggio deve scrivere i valori in localStorage: ' + JSON.stringify(esitoSalva).slice(0, 800));

    // RIAPERTURA vera: ricarica pagina da zero (come riavvio/aggiornamento).
    await pagina.reload({waitUntil: 'domcontentloaded'});
    await pagina.waitForTimeout(2500);
    const aperta2 = await pagina.evaluate(APRI_IMPOSTAZIONI_BOT);
    assert.equal(aperta2.errore, null, 'riapertura impostazioni/scheda bot: ' + JSON.stringify(aperta2));
    const dopo = await pagina.evaluate(leggiCampi);

    assert.equal(dopo.rischio, '0.9', 'dopo riapertura rischio deve restare 0.9, trovato ' + dopo.rischio);
    assert.equal(dopo.tettoAsset, '7', 'dopo riapertura tetto asset deve restare 7');
    assert.equal(dopo.rrMin, '2.4');
    assert.equal(dopo.londra, '10:00-18:00');
    assert.equal(dopo.finestra, '25');
    assert.equal(dopo.master, true, 'il Master deve restare acceso dopo la riapertura');
    assert.equal(dopo.chiusuraAuto, false);
    assert.equal(dopo.indAbilitato, true, 'indicatore deve restare abilitato');
    assert.equal(dopo.indTf, 'M15');
    assert.equal(dopo.indRischio, '0.8');
    assert.equal(dopo.indNome, 'Regolaprova');
    assert.notEqual(dopo.rischio, prima.rischio, 'la prova deve distinguere il valore salvato da quello di partenza (falso verde)');
    assert.deepEqual(errori, [], 'nessun errore di pagina: ' + errori.join(' | '));
  } finally { await browser.close(); }
});
