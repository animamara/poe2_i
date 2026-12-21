import re, json, sys
src = open(sys.argv[1], encoding='utf-8').read()
blocks = re.split(r'\nminions\["', src)[1:]
out = []
def num(b, k):
    m = re.search(r'\n\t%s = (-?[\d.]+),' % k, b); return float(m.group(1)) if m else None
def lst(b, k):
    m = re.search(r'\n\t%s = \{(.*?)\n?\t?\},' % k, b, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []
for b in blocks:
    mid = b.split('"]')[0]
    name = re.search(r'name = "([^"]+)"', b).group(1)
    tags = lst(b, 'monsterTags')
    aff = [t.replace('_affinity','') for t in tags if t.endswith('_affinity')]
    ruolo = [r for r in ('melee','ranged','caster') if r in tags]
    out.append(dict(id=mid, nome=name, spirito=num(b,'spectreReservation'),
        vita_x=num(b,'life'), danno_x=num(b,'damage'), tempo_attacco=num(b,'attackTime'),
        res=dict(fuoco=num(b,'fireResist'), freddo=num(b,'coldResist'), fulmine=num(b,'lightningResist'), caos=num(b,'chaosResist')),
        categoria=(re.search(r'monsterCategory = "([^"]+)"', b) or [None,None])[1],
        affinita=aff, ruolo=ruolo, dove=lst(b,'spawnLocation'), abilita=lst(b,'skillList')))
json.dump(dict(schema='spettri/v1', fonte='PoB2 src/Data/Spectres.lua', n=len(out), spettri=out), open(sys.argv[2],'w'), ensure_ascii=False, indent=1)
print(len(out), sum(1 for s in out if s['spirito']))
