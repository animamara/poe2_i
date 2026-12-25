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
| `spettri.json` | spettri/v2 | 433 spettri: DPS e vita per livello gemma 7-14 (`l.d`, `l.v`), con il migliore dei due abbinamenti di supporti montati (`sup`) | `tools/genera_spettri.py` da `pob2_headless/spettri_livelli.lua` |
| `gemme_catalogo.json` | gemme_catalogo/v1 | 774 gemme incidibili: DPS da sole per livello, effetto (`eff`) sulle abilità montate | `tools/genera_gemme_catalogo.py` da `pob2_headless/gemme_catalogo.lua` |
| `crafting.json` | crafting/v1 | pagina Crafting: per pezzo e fascia base, magico, raro, completamento, verdetto sul pezzo attuale (`fascia_verdetti`), interventi `subito` | `tools/genera_crafting.py` (dati PoB2 + guide con `uso: crafting`) |
| `recupero.json` | recupero/v1 | riquadro «Orb dai pezzi che non usi» in Guida: pezzo, banco, resa, fonti | Claude |
| `filtro.json` | filtro/v1 | legenda dei colori del filtro oggetti, in Crafting | `tools/filtro/genera_legenda.py` (dopo ogni `genera_filtro.py`) |
| `storico.json` | storico/v1 | modifiche al piano e decisioni | Claude |

## Database dell'artifact (capacità `db`)

La pagina salva nel proprio database solo ciò che Giuseppe fa dall'app:

- `decisioni/{ts}-{id_fonte}`: `{id_fonte, stato, motivo, data, canale:"app", ts}` (pulsanti Valida/Rifiuta)
- `scelte/{id}`: opzione segnata come fatta per una scelta del livello successivo, spunta di un passo (`id` = `passo:<id>`) o livello completato (`id` = `liv:<n>`, documento `scelte/liv_<n>`)
- `storico/{ts}`: voci generate dall'app

- `config/attuale` (v5.0): anche `ordine {main:[…], side:[…]}` (ordine di sezioni e riquadri), `spir [{k,v,liv}]` (Spirito in gioco: `s:<id spettro>` o `g:<id gemma>`), `pref [id spettro]`, `gemw [{id,liv,dps}]` (gemme da tenere d'occhio)

Una decisione nel database prevale sullo stato del file se è più recente di `fonti[].ultima_decisione.ts`.
L'attività pianificata legge `decisioni` con `db_list`, le riporta in `fonti.json` / `decisioni.json` (con `ultima_decisione.ts`) e ripubblica.

## Regole

- Nessun valore di gioco stimato a mano: ciò che manca è `null` e l'app scrive "dato mancante".
- I valori "dopo" delle opzioni vengono solo da un ricalcolo PoB2 o da un export con l'opzione applicata.
- Flag `pre_1_0`: i consigli da fonti precedenti alla 1.0 mostrano PRE_1.0.
