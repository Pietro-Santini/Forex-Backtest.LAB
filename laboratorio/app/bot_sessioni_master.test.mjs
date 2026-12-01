// Le sessioni del bot automatico si configurano UNA SOLA VOLTA nel pannello generale/master e
// valgono per tutti gli indicatori. Nel singolo indicatore restano solo abilitazione, timeframe,
// nome strategia, rischio, RR minimo e stop minimo.
//
// Il banco misura il COMPORTAMENTO nella pagina: apre il pannello, conta i controlli, salva con
// valori diversi e rilegge dal deposito. Un vecchio dato `indicatori[k].sessioni` gia' salvato va
// IGNORATO (non piu' usato) ma NON cancellato. Nessuna stringa del sorgente viene cercata.
// Nessun POST e nessun ordine escono dal banco.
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
};

const APRI_SEZIONE = () => {
  PREPARA();
  document.getElementById('chartSettingsTabBot')?.click();
  return document.querySelector('#chartSettingsModalOverlay [data-settings-panel="bot"]');
};

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const APRI_SEZIONE = ${APRI_SEZIONE.toString()};
`;

test('1. nel master ci sono i quattro campi sessione, la finestra e la nota DST', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      const pannello=APRI_SEZIONE();
      const ids=['fblBotSessionSydney','fblBotSessionTokyo','fblBotSessionLondra','fblBotSessionNy','fblBotFinestraMin','fblBotDstNote'];
      return {pannello:!!pannello, campi:ids.map(function(id){return !!document.getElementById(id);}),
        nota:(document.getElementById('fblBotDstNote')||{}).textContent||''};
    })()`);
    assert.equal(r.pannello, true, 'il pannello del bot deve aprirsi');
    assert.deepEqual(r.campi, [true, true, true, true, true, true], 'master incompleto: ' + JSON.stringify(r.campi));
    assert.match(r.nota, /DST/i, 'il DST va dichiarato: ' + r.nota);
    assert.match(r.nota, /UTC\+1/, 'CET dichiarato: ' + r.nota);
    assert.match(r.nota, /UTC\+2/, 'CEST dichiarato: ' + r.nota);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. nel blocco di un indicatore non esiste alcun input con id contenente _sessioni', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      const box=document.getElementById('fblBotIndicatori');
      const righe=box?box.querySelectorAll('div[style*="border"]'):[];
      const sessioni=box?Array.prototype.slice.call(box.querySelectorAll('input'))
        .map(function(el){return el.id;}).filter(function(id){return id.indexOf('_sessioni')>=0;}):['NESSUN_BOX'];
      return {righe:righe.length, sessioni:sessioni,
        etichetta:box?/Sessioni ammesse/i.test(box.textContent):true};
    })()`);
    assert.ok(r.righe >= 3, 'prova di controllo: devono esserci gli indicatori, non un box vuoto: ' + r.righe);
    assert.deepEqual(r.sessioni, [], 'nessun input _sessioni per indicatore: ' + JSON.stringify(r.sessioni));
    assert.equal(r.etichetta, false, 'non deve restare l etichetta Sessioni ammesse');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. restano enabled, tf, nome, rischio, rr e stop per ogni indicatore', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      const prefisso='fblBotInd_valid_bos_pullback_';
      const suffissi=['enabled','tf','nome','rischio','rr','stop'];
      return {presenti:suffissi.map(function(s){return !!document.getElementById(prefisso+s);}),
        valori:suffissi.map(function(s){var el=document.getElementById(prefisso+s);return el?(el.type==='checkbox'?el.checked:el.value):null;})};
    })()`);
    assert.deepEqual(r.presenti, [true, true, true, true, true, true], 'campi mancanti: ' + JSON.stringify(r.presenti));
    assert.match(String(r.valori[1]), /^M\d+$/, 'il timeframe deve restare: ' + r.valori[1]);
    assert.equal(typeof r.valori[0], 'boolean', 'enabled deve restare una checkbox');
    assert.equal(typeof r.valori[2], 'string', 'il nome strategia deve restare');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. salvare con valori diversi non legge ne scrive piu _sessioni e lascia il dato storico', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      const chiave=FBL_BOT_IMPOSTAZIONI_CHIAVE;
      const storico=JSON.parse(JSON.stringify(fblBotDati()));
      storico.indicatori.valid_bos_pullback.sessioni='SENTINELLA_STORICA';
      localStorage.setItem(chiave,JSON.stringify(storico));
      fblBotCache=null; fblBotSettingsRender();
      const prefisso='fblBotInd_valid_bos_pullback_';
      const campoVecchio=document.getElementById(prefisso+'sessioni');
      if(campoVecchio) campoVecchio.value='SCRITTO_DAL_CAMPO_RIMOSSO';
      document.getElementById(prefisso+'enabled').checked=true;
      document.getElementById(prefisso+'tf').value='M30';
      document.getElementById(prefisso+'rischio').value='0.91';
      document.getElementById(prefisso+'rr').value='3.3';
      document.getElementById(prefisso+'stop').value='17';
      document.getElementById(prefisso+'nome').value='Strategia master';
      document.getElementById('fblBotSessionLondra').value='06:00-15:00';
      document.getElementById('fblBotSessionNy').value='13:00-22:00';
      document.getElementById('fblBotFinestraMin').value='31';
      document.getElementById('fblBotSalvaBtn').click();
      const salvato=JSON.parse(localStorage.getItem(chiave)||'{}');
      const ind=salvato.indicatori.valid_bos_pullback;
      return {campoVecchio:!!campoVecchio, sessioni:ind.sessioni,
        conservato:Object.prototype.hasOwnProperty.call(ind,'sessioni'),
        other:{enabled:ind.enabled,tf:ind.tf,rischio:ind.rischioPct,rr:ind.rrMinimo,stop:ind.stopMinimo,nome:ind.nomeStrategia},
        master:{londra:salvato.sessioni.londra,ny:salvato.sessioni.newyork,finestra:salvato.sessioni.finestraMinuti}};
    })()`);
    assert.equal(r.campoVecchio, false, 'il campo per indicatore non deve esistere piu');
    assert.equal(r.sessioni, 'SENTINELLA_STORICA', 'il dato storico va ignorato, non riscritto');
    assert.equal(r.conservato, true, 'il dato storico non va cancellato a mano');
    assert.deepEqual(r.other, {enabled:true, tf:'M30', rischio:0.91, rr:3.3, stop:17, nome:'Strategia master'},
      'gli altri campi devono salvarsi regolarmente: ' + JSON.stringify(r.other));
    assert.deepEqual(r.master, {londra:'06:00-15:00', ny:'13:00-22:00', finestra:31},
      'le sessioni globali devono salvarsi: ' + JSON.stringify(r.master));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. il pannello dichiara che le sessioni sono globali per tutti gli indicatori', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      const pannello=APRI_SEZIONE();
      return {testo:pannello?pannello.textContent:''};
    })()`);
    assert.match(r.testo, /global/i, 'il pannello deve dirlo: ' + r.testo.slice(0, 600));
    assert.match(r.testo, /tutti gli indicatori/i, 'deve dire che valgono per tutti gli indicatori');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. le impostazioni del bot si ricaricano dal ponte appena l app parte, senza aprire la tab', async () => {
  // MISURATO (1 dicembre 2026): fblBotCaricaDalPonte() veniva chiamata SOLO al click sulla tab
  // "bot". Se l'aggiornamento svuota il localStorage, l'app mostra i default finche' nessuno
  // apre quella tab: il proprietario la trova "spenta" o "ritornata ai default" anche se la
  // copia autorevole sul ponte dice il contrario. Deve richiamarla all'avvio.
  const chiamate = [];
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: async (pagina) => {
    await pagina.route('**/impostazioni-bot*', route => {
      chiamate.push(route.request().method());
      route.fulfill({status: 200, contentType: 'application/json',
        body: JSON.stringify({ok: true, dati: null, salvato_at: null})});
    });
  }});
  try {
    assert.ok(chiamate.includes('GET'),
      'all avvio l app deve leggere /impostazioni-bot dal ponte senza aprire la tab bot: ' + JSON.stringify(chiamate));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. nessun POST e nessun ordine dal pannello delle sessioni master', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      APRI_SEZIONE();
      document.getElementById('fblBotSessionSydney').value='23:00-08:00';
      document.getElementById('fblBotSessionLondra').value='07:30-16:30';
      document.getElementById('fblBotSalvaBtn').click();
      const dopo=Object.keys(localStorage).sort();
      return {chiamate:window.__chiamate,
        nuove:dopo.filter(function(k){return window.__prima.indexOf(k)<0;}),
        chiave:FBL_BOT_IMPOSTAZIONI_CHIAVE};
    })()`);
    assert.equal(r.chiamate.ordini.length, 0, 'nessun ordine generato dal pannello');
    const post=(r.chiamate.fetch||[]).filter(function(x){return String(x.metodo||'').toUpperCase()==='POST';});
    const postBot=post.filter(function(x){return String(x.url||'').indexOf('/impostazioni-bot')>=0;});
    assert.deepEqual(post.filter(function(x){return String(x.url||'').indexOf('/impostazioni-bot')<0;}),
      [], 'il POST consentito deve essere solo verso /impostazioni-bot: ' + JSON.stringify(post));
    assert.equal(postBot.length, 1, 'la copia autorevole deve fare un solo POST a /impostazioni-bot: ' + JSON.stringify(postBot));
    assert.deepEqual(r.nuove, [r.chiave], 'solo la chiave dedicata: ' + JSON.stringify(r.nuove));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
