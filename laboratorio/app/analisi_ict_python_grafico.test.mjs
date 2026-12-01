// v2.2.149 — COLLEGAMENTO ANALISI_ICT_LIVE.json AL GRAFICO.
// Il motore Python multi-timeframe (analista_ict.py --loop) scrive gli oggetti ICT con lo
// schema {nome,timeframe,barra_utc,prezzo_a,prezzo_b,motivo,confidenza,...}; il ponte li serve
// su GET /live/analisi-ict. Il banco misura il COMPORTAMENTO di due pezzi, senza toccare il
// rendering gia' provato di fblAnalistaDisegna:
// 1) fblIctLiveTraduci(): traduzione pura nello schema {famiglia,etichetta,prezzoA,prezzoB,
//    tA,tB,confidenza,motivo} che fblAnalistaDisegna gia' sa disegnare.
// 2) fblIctLiveAggiorna(): legge la rotta, filtra per asset+timeframe correnti, deposita nel
//    canale persistente 'analista' (dove il rendering esistente li raccoglie da solo).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('1. fblIctLiveTraduci: FVG Python nello schema del disegno, confidenza numerica', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      var oggetti=[{nome:'fvg',timeframe:'H1',barra_utc:'2026-12-01T10:00:00Z',
        prezzo_a:2050.1,prezzo_b:2050.4,motivo:'FVG long: gap 0.30 pip',
        confidenza:'alta',direzione:1}];
      var t=fblIctLiveTraduci(oggetti);
      return {n:t.length,famiglia:t[0].famiglia,etichetta:t[0].etichetta,
        prezzoA:t[0].prezzoA,prezzoB:t[0].prezzoB,tA:t[0].tA,tB:t[0].tB,
        confidenza:t[0].confidenza,motivo:t[0].motivo};
    })()`);
    assert.equal(r.n, 1);
    assert.equal(r.famiglia, 'fvg');
    assert.match(r.etichetta, /FVG/);
    assert.match(r.etichetta, /rialzista/);
    assert.match(r.etichetta, /H1/);
    assert.equal(r.prezzoA, 2050.1);
    assert.equal(r.prezzoB, 2050.4);
    assert.equal(r.tA, Date.parse('2026-12-01T10:00:00Z'));
    assert.equal(r.tB, r.tA);
    assert.equal(r.confidenza, 85, 'confidenza testuale "alta" tradotta in numero');
    assert.match(r.motivo, /FVG long/);
  } finally { await browser.close(); }
  assert.deepEqual(errori, []);
});

test('2. fblIctLiveTraduci: famiglie non note vanno a "zone", mai scartate', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      var oggetti=[
        {nome:'order_block',timeframe:'M15',barra_utc:'2026-12-01T09:00:00Z',prezzo_a:10,prezzo_b:11,motivo:'ob',confidenza:'alta'},
        {nome:'premium_discount',timeframe:'M15',barra_utc:'2026-12-01T09:00:00Z',prezzo_a:10,prezzo_b:11,motivo:'pd',confidenza:'media'},
        {nome:'concetto_mai_visto',timeframe:'M15',barra_utc:'2026-12-01T09:00:00Z',prezzo_a:10,prezzo_b:11,motivo:'?',confidenza:'bassa'}
      ];
      var t=fblIctLiveTraduci(oggetti);
      return {n:t.length,famiglie:t.map(function(x){return x.famiglia;}),conf:t.map(function(x){return x.confidenza;})};
    })()`);
    assert.equal(r.n, 3);
    assert.deepEqual(r.famiglie, ['ob', 'zone', 'zone']);
    assert.deepEqual(r.conf, [85, 60, 35]);
  } finally { await browser.close(); }
  assert.deepEqual(errori, []);
});

test('3. fblIctLiveTraduci: oggetto senza prezzo o barra valida viene scartato, non inventato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{
      var oggetti=[
        {nome:'fvg',timeframe:'M1',barra_utc:'non una data',prezzo_a:10,prezzo_b:11,motivo:'x',confidenza:'alta'},
        {nome:'fvg',timeframe:'M1',barra_utc:'2026-12-01T09:00:00Z',prezzo_a:null,prezzo_b:11,motivo:'x',confidenza:'alta'},
        null, 42,
        {nome:'fvg',timeframe:'M1',barra_utc:'2026-12-01T09:00:00Z',prezzo_a:10,prezzo_b:11,motivo:'buono',confidenza:'alta'}
      ];
      var t=fblIctLiveTraduci(oggetti);
      return {n:t.length,motivo:t[0]&&t[0].motivo};
    })()`);
    assert.equal(r.n, 1, "solo l'oggetto con dati completi resta");
    assert.equal(r.motivo, 'buono');
  } finally { await browser.close(); }
  assert.deepEqual(errori, []);
});

test('4. fblIctLiveAggiorna: filtra per asset+timeframe correnti e deposita nel canale persistente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const risposta = {
      ok: true, fonte: 'ANALISI_ICT_LIVE.json', generato_utc: '2026-12-01T10:00:00Z',
      asset: {
        XAUUSD: {
          oggetti: {
            H1: [{nome: 'bos', timeframe: 'H1', barra_utc: '2026-12-01T09:00:00Z',
              prezzo_a: 2050, prezzo_b: 2051, motivo: 'BOS H1', confidenza: 'alta', direzione: 1}],
            M1: [{nome: 'fvg', timeframe: 'M1', barra_utc: '2026-12-01T09:59:00Z',
              prezzo_a: 10, prezzo_b: 11, motivo: "FVG M1 - non e' il timeframe corrente", confidenza: 'alta'}]
          },
          confluenze: [{nome: 'confluenza_multi_tf', timeframe: 'multi',
            barra_utc: '2026-12-01T09:00:00Z', prezzo_a: 2049, prezzo_b: 2052,
            motivo: 'confluenza 3 TF', confidenza: 'alta'}]
        },
        EURUSD: {
          oggetti: {H1: [{nome: 'fvg', timeframe: 'H1', barra_utc: '2026-12-01T09:00:00Z',
            prezzo_a: 1, prezzo_b: 2, motivo: "FVG EURUSD - asset sbagliato", confidenza: 'alta'}]},
          confluenze: []
        }
      },
      errori: {}
    };
    const r = await pagina.evaluate(`(async ()=>{
      currentAssetKey='XAUUSD'; mt5ActiveSymbol=null; currentTF=60; // H1
      try{ localStorage.removeItem('fbl_disegni_persistenti'); }catch(e){}
      fblDisegniPersistenti=[];
      window.fetch=function(u,op){
        if(String(u).indexOf('/live/analisi-ict')>=0)
          return Promise.resolve({ok:true,status:200,json:()=>Promise.resolve(${JSON.stringify(risposta)})});
        return Promise.resolve({ok:false,status:404,json:()=>Promise.resolve({})});
      };
      var esito=await fblIctLiveAggiorna();
      var voci=fblDisegniPersistentiVoci('analista');
      return {esito:esito,n:voci.length,motivi:voci.map(function(x){return x.motivo;})};
    })()`);
    assert.equal(r.esito.errore, '');
    assert.equal(r.esito.aggiornato_utc, '2026-12-01T10:00:00Z');
    assert.ok(r.n >= 2, 'BOS H1 di XAUUSD e la confluenza vanno depositati: ' + JSON.stringify(r));
    assert.ok(r.motivi.includes('BOS H1'));
    assert.ok(r.motivi.includes('confluenza 3 TF'));
    assert.ok(!r.motivi.some(function(m){return m.indexOf("non e' il timeframe corrente")>=0;}),
      "M1 non va mescolato quando il grafico e' su H1");
    assert.ok(!r.motivi.some(function(m){return m.indexOf('asset sbagliato')>=0;}),
      "EURUSD non va mescolato quando il grafico e' su XAUUSD");
  } finally { await browser.close(); }
  assert.deepEqual(errori, []);
});

test('5. fblIctLiveAggiorna: rotta assente o ok:false non spacca nulla, errore dichiarato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async ()=>{
      currentAssetKey='XAUUSD'; mt5ActiveSymbol=null; currentTF=1;
      fblDisegniPersistenti=[];
      window.fetch=function(u,op){
        if(String(u).indexOf('/live/analisi-ict')>=0)
          return Promise.resolve({ok:true,status:200,json:()=>Promise.resolve({ok:false,errore:'ANALISI_ICT_LIVE.json non trovata',asset:{}})});
        return Promise.resolve({ok:false,status:404,json:()=>Promise.resolve({})});
      };
      var esito=await fblIctLiveAggiorna();
      var voci=fblDisegniPersistentiVoci('analista');
      return {esito:esito,n:voci.length};
    })()`);
    assert.equal(r.n, 0, 'nessun oggetto inventato quando il ponte dice ok:false');
    assert.match(r.esito.errore, /non trovata/);
  } finally { await browser.close(); }
  assert.deepEqual(errori, []);
});
