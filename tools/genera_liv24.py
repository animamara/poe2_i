"""Aggiorna data/*.json al liv. 24 (20/12: export PoB2 0.27, Atto 2, nessuno screenshot nuovo).
Uso: genera_liv24.py tools/pob2_headless/upgrade_liv24.tsv stato_export.json"""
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
GIOCO={'dps:Unearth':None,'dps:Spark':None,'dps:Flame Wall':None,'dps:Fireball':None}
SPARK_MURO=d('spark_senza_muro','Spark')
ORIG=("Ricalcolo PoB2 0.27 (albero 1.0) sul tuo export del 20/12 (liv. 24): nemico senza resistenze, penalità resistenze Atto 2 (-10%), "
      "Spark come abilità principale con i proiettili che attraversano Flame Wall (config che hai impostato tu), ricompense missione come nell'export "
      "(Candlemass +20 vita, Winter Wolf +10% freddo, Gembloom Skull +30 Spirito). Bind Spectre non è nei dati PoB2 0.27: lo spettro non è nel calcolo. "
      "Ogni opzione è calcolata da sola rispetto al build attuale.")
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R[id])}
    x['dopo']['spirito_libero']=None
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':6,'Spark':6,'Skeletal Arsonist':6,'Unearth':5,'Flame Wall':6,'Raging Spirits':5}
WALL_NOTA="Alzare Flame Wall aumenta anche il danno che il muro aggiunge ai proiettili di Spark e Fireball che lo attraversano."
def gem(L):
    out=[]
    for n,k,f in [('Spark','spark',[]),('Flame Wall','wall',[]),('Fireball','fireball',[]),('Unearth','unearth',[]),('Raging Spirits','rs',[M,OL]),('Skeletal Arsonist','arsonist',[AA,M])]:
        if OGGI[n]>=L: continue
        out.append(o(f'{k}{L}','gemma',f'{n} a liv. {L}',f'Alza {n} a liv. {L} (oggi {OGGI[n]} nell\'export)',f,
          {'rs':'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi','arsonist':'Il costo in Spirito cambia con il livello: verifica in gioco','wall':WALL_NOTA}.get(k), pre=(k=='rs')))
    return out
MS_NOTA=("PoB2 calcola UNA bomba che colpisce. Multishot: +2 bombe, 35% meno danno e 20% meno velocità. "
 f"Per 2 Arsonist su un bersaglio solo: senza Multishot 2×{fmt(d('ars_senza_multishot','Skeletal Arsonist'))} = {fmt(2*d('ars_senza_multishot','Skeletal Arsonist'))}; con Multishot 2×{fmt(A['dps:Skeletal Arsonist'])} = {fmt(2*A['dps:Skeletal Arsonist'])} se colpisce 1 bomba, {fmt(4*A['dps:Skeletal Arsonist'])} se 2, {fmt(6*A['dps:Skeletal Arsonist'])} se tutte 3. "
 "Conviene toglierlo solo se di solito colpiscono al boss 1-2 bombe su 3. Sui gruppi Multishot copre più area: lì può convenire tenerlo. DA VERIFICARE in gioco.")
CA_NOTA=("Concentrated Area dimezza l'area del muro: è più facile mancarlo con i proiettili e Raging Spirits può evocare meno spiriti (1 ogni 1,5 m di raggio, max 2 per lancio). "
 "PoB2 non cambia il bonus ai proiettili. DA VERIFICARE in gioco.")
fasce=[
 {'id':'f24','livelli':'24-25','gemme_max':7,'titolo':'Livelli 24-25 (adesso)','sottotitolo':"Le gemme possono salire fino a liv. 7 (richiede liv. 22).",'opzioni':
   [o('p-potd','passivo','Passivo Power of the Dead','1 punto: servitori +20% danno e +4% velocità'),
    o('p-smd','passivo','Passivo Spell and Minion Damage','1 punto: più danno a incantesimi e servitori'),
    o('p-potent','passivo','Passivi verso Potent Incantation','3 punti (2 di passaggio + Potent Incantation): il guadagno maggiore per gli incantesimi',[],"Costa 3 punti: confrontalo con 3 punti spesi altrove."),
    o('p-es2','passivo','Passivo Energy Shield','1 punto: +15% Energy Shield massimo')]+gem(7)+[
    o('mp_fireball','supporto','Minion Pact su Fireball invece che su Spark','Sposta Minion Pact I da Spark a Fireball',[],"Stessa percentuale (+30%). Spark è l'abilità principale: lo perdi lì."),
    o('ars_senza_multishot','supporto','Arsonist senza Multishot (contro i boss)','Togli Multishot I: 1 bomba per lancio invece di 3, ma ognuna fa più del doppio',[],MS_NOTA),
    o('fw_ignite_ca','supporto','Flame Wall: Concentrated Area al posto di Prolonged Duration','Tieni Ignite I, togli Prolonged Duration I (libera 1 Forza), metti Concentrated Area (1 Intelligenza)',[],CA_NOTA)]},
 {'id':'f26','livelli':'26-30','gemme_max':8,'titolo':'Livelli 26-30','sottotitolo':'Le gemme possono salire fino a liv. 8 (richiede liv. 26)','opzioni':gem(8)},
 {'id':'f31','livelli':'31-35','gemme_max':9,'titolo':'Livelli 31-35','sottotitolo':'Le gemme possono salire fino a liv. 9 (richiede liv. 31)','opzioni':gem(9)}]
up=json.load(open(D+'upgrade.json'))
PSL=A['spirito_libero']; A['spirito_libero']=None
up.update({'schema':'upgrade/v2','aggiornato':'2026-12-20','attuale':A,'origine':ORIG+f" Spirito libero: PoB2 dice {PSL:.0f}, ma non conta i Skeletal Warrior dello scettro né Bind Spectre; il valore reale manca finché non mandi lo screenshot.",'fasce':fasce,
 'gioco':dict(GIOCO,origine='nessuno screenshot dopo il 18/12 (liv. 18): i DPS mostrati sono solo PoB2',
   nota=f"Solo PoB2 (nessuno screenshot nuovo). Spark {fmt(A['dps:Spark'])} con i proiettili che attraversano Flame Wall, {fmt(SPARK_MURO)} senza muro; Fireball {fmt(A['dps:Fireball'])} con muro, {fmt(d('spark_senza_muro','Fireball'))} senza. Al liv. 18 PoB2 dava a Flame Wall 2,4 volte meno del gioco: con PoB2 0.27 va ricontrollato con il pannello gemme."),
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire. Il DPS dei servitori è per un singolo servitore."})
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

MP={'Spark':(d('spark_senza_mp','Spark'),A['dps:Spark']),'Fireball':(A['dps:Fireball'],d('mp_fireball','Fireball')),
    'Unearth':(A['dps:Unearth'],d('mp_unearth','Unearth')),'Flame Wall':(A['dps:Flame Wall'],d('mp_wall','Flame Wall'))}
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,prima,dopo,perche,costo,**kw):
    x={'gemma':gemma,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':prima,'dps_pob2_dopo':dopo,
       'chiave_gioco':'dps:'+gemma,'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
G.update({'schema':'gemme/v3','aggiornato':'2026-12-20','stima_gioco':False,
 'origine':"Ricalcolo PoB2 0.27 sul tuo export del 20/12 (liv. 24), Atto 2, nemico senza resistenze, Spark attraverso Flame Wall.",
 'capacita':{'testo':"Capacità supporti: l'ultimo dato di gioco è del 18/12 (Forza 9/9, Intelligenza 4/8). Al liv. 24 hai Forza 47 e Intelligenza 53 (PoB2): manda il pannello gemme per il dato aggiornato."},
 'avviso':"Bind Spectre non è nei dati di PoB2 0.27: l'import lo toglie, quindi lo spettro e il suo Spirito non sono nei calcoli.",
 'consigli':[
  c('Spark','Abilità principale (attraverso Flame Wall)',['Rapid Casting I','Minion Pact I'],[],[],A['dps:Spark'],A['dps:Spark'],
    f"A posto. Passare attraverso Flame Wall lo porta da {fmt(SPARK_MURO)} a {fmt(A['dps:Spark'])} DPS (PoB2): lancialo sempre attraverso il muro. Minion Pact vale +{fmt((MP['Spark'][1]/MP['Spark'][0]-1)*100)}% ({fmt(MP['Spark'][0])} → {fmt(MP['Spark'][1])}).",
    "mana a lancio + vita di un servitore (Minion Pact)",prossimo_passo=f"Spark liv. 7 (adesso): {fmt(A['dps:Spark'])} → {fmt(d('spark7','Spark'))} DPS PoB2."),
  c('Flame Wall','Muro: rinforza Spark e Fireball, evoca spiriti',['Ignite I','Prolonged Duration I'],[],[],A['dps:Flame Wall'],A['dps:Flame Wall'],
    f"Il valore del muro sta soprattutto nel danno che aggiunge ai proiettili. Flame Wall liv. 7 porta Spark a {fmt(d('wall7','Spark'))} e Fireball a {fmt(d('wall7','Fireball'))}, quasi come alzare Spark stesso ({fmt(d('spark7','Spark'))}).",
    "mana a lancio",prossimo_passo=f"Flame Wall liv. 7 (adesso): muro {fmt(A['dps:Flame Wall'])} → {fmt(d('wall7','Flame Wall'))}, Spark {fmt(A['dps:Spark'])} → {fmt(d('wall7','Spark'))} DPS PoB2.",
    nota=CA_NOTA),
  c('Fireball','Boss e situazioni difficili',['Controlled Destruction','Fire Attunement'],[],[],A['dps:Fireball'],A['dps:Fireball'],
    f"A posto. Anche Fireball attraversa il muro ({fmt(d('spark_senza_muro','Fireball'))} senza, {fmt(A['dps:Fireball'])} con). Minion Pact qui darebbe {fmt(MP['Fireball'][1])}, ma lo toglieresti a Spark.","mana a lancio",
    prossimo_passo=f"Fireball liv. 7 (adesso): {fmt(A['dps:Fireball'])} → {fmt(d('fireball7','Fireball'))} DPS PoB2."),
  c('Unearth','Carne da macello e danno fisico',['Minion Instability','Brutality I'],[],[],A['dps:Unearth'],A['dps:Unearth'],
    f"Ora riconosciuti: Minion Instability e Brutality I. Brutality vale +{fmt((A['dps:Unearth']/d('unearth_senza_brutality','Unearth')-1)*100)}% ({fmt(d('unearth_senza_brutality','Unearth'))} → {fmt(A['dps:Unearth'])}).",
    "un supporto di Intelligenza e uno di Forza",
    prossimo_passo=f"Unearth liv. 7 (adesso, è a 5 nell'export): {fmt(A['dps:Unearth'])} → {fmt(d('unearth7','Unearth'))} DPS PoB2."),
  c('Skeletal Arsonist','Danno (servitore, 2 evocati)',['Multishot I','Elemental Armament I'],[],[],A['dps:Skeletal Arsonist'],A['dps:Skeletal Arsonist'],
    f"Dipende da quante bombe colpiscono lo stesso nemico. PoB2 calcola UNA bomba: con Multishot {fmt(A['dps:Skeletal Arsonist'])}, senza {fmt(d('ars_senza_multishot','Skeletal Arsonist'))}. Elemental Armament dà +{fmt((A['dps:Skeletal Arsonist']/d('ars_senza_ea','Skeletal Arsonist')-1)*100)}%.",
    "Spirito: verifica in gioco",nota=MS_NOTA,
    multishot={'testo':'2 Arsonist, bersaglio singolo (PoB2 × numero di bombe che colpiscono)','righe':[
      {'caso':'Senza Multishot (1 bomba)','dps':round(2*d('ars_senza_multishot','Skeletal Arsonist'),1)},
      {'caso':'Multishot, colpisce 1 bomba su 3','dps':round(2*A['dps:Skeletal Arsonist'],1)},
      {'caso':'Multishot, colpiscono 2 bombe','dps':round(4*A['dps:Skeletal Arsonist'],1)},
      {'caso':'Multishot, colpiscono 3 bombe','dps':round(6*A['dps:Skeletal Arsonist'],1)}]}),
  c('Raging Spirits','Danno (servitori a tempo)',['Elemental Armament I','Prolonged Duration I'],[],[],A['dps:Raging Spirits'],A['dps:Raging Spirits'],
    "A posto (Prolonged Duration I confermato dall'export). Minion Pact non si applica.",
    "30 Spirito",prossimo_passo=f"Raging Spirits liv. 7 (adesso, è a 5 nell'export): {fmt(A['dps:Raging Spirits'])} → {fmt(d('rs7','Raging Spirits'))} DPS per spirito.",
    nota="PoB2 non calcola quanti spiriti evochi: il DPS è per singolo spirito."),
  c('Skeletal Warrior','Tank (3 guerrieri, scettro Damnation Grinder)',['Meat Shield I','Rage I'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "A posto: fa da scudo. Lo scettro nuovo dà Skeletal Warrior liv. 6.","Spirito: verifica in gioco",difensivo=True)],
 'minion_pact':{'testo':'Dove rende Minion Pact (PoB2, stesso build, spostando solo il supporto)',
   'righe':[{'abilita':n,'senza':round(v[0],2),'con':round(v[1],2)} for n,v in MP.items()]},
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
G.pop('minion_instability',None)
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
PREV={'livello':S['personaggio'].get('livello'),'difese':S.get('difese_effettive'),'dps':S.get('dps_gioco'),'dps_pob2':(S.get('ricalcolo_pob2') or {}).get('dps')}
r0=R['attuale']
S.update({'fonte':'C:\\progetti\\POE2_I\\code_12122026.txt (20/12 10:53, PoB2 0.27)','decodificato_il':NEW['decodificato_il'],'aggiornato':'2026-12-20',
 'gruppi_abilita':NEW['gruppi_abilita'],'passivi':NEW['passivi'],'attributi':NEW['attributi'],'equipaggiamento':NEW['equipaggiamento'],
 'spirito':{'totale':197.0,'libero':None,'nota':f'Totale da PoB2. Libero: PoB2 dice {PSL:.0f} ma non conta Skeletal Warrior e Bind Spectre: dato reale mancante.'},
 'dps_abilita_principale':NEW['dps_abilita_principale'],'difese':NEW['difese']})
S['personaggio'].update({'livello':24})
S['posizione']={'atto':2,'zona':None,'origine':"config PoB2 di Giuseppe (penalità Atto 2), 20/12"}
S['ricompense_missione']={'prese':["Candlemass' Essence (+20 vita)",'Head of the Winter Wolf (+10% res freddo)','Gembloom Skull (+30 Spirito)'],
 'non_prese_in_pob2':['Sisters of Garukhan (Atto 2)',"Vorana's Boon","Medved's Boon",'Mysterious Vial (Atto 5)'],
 'nota':"PoB2 0.27 le tratta come nodi dell'albero: se ne hai prese altre in gioco, attivale in PoB2 prima dell'export."}
S['schermata_gioco']={'fonte':'nessuno screenshot dopo il 18/12','priorita':'i valori sono solo PoB2 finché non arrivano screenshot nuovi','valori':{},'mancanti':['tutti i valori in gioco al liv. 24']}
S['dps_gioco']=dict(GIOCO,origine='nessuno screenshot dopo il 18/12')
S['difese_effettive']={'vita':round(r0['vita']),'scudo_energia':round(r0['es']),'armatura':round(r0['armatura']),'riduzione_fisica_pct':round(r0['rid_fisica']),
 'res_fuoco':round(r0['res_fuoco']),'res_freddo':round(r0['res_freddo']),'res_fulmine':round(r0['res_fulmine']),'res_caos':round(r0['res_caos']),'res_max':75,
 'origine':'PoB2 0.27 con penalità Atto 2 (-10%), nessuno screenshot nuovo'}
S['confronto_precedente']={'data_prima':'2026-12-18','prima':PREV,'dopo':{'livello':24,'difese':S['difese_effettive'],'dps_pob2':{k[4:]:v for k,v in A.items() if k.startswith('dps:')}}}
S['discrepanze_pob2']=[
 {'campo':'Bind Spectre','pob2':'assente (incompatibile con PoB2 0.27)','gioco':'in uso','nota':'Spettro, suo DPS e suo Spirito non calcolati'},
 {'campo':'spirito_libero','pob2':round(PSL),'gioco':None,'nota':'PoB2 non conta Skeletal Warrior e Bind Spectre: serve screenshot'},
 {'campo':'dps:Flame Wall','pob2':round(A['dps:Flame Wall'],1),'gioco':None,'nota':'Al liv. 18 PoB2 era 2,4 volte sotto il gioco: ricontrollare con PoB2 0.27'}]
S['ricalcolo_pob2']={'data':'2026-12-20 export code_12122026.txt','config':'PoB2 0.27, Atto 2 (-10% res), nemico senza resistenze, Spark principale attraverso Flame Wall (Lightning Infused)',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},'nota':'Export pulito, 7 gruppi, liv. 24.'}
S['punti_passivi_liberi']={'valore':None,'origine':'non nel file di export'}
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2026-12-20'
V['spirito'].update({'totale':197,'usato':None,'libero':None,'totale_origine':'PoB2 0.27 (scettro Damnation Grinder +Spirito, corazza +Spirito, Gembloom Skull)',
 'nota':f"PoB2: 197 totale, {PSL:.0f} libero ma senza Skeletal Warrior e Bind Spectre. Manda la schermata Personaggio per lo Spirito libero reale."})
for m in V['servitori']:
    if m['id']=='raging-spirits': m.update({'livello':'in uso (liv. 5 nell\'export)','dps_pob2':A['dps:Raging Spirits'],
        'note':f"Con Elemental Armament I e Prolonged Duration I. PoB2: {fmt(A['dps:Raging Spirits'])} DPS per singolo spirito."})
    if m['id']=='unearth': m.update({'livello':'in uso (liv. 5 nell\'export)','dps_pob2':A['dps:Unearth'],'dps_gioco':None,'note':'Con Minion Instability e Brutality I.'})
    if m['id']=='skeletal-arsonist': m.update({'livello':'in uso (liv. 6, 2 evocati)','dps_pob2':A['dps:Skeletal Arsonist'],'note':'Con Multishot I ed Elemental Armament I.'})
    if m['id']=='skeletal-warrior': m.update({'livello':'in uso (liv. 6, 3 evocati)','dps_pob2':A['dps:Skeletal Warrior'],'dove':'scettro Damnation Grinder','note':'Con Meat Shield I e Rage I. Fa da tank.'})
V['nota_spettro']="Usi Bind Spectre: PoB2 0.27 non lo supporta ancora, quindi lo spettro non ha DPS né costo in Spirito nell'app. Dimmi quale spettro hai legato."
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2026-12-20-liv24','data':'2026-12-20','sezione':'stato',
 'cosa':f"Liv. 24, Atto 2: export PoB2 0.27 con config di Giuseppe (penalità Atto 2, Spark attraverso Flame Wall). PoB2: vita 472, ES 242, res 70/37/27/0, Spirito 197. Spark {fmt(A['dps:Spark'])}, Fireball {fmt(A['dps:Fireball'])}. Fasce upgrade 24-25, 26-30, 31-35. Supporti di Unearth: Minion Instability + Brutality I.",
 'perche':"Nuovo export di Giuseppe. Nessuno screenshot nuovo: i valori sono solo PoB2. Bind Spectre escluso dall'import.",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print(A, PSL)
