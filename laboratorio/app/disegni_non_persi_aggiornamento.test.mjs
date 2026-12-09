// DOPO UN AGGIORNAMENTO DELL'APP I DISEGNI NON DEVONO SPARIRE.
//
// PAROLE DEL PROPRIETARIO (9 dicembre 2026): «dopo un aggiornamento dell'app, TUTTI I DISEGNI SUL
// GRAFICO SONO STATI CANCELLATI. E' perdita di dati inaccettabile, mai piu' deve succedere».
//
// LA CAUSA MISURATA (subagente investigatore, banchi laboratorio/misura_disegni_*.mjs):
// la chiave (`fxbt_drawings_backup_v1`) non e' mai stata rinominata e il formato non e' cambiato
// (git log -S); il service worker non tocca localStorage ne' IndexedDB. Il difetto e' nel
// RIPRISTINO: le copie sul disco sono scritte con `uid:null` (la firma dell'account arriva dal
// modulo cloud, che all'avvio non c'e' ancora) mentre l'account risulta GIA' collegato. Il filtro
// «uid uguale» scartava tutte le copie, l'app ripartiva senza disegni.
//
// LA CURA: una copia senza firma si adotta; una copia firmata da un ALTRO account no.
import test from 'node:test';
import assert from 'node:assert/strict';
import {apriApp} from './aiuti.mjs';

const CHIAVE = 'fxbt_drawings_backup_v1';

// Una copia dedicata dei disegni COME LA SCRIVE L'APP: v:1, senza firma (uid:null), due disegni.
const copiaSenzaFirma = (n = 2) => JSON.stringify({
  v: 1,
  savedAt: Date.now() - 60000,
  uid: null,
  assetDrawings: {backtest: {XAUUSD: Array.from({length: n}, (_, i) => ({id: 'd' + i}))}},
});

// La stessa copia, firmata da un ALTRO account: non si deve mostrare.
const copiaDiUnAltroAccount = () => JSON.stringify({
  v: 1,
  savedAt: Date.now() - 60000,
  uid: 'account-altro',
  assetDrawings: {backtest: {XAUUSD: [{id: 'altrui'}]}},
});

test('una copia senza firma su disco viene adottata anche con l\'account collegato', async () => {
  const {browser, pagina, errori} = await apriApp();
  try{
    const r = await pagina.evaluate(async ([chiave, dati]) => {
      // In memoria non c'e' NESSUN disegno: e' il caso "app appena aggiornata".
      assetDrawings = {backtest: {}, live: {}, propfirm_backtest: {}, propfirm_live: {}};
      localStorage.setItem(chiave, dati);
      window.__idbFinto = null;
      const vecchio = await window.__idbGetOriginale;
      window.__idbGetOriginale = async () => null;   // la copia IDB non c'e': conta solo il localStorage
      const esito = await restoreDrawingsFromBackupIfNewer(null, 'account-mio');
      window.__idbGetOriginale = vecchio;
      return {esito: esito, quanti: countAllAssetDrawings()};
    }, [CHIAVE, copiaSenzaFirma()]);
    assert.equal(r.esito, true, 'la copia dei disegni esiste su disco e deve tornare a grafico: ' + JSON.stringify(r));
    assert.equal(r.quanti, 2, 'i due disegni devono esserci davvero: ' + JSON.stringify(r));
    assert.equal(await pagina.evaluate(() => 0), 0, 'lettura ausiliaria');
    assert.equal(errori.length, 0, 'errori console: ' + errori.join(' | '));
  } finally { await browser.close(); }
});

test('PROVA DI CONTROLLO: una copia firmata da un altro account NON si mostra', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(async ([chiave, dati]) => {
      assetDrawings = {backtest: {}, live: {}, propfirm_backtest: {}, propfirm_live: {}};
      localStorage.setItem(chiave, dati);
      const salvata = window.__idbGetOriginale;
      window.__idbGetOriginale = async () => null;
      const esito = await restoreDrawingsFromBackupIfNewer(null, 'account-mio');
      window.__idbGetOriginale = salvata;
      return {esito: esito, quanti: countAllAssetDrawings()};
    }, [CHIAVE, copiaDiUnAltroAccount()]);
    assert.equal(r.esito, false, 'i disegni di un altro account non si mostrano: ' + JSON.stringify(r));
    assert.equal(r.quanti, 0, 'e la memoria resta vuota: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});

test('senza account collegato una copia firmata da un altro account si adotta (come prima)', async () => {
  const {browser, pagina} = await apriApp();
  try{
    const r = await pagina.evaluate(async ([chiave, dati]) => {
      assetDrawings = {backtest: {}, live: {}, propfirm_backtest: {}, propfirm_live: {}};
      localStorage.setItem(chiave, dati);
      const salvata = window.__idbGetOriginale;
      window.__idbGetOriginale = async () => null;
      const esito = await restoreDrawingsFromBackupIfNewer(null, null);
      window.__idbGetOriginale = salvata;
      return {esito: esito, quanti: countAllAssetDrawings()};
    }, [CHIAVE, copiaDiUnAltroAccount()]);
    assert.equal(r.esito, true, 'nessuno collegato: i disegni di questo computer sono di chi lo usa: ' + JSON.stringify(r));
    assert.equal(r.quanti, 1, 'e tornano a grafico: ' + JSON.stringify(r));
  } finally { await browser.close(); }
});