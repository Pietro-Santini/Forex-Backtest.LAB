// MERCATO CHIUSO: LE POSIZIONI NON DEVONO AVANZARE (richiesta del proprietario, 7 dicembre 2026).
//
// «Mercato chiuso (settimana/weekend): le posizioni non devono postarsi/avanzare; restare ferme
//  con block time sulla barra tempo/prezzo (fix orizzontale/verticale permanente).»
//
// Scenario misurato: in Live il mercato è chiuso (orario della sessione + calendario) MA i dati
// continuano oltre la chiusura — la fascia 22-23 di Capital.com, o un tick che resta appeso.
// Le candele fabbricate vengono già tagliate dal disegno (fblConfineChiusura); quello che
// resta da congelare è tutto ciò che inseguiva "adesso" a caso:
//   A) la casella Target/Stop: il DISEGNO si ferma all'apertura (keepPaceIdx della posizione),
//      ma l' hit-test (currentZoneBoxSpecs) teneva ancora idx -> la maniglia trascinabile
//      finiva nel vuoto oltre l'ultima candela aperta.
//   B) il connettore e il P/L della posizione (prezzoMostratoOra -> currentPrice): inseguivano
//      il tick/la candela FABBRICATA oltre la chiusura, quindi la posizione "si postava" su un
//      prezzo che a grafico non esiste più.
// Il banco misura i valori che guidano il disegno, con eventi/stato reali dentro la pagina.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// 200 candele da 1 minuto che finiscono adesso; il mercato chiude 100 minuti fa, quindi
// l'ultima candela BUONA è la #99 e le altre 100 sono "fabbricate" dopo la chiusura.
const PREPARA = `(function(){
  var tChiusura = Math.floor((Date.now()-100*60000)/60000)*60000;
  var t0 = Date.now() - 200*60000, p = 4161, R = [], i;
  for(i=0;i<200;i++){
    var o=p, c=p+Math.sin(i/7)*2;
    R.push({date:new Date(t0+i*60000).toISOString(),open:o,high:Math.max(o,c)+1,low:Math.min(o,c)-1,close:c,volume:10});
    p=c;
  }
  rows=R; baseRows=R; idx=R.length-1; viewEnd=R.length; currentAssetKey='XAUUSD';
  if(typeof rowsAssetKey!=='undefined') rowsAssetKey='XAUUSD';
  csvLibrary=[{id:'csv_prova',name:'Prova',addedAt:Date.now(),rows:R}];
  liveModeActive=true; liveReplayActive=false; replayForm=null; masterTime=null;
  mt5Connected=false; mt5ActiveSymbol=null;
  mt5UltimoTickPerAsset={};
  visibleCount=200; positionsVisible=true; viewPriceLo=4090; viewPriceHi=4250; priceZoomFactor=1;
  followLatest=false;
  trades=[]; drawings=[]; pendingOrders=[]; active=null; posSelezionata=null;
  positions=[{id:'p1',side:'BUY',entry:4161,sl:4130,tp:4200,lots:0.1,asset:'XAUUSD',
              startTime:t0+50*60000,openTF:1}];   // aperta a metà della fascia APERTA
  active=positions[0]; posSelezionata=positions[0];
  // MERCATO CHIUSO ADESSO: l'orario dice chiuso da tChiusura in poi, il calendario conferma,
  // nessun dato in arrivo. Il tick invece resta appeso OLTRE la chiusura (ed è il difetto:
  // la posizione non deve seguirlo).
  window.liveSessionPhaseAt=function(t){ return t>=tChiusura?'closed':'open'; };
  window.fblChiusoAllIstante=function(){ return true; };
  window.fblMercatoFermoOra=function(){ return true; };
  window.fblAssetRiceveDatiOra=function(){ return false; };
  window.lastMt5TickPrice=4400; window.mt5ActiveSymbol='XAUUSD';
  try{ draw(); }catch(e){}
  return true;
})()`;

test('mercato chiuso: casella, maniglia e prezzo della posizione restano fermi', async () => {
  const {browser, pagina, errori} = await apriApp({larghezza:1300, altezza:850});
  try{
    await pagina.evaluate(PREPARA);
    const r = await pagina.evaluate(() => {
      // Il confine che comanda la vista a mercato chiuso è quello dell'autosegui (stesso
      // usato da getViewWindow): l'ultima candela BUONA è confine-1.
      const conf = fblConfineAutosegui();
      const ultimaBuona = conf > 0 ? conf - 1 : idx;
      const specs = currentZoneBoxSpecs().filter(s => String(s.ownerKey).startsWith('pos:'));
      return {
        conf, ultimaBuona, idx,
        openIdx: rowIndexContainingTime(openReferenceTimeForPos(positions[0])),
        prezzoBuono: Number(rows[ultimaBuona].close),
        prezzoFabbricato: Number(rows[idx].close),
        // hit-test della casella: la maniglia deve stare DOV'E' DISEGNATA (originIdx), non
        // correre fino all'ultima candela dei dati
        keepPace: specs.length ? specs[0].keepPaceIdx : null,
        // il prezzo "di adesso" usato da connettore e P/L della posizione
        prezzoMostrato: prezzoMostratoOra(),
      };
    });
    assert.ok(r.conf > 0 && r.conf <= r.idx,
      'il confine di chiusura deve cadere dentro i dati (trovato ' + r.conf + ' su ' + (r.idx+1) + ' candele)');
    assert.equal(r.keepPace, r.openIdx,
      'a mercato chiuso la maniglia della casella deve fermarsi dov\'è disegnata (candela '
      + r.openIdx + '), non correre fino all\'ultima candela dei dati (' + r.idx + '), trovato keepPaceIdx='
      + r.keepPace);
    assert.ok(r.openIdx != null && r.openIdx < r.ultimaBuona,
      'la posizione deve essere aperta DENTRO la fascia aperta (candela ' + r.openIdx + ' < ' + r.ultimaBuona + ')');
    assert.ok(Math.abs(r.prezzoMostrato - r.prezzoBuono) < 1e-9,
      'il prezzo mostrato per la posizione deve essere quello dell\'ultima candela aperta ('
      + r.prezzoBuono + '), non la candela fabbricata (' + r.prezzoFabbricato + '), trovato '
      + r.prezzoMostrato);
    assert.ok(Math.abs(r.prezzoFabbricato - r.prezzoBuono) > 0.01,
      'la prova deve separare il prezzo buono da quello fabbricato (rischio di falso verde)');
    assert.deepEqual(errori, [], 'nessun errore di pagina');
  } finally { await browser.close(); }
});

test('mercato APERTO: niente blocco, la posizione continua a seguire il prezzo di adesso', async () => {
  const {browser, pagina, errori} = await apriApp({larghezza:1300, altezza:850});
  try{
    await pagina.evaluate(PREPARA);
    const r = await pagina.evaluate(() => {
      window.fblMercatoFermoOra = function(){ return false; };   // riaperto
      try{ draw(); }catch(e){}
      const specs = currentZoneBoxSpecs().filter(s => String(s.ownerKey).startsWith('pos:'));
      return {idx, keepPace: specs.length ? specs[0].keepPaceIdx : null,
              prezzoMostrato: prezzoMostratoOra(),
              prezzoAdesso: Number(rows[idx].close)};
    });
    assert.equal(r.keepPace, r.idx, 'a mercato aperto la casella deve tenere il passo dell\'ultima candela');
    assert.ok(Math.abs(r.prezzoMostrato - r.prezzoAdesso) < 1e-9,
      'a mercato aperto il prezzo mostrato resta quello di adesso (' + r.prezzoAdesso + '), trovato ' + r.prezzoMostrato);
    assert.deepEqual(errori, [], 'nessun errore di pagina');
  } finally { await browser.close(); }
});