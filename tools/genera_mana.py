"""Genera data/mana.json (riquadro Mana): valori PoB2 di oggi e con ogni opzione di upgrade.json. Nessuna stima: se PoB2 non dà il dato resta null.
Uso, a ogni nuovo export e dopo scenari_livNN.py, genera_livNN.py e genera_debolezze.py:
  ATTO=3 python3 tools/genera_mana.py <cartella scenari> <PathOfBuilding-PoE2/src> <luajit> <debolezze_livNN.json> <livello> <data export AAAA-MM-GG>
Le opzioni gemma usano <id>.xml, i passivi <id>.nodi. LUA_CPATH deve trovare lua-utf8.so (vedi pob2_headless/README.md)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SC, SRC, LJ, DEB, LIV, DATA = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), str(Path(sys.argv[3]).resolve()), json.load(open(sys.argv[4])), int(sys.argv[5]), sys.argv[6]
LUA = str(R / 'tools/pob2_headless/mana_riquadro.lua')
up = json.load(open(R / 'data/upgrade.json'))
ALIAS = {}  # id dell'opzione -> nome dello scenario, quando sono diversi
manab = [c for c in DEB['candidati'] if any(o['id'] == 'p-manab' and f"nodo {c['id']})" in o['descrizione'] for f in up['fasce'] for o in f['opzioni'])]
env = dict(os.environ, LUA_PATH='../runtime/lua/?.lua;../runtime/lua/?/init.lua;;')
def run(k):
    xml, nodi, mod = SC / 'attuale.xml', '', ''
    if k == 'p-int': mod = '+5 to Intelligence'
    elif k == 'p-manab' and manab: nodi = ','.join(map(str, manab[0]['path']))
    elif k != 'attuale':
        n = ALIAS.get(k, k); xml = SC / f'{n}.xml'
        if not xml.exists(): return k, None
        if (SC / f'{n}.nodi').exists(): nodi = (SC / f'{n}.nodi').read_text()
    p = subprocess.run([LJ, LUA, str(xml), nodi, mod], cwd=SRC, env=env, capture_output=True, text=True)
    r = [l[5:] for l in p.stdout.splitlines() if l.startswith('MANA ')]
    if not r: print('MANCA', k, (p.stdout + p.stderr)[-300:], file=sys.stderr); return k, None
    m = json.loads(r[0])
    return k, {'mana_max': m['mana_max'], 'regen_s': m['regen_s'], 'incantesimi': {x.pop('nome'): x for x in m['incantesimi']}}
# scelte di Giuseppe non ancora nell'export: il riquadro le mostra sotto l'incantesimo, con il consumo dell'opzione
SCELTE = {}  # 26/12 sera: Considered Casting su Fireball ora è nell'export
ids = ['attuale'] + [o['id'] for f in up['fasce'] for o in f['opzioni']]
solo = [x for x in os.getenv('SOLO', '').split(',') if x]  # SOLO=id,id ricalcola solo quelle opzioni
if solo: ids = ['attuale'] + solo
with ThreadPoolExecutor(4) as ex: res = dict(ex.map(run, ids))
if not res['attuale']: sys.exit('build attuale non calcolato')
att = res.pop('attuale')
if solo: res = {**json.load(open(R / 'data/mana.json'))['opzioni'], **res}
vecchio = json.load(open(R / 'data/mana.json')) if (R / 'data/mana.json').exists() else {}
json.dump({'schema': 'mana/v1', 'livello': LIV, 'export': DATA,
           'origine': f'PoB2 0.28 sul tuo export (liv. {LIV}): costo × lanci al secondo; rigenerazione naturale, senza fiasca del mana',
           'attuale': att, 'scelte': SCELTE, 'magus': vecchio.get('magus'), 'opzioni': res}, open(R / 'data/mana.json', 'w'), ensure_ascii=False, indent=1)
print({k: (v and (v['mana_max'], v['regen_s'], {n: x['consumo_s'] for n, x in v['incantesimi'].items()})) for k, v in res.items()})
