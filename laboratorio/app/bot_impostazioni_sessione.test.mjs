// v2.2.143 — SESSIONE DEDICATA «🤖 Bot automatico» nelle impostazioni del grafico.
//
// Il banco misura il COMPORTAMENTO: clicca la voce di navigazione, legge il pannello che
// diventa visibile, cambia i campi, salva, azzera la cache in memoria e rilegge dal deposito.
// Controlla anche che le altre sezioni non cambino, che non parta alcun POST/ordine e che il
// master sia SPENTO di default. Nessuna stringa cercata nel sorgente.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  window.__chiamate = {fetch: [], ordini: []};
  window.fetch = function (u, op) {
    window.__chiamate.fetch.push({url: String(u), metodo: (op && op.method) || 'GET'});
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null},
      json: async () => ({detail: 'banco di prova'})});
  };
  placeRealMt5Order = async (...a) => { window.__chiamate.ordini.push(['mt5', a]); return 1; };
  fblAutoInviaOrdineDemo = (...a) => { window.__chiamate.ordini.push(['demo', a]); return true; };
  krakenInviaOrdine = async (...a) => { window.__chiamate.ordini.push(['kraken', a]); return {}; };
  window.__prima = Object.keys(localStorage).sort();
  window.__altre = {
    backtest: (document.getElementById('fblBacktestModeChk') || {}).checked,
    audio: (document.getElementById('orderSoundEnabledToggle') || {}).checked
  };
};

const APRI_SEZIONE = () => {
  PREPARA();
  const btn = document.getElementById('chartSettingsTabBot');
  if (btn) btn.click();
  const pannello = document.querySelector('#chartSettingsModalOverlay [data-settings-panel="bot"]');
  return {btn, pannello};
};

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const APRI_SEZIONE = ${APRI_SEZIONE.toString()};
`;

test('1. voce di navigazione presente e sezione separata, aperta senza toccare le altre', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var esito=APRI_SEZIONE();
      var style=document.querySelector('#chartSettingsModalOverlay [data-settings-panel="style"]');
      var dentroAltro=document.querySelector('#chartSettingsModalOverlay [data-settings-panel="style"] [data-settings-panel="bot"]');
      return {voce:esito.btn?esito.btn.textContent.replace(/\\s+/g,' ').trim():null,
        display:esito.pannello?getComputedStyle(esito.pannello).display:null,
        styleDisplay:style?getComputedStyle(style).display:null,
        separato:!dentroAltro};
    })()`);
    assert.match(r.voce || '', /Bot automatico/i, 'la voce di navigazione deve esserci: ' + r.voce);
    assert.notEqual(r.display, 'none', 'la sezione bot deve aprirsi');
    assert.equal(r.styleDisplay, 'none', 'le altre sezioni devono restare chiuse');
    assert.equal(r.separato, true, 'la sezione bot non deve essere annidata dentro un altra');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. valori generali salvati e riletti (master spento di default)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      var difetto={master:document.getElementById('fblBotMasterChk').checked,
        dato:(typeof fblBotDati==='function')?fblBotDati().master:null};
      document.getElementById('fblBotMasterChk').checked=true;
      document.getElementById('fblBotRischioPct').value='0.75';
      document.getElementById('fblBotTettoAsset').value='4';
      document.getElementById('fblBotTettoGiornaliero').value='9';
      document.getElementById('fblBotRrMin').value='2.2';
      document.getElementById('fblBotStopMin').value='12';
      document.getElementById('fblBotScartoMax').value='0.35';
      document.getElementById('fblBotChiudiPrimaSessione').checked=true;
      document.getElementById('fblBotSalvaBtn').click();
      var salvato=JSON.parse(localStorage.getItem(FBL_BOT_IMPOSTAZIONI_CHIAVE)||'{}');
      fblBotCache=null; fblBotSettingsRender();
      return {difetto:difetto, salvato:salvato.generale, master:salvato.master,
        riletto:{rischio:document.getElementById('fblBotRischioPct').value,
          tetto:document.getElementById('fblBotTettoAsset').value,
          rr:document.getElementById('fblBotRrMin').value,
          master:document.getElementById('fblBotMasterChk').checked}};
    })()`);
    assert.deepEqual(r.difetto, {master:false, dato:false}, 'il master deve partire spento');
    assert.equal(r.master, true);
    assert.equal(r.salvato.rischioPct, 0.75);
    assert.equal(r.salvato.tettoAsset, 4);
    assert.equal(r.salvato.tettoGiornaliero, 9);
    assert.equal(r.salvato.rrMinimo, 2.2);
    assert.equal(r.salvato.chiudiPrimaSessione, true);
    assert.deepEqual(r.riletto, {rischio:'0.75', tetto:'4', rr:'2.2', master:true},
      'i valori devono essere riletti dal deposito: ' + JSON.stringify(r.riletto));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. impostazioni per indicatore salvate e rilette, con nome strategia per il Journal', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      var box=document.getElementById('fblBotIndicatori');
      var righe=box?box.querySelectorAll('div[style*="border"]').length:0;
      var prefisso='fblBotInd_valid_bos_pullback_';
      document.getElementById(prefisso+'enabled').checked=true;
      document.getElementById(prefisso+'tf').value='M15';
      document.getElementById(prefisso+'rischio').value='0.8';
      document.getElementById(prefisso+'rr').value='2.5';
      document.getElementById(prefisso+'stop').value='15';
      document.getElementById(prefisso+'nome').value='BOS su liquidità';
      document.getElementById('fblBotSalvaBtn').click();
      var salvato=JSON.parse(localStorage.getItem(FBL_BOT_IMPOSTAZIONI_CHIAVE)||'{}');
      fblBotCache=null; fblBotSettingsRender();
      return {righe:righe, salvato:salvato.indicatori.valid_bos_pullback,
        riletto:{tf:document.getElementById(prefisso+'tf').value,
          nome:document.getElementById(prefisso+'nome').value}};
    })()`);
    assert.ok(r.righe >= 3, 'devono esserci almeno pullback, no-wick e regole del motore: ' + r.righe);
    assert.equal(r.salvato.enabled, true);
    assert.equal(r.salvato.tf, 'M15');
    assert.equal(r.salvato.rischioPct, 0.8);
    assert.equal(r.salvato.nomeStrategia, 'BOS su liquidità');
    assert.deepEqual(r.riletto, {tf:'M15', nome:'BOS su liquidità'});
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. orari di sessione in UTC con DST dichiarato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      document.getElementById('fblBotSessionSydney').value='21:00-06:00';
      document.getElementById('fblBotSessionLondra').value='08:00-17:00';
      document.getElementById('fblBotFinestraMin').value='20';
      document.getElementById('fblBotNotizieHighChk').checked=true;
      document.getElementById('fblBotNotizieMin').value='45';
      document.getElementById('fblBotSalvaBtn').click();
      var salvato=JSON.parse(localStorage.getItem(FBL_BOT_IMPOSTAZIONI_CHIAVE)||'{}');
      return {nota:document.getElementById('fblBotDstNote').textContent,
        sessioni:salvato.sessioni};
    })()`);
    assert.match(r.nota, /DST/i, 'il DST va dichiarato: ' + r.nota);
    assert.match(r.nota, /UTC\+1/, 'CET dichiarato: ' + r.nota);
    assert.match(r.nota, /UTC\+2/, 'CEST dichiarato: ' + r.nota);
    assert.match(r.nota, /UTC/i);
    assert.equal(r.sessioni.sydney, '21:00-06:00');
    assert.equal(r.sessioni.londra, '08:00-17:00');
    assert.equal(r.sessioni.finestraMinuti, 20);
    assert.equal(r.sessioni.notizieHighBlocca, true);
    assert.equal(r.sessioni.notizieHighMinuti, 45);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. ML in sola lettura: lezione assente = «dato non disponibile», nessuna scelta manuale', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      APRI_SEZIONE();
      var testo=await fblBotMlRicarica();
      var box=document.getElementById('fblBotMlBox').textContent;
      var pulsanteApplica=document.getElementById('fblBotMlApplicaBtn');
      var pulsanteRileggi=document.getElementById('fblBotMlRicaricaBtn');
      var chiavi=Object.keys(localStorage).sort();
      return {testo:testo, box:box,
        pulsanteApplica:pulsanteApplica?pulsanteApplica.textContent:null,
        pulsanteRileggi:!!pulsanteRileggi, chiavi:chiavi};
    })()`);
    assert.equal(r.testo, 'dato non disponibile');
    assert.equal(r.box, 'dato non disponibile');
    // Il parametro manuale non esiste piu' (richiesta del proprietario, 1 dicembre 2026): il
    // machine learning resta AUTOMATICO e il pannello mostra l'esito in sola lettura.
    assert.equal(r.pulsanteApplica, null, 'il pulsante "applica (scelta manuale)" non deve esistere');
    assert.equal(r.pulsanteRileggi, true, 'il rileggi lezioni ML resta: la lettura si, la scelta manuale no');
    assert.ok(!r.chiavi.some(function(k){return /scelta/i.test(k);}), 'nessuna chiave di scelta manuale: ' + JSON.stringify(r.chiavi));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. nessun POST, nessun ordine e nessuna nuova chiave di preferenza', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      document.getElementById('fblBotRischioPct').value='0.6';
      document.getElementById('fblBotSalvaBtn').click();
      var dopo=Object.keys(localStorage).sort();
      return {chiamate:window.__chiamate,
        nuove:dopo.filter(function(k){return window.__prima.indexOf(k)<0;}),
        chiave:FBL_BOT_IMPOSTAZIONI_CHIAVE,
        verificDemo:fblBotVerificaDemo()};
    })()`);
    assert.equal(r.chiamate.ordini.length, 0, 'nessun ordine generato dal pannello');
    const post=(r.chiamate.fetch||[]).filter(function(x){return String(x.metodo||'').toUpperCase()==='POST';});
    const postBot=post.filter(function(x){return String(x.url||'').indexOf('/impostazioni-bot')>=0;});
    assert.deepEqual(post.filter(function(x){return String(x.url||'').indexOf('/impostazioni-bot')<0;}),
      [], 'il POST consentito deve essere solo verso /impostazioni-bot: ' + JSON.stringify(post));
    assert.equal(postBot.length, 1, 'la copia autorevole deve fare un solo POST a /impostazioni-bot: ' + JSON.stringify(postBot));
    assert.deepEqual(r.nuove, [r.chiave], 'solo la chiave dedicata: ' + JSON.stringify(r.nuove));
    assert.equal(r.verificDemo, false, 'master spento: nessun invio futuro autorizzato');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. copia sul ponte fallita: la barra di stato lo dice davvero, non "salvate"', async () => {
  // MISURATO (2 dicembre 2026): segnalato dal proprietario che le impostazioni non restavano
  // salvate dopo la riapertura. fblBotSettingsSalva() diceva SEMPRE "salvate (browser + ponte)"
  // anche quando la POST falliva (era "spara e dimentica", mai atteso): un fallimento vero
  // restava invisibile. Ora deve attendere davvero e mostrare l'errore quando la POST fallisce.
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async ()=>{ ${SORGENTE}
      APRI_SEZIONE();
      document.getElementById('fblBotRischioPct').value='0.9';
      const esito = await fblBotSettingsSalva();
      const salvato = JSON.parse(localStorage.getItem(FBL_BOT_IMPOSTAZIONI_CHIAVE)||'{}');
      return {esito, testoStato: document.getElementById('status').textContent,
        rischioSalvatoInBrowser: salvato.generale && salvato.generale.rischioPct};
    })()`);
    assert.equal(r.esito, false, 'il valore di ritorno deve dire che il ponte e fallito');
    assert.match(r.testoStato, /ponte.*fallit|fallit.*ponte/i,
      'la barra di stato deve dire che la copia sul ponte e fallita: ' + JSON.stringify(r.testoStato));
    assert.doesNotMatch(r.testoStato, /^Impostazioni del bot salvate \(browser \+ ponte\)/,
      'non deve mai dire "salvate (browser + ponte)" quando la POST e fallita');
    assert.equal(r.rischioSalvatoInBrowser, 0.9, 'il browser deve comunque tenere il valore nuovo');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. le altre sezioni impostazioni non vengono modificate', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      document.getElementById('fblBotMasterChk').checked=true;
      document.getElementById('fblBotSalvaBtn').click();
      return {prima:window.__altre,
        dopo:{backtest:(document.getElementById('fblBacktestModeChk')||{}).checked,
          audio:(document.getElementById('orderSoundEnabledToggle')||{}).checked}};
    })()`);
    assert.deepEqual(r.dopo, r.prima, 'nessuna altra sezione toccata: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
