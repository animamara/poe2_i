"""Applica i risultati del ricalcolo PoB2 headless (tools/pob2_headless) a data/stato.json e data/piano.json."""
import json,os,sys
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={}
for l in open(sys.argv[1]):
    k,v=l.rstrip('\n').split('\t',1); R[k]=json.loads(v)
DATA=sys.argv[2] if len(sys.argv)>2 else '2026-12-12'
MIN={'Skeletal Warrior','Unearth','Skeletal Arsonist'}
def dps_of(r):
    out={}
    for g in r['gruppi']:
        n=g['nome']
        if n in MIN: v=g['minion_dps']
        elif n=='Incinerate': v=g['dot'] if not g['dps'] else g['dps']
        elif n=='Elemental Weakness': continue
        else: v=g['dps']
        out[n]=None if v is None else round(v,2)
    return out
def vals(r):
    v={'dps:'+k:x for k,x in dps_of(r).items()}
    v.update({'res_fuoco':r['res_fuoco'],'res_freddo':r['res_freddo'],'res_fulmine':r['res_fulmine'],'res_caos':r['res_caos'],
              'vita':r['vita'],'scudo_energia':r['es'],'spirito_libero':r['spirito_libero']})
    return {k:(round(x,2) if isinstance(x,float) else x) for k,x in v.items()}
ORIG='Ricalcolo PoB2 v0.25.0 (albero 1.0) senza interfaccia sul tuo export code_12122026.txt, penalità resistenze Atto 1'
s=json.load(open(D+'stato.json'))
now=dps_of(R['attuale'])
nota={'Flame Wall':'DPS da bruciatura a terra','Spark':None,'Skeletal Warrior':'DPS del servitore','Unearth':'DPS del servitore','Incinerate':'Non ancora nel build','Skeletal Arsonist':'Non ancora nel build'}
s['dps']=[{'nome':n,'tipo':'servitore' if n in MIN else 'abilità','valore':now.get(n),'origine':ORIG if n in now else None,'nota':nota[n]}
          for n in ['Spark','Flame Wall','Incinerate','Skeletal Warrior','Unearth','Skeletal Arsonist']]
s['ricalcolo_pob2']={'versione':'0.25.0','data':DATA,'config':'resistancePenalty = Act 1 (0%)','note':'Con la penalità Atto 1 le resistenze PoB2 coincidono con la schermata (0/0/7/0). Riduzione fisica: PoB2 2%, schermata 52% (definizioni diverse): vale la schermata.'}
s['discrepanze_pob2']=[{'campo':'riduzione_fisica_pct','pob2':2,'gioco':52,'nota':'Vale il valore di gioco'},
  {'campo':'resistenze','pob2':'0 / 0 / 7 / 0 con penalità Atto 1','gioco':'0 / 0 / 7 / 0','nota':'Allineate: il -60 di prima veniva dalla penalità Endgame di default in PoB2'}]
s['difese']={**s['difese'],'res_fuoco':0.0,'res_freddo':0.0,'res_fulmine':7.0}
json.dump(s,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

sv=json.load(open(D+'servitori.json'))
sv['spirito'].update({'usato':round(R['attuale']['spirito']-R['attuale']['spirito_libero']),'libero':round(R['attuale']['spirito_libero']),
  'nota':"Spirito libero da ricalcolo PoB2: lo Skeletal Warrior dello scettro non riserva Spirito secondo PoB2. La schermata di gioco mostra solo il massimo (100): verificalo in gioco."})
for x in sv['servitori']:
    if x['id']=='skeletal-arsonist':
        tot=R['arsonist-subito']; x['spirito']=round(tot['spirito']-tot['spirito_libero']); x['spirito_origine']='PoB2 v0.25 (gemma liv. 2)'
json.dump(sv,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

p=json.load(open(D+'piano.json'))
SPEC={
 'clearfell':('questAct 1ClearfellBeira attivata',None),
 'freythorn':('ricompensa Freythorn attivata + gemma Skeletal Arsonist liv. 2 aggiunta',None),
 'arsonist-subito':('gemma Skeletal Arsonist liv. 2 aggiunta',None),
 'unearth':('nessuna modifica al build: usare di più Unearth non cambia i valori calcolati',None),
 'flamewall-supporti':('supporto Fortress I (Wall Fortress) aggiunto a Flame Wall. Faster Cast I non esiste nei dati PoB2 1.0 e Mobility non cambia il DPS','PoB2 calcola meno DPS con Fortress I: il supporto rende il muro più resistente, non più dannoso.'),
 'incinerate':('gemma Incinerate liv. 2 aggiunta (DPS da bruciatura)',None),
 'elemental-weakness':('gemma Elemental Weakness liv. 2 aggiunta, maledizione applicata al nemico',None)}
NOCALC={'vendor-res':"Serve un oggetto preciso: dimmi o fammi vedere quale pezzo trovi e lo ricalcolo.",
        'runa-res':"Nessuno dei tuoi oggetti ha uno slot runa libero nel codice PoB2: il ricalcolo non è possibile."}
for sc in p['prossimo_livello']['scelte']:
    for o in sc['opzioni']:
        if o['id'] in SPEC:
            what,extra=SPEC[o['id']]
            o['dopo']={'origine':ORIG+': '+what,'data':DATA,'valori':vals(R[o['id']]),'motivo_mancante':None}
            if extra: o['nota_ricalcolo']=extra
        elif o['id'] in NOCALC:
            o['dopo']['motivo_mancante']=NOCALC[o['id']]
# opzioni aggiornate con dati PoB2
for sc in p['prossimo_livello']['scelte']:
    for o in sc['opzioni']:
        if o['id']=='arsonist-subito':
            o['contro']=["Riserva 65 Spirito (PoB2): restano 35 liberi"]
        if o['id']=='incinerate':
            o['contro']=["Nessuna guida validata lo usa con i servitori","A gemma liv. 2 PoB2 lo dà sotto Spark (3,98 contro 5,84 DPS)"]
        if o['id']=='flamewall-supporti':
            o['contro']=["Con Fortress I PoB2 calcola meno DPS di Flame Wall (da 1,18 a 0,71)","Flame Wall resta un danno lento contro i boss"]
        if o['id']=='elemental-weakness':
            o['pro']=["Spark da 5,84 a 8,29 DPS e Flame Wall da 1,18 a 1,67 (PoB2)","Già prevista dalla tua build"]
p['aggiornato']=DATA
p['prossimo_livello']['nota_ricalcolo']='Gemme nuove calcolate a livello 2, come le gemme che hai ora. Il DPS dei servitori è quello di PoB2 per un singolo servitore.'
json.dump(p,open(D+'piano.json','w'),ensure_ascii=False,indent=1)

st=json.load(open(D+'storico.json'))
st['voci'].append({'id':DATA+'-ricalcolo','data':DATA,'sezione':'piano','cosa':'Valori «dopo» delle opzioni del livello 8 ricalcolati con PoB2 senza interfaccia (7 su 9); DPS di Spark, Skeletal Warrior e Unearth ora disponibili','perche':'OK di Giuseppe a far girare PoB2 automaticamente. Penalità resistenze impostata su Atto 1: le resistenze PoB2 ora coincidono con la schermata','fonti':[]})
json.dump(st,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print('ok')
