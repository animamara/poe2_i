"""Unisce i dati spettri di PoB2 (estrai_spettri.py) e il ricalcolo DPS (spettri_whatif.lua) in data/spettri.json."""
import json, re, sys, statistics
dati, tsv, out, attuale_id = sys.argv[1:5]
S = {s['id']: s for s in json.load(open(dati))['spettri']}
righe = []
for l in open(tsv):
    p = l.rstrip('\n').split('\t')
    if p[0] != 'ROW': continue
    s = S[p[1]]
    ab = []
    for x in p[4].split(';'):
        if '=' in x:
            n, v = x.rsplit('=', 1)
            ab.append([n.strip(), None if v == 'null' else round(float(v), 1)])
    best = max(ab, key=lambda a: a[1] or 0) if ab else [None, None]
    atti = [int(m) for d in s['dove'] for m in re.findall(r'\(Act (\d)\)', d)]
    righe.append(dict(id=s['id'], nome=s['nome'], spirito=s['spirito'] and int(s['spirito']),
        vita=None if p[2] == 'null' else round(float(p[2])), dps=best[1], abilita_top=best[0], abilita=ab,
        affinita=s['affinita'], ruolo=s['ruolo'], dove=s['dove'], atto_min=min(atti) if atti else None,
        mappe=any('Map' in d for d in s['dove']), res=s['res'], categoria=s['categoria']))
att = next(r for r in righe if r['id'] == attuale_id)
# solo mostri con una zona nota (gli altri non si sa dove catturarli)
righe = [r for r in righe if r['dove']]
# doppioni: stesso nome e stessi numeri → una riga con le zone unite
uniq = {}
for r in righe:
    k = (r['nome'], r['spirito'], r['dps'], r['vita'])
    if k in uniq: uniq[k]['dove'] = sorted(set(uniq[k]['dove']) | set(r['dove']))
    else: uniq[k] = r
righe = list(uniq.values())
med = statistics.median([r['dps'] for r in righe if r['dps']])
for r in righe: r['anomalo'] = bool(r['dps'] and r['dps'] > 10 * med)
righe.sort(key=lambda r: -(r['dps'] or 0))
json.dump(dict(schema='spettri/v1', aggiornato=sys.argv[5], fonte='pob2-spectres-data',
    base=dict(build='liv. 26 (export 21/12, Infernalist)', gemma='Spectre (Bind Spectre) liv. 7', supporti='Brutality II + Minion Splash I (come nel tuo export): Brutality vale solo per il danno fisico, quindi gli spettri a danno elementale qui risultano penalizzati (con loro cambieresti supporti)',
              nemico='senza resistenze, Atto 2', nota='DPS di un singolo spettro calcolato da PoB2 0.27 con il tuo build. Le abilità che PoB2 non sa calcolare non contano.'),
    mediana_dps=round(med, 1), attuale=att, spettri=righe), open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(righe), 'mediana', med, 'anomali', [r['nome'] for r in righe if r['anomalo']], 'attuale', att['dps'], att['vita'])
