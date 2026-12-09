// IL GIRO DEL PAREGGIO NON DEVE TOCCARE LE POSIZIONI DELL'UTENTE.
//
// PAROLE DEL PROPRIETARIO (9 dicembre 2026): «quando apre posizioni manualmente, l'analista e il
// bot non devono influire sulle sue operazioni aperte manualmente: devono gestire solo le LORO
// operazioni, e lo spostamento di TP, SL, stop-profit, BE eccetera non deve toccare niente su una
// posizione manuale».
//
// LA CAUSA MISURATA: `fblPareggioChiusuraGiro` gira a ogni polling MT5 (circa ogni 2 secondi) e
// scorre TUTTE le posizioni di `positions` con il solo filtro `if(!pos)continue;`. La decisione
// (`fblPareggioChiusuraDecide`) scatta quando lo stop attuale e' matematicamente uguale al
// pareggio esatto, qualunque sia la causa: quindi una posizione aperta A MANO dall'utente, con lo
// stop messo da lui a pareggio, veniva presa in gestione e spostata sul conto MT5.
//
// LA CURA: il giro salta ogni posizione che non appartiene a un modulo automatico
// (origin 'MOTORE_AUTO', demoGestione true, tgGruppo). Gli altri moduli (motore, demo/sala, BOS)
// hanno gia' i loro filtri e continuano a funzionare: i test di controllo qui sotto lo dimostrano,
// cosi' la cura non diventa «non sposto piu' niente a nessuno».
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

// Impalcatura: rende DETERMINISTICA la «finestra calda» (chiusura imminente) senza dipendere
// dall'orologio e dagli orari veri del broker, e registra ogni stop che proverebbe a scrivere
// sul conto. Le funzioni sono dichiarazioni globali: sostituirle equivale a quello che fa il
// resto dell'app quando le chiama.
const impalcatura = () => {
  window.__spostamenti = [];
  window.fblMargineChiusuraAttivo = () => true;
  window.fblFinestraChiusura = () => ({calda:true, fase:'chiusura', chiudeAt:null, apreAt:null});
  window.fblMargineChiusuraPrezzo = () => 0.5;
  window.fblPareggioSpostato = (pos) => Number(pos.entry);
  window.fblPareggioPerStop = (pos) => ({prezzo:Number(pos.entry)+0.5, esatto:Number(pos.entry),
    margine:0.5, fase:'chiusura', motivo:'chiusura'});
  window.fblPrezzoVeroPosizione = () => 200;   // prezzo lontano: lo stop non chiuderebbe subito
  window.fblStopTroppoVicino = () => ({vicino:false, distanza:null, forbice:null});
  window.fblMt5SpostaStop = async (pos, prezzo) => {
    window.__spostamenti.push({ticket:pos.mt5Ticket, prezzo:prezzo});
    return true;
  };
};

const posizione = (extra) => Object.assign({
  id:'p1', asset:'XAUUSD', side:'BUY', entry:100, sl:100, tp:110, mt5Ticket:555,
}, extra || {});

test('una posizione aperta a mano con lo stop a pareggio NON viene spostata dal giro', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const r = await pagina.evaluate(async ([mkImp, mkPos]) => {
      const imp = eval('(' + mkImp + ')');
      const crea = eval('(' + mkPos + ')');
      imp();
      // Posizione dell'utente: origin 'MARKET' (cosi' nasce un'apertura a mano) e nessun altro
      // modulo. Lo stop e' esattamente il pareggio: e' la condizione che faceva scattare il giro.
      positions = [crea({origin:'MARKET'})];
      const quanti = await fblPareggioChiusuraGiro(Date.now());
      return {
        quanti:quanti,
        sl:positions[0].sl,
        beChiusura:positions[0].beChiusura||null,
        tentativo:positions[0].beChiusuraTentativo||null,
        spostamenti:window.__spostamenti.slice(),
      };
    }, [impalcatura.toString(), posizione.toString()]);
    assert.equal(r.quanti, 0, 'il giro non deve gestire nessuna posizione manuale: ' + JSON.stringify(r));
    assert.equal(r.sl, 100, 'lo stop della posizione manuale deve restare quello dell\'utente: ' + JSON.stringify(r));
    assert.equal(r.spostamenti.length, 0, 'nessuno stop deve essere scritto sul conto: ' + JSON.stringify(r));
    assert.equal(r.beChiusura, null, 'la posizione manuale non deve ricevere lo stato del pareggio automatico: ' + JSON.stringify(r));
    assert.equal(r.tentativo, null, 'non deve nemmeno essere segnato un tentativo automatico: ' + JSON.stringify(r));
    assert.equal(errori.length, 0, 'errori console: ' + errori.join(' | '));
  } finally { await browser.close(); }
});

test('stessa posizione senza origin (dati vecchi) e\' trattata come manuale e non si tocca', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(async ([mkImp, mkPos]) => {
      const imp = eval('(' + mkImp + ')');
      const crea = eval('(' + mkPos + ')');
      imp();
      const p = crea({});
      delete p.origin;
      positions = [p];
      const quanti = await fblPareggioChiusuraGiro(Date.now());
      return {quanti:quanti, sl:positions[0].sl, spostamenti:window.__spostamenti.length};
    }, [impalcatura.toString(), posizione.toString()]);
    assert.equal(r.quanti, 0, 'origin assente = posizione dell\'utente: ' + JSON.stringify(r));
    assert.equal(r.sl, 100, 'lo stop non si tocca: ' + JSON.stringify(r));
    assert.equal(r.spostamenti, 0, 'nessuna scrittura sul conto: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});

test('CONTROLLO: le posizioni dei moduli automatici vengono ancora gestite', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(async ([mkImp, mkPos]) => {
      const imp = eval('(' + mkImp + ')');
      const crea = eval('(' + mkPos + ')');
      const casi = {
        motore: crea({id:'motore', mt5Ticket:901, origin:'MOTORE_AUTO'}),
        demo: crea({id:'demo', mt5Ticket:902, demoGestione:true}),
        sala: crea({id:'sala', mt5Ticket:903, tgGruppo:'sg1'}),
      };
      const esiti = {};
      for(const chiave of Object.keys(casi)){
        imp();                      // impalcatura fresca per ogni caso (azzera i registri)
        positions = [casi[chiave]];
        const quanti = await fblPareggioChiusuraGiro(Date.now());
        esiti[chiave] = {quanti:quanti, sl:positions[0].sl,
          spostamenti:window.__spostamenti.length, beChiusura:!!positions[0].beChiusura};
      }
      return esiti;
    }, [impalcatura.toString(), posizione.toString()]);
    for(const chiave of ['motore','demo','sala']){
      const e = r[chiave];
      assert.equal(e.quanti, 1, 'la posizione ' + chiave + ' deve essere gestita: ' + JSON.stringify(r));
      assert.equal(e.sl, 100.5, 'lo stop della posizione ' + chiave + ' deve essere allontanato di uno spread: ' + JSON.stringify(r));
      assert.equal(e.spostamenti, 1, 'una sola scrittura sul conto per ' + chiave + ': ' + JSON.stringify(r));
      assert.equal(e.beChiusura, true, 'lo stato del pareggio deve essere registrato per ' + chiave + ': ' + JSON.stringify(r));
    }
  } finally { await browser.close(); }
});
