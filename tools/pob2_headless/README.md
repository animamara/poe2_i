# Ricalcolo PoB2 senza interfaccia

1. Motore: `git clone https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2` (v0.25.0 o più recente, albero 1.0).
2. LuaJIT con le estensioni usate da PoB (`+=`, `?.`): `git clone https://github.com/LuaJIT/LuaJIT && git checkout 2460b3ff93a1c955de3d62cfc825de7d68dc272e && make` (stesso commit del Dockerfile di PoB2). Serve anche `luarocks --lua-version 5.1 install luautf8`.
3. Decodifica l'export (`tools/decode_pob2.py` o zlib+base64url) in `build.xml`, genera gli scenari con `scenari_liv8.py` (un XML per opzione: config ricompense missione, gemme aggiunte).
4. Da `PathOfBuilding-PoE2/src`: `LUA_PATH="../runtime/lua/?.lua;../runtime/lua/?/init.lua;;" luajit ricalcola.lua scenario.xml` → riga `RESULT {json}`.
5. `python3 tools/applica_ricalcolo.py risultati.tsv` scrive stato.json, servitori.json e i valori «dopo» in piano.json.

`ricalcola.lua` imposta la penalità resistenze su Atto 1: va cambiata quando Eliha avanza (Atto 2 = indice 2, ecc.).

## Spettri: e se (21/12)
1. `build_spettri_liv24.xml` = build_liv24 + gruppo "Spettro" (gemma Spectre liv. 7 su Plague Harvester) + `<Spectre id>` nel `<Build>`.
2. `python3 -I tools/estrai_spettri.py PathOfBuilding-PoE2/src/Data/Spectres.lua data/spettri_pob2.json` e lista id.
3. Da `src/`: `ATTO=2 luajit spettri_whatif.lua build_spettri.xml ids.txt | grep ^ROW > spettri.tsv` (611 spettri in ~2 min, ogni abilità del mostro).
4. `python3 -I tools/genera_spettri.py data/spettri_pob2.json spettri.tsv data/spettri.json <id spettro attuale> <data>`.
Con un nuovo export: rifare il build con lo spettro e i SUOI supporti, poi i passi 3-4.
