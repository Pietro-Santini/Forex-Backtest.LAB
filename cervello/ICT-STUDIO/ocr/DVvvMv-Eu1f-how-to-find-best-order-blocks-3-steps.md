# How to Find the Best Order Blocks in 3 Simple Steps

Appunto da estrazione senza OCR del post Instagram pubblico @ict.

- Fonte: https://www.instagram.com/p/DVvvMv-Eu1f/
- URL fetch usato: https://www.instagram.com/p/DVvvMv-Eu1f/ (pagina post; `embed/captioned/` restituisce solo shell JS senza testo caption in questo ambiente)
- Data post (da indice griglia / meta): 2026-03-10 (indice: 11 mar 2026)
- Data estrazione: 2026-12-05
- Metodo: curl singolo sulla pagina post, pausa 800ms tra richieste; estrazione da meta `og:title` / `og:description`; nessuno screenshot, nessun `?img_index`, nessun OCR.

## Cosa si vede / testo estratto

- Caption/titolo (riformulato, da meta): **How to Find the Best Order Blocks in 3 Simple Steps**.
- Contenuto didattico atteso (dalla caption): procedura in 3 passi per identificare i "best" Order Blocks (probabilmente in slide/carousel).
- Il testo interno alle slide non è leggibile senza OCR/screenshot; qui è disponibile solo la caption/meta.

## Nota su cosa misurare

- Definire operativamente i "3 passi" una volta letti (da estrazione visiva/OCR futura): criteri di selezione OB (es. sweep, displacement, BOS, FVG, premium/discount).
- Confrontare con note OB già in repo (`order-block-breaker-rejection-confronto.md`, `breaker-blocks-tipi-e-pattern.md`, `entry-models-fvg-ifvg-ob-breaker.md`).
- Misurare: quanti OB "candidati" passano i 3 filtri vs tutti gli OB; hit-rate/MAE/MFE sui setup filtrati.

## Limiti

- Estrazione parziale: solo metadati/caption visibili senza OCR; contenuto principale probabilmente nelle slide.
- Nessuna immagine salvata nel repo.
- Nessuna caption copiata integralmente oltre il minimo necessario per identificare il tema.
- Il fetch `embed/captioned/` richiesto ha restituito solo shell JS (nessun testo estrattivo); usata pagina post come fallback nello stesso vincolo (curl singolo, no OCR/screenshot).
