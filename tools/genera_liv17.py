"""Aggiorna data/*.json dal build del 14/12 (liv. 17, export pulito + screenshot in gioco).
Uso: genera_liv17.py tools/pob2_headless/upgrade_liv17.tsv stato_export.json"""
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
fmt=lambda v: f"{v:.1f}".replace('.',',')
M='maxroll-minion-army-leveling'; OL='outputlag-best-minion-1.0'; AA='mobalytics-aaron-levelling'
GIOCO={'dps:Unearth':22.5,'dps:Spark':39.3,'dps:Flame Wall':28.7,'dps:Fireball':59.8}
ORIG=("Ricalcolo PoB2 (dev 12/12, albero 1.0) sul tuo export del 14/12 (liv. 17, pulito), nemico senza resistenze, penalità Atto 1, "
      "ricompense Freythorn (+30 Spirito) e Ogham Manor (+20 vita) attivate, livelli gemme presi dalla schermata di gioco "
      "(Unearth 4, Arsonist 5, Raging Spirits 5). Ogni opzione è calcolata da sola rispetto al build attuale.")
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R[id])}
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':4,'Spark':5,'Skeletal Arsonist':5,'Unearth':4,'Flame Wall':4,'Raging Spirits':5}
def gem(L):
    out=[]
    for n,k,f in [('Fireball','fireball',[]),('Spark','spark',[]),('Raging Spirits','rs',[M,OL]),('Skeletal Arsonist','arsonist',[AA,M]),('Unearth','unearth',[]),('Flame Wall','wall',[])]:
        if OGGI[n]>=L: continue
        out.append(o(f'{k}{L}','gemma',f'{n} a liv. {L}',f'Alza {n} a liv. {L} (oggi {OGGI[n]})',f,
          'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi' if k=='rs' else ('Il costo in Spirito cambia con il livello (PoB2): verifica in gioco' if k=='arsonist' else None), pre=(k=='rs')))
    return out
MS_NOTA=("PoB2 calcola UNA bomba che colpisce. Multishot: +2 bombe, 35% meno danno e 20% meno velocità. "
 "Per 2 Arsonist su un bersaglio solo: senza Multishot 2×43,6 = 87,2; con Multishot 2×20,5 = 40,9 se colpisce 1 bomba, 81,9 se 2, 122,8 se tutte 3. "
 "Conviene toglierlo solo se di solito colpisce al boss 1-2 bombe su 3. Sui gruppi Multishot copre più area (3 esplosioni): lì può convenire tenerlo. DA VERIFICARE in gioco.")
CA_NOTA="Concentrated Area dimezza l'area: con il muro più corto Raging Spirits può evocare meno spiriti (1 ogni 1,5 m di raggio, max 2 per lancio). DA VERIFICARE in gioco."
fasce=[
 {'id':'f17','livelli':'17','gemme_max':5,'titolo':'Livello 17 (adesso)','sottotitolo':"Le gemme possono salire fino a liv. 5",'opzioni':
   [o('ars_senza_multishot','supporto','Arsonist senza Multishot (contro i boss)','Togli Multishot I: 1 bomba per lancio invece di 3, ma ognuna fa più del doppio',[],MS_NOTA)]+gem(5)+[
   o('fw_ignite_ca','supporto','Flame Wall: Concentrated Area al posto di Prolonged Duration','Tieni Ignite I, togli Prolonged Duration I (libera 1 Forza), metti Concentrated Area (1 Intelligenza)',[],CA_NOTA),
   o('mp_fireball','supporto','Minion Pact su Fireball invece che su Spark','Sposta Minion Pact I da Spark a Fireball',[],"Stessa percentuale (+30%), ma Fireball fa più danno per colpo. Spark lo lanci più spesso: consuma più vita ai servitori."),
   o('p-es2','passivo','Passivo Energy Shield','1 punto: +15% Energy Shield massimo'),
   o('p-smd','passivo','Passivo Spell and Minion Damage','1 punto: +8% danno incantesimi e servitori'),
   o('p-potd','passivo','Passivo Power of the Dead','1 punto: servitori +20% danno e +4% velocità')]},
 {'id':'f18','livelli':'18-21','gemme_max':6,'titolo':'Livelli 18-21','sottotitolo':'Le gemme possono salire fino a liv. 6 (richiede liv. 18)','opzioni':gem(6)},
 {'id':'f22','livelli':'22-25','gemme_max':7,'titolo':'Livelli 22-25','sottotitolo':'Le gemme possono salire fino a liv. 7 (richiede liv. 22)','opzioni':gem(7)}]
up=json.load(open(D+'upgrade.json'))
up.update({'schema':'upgrade/v2','aggiornato':'2026-12-14','attuale':A,'origine':ORIG,'fasce':fasce,
 'gioco':dict(GIOCO,origine='screenshot pannello gemme 14/12 (liv. 17, Ogham Manor)',
   nota="DPS in gioco dal pannello gemme. Fireball e Spark coincidono con PoB2 (Spark in gioco non conta Minion Pact: PoB2 senza 39,3, con 51,2). Unearth PoB2 24,4 contro 22,5. Flame Wall PoB2 11,8 contro 28,7: PoB2 non allineato alla 1.0."),
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire. Il DPS dei servitori è per un singolo servitore."})
up['attuale']['spirito_libero']=13.0
for f in fasce:
    for x in f['opzioni']: x['dopo']['spirito_libero']=round(x['dopo']['spirito_libero']-25,2)
up['origine']+=" Spirito libero corretto sul valore di gioco (PoB2 non conta i 25 Spirito dei Warrior)."
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

MP={'Spark':(d('spark_senza_mp','Spark'),A['dps:Spark']),'Fireball':(A['dps:Fireball'],d('mp_fireball','Fireball')),
    'Unearth':(A['dps:Unearth'],d('mp_unearth','Unearth')),'Flame Wall':(A['dps:Flame Wall'],d('mp_wall','Flame Wall'))}
MI=51
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,prima,dopo,perche,costo,**kw):
    x={'gemma':gemma,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':prima,'dps_pob2_dopo':dopo,
       'chiave_gioco':'dps:'+gemma,'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
G.update({'schema':'gemme/v3','aggiornato':'2026-12-14','stima_gioco':False,
 'origine':"Ricalcolo PoB2 sul tuo export del 14/12 (liv. 17) con i livelli gemme della schermata di gioco, nemico senza resistenze.",
 'capacita':{'testo':"In gioco oggi: Forza 7/7 (piena), Destrezza 1/1, Intelligenza 3/8 (5 posti liberi). Un nuovo supporto di Forza richiede di toglierne un altro; quelli di Intelligenza entrano subito."},
 'avviso':None,
 'consigli':[
  c('Unearth','Carne da macello e danno fisico',[],[],['Minion Instability'],A['dps:Unearth'],A['dps:Unearth'],
    f"Non ha supporti e hai 5 posti di Intelligenza liberi. Minion Instability: quando un servitore scende a vita bassa esplode, {MI} danni da fuoco per esplosione (PoB2). Alternativa: Minion Pact anche qui (+{fmt(MP['Unearth'][1]-MP['Unearth'][0])} DPS, {fmt(MP['Unearth'][0])} → {fmt(MP['Unearth'][1])}), ma non puoi avere due Minion Pact.",
    "12 mana a lancio, un supporto di Intelligenza",
    prossimo_passo=f"Unearth liv. 5: {fmt(A['dps:Unearth'])} → {fmt(d('unearth5','Unearth'))} DPS PoB2.",
    nota="PoB2 calcola il colpo della singola esplosione, non quante esplosioni fai. DA VERIFICARE in gioco."),
  c('Spark','Attacco di tutti i giorni',['Rapid Casting I','Minion Pact I'],[],[],A['dps:Spark'],A['dps:Spark'],
    f"A posto. Minion Pact gli dà +30% ({fmt(MP['Spark'][0])} → {fmt(MP['Spark'][1])} in PoB2): il pannello in gioco mostra 39,3 perché NON conta Minion Pact (vale solo con un servitore vicino). Su Fireball darebbe {fmt(MP['Fireball'][0])} → {fmt(MP['Fireball'][1])}.",
    "8 mana a lancio + vita di un servitore",prossimo_passo=f"Spark liv. 6 (da liv. 18): {fmt(A['dps:Spark'])} → {fmt(d('spark6','Spark'))} DPS PoB2."),
  c('Fireball','Boss e situazioni difficili',['Controlled Destruction','Fire Attunement'],[],[],A['dps:Fireball'],A['dps:Fireball'],
    "A posto. Il DPS PoB2 include la bruciatura (Ignite): il colpo da solo è 60,0, come il 59,8 in gioco.","14 mana a lancio",
    prossimo_passo=f"Fireball liv. 5: {fmt(A['dps:Fireball'])} → {fmt(d('fireball5','Fireball'))} DPS PoB2."),
  c('Skeletal Arsonist','Danno (servitore, 2 evocati)',['Multishot I','Elemental Armament I'],[],[],A['dps:Skeletal Arsonist'],A['dps:Skeletal Arsonist'],
    f"Dipende da quante bombe colpiscono lo stesso nemico. Il DPS di PoB2 è per UNA bomba: con Multishot {fmt(A['dps:Skeletal Arsonist'])}, senza {fmt(d('ars_senza_multishot','Skeletal Arsonist'))}. Con Multishot ogni Arsonist lancia 3 bombe: supera il 'senza' solo se almeno 2-3 bombe su 3 colpiscono lo stesso bersaglio. Sui gruppi tienilo (più area), sui boss toglierlo può rendere di più. Elemental Armament dà +{fmt((A['dps:Skeletal Arsonist']/d('ars_senza_ea','Skeletal Arsonist')-1)*100)}%.",
    "47 Spirito ciascuno (94 in gioco per 2)",nota=MS_NOTA,
    multishot={'testo':'2 Arsonist, bersaglio singolo (PoB2 × numero di bombe che colpiscono)','righe':[
      {'caso':'Senza Multishot (1 bomba)','dps':round(2*d('ars_senza_multishot','Skeletal Arsonist'),1)},
      {'caso':'Multishot, colpisce 1 bomba su 3','dps':round(2*A['dps:Skeletal Arsonist'],1)},
      {'caso':'Multishot, colpiscono 2 bombe','dps':round(4*A['dps:Skeletal Arsonist'],1)},
      {'caso':'Multishot, colpiscono 3 bombe','dps':round(6*A['dps:Skeletal Arsonist'],1)}]}),
  c('Raging Spirits','Danno (servitori a tempo)',['Elemental Armament I'],[],[],A['dps:Raging Spirits'],A['dps:Raging Spirits'],
    "A posto con Elemental Armament. Il secondo posto è libero: i supporti provati in PoB2 (Brutality, Infernal Legion, Minion Splash, Elemental Army, Rage) non cambiano il DPS. Minion Pact non si applica.",
    "30 Spirito",prossimo_passo=f"Raging Spirits liv. 6 (da liv. 18): {fmt(A['dps:Raging Spirits'])} → {fmt(d('rs6','Raging Spirits'))} DPS per spirito.",
    nota="PoB2 non calcola quanti spiriti evochi: il DPS è per singolo spirito."),
  c('Flame Wall','Zona di fuoco, rinforza i proiettili, evoca spiriti',['Ignite I','Prolonged Duration I'],['Prolonged Duration I'],['Concentrated Area'],A['dps:Flame Wall'],d('fw_ignite_ca','Flame Wall'),
    "Concentrated Area al posto di Prolonged Duration: +20% al danno del muro in PoB2 e libera un posto di Forza.","invariato",
    nota=CA_NOTA+" PoB2 dà per Flame Wall un DPS molto più basso del gioco (11,8 contro 28,7): la percentuale è indicativa."),
  c('Skeletal Warrior','Tank (3 guerrieri, scettro Honour Crack)',['Meat Shield I','Rage I'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "A posto: fa da scudo. Rage I in PoB2 non cambia il DPS (dipende dalla Rabbia accumulata).","25 Spirito in gioco (PoB2 non lo conta)",difensivo=True)],
 'minion_pact':{'testo':'Dove rende Minion Pact (PoB2, stesso build, spostando solo il supporto)',
   'righe':[{'abilita':n,'senza':round(v[0],2),'con':round(v[1],2)} for n,v in MP.items()]},
 'minion_instability':{'testo':'Minion Instability: colpo di ogni esplosione (PoB2)','righe':[{'servitore':'Unearth','vita':180,'esplosione':MI}]},
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
grp=NEW['gruppi_abilita']
LIV={'Skeletal Warrior':5,'Unearth':4,'Skeletal Arsonist':5,'Raging Spirits':5}
for g in grp:
    for gm in g['gemme']:
        if gm['nome'] in LIV: gm['livello']=LIV[gm['nome']]
S.update({'fonte':'C:\\progetti\\POE2_I\\code_12122026.txt (14/12 01:10)','decodificato_il':NEW['decodificato_il'],'aggiornato':'2026-12-14',
 'gruppi_abilita':grp,'passivi':NEW['passivi'],'attributi':NEW['attributi'],'equipaggiamento':NEW['equipaggiamento'],
 'spirito':{'totale':162.0,'libero':13.0},'dps_abilita_principale':NEW['dps_abilita_principale'],'difese':NEW['difese']})
S['personaggio'].update({'livello':17})
S['posizione']={'atto':1,'zona':'Ogham Manor','origine':'screenshot 14/12'}
S['schermata_gioco']={'fonte':'screenshot schermata Personaggio e pannello gemme, 14/12/2026 (liv. 17, Ogham Manor)','priorita':'questi valori prevalgono su PoB2',
 'valori':{'vita':340,'scudo_energia':240,'mana':216,'spirito_max':162,'spirito_libero':13,'armatura':69,'riduzione_fisica_pct':18,'evasione':7,'prob_evasione_pct':1,'blocco_pct':0,
   'res_fuoco':55,'res_freddo':36,'res_fulmine':25,'res_caos':0,'res_max':75,'des':7,'int':42,'for':39,'regen_vita':7.1,'regen_mana':15.6,'velocita_movimento_pct':7},
 'spirito_assegnato':{'Raging Spirits':30,'Skeletal Arsonist (2)':94,'Skeletal Warrior (3)':25},
 'capacita_supporti':{'for':'7/7','des':'1/1','int':'3/8'},
 'gemme':{'Skeletal Warrior':5,'Unearth':4,'Spark':5,'Flame Wall':4,'Skeletal Arsonist':5,'Fireball':4,'Raging Spirits':5},
 'mancanti':[]}
S['dps_gioco']=dict(GIOCO,origine='screenshot pannello gemme 14/12')
S['difese_effettive']={'vita':340,'scudo_energia':240,'mana':216,'armatura':69,'riduzione_fisica_pct':18,'res_fuoco':55,'res_freddo':36,'res_fulmine':25,'res_caos':0,'res_max':75,
 'origine':'screenshot in gioco 14/12 (coincide con PoB2 tranne la riduzione fisica: PoB2 38%, gioco 18%)'}
S['discrepanze_pob2']=[
 {'campo':'riduzione_fisica_pct','pob2':38,'gioco':18,'nota':'Vale il valore di gioco'},
 {'campo':'spirito_libero','pob2':38,'gioco':13,'nota':'PoB2 non conta i 25 Spirito dei Skeletal Warrior dello scettro'},
 {'campo':'dps:Flame Wall','pob2':11.8,'gioco':28.7,'nota':'PoB2 non allineato alla 1.0'},
 {'campo':'dps:Unearth','pob2':24.4,'gioco':22.5,'nota':'Vicini; vale il gioco'},
 {'campo':'dps:Spark','pob2':51.2,'gioco':39.3,'nota':'Il gioco non conta Minion Pact; PoB2 senza Minion Pact = 39,3'},
 {'campo':'livelli gemme','pob2':'Unearth 3, Arsonist 4, Raging Spirits 4, Warrior 4','gioco':'Unearth 4, Arsonist 5, Raging Spirits 5, Warrior 5','nota':'Nel ricalcolo usati i livelli di gioco'},
 {'campo':'ricompense missione','pob2':'Freythorn e Ogham Manor disattivate nell export','gioco':'Spirito 162 e vita 340','nota':'Nel ricalcolo attivate'}]
S['ricalcolo_pob2']={'data':'2026-12-14 export code_12122026.txt','config':'Atto 1, nemico senza resistenze, ricompense Freythorn e Ogham Manor, livelli gemme dal gioco',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},'nota':'Export pulito (7 gruppi, nessun duplicato).'}
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2026-12-14'
V['spirito'].update({'totale':162,'usato':149,'libero':13,'totale_origine':'schermata di gioco 14/12 (scettro Honour Crack + ricompensa Freythorn)',
 'nota':'In gioco: Raging Spirits 30 + Skeletal Arsonist 94 (2) + Skeletal Warrior 25 (3) = 149, liberi 13.'})
for m in V['servitori']:
    if m['id']=='raging-spirits': m.update({'livello':'in uso (liv. 5)','dps_pob2':A['dps:Raging Spirits'],
        'note':f"Con Elemental Armament I. Fino a 10 spiriti per 5 s, nascono dai tuoi incantesimi di fuoco. PoB2: {fmt(A['dps:Raging Spirits'])} DPS per singolo spirito."})
    if m['id']=='unearth': m.update({'livello':'in uso (liv. 4)','dps_pob2':A['dps:Unearth']})
    if m['id']=='skeletal-arsonist': m.update({'livello':'in uso (liv. 5, 2 evocati)','spirito':47,'spirito_origine':'schermata di gioco 14/12 (94 per 2)','dps_pob2':A['dps:Skeletal Arsonist'],
        'note':'Con Multishot I ed Elemental Armament I.'})
    if m['id']=='skeletal-warrior': m.update({'livello':'in uso (liv. 5, 3 evocati)','spirito':25,'spirito_origine':'schermata di gioco 14/12','dps_pob2':A['dps:Skeletal Warrior'],
        'dove':'scettro Honour Crack','note':'Con Meat Shield I e Rage I. Fa da tank.'})
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2026-12-14-liv17','data':'2026-12-14','sezione':'stato',
 'cosa':"Liv. 17 (Ogham Manor): export PoB2 pulito + screenshot. Stato, difese e Spirito dalla schermata di gioco; ricalcolo PoB2 con livelli gemme di gioco e ricompense Freythorn/Ogham Manor; nuove fasce di upgrade; consigli gemme (Minion Pact ora su Spark, Unearth senza supporti).",
 'perche':"Giuseppe ha segnalato incoerenze: erano duplicati di import, configurazione nemico/penalità mancante, ricompense di missione e livelli gemme non aggiornati nell'export",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print(A)
