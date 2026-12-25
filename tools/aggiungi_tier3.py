"""Aggiunge a data/upgrade.json (fascia attuale) e data/priorita.json gli scambi con i supporti tier 3 che Giuseppe ha (Muster, Feeding Frenzy I).
Uso: python3 tools/aggiungi_tier3.py tools/pob2_headless/tier3_liv34.tsv   (righe da ricalcola.lua sugli scambi, un supporto alla volta)"""
import json,sys,os
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[1])}
MIN={'Skeletal Warrior','Raging Spirits','Summon Infernal Hound','Spectre: Plague Harvester','Spectre: Adorned Scarab'}
def vals(r):
    v={}
    for g in r['gruppi']:
        n=g['nome']; x=g['minion_dps'] if n in MIN else (g['dps'] or g['dot']); v['dps:'+n]=None if x is None else round(x,2)
    for k in ('vita','es','res_fuoco','res_freddo','res_fulmine','res_caos'): v[k]=round(r[k],2)
    v['spirito_libero']=None; return v
fmt=lambda v: f"{v:.0f}"
PH='Spectre: Plague Harvester'; RS='Raging Spirits'
a=vals(R['attuale']); m=vals(R['mu_Spectre_Plague_Harvester_Minion_Splash_I']); f=vals(R['ff_Raging_Spirits_Prolonged_Duration_I'])
due=round(m['dps:'+PH]/1.21*1.14,1)
OPZ=[
 {'id':'ph_muster','tipo':'supporto','titolo':'Plague Harvester: Muster al posto di Minion Splash I',
  'descrizione':f"Muster (Int, tier 3, ce l'hai): +7% danno per ogni tipo di servitore non morto permanente. DPS {fmt(a['dps:'+PH])} → {fmt(m['dps:'+PH])}, Elemental Army resta",
  'fonti':[],'nota':f"PoB2 conta 3 tipi (Skeletal Warrior, Raging Spirits, spettri). DA VERIFICARE: il gioco conta i servitori che rinascono; se i Raging Spirits, che sono a tempo, non contano, i tipi sono 2 e il DPS circa {fmt(due)}. Se invece i due spettri contano separati, sale. Libera uno slot di Forza.",'dopo':m},
 {'id':'rs_ff','tipo':'supporto','titolo':'Raging Spirits: Feeding Frenzy I al posto di Prolonged Duration I',
  'descrizione':f"Feeding Frenzy I (Int, tier 3, ce l'hai): +30% danno, +20% danno subito. DPS per spirito {fmt(a['dps:'+RS])} → {fmt(f['dps:'+RS])}",
  'fonti':[],'nota':"Il danno subito in più non pesa: gli spiriti durano poco. DA VERIFICARE: senza Prolonged Duration durano meno, quindi potresti averne meno insieme. Libera uno slot di Forza. Mai sui tank (Plague Harvester, Scarab).",'dopo':f}]
up=json.load(open(D+'upgrade.json')); fa=up['fasce'][0]
fa['opzioni']=[o for o in fa['opzioni'] if o['id'] not in ('ph_muster','rs_ff')]
i=next((j for j,o in enumerate(fa['opzioni']) if o['id']=='spark_cd'),0)
fa['opzioni'][i:i]=OPZ
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)
P=json.load(open(D+'priorita.json')); V=P['voci']
V['ph_muster']={'classe':2,'n':1,'servitore':'spectre','perche':"Hai già la gemma: il Plague Harvester fa più danno senza perdere difesa (Elemental Army resta). DA VERIFICARE quanti tipi di servitori conta il gioco."}
V['rs_ff']={'classe':3,'n':1,'servitore':'rs','perche':"Hai già la gemma: sugli spiriti, che durano poco, il danno subito in più non conta. Feeding Frenzy non va sui tank."}
json.dump(P,open(D+'priorita.json','w'),ensure_ascii=False,indent=1)
print(a['dps:'+PH],m['dps:'+PH],due,a['dps:'+RS],f['dps:'+RS])
