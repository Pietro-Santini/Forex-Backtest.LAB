# Archivio segnali scaduti — SEGNALI_SCADUTI.jsonl

**Cosa è:** ogni opportunità ICT che `monitor_live_opportunita.py` ha trovato e che ha superato i 30 minuti ammessi senza essere stata inviata (stesso limite di `esecutore_demo_live.py`, variabile `FBL_SCADENZA_MINUTI`). Prima restava per sempre dentro `OPPORTUNITA_LIVE.json`/`SIGNALI_SALE_LIVE.json`, rilette e re-filtrate ad ogni giro da tutti i loop live (migliaia di candidate inutili ad ogni corsa, appesantiva il programma senza nessun beneficio: un segnale scaduto non può più diventare un ordine).

**Cosa NON è:** non è letto da nessun processo live (monitor, decisore, esecutore, app), non è nella cache del Service Worker (`sw.js`) e non rallenta la sessione in uso.

**A cosa serve:** è materiale per uno strumento di analisi/backtest SEPARATO, da costruire fuori dalla sessione live — per studiare, offline, quante delle opportunità scartate per età sarebbero state buone se inviate in tempo, con quali formazioni/asset/timeframe funzionano meglio, ecc. Nessun collegamento automatico: va letto ed elaborato a mano o con uno script dedicato quando si deciderà di farlo.

**Formato:** JSON Lines (un oggetto JSON per riga, stesso schema delle voci di `OPPORTUNITA_LIVE.json`) con due campi aggiunti: `eta_al_momento_dell_archiviazione_minuti` e `archiviato_il_utc`.

**Manutenzione:** questo file CRESCE e non si svuota da solo — nessun codice lo ruota o lo cancella. Tocca al proprietario decidere quando leggerlo/elaborarlo e quando, se vorrà, archiviarlo altrove o troncarlo.
