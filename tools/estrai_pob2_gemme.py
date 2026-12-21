"""Estrae dai dati di PoB2 le icone delle gemme e il costo in Spirito per livello.

Uso: python3 tools/estrai_pob2_gemme.py <cartella PathOfBuilding-PoE2/src/Data/Skills>
Scrive app/img/gemme/<id>.png (64x64, dal foglio gem-icons_64_64_BC1) e data/pob2_gemme.json.
Serve: pip install zstandard pillow
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dds_bc1 import livello

SK = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parent.parent
OUT_IMG = ROOT / 'app' / 'img' / 'gemme'
OUT_IMG.mkdir(parents=True, exist_ok=True)

# id app -> nome blocco in act_*.lua, quante volte si paga il costo in Spirito.
# Tarato sullo screenshot del 14/12 (liv. 17): Arsonist 94 = 47 x 2, Warrior 25 in tutto, Raging Spirits 30.
GEMME = {
    'spark': ('Spark', None), 'fireball': ('Fireball', None), 'flamewall': ('Flame Wall', None),
    'unearth': ('Unearth', None), 'rs': ('Raging Spirits', None),
    'arson': ('Skeletal Arsonist Minion', 2), 'warrior': ('Skeletal Warrior Minion', 1),
    'cleric': ('Skeletal Cleric Minion', 1), 'elweak': ('Elemental Weakness', None),
    'hound': ('Summon Infernal Hound', 1), 'spectre': ('Spectre: {0} ', 1),
}
# Lo spettro riserva lo Spirito del mostro legato (Data/Spectres.lua, spectreReservation), non quello della gemma (50).
# 21/12: Plague Harvester 84. L'Infernal Hound (nodo d'ascendenza) in PoB2 0.27 non ha costo: dato mancante.
SPETTRO = {'spectre': ('Spectre: Plague Harvester', 84)}

src = ''.join((SK / f).read_text(encoding='utf-8') for f in ['act_int.lua', 'act_str.lua', 'act_dex.lua', 'other.lua'])

def blocco(nome):
    i = src.find(f'\tname = "{nome}",')
    if i < 0:
        return None
    j = src.find('\n}', i)
    return src[i:j]

assets = (SK / 'SkillAssets.lua').read_text(encoding='utf-8')
sez = assets[assets.index('["gem-icons_64_64_BC1.dds.zst"]'):]
indice = {m.group(1): int(m.group(2)) for m in re.finditer(r'\["([^"]+)"\]=(\d+)', sez)}

def bc1(layer):
    return livello(str(SK / 'gem-icons_64_64_BC1.dds.zst'), layer)

out = {'schema': 'pob2_gemme/v1', 'origine': 'Dati di Path of Building PoE2 (src/Data/Skills), icone (c) Grinding Gear Games', 'gemme': {}}
for gid, (nome, n) in GEMME.items():
    b = blocco(nome)
    if not b:
        print('manca', nome)
        continue
    icon = re.search(r'icon = "([^"]+)"', b)
    costi = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r'\[(\d+)\] = \{[^}]*spiritReservationFlat = (\d+)', b)}
    req = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r'\[(\d+)\] = \{ levelRequirement = (\d+)', b)}
    if gid in SPETTRO:
        nome, c = SPETTRO[gid]
        costi = {k: c for k in req}
    rec = {'nome': nome.replace(' Minion', ''), 'servitori': n, 'spirito_per_livello': costi or None, 'livello_richiesto': req or None, 'icona': None}
    if icon and icon.group(1) in indice:
        bc1(indice[icon.group(1)] - 1).save(OUT_IMG / f'{gid}.png')
        rec['icona'] = f'img/gemme/{gid}.png'
    out['gemme'][gid] = rec
    print(gid, rec['icona'], (costi or {}).get(6))
(ROOT / 'data' / 'pob2_gemme.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
