"""Controllo fonti del 29/12/2026: aggiorna fonti.json, piano.json, servitori.json, storico.json e versione.json. Si lancia una volta sola."""
import json, os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','')
L=lambda n:json.load(open(R+n+'.json',encoding='utf-8'))
def S(n,d): open(R+n+'.json','w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1))
OGGI='2026-12-29'
MR,MO,RB,OL='metaroad-minion-army-1.0','mobalytics-aaron-levelling','rankedboost-minion-infernalist-1.0','outputlag-witch-class-1.0'
f=L('fonti'); F={s['id']:s for s in f['fonti']}
f['aggiornato']=OGGI; f['versione_gioco_corrente']='1.0.1 Hotfix 7'
def av(i,t,**k):
    F[i]['ultima_verifica']=OGGI; F[i].setdefault('avvisi',[]).append(t); F[i].update(k)
av(MR,'29/12: aggiornata il 26/12 per la 1.0.1. Volcano di nuovo consigliato; Muster al posto di Chaos Attunement sulle Vaal Guard; Vulnerability come maledizione; Skeletal Storm Mage al posto del Reaver; nelle mappe il Demon Magus usa Detonate Dead e Living Bomb.',
   ultimo_aggiornamento='2026-12-26',versione_gioco='1.0.1',
   sintesi="Percorso di Helm Breaker (Maxroll) aggiornato alla 1.0.1: Volcano, Raging Spirits e Arsonist, Unearth, Frost Bomb, Pain Offering; Vaal Guard con granate dall'Atto 4, Skeletal Cleric negli Atti 5-6, Storm Mage nelle mappe, Plague Harvester alla fine. Nelle mappe il Demon Magus crea i Raging Spirits con Detonate Dead e Living Bomb. Ascendenza: Vassal of K'Tash, Loyal Hellhound, Altered Flesh. Priorità: livelli servitori su scettro, elmo e amuleto, poi Spirito.")
F[MR]['avvisi']=[a for a in F[MR]['avvisi'] if not a.startswith('Dice che Volcano')]
av(MO,"29/12: aggiornata il 28/12. Ricompense degli Atti 1-4 invariate; Atti 5 e 6 ancora assenti e Interludi ancora in tabella.",ultimo_aggiornamento='2026-12-28')
av(RB,"29/12: controllata dal sito sulla 1.0.1 (24/12). Ascendenza e spettri invariati. Consiglia ancora Feeding Frenzy II su Ravenous Swarm, ma dalla 1.0.1 lo sciame conta come non danneggiabile e quel supporto non vale: su questo punto prevale poe2db.",versione_gioco='1.0 (controllata sulla 1.0.1)')
av(OL,'29/12: nessun aggiornamento dal 16/12, non cita la 1.0.1. Livelli delle gemme e ascendenza invariati.')
for i in ['rankedboost-crafting-1.0','outputlag-crafting-1.0','outputlag-best-minion-1.0','luxthos-infernalist-leveling-1.0','conquestcapped-patch-1.0','poevault-patch-classi','poevault-hotfix-tracker','poe2db-infernalist','poe2db-priest-of-the-sun','poe2db-plague-harvester','poe2db-quest','poe2db-nodi-1.0.1']: F[i]['ultima_verifica']=OGGI
h=F['ggg-patch-1.0.1-hotfix']
h.update(titolo='1.0.1 Hotfix 1-7',link='https://allpatchnotes.com/g/path-of-exile-2/1-0-1-hotfix-7',versione_gioco='1.0.1 Hotfix 7',ultimo_aggiornamento=OGGI,ultima_verifica=OGGI,
  sintesi="Sette hotfix tra il 23 e il 29/12. Dall'1 al 5: Pale Sovereign, crash, proiettili a catena, Waystone, effetto del tempio disattivato. Il 7 (29/12) corregge un crash con Zalatl's Ire corrotto. Nulla sulla build in quelli letti.")
h['avvisi'].append("29/12: il testo dell'Hotfix 6 non è ancora leggibile da nessuna copia (è etichettato «correzioni e PvE»): da rileggere al prossimo giro.")
def nuova(id,titolo,autore,sito,link,ver,pub,agg,sint,al,tipo,pert,avv,crit):
    if id in F: return
    f['fonti'].append(dict(id=id,titolo=titolo,autore=autore,sito=sito,link=link,versione_gioco=ver,data_pubblicazione=pub,ultimo_aggiornamento=agg,ultima_verifica=OGGI,sintesi=sint,alimenta=al,stato='IN ATTESA',ufficiale=False,tipo=tipo,pertinenza_build=pert,letta_direttamente=True,avvisi=avv,pre_1_0=False,criteri=crit))
nuova('kamilabs-demon-magus-1.0','Demon Magus Impale Infernalist','Kami (build di FIDISTI)','kami-labs.fr','https://kami-labs.fr/en/path-of-exile-2/builds-path-of-exile-2/build-sorciere-demon-magus-impale-infernalist-saison-1-0/','1.0','2026-12-15','2026-12-22',"Sei Plague Harvester con Ravenous Swarm che sfrutta Impale; Demon Magus con Detonate Dead. Beidat's Hand per l'Energy Shield, senza Infernal Hound.",['servitori','ascendenza'],'guida build','media',["Danno soprattutto fisico: il fuoco serve solo all'inizio."],dict(servitori=2,fuoco=1,fulmine=1,freddo=1,es=2,vita=1,mana=1))
nuova('ninthsky-ravenous-swarm-1.0','Ravenous Swarm Infernalist Build Guide (PoE2 1.0)','Berkay Erdinç (build di FIDISTI)','ninthskygames.com','https://ninthskygames.com/en/poe2/guides/ravenous-swarm-infernalist','1.0','2026-12-21','2026-12-22',"Vaal Guard dall'Atto 3, Plague Harvester dalle prime mappe, Ravenous Swarm e uno scheletro per tipo. Ascendenza: Vassal of K'Tash, Altered Flesh, Beidat's Hand, Beidat's Will.",['servitori','ascendenza'],'guida build','media',['Stessa build di kami-labs.','Non indica i costi in Spirito.'],dict(servitori=2,fuoco=1,fulmine=1,es=2,vita=1))
nuova('necrohorde-minion-1.0','PoE 2 Minion Builds (1.0)','non indicato','necrohorde.com','https://necrohorde.com/minion-builds','1.0.0c',None,'2026-12-17','Elenco delle build a servitori: Minion Army Infernalist come inizio più facile, Demon Magus più difficile. Nessun costo in Spirito per spettro.',['servitori'],'elenco build','bassa',['È un riassunto di altre guide.'],dict(servitori=2,fuoco=1))
nuova('pathofexile2build-infernalist-1.0','PoE2 Infernalist Builds 1.0: Spectre & ED Contagion','Yieng','pathofexile2build.com','https://pathofexile2build.com/infernalist/build','1.0','2026-12-20','2026-12-20','Tre build: spettri Plague Harvester (Vaal Guard 32 Spirito, Plague Harvester 84), Essence Drain e Contagion, Flameblast in Demon Form.',['servitori','ascendenza'],'guida build','media',['La build a spettri è fisica; quella a fuoco non usa servitori.'],dict(servitori=2,fuoco=1,fulmine=1,caos=1,es=2,vita=1))
nuova('poebuilds-cultist-archer-1.0','Demon Magus & Bind Spectre Infernalist Build','Nihilus_Ancients','poebuilds.cc','https://www.poebuilds.cc/poe2/build/HH9QTes8VhM','1.0','2026-12-11',None,'Scheda di un personaggio liv. 96 con spettri Cultist Archer, Infernal Hound e supporti di fuoco. Prism Guardian e Morior Invictus.',['servitori'],'scheda personaggio','media',['È una scheda, non una guida: nessun percorso di livellamento.'],dict(servitori=2,fuoco=2,es=2,vita=1))
F['kamilabs-demon-magus-1.0']=next(s for s in f['fonti'] if s['id']=='kamilabs-demon-magus-1.0')
next(s for s in f['fonti'] if s['id']=='poebuilds-cultist-archer-1.0')['cautela']={'punti':15,'motivo':'Scheda di un personaggio, non una guida.'}
S('fonti',f)

p=L('piano'); p['aggiornato']=OGGI; p['livello_riferimento']=47
p['prossimo_livello']={'livello':48,'scelte':[],'nota':"Sei al liv. 47, Infernalist con Infernal Hound e Demon Magus; spettri Plague Harvester, Adorned Miscreation e Vaal Guard con granate. Le opzioni calcolate da PoB2 sono in upgrade.json, fascia 46-50."}
P={x['id']:x for a in p['fasi'] for x in a['passi']}
P['a3-jiquani']['nota']='Porta la res. al fuoco dal 67% (PoB2, 28/12) al limite del 75%. Se in gioco sei già al 75%, è fatta.'
P['a3-swarm']['nota']="Ti servono 30 Spirito liberi: oggi sei a 0. Dalla 1.0.1 conta come servitore non danneggiabile, quindi Feeding Frenzy non vale su di lui; Metaroad usa Rapid Attacks I."
P['a3-fuoco']['nota']="Sei al 67% (PoB2, 28/12): manca poco. Il nodo sposta sul fuoco parte dei danni fisici, freddo e fulmine. Tieni anche un Dousing Charm, perché puoi prendere fuoco."
P['a3-vaal']['testo']='Vaal Guard che lancia granate (a Utzaal, fine atto): spettro di fuoco'
P['a3-vaal']['nota']="Fatto: è nella tua squadra dal 28/12, nelle retrovie. Resta da leggere il costo in gioco: 32 Spirito per le guide, 50 per poe2db e PoB2."
P['a3-jeweller'].update(testo='Feeding Frenzy I su Raging Spirits',nota="Fatto. Non metterlo su Ravenous Swarm: dalla 1.0.1 lo sciame conta come non danneggiabile e Feeding Frenzy vale solo per i servitori danneggiabili.",fonti=[MR,'poe2db-nodi-1.0.1'])
P['a3-incinerate'].update(testo='Incinerate: la stai già usando',fonti=['poe2db-nodi-1.0.1','ggg-patch-1.0.1'],nota="PoB2 la dà a 183 DPS (28/12), senza contare Wildfire. In gioco si carica da sola con le azioni dei servitori (confermato da te il 27/12). Nessuna delle 4 guide la usa.")
P['a4-vaal']['nota']='Sei a 0 Spirito libero: la prossima arriva solo con altro Spirito o togliendo un servitore. Costo: 32 per RankedBoost e Metaroad, 50 per poe2db e PoB2; vale quello che leggi in gioco.'
P['a4-vaal']['fonti']=[RB,MR]
P['a4-bind'].update(testo='Supporti di Bind Spectre per le Vaal Guard: Feeding Frenzy I, Multishot II, Brutality II, Muster',nota="Metaroad ha messo Muster al posto di Chaos Attunement (26/12). Per la tua Vaal Guard segui prima il confronto PoB2 in «Gemme»: il suo danno è di fuoco. Multishot II chiede uno slot Destrezza.")
P['a4-vuln'].update(fonti=[RB,MR],nota="Ora la consigliano sia RankedBoost sia Metaroad, ma aumenta il danno fisico. La tua squadra e i tuoi incantesimi puntano sul fuoco: per te resta migliore Elemental Weakness, che il Demon Magus lancia già.")
P['m-detonate'].update(testo='Detonate Dead lanciato dal Demon Magus, con la gemma non oltre il liv. 12; Metaroad ci affianca Living Bomb',fonti=[RB,MR],nota="Servono a far creare i Raging Spirits al Magus. Living Bomb ce l'hai già montata: una conferma della tua scelta. Il limite del liv. 12 è di RankedBoost.")
mp=next(a for a in p['fasi'] if a['id']=='mappe')
if 'm-storm' not in P: mp['passi'].append(dict(id='m-storm',testo='Uno Skeletal Storm Mage: Shock sui nemici e un tipo di servitore in più per Muster',affidabilita='DA GUIDA',pre_1_0=False,fonti=[MR,RB],tipo='servitore',nota="Metaroad lo ha messo al posto dello Skeletal Reaver (26/12). Per RankedBoost ne basta uno.",consulta='Skeletal Storm Mage'))
at3=next(a for a in p['fasi'] if a['id']=='atto3'); c=at3['scelte'][0]
c['perche']="Infernal Hound e Demon Magus sono già presi. Metaroad e RankedBoost indicano entrambe Altered Flesh come passo dopo; Beidat's Will è l'alternativa se ti serve Spirito."
c['opzioni']=[o for o in c['opzioni'] if o['id']!='magus']
al=next(o for o in c['opzioni'] if o['id']=='altered'); al['pro'][2]='È il prossimo passo per tutte e due le guide che danno un ordine'
al['contro'][0]='Funziona bene solo con la res. al fuoco alta: sei al 67% (PoB2, 28/12), portala prima al 75%'
at3['obiettivo']="Res. al fuoco al 75%, altri 30 Spirito e la Vaal Guard con granate di Utzaal."
S('piano',p)

s=L('servitori'); s['aggiornato']=OGGI
s['spirito'].update(libero=0,nota='Spirito libero in gioco: 0 (Giuseppe, 28/12). PoB2: 234 totale, -1 libero, senza contare gli Skeletal Warrior.')
M={m['id']:m for m in s['servitori']}
M['demon-magus'].update(in_uso=True,livello='in uso (gemma liv. 12)',note="Lancia Elemental Weakness, Living Bomb ed Ember Fusillade. Metaroad nelle mappe usa proprio Living Bomb, con Detonate Dead, per fargli creare i Raging Spirits. Il mana dei suoi incantesimi (a metà costo) lo paghi tu.")
M['vaal-guard-granate'].update(fonti=['pob2-spectres-data',RB,MR],note="Con Multishot II, Elemental Armament I e Feeding Frenzy I. Sta nelle retrovie (Giuseppe, 28/12): ha metà della vita del Plague Harvester.")
s['servitori']=[m for m in s['servitori'] if m['id']!='vaal-guard']
M['ravenous-swarm'].update(note="Ti servono 30 Spirito liberi. Dalla 1.0.1 conta come non danneggiabile: Feeding Frenzy non vale su di lui.")
M['storm-mage'].update(fonti=[MR,RB,'poevault-patch-classi'],note="In 1.0 20% di danno ridotto (prima 30%). Ne basta uno, per lo Shock. Metaroad lo ha messo al posto dello Skeletal Reaver (26/12).")
S('servitori',s)

t=L('storico')
def voce(id,sez,cosa,perche,fonti):
    if not any(v['id']==id for v in t['voci']): t['voci'].append(dict(id=id,data=OGGI,sezione=sez,cosa=cosa,perche=perche,fonti=fonti))
voce('2026-12-29-fonti','fonti',"Riverificate le 4 guide in uso, le 2 del crafting e le fonti ufficiali: nessuna scaduta. Hotfix 6 e 7 della 1.0.1 (29/12): il 7 corregge un crash, il testo del 6 non è ancora leggibile. 5 guide nuove in archivio, nessuna batte le 4 in uso.",'Attività pianificata del martedì',[MR,MO,RB,OL,'ggg-patch-1.0.1-hotfix'])
voce('2026-12-29-metaroad','piano',"Metaroad aggiornata alla 1.0.1: Muster al posto di Chaos Attunement sulle Vaal Guard, Volcano di nuovo utilizzabile, Storm Mage al posto del Reaver, Demon Magus con Detonate Dead e Living Bomb nelle mappe. Vulnerability resta sconsigliata per la build a fuoco.",'Aggiornamento della guida del 26/12',[MR])
voce('2026-12-29-swarm','piano',"Tolto il consiglio di Feeding Frenzy su Ravenous Swarm: dalla 1.0.1 lo sciame conta come servitore non danneggiabile.",'Patch 1.0.1, confermata su poe2db e Metaroad',['ggg-patch-1.0.1','poe2db-nodi-1.0.1',MR])
voce('2026-12-29-stato','piano',"Piano riallineato al liv. 47: Demon Magus e Vaal Guard segnati come fatti, prossima ascendenza Altered Flesh (alternativa Beidat's Will), res. al fuoco al 67%, Spirito libero 0.",'Il piano era fermo al liv. 33',[MR,RB])
S('storico',t)
S('versione',{'schema':'versione/v1','versione':'v5.27 · 29/12/2026','id':'2026-12-29-v5.27','novita':[
 'Controllo fonti del martedì: nessuna guida scaduta, nessuna guida nuova batte le 4 in uso',
 'Metaroad è passata alla 1.0.1: Muster sulle Vaal Guard, Volcano di nuovo utilizzabile, Living Bomb confermata sul Demon Magus',
 'Ravenous Swarm: Feeding Frenzy non vale più su di lui dalla 1.0.1, consiglio tolto',
 "Consigli per atto riallineati al liv. 47; prossima ascendenza: Altered Flesh"]})
