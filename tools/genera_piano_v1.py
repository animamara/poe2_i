import json, copy
import os
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
OGGI='2026-12-12'
M='maxroll-minion-army-leveling'; MA='maxroll-minion-army'; MB='maxroll-bombarding'
AA='mobalytics-aaron-levelling'; OL='outputlag-best-minion-1.0'; CC='conquestcapped-patch-1.0'
PV='poevault-patch-classi'; DBI='poe2db-infernalist'; DBP='poe2db-priest-of-the-sun'; GGG='ggg-patch-1.0.0'

def opt(id,nome,sotto,pro,contro,aff,fonti,pre=False,effetto=None,nota=None):
    return {"id":id,"nome":nome,"sotto":sotto,"pro":pro,"contro":contro,"affidabilita":aff,"pre_1_0":pre,
            "fonti":fonti,"effetto_dichiarato":effetto,"nota_adattamento":nota,
            "dopo":{"origine":None,"data":None,"valori":None,
                    "motivo_mancante":"Nessun ricalcolo PoB2 disponibile: i valori dopo non vengono stimati a mano."}}
def passo(id,testo,aff,fonti,pre=False,tipo="gemma",nota=None):
    return {"id":id,"testo":testo,"affidabilita":aff,"pre_1_0":pre,"fonti":fonti,"tipo":tipo,"nota":nota}

piano={
 "schema":"piano/v1","aggiornato":OGGI,"livello_riferimento":7,
 "regole":"Solo fonti VALIDATE alimentano il piano. Affidabilità: CONFERMATO (dati ufficiali letti direttamente), DA GUIDA (fonti validate), DA VERIFICARE (ipotesi o fonti in conflitto). Flag PRE_1.0 se il consiglio viene da una fonte precedente alla 1.0. Nessun valore 'dopo' stimato a mano.",
 "nota_confermato":"Nessun consiglio è ancora CONFERMATO: le note ufficiali GGG sono state lette solo tramite riassunti (poe-vault, ConquestCapped) e la copia di poe2db letta è pre-1.0.",
 "prossimo_livello":{
  "livello":8,
  "scelte":[
   {"id":"l8-res-freddo","titolo":"Chiudere la resistenza al freddo prima del boss dell'Atto 1",
    "perche":"Il boss dell'Atto 1 fa danni da freddo e la tua resistenza al freddo è 0%. La difesa è il tuo punto debole storico.",
    "categoria":"difesa","opzioni":[
     opt("clearfell","Ricompensa di Clearfell","missione · +10% res. freddo permanente",
         ["Gratis e permanente","Non occupa slot di equipaggiamento"],["Solo +10%: da sola non basta"],
         "DA GUIDA",[AA],effetto="+10% resistenza al freddo (dichiarato dalla guida)",
         nota="Dalla schermata la res. al freddo è 0%: probabilmente la ricompensa non è ancora presa."),
     opt("vendor-res","Oggetto con res. freddo","venditore o drop · cambia uno slot",
         ["Può dare più del +10%","Puoi unire vita e resistenza sullo stesso pezzo"],["Costa oro o un orb","Rischi di perdere altri modificatori del pezzo che togli"],
         "DA GUIDA",[M],pre=True),
     opt("runa-res","Runa di resistenza","runa su armatura · non sugli scettri",
         ["Non sostituisce l'oggetto","Si cambia facilmente"],["Serve un oggetto con slot runa libero e la runa giusta"],
         "DA GUIDA",[M],pre=True)]},
   {"id":"l8-secondo-servitore","titolo":"Secondo servitore con lo Spirito",
    "perche":"Hai 100 di Spirito e un solo Skeletal Warrior attivo (dallo scettro). Le guide 1.0 puntano sugli Skeletal Arsonist presto.",
    "categoria":"servitori","opzioni":[
     opt("freythorn","Freythorn (+30 Spirito) poi Arsonist","missione Atto 1 · poi gemma Skeletal Arsonist",
         ["Tieni il Warrior come tank e aggiungi danno","+30 Spirito permanenti"],["Devi completare Freythorn prima"],
         "DA GUIDA",[AA]),
     opt("arsonist-subito","Skeletal Arsonist subito","gemma · prende Spirito libero se basta",
         ["Danno di fuoco a distanza subito, in linea con le guide 1.0"],["Costo in Spirito dell'Arsonist: dato mancante, potrebbe non starci insieme al Warrior"],
         "DA GUIDA",[AA,M]),
     opt("unearth","Più Unearth","già in tuo possesso · nessuno Spirito",
         ["Nessun costo in Spirito","Distrae i nemici"],["In 1.0 i servitori di Unearth hanno 30% di danno ridotto"],
         "DA GUIDA",[PV,M])]},
   {"id":"l8-danno","titolo":"Danno principale per l'Atto 1",
    "perche":"Oggi il danno principale nel codice PoB2 è Flame Wall. Incinerate è il tuo obiettivo, ma nessuna guida validata lo usa.",
    "categoria":"danno","opzioni":[
     opt("flamewall-supporti","Supporti su Flame Wall","Faster Cast I · Wall Fortress · Mobility",
         ["Rinforza l'abilità che hai già","Flame Wall potenzia anche i servitori di fuoco"],["Flame Wall resta un danno lento contro i boss"],
         "DA GUIDA",[AA],nota="Hai già Prolonged Duration I su Flame Wall: la guida usa altri supporti, tieni il tuo se ti trovi bene."),
     opt("incinerate","Incinerate appena disponibile","gemma · danno principale della tua build",
         ["È il cuore della build che vuoi","Incinerate è tra gli incantesimi potenziati in 1.0"],["Nessuna guida validata lo usa con i servitori","Livello richiesto della gemma: dato mancante"],
         "DA VERIFICARE",[CC]),
     opt("elemental-weakness","Elemental Weakness sui boss","maledizione · Faster Cast I · Heightened Curse · Efficiency I",
         ["Aumenta il danno di tutti, servitori compresi","Già prevista dalla tua build"],["Non è danno diretto: utile soprattutto sui boss"],
         "DA GUIDA",[AA,OL])]}
  ]},
 "fasi":[
  {"id":"atto1","nome":"Atto 1","livelli":"1-13 circa","stato":"corrente",
   "obiettivo":"Arrivare al boss con res. al freddo alta, secondo servitore attivo e Flame Wall rinforzata.",
   "passi":[
    passo("a1-clearfell","Ricompensa di Clearfell: +10% res. al freddo","DA GUIDA",[AA],tipo="difesa"),
    passo("a1-ogham","Ogham Manor: +20 vita massima","DA GUIDA",[AA],tipo="difesa"),
    passo("a1-freythorn","Freythorn: +30 Spirito","DA GUIDA",[AA],tipo="spirito"),
    passo("a1-punti-armi","Hunting Grounds e Ogham Farmlands: punti passivi per il set di armi","DA GUIDA",[AA],tipo="passivi"),
    passo("a1-flamewall","Flame Wall con Faster Cast I, Wall Fortress, Mobility","DA GUIDA",[AA]),
    passo("a1-arsonist","Skeletal Arsonist con Multiple Projectiles, Elemental Armament, Faster Attack I","DA GUIDA",[AA]),
    passo("a1-pain","Pain Offering (buff all'esercito) con Efficiency I, Prolonged Duration I, Magnified Area I","DA GUIDA",[AA,M]),
    passo("a1-ew","Elemental Weakness sui boss con Faster Cast I, Heightened Curse, Efficiency I","DA GUIDA",[AA]),
    passo("a1-incinerate","Incinerate come danno principale quando disponibile","DA VERIFICARE",[CC],nota="Adattamento alla tua build: nessuna guida validata lo usa, va provato in gioco."),
    passo("a1-spark","Spark con esposizione al fuoco: le guide usano Frost Bomb con Potent Exposure; Exposure in 1.0 passa da -20% a -30%","DA VERIFICARE",[AA,CC],nota="La tua idea Spark + Fire Exposure non è in nessuna guida validata."),
    passo("a1-raging","Dopo The King in the Mists: Raging Spirits","DA VERIFICARE",[M,OL],pre=True,nota="Maxroll (pre-1.0) li prende da gemma; Outputlag (1.0) li evoca con Volcano: fonti in conflitto."),
    passo("a1-vendor","Controlla il venditore a ogni livello: res. freddo e fulmine, vita","DA GUIDA",[M,AA],pre=True,tipo="difesa")]},
  {"id":"atto2","nome":"Atto 2","livelli":"dato mancante","stato":"futuro",
   "obiettivo":"Prima ascendenza e res. al fulmine per il boss dell'Atto 2.",
   "passi":[
    passo("a2-spires","Spires of Deshar: +10% res. al fulmine","DA GUIDA",[AA],tipo="difesa"),
    passo("a2-titans","Valley of the Titans: +1 slot charm","DA GUIDA",[AA],tipo="difesa"),
    passo("a2-ascend","Trial of the Sekhemas: primi 2 punti ascendenza (vedi scelta)","DA GUIDA",[M,OL,PV],tipo="ascendenza"),
    passo("a2-flamm","Flammability al posto di Enfeeble","DA GUIDA",[M],pre=True)],
   "scelte":[
    {"id":"a2-prima-ascendenza","titolo":"Prima ascendenza Infernalist","perche":"Le fonti validate non concordano sul primo nodo.","categoria":"ascendenza","opzioni":[
      opt("hound","Infernal Hound (Loyal Hellhound)","segugio di fuoco",
          ["Prima scelta nella guida Maxroll","In 1.0 non è più Companion e ha il comando carica-ed-esplodi"],["Il testo dei nodi in 1.0 non è ancora riletto su poe2db"],
          "DA GUIDA",[M,PV],pre=True),
      opt("magus","Demon Magus (Vassal of K'Tash)","nuovo in 1.0",
          ["Prima scelta della versione 1.0 di Helm Breaker secondo Outputlag"],["Meccanica nuova, pochi dati"],
          "DA VERIFICARE",[OL,PV]),
      opt("altered","Altered Flesh","converte parte del danno fisico subito",
          ["Difensivo, in linea con il tuo punto debole"],["In 1.0 converte in fuoco, non più in caos: il testo letto su poe2db è pre-1.0"],
          "DA VERIFICARE",[M,PV,DBI],pre=True)]}]},
  {"id":"atto3","nome":"Atto 3","livelli":"dato mancante","stato":"futuro",
   "obiettivo":"Priest of the Sun come spettro, res. al fuoco, più Spirito.",
   "passi":[
    passo("a3-jiquani","Jiquani's Machinarium: +10% res. al fuoco","DA GUIDA",[AA],tipo="difesa"),
    passo("a3-azak","Azak Bog: +30 Spirito","DA GUIDA",[AA],tipo="spirito"),
    passo("a3-venom","The Venom Crypts: +30% soglia di alterazione elementale","DA GUIDA",[AA],tipo="difesa"),
    passo("a3-priest","Priest of the Sun (spettro): Temple of Kopec o The Ziggurat Refuge","DA VERIFICARE",[DBP],pre=True,tipo="servitore",nota="Costo 84 Spirito pre-1.0; in 1.0 Bind Spectre costa fino al 35% in meno e gli spettri fanno ~55% di danno in meno a gemma 20."),
    passo("a3-vaal","Alternativa: Vaal Guard come spettri da fine Atto 3 (Utzaal)","DA GUIDA",[OL],tipo="servitore"),
    passo("a3-jeweller","Primi Lesser Jeweller's Orb: terzo slot su Raging Spirits (Feeding Frenzy) e Arsonist (Fire Penetration)","DA GUIDA",[M],pre=True),
    passo("a3-cleric","Skeletal Cleric solo se gli Arsonist muoiono spesso","DA GUIDA",[M],pre=True,tipo="servitore")]},
  {"id":"atto4","nome":"Atto 4","livelli":"dato mancante","stato":"futuro",
   "obiettivo":"Nessuna fonte validata dà indicazioni specifiche per l'Atto 4.","passi":[
    passo("a4-ascend","Punti ascendenza 3-4: Beidat's Will (più Spirito massimo)","DA GUIDA",[M],pre=True,tipo="ascendenza",nota="In 1.0 i nodi Beidat riservano il 33% della vita (prima 25%).")]},
  {"id":"interludi","nome":"Interludi","livelli":"dato mancante","stato":"futuro",
   "obiettivo":"Nessuna fonte validata copre gli interludi.","passi":[]},
  {"id":"mappe","nome":"Mappe","livelli":"dato mancante","stato":"futuro",
   "obiettivo":"Difese da endgame prima di spingere i tier.",
   "passi":[
    passo("m-res","Res. elementali al 75% e caos al 60% o più","DA GUIDA",[MA],pre=True,tipo="difesa"),
    passo("m-es","Energy Shield con Grim Feast (servono circa 400 ES)","DA GUIDA",[MA,M],pre=True,tipo="difesa"),
    passo("m-block","Scudo o focus con blocco","DA GUIDA",[MA,OL],tipo="difesa"),
    passo("m-beidat-hand","Beidat's Hand solo con 2000+ vita e circa 60% res. al caos","DA GUIDA",[M,MA],pre=True,tipo="ascendenza"),
    passo("m-detonate","Detonate Dead o Flame Wall come abilità d'endgame","DA GUIDA",[MA],pre=True)]}
 ],
 "alternative_in_attesa":[
  {"testo":"Terzo interludio: +40 Spirito","fonte":"poevault-minion-leveling","nota":"Fonte IN ATTESA e dichiaratamente da aggiornare per la 1.0"},
  {"testo":"Endgame a spettri (Powered Zealot) con Cleric, Storm Mage, Frost Mage","fonte":"poevault-spectre","nota":"Fonte IN ATTESA, pre-1.0"},
  {"testo":"Infernal Covenant con 3 aure (Beidat, Ghorr, K'Tash)","fonte":"aoeah-minion-1.0","nota":"Fonte IN ATTESA, scritta prima del lancio"}]
}
json.dump(piano,open(D+'piano.json','w'),ensure_ascii=False,indent=1)

def sv(id,nome,tipo,ruolo,spirito,spirito_orig,livello,dove,note,fonti,aff,pre=False,possesso=False,consigliato=None):
    return {"id":id,"nome":nome,"tipo":tipo,"ruolo":ruolo,"spirito":spirito,"spirito_origine":spirito_orig,"livello":livello,
            "dove":dove,"note":note,"fonti":fonti,"affidabilita":aff,"pre_1_0":pre,"in_uso":possesso,"consigliato_fase":consigliato}
serv={"schema":"servitori/v1","aggiornato":OGGI,
 "spirito":{"totale":100,"totale_origine":"screenshot 12/12","usato":None,"libero":None,
            "nota":"La schermata del gioco mostra solo il massimo (100). PoB2 indica 0 riservato con Skeletal Warrior attivo: valore non affidabile."},
 "fonti_spirito":[
  {"nome":"Freythorn (Atto 1)","valore":30,"fonti":[AA],"affidabilita":"DA GUIDA"},
  {"nome":"Azak Bog (Atto 3)","valore":30,"fonti":[AA],"affidabilita":"DA GUIDA"},
  {"nome":"Beidat's Will (ascendenza)","valore":None,"fonti":[M],"affidabilita":"DA GUIDA","pre_1_0":True}],
 "servitori":[
  sv("skeletal-warrior","Skeletal Warrior","gemma (dallo scettro)","tank",None,None,"in uso","Beryl Rattling Sceptre","Ce l'hai: concesso dallo scettro a livello 2.",[AA],"DA GUIDA",possesso=True,consigliato="atto1"),
  sv("unearth","Unearth","gemma","carne da macello",None,None,"in uso","gemma","In 1.0 i servitori di Unearth hanno 30% di danno ridotto (prima 50%).",[PV,M],"DA GUIDA",possesso=True,consigliato="atto1"),
  sv("skeletal-arsonist","Skeletal Arsonist","gemma","danno",None,None,"dato mancante","gemma","Base del danno nelle guide 1.0 (Arsonist Army).",[AA,M,MB],"DA GUIDA",consigliato="atto1"),
  sv("raging-spirits","Raging Spirits","gemma / Volcano","danno",None,None,"dopo The King in the Mists","gemma","Maxroll (pre-1.0) da gemma; Outputlag (1.0) li evoca con Volcano.",[M,OL],"DA VERIFICARE",pre=True,consigliato="atto1"),
  sv("infernal-hound","Infernal Hound","ascendenza","danno + esplosione",None,None,"prima ascendenza","Trial of the Sekhemas","In 1.0 non è più Companion; Loyal Pack aggiunge 2 segugi.",[PV,GGG],"DA GUIDA",consigliato="atto2"),
  sv("demon-magus","Demon Magus","ascendenza (Vassal of K'Tash)","danno",None,None,"ascendenza","Trial of the Sekhemas","Nuovo in 1.0.",[PV,OL],"DA VERIFICARE",consigliato="atto2"),
  sv("priest-of-the-sun","Priest of the Sun","spettro","danno di fuoco + supporto",84,"poe2db pre-1.0","Atto 3","Temple of Kopec, The Ziggurat Refuge","Proiettile di fuoco, raggio (cd 20 s), minisole (cd 15 s). In 1.0 Bind Spectre costa fino al 35% in meno e gli spettri fanno ~55% di danno in meno.",[DBP,CC],"DA VERIFICARE",pre=True,consigliato="atto3"),
  sv("vaal-guard","Vaal Guard","spettro","danno (bombe)",None,None,"fine Atto 3","Utzaal","Spettro consigliato da Outputlag per la campagna.",[OL],"DA GUIDA",consigliato="atto3"),
  sv("skeletal-cleric","Skeletal Cleric","gemma","supporto (cura servitori)",None,None,"gemma liv. 13 (opzionale)","gemma","In 1.0 20% di danno ridotto (prima 40%). Solo se gli Arsonist muoiono spesso.",[M,PV],"DA GUIDA",pre=True,consigliato="atto3"),
  sv("storm-mage","Skeletal Storm Mage","gemma","danno",None,None,"dato mancante","gemma","In 1.0 20% di danno ridotto (prima 30%). Endgame nelle guide Maxroll.",[MA,MB,PV],"DA GUIDA",pre=True,consigliato="mappe"),
  sv("adorned-miscreation","Adorned Miscreation","spettro","tank",None,None,"dato mancante","dato mancante","Il tuo tank previsto: non verificato su poe2db né citato dalle fonti validate.",[],"DA VERIFICARE")]}
json.dump(serv,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

s=json.load(open('/mnt/project-files/pob2/stato_12122026.json'))
s['schema']='stato/v1'
s['fonte']='C:\\progetti\\POE2_I\\code_12122026.txt'
s['posizione']={"atto":1,"zona":"Clearfell Encampment","origine":"screenshot 12/12"}
s['dps']=[
 {"nome":"Flame Wall","tipo":"abilità","valore":round(s['dps_abilita_principale']['CombinedDPS'],2),"origine":"PoB2 CombinedDPS (abilità principale del codice)","nota":"PoB2 non allineato alla 1.0 (targetVersion 0_1)"},
 {"nome":"Incinerate","tipo":"abilità","valore":None,"origine":None,"nota":"Non ancora nel build"},
 {"nome":"Spark","tipo":"abilità","valore":None,"origine":None,"nota":"Il codice PoB2 contiene il DPS solo dell'abilità principale"},
 {"nome":"Skeletal Warrior","tipo":"servitore","valore":None,"origine":None,"nota":"Serve un export con Skeletal Warrior come abilità principale"}]
s['effetti']=[{"nome":"Fire Exposure","attivo":False,"nota":"Non nel build"},{"nome":"Elemental Weakness","attivo":False,"nota":"Non nel build"}]
s['aggiornato']=OGGI
json.dump(s,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

st={"schema":"storico/v1","voci":[
 {"id":"2026-12-12-registro","data":"2026-12-12","sezione":"fonti","cosa":"Registro fonti iniziale: 20 fonti, 4 ufficiali validate di default","perche":"Primo passo del progetto","fonti":[]},
 {"id":"2026-12-12-validazioni","data":"2026-12-12","sezione":"fonti","cosa":"Validate 3 guide Maxroll e 5 fonti 1.0 (poe-vault ×2, ConquestCapped, Mobalytics AaronActionRPG, Outputlag)","perche":"Decisione di Giuseppe in chat","fonti":[M,MA,MB,'poevault-hotfix-tracker',PV,CC,AA,OL]},
 {"id":"2026-12-12-pre10","data":"2026-12-12","sezione":"piano","cosa":"Introdotto il flag PRE_1.0 per i consigli da fonti precedenti alla 1.0","perche":"Decisione di Giuseppe","fonti":[]},
 {"id":"2026-12-12-stato","data":"2026-12-12","sezione":"stato","cosa":"Primo stato reale: Eliha, Witch liv. 7, Atto 1. Difese dallo screenshot (prevalgono su PoB2)","perche":"Export PoB2 code_12122026.txt + screenshot","fonti":[]},
 {"id":"2026-12-12-piano-v1","data":"2026-12-12","sezione":"piano","cosa":"Prima versione del piano: scelte per il livello 8, fasi Atto 1 → Mappe, tabella servitori","perche":"Costruito solo da fonti VALIDATE; Incinerate, Spark ed Adorned Miscreation marcati DA VERIFICARE perché nessuna guida validata li usa","fonti":[AA,M,MA,MB,OL,CC,PV,DBP,DBI]}]}
json.dump(st,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print('ok')
