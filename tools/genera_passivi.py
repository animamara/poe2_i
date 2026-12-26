"""Genera data/passivi.json e le icone app/img/passivi/*.png dall'albero 1.0 di PoB2.

Uso: python3 tools/genera_passivi.py <PathOfBuilding-PoE2/src/TreeData/1_0> <tree_lua.json>
tree_lua.json: lua5.1 tools/tree_lua_json.lua <TreeData/1_0/tree.lua> (tree.json di PoB2 non è allineato a tree.lua).
Legge data/stato.json (nodi presi) e le opzioni «passivo» di data/upgrade.json (consigliati, già calcolati con PoB2).
"""
import json, re, sys
from collections import OrderedDict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dds_bc1 import livello

TD = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / 'app' / 'img' / 'passivi'
IMG.mkdir(parents=True, exist_ok=True)
tree = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
N = {}
for k, v in tree['nodes'].items():
    o = v.get('options')
    opt = o.get('Witch') if isinstance(o, dict) else None
    if opt:  # nodi che cambiano per classe: vale la versione Witch
        v = dict(v, name=opt.get('name', v.get('name')), stats=opt.get('stats', v.get('stats')), icon=opt.get('icon', v.get('icon')))
    v['stats'] = list(v.get('stats') or [])
    N[str(k)] = v
FOGLI = [(f, {k.lower(): i for k, i in tree['ddsCoords'][f].items() if isinstance(i, int)}) for f in ['skills_128_128_BC1.dds.zst', 'skills_64_64_BC1.dds.zst']]
stato = json.loads((ROOT / 'data' / 'stato.json').read_text(encoding='utf-8'))
up = json.loads((ROOT / 'data' / 'upgrade.json').read_text(encoding='utf-8'))
presi = [str(x) for x in stato['passivi']['nodi']]

GRUPPI = OrderedDict([
    ('quest', 'Ricompense missione'), ('es', 'Energy Shield'), ('vita', 'Vita e resistenze'),
    ('min', 'Servitori'), ('spell', 'Danno incantesimi'), ('fire', 'Elementale e fuoco'),
    ('speed', 'Velocità e mana'), ('attr', 'Attributi'), ('altro', 'Altro')])

def gruppo(n):
    s = ' '.join(n.get('stats', []))
    if 'bonusicons' in n.get('icon', ''):
        return 'quest'
    for k, pat in [('min', 'Minion'), ('es', 'Energy Shield'), ('fire', 'Penetrat'), ('vita', 'Life|Resistance'), ('spell', 'Spell Damage'),
                   ('fire', 'Elemental|Fire|Cold|Lightning'), ('speed', 'Cast Speed|Mana'), ('attr', 'Attribute|Strength|Dexterity|Intelligence')]:
        if re.search(pat, s):
            return k
    return 'altro'

def icona(n):
    ic = n.get('icon', '').lower()
    for foglio, idx in FOGLI:
        if ic in idx:
            nome = re.sub(r'[^A-Za-z0-9]+', '_', Path(ic).stem).lower() + '.png'
            out = IMG / nome
            if not out.exists():
                livello(str(TD / foglio), idx[ic] - 1).resize((64, 64)).save(out)
            return f'img/passivi/{nome}'
    return None

def tipo(n):
    return 'Keystone' if n.get('isKeystone') else 'Notable' if n.get('isNotable') else 'missione' if 'bonusicons' in n.get('icon', '') else 'Piccolo'

def nodo(i):
    n = N[i]
    return {'id': int(i), 'nome': n.get('name'), 'tipo': tipo(n), 'stats': n.get('stats', []), 'icona': icona(n)}

def somma(stats):
    acc = OrderedDict()
    for s in stats:
        m = re.search(r'(\+?)(\d+(?:\.\d+)?)', s)
        if not m:
            continue
        key = s[:m.start()] + m.group(1) + '#' + s[m.end():]
        acc[key] = acc.get(key, 0) + float(m.group(2))
    return [k.replace('#', str(int(v) if v == int(v) else v)) for k, v in acc.items()]

grp = OrderedDict((k, []) for k in GRUPPI)
for i in presi:
    n = N.get(i)
    if not n or n.get('classStartIndex') is not None or str(n.get('name', '')).isupper():
        continue
    grp[gruppo(n)].append(nodo(i))

gruppi = []
for k, lst in grp.items():
    if not lst:
        continue
    lst.sort(key=lambda x: (x['tipo'] != 'Notable', x['nome']))
    tutte = [s for x in lst for s in x['stats']]
    gruppi.append({'id': k, 'nome': GRUPPI[k], 'nodi': lst, 'totale': somma(tutte)[:5]})

# consigliati: opzioni «passivo» della prima fascia di upgrade.json, con i nodi del percorso
VICINI = {}
for i, n in N.items():
    for c in n.get('connections') or []:
        c = str(c['id'])
        VICINI.setdefault(i, set()).add(c)
        VICINI.setdefault(c, set()).add(i)
PERCORSI = {'p-potd': ['3823'], 'p-potent': [x for x in ['33254', '55104', '19125'] if x not in presi], 'p-es2': ['34006'], 'p-es3': ['11672', '34006', '48030'], 'p-mregen': ['8616', '43576'], 'p-int': ['8616'], 'p-manab': ['8349'], 'p-arcane': ['8616', '43576', '7971'],
            'p-esA': ['48030', '41372', '6715', '116', '62436', '34006'], 'p-esB': ['48030', '62436', '3215', '41372', '6715', '116'],
            'p-esC': ['48030', '41372', '6715', '58090', '34367', '48774'], 'p-smd2': ['36286', '14033', '34553'], 'p-ins': ['6715', '116'], 'p-es1': ['62436'], 'p-es2': ['62436', '34006'], 'p-recoup': ['58090', '34367', '48774'], 'p-melding': ['62436', '3215']}
adiacenti = set().union(*(VICINI.get(i, set()) for i in presi)) - set(presi)
for i in adiacenti:
    if N.get(i, {}).get('name') == 'Spell and Minion Damage':
        PERCORSI['p-smd'] = [i]
cons = []
for o in up['fasce'][0]['opzioni']:
    if o['tipo'] != 'passivo':
        continue
    nodi = [nodo(i) for i in PERCORSI.get(o['id'], []) if i in N]
    cons.append({'opzione': o['id'], 'titolo': o['titolo'].replace('Passivo ', '').replace('Passivi verso ', ''), 'descrizione': o['descrizione'],
                 'nota': o.get('nota'), 'punti': len(nodi) or None, 'nodi': nodi, 'affidabilita': 'DA VERIFICARE'})

out = {'schema': 'passivi/v1', 'aggiornato': stato.get('aggiornato'), 'origine': 'Albero 1.0 di PoB2 sul tuo export; consigliati calcolati con PoB2 sul tuo albero (pesi: difesa 1, danno e servitori 0,3).',
       'livello': stato['personaggio']['livello'], 'presi': sum(len(g['nodi']) for g in gruppi), 'gruppi': gruppi, 'consigliati': cons}
(ROOT / 'data' / 'passivi.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(out['presi'], [(g['nome'], len(g['nodi']), g['totale']) for g in gruppi])
print([(c['titolo'], [n['nome'] for n in c['nodi']]) for c in cons])
