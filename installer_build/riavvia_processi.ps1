<#
    RIAVVIA_PROCESSI.ps1 — dopo l'installazione riaccende il programma da zero e verifica.

    Cosa fa:
      1. avvia ForexBacktestLAB.exe (il servizio: a sua volta apre bridge, feed e worker)
         se non e' gia' in esecuzione — la voce [Run] dell'installer lo accende subito dopo
         la copia dei file, e un secondo avvio sarebbe inutile;
      2. avvia custode_processi.py con Python, -WindowStyle Hidden e WorkingDirectory nella
         radice del repository (e' il custode che rimette in piedi i 12 processi);
         se un custode e' gia' vivo non lo avvia due volte;
      3. dopo qualche secondo fa un GET di SOLA LETTURA su http://127.0.0.1:8000/health
         e controlla che il custode sia vivo; stampa un rapporto e lo salva in %TEMP%.

    NON fa: POST, ordini, scritture nei dati, avvio di MT5 (terminale del broker).

    Uso (chiamato da [Run] dell'installer):
        powershell -NoProfile -ExecutionPolicy Bypass -File riavvia_processi.ps1 -AppDir "{app}"
        powershell -NoProfile -ExecutionPolicy Bypass -File riavvia_processi.ps1 -Simulazione
#>
[CmdletBinding()]
param(
    [string]$AppDir = "$env:LOCALAPPDATA\Programs\Forex Backtest LAB",
    [string]$Repo = 'C:\Users\pietro\Documents\GitHub\Forex-Backtest.LAB',
    [string]$Python = 'C:\Python314\python.exe',
    [switch]$Simulazione
)

$ErrorActionPreference = 'Continue'
$script:righe = @()

function Scrivi {
    param([string]$Testo)
    Write-Host $Testo
    $script:righe += $Testo
}

# Stessa difesa di ferma_processi.ps1: non si confonde mai con la propria PowerShell.
function FigliDi {
    param(
        [int]$Padre,
        [object[]]$Tutti
    )
    $coda = [System.Collections.Generic.List[int]]::new()
    $coda.Add($Padre)
    $visitati = @{}
    while ($coda.Count -gt 0) {
        $attuale = $coda[0]
        $coda.RemoveAt(0)
        if ($visitati.ContainsKey($attuale)) { continue }
        $visitati[$attuale] = $true
        foreach ($p in $Tutti) {
            if ($null -eq $p) { continue }
            if ([int]$p.ParentProcessId -ne $attuale) { continue }
            $figlio = [int]$p.ProcessId
            if (-not $visitati.ContainsKey($figlio)) { $coda.Add($figlio) }
        }
    }
    $visitati.Remove($Padre)
    return @($visitati.Keys)
}

function CustodeVivo {
    $tutti = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue)
    $figli = @(FigliDi $PID $tutti)
    $tutti = @($tutti | Where-Object { $_.ProcessId -ne $PID })
    foreach ($p in $tutti) {
        if ($null -eq $p) { continue }
        $id = [int]$p.ProcessId
        if ($figli -contains $id) { continue }
        $nome = [string]$p.Name
        if ($nome -notin @('python.exe', 'pythonw.exe')) { continue }
        if ([string]$p.CommandLine -match 'custode_processi\.py') { return $id }
    }
    return 0
}

# Il servizio e' gia' in esecuzione? Confronta il percorso dell'eseguibile quando e'
# leggibile, altrimenti si accontenta del nome. Serve a NON avviare una seconda istanza:
# la voce [Run] dell'installer accende ForexBacktestLAB.exe subito dopo la copia dei file,
# e un secondo avvio sarebbe inutile (il processo nuovo farebbe piazza pulita del vecchio,
# ma perche' farglielo fare se basta non chiamarlo). Se invece il servizio NON e' vivo -
# perche' quella voce e' saltata, o perche' questo script viene lanciato a mano piu' tardi -
# lo accende questo script, che e' l'unico posto dove sta scritto come si accende.
function ServizioVivo {
    param([string]$Cartella)
    $atteso = Join-Path $Cartella 'ForexBacktestLAB.exe'
    $tutti = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue)
    $figli = @(FigliDi $PID $tutti)
    foreach ($p in $tutti) {
        if ($null -eq $p) { continue }
        $id = [int]$p.ProcessId
        if ($id -eq $PID) { continue }
        if ($figli -contains $id) { continue }
        if ([string]$p.Name -ne 'ForexBacktestLAB.exe') { continue }
        $exe = [string]$p.ExecutablePath
        if ($exe -eq '' -or $exe -eq $atteso) { return $id }
    }
    return 0
}

# Quale Python usare per il custode. Il percorso del proprietario viene per primo; se non
# c'e' (installazione su un PC qualunque) si prova il launcher py.exe e poi python.exe.
# ATTENZIONE (lezione del progetto, capitolo collauda.sh): su Windows un "python.exe"
# trovato nel PATH puo' essere il SEGNAPOSTO del Microsoft Store, che non ha le librerie:
# py.exe e' il lanciatore vero, quindi viene provato prima di python.exe.
function TrovaPython {
    param([string]$Preferito)
    if ((Test-Path $Preferito)) { return $Preferito }
    foreach ($candidato in @('py.exe', 'python.exe')) {
        $trovato = Get-Command $candidato -ErrorAction SilentlyContinue
        if ($trovato) { return $trovato.Source }
    }
    return ''
}

try {
    Scrivi '=== RIAVVIA PROCESSI — Forex Backtest LAB ==='
    if ($Simulazione) {
        Scrivi '=== SIMULAZIONE: nessun processo viene avviato, nessuna richiesta HTTP ==='
    }

    # 1) Il servizio. La voce [Run] dell'installer lo accende gia' subito dopo la copia dei
    #    file: se e' vivo non lo avviciniamo (due avvii farebbero solo piazza pulita l'uno
    #    dell'altro). Se invece NON e' vivo - voce [Run] saltata, o script lanciato a mano
    #    piu' tardi - lo accende lui, con la sua cartella di lavoro e senza finestra.
    $servizio = Join-Path $AppDir 'ForexBacktestLAB.exe'
    if (-not (Test-Path $servizio)) {
        Scrivi ('Servizio non trovato: {0}' -f $servizio)
    }
    else {
        $vivo = ServizioVivo $AppDir
        if ($vivo -ne 0) {
            Scrivi ('Servizio gia'' in esecuzione (PID {0}): non lo avvio una seconda volta.' -f $vivo)
        }
        elseif ($Simulazione) {
            Scrivi ('  [SIM] avvio del servizio: {0}' -f $servizio)
        }
        else {
            try {
                $avviato = Start-Process -FilePath $servizio -WorkingDirectory $AppDir -WindowStyle Hidden -PassThru -ErrorAction Stop
                Scrivi ('Servizio avviato (PID {0}).' -f $avviato.Id)
            }
            catch {
                Scrivi ('ATTENZIONE: avvio del servizio fallito: ' + $_.Exception.Message)
            }
        }
    }

    # 2) Il custode. Senza repository di sviluppo (installazione su un PC qualunque) lo
    #    script non esiste: si salta senza errori, il programma resta comunque funzionante.
    $custode = Join-Path $Repo 'laboratorio\ricerca_strategie\custode_processi.py'
    $pythonUsato = TrovaPython $Python
    if ((Test-Path $custode) -and ($pythonUsato -ne '')) {
        $gidVivo = CustodeVivo
        if ($gidVivo -ne 0) {
            Scrivi ('Custode gia'' vivo (PID {0}): non lo avvio una seconda volta.' -f $gidVivo)
        }
        elseif ($Simulazione) {
            Scrivi ('  [SIM] avvio del custode: {0} {1}' -f $pythonUsato, $custode)
        }
        else {
            try {
                $argomento = '"' + $custode + '"'
                $avviato = Start-Process -FilePath $pythonUsato -ArgumentList $argomento -WorkingDirectory $Repo -WindowStyle Hidden -PassThru -ErrorAction Stop
                Scrivi ('Custode avviato (PID {0}), cartella di lavoro: {1}' -f $avviato.Id, $Repo)
            }
            catch {
                Scrivi ('ATTENZIONE: avvio del custode fallito: ' + $_.Exception.Message)
            }
        }
    }
    elseif (-not (Test-Path $custode)) {
        Scrivi ('Custode non avviato: non trovo lo script in {0} (installazione senza repository di sviluppo: e'' normale).' -f $custode)
    }
    else {
        Scrivi ('Custode non avviato: Python non trovato ne'' nel percorso indicato ne'' nel PATH.')
    }

    # 3) Verifica. GET di sola lettura, con timeout corto e pochi tentativi: non si scrive
    #    niente, non si apre nessuna finestra, non si tocca MT5.
    if ($Simulazione) {
        Scrivi '  [SIM] verifica /health e presenza del custode saltate.'
    }
    else {
        Start-Sleep -Seconds 3
        $codice = 0
        $rispostaOk = $false
        for ($tentativo = 1; $tentativo -le 5; $tentativo++) {
            try {
                $risposta = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/health' -Method Get -TimeoutSec 3 -UseBasicParsing -ErrorAction Stop
                $codice = [int]$risposta.StatusCode
                $rispostaOk = ($codice -eq 200)
                break
            }
            catch {
                Start-Sleep -Seconds 2
            }
        }
        if ($rispostaOk) {
            Scrivi ('Servizio: /health risponde (HTTP {0}).' -f $codice)
        }
        else {
            Scrivi ('ATTENZIONE: servizio: /health non ha risposto (ultimo codice {0}).' -f $codice)
        }

        $custodeDopo = CustodeVivo
        if ($custodeDopo -ne 0) {
            Scrivi ('Custode: vivo (PID {0}).' -f $custodeDopo)
        }
        else {
            Scrivi 'ATTENZIONE: custode: non risulta in esecuzione.'
        }
    }
}
catch {
    Scrivi ('Errore NON bloccante in riavvia_processi: ' + $_.Exception.Message)
}

# Nota onesta, misurata nel codice del ponte e dell'app: SegnaliBridge.exe (il ponte delle
# sale segnali) NON viene riacceso da questo script. Il servizio lo avvia solo su richiesta
# dell'applicazione (/segnali-launch, quando la sezione Telegram si ricollega): dopo un
# aggiornamento si riaccende da solo alla prossima apertura di quella sezione. Mt5OrderWorker
# e Mt5FeedServer invece li riaccende il servizio, quindi sono gia' coperti da qui.
Scrivi 'Nota: SegnaliBridge.exe (ponte dei segnali) si riaccende da solo quando l''app riapre la sezione Telegram.'

Scrivi 'FINE riavvia_processi'
try {
    $log = Join-Path $env:TEMP 'ForexBacktestLAB_riavvia.log'
    $script:righe | Set-Content -Path $log -Encoding UTF8 -ErrorAction Stop
    Write-Host ('Rapporto salvato in ' + $log)
}
catch {
    Write-Host ('Non ho potuto salvare il rapporto: ' + $_.Exception.Message)
}
exit 0
