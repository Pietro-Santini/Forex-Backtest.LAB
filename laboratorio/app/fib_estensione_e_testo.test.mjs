// BANCO DI PROVA — FIBONACCI ESTESO (tre punti A, B, C) E TESTO LIBERO SINGOLO.
//
// RICHIESTA DEL PROPRIETARIO (3 dicembre 2026), con una figura di TradingLayout allegata:
//   1) accanto al ritracciamento Fibonacci gia' presente, la sua ESTENSIONE: tre click A, B, C,
//      livelli 0 (A), 0.236, 0.382, 0.5, 0.618, 0.786, 1 (B) e le estensioni 1.618 e 2.618
//      proiettate da B nella direzione A→B. Formula dichiarata dal proprietario:
//        livello = B + (B − A) × rapporto   per le estensioni,
//        il tratto A→B                     per i livelli 0..1.
//      La scelta della modalita' deve stare in un MENU' A TENDINA con lo stesso aspetto e lo
//      stesso comportamento del menu' delle linee (#linesMenu), e le impostazioni devono essere
//      modificabili esattamente come quelle del ritracciamento standard (stesso pannello, stessi
//      campi: rapporto, colore, visibilita').
//   2) un nuovo strumento TESTO LIBERO: un testo a grafico e nient'altro (nessuna linea, nessuna
//      freccia), che sia un disegno come gli altri — salvabile tra i "Modelli" e riapplicabile.
//
// QUESO BANCO MISURA IL COMPORTAMENTO, non il testo del sorgente:
//   A. il menu' a tendina del Fibonacci ha le due voci e scegliere "Estensione" cambia lo
//      strumento attivo (drawTool) e il pulsante evidenziato;
//   B. dopo TRE click il disegno nasce con i livelli 0..1 fra A e B e 1.618/2.618 calcolati da B
//      nella direzione giusta, con le etichette (rapporto e prezzo) davvero passate al canvas;
//   C. i valori dei livelli sono modificabili dal pannello: cambiare 0.618 in 0.7 sposta la linea;
//   D. lo strumento testo crea un testo che finisce nell'elenco dei modelli e si puo' riapplicare.
//
// TRAPPOLE RISPETTATE (gia' costate care, vedi nomi_modelli_disegni.test.mjs):
//   - il grafico sta SOTTO il bordo della finestra: senza scrollIntoView() il clic non arriva al
//     canvas (misurato: top 855 in una finestra alta 850). Per ogni punto si controlla che sotto
//     il cursore ci sia davvero #chart;
//   - dopo il primo e il secondo click placingStep deve essere 1 e poi 2, altrimenti la prova
//     misurerebbe il vuoto;
//   - i tre punti devono essere DIVERSI fra loro, senno' il disegno nascerebbe di dimensione zero.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// La chiave dove finiscono i modelli di disegno generici (linee, rettangoli, testo).
const CHIAVE_DISEGNI = 'fbtDrawingTemplates_v1';

// 180 candele piatte sullo stesso asset: prezzi attorno a 100, cosi' i punti scelti sotto stanno
// dentro la scala visibile e il disegno si vede e si afferra davvero.
const PREPARA = () => {
  const T0 = Date.UTC(2026, 9, 20, 10, 0, 0);
  const R = [];
  for (let i = 0; i < 180; i++) R.push({date: new Date(T0 + i * 60000).toISOString(),
    open: 100, high: 100.8, low: 99.2, close: 100.1, volume: 10});
  rows = R; baseRows = R; idx = R.length - 1; viewEnd = R.length - 1;
  if (typeof rowsAssetKey !== 'undefined') rowsAssetKey = 'EURUSD';
  currentAssetKey = 'EURUSD';
  liveModeActive = false; mt5Connected = false;
  positions = []; trades = []; active = null; pendingOrders = [];
  drawings = []; selectedDrawing = null; pendingDrawing = null; placingStep = 0;
  try { draw(); } catch (e) {}
  return {candeleInVista: typeof visibleCount !== 'undefined' ? visibleCount : null,
          asset: currentAssetKey, modo: currentMode()};
};

// Punto sicuro dentro l'area di disegno del grafico (non sull'asse prezzi a destra, non
// sull'asse tempo in basso, non sui controlli in alto a sinistra). fx/fy sono frazioni dell'area
// del canvas. Se il punto calcolato non cade sul canvas, prova i punti vicini.
async function puntoSulGrafico(pagina, fx, fy) {
  // IL GRAFICO STA SOTTO IL BORDO DELLA FINESTRA (misurato nel banco gemello: top 855, viewport
  // alto 850). Senza questa riga il clic non arriva a niente e la prova misurerebbe il vuoto.
  await pagina.evaluate(() => document.getElementById('chart').scrollIntoView({block: 'center'}));
  await pagina.waitForTimeout(120);
  const box = await pagina.locator('#chart').boundingBox();
  assert.ok(box && box.width > 0 && box.height > 0, 'il canvas del grafico deve avere un\'area: ' + JSON.stringify(box));
  const validi = [];
  for (let dx = -3; dx <= 3; dx++) for (let dy = -3; dy <= 3; dy++) validi.push([fx + dx * 0.02, fy + dy * 0.02]);
  const dist = ([ux, uy]) => (ux - fx) * (ux - fx) + (uy - fy) * (uy - fy);
  const ordinati = validi.slice().sort((a, b) => dist(a) - dist(b));
  let ultimo = null;
  for (const [ux, uy] of ordinati) {
    const x = Math.round(box.x + box.width * ux);
    const y = Math.round(box.y + box.height * uy);
    const sotto = await pagina.evaluate(([px, py]) => {
      const el = document.elementFromPoint(px, py);
      return el ? (el.id || el.className || el.tagName) : null;
    }, [x, y]);
    ultimo = {x, y, box, sotto, fx: ux, fy: uy};
    if (String(sotto) === 'chart') return ultimo;
  }
  return ultimo;
}

// Avvolge fillText del contesto VERO del canvas della pagina e restituisce le stringhe che
// l'app gli passa: e' la misura diretta di "che cosa viene scritto davvero sul grafico".
async function registraTestiCanvas(pagina) {
  await pagina.evaluate(() => {
    const c = document.getElementById('chart');
    const ctx = c.getContext('2d');
    window.__testiCanvas = [];
    const orig = ctx.fillText;
    ctx.fillText = function (t) { window.__testiCanvas.push(String(t)); return orig.apply(this, arguments); };
    draw();
  });
}

// ===================== A. IL MENU' A TENDINA DEL FIBONACCI =====================
test('il menu\' a tendina del Fibonacci ha le due voci e "Estensione" cambia lo strumento attivo', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const vista = await pagina.evaluate(PREPARA);
    assert.ok(vista.candeleInVista > 0, 'devono esserci candele in vista, senno\' misura il vuoto: ' + JSON.stringify(vista));
    // Il pulsante del Fibonacci nella barra degli strumenti dei disegni deve esistere.
    const pulsante = pagina.locator('#mainDrawToolbar #toolFib');
    await pulsante.waitFor({timeout: 5000});
    // PROVA DI CONTROLLO: il menu' a tendina, con le sue due voci.
    const voci = await pagina.evaluate(() => Array.from(document.querySelectorAll('#mainDrawToolbar #fibModeMenu .vpMenuItem'))
      .map(b => ({mode: b.getAttribute('data-mode'), testo: (b.textContent || '').trim()})));
    assert.equal(voci.length, 2, 'il menu\' del Fibonacci deve avere ESATTAMENTE due voci: ' + JSON.stringify(voci));
    assert.ok(voci.some(v => v.mode === 'fib'), 'la prima voce deve essere il ritracciamento: ' + JSON.stringify(voci));
    assert.ok(voci.some(v => v.mode === 'fibext'), 'la seconda voce deve essere l\'estensione: ' + JSON.stringify(voci));
    const etEstensione = (voci.find(v => v.mode === 'fibext') || {}).testo || '';
    assert.ok(/estension/i.test(etEstensione), 'la seconda voce deve chiamarsi "Estensione": ' + etEstensione);
    // Il menu' e' chiuso finche' nessuno lo apre.
    const chiusoPrima = await pagina.evaluate(() => (document.getElementById('fibModeMenu') || {}).style.display);
    assert.notEqual(chiusoPrima, 'block', 'il menu\' deve partire chiuso: ' + chiusoPrima);
    // Come per le linee: un clic sul pulsante apre il menu' a tendina.
    await pulsante.click();
    await pagina.waitForTimeout(120);
    const aperto = await pagina.evaluate(() => (document.getElementById('fibModeMenu') || {}).style.display);
    assert.equal(aperto, 'block', 'il clic sul pulsante deve aprire il menu\': ' + aperto);
    // Scegliere "Estensione" deve cambiare lo strumento attivo e evidenziare il pulsante.
    await pagina.locator('#mainDrawToolbar #fibModeMenu .vpMenuItem[data-mode="fibext"]').click();
    await pagina.waitForTimeout(120);
    const dopoEst = await pagina.evaluate(() => ({
      tool: drawTool,
      attivo: document.getElementById('toolFib').classList.contains('active'),
      etichetta: (document.getElementById('toolFibLabel') || {}).textContent || '',
      menuChiuso: (document.getElementById('fibModeMenu') || {}).style.display
    }));
    assert.equal(dopoEst.tool, 'fibext', 'scegliere "Estensione" deve attivare lo strumento estensione: ' + JSON.stringify(dopoEst));
    assert.equal(dopoEst.attivo, true, 'il pulsante del Fibonacci deve restare evidenziato: ' + JSON.stringify(dopoEst));
    assert.ok(/estension/i.test(dopoEst.etichetta), 'l\'etichetta del pulsante deve dire "Estensione": ' + dopoEst.etichetta);
    assert.notEqual(dopoEst.menuChiuso, 'block', 'dopo la scelta il menu\' si deve chiudere: ' + dopoEst.menuChiuso);
    // E tornare al ritracciamento standard deve funzionare dallo stesso menu'.
    await pulsante.click();
    await pagina.waitForTimeout(100);
    await pagina.locator('#mainDrawToolbar #fibModeMenu .vpMenuItem[data-mode="fib"]').click();
    await pagina.waitForTimeout(120);
    const dopoRit = await pagina.evaluate(() => ({
      tool: drawTool,
      etichetta: (document.getElementById('toolFibLabel') || {}).textContent || ''
    }));
    assert.equal(dopoRit.tool, 'fib', 'la prima voce deve riattivare il ritracciamento standard: ' + JSON.stringify(dopoRit));
    assert.ok(/ritracc/i.test(dopoRit.etichetta), 'l\'etichetta deve tornare a "Ritracciamento": ' + dopoRit.etichetta);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// ===================== B. TRE CLICK, LIVELLI ED ETICHETTE =====================
test('l\'estensione Fibonacci nasce da TRE click coi livelli 0..1 fra A e B e 1.618/2.618 proiettati da B', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const vista = await pagina.evaluate(PREPARA);
    assert.ok(vista.candeleInVista > 0, 'devono esserci candele in vista, senno\' misura il vuoto: ' + JSON.stringify(vista));
    await pagina.evaluate(() => { setDrawTool('fibext'); });
    const A = await puntoSulGrafico(pagina, 0.40, 0.62);
    const B = await puntoSulGrafico(pagina, 0.52, 0.40);
    const C = await puntoSulGrafico(pagina, 0.72, 0.58);
    for (const [nome, p] of [['A', A], ['B', B], ['C', C]]) {
      assert.equal(String(p.sotto), 'chart', 'sotto il clic ' + nome + ' ci deve essere il canvas, non ' + p.sotto);
    }
    const scartoAB = Math.abs(A.x - B.x) + Math.abs(A.y - B.y);
    const scartoBC = Math.abs(B.x - C.x) + Math.abs(B.y - C.y);
    assert.ok(scartoAB > 20 && scartoBC > 20, 'i tre clic devono essere ben distinti: ' + JSON.stringify({scartoAB, scartoBC}));
    // Primo click: fissa A. Il disegno NON deve ancora esistere.
    await pagina.mouse.click(A.x, A.y);
    await pagina.waitForTimeout(80);
    const dopoA = await pagina.evaluate(() => ({step: placingStep, pend: !!pendingDrawing, tipo: pendingDrawing && pendingDrawing.type, quanti: drawings.length}));
    assert.equal(dopoA.quanti, 0, 'dopo il primo click non deve esserci ancora il disegno: ' + JSON.stringify(dopoA));
    assert.equal(dopoA.step, 1, 'dopo il primo click si deve essere in attesa del secondo punto: ' + JSON.stringify(dopoA));
    assert.equal(dopoA.tipo, 'fibext', 'il disegno in composizione deve essere l\'estensione Fibonacci: ' + JSON.stringify(dopoA));
    // Secondo click: fissa B. Il disegno NON deve ancora essere creato (servono TRE click).
    await pagina.mouse.click(B.x, B.y);
    await pagina.waitForTimeout(80);
    const dopoB = await pagina.evaluate(() => ({step: placingStep, quanti: drawings.length}));
    assert.equal(dopoB.quanti, 0, 'dopo il secondo click il disegno non deve ancora esistere: ' + JSON.stringify(dopoB));
    assert.equal(dopoB.step, 2, 'dopo il secondo click si deve essere in attesa del terzo punto: ' + JSON.stringify(dopoB));
    // Terzo click: fissa C e crea il disegno.
    await pagina.mouse.click(C.x, C.y);
    await pagina.waitForTimeout(150);
    const creato = await pagina.evaluate(() => ({
      quanti: drawings.length,
      tipo: drawings.length ? drawings[drawings.length - 1].type : null,
      haP3: drawings.length ? !!(drawings[drawings.length - 1].p3) : false,
      step: placingStep
    }));
    assert.equal(creato.quanti, 1, 'il terzo click deve creare il disegno: ' + JSON.stringify(creato));
    assert.equal(creato.tipo, 'fibext', 'il disegno creato deve essere l\'estensione Fibonacci: ' + JSON.stringify(creato));
    assert.equal(creato.haP3, true, 'il disegno deve ricordare il terzo punto: ' + JSON.stringify(creato));
    assert.equal(creato.step, 0, 'dopo la creazione non si deve essere piu\' in composizione: ' + JSON.stringify(creato));
    // --- I LIVELLI: rapporto per rapporto, con la formula del proprietario ---
    // valori attesi, calcolati QUI dai prezzi A/B del disegno appena creato.
    const attesi = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      const A = d.p1.price, B = d.p2.price;
      const rapp = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.618, 2.618];
      const dentro = rapp.map(r => {
        const trovato = (d.levels || []).find(l => Math.abs(Number(l.value) - r) < 1e-9);
        return trovato ? {r, value: Number(trovato.value), enabled: !!trovato.enabled} : {r, value: null, enabled: false};
      });
      return {A, B, dentro, quantiLivelli: (d.levels || []).length};
    });
    assert.equal(attesi.quantiLivelli, 9, 'il disegno deve avere i nove livelli della figura: ' + JSON.stringify(attesi));
    for (const lv of attesi.dentro) {
      assert.notEqual(lv.value, null, 'il livello ' + lv.r + ' deve esserci: ' + JSON.stringify(attesi.dentro));
      assert.equal(lv.enabled, true, 'il livello ' + lv.r + ' deve essere visibile: ' + JSON.stringify(attesi.dentro));
    }
    // Il calcolo dell'app sui livelli, messo a confronto con la formula scritta qui.
    const prezzi = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      const fuori = {};
      [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.618, 2.618].forEach(r => {
        fuori[String(r)] = prezzoLivelloFibExt(d, r);
      });
      return fuori;
    });
    const toll = 1e-9;
    // Formula unica A + (B-A)*r (NON circolare: numeri della figura del proprietario).
    // Figura proprietario (8 dicembre 2026): A=4564.117, B=4347.140 => 1.618=4213.049, 2.618=3996.072.
    const Afig=4564.117, Bfig=4347.140;
    assert.ok(Math.abs((Afig + (Bfig-Afig)*1.618) - 4213.049) < 0.01, 'controllo figura 1.618');
    assert.ok(Math.abs((Afig + (Bfig-Afig)*2.618) - 3996.072) < 0.01, 'controllo figura 2.618');
    const atteso = (r) => attesi.A + (attesi.B - attesi.A) * r;
    for (const r of [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.618, 2.618]) {
      assert.ok(Math.abs(prezzi[String(r)] - atteso(r)) < toll,
        'il livello ' + r + ' deve valere ' + atteso(r) + ' (formula unica A+(B-A)*r, figura proprietario), invece vale ' + prezzi[String(r)]);
    }
    assert.ok(Math.abs(prezzi['0'] - attesi.A) < toll, 'il livello 0 deve stare su A');
    assert.ok(Math.abs(prezzi['1'] - attesi.B) < toll, 'il livello 1 deve stare su B');
    // Le estensioni stanno OLTRE B nella direzione A→B, qualunque sia il verso del tratto: se B
    // sta sopra A vanno sopra B (e 2.618 piu' su di 1.618), se sta sotto vanno sotto.
    const verso = attesi.B >= attesi.A ? 1 : -1;
    assert.ok((prezzi['1.618'] - attesi.B) * verso > 1e-9,
      'l\'estensione 1.618 deve stare oltre B nella direzione A→B: ' + JSON.stringify({prezzi, A: attesi.A, B: attesi.B}));
    assert.ok((prezzi['2.618'] - prezzi['1.618']) * verso > 1e-9,
      'l\'estensione 2.618 deve stare oltre 1.618, nella stessa direzione: ' + JSON.stringify(prezzi));
    // --- LE ETICHETTE: rapporto e prezzo davvero scritti sul canvas ---
    await registraTestiCanvas(pagina);
    const testi = await pagina.evaluate(() => window.__testiCanvas.slice());
    const tutti = testi.join(' | ');
    for (const att of ['0%', '23.6%', '38.2%', '50%', '61.8%', '78.6%', '100%', '161.8%', '261.8%']) {
      assert.ok(tutti.indexOf(att) >= 0, 'sul canvas deve comparire l\'etichetta del rapporto ' + att + ': ' + tutti.slice(0, 600));
    }
    const prezzoAtteso1 = await pagina.evaluate(() => fmtPrice(prezzoLivelloFibExt(drawings[drawings.length - 1], 1.618)));
    assert.ok(tutti.indexOf(prezzoAtteso1) >= 0, 'sul canvas deve comparire il prezzo dell\'estensione 1.618 (' + prezzoAtteso1 + '): ' + tutti.slice(0, 600));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// ===================== C. I VALORI SI MODIFICANO DAL PANNELLO =====================
test('i livelli dell\'estensione sono modificabili dal pannello: cambiare 0.618 in 0.7 sposta la linea', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    await pagina.evaluate(PREPARA);
    await pagina.evaluate(() => { setDrawTool('fibext'); });
    const A = await puntoSulGrafico(pagina, 0.40, 0.62);
    const B = await puntoSulGrafico(pagina, 0.52, 0.40);
    const C = await puntoSulGrafico(pagina, 0.72, 0.58);
    await pagina.mouse.click(A.x, A.y); await pagina.waitForTimeout(60);
    await pagina.mouse.click(B.x, B.y); await pagina.waitForTimeout(60);
    await pagina.mouse.click(C.x, C.y); await pagina.waitForTimeout(120);
    const prima = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      return {quanti: drawings.length, ha618: (d.levels || []).some(l => Math.abs(Number(l.value) - 0.618) < 1e-9),
              prezzo618: prezzoLivelloFibExt(d, 0.618)};
    });
    assert.equal(prima.quanti, 1, 'il disegno deve esistere: ' + JSON.stringify(prima));
    assert.equal(prima.ha618, true, 'il livello 0.618 deve esserci all\'inizio: ' + JSON.stringify(prima));
    // Il pannello delle impostazioni e' lo STESSO del ritracciamento standard (stessi campi:
    // rapporto, colore, visibilita'), aperto dal disegno appena creato.
    await pagina.evaluate(() => { openFibSettingsModal(drawings[drawings.length - 1]); });
    await pagina.waitForTimeout(120);
    const pannello = await pagina.evaluate(() => {
      const righe = [...document.querySelectorAll('#fibLevelsTableBody tr')];
      return {
        righe: righe.length,
        campi: righe.map(tr => tr.children.length),
        ha618: righe.some(tr => Math.abs(Number(tr.children[1].querySelector('input').value) - 0.618) < 1e-9),
        haColore: righe.every(tr => tr.children[2].querySelector('input') && tr.children[2].querySelector('input').type === 'color'),
        haVis: righe.every(tr => tr.children[0].querySelector('input') && tr.children[0].querySelector('input').type === 'checkbox')
      };
    });
    assert.ok(pannello.righe >= 9, 'la tabella dei livelli deve avere tutte le righe: ' + JSON.stringify(pannello));
    assert.equal(pannello.ha618, true, 'nella tabella deve vedersi il valore 0.618: ' + JSON.stringify(pannello));
    assert.equal(pannello.haColore, true, 'ogni riga deve avere il campo colore: ' + JSON.stringify(pannello));
    assert.equal(pannello.haVis, true, 'ogni riga deve avere la casella di visibilita\': ' + JSON.stringify(pannello));
    // Si cambia 0.618 in 0.7 e si conferma con Ok.
    await pagina.evaluate(() => {
      const righe = [...document.querySelectorAll('#fibLevelsTableBody tr')];
      const r = righe.find(tr => Math.abs(Number(tr.children[1].querySelector('input').value) - 0.618) < 1e-9);
      r.children[1].querySelector('input').value = '0.7';
    });
    await pagina.locator('#fibModalOkBtn').click();
    await pagina.waitForTimeout(150);
    const dopo = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      return {ha07: (d.levels || []).some(l => Math.abs(Number(l.value) - 0.7) < 1e-9),
              ha618: (d.levels || []).some(l => Math.abs(Number(l.value) - 0.618) < 1e-9),
              prezzo07: prezzoLivelloFibExt(d, 0.7)};
    });
    assert.equal(dopo.ha07, true, 'dopo Ok il livello 0.7 deve essere nel disegno: ' + JSON.stringify(dopo));
    assert.equal(dopo.ha618, false, 'il livello 0.618 non deve piu\' esserci: ' + JSON.stringify(dopo));
    // La linea si deve essere SPOSTATA: il prezzo del livello 0.7 e' quello della formula col
    // nuovo rapporto, quindi diverso da quello di 0.618.
    assert.ok(Math.abs(dopo.prezzo07 - prima.prezzo618) > 1e-9,
      'cambiare il rapporto deve spostare la linea: ' + JSON.stringify({prima, dopo}));
    const atteso07 = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      return d.p1.price + (d.p2.price - d.p1.price) * 0.7;
    });
    assert.ok(Math.abs(dopo.prezzo07 - atteso07) < 1e-9,
      'il livello 0.7 deve stare al prezzo della formula A + (B−A)×0.7: ' + JSON.stringify({dopo, atteso07}));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

// ===================== D. TESTO LIBERO: CREAZIONE, MODELLO, RIAPPLICAZIONE =====================
test('lo strumento testo libero crea un testo che finisce tra i Modelli e si puo\' riapplicare', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const vista = await pagina.evaluate(PREPARA);
    assert.ok(vista.candeleInVista > 0, 'devono esserci candele in vista, senno\' misura il vuoto: ' + JSON.stringify(vista));
    // Il pulsante nella barra degli strumenti dei disegni.
    const pulsante = pagina.locator('#mainDrawToolbar #toolText');
    await pulsante.waitFor({timeout: 5000});
    await pulsante.click();
    await pagina.waitForTimeout(120);
    const attivo = await pagina.evaluate(() => ({tool: drawTool, evidenziato: document.getElementById('toolText').classList.contains('active')}));
    assert.equal(attivo.tool, 'text', 'il pulsante deve attivare lo strumento testo: ' + JSON.stringify(attivo));
    assert.equal(attivo.evidenziato, true, 'il pulsante del testo deve essere evidenziato: ' + JSON.stringify(attivo));
    // UN SOLO click: nasce il testo, nient'altro.
    const P = await puntoSulGrafico(pagina, 0.45, 0.45);
    assert.equal(String(P.sotto), 'chart', 'sotto il clic ci deve essere il canvas, non ' + P.sotto);
    await pagina.mouse.click(P.x, P.y);
    await pagina.waitForTimeout(150);
    const nato = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      return {quanti: drawings.length, tipo: d && d.type, haP1: d && !!(d.p1 && d.p1.time != null),
              p2uguale: d && d.p2 && d.p1 && d.p2.time === d.p1.time && d.p2.price === d.p1.price,
              linee: d ? LINE_TYPES.indexOf(d.type) : -1, step: placingStep};
    });
    assert.equal(nato.quanti, 1, 'il testo deve nascere con un solo click: ' + JSON.stringify(nato));
    assert.equal(nato.tipo, 'text', 'il disegno creato deve essere un testo libero: ' + JSON.stringify(nato));
    assert.equal(nato.haP1, true, 'il testo deve avere il suo punto di ancoraggio: ' + JSON.stringify(nato));
    assert.equal(nato.p2uguale, true, 'il testo è a un punto solo: p2 non deve essere un secondo punto: ' + JSON.stringify(nato));
    assert.equal(nato.linee, -1, 'il testo non deve essere una linea: ' + JSON.stringify(nato));
    // L'editor di testo si apre da solo: si scrive e si conferma con Invio.
    const editor = pagina.locator('.drawTextEditor');
    await editor.waitFor({timeout: 5000});
    await pagina.keyboard.type('Nota BOS');
    await pagina.waitForTimeout(80);
    await pagina.keyboard.press('Enter');
    await pagina.waitForTimeout(150);
    const scritto = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      return {testo: d && d.text, quanti: drawings.length};
    });
    assert.equal(scritto.testo, 'Nota BOS', 'il testo scritto deve finire nel disegno: ' + JSON.stringify(scritto));
    assert.equal(scritto.quanti, 1, 'il testo resta UN disegno solo: ' + JSON.stringify(scritto));
    // E il testo si vede davvero sul canvas.
    await registraTestiCanvas(pagina);
    const testi = await pagina.evaluate(() => window.__testiCanvas.slice().join(' | '));
    assert.ok(testi.indexOf('Nota BOS') >= 0, 'il testo deve essere scritto sul grafico: ' + testi.slice(0, 400));
    // --- IL MODELLO: stesso percorso degli altri disegni (menu' "Modello ⌄" → "Salva come...") ---
    await pagina.locator('#drawTemplateBtn').click();
    await pagina.waitForTimeout(80);
    await pagina.locator('#drawTemplateSaveAs').click();
    const campo = pagina.locator('.appConfirmOverlay [data-role="input"]').last();
    await campo.waitFor({timeout: 5000});
    await campo.fill('Nota BOS');
    await pagina.locator('.appConfirmOverlay [data-role="ok"]').last().click();
    await pagina.waitForTimeout(200);
    const modello = await pagina.evaluate((k) => {
      let mem = null;
      try { mem = JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) {}
      return {memoria: mem, menu: (document.getElementById('drawTemplateList') || {}).textContent || ''};
    }, CHIAVE_DISEGNI);
    const salvato = modello.memoria && modello.memoria['Nota BOS'];
    assert.ok(salvato, 'il modello del testo deve finire nella memoria dei disegni: ' + JSON.stringify(modello.memoria));
    assert.equal(salvato.type, 'text', 'il modello deve essere di tipo testo: ' + JSON.stringify(salvato));
    assert.equal(salvato.text, 'Nota BOS', 'il modello deve portarsi dietro il testo: ' + JSON.stringify(salvato));
    assert.ok(modello.menu.indexOf('Nota BOS') >= 0, 'il modello deve comparire nell\'elenco dei modelli: ' + modello.menu.slice(0, 400));
    // --- RIAPPLICAZIONE: si sceglie il modello dal menu' e il prossimo testo nasce con quel testo ---
    await pagina.evaluate(() => { deselectDrawing(); });
    await pagina.waitForTimeout(80);
    await pagina.locator('#drawTemplateBtn').click();
    await pagina.waitForTimeout(80);
    await pagina.locator('#drawTemplateList .drawTemplateRow', {hasText: 'Nota BOS'}).click();
    await pagina.waitForTimeout(150);
    const predefinito = await pagina.evaluate(() => ({
      testo: typeof pendingDrawingTemplateText !== 'undefined' ? pendingDrawingTemplateText : null,
      selezionato: !!selectedDrawing
    }));
    assert.equal(predefinito.selezionato, false, 'per applicarlo al prossimo disegno non deve esserci un disegno selezionato');
    assert.equal(predefinito.testo, 'Nota BOS', 'il modello scelto deve diventare il testo del prossimo disegno: ' + JSON.stringify(predefinito));
    // NUOVO testo con un altro click: deve nascere col testo del modello, senza riscriverlo.
    // Alla creazione lo strumento torna al cursore (come per tutti gli altri disegni), quindi
    // si rimette mano allo strumento testo, esattamente come farebbe l'utente.
    await pagina.evaluate(() => { setDrawTool('text'); });
    const P2 = await puntoSulGrafico(pagina, 0.60, 0.62);
    assert.equal(String(P2.sotto), 'chart', 'sotto il secondo clic ci deve essere il canvas, non ' + P2.sotto);
    await pagina.mouse.click(P2.x, P2.y);
    await pagina.waitForTimeout(150);
    const riapplicato = await pagina.evaluate(() => {
      const d = drawings[drawings.length - 1];
      return {quanti: drawings.length, tipo: d && d.type, testo: d && d.text};
    });
    assert.equal(riapplicato.quanti, 2, 'il secondo testo si deve aggiungere al primo: ' + JSON.stringify(riapplicato));
    assert.equal(riapplicato.tipo, 'text', 'il nuovo disegno deve essere di nuovo un testo: ' + JSON.stringify(riapplicato));
    assert.equal(riapplicato.testo, 'Nota BOS', 'il testo riapplicato dal modello deve essere quello salvato: ' + JSON.stringify(riapplicato));
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});