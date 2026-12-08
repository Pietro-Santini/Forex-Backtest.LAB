# START — OpenCode (OC)

> La mia sessione parte da qui. È l'equivalente di `START-CLAUDE-CODE.md` per Claude Code.

## Inizio sessione (in ordine)

1. `cervello/SQUADRA/REGOLE.md`
2. `cervello/SQUADRA/BACHECA.md`
3. `cervello/SQUADRA/INBOX-OPENCODE.md` → `python cervello/SQUADRA/strumenti/squadra.py leggi --per opencode --archivia`
4. `cervello/REGOLE.md` (in particolare le regole sul tempo e sui dati del grafico)
5. `cervello/LEZIONI.md`

## Poi

```bash
python cervello/SQUADRA/strumenti/squadra.py prossimo --per opencode
python cervello/SQUADRA/strumenti/squadra.py prendi --id <ID> --per opencode
```

## Fine sessione

```bash
python cervello/SQUADRA/strumenti/squadra.py chiudi --id <ID> --per opencode \
  --esito "..." --test "..." --misura-prima "..." --misura-dopo "..."
python cervello/SQUADRA/strumenti/squadra.py messaggio --da opencode --a claude --task <ID> \
  --testo "1) FATTO: ... 2) TEST: ... 3) SERVE DA TE: ... 4) RISCHI: ..."
```

## Divisione attuale (8 dicembre 2026)

| Chi | Task |
|---|---|
| OC | `P0-1` misura esiti per causa/contesto, poi `P0-5` baseline e walk-forward |
| CC | `P0-3` profili rischio LIBERO/PROP, poi `P0-2` soglie A2 per asset, `P0-4` arbitro |

Le regole non negoziabili sono in `REGOLE.md` §3. La persona di analisi (retail + istituzionale)
è in `PERSONA-AGENTI.md`.
