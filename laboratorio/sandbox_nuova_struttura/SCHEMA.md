# Schema log standard proposto (sandbox)

Documento di riferimento per registrare in modo coerente aperture, chiusure e rifiuti di operazioni/segnali nella sandbox. L'obiettivo è avere campi minimi stabili, pronti per esportazioni future.

## Convenzioni generali
- Lingua dei valori descrittivi: italiano (es. motivi, note).
- Formato timestamp: preferire ISO 8601 con offset quando possibile (es. `2026-03-11T14:30:00+01:00`).
- Fuso orario di riferimento per report: Europe/Rome (Roma) come default, salvo diversa indicazione esplicita. Se si registra anche UTC, valorizzare entrambi i campi o chiarire nel campo note.
- Numeri: usare il punto come separatore decimale nei file/testo strutturato (es. `1.2345`), coerente con Python/JSON.
- Valute/asset: simbolo come da fonte (es. `EURUSD`, `XAUUSD`) senza spazi.
- Direzione: `long` oppure `short`.
- Esito/riga: distinguere il tipo record: `apertura`, `chiusura`, `rifiuto`.

## Campi minimi consigliati

### Identità e contesto
| Campo | Tipo (indicativo) | Obbligatorio | Descrizione |
|-------|-------------------|--------------|-------------|
| `tipo_record` | stringa | sì | `apertura` \| `chiusura` \| `rifiuto` |
| `id_operazione` | stringa | consigliato | Identificativo univoco locale (es. UUID o progressivo) |
| `timestamp_evento_roma` | stringa ISO 8601 | sì | Momento dell'evento in riferimento Roma (default report) |
| `timestamp_evento_utc` | stringa ISO 8601 | consigliato | Stesso momento in UTC (se noto) |
| `fonte_temporale` | stringa | no | Es. `manuale`, `ponte_mt5_futuro`, `backtest` |

### Mercato e timeframe
| Campo | Tipo (indicativo) | Obbligatorio | Descrizione |
|-------|-------------------|--------------|-------------|
| `asset` | stringa | sì | Simbolo strumento (es. `EURUSD`) |
| `timeframe_fonte_ponte` | stringa | sì (futuro) | Timeframe dichiarato dalla fonte (es. `M1`, `M5`, `H1`); oggi può essere `non_disponibile` finché non arriva da ponte MT5 |
| `sessione` | stringa | consigliato | Es. `londra`, `new_york`, `asia`, `overlap`, `fuori_sessione` o nota libera controllata |

### Strategia e tecnica
| Campo | Tipo (indicativo) | Obbligatorio | Descrizione |
|-------|-------------------|--------------|-------------|
| `strategia` | stringa | consigliato | Nome/regola strategia (es. `breakout_or`, `mean_reversion`) |
| `tecnica` | stringa | consigliato | Variante o setup (es. `pullback`, `engulfing`) |
| `note_setup` | stringa | no | Testo libero breve |

### Prezzi e rischio (apertura / valutazione)
| Campo | Tipo (indicativo) | Obbligatorio | Descrizione |
|-------|-------------------|--------------|-------------|
| `direzione` | stringa | sì* | `long` \| `short` (*obbligatorio per apertura; per rifiuto può essere assente o `non_definita` se non applicabile) |
| `entry` | numero | sì* | Prezzo di ingresso previsto/reale (*apertura; nei rifiuti opzionale) |
| `sl` | numero | sì* | Stop loss (*apertura; nei rifiuti opzionale) |
| `tp` | numero | consigliato | Take profit (se presente) |
| `rr` | numero | consigliato | Rapporto rischio/rendimento calcolato (es. `2.0` per 1:2) |
| `distanza_sl_pips_o_punti` | numero | no | Distanza in unità della fonte (da chiarire per strumento) |

### Esiti: rifiuto
| Campo | Tipo (indicativo) | Obbligatorio | Descrizione |
|-------|-------------------|--------------|-------------|
| `motivo_rifiuto` | stringa | sì (se `rifiuto`) | Motivo leggibile (es. `RR inferiore a soglia minima`, `sotto lotto minimo`) |
| `codice_rifiuto` | stringa | consigliato | Codice corto stabile (es. `RR_TOO_LOW`, `SIZE_BELOW_MIN`, `SPREAD_TOO_WIDE`) |

### Esiti: chiusura
| Campo | Tipo (indicativo) | Obbligatorio | Descrizione |
|-------|-------------------|--------------|-------------|
| `motivo_chiusura` | stringa | sì (se `chiusura`) | Es. `tp_raggiunto`, `sl_raggiunto`, `chiusura_manuale`, `fine_sessione` |
| `prezzo_uscita` | numero | consigliato | Prezzo di chiusura |
| `timestamp_chiusura_roma` | stringa ISO 8601 | consigliato | Momento chiusura (Roma) |

### PnL e costi
| Campo | Tipo (indicativo) | Obbligatorio | Descrizione |
|-------|-------------------|--------------|-------------|
| `pnl_grezzo_previsto` | numero | no | PnL atteso prima di costi (se calcolato in ingresso) |
| `pnl_netto_previsto` | numero | no | PnL atteso al netto di costi stimati |
| `pnl_grezzo_reale` | numero | no | A consuntivo (chiusura) |
| `pnl_netto_reale` | numero | no | A consuntivo al netto costi |
| `costi_stimati` | oggetto/stringa strutturata | consigliato | Prevedere voci: `commissioni`, `swap`, `spread_stimato`, `altro` (anche a zero o null se non noti) |
| `costi_realizzati` | oggetto/stringa strutturata | no | Analoghi ai costi stimati, a consuntivo |

Esempio indicativo di struttura testuale per costi (da formalizzare in JSON in fasi successive):
- `commissioni`: numero
- `swap`: numero
- `spread_stimato`: numero
- `altro`: numero

## Note di estensione futura
- Collegamento a ponte MT5: popolare `timeframe_fonte_ponte` e timestamp di provenienza.
- Integrazione daily loss / max drawdown (Q14.1): aggiungere campi di contesto rischio giornaliero nel record o in un log separato correlato.
- Vincolo R/R suggerito Q11.1 (>= 1:2): può essere registrato come `soglia_rr_applicata` nel record di rifiuto/apertura.

## Schema costi e timeframe da ponte MT5 (proposta)

Questa sezione definisce una proposta pratica di campi per gestire timeframe proveniente dal ponte MT5 e costi (commissioni/swap) coerenti con ESITI e test futuri su conti prova/demo.

### Timeframe (fonte ponte MT5, affidabile in futuro)
- `tf` (stringa, obbligatorio quando disponibile): timeframe dichiarato dalla fonte ponte MT5, normalizzato (es. `M1`, `M5`, `M15`, `M30`, `H1`, `H4`, `D1`). Oggi può valere `non_disponibile` finché il ponte non lo espone in modo stabile.
- `tf_fonte` (stringa, consigliato): etichetta della fonte (es. `ponte_mt5`, `csv_storico`, `backtest_manuale`).
- `tf_nota` (stringa, opzionale): note su arrotondamenti, mapping o differenze tra piattaforme (utile in fase di allineamento).

Regola pratica: non dedurre il timeframe dai timestamp nei log finali; usare sempre il campo `tf` proveniente dalla fonte quando disponibile.

### Costi: campi proposti
- `costi_commissioni` (numero, valuta dichiarata): totale commissioni stimate/reali per l'operazione (es. somma ingressi/uscite). Se calcolato a lotti: `commissione_per_lotto_per_lato * lotti * lati`.
- `costi_swap` (numero, valuta dichiarata): swap accumulato (o accredito se negativo). In sandbox può partire da `0.0` se non noto.
- `costi_altri` (numero, valuta dichiarata, opzionale): spread extra, fee aggiuntive, slippage stimato in valuta (solo se già convertito), ecc.
- `costi_totali_stimati` (numero, valuta dichiarata): somma dei costi stimati usata per il confronto “prima del trade”.
- `pnl_lordo` (numero, valuta dichiarata): risultato prima dei costi (come da motore/calcolo attuale).
- `pnl_netto` (numero, valuta dichiarata): `pnl_lordo - costi_totali_stimati` (o formula concordata con ESITI reali).

Valuta: dichiarare esplicitamente la valuta (es. campo `valuta_pnl` = `EUR`) nei record finali; nelle funzioni pure della sandbox si assume la stessa valuta per tutti i campi monetari.

### Allineamento con ESITI e test su conti prova
- ESITI (storico/risultati reali): i campi costi devono essere popolati con la stessa convenzione usata nei log ESITI (stessa valuta, stessi segni). Se ESITI riporta costi già netti, va indicato in una nota (`costi_nota`) per evitare doppie sottrazioni.
- Test su conti prova (demo): raccogliere almeno un campione per strumento/timeframe di `costi_commissioni` e `costi_swap` dichiarati dal broker/ponte, poi confrontare con `costi_totali_stimati`. In caso di scostamento, registrare la differenza in note e aggiornare i parametri di stima.
- Coerenza temporale: quando il timeframe arriva dal ponte MT5, salvare anche `tf_fonte` e, se disponibile, un riferimento al timestamp di acquisizione dati (es. `timestamp_evento_roma` / `timestamp_evento_utc` già previsti nello schema log).

## Riferimenti rapidi sandbox (costi e mini backtest)
- Costi (EUR, funzioni pure in `costi.py`): `costo_roundtrip_commissione_eur`, `calcola_costi_trade_eur`, `pnl_netto_trade` affiancano le funzioni esistenti per calcoli rapidi di commissioni roundtrip e PnL netto.
- Mini backtest candele: `mini_backtest_candele.py` legge `MANIFESTO.json` e stampa un riepilogo JSON delle prime barre del `.npz` scelto (solo lettura, niente rete).