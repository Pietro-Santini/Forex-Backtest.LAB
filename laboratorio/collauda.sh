#!/usr/bin/env bash
# Collaudo completo di Forex Backtest LAB. Uso: bash laboratorio/collauda.sh
# Veloce (solo sintassi+versione+test browser selezionati, NON vale per pubblicare):
#   bash laboratorio/collauda.sh --veloce laboratorio/app/mio.test.mjs
# Esce con 0 solo se TUTTO passa. Riassunto in laboratorio/risultati/ultimo.md.
set -u
cd "$(dirname "$0")/.."
R=laboratorio/risultati; mkdir -p "$R"
FALLITI=0
VELOCE=0; MIRATO=0; TUTTO=0; TESTS_BROWSER=()
for a in "$@"; do
  case "$a" in
    --veloce|--fast) VELOCE=1 ;;
    --mirato) MIRATO=1 ;;
    --tutto) TUTTO=1 ;;
    *.test.mjs|app/*.test.mjs|laboratorio/app/*.test.mjs) TESTS_BROWSER+=("$a") ;;
    *) TESTS_BROWSER+=("$a") ;;
  esac
done
# --tutto vince sempre. Senza flag = completo.
if [ "$TUTTO" -eq 1 ]; then MIRATO=0; fi
OUT="$R/ultimo.md"
if [ "$MIRATO" -eq 1 ]; then OUT="$R/ultimo_mirato.md"; fi

# GRUPPI (mirato): APP PONTE SEGNALI SQUADRA MOTORE. MOTORE sempre acceso.
GRUPPO_CORRENTE="MOTORE"
GRUPPI_ATTIVI="APP PONTE SEGNALI SQUADRA MOTORE"
GRUPPI_SALTATI=""
FILE_CAMBIATI=""
gruppo_attivo(){
  case " $GRUPPI_ATTIVI " in *" $1 "*) return 0 ;; *) return 1 ;; esac
}
if [ "$MIRATO" -eq 1 ]; then
  FILE_CAMBIATI=$( (git diff --name-only HEAD; git ls-files -o --exclude-standard) 2>/dev/null | sed '/^$/d' | sort -u )
  GRUPPI_ATTIVI="MOTORE"
  if echo "$FILE_CAMBIATI" | grep -qE '(^|/)(app\.html|sw\.js)$|^installer_build/build/(app\.html|sw\.js)$'; then GRUPPI_ATTIVI="$GRUPPI_ATTIVI APP"; fi
  if echo "$FILE_CAMBIATI" | grep -qE '^installer_build/build/bridge\.py$|^laboratorio/ponte/'; then GRUPPI_ATTIVI="$GRUPPI_ATTIVI PONTE"; fi
  if echo "$FILE_CAMBIATI" | grep -qE '^installer_build/build/segnali_telegram/'; then GRUPPI_ATTIVI="$GRUPPI_ATTIVI SEGNALI"; fi
  if echo "$FILE_CAMBIATI" | grep -qE '^cervello/SQUADRA/'; then GRUPPI_ATTIVI="$GRUPPI_ATTIVI SQUADRA"; fi
  GRUPPI_SALTATI=""
  for g in APP PONTE SEGNALI SQUADRA MOTORE; do
    if gruppo_attivo "$g"; then :; else GRUPPI_SALTATI="$GRUPPI_SALTATI $g"; fi
  done
  GRUPPI_SALTATI=$(echo "$GRUPPI_SALTATI" | xargs)
  GRUPPI_ATTIVI=$(echo "$GRUPPI_ATTIVI" | xargs)
fi
if [ "$VELOCE" -eq 1 ] && [ ${#TESTS_BROWSER[@]} -eq 0 ]; then
  while IFS= read -r f; do [ -n "$f" ] && TESTS_BROWSER+=("$f"); done < <(git diff --name-only -- laboratorio/app/*.test.mjs; git ls-files --others --exclude-standard -- laboratorio/app/*.test.mjs)
fi

# Modalita' diagnostica: stampa gruppi/uscita e termina (usata dal banco, nessun collaudo).
for _a in "$@"; do
  if [ "$_a" = "--stampa-gruppi" ]; then
    echo "MIRATO=$MIRATO"
    echo "OUT=$OUT"
    echo "GRUPPI_ATTIVI=$GRUPPI_ATTIVI"
    echo "GRUPPI_SALTATI=${GRUPPI_SALTATI:-nessuno}"
    exit 0
  fi
done
# Normalizza in percorsi relativi a laboratorio/ (node --test si lancia da cd laboratorio)
NORM_TESTS=()
for t in "${TESTS_BROWSER[@]}"; do
  t="${t#laboratorio/}"; t="${t#./}"; NORM_TESTS+=("$t")
done
TESTS_BROWSER=("${NORM_TESTS[@]}")
riga(){ echo "$1" | tee -a "$OUT"; }
# UN COLLAUDO INTERROTTO NON DEVE SOMIGLIARE A UN COLLAUDO VERDE (8 dicembre 2026).
# MISURATO: un giro e' finito a meta' (31 passi su 64, senza app_browser), ha scritto solo
# spunte verdi e NON ha scritto la riga finale "Falliti:", uscendo con codice 0. Chi legge il
# rapporto vede una fila di verdi e lo prende per un verde. Il guardiano del push non ci casca
# (`guardia_git.py` pretende la stringa letterale "Falliti: 0"), ma una persona si'.
# Ora qualunque uscita che non sia la fine naturale lascia scritto che il giro NON e' completo.
# LA FINESTRA DI MT5 RESTA GIU' (8 dicembre 2026, chiesto dal proprietario).
# A ogni passo che tocca il ponte, `mt5.initialize()` sul terminale gia' aperto porta MT5 in
# primo piano e copre quello che la persona sta facendo. I banchi non c'entrano: usano un
# MetaTrader5 finto. Per questo non basta ridurla una volta: un guardiano la rimette giu'
# ogni volta che risale, per tutta la durata del giro. Ridotta a ICONA, non nascosta: resta
# nella barra delle applicazioni e un clic la riporta su.
# UN COLLAUDO ALLA VOLTA (9 dicembre 2026). Il 9 dicembre due collaudi - il mio e quello di
# OpenCode - sono partiti insieme e hanno scritto sullo STESSO laboratorio/risultati/ultimo.md:
# il rapporto conteneva due intestazioni e due righe «Falliti:», una verde e una rossa. La
# pubblicazione si decide da quella riga, quindi un rapporto con due esiti e' peggio di nessun
# rapporto. Da qui il lucchetto: il secondo collaudo si rifiuta di partire.
#
# IL LUCCHETTO SI MISURA SULL'ETA', NON SUL PROCESSO (misurato lo stesso giorno): il primo
# tentativo guardava `kill -0 $pid`, e su Windows, da Git Bash, un PID che viene da Python o
# da un altro ambiente non risponde MAI. Risultato: lo script leggeva ogni lucchetto come
# morto e partiva comunque. L'eta' invece si legge sempre. Un collaudo intero sta sotto l'ora
# e mezza, quindi un lucchetto piu' vecchio di TETTO_LUCCHETTO_MIN e' avanzo di un collaudo
# morto male e si prende.
LOCK="$R/collaudo.lock"
TETTO_LUCCHETTO_MIN=${FBL_TETTO_LUCCHETTO_MIN:-95}
if ! mkdir "$LOCK" 2>/dev/null; then
  _eta_min=$(find "$LOCK" -maxdepth 0 -mmin "+$TETTO_LUCCHETTO_MIN" 2>/dev/null | head -1)
  if [ -z "$_eta_min" ]; then
    echo "COLLAUDO GIA' IN CORSO (lucchetto $LOCK, meno di $TETTO_LUCCHETTO_MIN minuti)." >&2
    echo "Non ne parte un secondo: il rapporto $OUT e' uno solo e due collaudi lo mischiano." >&2
    echo "Se sei sicuro che non giri nessuno: rmdir -r \"$LOCK\" e rilancia." >&2
    exit 2
  fi
  echo "Lucchetto piu' vecchio di $TETTO_LUCCHETTO_MIN minuti: avanzo di un collaudo morto, lo riprendo." >&2
  rm -rf "$LOCK" && mkdir "$LOCK" || { echo "Non riesco a prendere il lucchetto $LOCK" >&2; exit 2; }
fi
echo $$ > "$LOCK/pid"

_GUARDIANO_MT5=""
if [ -z "${CI:-}" ] && command -v python >/dev/null 2>&1; then
  python laboratorio/strumenti/mt5_finestra.py sorveglia --secondi 5400 >/dev/null 2>&1 &
  _GUARDIANO_MT5=$!
fi

_FINE_REGOLARE=0
_chiusura(){
  local esito=$?
  [ -n "$_GUARDIANO_MT5" ] && kill "$_GUARDIANO_MT5" 2>/dev/null
  [ -n "${LOCK:-}" ] && rm -rf "$LOCK" 2>/dev/null
  if [ "$_FINE_REGOLARE" -eq 0 ]; then
    echo "" >> "$OUT"
    echo "Falliti: COLLAUDO INTERROTTO (uscita $esito) - questo rapporto NON e' completo e NON vale per la pubblicazione." >> "$OUT"
  fi
}
trap _chiusura EXIT
passo(){ # nome, comando...
  local nome="$1"; shift
  if [ "$MIRATO" -eq 1 ] && ! gruppo_attivo "$GRUPPO_CORRENTE"; then
    riga "- ~ $nome (saltato: mirato, gruppo $GRUPPO_CORRENTE)"
    return 0
  fi
  # Quanto ci mette ogni passo finisce nel riassunto: il problema si deve vedere PRIMA che diventi
  # un collaudo annullato (vedi il commento su app_browser piu' sotto).
  local t0=$SECONDS
  if "$@" > "$R/$nome.log" 2>&1; then riga "- ✅ $nome ($((SECONDS-t0))s)"; else
    riga "- ❌ $nome ($((SECONDS-t0))s, vedi risultati/$nome.log)"; FALLITI=$((FALLITI+1))
    # Il dettaglio va anche a schermo: su GitHub il log del flusso e' l'unico posto dove si legge subito.
    echo "----- ultime righe di $nome.log -----" >&2; tail -40 "$R/$nome.log" >&2; echo "-----" >&2
    # QUALI test sono falliti, per nome. Misurato il 18 ottobre 2026: la run di GitHub
    # 39063565232 e' caduta con 1 test su 506 e il log visibile NON conteneva il "not ok"
    # (GitHub tronca i log lunghi in fondo): senza queste righe un collaudo rosso non
    # dice mai il nome del colpevole, e bisogna indovinare. Qui il log completo c'e'.
    if grep -qE '^[[:space:]]*not ok ' "$R/$nome.log" 2>/dev/null; then
      echo "----- test falliti in $nome.log -----" >&2
      grep -E '^[[:space:]]*not ok ' "$R/$nome.log" | head -30 >&2
      echo "-----" >&2
    fi
  fi
}
# Quale Python usare. Su Linux e su GitHub e' python3 e finisce qui. Su Windows python3 puo'
# essere il segnaposto del Microsoft Store, un interprete diverso da quello con le librerie: in
# quel caso si prova python e poi py, e si prende il primo che ha pytest.
PY=python3
if ! "$PY" -c "import pytest" >/dev/null 2>&1; then
  for _c in python py; do
    if command -v "$_c" >/dev/null 2>&1 && "$_c" -c "import pytest" >/dev/null 2>&1; then PY="$_c"; break; fi
  done
fi

: > "$OUT"
if [ "$MIRATO" -eq 1 ]; then
  riga "# Collaudo MIRATO $(date -u '+%Y-%m-%d %H:%M') UTC - commit $(git rev-parse --short HEAD 2>/dev/null) - gruppi: $GRUPPI_ATTIVI - saltati: ${GRUPPI_SALTATI:-nessuno}"
  riga "# Non vale per la pubblicazione: il rapporto completo resta in laboratorio/risultati/ultimo.md."
elif [ "$VELOCE" -eq 1 ]; then
  riga "# Collaudo VELOCE $(date -u '+%Y-%m-%d %H:%M') UTC - commit $(git rev-parse --short HEAD 2>/dev/null)"
  riga "# Non vale per la pubblicazione: lanciare bash laboratorio/collauda.sh completo."
else
  riga "# Collaudo $(date -u '+%Y-%m-%d %H:%M') UTC - commit $(git rev-parse --short HEAD 2>/dev/null)"
fi
riga ""
GRUPPO_CORRENTE="APP"
passo sintassi_app node laboratorio/strumenti/sintassi_app.mjs
passo versione_sw bash -c 'grep -q "forex-backtest-lab-v[0-9][0-9.]*\"" sw.js'
# LA VERSIONE DENTRO app.html DEVE COMBACIARE CON QUELLA DI sw.js (13 novembre 2026).
# Per trentuno versioni `const FBL_VERSIONE` e' rimasta a 2.2.12 mentre sw.js saliva: il
# pannello prestazioni e il pannello «che versione sto usando» - che esiste APPOSTA per
# capire quale copia gira - stampavano un numero falso. Non ha rotto l'aggiornamento (il
# ponte legge sw.js), ha rotto la DIAGNOSI: ci sono volute due ore per scoprire che il
# proprietario era aggiornato e il numero no.
#
# CORREZIONE MISURATA L'8 DICEMBRE 2026: la riga sopra («non ha rotto l'aggiornamento»)
# era FALSA, e per quattro giorni ha coperto il difetto peggiore del progetto.
# bridge.py, in `percorso_app()` (regola scritta il 9 novembre 2026), confronta
# FBL_VERSIONE di app.html con la versione di sw.js: se NON combaciano serve la copia
# CONGELATA dentro l'eseguibile e butta via tutta la cartella app_aggiornata/.
# Misura dell'8 dicembre 2026: FBL_VERSIONE=2.2.185 contro CACHE_NAME=2.2.205,
# divergenti dal commit 4b21a1e (4 dicembre). /health rispondeva
# {"versione":"2.2.202","da":"copia installata"} mentre app_aggiornata/ conteneva la
# 2.2.204. Conseguenza: ogni correzione ad app.html dal 4 dicembre - comprese le due
# cure al salvataggio delle impostazioni del bot (2 e 7 dicembre) e i profili di
# rischio P0-3 - NON e' mai arrivata all'app in esecuzione. Da qui il difetto
# segnalato dal proprietario: «le impostazioni del bot non si salvano». La copia sul
# ponte era ferma al 2026-12-02T20:07:23Z e senza i blocchi `conto`,
# `profilo_rischio` e `chiusuraAutomatica`, che il codice del 2.2.202 non scrive.
#
# E QUESTA GUARDIA NON L'HA VISTO. Il motivo, misurato: la sostituzione di sed non era
# `la backreference di sed (barra rovesciata, uno)` ma il BYTE DI CONTROLLO 0x01, finito nel file per un incidente di scrittura.
# Cosi' SW e APP valevano entrambi quel byte, erano sempre uguali e il passo era VERDE
# A VUOTO da sempre (laboratorio/risultati/ultimo.md del commit 7b25e29:
# «- OK versione_app_html (0s)» con app.html a 2.2.185 e sw.js a 2.2.204).
# LEZIONE: un passo di collaudo che non e' mai stato visto fallire non e' una guardia,
# e' una decorazione. Ogni guardia nuova si prova in rosso prima di crederle.
passo versione_app_html bash -c '
  SW=$(sed -n "s/.*forex-backtest-lab-v\([0-9.]*\)\".*/\1/p" sw.js | head -1)
  APP=$(sed -n "s/.*const FBL_VERSIONE=.\([0-9.]*\).;.*/\1/p" app.html | head -1)
  if [ "$SW" != "$APP" ]; then
    echo "sw.js dice $SW ma app.html dice $APP: la versione stampata dai pannelli sarebbe falsa"
    exit 1
  fi'
if [ "$VELOCE" -eq 0 ]; then
  GRUPPO_CORRENTE="PONTE"
  passo collaudo_lucchetto "$PY" -m pytest -q laboratorio/test_collaudo_lucchetto.py
  passo ponte_python "$PY" -m pytest -q laboratorio/ponte
  GRUPPO_CORRENTE="SEGNALI"
  passo interprete_segnali bash -c 'cd installer_build/build/segnali_telegram && "$0" test_parser.py && "$0" test_formati_reali.py && "$0" test_syntra_audcad.py && "$0" test_accesso.py && "$0" test_accesso_numero.py && "$0" test_accesso_senza_premere.py && "$0" test_credenziali.py && "$0" test_sale_seguite.py' "$PY"
  # MISURATO 1/12/2026: il custode dei processi essenziali (laboratorio/ricerca_strategie/
  # custode_processi_test.py) e il selftest del motore ICT (analista_ict.py --selftest) non
  # erano mai eseguiti dal collaudo: nessun 'pytest laboratorio/ricerca_strategie' esisteva
  # qui. Solo questi due, non tutta la cartella (centinaia di script di ricerca, molti con
  # rete vera/durata lunga, non adatti a girare nel collaudo).
  GRUPPO_CORRENTE="MOTORE"
  passo custode_processi "$PY" -m pytest -q laboratorio/ricerca_strategie/custode_processi_test.py
  passo sentinella_sistema "$PY" -m pytest -q laboratorio/ricerca_strategie/sentinella_sistema_test.py
  passo analista_ict_selftest "$PY" laboratorio/ricerca_strategie/analista_ict.py --selftest
  passo posizioni_opposte "$PY" -m pytest -q laboratorio/ricerca_strategie/posizioni_opposte_test.py
  passo tetto_giornaliero_zero "$PY" -m pytest -q laboratorio/ricerca_strategie/tetto_giornaliero_zero_test.py
  passo impostazioni_bot_nel_motore "$PY" -m pytest -q laboratorio/ricerca_strategie/impostazioni_bot_nel_motore_test.py
  passo profili_rischio_esecutore "$PY" -m pytest -q laboratorio/ricerca_strategie/profili_rischio_esecutore_test.py
  passo esiti_condivisi_fonte "$PY" -m pytest -q laboratorio/ricerca_strategie/esiti_condivisi_dichiara_fonte_test.py
  passo conti_demo_autorizzati "$PY" -m pytest -q laboratorio/ricerca_strategie/conti_demo_autorizzati_test.py
  passo conto_challenge_impostazioni "$PY" -m pytest -q laboratorio/ricerca_strategie/conto_challenge_impostazioni_test.py
  # Il pip che la gestione delle uscite non conosceva: senza manifesto era {} per TUTTI gli
  # asset, quindi soglia di rumore 0 (ogni oscillazione = struttura rotta) e break-even
  # esattamente sull apertura. Misurato l 8 dicembre 2026: 421 decisioni di chiusura contro
  # 5 break-even e 6 trailing in un giorno.
  passo pip_convenzione_uscite "$PY" -m pytest -q laboratorio/ricerca_strategie/pip_convenzione_uscite_test.py
  # Il nome della strategia deve essere lo STESSO da tutte e due le implementazioni (app e
  # Python): e' il banco che impedisce al difetto "market" di tornare. Vedi il file.
  passo strategia_nome_incrociato "$PY" -m pytest -q laboratorio/ricerca_strategie/strategia_nome_incrociato_test.py
  # MFE/MAE dalle candele M1: tiene fermi i tre difetti misurati il 9 dicembre 2026 su 816
  # posizioni del broker. Uno: la finestra chiesta al feed va ARROTONDATA al minuto e si
  # accetta per COPERTURA (prima candela <= apertura, ultima >= chiusura), non per
  # allineamento, altrimenti 9 trade davano MFE o MAE NEGATIVO, che per una distanza e'
  # impossibile. Due: si contano solo le candele DENTRO la vita del trade, e la candela che
  # INIZIA alla chiusura non entra (43 trade chiudono su un multiplo esatto di 60 secondi e
  # avevano l'MFE gonfiato). Tre: il feed duplica una candela ogni 1440 righe, al confine del
  # blocco di un giorno, quindi si deduplica e nessun trade puo' avere piu' candele del
  # massimo teorico.
  passo mfe_mae_m1 "$PY" -m pytest -q laboratorio/ricerca_strategie/mfe_mae_m1_test.py
  # La didascalia di un trade si scrive SOLO con i dati registrati: ogni numero che compare
  # deve stare in un campo del record, e quello che manca si dichiara mancante. Mai una
  # causa inventata ("chiusa per paura"): quella e' una storia, non una misura.
  passo didascalia_trade "$PY" -m pytest -q laboratorio/ricerca_strategie/didascalia_trade_test.py
  # Le misure per A2 (l'arbitro apri/non-apri/attendi): soglie e percorsi misurati sugli 816
  # trade della baseline, con N dichiarato a ogni numero e i casi N<30 scritti "non dato"
  # invece di un numero che nessuno puo' fidarsi.
  passo a2_misure "$PY" -m pytest -q laboratorio/ricerca_strategie/a2_misure_test.py
  passo popolazione_chiuse "$PY" -m pytest -q laboratorio/ricerca_strategie/test_popolazione_chiuse.py
  passo esiti_contesto "$PY" -m pytest -q laboratorio/ricerca_strategie/test_analisi_esiti_contesto.py
  passo congela_baseline_p0_5 "$PY" -m pytest -q laboratorio/ricerca_strategie/test_congela_baseline_p0_5.py
  # Il break-even che non chiude piu a zero euro: il pareggio NETTO copre la commissione
  # misurata (XAUUSD 5,18 pip, dove il margine vecchio era 0,1 pip) e sopra quello sta un
  # guadagno dichiarato. La valuta di QUOTAZIONE decide il cambio: su USDJPY sbagliarla
  # darebbe un pareggio centosessanta volte piu piccolo, senza nessun errore.
  passo costi_uscita_break_even "$PY" -m pytest -q laboratorio/ricerca_strategie/costi_uscita_test.py
  # Una posizione ANCORA APERTA non deve ricevere WIN/LOSS/BE: misurato da OpenCode l'8
  # dicembre 2026 che nel file generato 28 posizioni aperte su 50 erano etichettate
  # WIN=13 LOSS=15, cioe' il win rate si calcolava su trade non finiti.
  passo ml_esito_posizione_aperta "$PY" -m pytest -q laboratorio/ricerca_strategie/test_ml_post_trade_esito_aperta.py
  # La seconda verifica (REGOLE.md 2.2). ISOLATO: lavora su una copia temporanea della board,
  # quindi il suo esito non cambia quando qualcuno chiude un task.
  GRUPPO_CORRENTE="SQUADRA"
  passo squadra_seconda_verifica "$PY" -I cervello/SQUADRA/test_verifica_cc.py
  # Lo strumento della squadra. Stava fuori dal giro perche' l'8 dicembre 2026 andava da
  # 18/18 a 6 falliti su 18 solo perche' un task passava a "fatto": leggeva la board VERA.
  # Ora e' isolato (tempfile.mkdtemp + --radice) e misurato 18/18 con la board in questo
  # stato, quindi entra: un banco che non gira non protegge niente.
  passo squadra_strumento "$PY" -I cervello/SQUADRA/test_squadra.py
  # Il risvegliatore: se si rompe, la squadra torna muta e nessuno se ne accorge, perche'
  # una bacheca che nessuno legge non da' errori. Il banco NON lancia OpenCode: legge il
  # formato della bacheca vera, il segnalibro e il percorso del CLI.
  passo risvegliatore_squadra "$PY" -I cervello/SQUADRA/test_risvegliatore.py
  GRUPPO_CORRENTE="MOTORE"
  passo choch_detector "$PY" -m pytest -q laboratorio/ricerca_strategie/choch_detector_test.py
  passo analista_ict_loop "$PY" -m pytest -q laboratorio/ricerca_strategie/analista_ict_loop_test.py
  passo motore_apprendimento_selftest "$PY" laboratorio/ricerca_strategie/motore_apprendimento.py --selftest
  passo motore_apprendimento_esecutore "$PY" -m pytest -q laboratorio/ricerca_strategie/motore_apprendimento_test.py
  passo motore_apprendimento_versioni "$PY" -m pytest -q laboratorio/ricerca_strategie/motore_apprendimento_versioni_test.py
  # Aggiunti il 4 dicembre 2026: le cure della notte (anti-doppione §12, registro esiti,
  # controllo posizioni, confidenza, ciclo di apprendimento) avevano i loro banchi ma il
  # collaudo non li eseguiva: una cura verde in locale e invisibile su GitHub non e' verde.
  passo monitor_live_opportunita "$PY" -m pytest -q laboratorio/ricerca_strategie/monitor_live_opportunita_test.py
  passo ponte_analista_opportunita "$PY" -m pytest -q laboratorio/ricerca_strategie/ponte_analista_opportunita_test.py
  passo una_posizione_per_strategia "$PY" -m pytest -q laboratorio/ricerca_strategie/una_posizione_test.py
  passo controllo_posizioni "$PY" -m pytest -q laboratorio/ricerca_strategie/controllo_posizioni_test.py laboratorio/ricerca_strategie/controllo_posizioni_chiusura_automatica_test.py laboratorio/ricerca_strategie/break_even_trailing_test.py
  passo sizing_rischio "$PY" -m pytest -q laboratorio/ricerca_strategie/sizing_rischio_test.py
  passo esecutore_demo_live "$PY" -m pytest -q laboratorio/ricerca_strategie/esecutore_demo_test.py
  passo confidenza_progressiva "$PY" -m pytest -q laboratorio/ricerca_strategie/confidenza_progressiva_test.py
  passo regole_challenge "$PY" -m pytest -q laboratorio/ricerca_strategie/regole_challenge_test.py laboratorio/ricerca_strategie/regole_challenge_integrazione_test.py
  passo cervello_decisioni "$PY" -m pytest -q laboratorio/ricerca_strategie/cervello_decisioni_test.py laboratorio/ricerca_strategie/cervello_esecutore_integrazione_test.py
  passo normalizza_record_apprendimento "$PY" -m pytest -q laboratorio/ricerca_strategie/normalizza_record_apprendimento_test.py
  passo motorello_appreso_cambia_decisione "$PY" -m pytest -q laboratorio/ricerca_strategie/motorello_appreso_cambia_decisione_test.py
  passo dxy_conferma "$PY" -m pytest -q laboratorio/ricerca_strategie/dxy_conferma_test.py
  passo magazzino_candele "$PY" -m pytest -q laboratorio/ricerca_strategie/magazzino_candele_test.py
  # Punto 13 della scaletta: sessioni e orari. La fonte unica (sessioni_mercato.py)
  # sostituisce quattro definizioni divergenti e la conversione Roma/UTC fissa
  # (sfasata di un'ora in estate). Il banco misura il comportamento: le stesse ore
  # di Roma danno finestre UTC diverse in CET e CEST, il pannello viene convertito
  # DST-aware, i quattro agenti di ricerca leggono la stessa tavola.
  passo sessioni_mercato "$PY" -m pytest -q laboratorio/ricerca_strategie/sessioni_mercato_test.py
  # Banco del collaudo mirato (legge lo script, non lancia collaudi).
  passo collaudo_mirato "$PY" -m pytest -q laboratorio/test_collaudo_mirato.py
else
  riga "- ~ ponte_python (saltato: --veloce)"
  riga "- ~ interprete_segnali (saltato: --veloce)"
  riga "- ~ custode_processi (saltato: --veloce)"
  riga "- ~ sentinella_sistema (saltato: --veloce)"
  riga "- ~ analista_ict_selftest (saltato: --veloce)"
  riga "- ~ posizioni_opposte (saltato: --veloce)"
  riga "- ~ tetto_giornaliero_zero (saltato: --veloce)"
  riga "- ~ impostazioni_bot_nel_motore (saltato: --veloce)"
  riga "- ~ choch_detector (saltato: --veloce)"
  riga "- ~ analista_ict_loop (saltato: --veloce)"
fi
# I TEST DEL BROWSER GIRANO IN PARALLELO, quattro file per volta.
#
# Erano a --test-concurrency=1 dal primo giorno del laboratorio, senza una ragione scritta da
# nessuna parte. Nel frattempo sono diventati 370 in 86 file, e ognuno apre il PROPRIO Chromium e
# aspetta 2,5 secondi fissi che l'app sia pronta: in fila fanno ~18 minuti, di cui ~15 passati solo
# ad aspettare. Il 14 ottobre 2026 il collaudo su GitHub e' stato ANNULLATO al tetto dei 20 minuti
# a meta' di questo passo: i primi quattro passavano, il quinto veniva troncato.
#
# Si puo' parallelizzare perche' i test sono DAVVERO isolati: ognuno lancia un browser suo e una
# pagina sua (vedi apriApp in app/aiuti.mjs), quindi non condividono ne' stato, ne' memoria del
# browser, ne' file. Misurato PRIMA di cambiarlo: 370 test, 0 falliti, 5 minuti e 25 invece di 18.
# node:test parallelizza per FILE (un processo ciascuno); dentro un file i test restano in fila.
# QUANTI IN PARALLELO LO DICE LA MACCHINA, NON UN NUMERO SCRITTO A MANO (19 novembre 2026).
#
# SEGNALATO dal proprietario: «e' diventato un impazzimento, devo aspettare sempre 30 minuti per
# pubblicare una modifica». MISURATO sul suo PC: 4 in parallelo su una macchina con 14 processori
# usavano meno di un terzo della macchina, e il blocco durava ~24 minuti; con 10 in parallelo lo
# stesso blocco ha chiuso in 10 minuti e 27 secondi.
#
# Qui il numero si calcola: tanti quanti i processori, con un tetto di 10 (oltre, su questi test
# che aprono un Chromium ciascuno, si comincia a pagare in memoria invece di guadagnare tempo) e
# un minimo di 2. Sul runner di GitHub, che di processori ne ha quattro, resta 4 come prima:
# li' il collaudo non si salva con il parallelismo ma con il tetto di tempo del flusso, che per
# questo e' stato portato da 30 a 60 minuti (vedi .github/workflows/collaudo.yml).
PARALLELI=$(nproc 2>/dev/null || echo 4)
[ "$PARALLELI" -gt 10 ] && PARALLELI=10
[ "$PARALLELI" -lt 2 ] && PARALLELI=2
# UN COLLAUDO APPESO NON DEVE RESTARE APPESO (19 novembre 2026).
#
# MISURATO: il giro lanciato alle 02:50 si e' fermato dentro questo passo e ci e' rimasto
# UNDICI ORE - l'ultimo banco scritto nel log era delle 02:57, e alle 13:56 i due processi node
# erano ancora li' con tre secondi di CPU in tutto, piu' tre browser orfani. Il proprietario se
# n'e' accorto prima di me: «sono 668 minuti che sta in esecuzione».
#
# Un collaudo che non finisce non e' ne' verde ne' rosso: non dice niente, e intanto blocca il
# lavoro e lascia processi vivi che rallentano la macchina. Da qui in poi ha un tetto: se lo
# supera, il passo CADE (e si vede nel risultato) invece di restare appeso per sempre.
# 45 minuti sono il triplo abbondante del giro normale, che con i banchi in parallelo sta
# intorno agli 11 minuti: non puo' scattare per lentezza, solo per un blocco vero.
TETTO_BROWSER=${TETTO_BROWSER:-2700}
GRUPPO_CORRENTE="APP"
if [ "$VELOCE" -eq 1 ]; then
  if [ ${#TESTS_BROWSER[@]} -eq 0 ]; then
    riga "- ? app_browser (nessun test selezionato in --veloce; passa file .test.mjs o modifica banchi)"
    FALLITI=$((FALLITI+1))
  else
    # shellcheck disable=SC2086
    TESTI="${TESTS_BROWSER[*]}"
    passo app_browser bash -c "cd laboratorio && timeout --kill-after=30 $TETTO_BROWSER node --test --test-concurrency=$PARALLELI $TESTI"
  fi
else
  passo app_browser bash -c "cd laboratorio && timeout --kill-after=30 $TETTO_BROWSER node --test --test-concurrency=$PARALLELI app/*.test.mjs"
fi
grep -h "AVVISO" "$R"/*.log 2>/dev/null | sort -u | sed 's/^/- ⚠️ /' >> "$OUT"
riga ""
riga "Falliti: $FALLITI"
_FINE_REGOLARE=1
exit $FALLITI
