"""Aggiunge a data/mana.json il blocco `magus`: costo a lancio degli incantesimi dati al Demon Magus, per livello della gemma.
Due costi per livello: `con` = metà del costo PoB2 con i bonus di Giuseppe (efficienza del mana, +livelli incantesimi), `senza` = metà del costo base della gemma (gemme_catalogo.json). Non è documentato se i suoi bonus valgano per il Magus. Metà (dati di gioco: active_skill_minion_mana_cost_+%_final = -50, parent_pays_for_me). La frequenza dei lanci NON è nota: la misura Giuseppe nell'app (CFG.mag).
Uso, dopo genera_mana.py: LUA_CPATH=... ATTO=3 python3 tools/genera_mana_magus.py tools/pob2_headless/build_livNN.xml <PathOfBuilding-PoE2/src> <luajit>
Aggiornare INC quando Giuseppe cambia gli incantesimi (livello None = non noto, lo sceglie nell'app)."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
XML, SRC, LJ = open(sys.argv[1]).read(), Path(sys.argv[2]).resolve(), str(Path(sys.argv[3]).resolve())
INC = {'Elemental Weakness': 9, 'Living Bomb': 9, 'Ember Fusillade': 9}  # export 27/12 sera: tutti e tre nel Magus a liv. 9
LIV = range(7, 14)
VISTO = "Visto da te in gioco (27/12): con i soli servitori il mana quasi non scende; quando lanci anche tu cala, ma non resti a secco."
GEMS = open(SRC / 'Data/Gems.lua').read()
def gem(n, l):
    e = re.search(r'name = "' + re.escape(n) + r'",\s*(?:baseTypeName = "[^"]*",\s*)?gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"', GEMS)
    return f'<Skill enabled="true" label="" mainActiveSkill="1"><Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{e[1]}" level="{l}" nameSpec="{n}" quality="0" skillId="{e[3]}" variantId="{e[2]}"/></Skill>'
casi = [(n, l) for n in INC for l in LIV]
i = XML.rindex('</SkillSet>')
with tempfile.NamedTemporaryFile('w', suffix='.xml') as f:
    f.write(XML[:i] + ''.join(gem(*c) for c in casi) + XML[i:]); f.flush()
    p = subprocess.run([LJ, str(R / 'tools/pob2_headless/mana_riquadro.lua'), f.name], cwd=SRC, capture_output=True, text=True, env=dict(os.environ, LUA_PATH='../runtime/lua/?.lua;../runtime/lua/?/init.lua;;'))
m = json.loads([l[5:] for l in p.stdout.splitlines() if l.startswith('MANA ')][0])['incantesimi'][-len(casi):]
assert [x['nome'] for x in m] == [c[0] for c in casi], [x['nome'] for x in m]
GC = json.load(open(R / 'data/gemme_catalogo.json'))
RAW = {g['nome']: dict(zip(GC['livelli'], g['mana'])) for g in GC['gemme'] if g['nome'] in INC}
inc = {n: {'livello': l, 'costi': {}} for n, l in INC.items()}
for (n, l), x in zip(casi, m): inc[n]['costi'][str(l)] = {'con': x['costo'] / 2, 'senza': RAW[n][l] / 2}
M = json.load(open(R / 'data/mana.json'))
M['magus'] = {'incantesimi': inc, 'visto': VISTO}
json.dump(M, open(R / 'data/mana.json', 'w'), ensure_ascii=False, indent=1)
print(inc)
