"""Scenari PoB2 sul build del 13/12 (Raging Spirits + Elemental Armament, Unearth + Minion Pact).
Uso: scenari_minionpact.py build.xml outdir [Gems.lua]. Ogni scenario cambia una cosa sola rispetto all'attuale."""
import re,sys
X=open(sys.argv[1]).read(); OUT=sys.argv[2]
GEMS=open(sys.argv[3] if len(sys.argv)>3 else '/home/user/PathOfBuilding-PoE2/src/Data/Gems.lua').read()
def G(name,l=1):  # gameId/skillId/variantId come li scrive PoB2 (senza, il supporto viene ignorato)
    e=re.search(r'name = "'+re.escape(name)+r'",\s*gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"',GEMS)
    return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{e.group(1)}" level="{l}" nameSpec="{name}" quality="0" skillId="{e.group(3)}" variantId="{e.group(2)}"/>'
def grp(x,first):  # (start,end) del gruppo che inizia con la gemma `first`
    for m in re.finditer(r'<Skill [^>]*>(.*?)</Skill>',x,re.S):
        if re.search(r'<Gem [^>]*nameSpec="'+re.escape(first)+'"',m.group(1)): return m
def rm(x,skill,gem):
    m=grp(x,skill); s=re.sub(r'<Gem [^>]*nameSpec="'+re.escape(gem)+r'"[^>]*/>','',m.group(0),count=1); return x.replace(m.group(0),s,1)
def ad(x,skill,gem):
    m=grp(x,skill); s=m.group(0).replace('</Skill>',G(gem)+'</Skill>'); return x.replace(m.group(0),s,1)
def lvl(x,name,l):
    return re.sub(r'<Gem [^>]*/>',lambda m: re.sub(r'level="\d+"',f'level="{l}"',m.group(0)) if f'nameSpec="{name}"' in m.group(0) else m.group(0),x)
S={'attuale':X,
 'rs_senza_ea':rm(X,'Raging Spirits','Elemental Armament I'),
 'unearth_senza_mp':rm(X,'Unearth','Minion Pact I'),
 'fw_ignite_ca':ad(rm(X,'Flame Wall','Prolonged Duration I'),'Flame Wall','Concentrated Area'),
 'fw_ignite_prol_ca':ad(X,'Flame Wall','Concentrated Area'),
 'fw_solo_ignite':rm(X,'Flame Wall','Prolonged Duration I'),
 'ars_senza_multishot':rm(X,'Skeletal Arsonist','Multishot I'),
 'rs5':lvl(X,'Raging Spirits',5),'fireball5':lvl(X,'Fireball',5),
}
for sup in ['Brutality I','Infernal Legion I','Minion Splash I','Elemental Army','Rage I']:
    k=sup.split()[0].lower()
    S[f'rs_ea+{k}']=ad(X,'Raging Spirits',sup)
    S[f'rs_{k}_invece_ea']=ad(rm(X,'Raging Spirits','Elemental Armament I'),'Raging Spirits',sup)
    S[f'ars_{k}_invece_ms']=ad(rm(X,'Skeletal Arsonist','Multishot I'),'Skeletal Arsonist',sup)
b=rm(X,'Unearth','Minion Pact I')  # Minion Pact spostato su un'altra abilità
for k,sk in [('mp_fireball','Fireball'),('mp_spark','Spark'),('mp_rs','Raging Spirits'),('mp_wall','Flame Wall')]: S[k]=ad(b,sk,'Minion Pact I')
for L in (5,6,7):
    for n,k in [('Fireball','fireball'),('Spark','spark'),('Skeletal Arsonist','arsonist'),('Unearth','unearth'),('Flame Wall','wall'),('Raging Spirits','rs')]:
        S[f'{k}{L}']=lvl(X,n,L)
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
# passivi: stesso build, id dei nodi passati a ricalcola.lua come secondo argomento
NODI={'p-es':'15408','p-es2':'15408,34006','p-smd':'1755','p-potd':'3823'}
for k,n in NODI.items(): open(f'{OUT}/{k}.xml','w').write(X); open(f'{OUT}/{k}.nodi','w').write(n)
print(' '.join(S))
