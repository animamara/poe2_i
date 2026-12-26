"""Aggiunge a data/crafting.json, per ogni pezzo, cosa porta OGGI (richiesta di Giuseppe, 26/12): Forza, Intelligenza, Destrezza,
Spirito e livelli alle gemme. Legge data/equipaggiamento.json (valori già letti dall'export) e data/stato.json (righe dell'oggetto).
Rilanciare dopo genera_slot.py a ogni export. Uso: python3 tools/genera_porta.py"""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent / 'data'
eq = json.load(open(R / 'equipaggiamento.json')); st = json.load(open(R / 'stato.json')); cr = json.load(open(R / 'crafting.json'))
SLOT = {'guanti': ['Gloves'], 'focus': ['Weapon 2'], 'stivali': ['Boots'], 'corazza': ['Body Armour'], 'cintura': ['Belt'],
        'scettro': ['Weapon 1'], 'anelli': ['Ring 1', 'Ring 2'], 'elmo': ['Helmet'], 'amuleto': ['Amulet']}
V = {s['k']: s['valori'] for s in eq['slot']}
NOMI = {s['k']: s['nome'] for s in eq['slot']}
def porta(slot):
    v, righe, out = V.get(slot, {}), st['equipaggiamento'].get(slot, []), []
    for k, n in (('forza', 'Forza'), ('intelligenza', 'Intelligenza'), ('destrezza', 'Destrezza')):
        if v.get(k): out.append({'k': k, 't': f"{n} +{v[k]}"})
    sp = next((int(m.group(1)) for l in righe for m in [re.match(r'Spirit: (\d+)$', l)] if m), None)
    if sp: out.append({'k': 'spirito', 't': f"Spirito {sp}"})
    elif v.get('spirito'): out.append({'k': 'spirito', 't': f"Spirito +{v['spirito']}"})
    for l in righe:
        m = re.search(r'\+(\d+) to Level of all (Spell|Minion) Skills', l)
        if m: out.append({'k': 'livelli', 't': f"+{m.group(1)} livello {'incantesimi' if m.group(2) == 'Spell' else 'servitori'}"})
    return out
for p in cr['pezzi']:
    sl = SLOT[p['k']]
    p['porta'] = [dict(x, dove=NOMI.get(s)) if len(sl) > 1 else x for s in sl for x in porta(s)]
cr['porta_nota'] = "Cosa porta oggi il pezzo che indossi (export PoB2): se lo cambi, il nuovo deve tenerlo o devi recuperarlo altrove."
json.dump(cr, open(R / 'crafting.json', 'w'), ensure_ascii=False, indent=1)
print([(p['k'], [x['t'] for x in p['porta']]) for p in cr['pezzi']])
