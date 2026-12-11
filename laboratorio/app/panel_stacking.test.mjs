// PANNELLI INDICATORI IMPILATI (TradingView style) - MANIGLIE TRASCINABILI.
//
// PERCHE' QUESTO BANCO E' CAMBIATO (11 dicembre 2026). Prima c'era una COPIA della classe
// PanelManager scritta dentro il test: 11 prove verdi su un codice che poteva benissimo essere
// diverso da quello che gira nell'app. Misurare una copia dimostra che la copia e' coerente con
// se stessa, non che l'app funziona. Qui la classe viene ESTRATTA da app.html e provata davvero:
// se domani qualcuno cambia calculateLayout o dragHandle nell'app, queste prove lo vedono.
//
// Cosa sorvegliano (requisiti di MSG-0271):
//  - N pannelli non si sovrappongono;
//  - ogni pannello ha la maniglia sul proprio bordo superiore, compreso quello piu' in alto
//    (confine con il grafico del prezzo, requisito 4);
//  - trascinare una maniglia interna ridistribuisce l'altezza SOLO tra i due pannelli adiacenti;
//  - il totale delle altezze non cambia in un trascinamento interno;
//  - nessun pannello scende sotto l'altezza minima.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const RADICE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');

// Estrae la classe PanelManager dal file vero. Il `}` di chiusura della classe e' l'unico a
// inizio riga senza spazi: quelli interni sono indentati.
function caricaPanelManager() {
  const html = fs.readFileSync(path.join(RADICE, 'app.html'), 'utf8');
  const m = html.match(/class PanelManager \{[\s\S]*?\r?\n\}\r?\n/);
  assert.ok(m, 'PanelManager non trovata in app.html');
  return new Function('return (' + m[0] + ')')();
}

// localStorage finto: saveLayout/loadLayout devono essere provati, non saltati.
const magazzino = new Map();
globalThis.localStorage = {
  getItem: k => (magazzino.has(k) ? magazzino.get(k) : null),
  setItem: (k, v) => magazzino.set(k, String(v)),
  removeItem: k => magazzino.delete(k),
  clear: () => magazzino.clear(),
};

const PanelManager = caricaPanelManager();

const PAD = {t: 20, b: 80, l: 60, r: 20};
const ALTEZZA_CANVAS = 600;
const DISPONIBILE = ALTEZZA_CANVAS - PAD.t - PAD.b; // 500

test('un solo pannello occupa l altezza disponibile', () => {
  const pm = new PanelManager();
  const layout = pm.calculateLayout(ALTEZZA_CANVAS, PAD, ['rsi_ind']);
  assert.equal(layout.length, 1);
  assert.ok(layout[0].height >= pm.minPanelHeight);
  assert.ok(layout[0].top < layout[0].bottom);
});

test('N pannelli si impilano senza sovrapporsi e stanno nello spazio', () => {
  const pm = new PanelManager();
  const layout = pm.calculateLayout(ALTEZZA_CANVAS, PAD, ['rsi_ind', 'adx_ind', 'macd_ind']);
  assert.equal(layout.length, 3);
  for (let i = 0; i < layout.length - 1; i++) {
    assert.ok(layout[i].bottom <= layout[i + 1].top + 0.001,
      `pannello ${i} (fondo ${layout[i].bottom}) si sovrappone al successivo (cima ${layout[i + 1].top})`);
  }
  const totale = layout.reduce((s, p) => s + p.height, 0);
  assert.ok(totale <= DISPONIBILE + 0.001, `altezza totale ${totale} oltre lo spazio ${DISPONIBILE}`);
});

test('ogni pannello ha la maniglia sul proprio bordo superiore, anche il piu in alto', () => {
  const pm = new PanelManager();
  const layout = pm.calculateLayout(ALTEZZA_CANVAS, PAD, ['rsi_ind', 'adx_ind', 'macd_ind']);
  layout.forEach(p => {
    assert.equal(p.handleY, p.top,
      `pannello ${p.index}: la maniglia (${p.handleY}) deve stare sulla cima del pannello (${p.top})`);
    assert.notEqual(p.handleY, null);
  });
  // Il pannello piu' in alto ha la maniglia che tocca il grafico del prezzo (requisito 4).
  const piuInAlto = layout.reduce((a, b) => (a.index > b.index ? a : b));
  assert.equal(piuInAlto.index, 2);
});

test('il pannello 0 e il piu in basso, l ultimo e il piu in alto', () => {
  const pm = new PanelManager();
  const layout = pm.calculateLayout(ALTEZZA_CANVAS, PAD, ['rsi_ind', 'adx_ind', 'macd_ind']);
  const perIndice = [...layout].sort((a, b) => a.index - b.index);
  assert.ok(perIndice[0].bottom > perIndice[2].bottom, 'il pannello 0 deve stare in basso');
  assert.ok(perIndice[2].top < perIndice[0].top, 'il pannello 2 deve stare in alto');
});

test('altezza minima rispettata con molti pannelli', () => {
  const pm = new PanelManager();
  pm.minPanelHeight = 50;
  const layout = pm.calculateLayout(200, {t: 10, b: 10, l: 10, r: 10}, ['a', 'b', 'c', 'd']);
  layout.forEach(p => assert.ok(p.height >= 50, `altezza ${p.height} sotto il minimo 50`));
});

test('distribuzione equa senza altezze salvate', () => {
  const pm = new PanelManager();
  pm.panelHeights = [];
  const layout = pm.calculateLayout(ALTEZZA_CANVAS, PAD, ['rsi_ind', 'adx_ind']);
  const diff = Math.abs(layout[0].height - layout[1].height);
  assert.ok(diff <= 2, `distribuzione non equa: ${layout[0].height} contro ${layout[1].height}`);
});

test('maniglia interna: sposta altezza solo tra i due pannelli adiacenti', () => {
  const pm = new PanelManager();
  pm.panelHeights = [100, 150, 200]; // 0 = basso ... 2 = alto
  // La maniglia in cima al pannello 0 separa il pannello 0 (sotto) dal pannello 1 (sopra).
  // Trascinando verso l'alto (delta negativo) il pannello sotto cresce e quello sopra cala.
  const changed = pm.dragHandle(0, -30, ALTEZZA_CANVAS, PAD);
  assert.equal(changed, true);
  assert.equal(pm.panelHeights[0], 130, 'il pannello sotto deve crescere di 30');
  assert.equal(pm.panelHeights[1], 120, 'il pannello sopra deve calare di 30');
  assert.equal(pm.panelHeights[2], 200, 'il pannello non adiacente non si tocca');
});

test('maniglia interna: il totale delle altezze non cambia', () => {
  const pm = new PanelManager();
  pm.panelHeights = [100, 150, 200];
  const prima = pm.panelHeights.reduce((a, b) => a + b, 0);
  pm.dragHandle(0, 30, ALTEZZA_CANVAS, PAD);
  pm.dragHandle(1, -20, ALTEZZA_CANVAS, PAD);
  const dopo = pm.panelHeights.reduce((a, b) => a + b, 0);
  assert.equal(dopo, prima);
});

test('maniglia piu in alto: ridimensiona gli indicatori rispetto al prezzo', () => {
  const pm = new PanelManager();
  pm.panelHeights = [100, 100]; // n = 2, la maniglia in cima al pannello 1 e il confine col prezzo
  // Trascinando verso l'alto il pannello piu' alto cresce (il prezzo cede spazio).
  const changed = pm.dragHandle(1, -40, ALTEZZA_CANVAS, PAD);
  assert.equal(changed, true);
  assert.equal(pm.panelHeights[1], 140);
  assert.equal(pm.panelHeights[0], 100, 'il pannello sotto resta fermo');
  // Il grafico del prezzo non deve scendere sotto l'area minima: 500 - 100 - 140 = 260, c'e' spazio.
  assert.ok(DISPONIBILE - (pm.panelHeights[0] + pm.panelHeights[1]) >= pm.minPanelHeight);
});

test('maniglia piu in alto: non si espande oltre lo spazio del prezzo', () => {
  const pm = new PanelManager();
  pm.panelHeights = [200, 260]; // occupano 460 dei 500 disponibili, al prezzo restano 40
  // Anche volendo, il pannello non puo' mangiarsi tutto il grafico del prezzo.
  pm.dragHandle(1, -100, ALTEZZA_CANVAS, PAD);
  const totale = pm.panelHeights[0] + pm.panelHeights[1];
  assert.ok(totale <= DISPONIBILE - pm.minPanelHeight + 0.001,
    `totale ${totale}: al prezzo devono restare almeno ${pm.minPanelHeight}px`);
});

test('nessun pannello scende sotto l altezza minima', () => {
  const pm = new PanelManager();
  pm.panelHeights = [30, 150, 200];
  pm.dragHandle(0, 20, ALTEZZA_CANVAS, PAD); // proverebbe a portare il pannello 0 sotto a 10
  assert.ok(pm.panelHeights[0] >= pm.minPanelHeight, 'pannello sotto il minimo');
});

test('dragHandle rifiuta indici fuori range e delta nullo', () => {
  const pm = new PanelManager();
  pm.panelHeights = [100, 100];
  assert.equal(pm.dragHandle(-1, 10, ALTEZZA_CANVAS, PAD), false);
  assert.equal(pm.dragHandle(9, 10, ALTEZZA_CANVAS, PAD), false);
  assert.equal(pm.dragHandle(0, 0, ALTEZZA_CANVAS, PAD), false);
});

test('salva e ricarica le altezze', () => {
  magazzino.clear();
  const pm = new PanelManager();
  pm.panelHeights = [100, 150, 200];
  pm.saveLayout();
  const pm2 = new PanelManager();
  pm2.loadLayout();
  assert.deepEqual(pm2.panelHeights, [100, 150, 200]);
});
