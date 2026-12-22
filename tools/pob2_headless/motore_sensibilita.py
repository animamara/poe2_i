"""Misura con PoB2 senza interfaccia come cambia il DPS di ogni abilità del build:
- livello di ogni gemma da quello attuale fino a +6 (tabella per livello);
- +10% di ogni tipo di «increased» (incantesimi, fuoco, elementale, servitori, velocità…).
Scrive data/motore.json, che il motore dell'app usa per ricalcolare il DPS senza export.

Uso (da PathOfBuilding-PoE2/src, con ricalcola.lua copiato lì):
  python3 <repo>/tools/pob2_headless/motore_sensibilita.py <build.xml> <atto> <luajit>
"""
import json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD, ATTO, LUAJIT = sys.argv[1], sys.argv[2], sys.argv[3]
xml0 = Path(BUILD).read_text(encoding='utf-8')
ENV = dict(os.environ, ATTO=ATTO, LUA_PATH='../runtime/lua/?.lua;../runtime/lua/?/init.lua;;')
MINION = {'Skeletal Warrior', 'Skeletal Arsonist', 'Raging Spirits', 'Summon Infernal Hound', 'Spectre: Plague Harvester', 'Spectre: Adorned Scarab'}

MODS = {
    'spell': '10% increased Spell Damage', 'fire': '10% increased Fire Damage', 'lightning': '10% increased Lightning Damage',
    'cold': '10% increased Cold Damage', 'elemental': '10% increased Elemental Damage', 'physical': '10% increased Physical Damage',
    'damage': '10% increased Damage', 'minion': 'Minions deal 10% increased Damage', 'cast': '10% increased Cast Speed',
    'minion_speed': 'Minions have 10% increased Attack and Cast Speed',
}

def run(xml):
    p = Path('/tmp/motore_scenario.xml')
    p.write_text(xml, encoding='utf-8')
    out = subprocess.run([LUAJIT, 'ricalcola.lua', str(p)], env=ENV, capture_output=True, text=True, timeout=120).stdout
    line = next(l for l in out.splitlines() if l.startswith('RESULT '))
    r = json.loads(line[7:])
    return {g['nome']: (g['minion_dps'] if g['nome'] in MINION else g['dps']) for g in r['gruppi']}

def con_mod(xml, line):
    return xml.replace('<ConfigSet id="1" title="Default">', f'<ConfigSet id="1" title="Default">\n\t\t\t<Input name="customMods" string="{line}"/>', 1)

def con_livello(xml, nome, liv):
    pat = re.compile(r'(<Gem [^>]*?level=")(\d+)("[^>]*nameSpec="' + re.escape(nome) + r'")')
    xml2, n = pat.subn(lambda m: m.group(1) + str(liv) + m.group(3), xml, count=1)
    assert n == 1, nome
    return xml2

base = run(xml0)
print('base', base)
livelli_attuali = {m.group(2): int(m.group(1)) for m in re.finditer(r'<Gem [^>]*?level="(\d+)"[^>]*nameSpec="([^"]+)"', xml0) if m.group(2) in base}
out = {'schema': 'motore/v1', 'origine': f'PoB2 senza interfaccia su {Path(BUILD).name}, atto {ATTO}, nemico senza resistenze',
       'base': base, 'livello_export': livelli_attuali, 'per_livello': {}, 'aumenti': {}, 'pool': {}}
for nome, l0 in livelli_attuali.items():
    # tutte le abilità: alzare Flame Wall cambia anche Spark e Fireball che la attraversano
    tab = {str(l0): base}
    for d in range(1, 7):
        tab[str(l0 + d)] = run(con_livello(xml0, nome, l0 + d))
    out['per_livello'][nome] = tab
    print(nome, {l: round(v[nome], 2) for l, v in tab.items()})
for k, line in MODS.items():
    r = run(con_mod(xml0, line))
    out['aumenti'][k] = {n: (r[n] / base[n] - 1) if base[n] else 0 for n in base}
    print(k, {n: round(v, 4) for n, v in out['aumenti'][k].items()})
# pool di «increased» equivalente: +10% dà un rapporto (1+I+0,1)/(1+I) = 1+s  →  I = 0,1/s − 1
for n in base:
    out['pool'][n] = {}
    for k in MODS:
        s = out['aumenti'][k][n]
        out['pool'][n][k] = round(0.1 / s - 1, 4) if s > 0.002 else None
(ROOT / 'data' / 'motore.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out['pool'], indent=1))
