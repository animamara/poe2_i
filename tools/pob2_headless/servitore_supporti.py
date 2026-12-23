"""Aggiunge supporti al gruppo di una gemma servitore. Uso: servitore_supporti.py build.xml outdir "Skeletal Warrior" "Sup A,Sup B;..." [togli1,togli2]"""
import re,sys
X=open(sys.argv[1]).read(); OUT=sys.argv[2]; GEM=sys.argv[3]; TOGLI=[t for t in (sys.argv[5] if len(sys.argv)>5 else '').split(',') if t]
import os
GEMS=open(os.environ.get('POB','/home/user/PathOfBuilding-PoE2')+'/src/Data/Gems.lua').read()
def G(name):
    e=re.search(r'name = "'+re.escape(name)+r'",\s*gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"',GEMS)
    return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{e.group(1)}" level="1" nameSpec="{name}" quality="0" skillId="{e.group(3)}" variantId="{e.group(2)}"/>'
sk=[m for m in re.finditer(r'<Skill [^>]*>.*?</Skill>',X,re.S) if f'nameSpec="{GEM}"' in m.group(0)][0]
for i,combo in enumerate(['']+sys.argv[4].split(';')):
    body=sk.group(0)
    for t in (TOGLI if combo else []): body=re.sub(r'<Gem [^>]*nameSpec="'+re.escape(t)+r'"[^>]*/>','',body)
    body=body.replace('</Skill>',''.join(G(s) for s in combo.split(',') if s)+'</Skill>')
    open(f'{OUT}/{i:02d}.xml','w').write(X[:sk.start()]+body+X[sk.end():]); open(f'{OUT}/{i:02d}.txt','w').write(combo or 'attuale')
