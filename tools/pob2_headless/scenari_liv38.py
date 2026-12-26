"""Scenari PoB2 0.28 sul build del 26/12 (liv. 38, gemme ribilanciate: Spark Pierce I al posto di Minion Pact, Fireball 9 con Ignite II, Flame Wall con Magnified Area I, Unearth con Infernal Legion I, Scarab 9; Atto 3).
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
HO='Summon Infernal Hound'; PH='Spectre: Plague Harvester'; SC='Spectre: Adorned Scarab'
def sw(x,sk,old,new): return ad(rm(x,sk,old),sk,new)
S={'attuale':X,
 'spark_mp':sw(X,'Spark','Pierce I','Minion Pact I'),
 'spark_senza_pierce':rm(X,'Spark','Pierce I'),
 'spark_senza_pa':rm(X,'Spark','Projectile Acceleration'),
 'spark_cd':sw(X,'Spark','Projectile Acceleration','Controlled Destruction'),
 'spark_senza_muro':re.sub(r'<Input [^>]*name="flameWall(AddedDamage|Infused)"[^>]*/>','',X),
 'fireball_senza_unleash':rm(X,'Fireball','Unleash'),
 'fireball_cc':sw(X,'Fireball','Unleash','Considered Casting'),
 'warrior_rage':sw(X,'Skeletal Warrior','Elemental Army','Rage I'),
 'unearth_brut':sw(X,'Unearth','Infernal Legion I','Brutality I'),
 'fireball_fa':sw(X,'Fireball','Ignite II','Fire Attunement'),
 'hound_senza_ms':rm(X,HO,'Meat Shield I'),
 'hound_ms_brut2':sw(X,HO,'Meat Shield I','Brutality II'),
 'hound_ms_sf1':sw(X,HO,'Meat Shield I','Searing Flame I'),
 'hound_ms_fe':sw(X,HO,'Meat Shield I','Fire Exposure'),
 'hound_ma_ms2':sw(X,HO,'Magnified Area I','Meat Shield II'),
 'hound_senza_ma':rm(X,HO,'Magnified Area I'),
 'spec_rage':sw(X,PH,'Minion Splash I','Rage I'),
 'spec_ms1':sw(X,PH,'Minion Splash I','Meat Shield I'),
 'ph_ms':sw(X,PH,'Elemental Army','Meat Shield I'),
 'ph_senza_army':rm(X,PH,'Elemental Army'),
 'ph_rapid':sw(X,PH,'Elemental Army','Rapid Attacks I'),
 'scarab_army':ad(X,SC,'Elemental Army'),
 'scarab_ms':ad(X,SC,'Meat Shield I'),
 'scarab_la':ad(X,SC,'Lightning Attunement'),
 'scarab_brut2':ad(X,SC,'Brutality II'),
 'rs_fa':ad(X,'Raging Spirits','Fire Attunement'),
 'rs_senza_ff':rm(X,'Raging Spirits','Feeding Frenzy I'),
 'rs_pd':sw(X,'Raging Spirits','Feeding Frenzy I','Prolonged Duration I'),
 'ph_muster':sw(X,PH,'Minion Splash I','Muster'),
 'scarab_muster':sw(X,SC,'Elemental Armament II','Muster'),
 'fw_ignite2':sw(X,'Flame Wall','Magnified Area I','Ignite II'),
 'fw_senza_ma':rm(X,'Flame Wall','Magnified Area I'),
 'unearth_cc':ad(X,'Unearth','Considered Casting'),
 'wall_cc':ad(X,'Flame Wall','Considered Casting'),
 'fw_ignite_ca':sw(X,'Flame Wall','Prolonged Duration I','Concentrated Area'),
}
for L in (9,10,11):
    for n,k in [('Fireball','fireball'),('Spark','spark'),('Unearth','unearth'),('Flame Wall','wall'),('Raging Spirits','rs'),('Skeletal Warrior','warrior'),(SC,'scarab'),(HO,'hound'),(PH,'spectre')]:
        S[f'{k}{L}']=lvl(X,n,L)
# Elemental Weakness liv. 8 al posto di tutto il gruppo Unearth (opzione «elw»)
_e=re.search(r'name = "Elemental Weakness",\s*(?:baseTypeName = "[^"]*",\s*)?gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"',GEMS); _m=grp(X,'Unearth')
S['elw8']=X.replace(_m.group(1),f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{_e.group(1)}" level="8" nameSpec="Elemental Weakness" quality="0" skillId="{_e.group(3)}" variantId="{_e.group(2)}"/>',1)
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
NODI={'p-ins':'6715,116','p-es1':'62436','p-es2':'62436,34006','p-smd2':'34553','p-recoup':'58090,34367,48774'}
for k,n in NODI.items(): open(f'{OUT}/{k}.xml','w').write(X); open(f'{OUT}/{k}.nodi','w').write(n)
print(' '.join(list(S)+list(NODI)))
