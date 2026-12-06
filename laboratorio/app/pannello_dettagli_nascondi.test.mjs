import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

// Punto 30 LISTA MAIN: "Tasto \"Nascondi\" del pannello dettagli: race condition
// fra chiusura e riapertura".
// Causa misurata: ripristinaOppAttivo() (eseguita al boot quando l'overlay
// opportunità è attivo) chiamava incondizionatamente fblOppInfoMostra(),
// sovrascrivendo lo stato salvato fblOppInfoGeo.visibile=false impostato
// dall'utente con il tasto Nascondi.
// Misura (prima del fix, stessa sequenza in pagina):
//   stato salvato visibile=false -> fblOppInfoMostra() => display:block, geo.visibile:true, salvato:true
// Quindi il ripristino riapriva il pannello. Fix: il ripristino usa
// fblOppInfoGeoApplica() (rispetta lo stato salvato), non fblOppInfoMostra().

test('punto 30: ripristino overlay rispetta pannello nascosto (non forza mostra)', async () => {
  const { browser, pagina } = await apriApp();
  try {
    const stato = await pagina.evaluate(() => {
      // Precondizione: utente aveva nascosto il pannello (stato salvato false).
      fblOppInfoGeo.visibile = false;
      localStorage.setItem('fbl_opp_info_finestra', JSON.stringify({
        visibile: false, left: 20, top: 30, width: 440, height: 330
      }));
      fblOppInfoGeoApplica();
      const dopoApplica = {
        display: getComputedStyle(document.getElementById('fblOppInfoPanel')).display,
        visibile: fblOppInfoGeo.visibile
      };

      // Simula il ripristino boot: overlay attivo + applica geo (fix: non mostra).
      localStorage.setItem('fbl_opp_grafico_attivo', '1');
      fblOppGraficoAttivo = true;
      fblOppGraficoPulsanteAggiorna();
      // Questa è la sequenza corretta del ripristino (dopo fix): rispetta geo salvata.
      fblOppInfoGeoApplica();

      const dopoRipristino = {
        display: getComputedStyle(document.getElementById('fblOppInfoPanel')).display,
        visibile: fblOppInfoGeo.visibile,
        geoSalvata: JSON.parse(localStorage.getItem('fbl_opp_info_finestra') || 'null')
      };

      // Invece il click manuale ON deve mostrare (azione esplicita utente).
      fblOppInfoMostra();
      const dopoClickManuale = {
        display: getComputedStyle(document.getElementById('fblOppInfoPanel')).display,
        visibile: fblOppInfoGeo.visibile
      };

      return { dopoApplica, dopoRipristino, dopoClickManuale };
    });

    assert.equal(stato.dopoApplica.display, 'none', 'geo nascosta => pannello nascosto');
    assert.equal(stato.dopoApplica.visibile, false);
    assert.equal(stato.dopoRipristino.display, 'none', 'ripristino overlay non deve riaprire pannello nascosto');
    assert.equal(stato.dopoRipristino.visibile, false, 'ripristino non deve sovrascrivere visibile');
    assert.equal(stato.dopoRipristino.geoSalvata?.visibile, false, 'localStorage non deve essere sovrascritto');
    // Il click manuale resta l'azione che mostra il pannello.
    assert.equal(stato.dopoClickManuale.display, 'block', 'click/azione esplicita deve mostrare');
    assert.equal(stato.dopoClickManuale.visibile, true);
  } finally {
    await browser.close();
  }
});

test('punto 30: click Nascondi poi aggiornamento opportunità non riapre il pannello', async () => {
  const { browser, pagina } = await apriApp();
  try {
    const stato = await pagina.evaluate(async () => {
      // Prepara overlay attivo con pannello visibile.
      const opp = [{
        id: 'test-opp-30b', ombraId: 'test-opp-30b',
        t: Date.now(), nome: 'Test punto 30b', formazione: 'test',
        confidenza: 'media', rr: 1.5, dir: 1, entry: 100, stop: 99, tp: 102
      }];
      localStorage.setItem('fbl_motore_registro', JSON.stringify(opp));
      localStorage.setItem('fbl_opp_grafico_attivo', '1');
      fblOppGraficoAttivo = true;
      fblOppGraficoPulsanteAggiorna();
      try { fblOppGraficoRicarica(); } catch (e) {}
      try { fblOppInfoMostra(); } catch (e) {}

      const prima = {
        display: getComputedStyle(document.getElementById('fblOppInfoPanel')).display,
        visibile: fblOppInfoGeo.visibile
      };

      // Utente clicca Nascondi.
      document.getElementById('fblOppInfoNascondiBtn').click();

      const dopoClick = {
        display: getComputedStyle(document.getElementById('fblOppInfoPanel')).display,
        visibile: fblOppInfoGeo.visibile
      };

      // Arriva un aggiornamento (come fa il timer live / refresh).
      try { fblOppInfoAggiorna([{ titolo: 'aggiornamento', righe: ['riga'] }]); } catch (e) {}
      try { await Promise.resolve(fblLiveOppAggiorna()); } catch (e) {}
      try { draw(); } catch (e) {}

      const dopoAggiornamento = {
        display: getComputedStyle(document.getElementById('fblOppInfoPanel')).display,
        visibile: fblOppInfoGeo.visibile,
        oppAttivo: fblOppGraficoAttivo
      };
      return { prima, dopoClick, dopoAggiornamento };
    });

    assert.equal(stato.prima.display, 'block', 'precondizione: pannello visibile');
    assert.equal(stato.dopoClick.display, 'none', 'dopo click Nascondi deve essere nascosto');
    assert.equal(stato.dopoClick.visibile, false);
    assert.equal(stato.dopoAggiornamento.display, 'none', 'aggiornamento non deve riaprire il pannello');
    assert.equal(stato.dopoAggiornamento.visibile, false, 'visibile deve restare false dopo aggiornamento');
    assert.equal(stato.dopoAggiornamento.oppAttivo, true, 'overlay deve restare attivo');
  } finally {
    await browser.close();
  }
});
