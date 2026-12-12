# Ricalcolo PoB2 senza interfaccia

1. Motore: `git clone https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2` (v0.25.0 o più recente, albero 1.0).
2. LuaJIT con le estensioni usate da PoB (`+=`, `?.`): `git clone https://github.com/LuaJIT/LuaJIT && git checkout 2460b3ff93a1c955de3d62cfc825de7d68dc272e && make` (stesso commit del Dockerfile di PoB2). Serve anche `luarocks --lua-version 5.1 install luautf8`.
3. Decodifica l'export (`tools/decode_pob2.py` o zlib+base64url) in `build.xml`, genera gli scenari con `scenari_liv8.py` (un XML per opzione: config ricompense missione, gemme aggiunte).
4. Da `PathOfBuilding-PoE2/src`: `LUA_PATH="../runtime/lua/?.lua;../runtime/lua/?/init.lua;;" luajit ricalcola.lua scenario.xml` → riga `RESULT {json}`.
5. `python3 tools/applica_ricalcolo.py risultati.tsv` scrive stato.json, servitori.json e i valori «dopo» in piano.json.

`ricalcola.lua` imposta la penalità resistenze su Atto 1: va cambiata quando Eliha avanza (Atto 2 = indice 2, ecc.).
