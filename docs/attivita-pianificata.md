# Attività pianificata: controllo fonti e piano (PoE2 Infernalist)

## Quattro guide in uso (decisione di Giuseppe, 23/12, v5.5): PREVALE su quanto scritto sotto
- Alimentano il piano SOLO le 4 guide in `guide_in_uso` di data/fonti.json, ognuna per il suo compito: Metaroad (percorso e ascendenza), Mobalytics Aaron (missioni e ricompense), RankedBoost (spettri e Spirito), Outputlag Witch Guide (sblocco di gemme e servitori). In più contano note di patch, hotfix, dati di gioco e il calcolo PoB2.
- Tutte le altre guide, anche VALIDATE, sono in archivio: non citarle in `fonti` di nessun consiglio. Stato e storico delle decisioni non si toccano.
- A ogni giro rileggi le 4. Una guida nuova va in archivio (IN ATTESA) con `criteri`. Segnalala a Giuseppe solo se batte una delle 4 sul suo compito: in quel caso scrivi `sfida: {"id": "<guida da sostituire>", "motivo": "..."}` nella sua voce di fonti.json (compare in cima nell'app) e nel riepilogo. La sostituzione la decide lui.
- Leggi `rivaluta` in db config/attuale (elenco di id): sono guide che Giuseppe ti chiede di confrontare con le 4. Rispondi nel riepilogo.
- Se una delle 4 scade o viene rifiutata, dillo subito con i consigli che ne dipendono e proponi la sostituta.
- Un consiglio non confermato da nessuna delle 4 va marcato DA VERIFICARE, con `fonti: []` e la vecchia guida in `fonti_archivio`.
- Nel riepilogo non elencare le altre guide nuove o in attesa.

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


## Salvataggio di ogni nuova versione dell'app (regola di Giuseppe, 12/12/2026)
Ogni volta che l'app cambia (pagina o dati), salvarla SEMPRE in tutti e quattro i posti:
1. cronologia della pagina: publish_files sull'artifact c3b51c8e-e3c2-428d-a060-3d554aaad16b;
2. repository animamara/poe2_i, branch claude/project-thread-nb83hk (commit + push; copia in archivio/);
3. cartella del progetto sul PC: C:\progetti\POE2_I\app_v2_<AAAAMMGG>\ (file unico offline + sorgente);
4. Google Drive, cartella "POE2 Infernalist" (id 1Afm3qg24n5I3ohvl5zerqF4QnKWFPLoX): file unico offline.
Il file unico si genera con `python3 tools/salva_versione.py <AAAAMMGG>`.

## Dal 20/12 (app v3): dati inseriti da Giuseppe nella pagina
Prima di ogni giro leggi il database della pagina (slug c3b51c8e-e3c2-428d-a060-3d554aaad16b) con db_get/db_list:
- `config/attuale`: valori di gioco (livello, atto, vita, es, spTot, res, gemme {id:{liv,dps}}). Sono più recenti dell'export se ts è più recente: usali al posto degli screenshot.
- `livelli/<liv>`: storico per livello; riportalo in data/storico_livelli.json.
- `decisioni/<ts>-<id_fonte>`: validazioni/rifiuti fatti dall'app (canale "app"): riportali in fonti.json e decisioni.json.
- `guide_nuove/<id>`: guide aggiunte da Giuseppe: leggile, aggiungile al registro IN ATTESA con sintesi.
Rigenera passivi/slot/icone con tools/genera_passivi.py, tools/genera_slot.py, tools/estrai_pob2_gemme.py (vedi docstring) a ogni nuovo export.

## Backup del database della pagina (da v4, 20/12/2026)
A ogni giro, PRIMA di ripubblicare:
1. Leggi tutto il db dell'artifact c3b51c8e (db_list + db_get su config/, livelli/, decisioni/, guide_nuove/, scelte/) e salvalo in un file JSON.
2. `python3 tools/backup_db.py <dump.json>` → crea backup/db_<ts>.json, backup/db_ultimo.json e aggiorna data/backup_info.json (data dell'ultimo backup mostrata in Configurazione).
3. Commit nel repo e carica backup/db_<ts>.json su Drive (cartella "POE2 Infernalist").
4. Ripubblica anche data/backup_info.json e aggiorna data/versione.json (id nuovo + elenco novità) così nell'app compare l'avviso "App aggiornata".

## Dalla v5.0 (22/12/2026)
- Parti dal branch più recente indicato in memoria (app-v5.md), non da nb83hk.
- `config/attuale` contiene anche `pref` (spettri da tenere d'occhio), `gemw` (gemme da tenere d'occhio), `spir` (Spirito in gioco, prevale su PoB2) e `ordine` (ordine delle sezioni): non sovrascriverli. Se scrivi nel db, aggiorna anche `ts`.
- A ogni nuovo export rifai `data/spettri.json` e `data/gemme_catalogo.json` (ricetta in tools/pob2_headless/README.md).

## Punteggio delle guide (da v5.2, 23/12/2026)
L'app ordina le guide con un punteggio 0-100 (`guidaPunti` in index.html). Serve solo a ordinare: valida o rifiuta sempre Giuseppe.
Le basi della build le sceglie Giuseppe in cima alla sezione Guida e stanno nel db in `config/attuale`, campo `basi`: servitori si/no; fuoco, fulmine, freddo, caos = principale/secondo/no; risorsa = vita/mana/es oppure null (non ancora scelta: non deciderla tu). Se il campo manca vale il valore di partenza: servitori si, fuoco principale, fulmine secondo, freddo e caos no, risorsa null. LEGGILE A OGNI GIRO: orientano quali guide cercare e citare. Non sovrascriverle.
Per OGNI guida nuova o riletta compila in fonti.json:
- `criteri`: servitori, fuoco, fulmine, freddo, caos, vita, mana, es con 0 = assente, 1 = presente, 2 = centrale. Ometti la voce se la guida non ne parla; ometti tutto `criteri` se non l'hai letta;
- `cautela` (facoltativo): {"punti": 15-20, "motivo": "..."} per siti di vendita, guide non testate, archiviate o schede personaggio;
- `versione_gioco`, `pre_1_0`, `letta_direttamente`, `ultimo_aggiornamento`.
Il punteggio ordina solo l'archivio: vedi «Quattro guide in uso».

## Ruoli dei servitori (dal 23/12, v5.4)
- Leggi `ruoli` in db config/attuale ({id gemma: [ruoli]}, il primo è il principale); se manca vale `base` in data/ruoli.json. Ruoli: aggro, tank, dps, debuff, distanza.
- Ogni consiglio sui servitori va dato in funzione del ruolo: testi, supporti e candidati stanno in data/ruoli.json. Un servitore nuovo montato va aggiunto lì, e a ogni export vanno rivisti i numeri.
- Mai consigliare di aggiungere castoni all'Infernal Hound: si sbloccano salendo di livello.
- L'ordine dei punti passivi sta solo in data/priorita.json e vale per «Cosa migliorare» e «Passivi». Ogni opzione passivo di upgrade.json deve avere la sua voce anche in passivi.json (nodi e icone).

## Castoni (dal 23/12, v5.6)
- L'ordine di dove usare i Lesser Jeweller's Orb è unico per «Gemme» e «Cosa migliorare»: opzioni con `castone {gemma, supporto, attr}` in upgrade.json, ordine e motivi in priorita.json (`altre` = perché non un altro supporto). Per i servitori conta `terzo` del primo ruolo in ruoli.json.
- A ogni export rifai la prova con PoB2 (terzo_supporto.lua) e controlla SEMPRE anche il costo in mana al secondo, non solo il DPS.
- `castoni` in db config/attuale = opzioni che Giuseppe ha segnato come fatte: non riproporle, e toglile quando il nuovo export contiene il supporto.
- Mai proporre orb per l'Infernal Hound.

## Consulta (dal 23/12, v5.7)
- A ogni rilettura delle 4 guide aggiorna anche tools/genera_consulta_guide.py (supporti, livelli, ruoli per tappa) e rilancialo: scrive data/consulta_guide.json.
- A ogni export rifai data/consulta_pob2.json (ricetta in tools/pob2_headless/README.md).
- «lascia» solo se lo scrive una guida. Le voci di piano.json con campo `consulta` si leggono in Consulta, non in Consigli per atto: i consigli nuovi su gemme e servitori vanno in genera_consulta_guide.py.

## Crafting (dal 24/12, v5.10)
- La pagina Crafting usa solo rankedboost-crafting-1.0 e outputlag-crafting-1.0 (`uso: "crafting"` in fonti.json), validate da Giuseppe il 24/12. Non sono tra le 4 guide in uso e non vanno in archivio. Ricontrollale come le altre validate; se una scade o viene rifiutata la pagina mostra un avviso.
- A ogni export rileggi in tools/genera_crafting.py i verdetti sui pezzi, l'elenco `subito`, i pezzi indossati e `fascia_verdetti`, poi rilancialo: `python3 tools/genera_crafting.py /tmp/pob` (scarica da solo dati PoB2 e immagini).
- Conta il livello OGGETTO: soglie 33, 41, 46, 55, 60, 65. Le probabilità degli affissi non sono disponibili: non inventarle.
- Riquadro «Orb dai pezzi che non usi» (v5.11): data/recupero.json. Le voci DA VERIFICARE diventano confermate solo con la prova in gioco di Giuseppe o una fonte validata.
- Filtro oggetti (v5.15): se rigeneri filtro/Eliha_Infernalist.filter, rilancia anche tools/filtro/genera_legenda.py e controlla i testi della legenda nella pagina Crafting.
- Indispensabili (v5.16): campo `ind` in data/crafting.json, regole in IND dentro tools/genera_crafting.py. Quando cambiano corazza, scettro o cintura di Eliha rivedi i minimi scritti lì (Spirito 33 e 134, Forza 12).
