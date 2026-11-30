// GESTIONE AUTOMATICA IN DEMO + ORDINI DAL PANNELLO SALE — banco iniziale (rosso prima della cura).
//
// Ogni prova mette l'app nella situazione e guarda il COMPORTAMENTO: modifiche stop, chiusure,
// journal e ordini intercettati. Nessun POST vero esce dal banco (`apriApp` blocca la rete e qui
// si sostituiscono le funzioni che inviano ordini prima di ogni azione).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = () => {
  window.__c = {fetch: [], modifica: [], chiusure: [], ordini: [], verifica: 0};
  const fetchVero = window.fetch;
  window.fetch = function (u, op) {
    window.__c.fetch.push({url: String(u), metodo: (op && op.method) || 'GET'});
    return fetchVero.apply(this, arguments);
  };
  window.fetchMt5WithTimeout = async (path, op) => {
    window.__c.modifica.push({path, body: JSON.parse((op && op.body) || '{}')});
    return {ok: true, status: 200};
  };
  window.closeMt5PositionReal = async (pos, motivo, opz) => {
    window.__c.chiusure.push({ticket: pos.mt5Ticket, motivo, opz});
    return true;
  };
  window.placeRealMt5Order = (...a) => { window.__c.ordini.push(a); return 77; };
  window.fblAutoInviaOrdineDemo = (...a) => { window.__c.ordini.push(['auto', a]); return true; };
  mt5Connected = true; liveModeActive = true; liveReplayActive = false;
  mt5AccountInfo = {login: 123456, server: 'Demo-Demo', reale: false, balance: 10000};
  positions = []; currentAssetKey = 'XAUUSD';
};

const POSIZIONE = (ticket, extra = {}) => ({
  id: 'pos' + ticket, mt5Ticket: ticket, asset: 'XAUUSD', side: 'BUY', entry: 41000,
  sl: 40975, tp: 41200, lots: 0.1, demoGestione: true, origine: 'demo_sale',
  prezzo: 41050, controlliFalliti: 0, controlliTotali: 22, strutturaValida: true,
  ...extra
});

const SEGNALE = (extra = {}) => ({
  id: 'seg-1', confidenza: 'alta', rischio: 0.5,
  segnale: {strumento: 'XAUUSD', direzione: 'BUY', entrata: 41000,
    stop_loss: 40975, take_profit: [41200]},
  ...extra
});

const SORGENTE = `
const PREPARA = ${PREPARA.toString()};
const POSIZIONE = ${POSIZIONE.toString()};
const SEGNALE = ${SEGNALE.toString()};
`;

test('1. interruttore di gestione automatica esiste ed è SPENTO di default', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var cb=document.getElementById('fblGestioneDemoToggle');
      return {esiste:!!cb, checked:cb?cb.checked:null,
        attivo:(typeof fblGestioneDemoAttiva==='function')?fblGestioneDemoAttiva():null};
    })()`);
    assert.equal(r.esiste, true, 'l interruttore dedicato deve essere nel pannello');
    assert.equal(r.checked, false, 'di default deve essere spento');
    assert.equal(r.attivo, false, 'la gestione automatica non deve partire accesa');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. verifica demo: conto reale o sconosciuto rifiuta e non fa POST', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var demo=fblGestioneDemoVerificaConto();
      mt5AccountInfo={login:999,server:'FTMO',reale:true,balance:10000};
      var reale=fblGestioneDemoVerificaConto();
      mt5AccountInfo={login:999,server:'?',reale:null,balance:10000};
      var ignoto=fblGestioneDemoVerificaConto();
      return {demo,reale,ignoto,motivo:fblGestioneDemoMotivoUltimo,
        post:window.__c.fetch.filter(function(x){return x.metodo!=='GET';}).length};
    })()`);
    assert.equal(r.demo, true, 'un conto demo collegato deve passare');
    assert.equal(r.reale, false, 'un conto reale non può gestire in automatico');
    assert.equal(r.ignoto, false, 'un conto di tipo sconosciuto non può gestire');
    assert.match(r.motivo, /demo/i, 'il motivo deve dire che serve un conto demo');
    assert.equal(r.post, 0, 'la verifica da sola non fa POST');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. break-even a 1R una sola volta, con motivo numerico e senza peggiorare lo stop', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblGestioneDemoToggle').click();
      positions=[POSIZIONE(101,{prezzo:41025})];  // 1R esatto (25 punti di rischio)
      await fblGestioneDemoGiro(); await fblGestioneDemoGiro();
      var j=fblGestioneDemoJournal.filter(function(x){return x.ticket===101;});
      return {modifica:window.__c.modifica, journal:j, sl:positions[0].sl,
        ordini:window.__c.ordini.length};
    })()`);
    assert.equal(r.modifica.length, 1, 'il BE deve essere mandato una sola volta: ' + JSON.stringify(r.modifica));
    assert.equal(Number(r.modifica[0].body.sl), 41000, 'lo stop va a pareggio');
    assert.ok(Number(r.modifica[0].body.sl) > 40975, 'lo stop deve migliorare, non peggiorare');
    assert.equal(r.journal.length, 1, 'una sola decisione nel journal');
    assert.match(JSON.stringify(r.journal[0]), /1[.,]0|R=1/, 'il motivo deve contenere il numero di R');
    assert.ok(Number(r.sl) >= 41000, 'anche lo stop locale deve essere migliorato');
    assert.equal(r.ordini, 0, 'la gestione non apre posizioni nuove');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. stop-profit a 2R una sola volta, mai sotto uno stop già migliorato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblGestioneDemoToggle').click();
      positions=[POSIZIONE(102,{prezzo:41125,sl:41000,slIniziale:40975})];  // stop già a BE, rischio iniziale 25
      await fblGestioneDemoGiro(); await fblGestioneDemoGiro();
      return {modifica:window.__c.modifica,
        journal:fblGestioneDemoJournal.filter(function(x){return x.ticket===102;})};
    })()`);
    assert.equal(r.modifica.length, 1, 'una sola modifica per il ticket: ' + JSON.stringify(r.modifica));
    assert.equal(Number(r.modifica[0].body.sl), 41025, 'a 2R lo stop va a +1R');
    assert.equal(r.journal.length, 1);
    assert.match(JSON.stringify(r.journal[0]), /2[.,]0|R=2/, 'motivo numerico');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. chiusura anticipata con motivo numerico nel Journal', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblGestioneDemoToggle').click();
      // La regola 14 chiude in automatico SOLO in profitto netto: il profitto va dichiarato.
      positions=[POSIZIONE(103,{prezzo:41020,profit:25,strutturaValida:false,controlliFalliti:2,controlliTotali:22})];
      await fblGestioneDemoGiro(); await fblGestioneDemoGiro();
      return {chiusure:window.__c.chiusure,
        journal:fblGestioneDemoJournal.filter(function(x){return x.ticket===103;})};
    })()`);
    assert.equal(r.chiusure.length, 1, 'la chiusura anticipata va mandata una sola volta');
    assert.match(r.chiusure[0].motivo, /2\/22/, 'il motivo deve dire quanti controlli sono falliti');
    assert.equal(r.journal.length, 1, 'la decisione va nel journal');
    assert.match(JSON.stringify(r.journal[0]), /2/, 'il journal deve contenere il numero');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. nessuna azione su posizioni manuali o con valori null', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblGestioneDemoToggle').click();
      positions=[
        POSIZIONE(201,{demoGestione:false,prezzo:41100}),
        POSIZIONE(202,{sl:null,prezzo:41100}),
        POSIZIONE(203,{entry:null,prezzo:41100}),
        POSIZIONE(204,{tp:null,prezzo:41100,strutturaValida:false,controlliFalliti:1})
      ];
      await fblGestioneDemoGiro();
      return {modifica:window.__c.modifica.length,chiusure:window.__c.chiusure.length,
        journal:fblGestioneDemoJournal.length};
    })()`);
    assert.equal(r.modifica, 0, 'nessun stop toccato su posizioni manuali o con dati mancanti');
    assert.equal(r.chiusure, 0, 'nessuna chiusura con valori null');
    assert.equal(r.journal, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. dal pannello sale: niente ordine con confidenza bassa o rischio diverso da 0,50%', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var bassa=fblSaleInviaDemo(SEGNALE({id:'bassa',confidenza:'bassa'}));
      var rischio=fblSaleInviaDemo(SEGNALE({id:'rischio',rischio:1}));
      var nullo=fblSaleInviaDemo(SEGNALE({id:'nullo',rischio:null}));
      return {bassa,rischio,nullo,motivo:fblSaleDemoMotivoUltimo,ordini:window.__c.ordini.length,
        post:window.__c.fetch.filter(function(x){return x.metodo!=='GET';}).length};
    })()`);
    assert.equal(r.bassa, false, 'confidenza bassa non può aprire');
    assert.equal(r.rischio, false, 'rischio diverso da 0,50% non può aprire');
    assert.equal(r.nullo, false, 'rischio mancante non può aprire');
    assert.match(r.motivo, /0,50|confidenza/i, 'il motivo deve dire quale regola ha rifiutato');
    assert.equal(r.ordini, 0, 'nessun ordine');
    assert.equal(r.post, 0, 'nessun POST');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. ordine demo solo con alta confidenza, 0,50%, conto verificato e meno di 5 posizioni/asset', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      positions=[POSIZIONE(301),POSIZIONE(302),POSIZIONE(303),POSIZIONE(304)];
      var ok=fblSaleInviaDemo(SEGNALE({id:'ok'}));
      var ordini=window.__c.ordini.length;
      positions=Array.from({length:5},function(_,i){return POSIZIONE(400+i);});
      var pieno=fblSaleInviaDemo(SEGNALE({id:'pieno'}));
      return {ok,ordini,pieno,ultimo:window.__c.ordini[0],motivo:fblSaleDemoMotivoUltimo,
        post:window.__c.fetch.filter(function(x){return x.metodo!=='GET';}).length};
    })()`);
    assert.equal(r.ok, true, 'un segnale valido deve poter aprire in demo');
    assert.equal(r.ordini, 1, 'esattamente un ordine');
    assert.equal(r.ultimo[0], 'BUY');
    assert.equal(Number(r.ultimo[1].sl), 40975, 'lo stop viene dal segnale, non inventato');
    assert.equal(r.ultimo[1].meta.rischio, 0.5, 'il rischio richiesto è 0,50%');
    assert.equal(r.ultimo[1].meta.confidenza, 'alta');
    assert.equal(r.pieno, false, 'con 5 posizioni sullo stesso asset non si apre');
    assert.match(r.motivo, /5/, 'il motivo deve citare il tetto di 5');
    assert.equal(r.post, 0, 'nessun POST vero dal banco');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('9. verifica demo immediata prima dell invio: se cambia, l ordine non parte', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var vero=fblGestioneDemoVerificaConto, n=0;
      fblGestioneDemoVerificaConto=function(){ n++; return n<2; };
      var esito=fblSaleInviaDemo(SEGNALE({id:'cambio'}));
      fblGestioneDemoVerificaConto=vero;
      return {esito,n,ordini:window.__c.ordini.length,motivo:fblSaleDemoMotivoUltimo};
    })()`);
    assert.equal(r.n, 2, 'la verifica va fatta due volte: all inizio e subito prima dell invio');
    assert.equal(r.esito, false, 'se la verifica cambia l ordine non parte');
    assert.equal(r.ordini, 0);
    assert.match(r.motivo, /demo/i);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('10. profili Prop Firm e conto libero restano separati', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var profiloLibero=fblSaleProfilo();
      var a=fblSaleInviaDemo(SEGNALE({id:'stesso'}));
      isPropFirmMode=true;
      var profiloProp=fblSaleProfilo();
      var b=fblSaleInviaDemo(SEGNALE({id:'stesso'}));
      var c=fblSaleInviaDemo(SEGNALE({id:'stesso'}));
      return {profiloLibero,profiloProp,a,b,c,ordini:window.__c.ordini.length,
        meta:window.__c.ordini.map(function(x){return x[1].meta.profilo;})};
    })()`);
    assert.equal(r.profiloLibero, 'libero');
    assert.equal(r.profiloProp, 'prop');
    assert.equal(r.a, true, 'il primo profilo apre');
    assert.equal(r.b, true, 'lo stesso segnale sull altro profilo non e un doppione');
    assert.equal(r.c, false, 'lo stesso segnale sullo stesso profilo non si ripete');
    assert.deepEqual(r.meta, ['libero','prop']);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('11. pannello sale e ordini con ?pipSlot=1 senza duplicati né POST', async () => {
  const {browser, pagina, errori} = await apriApp({query: '?pipSlot=1'});
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      tgSegnaliRicevuti=[SEGNALE({id:'pip-card'})];
      tgRenderPannello();
      fblPannelloDecisioniInizializza();
      var btn=document.querySelector('[data-fbl-sale-demo]');
      var bottonePresente=!!btn;
      var e=fblSaleInviaDemo(SEGNALE({id:'pip'}));
      fblSaleInviaDemo(SEGNALE({id:'pip'}));
      return {bottonePresente,e,ordini:window.__c.ordini.length,timer:window.__c.settimer||0,
        post:window.__c.fetch.filter(function(x){return x.metodo!=='GET';}).length};
    })()`);
    assert.equal(r.bottonePresente, true, 'il pulsante demo deve esserci nel pannello sale');
    assert.equal(r.e, true);
    assert.equal(r.ordini, 1, 'nessun doppione nella finestra duplicata');
    assert.equal(r.post, 0, 'nessun POST');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('12. R=4 con stop iniziale: UN solo POST per giro e stop-profit finale atteso', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    // entry 41000 / sl 40975 / prezzo 41100: R=4. Prima della cura partivano BE e stop-profit
    // nello stesso giro, due /order/modify con esito finale dipendente dall ordine di arrivo.
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblGestioneDemoToggle').click();
      positions=[POSIZIONE(104,{prezzo:41100})];
      await fblGestioneDemoGiro(); await fblGestioneDemoGiro();
      return {modifica:window.__c.modifica, sl:positions[0].sl,
        journal:fblGestioneDemoJournal.filter(function(x){return x.ticket===104;})};
    })()`);
    assert.equal(r.modifica.length, 1, 'un solo /order/modify anche a R=4: ' + JSON.stringify(r.modifica));
    assert.equal(Number(r.modifica[0].body.sl), 41025, 'lo stop va direttamente a +1R');
    assert.equal(Number(r.sl), 41025, 'lo stop finale atteso e 41025');
    assert.equal(r.journal.length, 1, 'una sola decisione journalata');
    assert.equal(r.journal[0].azione, 'STOP_PROFIT', 'a R>=2 si salta il BE');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('13. asset diverso da quello a grafico: flag dal ticket e gestione attiva', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      currentAssetKey='XAUUSD';
      var seg=SEGNALE({id:'altro-asset'});
      seg.segnale.strumento='EURUSD';
      seg.segnale.entrata=1.1; seg.segnale.stop_loss=1.0975;
      seg.segnale.take_profit=[1.11];
      var ok=fblSaleInviaDemo(seg);
      await Promise.resolve();   // il ticket torna dall invio dell ordine
      // La posizione arriva DOPO da fetchMt5Positions, senza i flag locali.
      positions=[{id:'da-ponte',mt5Ticket:77,asset:'EURUSD',side:'BUY',entry:1.1,
        sl:1.0975,tp:1.11,lots:0.1,prezzo:1.1030}];
      document.getElementById('fblGestioneDemoToggle').click();
      await fblGestioneDemoGiro();
      return {ok, meta:window.__c.ordini[0][1].meta,
        flag:positions[0].demoGestione, struttura:positions[0].strutturaValida,
        modifica:window.__c.modifica, sl:positions[0].sl,
        journal:fblGestioneDemoJournal.filter(function(x){return x.ticket===77;})};
    })()`);
    assert.equal(r.ok, true, 'l ordine demo su altro asset deve partire');
    assert.equal(r.meta.demoGestione, true, 'il flag deve viaggiare nel meta dell ordine');
    assert.equal(r.meta.strutturaValida, true, 'la struttura valida deve viaggiare nel meta');
    assert.equal(r.flag, true, 'la posizione arrivata dal ponte deve essere riconosciuta come demo');
    assert.equal(r.struttura, true);
    assert.equal(r.modifica.length, 1, 'la gestione deve agire davvero: ' + JSON.stringify(r.modifica));
    assert.ok(Math.abs(Number(r.modifica[0].body.sl) - 1.1) < 1e-9, 'BE a 1.1000');
    assert.equal(r.journal.length, 1, 'la decisione va nel journal');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('14. POST fallito: nessuna dedup, errore nel Journal e ritento possibile', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async()=>{ ${SORGENTE}
      PREPARA();
      document.getElementById('fblGestioneDemoToggle').click();
      positions=[POSIZIONE(105,{prezzo:41025})];
      var okVero=window.fetchMt5WithTimeout;
      window.fetchMt5WithTimeout=async function(path,op){
        window.__c.modifica.push({path:path,body:JSON.parse(op.body)});
        return {ok:false,message:'rifiutato dal ponte'}; };
      await fblGestioneDemoGiro(); await fblGestioneDemoGiro();
      var falliti=window.__c.modifica.length, slDopoFallimento=positions[0].sl;
      window.fetchMt5WithTimeout=okVero;
      await fblGestioneDemoGiro();
      return {falliti, slDopoFallimento, tentativi:window.__c.modifica.length,
        slFinale:positions[0].sl,
        errori:fblGestioneDemoJournal.filter(function(x){return x.azione==='ERRORE_BREAK_EVEN';}),
        decisioni:fblGestioneDemoJournal.filter(function(x){return x.azione==='BREAK_EVEN';})};
    })()`);
    assert.equal(r.falliti, 2, 'due POST falliti: la chiave NON deve essere segnata');
    assert.equal(Number(r.slDopoFallimento), 40975, 'lo stop locale non si muove se il POST fallisce');
    assert.equal(r.errori.length, 2, 'ogni fallimento va nel Journal');
    assert.match(JSON.stringify(r.errori[0]), /rifiutato dal ponte/, 'il motivo dell errore deve esserci');
    assert.equal(r.tentativi, 3, 'dopo il ripristino del ponte il ritento deve partire');
    assert.equal(Number(r.slFinale), 41000, 'al successo lo stop va a pareggio');
    assert.equal(r.decisioni.length, 1, 'una sola decisione di successo');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
