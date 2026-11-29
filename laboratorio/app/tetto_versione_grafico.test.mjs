// 8.6.22 — TETTO CUMULATIVO E VERSIONE DEL DOCUMENTO DEI DISEGNI CONDIVISI.
//
// MISURATO (sonda browser, rete spenta, Firebase/Canvas finti, orologio fissato):
//  - graficoSalva() scrive SEMPRE nello stesso documento users/{uid}/data/grafico con
//    {v:1, voci, at} e merge:true: le chiavi si accumulano. Documento a 1.416.526 byte
//    dopo 30 minuti di delta da ~40 KB, 7 scritture rifiutate dal limite di 1 MB;
//  - il controllo a ~8690 guarda SOLO il byte del DELTA corrente (980 KB bloccati,
//    40 KB accettati anche a 1 MB cumulativo);
//  - `v` resta 1 per sempre (e' il marcatore di schema), la freschezza vera e' `at`.
//
// Il bando che misurava lo split fisico per asset resta in laboratorio/da_curare/:
// cambiare il percorso del documento richiederebbe la migrazione dei dati del proprietario
// e NON fa parte di questa correzione. Qui si chiede soltanto che il documento UNICO resti
// sotto il tetto, che la versione avanzi e che il blocco del delta funzioni ancora.
//
// I byte sono contati con fblByteUtf8 (UTF-8 reale), non con .length (unita' UTF-16).
// Lancio: node --test laboratorio/app/tetto_versione_grafico.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Firebase finto, ma il codice dell'app e' quello vero. Attenzione: il modulo cloud importa
// Firebase QUATTRO volte (app/auth/firestore/functions), quindi l'accumulatore va creato una
// sola volta, altrimenti l'ultimo import azzera il registro delle scritture.
const FIREBASE_FINTO = `
const S = globalThis.__bancoGrafico || (globalThis.__bancoGrafico = {scritture:[], documenti:{}});
function byteDi(x){
  const t = JSON.stringify(x);
  if(typeof window.fblByteUtf8 === 'function'){
    const n = window.fblByteUtf8(t, {encode: s => new TextEncoder().encode(s)});
    if(n != null) return n;
  }
  return new TextEncoder().encode(t).length;
}
export const initializeApp = () => ({name:'banco'});
export const getAuth = () => ({});
export const onAuthStateChanged = () => () => {};
export const onIdTokenChanged = () => () => {};
export const signOut = async () => {};
export const getFirestore = () => ({});
export const doc = (...a) => ({__percorso: a.map(String)});
export const getDoc = async (rif) => {
  if(S.falliLeggi) throw new Error('lettura non riuscita');
  const p = ((rif && rif.__percorso) || []).slice(1).join('/');
  const d = S.documenti[p];
  return {exists:()=>!!d, data:()=>d ? JSON.parse(JSON.stringify(d)) : {}};
};
export const setDoc = async (rif, dati, opz) => {
  const p = ((rif && rif.__percorso) || []).slice(1).join('/');
  const merge = !!(opz && opz.merge);
  const vecchio = S.documenti[p];
  const documento = merge ? (vecchio || {v:1, voci:{}}) : {};
  documento.v = (dati && dati.v);
  documento.versione = (dati && dati.versione);
  documento.at = (dati && dati.at);
  const voci = (dati && dati.voci) || {};
  documento.voci = merge
    ? Object.assign(documento.voci || {}, JSON.parse(JSON.stringify(voci)))
    : JSON.parse(JSON.stringify(voci));
  S.documenti[p] = documento;
  const byteDocumento = byteDi(documento);
  S.scritture.push({percorso:p, v:documento.v, versione:documento.versione, at:documento.at,
    voci:Object.keys(voci).length, byteDocumento, merge,
    byteDelta:byteDi(voci)});
  // Limite vero di Firestore: 1 MB per documento.
  if(byteDocumento > 1024*1024) throw new Error('documento oltre 1 MB');
};
export const onSnapshot = () => () => {};
export const serverTimestamp = () => Date.now();
export const arrayUnion = (...x) => x;
export const getFunctions = () => ({});
export const httpsCallable = () => async () => ({data:{}});
`;

async function apriConSpia() {
  return apriApp({primaDiNavigare: async p => {
    await p.route('**/firebasejs/**', r => r.fulfill({status:200,
      contentType:'text/javascript', body:FIREBASE_FINTO}));
  }});
}

// Un disegno della forma che l'app serializza davvero.
const DISEGNO = `function disegno(id, i){
  return {id:id+'-'+i, type:'trendline', p1:{time:1760000000000+i*60000, price:2000+i},
    p2:{time:1760000300000+i*60000, price:2001+i}, color:'#3ea6ff', width:2,
    dashed:false, label:'livello '+i+' '+id};
}`;
const PERCORSO = 'users/UTENTE-DI-PROVA/data/grafico';

const INIZIO = `(function(){
  const S=globalThis.__bancoGrafico, c=window.fxbtCloud;
  if(!c||!S) return {manca:true};
  c.uid='UTENTE-DI-PROVA';
  S.scritture=[]; S.documenti={};
  const OrigDate=Date; let ora=1760000000000;
  function MockDate(...a){ return a.length ? new OrigDate(...a) : new OrigDate(ora); }
  MockDate.now=()=>ora; MockDate.UTC=OrigDate.UTC;
  MockDate.parse=OrigDate.parse; MockDate.prototype=OrigDate.prototype;
  Date=MockDate;
  globalThis.__bancoOra=(x)=>{ ora=x; };
  globalThis.__bancoDateOrig=OrigDate;
  ${DISEGNO}
  globalThis.__bancoDisegno=disegno;
  globalThis.__bancoByte=(x)=>window.fblByteUtf8(JSON.stringify(x),
    {encode:s=>new TextEncoder().encode(s)});
  graficoAttivo=true; graficoDaInviare=new Set(); graficoT={};
  graficoVisto={}; graficoInAttesa={}; __graficoUltimaFirma=null;
  graficoAvvisoPieno=false; graficoUltimoInvioAt=0; currentAssetKey='';
  try{ graficoPotate={}; }catch(e){}
  try{ if(c._graficoSpecchio!==undefined) c._graficoSpecchio=null; }catch(e){}
  try{ if(c._graficoVersione!==undefined) c._graficoVersione=0; }catch(e){}
  return {pronto:true};
})()`;

test('8.6.22: tante scritture piccole non superano il tetto cumulativo di 900 KB', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico;
        const ASSETS=['EURUSD','GBPUSD','XAUUSD','USDJPY','NAS100','BTCUSD','AUDUSD',
          'USDCAD','EURJPY','SP500','GER40','OIL','CHFJPY','NZDUSD','EURAUD','USDCHF',
          'EURCAD','GBPJPY','AUDNZD','CADJPY','EURCHF','NZDJPY','GBPCHF','USDMXN',
          'USDZAR','EURNOK','EURSEK','USDTRY','USDPLN','EURGBP'];
        const base=[]; for(let i=0;i<260;i++) base.push(globalThis.__bancoDisegno('base',i));
        const BASE=JSON.stringify(base);
        assetDrawings={live:{}}; indicatorsByMode={};
        ASSETS.forEach(a=>{ assetDrawings.live[a]=JSON.parse(BASE); });
        const PERCORSO=${JSON.stringify(PERCORSO)};
        const righe=[];
        for(let minuto=0;minuto<28;minuto++){
          globalThis.__bancoOra(1760000000000+(minuto+1)*60000);
          const a=ASSETS[minuto], k='live|'+a;
          assetDrawings.live[a][0].label='modificato al minuto '+minuto;
          graficoT[k]=Date.now(); graficoDaInviare.add(k);
          await graficoInviaOra();
          const d=S.documenti[PERCORSO];
          righe.push({minuto:minuto+1, byte:d?globalThis.__bancoByte(d):0,
            errore:graficoStat.errore, coda:graficoDaInviare.size,
            delta:base.length?BASE.length:0});
        }
        // Manda tutto: le 30 chiavi insieme superano il delta di 900 KB. La coda delle
        // modifiche in attesa NON va azzerata: deve restare per la riprova.
        globalThis.__bancoOra(1760000000000+29*60000);
        graficoTutteLeChiavi().forEach(k=>{ graficoT[k]=Date.now()+1; graficoDaInviare.add(k); });
        const codaPrima=graficoDaInviare.size;
        await graficoInviaOra();
        const codaDopo=graficoDaInviare.size;
        const d=S.documenti[PERCORSO];
        return {righe, byteMax:Math.max.apply(null,righe.map(x=>x.byte)),
          byteFinale:d?globalThis.__bancoByte(d):0, deltaSingolo:BASE.length,
          codaPrima, codaDopo, scritture:S.scritture.length,
          erroreFinale:graficoStat.errore, avviso:graficoAvvisoPieno};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('8.6.22 CUMULATIVO: delta singolo', r.deltaSingolo, 'byte | documento max',
      r.byteMax, 'byte | finale', r.byteFinale, 'byte | scritture', r.scritture,
      '| coda Manda tutto', r.codaPrima, '->', r.codaDopo, '| errore', JSON.stringify(r.erroreFinale));
    assert.ok(r.deltaSingolo > 20*1024 && r.deltaSingolo < 900*1024,
      'il banco deve costruire delta piccoli (circa 40 KB), non uno enorme');
    assert.ok(r.byteMax <= 900*1024,
      'il DOCUMENTO cumulativo non deve superare 900 KB, invece: ' + r.byteMax);
    assert.ok(r.scritture >= 28,
      'le modifiche devono continuare a essere scritte, non bloccarsi tutte: ' + r.scritture);
    assert.equal(r.righe.filter(x=>!!x.errore).length, 0,
      'nessuna scrittura deve fallire per il limite di 1 MB di Firestore');
    assert.ok(r.codaPrima > 0, 'Manda tutto deve mettere in coda tutte le chiavi');
    assert.equal(r.codaDopo, r.codaPrima,
      'se la scrittura e rimandata per il tetto, le modifiche in attesa devono restare in coda: '
      + r.codaPrima + ' -> ' + r.codaDopo);
  } finally { await browser.close(); }
});

test('8.6.22: la versione avanza fra due scritture, v resta 1 e at resta la data', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico, c=window.fxbtCloud;
        await c.graficoSalva({k:{t:Date.now(),d:'[]'}});
        globalThis.__bancoOra(Date.now()+60000);
        await c.graficoSalva({k:{t:Date.now(),d:'[1]'}});
        return {righe:S.scritture.map(x=>({v:x.v, versione:x.versione, at:x.at}))};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('8.6.22 VERSIONI =', JSON.stringify(r.righe));
    assert.equal(r.righe.length, 2, 'devono esserci due scritture da confrontare');
    assert.ok(r.righe.every(x=>x.v===1), 'v resta il marcatore di schema, non la versione');
    assert.ok(r.righe.every(x=>Number.isFinite(Number(x.at)) && Number(x.at)>0),
      'at resta la data di freschezza del documento');
    assert.ok(Number(r.righe[1].versione) > Number(r.righe[0].versione),
      'la versione deve avanzare fra due scritture dello stesso documento: '
      + JSON.stringify(r.righe));
  } finally { await browser.close(); }
});

test('8.6.22: PROVA DI CONTROLLO: un delta oltre 900 KB resta bloccato', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico;
        const riga=[]; for(let i=0;i<9000;i++) riga.push(globalThis.__bancoDisegno('big',i));
        assetDrawings={live:{BIG:riga}}; indicatorsByMode={};
        const k='live|BIG';
        graficoT[k]=Date.now(); graficoDaInviare.add(k);
        const codaPrima=graficoDaInviare.size;
        await graficoInviaOra();
        return {scritture:S.scritture.length, avviso:graficoAvvisoPieno,
          byte:globalThis.__bancoByte(riga), codaPrima, codaDopo:graficoDaInviare.size};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('8.6.22 CONTROLLO: delta', r.byte, 'byte | scritture', r.scritture,
      '| avviso', r.avviso, '| coda', r.codaPrima, '->', r.codaDopo);
    assert.ok(r.byte > 900*1024, 'il banco deve costruire un delta davvero oltre 900 KB');
    assert.equal(r.scritture, 0, 'sopra 900 KB di delta non si deve scrivere');
    assert.equal(r.avviso, true, 'deve essere mostrato l avviso di documento troppo pesante');
    assert.ok(r.codaDopo > 0,
      'anche qui la modifica in attesa deve restare in coda, non essere azzerata');
  } finally { await browser.close(); }
});

// ---------- REVISIONE 8.6.22: sei difetti segnalati dal revisore ----------

test('rev 1: una chiave remota mai letta sopravvive alla riscrittura; se la lettura fallisce non si riscrive', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico, c=window.fxbtCloud;
        const PERCORSO=${JSON.stringify(PERCORSO)};
        const base=[]; for(let i=0;i<260;i++) base.push(globalThis.__bancoDisegno('vecchia',i));
        const BASE=JSON.stringify(base);
        const remoto={};
        for(let i=0;i<19;i++) remoto['live|OLD'+i]={t:1000+i,d:BASE};
        remoto['live|B']={t:9999999999999,d:BASE};
        S.documenti[PERCORSO]={v:1,versione:1,at:Date.now(),voci:JSON.parse(JSON.stringify(remoto))};
        // Lo specchio locale NON ha mai visto la chiave live|B (dispositivo altro).
        c._graficoSpecchio={voci:JSON.parse(JSON.stringify(remoto))};
        delete c._graficoSpecchio.voci['live|B'];
        const prima=Object.keys(remoto);
        const ok=await c.graficoSalva({'live|NEW':{t:Date.now(),d:'[]'}});
        const dopo=Object.keys(S.documenti[PERCORSO].voci);
        const byte=globalThis.__bancoByte(S.documenti[PERCORSO]);
        // Ora la lettura remota fallisce: non si deve riscrivere e la coda resta.
        S.falliLeggi=true;
        c._graficoSpecchio={voci:JSON.parse(JSON.stringify(remoto))};
        delete c._graficoSpecchio.voci['live|B'];
        const scritturePrima=S.scritture.length;
        const ok2=await c.graficoSalva({'live|ALTRO':{t:Date.now(),d:'[]'}});
        return {primaB:prima.indexOf('live|B')>=0, ok, dopoB:dopo.indexOf('live|B')>=0,
          nuovo:dopo.indexOf('live|NEW')>=0,
          potate:prima.filter(k=>dopo.indexOf(k)<0).length, byte,
          ok2, scritturePrima, scrittureDopo:S.scritture.length};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('rev 1 CROSS-DEVICE: remoto B', r.primaB, '-> dopo riscrittura', r.dopoB,
      '| chiavi potate', r.potate, '| byte', r.byte, '| lettura guasta ok=', r.ok2,
      '| scritture', r.scritturePrima, '->', r.scrittureDopo);
    assert.ok(r.primaB && r.nuovo, 'il banco deve preparare una chiave remota e una locale');
    assert.ok(r.potate > 0, 'la riscrittura deve aver potato almeno una chiave vecchia');
    assert.equal(r.dopoB, true,
      'la chiave scritta da un altro dispositivo e mai letta NON va cancellata dalla riscrittura');
    assert.ok(r.byte <= 900*1024, 'anche dopo aver unito il remoto il documento resta sotto il tetto');
    assert.equal(r.ok2, false, 'se la lettura del documento remoto fallisce, graficoSalva deve rifiutare');
    assert.equal(r.scrittureDopo, r.scritturePrima,
      'con la lettura guasta non si deve scrivere niente');
  } finally { await browser.close(); }
});

test('rev 2: due tentativi consecutivi bloccati non azzerano la coda; poi si scrive', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico;
        const riga=[]; for(let i=0;i<9000;i++) riga.push(globalThis.__bancoDisegno('big',i));
        assetDrawings={live:{BIG:riga}}; indicatorsByMode={};
        const k='live|BIG';
        graficoT[k]=Date.now(); graficoDaInviare.add(k);
        await graficoInviaOra(); const coda1=graficoDaInviare.size;
        await graficoInviaOra(); const coda2=graficoDaInviare.size;
        // Ora il contenuto diventa piccolo: la terza chiamata DEVE scrivere.
        assetDrawings={live:{BIG:[globalThis.__bancoDisegno('piccolo',1)]}};
        graficoT[k]=Date.now()+1; graficoDaInviare.add(k);
        await graficoInviaOra();
        return {coda1, coda2, scritture:S.scritture.length, codaFinale:graficoDaInviare.size};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('rev 2 FIRMA: coda', r.coda1, '->', r.coda2, '| poi scritture', r.scritture);
    assert.equal(r.coda1, 1, 'il primo blocco deve lasciare la chiave in coda');
    assert.equal(r.coda2, 1,
      'la firma NON va segnata prima del tetto: il secondo tentativo non deve svuotare la coda');
    assert.equal(r.scritture, 1, 'quando il contenuto rientra sotto il tetto si deve scrivere');
    assert.equal(r.codaFinale, 0, 'dopo una scrittura riuscita la coda si svuota');
  } finally { await browser.close(); }
});

test('rev 3: una chiave potato non viene riaccodata da graficoRicevi finche non cambia', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico, c=window.fxbtCloud;
        const PERCORSO=${JSON.stringify(PERCORSO)};
        const base=[]; for(let i=0;i<260;i++) base.push(globalThis.__bancoDisegno('vecchia',i));
        const BASE=JSON.stringify(base);
        assetDrawings={live:{}};
        const mirror={};
        for(let i=0;i<19;i++){
          const k='live|OLD'+i;
          assetDrawings.live['OLD'+i]=JSON.parse(BASE);
          mirror[k]={t:1000+i,d:BASE};
          graficoT[k]=1000+i;
        }
        assetDrawings.live.NEW=[globalThis.__bancoDisegno('nuova',1)];
        graficoT['live|NEW']=Date.now();
        S.documenti[PERCORSO]={v:1,versione:1,at:Date.now(),voci:JSON.parse(JSON.stringify(mirror))};
        c._graficoSpecchio={voci:JSON.parse(JSON.stringify(mirror))};
        graficoDaInviare.add('live|NEW');
        await graficoInviaOra();
        const potate=(c._graficoUltimePotate||[]).slice();
        const remoto=S.documenti[PERCORSO].voci;
        // Le chiavi nel documento sono GIA' codificate (graficoCodifica): graficoRicevi
        // le decodifica da solo, non va fatto due volte.
        const busta=JSON.parse(JSON.stringify(remoto));
        graficoDaInviare.clear();
        graficoRicevi(busta);
        const dopoRicevi=[...graficoDaInviare];
        // La chiave potato CAMBIA davvero: ora va rimandata.
        assetDrawings.live.OLD0[0].label='cambiata dopo la potatura';
        graficoT['live|OLD0']=(graficoT['live|OLD0']||0)+1;
        graficoDaInviare.clear();
        graficoRicevi(busta);
        const dopoCambio=[...graficoDaInviare];
        return {potate, dopoRicevi, dopoCambio, chiaviRemote:Object.keys(remoto)};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('rev 3 DURABILE: potate', JSON.stringify(r.potate),
      '| dopo graficoRicevi', JSON.stringify(r.dopoRicevi),
      '| dopo cambio', JSON.stringify(r.dopoCambio));
    assert.ok(r.potate.indexOf('live|OLD0')>=0,
      'il banco deve potato la chiave piu vecchia: ' + JSON.stringify(r.potate));
    assert.equal(r.dopoRicevi.indexOf('live|OLD0'), -1,
      'una chiave potato NON va riaccodata solo perche il cloud non ce l ha piu: '
      + JSON.stringify(r.dopoRicevi));
    assert.ok(r.dopoCambio.indexOf('live|OLD0')>=0,
      'se la chiave locale cambia davvero va riaccodata: ' + JSON.stringify(r.dopoCambio));
  } finally { await browser.close(); }
});

test('rev 4: il payload mandato al server resta piccolo nella scrittura normale', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico, c=window.fxbtCloud;
        const vecchia=fblCloudDoveScrivere;
        window.fblCloudDoveScrivere=()=> 'server';
        const payload=[];
        c.serverDatiFondi=async (nome,campi)=>{ payload.push(JSON.parse(JSON.stringify(campi))); return true; };
        try{
          const base=[]; for(let i=0;i<260;i++) base.push(globalThis.__bancoDisegno('vecchia',i));
          const BASE=JSON.stringify(base);
          const mirror={}; for(let i=0;i<5;i++) mirror['live|OLD'+i]={t:1000+i,d:BASE};
          c._graficoSpecchio={voci:JSON.parse(JSON.stringify(mirror))};
          const ok=await c.graficoSalva({'live|NUOVA':{t:Date.now(),d:'[]'}});
          return {ok, byte:globalThis.__bancoByte(payload[0]),
            voci:Object.keys(payload[0].voci), scritture:S.scritture.length};
        } finally { window.fblCloudDoveScrivere=vecchia; }
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('rev 4 SERVER: payload', r.byte, 'byte | voci', JSON.stringify(r.voci));
    assert.equal(r.ok, true, 'la scrittura normale deve riuscire');
    assert.deepEqual(r.voci, ['live|NUOVA'],
      'il server deve ricevere solo le voci modificate, non lo specchio intero');
    assert.ok(r.byte < 2*1024, 'il payload del server deve restare piccolo: ' + r.byte);
  } finally { await browser.close(); }
});

test('rev 5: una d da 800-900 KB che serializza oltre il tetto viene bloccata con avviso', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico;
        // Molte virgolette: la d grezza resta sotto 900 KB, ma dentro il JSON del documento
        // ogni \\" diventa \\\\" e la busta supera 1 MB.
        const riga=[{id:'banda',type:'trendline',p1:{time:1,price:2},p2:{time:3,price:4},
          color:'#ffffff',width:2,dashed:false,
          label:'"'.repeat(190000)+'a'.repeat(440000)}];
        assetDrawings={live:{BANDA:riga}}; indicatorsByMode={};
        const k='live|BANDA';
        const t=Date.now();
        graficoT[k]=t; graficoDaInviare.add(k);
        const d=graficoJson(riga);
        // La d grezza si pesa COME stringa (non riserializzata: __bancoByte lo farebbe).
        const byteDelta=window.fblByteUtf8(d,{encode:s=>new TextEncoder().encode(s)});
        const ec=graficoCodifica(k);
        const byteSerializzato=globalThis.__bancoByte(
          {v:1,versione:t,voci:{[ec]:{t:t,d:d}},at:t});
        await graficoInviaOra();
        return {byteDelta, byteSerializzato, scritture:S.scritture.length,
          avviso:graficoAvvisoPieno, coda:graficoDaInviare.size};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('rev 5 FASCIA: d grezza', r.byteDelta, 'byte | documento serializzato',
      r.byteSerializzato, 'byte | scritture', r.scritture, '| avviso', r.avviso, '| coda', r.coda);
    assert.ok(r.byteDelta >= 800*1024 && r.byteDelta <= 900*1024,
      'il banco deve stare nella fascia 800-900 KB della d grezza: ' + r.byteDelta);
    assert.ok(r.byteSerializzato > 900*1024,
      'il documento serializzato deve superare il tetto: ' + r.byteSerializzato);
    assert.equal(r.scritture, 0, 'non si deve scrivere');
    assert.equal(r.avviso, true, 'deve scattare l avviso di documento troppo pesante');
    assert.ok(r.coda > 0, 'la modifica deve restare in coda per la riprova');
  } finally { await browser.close(); }
});

test('rev 6: fblDataDocumento usa versione come secondo segnale nello stesso millesimo', async () => {
  const {browser, pagina, errori} = await apriConSpia();
  try {
    const r = await pagina.evaluate(`(async function(){
      const init=${INIZIO}; if(init.manca) return init;
      try{
        const S=globalThis.__bancoGrafico, c=window.fxbtCloud;
        // Due scritture nello STESSO millesimo: at non cambia, versione si'.
        await c.graficoSalva({k:{t:Date.now(),d:'[]'}});
        await c.graficoSalva({k:{t:Date.now(),d:'[1]'}});
        const righe=S.scritture.map(x=>({at:x.at, versione:x.versione,
          freschezza:fblDataDocumento({v:1,at:x.at,versione:x.versione}),
          senzaVersione:fblDataDocumento({v:1,at:x.at})}));
        return {righe};
      } finally { Date=globalThis.__bancoDateOrig; }
    })()`);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    assert.ok(!r.manca, 'il modulo cloud (window.fxbtCloud) deve essere caricato');
    console.log('rev 6 FRESCHEZZA =', JSON.stringify(r.righe));
    assert.equal(r.righe.length, 2);
    assert.equal(r.righe[0].at, r.righe[1].at,
      'le due scritture sono nello stesso millesimo: at e uguale');
    assert.ok(Number(r.righe[1].versione) > Number(r.righe[0].versione),
      'la versione deve avanzare anche senza passare del tempo');
    assert.ok(r.righe[1].freschezza > r.righe[0].freschezza,
      'versione deve dirimere il pareggio di at: ' + JSON.stringify(r.righe));
    assert.equal(r.righe[0].freschezza, r.righe[0].senzaVersione,
      'senza versione il metro resta at, non si cambia la regola vecchia');
  } finally { await browser.close(); }
});
