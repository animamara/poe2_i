# Ricalcolo PoB2 senza interfaccia

1. Motore: `git clone https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2` (v0.25.0 o più recente, albero 1.0).
2. LuaJIT con le estensioni usate da PoB (`+=`, `?.`): `git clone https://github.com/LuaJIT/LuaJIT && git checkout 2460b3ff93a1c955de3d62cfc825de7d68dc272e && make` (stesso commit del Dockerfile di PoB2). Serve anche `luarocks --lua-version 5.1 install luautf8`.
3. Decodifica l'export (`tools/decode_pob2.py` o zlib+base64url) in `build.xml`, genera gli scenari con `scenari_liv8.py` (un XML per opzione: config ricompense missione, gemme aggiunte).
4. Da `PathOfBuilding-PoE2/src`: `LUA_PATH="../runtime/lua/?.lua;../runtime/lua/?/init.lua;;" luajit ricalcola.lua scenario.xml` → riga `RESULT {json}`.
5. `python3 tools/applica_ricalcolo.py risultati.tsv` scrive stato.json, servitori.json e i valori «dopo» in piano.json.

`ricalcola.lua` imposta la penalità resistenze su Atto 1: va cambiata quando Eliha avanza (Atto 2 = indice 2, ecc.).

## Spettri e gemme per livello (22/12, v5.0)
Dal build con i due spettri montati (es. `build_liv30.xml`). lua-utf8 si compila da github.com/starwing/luautf8 (`gcc -O2 -shared -fPIC -I<LuaJIT>/src lutf8lib.c -o lua-utf8.so`, poi `LUA_CPATH`).
1. `python3 -I tools/estrai_spettri.py PathOfBuilding-PoE2/src/Data/Spectres.lua data/spettri_pob2.json` e lista degli id con una zona.
2. Da `src/`, una volta per spettro montato e in 4 quote parallele: `ATTO=2 GRUPPO="Plague Harvester" QUOTA=1/4 luajit spettri_livelli.lua build.xml ids.txt | grep ^ROW` (circa 5 minuti in tutto).
3. `python3 -I tools/genera_spettri.py data/spettri_pob2.json set1.tsv set2.tsv data/spettri.json <data>` (aggiornare SET, USO e base se cambiano i supporti).
4. `ATTO=2 QUOTA=1/4 luajit gemme_catalogo.lua build.xml > gem_1.txt` (4 quote, circa 5 minuti), poi `python3 -I tools/genera_gemme_catalogo.py gem_*.txt data/gemme_catalogo.json <data>`.

## Sezione Consulta (23/12, v5.7)
1. Guide: a ogni rilettura correggere `tools/genera_consulta_guide.py` (trascrizione a mano, una riga per tappa) e lanciarlo → `data/consulta_guide.json`.
2. PoB2: `lista.txt` con `g:<gemma>` o `s:<id spettro>` per riga; da `src/`, in 4 quote: `ATTO=2 MISCHIA=<id spettri solo mischia, separati da virgola> QUOTA=1/4 luajit supporti_migliori.lua build.xml lista.txt > full1.out` (circa 11 minuti per 69 voci).
3. `python3 -I tools/genera_consulta_pob2.py full*.out data/consulta_pob2.json <data>` (contiene anche le note sugli svantaggi dei supporti). Le voci vanno passate tutte insieme: il file viene riscritto.
La lista usata sta nelle chiavi `voci` di `data/consulta_pob2.json`.

## Riquadro Mana (26/12, v5.21)
A ogni nuovo export, dopo `scenari_livNN.py`, `genera_livNN.py` e `genera_debolezze.py`:
`LUA_CPATH="<cartella di lua-utf8.so>/?.so;;" ATTO=3 python3 tools/genera_mana.py <cartella scenari> <PathOfBuilding-PoE2/src> <luajit> tools/pob2_headless/debolezze_livNN.json <livello> <data export>` → `data/mana.json` (circa 1 minuto; `SOLO=id,id` rifà solo quelle opzioni).
Aggiornare `SCELTE` nel file quando una scelta di Giuseppe entra nell'export. Un'opzione senza scenario resta null e l'app scrive che il mana non è calcolato.
Demon Magus (v5.24): subito dopo, con le stesse variabili, `python3 tools/genera_mana_magus.py tools/pob2_headless/build_livNN.xml <PathOfBuilding-PoE2/src> <luajit>` scrive il blocco `magus` (costi a lancio, circa 15 secondi). Aggiornare `INC` con gli incantesimi che ha dentro.

## Gradi dei supporti (v5.31, 31/12): data/gradi.json
Dopo ogni export, da `poe2_i/`: `ATTO=<atto> python3 -I tools/genera_gradi.py tools/pob2_headless/build_livNN.xml <PathOfBuilding-PoE2/src> <luajit> data/gradi.json <data export> <grado max delle gemme grezze di supporto trovate>` (circa 1,5 minuti).
Per ogni supporto montato: grado superiore della stessa famiglia (Gems.lua gemFamily + Tier, nome in comune), misure PoB2 (misura_gruppo.lua) e miglior supporto dello stesso attributo al suo posto (scambio_slot.lua). Regole (ESCLUSI, SOLO_SU, BUFF, TANK, NOTE) in testa a genera_gradi.py: aggiornarle se cambia la squadra.

## Export liv. 52 (01/01/2027, v5.33)
Build `build_liv52.xml` (2 Vaal Guard = gruppo duplicato; Spark gruppo 6), scenari `scenari_liv52.py`, `genera_liv52.py`, e `tools/genera_priorita_liv52.py` (scrive le voci di data/priorita.json dai numeri PoB2: da adattare al prossimo export invece di correggere a mano). genera_gradi salta i gruppi doppi, esclude Chaos Attunement e tratta Flameblast come BUFF (PoB2 0.28 non calcola le cariche). Flameblast e Incinerate non compaiono nel riquadro Mana (mana_riquadro.lua conta solo il costo a lancio).
