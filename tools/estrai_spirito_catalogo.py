"""Catalogo delle gemme che riservano Spirito (servitori e abilità persistenti), dai dati di PoB2.

Uso: python3 tools/estrai_spirito_catalogo.py <cartella PathOfBuilding-PoE2/src/Data/Skills>
Scrive data/spirito_catalogo.json: per ogni gemma il costo in Spirito per livello (spiritReservationFlat).
Per i servitori il costo è per servitore. Gli spettri li prende l'app da data/spettri.json (Spectres.lua).
"""
import json, re, sys
from pathlib import Path

SK = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parent.parent
src = ''.join((SK / f).read_text(encoding='utf-8') for f in ['act_int.lua', 'act_str.lua', 'act_dex.lua', 'other.lua'])
out = []
for b in re.split(r'\nskills\["', src)[1:]:
    sid = b[:b.index('"')]
    if 'spiritReservationFlat' not in b or sid.startswith(('Support', 'Ascendancy')) or sid == 'SummonSpectrePlayer':
        continue
    m = re.search(r'\tname = "([^"]+)"', b)
    costi = {int(a): int(c) for a, c in re.findall(r'\[(\d+)\] = \{[^}]*spiritReservationFlat = (\d+)', b)}
    if not m or not costi or 'hidden = true' in b[:600]:
        continue
    nome = m.group(1)
    tipo = 'servitore' if nome.endswith(' Minion') else 'persistente'
    out.append({'id': sid, 'nome': nome.replace(' Minion', ''), 'tipo': tipo, 'costi': costi})
out.sort(key=lambda x: (x['tipo'] != 'servitore', x['nome']))
(ROOT / 'data' / 'spirito_catalogo.json').write_text(json.dumps({'schema': 'spirito_catalogo/v1', 'origine': 'Path of Building PoE2 0.27, src/Data/Skills (spiritReservationFlat)', 'gemme': out}, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(out), 'gemme')
