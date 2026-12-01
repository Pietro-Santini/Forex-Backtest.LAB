// v2.2.145 — ANALISTA AUTOMATICO: tunnel, BOS, CHoCH, FVG, Order Block, zone chiave.
// Il banco misura il COMPORTAMENTO: oggetti calcolati da candele note, motivi e confidenza,
// interruttori salvati, nessun oggetto inventato con dati insufficienti, zero POST.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const SERIE = function (tipo) {
  const t0 = Date.now() - 90 * 60000;
  const R = [];
  for (let i = 0; i < 60; i++) {
    let base = 100 + Math.sin(i / 5) * 0.6;
    if (tipo === 'trend') base = 100 + i * 0.4 + (i % 4 === 0 ? -0.8 : (i % 4 === 2 ? 0.8 : 0));
    let h = base + 0.5, l = base - 0.5, o = base, c = base + 0.1;
    if (tipo === 'fvg' && i === 58) { l = 103; h = 103.6; c = 103.3; }
    if (tipo === 'bos' && i === 59) { o = 104; c = 108; h = 108.4; l = 103.8; }
    if (tipo === 'bosob' && i === 57) { o = 106; c = 104.5; h = 106.2; l = 104.2; }
    if (tipo === 'bosob' && i === 59) { o = 104; c = 108; h = 108.4; l = 103.8; }
    if (tipo === 'laterale') { h = 100.5; l = 99.5; o = 100; c = 100; }
    R.push({date: new Date(t0 + i * 60000).toISOString(), open: o, high: h, low: l, close: c, volume: 10});
  }
  return R;
};

const PREPARA = function () {
  rows = SERIE('base'); baseRows = rows; idx = rows.length - 1; viewEnd = rows.length;
  currentAssetKey = 'XAUUSD'; rowsAssetKey = 'XAUUSD';
  document.getElementById('decimals').value = '2'; fblScadeDecimali();
  liveModeActive = false; liveReplayActive = false; mt5Connected = false;
  window.__post = [];
  const vecchioFetch = window.fetch;
  window.fetch = function (u, op) {
    if (op && String(op.method || '').toUpperCase() === 'POST') window.__post.push(String(u));
    return vecchioFetch ? vecchioFetch(u, op) : Promise.resolve({ok: false});
  };
  try { localStorage.removeItem('fbl_analista_voci'); } catch (e) {}
};

const SORGENTE = `
const SERIE = ${SERIE.toString()};
const PREPARA = ${PREPARA.toString()};
`;

const calcola = `(()=>{ ${SORGENTE} PREPARA();
  var a=fblAnalistaCalcola(SERIE(TIPO),59,{finestra:20,minimo:40});
  return a;
})()`;

async function apri(tipo) {
  const contesto = await apriApp();
  // TIPO e' una costante sostituita prima della valutazione.
  return contesto;
}

test('1. dati insufficienti: zero oggetti e motivo esplicito', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('base').slice(0,10),9,{finestra:20,minimo:40});
      return {n:a.oggetti.length,ok:a.sufficienti,motivo:a.motivo};
    })()`);
    assert.equal(r.n, 0);
    assert.equal(r.ok, false);
    assert.match(r.motivo, /dati insufficienti/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. FVG rialzista su gap a tre candele noto', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('fvg'),59,{finestra:20,minimo:40});
      return a.oggetti.filter(function(o){return o.famiglia==='fvg';});
    })()`);
    assert.equal(r.length, 1, JSON.stringify(r));
    assert.match(r[0].etichetta, /rialzista/);
    assert.ok(r[0].prezzoB > r[0].prezzoA);
    assert.match(r[0].motivo, /minimo della terza/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. serie senza gap non produce FVG', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('base'),59,{finestra:20,minimo:40});
      return a.oggetti.filter(function(o){return o.famiglia==='fvg';}).length;
    })()`);
    assert.equal(r, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. BOS rialzista quando la chiusura supera il massimo delle precedenti', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('bos'),59,{finestra:20,minimo:40});
      return a.oggetti.filter(function(o){return o.famiglia==='bos';});
    })()`);
    assert.equal(r.length, 1, JSON.stringify(r));
    assert.match(r[0].etichetta, /rialzista/);
    assert.match(r[0].motivo, /sopra il massimo/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. serie laterale non produce BOS', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('laterale'),59,{finestra:20,minimo:40});
      return a.oggetti.filter(function(o){return o.famiglia==='bos';}).length;
    })()`);
    assert.equal(r, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. Order block e invalidazione compaiono con il BOS', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('bosob'),59,{finestra:20,minimo:40});
      return {ob:a.oggetti.filter(function(o){return o.famiglia==='ob';}),
              inv:a.oggetti.filter(function(o){return o.famiglia==='invalidazione';})};
    })()`);
    assert.ok(r.ob.length >= 1, JSON.stringify(r));
    assert.ok(r.ob[0].prezzoB > r.ob[0].prezzoA, 'zona con estremi reali');
    assert.equal(r.inv.length, 1);
    assert.match(r.inv[0].motivo, /controllare le posizioni aperte/);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. tunnel richiede piu punti e li collega solo se ordinati', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var pochi=fblAnalistaCalcola(SERIE('trend').slice(0,15),14,{finestra:20,minimo:40});
      var molti=fblAnalistaCalcola(SERIE('trend'),59,{finestra:40,minimo:40});
      return {pochi:pochi.oggetti.filter(function(o){return o.famiglia==='tunnel';}).length,
              molti:molti.oggetti.filter(function(o){return o.famiglia==='tunnel';}).length,
              descrizioni:molti.oggetti.filter(function(o){return o.famiglia==='tunnel';}).map(function(o){return o.motivo;})};
    })()`);
    assert.equal(r.pochi, 0);
    assert.equal(r.molti, 2, JSON.stringify(r));
    assert.ok(r.descrizioni.every(function(d){return /minimi|massimi/.test(d);}));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. ogni oggetto ha motivo non vuoto e confidenza numerica', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('bosob'),59,{finestra:20,minimo:40});
      return a.oggetti.map(function(o){return {f:o.famiglia,m:o.motivo,c:o.confidenza};});
    })()`);
    assert.ok(r.length >= 4, JSON.stringify(r));
    for (const o of r) {
      assert.ok(o.m && o.m.trim().length > 15, 'motivo mancante per ' + o.f);
      assert.ok(Number.isFinite(o.c) && o.c > 0 && o.c <= 100, 'confidenza non numerica per ' + o.f);
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('9. zone chiave specifiche: resistenza, supporto, equilibrio e motivi numerici', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var a=fblAnalistaCalcola(SERIE('base'),59,{finestra:20,minimo:40});
      return a.oggetti.filter(function(o){return o.famiglia==='zone';});
    })()`);
    // Le vecchie voci generiche («Zona chiave recente», «Equilibrio del range») sono state
    // sostituite da voci specifiche: qui si controlla il comportamento nuovo, non il testo
    // del sorgente. La serie «base» produce resistenza, supporto e punto medio.
    const etichette = r.map(function(o){return o.etichetta;});
    assert.ok(r.length >= 3, JSON.stringify(r));
    for (const nome of ['Resistenza recente', 'Supporto recente', 'Equilibrio (punto medio)']) {
      assert.ok(etichette.includes(nome), 'manca la zona "' + nome + '": ' + JSON.stringify(etichette));
    }
    assert.ok(!etichette.some(function(x){return /Zona chiave recente|Equilibrio del range/.test(x);}),
      'le vecchie etichette generiche non devono tornare: ' + JSON.stringify(etichette));
    for (const o of r) {
      assert.ok(Number.isFinite(o.prezzoA) && Number.isFinite(o.prezzoB),
        'la zona deve avere prezzi reali: ' + JSON.stringify(o));
      assert.ok(o.motivo && o.motivo.trim().length > 15,
        'ogni zona deve avere un motivo esplicativo: ' + JSON.stringify(o));
    }
    // Resistenza e supporto citano il livello numerico calcolato; l equilibrio e' qualitativo
    // ma ha comunque prezzi reali (verificati sopra).
    for (const [nome, parola] of [['Resistenza recente', /massimo/i], ['Supporto recente', /minimo/i]]) {
      const o = r.find(function(x){return x.etichetta===nome;});
      assert.ok(/\d/.test(o.motivo), 'il motivo deve citare un livello numerico: ' + o.motivo);
      assert.match(o.motivo, parola, 'motivo non coerente con ' + nome + ': ' + o.motivo);
    }
    const equilibrio = r.find(function(x){return x.etichetta==='Equilibrio (punto medio)';});
    assert.match(equilibrio.motivo, /punto medio/i, 'l equilibrio va motivato: ' + equilibrio.motivo);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('10. il disegno automatico popola il registro degli oggetti', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      rows=SERIE('bosob'); idx=rows.length-1;
      fblOppGraficoAttivo=true;
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'),{
        pad:{l:60,t:20,r:80,b:40},w:900,h:500,cw:760,
        y:function(p){return 250-(p-100)*5;},xDaTempo:function(d){return 60+(d.getTime()%80000)/100;}
      });
      return {disegnati:fblOppGraficoRender.filter(function(x){return x.tipo==='analista';}).length,
              ultimo:fblAnalistaUltimo.sufficienti};
    })()`);
    assert.ok(r.ultimo);
    assert.ok(r.disegnati >= 4, JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('11. interruttori disattivano le famiglie e salvano la scelta', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      fblPannelloDecisioniInizializza();
      var caselle=document.querySelectorAll('[data-fbl-analista]');
      var n=caselle.length;
      for(var i=0;i<caselle.length;i++){ caselle[i].checked=false; caselle[i].dispatchEvent(new Event('change')); }
      var salvato=JSON.parse(localStorage.getItem('fbl_analista_voci')||'{}');
      var falseCount=Object.keys(salvato).filter(function(k){return salvato[k]===false;}).length;
      return {n:n,falseCount:falseCount};
    })()`);
    assert.equal(r.n, 6);
    assert.equal(r.falseCount, 6, JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('12. l analista non invia ordini ne POST', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      rows=SERIE('bosob'); idx=rows.length-1;
      fblOppGraficoAttivo=true;
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'),{
        pad:{l:60,t:20,r:80,b:40},w:900,h:500,cw:760,
        y:function(p){return 250-(p-100)*5;},xDaTempo:function(d){return 60+(d.getTime()%80000)/100;}
      });
      return window.__post;
    })()`);
    assert.deepEqual(r, []);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('13. pannello dettagli: voci e frecce nei dati, aperto solo su richiesta', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      rows=SERIE('bosob'); idx=rows.length-1;
      fblOppGraficoAttivo=true;
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'),{
        pad:{l:60,t:20,r:80,b:40},w:900,h:500,cw:760,
        y:function(p){return 250-(p-100)*5;},xDaTempo:function(d){return 60+(d.getTime()%80000)/100;}
      });
      var p=document.getElementById('fblOppInfoPanel');
      var contatore=document.getElementById('fblOppInfoContatore');
      var prima=document.getElementById('fblOppInfoCorpo').textContent;
      var contatorePrima=contatore?contatore.textContent:null;
      var visibilePrima=p?p.style.display:null;
      if(fblOppInfoVoci.length>1)document.getElementById('fblOppInfoSuccBtn').click();
      var dopo=document.getElementById('fblOppInfoCorpo').textContent;
      // Il disegno NON apre il pannello: lo apre solo l azione esplicita dell utente.
      fblOppInfoMostra();
      return {n:fblOppInfoVoci.length, visibile:visibilePrima,
        visibileDopoMostra:p?p.style.display:null,
        contatore:contatorePrima, prima:prima, dopo:dopo};
    })()`);
    assert.ok(r.n >= 2, JSON.stringify(r).slice(0, 300));
    assert.equal(r.visibile, 'none', 'il pannello non deve aprirsi da solo con il disegno');
    assert.match(r.contatore, /1 \/ [2-9]/);
    assert.notEqual(r.prima, r.dopo, 'le frecce devono cambiare dettaglio anche a pannello chiuso');
    assert.equal(r.visibileDopoMostra, 'block', 'fblOppInfoMostra deve aprire il pannello');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('14. pannello dettagli: si sposta, si ridimensiona, si nasconde e salva', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      fblOppInfoMostra();
      fblOppInfoGeo.left=120; fblOppInfoGeo.top=90;
      fblOppInfoGeo.width=360; fblOppInfoGeo.height=240;
      fblOppInfoGeoApplica(); fblOppInfoGeoSalva();
      var p=document.getElementById('fblOppInfoPanel');
      var geometria={left:p.style.left,top:p.style.top,width:p.style.width,height:p.style.height};
      document.getElementById('fblOppInfoNascondiBtn').click();
      return {geometria:geometria, nascosto:p.style.display,
        salvato:JSON.parse(localStorage.getItem('fbl_opp_info_finestra')||'{}')};
    })()`);
    assert.equal(r.geometria.left, '120px');
    assert.equal(r.geometria.width, '360px');
    assert.equal(r.nascosto, 'none');
    assert.equal(r.salvato.visibile, false);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('15. etichetta dichiara sessione storica e sessione corrente', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      var vecchio={formazione:'FVG',tf:'M15',t:Date.now()-20*3600000,
        rr:2,confidenza:'alta',sessione:'Tokyo (00-09 UTC)'};
      return fblOppEtichetta(vecchio,Date.now());
    })()`);
    assert.match(r, /storica al segnale/);
    assert.match(r, /ora:/);
    assert.match(r, /confidenza alta/);
    assert.ok(!/dato non disponibile/.test(r), r);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('16. zone e order block vanno da A a B, non su tutto il grafico', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(()=>{ ${SORGENTE} PREPARA();
      rows=SERIE('bosob'); idx=rows.length-1;
      fblOppGraficoAttivo=true;
      fblOppGraficoDisegna(document.getElementById('chart').getContext('2d'),{
        pad:{l:60,t:20,r:80,b:40},w:900,h:500,cw:760,
        y:function(p){return 250-(p-100)*5;},
        xDaTempo:function(d){return 60+((d.getTime()%80000)/100);}
      });
      var z=fblOppGraficoRender.filter(function(x){return x.tipo==='analista'&&
        (x.famiglia==='zone'||x.famiglia==='ob'||x.famiglia==='fvg');});
      return z.map(function(x){return {f:x.famiglia,x1:x.x1,x2:x.x2};});
    })()`);
    assert.ok(r.length >= 2, JSON.stringify(r));
    for (const o of r) {
      assert.ok(o.x2 > o.x1, 'la zona deve avere estensione temporale: ' + JSON.stringify(o));
      assert.ok(o.x2 <= 820, 'non deve coprire tutta la larghezza del grafico: ' + JSON.stringify(o));
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
