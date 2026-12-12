"""data/upgrade.json dal build liv. 15 (export 12/12 23:27). Uso: genera_upgrade_v2.py upgrade_liv15.tsv"""
import json,os,sys
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[1]) if l.split('\t',1)[1].strip()}
MIN={'Skeletal Warrior','Skeletal Arsonist','Raging Spirits'}
def vals(r):
    v={}
    for g in r['gruppi']:
        n=g['nome']; x=g['minion_dps'] if n in MIN else (g['dps'] or g['dot'])
        v['dps:'+n]=None if x is None else round(x,2)
    for k in ('vita','es','res_fuoco','res_freddo','res_fulmine','res_caos','spirito_libero'): v[k]=round(r[k],2)
    return v
AA='mobalytics-aaron-levelling'; M='maxroll-minion-army-leveling'; OL='outputlag-best-minion-1.0'
def o(id,tipo,titolo,desc,fonti=None,nota=None): return {'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R[id])}
gem=lambda L,req:[o(f'fireball{L}','gemma',f'Fireball a liv. {L}',f'Alza Fireball a liv. {L} (oggi 3)' if L==5 else f'Alza Fireball a liv. {L}'),
  o(f'spark{L}','gemma',f'Spark a liv. {L}',f'Alza Spark a liv. {L} (oggi 4)' if L==5 else f'Alza Spark a liv. {L}'),
  o(f'arsonist{L}','gemma',f'Skeletal Arsonist a liv. {L}',f'Alza Arsonist a liv. {L}',[AA,M]),
  o(f'unearth{L}','gemma',f'Unearth a liv. {L}',f'Alza Unearth a liv. {L}'),
  o(f'wall{L}','gemma',f'Flame Wall a liv. {L}',f'Alza Flame Wall a liv. {L}'),
  o(f'rs{L}','nuova gemma',f'Raging Spirits liv. {L}','Nuovo servitore di danno, 30 Spirito (DPS per singolo spirito)',[M,OL],'Le fonti su Raging Spirits sono pre-1.0 o da verificare')]
fasce=[
 {'id':'f15','livelli':'15-17','gemme_max':5,'titolo':'Livelli 15-17','sottotitolo':'Le gemme possono salire fino a liv. 5 (richiede liv. 14): ce l\'hai già','opzioni':
   gem(5,14)+[o('rs4','nuova gemma','Raging Spirits liv. 4','Subito, con una gemma grezza liv. 4: 30 Spirito',[M,OL],'Le fonti su Raging Spirits sono pre-1.0 o da verificare'),
   o('p-es','passivo','Passivo Energy Shield','1 punto: +15% Energy Shield massimo'),
   o('p-smd','passivo','Passivo Spell and Minion Damage','1 punto: +8% danno incantesimi e servitori'),
   o('p-potd','passivo','Passivo Power of the Dead','2 punti: servitori +20% danno e +4% velocità')]},
 {'id':'f18','livelli':'18-21','gemme_max':6,'titolo':'Livelli 18-21','sottotitolo':'Le gemme possono salire fino a liv. 6 (richiede liv. 18)','opzioni':gem(6,18)+[o('p-es2','passivo','Due passivi Energy Shield','2 punti: +15% e +15% Energy Shield massimo')]},
 {'id':'f22','livelli':'22-25','gemme_max':7,'titolo':'Livelli 22-25','sottotitolo':'Le gemme possono salire fino a liv. 7 (richiede liv. 22)','opzioni':gem(7,22)}]
for f in fasce:
    for op in f['opzioni']:
        if op['id'].startswith('rs'): op['pre_1_0']=True
out={'schema':'upgrade/v2','aggiornato':'2026-12-12','attuale':vals(R['attuale']),
 'origine':"Ricalcolo PoB2 (dev 12/12, albero 1.0) sul tuo export delle 23:27 (liv. 15, scettro Honour Crack), nemico senza resistenze, penalità resistenze Atto 1. Ogni opzione è calcolata da sola rispetto al build attuale.",
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire; le gemme si trovano esplorando. Il DPS dei servitori è per un singolo servitore.",
 'gioco':{'origine':'nessuno screenshot al liv. 15','nota':"Nessuno screenshot al liv. 15: i DPS sono di PoB2. Al liv. 7 Spark tornava con il gioco, Flame Wall e Unearth erano più bassi in PoB2."},
 'fasce':fasce}
json.dump(out,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1); print('ok')
