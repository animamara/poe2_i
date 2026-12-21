"""Aggiunge a data/equipaggiamento.json il blocco `slot`: resistenze, vita ed ES di ogni pezzo indossato,
lette dalle righe degli oggetti nell'export PoB2 (data/stato.json → equipaggiamento).

Valore di un modificatore con intervallo: min + range × (max − min), arrotondato (come PoB2).
Le righe «Bonded» delle rune non sono contate: valgono solo a certe condizioni.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
stato = json.loads((ROOT / 'data' / 'stato.json').read_text(encoding='utf-8'))
eqf = ROOT / 'data' / 'equipaggiamento.json'
eq = json.loads(eqf.read_text(encoding='utf-8'))

NOMI = {'Weapon 1': 'Scettro', 'Weapon 2': 'Focus', 'Helmet': 'Elmo', 'Body Armour': 'Corazza', 'Gloves': 'Guanti',
        'Boots': 'Stivali', 'Amulet': 'Amuleto', 'Ring 1': 'Anello 1', 'Ring 2': 'Anello 2', 'Belt': 'Cintura'}
RES = {'fire': 'fuoco', 'cold': 'freddo', 'lightning': 'fulmine', 'chaos': 'caos'}

def valore(line):
    r = re.search(r'\{range:([\d.]+)\}', line)
    t = re.sub(r'\{[^}]*\}', '', line)
    m = re.search(r'\((\d+)-(\d+)\)', t)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        v = int(a + (float(r.group(1)) if r else 0) * (b - a) + 0.5)
        t = t[:m.start()] + str(v) + t[m.end():]
    return t.strip()

slot = []
for k, nome in NOMI.items():
    righe = stato['equipaggiamento'].get(k)
    if not righe:
        continue
    v = {}
    for line in righe:
        if line.startswith(('Prefix:', 'Suffix:', 'Implicits:', 'Rarity', 'Unique ID')) or 'Bonded' in line:
            continue
        t = valore(line)
        add = lambda key, n: v.__setitem__(key, v.get(key, 0) + n)
        if m := re.match(r'^\+(\d+)% to all Elemental Resistances', t):
            for key in ('fuoco', 'freddo', 'fulmine'):
                add(key, int(m.group(1)))
        elif m := re.match(r'^\+(\d+)% to (Fire|Cold|Lightning|Chaos) Resistance', t):
            add(RES[m.group(2).lower()], int(m.group(1)))
        elif m := re.match(r'^\+(\d+) to maximum Life', t):
            add('vita', int(m.group(1)))
        elif m := re.match(r'^\+(\d+) to maximum Energy Shield', t):
            add('es', int(m.group(1)))
        elif m := re.match(r'^Energy Shield: (\d+)', t):
            add('es_base', int(m.group(1)))
        elif m := re.match(r'^\+(\d+) to Spirit', t):
            add('spirito', int(m.group(1)))
        elif m := re.match(r'^\+(\d+) to all Attributes', t):
            for key in ('forza', 'destrezza', 'intelligenza'):
                add(key, int(m.group(1)))
        elif m := re.match(r'^\+(\d+) to (Strength|Dexterity|Intelligence)$', t.strip()):
            add({'strength': 'forza', 'dexterity': 'destrezza', 'intelligence': 'intelligenza'}[m.group(2).lower()], int(m.group(1)))
        elif m := re.match(r'^\+(\d+) to (Strength|Dexterity|Intelligence) and (Strength|Dexterity|Intelligence)$', t.strip()):
            for g in (2, 3):
                add({'strength': 'forza', 'dexterity': 'destrezza', 'intelligence': 'intelligenza'}[m.group(g).lower()], int(m.group(1)))
    slot.append({'k': k, 'slot': nome, 'nome': righe[1] if len(righe) > 1 else '', 'base': righe[2] if len(righe) > 2 and not righe[2].startswith(('Unique', 'Spirit', 'Charm')) else '', 'valori': v})

eq['slot'] = slot
eq['slot_nota'] = "Valori letti dall'export PoB2, prima della penalità dell'atto. Non contate le righe «Bonded» delle rune."
eqf.write_text(json.dumps(eq, ensure_ascii=False, indent=1), encoding='utf-8')
for s in slot:
    print(s['slot'], s['nome'], s['valori'])
print('somma', {k: sum(s['valori'].get(k, 0) for s in slot) for k in ['fuoco', 'freddo', 'fulmine', 'caos', 'vita']})
