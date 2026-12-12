"""Genera data/upgrade.json (opzioni per fascia di livelli, valori PoB2) e data/equipaggiamento.json."""
import json,os,sys
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[1])}
DATA=sys.argv[2] if len(sys.argv)>2 else '2026-12-12'
MIN={'Skeletal Warrior','Skeletal Arsonist'}  # Unearth: DPS dell'incantesimo, come in gioco
def vals(r):
    v={}
    for g in r['gruppi']:
        n=g['nome']
        if n=='Elemental Weakness': continue
        x=g['minion_dps'] if n in MIN else (g['dps'] or g['dot'])
        v['dps:'+n]=None if x is None else round(x,2)
    for k,kk in [('vita','vita'),('es','es'),('res_fuoco','res_fuoco'),('res_freddo','res_freddo'),('res_fulmine','res_fulmine'),('res_caos','res_caos'),('spirito_libero','spirito_libero')]:
        v[kk]=round(r[k],2)
    return v
AA='mobalytics-aaron-levelling'; M='maxroll-minion-army-leveling'
def o(id,tipo,titolo,desc,fonti=None,nota=None):
    return {'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R[id])}
fasce=[
 {'id':'f8','livelli':'8-9','gemme_max':3,'titolo':'Livelli 8-9','sottotitolo':'Le gemme possono salire fino a liv. 3 (richiede liv. 6)','opzioni':[
   o('spark3','gemma','Spark a liv. 3','Alza Spark da liv. 2 a liv. 3 con una Uncut Skill Gem liv. 3'),
   o('flame3','gemma','Flame Wall a liv. 3','Alza Flame Wall da liv. 2 a liv. 3'),
   o('unearth3','gemma','Unearth a liv. 3','Alza Unearth da liv. 1 a liv. 3'),
   o('ew3','nuova gemma','Elemental Weakness liv. 3','Nuova maledizione da lanciare sui boss',[AA]),
   o('ars3','nuova gemma','Skeletal Arsonist liv. 3','Nuovo servitore di danno, riserva Spirito',[AA,M]),
   o('p-pure','passivo','Passivo Pure Energy','1 punto: +30% Energy Shield, +10 Intelligenza'),
   o('p-smd','passivo','Passivo Spell and Minion Damage','1 punto: +10% danno incantesimi e servitori')]},
 {'id':'f10','livelli':'10-13','gemme_max':4,'titolo':'Livelli 10-13','sottotitolo':'Le gemme possono salire fino a liv. 4 (richiede liv. 10)','opzioni':[
   o('spark4','gemma','Spark a liv. 4','Alza Spark a liv. 4'),
   o('inc4','nuova gemma','Incinerate liv. 4','Il tuo incantesimo principale previsto',None,'Nessuna guida validata usa Incinerate con i servitori'),
   o('ars4ea','nuova gemma','Skeletal Arsonist liv. 4 + Elemental Armament I','Arsonist con il supporto consigliato dalla guida',[AA],'Serve uno slot di supporto sulla gemma'),
   o('ew4hc','nuova gemma','Elemental Weakness liv. 4 + Heightened Curse','Maledizione rinforzata',[AA],'Serve uno slot di supporto sulla gemma'),
   o('p-practiced','passivo','Passivi verso Practiced Signs','3 punti: Pure Energy, Cast Speed, Practiced Signs'),
   o('p-living','passivo','Passivi verso Living Death','3 punti: Pure Energy, Minion Life, Living Death (vita e rinascita dei servitori)')]},
 {'id':'f14','livelli':'14-17','gemme_max':5,'titolo':'Livelli 14-17','sottotitolo':'Le gemme possono salire fino a liv. 5 (richiede liv. 14)','opzioni':[
   o('spark5','gemma','Spark a liv. 5','Alza Spark a liv. 5'),
   o('inc5','nuova gemma','Incinerate liv. 5','Incinerate a liv. 5',None,'Nessuna guida validata usa Incinerate con i servitori'),
   o('ars5','nuova gemma','Skeletal Arsonist liv. 5','Arsonist a liv. 5',[AA,M]),
   o('p-dampening','passivo','Passivi verso Dampening Shield','3 punti: Pure Energy, soglia stordimento da ES, Dampening Shield')]},
 {'id':'f18','livelli':'18-20','gemme_max':6,'titolo':'Livelli 18-20','sottotitolo':'Le gemme possono salire fino a liv. 6 (richiede liv. 18)','opzioni':[
   o('spark6','gemma','Spark a liv. 6','Alza Spark a liv. 6'),
   o('inc6','nuova gemma','Incinerate liv. 6','Incinerate a liv. 6',None,'Nessuna guida validata usa Incinerate con i servitori'),
   o('ars6','nuova gemma','Skeletal Arsonist liv. 6','Arsonist a liv. 6',[AA,M])]}]
out={'schema':'upgrade/v1','aggiornato':DATA,'attuale':vals(R['attuale']),
 'origine':"Ricalcolo PoB2 (versione dev del 12/12, albero 1.0) sul tuo export delle 14:15 del 12/12, contro un nemico normale senza resistenze: è lo stesso riferimento del DPS mostrato in gioco. Ogni opzione è calcolata da sola rispetto al build attuale.",
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire. Le gemme si trovano esplorando, quindi puoi anticipare o posticipare. Il DPS dei servitori è per un singolo servitore.",
 'fasce':fasce}
json.dump(out,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

eq={'schema':'equipaggiamento/v1','aggiornato':DATA,
 'priorita':[
  {'testo':"Resistenza al freddo prima del boss dell'Atto 1 (oggi 0%)",'perche':'Il boss dell\'Atto 1 fa danni da freddo','fonti':[AA],'affidabilita':'DA GUIDA','pre_1_0':False},
  {'testo':"Resistenza al fulmine prima del boss dell'Atto 2 (oggi 7%)",'perche':'Il boss dell\'Atto 2 fa danni da fulmine','fonti':[AA],'affidabilita':'DA GUIDA','pre_1_0':False},
  {'testo':'Vita massima su ogni pezzo che la può avere','perche':'Il tuo punto debole è la difesa','fonti':[M],'affidabilita':'DA GUIDA','pre_1_0':True},
  {'testo':'Controlla il venditore a ogni livello','perche':'Basi e resistenze economiche durante la campagna','fonti':[M,AA],'affidabilita':'DA GUIDA','pre_1_0':True}],
 'per_slot':[
  {'slot':'Scettro','attuale':'Beryl Rattling Sceptre (Skeletal Warrior liv. 2, +23% vita servitori)','cerca':'+ livello delle gemme servitore, % Spirito aumentato, danno dei servitori','fonti':[M,AA],'pre_1_0':True},
  {'slot':'Focus / scudo','attuale':'Twig Focus (+5 Int, 12 ES)','cerca':'Energy Shield e resistenze; uno scudo dà anche blocco','fonti':[M],'pre_1_0':True},
  {'slot':'Elmo','attuale':'Iron Crown (+18 vita)','cerca':'+ livello dei servitori, vita, resistenze','fonti':[AA],'pre_1_0':False},
  {'slot':'Corazza','attuale':'Rift Carapace (+7% res. fulmine, armatura)','cerca':'Armatura + Energy Shield, vita, resistenze; runa di resistenza se ha uno slot','fonti':[M],'pre_1_0':True},
  {'slot':'Guanti','attuale':'Rope Cuffs (+14 mana, +6 Int)','cerca':'Vita e resistenze','fonti':[M],'pre_1_0':True},
  {'slot':'Stivali','attuale':'Kraken Road (armatura, +8 For)','cerca':'Velocità di movimento, vita, resistenze','fonti':[M],'pre_1_0':True},
  {'slot':'Amuleto e anelli','attuale':'vuoti','cerca':'Resistenze e vita: sono gli slot più facili per chiudere le resistenze; amuleto con + livello servitori','fonti':[AA,M],'pre_1_0':True}],
 'nota':"I valori di un oggetto si possono ricalcolare con PoB2 solo con l'oggetto preciso: mandami una schermata o un export quando ne trovi uno."}
json.dump(eq,open(D+'equipaggiamento.json','w'),ensure_ascii=False,indent=1)
print('ok')
