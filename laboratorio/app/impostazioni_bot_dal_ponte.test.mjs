// LE IMPOSTAZIONI DEL BOT IN TEMPO REALE: chi comanda fra la copia del browser e quella del ponte.
//
// RICHIESTA DEL PROPRIETARIO (1 dicembre 2026): «test e verifiche in tempo reale». Le scelte del
// bot automatico vivono in due posti — il localStorage della pagina e il file del ponte
// (/impostazioni-bot) — e una copia più vecchia dell'altra non deve sovrascriverla: se lo facesse,
// una finestra aperta per tempo rimanderebbe indietro le scelte fatte dopo, in silenzio.
//
// Qui si misura il COMPORTAMENTO della pagina: con un fetchMt5WithTimeout finto si consegna una
// copia del ponte più recente, più vecchia, assente o rotta, e si guarda che cosa finisce DAVVERO
// nel depositolocale e nei campi a schermo. Nessuna stringa del sorgente viene cercata.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = `
  const locale = fblBotUnisci(fblBotDefault(), {master: true, generale: {rischioPct: 0.9, tettoAsset: 7},
    sessioni: {londra: '10:00-18:00'}, indicatori: {motore_regole: {enabled: true, tf: 'M15'}}});
  locale.salvato_at = '2026-12-01T08:00:00.000Z';          // la copia del browser
  localStorage.setItem(FBL_BOT_IMPOSTAZIONI_CHIAVE, JSON.stringify(locale));
  fblBotCache = null;
  window.__chiamate = [];
  window.__risposta = null;
  fetchMt5WithTimeout = async (p, o) => { window.__chiamate.push({p: String(p), metodo: (o && o.method) || 'GET'});
    if (!window.__risposta) throw new Error('ponte spento');
    return window.__risposta; };
  const aspetta = async () => { for (let i = 0; i < 20; i++) { await new Promise(r => setTimeout(r, 10)); } };
`;

const dalPonte = (salvatoAt, dati) => ({ok: true, data: {ok: true, salvato_at: salvatoAt, dati}});

const localeSalvato = () => `JSON.parse(localStorage.getItem(FBL_BOT_IMPOSTAZIONI_CHIAVE) || 'null')`;

test('copia del ponte piu recente: viene adottata, scritto in locale e mostrata a schermo', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__risposta = ${JSON.stringify(dalPonte('2026-12-01T09:30:00.000Z',
        {master: false, generale: {rischioPct: 0.25, tettoAsset: 2}, sessioni: {londra: '11:00-19:00'}}))};
      fblBotCaricaDalPonte(); await aspetta();
      fblBotCache = null;
      const salvato = ${localeSalvato()};
      return {chiamate: window.__chiamate,
        rischio: salvato.generale.rischioPct, tetto: salvato.generale.tettoAsset,
        salvatoAt: salvato.salvato_at, master: salvato.master,
        aSchermo: {rischio: document.getElementById('fblBotRischioPct').value,
          tetto: document.getElementById('fblBotTettoAsset').value,
          londra: document.getElementById('fblBotSessionLondra').value,
          master: document.getElementById('fblBotMasterChk').checked},
        inMemoria: fblBotDati().generale.rischioPct};
    })()`);
    assert.deepEqual(r.chiamate.map(c => c.p), ['/impostazioni-bot'], 'la copia si chiede al ponte');
    assert.deepEqual(r.chiamate.map(c => c.metodo), ['GET'], 'in lettura: nessuna scrittura');
    assert.equal(r.rischio, 0.25, 'la copia nuova del ponte sostituisce quella vecchia del browser');
    assert.equal(r.tetto, 2);
    assert.equal(r.salvatoAt, '2026-12-01T09:30:00.000Z', 'il timbro resta quello del ponte');
    assert.equal(r.master, false);
    assert.deepEqual(r.aSchermo, {rischio: '0.25', tetto: '2', londra: '11:00-19:00', master: false},
      'i campi nelle impostazioni devono mostrare la copia adottata: ' + JSON.stringify(r.aSchermo));
    assert.equal(r.inMemoria, 0.25);
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('copia del ponte piu vecchia: quella del browser resta, non si torna indietro', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__risposta = ${JSON.stringify(dalPonte('2026-12-01T07:00:00.000Z',
        {master: false, generale: {rischioPct: 0.05, tettoAsset: 1}}))};
      const prima = ${localeSalvato()};
      fblBotCaricaDalPonte(); await aspetta();
      fblBotCache = null;
      const dopo = ${localeSalvato()};
      return {prima: prima.salvato_at, dopo: dopo.salvato_at, rischio: dopo.generale.rischioPct,
        tetto: dopo.generale.tettoAsset, master: dopo.master, inMemoria: fblBotDati().generale.rischioPct};
    })()`);
    assert.equal(r.dopo, r.prima, 'il timbro non cambia: la copia vecchia non viene scritta');
    assert.equal(r.rischio, 0.9, 'resta la scelta del browser');
    assert.equal(r.tetto, 7);
    assert.equal(r.master, true);
    assert.equal(r.inMemoria, 0.9, 'anche la copia in memoria resta quella del browser');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('primo avvio, deposito vuoto: la copia del ponte viene adottata', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      localStorage.removeItem(FBL_BOT_IMPOSTAZIONI_CHIAVE);   // browser svuotato
      window.__risposta = ${JSON.stringify(dalPonte('2026-11-20T06:00:00.000Z',
        {master: true, generale: {rischioPct: 0.75}}))};
      fblBotCaricaDalPonte(); await aspetta();
      fblBotCache = null;
      const salvato = ${localeSalvato()};
      return {rischio: salvato.generale.rischioPct, master: salvato.master,
        tetto: salvato.generale.tettoAsset, salvatoAt: salvato.salvato_at,
        aSchermo: document.getElementById('fblBotRischioPct').value};
    })()`);
    assert.equal(r.rischio, 0.75, 'con il deposito vuoto la copia del ponte è l unica che c è');
    assert.equal(r.master, true);
    assert.equal(r.tetto, 10, 'i campi che il ponte non manda restano quelli di fabbrica, non vuoti');
    assert.equal(r.salvatoAt, '2026-11-20T06:00:00.000Z');
    assert.equal(r.aSchermo, '0.75');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('ponte che non risponde o risponde male: la copia del browser resta intatta', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      const esiti = [];
      const gira = async (risposta) => {
        window.__risposta = risposta;
        fblBotCaricaDalPonte(); await aspetta();
        fblBotCache = null;
        const d = ${localeSalvato()};
        return {rischio: d.generale.rischioPct, tetto: d.generale.tettoAsset, timbro: d.salvato_at};
      };
      esiti.push(await gira({ok: false, message: 'ponte spento'}));              // ponte spento
      esiti.push(await gira({ok: true, data: {ok: false, dati: null}}));          // ponte: non ok
      esiti.push(await gira({ok: true, data: {ok: true, dati: null}}));           // dati vuoti
      esiti.push(await gira({ok: true, data: {ok: true, salvato_at: '2026-12-01T09:30:00.000Z',
        dati: {master: false, generale: {rischioPct: 0.25}}}}));                  // quello buono
      const buono = esiti[3];
      esiti.push(await gira(null));                                               // fetch che lancia
      return {esiti, buono};
    })()`);
    for (const e of r.esiti.slice(0, 3)) {
      assert.equal(e.rischio, 0.9, 'senza una copia buona non si tocca niente: ' + JSON.stringify(e));
      assert.equal(e.tetto, 7);
      assert.equal(e.timbro, '2026-12-01T08:00:00.000Z');
    }
    assert.equal(r.buono.rischio, 0.25, 'PROVA DI CONTROLLO: la copia buona invece si adotta');
    const dopoRotta = r.esiti[4];
    assert.equal(dopoRotta.rischio, r.buono.rischio,
      'un fetch che lancia non cancella ciò che c era: ' + JSON.stringify(dopoRotta));
    assert.equal(dopoRotta.timbro, r.buono.timbro, 'e non torna indietro nel tempo');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});

test('i campi che il ponte non manda tornano ai valori di fabbrica, non restano vuoti', async () => {
  const {browser, pagina, errori} = await apriApp();
  try {
    // MISURATO oggi: la copia adottata è fabbrica + ciò che manda il ponte. Un campo assente dal
    // ponte NON eredita il valore che c'era prima nel browser: torna al valore di fabbrica. Nel
    // giro normale non si vede, perché l'app manda sempre il blocco intero — ma se un domani il
    // ponte mandasse un pezzo piccolo, le scelte locali non sopravvivono. Questo banco lo fissa.
    const r = await pagina.evaluate(`(async () => { ${PREPARA}
      window.__risposta = ${JSON.stringify(dalPonte('2026-12-01T09:30:00.000Z', {generale: {rischioPct: 0.4}}))};
      fblBotCaricaDalPonte(); await aspetta();
      fblBotCache = null;
      const d = ${localeSalvato()};
      const fabbrica = fblBotDefault();
      return {rischio: d.generale.rischioPct, tetto: d.generale.tettoAsset,
        londra: d.sessioni.londra, difetto: fabbrica.generale.tettoAsset,
        londraFabbrica: fabbrica.sessioni.londra,
        indicatori: Object.keys(d.indicatori).length, fabbricaInd: Object.keys(fabbrica.indicatori).length,
        ml: !!d.ml, sessioni: Object.keys(d.sessioni).length, fabbricaSessioni: Object.keys(fabbrica.sessioni).length};
    })()`);
    assert.equal(r.rischio, 0.4, 'il campo che il ponte manda');
    assert.equal(r.tetto, r.difetto, 'il campo che il ponte non manda torna alla fabbrica');
    assert.equal(r.londra, r.londraFabbrica);
    assert.equal(r.indicatori, r.fabbricaInd, 'tutti gli indicatori restano, non si perde nessuno');
    assert.equal(r.ml, true);
    assert.equal(r.sessioni, r.fabbricaSessioni, 'le sessioni restano complete');
    assert.deepEqual(errori, []);
  } finally { await browser.close(); }
});