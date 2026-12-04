<#
    VERIFICA_GESTIONE_PROCESSI.ps1 — controlla i due script di avvio/arresto senza eseguirli.

    Parte 1 (statica): carica i due .ps1 con il parser di PowerShell e guarda l'albero
    sintattico (AST), non il testo grezzo: cosi' i commenti non contano e un controllo
    non puo' essere ingannato da una frase scritta in un commento. Verifica che:
      - entrino $PID e un confronto di esclusione (-ne / -notin / -notcontains);
      - non compaia nessun taskkill ne' l'opzione /IM (lezione 38 del progetto);
      - non compaia il nome del terminale del broker;
      - ferma usi Stop-Process con -Id (uccisione per PID, non per nome);
      - riavvia usi Start-Process con -WindowStyle e -WorkingDirectory, e faccia un GET.

    Parte 2 (dinamica, se PowerShell e' disponibile): lancia i due script in -Simulazione.
    Non viene avviato né fermato nessun processo reale.

    Uso:
        powershell -NoProfile -ExecutionPolicy Bypass -File verifica_gestione_processi.ps1
        powershell -NoProfile -ExecutionPolicy Bypass -File verifica_gestione_processi.ps1 -SenzaProva
#>
[CmdletBinding()]
param(
    [switch]$SenzaProva
)

$ErrorActionPreference = 'Stop'
$cartella = Split-Path -Parent $MyInvocation.MyCommand.Path
$ferma = Join-Path $cartella 'ferma_processi.ps1'
$riavvia = Join-Path $cartella 'riavvia_processi.ps1'
$script:errori = @()
$script:avvisi = @()

function CaricaAST {
    param([string]$Percorso, [string]$Nome)
    if (-not (Test-Path $Percorso)) {
        $script:errori += ('{0}: file mancante.' -f $Nome)
        return $null
    }
    $tokens = $null
    $erroriParsing = $null
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Percorso, [ref]$tokens, [ref]$erroriParsing)
    if ($erroriParsing.Count -gt 0) {
        $messaggi = @($erroriParsing | ForEach-Object { $_.Message }) -join '; '
        $script:errori += ('{0}: errori di sintassi: {1}' -f $Nome, $messaggi)
        return $null
    }
    return $ast
}

function ComandiConNome {
    param($Ast, [string[]]$Nomi)
    return @($Ast.FindAll(
        { param($n) $n -is [System.Management.Automation.Language.CommandAst] -and $n.GetCommandName() -in $Nomi },
        $true))
}

$aFerma = CaricaAST $ferma 'ferma_processi.ps1'
$aRiavvia = CaricaAST $riavvia 'riavvia_processi.ps1'

foreach ($coppia in @(@('ferma_processi.ps1', $aFerma), @('riavvia_processi.ps1', $aRiavvia))) {
    $nome = $coppia[0]
    $ast = $coppia[1]
    if ($null -eq $ast) { continue }

    # 1) $PID deve comparire come variabile e dentro un confronto di esclusione.
    $variabiliPid = @($ast.FindAll(
        { param($n) $n -is [System.Management.Automation.Language.VariableExpressionAst] -and $n.VariablePath.UserPath -eq 'PID' },
        $true))
    if ($variabiliPid.Count -eq 0) {
        $script:errori += ('{0}: manca il riferimento a $PID.' -f $nome)
    }
    $esclusioni = @($ast.FindAll(
        { param($n) $n -is [System.Management.Automation.Language.BinaryExpressionAst] },
        $true) | Where-Object {
            $_.Operator.ToString() -in @('Ine', 'NotIn', 'NotContains') -and $_.Extent.Text -match '\$PID'
        })
    if ($esclusioni.Count -eq 0) {
        $script:errori += ('{0}: $PID non e'' usato in un confronto di esclusione.' -f $nome)
    }

    # 2) Niente uccisione "per nome": ne' taskkill ne' /IM, neppure in una stringa.
    #    I commenti non sono stringhe per il parser, quindi non falsano il controllo.
    $stringhe = @($ast.FindAll(
        { param($n) $n -is [System.Management.Automation.Language.StringConstantExpressionAst] },
        $true) | ForEach-Object { [string]$_.Value })
    if (@($stringhe | Where-Object { $_ -match '(?i)taskkill|/IM' }).Count -gt 0) {
        $script:errori += ('{0}: contiene taskkill oppure /IM.' -f $nome)
    }
    # 3) Il terminale del broker non deve comparire come processo selezionabile.
    if (@($stringhe | Where-Object { $_ -match '(?i)terminal\.exe' }).Count -gt 0) {
        $script:errori += ('{0}: contiene il nome del terminale del broker.' -f $nome)
    }
}

# 4) La whitelist di ferma_processi deve essere COMPLETA: i cinque eseguibili installati.
#    E' un invariante di elenco (quelli che il Setup copia in {app}), non una prova di
#    comportamento — il comportamento lo prova la parte in simulazione piu' sotto. Un exe
#    dimenticato qui resta in piedi con il file vecchio bloccato: l'installazione fallisce.
if ($null -ne $aFerma) {
    $stringheFerma = @($aFerma.FindAll(
        { param($n) $n -is [System.Management.Automation.Language.StringConstantExpressionAst] },
        $true) | ForEach-Object { [string]$_.Value })
    foreach ($eseguibile in @('ForexBacktestLAB.exe', 'ForexBacktestLABDesktop.exe',
                              'Mt5FeedServer.exe', 'Mt5OrderWorker.exe', 'SegnaliBridge.exe')) {
        if (@($stringheFerma | Where-Object { $_ -eq $eseguibile }).Count -eq 0) {
            $script:errori += ('ferma_processi.ps1: la whitelist non contiene {0}.' -f $eseguibile)
        }
    }
    # E deve riconoscere anche gli script python del repository, non solo gli exe.
    if (@($stringheFerma | Where-Object { $_ -match 'ricerca_strategie' }).Count -eq 0) {
        $script:errori += 'ferma_processi.ps1: non cerca gli script python di ricerca_strategie.'
    }
}

# 4b) riavvia_processi deve puntare al servizio e al custode: senza il primo non riparte
#     l'applicazione, senza il secondo non rinascerebbero i 13 processi del laboratorio.
if ($null -ne $aRiavvia) {
    $stringheRiavvia = @($aRiavvia.FindAll(
        { param($n) $n -is [System.Management.Automation.Language.StringConstantExpressionAst] },
        $true) | ForEach-Object { [string]$_.Value })
    if (@($stringheRiavvia | Where-Object { $_ -match 'ForexBacktestLAB\.exe' }).Count -eq 0) {
        $script:errori += 'riavvia_processi.ps1: non avvia il servizio ForexBacktestLAB.exe.'
    }
    if (@($stringheRiavvia | Where-Object { $_ -match 'custode_processi\.py' }).Count -eq 0) {
        $script:errori += 'riavvia_processi.ps1: non avvia il custode custode_processi.py.'
    }
}

# 5) ferma_processi deve uccidere per PID: Stop-Process con parametro -Id.
if ($null -ne $aFerma) {
    $stop = @(ComandiConNome $aFerma @('Stop-Process'))
    if ($stop.Count -eq 0) {
        $script:errori += 'ferma_processi.ps1: non usa Stop-Process.'
    }
    foreach ($comando in $stop) {
        $haId = @($comando.CommandElements | Where-Object {
            $_ -is [System.Management.Automation.Language.CommandParameterAst] -and $_.ParameterName -eq 'Id'
        }).Count -gt 0
        if (-not $haId) {
            $script:errori += 'ferma_processi.ps1: Stop-Process senza -Id (uccisione per PID).'
        }
    }
}

# 5) riavvia_processi deve aprire finestre nascoste nella cartella giusta e usare un GET.
if ($null -ne $aRiavvia) {
    $start = @(ComandiConNome $aRiavvia @('Start-Process'))
    if ($start.Count -eq 0) {
        $script:errori += 'riavvia_processi.ps1: non usa Start-Process.'
    }
    foreach ($comando in $start) {
        $parametri = @($comando.CommandElements | Where-Object {
            $_ -is [System.Management.Automation.Language.CommandParameterAst]
        } | ForEach-Object { $_.ParameterName })
        if ($parametri -notcontains 'WindowStyle') {
            $script:errori += 'riavvia_processi.ps1: Start-Process senza -WindowStyle.'
        }
        if ($parametri -notcontains 'WorkingDirectory') {
            $script:errori += 'riavvia_processi.ps1: Start-Process senza -WorkingDirectory.'
        }
    }
    $get = @(ComandiConNome $aRiavvia @('Invoke-WebRequest', 'Invoke-RestMethod'))
    if ($get.Count -eq 0) {
        $script:errori += 'riavvia_processi.ps1: non fa la verifica HTTP di sola lettura.'
    }
}

# Parte dinamica: prova in simulazione, senza toccare processi veri.
if (-not $SenzaProva) {
    $ps = $null
    foreach ($candidato in @('powershell.exe', 'pwsh')) {
        $trovato = Get-Command $candidato -ErrorAction SilentlyContinue
        if ($trovato) { $ps = $trovato.Source; break }
    }
    if ($null -eq $ps) {
        $script:avvisi += 'PowerShell non disponibile: prova in simulazione saltata.'
    }
    else {
        foreach ($script in @(@($ferma, 'ferma_processi.ps1'), @($riavvia, 'riavvia_processi.ps1'))) {
            $percorso = $script[0]
            $nome = $script[1]
            $uscita = & $ps -NoProfile -ExecutionPolicy Bypass -File $percorso -Simulazione 2>&1 | Out-String
            $codice = $LASTEXITCODE
            Write-Host $uscita
            if ($codice -ne 0) {
                $script:errori += ('{0}: prova in simulazione uscita con codice {1}.' -f $nome, $codice)
            }
            if ($uscita -notmatch 'SIMULAZIONE') {
                $script:errori += ('{0}: la simulazione non ha segnalato la modalita'' simulata.' -f $nome)
            }
            if ($uscita -notmatch ('FINE ' + $nome.Replace('.ps1', ''))) {
                $script:errori += ('{0}: la simulazione non e'' arrivata alla fine.' -f $nome)
            }
        }
    }
}

Write-Host '===== VERIFICA GESTIONE PROCESSI ====='
foreach ($avviso in $script:avvisi) { Write-Host ('AVVISO: ' + $avviso) }
foreach ($errore in $script:errori) { Write-Host ('ERRORE: ' + $errore) }
if ($script:errori.Count -eq 0) {
    Write-Host 'VERIFICA OK'
    exit 0
}
Write-Host ('VERIFICA FALLITA: {0} errori.' -f $script:errori.Count)
exit 1
