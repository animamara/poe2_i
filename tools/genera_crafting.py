"""Genera data/crafting.json (pagina Crafting) e scarica le immagini delle basi in app/img/pezzi/.

Uso: pip install lupa; python3 tools/genera_crafting.py [cartella dati PoB2]
Da rilanciare a ogni export: nomi e livelli dei pezzi vengono da data/stato.json.
Basi, valori degli affissi, essenze e rune vengono dai file src/Data di Path of Building PoE2.
I passi vengono dalle due guide in FONTI (validate da Giuseppe il 24/12/2026).
Indispensabili (campo `ind`, richiesta di Giuseppe del 25/12): quali affissi servono per andare avanti viene dalle
pagine per pezzo di RankedBoost; il valore minimo e' una scelta nostra, il secondo tier migliore disponibile al livello
oggetto (DA VERIFICARE). I numeri T sono quelli mostrati dal gioco (T1 = migliore), controllati su uno screenshot.
VERDETTI va riletto a mano quando Eliha cambia fascia o pezzi.
PoB2 non contiene i pesi reali degli affissi (tutti 1): non calcolare probabilita'.
"""
import json,os,re,subprocess,sys
from lupa import LuaRuntime, lua_type
R=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
P=(sys.argv[1] if len(sys.argv)>1 else '/tmp/pob').rstrip('/')+'/'
URL='https://raw.githubusercontent.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/dev/src/Data/'
FONTI=['rankedboost-crafting-1.0','outputlag-crafting-1.0']
BASI_LUA='sceptre focus helmet body gloves boots amulet ring belt'.split()

def scarica(url,dest):
    subprocess.run(['curl','-sf','-m','120','-A','Mozilla/5.0','-o',dest,url],check=True)
os.makedirs(P,exist_ok=True)
for f in ['ModItem.lua','Essence.lua','ModRunes.lua']+[f'Bases/{b}.lua' for b in BASI_LUA]:
    if not os.path.exists(P+os.path.basename(f)): scarica(URL+f,P+os.path.basename(f))

lua=LuaRuntime()
def py(o):
    if lua_type(o)!='table': return o
    k=list(o.keys())
    if k and all(isinstance(i,int) for i in k): return [py(o[i]) for i in sorted(k)]
    return {str(i):py(o[i]) for i in k}
def testo(f): return open(P+f,encoding='utf-8').read()
def dati(f): return py(lua.execute(testo(f)))
carica=lua.eval('function(s) local t={} local f,e=load(s) if not f then error(e) end f()(t) return t end')
B={b:py(carica(testo(b+'.lua'))) for b in BASI_LUA}
M,E,RUNE=dati('ModItem.lua'),dati('Essence.lua'),dati('ModRunes.lua')
TG={'scettro':['sceptre'],'focus':['focus','int_armour','armour'],'elmo':['helmet','int_armour','armour'],'corazza':['body_armour','int_armour','armour'],'guanti':['gloves','int_armour','armour'],'stivali':['boots','int_armour','armour'],'amuleto':['amulet'],'anelli':['ring'],'cintura':['belt']}
ES={'elmo':'Helmet','corazza':'Body Armour','guanti':'Gloves','stivali':'Boots','amuleto':'Amulet','anelli':'Ring','cintura':'Belt','scettro':'Sceptre','focus':'Focus'}
G={'vita':'IncreasedLife','fuoco':'FireResistance','spirito':'BaseSpirit','vel':'MovementVelocity','spiritopct':'LocalIncreasedSpiritPercent','alleati':'AlliesInPresenceAllDamage','servw':'GlobalIncreaseMinionSpellSkillGemLevelWeapon','serv':'GlobalIncreaseMinionSpellSkillGemLevel','inc':'GlobalIncreaseSpellSkillGemLevel','dinc':'FocusMoreSpellDamage','es':'LocalEnergyShield','mana':'ManaRegeneration','forza':'Strength','vitaserv':'MinionLife','tutte':'AllResistances'}
def best(slot,g,il):
    r=None
    for k,x in M.items():
        if x.get('group')!=G[g] or x['level']>il or 'Essence' in k: continue
        w=next((b for a,b in zip(x['weightKey'],x['weightVal']) if a in TG[slot]+['default']),0)
        if w and (r is None or x['level']>r['level']): r=x
    if not r: raise SystemExit(f'manca {slot} {g} {il}')
    m=re.search(r'\((\d+)-(\d+)\)|(\d+)',r['1']); return (f'{m[1]}-{m[2]}' if m[1] else m[3])
def ess(name,slot):
    x=next(v for v in E.values() if v['name']==name); m=M[x['mods'][ES[slot]]]
    t=re.search(r'\((\d+)-(\d+)\)',m['1']); return f'{t[1]}-{t[2]}'
def base(slot,name):
    f={'scettro':'sceptre','corazza':'body','elmo':'helmet','guanti':'gloves','stivali':'boots','amuleto':'amulet','anelli':'ring','cintura':'belt'}.get(slot,slot)
    x=next(v for v in B[f].values() if v['name']==name and not v.get('hidden')); q=x['req'] if isinstance(x['req'],dict) else {}
    a=x.get('armour') or {}; a=a if isinstance(a,dict) else {}
    d=[]
    if a.get('Armour'): d.append(f"armatura {a['Armour']}")
    if a.get('EnergyShield'): d.append(f"ES {a['EnergyShield']}")
    rq=[[n,q[k]] for k,n in(('str','For'),('int','Int'),('dex','Des')) if k in q]
    return dict(n=name,liv=q.get('level',0),d=', '.join(d),rq=rq,imp=(x.get('implicit') or '').replace('Has (1-3) Charm Slot','').strip())
def livelli(slot,g):
    r=[]
    for k,x in M.items():
        if x.get('group')!=G[g] or 'Essence' in k: continue
        w=next((b for a,b in zip(x['weightKey'],x['weightVal']) if a in TG[slot]+['default']),0)
        m=re.search(r'\((\d+)-(\d+)\)|(\d+)',x['1'])
        if w: r.append((x['level'],int(m[1] or m[3])))
    return sorted(r)
def minimo(slot,g,il,almeno=0,top=False):
    '''(valore minimo, tier in gioco) accettabile a quel livello oggetto'''
    t=livelli(slot,g); u=[i for i,(l,v) in enumerate(t) if l<=il]
    i=u[-1] if top or len(u)<2 else u[-2]
    while t[i][1]<almeno and i<u[-1]: i+=1
    return t[i][1],len(t)-i
NOMI={'vita':'vita +{}','fuoco':'una resistenza che ti manca +{}%','es':'Energy Shield +{}','spirito':'Spirito +{}','vel':'velocità di movimento {}%','spiritopct':'Spirito +{}%','alleati':'danno alleati +{}%','servw':'+{} livelli servitori','serv':'+{} livelli servitori','inc':'+{} livelli incantesimi','dinc':'danno incantesimi +{}% (more)','forza':'Forza +{}'}
STESSA="Una di queste basi. Una più vecchia ha meno difese, e nessun orb le cambia."
PREF="Meglio una di queste basi, ma qui conta di più il livello oggetto."
# affissi: [chiave, minimo assoluto, solo il tier migliore]
IND={'scettro':("È l'unica base che ti dà gli Skeletal Warrior.",[['spiritopct',34,0],['servw',0,1],['alleati',0,0]],"Mana, critico o velocità degli alleati, Intelligenza.","Per indossarlo servono 134 Spirito in totale, come il tuo."),
 'focus':("Una più vecchia ha meno Energy Shield, e nessun orb lo cambia.",[['dinc',13,0],['inc',0,1]],"Energy Shield, mana, velocità di lancio o critico da soli.",None),
 'elmo':(STESSA,[['serv',0,1]],"Vita, Energy Shield o resistenze senza i livelli servitori.",None),
 'corazza':(STESSA,[['spirito',34,0]],"Vita, Energy Shield o resistenze senza Spirito.","Per indossarla serve almeno lo Spirito della tua (33)."),
 'guanti':(STESSA,[['vita',0,0],['fuoco',0,0],['es',0,0]],"Danni agli attacchi, precisione, furto di vita o mana, Destrezza.",None),
 'stivali':(STESSA,[['vel',0,1]],"Qualsiasi altra cosa senza la velocità.",None),
 'amuleto':(PREF,[['serv',0,1],['inc',0,1],['spirito',0,0]],"Mana, precisione, rarità, livelli di altre abilità.",None),
 'anelli':(PREF,[['fuoco',0,0],['vita',0,0]],"Danni agli attacchi, precisione, evasione, rarità.",None),
 'cintura':(PREF,[['vita',0,0],['fuoco',0,0]],"Cariche o recupero delle fiasche, spine, Stun Threshold.","Per indossarla serve almeno +12 Forza, come la tua, o ritrovala altrove.")}
def indispensabili(s,il):
    base,aff,no,veste=IND[s]; il=41 if s=='amuleto' and il==46 else il
    r=[]
    for g,m,top in aff:
        v,t=minimo(s,g,il,m,top); r.append([NOMI[g].format(v).replace('+1 livelli','+1 livello'),t])
    return {'base':base,'il':il,'aff':r,'no':no,**({'veste':veste} if veste else {})}
IL=[33,46,60,65]
def tier(i): return ['Lesser ','','Greater ','Greater '][i]
def es_(kind,i,slot):
    n=tier(i)+'Essence of '+kind; return n,ess(n,slot)
out={}
bases={'scettro':[['Rattling Sceptre']]*4,
'focus':[['Voodoo Focus'],['Runed Focus'],['Cultist Focus'],['Druidic Focus']],
'elmo':[None,['Mailed Crown','Vermeil Circlet'],['Inquisitor Crown','Twilight Tiara'],['Druidic Crown','Skycrown Tiara']],
'corazza':[['Votive Raiment','Ironclad Vestments'],['Cleric Vestments','Elementalist Robe'],['Plated Vestments',"Adherent's Raiment"],['Wolfskin Mantle','Vile Robe']],
'guanti':[['Intricate Gloves','Goldcast Cuffs'],['Ominous Gloves','Braided Cuffs'],['Ornate Cuffs','Gold Gloves'],['Bound Cuffs','Grim Gloves']],
'stivali':[['Feathered Sandals','Pelt Leggings'],['Laced Sandals','Weaver Leggings'],['Shamanistic Leggings','Dunerunner Sandals'],['Faithful Leggings','Bound Sandals']],
'amuleto':[None]+[['Solar Amulet','Bloodstone Amulet']]*3,
'anelli':[None]+[['Prismatic Ring','Ruby Ring']]*3,
'cintura':[['Plate Belt','Ornate Belt'],['Double Belt','Plate Belt'],['Double Belt','Plate Belt'],['Double Belt','Plate Belt']]}
for s,bs in bases.items():
    out[s]=[]
    for i,b in enumerate(bs):
        il=IL[i]
        if not b: out[s].append(None); continue
        v=lambda g:best(s,g,il)
        r={'il':il,'basi':[base(s,x) for x in b]}
        L=es_('the Body',i,s) if s not in('scettro','focus') and not(s=='anelli' and i>=2) else None
        F=es_('Insulation',i,s) if s!='scettro' else None
        res=f"resistenze fino a +{v('fuoco')}%" if s!='scettro' else ''
        if s=='scettro':
            r['m']=[f"+{v('servw')} livelli servitori",f"oppure Spirito +{v('spiritopct')}%",f"oppure danno alleati +{v('alleati')}%"]; r['ma']='Nessuno dei tre: nuova base.'
            r['r']=['Regal Orb',f"Spirito, livelli servitori o danno alleati +{v('alleati')}%"]; r['ra']='Se non esce nessuno dei tre, non spendere gli Exalted.'
            r['alt']=[tier(i)+'Essence of Command',f"danno alleati +{ess((tier(i)+'Essence of Command'),s)}% garantito, al posto del Regal"]
            r['x']=f"Spirito +{v('spiritopct')}%, vita servitori +{v('vitaserv')}%"
            r['w']='Il tuo dà 134 Spirito. Con meno, uno dei servitori si spegne: non cambiarlo solo per i livelli.'
        elif s=='focus':
            r['m']=[f"danno incantesimi +{v('dinc')}% (more)",f"oppure +{v('inc')} livello incantesimi"]; r['ma']='Nessuno dei due: nuova base. RankedBoost concede ancora un Regal Orb: provalo solo se ne hai in più.'
            r['r']=['Regal Orb','il secondo dei due, se manca']; r['ra']='Senza danno né livelli, non spendere gli Exalted.'
            r['alt']=[F[0],f"fuoco +{F[1]}% garantito, al posto del Regal"]; r['x']=f"{res}, rigenerazione mana +{v('mana')}%"
        else:
            r['r']=[L[0] if L else F[0],f"vita +{L[1]} garantita" if L else f"fuoco +{F[1]}% garantito"]
            r['ra']='Se la vita è già uscita, usa un\'essenza di resistenza.' if L else 'Se il fuoco è già uscito, usa Thawing (freddo) o Grounding (fulmine).'
            r['alt']=[F[0],f"fuoco +{F[1]}% garantito, se ti serve più della vita"] if L else ['Regal Orb','affisso a caso, se hai finito le essenze']
            r['x']=res+'; vita e resistenze chiudono il pezzo'
            r['ma']='Senza uno degli affissi indispensabili: nuova base.'
            if i==0 and s!='anelli':
                r['r']=['Lesser Essence of Thawing o Insulation',f"freddo o fuoco +{F[1]}% garantito"]; r['ra']='Scegli la resistenza più bassa che il pezzo non ha già.'
                r['alt']=[L[0],f"vita +{L[1]}: a questi livelli rende meno di un affisso normale (fino a +{v('vita')})"]
            if s=='elmo': r['m']=[f"+{v('serv')} livelli servitori"]; r['ma']='Senza livelli servitori: nuova base, oppure usalo solo come pezzo da resistenze.'; r['x']=res
            if s=='corazza': r['m']=[f"Spirito +{v('spirito')}",f"poi {res}"]; r['ma']='Senza Spirito: nuova base.'; r['x']=f"{res}, ES +{v('es')}"; r['w']='La tua corazza dà 33 Spirito: una nuova senza Spirito te li toglie.'
            if s=='guanti': r['m']=[f"vita +{v('vita')}",f"oppure ES +{v('es')}",f"oppure {res}"]; r['x']=res; 
            if s=='stivali': r['m']=[f"velocità di movimento {v('vel')}%"]; r['ma']='Senza velocità: nuova base, e tieni l\'essenza.'; r['x']=res
            if s=='amuleto': r['m']=[f"+{v('serv')} livelli servitori",f"oppure Spirito +{v('spirito')}",f"oppure +{v('inc')} livelli incantesimi"]; r['x']=f"{res}, tutte +{v('tutte')}%"
            if s=='anelli': r['m']=[f"vita +{v('vita')}",f"oppure {res}"]; r['r']=[F[0],f"fuoco +{F[1]}% garantito"]; r['ra']='Se il fuoco è già uscito, usa Thawing (freddo) o Grounding (fulmine).'; r['alt']=[L[0],f"vita +{L[1]} garantita"] if L else ['Regal Orb','affisso a caso, se hai finito le essenze']; r['x']=f"{res}, Forza +{v('forza')}"; r['w']='Anello 1: la Destrezza (+16) regge un supporto. Se lo cambi, ritrovala altrove.'
            if s=='cintura': r['m']=[f"vita +{v('vita')}",f"oppure Forza +{v('forza')}",f"oppure {res}"]; r['x']=res; r['w']='La tua dà +12 Forza e ne usi quasi tutta per i supporti.'
        r['ind']=indispensabili(s,il)
        out[s].append(r)

stato=json.load(open(R+'/data/stato.json')); EQ=stato['equipaggiamento']; RES=stato['difese_effettive']
SLOT={'guanti':('Guanti',['Gloves']),'focus':('Focus',['Weapon 2']),'stivali':('Stivali',['Boots']),'corazza':('Corazza',['Body Armour']),'cintura':('Cintura',['Belt']),'scettro':('Scettro',['Weapon 1']),'anelli':('Anelli',['Ring 1','Ring 2']),'elmo':('Elmo',['Helmet']),'amuleto':('Amuleto',['Amulet'])}
def liv(k): return next((int(r.split(':')[1]) for r in EQ[k] if r.startswith('Item Level')),None)
# [classe, etichetta, motivo] per la fascia attuale: 0 = 33-40
# [classe, etichetta, motivo] per la fascia attuale: 1 = 41-54 (export liv. 42, 26/12)
VERDETTI={
 "fascia": 1, "guanti": ["tieni", "Tieni", "Oggetto di livello {l}: fuoco e freddo +20, Energy Shield e vita, un suffisso libero. Il fulmine è al limite anche senza la runa Lesser Storm: una Body Rune al suo posto dà +60 vita (PoB2)."],
 "focus": ["occhio", "Exalted se avanzano", "Oggetto di livello {l}: ha un suffisso libero. Resistenze già al limite: cerca vita o Energy Shield."],
 "stivali": ["tieni", "Tieni", "Oggetto di livello {l}: velocità 20%, fuoco e fulmine. Il fuoco è a 102 prima del limite: una Body Rune al posto della Desert dà +60 vita (PoB2). Dal 46 la velocità sale a 25%."],
 "corazza": ["tieni", "Tieni", "Spirito +40, fuoco e fulmine, un prefisso libero. Tieni la Glacial: senza, il freddo scende da 78 a 64."],
 "cintura": ["tieni", "Tieni", "Freddo +15 e Forza +12: con la Wide Belt (2 charm) perderesti vita, freddo e Forza (PoB2)."],
 "scettro": ["occhio", "Tieni, un Exalted", "35% Spirito (fratturato) e 46% danno agli alleati, oggetto di livello {l}: un prefisso libero. Un Exalted può dare danno fuoco agli alleati (squadra 3.994 → 4.933) o +1 servitori (4.662). Poi cerca uno scettro nuovo di livello oggetto 46-55 con almeno 30% Spirito. Il Clasped non serve più: 3.190."],
 "anelli": ["tieni", "Tieni", "Topaz (fulmine, Destrezza) e Gale Knot (fuoco, freddo, tutte le resistenze): resistenze tutte al limite. Ti manca un po' di Forza solo se un supporto la chiede."],
 "elmo": ["tieni", "Tieni", "+2 ai servitori (fratturato). Robust Rune +9 Forza. Ha 2 prefissi liberi: un Exalted Orb può aggiungere vita o Energy Shield."],
 "amuleto": ["tieni", "Tieni", "Havoc Rosary (Solar Amulet, oggetto di livello {l}): +14 Spirito, danno incantesimi e Int. Un prefisso libero: Exalted per vita o Energy Shield."]}
NIENTE={'anelli':'In questa fascia non serve una base nuova: usa le due essenze qui sopra. Poi un Exalted Orb su ciascuno per cercare vita o freddo, se te ne avanzano.'}
BASE_ORA={'elmo':'Visored Helm','amuleto':'Solar Amulet','anelli':'Topaz Ring'}
def chiave(n): return re.sub(r'[^a-z]+','_',n.lower())
def runa(n): return int(re.search(r'\+(\d+)',RUNE[n]['armour']['1'] if isinstance(RUNE[n]['armour'],dict) else RUNE[n]['armour'][0])[1])
f1=ess('Lesser Essence of Insulation','anelli').split('-')
subito=[]
for k,n,tiene in (('Ring 1','Topaz Ring','fulmine e Destrezza'),('Ring 2','Sapphire Ring','freddo e Forza')):
    if EQ[k][0].endswith('MAGIC') and not any('to Fire Resistance' in r for r in EQ[k]):
        subito.append({'id':k,'t':f'Lesser Essence of Insulation sul {n}','d':f'Diventa raro e tiene {tiene}.','res':'fuoco','da':int(f1[0]),'a':int(f1[1])})
for k,dove in (('Helmet',"nell'elmo"),('Body Armour','nella corazza'),('Boots','negli stivali')):
    for r in EQ[k]:
        if r in('Rune: Lesser Glacial Rune','Rune: Glacial Rune'):
            ora,poi=runa(r[6:]),runa('Greater Glacial Rune')
            subito.insert(0,{'id':'runa-gl-'+k,'t':f'Greater Glacial Rune {dove}','d':f'Al posto della {r[6:]}: da +{ora}% a +{poi}% al freddo (PoB2, Atto 4).','res':'freddo','da':poi-ora,'a':poi-ora})
        if r in('Rune: Lesser Desert Rune','Rune: Desert Rune'):
            ora,poi=runa(r[6:]),runa('Greater Desert Rune')
            subito.append({'id':'runa-'+k,'t':f'Greater Desert Rune {dove}','d':f'Al posto della {r[6:]}: da +{ora}% a +{poi}%. Richiede il livello 30.','res':'fuoco','da':poi-ora,'a':poi-ora})
subito=[]  # 01/01 liv. 52: resistenze tutte al 75% in PoB2, nessun intervento sulle resistenze serve adesso
pezzi=[]
for k,(nome,ks) in SLOT.items():
    v=VERDETTI[k]; l=[liv(x) for x in ks]; magici=len(ks)>1
    pezzi.append({'k':k,'nome':nome,'ora':'Topaz magico e Gale Knot raro' if magici else EQ[ks[0]][1],'liv':l,'verdetto':[v[0],v[1],v[2].format(l=l[0])],'img0':chiave(BASE_ORA.get(k) or out[k][0]['basi'][0]['n']),'niente':NIENTE.get(k,'In questa fascia non spendere orb qui. Dalla fascia 41-54 trovi i passi per rifarlo con il +2.'),'percorsi':out[k]})
nomi={b['n'] for p in pezzi for r in p['percorsi'] if r for b in r['basi']}|set(BASE_ORA.values())
os.makedirs(R+'/app/img/pezzi',exist_ok=True)
mancano=[n for n in sorted(nomi) if not os.path.exists(f'{R}/app/img/pezzi/{chiave(n)}.webp')]
if mancano:
    scarica('https://repoe-fork.github.io/poe2/base_items.json',P+'base_items.json')
    art={}
    for v in json.load(open(P+'base_items.json')).values():
        if v.get('name') in mancano and v.get('visual_identity'): art.setdefault(v['name'],v['visual_identity']['dds_file'])
    for n in mancano: scarica('https://cdn.poe2db.tw/image/'+art[n].replace('.dds','.webp'),f'{R}/app/img/pezzi/{chiave(n)}.webp')
json.dump({'schema':'crafting/v1','aggiornato':'2027-01-01','fonti':FONTI,
 'fasce':[{'nome':n,'da':d,'nota':t} for n,d,t in (
  ('33-40',33,'Novità sugli oggetti dal livello 33: velocità 20%, vita fino a +79.'),
  ('41-54',41,'Dal livello oggetto 41: +2 ai servitori su elmo e amuleto. Dal 46: velocità 25%.'),
  ('55-64',55,'Dal livello oggetto 55: +3 ai servitori sullo scettro. Dal 60: resistenze fino a +35%.'),
  ('65+',65,'Dal livello oggetto 65: velocità 30%. Da qui hanno senso gli orb Greater.'))],
 'fascia_verdetti':VERDETTI['fascia'],'subito':subito,'pezzi':pezzi,
 'img':{chiave(n):f'img/pezzi/{chiave(n)}.webp' for n in sorted(nomi)}},open(R+'/data/crafting.json','w'),ensure_ascii=False,indent=1)
print(len(pezzi),'pezzi,',len(nomi),'immagini,',len(subito),'interventi subito')
