// TABELLA FLOTTANTE DELLE DECISIONI LIVE — banco di prova iniziale (rosso prima della cura).
//
// FONTE DATI MISURATA (non inventata): su :8000 `/health` risponde 200, ma
// `/laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json` risponde 404: il ponte serve
// solo i file statici della cartella `installer_build/build`. Per questo il pannello NON puo'
// leggere il JSON del monitor dal ponte e usa la stessa fonte gia' usata dall'overlay
// `fblOppGrafico`: il canale ombra in localStorage (`fbl_motore_registro_ombra` e il suo
// specchio), letto da `fblOmbraLeggi()`, piu' il registro del motore. Il refresh e' quindi dalla
// fonte DISPONIBILE (localStorage), non da un endpoint HTTP inesistente.
//
// Il banco NON cerca stringhe nel sorgente: mette i dati nel deposito, clicca il pulsante, legge
// le righe che il pannello ha davvero messo nel DOM, intercetta fetch e le funzioni ordine.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Tre voci con la forma REALE scritta dal monitor in OPPORTUNITA_LIVE.json (numeri presi dal file).
const VOCE = (id, asset, entry, sl, tp, rr, extra = {}) => ({
  ombraId: id, id, canale: 'ombra',
  timestamp_utc: '2026-11-29T23:50:23Z', barra_utc: '2026-11-29T23:50:00Z',
  asset, timeframe: 'M5', sessione: 'Sydney (22-07 UTC)',
  nome_formazione: 'premium_discount', direzione: -1,
  entry, sl, tp, rr,
  rischio_euro_ipotetico: 25.0, lotti_ipotetici: 0.003986,
  checklist: {
    passo_01: {esito: 'ok', nota: 'GET /history, utc_offset_seconds_applied=7200'},
    passo_09: {esito: 'fallito', nota: 'RR=0.41; target 50899.3'},
    passo_11: {esito: 'non_verificabile', nota: 'nessun accesso al conto'}
  },
  stato: 'scartata', motivo: 'controlli non superati: passo_09',
  confidenza: {punteggio: 95, etichetta: 'alta', ok: 13, attenzione: 4, falliti: 1},
  provenienza: {dati: 'GET /history (ponte DEMO, sola lettura)'},
  ...extra
});

// Prepara il deposito con le voci vere e intercetta ogni scrittura/ordine prima dell'apertura.
const PREPARA = (voci) => {
  window.__chiamate = {fetch: [], ordini: [], settimer: 0, cleartimer: 0, localStorage: []};
  try{ fblOmbraScrivi(voci); }catch(e){ window.__errorePrepara = String(e); }
  const fetchVero = window.fetch;
  window.fetch = function (u, op) {
    window.__chiamate.fetch.push({url: String(u), metodo: (op && op.method) || 'GET'});
    return fetchVero.apply(this, arguments);
  };
  window.placeRealMt5Order = (...a) => { window.__chiamate.ordini.push(['mt5', a]); return 1; };
  window.fblAutoInviaOrdineDemo = (...a) => { window.__chiamate.ordini.push(['demo', a]); return true; };
  window.krakenInviaOrdine = (...a) => { window.__chiamate.ordini.push(['kraken', a]); return {}; };
  window.__lsPrima = Object.keys(localStorage).sort().map(k => k + '=' + localStorage.getItem(k)).join('||');
  window.__setIntervalVero = window.setInterval;
  window.__clearIntervalVero = window.clearInterval;
  window.setInterval = function (...a) { window.__chiamate.settimer++; return window.__setIntervalVero.apply(this, a); };
  window.clearInterval = function (...a) { window.__chiamate.cleartimer++; return window.__clearIntervalVero.apply(this, a); };
};

const LEGGI_TABELLA = () => Array.from(document.querySelectorAll('#fblDecisioniCorpo tr')).map(tr =>
  Array.from(tr.querySelectorAll('td')).map(td => td.textContent.replace(/\s+/g, ' ').trim()));

const SORGENTE = `
const VOCE = ${VOCE.toString()};
const PREPARA = ${PREPARA.toString()};
const LEGGI_TABELLA = ${LEGGI_TABELLA.toString()};
`;

const VOCI = [
  VOCE('US30|M5|premium|1', 'US30', 50925.1, 50987.821429, 50899.35, 0.41),
  VOCE('US500|M5|premium|1', 'US500', 7327.4, 7336.09, 7321.6, 0.67),
  VOCE('XAUUSD|M5|premium|1', 'XAUUSD', 41000, 40975, 41035, 3,
    {stato: 'osservata', motivo: null, rr_dopo_costi: 2.61,
     confidenza: {punteggio: 95, etichetta: 'alta', ok: 13, attenzione: 4, falliti: 0}})
];

test('1. pulsante del pannello esiste ed è SPENTO di default', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA([]);
      const btn=document.getElementById('fblPannelloDecisioniBtn');
      const pann=document.getElementById('fblPannelloDecisioni');
      return {有:!!btn, testo:btn?btn.textContent.replace(/\\s+/g,' ').trim():null,
        spento:(typeof fblPannelloDecisioniAttivo==='undefined')?null:fblPannelloDecisioniAttivo,
        display:pann?getComputedStyle(pann).display:null, timer:(typeof fblDecisioniTimer==='undefined')?null:fblDecisioniTimer};
    })()`);
    assert.ok(r.有, 'il pulsante di apertura deve essere nel DOM');
    assert.match(r.testo, /decisioni/i, 'il pulsante deve parlare di decisioni');
    assert.equal(r.spento, false, 'il pannello deve partire spento');
    assert.equal(r.display, 'none', 'il pannello non deve essere visibile all apertura');
    assert.equal(r.timer, null, 'a pannello chiuso non deve esserci nessun intervallo');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. tabella con tutte le intestazioni richieste', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify(VOCI)});
      document.getElementById('fblPannelloDecisioniBtn').click();
      return Array.from(document.querySelectorAll('#fblDecisioniTabella thead th')).map(th=>th.textContent.replace(/\\s+/g,' ').trim());
    })()`);
    const attesi = ['ora UTC', 'asset', 'timeframe', 'formazione', 'direzione', 'ingresso', 'stop',
      'target', 'RR nominale', 'RR dopo costi', 'rischio', 'lotti', 'confidenza', 'stato',
      'perché sì', 'perché no'];
    for (const h of attesi) assert.ok(r.some(x => x.toLowerCase().includes(h.toLowerCase())),
      'manca l intestazione "' + h + '": ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. popolamento da dati reali, più righe, nessun dato inventato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify(VOCI)});
      document.getElementById('fblPannelloDecisioniBtn').click();
      return {righe:LEGGI_TABELLA(), chiamate:window.__chiamate,
        stato:document.getElementById('status').textContent};
    })()`);
    assert.equal(r.righe.length, 3, 'devono esserci tre righe, una per voce reale: ' + JSON.stringify(r.righe));
    const tutto = r.righe.map(x => x.join(' | ')).join('\n');
    for (const t of ['23:50:23', 'US30', 'US500', 'XAUUSD', 'M5', 'premium_discount',
      '50.925', '7.327', '41.000', '25,00', '0,003986', 'alta', 'scartata', 'osservata']) {
      assert.ok(tutto.includes(t), 'manca il dato reale "' + t + '": ' + tutto);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. senza stop o target la cella dice «dato non disponibile», non un esito falso', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var v=VOCE('NO-LIVelli','US30',100,101,99,1); delete v.sl; delete v.tp;
      PREPARA([v]);
      document.getElementById('fblPannelloDecisioniBtn').click();
      return LEGGI_TABELLA();
    })()`);
    assert.equal(r.length, 1);
    const stop = r[0][6] || '', target = r[0][7] || '';
    assert.match(stop, /dato non disponibile/i, 'stop mancante: ' + stop);
    assert.match(target, /dato non disponibile/i, 'target mancante: ' + target);
    assert.ok(!/0,00/.test(stop + target), 'null non può diventare prezzo zero');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. ordinamento per ora e filtro per asset / parola chiave', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify([VOCI[0], VOCI[1]])});
      document.getElementById('fblPannelloDecisioniBtn').click();
      var iniziale=LEGGI_TABELLA().map(x=>x[1]);
      var th=Array.from(document.querySelectorAll('#fblDecisioniTabella thead th')).find(x=>/ora UTC/i.test(x.textContent));
      th.click();
      var invertito=LEGGI_TABELLA().map(x=>x[1]);
      var filtro=document.getElementById('fblDecisioniFiltro');
      filtro.value='US500'; filtro.dispatchEvent(new Event('input',{bubbles:true}));
      var perAsset=LEGGI_TABELLA().map(x=>x[1]);
      filtro.value='premium_discount'; filtro.dispatchEvent(new Event('input',{bubbles:true}));
      var perParola=LEGGI_TABELLA().map(x=>x[1]);
      return {iniziale,invertito,perAsset,perParola};
    })()`);
    assert.deepEqual(r.iniziale.slice().sort(), r.invertito.slice().sort(), 'l ordinamento non deve perdere righe');
    assert.notDeepEqual(r.iniziale, r.invertito, 'cliccando «ora UTC» l ordine deve cambiare');
    assert.deepEqual(r.perAsset, ['US500'], 'il filtro per asset deve funzionare');
    assert.equal(r.perParola.length, 2, 'la parola chiave deve trovare entrambe le formazioni');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. contatori di righe e di esiti letti dai dati', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify(VOCI)});
      document.getElementById('fblPannelloDecisioniBtn').click();
      return {testo:document.getElementById('fblDecisioniContatori').textContent.replace(/\\s+/g,' ').trim(),
        righe:LEGGI_TABELLA().length};
    })()`);
    assert.match(r.testo, /3/, 'il contatore deve dire quante righe ci sono: ' + r.testo);
    assert.match(r.testo, /2/, 'il contatore deve dire quante sono scartate: ' + r.testo);
    assert.match(r.testo, /1/, 'il contatore deve dire quante sono osservate: ' + r.testo);
    assert.equal(r.righe, 3);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. refresh automatico aggiorna i dati senza duplicare righe né accumulare timer', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify([VOCI[0]])});
      document.getElementById('fblPannelloDecisioniBtn').click();
      var prima=LEGGI_TABELLA().length;
      var timerDopoApertura=window.__chiamate.settimer;
      var v=VOCE('NUOVA','EURUSD',1.1,1.2,1.0,2);
      fblOmbraScrivi([${JSON.stringify(VOCI[0])},v]);
      fblDecisioniRicarica();
      var dopo=LEGGI_TABELLA().map(x=>x[1]);
      fblDecisioniRicarica(); fblDecisioniRicarica();
      var ancora=LEGGI_TABELLA().length;
      return {prima,dopo,ancora,timerDopoApertura,timerTotale:window.__chiamate.settimer};
    })()`);
    assert.equal(r.prima, 1, 'prova di controllo: parte una riga sola');
    assert.equal(r.dopo.length, 2, 'il refresh deve vedere la nuova voce');
    assert.ok(r.dopo.includes('EURUSD'), 'la nuova riga deve essere quella vera');
    assert.equal(r.ancora, 2, 'due refresh in piu non devono duplicare righe');
    // v2.2.144: un timer per il refresh della tabella e uno per il flusso live del disegno automatico.
    assert.equal(r.timerDopoApertura, 2, 'l apertura crea due intervalli, uno per scopo');
    assert.equal(r.timerTotale, 2, 'i refresh non devono creare altri timer');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. nessun POST, nessun ordine e nessuna preferenza salvata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify(VOCI)});
      document.getElementById('fblPannelloDecisioniBtn').click();
      fblDecisioniRicarica();
      var dopo=Object.keys(localStorage).sort();
      var nuove=dopo.filter(function(k){return window.__lsPrima.indexOf(k+'=')<0;});
      return {chiamate:window.__chiamate, nuove:nuove};
    })()`);
    assert.equal(r.chiamate.ordini.length, 0, 'il pannello non deve mai chiamare funzioni ordine');
    assert.equal(r.chiamate.fetch.filter(x => x.metodo !== 'GET').length, 0,
      'il pannello non deve mai fare POST/PUT/PATCH: ' + JSON.stringify(r.chiamate.fetch));
    // Solo le chiavi dedicate del confronto/disegno possono comparire: mai preferenze o ordini.
    for (const k of r.nuove) assert.ok(/^fbl_(confronto_finestra|confronto_note|decisioni_disegna_apertura)$/.test(k),
      'chiave inattesa salvata dal pannello: ' + JSON.stringify(r.nuove));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('9. chiusura e riapertura senza duplicati e con un solo timer', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify(VOCI)});
      var btn=document.getElementById('fblPannelloDecisioniBtn');
      btn.click(); var n1=LEGGI_TABELLA().length;
      btn.click(); var spento=document.getElementById('fblPannelloDecisioni').style.display;
      var puliti=window.__chiamate.cleartimer;
      btn.click(); var n2=LEGGI_TABELLA().length;
      return {n1,n2,spento,puliti,creati:window.__chiamate.settimer,ordini:window.__chiamate.ordini.length};
    })()`);
    assert.equal(r.n1, 3);
    assert.equal(r.spento, 'none', 'alla chiusura il pannello deve sparire');
    assert.ok(r.puliti >= 1, 'alla chiusura il timer deve essere pulito');
    assert.equal(r.n2, 3, 'la riapertura non deve duplicare righe');
    assert.equal(r.ordini, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('10. etichetta SIMULAZIONE / DATO LIVE / NON ORDINE REALE', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify(VOCI)});
      document.getElementById('fblPannelloDecisioniBtn').click();
      var p=document.getElementById('fblPannelloDecisioni');
      return p.textContent.replace(/\\s+/g,' ').trim();
    })()`);
    for (const t of ['SIMULAZIONE', 'DATO LIVE', 'NON ORDINE REALE']) {
      assert.ok(r.includes(t), 'nell intestazione deve comparire "' + t + '": ' + r);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('11. nessuna percentuale calcolata se manca lo storico', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      var v=VOCE('SENZA-STOr','XAUUSD',100,99,102,3); delete v.storico; delete v.rr_dopo_costi;
      PREPARA([v]);
      document.getElementById('fblPannelloDecisioniBtn').click();
      var celle=LEGGI_TABELLA()[0];
      return {rrDopo:celle[9]||'',percheSì:celle[14]||'',percheNo:celle[15]||''};
    })()`);
    // v2.2.144: il RR dopo costi si calcola dai prezzi reali, non dallo storico.
    assert.match(r.rrDopo, /^\d+[.,]\d{2}$/, 'RR dopo costi derivato dai prezzi: ' + r.rrDopo);
    assert.ok(!/%/.test(r.rrDopo), 'è un rapporto, non una percentuale: ' + r.rrDopo);
    assert.match(r.percheNo, /passo_09/, 'il perché no deve venire dalla checklist reale');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('12. con ?pipSlot=1 non duplica listener e non apre ordini', async () => {
  const {browser, pagina, errori} = await apriApp({query: '?pipSlot=1'});
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA(${JSON.stringify([VOCI[0]])});
      var btn=document.getElementById('fblPannelloDecisioniBtn');
      fblPannelloDecisioniInizializza(); fblPannelloDecisioniInizializza();
      btn.click();
      var acceso=(typeof fblPannelloDecisioniAttivo==='undefined')?null:fblPannelloDecisioniAttivo;
      var righe=LEGGI_TABELLA().length;
      return {acceso,righe,ordini:window.__chiamate.ordini.length,timer:window.__chiamate.settimer};
    })()`);
    assert.equal(r.acceso, true, 'un solo click deve aprire: due listener si annullerebbero');
    assert.equal(r.righe, 1, 'nessun doppione nella finestra duplicata');
    assert.equal(r.ordini, 0, 'la duplicata non invia ordini');
    assert.equal(r.timer, 2, 'due intervalli (tabella + flusso live) anche nella duplicata');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
