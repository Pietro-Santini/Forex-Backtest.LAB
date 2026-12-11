#!/usr/bin/env python3
"""Ferma i comandi git pericolosi (cervello/REGOLE.md).

Gira in due modi (stessa logica, due ingressi):
- hook di Claude Code (PreToolUse su Bash): riceve su stdin il JSON del tool.
- hook git nativo `pre-push` (core.hooksPath=.githooks): riceve su stdin le ref
  "<locale> <sha> <remota> <sha>" e blocca il push verso main senza collaudo verde.

Pubblicare su main e' permesso (decisione del proprietario, 6 ottobre 2026) SOLO con il collaudo
verde da meno di 30 minuti: laboratorio/risultati/ultimo.md deve dire "Falliti: 0".
Si controlla solo un vero comando "git push" (non il testo dentro echo o file).
"""
import json, os, re, subprocess, sys, time


def cache_name_non_alzato(radice):
    """Messaggio di blocco se app.html cambia ma sw.js tiene lo stesso CACHE_NAME; altrimenti None.

    CACHE_NAME e' l'unica cosa che costringe telefoni e tablet a buttare via la copia in cache e
    riprendere i file nuovi. Pubblicare un app.html senza alzarlo vuol dire che la correzione non
    arriva a chi ha gia' aperto l'app, e SENZA nessun errore visibile: per chi l'ha scritta "non
    funziona", mentre in realta' non e' mai arrivata al browser. E' scritto in cervello/REGOLE.md e
    in trenta righe di commento dentro sw.js — segno che e' gia' stato dimenticato.
    """
    def git(*args):
        """Esegue git leggendo l'uscita come UTF-8.

        Senza `encoding` espliciti, su Windows Python decodifica con la codifica locale (cp1252) e
        su app.html scoppia dentro un thread di lettura: l'eccezione non arriva qui, il risultato
        resta vuoto e il controllo non blocca mai. Un controllo che fallisce in silenzio e' peggio
        di un controllo assente, perche' si crede di essere protetti.
        """
        try:
            return subprocess.run(["git"] + list(args), cwd=radice, capture_output=True,
                                  encoding="utf-8", errors="replace", timeout=25)
        except Exception:
            return None

    def nome_cache(testo):
        if not testo:
            return None
        m = re.search(r'CACHE_NAME\s*=\s*"([^"]+)"', testo)
        return m.group(1) if m else None

    # Si chiede a git se app.html differisce, invece di leggere e confrontare 4 MB: piu' veloce, e
    # nessun problema di codifica. Senza riferimento (niente rete, repo appena clonato) non si
    # blocca: un controllo che non puo' sapere non deve fermare il lavoro.
    rif = git("rev-parse", "--verify", "--quiet", "origin/main")
    if not rif or rif.returncode != 0:
        return None
    diverso = git("diff", "--quiet", "origin/main", "--", "app.html")
    if diverso is None or diverso.returncode == 0:
        return None                 # app.html non cambia: il CACHE_NAME puo' restare com'e'

    try:
        with open(os.path.join(radice, "sw.js"), encoding="utf-8", newline="") as f:
            sw_locale = f.read()
    except OSError:
        return None
    pubblicato_sw = git("show", "origin/main:sw.js")
    adesso = nome_cache(sw_locale)
    prima = nome_cache(pubblicato_sw.stdout if pubblicato_sw and pubblicato_sw.returncode == 0 else None)
    if adesso and prima and adesso == prima:
        return ("Bloccato: app.html cambia ma sw.js ha ancora lo stesso CACHE_NAME (%s).\n"
                "Senza un numero nuovo, telefoni e tablet continuano a usare la copia in cache: la "
                "correzione non arriva a nessuno, e non lo segnala nessun errore.\n"
                "Alza di uno il numero in sw.js e riprova. Regola: cervello/REGOLE.md." % adesso)
    return None


try:
    raw = sys.stdin.read()
except Exception:
    sys.exit(0)

cmd = ""
# Modo 1: hook Claude Code (JSON con tool_input.command)
try:
    data = json.loads(raw)
    cmd = (data.get("tool_input") or {}).get("command") or ""
except Exception:
    # Modo 2: hook git nativo `pre-push` (stdin: "local_ref local_sha remote_ref remote_sha").
    # Blocca solo il push verso main: i flag --force/--hard sono coperti dal modo Claude.
    for line in raw.splitlines():
        parti = line.split()
        if len(parti) >= 4 and parti[2] == "refs/heads/main":
            cmd = "git push origin main"
            break
    if not cmd:
        sys.exit(0)

# Solo i comandi che iniziano davvero con git (anche dopo && ; |): il testo dentro echo,
# heredoc o stringhe non e' un push.
comandi = [c.strip() for c in re.split(r"&&|\|\||;|\n", cmd)]
git_veri = [c for c in comandi if re.match(r"^(sudo\s+)?git\s", c)]

for c in git_veri:
    if re.match(r"^(sudo\s+)?git\s+push\b.*(\s--force(-with-lease)?\b|\s-f\b)", c):
        print("Bloccato (niente push forzati). Vedi cervello/REGOLE.md.", file=sys.stderr)
        sys.exit(2)
    if re.match(r"^(sudo\s+)?git\s+reset\s+--hard", c):
        print("Bloccato (niente reset --hard: si perdono modifiche). Vedi cervello/REGOLE.md.", file=sys.stderr)
        sys.exit(2)
    if re.match(r"^(sudo\s+)?git\s+push\b", c) and re.search(r"(\s|:)main\b", c):
        radice = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
        f = os.path.join(radice, "laboratorio", "risultati", "ultimo.md")
        try:
            contenuto = open(f, encoding="utf-8").read()
            verde = "Falliti: 0" in contenuto and time.time() - os.path.getmtime(f) < 1800 and "Collaudo VELOCE" not in contenuto
        except OSError:
            verde = False
        if not verde:
            print("Bloccato: su main si pubblica solo con il collaudo COMPLETO verde da meno di 30 minuti. "
                  "Il collaudo --veloce non vale per la pubblicazione. "
                  "Lancia prima: bash laboratorio/collauda.sh", file=sys.stderr)
            sys.exit(2)
        # Conta anche il collaudo di GitHub: locale verde + GitHub rosso/ignoto = non pubblicare.
        #
        # PERCHE' SI CERCA PER SHA E NON PIU' CON "--branch main" (misurato il 10-11 dicembre
        # 2026): filtrare per branch main guarda l'ultimo run GIA' REGISTRATO su main, non il
        # commit che si sta per pubblicare. Se quell'ultimo run e' rosso (una volta pubblicato un
        # difetto), il blocco resta un uovo-e-gallina: nessun push su main puo' mai produrre un
        # run verde su main, perche' il push stesso viene bloccato prima di partire. Il commit da
        # pubblicare puo' benissimo avere gia' un run verde su un ALTRO ref (un ramo, una PR): e'
        # lo stesso identico sha, quindi lo stesso identico collaudo. Si cerca quindi lo sha di
        # HEAD (il commit che questo push sta per mandare su main) in QUALSIASI run del workflow,
        # non solo quelli con branch=main.
        try:
            head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=radice, capture_output=True,
                                   encoding="utf-8", errors="replace", timeout=10)
            sha_head = (head.stdout or "").strip() if head and head.returncode == 0 else None
            gh = subprocess.run(
                ["gh", "run", "list", "--workflow=collaudo.yml", "-L", "50",
                 "--json", "conclusion,status,headSha,headBranch,url"],
                cwd=radice, capture_output=True, encoding="utf-8", errors="replace", timeout=30)
            if gh.returncode != 0:
                print("Bloccato: non riesco a verificare il collaudo su GitHub (gh run list fallito).\n"
                      "Serve verde anche su GitHub prima di pushare su main.\n"
                      + (gh.stderr or gh.stdout or "").strip(), file=sys.stderr)
                sys.exit(2)
            import json as _json
            run_list = _json.loads(gh.stdout or "[]") or []
            run = None
            if sha_head:
                run = next((r for r in run_list if r.get("headSha") == sha_head), None)
            if not run:
                print("Bloccato: nessun collaudo GitHub trovato per il commit da pubblicare "
                      f"(sha={sha_head}). Serve un run verde su GitHub per QUESTO commit (puo' "
                      "essere su un ramo qualsiasi, non serve che sia gia' su main): spingilo "
                      "prima su un ramo e aspetta che il collaudo finisca verde.", file=sys.stderr)
                sys.exit(2)
            if run.get("status") != "completed" or run.get("conclusion") != "success":
                print("Bloccato: il collaudo GitHub per questo commit non è verde "
                      f"(status={run.get('status')}, conclusion={run.get('conclusion')}, "
                      f"ramo={run.get('headBranch')}, sha={run.get('headSha')}).\n"
                      f"Dettaglio: {run.get('url','')}\n"
                      "Conta il verde di GitHub, non solo quello locale.", file=sys.stderr)
                sys.exit(2)
        except FileNotFoundError:
            print("Bloccato: `gh` non trovato. Non posso verificare il collaudo GitHub, e serve verde anche lì.", file=sys.stderr)
            sys.exit(2)
        except Exception as e:
            print(f"Bloccato: verifica collaudo GitHub fallita ({e}). Serve verde anche su GitHub.", file=sys.stderr)
            sys.exit(2)
        manca = cache_name_non_alzato(radice)
        if manca:
            print(manca, file=sys.stderr)
            sys.exit(2)
