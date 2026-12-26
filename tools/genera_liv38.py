"""Aggiorna data/*.json al liv. 38 (26/12: gemme ribilanciate da Giuseppe, Scarab a 9, 6 passivi Energy Shield/mana/attributi presi).
Uso: genera_liv38.py tools/pob2_headless/upgrade_liv38.tsv stato_export.json ehp_liv38.json  (ATTENZIONE: appende a storico.json)"""
import json,os,sys
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[1]) if l.split('\t',1)[1].strip()}
NEW=json.load(open(sys.argv[2])); EHP=json.load(open(sys.argv[3]))
n0=lambda v: f"{v:,.0f}".replace(',','.')
MIN={'Skeletal Warrior','Skeletal Arsonist','Raging Spirits','Summon Infernal Hound','Spectre: Plague Harvester','Spectre: Adorned Scarab'}
HO='Summon Infernal Hound'; SP='Spectre: Plague Harvester'; SC='Spectre: Adorned Scarab'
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
OL='outputlag-witch-class-1.0'; AA='mobalytics-aaron-levelling'
DPSN=['Spark','Fireball','Flame Wall','Unearth','Raging Spirits','Skeletal Warrior',HO,SP,SC]
GIOCO={'dps:'+n:None for n in DPSN}
SPARK_MURO=d('spark_senza_muro','Spark')
ORIG=("Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 26/12 (liv. 38): nemico senza resistenze, penalità resistenze Atto 3 (-20%, come nel tuo PoB2), "
      "Spark principale con i proiettili che attraversano Flame Wall, spettri Plague Harvester (Brutality II + Minion Splash I + Elemental Army) e Adorned Scarab liv. 9 (Rapid Attacks I + Elemental Armament II), Infernal Hound (Elemental Army + Magnified Area I + Meat Shield I), Raging Spirits (Elemental Armament I + Feeding Frenzy I), Spark (Rapid Casting I + Pierce I + Projectile Acceleration), Fireball liv. 9 (Controlled Destruction + Ignite II + Unleash), Flame Wall (Prolonged Duration I + Magnified Area I), Unearth (Minion Instability + Infernal Legion I). "
      "Ogni opzione è calcolata da sola rispetto al build attuale.")
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R.get(id,R['attuale']))}
    x['dopo']['spirito_libero']=None
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':9,'Spark':9,'Unearth':8,'Flame Wall':9,'Raging Spirits':8,'Skeletal Warrior':6,SP:9,SC:9,HO:10}
WALL_NOTA="Alzare Flame Wall aumenta anche il danno che il muro aggiunge ai proiettili di Spark e Fireball che lo attraversano."
SPEC_LIV="Lo Spirito dello spettro dipende dal mostro (84 per Plague Harvester), non dal livello della gemma."
def gem(L):
    out=[]
    for n,k,nm,f in [(SP,'spectre','Spectre: Plague Harvester',[]),(SC,'scarab','Spectre: Adorned Scarab',[]),('Spark','spark','Spark',[]),('Flame Wall','wall','Flame Wall',[]),('Fireball','fireball','Fireball',[]),('Unearth','unearth','Unearth',[]),
                     ('Raging Spirits','rs','Raging Spirits',[OL]),('Skeletal Warrior','warrior','Skeletal Warrior',[])]:
        if OGGI[n]>=L: continue
        out.append(o(f'{k}{L}','gemma',f'{nm} a liv. {L}',f'Alza {nm} a liv. {L} (oggi {OGGI[n]} nell\'export)'+(' con una gemma grezza IX' if L==9 else ''),f,
          {'rs':'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi','arsonist':'Il costo in Spirito cambia con il livello: verifica in gioco','wall':WALL_NOTA,'spectre':SPEC_LIV,'scarab':'Lo Spirito dello spettro dipende dal mostro (58 in gioco per Adorned Scarab), non dal livello della gemma.',
           'warrior':'Lo scettro dà Skeletal Warrior a un livello fisso: alzi solo se usi una gemma tua.','hound':"Infernal Hound viene dall'ascendenza: sale con il livello del personaggio e con i bonus ai servitori. PoB2 calcola solo il colpo."}.get(k), pre=(k=='rs')))
    return out
CA_NOTA=("Concentrated Area dimezza l'area del muro: è più facile mancarlo con i proiettili e Raging Spirits può evocare meno spiriti. PoB2 non cambia il bonus ai proiettili. DA VERIFICARE in gioco.")
SP0=A['dps:'+SP]; SC0=A['dps:'+SC]
CAST="Terzo castone (Lesser Jeweller's Orb): aggiungi un supporto senza togliere quelli che hai."
E=lambda k: n0(EHP[k]['ehp'])
H0=A['dps:'+HO]
fasce=[
 {'id':'f36','livelli':'36-40','gemme_max':10,'titolo':'Livelli 36-40 (adesso, liv. 38)','sottotitolo':"Con le gemme grezze IX porti una gemma a liv. 9; il liv. 10 richiede liv. 36 e 65 Intelligenza (ne hai 72).",'opzioni':
   [o('elw','gemma','Elemental Weakness al posto di Unearth (da provare)',f"La maledizione abbassa le resistenze elementali dei nemici: Spark {fmt(A['dps:Spark'])} → {fmt(d('elw8','Spark'))}, Fireball {fmt(A['dps:Fireball'])} → {fmt(d('elw8','Fireball'))}, Raging Spirits {fmt(A['dps:Raging Spirits'])} → {fmt(d('elw8','Raging Spirits'))}",[],"PoB2 considera tutti i nemici maledetti: in gioco vale sui nemici che colpisci con la maledizione (boss sì, gruppi solo in parte). Perdi Unearth e i suoi costrutti. Plague Harvester e Scarab fanno danno fisico: non cambiano. DA VERIFICARE in gioco, come vuoi fare tu."),
    o('p-ins','passivo','Insightfulness (2 punti)',"Il nodo Energy Shield e rigenerazione mana che manca e Insightfulness (Energy Shield 18%, rigenerazione mana 12%)",[],"Completa il ramo che hai iniziato."),
    o('p-es2','passivo','Energy Shield 15% (2 punti)',"2 nodi Energy Shield 15% vicino a quelli presi",[],None),
    o('p-smd2','passivo','Emboldening Lead, danno di servitori e incantesimi (3 punti)',"2× Spell and Minion Damage (10%) e Emboldening Lead (servitori +30% danno se hai colpito di recente)",[],"Il primo nodo (Attribute) l'hai già preso: restano 3 punti. PoB2 considera che tu abbia colpito di recente."),
    o('p-recoup','passivo','Taut Flesh (3 punti)',"Taut Flesh (20% del danno fisico subito recuperato come vita) e 2 nodi Life Recoup",[],"PoB2 non calcola il recupero di vita: il guadagno vero non si vede nei numeri."),
    dict(o('ph_muster','supporto','Plague Harvester: Muster al posto di Minion Splash I',f"Muster (Int, tier 3, ce l'hai): +7% danno per ogni tipo di servitore non morto permanente. DPS {fmt(SP0)} → {fmt(d('ph_muster',SP))}, Elemental Army resta",[],"PoB2 conta 3 tipi (Skeletal Warrior, Raging Spirits, spettri). DA VERIFICARE: se il gioco non conta i Raging Spirits (sono a tempo) il guadagno è circa due terzi. Libera uno slot di Forza."),castone=None),
    dict(o('hound_ms_brut2','supporto','Infernal Hound: Brutality II al posto di Meat Shield I',f"Brutality II (Forza, tier 2): DPS del colpo {fmt(H0)} → {fmt(d('hound_ms_brut2',HO))}, ma vita effettiva {E('attuale_ho')} → {E('hound_ms_brut2')}",[],"Meat Shield I lo tiene vivo (vita effettiva +54%): tienilo se il segugio moriva spesso."),castone={'gemma':'hound','supporto':'Brutality II','attr':'str'}),
    o('spark_mp','supporto','Spark: Minion Pact I al posto di Pierce I',f"Torna come prima: {fmt(A['dps:Spark'])} → {fmt(d('spark_mp','Spark'))}, ma a ogni lancio un servitore perde vita",[],"L'hai tolto tu: ha senso solo se i servitori reggono."),
    o('fireball_fa','supporto','Fireball: Fire Attunement al posto di Ignite II',f"Come prima: {fmt(A['dps:Fireball'])} → {fmt(d('fireball_fa','Fireball'))}",[],"PoB2 conta l'ignite nel DPS: il colpo diretto rende di più."),
    o('fw_ignite2','supporto','Flame Wall: Ignite II al posto di Magnified Area I',f"Come prima: muro {fmt(A['dps:Flame Wall'])} → {fmt(d('fw_ignite2','Flame Wall'))}",[],"Magnified Area allarga il muro: più facile farci passare Spark e Fireball e più spiriti. PoB2 non lo misura."),
    o('unearth_brut','supporto','Unearth: Brutality I al posto di Infernal Legion I',f"Come prima: {fmt(A['dps:Unearth'])} → {fmt(d('unearth_brut','Unearth'))}",[],"Infernal Legion fa bruciare i costrutti e i nemici vicini: PoB2 lo conta solo in parte."),
    dict(o('spark_cd','supporto','Spark: Controlled Destruction al posto di Projectile Acceleration',f"Controlled Destruction (Int, tier 1): +30% danno e meno mana, ma Spark non fa più colpi critici. Projectile Acceleration in PoB2 non aggiunge danno",[],"Scambio nel terzo castone che hai già."),castone={'gemma':'spark','supporto':'Controlled Destruction','attr':'int'}),
    dict(o('fireball_cc','supporto','Fireball: Considered Casting al posto di Unleash','Considered Casting (Int, tier 2): più danno, lancio più lento del 15%, costo in mana normale',[],"Unleash alza il costo in mana del 50%: va bene sui boss, non di continuo."),castone={'gemma':'fireball','supporto':'Considered Casting','attr':'int'}),
    o('ph_ms','supporto','Plague Harvester: Meat Shield I al posto di Elemental Army',f"Meat Shield I (Forza, tier 1) nel terzo castone: vita effettiva {E('attuale_ph')} → {E('ph_ms')}, DPS {fmt(SP0)} → {fmt(d('ph_ms',SP))}",[],"Elemental Army gli dà le resistenze; Meat Shield più vita ma meno danno."),
    o('ph_rapid','supporto','Plague Harvester: Rapid Attacks I al posto di Elemental Army','Rapid Attacks I (Destrezza, tier 1) nel terzo castone: attacca più spesso, ma perde le resistenze di Elemental Army',[],None),
    dict(o('scarab_army','supporto','3° castone Adorned Scarab: Elemental Army',f"Aggiunge Elemental Army (Int, tier 1): vita effettiva {E('attuale_sc')} → {E('scarab_army')}, DPS invariato",[],CAST),castone={'gemma':'scarab','supporto':'Elemental Army','attr':'int'}),
    dict(o('scarab_brut2','supporto','3° castone Adorned Scarab: Brutality II','Aggiunge Brutality II (Forza, tier 2): più danno fisico',[],CAST),castone={'gemma':'scarab','supporto':'Brutality II','attr':'str'}),
    dict(o('scarab_ms','supporto','3° castone Adorned Scarab: Meat Shield I',f"Aggiunge Meat Shield I (Forza, tier 1): vita effettiva {E('attuale_sc')} → {E('scarab_ms')}, DPS {fmt(SC0)} → {fmt(d('scarab_ms',SC))}",[],CAST),castone={'gemma':'scarab','supporto':'Meat Shield I','attr':'str'}),
    dict(o('scarab_la','supporto','3° castone Adorned Scarab: Lightning Attunement','Aggiunge Lightning Attunement (Destrezza, tier 1)',[],CAST),castone={'gemma':'scarab','supporto':'Lightning Attunement','attr':'dex'}),
    dict(o('rs_fa','supporto','3° castone Raging Spirits: Fire Attunement','Aggiunge Fire Attunement (Forza, tier 1): +25% del danno come fuoco',[],CAST),castone={'gemma':'rs','supporto':'Fire Attunement','attr':'str'}),
    dict(o('unearth_cc','supporto','3° castone Unearth: Considered Casting','Aggiunge Considered Casting (Int, tier 2): più danno, lancio più lento',[],CAST),castone={'gemma':'unearth','supporto':'Considered Casting','attr':'int'}),
    dict(o('wall_cc','supporto','3° castone Flame Wall: Considered Casting','Aggiunge Considered Casting (Int, tier 2): alza il danno del muro, non quello che il muro aggiunge ai proiettili',[],CAST),castone={'gemma':'flamewall','supporto':'Considered Casting','attr':'int'})]+gem(9)+gem(10)+[
    o('fw_ignite_ca','supporto','Flame Wall: Concentrated Area al posto di Prolonged Duration','Tieni Magnified Area I, togli Prolonged Duration I (libera 1 Forza), metti Concentrated Area (1 Intelligenza)',[],CA_NOTA)]},
 {'id':'f41','livelli':'41-45','gemme_max':11,'titolo':'Livelli 41-45','sottotitolo':'Le gemme possono salire fino a liv. 11 (richiede liv. 41)','opzioni':gem(11)}]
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
 {'caso':'Oggi: Elemental Army + Magnified Area I + Meat Shield I','dps':round(H0,1)},
 {'caso':'Senza Meat Shield I (come prima)','dps':round(hd('hound_senza_ms'),1)},
 {'caso':'Brutality II al posto di Meat Shield I','dps':round(hd('hound_ms_brut2'),1)},
 {'caso':'Searing Flame I al posto di Meat Shield I','dps':round(hd('hound_ms_sf1'),1)},
 {'caso':'Fire Exposure al posto di Meat Shield I','dps':round(hd('hound_ms_fe'),1)},
 {'caso':'Meat Shield II al posto di Magnified Area I','dps':round(hd('hound_ma_ms2'),1)}]}
SPEC_TAB={'testo':"Spettro Plague Harvester: supporti provati in PoB2 al posto di Minion Splash I (bersaglio singolo)",'righe':[
 {'caso':'Oggi: Brutality II + Minion Splash I + Elemental Army','dps':round(SP0,1)},
 {'caso':'Muster al posto di Minion Splash','dps':round(d('ph_muster',SP),1)},
 {'caso':'Rage I al posto di Minion Splash','dps':round(d('spec_rage',SP),1)},
 {'caso':'Meat Shield I al posto di Minion Splash','dps':round(d('spec_ms1',SP),1)},
 {'caso':'Spettro liv. 10 (adesso, gemma liv. 10)','dps':round(d('spectre10',SP),1)},
 {'caso':'Spettro liv. 11','dps':round(d('spectre11',SP),1)}]}
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,prima,dopo,perche,costo,chiave=None,**kw):
    x={'gemma':gemma,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':prima,'dps_pob2_dopo':dopo,
       'chiave_gioco':'dps:'+(chiave or gemma),'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
PA=(A['dps:Spark']/d('spark_senza_pa','Spark')-1)*100; UL=(A['dps:Fireball']/d('fireball_senza_unleash','Fireball')-1)*100
G.update({'schema':'gemme/v3','aggiornato':'2026-12-26','stima_gioco':False,
 'origine':"Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 26/12 (liv. 38), Atto 3, nemico senza resistenze, Spark attraverso Flame Wall.",
 'capacita':{'testo':"Capacità supporti: con il Topaz Ring hai 4 slot Destrezza (Giuseppe, 22/12); Forza e Intelligenza dall'ultimo dato inserito. Aggiornale in Configurazione. Intelligenza 72 (PoB2). Consiglio supporti di tier 1-2 e i tier 3 che hai (Muster, Feeding Frenzy I)."},
 'avviso':"Infernal Hound: PoB2 0.28 calcola solo il colpo del segugio. Non conta l'aura che incendia i nemici vicini né l'esplosione a comando. I consigli sui suoi supporti sono quindi DA VERIFICARE in gioco.",
 'consigli':[
  c('Infernal Hound','Prima linea + debuff (ascendenza Loyal Hellhound)',['Elemental Army','Magnified Area I','Meat Shield I'],[],[],H0,H0,
    f"Hai aggiunto Meat Shield I come terzo supporto: vita effettiva {E('hound_senza_ms')} → {E('attuale_ho')} (+54%), ma il colpo scende da {fmt(hd('hound_senza_ms'))} a {fmt(H0)}. Se il segugio non muore più spesso, Brutality II al suo posto lo porta a {fmt(hd('hound_ms_brut2'))}. I castoni si sbloccano salendo di livello, non con gli orb.",
    "Spirito: PoB2 0.28 non gli assegna un costo, verifica in gioco",chiave=HO,tabella=HOUND_TAB),
  c('Plague Harvester (spettro)','Aggro, prima linea (Bind Spectre)',['Brutality II','Minion Splash I','Elemental Army'],['Minion Splash I'],['Muster'],SP0,d('ph_muster',SP),
    f"Muster (tier 3, ce l'hai) al posto di Minion Splash I: {fmt(SP0)} → {fmt(d('ph_muster',SP))}, vita effettiva invariata ({E('attuale_ph')}) perché Elemental Army resta. DA VERIFICARE quanti tipi di servitori conta il gioco.",
    "84 Spirito (confermato in gioco)",chiave=SP,tabella=SPEC_TAB,
    prossimo_passo=f"Spectre liv. 10 (adesso, gemma liv. 10): {fmt(SP0)} → {fmt(d('spectre10',SP))} DPS PoB2."),
  c('Adorned Scarab (spettro)','Aggro con il Plague Harvester',['Rapid Attacks I','Elemental Armament II'],[],[],SC0,SC0,
    f"Liv. 9 fatto (prima 120). Un terzo castone con Brutality II lo porta a {fmt(d('scarab_brut2',SC))}, con Lightning Attunement a {fmt(d('scarab_la',SC))}.",
    "58 Spirito (in gioco)",chiave=SC,prossimo_passo=f"Spectre liv. 10: {fmt(SC0)} → {fmt(d('scarab10',SC))} DPS PoB2."),
  c('Spark','Abilità principale (attraverso Flame Wall), lancio frequente con critici',['Rapid Casting I','Pierce I','Projectile Acceleration'],[],[],A['dps:Spark'],A['dps:Spark'],
    f"Tieni i critici (scelta tua, 26/12): niente Controlled Destruction, che li toglie (in PoB2 darebbe {fmt(d('spark_cd','Spark'))}). Con Minion Pact era {fmt(d('spark_mp','Spark'))}, ma toglieva vita ai servitori. Passare attraverso Flame Wall lo porta da {fmt(SPARK_MURO)} a {fmt(A['dps:Spark'])}.",
    "mana a lancio",prossimo_passo=f"Spark liv. 10: {fmt(A['dps:Spark'])} → {fmt(d('spark10','Spark'))} DPS PoB2."),
  c('Flame Wall','Muro: rinforza Spark e Fireball, evoca spiriti',['Prolonged Duration I','Magnified Area I'],[],[],A['dps:Flame Wall'],A['dps:Flame Wall'],
    f"Magnified Area I allarga il muro: più facile farci passare i proiettili. Flame Wall liv. 10 porta Spark a {fmt(d('wall10','Spark'))} e Fireball a {fmt(d('wall10','Fireball'))}.",
    "mana a lancio",prossimo_passo=f"Flame Wall liv. 10: muro {fmt(A['dps:Flame Wall'])} → {fmt(d('wall10','Flame Wall'))}.",nota=CA_NOTA),
  c('Fireball','Boss e situazioni difficili, lancio lento',['Controlled Destruction','Ignite II','Unleash'],['Unleash'],['Considered Casting'],A['dps:Fireball'],d('fireball_cc','Fireball'),
    f"Liv. 9 con Ignite II. Fire Attunement al posto di Ignite II darebbe {fmt(d('fireball_fa','Fireball'))}. Unleash vale +{fmt(UL)}% ma costa il 50% di mana in più: con Considered Casting, come hai scelto (26/12), {fmt(d('fireball_cc','Fireball'))} e meno mana.","mana a lancio (+50% con Unleash)",
    prossimo_passo=f"Fireball liv. 10: {fmt(A['dps:Fireball'])} → {fmt(d('fireball10','Fireball'))} DPS PoB2."),
  c('Unearth','Carne da macello, ti piace (Giuseppe, 26/12)',['Minion Instability','Infernal Legion I'],[],[],A['dps:Unearth'],A['dps:Unearth'],
    f"Da provare al suo posto Elemental Weakness: Spark {fmt(A['dps:Spark'])} → {fmt(d('elw8','Spark'))}, Fireball {fmt(A['dps:Fireball'])} → {fmt(d('elw8','Fireball'))} (PoB2 con tutti i nemici maledetti).",
    "un supporto di Intelligenza e uno di Forza",prossimo_passo=f"Unearth liv. 9 (gemma grezza IX): {fmt(A['dps:Unearth'])} → {fmt(d('unearth9','Unearth'))} DPS PoB2."),
  c('Raging Spirits','Danno (servitori a tempo)',['Elemental Armament I','Feeding Frenzy I'],[],[],A['dps:Raging Spirits'],d('rs9','Raging Spirits'),
    f"Con Feeding Frenzy I. Prossima gemma grezza IX: a liv. 9 {fmt(d('rs9','Raging Spirits'))} per spirito.","30 Spirito",
    prossimo_passo=f"Raging Spirits liv. 9 (gemma grezza IX): {fmt(A['dps:Raging Spirits'])} → {fmt(d('rs9','Raging Spirits'))} DPS per spirito.",
    nota="PoB2 non calcola quanti spiriti evochi: il DPS è per singolo spirito."),
  c('Skeletal Warrior','Tank secondario (2 gratis dallo scettro)',['Meat Shield I','Elemental Army'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "Non investire: alzare la gemma non cambia il DPS in PoB2. La prima linea sono gli spettri.","Spirito: verifica in gioco",difensivo=True)],
 'minion_pact':{'testo':'Dove rende Minion Pact (PoB2, stesso build, spostando solo il supporto)',
   'righe':[{'abilita':n,'senza':round(v[0],2),'con':round(v[1],2)} for n,v in MP.items()]},
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
PREV={'livello':S['personaggio'].get('livello'),'difese':S.get('difese_effettive'),'dps_pob2':(S.get('ricalcolo_pob2') or {}).get('dps')}
r0=R['attuale']
S.update({'fonte':'C:\\progetti\\POE2_I\\code_12122026.txt (26/12 01:35, PoB2 0.28)','decodificato_il':NEW['decodificato_il'],'aggiornato':'2026-12-25',
 'gruppi_abilita':NEW['gruppi_abilita'],'passivi':NEW['passivi'],'attributi':NEW['attributi'],'equipaggiamento':NEW['equipaggiamento'],
 'spirito':{'totale':197.0,'libero':None,'nota':f'Totale da PoB2. PoB2 dice {PSL:.0f} libero (conta lo spettro, non gli Skeletal Warrior): valore reale mancante, inseriscilo in Configurazione.'},
 'dps_abilita_principale':NEW['dps_abilita_principale'],'difese':NEW['difese']})
S['personaggio'].update({'livello':38,'ascendenza':'Infernalist'})
S['ascendenza']={'classe':'Infernalist','nodi':[{'id':17754,'nome':'Loyal Hellhound','effetto':'Abilità Summon Infernal Hound'},{'id':39470,'nome':'Minion Life','effetto':'Servitori +12% vita massima'}],
 'origine':'export PoB2 21/12','prossima':'seconda ascendenza: DA VERIFICARE con le guide validate'}
S['spettri']=[{'mostro':'Adorned Scarab','gemma_livello':9,'supporti':['Rapid Attacks I','Elemental Armament II'],'spirito_gioco':58,'dps_pob2':round(SC0,1),'origine':'export PoB2 25/12 (l\'import di PoB2 lo registra come un secondo Plague Harvester: corretto in Scarab)'}]
S['spettro']={'mostro':'Plague Harvester','id_pob2':'Metadata/Monsters/PlagueBringer/PlagueBringer','gemma_livello':9,'supporti':['Brutality II','Minion Splash I','Elemental Army'],'spirito_pob2':84,'dps_pob2':round(SP0,1),'origine':'export PoB2 25/12'}
S['posizione']={'atto':3,'zona':None,'origine':"config PoB2 di Giuseppe (penalità Atto 3, -20%), 23/12"}
S['schermata_gioco']={'fonte':'nessuno screenshot dopo il 18/12','priorita':'i valori sono solo PoB2 finché non arrivano screenshot nuovi o valori in Configurazione','valori':{},'mancanti':['tutti i valori in gioco al liv. 38']}
S['dps_gioco']=dict(GIOCO,origine='nessuno screenshot dopo il 18/12')
S['difese_effettive']={'vita':round(r0['vita']),'scudo_energia':round(r0['es']),'armatura':round(r0['armatura']),'riduzione_fisica_pct':round(r0['rid_fisica']),
 'res_fuoco':round(r0['res_fuoco']),'res_freddo':round(r0['res_freddo']),'res_fulmine':round(r0['res_fulmine']),'res_caos':round(r0['res_caos']),'res_max':75,
 'origine':'PoB2 0.28 con penalità Atto 3 (-20%), nessuno screenshot nuovo'}
S['confronto_precedente']={'data_prima':'2026-12-25 (liv. 37)','prima':PREV,'dopo':{'livello':38,'difese':S['difese_effettive'],'dps_pob2':{k[4:]:v for k,v in A.items() if k.startswith('dps:')}}}
S['discrepanze_pob2']=[
 {'campo':'dps:'+HO,'pob2':round(H0,1),'gioco':None,'nota':"PoB2 conta solo il colpo: non l'ignite dell'aura né l'esplosione, e non cambia con il livello della gemma"},
 {'campo':'spirito_libero','pob2':round(PSL),'gioco':None,'nota':'PoB2 conta lo spettro (84) ma non gli Skeletal Warrior: serve il valore in gioco'}]
S['ricalcolo_pob2']={'data':'2026-12-26 export code_12122026.txt','config':'PoB2 0.28 (patch 1.0.1), Atto 3 (-20% res), nemico senza resistenze, Spark principale attraverso Flame Wall',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},'nota':'Export liv. 38 (26/12): gemme ribilanciate da Giuseppe.'}
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2026-12-26'
V['spirito'].update({'totale':197,'usato':None,'libero':None,'totale_origine':'PoB2 0.28',
 'nota':f"PoB2: 197 totale, {PSL:.0f} libero contando lo spettro (84) ma non gli Skeletal Warrior. Inserisci lo Spirito libero in gioco in Configurazione."})
for m in V['servitori']:
    if m['id']=='raging-spirits': m.update({'livello':'in uso (liv. 8)','dps_pob2':A['dps:Raging Spirits'],'note':"Con Elemental Armament I e Feeding Frenzy I. DPS per singolo spirito."})
    if m['id']=='unearth': m.update({'livello':'in uso (liv. 8)','dps_pob2':A['dps:Unearth'],'dps_gioco':None,'note':'Con Minion Instability e Infernal Legion I. Giuseppe valuta Elemental Weakness al suo posto.'})
    if m['id']=='skeletal-arsonist': m.update({'in_uso':False,'livello':'tolto dal build (23/12): al suo posto lo Scarab','dps_pob2':None,'note':'Con Multishot I ed Elemental Armament I quando era montato.'})
    if m['id']=='skeletal-warrior': m.update({'ruolo':'tank secondario','livello':'in uso (liv. 6, 2 gratis dallo scettro)','dps_pob2':A['dps:Skeletal Warrior'],'dove':'scettro Damnation Grinder','note':'Con Meat Shield I ed Elemental Army. La prima linea ora sono gli spettri.'})
    if m['id']=='infernal-hound': m.update({'in_uso':True,'livello':'in uso (liv. 10)','spirito':None,'spirito_origine':'PoB2 0.28 non gli assegna un costo: verifica in gioco','dps_pob2':H0,
        'note':"Con Elemental Army, Magnified Area I e Meat Shield I. PoB2 calcola solo il colpo (non l'ignite dell'aura). In 1.0 non è più Companion; Loyal Pack aggiunge 2 segugi."})
ids=[m['id'] for m in V['servitori']]
PH={'id':'plague-harvester','nome':'Plague Harvester (spettro)','tipo':'spettro (Bind Spectre)','ruolo':'prima linea, danno fisico','spirito':84,'spirito_origine':'confermato in gioco (22/12)',
    'livello':'in uso (gemma liv. 9)','dove':'Atto 2 (luoghi in PoB2)','note':'Con Brutality II, Minion Splash I ed Elemental Army. Molto più forte degli Skeletal Warrior come prima linea (Giuseppe, 21/12).',
    'fonti':['poe2db-plague-harvester','pob2-spectres-data'],'affidabilita':'CONFERMATO','pre_1_0':False,'in_uso':True,'consigliato_fase':'atto2','dps_pob2':SP0}
if 'plague-harvester' in ids: V['servitori'][ids.index('plague-harvester')].update(PH)
else: V['servitori'].insert(0,PH)
SCA={'id':'adorned-scarab','nome':'Adorned Scarab (spettro)','tipo':'spettro (Bind Spectre)','ruolo':'prima linea, tiene lontani i nemici','spirito':58,'spirito_origine':'in gioco (screenshot 22/12)',
    'livello':'in uso (gemma liv. 9)','dove':'Atto 2 (Keth, Serpent Clan Stronghold)','note':'Con Rapid Attacks I ed Elemental Armament II. Con il Plague Harvester fa da tank (Giuseppe, 22/12).',
    'fonti':['pob2-spectres-data'],'affidabilita':'CONFERMATO','pre_1_0':False,'in_uso':True,'consigliato_fase':'atto2','dps_pob2':SC0}
ids=[m['id'] for m in V['servitori']]
if 'adorned-scarab' in ids: V['servitori'][ids.index('adorned-scarab')].update(SCA)
else: V['servitori'].insert(1,SCA)
V.pop('nota_spettro',None)
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2026-12-26-liv38','data':'2026-12-26','sezione':'stato',
 'cosa':f"Liv. 38, gemme ribilanciate da Giuseppe: Spark Pierce I al posto di Minion Pact, Fireball 9 con Ignite II al posto di Fire Attunement, Flame Wall Magnified Area I al posto di Ignite II, Unearth Infernal Legion I al posto di Brutality I, Scarab a 9; 6 passivi (Energy Shield, rigenerazione mana, attributi, vita servitori). PoB2: vita {round(r0['vita'])}, ES {round(r0['es'])}, res {round(r0['res_fuoco'])}/{round(r0['res_freddo'])}/{round(r0['res_fulmine'])}/{round(r0['res_caos'])}, Spark {fmt(A['dps:Spark'])}, Fireball {fmt(A['dps:Fireball'])}, Raging Spirits {fmt(A['dps:Raging Spirits'])}.",
 'perche':"Nuovo export di Giuseppe (26/12): base per i consigli. Valori solo PoB2.",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print(A, PSL)
