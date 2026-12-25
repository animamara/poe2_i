# Filtro oggetti di Eliha

Regole personali sopra il filtro NeverSink per PoE2 (livello 1-REGULAR, licenza MIT).

1. Scaricare la base: https://github.com/NeverSinkDev/NeverSink-Filter-for-PoE2
2. `python3 tools/filtro/genera_filtro.py "<NeverSink 1-REGULAR.filter>" filtro/Eliha_Infernalist.filter`
3. `python3 tools/filtro/prova_filtro.py filtro/Eliha_Infernalist.filter "<NeverSink 1-REGULAR.filter>" <base_items.json>`
   (https://repoe-fork.github.io/poe2/base_items.json)
4. `python3 tools/filtro/genera_legenda.py` (aggiorna data/filtro.json, la legenda nella pagina Crafting)

Rifarlo quando cambia `data/crafting.json`, quando esce una patch con oggetti nuovi o quando le gemme
superano il livello 9. Cartella sul PC: `Documenti\My Games\Path of Exile 2`.
