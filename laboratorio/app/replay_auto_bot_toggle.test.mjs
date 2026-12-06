import test from 'node:test';
import assert from 'node:assert/strict';
import { apriApp } from './aiuti.mjs';

test('replay auto-bot: default ON, toggle presente, guardia blocca solo replay/backtest', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      const out = {};
      // default ON quando la chiave non esiste
      try { localStorage.removeItem('fbl_replay_auto_bot'); } catch (e) {}
      out.defaultOn = (typeof fblReplayAutoBotLeggi === 'function') ? fblReplayAutoBotLeggi() : null;
      out.fnBlocco = typeof fblReplayAutoBotBloccato === 'function';

      // toggle nel pannello REPLAY
      const panel = document.querySelector('[data-settings-panel="replay"]');
      const chk = document.getElementById('fblReplayAutoBotChk');
      out.toggleEsiste = !!chk;
      out.toggleDentroReplay = !!(panel && chk && panel.contains(chk));

      // helper per simulare contesto
      const salva = {
        liveModeActive: liveModeActive,
        liveReplayActive: liveReplayActive,
        mt5Connected: typeof mt5Connected !== 'undefined' ? mt5Connected : undefined,
        mt5AccountInfo: typeof mt5AccountInfo !== 'undefined' ? mt5AccountInfo : undefined
      };
      function ripristina() {
        liveModeActive = salva.liveModeActive;
        liveReplayActive = salva.liveReplayActive;
        if (typeof mt5Connected !== 'undefined') mt5Connected = salva.mt5Connected;
        if (typeof mt5AccountInfo !== 'undefined') mt5AccountInfo = salva.mt5AccountInfo;
      }

      // CASO 1: OFF + replay live => bloccato
      localStorage.setItem('fbl_replay_auto_bot', '0');
      liveModeActive = false; liveReplayActive = true;
      out.offReplayLive_bloccato = fblReplayAutoBotBloccato();
      if (typeof mt5Connected !== 'undefined') mt5Connected = true;
      if (typeof mt5AccountInfo !== 'undefined') mt5AccountInfo = { reale: false };
      out.offReplayLive_demo = (typeof bosPuoAutoAprireDemo === 'function') ? bosPuoAutoAprireDemo({ autoOpenDemo: true }) : null;

      // CASO 2: OFF + storico CSV/backtest (no live, no replay) => bloccato
      liveModeActive = false; liveReplayActive = false;
      out.offStorico_bloccato = fblReplayAutoBotBloccato();
      out.offStorico_puoStorico = (typeof bosPuoAutoAprireStorico === 'function') ? bosPuoAutoAprireStorico({ autoOpenDemo: true }) : null;
      out.offStorico_motore = (typeof fblMotorePuoiAprireStorico === 'function') ? fblMotorePuoiAprireStorico() : null;

      // CASO 3: OFF + LIVE REALE => NON bloccato
      liveModeActive = true; liveReplayActive = false;
      if (typeof mt5Connected !== 'undefined') mt5Connected = true;
      if (typeof mt5AccountInfo !== 'undefined') mt5AccountInfo = { reale: false };
      out.offLiveReale_bloccato = fblReplayAutoBotBloccato();
      out.offLiveReale_demo = (typeof bosPuoAutoAprireDemo === 'function') ? bosPuoAutoAprireDemo({ autoOpenDemo: true }) : null;

      // CASO 4: ON + replay/storico => non bloccato (comportamento attuale)
      localStorage.setItem('fbl_replay_auto_bot', '1');
      liveModeActive = false; liveReplayActive = true;
      out.onReplayLive_bloccato = fblReplayAutoBotBloccato();
      liveModeActive = false; liveReplayActive = false;
      out.onStorico_bloccato = fblReplayAutoBotBloccato();
      out.onStorico_puoStorico = (typeof bosPuoAutoAprireStorico === 'function') ? bosPuoAutoAprireStorico({ autoOpenDemo: true }) : null;

      // CASO 5 (comportamentale): bosAutoApriOpsSetup non deve aprire nulla in storico quando OFF
      localStorage.setItem('fbl_replay_auto_bot', '0');
      liveModeActive = false; liveReplayActive = false;
      const posPrima = (typeof positions !== 'undefined' && positions) ? positions.length : 0;
      try {
        if (typeof bosAutoApriOpsSetup === 'function') {
          bosAutoApriOpsSetup({ ops: [{ setupId: 'T', nome: 'x', dir: 1, entry: 1, sl: 0.9, tp: 1.2, autoOpenAttempted: false, lotto: 0.01 }] }, { autoOpenDemo: true }, 'T', 0);
        }
      } catch (e) { out.errSetup = String(e && e.message || e); }
      out.posDopoOffStorico = (typeof positions !== 'undefined' && positions) ? positions.length : null;
      out.posPrima = posPrima;

      ripristina();
      try { localStorage.removeItem('fbl_replay_auto_bot'); } catch (e) {}
      return out;
    })()`);

    assert.equal(r.defaultOn, true, 'default deve essere ON');
    assert.equal(r.fnBlocco, true, 'helper blocco deve esistere');
    assert.equal(r.toggleEsiste, true, 'checkbox deve esistere');
    assert.equal(r.toggleDentroReplay, true, 'checkbox deve stare nel pannello replay');

    assert.equal(r.offReplayLive_bloccato, true, 'OFF: replay live deve essere bloccato');
    assert.equal(r.offReplayLive_demo, false, 'OFF: auto demo in replay live bloccata');
    assert.equal(r.offStorico_bloccato, true, 'OFF: storico deve essere bloccato');
    assert.equal(r.offStorico_puoStorico, false, 'OFF: auto storico bloccata');
    assert.equal(r.offStorico_motore, false, 'OFF: motore storico bloccato');

    assert.equal(r.offLiveReale_bloccato, false, 'OFF: live reale NON deve essere bloccato');
    assert.equal(r.offLiveReale_demo, true, 'OFF: live reale auto demo resta consentito');

    assert.equal(r.onReplayLive_bloccato, false, 'ON: replay live non bloccato');
    assert.equal(r.onStorico_bloccato, false, 'ON: storico non bloccato');
    assert.equal(r.onStorico_puoStorico, true, 'ON: storico consentito');

    assert.equal(r.posDopoOffStorico, r.posPrima, 'OFF: bosAutoApriOpsSetup non deve aprire posizioni in storico');

    const errIgnorabili = (errori || []).filter(e => !/favicon|net::ERR|Failed to load resource/i.test(String(e)));
    assert.deepEqual(errIgnorabili, [], 'nessun errore console inatteso');
  } finally { await browser.close(); }
});

test('replay auto-bot: simulazione apertura reale (storico CSV e replay live) rispetta toggle', async () => {
  const { browser, pagina, errori } = await apriApp();
  try {
    const r = await pagina.evaluate(`(() => {
      const out = {};
      const salva = {
        liveModeActive: liveModeActive,
        liveReplayActive: liveReplayActive,
        currentAssetKey: typeof currentAssetKey !== 'undefined' ? currentAssetKey : undefined,
        currentTF: typeof currentTF !== 'undefined' ? currentTF : undefined,
        idx: typeof idx !== 'undefined' ? idx : undefined,
        rows: typeof rows !== 'undefined' ? rows : undefined,
        replayForm: typeof replayForm !== 'undefined' ? replayForm : undefined,
        positions: Array.isArray(positions) ? positions.slice() : positions,
        active: typeof active !== 'undefined' ? active : undefined,
      };
      function ripristina() {
        liveModeActive = salva.liveModeActive;
        liveReplayActive = salva.liveReplayActive;
        if (typeof currentAssetKey !== 'undefined') currentAssetKey = salva.currentAssetKey;
        if (typeof currentTF !== 'undefined') currentTF = salva.currentTF;
        if (typeof idx !== 'undefined') idx = salva.idx;
        if (typeof rows !== 'undefined') rows = salva.rows;
        if (typeof replayForm !== 'undefined') replayForm = salva.replayForm;
        if (Array.isArray(positions)) { positions.length = 0; (salva.positions || []).forEach(p => positions.push(p)); }
        if (typeof active !== 'undefined') active = salva.active;
      }

      // fixture minima comune
      currentAssetKey = 'EURUSD';
      currentTF = 'M5';
      rows = [{date:'2026-01-01T00:00:00Z',open:1.1,high:1.2,low:1.0,close:1.1,volume:1,tClose:Date.parse('2026-01-01T00:05:00Z')}];
      idx = 0;
      replayForm = {idx:0, sub:0};
      const opBase = () => ({ setupId:'S1', nome:'BOS BUY #1', dir:1, entry:1.1, sl:1.0, tp:1.2, autoOpenAttempted:false, lotto:0.01, indicatore:'pullback' });
      const p = { autoOpenDemo:true };
      const st = () => ({ ops:[opBase()] });
      // per replay live bosPuoAutoAprireDemo richiede mt5 connesso + account demo (comportamento esistente)
      const salvaMt5 = { mt5Connected: typeof mt5Connected!=='undefined'?mt5Connected:undefined, mt5AccountInfo: typeof mt5AccountInfo!=='undefined'?mt5AccountInfo:undefined };
      if (typeof mt5Connected!=='undefined') mt5Connected = true;
      if (typeof mt5AccountInfo!=='undefined') mt5AccountInfo = { reale:false };

      // --- STORICO CSV, TOGGLE ON => apre posizione simulata su conto storico/backtest ---
      try { localStorage.setItem('fbl_replay_auto_bot','1'); } catch(e) {}
      liveModeActive = false; liveReplayActive = false;
      const n0 = positions.length;
      bosAutoApriOpsSetup(st(), p, 'S1', 0);
      out.storicoOn_creata = positions.length === n0 + 1;
      const posStorico = positions[positions.length - 1];
      out.storicoOn_backtest = !!(posStorico && posStorico.backtest === true);
      out.storicoOn_historical = !!(posStorico && posStorico.historical === false);
      out.storicoOn_bosStorico = !!(posStorico && posStorico.bosStorico === true);
      out.storicoOn_origin = posStorico ? posStorico.origin : null;
      out.storicoOn_side = posStorico ? posStorico.side : null;
      // pulizia posizione creata
      if (positions.length > n0) positions.splice(n0);

      // --- STORICO CSV, TOGGLE OFF => nessuna apertura ---
      try { localStorage.setItem('fbl_replay_auto_bot','0'); } catch(e) {}
      liveModeActive = false; liveReplayActive = false;
      const n1 = positions.length;
      bosAutoApriOpsSetup(st(), p, 'S1', 0);
      out.storicoOff_creata = positions.length === n1 + 1;
      if (positions.length > n1) positions.splice(n1);

      // --- REPLAY LIVE, TOGGLE ON => apre posizione simulata (storico/replay), NON ordine MT5 reale ---
      try { localStorage.setItem('fbl_replay_auto_bot','1'); } catch(e) {}
      liveModeActive = false; liveReplayActive = true;
      const n2 = positions.length;
      bosAutoApriOpsSetup(st(), p, 'S1', 0);
      out.replayOn_creata = positions.length === n2 + 1;
      const posReplay = positions[positions.length - 1];
      out.replayOn_historical = !!(posReplay && posReplay.historical === true);
      out.replayOn_backtestFlag = posReplay ? posReplay.backtest : null;
      out.replayOn_bosAuto = !!(posReplay && posReplay.bosAuto === true);
      out.replayOn_realOpenAt = posReplay ? posReplay.realOpenAt : null;
      out.replayOn_origin = posReplay ? posReplay.origin : null;
      out.replayOn_side = posReplay ? posReplay.side : null;
      if (positions.length > n2) positions.splice(n2);

      // --- REPLAY LIVE, TOGGLE OFF => nessuna apertura ---
      try { localStorage.setItem('fbl_replay_auto_bot','0'); } catch(e) {}
      liveModeActive = false; liveReplayActive = true;
      const n3 = positions.length;
      bosAutoApriOpsSetup(st(), p, 'S1', 0);
      out.replayOff_creata = positions.length === n3 + 1;
      if (positions.length > n3) positions.splice(n3);

      // --- LIVE REALE, TOGGLE OFF => guardia NON blocca (la decisione resta al percorso live/demo) ---
      try { localStorage.setItem('fbl_replay_auto_bot','0'); } catch(e) {}
      liveModeActive = true; liveReplayActive = false;
      out.liveReale_off_bloccato = fblReplayAutoBotBloccato();
      out.liveReale_off_demoConsentito = bosPuoAutoAprireDemo({ autoOpenDemo: true, ...({}) });
      // Nota: bosPuoAutoAprireDemo qui puo essere false per mancanza mt5Connected reale nel test,
      // quindi controlliamo la guardia e anche che non sia il toggle a bloccare.
      // Verifica diretta: il toggle non e' la causa del blocco in live reale.
      out.liveReale_off_motoreStorico = (typeof fblMotorePuoiAprireStorico === 'function') ? fblMotorePuoiAprireStorico() : null;

      ripristina();
      try { localStorage.removeItem('fbl_replay_auto_bot'); } catch (e) {}
      return out;
    })()`);

    assert.equal(r.storicoOn_creata, true, 'Storico CSV + ON deve aprire posizione');
    assert.equal(r.storicoOn_backtest, true, 'Storico CSV: backtest true');
    assert.equal(r.storicoOn_historical, true, 'Storico CSV: historical false');
    assert.equal(r.storicoOn_bosStorico, true, 'Storico CSV: bosStorico true');
    assert.equal(r.storicoOn_origin, 'BOS_AUTO');
    assert.equal(r.storicoOn_side, 'BUY');

    assert.equal(r.storicoOff_creata, false, 'Storico CSV + OFF non deve aprire');

    assert.equal(r.replayOn_creata, true, 'Replay live + ON deve aprire posizione simulata');
    assert.equal(r.replayOn_historical, true, 'Replay live: historical true (conto replay)');
    assert.equal(r.replayOn_bosAuto, true, 'Replay live: bosAuto true');
    assert.equal(r.replayOn_origin, 'BOS_AUTO');
    assert.equal(r.replayOn_side, 'BUY');
    assert.equal(typeof r.replayOn_realOpenAt === 'number' && r.replayOn_realOpenAt > 0, true, 'Replay live: realOpenAt valorizzato');

    assert.equal(r.replayOff_creata, false, 'Replay live + OFF non deve aprire');

    assert.equal(r.liveReale_off_bloccato, false, 'Live reale + OFF: guardia non blocca');
    assert.equal(r.liveReale_off_motoreStorico, false, 'Live reale: motore storico comunque non gira (non è contesto storico)');

    const errIgnorabili = (errori || []).filter(e => !/favicon|net::ERR|Failed to load resource|ResizeObserver/i.test(String(e)));
    assert.deepEqual(errIgnorabili, [], 'nessun errore console inatteso');
  } finally { await browser.close(); }
});
