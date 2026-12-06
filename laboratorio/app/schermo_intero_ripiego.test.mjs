// SCHERMO INTERO: quando il fullscreen nativo viene bloccato (caso tipico con finestre
// duplicate aperte) l'app usa un ripiego CSS. Il ripiego deve comportarsi come lo schermo
// intero vero: sposta la barra disegno nella colonna laterale e si chiude con Esc.
// Misura il comportamento (posizione della barra, stato del grafico), non il testo.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

test('ripiego schermo intero: con fullscreen nativo bloccato sistema la barra e si chiude con Esc', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const stato = await pagina.evaluate(async () => {
      const wrap = document.getElementById('chartWrap');
      const drawToolbar = document.getElementById('mainDrawToolbar');
      const sidebar = document.getElementById('chartFsSidebar');
      if(!wrap || !drawToolbar || !sidebar) return {manca:true, wrap:!!wrap, drawToolbar:!!drawToolbar, sidebar:!!sidebar};

      const homeParent = drawToolbar.parentElement;
      const homeNext = drawToolbar.nextSibling;

      // Simula il caso "finestre duplicate aperte": il fullscreen nativo non è disponibile.
      const orig = wrap.requestFullscreen;
      wrap.requestFullscreen = undefined;

      // Apre lo schermo intero dal pulsante vero.
      document.getElementById('chartFullscreenBtn').click();
      await new Promise(r => setTimeout(r, 120));

      const durante = {
        attivo: wrap.classList.contains('fbCssFullscreen'),
        toolbarInSidebar: sidebar.contains(drawToolbar),
        toolbarEraHome: drawToolbar.parentElement === homeParent,
      };

      // Esc deve chiudere il ripiego (come farebbe il browser col fullscreen nativo).
      document.dispatchEvent(new KeyboardEvent('keydown', {key:'Escape', bubbles:true}));
      await new Promise(r => setTimeout(r, 80));

      const dopoEsc = {
        attivo: wrap.classList.contains('fbCssFullscreen'),
        toolbarInSidebar: sidebar.contains(drawToolbar),
        toolbarTornataHome: drawToolbar.parentElement === homeParent && drawToolbar.nextSibling === homeNext,
      };

      // ripristina
      wrap.requestFullscreen = orig;
      return {manca:false, durante, dopoEsc};
    });

    assert.equal(stato.manca, false, `mancano gli elementi del grafico: ${JSON.stringify(stato)}`);
    assert.equal(stato.durante.attivo, true, 'il grafico deve andare a schermo intero (ripiego CSS)');
    assert.equal(stato.durante.toolbarInSidebar, true,
      'con il ripiego la barra disegno deve stare nella colonna laterale, come nel fullscreen vero');
    assert.equal(stato.durante.toolbarEraHome, false,
      'durante il ripiego la barra non deve restare nella posizione iniziale');
    assert.equal(stato.dopoEsc.attivo, false, 'Esc deve chiudere il ripiego schermo intero');
    assert.equal(stato.dopoEsc.toolbarTornataHome, true,
      'dopo Esc la barra disegno deve tornare al suo posto');

    const gravi = errori.filter(e => !/favicon|ERR_FILE_NOT_FOUND/i.test(String(e)));
    assert.deepEqual(gravi, []);
  } finally { await browser.close(); }
});
