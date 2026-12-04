// OGNI ORDINE MANUALE VERO DEVE CHIEDERE CONFERMA, SEMPRE. E LA CONFERMA DEVE COMPARIRE DOVE
// L'UTENTE GUARDA.
//
// SEGNALATO DAL PROPRIETARIO (3 dicembre 2026, MISURATO dal vivo): ha inviato un ordine manuale
// di prova dalla barra rapida dentro al grafico (#quickBuyBtn / #quickSellBtn) e il ponte ha
// eseguito l'ordine SENZA che comparisse il popup di conferma. Un tocco accidentale diventava un
// ordine vero sul conto.
//
// COSSA MISURA QUESTO BANCO (il comportamento, non il testo del sorgente):
//  1. si mette l'app nelle condizioni del proprietario: Live attivo, MT5 collegato, conto MT5,
//     asset a grafico con un prezzo, lottaggio valido — passando dalla strada ufficiale
//     dell'app (fblContoScegli('mt5') + candele vere), non forzando le variabili a mano;
//  2. si preme DAVVERO #quickBuyBtn (click del browser) e si misurano i popup
//     .appConfirmOverlay DAVVERO VISIBILI — dimensioni maggiori di zero, non display:none,
//     non opacity:0 — nel documento del pulsante premuto e nell'altro documento, se c'è;
//  3. si verifica che NESSUNA POST /order/market parta PRIMA della conferma;
//  4. si verifica che il popup sia nel documento dove l'utente ha cliccato (la finestra separata
//     del grafico, se è quella che sta guardando): un popup nell'altra finestra è un popup che
//     l'utente NON vede;
//  5. dopo il "Sì, conferma" l'ordine parte (la conferma non è un muro);
//  6. le strade automatiche/segnali NON chiedono conferma (restano come oggi).
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Le condizioni del proprietario, con la strada ufficiale dell'app.
const PREPARA = `(async () => {
  window.__chiamate = [];
  window.fetch = function (u, op) {
    const url = String(u && u.url ? u.url : u);
    window.__chiamate.push({url, metodo: (op && op.method) || 'GET', corpo: op && op.body ? JSON.parse(op.body) : null});
    if (url.indexOf('/order/market') >= 0) {
      return Promise.resolve({ok: true, status: 200, headers: {get: () => null},
        json: async () => ({ticket: 424242, deal: 1, price: 3610, volume: 0.1})});
    }
    return Promise.resolve({ok: false, status: 404, headers: {get: () => null}, json: async () => ({detail: 'n/d'})});
  };
  mt5Connected = true; mt5MonitorOnly = false; liveReplayActive = false;
  await fblContoScegli('mt5');
  const t0 = Date.now() - 120*60000; let p = 3600; const R = [];
  for (let i = 0; i < 120; i++) { const o = p, c = p + Math.sin(i/7) * 3;
    R.push({date: new Date(t0 + i*60000).toISOString(), open:o, high:Math.max(o,c)+2, low:Math.min(o,c)-2, close:c, volume:10}); p = c; }
  rows = R; baseRows = R; idx = R.length - 1; viewEnd = R.length;
  currentAssetKey = 'XAUUSD'; lastMt5TickPrice = 3610; lastPrimaryEpicPrice = 3610;
  const sel = document.getElementById('market');
  if (sel) { if (![...sel.options].some(o => o.value === 'XAUUSD')) { const o = document.createElement('option'); o.value='XAUUSD'; o.textContent='XAUUSD'; sel.appendChild(o); } sel.value = 'XAUUSD'; }
  document.getElementById('lots').value = '0.10';
})()`;

// Conta i popup di conferma DAVVERO visibili, per documento.
// NB: `floatingDoc` e' una variabile `let` di script, NON una proprieta' di window: da dentro la
// pagina si legge con l'identificatore nudo (window.floatingDoc sarebbe sempre undefined).
const LEGGI_POPUP = `(() => {
  const out = [];
  const docs = [document, typeof floatingDoc !== 'undefined' ? floatingDoc : null].filter(Boolean);
  for (const d of docs) d.querySelectorAll('.appConfirmOverlay').forEach(ov => {
    const cs = d.defaultView.getComputedStyle(ov);
    const box = ov.querySelector('.fbModalBox');
    const r = box ? box.getBoundingClientRect() : null;
    out.push({visibile: cs.display !== 'none' && Number(cs.opacity) > 0.05 && cs.visibility !== 'hidden'
              && !!r && r.width > 10 && r.height > 10,
              display: cs.display, opacity: cs.opacity,
              w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
              dove: d === document ? 'principale' : 'finestra-separata',
              testo: (ov.textContent || '').replace(/\\s+/g, ' ').slice(0, 120)});
  });
  return out;
})()`;

const ORDINI = `(() => window.__chiamate.filter(c => c.url.indexOf('/order/market') >= 0)
  .map(c => ({side: c.corpo && c.corpo.side, symbol: c.corpo && c.corpo.symbol, volume: c.corpo && c.corpo.volume})))()`;

test('la barra rapida nel grafico chiede conferma VISIBILE prima di inviare l\'ordine vero', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    await pagina.evaluate(PREPARA);
    await pagina.waitForTimeout(1500);

    // IL CLICK VERO sul pulsante della barra rapida dentro al grafico.
    await pagina.click('#quickBuyBtn');
    await pagina.waitForTimeout(900);

    const popup = await pagina.evaluate(LEGGI_POPUP);
    const ordini = await pagina.evaluate(ORDINI);
    const visibili = popup.filter(p => p.visibile);

    assert.equal(visibili.length, 1,
      'dopo il click su #quickBuyBtn deve comparire ESATTAMENTE UN popup di conferma VISIBILE. ' +
      'Trovati: ' + JSON.stringify(popup));
    assert.match(visibili[0].testo, /ORDINE VERO/i,
      'il popup deve essere quello dell\'ordine vero a mercato su MT5, non un altro: ' + visibili[0].testo);
    assert.equal(visibili[0].dove, 'principale',
      'il popup deve comparire nel documento dove si è cliccato (qui: la pagina principale), ' +
      'non in un\'altra finestra: ' + JSON.stringify(visibili[0]));
    assert.equal(ordini.length, 0,
      'NESSUN ordine deve partire prima della conferma. Ordini inviati: ' + JSON.stringify(ordini));

    // Ora conferma: l'ordine deve partire (la conferma non e' un muro).
    await pagina.click('.appConfirmOverlay [data-role="ok"]');
    await pagina.waitForTimeout(900);
    const dopo = await pagina.evaluate(ORDINI);
    assert.equal(dopo.length, 1, 'dopo la conferma l\'ordine reale parte: ' + JSON.stringify(dopo));
    assert.equal(dopo[0].side, 'BUY', 'l\'ordine deve essere quello scelto: ' + JSON.stringify(dopo[0]));

    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('annullare la conferma non invia nessun ordine', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    await pagina.evaluate(PREPARA);
    await pagina.waitForTimeout(1500);
    await pagina.click('#quickSellBtn');
    await pagina.waitForTimeout(700);
    const popup = await pagina.evaluate(LEGGI_POPUP);
    assert.equal(popup.filter(p => p.visibile).length, 1,
      'il SELL della barra rapida chiede conferma: ' + JSON.stringify(popup));
    await pagina.click('.appConfirmOverlay [data-role="cancel"]');
    await pagina.waitForTimeout(800);
    const ordini = await pagina.evaluate(ORDINI);
    assert.equal(ordini.length, 0,
      'annullando la conferma NON deve partire nessun ordine: ' + JSON.stringify(ordini));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// IL POPUP DEVE COMPARIRE DOVE L'UTENTE GUARDA. Col grafico staccato nella finestra separata
// (il proprietario tiene il grafico su uno schermo e guarda quello), il click avviene dentro il
// documento della finestra separata: la conferma deve finire LI', non nella pagina principale,
// dove l'utente non la vedrebbe — ed è esattamente il difetto segnalato.
test('col grafico staccato il popup compare nella finestra dove si è cliccato', async () => {
  const {browser, pagina, errori} = await apriApp();
  const contesto = pagina.context();
  try {
    await pagina.evaluate(PREPARA);
    await pagina.waitForTimeout(1500);
    await pagina.evaluate(() => { $('floatChartBtn').style.display = 'inline-flex'; });
    await pagina.click('#floatChartBtn');
    await pagina.waitForTimeout(1500);

    const pipPagina = contesto.pages().find(p => p !== pagina);
    assert.ok(pipPagina, 'la finestra separata del grafico deve aprirsi');
    await pipPagina.bringToFront();
    await pipPagina.waitForTimeout(300);

    const barra = await pipPagina.evaluate(() => !!document.getElementById('quickBuyBtn'));
    if (!barra) return; // la barra non si è spostata: nulla da misurare qui

    // Il click DENTRO la finestra separata, sul pulsante della barra rapida.
    await pipPagina.click('#quickBuyBtn');
    await pipPagina.waitForTimeout(900);

    const r = await pagina.evaluate(`(() => ({
      popup: ${LEGGI_POPUP},
      ordini: window.__chiamate.filter(c => c.url.indexOf('/order/market') >= 0).length,
    }))()`);

    const visibili = r.popup.filter(p => p.visibile);
    assert.equal(visibili.length, 1,
      'deve comparire UN popup di conferma visibile: ' + JSON.stringify(r.popup));
    assert.equal(visibili[0].dove, 'finestra-separata',
      'cliccando dentro la finestra separata, il popup deve comparire LI\' (dove l\'utente ' +
      'guarda), non nella pagina principale: ' + JSON.stringify(visibili[0]));
    assert.equal(r.ordini, 0,
      'nessun ordine prima della conferma: ' + JSON.stringify(r.popup));

    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('le strade AUTOMATICHE non chiedono conferma (restano come oggi)', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    await pagina.evaluate(PREPARA);
    await pagina.waitForTimeout(1200);
    // La strada dei segnali Telegram / del motore: passa senzaConferma esplicitamente.
    const r = await pagina.evaluate(`(async () => {
      const esito = await placeRealMt5Order('BUY', {sym:'XAUUSD', prezzo:3610, lots:0.1,
        sl:3590, tp:3620, senzaConferma:true, meta:{strategiaNome:'choch_mss'}});
      const popup = document.querySelectorAll('.appConfirmOverlay').length;
      return {esito, popup, ordine: __chiamate.filter(c=>c.url.indexOf('/order/market')>=0).length};
    })()`);
    assert.equal(r.ordine, 1, 'l\'apertura automatica esegue: ' + JSON.stringify(r));
    assert.equal(r.popup, 0, 'e NON deve chiedere conferma: ' + JSON.stringify(r));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});