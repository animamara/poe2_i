# Dati dell'app PoE2 Infernalist

L'app (`app/index.html`, pubblicata come artifact claude.ai) legge questi file e non contiene dati propri.
Per aggiornare piano, stato o fonti basta ripubblicare i file JSON: l'interfaccia non cambia.

| File | Schema | Contenuto | Chi lo scrive |
|---|---|---|---|
| `stato.json` | stato/v1 | personaggio, gemme, equipaggiamento, DPS PoB2, difese effettive (screenshot > PoB2) | Claude, da export PoB2 (`tools/decode_pob2.py`) o screenshot |
| `piano.json` | piano/v1 | scelte del livello successivo (2-3 opzioni con pro/contro e valori "dopo"), fasi per atto, alternative da fonti IN ATTESA | Claude, solo da fonti VALIDATE |
| `servitori.json` | servitori/v1 | servitori e spettri, costo Spirito, ruolo, fase consigliata, budget Spirito | Claude |
| `fonti.json` | fonti/v1 | registro fonti con stato IN ATTESA / VALIDATA / RIFIUTATA / SCADUTA | ricerca di Claude, stato deciso da Giuseppe |
| `decisioni.json` | decisioni/v1 | decisioni prese in chat | Claude |
| `livelli.json` | livelli/v1 | vista livello per livello: passivo consigliato + alternative (PoB2), upgrade gemme, consigli delle guide | Claude (`tools/genera_livelli.py` + `tools/pob2_headless/driver_passivi.py`) |
| `storico.json` | storico/v1 | modifiche al piano e decisioni | Claude |

## Database dell'artifact (capacità `db`)

La pagina salva nel proprio database solo ciò che Giuseppe fa dall'app:

- `decisioni/{ts}-{id_fonte}`: `{id_fonte, stato, motivo, data, canale:"app", ts}` (pulsanti Valida/Rifiuta)
- `scelte/{id}`: opzione segnata come fatta per una scelta del livello successivo, spunta di un passo (`id` = `passo:<id>`) o livello completato (`id` = `liv:<n>`, documento `scelte/liv_<n>`)
- `storico/{ts}`: voci generate dall'app

Una decisione nel database prevale sullo stato del file se è più recente di `fonti[].ultima_decisione.ts`.
L'attività pianificata legge `decisioni` con `db_list`, le riporta in `fonti.json` / `decisioni.json` (con `ultima_decisione.ts`) e ripubblica.

## Regole

- Nessun valore di gioco stimato a mano: ciò che manca è `null` e l'app scrive "dato mancante".
- I valori "dopo" delle opzioni vengono solo da un ricalcolo PoB2 o da un export con l'opzione applicata.
- Flag `pre_1_0`: i consigli da fonti precedenti alla 1.0 mostrano PRE_1.0.
