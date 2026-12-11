// LA MANIGLIA SI TRASCINA DAVVERO COL MOUSE (11 dicembre 2026).
//
// PERCHE' ESISTE. Il banco unitario prova la classe PanelManager, ma una classe giusta non basta:
// il difetto che il proprietario avrebbe visto era il COLLEGAMENTO, cioe' che nessun gestore
// mousedown/mousemove/mouseup chiamasse mai dragHandle. Un test sulla classe sarebbe rimasto
// verde anche con la maniglia disegnata e mai trascinabile.
//
// Qui si apre l'app vera in Chromium, si attivano tre indicatori da pannello, si prende la
// maniglia in cima al pannello piu' in basso e la si trascina col mouse vero di Playwright.
// Si misura che le altezze cambino SOLO nei due pannelli adiacenti e che la somma resti uguale.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('trascinare la maniglia col mouse ridistribuisce le altezze dei pannelli', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    // Tre indicatori da pannello, altezze uguali, cosi' il conto e' leggibile.
    const punto = await pagina.evaluate(() => {
      activeIndicators = [
        {id: 1, key: 'rsi_ind', params: {}, hidden: false, calc: {serie: null, builtTo: -1}},
        {id: 2, key: 'adx_ind', params: {}, hidden: false, calc: {serie: null, builtTo: -1}},
        {id: 3, key: 'macd_ind', params: {}, hidden: false, calc: {serie: null, builtTo: -1}},
      ];
      panelManager.panelHeights = [120, 120, 120];
      // La tela puo' stare sotto il bordo della finestra: senza portarla in vista il mouse
      // cadrebbe fuori dalla pagina e nessun evento arriverebbe al canvas.
      chartEl.scrollIntoView({block: 'center'});
      const pad = panelPad();
      const layout = panelManager.calculateLayout(chartEl.clientHeight, pad, visiblePanelIndicators());
      const pannello0 = layout.find(p => p.index === 0);
      const rect = chartEl.getBoundingClientRect();
      return {
        x: rect.left + 200,
        y: rect.top + pannello0.handleY,
        prima: panelManager.panelHeights.slice(),
      };
    });

    assert.deepEqual(punto.prima, [120, 120, 120], 'partenza attesa: tre pannelli uguali');

    // Trascina la maniglia di 60px verso l'alto, con passi intermedi come farebbe una mano.
    await pagina.mouse.move(punto.x, punto.y);
    await pagina.mouse.down();
    await pagina.mouse.move(punto.x, punto.y - 60, {steps: 6});
    await pagina.mouse.up();

    const dopo = await pagina.evaluate(() => ({
      altezze: panelManager.panelHeights.slice(),
      salvate: localStorage.getItem('fbl_panel_heights'),
      cursore: chartEl.style.cursor,
    }));

    // 60px verso l'alto: il pannello sotto la maniglia (0) cresce, quello sopra (1) cala.
    assert.equal(Math.round(dopo.altezze[0]), 180, 'pannello 0 deve crescere di 60: ' + dopo.altezze[0]);
    assert.equal(Math.round(dopo.altezze[1]), 60, 'pannello 1 deve calare di 60: ' + dopo.altezze[1]);
    assert.equal(Math.round(dopo.altezze[2]), 120, 'pannello 2 non e adiacente e non si tocca');

    // La somma non cambia: la maniglia interna sposta altezza, non ne crea.
    assert.equal(
      dopo.altezze.reduce((a, b) => a + b, 0),
      punto.prima.reduce((a, b) => a + b, 0),
      'il totale delle altezze deve restare uguale'
    );

    // La scelta si ricorda (requisito 7), e il cursore torna normale a fine trascinamento.
    assert.ok(dopo.salvate, 'le altezze devono essere salvate in localStorage');
    assert.deepEqual(JSON.parse(dopo.salvate).map(Math.round), dopo.altezze.map(Math.round));
    assert.equal(dopo.cursore, '', 'a trascinamento finito il cursore torna normale');
  } finally {
    await browser.close();
  }
  assert.deepEqual(errori, [], 'nessun errore di pagina durante il trascinamento');
});
