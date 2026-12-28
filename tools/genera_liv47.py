"""Aggiorna data/*.json al liv. 47 (28/12: Adorned Miscreation al posto dello Scarab, Vaal Guard granatieri, Skeletal Arsonist tolti; Hound e Demon Magus 12, Raging Spirits 11).
Uso: genera_liv47.py tools/pob2_headless/upgrade_liv47.tsv stato_export.json ehp_liv47.json  (ATTENZIONE: appende a storico.json)"""
import json,os,sys
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[1]) if l.split('\t',1)[1].strip()}
NEW=json.load(open(sys.argv[2])); EHP=json.load(open(sys.argv[3]))
n0=lambda v: f"{v:,.0f}".replace(',','.')
MIN={'Skeletal Warrior','Skeletal Arsonist','Raging Spirits','Summon Infernal Hound','Spectre: Plague Harvester','Spectre: Adorned Miscreation','Spectre: Vaal Guard','Spectre: Adorned Scarab'}
HO='Summon Infernal Hound'; SP='Spectre: Plague Harvester'; SC='Spectre: Adorned Miscreation'; VG='Spectre: Vaal Guard'
def vals(r):
    v={}
    for g in r['gruppi']:
        n=g['nome']
        if n in ('','Elemental Weakness','Demon Magus'): continue
        x=g['minion_dps'] if n in MIN else (g['dps'] or g['dot'])
        v['dps:'+n]=None if x is None else round(x,2)
    for k in ('vita','es','res_fuoco','res_freddo','res_fulmine','res_caos','spirito_libero'): v[k]=round(r[k],2)
    return v
PSL0=R['attuale']['spirito_libero']
A=vals(R['attuale']); d=lambda k,n: vals(R[k])['dps:'+n]
FB_HIT=[g['dps']-g['dot'] for g in R['attuale']['gruppi'] if g['nome']=='Fireball'][0]
fmt=lambda v: f"{v:.1f}".replace('.',',')
OL='outputlag-witch-class-1.0'; AA='mobalytics-aaron-levelling'
DPSN=['Spark','Fireball','Incinerate','Flame Wall','Raging Spirits','Skeletal Warrior',HO,SP,SC,VG]
GIOCO={'dps:'+n:None for n in DPSN}
SPARK_MURO=d('spark_senza_muro','Spark')
ORIG=("Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 28/12 (liv. 47): nemico senza resistenze, penalità resistenze Atto 3 (-20%, come nel tuo PoB2), "
      "Spark liv. 10 principale (Rapid Casting I + Pierce I + Projectile Acceleration) con i proiettili che attraversano Flame Wall liv. 10 (Prolonged Duration I + Magnified Area I), Fireball liv. 9 (Controlled Destruction + Considered Casting + Unleash), "
      "Incinerate liv. 9 (Considered Casting + Searing Flame II), Raging Spirits liv. 11 (Elemental Armament II + Feeding Frenzy I), spettri Plague Harvester liv. 10 (Brutality II + Minion Splash I + Elemental Army), Adorned Miscreation liv. 9 (Rapid Attacks I + Elemental Armament II + Brutality II) e Vaal Guard granatiere liv. 9 (Multishot II + Elemental Armament I + Feeding Frenzy I, DPS della granata esplosiva), Infernal Hound liv. 12 (Elemental Army + Magnified Area I + Meat Shield II), Havoc Visor con +2 ai servitori. "
      "Demon Magus liv. 12 con Elemental Weakness 9, Living Bomb 9 ed Ember Fusillade 9: PoB2 0.28 non calcola il suo danno, ma applica la maledizione a tutti i nemici. Incinerate: PoB2 calcola solo il danno nel tempo (bruciatura e ignite). Ogni opzione è calcolata da sola rispetto al build attuale.")
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R.get(id,R['attuale']))}
    x['dopo']['spirito_libero']=None
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':9,'Spark':10,'Elemental Weakness':9,'Flame Wall':10,'Raging Spirits':11,'Skeletal Warrior':6,SP:10,SC:9,VG:9,HO:12,'Incinerate':9}
WALL_NOTA="Alzare Flame Wall aumenta anche il danno che il muro aggiunge ai proiettili di Spark e Fireball che lo attraversano."
SPEC_LIV="Lo Spirito dello spettro dipende dal mostro (84 per Plague Harvester), non dal livello della gemma."
def gem(L):
    out=[]
    for n,k,nm,f in [(SP,'spectre','Spectre: Plague Harvester',[]),(SC,'misc','Spectre: Adorned Miscreation',[]),(VG,'vg','Spectre: Vaal Guard',[]),('Spark','spark','Spark',[]),('Flame Wall','wall','Flame Wall',[]),('Fireball','fireball','Fireball',[]),('Elemental Weakness','ew','Elemental Weakness',[]),
                     ('Raging Spirits','rs','Raging Spirits',[OL]),('Skeletal Warrior','warrior','Skeletal Warrior',[]),('Incinerate','inc','Incinerate',[])]:
        if OGGI[n]>=L: continue
        out.append(o(f'{k}{L}','gemma',f'{nm} a liv. {L}',f'Alza {nm} a liv. {L} (oggi {OGGI[n]} nell\'export)'+({10:' con una gemma grezza X',11:' con una gemma grezza XI',12:' con una gemma grezza XII'}.get(L,'')),f,
          {'rs':'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi','arsonist':'Il costo in Spirito cambia con il livello: verifica in gioco','wall':WALL_NOTA,'spectre':SPEC_LIV,'misc':'Lo Spirito dello spettro dipende dal mostro (71 in PoB2 per Adorned Miscreation), non dal livello della gemma.','vg':'Lo Spirito dello spettro dipende dal mostro (50 in PoB2 per Vaal Guard), non dal livello della gemma. DPS della granata esplosiva.',
           'warrior':'Lo scettro dà Skeletal Warrior a un livello fisso: alzi solo se usi una gemma tua.','hound':"Infernal Hound viene dall'ascendenza: sale con il livello del personaggio e con i bonus ai servitori. PoB2 calcola solo il colpo."}.get(k), pre=(k=='rs')))
    return out
CA_NOTA=("Concentrated Area dimezza l'area del muro: è più facile mancarlo con i proiettili e Raging Spirits può evocare meno spiriti. PoB2 non cambia il bonus ai proiettili. DA VERIFICARE in gioco.")
SP0=A['dps:'+SP]; SC0=A['dps:'+SC]; VG0=A['dps:'+VG]
I0=A['dps:Incinerate']
INC_NOTA="PoB2 calcola solo il danno nel tempo di Incinerate (bruciatura e ignite): DA VERIFICARE in gioco."
CAST="Terzo castone (Lesser Jeweller's Orb): aggiungi un supporto senza togliere quelli che hai."
E=lambda k: n0(EHP[k]['ehp'])
H0=A['dps:'+HO]
fasce=[
 {'id':'f46','livelli':'46-50','gemme_max':12,'titolo':'Livelli 46-50 (adesso, liv. 47)','sottotitolo':"Le gemme possono salire fino a liv. 12 (richiede liv. 46): servono gemme grezze X, XI o XII.",'opzioni':
   [o('p-es1','passivo','Energy Shield 15% (1 punto)',"Il nodo Energy Shield 15% accanto a quelli presi",[],None),
    o('p-es2','passivo','Energy Shield 15% ×2 (2 punti)',"I 2 nodi Energy Shield 15% accanto a quelli presi",[],None),
    o('p-melding','passivo','Melding (2 punti)',"Energy Shield 15% e Melding (+40% Energy Shield, -10% mana massimo)",[],"Mana massimo −10%, rigenerazione 52,9 → 47,7 al secondo (PoB2): resta sopra il consumo di Spark."),
    o('p-smd2','passivo','Emboldening Lead, danno di servitori e incantesimi (3 punti)',"2× Spell and Minion Damage (10%) e Emboldening Lead (servitori +30% danno se hai colpito di recente)",[],"PoB2 considera che tu abbia colpito di recente."),
    o('p-recoup','passivo','Taut Flesh (3 punti)',"Taut Flesh (20% del danno fisico subito recuperato come vita) e 2 nodi Life Recoup",[],"PoB2 non calcola il recupero di vita: il guadagno vero non si vede nei numeri."),
    dict(o('ph_muster','supporto','Plague Harvester: Muster al posto di Minion Splash I',f"Muster (Int, tier 3, ce l'hai): +7% danno per ogni tipo di servitore non morto permanente. DPS {fmt(SP0)} → {fmt(d('ph_muster',SP))}, Elemental Army resta",[],"PoB2 conta 3 tipi (Skeletal Warrior, Raging Spirits, spettri). DA VERIFICARE: se il gioco non conta i Raging Spirits il guadagno è circa due terzi."),castone=None),
    o('inc_sf_wild','supporto','Incinerate: Wildfire al posto di Searing Flame II',f"Incinerate {fmt(I0)} → {fmt(d('inc_sf_wild','Incinerate'))}",[],INC_NOTA),
    o('inc_sf_burg','supporto','Incinerate: Burgeon I al posto di Searing Flame II',f"Incinerate {fmt(I0)} → {fmt(d('inc_sf_burg','Incinerate'))}",[],INC_NOTA),
    o('inc_cc_wild','supporto','Incinerate: Wildfire al posto di Considered Casting',f"Incinerate {fmt(I0)} → {fmt(d('inc_cc_wild','Incinerate'))}",[],INC_NOTA),
    o('inc_cc_burg','supporto','Incinerate: Burgeon I al posto di Considered Casting',f"Incinerate {fmt(I0)} → {fmt(d('inc_cc_burg','Incinerate'))}",[],INC_NOTA),
    dict(o('inc_3_wild','supporto','3° castone Incinerate: Wildfire',f"Aggiunge Wildfire: {fmt(I0)} → {fmt(d('inc_3_wild','Incinerate'))}",[],CAST),castone={'gemma':'incinerate','supporto':'Wildfire','attr':'int'}),
    dict(o('inc_3_fa','supporto','3° castone Incinerate: Fire Attunement',f"Aggiunge Fire Attunement (Forza): {fmt(I0)} → {fmt(d('inc_3_fa','Incinerate'))}",[],CAST),castone={'gemma':'incinerate','supporto':'Fire Attunement','attr':'str'}),
    o('vg_ff_army','supporto','Vaal Guard: Elemental Army al posto di Feeding Frenzy I',f"Vita effettiva {E('attuale_vg')} → {E('vg_ff_army')}, DPS {fmt(VG0)} → {fmt(d('vg_ff_army',VG))}",[],"È il servitore più fragile: Elemental Army gli dà le resistenze."),
    o('vg_ff_ms','supporto','Vaal Guard: Meat Shield I al posto di Feeding Frenzy I',f"Vita effettiva {E('attuale_vg')} → {E('vg_ff_ms')}, DPS {fmt(VG0)} → {fmt(d('vg_ff_ms',VG))}",[],None),
    o('vg_ea_fa','supporto','Vaal Guard: Fire Attunement al posto di Elemental Armament I',f"Fire Attunement (Forza): {fmt(VG0)} → {fmt(d('vg_ea_fa',VG))}",[],None),
    o('vg_tolto','gemma','Vaal Guard: toglierlo',f"Libera 50 Spirito (PoB2: libero {n0(PSL0)} → {n0(R['vg_tolto']['spirito_libero'])}); oggi fa {fmt(VG0)} DPS",[],"Lo Spirito vero lo vedi in gioco."),
    o('hound_ms1','supporto','Infernal Hound: Meat Shield I al posto di Meat Shield II',f"DPS del colpo {fmt(H0)} → {fmt(d('hound_ms1',HO))}, vita effettiva {E('attuale_ho')} → {E('hound_ms1')}",[],None),
    dict(o('hound_ms_brut2','supporto','Infernal Hound: Brutality II al posto di Meat Shield II',f"Brutality II (Forza, tier 2): DPS del colpo {fmt(H0)} → {fmt(d('hound_ms_brut2',HO))}, ma vita effettiva {E('attuale_ho')} → {E('hound_ms_brut2')}",[],"Meat Shield II lo tiene vivo: tienilo se il segugio moriva spesso."),castone=None),
    o('misc_la','supporto','Adorned Miscreation: Lightning Attunement al posto di Brutality II',f"Lightning Attunement (Destrezza, tier 1): {fmt(SC0)} → {fmt(d('misc_la',SC))}",[],"Più danno di Brutality II in PoB2, ma chiede uno slot di Destrezza invece di uno di Forza."),
    o('misc_muster','supporto','Adorned Miscreation: Muster al posto di Elemental Armament II',f"{fmt(SC0)} → {fmt(d('misc_muster',SC))}",[],"Muster ce l'hai una volta sola: rende di più sul Plague Harvester."),
    o('misc_army','supporto','Adorned Miscreation: Elemental Army al posto di Brutality II',f"Vita effettiva {E('attuale_mi')} → {E('misc_army')}, DPS {fmt(SC0)} → {fmt(d('misc_army',SC))}",[],"Solo se la Miscreation inizia a morire."),
    o('spark_mp','supporto','Spark: Minion Pact I al posto di Pierce I',f"{fmt(A['dps:Spark'])} → {fmt(d('spark_mp','Spark'))}, ma a ogni lancio un servitore perde vita",[],"L'hai tolto tu (26/12): ha senso solo se i servitori reggono."),
    o('spark_cd','supporto','Spark: Controlled Destruction al posto di Projectile Acceleration',f"Controlled Destruction: {fmt(A['dps:Spark'])} → {fmt(d('spark_cd','Spark'))} ma Spark non fa più critici",[],None),
    o('fireball_fa','supporto','Fireball: Fire Attunement al posto di Unleash',f"{fmt(A['dps:Fireball'])} → {fmt(d('fireball_fa','Fireball'))} e il costo in mana torna normale",[],"Unleash costa il 50% di mana in più."),
    o('fw_ignite2','supporto','Flame Wall: Ignite II al posto di Magnified Area I',f"Muro {fmt(A['dps:Flame Wall'])} → {fmt(d('fw_ignite2','Flame Wall'))}",[],"Magnified Area allarga il muro: più facile farci passare Spark e Fireball. PoB2 non lo misura."),
    o('ph_ms','supporto','Plague Harvester: Meat Shield I al posto di Elemental Army',f"Vita effettiva {E('attuale_ph')} → {E('ph_ms')}, DPS {fmt(SP0)} → {fmt(d('ph_ms',SP))}",[],"Elemental Army gli dà le resistenze; Meat Shield più vita ma molto meno danno."),
    o('ph_rapid','supporto','Plague Harvester: Rapid Attacks I al posto di Elemental Army',f"Rapid Attacks I (Destrezza, tier 1): {fmt(SP0)} → {fmt(d('ph_rapid',SP))}, ma perde le resistenze di Elemental Army",[],None),
    dict(o('rs_fa','supporto','3° castone Raging Spirits: Fire Attunement','Aggiunge Fire Attunement (Forza, tier 1): +25% del danno come fuoco',[],CAST),castone={'gemma':'rs','supporto':'Fire Attunement','attr':'str'}),
    dict(o('wall_cc','supporto','3° castone Flame Wall: Considered Casting','Aggiunge Considered Casting (Int, tier 2): alza il danno del muro, non quello che il muro aggiunge ai proiettili',[],CAST),castone={'gemma':'flamewall','supporto':'Considered Casting','attr':'int'}),
    o('fw_ignite_ca','supporto','Flame Wall: Concentrated Area al posto di Prolonged Duration','Tieni Magnified Area I, togli Prolonged Duration I, metti Concentrated Area',[],CA_NOTA)]+gem(10)+gem(11)+gem(12)},
 {'id':'f51','livelli':'51-55','gemme_max':13,'titolo':'Livelli 51-55','sottotitolo':'Le gemme possono salire fino a liv. 13 (richiede liv. 52)','opzioni':gem(13)}]
for x in fasce[0]['opzioni']:
    if x.get('castone',1) is None: x.pop('castone')
up=json.load(open(D+'upgrade.json'))
PSL=A['spirito_libero']; A['spirito_libero']=None
up.update({'schema':'upgrade/v2','aggiornato':'2026-12-26','attuale':A,'origine':ORIG+f" Spirito libero: PoB2 dice {PSL:.0f} (conta lo spettro, 84, ma non gli Skeletal Warrior): l'app lo ricalcola dalla Configurazione.",'fasce':fasce,
 'gioco':dict(GIOCO,origine='nessuno screenshot dei DPS dopo il 18/12 (liv. 18): i DPS mostrati sono solo PoB2',
   nota=f"Solo PoB2 (nessuno screenshot nuovo). Spark {fmt(A['dps:Spark'])} con i proiettili che attraversano Flame Wall, {fmt(SPARK_MURO)} senza muro."),
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire. Il DPS dei servitori è per un singolo servitore."})
for f in up['fasce']: f.pop('atto',None); f.pop('togli',None); f.pop('aggiungi',None)
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

H0=A['dps:'+HO]; hd=lambda k: d(k,HO)
MP={'Spark':(A['dps:Spark'],d('spark_mp','Spark'))}
HOUND_TAB={'testo':"Infernal Hound: supporti provati in PoB2 (DPS del colpo di un segugio)",'righe':[
 {'caso':'Oggi: Elemental Army + Magnified Area I + Meat Shield II','dps':round(H0,1)},
 {'caso':'Meat Shield I al posto di Meat Shield II','dps':round(hd('hound_ms1'),1)},
 {'caso':'Senza Meat Shield','dps':round(hd('hound_senza_ms'),1)},
 {'caso':'Brutality II al posto di Meat Shield II','dps':round(hd('hound_ms_brut2'),1)},
 {'caso':'Searing Flame I al posto di Meat Shield II','dps':round(hd('hound_ms_sf1'),1)}]}
SPEC_TAB={'testo':"Spettro Plague Harvester: supporti provati in PoB2 al posto di Minion Splash I (bersaglio singolo)",'righe':[
 {'caso':'Oggi: Brutality II + Minion Splash I + Elemental Army','dps':round(SP0,1)},
 {'caso':'Muster al posto di Minion Splash','dps':round(d('ph_muster',SP),1)},
 {'caso':'Spettro liv. 11','dps':round(d('spectre11',SP),1)},
 {'caso':'Spettro liv. 12','dps':round(d('spectre12',SP),1)}]}
GC={x['nome']:x for x in json.load(open(D+'gemme_catalogo.json'))['gemme']}
DM_SCELTE0=[('Ember Fusillade','fuoco, costa poco'),('Firestorm','fuoco, gemma grezza XI'),('Living Bomb','fuoco'),('Fireball','fuoco, serve una seconda gemma'),('Ball Lightning','fulmine, gemma grezza XI'),('Arc','fulmine'),('Elemental Weakness','maledizione: la lancia lui, tu risparmi il lancio')]
def _dm(n,perche):
    x=GC[n]; lv=GC[n]['richiede'].index(41) if 41 in GC[n]['richiede'] else 4
    dps=(x.get('dps') or [None]*8)[lv]; m=(x.get('mana') or [None]*8)[lv]
    return {'caso':f"{n} (liv. 11, tier {x['tier']}): {perche}; mana a lancio {fmt(m/2) if m else '?'} pagato da te",'dps':round(dps,1) if dps else None}
DM_TAB={'testo':"Demon Magus: incantesimi da fargli lanciare, in ordine per la tua build (fuoco, poi fulmine). DPS PoB2 se lo lanciassi tu, gemma liv. 11 senza supporti: il suo danno vero PoB2 non lo calcola",'righe':None}
ID=lambda k: round(d(k,'Incinerate'),1)
INC_TAB={'testo':"Incinerate: supporti provati in PoB2 (danno nel tempo: bruciatura e ignite)",'righe':[
 {'caso':'Oggi: Considered Casting + Searing Flame II','dps':round(I0,1)},
 {'caso':'Wildfire al posto di Considered Casting','dps':ID('inc_cc_wild')},
 {'caso':'Burgeon I al posto di Considered Casting','dps':ID('inc_cc_burg')},
 {'caso':'Wildfire al posto di Searing Flame II','dps':ID('inc_sf_wild')},
 {'caso':'Burgeon I al posto di Searing Flame II','dps':ID('inc_sf_burg')},
 {'caso':'Wildfire + Burgeon I','dps':ID('inc_wild_burg')},
 {'caso':'Senza Considered Casting','dps':ID('inc_senza_cc')},
 {'caso':'Senza Searing Flame II','dps':ID('inc_senza_sf')},
 {'caso':'3° castone: + Wildfire','dps':ID('inc_3_wild')},
 {'caso':'3° castone: + Burgeon I','dps':ID('inc_3_burg')},
 {'caso':'3° castone: + Fire Attunement','dps':ID('inc_3_fa')}]}
DM_SCELTE=[('Ember Fusillade','fuoco, costa poco: già montato'),('Living Bomb','fuoco: già montato'),('Elemental Weakness','maledizione: già montata, tu risparmi il lancio'),('Firestorm','fuoco, gemma grezza XI'),('Fireball','fuoco, serve una seconda gemma'),('Ball Lightning','fulmine, gemma grezza XI'),('Arc','fulmine')]
DM_TAB['righe']=[_dm(n,p) for n,p in DM_SCELTE]
DM_TAB['testo']="Demon Magus: incantesimi per la tua build (fuoco, poi fulmine), prima quelli che hai già. DPS PoB2 se li lanciassi tu, gemma liv. 11 senza supporti: il suo danno vero PoB2 non lo calcola"
VD=lambda k: round(d(k,VG),1)
VG_TAB={'testo':"Vaal Guard granatiere: supporti provati in PoB2 (DPS della granata esplosiva)",'righe':[
 {'caso':'Oggi: Multishot II + Elemental Armament I + Feeding Frenzy I','dps':round(VG0,1)},
 {'caso':'Multishot I al posto di Multishot II','dps':VD('vg_ms2_ms1')},
 {'caso':'Senza Multishot II (PoB2 conta una sola granata)','dps':VD('vg_senza_ms2')},
 {'caso':'Fire Attunement al posto di Elemental Armament I','dps':VD('vg_ea_fa')},
 {'caso':'Elemental Army al posto di Feeding Frenzy I','dps':VD('vg_ff_army')},
 {'caso':'Meat Shield I al posto di Feeding Frenzy I','dps':VD('vg_ff_ms')},
 {'caso':'Senza Feeding Frenzy I','dps':VD('vg_senza_ff')},
 {'caso':'Spectre liv. 10','dps':VD('vg10')}]}
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,prima,dopo,perche,costo,chiave=None,**kw):
    x={'gemma':gemma,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':prima,'dps_pob2_dopo':dopo,
       'chiave_gioco':'dps:'+(chiave or gemma),'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
PA=(A['dps:Spark']/d('spark_senza_pa','Spark')-1)*100; UL=(A['dps:Fireball']/d('fireball_senza_unleash','Fireball')-1)*100
G.update({'schema':'gemme/v3','aggiornato':'2026-12-26','stima_gioco':False,
 'origine':"Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 28/12 (liv. 47), Atto 3, nemico senza resistenze, Spark attraverso Flame Wall.",
 'capacita':{'testo':"Capacità supporti: con il Topaz Ring hai 4 slot Destrezza (Giuseppe, 22/12); Forza e Intelligenza dall'ultimo dato inserito. Aggiornale in Configurazione. Intelligenza 82 (PoB2). Consiglio supporti di tier 1-2 e i tier 3 che hai (Muster, Feeding Frenzy I)."},
 'avviso':"Infernal Hound: PoB2 0.28 calcola solo il colpo del segugio. Non conta l'aura che incendia i nemici vicini né l'esplosione a comando. I consigli sui suoi supporti sono quindi DA VERIFICARE in gioco.",
 'consigli':[
  c('Infernal Hound','Prima linea + debuff (ascendenza Loyal Hellhound)',['Elemental Army','Magnified Area I','Meat Shield II'],[],[],H0,H0,
    f"Liv. 12. Meat Shield II: vita effettiva {E('hound_senza_ms')} → {E('attuale_ho')} (con Meat Shield I {E('hound_ms1')}), ma il colpo scende da {fmt(hd('hound_senza_ms'))} a {fmt(H0)}. Se il segugio non muore più spesso, Brutality II al suo posto lo porta a {fmt(hd('hound_ms_brut2'))}. I castoni si sbloccano salendo di livello, non con gli orb.",
    "Spirito: PoB2 0.28 non gli assegna un costo, verifica in gioco",chiave=HO,tabella=HOUND_TAB),
  c('Plague Harvester (spettro)','Aggro, prima linea (Bind Spectre)',['Brutality II','Minion Splash I','Elemental Army'],['Minion Splash I'],['Muster'],SP0,d('ph_muster',SP),
    f"Liv. 10 fatto. Muster (tier 3, ce l'hai) al posto di Minion Splash I: {fmt(SP0)} → {fmt(d('ph_muster',SP))}, vita effettiva invariata ({E('attuale_ph')}). DA VERIFICARE quanti tipi di servitori conta il gioco.",
    "84 Spirito (confermato in gioco)",chiave=SP,tabella=SPEC_TAB,prossimo_passo=f"Spectre liv. 11: {fmt(SP0)} → {fmt(d('spectre11',SP))} DPS PoB2."),
  c('Adorned Miscreation (spettro)','Prima linea con il Plague Harvester (al posto dello Scarab)',['Rapid Attacks I','Elemental Armament II','Brutality II'],[],[],SC0,SC0,
    f"Con i supporti che aveva lo Scarab. Rispetto allo Scarab (PoB2, liv. 47): DPS {fmt(d('vecchia','Spectre: Adorned Scarab'))} → {fmt(SC0)}, vita effettiva {E('vecchia_sc')} → {E('attuale_mi')}, Spirito 58 (in gioco) → 71 (PoB2). Gemma liv. 10: {fmt(d('misc10',SC))}.",
    "71 Spirito in PoB2: verifica in gioco",chiave=SC,prossimo_passo=f"Spectre liv. 10 (gemma grezza X): {fmt(SC0)} → {fmt(d('misc10',SC))} DPS PoB2."),
  c('Vaal Guard granatiere (spettro)','Dalle retrovie: lancia granate',['Multishot II','Elemental Armament I','Feeding Frenzy I'],['Elemental Armament I'],['Fire Attunement'],VG0,d('vg_ea_fa',VG),
    f"PoB2 calcola la granata esplosiva: {fmt(VG0)} DPS, il servitore che fa più danno. È anche il più fragile: vita effettiva {E('attuale_vg')}. Fire Attunement al posto di Elemental Armament I (stessa Forza, tier 1) lo porta a {fmt(d('vg_ea_fa',VG))}. Senza Feeding Frenzy I scende a {fmt(d('vg_senza_ff',VG))}: qui va bene, non è un tank. Multishot II: PoB2 conta una sola granata a segno, quindi non misura il guadagno di lanciarne di più (senza, PoB2 dice {fmt(d('vg_senza_ms2',VG))}): tienilo.",
    "50 Spirito in PoB2 (32 per le guide): verifica in gioco",chiave=VG,tabella=VG_TAB,prossimo_passo=f"Spectre liv. 10 (gemma grezza X): {fmt(VG0)} → {fmt(d('vg10',VG))} DPS PoB2."),
  c('Spark','Abilità principale (attraverso Flame Wall), lancio frequente con critici',['Rapid Casting I','Pierce I','Projectile Acceleration'],[],[],A['dps:Spark'],A['dps:Spark'],
    f"Liv. 10. Tieni i critici (scelta tua, 26/12): niente Controlled Destruction. Passare attraverso Flame Wall lo porta da {fmt(SPARK_MURO)} a {fmt(A['dps:Spark'])}.",
    "mana a lancio",prossimo_passo=f"Spark liv. 11: {fmt(A['dps:Spark'])} → {fmt(d('spark11','Spark'))} DPS PoB2."),
  c('Flame Wall','Muro: rinforza Spark e Fireball, evoca spiriti',['Prolonged Duration I','Magnified Area I'],[],[],A['dps:Flame Wall'],d('wall10','Flame Wall'),
    f"Flame Wall liv. 10 porta anche Spark {fmt(A['dps:Spark'])} → {fmt(d('wall10','Spark'))} e Fireball {fmt(A['dps:Fireball'])} → {fmt(d('wall10','Fireball'))}.",
    "mana a lancio",prossimo_passo=f"Flame Wall liv. 10 (gemma grezza X): muro {fmt(A['dps:Flame Wall'])} → {fmt(d('wall10','Flame Wall'))}."),
  c('Fireball','Boss e situazioni difficili, lancio lento',['Controlled Destruction','Considered Casting','Unleash'],[],[],A['dps:Fireball'],A['dps:Fireball'],
    f"Considered Casting montato. Unleash vale +{fmt(UL)}% ma costa il 50% di mana in più: Fire Attunement al suo posto {fmt(d('fireball_fa','Fireball'))}.","mana a lancio (+50% con Unleash)",
    prossimo_passo=f"Fireball liv. 10 (gemma grezza X): {fmt(A['dps:Fireball'])} → {fmt(d('fireball10','Fireball'))} DPS PoB2."),
  c('Incinerate','Danno a getto, si carica con il mana speso',['Considered Casting','Searing Flame II'],[],[],I0,I0,
    f"Liv. 9. Si carica con il mana speso da qualsiasi abilità (poe2db, dati di gioco 1.0.1): tu vedi che si carica mentre agiscono i servitori. PoB2 calcola solo il danno nel tempo: {fmt(I0)}. Il confronto dei supporti è nella tabella.",
    "carburante dal mana speso, non mana a lancio",chiave='Incinerate',tabella=INC_TAB,nota=INC_NOTA,
    prossimo_passo=f"Incinerate liv. 10 (gemma grezza X): {fmt(I0)} → {fmt(d('inc10','Incinerate'))} DPS PoB2."),
  c('Demon Magus','Lancia gli incantesimi che gli metti dentro (ascendenza Vassal of K\'Tash)',['Elemental Weakness','Living Bomb','Ember Fusillade'],[],[],None,None,
    f"Ora lancia Elemental Weakness, Living Bomb ed Ember Fusillade (liv. 9). Il mana lo paghi tu, ma costano il 50% in meno, e fa il 15% di danno in più per ogni abilità diversa (poe2db, dati di gioco 1.0.1). Gli incantesimi di fuoco che lancia evocano anche i tuoi Raging Spirits. PoB2 0.28 non calcola il suo danno, ma conta la maledizione: senza Elemental Weakness Spark scenderebbe da {fmt(A['dps:Spark'])} a {fmt(d('ew_tolta','Spark'))} e Fireball da {fmt(A['dps:Fireball'])} a {fmt(d('ew_tolta','Fireball'))}. La tabella mette in ordine gli incantesimi per la tua build: DPS PoB2 se li lanciassi tu, solo per confrontarli.",
    "Spirito: verifica in gioco",chiave='Demon Magus',tabella=DM_TAB,fonti=['poe2db-infernalist'],nota="Se i supporti valgono anche per lui: DA VERIFICARE in gioco.",
    prossimo_passo=f"Elemental Weakness liv. 10 nel Magus: Spark {fmt(A['dps:Spark'])} → {fmt(d('ew10','Spark'))}, Fireball {fmt(A['dps:Fireball'])} → {fmt(d('ew10','Fireball'))}."),
  c('Raging Spirits','Danno (servitori a tempo)',['Elemental Armament II','Feeding Frenzy I'],[],[],A['dps:Raging Spirits'],A['dps:Raging Spirits'],
    f"Liv. 11 con Elemental Armament II e Feeding Frenzy I. Un terzo castone con Fire Attunement lo porta a {fmt(d('rs_fa','Raging Spirits'))}.","30 Spirito",
    prossimo_passo=f"Raging Spirits liv. 12: {fmt(A['dps:Raging Spirits'])} → {fmt(d('rs12','Raging Spirits'))} DPS per spirito.",
    nota="PoB2 non calcola quanti spiriti evochi: il DPS è per singolo spirito."),
  c('Skeletal Warrior','Tank secondario (2 gratis dallo scettro)',['Meat Shield I','Elemental Army'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "Non investire: alzare la gemma non cambia il DPS in PoB2. La prima linea sono gli spettri.","Spirito: verifica in gioco",chiave='Skeletal Warrior')],
 'minion_pact':{'testo':'Dove rende Minion Pact (PoB2, stesso build, spostando solo il supporto)',
   'righe':[{'abilita':n,'senza':round(v[0],2),'con':round(v[1],2)} for n,v in MP.items()]},
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
PREV={'livello':S['personaggio'].get('livello'),'difese':S.get('difese_effettive'),'dps_pob2':(S.get('ricalcolo_pob2') or {}).get('dps')}
r0=R['attuale']
S.update({'fonte':'C:\\progetti\\POE2_I\\code_12122026.txt (28/12 20:27, PoB2 0.28)','decodificato_il':NEW['decodificato_il'],'aggiornato':'2026-12-25',
 'gruppi_abilita':NEW['gruppi_abilita'],'passivi':NEW['passivi'],'attributi':NEW['attributi'],'equipaggiamento':NEW['equipaggiamento'],
 'spirito':{'totale':234.0,'libero':0,'libero_origine':'in gioco (Giuseppe, 28/12): «0, vado in pareggio» con tutta la squadra attiva','nota':f'Totale da PoB2. In gioco lo Spirito libero è 0 (28/12); PoB2 dice {PSL:.0f} (Plague Harvester 84, Adorned Miscreation 71, Vaal Guard 50, Raging Spirits 30; non conta gli Skeletal Warrior).'},
 'dps_abilita_principale':NEW['dps_abilita_principale'],'difese':NEW['difese']})
S['personaggio'].update({'livello':47,'ascendenza':'Infernalist'})
S['ascendenza']={'classe':'Infernalist','nodi':[{'id':17754,'nome':'Loyal Hellhound','effetto':'Abilità Summon Infernal Hound'},{'id':39470,'nome':'Minion Life','effetto':'Servitori +12% vita massima'},{'id':13174,'nome':"Vassal of K'Tash",'effetto':'Demon Magus: lancia gli incantesimi incastonati'}],
 'origine':'export PoB2 27/12','prossima':'terza ascendenza: DA VERIFICARE con le guide validate'}
S['spettri']=[{'mostro':'Adorned Miscreation','id_pob2':'Metadata/Monsters/IgguranRaider/BladeStalker','gemma_livello':9,'supporti':['Rapid Attacks I','Elemental Armament II','Brutality II'],'spirito_pob2':71,'dps_pob2':round(SC0,1),'origine':'export PoB2 28/12 (l\'import di PoB2 lo registra come Plague Harvester: corretto)'},{'mostro':'Vaal Guard (granate)','id_pob2':'Metadata/Monsters/VaalMonsters/Living/VaalGuardMortarLiving','gemma_livello':9,'supporti':['Multishot II','Elemental Armament I','Feeding Frenzy I'],'spirito_pob2':50,'dps_pob2':round(VG0,1),'origine':'export PoB2 28/12 (l\'import di PoB2 lo registra come Plague Harvester: corretto)'}]
S['spettro']={'mostro':'Plague Harvester','id_pob2':'Metadata/Monsters/PlagueBringer/PlagueBringer','gemma_livello':10,'supporti':['Brutality II','Minion Splash I','Elemental Army'],'spirito_pob2':84,'dps_pob2':round(SP0,1),'origine':'export PoB2 25/12'}
S['posizione']={'atto':3,'zona':None,'origine':"config PoB2 di Giuseppe (penalità Atto 3, -20%), 23/12"}
S['schermata_gioco']={'fonte':'nessuno screenshot dopo il 18/12','priorita':'i valori sono solo PoB2 finché non arrivano screenshot nuovi o valori in Configurazione','valori':{},'mancanti':['tutti i valori in gioco al liv. 47']}
S['dps_gioco']=dict(GIOCO,origine='nessuno screenshot dopo il 18/12')
S['difese_effettive']={'vita':round(r0['vita']),'scudo_energia':round(r0['es']),'armatura':round(r0['armatura']),'riduzione_fisica_pct':round(r0['rid_fisica']),
 'res_fuoco':round(r0['res_fuoco']),'res_freddo':round(r0['res_freddo']),'res_fulmine':round(r0['res_fulmine']),'res_caos':round(r0['res_caos']),'res_max':75,
 'origine':'PoB2 0.28 con penalità Atto 3 (-20%), nessuno screenshot nuovo'}
S['confronto_precedente']={'data_prima':'2026-12-27 sera (liv. 45)','prima':PREV,'dopo':{'livello':47,'difese':S['difese_effettive'],'dps_pob2':{k[4:]:v for k,v in A.items() if k.startswith('dps:')}}}
S['discrepanze_pob2']=[
 {'campo':'dps:'+HO,'pob2':round(H0,1),'gioco':None,'nota':"PoB2 conta solo il colpo: non l'ignite dell'aura né l'esplosione, e non cambia con il livello della gemma"},
 {'campo':'spirito_libero','pob2':round(PSL),'gioco':None,'nota':'PoB2 conta lo spettro (84) ma non gli Skeletal Warrior: serve il valore in gioco'}]
S['ricalcolo_pob2']={'data':'2026-12-28 export code_12122026.txt (20:27)','config':'PoB2 0.28 (patch 1.0.1), Atto 3 (-20% res), nemico senza resistenze, Spark principale attraverso Flame Wall',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},'nota':'Export liv. 47 (28/12): Adorned Miscreation e Vaal Guard al posto di Scarab e Skeletal Arsonist.'}
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2026-12-26'
V['spirito'].update({'totale':234,'usato':None,'libero':None,'totale_origine':'PoB2 0.28',
 'nota':f"PoB2: 234 totale, {PSL:.0f} libero contando lo spettro (84) ma non gli Skeletal Warrior. Inserisci lo Spirito libero in gioco in Configurazione."})
for m in V['servitori']:
    if m['id']=='raging-spirits': m.update({'livello':'in uso (liv. 11)','dps_pob2':A['dps:Raging Spirits'],'note':"Con Elemental Armament II e Feeding Frenzy I. DPS per singolo spirito."})
    if m['id']=='unearth': m.update({'in_uso':False,'livello':'tolto (26/12): al suo posto Elemental Weakness','dps_pob2':None,'dps_gioco':None,'note':'Con Minion Instability e Infernal Legion I quando era montato.'})
    if m['id']=='skeletal-arsonist': m.update({'in_uso':False,'livello':'tolti (28/12): al loro posto il Vaal Guard','dps_pob2':None,'note':'Rimontati (export 27/12) con Multishot I ed Elemental Armament I.'})
    if m['id']=='skeletal-warrior': m.update({'ruolo':'tank secondario','livello':'in uso (liv. 6, 2 gratis dallo scettro)','dps_pob2':A['dps:Skeletal Warrior'],'dove':'scettro Damnation Grinder','note':'Con Meat Shield I ed Elemental Army. La prima linea ora sono gli spettri.'})
    if m['id']=='infernal-hound': m.update({'in_uso':True,'livello':'in uso (liv. 12)','spirito':None,'spirito_origine':'PoB2 0.28 non gli assegna un costo: verifica in gioco','dps_pob2':H0,
        'note':"Con Elemental Army, Magnified Area I e Meat Shield II. PoB2 calcola solo il colpo (non l'ignite dell'aura). In 1.0 non è più Companion; Loyal Pack aggiunge 2 segugi."})
ids=[m['id'] for m in V['servitori']]
PH={'id':'plague-harvester','nome':'Plague Harvester (spettro)','tipo':'spettro (Bind Spectre)','ruolo':'prima linea, danno fisico','spirito':84,'spirito_origine':'confermato in gioco (22/12)',
    'livello':'in uso (gemma liv. 10)','dove':'Atto 2 (luoghi in PoB2)','note':'Con Brutality II, Minion Splash I ed Elemental Army. Molto più forte degli Skeletal Warrior come prima linea (Giuseppe, 21/12).',
    'fonti':['poe2db-plague-harvester','pob2-spectres-data'],'affidabilita':'CONFERMATO','pre_1_0':False,'in_uso':True,'consigliato_fase':'atto2','dps_pob2':SP0}
if 'plague-harvester' in ids: V['servitori'][ids.index('plague-harvester')].update(PH)
else: V['servitori'].insert(0,PH)
for m in V['servitori']:
    if m['id']=='adorned-scarab': m.update({'in_uso':False,'livello':'tolto (28/12): al suo posto Adorned Miscreation'})
NUOVI=[{'id':'adorned-miscreation','nome':'Adorned Miscreation (spettro)','tipo':'spettro (Bind Spectre)','ruolo':'prima linea, corpo a corpo','spirito':71,'spirito_origine':'PoB2 (Spectres.lua): verifica in gioco',
    'livello':'in uso (gemma liv. 9)','dove':'DA VERIFICARE','note':'Con Rapid Attacks I, Elemental Armament II e Brutality II (al posto dello Scarab, 28/12).','fonti':['pob2-spectres-data'],'affidabilita':'CONFERMATO','pre_1_0':False,'in_uso':True,'consigliato_fase':None,'dps_pob2':SC0},
 {'id':'vaal-guard-granate','nome':'Vaal Guard granatiere (spettro)','tipo':'spettro (Bind Spectre)','ruolo':'danno a distanza (granate)','spirito':50,'spirito_origine':'PoB2 (Spectres.lua; 32 per le guide): verifica in gioco',
    'livello':'in uso (gemma liv. 9)','dove':'Utzaal (guide)','note':'Con Multishot II, Elemental Armament I e Feeding Frenzy I. Sta nelle retrovie (Giuseppe, 28/12).','fonti':['pob2-spectres-data','rankedboost-minion-infernalist-1.0'],'affidabilita':'CONFERMATO','pre_1_0':False,'in_uso':True,'consigliato_fase':None,'dps_pob2':VG0}]
for N in NUOVI:
    ids=[m['id'] for m in V['servitori']]
    if N['id'] in ids: V['servitori'][ids.index(N['id'])].update(N)
    else: V['servitori'].insert(1,N)
V.pop('nota_spettro',None)
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2026-12-28-liv47','data':'2026-12-28','sezione':'stato',
 'cosa':"Liv. 47: Adorned Miscreation al posto dello Scarab, Vaal Guard granatiere al posto degli Skeletal Arsonist; Infernal Hound e Demon Magus 12, Raging Spirits 11 con Elemental Armament II.",
 'perche':"Nuovo export di Giuseppe (28/12). Valori solo PoB2.",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print(A, PSL)
