"""Scenari PoB2 0.28 sul build del 27/12 sera (liv. 45: Havoc Visor +2 servitori, Demon Magus con Elemental Weakness, Living Bomb ed Ember Fusillade, Incinerate con Considered Casting e Searing Flame II).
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
 'fireball_fa':sw(X,'Fireball','Unleash','Fire Attunement'),
 'fireball_ig2':sw(X,'Fireball','Unleash','Ignite II'),
 'hound_senza_ms':rm(X,HO,'Meat Shield II'),
 'hound_ms_brut2':sw(X,HO,'Meat Shield II','Brutality II'),
 'hound_ms_sf1':sw(X,HO,'Meat Shield II','Searing Flame I'),
 'hound_ms1':sw(X,HO,'Meat Shield II','Meat Shield I'),
 'ph_ms':sw(X,PH,'Elemental Army','Meat Shield I'),
 'ph_senza_army':rm(X,PH,'Elemental Army'),
 'ph_rapid':sw(X,PH,'Elemental Army','Rapid Attacks I'),
 'ph_muster':sw(X,PH,'Minion Splash I','Muster'),
 'scarab_senza_brut2':rm(X,SC,'Brutality II'),
 'scarab_army':sw(X,SC,'Brutality II','Elemental Army'),
 'scarab_ms':sw(X,SC,'Brutality II','Meat Shield I'),
 'scarab_la':sw(X,SC,'Brutality II','Lightning Attunement'),
 'scarab_muster':sw(X,SC,'Elemental Armament II','Muster'),
 'rs_fa':ad(X,'Raging Spirits','Fire Attunement'),
 'rs_senza_ff':rm(X,'Raging Spirits','Feeding Frenzy I'),
 'fw_ignite2':sw(X,'Flame Wall','Magnified Area I','Ignite II'),
 'wall_cc':ad(X,'Flame Wall','Considered Casting'),
 'fw_ignite_ca':sw(X,'Flame Wall','Prolonged Duration I','Concentrated Area'),
 'ew_tolta':rm(X,'Demon Magus','Elemental Weakness'),
 'dm_senza_lb':rm(X,'Demon Magus','Living Bomb'),
 'dm_senza_ember':rm(X,'Demon Magus','Ember Fusillade'),
 'inc_senza_cc':rm(X,'Incinerate','Considered Casting'),
 'inc_senza_sf':rm(X,'Incinerate','Searing Flame II'),
 'inc_cc_wild':sw(X,'Incinerate','Considered Casting','Wildfire'),
 'inc_cc_burg':sw(X,'Incinerate','Considered Casting','Burgeon I'),
 'inc_sf_wild':sw(X,'Incinerate','Searing Flame II','Wildfire'),
 'inc_sf_burg':sw(X,'Incinerate','Searing Flame II','Burgeon I'),
 'inc_cc_fa':sw(X,'Incinerate','Considered Casting','Fire Attunement'),
 'inc_cc_ig2':sw(X,'Incinerate','Considered Casting','Ignite II'),
 'inc_wild_burg':sw(sw(X,'Incinerate','Considered Casting','Wildfire'),'Incinerate','Searing Flame II','Burgeon I'),
 'inc_3_wild':ad(X,'Incinerate','Wildfire'),
 'inc_3_burg':ad(X,'Incinerate','Burgeon I'),
 'inc_3_fa':ad(X,'Incinerate','Fire Attunement'),
}

CORONA="""Rarity: UNIQUE
Corona of the Red Sun
Warrior Greathelm
Armour: 298
LevelReq: 36
Implicits: 0
{tags:defences,armour}{range:0.8}(40-60)% increased Armour
{tags:resource,life}{range:0.85}+(60-80) to maximum Life
{tags:elemental_resistance,fire_resistance,elemental,fire,resistance}{range:0.8}+(20-25)% to Fire Resistance
25% increased Light Radius
{tags:resource,life}{range:0.18}Leech (5-15)% of Physical Attack Damage as Life against Ignited Enemies
{tags:elemental,fire}Life Leech recovers based on your Fire damage as well as Physical damage
Leeching Life from your Hits causes Allies in your Presence to
also Leech the same amount of Life
"""
def elmo(x,testo):
    return re.sub(r'(<Item id="27">).*?(</Item>)',lambda m: m.group(1)+'\n'+testo+m.group(2),x,count=1,flags=re.S)
def spento(x,nome):
    i=x.index(f'nameSpec="{nome}"'); j=x.rindex('<Skill enabled="true"',0,i); return x[:j]+'<Skill enabled="false"'+x[j+len('<Skill enabled="true"'):]
S['elmo_piu1']=X.replace('+2 to Level of all Minion Skills','+1 to Level of all Minion Skills',1)
S['arson_tolto']=spento(X,'Skeletal Arsonist')
def dentro(x,nome):  # copia la gemma attiva (stesso livello) nel gruppo del Demon Magus
    g=re.search(r'<Gem [^>]*nameSpec="'+nome+r'"[^>]*/>',x).group(0); m=grp(x,'Demon Magus'); return x.replace(m.group(0),m.group(0).replace('</Skill>',g+'</Skill>'),1)
for L in (10,11,12):
    for n,k in [('Fireball','fireball'),('Spark','spark'),('Flame Wall','wall'),('Raging Spirits','rs'),('Elemental Weakness','ew'),('Skeletal Warrior','warrior'),(SC,'scarab'),(HO,'hound'),(PH,'spectre'),('Skeletal Arsonist','arson'),('Incinerate','inc')]:
        S[f'{k}{L}']=lvl(X,n,L)
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
NODI={'p-es1':'62436','p-es2':'62436,34006','p-melding':'62436,3215','p-smd2':'34553','p-recoup':'58090,34367,48774'}
for k,n in NODI.items(): open(f'{OUT}/{k}.xml','w').write(X); open(f'{OUT}/{k}.nodi','w').write(n)
print(' '.join(list(S)+list(NODI)))
