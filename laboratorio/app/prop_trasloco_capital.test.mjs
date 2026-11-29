// TRASLOCO PROP FIRM -> CONTO DI CAPITAL.COM (difetto segnalato il 27 novembre 2026).
// Cura applicata in app.html il 29 novembre 2026: la challenge segue il conto MT5 nuovo, e il
// tipo del conto viene dal parametro esplicito o dal tipo NOTO del conto nuovo — mai dal vecchio.
//
// PAROLE DEL PROPRIETARIO:
// «alcune volte in un conto reale, un conto demo, quando attivare quella che è la modalità prop
// firm, per sbaglio mi va ad attivarla sul conto di capital.com. le impostazioni degli indicatori,
// le impostazioni del grafico cambiano tutte quante [...] aperture automatiche non partono».
// Al Question del 27 novembre ha precisato: succede SIA in reale sia in demo; il gesto è
// «🛡️ MODALITÀ PROP FIRM» → «🔴 Live», poi «quando cambio conto e quando attivo la modalità
// prop firm demo su un conto demo e quando attivo la modalità reale (quando esce fuori il popup
// che mi dice se attivare la modalità propfirm su questo conto reale/demo)». Dopo vede
// «aperture automatiche non partono, indicatori spariti o azzerati, conto simulato attenzione».
//
// PERCORSO MISURATO (prop_trasloco_capital.misura.mjs, 27 novembre 2026):
//  - attivazione Live con MT5 collegato: modo live_propfirm, tipoConto demo/reale corretto,
//    indicatori conservati, guardia delle aperture = true (con interruttore acceso);
//  - subito dopo `mt5AttivaConto(nuovoLogin, nuovoServer, reale, tradeMode)` — la stessa funzione
//    che gira quando si cambia conto dal menu MT5 — la riga ~6344 di app.html azzerava
//    `mt5AccountInfo` perché il login è cambiato. Misurato:
//      tipoConto 'reale' -> null, guardia true -> false, motivo 'tipo di conto sconosciuto',
//      fonte capitale '🛡️ Capitale della Challenge Prop Firm (simulato) · ⚠️ i dati del conto
//      MT5 non arrivano (in attesa…)', idContoProp da mt5:VECCHIO a mt5:NUOVO (challenge
//      traslocata sul conto nuovo senza chiedere).
// È esattamente il quadro descritto: le aperture si fermano e il conto appare come simulato.
//
// Cosa NON si asserta qui: una stringa nel sorgente. Si asserta il valore restituito da
// fblTipoConto() e da fblPuoAprireSulConto() con gli interruttori accesi, cioè il comportamento.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const PREPARA = (login, server, reale, interruttoreReale=true) => `(function(){
  const k=Object.keys(INDICATOR_DEFS).includes('vp_daily')?'vp_daily':Object.keys(INDICATOR_DEFS)[0];
  activeIndicators=[{id:1,key:k,params:INDICATOR_DEFS[k].defaultParams(),hidden:false,calc:{ref:null,builtTo:-1}}];
  indicatorsByMode=normalizeIndicatorsByMode({},activeIndicators);
  fblMotoreSalvaConfig({'pullback@reale':${interruttoreReale===false?'false':'true'}});   // interruttore REALE: di default acceso, la guardia non e' il motivo
  liveModeActive=true; liveReplayActive=false;
  mt5Connected=true; mt5ActiveSymbol='XAUUSD';
  mt5AccountInfo={login:'${login}',server:'${server}',balance:10000,equity:10000,currency:'EUR',reale:${reale}};
  mt5AccountHistory={closed:[],deposits:10000,withdrawals:0,stato:'ok'};
  mt5ContoAttivo={login:'${login}',server:'${server}',reale:${reale},tradeMode:'${reale?'real':'demo'}'};
  capitalSessionTokens=null;
  pfRealMt5Login=null; pfPendingDecisionLogin=null;
  isPropFirmMode=false;
  return true;
})()`;

const ATTIVA = `(async function(){
  document.getElementById('propFirmToggleBtn').click();     // 🛡️ MODALITÀ PROP FIRM
  document.getElementById('propFirmChoiceLiveBtn').click(); // 🔴 Live
  await new Promise(r=>setTimeout(r,1500));
  return {modo:currentMode(), propFirmAccesa:isPropFirmMode};
})()`;

const CAMBIA = (login, server, reale) => `(function(){
  mt5AttivaConto('${login}','${server}',${reale},'${reale?'real':'demo'}');
  mt5Connected=true;
  return true;
})()`;

// Le strade di sincronizzazione fra finestre/dispositivi passano il login e il server, ma NON il
// tipo: e' il caso in cui mt5AttivaConto deve andare a leggere il tipo NOTO del conto nuovo.
const CAMBIA_SENZA_REALE = (login, server) => `(function(){
  mt5AttivaConto('${login}','${server}');
  mt5Connected=true;
  return true;
})()`;

const IMPOSTA_TIPO_NOTO = (login, server, reale) => `(function(){
  mt5ContoRealePerChiave['${login}@${server}']=${reale};
  return true;
})()`;

// Errore del ponte: il tipo puo' essere noto e il saldo ancora in arrivo, ma la riga del
// capitale NON deve dire «saldo in arrivo» in verde.
const LEGGI_ERRORE = `(function(){
  mt5AccountInfoErrore='connesso ma nessuna risposta da /account';
  let fonte=''; try{ mostraFonteCapitale(); fonte=(document.getElementById('mCapitalFonte')||{}).textContent||''; }catch(e){}
  return {
    fonte, tipoConto:fblTipoConto(),
    typeFromSwitch:!!(mt5AccountInfo&&mt5AccountInfo.typeFromSwitch),
    errore:mt5AccountInfoErrore
  };
})()`;

const LEGGI = (demo) => `(function(){
  let fonte=''; try{ mostraFonteCapitale(); fonte=(document.getElementById('mCapitalFonte')||{}).textContent||''; }catch(e){}
  return {
    modo:currentMode(), propFirmAccesa:isPropFirmMode,
    tipoConto:fblTipoConto(),
    idContoProp:fblPropContoId(),
    guardiaApri:fblPuoAprireSulConto(${demo?'{autoOpenDemo:true}':'{}'},'pullback'),
    motivo:fblMotivoContoNo('pullback'),
    interruttoreConfig:fblMotoreConfig()['pullback@reale'],
    indicatori:Array.isArray(activeIndicators)?activeIndicators.map(x=>x&&x.key).join(','):'',
    loginInfo:mt5AccountInfo&&String(mt5AccountInfo.login),
    loginAttivo:mt5ContoAttivo&&String(mt5ContoAttivo.login),
    fonteCapitale:fonte
  };
})()`;

async function scenarioCambio({login='22222222', server='Real-Server', reale=true,
  nuovoLogin=(reale?'33333333':'44444444'), nuovoServer=(reale?'Altro-Real':'Altro-Demo'),
  passaReale=true, tipoNotoNuovo=null, interruttoreReale=true, leggiDemo=null, leggiErrore=false}={}){
  const {browser, pagina, errori} = await apriApp();
  try{
    await pagina.evaluate(PREPARA(login, server, reale, interruttoreReale));
    const attivazione = await pagina.evaluate(ATTIVA);
    const prima = await pagina.evaluate(LEGGI(!reale));
    if(tipoNotoNuovo===true||tipoNotoNuovo===false){
      await pagina.evaluate(IMPOSTA_TIPO_NOTO(nuovoLogin, nuovoServer, tipoNotoNuovo));
    }
    if(passaReale) await pagina.evaluate(CAMBIA(nuovoLogin, nuovoServer, reale));
    else await pagina.evaluate(CAMBIA_SENZA_REALE(nuovoLogin, nuovoServer));
    const dopo = await pagina.evaluate(LEGGI(leggiDemo===null?!reale:leggiDemo));
    const dopoErrore = leggiErrore ? await pagina.evaluate(LEGGI_ERRORE) : null;
    return {attivazione, prima, dopo, dopoErrore, errori:errori.filter(e=>!/WebSocket|fetch|network|ERR_/i.test(e))};
  } finally { await browser.close(); }
}

async function scenario(login, server, reale){
  return scenarioCambio({login, server, reale});
}

test('PROVA DI CONTROLLO: prima del cambio conto la Prop Firm e` accesa e le aperture sono permesse', async () => {
  const {attivazione, prima, errori} = await scenario('22222222', 'Real-Server', true);
  assert.deepEqual(errori, [], 'la pagina non deve avere errori JS: ' + JSON.stringify(errori));
  assert.equal(attivazione.modo, 'live_propfirm', 'sessione raggiunta: ' + attivazione.modo);
  assert.equal(attivazione.propFirmAccesa, true, 'la Prop Firm si accende');
  assert.equal(prima.tipoConto, 'reale', 'prima del cambio il conto e` riconosciuto come reale');
  assert.equal(prima.interruttoreConfig, true, 'l’interruttore REALE e` acceso: la guardia puo` solo passare');
  assert.equal(prima.guardiaApri, true, 'prima del cambio l’apertura automatica e` permessa: ' + prima.motivo);
  assert.notEqual(prima.indicatori, '', 'gli indicatori ci sono prima del cambio');
});

test('CAMBIO CONTO DA REALE: tipo di conto e guardia delle aperture devono restare corretti', async () => {
  const {prima, dopo, errori} = await scenario('22222222', 'Real-Server', true);
  assert.deepEqual(errori, [], 'la pagina non deve avere errori JS: ' + JSON.stringify(errori));
  assert.equal(prima.guardiaApri, true, 'controllo: prima del cambio si apriva');
  assert.equal(dopo.loginAttivo, '33333333', 'il cambio conto e` avvenuto davvero');
  // QUI IL DIFETTO MISURATO: mt5AttivaConto azzera mt5AccountInfo e fblTipoConto torna null.
  assert.equal(dopo.tipoConto, 'reale',
    'dopo il cambio conto il tipo deve essere ancora reale (conto MT5 ' + dopo.loginAttivo
    + '), oggi ' + String(dopo.tipoConto) + ' — motivo: ' + dopo.motivo);
  assert.equal(dopo.guardiaApri, true,
    'con l’interruttore REALE acceso e MT5 collegato l’apertura deve restare permessa dopo il cambio; '
    + 'oggi ' + dopo.guardiaApri + ' — motivo: ' + dopo.motivo);
});

test('CAMBIO CONTO DA DEMO: tipo di conto e guardia delle aperture devono restare corretti', async () => {
  const {prima, dopo, errori} = await scenario('11111111', 'Demo-Server', false);
  assert.deepEqual(errori, [], 'la pagina non deve avere errori JS: ' + JSON.stringify(errori));
  assert.equal(prima.guardiaApri, true, 'controllo: prima del cambio si apriva in demo');
  assert.equal(dopo.loginAttivo, '44444444', 'il cambio conto e` avvenuto davvero');
  assert.equal(dopo.tipoConto, 'demo',
    'dopo il cambio conto il tipo deve essere ancora demo, oggi ' + String(dopo.tipoConto)
    + ' — motivo: ' + dopo.motivo);
  assert.equal(dopo.guardiaApri, true,
    'in demo con MT5 collegato l’apertura deve restare permessa dopo il cambio; oggi '
    + dopo.guardiaApri + ' — motivo: ' + dopo.motivo);
});

test('DOPO IL CAMBIO la challenge segue il conto nuovo e la riga del capitale resta veritiera', async () => {
  const {prima, dopo} = await scenario('22222222', 'Real-Server', true);
  assert.equal(prima.idContoProp, 'mt5:22222222@Real-Server', 'prima la challenge e` sul conto MT5');
  // Decisione del proprietario (29 novembre 2026): la challenge SEGUE il conto nuovo.
  // Non e' un trasloco da bloccare: e' il comportamento atteso di fblPropContoId().
  assert.equal(dopo.idContoProp, 'mt5:33333333@Altro-Real',
    'dopo il cambio la challenge deve seguire il conto MT5 nuovo: ' + dopo.idContoProp);
  assert.equal(dopo.fonteCapitale.includes('non arrivano'), false,
    'il riquadro non deve dire che i dati MT5 non arrivano mentre MT5 e` collegato: ' + dopo.fonteCapitale);
});

test('CAMBIO SENZA `reale` e senza tipo noto: il tipo VECCHIO non si eredita e la guardia resta chiusa', async () => {
  // La sincronizzazione fra finestre/dispositivi chiama mt5AttivaConto(login, server) senza tipo.
  // Se manca anche il tipo noto del conto nuovo, l'app non puo` sapere se e` reale o demo:
  // deve bloccare le aperture fino all'arrivo di /account, non ereditare il vecchio reale.
  const {prima, dopo, errori} = await scenarioCambio({passaReale:false});
  assert.deepEqual(errori, [], 'la pagina non deve avere errori JS: ' + JSON.stringify(errori));
  assert.equal(prima.tipoConto, 'reale', 'controllo: prima del cambio il conto era noto come reale');
  assert.equal(dopo.loginAttivo, '33333333', 'il cambio conto e` avvenuto davvero');
  assert.equal(dopo.tipoConto, null,
    'senza reale e senza tipo noto del conto nuovo il tipo resta sconosciuto, non si eredita '
    + 'quello del conto vecchio: ' + String(dopo.tipoConto));
  assert.equal(dopo.guardiaApri, false,
    'con il tipo sconosciuto le aperture automatiche vanno bloccate: ' + dopo.motivo);
});

test('CAMBIO SENZA `reale` ma con tipo noto del nuovo: vince il tipo del conto nuovo', async () => {
  // Vecchio conto REALE, nuovo conto noto come DEMO: se il codice eredita il vecchio, qui si
  // vedrebbe 'reale'. Il tipo noto del conto nuovo deve prevalere.
  const {prima, dopo, errori} = await scenarioCambio({passaReale:false, tipoNotoNuovo:false, leggiDemo:true});
  assert.deepEqual(errori, [], 'la pagina non deve avere errori JS: ' + JSON.stringify(errori));
  assert.equal(prima.tipoConto, 'reale', 'controllo: prima del cambio il conto era reale');
  assert.equal(dopo.loginAttivo, '33333333', 'il cambio conto e` avvenuto davvero');
  assert.equal(dopo.tipoConto, 'demo',
    'senza reale vale il tipo noto del conto nuovo (demo), non quello del vecchio (reale): '
    + String(dopo.tipoConto));
  assert.equal(dopo.guardiaApri, true,
    'il conto nuovo e` demo e le aperture demo sono permesse: ' + dopo.motivo);
});

test('ERRORE DEL PONTE con tipo conservato: avviso esplicito, niente «saldo in arrivo»', async () => {
  // Misurato: con typeFromSwitch e tipo noto, un errore di /account lasciava la riga verde
  // «Conto MT5 reale riconosciuto · saldo in arrivo». L'errore non e` saldo in arrivo.
  const {dopoErrore, errori} = await scenarioCambio({leggiErrore:true});
  assert.deepEqual(errori, [], 'la pagina non deve avere errori JS: ' + JSON.stringify(errori));
  assert.equal(dopoErrore.tipoConto, 'reale', 'il tipo del conto e` noto anche senza saldo');
  assert.equal(dopoErrore.typeFromSwitch, true, 'il saldo e` ancora in attesa da /account');
  assert.equal(dopoErrore.fonte.includes('saldo in arrivo'), false,
    'con un errore del ponte non si deve dire «saldo in arrivo»: ' + dopoErrore.fonte);
  assert.equal(dopoErrore.fonte.includes('⚠️ i dati del conto MT5 non arrivano'), true,
    'l avviso esplicito deve comparire: ' + dopoErrore.fonte);
  assert.equal(dopoErrore.fonte.includes('connesso ma nessuna risposta da /account'), true,
    'l avviso deve dire qual e` l errore: ' + dopoErrore.fonte);
});

test('CONTROLLO NEGATIVO: conto reale con `pullback@reale:false` non apre nemmeno con il tipo conservato', async () => {
  // La conservazione del tipo NON e' un permesso di apertura: l'interruttore REALE resta sovrano.
  const {prima, dopo, errori} = await scenarioCambio({interruttoreReale:false});
  assert.deepEqual(errori, [], 'la pagina non deve avere errori JS: ' + JSON.stringify(errori));
  assert.equal(prima.interruttoreConfig, false, 'controllo: interruttore REALE spento prima del cambio');
  assert.equal(prima.guardiaApri, false, 'controllo: prima del cambio non si apriva');
  assert.equal(dopo.tipoConto, 'reale', 'dopo il cambio il tipo e` conservato');
  assert.equal(dopo.interruttoreConfig, false, 'l interruttore REALE resta spento dopo il cambio');
  assert.equal(dopo.guardiaApri, false,
    'con l interruttore REALE spento l apertura resta bloccata anche con il tipo noto: ' + dopo.motivo);
  assert.equal(dopo.motivo, 'interruttore REALE spento',
    'il motivo del blocco deve essere l interruttore, non il tipo: ' + dopo.motivo);
});
