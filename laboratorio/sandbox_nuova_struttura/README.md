# Sandbox nuova struttura (laboratorio/sandbox_nuova_struttura)

## Scopo
Questa cartella è una **sandbox di lavoro in parallelo** (struttura nuova e pulita) per progettare e validare logica di trading “fuori linea”, senza toccare la pipeline live del progetto.

Obiettivi principali:
- Prototipare regole minime di **gate** (ammissibilità ingresso) e **sizing** (calcolo lotti) in Python puro, testabili in modo comportamentale.
- Definire uno **schema log standard** per aperture, chiusure e rifiuti, utile come riferimento futuro.
- Verificare idee su **storico/manifest** in modo isolato, prima di eventuali integrazioni.

## Regole (da rispettare sempre)
- **Nessun tocco alla pipeline live**: nessuna modifica a `app.html`, `sw.js`, `installer_build/`, né ad altri file del repository al di fuori di questa cartella.
- **MISURA → FIX → TEST → LISTA**: prima misurare/riprodurre, poi correggere, poi testare il comportamento, poi aggiornare le liste/annotazioni previste dal flusso del progetto (solo nella sandbox, se serve).
- **Test comportamentali preferiti**: verificare esiti (valori, motivi, rifiuti) e non semplici “stringhe cercate nel sorgente”.
- **Nessun segreto in chiaro**: niente chiavi API o identificativi sensibili nei file.
- **Niente automatismi sul “live”**: non avviare/riavviare app o ponte; qui si lavora solo su file e test locali.

## Decisioni note (stato attuale)
- **Q0 = C**: scelta A ora + B sandbox (questa cartella) in parallelo.
- **Q1.1 WR = A**: riferimento/approccio WR come da decisione registrata (A).
- **Q11.1 suggerito**: **R/R >= 1:2** come riferimento suggerito (da confermare/parametrizzare nei gate futuri).
- **Q14.1**: considerare **daily loss / max drawdown** tra i vincoli di rischio futuri (da integrare quando si definiranno limiti operativi).
- **Timeframe**: in futuro arriveranno da **ponte MT5** (fonte affidabile); nella sandbox sono gestiti con moduli/validazioni dedicate (es. `timeframe.py`) e restano parametri/testuali finché il ponte non li fornisce in modo stabile.
- **Costi**: schema e moduli prevedono **commissioni, swap e costi totali stimati** con `pnl_netto = pnl_lordo - costi_totali_stimati` (vedi `costi.py` e la sezione “Schema costi e timeframe da ponte MT5 (proposta)” in `SCHEMA.md`). Da allineare con ESITI e test su conti prova.

## Contenuto previsto (minimo)
- `README.md` (questo file)
- `SCHEMA.md`: schema log standard proposto + proposta costi/timeframe da ponte MT5
- `gate.py`: funzioni pure per R/R e verifiche minime (nessun I/O)
- `sizing.py`: funzioni pure per sizing lotti / rischio (nessun I/O)
- `timeframe.py`: normalizzazione/validazione timeframe (nessun I/O)
- `costi.py`: calcolo costi totali stimati e PnL netto (nessun I/O)
- `mini_backtest_manifest.py`: mini riepilogo da manifest (solo metadati, senza caricare candele)
- `mini_backtest_candele.py`: mini riepilogo da candele (legge prime barre da `.npz`, solo prime N; serve `numpy` per i valori)
- `test_gate_sizing.py`: test comportamentali eseguibili localmente
- `test_costi_timeframe.py`: test comportamentali per costi e timeframe
- `requirements.txt`: opzionale (nota/dipendenze assenti)

## Come eseguire i test
Dalla cartella `laboratorio/sandbox_nuova_struttura`:

```bash
python test_gate_sizing.py
```

In alternativa, se disponibile `pytest`:

```bash
pytest -q
```

I test devono girare **senza dipendenze esterne** (solo libreria standard Python), salvo diversa indicazione futura aggiunta in `requirements.txt`.

## Mini backtest candele e funzioni costi (note rapide)
- Mini backtest candele: esegui `python mini_backtest_candele.py` per un riepilogo JSON (asset/tf/file, prime barre lette, min/max/ultimo close) leggendo solo le prime barre dal `.npz` indicato in `MANIFESTO.json` (niente rete).
- Funzioni costi (`costi.py`): usa `costo_roundtrip_commissione_eur(comm_eur_per_lotto_per_lato, lotti)`, `calcola_costi_trade_eur(comm, lotti, swap_eur=0.0, altri_eur=0.0)` e `pnl_netto_trade(pnl_lordo_eur, costi_eur)` per calcoli rapidi in EUR (coerenti con `calcola_costi_totali_stimati`/`calcola_pnl_netto`).

## Note operative
- Ogni modifica alla logica deve essere accompagnata da test che descrivono il **comportamento atteso** (esiti, motivi di rifiuto, casi limite).
- Se in futuro si collegheranno fonti reali (ponte MT5, storico), farlo in moduli separati mantenendo **funzioni pure** dove possibile e testando gli adapter a parte.
