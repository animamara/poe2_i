"""Scenari PoB2 sul build del 20/12 (liv. 24, export PoB2 0.27 con config Atto 2 e Spark attraverso Flame Wall).
Uso: scenari_liv17.py build.xml outdir [Gems.lua]. Ogni scenario cambia una cosa sola rispetto all'attuale."""
import re,sys
X=open(sys.argv[1]).read(); OUT=sys.argv[2]
GEMS=open(sys.argv[3] if len(sys.argv)>3 else '/home/user/PathOfBuilding-PoE2/src/Data/Gems.lua').read()
def G(name,l=1):  # gameId/skillId/variantId come li scrive PoB2 (senza, il supporto viene ignorato)
    e=re.search(r'name = "'+re.escape(name)+r'",\s*gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"',GEMS)
    return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{e.group(1)}" level="{l}" nameSpec="{name}" quality="0" skillId="{e.group(3)}" variantId="{e.group(2)}"/>'
def grp(x,first):
    for m in re.finditer(r'<Skill [^>]*>(.*?)</Skill>',x,re.S):
        if re.search(r'<Gem [^>]*nameSpec="'+re.escape(first)+'"',m.group(1)): return m
def rm(x,skill,gem):
    m=grp(x,skill); s=re.sub(r'<Gem [^>]*nameSpec="'+re.escape(gem)+r'"[^>]*/>','',m.group(0),count=1); return x.replace(m.group(0),s,1)
def ad(x,skill,gem):
    m=grp(x,skill); s=m.group(0).replace('</Skill>',G(gem)+'</Skill>'); return x.replace(m.group(0),s,1)
def lvl(x,name,l):
    return re.sub(r'<Gem [^>]*/>',lambda m: re.sub(r'level="\d+"',f'level="{l}"',m.group(0)) if f'nameSpec="{name}"' in m.group(0) else m.group(0),x)
S={'attuale':X,
 'spark_senza_mp':rm(X,'Spark','Minion Pact I'),
 'ars_senza_multishot':rm(X,'Skeletal Arsonist','Multishot I'),
 'ars_senza_ea':rm(X,'Skeletal Arsonist','Elemental Armament I'),
 'warrior_senza_rage':rm(X,'Skeletal Warrior','Rage I'),
 'spark_senza_muro':re.sub(r'<Input [^>]*name="flameWall(AddedDamage|Infused)"[^>]*/>','',X),
 'unearth_senza_brutality':rm(X,'Unearth','Brutality I'),
 'fw_ignite_ca':ad(rm(X,'Flame Wall','Prolonged Duration I'),'Flame Wall','Concentrated Area'),
}
b=rm(X,'Spark','Minion Pact I')
for k,sk in [('mp_fireball','Fireball'),('mp_unearth','Unearth'),('mp_wall','Flame Wall')]: S[k]=ad(b,sk,'Minion Pact I')
for L in (7,8,9):
    for n,k in [('Fireball','fireball'),('Spark','spark'),('Skeletal Arsonist','arsonist'),('Unearth','unearth'),('Flame Wall','wall'),('Raging Spirits','rs')]:
        S[f'{k}{L}']=lvl(X,n,L)
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
NODI={'p-es2':'34006','p-smd':'1755','p-potd':'3823','p-potent':'19125,55104,33254'}
for k,n in NODI.items(): open(f'{OUT}/{k}.xml','w').write(X); open(f'{OUT}/{k}.nodi','w').write(n)
print(' '.join(list(S)+list(NODI)))
