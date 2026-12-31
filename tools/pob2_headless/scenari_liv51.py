"""Scenari PoB2 0.28 sul build del 31/12 (liv. 51, Atto 4: penalità -30 già nel suo PoB2, ATTO=4).
Cambi dal liv. 47: Vaal Guard 12 con Fire Attunement e Feeding Frenzy II, Miscreation 12, Raging Spirits con Fire Exposure,
Fireball 11, Incinerate 12 con Burgeon II, Ember Fusillade 11 nel Demon Magus, rune Desert (+14) nell'elmo, Int sull'amuleto.
Uso: scenari_liv51.py build.xml outdir [Gems.lua]. Ogni scenario cambia una cosa sola rispetto all'attuale (salvo dove scritto)."""
import re,sys
X=open(sys.argv[1]).read(); OUT=sys.argv[2]
GEMS=open(sys.argv[3] if len(sys.argv)>3 else '/home/user/PathOfBuilding-PoE2/src/Data/Gems.lua').read()
def G(name,l=1):
    e=re.search(r'name = "'+re.escape(name)+r'",\s*(?:baseTypeName = "[^"]*",\s*)?gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"',GEMS)
    return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{e.group(1)}" level="{l}" nameSpec="{name}" quality="0" skillId="{e.group(3)}" variantId="{e.group(2)}"/>'
def grp(x,first):
    for m in re.finditer(r'<Skill [^>]*>(.*?)</Skill>',x,re.S):
        if re.search(r'<Gem [^>]*nameSpec="'+re.escape(first)+'"',m.group(1)): return m
def rm(x,skill,gem):
    m=grp(x,skill); s=re.sub(r'<Gem [^>]*nameSpec="'+re.escape(gem)+r'"[^>]*/>','',m.group(0),count=1); return x.replace(m.group(0),s,1)
def ad(x,skill,gem):
    m=grp(x,skill); s=m.group(0).replace('</Skill>',G(gem)+'</Skill>'); return x.replace(m.group(0),s,1)
def sw(x,sk,old,new): return ad(rm(x,sk,old),sk,new)
def lvl(x,name,l):
    return re.sub(r'<Gem [^>]*/>',lambda m: re.sub(r'level="\d+"',f'level="{l}"',m.group(0)) if f'nameSpec="{name}"' in m.group(0) else m.group(0),x)
def attiva(x,old,new,l,supporti):
    """sostituisce il gruppo di 'old' con 'new' al livello l e i supporti dati"""
    m=grp(x,old); testa=re.match(r'<Skill [^>]*>',m.group(0)).group(0)
    return x.replace(m.group(0),testa+G(new,l)+''.join(G(s) for s in supporti)+'</Skill>',1)
def spento(x,nome):
    i=x.index(f'nameSpec="{nome}"'); j=x.rindex('<Skill enabled="true"',0,i); return x[:j]+'<Skill enabled="false"'+x[j+len('<Skill enabled="true"'):]
def mods(x,testo):
    return re.sub(r'(<CustomModifierBlock enabled="true" title="Default">).*?(</CustomModifierBlock>)',lambda m: m.group(1)+'\n'+testo+'\n'+m.group(2),x,count=1,flags=re.S)
def runa(x,vecchia,riga_v,nuova,riga_n):
    assert f'Rune: {vecchia}\n' in x and riga_v in x
    return x.replace(f'Rune: {vecchia}\n',f'Rune: {nuova}\n',1).replace(riga_v,riga_n,1)
def oggetto(x,item_id,testo):
    return re.sub(r'(<Item id="'+item_id+r'">).*?(</Item>)',lambda m: m.group(1)+'\n'+testo+m.group(2),x,count=1,flags=re.S)
HO='Summon Infernal Hound'; PH='Spectre: Plague Harvester'; MI='Spectre: Adorned Miscreation'; VG='Spectre: Vaal Guard'
S={'attuale':X,
 # 1. Fire Exposure
 'rs_senza_fe':sw(X,'Raging Spirits','Fire Exposure','Elemental Armament II'),
 'fe_sul_muro':sw(sw(X,'Raging Spirits','Fire Exposure','Elemental Armament II'),'Flame Wall','Prolonged Duration I','Fire Exposure'),
 'fe_anche_muro':sw(X,'Flame Wall','Prolonged Duration I','Fire Exposure'),
 # 2. Firestorm
 'fs_fireball':attiva(X,'Fireball','Firestorm',11,['Considered Casting','Concentrated Area','Controlled Destruction']),
 'fs_fireball_unleash':attiva(X,'Fireball','Firestorm',11,['Considered Casting','Concentrated Area','Unleash']),
 'fs_spark':attiva(X,'Spark','Firestorm',11,['Considered Casting','Concentrated Area','Rapid Casting I']),
 # 3. Flameblast (gemma XIII = liv. 13)
 'fb_spark':attiva(X,'Spark','Flameblast',13,['Rapid Casting I','Concentrated Area','Considered Casting']),
 # 5. supporti
 'vg_fa_ea1':sw(X,VG,'Fire Attunement','Elemental Armament I'),
 'vg_ff2_ff1':sw(X,VG,'Feeding Frenzy II','Feeding Frenzy I'),
 'vg_senza_ms2':rm(X,VG,'Multishot II'),
 'ph_muster':sw(X,PH,'Minion Splash I','Muster'),
 'hound_senza_ms':rm(X,HO,'Meat Shield II'),
 'hound_ms1':sw(X,HO,'Meat Shield II','Meat Shield I'),
 'hound_ms_brut2':sw(X,HO,'Meat Shield II','Brutality II'),
 'vg_ff_army':sw(X,VG,'Feeding Frenzy II','Elemental Army'),
 'misc_army':sw(X,MI,'Brutality II','Elemental Army'),
 'rs_fe_fa':sw(X,'Raging Spirits','Fire Exposure','Fire Attunement'),
 'misc_muster':sw(X,MI,'Elemental Armament II','Muster'),
 'ew_tolta':rm(X,'Demon Magus','Elemental Weakness'),
 'inc_burg2_burg1':sw(X,'Incinerate','Burgeon II','Burgeon I'),
 'inc_senza_burg':rm(X,'Incinerate','Burgeon II'),
 'fireball_cc_fa':sw(X,'Fireball','Controlled Destruction','Fire Attunement'),
 'spark_senza_muro':re.sub(r'<Input [^>]*name="flameWall(AddedDamage|Infused)"[^>]*/>','',X),
 # 6. rune
 'runa_elmo_desert_g':runa(X,'Desert Rune','{enchant}{rune}+14% to Fire Resistance','Greater Desert Rune','{enchant}{rune}+18% to Fire Resistance'),
 'runa_corazza_glacial_g':runa(X,'Lesser Glacial Rune','{enchant}{rune}+10% to Cold Resistance','Greater Glacial Rune','{enchant}{rune}+18% to Cold Resistance'),
 'runa_corazza_glacial':runa(X,'Lesser Glacial Rune','{enchant}{rune}+10% to Cold Resistance','Glacial Rune','{enchant}{rune}+14% to Cold Resistance'),
 'runa_corazza_body_g':runa(X,'Lesser Iron Rune','{enchant}{rune}14% increased Armour, Evasion and Energy Shield','Greater Body Rune','{enchant}{rune}+75 to maximum Life'),
 'runa_corazza_body':runa(X,'Lesser Iron Rune','{enchant}{rune}14% increased Armour, Evasion and Energy Shield','Body Rune','{enchant}{rune}+60 to maximum Life'),
 # 8. Halls of the Dead (tatuaggi: PoB2 0.28 ha solo la versione con gli attributi)
 'tatuaggi_res':mods(X,'+5% to Fire Resistance\n+5% to Cold Resistance\n+5% to Lightning Resistance'),
 'tatuaggi_attr':mods(X,'+5 to Strength\n+5 to Dexterity\n+5 to Intelligence'),
}
# 7. scettro Clasped
CLASPED="""Rarity: MAGIC
Count's Clasped Sceptre of the Masterful
Clasped Sceptre
Spirit: 146
Item Level: 53
Quality: 0
LevelReq: 36
Implicits: 1
Grants Skill: Level 13 Heart of Ice
{prefix}46% increased Spirit
{suffix}30% reduced Attribute Requirements
"""
wid=re.search(r'<Slot [^>]*itemId="(\d+)"[^>]*name="Weapon 1"|<Slot [^>]*name="Weapon 1"[^>]*itemId="(\d+)"',X); wid=wid.group(1) or wid.group(2)
C=oggetto(X,wid,CLASPED)
S['scettro_clasped']=spento(C,'Skeletal Warrior')
def copia(x,nome):
    m=grp(x,nome); return x.replace(m.group(0),m.group(0)+m.group(0),1)
S['scettro_clasped_2vg']=copia(S['scettro_clasped'],VG)
S['scettro_attuale_2vg']=copia(spento(X,'Skeletal Warrior'),VG)
# 9. cintura
bid=re.search(r'<Slot [^>]*itemId="(\d+)"[^>]*name="Belt"|<Slot [^>]*name="Belt"[^>]*itemId="(\d+)"',X); bid=bid.group(1) or bid.group(2)
S['cintura_wide']=oggetto(X,bid,"""Rarity: MAGIC
Wide Belt of Plenty
Wide Belt
Item Level: 49
LevelReq: 14
Implicits: 2
Has 2 Charm Slot
25% increased Flask Charges gained
{prefix}Flasks gain 0.3 charges per Second
""")
# 4. gemme XIII (liv. 13) e altri livelli
for L in (12,13,14):
    for n,k in [('Fireball','fireball'),('Spark','spark'),('Flame Wall','wall'),('Raging Spirits','rs'),(MI,'misc'),(VG,'vg'),(HO,'hound'),(PH,'spectre'),('Incinerate','inc'),('Demon Magus','magus')]:
        S[f'{k}{L}']=lvl(X,n,L)
for k,v in S.items(): open(f'{OUT}/{k}.xml','w').write(v)
NODI={'p-int8':'8349','p-es2':'34006','p-melding':'3215','p-smd2':'34553'}
for k,n in NODI.items(): open(f'{OUT}/{k}.xml','w').write(X); open(f'{OUT}/{k}.nodi','w').write(n)
print(' '.join(list(S)+list(NODI)))
