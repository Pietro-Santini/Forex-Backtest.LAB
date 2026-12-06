// FASE 0 — CANALE D'OSSERVAZIONE MULTI-ASSET / MULTI-TIMEFRAME.
//
// Il proprietario ha deciso: «sola ombra su tutti gli asset e tutti i timeframe, zero aperture;
// passaggio al reale solo dopo challenge demo superata». Questo banco misura il COMPORTAMENTO,
// non il testo del sorgente:
//  1. dopo un giro ci sono voci in una chiave NUOVA, su almeno due asset e due timeframe;
//  2. ogni voce ha asset, tf, regola, barra, direzione, prezzi, esito 'osservato', canale 'ombra';
//  3. placeRealMt5Order e fblAutoInviaOrdineDemo NON vengono mai chiamati;
//  4. le chiavi del Live (fbl_motore_ombra, fbl_motore_registro) restano INVARIATE;
//  5. cambiare una candela in formazione (futura) non cambia i segnali gia' registrati;
//  6. con localStorage guasto la lettura della configurazione non fa aprire niente;
//  7. niente giri in Storico / replay-live / senza MT5; cache, throttling e contatore errori.
//
// Il ponte e' SOSTITUITO PRIMA che la pagina parta (primaDiNavigare): nessuna richiesta di rete
// esce dal banco, nemmeno durante l'avvio dell'app.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const ASSET = ['XAUUSD', 'EURUSD', 'GBPUSD', 'USDJPY', 'US30', 'US500', 'XAGUSD'];

const ponteFinto = async (pagina) => {
  await pagina.addInitScript(() => {
    const simboli = ['XAUUSD', 'EURUSD', 'GBPUSD', 'USDJPY', 'US30', 'US500', 'XAGUSD'];
    const t0 = Math.floor(Date.now() / 60000) * 60000 - 5 * 60000;
    const candele = {};
    for (const sim of simboli) {
      const righe = [];
      const base = sim === 'USDJPY' ? 150 : (sim === 'EURUSD' || sim === 'GBPUSD' ? 1.1 :
        (sim === 'US30' || sim === 'US500' ? 40000 : 4000));
      for (let i = 0; i < 2100; i++) {
        const t = t0 - (2100 - i) * 60000;
        const scala = base / 4000;
        const o = base + Math.sin(i / 9) * 2 * scala;
        const c = base + Math.sin((i + 1) / 9) * 2 * scala;
        righe.push({time: Math.floor(t / 1000), open: o, high: Math.max(o, c) + 0.6 * scala,
          low: Math.min(o, c) - 0.6 * scala, close: c, tick_volume: 10});
      }
      candele[sim] = righe;
    }
    window.__ombra = {candele, chiamate: [], errore: {}};
    const fetchVera = window.fetch ? window.fetch.bind(window) : null;
    window.fetch = async function (url, opts) {
      const u = String(url || '');
      if (u.indexOf('/history') < 0) return fetchVera ? fetchVera(url, opts) : Promise.reject(new Error('rete non disponibile'));
      let p;
      try { p = new URL(u, location.href).searchParams; } catch (e) { p = new URLSearchParams(); }
      const sim = p.get('symbol');
      window.__ombra.chiamate.push({url: u, symbol: sim, timeframe: p.get('timeframe'), count: Number(p.get('count')) || 0});
      if (window.__ombra.errore[sim]) throw new Error('ponte finto in errore per ' + sim);
      if (p.get('timeframe') !== 'M1') return {ok: true, status: 200, json: async () => ({candles: []})};
      const righe = candele[sim] || [];
      const n = Number(p.get('count')) || righe.length;
      return {ok: true, status: 200, json: async () => ({candles: righe.slice(-n).map(c => ({...c}))})};
    };
  });
};

// Prepara una diretta demo con MT5 finto, due regole finto e le porte degli ordini contate.
const PREPARA = `
  liveModeActive = true; liveReplayActive = false; mt5Connected = true;
  mt5ActiveSymbol = 'XAUUSD'; currentAssetKey = 'XAUUSD'; currentTF = 5;
  liveSessionPhaseNow = () => 'mt5';   // il banco non dipende dal giorno vero ( oggi e' domenica )
  for (const k of ['fbl_motore_ombra_multi', 'fbl_motore_registro_ombra', 'fbl_motore_ombra', 'fbl_motore_registro', 'fbl_motore_auto']) localStorage.removeItem(k);
  fblOmbraCache = {}; fblOmbraUltimoTentativo = {}; fblOmbraInCorso = false;
  fblOmbraUltimoGiroMinuto = -1;
  fblOmbraStato = {t: 0, giri: 0, erroriFetch: 0, testo: '', voci: 0};
  for (const k of Object.keys(fblMotoreStatiOmbra)) delete fblMotoreStatiOmbra[k];
  window.__ordini = []; window.__porta = 0;
  placeRealMt5Order = async (...a) => { __ordini.push(a); return 900000 + __ordini.length; };
  fblAutoInviaOrdineDemo = (...a) => { __porta++; return true; };
  positions.length = 0; trades.length = 0;
  INDICATOR_DEFS.__ombraFinto = {label: 'finto ombra', defaultParams: () => ({}), render() {},
    compute(r, upTo, ind) {
      const st = ind.calc; if (!st.trades) st.trades = [];
      // Un segnale solo, sull ultima candela chiusa: il finto resta lineare.
      if (upTo === r.length - 1 && !st.trades.some(t => t.bar === upTo))
        st.trades.push({dir: 1, bar: upTo, stop: r[upTo].close - 2 * (r[upTo].close / 4000)});
    }};
  FBL_MOTORE_REGOLE.length = 0;
  FBL_MOTORE_REGOLE.push({id: '__ombraA', key: '__ombraFinto', nome: 'Regola ombra A', tf: 5, obiettivoR: 3, be: null, segnale: 'triangoli', verifica: 'prova'});
  FBL_MOTORE_REGOLE.push({id: '__ombraB', key: '__ombraFinto', nome: 'Regola ombra B', tf: 15, obiettivoR: 4, be: [1, 0.05], segnale: 'triangoli', verifica: 'prova'});
`;

const LEGGI = `const voci = () => JSON.parse(localStorage.getItem('fbl_motore_ombra_multi') || '[]');`;

test('1. un giro produce voci nuove su piu asset e piu timeframe, con tutti i campi', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      await fblOmbraMultiGiro(true);
      return {voci: voci(), specchio: JSON.parse(localStorage.getItem('fbl_motore_registro_ombra') || '[]'),
              chiamate: __ombra.chiamate, stato: JSON.parse(JSON.stringify(fblOmbraStato))};
    })()`);
    assert.ok(r.voci.length >= 2, 'devono esserci voci: ' + r.voci.length);
    assert.equal(new Set(r.voci.map(v => v.asset)).size, ASSET.length, 'tutti gli asset consigliati');
    assert.equal(new Set(r.voci.map(v => v.tf)).size, 5, 'tutti i timeframe M1/M5/M15/M30/H1');
    for (const v of r.voci) {
      assert.equal(typeof v.asset, 'string', 'asset');
      assert.match(v.tf, /^M(1|5|15|30|60)$/, 'timeframe');
      assert.equal(typeof v.regola, 'string', 'regola');
      assert.ok(Number.isFinite(Date.parse(v.barra)), 'barra');
      assert.ok(v.direzione === 1 || v.direzione === -1, 'direzione');
      assert.equal(v.direzione, v.dir, 'direzione e dir coincidono');
      assert.ok(v.prezzi && Number.isFinite(v.prezzi.entry) && v.prezzi.entry > 0, 'prezzi.entry');
      assert.ok(Number.isFinite(v.prezzi.stop) && v.prezzi.stop > 0, 'prezzi.stop');
      assert.ok(Number.isFinite(v.prezzi.tp) && v.prezzi.tp > 0, 'prezzi.tp');
      assert.equal(v.esito, 'osservato', 'esito');
      assert.equal(v.canale, 'ombra', 'canale');
      assert.ok(v.contesto && Number.isFinite(v.contesto.rischio) && v.contesto.rischio > 0, 'contesto.rischio');
      assert.ok(Number.isFinite(v.contesto.atr) && v.contesto.atr > 0, 'contesto.atr');
      for (const k of ['open', 'high', 'low', 'close']) assert.ok(Number.isFinite(v.contesto[k]), 'contesto.' + k);
    }
    const m1 = r.chiamate.filter(c => c.timeframe === 'M1');
    assert.deepEqual([...new Set(m1.map(c => c.symbol))].sort(), [...ASSET].sort(), 'M1 per tutti gli asset');
    assert.equal(new Set(r.chiamate.map(c => c.timeframe)).size, 1, 'si scarica solo M1, si aggrega in app');
    assert.equal(r.stato.erroriFetch, 0, 'nessun errore di fetch');
    assert.equal(r.specchio.length, r.voci.length, 'la seconda chiave contiene le stesse voci');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('2. zero ordini, porte chiuse e chiavi del Live invariate', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      // Prova di controllo: le autorizzazioni del Live sono ACCESE, non e' che non parta perche' e' spento.
      fblMotoreSalvaConfig({__ombraA: true, __ombraB: true, masterOff: false});
      localStorage.setItem('fbl_motore_ombra', JSON.stringify([{id: 'SENTINELLA-OMBRA'}]));
      localStorage.setItem('fbl_motore_registro', JSON.stringify([{regola: 'SENTINELLA-REGISTRO'}]));
      const ombraPrima = localStorage.getItem('fbl_motore_ombra');
      const registroPrima = localStorage.getItem('fbl_motore_registro');
      const configPrima = localStorage.getItem('fbl_motore_auto');
      await fblOmbraMultiGiro(true);
      return {ordini: __ordini.length, porta: __porta, posizioni: positions.length,
              ombraInvariata: localStorage.getItem('fbl_motore_ombra') === ombraPrima,
              registroInvariato: localStorage.getItem('fbl_motore_registro') === registroPrima,
              configInvariata: localStorage.getItem('fbl_motore_auto') === configPrima,
              voci: voci().length};
    })()`);
    assert.equal(r.ordini, 0, 'nessuna chiamata a placeRealMt5Order');
    assert.equal(r.porta, 0, 'nessuna chiamata a fblAutoInviaOrdineDemo');
    assert.equal(r.posizioni, 0, 'nessuna posizione aperta');
    assert.equal(r.ombraInvariata, true, 'fbl_motore_ombra non si tocca');
    assert.equal(r.registroInvariato, true, 'fbl_motore_registro non si tocca');
    assert.equal(r.configInvariata, true, 'nessuna sospensione o statistica aggiornata');
    assert.ok(r.voci >= 2, 'l osservazione deve esserci');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('3. una candela FUTURA non cambia i segnali passati', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      await fblOmbraMultiGiro(true);
      const prima = voci().map(v => ({...v}));
      // L'ultimo minuto e' quello in formazione: non e' ancora chiuso, quindi e' futuro.
      const righe = __ombra.candele.XAUUSD;
      const futura = righe[righe.length - 1];
      futura.high = 99999; futura.low = 1; futura.close = 50000;
      await fblOmbraMultiGiro(true);
      return {prima, dopo: voci().map(v => ({...v})), dataFutura: new Date(futura.time * 1000).toISOString()};
    })()`);
    assert.ok(r.prima.length >= 2, 'premessa: segnali registrati al primo giro');
    assert.deepEqual(r.dopo, r.prima, 'la candela in formazione non deve cambiare i segnali chiusi');
    assert.ok(!r.dopo.some(v => v.barra === r.dataFutura), 'nessun segnale sulla candela futura');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('4. localStorage guasto: la configurazione non si puo leggere e non si apre niente', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      fblMotoreSalvaConfig({__ombraA: true, __ombraB: true, masterOff: false});
      localStorage.setItem('fbl_motore_ombra', JSON.stringify([{id: 'SENTINELLA-OMBRA'}]));
      localStorage.setItem('fbl_motore_registro', JSON.stringify([{regola: 'SENTINELLA-REGISTRO'}]));
      const ombraPrima = localStorage.getItem('fbl_motore_ombra');
      const registroPrima = localStorage.getItem('fbl_motore_registro');
      localStorage.getItem = function () { throw new Error('deposito non leggibile'); };
      let testo = '';
      try { await fblOmbraMultiGiro(true); testo = fblOmbraStato.testo; }
      finally { delete localStorage.getItem; }
      return {ordini: __ordini.length, porta: __porta, posizioni: positions.length, testo,
              ombraInvariata: localStorage.getItem('fbl_motore_ombra') === ombraPrima,
              registroInvariato: localStorage.getItem('fbl_motore_registro') === registroPrima};
    })()`);
    assert.equal(r.ordini, 0, 'nessun ordine con il deposito guasto');
    assert.equal(r.porta, 0, 'nessuna chiamata alla porta degli ordini demo');
    assert.equal(r.posizioni, 0, 'nessuna posizione');
    assert.match(r.testo, /emergenza|guast/i, 'il fermo dice perche');
    assert.equal(r.ombraInvariata, true);
    assert.equal(r.registroInvariato, true);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('5. niente giri in Storico, in replay-live o senza MT5 collegato', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      await fblOmbraMultiGiro(true);
      const controllo = voci().length;
      liveModeActive = false; await fblOmbraMultiGiro(true); const storico = fblOmbraStato.testo;
      liveModeActive = true; liveReplayActive = true; await fblOmbraMultiGiro(true); const replay = fblOmbraStato.testo;
      liveReplayActive = false; mt5Connected = false; await fblOmbraMultiGiro(true); const spento = fblOmbraStato.testo;
      return {controllo, dopo: voci().length, storico, replay, spento, ordini: __ordini.length, porta: __porta};
    })()`);
    assert.ok(r.controllo >= 2, 'prova di controllo: in Live l ombra gira');
    assert.equal(r.dopo, r.controllo, 'nessuna voce nuova fuori dalla Live');
    assert.match(r.storico, /^fermo:/, 'Storico: fermo');
    assert.match(r.replay, /^fermo:/, 'replay-live: fermo');
    assert.match(r.spento, /^fermo:/, 'MT5 non collegato: fermo');
    assert.equal(r.ordini, 0);
    assert.equal(r.porta, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('6. cache per asset e throttling: due giri vicini non martellano il ponte', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      await fblOmbraMultiGiro(false);
      const prime = __ombra.chiamate.length;
      await fblOmbraMultiGiro(false);
      return {prime, seconde: __ombra.chiamate.length, voci: voci().length};
    })()`);
    assert.equal(r.prime, ASSET.length, 'un solo scaricamento M1 per asset');
    assert.equal(r.seconde, r.prime, 'il secondo giro usa la cache, non rifa le richieste');
    assert.ok(r.voci >= 2);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('7. errori di fetch contati, senza eccezioni e senza bloccare gli altri asset', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      __ombra.errore.XAUUSD = true;
      await fblOmbraMultiGiro(true);
      return {stato: JSON.parse(JSON.stringify(fblOmbraStato)), voci: voci(),
              ordini: __ordini.length, porta: __porta};
    })()`);
    assert.ok(r.stato.erroriFetch >= 1, 'l errore di fetch va contato: ' + JSON.stringify(r.stato));
    assert.ok(r.voci.length >= 2, 'gli altri asset continuano a essere osservati');
    assert.ok(!r.voci.some(v => v.asset === 'XAUUSD'), 'nessun segnale inventato dall asset in errore');
    assert.equal(r.ordini, 0);
    assert.equal(r.porta, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('8. fetch che non si risolve: il giro termina, conta l errore e riparte', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      // Una promessa che non si risolve e non ascolta l AbortController: caso peggiore.
      const fetchFinto = window.fetch;
      window.fetch = async function (url, opts) {
        let p; try { p = new URL(String(url), location.href).searchParams; } catch (e) { p = new URLSearchParams(); }
        if (p.get('symbol') === 'XAUUSD' && p.get('timeframe') === 'M1') return new Promise(() => {});
        return fetchFinto(url, opts);
      };
      const t0 = Date.now();
      await fblOmbraMultiGiro(true);
      const ms = Date.now() - t0;
      const inCorsoDopo = fblOmbraInCorso;
      const erroriPrima = fblOmbraStato.erroriFetch;
      window.fetch = fetchFinto;
      await fblOmbraMultiGiro(true);
      return {ms, inCorsoDopo, erroriPrima, stato: JSON.parse(JSON.stringify(fblOmbraStato)),
              voci: voci(), ordini: __ordini.length, porta: __porta};
    })()`);
    assert.ok(r.ms < 12000, 'il giro deve tornare entro il tetto, misurati ' + r.ms + ' ms');
    assert.ok(r.erroriPrima >= 1, 'il blocco va contato: ' + JSON.stringify(r.stato));
    assert.equal(r.inCorsoDopo, false, 'il guard non puo restare sollevato');
    assert.ok(r.stato.giri >= 2, 'un giro successivo deve ripartire');
    assert.ok(r.voci.some(v => v.asset === 'XAUUSD'), 'dopo il ripristino XAUUSD torna a essere osservato');
    assert.equal(r.ordini, 0);
    assert.equal(r.porta, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('9. PROVA DI CONTROLLO: si modifica l ultima M1 CHIUSA, non quella in formazione', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      await fblOmbraMultiGiro(true);
      const prima = voci().map(v => ({...v}));
      // L ultima M1 e in formazione e viene scartata: toccarla non dimostra niente (prova 3).
      // Qui si tocca la PENULTIMA, che e l ultima M1 CHIUSA e alimenta l ultimo bucket del tf.
      const righe = __ombra.candele.XAUUSD;
      const chiusa = righe[righe.length - 2];
      chiusa.high = 99999; chiusa.low = 1; chiusa.close = 50000;
      await fblOmbraMultiGiro(true);
      return {prima, dopo: voci().map(v => ({...v})),
              dataChiusa: new Date(chiusa.time * 1000).toISOString()};
    })()`);
    assert.ok(r.prima.length >= 2, 'premessa: segnali registrati al primo giro');
    assert.deepEqual(r.dopo, r.prima, 'l ultima bucket incompleto non puo cambiare i segnali chiusi');
    assert.ok(!r.dopo.some(v => v.barra === r.dataChiusa), 'nessun segnale sulla M1 chiusa del bucket incompleto');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('10. mercato chiuso: nessun giro e nessun segnale, come nel Live', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA} ${LEGGI}
      await fblOmbraMultiGiro(true);
      const controllo = voci().length;
      liveSessionPhaseNow = () => 'closed';
      await fblOmbraMultiGiro(true);
      return {controllo, dopo: voci().length, testo: fblOmbraStato.testo,
              ordini: __ordini.length, porta: __porta};
    })()`);
    assert.ok(r.controllo >= 2, 'prova di controllo: a mercato aperto l ombra gira');
    assert.equal(r.dopo, r.controllo, 'a mercato chiuso nessun segnale nuovo');
    assert.match(r.testo, /mercato chiuso/);
    assert.equal(r.ordini, 0);
    assert.equal(r.porta, 0);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('11. carico misurato: compute per coppia e costo per compute, non incrementabilita finta', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => {
      // Lavoro deterministico dentro ogni compute. Si confronta lo STESSO giro con carico zero
      // e con carico pesante: la differenza toglie l'overhead costante (aggregazioni, segnali),
      // e il rapporto fra i due delta non dipende dalla velocita' della macchina.
      const lavoro = (q) => { let s = 0; for (let i = 1; i <= q; i++) s += (i % 7) * 0.001; window.__sink = s; };
      const misura = async (regole, q) => {
        ${PREPARA}
        FBL_MOTORE_REGOLE.splice(regole);        // 1 oppure 2 regole, tutto il resto uguale
        const originale = INDICATOR_DEFS.__ombraFinto.compute;
        let n = 0;
        INDICATOR_DEFS.__ombraFinto.compute = function (...a) { n++; lavoro(q); return originale.apply(this, a); };
        const t0 = performance.now();
        await fblOmbraMultiGiro(true);
        return {n, ms: performance.now() - t0, regole, q};
      };
      await misura(1, 0);                        // riscalda JIT e cache del browser
      // Il minimo di tre giri scarta i picchi di GC: resta il costo riproducibile.
      const migliore = async (regole, q) => {
        let ms = Infinity, n = 0;
        for (let i = 0; i < 3; i++) { const m = await misura(regole, q); n = m.n; if (m.ms < ms) ms = m.ms; }
        return {n, ms, regole, q};
      };
      return {unoQ0: await migliore(1, 0), unoQ: await migliore(1, 200000),
              dueQ0: await migliore(2, 0), dueQ: await migliore(2, 200000)};
    })()`);
    // 7 asset x 5 timeframe x regole x 2 compute (inizializzazione + ultima candela):
    // il ricalcolo e' COMPLETO, non incrementale, e il conto lo dimostra.
    assert.equal(r.unoQ0.n, 70, 'una regola: 70 compute, non una presunta cache incrementale');
    assert.equal(r.unoQ.n, 70);
    assert.equal(r.dueQ0.n, 140, 'due regole: 140 compute, esattamente il doppio');
    assert.equal(r.dueQ.n, 140);
    assert.equal(r.dueQ.n / r.unoQ.n, 2, 'il numero di compute e lineare nelle regole');
    const deltaUno = r.unoQ.ms - r.unoQ0.ms, deltaDue = r.dueQ.ms - r.dueQ0.ms;
    const rapporto = deltaDue / deltaUno;
    const costoUno = deltaUno / r.unoQ.n, costoDue = deltaDue / r.dueQ.n;
    console.log('carico ombra:', JSON.stringify({r, deltaUno, deltaDue, rapporto, costoUno, costoDue}));
    // MISURATO 3-4 dicembre 2026: le soglie di tempo (rapporto 1.2..3.5 e costo 0.5..2)
    // sono cadute a 1,12 e poi a 4,39 su GitHub con GLI STESSI conti di compute (70/140).
    // MISURATO 6 dicembre 2026 (10 run locali, test isolato): deltaUno 8.4..42.8 ms,
    // deltaDue 35.4..73.1 ms, rapporto 0.95..4.91 (min 0.946, max 4.906). I delta sono
    // sempre positivi nel test isolato, ma il rapporto varia per jitter/GC/contesa CPU;
    // sotto carico parallelo (20 browser) i delta possono anche invertire segno. Quindi
    // le misure di tempo restano DIAGNOSTICO: misuravano il carico della macchina, non la
    // linearita' del motore. La prova comportamentale/deterministica e' il conteggio:
    // 70 compute con una regola, 140 con due, esattamente il doppio e lineare.
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('12. chiavi sorelle: una scrittura fallita si riallinea senza duplicati', async () => {
  const {browser, pagina, errori} = await apriApp({primaDiNavigare: ponteFinto});
  try {
    const r = await pagina.evaluate(`(async () => {
      const scenario = async (chiaveGuasta) => {
        ${PREPARA} ${LEGGI}
        await fblOmbraMultiGiro(true);
        const attese = voci().map(v => v.ombraId).sort();
        // Simula una scrittura fallita in un giro precedente: una delle due chiavi e' rimasta vuota.
        localStorage.removeItem(chiaveGuasta);
        const originale = localStorage.setItem;
        localStorage.setItem = function (k, v) {
          if (k === chiaveGuasta) throw new Error('scrittura guasta');
          return originale.call(localStorage, k, v);
        };
        try { await fblOmbraMultiGiro(true); } finally { delete localStorage.setItem; }
        const durante = {principale: JSON.parse(localStorage.getItem('fbl_motore_registro_ombra') || '[]').length,
                         specchio: JSON.parse(localStorage.getItem('fbl_motore_ombra_multi') || '[]').length};
        await fblOmbraMultiGiro(true);             // scritture ripristinate: si riallinea
        const principale = voci().map(v => v.ombraId).sort();
        const specchio = JSON.parse(localStorage.getItem('fbl_motore_ombra_multi') || '[]').map(v => v.ombraId).sort();
        return {attese, durante, principale, specchio};
      };
      return {principale: await scenario('fbl_motore_registro_ombra'),
              specchio: await scenario('fbl_motore_ombra_multi')};
    })()`);
    for (const [nome, s] of Object.entries(r)) {
      assert.ok(s.attese.length >= 2, nome + ': premessa, voci registrate');
      assert.equal(s.durante.principale + s.durante.specchio, s.attese.length,
        nome + ': una sola chiave era rimasta indietro');
      assert.deepEqual(s.principale, s.attese, nome + ': nessun duplicato sulla chiave principale');
      assert.deepEqual(s.specchio, s.attese, nome + ': la chiave sorella si e riallineata');
      assert.equal(new Set(s.principale).size, s.principale.length, nome + ': id unici');
    }
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});
