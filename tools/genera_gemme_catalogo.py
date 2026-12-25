"""data/gemme_catalogo.json dalle righe di pob2_headless/gemme_catalogo.lua.
Uso: python3 -I tools/genera_gemme_catalogo.py <gem_*.txt> ... data/gemme_catalogo.json <data>"""
import json, sys
*src, out, data = sys.argv[1:]
G, base, err = {}, None, []
for f in src:
    for l in open(f):
        if l.startswith('ROW '):
            r = json.loads(l[4:]); r['desc'] = (r.get('desc') or '').strip()
            for k in ('attr',): r.pop(k, None)
            G.setdefault(r['id'], r)
        elif l.startswith('BASE '): base = json.loads(l[5:])
        elif l.startswith('ERR') or 'base cambiata' in l: err.append(l.strip()[:200])
pul = lambda n: n.replace('Spectre: ', '')
L = sorted(G.values(), key=lambda r: r['nome'])
json.dump(dict(schema='gemme_catalogo/v1', aggiornato=data, origine='PoB2 0.28 sul build liv. 37 (export 25/12 sera), Atto 3, nemico senza resistenze',
    livelli=list(range(7, 15)), base={pul(k): v for k, v in base.items()}, gemme=L), open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(L), 'attive', sum(not r['sup'] for r in L), 'con dps', sum(1 for r in L if r.get('dps')), 'con effetto', sum(1 for r in L if r.get('eff')), 'errori', err[:5])
