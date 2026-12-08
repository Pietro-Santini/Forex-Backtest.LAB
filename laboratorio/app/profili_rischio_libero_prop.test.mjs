// P0-3: PROFILI DI RISCHIO LIBERO e PROP, separati e cablati.
//
// Regole del proprietario (8 dicembre 2026, parole sue): prop firm FTMO e Upcomers two step
// standard, NO SWING, rischio per operazione 0,5%-1% in base all'analisi; conto libero rischio
// 1%, massimo posizioni deciso dal sistema, tutti gli strumenti, H24.
//
// MISURA PRIMA (8 dicembre 2026): in app.html il rischio per operazione era UN SOLO campo
// (`rischioPct`, default 0,5) valido in ogni regime; non esisteva nessun profilo, e il conto
// Swing si poteva scegliere anche con una challenge attiva.
//
// I test sono comportamentali: chiedono all'app di calcolare il rischio APPLICATO e di provare
// a scegliere il conto Swing, e guardano il verdetto. Nessuno legge il sorgente.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

async function nellApp(sorgente){
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(sorgente);
    assert.deepEqual(errori, [], 'la pagina non deve avere errori JS');
    return r;
  } finally { await browser.close(); }
}

test('i due profili esistono coi numeri decisi dal proprietario', async () => {
  const r = await nellApp(`(function(){
    const P = window.FBL_PROFILI_RISCHIO;
    if(!P) return {mancante:true};
    return {libero:P.libero, prop:P.prop};
  })()`);
  assert.ok(!r.mancante, 'FBL_PROFILI_RISCHIO deve esistere ed essere raggiungibile');
  assert.equal(r.libero.rischioMinPct, 1, 'conto libero: rischio 1%');
  assert.equal(r.libero.rischioMaxPct, 1, 'conto libero: rischio 1%');
  assert.equal(r.libero.maxPosizioniAperte, null, 'nessun tetto imposto: lo decide il sistema');
  assert.equal(r.libero.swingAmmesso, true, 'sul libero nessuna challenge vieta lo Swing');
  assert.equal(r.prop.rischioMinPct, 0.5, 'prop: minimo 0,5%');
  assert.equal(r.prop.rischioMaxPct, 1, 'prop: massimo 1%');
  assert.equal(r.prop.swingAmmesso, false, 'prop two step standard: NO SWING');
});

test('il rischio chiesto oltre il limite viene riportato nel limite, col motivo', async () => {
  // E' LA PROVA CHE CONTA: non che il profilo esista, ma che il numero cambi. Un rischio
  // applicato uguale a quello chiesto vorrebbe dire che il profilo non sta lavorando.
  const r = await nellApp(`(function(){
    return {
      propAlto:   window.fblRischioApplicatoPct(2.0,  'prop'),
      propBasso:  window.fblRischioApplicatoPct(0.2,  'prop'),
      propDentro: window.fblRischioApplicatoPct(0.75, 'prop'),
      liberoBasso:window.fblRischioApplicatoPct(0.5,  'libero'),
      liberoAlto: window.fblRischioApplicatoPct(3.0,  'libero')
    };
  })()`);
  assert.equal(r.propAlto.pct, 1, 'prop: il 2% chiesto diventa 1% applicato');
  assert.equal(r.propAlto.chiesto, 2, 'ma il numero chiesto resta leggibile');
  assert.equal(r.propAlto.limitato, true);
  assert.ok(r.propAlto.motivo.length > 0, 'un limite senza motivo non si puo\' spiegare');
  assert.equal(r.propBasso.pct, 0.5, 'prop: sotto 0,5% si risale a 0,5%');
  assert.equal(r.propBasso.limitato, true);
  assert.equal(r.propDentro.pct, 0.75, 'fra 0,5% e 1% il valore chiesto passa intero');
  assert.equal(r.propDentro.limitato, false, 'e non viene dichiarato limitato');
  assert.equal(r.liberoBasso.pct, 1, 'libero: il rischio e\' 1%, anche se se ne chiede meno');
  assert.equal(r.liberoAlto.pct, 1, 'libero: e anche se se ne chiede piu\'');
});

test('un rischio vuoto o assurdo cade sul valore di fabbrica del profilo', async () => {
  const r = await nellApp(`(function(){
    return {
      vuoto:   window.fblRischioApplicatoPct(null,'prop').pct,
      zero:    window.fblRischioApplicatoPct(0,'prop').pct,
      negativo:window.fblRischioApplicatoPct(-5,'prop').pct,
      testo:   window.fblRischioApplicatoPct('tanto','libero').pct
    };
  })()`);
  assert.equal(r.vuoto, 0.5);
  assert.equal(r.zero, 0.5);
  assert.equal(r.negativo, 0.5);
  assert.equal(r.testo, 1);
});

test('con la modalita challenge il profilo attivo diventa PROP', async () => {
  // CABLATO, non dichiarato: il profilo si ricava dalla modalita del pannello bot, cosi' il
  // regime non e' una terza impostazione che puo' discordare dalle altre due.
  const r = await nellApp(`(function(){
    // fblBotContoDati() NORMALIZZA e restituisce un oggetto nuovo a ogni chiamata: la
    // modalita si scrive subito prima di ogni lettura, non su una copia tenuta da parte.
    const modo = (m)=>{ window.fblBotContoDati().modalita = m; };
    const prima = window.fblProfiloRischioChiave();
    modo('challenge');
    const dopo = window.fblProfiloRischioChiave();
    modo('challenge');
    const applicato = window.fblRischioApplicatoPct(2.0).pct;
    modo('libero');
    const tornato = window.fblProfiloRischioChiave();
    return {prima, dopo, applicato, tornato};
  })()`);
  assert.equal(r.prima, 'libero', 'di fabbrica il conto e\' libero');
  assert.equal(r.dopo, 'prop', 'in challenge il profilo e\' prop');
  assert.equal(r.applicato, 1, 'e il 2% chiesto viene riportato a 1% senza passare il profilo a mano');
  assert.equal(r.tornato, 'libero', 'tolta la challenge si torna al conto libero');
});

test('sul profilo PROP il conto Swing viene rifiutato', async () => {
  // NO SWING e' una regola del proprietario. La prova e' doppia: il rifiuto quando si prova a
  // scegliere, e la lettura che non restituisce 'swing' nemmeno se il valore e' gia' in memoria.
  const r = await nellApp(`(function(){
    const modo = (m)=>{ window.fblBotContoDati().modalita = m; };
    modo('libero');
    const sulLibero = window.fblPropTipoContoImposta('swing');
    modo('libero');
    const letturaLibero = window.fblPropTipoConto();
    modo('challenge');                              // challenge attiva: profilo PROP
    const letturaProp = window.fblPropTipoConto();  // lo 'swing' in memoria non deve passare
    modo('challenge');
    const suProp = window.fblPropTipoContoImposta('swing');
    modo('challenge');
    const standardSuProp = window.fblPropTipoContoImposta('standard');
    modo('libero');
    return {sulLibero, letturaLibero, letturaProp, suProp, standardSuProp};
  })()`);
  assert.equal(r.sulLibero, true, 'sul conto libero lo Swing si puo\' scegliere');
  assert.equal(r.letturaLibero, 'swing', 'e viene letto come scelto');
  assert.equal(r.letturaProp, 'standard', 'in challenge lo swing in memoria viene letto standard');
  assert.equal(r.suProp, false, 'e scegliere Swing in challenge viene rifiutato');
  assert.equal(r.standardSuProp, true, 'lo Standard invece si sceglie normalmente');
});

test('il profilo viaggia dentro le regole prop attive', async () => {
  const r = await nellApp(`(function(){
    const modo = (m)=>{ window.fblBotContoDati().modalita = m; };
    modo('challenge');
    const a = window.fblPropRegoleAttive();
    modo('libero');
    const b = window.fblPropRegoleAttive();
    return {prop:{p:a.profiloRischio,min:a.rischioMinPct,max:a.rischioMaxPct,swing:a.swingAmmesso},
            libero:{p:b.profiloRischio,min:b.rischioMinPct,max:b.rischioMaxPct,swing:b.swingAmmesso}};
  })()`);
  assert.equal(r.prop.p, 'prop');
  assert.equal(r.prop.min, 0.5);
  assert.equal(r.prop.max, 1);
  assert.equal(r.prop.swing, false);
  assert.equal(r.libero.p, 'libero');
  assert.equal(r.libero.min, 1);
  assert.equal(r.libero.swing, true);
});
