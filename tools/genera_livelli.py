"""Genera data/livelli.json: vista livello per livello (passivi da PoB2, gemme, consigli delle guide validate)."""
import json,os,sys
B=os.path.dirname(__file__); D=os.path.join(B,'..','data')+'/'
P=json.load(open(sys.argv[1])); REQ=json.load(open(sys.argv[2]))
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[3])}
DATA=sys.argv[4] if len(sys.argv)>4 else '2026-12-12'
stato=json.load(open(D+'stato.json')); LV=stato['personaggio']['livello']
AA='mobalytics-aaron-levelling'; M='maxroll-minion-army-leveling'; CC='conquestcapped-patch-1.0'
names={}
for x in P:
    for c in x['base'] and [] or []: pass
for x in P:
    for k in ['consigliato']+[]:
        pass
# mappa id -> nome da tutti i candidati salvati (ogni nodo di un percorso entro 3 passi è anche candidato)
allc={}
for x in P:
    for k,v in x.get('nomi',{}).items(): allc[int(k)]={'nome':v}
def vals(c):
    return {'vita':c['vita'],'es':c['es'],'res_fuoco':c['res_fuoco'],'res_freddo':c['res_freddo'],'res_fulmine':c['res_fulmine'],'res_caos':c['res_caos'],'dps_spark':round(c['spark'],2),'dps_warrior':round(c['minion'],2),'armatura':c['armatura']}
def opt(c,tag,base):
    if not c: return None
    return {'id':c['id'],'nome':c['nome'],'tipo':c['tipo'],'effetto':c['stats'],'punti':len(c['path']),
            'percorso':c['path'],'primo_nodo':c['path'][-1],'primo_nodo_nome':allc.get(c['path'][-1],{}).get('nome') if c['path'][-1]!=c['id'] else c['nome'],
            'categoria':tag,'dopo':vals(c),'punteggio':{k:round(v,4) for k,v in c['score'].items()}}
# gemme: quando si sbloccano i livelli
req=REQ['Spark']; inv={}
for g,l in req.items(): inv.setdefault(l,[]).append(int(g))
gem_now=[g for grp in stato['gruppi_abilita'] for g in grp['gemme'] if not g['supporto']]
liv3=R.get('gemme-liv3'); att=R.get('attuale')
def gdps(r,n,minion=False):
    for g in r['gruppi']:
        if g['nome']==n: return round(g['minion_dps'] if minion else (g['dps'] or g['dot']),2)
guida={
 8:[('Ricompensa di Clearfell: +10% res. al freddo (prima del boss dell\'Atto 1)','DA GUIDA',[AA],False,'difesa'),
    ('Freythorn: +30 Spirito, poi Skeletal Arsonist','DA GUIDA',[AA],False,'servitori'),
    ('Elemental Weakness sui boss (la maledizione alza il DPS di Spark e Flame Wall)','DA GUIDA',[AA],False,'gemma'),
    ('Controlla il venditore a ogni livello: res. freddo e fulmine, vita','DA GUIDA',[M,AA],True,'equipaggiamento')],
 9:[('Ogham Manor: +20 vita massima','DA GUIDA',[AA],False,'difesa'),('Pain Offering (buff all\'esercito)','DA GUIDA',[AA,M],False,'gemma')],
 10:[('Dopo The King in the Mists (circa liv. 10-13): Raging Spirits','DA VERIFICARE',[M],True,'gemma'),
     ('Hunting Grounds e Ogham Farmlands: punti passivi per il set di armi','DA GUIDA',[AA],False,'passivi')],
 13:[('Fine Atto 1 circa (King in the Mists liv. 10-13 secondo Maxroll): res. al fulmine per il boss dell\'Atto 2','DA GUIDA',[AA,M],True,'equipaggiamento')],
 14:[('Atto 2: Spires of Deshar +10% res. al fulmine; Trial of the Sekhemas per i primi punti ascendenza','DA GUIDA',[AA,M],False,'difesa')],
}
livelli=[]
for x in P:
    l=x['livello']; b=x['base']
    alts=[]; seen={x['consigliato']['id']} if x['consigliato'] else set()
    for k in ('difesa','danno','servitori'):
        c=x['alternative'][k]
        if c and c['id'] not in seen: alts.append(opt(c,k,b)); seen.add(c['id'])
    for c in x.get('migliori',[]):
        if len(alts)>=2: break
        if c['id'] not in seen: alts.append(opt(c,'alternativa',b)); seen.add(c['id'])
    gem=[]
    unl=sorted(g for rl,gs in inv.items() for g in gs if rl==l)
    if l==LV+1:
        nxt=[g for g,rl in req.items() if rl<=l]; top=max(int(g) for g in nxt)
        elenco=', '.join(f"{g['nome']} liv. {g['livello']}" for g in gem_now if g['nome']!='Skeletal Warrior')
        gem.append({'testo':f"Oggi hai {elenco}. Al liv. {l} ogni gemma può salire fino a liv. {top} (richiede liv. {req[str(top)]}).",'affidabilita':'DA VERIFICARE','origine':'dati PoB2 v0.25','dettaglio':None})
        if liv3 and att:
            gem.append({'testo':'Ricalcolo PoB2 con Spark, Flame Wall e Unearth a liv. 3','affidabilita':'DA VERIFICARE','origine':'dati PoB2 v0.25',
                        'dettaglio':{'Spark':[gdps(att,'Spark'),gdps(liv3,'Spark')],'Flame Wall':[gdps(att,'Flame Wall'),gdps(liv3,'Flame Wall')],'Unearth (servitore)':[gdps(att,'Unearth',True),gdps(liv3,'Unearth',True)]}})
        gem.append({'testo':"Skeletal Warrior resta a liv. 2: è concesso dallo scettro, sale solo cambiando scettro.",'affidabilita':'DA VERIFICARE','origine':'dati PoB2 v0.25','dettaglio':None})
    for g in unl:
        gem.append({'testo':f"Da questo livello le gemme possono salire a liv. {g}.",'affidabilita':'DA VERIFICARE','origine':'dati PoB2 v0.25','dettaglio':None})
    livelli.append({'livello':l,'base':vals(b),
      'passivi':{'consigliato':opt(x['consigliato'],'consigliato',b),'alternative':[a for a in alts if a]},
      'gemme':gem,
      'guida':[{'testo':t,'affidabilita':a,'fonti':f,'pre_1_0':p,'tipo':ty} for t,a,f,p,ty in guida.get(l,[])]})
out={'schema':'livelli/v1','aggiornato':DATA,'livello_attuale':LV,
 'metodo':{'passivi':"PoB2 v0.25 senza interfaccia sul tuo albero: per ogni livello valuta i nodi raggiungibili entro 3 punti e misura vita+ES, resistenze, armatura, DPS di Spark e del servitore Skeletal Warrior. Il consigliato pesa la difesa 1 e danno e servitori 0,3 ciascuno, perché la difesa è il tuo punto debole. Ogni livello parte dall'albero con il consigliato del livello prima.",
           'gemme':"Requisiti di livello delle gemme dai dati di gioco in PoB2. Per alzare una gemma serve una Uncut Skill Gem del livello giusto.",
           'guida':"Le guide validate non indicano il livello esatto: i consigli sono collocati al primo livello utile della fascia."},
 'avvisi':["I nodi suggeriti sono calcolati, non presi da una guida: affidabilità DA VERIFICARE finché una fonte validata non li conferma.","Non considerano le ricompense di missione che danno punti passivi extra."],
 'livelli':livelli}
json.dump(out,open(D+'livelli.json','w'),ensure_ascii=False,indent=1)
print('ok',len(livelli))
