"""Scenari PoB2 0.28 sul build del 01/01/2027 (liv. 52, Atto 4, 2 Vaal Guard, Hulking Minions sul segugio, Flameblast montato).
Domande di Giuseppe: scettro (tenere, migliorare o cambiare) e Flameblast al posto di Fireball.
Uso: scenari_liv52.py build.xml outdir"""
import re,sys
X=open(sys.argv[1]).read(); OUT=sys.argv[2]
GEMS=open('/home/user/PathOfBuilding-PoE2/src/Data/Gems.lua').read()
def G(name,l=1):
    e=re.search(r'name = "'+re.escape(name)+r'",\s*(?:baseTypeName = "[^"]*",\s*)?gameId = "([^"]+)",\s*variantId = "([^"]+)",\s*grantedEffectId = "([^"]+)"',GEMS)
    return f'<Gem count="1" enableGlobal1="true" enableGlobal2="true" enabled="true" gemId="{e.group(1)}" level="{l}" nameSpec="{name}" quality="0" skillId="{e.group(3)}" variantId="{e.group(2)}"/>'
def grp(x,first):
    for m in re.finditer(r'<Skill [^>]*>(.*?)</Skill>',x,re.S):
        if re.search(r'<Gem [^>]*nameSpec="'+re.escape(first)+'"',m.group(1)): return m
def spento(x,nome):
    m=grp(x,nome); t=re.match(r'<Skill [^>]*>',m.group(0)).group(0); assert 'enabled="true"' in t
    return x.replace(m.group(0),m.group(0).replace(t,t.replace('enabled="true"','enabled="false"',1),1),1)
def oggetto(x,item_id,testo):
    return re.sub(r'(<Item id="'+item_id+r'">).*?(</Item>)',lambda m: m.group(1)+'\n'+testo+m.group(2),x,count=1,flags=re.S)
def sw(x,sk,old,new):
    if sk=='Spectre: Vaal Guard' and x.count('nameSpec="Spectre: Vaal Guard"')==2 and not getattr(sw,'_in',0):
        sw._in=1; y=sw(x,sk,old,new); z=y.replace(grp(y,sk).group(0),'@@',1); z=sw(z,sk,old,new).replace('@@',grp(y,sk).group(0),1); sw._in=0; return z
    m=grp(x,sk); s=re.sub(r'<Gem [^>]*nameSpec="'+re.escape(old)+r'"[^>]*/>',G(new),m.group(0),count=1); return x.replace(m.group(0),s,1)
wid=re.search(r'<Slot itemId="(\d+)"[^>]*name="Weapon 1"',X).group(1)
ATT="""Rarity: RARE
Damnation Grinder
Rattling Sceptre
Item Level: 20
Quality: 0
Sockets: S
Rune: Lesser Resolve Rune
LevelReq: 0
Implicits: 2
{enchant}{rune}+6 to Intelligence
Grants Skill: Level 6 Skeletal Warrior Minion
{prefix}{fractured}35% increased Spirit
{prefix}46% increased Damage PLACEHOLDER
"""
cur=re.search(r'<Item id="'+wid+r'">(.*?)</Item>',X,re.S).group(1)
def piu(riga):  # scettro attuale + un affisso (prefisso libero, da Exalted Orb)
    i=cur.index('<ModRange'); i=cur.rindex('\n',0,i)
    return oggetto(X,wid,cur[:i]+'\n'+riga+cur[i:])
S={'attuale':X,
 'ex_livelli':piu('{prefix}+1 to Level of all Minion Skills'),
 'ex_spirito':piu('{prefix}17% increased Spirit\n{prefix}+22 to maximum Mana'),
 'ex_danno_fuoco':piu('{prefix}Allies in your Presence deal 7 to 12 added Attack Fire Damage'),
 'ex_danno_fulmine':piu('{prefix}Allies in your Presence deal 1 to 19 added Attack Lightning Damage'),
 'ex_danno_freddo':piu('{prefix}Allies in your Presence deal 5 to 10 added Attack Cold Damage'),
 'ex_danno_fisico':piu('{prefix}Allies in your Presence deal 3 to 6 added Attack Physical Damage'),
 'ex_mana':piu('{prefix}+30 to maximum Mana'),
 'senza_affissi':oggetto(X,wid,"""Rarity: NORMAL
Rattling Sceptre
Item Level: 20
Implicits: 1
Grants Skill: Level 6 Skeletal Warrior Minion
"""),
}
CLASPED="""Rarity: MAGIC
Count's Clasped Sceptre of the Masterful
Clasped Sceptre
Item Level: 53
LevelReq: 36
Implicits: 1
Grants Skill: Level 13 Heart of Ice
{prefix}46% increased Spirit
{suffix}30% reduced Attribute Requirements
"""
S['clasped']=spento(oggetto(X,wid,CLASPED),'Skeletal Warrior')
def nuovo(base,liv,spir,danno,livelli,suff,warrior=True):
    t=f"""Rarity: RARE
Nuovo Scettro
{base}
Item Level: 55
LevelReq: 45
Implicits: 1
Grants Skill: Level {liv} Skeletal Warrior Minion
{{prefix}}{spir}% increased Spirit
"""+(f"{{prefix}}Allies in your Presence deal {danno}% increased Damage\n" if danno else '')+(f"{{prefix}}+{livelli} to Level of all Minion Skills\n" if livelli else '')+''.join('{suffix}'+s+'\n' for s in suff)
    return oggetto(X,wid,t)
SUF=['Minions have 38% increased maximum Life','Allies in your Presence have +13% to all Elemental Resistances','Allies in your Presence have 15% increased Attack Speed']
S['nuovo_pieno']=nuovo('Devotional Sceptre',13,47,70,3,SUF)
S['nuovo_spirito_danno']=nuovo('Devotional Sceptre',13,47,70,0,[])
S['nuovo_spirito_livelli']=nuovo('Devotional Sceptre',13,47,0,3,[])
S['nuovo_solo_spirito']=nuovo('Devotional Sceptre',13,47,0,0,[])
S['nuovo_pieno_35']=nuovo('Devotional Sceptre',13,35,70,3,SUF)
# Flameblast al posto di Fireball: Fireball spento (Flameblast è già montato con Searing Flame II + Burgeon I)
S['fb_senza_fireball']=spento(X,'Fireball')
S['fireball_spento_fb_spento']=spento(spento(X,'Fireball'),'Flameblast')

def rm(x,skill,gem):
    if skill=='Spectre: Vaal Guard' and not getattr(rm,'_in',0):
        rm._in=1; y=rm(x,skill,gem); h=grp(y,skill).group(0); z=rm(y.replace(h,'@@',1),skill,gem).replace('@@',h,1); rm._in=0; return z
    m=grp(x,skill); t=re.sub(r'<Gem [^>]*nameSpec="'+re.escape(gem)+r'"[^>]*/>','',m.group(0),count=1); return x.replace(m.group(0),t,1)
def lvl(x,name,l):
    return re.sub(r'<Gem [^>]*/>',lambda m: re.sub(r'level="\d+"',f'level="{l}"',m.group(0)) if f'nameSpec="{name}"' in m.group(0) else m.group(0),x)
def attiva(x,old,new,l,supporti):
    m=grp(x,old); testa=re.match(r'<Skill [^>]*>',m.group(0)).group(0)
    return x.replace(m.group(0),testa+G(new,l)+''.join(G(q) for q in supporti)+'</Skill>',1)
def runa(x,slot,vecchia,riga_v,nuova,riga_n):
    iid=re.search(r'<Slot itemId="(\d+)"[^>]*name="'+slot+'"',x).group(1)
    m=re.search(r'<Item id="'+iid+r'">.*?</Item>',x,re.S); t=m.group(0)
    assert f'Rune: {vecchia}\n' in t and riga_v in t,(slot,vecchia)
    return x.replace(t,t.replace(f'Rune: {vecchia}\n',f'Rune: {nuova}\n',1).replace(riga_v,riga_n,1),1)
HO='Summon Infernal Hound'; PH='Spectre: Plague Harvester'; MI='Spectre: Adorned Miscreation'; VG='Spectre: Vaal Guard'
S.update({
 'spark_senza_muro':re.sub(r'<Input [^>]*name="flameWall(AddedDamage|Infused)"[^>]*/>','',X),
 'ew_tolta':rm(X,'Demon Magus','Elemental Weakness'),
 'misc_muster':sw(X,MI,'Elemental Armament II','Muster'),
 'misc_army':sw(X,MI,'Brutality II','Elemental Army'),
 'vg_ff_army':sw(X,VG,'Feeding Frenzy II','Elemental Army'),
 'vg_ff2_ff1':sw(X,VG,'Feeding Frenzy II','Feeding Frenzy I'),
 'vg_senza_ms2':rm(X,VG,'Multishot II'),
 'hound_ms2_al_posto_ma':sw(X,HO,'Magnified Area I','Meat Shield II'),
 'hound_senza_hulk':sw(X,HO,'Hulking Minions','Meat Shield II'),
 'rs_senza_fe':sw(X,'Raging Spirits','Fire Exposure','Elemental Armament II'),
 'inc_burg2_burg1':sw(X,'Incinerate','Burgeon II','Burgeon I'),
 'fs_fireball':attiva(X,'Fireball','Firestorm',11,['Considered Casting','Concentrated Area','Controlled Destruction']),
 'runa_corazza_body_g':runa(X,'Body Armour','Lesser Iron Rune','{enchant}{rune}14% increased Armour, Evasion and Energy Shield','Greater Body Rune','{enchant}{rune}+75 to maximum Life'),
 'runa_corazza_glacial_g':runa(X,'Body Armour','Glacial Rune','{enchant}{rune}+14% to Cold Resistance','Greater Glacial Rune','{enchant}{rune}+18% to Cold Resistance'),
 'runa_stivali_body':runa(X,'Boots','Desert Rune','{enchant}{rune}+14% to Fire Resistance','Body Rune','{enchant}{rune}+60 to maximum Life'),
 'runa_guanti_body':runa(X,'Gloves','Lesser Storm Rune','{enchant}{rune}+10% to Lightning Resistance','Body Rune','{enchant}{rune}+60 to maximum Life'),
 'runa_elmo_robust_g':runa(X,'Helmet','Robust Rune','{enchant}{rune}+9 to Strength','Greater Robust Rune','{enchant}{rune}+12 to Strength'),
})
for L in (13,14):
    for n,k in [('Fireball','fireball'),('Spark','spark'),('Flame Wall','wall'),('Raging Spirits','rs'),(MI,'misc'),(VG,'vg'),(HO,'hound'),(PH,'spectre'),('Incinerate','inc'),('Flameblast','flameblast')]:
        S[f'{k}{L}']=lvl(X,n,L)
for k,v in S.items():
    if 'PLACEHOLDER' in v: continue
    open(f'{OUT}/{k}.xml','w').write(v)
print(' '.join(S))
