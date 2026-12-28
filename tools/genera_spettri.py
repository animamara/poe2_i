"""data/spettri.json: dati spettri di PoB2 (estrai_spettri.py) + DPS e vita per livello della gemma (pob2_headless/spettri_livelli.lua).

Uso: python3 -I tools/genera_spettri.py data/spettri_pob2.json <set1.tsv> <set2.tsv> data/spettri.json <data>
set1 = spettro 1 di USO, set2 = spettro 2: ogni set ha i supporti che Giuseppe monta su quello spettro.
Per gli altri spettri vale il set che rende di più al primo livello; per i due montati vale il loro.
"""
import json, re, sys, statistics
dati, t1, t2, out, data = sys.argv[1:6]
LIVELLI = list(range(7, 15))
SET = ['Brutality II + Minion Splash I + Elemental Army', 'Rapid Attacks I + Elemental Armament II + Brutality II']
USO = {'Plague Harvester': 0, 'Adorned Miscreation': 1}
ATTUALE = 'Metadata/Monsters/PlagueBringer/PlagueBringer'
S = {s['id']: s for s in json.load(open(dati))['spettri']}
f1 = lambda x: None if x == 'null' else round(float(x), 1)

def leggi(p):
    o = {}
    for l in open(p):
        c = l.rstrip('\n').split('\t')
        if c[0] != 'ROW': continue
        ab = [[n.strip(), f1(v)] for n, v in (x.rsplit('=', 1) for x in c[4].split(';') if '=' in x)]
        o[c[1]] = dict(d=[f1(x) for x in c[2].split(',')], v=[None if x == 'null' else round(float(x)) for x in c[3].split(',')], ab=ab)
    return o

T = [leggi(t1), leggi(t2)]
righe = []
for i, s in S.items():
    if not s['dove'] or i not in T[0] or i not in T[1]: continue
    r = [t[i] for t in T]
    k = USO.get(s['nome'], 1 if (r[1]['d'][0] or 0) > (r[0]['d'][0] or 0) else 0)
    x = r[k]
    atti = [int(m) for d in s['dove'] for m in re.findall(r'\(Act (\d)\)', d)]
    best = max(x['ab'], key=lambda a: a[1] or 0) if x['ab'] else [None, None]
    calc = bool(x['d'][0])
    righe.append(dict(id=i, nome=s['nome'], spirito=s['spirito'] and int(s['spirito']), vita=x['v'][0], dps=x['d'][0] or None,
        sup=k, dps_altro=r[1 - k]['d'][0], l=dict(d=x['d'], v=x['v']) if calc else None,
        abilita_top=best[0] if calc else None, abilita=x['ab'], affinita=s['affinita'], ruolo=s['ruolo'], dove=s['dove'],
        atto_min=min(atti) if atti else None, mappe=any('Map' in d for d in s['dove']), res=s['res'], categoria=s['categoria']))
att = next(r for r in righe if r['id'] == ATTUALE)
# doppioni: stesso nome e stessi numeri → una riga con le zone unite
uniq = {}
for r in righe:
    k = (r['nome'], r['spirito'], r['dps'], r['vita'])
    if k in uniq:
        u = uniq[k]; u['dove'] = sorted(set(u['dove']) | set(r['dove']))
        a = [x['atto_min'] for x in (u, r) if x['atto_min'] is not None]
        u['atto_min'] = min(a) if a else None; u['mappe'] = u['mappe'] or r['mappe']
    else: uniq[k] = r
righe = list(uniq.values())
med = statistics.median([r['dps'] for r in righe if r['dps']])
for r in righe: r['anomalo'] = bool(r['dps'] and r['dps'] > 10 * med)
righe.sort(key=lambda r: -(r['dps'] or 0))
json.dump(dict(schema='spettri/v2', aggiornato=data, fonte='pob2-spectres-data', livelli=LIVELLI, set_supporti=SET,
    base=dict(build='liv. 47 (export 28/12, PoB2 0.28)', gemma='Spectre (Bind Spectre) liv. 7-14',
              supporti='per ogni spettro il migliore tra i due abbinamenti che usi: ' + ' oppure '.join(SET),
              nemico='senza resistenze, Atto 3', nota='DPS di un singolo spettro calcolato da PoB2 0.27 con il tuo build. Le abilità che PoB2 non sa calcolare non contano.'),
    mediana_dps=round(med, 1), attuale=att, spettri=righe), open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(righe), 'mediana', med, 'anomali', [r['nome'] for r in righe if r['anomalo']], 'attuale', att['dps'], att['l'])
