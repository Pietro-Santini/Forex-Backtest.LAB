// v2.2.143 — METODO GANN RIMOSSO (decisione esplicita del proprietario).
// 0 configurazioni robuste, PnL netto -6.669.552 EUR su 563.410 trade: l'indicatore esce
// dall'app. Il banco misura il COMPORTAMENTO: menu, registro, disegni e caricamento delle vecchie
// configurazioni salvate, che vanno IGNORATE senza cancellare i dati dell'utente.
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
};

const SORGENTE = `const PREPARA = ${PREPARA.toString()};`;

test('1. il menu degli indicatori non contiene più Gann Method', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var sel=document.getElementById('indicatorSelect');
      var valori=sel?[].slice.call(sel.options).map(function(o){return o.value;}):[];
      var testi=sel?[].slice.call(sel.options).map(function(o){return o.textContent;}):[];
      return {valori:valori,testi:testi};
    })()`);
    assert.ok(r.valori.length > 5, 'il menu deve contenere gli altri indicatori');
    assert.ok(!r.valori.includes('gann_method'), 'nessuna opzione gann_method: ' + JSON.stringify(r.valori));
    assert.ok(!r.testi.some(x => /Gann/i.test(x)), 'nessuna etichetta Gann nel menu: ' + JSON.stringify(r.testi));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. INDICATOR_DEFS.gann_method e le costanti/funzioni Gann non esistono', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      return {registro:Object.prototype.hasOwnProperty.call(INDICATOR_DEFS,'gann_method'),
        def:typeof GANN_METHOD_DEF, settings:typeof GANN_SETTINGS,
        day:typeof GANN_DAY, atr:typeof gannAtr, fractions:typeof gannFractions,
        fracName:typeof gannFracName, lastPivot:typeof gannLastPivot,
        addPivot:typeof gannAddPivot, build:typeof gannBuildSettings};
    })()`);
    assert.equal(r.registro, false, 'la registrazione deve essere sparita');
    for (const k of Object.keys(r)) if (k !== 'registro') assert.equal(r[k], 'undefined', k + ' non deve esistere');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. nessun disegno e nessun riquadro Gann sul canvas', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var testi=[];
      var ctx=new Proxy({canvas:{width:1000,height:600}},{
        get:function(o,k){ if(k in o)return o[k]; return function(a){
          if(k==='fillText'||k==='strokeText')testi.push(String(a));
          if(k==='measureText')return {width:40}; }; },
        set:function(o,k,v){o[k]=v;return true;}});
      for(var key of Object.keys(INDICATOR_DEFS)){
        var def=INDICATOR_DEFS[key];
        if(typeof def.render!=='function')continue;
        try{ def.render(ctx,{key:key,params:def.defaultParams(),calc:{}},[],0,0,function(i){return i;},function(p){return p;},{l:0,r:0,t:0,b:0},600); }catch(e){}
      }
      return {testi:testi, gannRegistrato:!!INDICATOR_DEFS.gann_method};
    })()`);
    assert.equal(r.gannRegistrato, false, 'nessun indicatore Gann da disegnare');
    assert.ok(!r.testi.some(t => /Gann/i.test(t)), 'nessun testo Gann disegnato: ' + JSON.stringify(r.testi));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. vecchia configurazione gann_method ignorata in modo dichiarato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var vecchi=[{id:1,key:'gann_method',params:{swingBars:3},hidden:false},
                  {id:2,key:'valid_bos_pullback',params:{rrTarget:3},hidden:true}];
      var risultato=hydrateIndicators(vecchi);
      return {n:risultato.length, chiavi:risultato.map(function(x){return x.key;}),
        ignorati:(typeof fblIndicatoriIgnorati!=='undefined')?fblIndicatoriIgnorati.slice():null,
        testo:(typeof fblIndicatoriIgnoratiTesto!=='undefined')?fblIndicatoriIgnoratiTesto:null};
    })()`);
    assert.equal(r.n, 1, 'solo l indicatore valido sopravvive: ' + JSON.stringify(r));
    assert.deepEqual(r.chiavi, ['valid_bos_pullback']);
    assert.ok(r.ignorati && r.ignorati.includes('gann_method'), 'il rifiuto va dichiarato: ' + JSON.stringify(r));
    assert.match(r.testo || '', /gann_method/, 'motivo leggibile: ' + r.testo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. le altre configurazioni salvate restano intatte (localStorage non ripulito)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      var stato={activeIndicators:[{id:1,key:'gann_method',params:{swingBars:3}},
        {id:2,key:'no_wick_retest',params:{atrLength:21},hidden:true}]};
      localStorage.setItem('forex_lab_standard_state',JSON.stringify(stato));
      localStorage.setItem('fxbt_indicators_backup_v1',JSON.stringify({v:1,savedAt:Date.now(),
        uid:null,indicatorsByMode:{live:[{id:3,key:'gann_method',params:{}},
          {id:4,key:'valid_bos_pullback',params:{rrTarget:2}}]}}));
      var normative=hydrateIndicators(stato.activeIndicators);
      var backup=JSON.parse(localStorage.getItem('fxbt_indicators_backup_v1'));
      var dalBackup=hydrateIndicators(backup.indicatorsByMode.live);
      return {normative:normative.map(function(x){return {key:x.key,id:x.id,hidden:x.hidden,params:x.params};}),
        dalBackup:dalBackup.map(function(x){return x.key;}),
        grezzo:JSON.parse(localStorage.getItem('forex_lab_standard_state')).activeIndicators.map(function(x){return x.key;}),
        backupIntatto:backup.indicatorsByMode.live.map(function(x){return x.key;})};
    })()`);
    assert.deepEqual(r.normative, [{key:'no_wick_retest',id:2,hidden:true,params:{atrLength:21}}],
      'l altra configurazione resta identica: ' + JSON.stringify(r.normative));
    assert.deepEqual(r.dalBackup, ['valid_bos_pullback']);
    assert.deepEqual(r.grezzo, ['gann_method','no_wick_retest'], 'i dati dell utente NON vanno cancellati');
    assert.deepEqual(r.backupIntatto, ['gann_method','valid_bos_pullback']);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. nessun POST e nessun ordine durante rimozione e ricaricamento', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE}
      PREPARA();
      hydrateIndicators([{id:1,key:'gann_method',params:{}},{id:2,key:'valid_bos_pullback',params:{}}]);
      fblIndicatoriIgnorati.length=0;
      return {chiamate:window.__chiamate};
    })()`);
    assert.equal(r.chiamate.ordini.length, 0);
    assert.equal(r.chiamate.fetch.filter(x => x.metodo !== 'GET').length, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
