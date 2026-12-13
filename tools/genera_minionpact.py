"""Aggiorna data/*.json dal build del 13/12 (code_minionpact.txt: Raging Spirits + Elemental Armament, Unearth + Minion Pact, Flame Wall + Ignite).
Uso: genera_minionpact.py tools/pob2_headless/upgrade_minionpact.tsv /tmp/stato_new.json"""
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
AA='mobalytics-aaron-levelling'; M='maxroll-minion-army-leveling'; OL='outputlag-best-minion-1.0'
ORIG="Ricalcolo PoB2 (dev 12/12, albero 1.0) sul tuo export del 13/12 (code_minionpact.txt, liv. 15), tolti 11 gruppi gemme duplicati, nemico senza resistenze, penalità resistenze Atto 1. Ogni opzione è calcolata da sola rispetto al build attuale."
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R[id])}
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':4,'Spark':4,'Skeletal Arsonist':4,'Unearth':3,'Flame Wall':4,'Raging Spirits':4}
def gem(L):
    out=[]
    for n,k,f in [('Fireball','fireball',[]),('Spark','spark',[]),('Raging Spirits','rs',[M,OL]),('Skeletal Arsonist','arsonist',[AA,M]),('Unearth','unearth',[]),('Flame Wall','wall',[])]:
        out.append(o(f'{k}{L}','gemma',f'{n} a liv. {L}',f'Alza {n} a liv. {L} (oggi {OGGI[n]})' if L==5 else f'Alza {n} a liv. {L}',f,
          'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi' if k=='rs' else None, pre=(k=='rs')))
    return out
CA_NOTA="Concentrated Area dimezza l'area. Raging Spirits evoca 1 spirito ogni 1,5 m di raggio dell'incantesimo, massimo 2 per lancio (dati di gioco in PoB2): con il muro più corto potresti evocare meno spiriti. PoB2 non calcola il numero di spiriti: DA VERIFICARE in gioco contando i teschi per lancio."
fasce=[
 {'id':'f15','livelli':'15-17','gemme_max':5,'titolo':'Livelli 15-17','sottotitolo':"Le gemme possono salire fino a liv. 5 (richiede liv. 14): ce l'hai già",'opzioni':
   [o('ars_senza_multishot','supporto','Arsonist senza Multishot','Togli Multishot I dagli Arsonist (Elemental Armament ora è su Raging Spirits)',[],"Multishot dimezza il danno di ogni colpo in PoB2.")]+gem(5)+[
   o('fw_ignite_ca','supporto','Flame Wall: Concentrated Area al posto di Prolonged Duration','Tieni Ignite I, togli Prolonged Duration I, metti Concentrated Area',[],CA_NOTA),
   o('p-es','passivo','Passivo Energy Shield','1 punto: +15% Energy Shield massimo'),
   o('p-smd','passivo','Passivo Spell and Minion Damage','1 punto: +8% danno incantesimi e servitori'),
   o('p-potd','passivo','Passivo Power of the Dead','2 punti: servitori +20% danno e +4% velocità')]},
 {'id':'f18','livelli':'18-21','gemme_max':6,'titolo':'Livelli 18-21','sottotitolo':'Le gemme possono salire fino a liv. 6 (richiede liv. 18)','opzioni':gem(6)+[o('p-es2','passivo','Due passivi Energy Shield','2 punti: +15% e +15% Energy Shield massimo')]},
 {'id':'f22','livelli':'22-25','gemme_max':7,'titolo':'Livelli 22-25','sottotitolo':'Le gemme possono salire fino a liv. 7 (richiede liv. 22)','opzioni':gem(7)}]
up=json.load(open(D+'upgrade.json'))
up.update({'schema':'upgrade/v2','aggiornato':'2026-12-13','attuale':A,'origine':ORIG,'fasce':fasce,
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire; le gemme si trovano esplorando. Il DPS dei servitori è per un singolo servitore."})
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

# Minion Pact: confronto su ogni abilità (stesso build, Minion Pact spostato)
MP={'Unearth':(d('unearth_senza_mp','Unearth'),A['dps:Unearth'])}
for k,n in [('mp_fireball','Fireball'),('mp_spark','Spark'),('mp_wall','Flame Wall'),('mp_rs','Raging Spirits')]:
    MP[n]=(A['dps:'+n],d(k,n))
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,k_prima,k_dopo,perche,costo,**kw):
    n=gemma; x={'gemma':n,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':k_prima,'dps_pob2_dopo':k_dopo,
      'chiave_gioco':'dps:'+n,'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
fmt=lambda v: f"{v:.1f}".replace('.',',')
G.update({'schema':'gemme/v3','aggiornato':'2026-12-13','stima_gioco':False,
 'origine':"Ricalcolo PoB2 sul tuo export del 13/12 (code_minionpact.txt, liv. 15), nemico senza resistenze. Nessun supporto ripetuto su due abilità.",
 'capacita':{'testo':"Supporti con questo piano: Forza 3 (Fire Attunement, Meat Shield, Elemental Armament) + Ignite su Flame Wall, Intelligenza 4 (Rapid Casting, Controlled Destruction, Concentrated Area, Minion Pact). Multishot (Destrezza) esce. Controlla in gioco la capacità."},
 'avviso':None,
 'consigli':[
  c('Fireball','Boss e situazioni difficili',['Controlled Destruction','Fire Attunement'],[],['Minion Pact I'],A['dps:Fireball'],MP['Fireball'][1],
    f"Minion Pact rende di più qui che su Unearth: +{fmt(MP['Fireball'][1]-A['dps:Fireball'])} DPS contro +{fmt(MP['Unearth'][1]-MP['Unearth'][0])} su Unearth. Fireball lo lanci meno spesso di Spark, quindi consuma meno vita ai servitori.",
    "14 mana a lancio + vita di un servitore",prossimo_passo=f"Fireball liv. 5: {fmt(A['dps:Fireball'])} → {fmt(d('fireball5','Fireball'))} DPS PoB2.",
    nota="Se Fireball non ha un terzo slot di supporto libero, metti Minion Pact su Spark (+29%)."),
  c('Unearth','Carne da macello e danno fisico',['Minion Pact I'],['Minion Pact I'],[],MP['Unearth'][1],MP['Unearth'][0],
    "Minion Pact qui dà +40%, ma su un'abilità che fa poco danno: spostalo su Fireball (o Spark). Unearth resta per i cadaveri e i servitori usa e getta.","12 mana a lancio"),
  c('Raging Spirits','Danno (servitori a tempo)',['Elemental Armament I'],[],[],A['dps:Raging Spirits'],A['dps:Raging Spirits'],
    f"Elemental Armament gli dà +{fmt((A['dps:Raging Spirits']/d('rs_senza_ea','Raging Spirits')-1)*100)}% ({fmt(d('rs_senza_ea','Raging Spirits'))} → {fmt(A['dps:Raging Spirits'])} per spirito). Minion Pact non si applica (abilità persistente). Gli altri supporti provati (Brutality, Infernal Legion, Minion Splash, Elemental Army, Rage) in PoB2 non cambiano il DPS.",
    "30 Spirito",prossimo_passo=f"Raging Spirits liv. 5: {fmt(A['dps:Raging Spirits'])} → {fmt(d('rs5','Raging Spirits'))} DPS per spirito.",
    nota="Gli spiriti nascono dai tuoi incantesimi di fuoco (Fireball, Flame Wall): PoB2 non calcola quanti ne evochi, il DPS è per singolo spirito."),
  c('Skeletal Arsonist','Danno (servitore)',['Multishot I'],['Multishot I'],[],A['dps:Skeletal Arsonist'],d('ars_senza_multishot','Skeletal Arsonist'),
    f"Multishot dimezza il danno di ogni colpo: senza, l'Arsonist passa da {fmt(A['dps:Skeletal Arsonist'])} a {fmt(d('ars_senza_multishot','Skeletal Arsonist'))}. Elemental Armament ora è su Raging Spirits; gli altri supporti provati in PoB2 non aggiungono danno.","47 Spirito, invariato"),
  c('Flame Wall','Zona di fuoco, rinforza i proiettili, evoca spiriti',['Ignite I','Prolonged Duration I'],['Prolonged Duration I'],['Concentrated Area'],A['dps:Flame Wall'],d('fw_ignite_ca','Flame Wall'),
    "Ignite c'è già. Concentrated Area al posto di Prolonged Duration dà +23% al danno del muro.","invariato",
    nota=CA_NOTA+" Se gli spiriti calano, tieni Prolonged Duration."),
  c('Spark','Attacco di tutti i giorni',['Rapid Casting I'],[],[],A['dps:Spark'],A['dps:Spark'],
    f"Già a posto. Alternativa: Minion Pact qui invece che su Fireball dà {fmt(A['dps:Spark'])} → {fmt(MP['Spark'][1])}, ma Spark lo lanci di continuo e consuma più vita ai servitori.","8 mana a lancio",
    prossimo_passo=f"Spark liv. 5: {fmt(A['dps:Spark'])} → {fmt(d('spark5','Spark'))} DPS PoB2."),
  c('Skeletal Warrior','Tank (scettro Honour Crack)',['Meat Shield I'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "Già a posto con Meat Shield: fa da scudo. Honour Crack gli dà +36% danno.","nessun costo",difensivo=True)],
 'minion_pact':{'testo':'Dove rende di più Minion Pact (PoB2, stesso build, spostando solo il supporto)',
   'righe':[{'abilita':n,'senza':round(v[0],2),'con':round(v[1],2)} for n,v in MP.items()]},
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
grp=[g for g in NEW['gruppi_abilita']][-7:]
S.update({'fonte':'C:\\progetti\\POE2_I\\code_minionpact.txt','decodificato_il':NEW['decodificato_il'],'aggiornato':'2026-12-13',
 'gruppi_abilita':grp,'passivi':NEW['passivi'],'attributi':NEW['attributi'],
 'spirito':{'totale':132.0,'libero':R['attuale']['spirito_libero']}})
S['personaggio'].update({'livello':NEW['personaggio']['livello']})
S['ricalcolo_pob2']={'data':'2026-12-13 export code_minionpact.txt','config':'Atto 1, nemico senza resistenze',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},
 'nota':"Dall'export sono stati tolti 11 gruppi gemme duplicati di import precedenti (restano i 7 con gli slot attuali)."}
r=R['attuale']
S['difese_effettive'].update({'vita':round(r['vita']),'scudo_energia':round(r['es']),'res_fuoco':round(r['res_fuoco']),'res_freddo':round(r['res_freddo']),
 'res_fulmine':round(r['res_fulmine']),'res_caos':round(r['res_caos']),'origine':'PoB2 export 13/12 (code_minionpact.txt), DA VERIFICARE con screenshot'})
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2026-12-13'
V['spirito'].update({'usato':132-int(r['spirito_libero']),'libero':int(r['spirito_libero']),'totale_origine':'PoB2 export 13/12 (scettro Honour Crack)',
 'nota':'Da PoB2: Skeletal Arsonist 47 + Raging Spirits 30. DA VERIFICARE in gioco.'})
for m in V['servitori']:
    if m['id']=='raging-spirits':
        m.update({'in_uso':True,'livello':'in uso (liv. 4)','dps_pob2':A['dps:Raging Spirits'],
          'note':f"Con Elemental Armament I. Fino a 10 spiriti per 5 s, nascono dai tuoi incantesimi di fuoco (1 ogni 1,5 m di raggio, max 2 per lancio). PoB2: {fmt(A['dps:Raging Spirits'])} DPS per singolo spirito."})
    if m['id']=='unearth': m['livello']='in uso (liv. 3)'
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2026-12-13-minionpact','data':'2026-12-13','sezione':'gemme',
 'cosa':"Nuovo export (code_minionpact.txt): Raging Spirits + Elemental Armament, Unearth + Minion Pact, Flame Wall + Ignite, Fireball liv. 4, Spirito libero 55. Ricalcolo PoB2 di upgrade e consigli gemme; confronto Minion Pact su ogni abilità; Concentrated Area su Flame Wall con avviso sugli spiriti.",
 'perche':"Nuove gemme equipaggiate da Giuseppe; dubbio di Giuseppe su Minion Pact su Unearth",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(MP),A)
