// LE LINEE DI UN DISEGNO NUOVO NON DEVONO NASCERE A OPACITA' 0.
//
// PAROLE DEL PROPRIETARIO (9 dicembre 2026): creando un disegno nuovo, le LINEE (strumento linea,
// contorno del rettangolo, linee del ritracciamento di Fibonacci) nascono con opacita' 0%, quindi
// invisibili senza motivo; il RETTANGOLO deve restare com'e' oggi solo per il riempimento, mentre
// i contorni devono nascere al 100%.
//
// LA CAUSA MISURATA (due concause, entrambe necessarie):
//  1) il valore 0 viene da una sessione gia' avvelenata. Selezionando un disegno, `syncDrawStyleUI`
//     copia l'opacita' del disegno dentro #drawOpacity, e `collectLightSessionState` la fotografa
//     nell'autosalvataggio: al ricaricamento il campo vale 0 e ogni disegno nuovo nasce invisibile.
//  2) con il campo VUOTO, `Number('')` fa 0 (e `Number.isFinite(0)` e' vero), quindi il fallback
//     `1` di `styleFromUI` non scattava mai.
//
// Il riempimento del rettangolo resta al 12% come oggi: si corregge solo il tratto/bordo.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const disegnoDi = (opacity) => ({type:'trend',color:'#ff5c5c',lineWidth:2,dashed:false,dotted:false,
  opacity:opacity,fillColor:'#ff5c5c',fillOpacity:.12});

test('campo opacità vuoto: la linea nasce al 100%, il riempimento del rettangolo resta al 12%', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      deselectDrawing();
      $('drawOpacity').value = '';        // campo senza valore (non e' uno zero)
      $('drawFillOpacity').value = '';    // idem per il riempimento
      const linea = styleFromUI('trend');
      const rett = styleFromUI('rectangle');
      const fib = styleFromUI('fib');
      return {lineaOpacita:linea.opacity, rettOpacita:rett.opacity,
        rettRiempimento:rett.fillOpacity, fibOpacita:fib.opacity};
    });
    assert.equal(r.lineaOpacita, 1, 'la linea deve nascere al 100%: ' + JSON.stringify(r));
    assert.equal(r.rettOpacita, 1, 'il contorno del rettangolo deve nascere al 100%: ' + JSON.stringify(r));
    assert.equal(r.fibOpacita, 1, 'le linee di Fibonacci devono nascere al 100%: ' + JSON.stringify(r));
    assert.equal(r.rettRiempimento, 0.12, 'il riempimento del rettangolo resta al 12%: ' + JSON.stringify(r));
    assert.equal(errori.length, 0, 'errori console: ' + errori.join(' | '));
  } finally { await browser.close(); }
});

test('la copia dello stile di un disegno selezionato NON finisce nella sessione salvata', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate((mk) => {
      const d0 = eval('(' + mk + ')');
      deselectDrawing();
      // L'utente ha scelto 60%: e' il suo default.
      $('drawOpacity').value = '60';
      // Seleziona un disegno che vale 35%: la toolbar mostra 35 (modifica live legittima).
      syncDrawStyleUI(d0(0.35));
      const durante = $('drawOpacity').value;
      // Autosalvataggio mentre il disegno e' ancora selezionato.
      const stato = collectLightSessionState();
      const salvata = stato.fields.drawOpacity;
      // Il disegno nuovo creato ADESSO deve usare il 60% dell'utente, non il 35% del disegno.
      const nuova = styleFromUI('trend').opacity;
      deselectDrawing();
      return {durante:durante, salvata:salvata, nuova:nuova, dopoDesel:$('drawOpacity').value};
    }, disegnoDi.toString());
    assert.equal(r.durante, '35', 'la toolbar mostra il disegno selezionato (live edit): ' + JSON.stringify(r));
    assert.equal(r.salvata, '60', 'la sessione salvata non deve fotografare lo stile del disegno selezionato: ' + JSON.stringify(r));
    assert.equal(r.nuova, 0.6, 'il disegno nuovo nasce con il valore dell\'utente: ' + JSON.stringify(r));
    assert.equal(r.dopoDesel, '60', 'deselezionando la toolbar torna al valore dell\'utente: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});

test('PROVA DI CONTROLLO: la sessione avvelenata (opacità 0 salvata) veniva usata per i disegni nuovi', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(() => {
      // Riproduce la fotografia trovata sul campo: nella sessione salvata drawOpacity vale '0'.
      applyLightSessionState({version:SESSION_VERSION, savedAt:Date.now(), fields:{drawOpacity:'0'}});
      return {toolbar:$('drawOpacity').value, nuova:styleFromUI('trend').opacity};
    });
    // Qui il valore 0 e' un valore VERO scritto dall'utente: si rispetta (non si forza 1 a tappeto).
    // La cura sta a monte: quel valore non deve poter entrare in sessione dalla selezione.
    assert.equal(r.toolbar, '0', 'un valore 0 scelto davvero resta 0: ' + JSON.stringify(r));
    assert.equal(r.nuova, 0, 'un 0 legittimo si rispetta: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});
