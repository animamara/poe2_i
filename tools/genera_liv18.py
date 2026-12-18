"""Aggiorna data/*.json al liv. 18 (18/12: export PoB2 fermo al liv. 17 + screenshot in gioco liv. 18).
Uso: genera_liv18.py tools/pob2_headless/upgrade_liv18.tsv stato_export.json"""
import json,os,sys
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[1]) if l.split('\t',1)[1].strip()}
NEW=json.load(open(sys.argv[2]))
MIN={'Skeletal Warrior','Skeletal Arsonist','Raging Spirits'}
def vals(r):
    v={}
    for g in r['gruppi']:
        n=g['nome']; x=g['minion_dps'] if n in MIN else (g['dps'] or g['dot'])
        v['dps:'+n]=None if x is None else round(x,2)
    for k in ('vita','es','res_fuoco','res_freddo','res_fulmine','res_caos','spirito_libero'): v[k]=round(r[k],2)
    return v
A=vals(R['attuale']); d=lambda k,n: vals(R[k])['dps:'+n]
FB_HIT=[g['dps']-g['dot'] for g in R['attuale']['gruppi'] if g['nome']=='Fireball'][0]
fmt=lambda v: f"{v:.1f}".replace('.',',')
M='maxroll-minion-army-leveling'; OL='outputlag-best-minion-1.0'; AA='mobalytics-aaron-levelling'
GIOCO={'dps:Unearth':44.0,'dps:Spark':39.3,'dps:Flame Wall':35.6,'dps:Fireball':75.5}
ORIG=("Ricalcolo PoB2 0.26 (albero 1.0) sul tuo export del 18/12, nemico senza resistenze, penalità Atto 1, "
      "ricompense Freythorn (+30 Spirito) e Ogham Manor (+20 vita) attivate. L'export è fermo al liv. 17 con gemme e amuleto vecchi: "
      "livello 18 e livelli gemme presi dalla schermata di gioco (Unearth 6, Arsonist 6, Fireball 5, Flame Wall 5, Raging Spirits 5, Warrior 5), "
      "Prolonged Duration I aggiunto a Raging Spirits. I 2 nuovi supporti di Unearth non sono nell'export. Ogni opzione è calcolata da sola rispetto al build attuale.")
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R[id])}
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':5,'Spark':5,'Skeletal Arsonist':6,'Unearth':6,'Flame Wall':5,'Raging Spirits':5}
def gem(L):
    out=[]
    for n,k,f in [('Fireball','fireball',[]),('Spark','spark',[]),('Raging Spirits','rs',[M,OL]),('Skeletal Arsonist','arsonist',[AA,M]),('Unearth','unearth',[]),('Flame Wall','wall',[])]:
        if OGGI[n]>=L: continue
        out.append(o(f'{k}{L}','gemma',f'{n} a liv. {L}',f'Alza {n} a liv. {L} (oggi {OGGI[n]})',f,
          'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi' if k=='rs' else ('Il costo in Spirito cambia con il livello (PoB2): verifica in gioco' if k=='arsonist' else None), pre=(k=='rs')))
    return out
MS_NOTA=("PoB2 calcola UNA bomba che colpisce. Multishot: +2 bombe, 35% meno danno e 20% meno velocità. "
 f"Per 2 Arsonist su un bersaglio solo: senza Multishot 2×{fmt(d('ars_senza_multishot','Skeletal Arsonist'))} = {fmt(2*d('ars_senza_multishot','Skeletal Arsonist'))}; con Multishot 2×{fmt(A['dps:Skeletal Arsonist'])} = {fmt(2*A['dps:Skeletal Arsonist'])} se colpisce 1 bomba, {fmt(4*A['dps:Skeletal Arsonist'])} se 2, {fmt(6*A['dps:Skeletal Arsonist'])} se tutte 3. "
 "Conviene toglierlo solo se di solito colpisce al boss 1-2 bombe su 3. Sui gruppi Multishot copre più area (3 esplosioni): lì può convenire tenerlo. DA VERIFICARE in gioco.")
CA_NOTA="Concentrated Area dimezza l'area: con il muro più corto Raging Spirits può evocare meno spiriti (1 ogni 1,5 m di raggio, max 2 per lancio). DA VERIFICARE in gioco."
fasce=[
 {'id':'f18','livelli':'18-21','gemme_max':6,'titolo':'Livelli 18-21 (adesso)','sottotitolo':"Le gemme possono salire fino a liv. 6. Hai 1 punto passivo da spendere.",'opzioni':
   [o('p-potd','passivo','Passivo Power of the Dead','1 punto: servitori +20% danno e +4% velocità'),
   o('p-smd','passivo','Passivo Spell and Minion Damage','1 punto: +8% danno incantesimi e servitori'),
   o('p-es2','passivo','Passivo Energy Shield','1 punto: +15% Energy Shield massimo')]+gem(6)+[
   o('ars_senza_multishot','supporto','Arsonist senza Multishot (contro i boss)','Togli Multishot I: 1 bomba per lancio invece di 3, ma ognuna fa più del doppio',[],MS_NOTA),
   o('fw_ignite_ca','supporto','Flame Wall: Concentrated Area al posto di Prolonged Duration','Tieni Ignite I, togli Prolonged Duration I (libera 1 Forza), metti Concentrated Area (1 Intelligenza)',[],CA_NOTA),
   o('mp_fireball','supporto','Minion Pact su Fireball invece che su Spark','Sposta Minion Pact I da Spark a Fireball',[],"Stessa percentuale (+30%), ma Fireball fa più danno per colpo. Spark lo lanci più spesso: consuma più vita ai servitori.")]},
 {'id':'f22','livelli':'22-25','gemme_max':7,'titolo':'Livelli 22-25','sottotitolo':'Le gemme possono salire fino a liv. 7 (richiede liv. 22)','opzioni':gem(7)},
 {'id':'f26','livelli':'26-29','gemme_max':8,'titolo':'Livelli 26-29','sottotitolo':'Le gemme possono salire fino a liv. 8 (richiede liv. 26)','opzioni':gem(8)}]
up=json.load(open(D+'upgrade.json'))
up.update({'schema':'upgrade/v2','aggiornato':'2026-12-18','attuale':A,'origine':ORIG,'fasce':fasce,
 'gioco':dict(GIOCO,origine='screenshot pannello gemme 18/12 (liv. 18, Mausoleo del Pretore)',
   nota=f"DPS in gioco dal pannello gemme. Fireball: colpo PoB2 {fmt(FB_HIT)} contro 75,5 in gioco (il DPS PoB2 {fmt(A['dps:Fireball'])} include la bruciatura). Spark in gioco non conta Minion Pact: PoB2 senza {fmt(d('spark_senza_mp','Spark'))}, con {fmt(A['dps:Spark'])}. Unearth PoB2 {fmt(A['dps:Unearth'])} contro 44 (i 2 supporti nuovi di Unearth non sono nell'export). Flame Wall PoB2 {fmt(A['dps:Flame Wall'])} contro 35,6: PoB2 non allineato alla 1.0."),
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire. Il DPS dei servitori è per un singolo servitore."})
PSL=A['spirito_libero']; OFF=PSL-13.0
up['attuale']['spirito_libero']=13.0
for f in fasce:
    for x in f['opzioni']: x['dopo']['spirito_libero']=round(x['dopo']['spirito_libero']-OFF,2)
GDEF={'vita':393,'es':240,'res_fuoco':55,'res_freddo':46,'res_fulmine':35,'res_caos':0}
OD={k:v-A[k] for k,v in GDEF.items()}
PB={k:A[k] for k in GDEF}
for k,v in OD.items():
    up['attuale'][k]=GDEF[k]
    for f in fasce:
        for x in f['opzioni']: x['dopo'][k]=round(x['dopo'][k]+v,2)
up['origine']+=" Vita e resistenze allineate alla schermata di gioco (amuleto nuovo non nell'export: PoB2 vita "+f"{PB['vita']:.0f}"+", res freddo/fulmine "+f"{PB['res_freddo']:.0f}/{PB['res_fulmine']:.0f}"+"); le opzioni aggiungono la differenza calcolata da PoB2."
up['origine']+=f" Spirito libero corretto sul valore di gioco (PoB2 {PSL:.0f}, gioco 13: PoB2 non conta i Warrior dello scettro)."
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

MP={'Spark':(d('spark_senza_mp','Spark'),A['dps:Spark']),'Fireball':(A['dps:Fireball'],d('mp_fireball','Fireball')),
    'Unearth':(A['dps:Unearth'],d('mp_unearth','Unearth')),'Flame Wall':(A['dps:Flame Wall'],d('mp_wall','Flame Wall'))}
MI=51
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,prima,dopo,perche,costo,**kw):
    x={'gemma':gemma,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':prima,'dps_pob2_dopo':dopo,
       'chiave_gioco':'dps:'+gemma,'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
G.update({'schema':'gemme/v3','aggiornato':'2026-12-18','stima_gioco':False,
 'origine':"Ricalcolo PoB2 0.26 sull'export del 18/12 con livello 18 e livelli gemme della schermata di gioco, nemico senza resistenze.",
 'capacita':{'testo':"In gioco oggi: Forza 9/9 (piena), Destrezza 1/1, Intelligenza 4/8 (4 posti liberi). Un nuovo supporto di Forza richiede di toglierne un altro; quelli di Intelligenza entrano subito."},
 'avviso':None,
 'consigli':[
  c('Unearth','Carne da macello e danno fisico',['2 supporti nuovi (nomi da confermare)'],[],[],A['dps:Unearth'],A['dps:Unearth'],
    f"In gioco ha 2 supporti nuovi (uno di Intelligenza e uno di Forza) che l'export PoB2 non contiene: dimmi i nomi e li ricalcolo. In gioco fa 44 DPS (liv. 6), PoB2 senza supporti {fmt(A['dps:Unearth'])}.",
    "un supporto di Intelligenza e uno di Forza",
    prossimo_passo=f"Unearth liv. 7 (da liv. 22): {fmt(A['dps:Unearth'])} → {fmt(d('unearth7','Unearth'))} DPS PoB2.",
    nota="Nomi dei supporti DA VERIFICARE: le icone non bastano a riconoscerli."),
  c('Spark','Attacco di tutti i giorni',['Rapid Casting I','Minion Pact I'],[],[],A['dps:Spark'],A['dps:Spark'],
    f"A posto. Minion Pact gli dà +30% ({fmt(MP['Spark'][0])} → {fmt(MP['Spark'][1])} in PoB2): il pannello in gioco mostra 39,3 perché NON conta Minion Pact (vale solo con un servitore vicino). Su Fireball darebbe {fmt(MP['Fireball'][0])} → {fmt(MP['Fireball'][1])}.",
    "8 mana a lancio + vita di un servitore",prossimo_passo=f"Spark liv. 6 (adesso): {fmt(A['dps:Spark'])} → {fmt(d('spark6','Spark'))} DPS PoB2."),
  c('Fireball','Boss e situazioni difficili',['Controlled Destruction','Fire Attunement'],[],[],A['dps:Fireball'],A['dps:Fireball'],
    f"A posto. Il DPS PoB2 include la bruciatura (Ignite): il colpo da solo è {fmt(FB_HIT)}, come il 75,5 in gioco.","14 mana a lancio",
    prossimo_passo=f"Fireball liv. 6 (adesso): {fmt(A['dps:Fireball'])} → {fmt(d('fireball6','Fireball'))} DPS PoB2."),
  c('Skeletal Arsonist','Danno (servitore, 2 evocati)',['Multishot I','Elemental Armament I'],[],[],A['dps:Skeletal Arsonist'],A['dps:Skeletal Arsonist'],
    f"Dipende da quante bombe colpiscono lo stesso nemico. Il DPS di PoB2 è per UNA bomba: con Multishot {fmt(A['dps:Skeletal Arsonist'])}, senza {fmt(d('ars_senza_multishot','Skeletal Arsonist'))}. Con Multishot ogni Arsonist lancia 3 bombe: supera il 'senza' solo se almeno 2-3 bombe su 3 colpiscono lo stesso bersaglio. Sui gruppi tienilo (più area), sui boss toglierlo può rendere di più. Elemental Armament dà +{fmt((A['dps:Skeletal Arsonist']/d('ars_senza_ea','Skeletal Arsonist')-1)*100)}%.",
    "2 evocati (Spirito per livello 6 da verificare in gioco)",nota=MS_NOTA,
    multishot={'testo':'2 Arsonist, bersaglio singolo (PoB2 × numero di bombe che colpiscono)','righe':[
      {'caso':'Senza Multishot (1 bomba)','dps':round(2*d('ars_senza_multishot','Skeletal Arsonist'),1)},
      {'caso':'Multishot, colpisce 1 bomba su 3','dps':round(2*A['dps:Skeletal Arsonist'],1)},
      {'caso':'Multishot, colpiscono 2 bombe','dps':round(4*A['dps:Skeletal Arsonist'],1)},
      {'caso':'Multishot, colpiscono 3 bombe','dps':round(6*A['dps:Skeletal Arsonist'],1)}]}),
  c('Raging Spirits','Danno (servitori a tempo)',['Elemental Armament I','Prolonged Duration I'],[],[],A['dps:Raging Spirits'],A['dps:Raging Spirits'],
    "A posto: Elemental Armament per il danno, Prolonged Duration (riconosciuto dall'icona, DA VERIFICARE) fa durare di più gli spiriti, il DPS per spirito non cambia. Minion Pact non si applica.",
    "30 Spirito",prossimo_passo=f"Raging Spirits liv. 6 (adesso): {fmt(A['dps:Raging Spirits'])} → {fmt(d('rs6','Raging Spirits'))} DPS per spirito.",
    nota="PoB2 non calcola quanti spiriti evochi: il DPS è per singolo spirito."),
  c('Flame Wall','Zona di fuoco, rinforza i proiettili, evoca spiriti',['Ignite I','Prolonged Duration I'],['Prolonged Duration I'],['Concentrated Area'],A['dps:Flame Wall'],d('fw_ignite_ca','Flame Wall'),
    "Concentrated Area al posto di Prolonged Duration: +20% al danno del muro in PoB2 e libera un posto di Forza.","invariato",
    nota=CA_NOTA+f" PoB2 dà per Flame Wall un DPS molto più basso del gioco ({fmt(A['dps:Flame Wall'])} contro 35,6): la percentuale è indicativa."),
  c('Skeletal Warrior','Tank (3 guerrieri, scettro Honour Crack)',['Meat Shield I','Rage I'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "A posto: fa da scudo. Rage I in PoB2 non cambia il DPS (dipende dalla Rabbia accumulata).","25 Spirito in gioco (PoB2 non lo conta)",difensivo=True)],
 'minion_pact':{'testo':'Dove rende Minion Pact (PoB2, stesso build, spostando solo il supporto)',
   'righe':[{'abilita':n,'senza':round(v[0],2),'con':round(v[1],2)} for n,v in MP.items()]},
 'minion_instability':{'testo':'Minion Instability: colpo di ogni esplosione (PoB2)','righe':[{'servitore':'Unearth','vita':180,'esplosione':MI}]},
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
PREV={'livello':S['personaggio'].get('livello'),'difese':S.get('difese_effettive'),'dps':S.get('dps_gioco')}
grp=NEW['gruppi_abilita']
LIV={'Skeletal Warrior':5,'Unearth':6,'Skeletal Arsonist':6,'Raging Spirits':5,'Fireball':5,'Flame Wall':5,'Spark':5}
for g in grp:
    for gm in g['gemme']:
        if gm['nome'] in LIV: gm['livello']=LIV[gm['nome']]
    nomi=[gm['nome'] for gm in g['gemme']]
    if 'Raging Spirits' in nomi and 'Prolonged Duration I' not in nomi:
        g['gemme'].append({'nome':'Prolonged Duration I','livello':1,'qualita':0,'attiva':True,'supporto':True,'origine':'schermata di gioco (icona), DA VERIFICARE'})
    if 'Unearth' in nomi:
        g['gemme']+= [{'nome':'Supporto di Intelligenza (nome da confermare)','livello':None,'qualita':None,'attiva':True,'supporto':True,'origine':'schermata di gioco, non nell export'},
                      {'nome':'Supporto di Forza (nome da confermare)','livello':None,'qualita':None,'attiva':True,'supporto':True,'origine':'schermata di gioco, non nell export'}]
S.update({'fonte':'C:\\progetti\\POE2_I\\code_12122026.txt (18/12 23:51, fermo al liv. 17) + screenshot 18/12','decodificato_il':NEW['decodificato_il'],'aggiornato':'2026-12-18',
 'gruppi_abilita':grp,'passivi':NEW['passivi'],'attributi':NEW['attributi'],'equipaggiamento':NEW['equipaggiamento'],
 'spirito':{'totale':162.0,'libero':13.0},'dps_abilita_principale':NEW['dps_abilita_principale'],'difese':NEW['difese']})
S['personaggio'].update({'livello':18})
S['punti_passivi_liberi']={'valore':1,'origine':'schermata di gioco 18/12 (indicatore +1 sulla scheda passivi)'}
S['posizione']={'atto':1,'zona':'Mausoleo del Pretore','origine':'screenshot 18/12'}
S['schermata_gioco']={'fonte':'screenshot schermata Personaggio e pannello gemme, 18/12/2026 (liv. 18, Mausoleo del Pretore)','priorita':'questi valori prevalgono su PoB2',
 'valori':{'vita':393,'scudo_energia':240,'mana':220,'spirito_max':162,'spirito_libero':13,'armatura':57,'riduzione_fisica_pct':15,'evasione':7,'prob_evasione_pct':1,'blocco_pct':0,
   'res_fuoco':55,'res_freddo':46,'res_fulmine':35,'res_caos':0,'res_max':75,'des':7,'int':42,'for':46,'regen_vita':6.5,'regen_mana':15.8,'velocita_movimento_pct':7,
   'soglia_alterazioni':245,'ricarica_es':30},
 'spirito_assegnato':{'nota':'162 totale, 13 libero (149 in uso). Il dettaglio per gemma non è nelle schermate del 18/12.'},
 'capacita_supporti':{'for':'9/9','des':'1/1','int':'4/8'},
 'gemme':{'Skeletal Warrior':5,'Unearth':6,'Spark':5,'Flame Wall':5,'Skeletal Arsonist':6,'Fireball':5,'Raging Spirits':5},
 'mancanti':['nomi dei 2 supporti nuovi di Unearth','amuleto nuovo (non nell export)']}
S['dps_gioco']=dict(GIOCO,origine='screenshot pannello gemme 18/12')
S['difese_effettive']={'vita':393,'scudo_energia':240,'mana':220,'armatura':57,'riduzione_fisica_pct':15,'res_fuoco':55,'res_freddo':46,'res_fulmine':35,'res_caos':0,'res_max':75,
 'origine':'screenshot in gioco 18/12'}
S['confronto_precedente']={'data_prima':'2026-12-14','prima':PREV,'dopo':{'livello':18,'difese':S['difese_effettive'],'dps':S['dps_gioco']}}
S['discrepanze_pob2']=[
 {'campo':'export','pob2':'liv. 17, gemme vecchie (Unearth 3, Arsonist 4, Warrior 4, Fireball 4, Flame Wall 4, Raging Spirits 4), amuleto Crimson Amulet','gioco':'liv. 18, Unearth 6, Arsonist 6, Fireball 5, Flame Wall 5, amuleto nuovo','nota':'L export non riflette il personaggio: nel ricalcolo usati livello e gemme del gioco; l amuleto nuovo manca'},
 {'campo':'vita','pob2':round(R['attuale']['vita']),'gioco':393,'nota':'Differenza dovuta all amuleto nuovo (non nell export); vale il gioco'},
 {'campo':'res_freddo / res_fulmine','pob2':'36 / 25','gioco':'46 / 35','nota':'Amuleto nuovo; vale il gioco'},
 {'campo':'riduzione_fisica_pct','pob2':round(R['attuale']['rid_fisica']),'gioco':15,'nota':'Vale il valore di gioco'},
 {'campo':'spirito_libero','pob2':round(R['attuale']['spirito_libero']),'gioco':13,'nota':'PoB2 non conta i Skeletal Warrior dello scettro'},
 {'campo':'dps:Flame Wall','pob2':round(A['dps:Flame Wall'],1),'gioco':35.6,'nota':'PoB2 non allineato alla 1.0'},
 {'campo':'dps:Unearth','pob2':round(A['dps:Unearth'],1),'gioco':44.0,'nota':'Nell export mancano i 2 supporti nuovi di Unearth'},
 {'campo':'dps:Spark','pob2':round(A['dps:Spark'],1),'gioco':39.3,'nota':f"Il gioco non conta Minion Pact; PoB2 senza Minion Pact = {fmt(d('spark_senza_mp','Spark'))}"},
 {'campo':'dps:Fireball','pob2':round(A['dps:Fireball'],1),'gioco':75.5,'nota':f"PoB2 include la bruciatura; colpo PoB2 {fmt(FB_HIT)}"}]
S['ricalcolo_pob2']={'data':'2026-12-18 export code_12122026.txt','config':'PoB2 0.26, Atto 1, nemico senza resistenze, ricompense Freythorn e Ogham Manor, liv. 18 e livelli gemme dal gioco, Raging Spirits + Prolonged Duration I',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},'nota':'Export pulito (7 gruppi) ma fermo al liv. 17.'}
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2026-12-18'
V['spirito'].update({'totale':162,'usato':149,'libero':13,'totale_origine':'schermata di gioco 18/12 (scettro Honour Crack + ricompensa Freythorn)',
 'nota':'In gioco 18/12: 162 totale, 13 libero (invariato dal 14/12: Raging Spirits 30 + Skeletal Arsonist 94 per 2 + Skeletal Warrior 25 per 3).'})
for m in V['servitori']:
    if m['id']=='raging-spirits': m.update({'livello':'in uso (liv. 5)','dps_pob2':A['dps:Raging Spirits'],
        'note':f"Con Elemental Armament I e Prolonged Duration I. Fino a 10 spiriti per 5 s, nascono dai tuoi incantesimi di fuoco. PoB2: {fmt(A['dps:Raging Spirits'])} DPS per singolo spirito."})
    if m['id']=='unearth': m.update({'livello':'in uso (liv. 6)','dps_pob2':A['dps:Unearth'],'dps_gioco':44.0})
    if m['id']=='skeletal-arsonist': m.update({'livello':'in uso (liv. 6, 2 evocati)','spirito':47,'spirito_origine':'schermata di gioco 14/12 (94 per 2), totale invariato al 18/12','dps_pob2':A['dps:Skeletal Arsonist'],
        'note':'Con Multishot I ed Elemental Armament I.'})
    if m['id']=='skeletal-warrior': m.update({'livello':'in uso (liv. 5, 3 evocati)','spirito':25,'spirito_origine':'schermata di gioco 14/12','dps_pob2':A['dps:Skeletal Warrior'],
        'dove':'scettro Honour Crack','note':'Con Meat Shield I e Rage I. Fa da tank.'})
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2026-12-18-liv18','data':'2026-12-18','sezione':'stato',
 'cosa':"Liv. 18 (Mausoleo del Pretore): vita 340→393, res freddo 36→46 e fulmine 25→35 (amuleto nuovo), Spirito invariato (13 libero). DPS in gioco: Fireball 59,8→75,5, Unearth 22,5→44, Flame Wall 28,7→35,6, Spark 39,3 invariato. Ricalcolo PoB2 0.26 con livelli di gioco; nuove fasce di upgrade 18-21, 22-25, 26-29; 1 punto passivo da spendere.",
 'perche':"Nuovo export e screenshot di Giuseppe. L'export era fermo al liv. 17 (gemme e amuleto vecchi): valgono le schermate di gioco.",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print(A)
