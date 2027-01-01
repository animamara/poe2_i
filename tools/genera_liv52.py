"""Aggiorna data/*.json al liv. 52 (01/01/2027, Atto 4): 2 Vaal Guard al posto del 3° Skeletal Warrior, Hulking Minions sul segugio
(al posto di Meat Shield II), Flameblast 13 montato, Havoc Rosary (Solar Amulet, +14 Spirito), Gale Knot (Ruby Ring), Robust Rune nell'elmo,
Glacial Rune nella corazza. Resistenze tutte al limite (fuoco 102, freddo 78, fulmine 89 prima del limite).
Domande del 01/01: scettro (tenere, migliorare con un Exalted o cambiare) e Flameblast al posto di Fireball.
Uso: genera_liv52.py upgrade_liv52.tsv stato_export.json ehp_liv52.json  (ATTENZIONE: appende a storico.json)"""
import json,os,sys
D=os.path.join(os.path.dirname(__file__),'..','data')+'/'
R={l.split('\t')[0]:json.loads(l.split('\t',1)[1]) for l in open(sys.argv[1]) if l.split('\t',1)[1].strip()}
NEW=json.load(open(sys.argv[2])); EHP=json.load(open(sys.argv[3]))
n0=lambda v: f"{v:,.0f}".replace(',','.')
MIN={'Skeletal Warrior','Raging Spirits','Summon Infernal Hound','Spectre: Plague Harvester','Spectre: Adorned Miscreation','Spectre: Vaal Guard'}
HO='Summon Infernal Hound'; SP='Spectre: Plague Harvester'; SC='Spectre: Adorned Miscreation'; VG='Spectre: Vaal Guard'
def vals(r):
    v={}
    for g in r['gruppi']:
        n=g['nome']
        if n in ('','Elemental Weakness','Demon Magus','Heart of Ice'): continue
        x=g['minion_dps'] if n in MIN else (g['dps'] or g['dot'])
        k='dps:'+n
        if k in v: continue   # seconda Vaal Guard: stesso DPS
        v[k]=None if x is None else round(x,2)
    for k in ('vita','es','res_fuoco','res_freddo','res_fulmine','res_caos','spirito_libero'): v[k]=round(r[k],2)
    return v
PSL0=R['attuale']['spirito_libero']
A=vals(R['attuale'])
def d(k,n):
    return vals(R[k]).get('dps:'+n)
fmt=lambda v: f"{v:.1f}".replace('.',',')
f0=lambda v: n0(v)
OL='outputlag-witch-class-1.0'
DPSN=['Spark','Fireball','Flameblast','Incinerate','Flame Wall','Raging Spirits','Skeletal Warrior',HO,SP,SC,VG]
GIOCO={'dps:'+n:None for n in DPSN}
SPARK_MURO=d('spark_senza_muro','Spark'); FB_MURO=d('spark_senza_muro','Fireball')
ORIG=("Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 01/01 (liv. 52): nemico senza resistenze, penalità resistenze Atto 4 (-30%, come nel tuo PoB2), "
      "Spark liv. 12 (Rapid Casting I + Pierce I + Projectile Acceleration) con i proiettili che attraversano Flame Wall liv. 12 (Magnified Area I + Prolonged Duration I), Fireball liv. 11 (Unleash + Considered Casting + Controlled Destruction), "
      "Flameblast liv. 13 (Searing Flame II + Burgeon I: PoB2 0.28 non calcola le cariche), Incinerate liv. 12 (Considered Casting + Searing Flame II + Burgeon II), Raging Spirits liv. 12 (Fire Exposure + Feeding Frenzy I + Infernal Legion I), "
      "spettri Plague Harvester liv. 12 (Brutality II + Minion Splash I + Elemental Army), Adorned Miscreation liv. 12 (Rapid Attacks I + Elemental Armament II + Brutality II) e due Vaal Guard liv. 12 (Multishot II + Fire Attunement + Feeding Frenzy II), "
      "Infernal Hound liv. 13 (Elemental Army + Magnified Area I + Hulking Minions), Skeletal Warrior dello scettro (Meat Shield II + Elemental Army), "
      "Demon Magus liv. 13 con Elemental Weakness 12, Living Bomb 12 ed Ember Fusillade 11: PoB2 0.28 non calcola il suo danno, ma applica la maledizione a tutti i nemici. Ogni opzione è calcolata cambiando solo quella cosa.")
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R.get(id,R['attuale']))}
    x['dopo']['spirito_libero']=None
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':11,'Spark':12,'Elemental Weakness':12,'Flame Wall':12,'Raging Spirits':12,'Skeletal Warrior':6,SP:12,SC:12,VG:12,HO:13,'Incinerate':12,'Flameblast':13}
WALL_NOTA="Alzare Flame Wall aumenta anche il danno che il muro aggiunge ai proiettili di Spark e Fireball che lo attraversano."
GREZZA={12:' con una gemma grezza XII',13:' con una gemma grezza XIII (liv. 52, Int 92: ne hai 98)',14:' con una gemma grezza XIV (liv. 58)'}
def gem(L):
    out=[]
    for n,k,nm,f in [(SP,'spectre','Spectre: Plague Harvester',[]),(SC,'misc','Spectre: Adorned Miscreation',[]),(VG,'vg','Spectre: Vaal Guard',[]),('Spark','spark','Spark',[]),('Flame Wall','wall','Flame Wall',[]),('Fireball','fireball','Fireball',[]),
                     ('Raging Spirits','rs','Raging Spirits',[OL]),('Incinerate','inc','Incinerate',[]),('Flameblast','flameblast','Flameblast',[])]:
        if OGGI[n]>=L or f'{k}{L}' not in R: continue
        out.append(o(f'{k}{L}','gemma',f'{nm} a liv. {L}',f'Alza {nm} a liv. {L} (oggi {OGGI[n]} nell\'export)'+GREZZA.get(L,''),f,
          {'rs':'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi','wall':WALL_NOTA,'spectre':"Lo Spirito dello spettro dipende dal mostro (84 per Plague Harvester), non dal livello della gemma.",
           'misc':'Lo Spirito dello spettro dipende dal mostro (65 in gioco per Adorned Miscreation), non dal livello della gemma.','flameblast':'PoB2 0.28 non calcola le cariche di Flameblast: il numero vale senza cariche.','vg':'Vale per ognuna delle due Vaal Guard. Lo Spirito dello spettro dipende dal mostro (32 in gioco per Vaal Guard), non dal livello della gemma. DPS della granata esplosiva.'}.get(k), pre=(k=='rs')))
    return out
E=lambda k: n0(EHP[k]['ehp'])
SP0=A['dps:'+SP]; SC0=A['dps:'+SC]; VG0=A['dps:'+VG]; I0=A['dps:Incinerate']; H0=A['dps:'+HO]; RS0=A['dps:Raging Spirits']; F0=A['dps:Fireball']; S0=A['dps:Spark']
INC_NOTA="PoB2 calcola solo il danno nel tempo di Incinerate (bruciatura e ignite): DA VERIFICARE in gioco."
FS_NOTA="Firestorm: tempesta che dura 6 s e colpisce più volte l'area. PoB2 la calcola, ma è un'abilità nuova per te: DA VERIFICARE in gioco. Serve una gemma grezza XI."
FB_NOTA="PoB2 0.28 non gestisce le cariche di Flameblast: il suo DPS vero non è calcolabile, il valore mostrato è senza cariche."
FE_NOTA="PoB2 non conta l'esposizione al fuoco che Fire Exposure mette sui nemici (nessuna abilità cambia): il guadagno vero non si vede. Il supporto ha un moltiplicatore di costo del 120%: controlla in gioco lo Spirito dei Raging Spirits (prima 30)."
team=lambda k: sum(x['minion_dps'] or 0 for x in R[k]['gruppi'] if x['nome'] in MIN)
T0=team('attuale'); TS=team('senza_affissi')
TT=lambda k: f"danno della squadra {n0(T0)} → {n0(team(k))} (Vaal Guard {fmt(VG0)} → {fmt(d(k,VG))})"
V0=lambda k: vals(R[k])
fasce=[
 {'id':'f51','livelli':'51-55','gemme_max':13,'titolo':'Livelli 51-55 (adesso, liv. 52)','sottotitolo':"Le gemme salgono a liv. 13 con le gemme grezze XIII (Int 92: ne hai 98).",'opzioni':
   [o('runa_corazza_body_g','oggetto','Corazza: Greater Body Rune al posto della Lesser Iron',f"Vita {n0(A['vita'])} → {n0(V0('runa_corazza_body_g')['vita'])}, scudo {n0(A['es'])} → {n0(V0('runa_corazza_body_g')['es'])} (perdi il 14% della Lesser Iron)",[],"Le resistenze sono tutte al limite: ora le rune servono alla vita."),
    o('runa_stivali_body','oggetto','Stivali: Body Rune al posto della Desert',f"Vita {n0(A['vita'])} → {n0(V0('runa_stivali_body')['vita'])}; fuoco resta al 75% (102 prima del limite, 88 senza la Desert)",[],None),
    o('runa_guanti_body','oggetto','Guanti: Body Rune al posto della Lesser Storm',f"Vita {n0(A['vita'])} → {n0(V0('runa_guanti_body')['vita'])}; fulmine resta al 75% (89 prima del limite, 79 senza la Storm)",[],None),
    o('runa_elmo_robust_g','oggetto','Elmo: Greater Robust Rune al posto della Robust',f"Forza {n0(R['attuale']['str'])} → {n0(R['runa_elmo_robust_g']['str'])} (richiesta {n0(R['attuale']['req_str'])})",[],"Serve solo se un pezzo nuovo chiede più Forza."),
    o('runa_corazza_glacial_g','oggetto','Corazza: Greater Glacial Rune al posto della Glacial',f"Freddo resta al 75% (78 → 82 prima del limite)",[],"Non serve: il freddo è già al limite con l'Havoc Rosary."),
    o('ex_danno_fuoco','oggetto','Scettro: Exalted Orb, se esce danno fuoco agli alleati',TT('ex_danno_fuoco'),[],"Lo scettro ha un solo prefisso libero ed è un oggetto di livello 20: i valori restano bassi. Sui 7 esiti possibili dell'Exalted, 6 aiutano: fuoco (+24%), +1 livello servitori (+17%), fulmine (+15%), freddo (+11%), fisico (+8%), Spirito e mana (+17 Spirito). Solo il mana semplice non serve."),
    o('ex_livelli','oggetto','Scettro: Exalted Orb, se esce +1 livello servitori',TT('ex_livelli'),[],None),
    o('nuovo_spirito_danno','oggetto','Scettro nuovo (livello oggetto 46+): 47% Spirito e 70% danno agli alleati',TT('nuovo_spirito_danno')+f". Spirito {n0(R['attuale']['spirito'])} → {n0(R['nuovo_spirito_danno']['spirito'])}",[],"Esempio: per tenere la squadra a 243 Spirito basta almeno il 30% di Spirito aumentato. Gli Skeletal Warrior restano solo se lo scettro li dà."),
    o('nuovo_spirito_livelli','oggetto','Scettro nuovo (livello oggetto 55+): 47% Spirito e +3 livelli servitori',TT('nuovo_spirito_livelli'),[],None),
    o('nuovo_pieno','oggetto','Scettro nuovo ideale: Spirito, danno agli alleati, +3 livelli, vita servitori, resistenze e velocità agli alleati',TT('nuovo_pieno'),[],"È un esempio ideale per capire quanto vale, non un oggetto che hai visto."),
    o('clasped','oggetto',"Count's Clasped Sceptre al posto del Damnation Grinder",TT('clasped')+f". Spirito {n0(R['attuale']['spirito'])} → {n0(R['clasped']['spirito'])}, niente Skeletal Warrior",[],"Sconsigliato: i 12 Spirito in più oggi non ti servono e perdi il 46% di danno agli alleati."),
    o('misc_muster','supporto','Adorned Miscreation: Muster al posto di Elemental Armament II',f"{fmt(SC0)} → {fmt(d('misc_muster',SC))} con 2 tipi di servitori (spettri + Skeletal Warrior)",[],"Tutti gli spettri contano come un solo tipo; se il gioco conta anche i Raging Spirits il guadagno è più alto (DA VERIFICARE)."),
    o('hound_ms2_al_posto_ma','supporto','Infernal Hound: Meat Shield II al posto di Magnified Area I',f"Vita effettiva {E('attuale_ho')} → {E('hound_ms2_al_posto_ma')}, colpo {fmt(H0)} → {fmt(d('hound_ms2_al_posto_ma',HO))}",[],"Hai messo Hulking Minions al posto di Meat Shield II: il segugio fa più danno ({fmt(d('hound_senza_hulk',HO))} → {fmt(H0)}) ma la vita effettiva è scesa da {E('hound_senza_hulk')} a {E('attuale_ho')}. Se muore spesso, rimetti Meat Shield II al posto di Magnified Area I."),
    o('fs_fireball','gemma','Firestorm al posto di Fireball',f"Firestorm liv. 11 con Considered Casting, Concentrated Area e Controlled Destruction: {fmt(F0)} → {fmt(d('fs_fireball','Firestorm'))}. Mana 53 a lancio, dura 6 s",[],FS_NOTA+" Ora provi Flameblast al posto di Fireball: Firestorm resta un'alternativa."),
    o('rs_senza_fe','supporto','Raging Spirits: Elemental Armament II al posto di Fire Exposure',f"Per spirito {fmt(RS0)} → {fmt(d('rs_senza_fe','Raging Spirits'))} in PoB2, che non conta l'esposizione",[],FE_NOTA),
    o('vg_ff_army','supporto','Vaal Guard: Elemental Army al posto di Feeding Frenzy II',f"Vita effettiva {E('attuale_vg')} → {E('vg_ff_army')}, DPS {fmt(VG0)} → {fmt(d('vg_ff_army',VG))}",[],"Solo se le Vaal Guard muoiono spesso: stanno nelle retrovie."),
    o('misc_army','supporto','Adorned Miscreation: Elemental Army al posto di Brutality II',f"Vita effettiva {E('attuale_mi')} → {E('misc_army')}, DPS {fmt(SC0)} → {fmt(d('misc_army',SC))}",[],"Solo se la Miscreation inizia a morire."),
   ]+gem(13)},
 {'id':'f56','livelli':'56-60','gemme_max':14,'titolo':'Livelli 56-60','sottotitolo':'Dal liv. 58 le gemme salgono a liv. 14 con le gemme grezze XIV','opzioni':gem(14)}]
SERVE={'runa_corazza_body_g':'una Greater Body Rune','runa_stivali_body':'una Body Rune','runa_guanti_body':'una Body Rune','runa_elmo_robust_g':'una Greater Robust Rune','runa_corazza_glacial_g':'una Greater Glacial Rune',
 'ex_danno_fuoco':'un Exalted Orb (esito a caso)','ex_livelli':'un Exalted Orb (esito a caso)','nuovo_spirito_danno':'uno scettro nuovo','nuovo_spirito_livelli':'uno scettro nuovo','nuovo_pieno':'uno scettro nuovo','clasped':'lo scettro che hai già',
 'fs_fireball':'una gemma grezza XI (Firestorm)'}
for x in fasce[0]['opzioni']:
    if x.get('castone',1) is None: x.pop('castone')
    if x['id'] in SERVE: x['serve']=SERVE[x['id']]
up=json.load(open(D+'upgrade.json'))
PSL=A['spirito_libero']; A['spirito_libero']=None
up.update({'schema':'upgrade/v2','aggiornato':'2027-01-01','attuale':A,'origine':ORIG+f" Spirito libero: PoB2 dice {PSL:.0f} (conta Vaal Guard 50 e Miscreation 71, in gioco 32 e 65): l'app usa i costi in gioco.",'fasce':fasce,
 'gioco':dict(GIOCO,origine='nessuno screenshot dei DPS dopo il 18/12 (liv. 18): i DPS mostrati sono solo PoB2',
   nota=f"Solo PoB2 (nessuno screenshot nuovo). Spark {fmt(S0)} con i proiettili che attraversano Flame Wall, {fmt(SPARK_MURO)} senza muro."),
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire. Il DPS dei servitori è per un singolo servitore."})
for f in up['fasce']: f.pop('atto',None); f.pop('togli',None); f.pop('aggiungi',None)
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

hd=lambda k: d(k,HO)
HOUND_TAB={'testo':"Infernal Hound: supporti provati in PoB2 (DPS del colpo e vita effettiva di un segugio)",'righe':[
 {'caso':f"Oggi: Elemental Army + Magnified Area I + Hulking Minions (vita effettiva {E('attuale_ho')})",'dps':round(H0,1)},
 {'caso':f"Prima: Meat Shield II al posto di Hulking Minions (vita effettiva {E('hound_senza_hulk')})",'dps':round(hd('hound_senza_hulk'),1)},
 {'caso':f"Meat Shield II al posto di Magnified Area I, con Hulking Minions (vita effettiva {E('hound_ms2_al_posto_ma')})",'dps':round(hd('hound_ms2_al_posto_ma'),1)}]}
SPEC_TAB={'testo':"Spettro Plague Harvester: livelli provati in PoB2",'righe':[
 {'caso':'Oggi (liv. 12): Brutality II + Minion Splash I + Elemental Army','dps':round(SP0,1)},
 {'caso':'Spettro liv. 13 (gemma XIII)','dps':round(d('spectre13',SP),1)}]}
GC={x['nome']:x for x in json.load(open(D+'gemme_catalogo.json'))['gemme']}
def _dm(n,perche):
    x=GC[n]; lv=GC[n]['richiede'].index(41) if 41 in GC[n]['richiede'] else 4
    dps=(x.get('dps') or [None]*8)[lv]; m=(x.get('mana') or [None]*8)[lv]
    return {'caso':f"{n} (liv. 11, tier {x['tier']}): {perche}; mana a lancio {fmt(m/2) if m else '?'} pagato da te",'dps':round(dps,1) if dps else None}
ID=lambda k: round(d(k,'Incinerate'),1)
INC_TAB={'testo':"Incinerate: supporti provati in PoB2 (danno nel tempo: bruciatura e ignite)",'righe':[
 {'caso':'Oggi: Considered Casting + Searing Flame II + Burgeon II','dps':round(I0,1)},
 {'caso':'Burgeon I al posto di Burgeon II','dps':ID('inc_burg2_burg1')},
 {'caso':'Incinerate liv. 13 (gemma XIII)','dps':ID('inc13')}]}
DM_SCELTE=[('Ember Fusillade','fuoco, costa poco: già montato'),('Living Bomb','fuoco: già montato'),('Elemental Weakness','maledizione: già montata, tu risparmi il lancio'),('Firestorm','fuoco, gemma grezza XI'),('Fireball','fuoco, serve una seconda gemma'),('Ball Lightning','fulmine, gemma grezza XI'),('Arc','fulmine')]
DM_TAB={'testo':"Demon Magus: incantesimi per la tua build (fuoco, poi fulmine), prima quelli che hai già. DPS PoB2 se li lanciassi tu, gemma liv. 11 senza supporti: il suo danno vero PoB2 non lo calcola",'righe':[_dm(n,p) for n,p in DM_SCELTE]}
VD=lambda k: round(d(k,VG),1)
VG_TAB={'testo':"Vaal Guard granatiere: supporti provati in PoB2 (DPS della granata esplosiva di una Vaal Guard)",'righe':[
 {'caso':'Oggi (liv. 12): Multishot II + Fire Attunement + Feeding Frenzy II','dps':round(VG0,1)},
 {'caso':'Feeding Frenzy I al posto di Feeding Frenzy II','dps':VD('vg_ff2_ff1')},
 {'caso':'Senza Multishot II (PoB2 conta una sola granata)','dps':VD('vg_senza_ms2')},
 {'caso':'Elemental Army al posto di Feeding Frenzy II','dps':VD('vg_ff_army')},
 {'caso':'Spectre liv. 13 (gemma XIII)','dps':VD('vg13')}]}
FB0=A.get('dps:Flameblast')
FS_TAB={'testo':"Fireball, Flameblast e Firestorm a confronto (PoB2)",'righe':[
 {'caso':'Oggi: Fireball liv. 11 (Unleash + Considered Casting + Controlled Destruction)','dps':round(F0,1)},
 {'caso':'Flameblast liv. 13 (Searing Flame II + Burgeon I), senza cariche: PoB2 non le calcola','dps':round(FB0,1) if FB0 else None},
 {'caso':'Firestorm liv. 11 (Considered Casting + Concentrated Area + Controlled Destruction)','dps':round(d('fs_fireball','Firestorm'),1)},
 {'caso':'Fireball liv. 13 (gemma XIII)','dps':round(d('fireball13','Fireball'),1)}]}
SCE_TAB={'testo':"Scettro: cosa cambia per la squadra (somma dei DPS dei servitori, PoB2)",'righe':[
 {'caso':f"Damnation Grinder senza affissi (solo lo scettro base)",'dps':round(TS,1)},
 {'caso':'Oggi: Damnation Grinder (35% Spirito, 46% danno agli alleati)','dps':round(T0,1)},
 {'caso':'+ Exalted: danno fuoco agli alleati','dps':round(team('ex_danno_fuoco'),1)},
 {'caso':'+ Exalted: +1 livello servitori','dps':round(team('ex_livelli'),1)},
 {'caso':'+ Exalted: danno fulmine agli alleati','dps':round(team('ex_danno_fulmine'),1)},
 {'caso':'+ Exalted: danno freddo agli alleati','dps':round(team('ex_danno_freddo'),1)},
 {'caso':'+ Exalted: danno fisico agli alleati','dps':round(team('ex_danno_fisico'),1)},
 {'caso':"Count's Clasped Sceptre (senza Skeletal Warrior)",'dps':round(team('clasped'),1)},
 {'caso':'Nuovo: 47% Spirito + 70% danno agli alleati','dps':round(team('nuovo_spirito_danno'),1)},
 {'caso':'Nuovo: 47% Spirito + 3 livelli servitori','dps':round(team('nuovo_spirito_livelli'),1)},
 {'caso':'Nuovo ideale (livello oggetto 55+)','dps':round(team('nuovo_pieno'),1)}]}
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,prima,dopo,perche,costo,chiave=None,**kw):
    x={'gemma':gemma,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':prima,'dps_pob2_dopo':dopo,
       'chiave_gioco':'dps:'+(chiave or gemma),'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
G.update({'schema':'gemme/v3','aggiornato':'2027-01-01','stima_gioco':False,
 'origine':"Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 01/01 (liv. 52), Atto 4, nemico senza resistenze, Spark attraverso Flame Wall.",
 'capacita':{'testo':f"Capacità supporti: Forza, Destrezza e Intelligenza dall'ultimo dato inserito in Configurazione. Intelligenza {n0(R['attuale']['int'])} (PoB2, richiesta {n0(R['attuale']['req_int'])}), Forza {n0(R['attuale']['str'])} (richiesta {n0(R['attuale']['req_str'])}). Consiglio supporti che hai fino al grado IV."},
 'avviso':"Infernal Hound: PoB2 0.28 calcola solo il colpo del segugio. Non conta l'aura che incendia i nemici vicini né l'esplosione a comando. I consigli sui suoi supporti sono quindi DA VERIFICARE in gioco.",
 'consigli':[
  c('Infernal Hound','Prima linea + debuff (ascendenza Loyal Hellhound)',['Elemental Army','Magnified Area I','Hulking Minions'],[],[],H0,H0,
    f"Liv. 13. Con Hulking Minions al posto di Meat Shield II il colpo sale da {fmt(hd('hound_senza_hulk'))} a {fmt(H0)}, ma la vita effettiva scende da {E('hound_senza_hulk')} a {E('attuale_ho')}. Se muore spesso: Meat Shield II al posto di Magnified Area I ({E('hound_ms2_al_posto_ma')}). I castoni si sbloccano salendo di livello, non con gli orb.",
    "Spirito: 0 in gioco (verifica che Hulking Minions non lo alzi)",chiave=HO,tabella=HOUND_TAB),
  c('Plague Harvester (spettro)','Aggro, prima linea (Bind Spectre)',['Brutality II','Minion Splash I','Elemental Army'],[],[],SP0,SP0,
    f"Liv. 12. Tieni Minion Splash I per il danno ad area (scelta tua, 01/01). Vita effettiva {E('attuale_ph')}. Gemma XIII: {fmt(SP0)} → {fmt(d('spectre13',SP))} e vita effettiva {E('spectre13')}.",
    "84 Spirito (confermato in gioco)",chiave=SP,tabella=SPEC_TAB,prossimo_passo=f"Spectre liv. 13 (gemma XIII): {fmt(SP0)} → {fmt(d('spectre13',SP))} DPS PoB2."),
  c('Adorned Miscreation (spettro)','Prima linea con il Plague Harvester',['Rapid Attacks I','Elemental Armament II','Brutality II'],[],[],SC0,SC0,
    f"Liv. 12. Vita effettiva {E('attuale_mi')}. Muster al posto di Elemental Armament II: {fmt(SC0)} → {fmt(d('misc_muster',SC))}. Gemma XIII: {fmt(SC0)} → {fmt(d('misc13',SC))}.",
    "65 Spirito in gioco (PoB2 71)",chiave=SC,prossimo_passo=f"Spectre liv. 13 (gemma XIII): {fmt(SC0)} → {fmt(d('misc13',SC))} DPS PoB2."),
  c('Vaal Guard granatiere (spettro)','Dalle retrovie: lancia granate (ora sono due)',['Multishot II','Fire Attunement','Feeding Frenzy II'],[],[],VG0,VG0,
    f"Due Vaal Guard al posto del 3° Skeletal Warrior: {fmt(VG0)} ciascuna, il servitore che fa più danno. Sono le più fragili: vita effettiva {E('attuale_vg')} (con Elemental Army al posto di Feeding Frenzy II {E('vg_ff_army')}). Multishot II: PoB2 conta una sola granata a segno.",
    "32 Spirito in gioco ciascuna (PoB2 50)",chiave=VG,tabella=VG_TAB,prossimo_passo=f"Spectre liv. 13 (gemma XIII): {fmt(VG0)} → {fmt(VD('vg13'))} DPS PoB2."),
  c('Spark','Abilità principale (attraverso Flame Wall), lancio frequente con critici',['Rapid Casting I','Pierce I','Projectile Acceleration'],[],[],S0,S0,
    f"Liv. 12. Tieni i critici (scelta tua, 26/12): niente Controlled Destruction. Passare attraverso Flame Wall lo porta da {fmt(SPARK_MURO)} a {fmt(S0)}. Resta al suo posto: Flameblast va al posto di Fireball.",
    "mana a lancio",prossimo_passo=f"Spark liv. 13: {fmt(S0)} → {fmt(d('spark13','Spark'))} DPS PoB2."),
  c('Flame Wall','Muro: rinforza Spark e Fireball, evoca spiriti',['Magnified Area I','Prolonged Duration I'],[],[],A['dps:Flame Wall'],d('wall13','Flame Wall'),
    f"Liv. 12. Senza il muro Spark scende da {fmt(S0)} a {fmt(SPARK_MURO)} e Fireball da {fmt(F0)} a {fmt(FB_MURO)}. Flame Wall liv. 13 porta Spark a {fmt(d('wall13','Spark'))}.",
    "mana a lancio",prossimo_passo=f"Flame Wall liv. 13 (gemma grezza XIII): muro {fmt(A['dps:Flame Wall'])} → {fmt(d('wall13','Flame Wall'))}."),
  c('Flameblast','Colpo da boss: si carica tenendo premuto',['Searing Flame II','Burgeon I'],[],[],FB0,FB0,
    f"Liv. 13, montato. Va al posto di Fireball (tuo lancio lento da boss), non di Spark. PoB2 0.28 non calcola le cariche: {fmt(FB0)} è il valore senza cariche, contro {fmt(F0)} di Fireball. Da provare in gioco.",
    "mana a lancio",chiave='Flameblast',nota=FB_NOTA,tabella=FS_TAB),
  c('Fireball','Boss e situazioni difficili, lancio lento',['Unleash','Considered Casting','Controlled Destruction'],['Fireball'],['Flameblast'],F0,FB0,
    f"Liv. 11. La sostituisci con Flameblast (tua scelta, 01/01). In alternativa Firestorm: {fmt(d('fs_fireball','Firestorm'))} in PoB2.","mana a lancio (+50% con Unleash)",
    prossimo_passo=f"Se la tieni, Fireball liv. 13 (gemma XIII): {fmt(F0)} → {fmt(d('fireball13','Fireball'))} DPS PoB2."),
  c('Incinerate','Danno a getto, si carica con il mana speso',['Considered Casting','Searing Flame II','Burgeon II'],[],[],I0,I0,
    f"Liv. 12. Si carica con il mana speso da qualsiasi abilità. PoB2 calcola solo il danno nel tempo ({fmt(I0)}) e non calcola Burgeon II.",
    "carburante dal mana speso, non mana a lancio",chiave='Incinerate',tabella=INC_TAB,nota=INC_NOTA,
    prossimo_passo=f"Incinerate liv. 13 (gemma XIII): {fmt(I0)} → {fmt(d('inc13','Incinerate'))} DPS PoB2."),
  c('Demon Magus','Lancia gli incantesimi che gli metti dentro (ascendenza Vassal of K\'Tash)',['Elemental Weakness','Living Bomb','Ember Fusillade'],[],[],None,None,
    f"Liv. 13 con Elemental Weakness 12, Living Bomb 12 ed Ember Fusillade 11. PoB2 0.28 non calcola il suo danno, ma conta la maledizione: senza Elemental Weakness Spark scenderebbe da {fmt(S0)} a {fmt(d('ew_tolta','Spark'))} e la Vaal Guard da {fmt(VG0)} a {fmt(d('ew_tolta',VG))}.",
    "Spirito: 0 in gioco",chiave='Demon Magus',tabella=DM_TAB,fonti=['poe2db-infernalist'],nota="Se i supporti valgono anche per lui: DA VERIFICARE in gioco."),
  c('Raging Spirits','Danno (servitori a tempo)',['Fire Exposure','Feeding Frenzy I','Infernal Legion I'],[],[],RS0,RS0,
    f"Liv. 12 con Fire Exposure. {FE_NOTA} Con Elemental Armament II al posto di Fire Exposure: {fmt(d('rs_senza_fe','Raging Spirits'))}.","30 Spirito",
    prossimo_passo=f"Raging Spirits liv. 13 (gemma XIII): {fmt(RS0)} → {fmt(d('rs13','Raging Spirits'))} DPS per spirito.",
    nota="PoB2 non calcola quanti spiriti evochi: il DPS è per singolo spirito."),
  c('Skeletal Warrior','Tank secondario (2 gratis dallo scettro)',['Meat Shield II','Elemental Army'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "Ora solo i 2 gratis dello scettro: il 3° l'hai tolto per la seconda Vaal Guard. Non investire.","0 Spirito (dallo scettro)",chiave='Skeletal Warrior',tabella=SCE_TAB)],
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
G.pop('minion_pact',None)
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
PREV={'livello':S['personaggio'].get('livello'),'difese':S.get('difese_effettive'),'dps_pob2':(S.get('ricalcolo_pob2') or {}).get('dps')}
r0=R['attuale']
S.update({'fonte':'C:\\progetti\\POE2_I\\code_12122026.txt (01/01/2027, PoB2 0.28)','decodificato_il':NEW['decodificato_il'],'aggiornato':'2027-01-01',
 'gruppi_abilita':NEW['gruppi_abilita'],'passivi':NEW['passivi'],'attributi':NEW['attributi'],'equipaggiamento':NEW['equipaggiamento'],
 'dps_abilita_principale':NEW['dps_abilita_principale'],'difese':NEW['difese']})
S['spirito'].update({'totale':round(r0['spirito']),'nota':f"Totale da PoB2 ({n0(r0['spirito'])}, con l'Havoc Rosary +14). Costi in gioco: 2 Vaal Guard 32 ciascuna, Plague Harvester 84, Adorned Miscreation 65, Raging Spirits 30; Skeletal Warrior 2 gratis dallo scettro; Demon Magus e Infernal Hound 0. Totale 243. PoB2 dice {PSL:.0f} libero perché conta Vaal Guard 50 e Miscreation 71."})
S['spirito'].pop('riferimento',None)
S['personaggio'].update({'livello':52,'ascendenza':'Infernalist'})
S['spettri']=[{'mostro':'Adorned Miscreation','id_pob2':'Metadata/Monsters/IgguranRaider/BladeStalker','gemma_livello':12,'supporti':['Rapid Attacks I','Elemental Armament II','Brutality II'],'spirito_pob2':71,'spirito_gioco':65,'dps_pob2':round(SC0,1),'origine':"export PoB2 01/01 (l'import di PoB2 lo registra come Plague Harvester: corretto)"},
 {'mostro':'Vaal Guard','id_pob2':'Metadata/Monsters/VaalMonsters/Living/VaalGuardMortarLiving','gemma_livello':12,'quanti':2,'supporti':['Multishot II','Fire Attunement','Feeding Frenzy II'],'spirito_pob2':50,'spirito_gioco':32,'dps_pob2':round(VG0,1),'origine':"export PoB2 01/01 (l'import lo registra come Plague Harvester: corretto); due Vaal Guard da Giuseppe 01/01"}]
S['spettro']={'mostro':'Plague Harvester','id_pob2':'Metadata/Monsters/PlagueBringer/PlagueBringer','gemma_livello':12,'supporti':['Brutality II','Minion Splash I','Elemental Army'],'spirito_pob2':84,'dps_pob2':round(SP0,1),'origine':'export PoB2 01/01'}
S['posizione']={'atto':4,'zona':None,'origine':"Giuseppe 31/12 e config del suo PoB2 (penalità Atto 4, -30%)"}
S['schermata_gioco']={'fonte':'screenshot 01/01 di amuleto e anelli; nessuno screenshot dei valori','priorita':'i valori sono solo PoB2 finché non arrivano screenshot nuovi o valori in Configurazione','valori':{},'mancanti':['resistenze, vita e Spirito libero in gioco al liv. 52']}
S['dps_gioco']=dict(GIOCO,origine='nessuno screenshot dopo il 18/12')
S['difese_effettive']={'vita':round(r0['vita']),'scudo_energia':round(r0['es']),'armatura':round(r0['armatura']),'riduzione_fisica_pct':round(r0['rid_fisica']),
 'res_fuoco':round(r0['res_fuoco']),'res_freddo':round(r0['res_freddo']),'res_fulmine':round(r0['res_fulmine']),'res_caos':round(r0['res_caos']),'res_max':75,
 'origine':'PoB2 0.28 con penalità Atto 4 (-30%), nessuno screenshot nuovo. Prima del limite: fuoco 102, freddo 78, fulmine 89'}
S['confronto_precedente']={'data_prima':'2026-12-31 (liv. 51, Atto 4)','prima':PREV,'dopo':{'livello':52,'difese':S['difese_effettive'],'dps_pob2':{k[4:]:v for k,v in A.items() if k.startswith('dps:')}}}
S['discrepanze_pob2']=[
 {'campo':'dps:'+HO,'pob2':round(H0,1),'gioco':None,'nota':"PoB2 conta solo il colpo: non l'ignite dell'aura né l'esplosione"},
 {'campo':'dps:Flameblast','pob2':round(FB0,1) if FB0 else None,'gioco':None,'nota':'PoB2 0.28 non calcola le cariche di Flameblast'},
 {'campo':'spirito_libero','pob2':round(PSL),'gioco':None,'nota':'PoB2 conta Vaal Guard 50 e Miscreation 71: in gioco 32 e 65'}]
S['ricalcolo_pob2']={'data':'2027-01-01 export code_12122026.txt','config':'PoB2 0.28 (patch 1.0.1), Atto 4 (-30% res), nemico senza resistenze, Spark principale attraverso Flame Wall',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},'nota':'Export liv. 52 (01/01): 2 Vaal Guard, Hulking Minions sul segugio, Flameblast montato, Havoc Rosary e Gale Knot.'}
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2027-01-01'
for m in V['servitori']:
    if m['id']=='raging-spirits': m.update({'livello':'in uso (liv. 12)','dps_pob2':RS0,'note':"Con Fire Exposure, Feeding Frenzy I e Infernal Legion I. DPS per singolo spirito."})
    if m['id']=='skeletal-warrior': m.update({'dps_pob2':A['dps:Skeletal Warrior'],'note':'Solo i 2 gratis dello scettro (01/01).'})
    if m['id']=='infernal-hound': m.update({'livello':'in uso (liv. 13)','dps_pob2':H0,'note':'Con Elemental Army, Magnified Area I e Hulking Minions.'})
    if m['id']=='plague-harvester': m.update({'livello':'in uso (gemma liv. 12)','dps_pob2':SP0})
    if m['id']=='adorned-miscreation': m.update({'livello':'in uso (gemma liv. 12)','dps_pob2':SC0})
    if m['id']=='vaal-guard-granate': m.update({'livello':'in uso: due (gemme liv. 12)','dps_pob2':VG0,'note':'Due Vaal Guard con Multishot II, Fire Attunement e Feeding Frenzy II. Stanno nelle retrovie.'})
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2027-01-01-liv52','data':'2027-01-01','sezione':'stato',
 'cosa':"Liv. 52, Atto 4: seconda Vaal Guard al posto del 3° Skeletal Warrior, Hulking Minions sul segugio, Flameblast 13 montato, Havoc Rosary (+14 Spirito) e Gale Knot: resistenze tutte al limite. Verificati in PoB2 scettro (Exalted, Clasped, scettro nuovo) e Flameblast.",
 'perche':"Nuovo export di Giuseppe (01/01). Valori solo PoB2.",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print('OK', T0, PSL)
