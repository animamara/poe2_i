# Attività pianificata: controllo fonti e piano (PoE2 Infernalist)

Rispondi in italiano. Lavori per Giuseppe sul progetto "PoE2 Infernalist". Leggi prima la memoria del progetto (MEMORY.md, app-pubblicata.md, registro-fonti.md, stato-pob2.md, app-design.md) e le istruzioni del progetto.

Dati: repo animamara/poe2_i, branch claude/project-thread-nb83hk (o il branch di default se la PR #1 è stata unita), cartella `data/` (schema in `data/README.md`). App: artifact slug c3b51c8e-e3c2-428d-a060-3d554aaad16b.

A ogni giro:
0. Leggi le decisioni prese dall'app: `db_list` sulla raccolta `decisioni` (e `scelte`, `storico`) dell'artifact. Riporta in `data/fonti.json` (stato, `ultima_decisione` con `ts`) e in `data/decisioni.json` quelle più recenti di `fonti[].ultima_decisione.ts`.
1. Cerca guide Infernalist servitori 1.0, note di patch e hotfix GGG, novità poe2db (Maxroll, Mobalytics, poe-vault, altre affidabili). Aggiungi le fonti nuove a `fonti.json` come IN ATTESA (le ufficiali GGG/poe2db come VALIDATE), con tutti i campi dello schema e `pre_1_0`.
2. Ricontrolla le fonti VALIDATE: aggiorna `ultima_verifica` se le hai riverificate; marca SCADUTA quella non verificata da più di 21 giorni, riferita a una versione superata o toccata da una patch nuova. Mai rivalidare tu una fonte scaduta o in attesa: decide Giuseppe.
3. Aggiorna `piano.json` e `servitori.json` usando SOLO fonti VALIDATE (affidabilità CONFERMATO / DA GUIDA / DA VERIFICARE, flag PRE_1.0). Se una fonte è stata rifiutata o è scaduta, togli o sostituisci i consigli che ne dipendevano e scrivilo nello storico. Non stimare valori di gioco: ciò che manca resta null. Mantieni `prossimo_livello` = livello attuale + 1 (da `stato.json`). Aggiungi le voci a `storico.json` (data, sezione, cosa, perché, fonti).
4. Committa sul branch, poi ripubblica l'app con publish_files (mode patch) solo con i file `data/*.json` cambiati, serviti come `data/<nome>.json` (prima list_files).
5. Riepilogo per Giuseppe, breve e in italiano: fonti nuove da valutare (con link), fonti scadute e parti del piano che ne dipendevano, cambiamenti rilevanti per la build. Se nulla è cambiato, dillo in una riga.

Se sei in un thread del progetto, invia il riepilogo con i tuoi strumenti di messaggistica del progetto. Altrimenti mettilo come risposta finale.
