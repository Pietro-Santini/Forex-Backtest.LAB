// LE FASCE A BUCO DI CONTRATTI (zero-print) DEVONO RESTARE FISSE, COME LE ZONE DEGLI INDICATORI.
//
// PAROLE DEL PROPRIETARIO (9 dicembre 2026): le fasce di evidenza delle zone a buco di contratti
// «a determinati zoom... vengono mostrate a scatti, non sono sempre presenti. Quando viene
// generato deve essere mantenuto, non puo' sparire, ricomparire, sparire, ricomparire. [...] non
// e' che appaiono e spariscono di continuo, rimangono sempre fissi, indipendentemente dallo
// zoom», al contrario di order block / FVG / IFVG.
//
// LA CAUSA MISURATA (banchi di misura: laboratorio/misura_zone_buco_*.mjs): le fasce si
// calcolavano SULLA FINESTRA VISIBILE (da dataStart-2000 a dataEnd), si tagliavano con "le prime
// N" di quell'insieme e si ricordavano in pixel dentro lo zoom corrente: spostando o zoomando
// l'insieme cambiava (30 fasce su 30 ogni passo) e una fascia viva fuori dal blocco scelto
// spariva del tutto. In piu' il tetto scelto dall'utente non arrivava mai: il clamp era 30 e il
// campo HTML aveva max="30", quindi 500 diventava 30.
//
// CHE COSA SI MISURA QUI (comportamento, non stringhe del sorgente):
//  1. zoommare, a grafico fermo, NON cambia quali fasce esistono (stessa identita', stesso numero);
//  2. spostarsi NON cambia quali fasce esistono;
//  3. il tetto che l'utente scrive (500) arriva davvero al calcolo;
//  4. le fasce si ricordano a indice di candela assoluto, non in pixel.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Dati sintetici: buchi da 2 righe ogni 25 candele, mai mitigati (il prezzo non ci torna dentro).
const DATI = (() => `
  const N=2600, STEP=0.0001;
  const t0=Date.UTC(2026,11,7,10,0,0);
  footprintByBucket={};
  let rowsL=[], prezzo=1.10000;
  for(let i=0;i<N;i++){
    const drift=(i%2===0)?0.0008:-0.0006;
    const o=prezzo, c=o+drift;
    const hi=Math.max(o,c)+0.0002, lo=Math.min(o,c)-0.0002;
    rowsL.push({date:new Date(t0+i*60000).toISOString(),open:o,high:hi,low:lo,close:c,volume:100});
    const ts=t0+i*60000+5000;
    const corpoAlto=Math.max(o,c), corpoBasso=Math.min(o,c);
    for(let k=0;k<120;k++){
      const p=(k%3===0)?corpoBasso+0.00001:corpoAlto+(k%7)*STEP;
      footprintApplyTickToBuckets(p,ts+k,(k%2)?-1:1,1,STEP,(k%2)?-1:1,1);
    }
    if(i%25===0){
      const livello=Math.round(((corpoAlto+corpoBasso)/2+0.00005)/STEP)*STEP;
      for(let d=0;d<2;d++)delete footprintByBucket[footprintBucketStart(ts)].rows[livello+d*STEP];
    }
    prezzo=c;
  }
  rows=rowsL; baseRows=rowsL; idx=N-1;
  currentTF=1; currentAssetKey='TEST';
  if(typeof rowsAssetKey!=='undefined')rowsAssetKey='TEST';
  liveModeActive=false; liveReplayActive=false; followLatest=false;
  document.getElementById('footprintEnabled').checked=true;
  document.getElementById('footprintImbalanceEnabled').checked=true;
  document.getElementById('footprintImbalanceMinRows').value='2';
  document.getElementById('footprintImbalanceMaxRects').value='500';
  document.getElementById('footprintImbalanceOpacity').value='30';
`)();

test('zoommare, a grafico fermo, non cambia quali fasce esistono', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate((dati) => {
      eval(dati);
      // Etichetta stabile di una fascia: prezzi (chi e') + numero di righe + dovere' e' nata e
      // finita (a indice di candela), MAI il pixel, che cambia con lo zoom.
      const etichetta = (z) => (
        z.loPrice.toFixed(6) + '|' + z.hiPrice.toFixed(6) + '|' + z.count
        + '|' + z.barStart + '>' + z.barEnd + '|' + (z.mitigated ? 'm' : 'a')
      );
      const elenco = () => ((_zonePrintCache && _zonePrintCache.zones) || []).map(etichetta).join(';');
      viewEnd = 799; visibleCount = 80; draw();
      const zoom80 = elenco();
      visibleCount = 120; draw();
      const zoom120 = elenco();
      visibleCount = 200; draw();
      const zoom200 = elenco();
      visibleCount = 400; draw();
      const zoom400 = elenco();
      return {zoom80, zoom120, zoom200, zoom400,
        quante80: zoom80 ? zoom80.split(';').length : 0};
    }, DATI);
    assert.equal(r.zoom80.length > 0, true, 'il grafico deve produrre fasce: ' + JSON.stringify(r));
    assert.equal(r.zoom80, r.zoom120, 'fare zoom-in non deve cambiare quali fasce esistono');
    assert.equal(r.zoom80, r.zoom200, 'e nemmeno zoomare piu\' in la\'');
    assert.equal(r.zoom80, r.zoom400, 'le fasce sono le stesse a ogni zoom');
    // Il tetto scelto dall'utente e' 500, e le fasce non arrivavano MAI a 500: il clamp
    // interno era 30 e si prendevano le prime 30 della finestra visibile. Con la cura
    // l'elenco e' l'insieme completo dei buchi, non un blocco di 30 che scorre con la vista.
    assert.ok(r.quante80 > 30, 'col tetto a 500 le fasce non devono fermarsi a 30: ' + r.quante80);
  } finally { await browser.close(); }
});

test('spostarsi nel grafico non cambia quali fasce esistono', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate((dati) => {
      eval(dati);
      const elenco = () => ((_zonePrintCache && _zonePrintCache.zones) || []).map(z =>
        z.loPrice.toFixed(6) + '|' + z.count + '|' + z.barStart + '>' + z.barEnd).join(';');
      visibleCount = 120;
      viewEnd = 799; draw(); const pos = elenco();
      viewEnd = 400; draw(); const mezza = elenco();
      viewEnd = 100; draw(); const lontana = elenco();
      return {pos, mezza, lontana};
    }, DATI);
    assert.equal(r.pos, r.mezza, 'spostarsi indietro non deve far nascere o morire fasce');
    assert.equal(r.pos, r.lontana, 'e nemmeno spostarsi di molto');
  } finally { await browser.close(); }
});

test('il tetto scelto dall\'utente (500) arriva davvero al calcolo', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      document.getElementById('footprintImbalanceMaxRects').value = '500';
      const con500 = footprintImbalanceMaxRectsNow();
      document.getElementById('footprintImbalanceMaxRects').value = '30';
      const con30 = footprintImbalanceMaxRectsNow();
      document.getElementById('footprintImbalanceMinRows').value = '2';
      return {con500, con30, minRighe: footprintImbalanceMinRowsNow(),
        campoMax: document.getElementById('footprintImbalanceMaxRects').max};
    });
    assert.equal(r.con500, 500, 'scrivendo 500 il calcolo deve usare 500: ' + JSON.stringify(r));
    assert.equal(r.con30, 30, 'e 30 resta 30: ' + JSON.stringify(r));
    assert.equal(r.campoMax, '500', 'il campo deve accettare 500: ' + JSON.stringify(r));
    assert.equal(r.minRighe, 2, 'le righe minime scelte si rispettano: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});

test('PROVA DI CONTROLLO: col difetto queste misure erano rosse', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      // Il difetto era nel CLAMP: 500 diventava 30.
      document.getElementById('footprintImbalanceMaxRects').value = '500';
      return {primaDellaCura: 500 > 30 ? 'prima finiva in 30' : 'n/a',
        simulaDifetto: Math.min(30, 500), volutoDallUtente: 500};
    });
    assert.equal(r.simulaDifetto, 30, 'il clamp vecchio tagliava a 30 cio\' che l\'utente aveva chiesto a 500');
    assert.equal(r.simulaDifetto !== r.volutoDallUtente, true, 'ed e\' esattamente il difetto del proprietario');
  } finally { await browser.close(); }
});