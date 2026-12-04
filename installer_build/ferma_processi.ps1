<#
    FERMA_PROCESSI.ps1 — chiude TUTTI i processi del programma prima che il Setup copi i file.

    Perche' esiste (4 dicembre 2026): prima l'installer usava `taskkill /F /IM Nome.exe`.
    Lezione 38 del progetto: in modalita' onefile il padre che scompatta i file ha lo STESSO
    nome del figlio e un PID diverso, quindi uccidere "per nome" lascia orfani (e cancella
    le cartelle %TEMP%\_MEI* solo se si chiude l'albero giusto). Qui si uccide SEMPRE per PID.

    Cosa chiude (whitelist, niente di piu'):
      - i cinque eseguibili installati: ForexBacktestLAB.exe, ForexBacktestLABDesktop.exe,
        Mt5FeedServer.exe, Mt5OrderWorker.exe, SegnaliBridge.exe;
      - gli script Python della cartella laboratorio\ricerca_strategie (il custode, i 9 loop
        e i 3 a corsa singola che lui sorveglia): qualunque python.exe/pythonw.exe la cui
        riga di comando contenga quello script.

    Cosa NON tocca: il terminale del broker, i dati (dati/, posizioni, credenziali),
    qualunque altro processo. La selezione e' una whitelist, non un filtro "tutto tranne...".

    TRAPPOLA PAGATA il 4 dicembre: un filtro sulla riga di comando includeva la PROPRIA
    PowerShell (la sua CommandLine conteneva il percorso del repo) e si e' uccisa da sola.
    Qui (1) si filtra anche per nome processo, quindi una PowerShell non puo' mai entrare,
    (2) si escludono $PID e TUTTI i suoi discendenti, (3) non si usa alcun taskkill.

    Fail-safe: se un processo non si ferma lo si segnala, ma lo script esce SEMPRE con 0.
    L'installazione non si blocca mai per colpa di un processo restio.

    Rapporto: l'elenco di cosa e' stato fermato viene salvato in
    %TEMP%\ForexBacktestLAB_ferma.log (l'installer nasconde la finestra e butta l'output).

    Uso:
        powershell -NoProfile -ExecutionPolicy Bypass -File ferma_processi.ps1
        powershell -NoProfile -ExecutionPolicy Bypass -File ferma_processi.ps1 -Simulazione
#>
[CmdletBinding()]
param(
    [switch]$Simulazione
)

$ErrorActionPreference = 'Continue'
# Le righe stampate finiscono anche in un file: l'installer lancia questo script con
# Exec(..., SW_HIDE, ...) e butta via l'output, quindi senza rapporto su file non resterebbe
# nessuna prova di quali processi sono stati fermati (e' la richiesta "stampa quanti e quali").
$script:righe = @()

function Scrivi {
    param([string]$Testo)
    Write-Host $Testo
    $script:righe += $Testo
}

# Discendenti di un PID, seguendo la catena ParentProcessId. Serve a non uccidere se stessi
# o i propri figli anche se la riga di comando contiene il percorso del repository.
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

# Inventario dei processi da fermare, riletto a ogni giro perche' un custode può rinascere.
function ProcessiDaFermare {
    $tutti = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue)
    $figli = @(FigliDi $PID $tutti)
    # Esclusione esplicita di se' stessi; i figli si escludono subito dopo.
    $tutti = @($tutti | Where-Object { $_.ProcessId -ne $PID })

    $eseguibili = @(
        'ForexBacktestLAB.exe',
        'ForexBacktestLABDesktop.exe',
        'Mt5FeedServer.exe',
        'Mt5OrderWorker.exe',
        'SegnaliBridge.exe'
    )
    $python = @('python.exe', 'pythonw.exe')

    $risultato = @()
    foreach ($p in $tutti) {
        if ($null -eq $p) { continue }
        $id = [int]$p.ProcessId
        if ($figli -contains $id) { continue }

        $nome = [string]$p.Name
        $cmd = [string]$p.CommandLine
        $tipo = ''
        if ($eseguibili -contains $nome) {
            $tipo = 'eseguibile'
        }
        elseif ($python -contains $nome) {
            if ($cmd -match 'laboratorio[\\/]ricerca_strategie[\\/][^\s"]+\.py') {
                $tipo = 'python'
            }
        }
        if ($tipo -ne '') {
            $risultato += [pscustomobject]@{
                Id   = $id
                Nome = $nome
                Tipo = $tipo
                Riga = $cmd
            }
        }
    }
    return $risultato
}

try {
    Scrivi '=== FERMA PROCESSI — Forex Backtest LAB ==='
    if ($Simulazione) {
        Scrivi '=== SIMULAZIONE: nessun processo viene fermato ==='
        $presenti = @(ProcessiDaFermare)
        if ($presenti.Count -eq 0) {
            Scrivi '  Nessun processo del programma trovato.'
        }
        foreach ($p in $presenti) {
            Scrivi ('  [SIM] {0} (PID {1}, {2})' -f $p.Nome, $p.Id, $p.Tipo)
        }
    }
    else {
        $fermati = @{}
        for ($giro = 1; $giro -le 3; $giro++) {
            $presenti = @(ProcessiDaFermare)
            if ($presenti.Count -eq 0) { break }
            # Prima gli eseguibili (muore il custode dentro il ponte), poi i Python.
            $ordinati = @($presenti | Where-Object { $_.Tipo -eq 'eseguibile' }) +
                        @($presenti | Where-Object { $_.Tipo -ne 'eseguibile' })
            foreach ($p in $ordinati) {
                try {
                    Stop-Process -Id $p.Id -Force -ErrorAction Stop
                    $fermati[$p.Id] = $p
                }
                catch {
                    Scrivi ('  ATTENZIONE: PID {0} ({1}) non si e'' fermato: {2}' -f $p.Id, $p.Nome, $_.Exception.Message)
                }
            }
            Start-Sleep -Milliseconds 400
        }

        # Attesa che escano davvero: Stop-Process chiede la chiusura, non aspetta la fine.
        for ($attesa = 1; $attesa -le 10; $attesa++) {
            $rimasto = @(ProcessiDaFermare)
            if ($rimasto.Count -eq 0) { break }
            Start-Sleep -Milliseconds 300
        }
        $rimasto = @(ProcessiDaFermare)

        Scrivi ('Processi fermati: {0}' -f $fermati.Count)
        foreach ($id in @($fermati.Keys | Sort-Object)) {
            $p = $fermati[$id]
            Scrivi ('  - {0} (PID {1}, {2})' -f $p.Nome, $p.Id, $p.Tipo)
        }
        if ($rimasto.Count -gt 0) {
            Scrivi 'ATTENZIONE: sono rimasti in piedi (l''installazione continua comunque):'
            foreach ($p in $rimasto) {
                Scrivi ('  - {0} (PID {1}, {2})' -f $p.Nome, $p.Id, $p.Tipo)
            }
        }
        else {
            Scrivi 'Nessun processo del programma e'' rimasto in piedi.'
        }
    }
}
catch {
    Scrivi ('Errore NON bloccante in ferma_processi: ' + $_.Exception.Message)
}

Scrivi 'FINE ferma_processi'

# Rapporto su file, in %TEMP% (mai dentro i dati del programma). Stessa cartella usata da
# riavvia_processi.ps1, cosi' i due rapporti stanno uno accanto all'altro.
try {
    $log = Join-Path $env:TEMP 'ForexBacktestLAB_ferma.log'
    $script:righe | Set-Content -Path $log -Encoding UTF8 -ErrorAction Stop
    Write-Host ('Rapporto salvato in ' + $log)
}
catch {
    Write-Host ('Non ho potuto salvare il rapporto: ' + $_.Exception.Message)
}
exit 0
