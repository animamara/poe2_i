"""Aggiorna data/*.json al liv. 51 (31/12, Atto 4): Vaal Guard 12 con Fire Attunement e Feeding Frenzy II, Miscreation 12,
Raging Spirits con Fire Exposure, Fireball 11, Incinerate 12 con Burgeon II, Flame Wall tornato, rune Desert nell'elmo.
Verifica dei suggerimenti del 31/12: Firestorm, Flameblast, gemme XIII, rune, Clasped Sceptre, tatuaggi di Halls of the Dead, cintura.
Uso: genera_liv51.py upgrade_liv51.tsv stato_export.json ehp_liv51.json  (ATTENZIONE: appende a storico.json)"""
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
DPSN=['Spark','Fireball','Incinerate','Flame Wall','Raging Spirits','Skeletal Warrior',HO,SP,SC,VG]
GIOCO={'dps:'+n:None for n in DPSN}
SPARK_MURO=d('spark_senza_muro','Spark'); FB_MURO=d('spark_senza_muro','Fireball')
ORIG=("Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 31/12 (liv. 51): nemico senza resistenze, penalità resistenze Atto 4 (-30%, come nel tuo PoB2), "
      "Spark liv. 10 (Rapid Casting I + Pierce I + Projectile Acceleration) con i proiettili che attraversano Flame Wall liv. 10 (Prolonged Duration I + Magnified Area I), Fireball liv. 11 (Unleash + Considered Casting + Controlled Destruction), "
      "Incinerate liv. 12 (Considered Casting + Searing Flame II + Burgeon II), Raging Spirits liv. 11 (Fire Exposure + Feeding Frenzy I + Infernal Legion I), spettri Plague Harvester liv. 11 (Brutality II + Minion Splash I + Elemental Army), Adorned Miscreation liv. 12 (Rapid Attacks I + Elemental Armament II + Brutality II) e Vaal Guard granatiere liv. 12 (Multishot II + Fire Attunement + Feeding Frenzy II, DPS della granata esplosiva), Infernal Hound liv. 12 (Elemental Army + Magnified Area I + Meat Shield II), Havoc Visor con +2 ai servitori. "
      "Demon Magus liv. 12 con Elemental Weakness 9, Living Bomb 9 ed Ember Fusillade 11: PoB2 0.28 non calcola il suo danno, ma applica la maledizione a tutti i nemici. Incinerate: PoB2 calcola solo il danno nel tempo (bruciatura e ignite). Ogni opzione è calcolata da sola rispetto al build attuale.")
def o(id,tipo,titolo,desc,fonti=None,nota=None,pre=False):
    x={'id':id,'tipo':tipo,'titolo':titolo,'descrizione':desc,'fonti':fonti or [],'nota':nota,'dopo':vals(R.get(id,R['attuale']))}
    x['dopo']['spirito_libero']=None
    if id=='fb_spark': x['dopo']['dps:Flameblast']=None   # PoB2 0.28 non gestisce le cariche: nessun DPS
    if pre: x['pre_1_0']=True
    return x
OGGI={'Fireball':11,'Spark':10,'Elemental Weakness':9,'Flame Wall':10,'Raging Spirits':11,'Skeletal Warrior':6,SP:11,SC:12,VG:12,HO:12,'Incinerate':12}
WALL_NOTA="Alzare Flame Wall aumenta anche il danno che il muro aggiunge ai proiettili di Spark e Fireball che lo attraversano."
GREZZA={12:' con una gemma grezza XII',13:' con una gemma grezza XIII (liv. 52, Int 92: ne hai 93)',14:' con una gemma grezza XIV (liv. 58)'}
def gem(L):
    out=[]
    for n,k,nm,f in [(SP,'spectre','Spectre: Plague Harvester',[]),(SC,'misc','Spectre: Adorned Miscreation',[]),(VG,'vg','Spectre: Vaal Guard',[]),('Spark','spark','Spark',[]),('Flame Wall','wall','Flame Wall',[]),('Fireball','fireball','Fireball',[]),
                     ('Raging Spirits','rs','Raging Spirits',[OL]),('Incinerate','inc','Incinerate',[])]:
        if OGGI[n]>=L or f'{k}{L}' not in R: continue
        out.append(o(f'{k}{L}','gemma',f'{nm} a liv. {L}',f'Alza {nm} a liv. {L} (oggi {OGGI[n]} nell\'export)'+GREZZA.get(L,''),f,
          {'rs':'DPS per singolo spirito: PoB2 non calcola quanti spiriti evochi','wall':WALL_NOTA,'spectre':"Lo Spirito dello spettro dipende dal mostro (84 per Plague Harvester), non dal livello della gemma.",
           'misc':'Lo Spirito dello spettro dipende dal mostro (65 in gioco per Adorned Miscreation), non dal livello della gemma.','vg':'Lo Spirito dello spettro dipende dal mostro (32 in gioco per Vaal Guard), non dal livello della gemma. DPS della granata esplosiva.'}.get(k), pre=(k=='rs')))
    return out
E=lambda k: n0(EHP[k]['ehp'])
SP0=A['dps:'+SP]; SC0=A['dps:'+SC]; VG0=A['dps:'+VG]; I0=A['dps:Incinerate']; H0=A['dps:'+HO]; RS0=A['dps:Raging Spirits']; F0=A['dps:Fireball']; S0=A['dps:Spark']
INC_NOTA="PoB2 calcola solo il danno nel tempo di Incinerate (bruciatura e ignite): DA VERIFICARE in gioco."
FS_NOTA="Firestorm: tempesta che dura 6 s e colpisce più volte l'area. PoB2 la calcola, ma è un'abilità nuova per te: DA VERIFICARE in gioco. Serve una gemma grezza XI."
FB_NOTA="PoB2 0.28 non gestisce le cariche di Flameblast: il suo DPS non è calcolabile. Richiede liv. 52 e Int 92 (ne hai 93)."
FE_NOTA="PoB2 non conta l'esposizione al fuoco che Fire Exposure mette sui nemici (nessuna abilità cambia): il guadagno vero non si vede. Il supporto ha un moltiplicatore di costo del 120%: controlla in gioco lo Spirito dei Raging Spirits (prima 30)."
team=lambda k: sum(x['minion_dps'] or 0 for x in R[k]['gruppi'] if x['nome'] in MIN)
T0=team('attuale'); T2=team('scettro_clasped_2vg')
fasce=[
 {'id':'f51','livelli':'51-55','gemme_max':13,'titolo':'Livelli 51-55 (adesso, liv. 51)','sottotitolo':"Dal liv. 52 le gemme salgono a liv. 13 con le gemme grezze XIII (Int 92: ne hai 93).",'opzioni':
   [o('runa_corazza_glacial_g','oggetto','Corazza: Greater Glacial Rune al posto della Lesser Glacial',f"Freddo {n0(A['res_freddo'])} → {n0(vals(R['runa_corazza_glacial_g'])['res_freddo'])}% (con la Glacial normale {n0(vals(R['runa_corazza_glacial'])['res_freddo'])}%)",[],"Nell'Atto 4 tutte le resistenze sono sotto il 75%: è la runa che rende di più."),
    o('runa_elmo_desert_g','oggetto','Elmo: Greater Desert Rune al posto della Desert',f"Fuoco {n0(A['res_fuoco'])} → {n0(vals(R['runa_elmo_desert_g'])['res_fuoco'])}%",[],None),
    o('runa_corazza_body_g','oggetto','Corazza: Greater Body Rune al posto della Lesser Iron',f"Vita {n0(A['vita'])} → {n0(vals(R['runa_corazza_body_g'])['vita'])}, ma scudo {n0(A['es'])} → {n0(vals(R['runa_corazza_body_g'])['es'])} (perdi il 14% della Lesser Iron)",[],f"Con la Body Rune normale: vita {n0(vals(R['runa_corazza_body'])['vita'])}."),
    o('tatuaggi_res','missione','Halls of the Dead: i tre tatuaggi con le resistenze',f"Fuoco {n0(A['res_fuoco'])} → {n0(vals(R['tatuaggi_res'])['res_fuoco'])}, freddo {n0(A['res_freddo'])} → {n0(vals(R['tatuaggi_res'])['res_freddo'])}, fulmine {n0(A['res_fulmine'])} → {n0(vals(R['tatuaggi_res'])['res_fulmine'])}",['poe2db-quest'],"Ogni tatuaggio (Ngamahu, Tasalio, Tawhoa) dà +5 a un attributo oppure +5% a una resistenza (poe2db, Quest). PoB2 0.28 ha solo la versione con gli attributi: le resistenze sono aggiunte a mano."),
    o('tatuaggi_attr','missione','Halls of the Dead: i tre tatuaggi con gli attributi',f"Forza +5, Destrezza +5, Int {n0(R['attuale']['int'])} → {n0(R['tatuaggi_attr']['int'])}; vita +10",['poe2db-quest'],"Solo se ti serve Int (per esempio con il Clasped Sceptre, che toglie i 6 Int della runa)."),
    dict(o('ph_muster','supporto','Plague Harvester: Muster al posto di Minion Splash I',f"Muster (Int, tier 3): +7% danno per ogni tipo di servitore non morto permanente. DPS {fmt(SP0)} → {fmt(d('ph_muster',SP))}, vita effettiva invariata ({E('attuale_ph')})",[],"PoB2 conta 3 tipi (Skeletal Warrior, Raging Spirits, spettri). DA VERIFICARE: se il gioco non conta i Raging Spirits il guadagno è circa due terzi."),castone=None),
    o('misc_muster','supporto','Adorned Miscreation: Muster al posto di Elemental Armament II',f"{fmt(SC0)} → {fmt(d('misc_muster',SC))}",[],"Muster lo puoi montare una volta sola: sul Plague Harvester rende quasi uguale e lo protegge meglio la squadra."),
    o('fs_fireball','gemma','Firestorm al posto di Fireball',f"Firestorm liv. 11 con Considered Casting, Concentrated Area e Controlled Destruction: {fmt(F0)} → {fmt(d('fs_fireball','Firestorm'))}. Mana 53 a lancio, dura 6 s",[],FS_NOTA),
    o('fs_spark','gemma','Firestorm al posto di Spark',f"Firestorm liv. 11 con Considered Casting, Concentrated Area e Rapid Casting I: Spark {fmt(S0)} → Firestorm {fmt(d('fs_spark','Firestorm'))}",[],FS_NOTA+" Spark è il tuo lancio frequente con i critici: meglio togliere Fireball."),
    o('fb_spark','gemma','Flameblast al posto di Spark (gemma XIII)',"Flameblast liv. 13 con Rapid Casting I, Concentrated Area e Considered Casting: DPS non calcolabile in PoB2 0.28",[],FB_NOTA),
    o('rs_senza_fe','supporto','Raging Spirits: Elemental Armament II al posto di Fire Exposure',f"Per spirito {fmt(RS0)} → {fmt(d('rs_senza_fe','Raging Spirits'))} in PoB2, che non conta l'esposizione",[],FE_NOTA),
    o('fe_sul_muro','supporto','Fire Exposure su Flame Wall al posto di Prolonged Duration I',f"Raging Spirits torna a Elemental Armament II: {fmt(RS0)} → {fmt(d('fe_sul_muro','Raging Spirits'))}; il muro in PoB2 non cambia",[],FE_NOTA),
    o('scettro_clasped_2vg','oggetto','Count\'s Clasped Sceptre + 2ª Vaal Guard, senza Skeletal Warrior',f"Danno della squadra {n0(T0)} → {n0(T2)}: ogni servitore −20% (perdi il +46% danno agli alleati), ma la seconda Vaal Guard ne fa {fmt(d('scettro_clasped_2vg',VG))}. Spirito in gioco 246 su 243. Int {n0(R['attuale']['int'])} → {n0(R['scettro_clasped_2vg']['int'])}",[],"Con Int 87 le gemme XIII (Int 92) non si montano: serve il nodo +8 Int (8349) o il tatuaggio di Tasalio. PoB2 dà Spirito libero diverso perché conta Vaal Guard 50 e Miscreation 71; in gioco costano 32 e 65."),
    o('cintura_wide','oggetto','Wide Belt magica (2 charm) al posto della Cataclysm Locket',f"Vita {n0(A['vita'])} → {n0(vals(R['cintura_wide'])['vita'])}, freddo {n0(A['res_freddo'])} → {n0(vals(R['cintura_wide'])['res_freddo'])}, Forza {n0(R['attuale']['str'])} → {n0(R['cintura_wide']['str'])}",[],"Tieni la Cataclysm Locket: la Wide Belt dà solo un charm in più."),
    o('p-int8','passivo','Intelligenza +8 (1 punto)',f"Int {n0(R['attuale']['int'])} → {n0(R['p-int8']['int'])}",[],"Serve solo se cambi scettro o togli Int dall'equipaggiamento."),
    o('p-melding','passivo','Melding (1 punto)',f"Scudo {n0(A['es'])} → {n0(vals(R['p-melding'])['es'])}, ma mana massimo −10% (rigenerazione {fmt(R['attuale']['mana_regen'])} → {fmt(R['p-melding']['mana_regen'])})",[],None),
    o('p-smd2','passivo','Emboldening Lead, danno di servitori e incantesimi (3 punti)',f"Vaal Guard {fmt(VG0)} → {fmt(d('p-smd2',VG))}, Plague Harvester {fmt(SP0)} → {fmt(d('p-smd2',SP))}",[],"PoB2 considera che tu abbia colpito di recente."),
    o('vg_ff_army','supporto','Vaal Guard: Elemental Army al posto di Feeding Frenzy II',f"Vita effettiva {E('attuale_vg')} → {E('vg_ff_army')}, DPS {fmt(VG0)} → {fmt(d('vg_ff_army',VG))}",[],"Solo se la Vaal Guard muore spesso: sta nelle retrovie."),
    o('misc_army','supporto','Adorned Miscreation: Elemental Army al posto di Brutality II',f"Vita effettiva {E('attuale_mi')} → {E('misc_army')}, DPS {fmt(SC0)} → {fmt(d('misc_army',SC))}",[],"Solo se la Miscreation inizia a morire."),
    o('hound_ms1','supporto','Infernal Hound: Meat Shield I al posto di Meat Shield II',f"DPS del colpo {fmt(H0)} → {fmt(d('hound_ms1',HO))}, vita effettiva {E('attuale_ho')} → {E('hound_ms1')}",[],None),
    dict(o('hound_ms_brut2','supporto','Infernal Hound: Brutality II al posto di Meat Shield II',f"DPS del colpo {fmt(H0)} → {fmt(d('hound_ms_brut2',HO))}, ma vita effettiva {E('attuale_ho')} → {E('hound_ms_brut2')}",[],"Meat Shield II lo tiene vivo: tienilo se il segugio moriva spesso."),castone=None),
    o('fireball_cc_fa','supporto','Fireball: Fire Attunement al posto di Controlled Destruction',f"{fmt(F0)} → {fmt(d('fireball_cc_fa','Fireball'))}",[],"Chiede uno slot di Forza."),
   ]+gem(12)+gem(13)},
 {'id':'f56','livelli':'56-60','gemme_max':14,'titolo':'Livelli 56-60','sottotitolo':'Dal liv. 58 le gemme salgono a liv. 14 con le gemme grezze XIV','opzioni':gem(14)}]
SERVE={'runa_corazza_glacial_g':'una Greater Glacial Rune','runa_elmo_desert_g':'una Greater Desert Rune','runa_corazza_body_g':'una Greater Body Rune','tatuaggi_res':'la prova di Halls of the Dead (Atto 4)','tatuaggi_attr':'la prova di Halls of the Dead (Atto 4)',
 'scettro_clasped_2vg':'lo scettro che hai trovato (nessun orb per provarlo)','cintura_wide':'una Wide Belt','fs_fireball':'una gemma grezza XI (Firestorm)','fs_spark':'una gemma grezza XI (Firestorm)','fb_spark':'una gemma grezza XIII (Flameblast, dal liv. 52)'}
for x in fasce[0]['opzioni']:
    if x.get('castone',1) is None: x.pop('castone')
    if x['id'] in SERVE: x['serve']=SERVE[x['id']]
up=json.load(open(D+'upgrade.json'))
PSL=A['spirito_libero']; A['spirito_libero']=None
up.update({'schema':'upgrade/v2','aggiornato':'2026-12-31','attuale':A,'origine':ORIG+f" Spirito libero: PoB2 dice {PSL:.0f} (conta Vaal Guard 50 e Miscreation 71, in gioco 32 e 65): l'app usa i costi in gioco.",'fasce':fasce,
 'gioco':dict(GIOCO,origine='nessuno screenshot dei DPS dopo il 18/12 (liv. 18): i DPS mostrati sono solo PoB2',
   nota=f"Solo PoB2 (nessuno screenshot nuovo). Spark {fmt(S0)} con i proiettili che attraversano Flame Wall, {fmt(SPARK_MURO)} senza muro."),
 'nota':"Le fasce indicano da quale livello del personaggio una gemma può salire. Il DPS dei servitori è per un singolo servitore."})
for f in up['fasce']: f.pop('atto',None); f.pop('togli',None); f.pop('aggiungi',None)
json.dump(up,open(D+'upgrade.json','w'),ensure_ascii=False,indent=1)

hd=lambda k: d(k,HO)
HOUND_TAB={'testo':"Infernal Hound: supporti provati in PoB2 (DPS del colpo di un segugio)",'righe':[
 {'caso':'Oggi: Elemental Army + Magnified Area I + Meat Shield II','dps':round(H0,1)},
 {'caso':'Meat Shield I al posto di Meat Shield II','dps':round(hd('hound_ms1'),1)},
 {'caso':'Senza Meat Shield','dps':round(hd('hound_senza_ms'),1)},
 {'caso':'Brutality II al posto di Meat Shield II','dps':round(hd('hound_ms_brut2'),1)}]}
SPEC_TAB={'testo':"Spettro Plague Harvester: supporti e livelli provati in PoB2",'righe':[
 {'caso':'Oggi (liv. 11): Brutality II + Minion Splash I + Elemental Army','dps':round(SP0,1)},
 {'caso':'Muster al posto di Minion Splash I','dps':round(d('ph_muster',SP),1)},
 {'caso':'Spettro liv. 12','dps':round(d('spectre12',SP),1)},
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
 {'caso':'Senza Burgeon II (PoB2 0.28 non calcola Burgeon)','dps':ID('inc_senza_burg')},
 {'caso':'Incinerate liv. 13 (gemma XIII)','dps':ID('inc13')}]}
DM_SCELTE=[('Ember Fusillade','fuoco, costa poco: già montato'),('Living Bomb','fuoco: già montato'),('Elemental Weakness','maledizione: già montata, tu risparmi il lancio'),('Firestorm','fuoco, gemma grezza XI'),('Fireball','fuoco, serve una seconda gemma'),('Ball Lightning','fulmine, gemma grezza XI'),('Arc','fulmine')]
DM_TAB={'testo':"Demon Magus: incantesimi per la tua build (fuoco, poi fulmine), prima quelli che hai già. DPS PoB2 se li lanciassi tu, gemma liv. 11 senza supporti: il suo danno vero PoB2 non lo calcola",'righe':[_dm(n,p) for n,p in DM_SCELTE]}
VD=lambda k: round(d(k,VG),1)
VG_TAB={'testo':"Vaal Guard granatiere: supporti provati in PoB2 (DPS della granata esplosiva)",'righe':[
 {'caso':'Oggi (liv. 12): Multishot II + Fire Attunement + Feeding Frenzy II','dps':round(VG0,1)},
 {'caso':'Elemental Armament I al posto di Fire Attunement (prima)','dps':VD('vg_fa_ea1')},
 {'caso':'Feeding Frenzy I al posto di Feeding Frenzy II','dps':VD('vg_ff2_ff1')},
 {'caso':'Senza Multishot II (PoB2 conta una sola granata)','dps':VD('vg_senza_ms2')},
 {'caso':'Elemental Army al posto di Feeding Frenzy II','dps':VD('vg_ff_army')},
 {'caso':'Spectre liv. 13 (gemma XIII)','dps':VD('vg13')}]}
FS_TAB={'testo':"Firestorm e Fireball a confronto (PoB2)",'righe':[
 {'caso':'Oggi: Fireball liv. 11 (Unleash + Considered Casting + Controlled Destruction)','dps':round(F0,1)},
 {'caso':'Firestorm liv. 11 (Considered Casting + Concentrated Area + Controlled Destruction)','dps':round(d('fs_fireball','Firestorm'),1)},
 {'caso':'Firestorm liv. 11 (Considered Casting + Concentrated Area + Unleash)','dps':round(d('fs_fireball_unleash','Firestorm'),1)},
 {'caso':'Fireball liv. 13 (gemma XIII)','dps':round(d('fireball13','Fireball'),1)}]}
G=json.load(open(D+'gemme.json'))
def c(gemma,ruolo,att,togli,sup,prima,dopo,perche,costo,chiave=None,**kw):
    x={'gemma':gemma,'ruolo':ruolo,'supporti_attuali':att,'togli':togli,'supporti':sup,'dps_pob2_prima':prima,'dps_pob2_dopo':dopo,
       'chiave_gioco':'dps:'+(chiave or gemma),'perche':perche,'costo':costo,'affidabilita':'DA VERIFICARE','pre_1_0':False,'fonti':[]}; x.update(kw); return x
G.update({'schema':'gemme/v3','aggiornato':'2026-12-31','stima_gioco':False,
 'origine':"Ricalcolo PoB2 0.28 (patch 1.0.1) sul tuo export del 31/12 (liv. 51), Atto 4, nemico senza resistenze, Spark attraverso Flame Wall.",
 'capacita':{'testo':f"Capacità supporti: con il Topaz Ring hai 4 slot Destrezza (Giuseppe, 22/12); Forza e Intelligenza dall'ultimo dato inserito. Aggiornale in Configurazione. Intelligenza {n0(R['attuale']['int'])} (PoB2): basta per le gemme XIII (92). Consiglio supporti di tier 1-2 e quelli di grado superiore che hai (Muster, Feeding Frenzy II, Searing Flame II, Burgeon II, Fire Exposure)."},
 'avviso':"Infernal Hound: PoB2 0.28 calcola solo il colpo del segugio. Non conta l'aura che incendia i nemici vicini né l'esplosione a comando. I consigli sui suoi supporti sono quindi DA VERIFICARE in gioco.",
 'consigli':[
  c('Infernal Hound','Prima linea + debuff (ascendenza Loyal Hellhound)',['Elemental Army','Magnified Area I','Meat Shield II'],[],[],H0,H0,
    f"Liv. 12. Meat Shield II: vita effettiva {E('hound_senza_ms')} → {E('attuale_ho')}, ma il colpo scende da {fmt(hd('hound_senza_ms'))} a {fmt(H0)}. Se il segugio non muore più spesso, Brutality II al suo posto lo porta a {fmt(hd('hound_ms_brut2'))}. I castoni si sbloccano salendo di livello, non con gli orb.",
    "Spirito: 0 in gioco",chiave=HO,tabella=HOUND_TAB),
  c('Plague Harvester (spettro)','Aggro, prima linea (Bind Spectre)',['Brutality II','Minion Splash I','Elemental Army'],['Minion Splash I'],['Muster'],SP0,d('ph_muster',SP),
    f"Liv. 11, l'unico spettro sotto il 12. Muster al posto di Minion Splash I: {fmt(SP0)} → {fmt(d('ph_muster',SP))}, vita effettiva invariata ({E('attuale_ph')}). Prima gemma XIII da usare: {fmt(SP0)} → {fmt(d('spectre13',SP))} e vita effettiva {E('attuale_ph')} → {E('spectre13')}.",
    "84 Spirito (confermato in gioco)",chiave=SP,tabella=SPEC_TAB,prossimo_passo=f"Spectre liv. 13 (gemma XIII, dal liv. 52): {fmt(SP0)} → {fmt(d('spectre13',SP))} DPS PoB2."),
  c('Adorned Miscreation (spettro)','Prima linea con il Plague Harvester',['Rapid Attacks I','Elemental Armament II','Brutality II'],[],[],SC0,SC0,
    f"Liv. 12. Vita effettiva {E('attuale_mi')}. Gemma XIII: {fmt(SC0)} → {fmt(d('misc13',SC))} e vita effettiva {E('misc13')}.",
    "65 Spirito in gioco (PoB2 71)",chiave=SC,prossimo_passo=f"Spectre liv. 13 (gemma XIII, dal liv. 52): {fmt(SC0)} → {fmt(d('misc13',SC))} DPS PoB2."),
  c('Vaal Guard granatiere (spettro)','Dalle retrovie: lancia granate',['Multishot II','Fire Attunement','Feeding Frenzy II'],[],[],VG0,VG0,
    f"Fire Attunement e Feeding Frenzy II montati: {fmt(VD('vg_fa_ea1'))} con Elemental Armament I, ora {fmt(VG0)}, il servitore che fa più danno. Feeding Frenzy II vale il {fmt((VG0/VD('vg_ff2_ff1')-1)*100)}% sul grado I. È il più fragile: vita effettiva {E('attuale_vg')}. Multishot II: PoB2 conta una sola granata a segno, quindi non misura il guadagno di lanciarne di più: tienilo.",
    "32 Spirito in gioco (PoB2 50)",chiave=VG,tabella=VG_TAB,prossimo_passo=f"Spectre liv. 13 (gemma XIII, dal liv. 52): {fmt(VG0)} → {fmt(VD('vg13'))} DPS PoB2."),
  c('Spark','Abilità principale (attraverso Flame Wall), lancio frequente con critici',['Rapid Casting I','Pierce I','Projectile Acceleration'],[],[],S0,S0,
    f"Liv. 10. Tieni i critici (scelta tua, 26/12): niente Controlled Destruction. Passare attraverso Flame Wall lo porta da {fmt(SPARK_MURO)} a {fmt(S0)}. Flameblast al suo posto: PoB2 0.28 non sa calcolarlo.",
    "mana a lancio",prossimo_passo=f"Spark liv. 12: {fmt(S0)} → {fmt(d('spark12','Spark'))} DPS PoB2."),
  c('Flame Wall','Muro: rinforza Spark e Fireball, evoca spiriti',['Prolonged Duration I','Magnified Area I'],[],[],A['dps:Flame Wall'],d('wall12','Flame Wall'),
    f"Hai fatto bene a tornarci: senza il muro Spark scende da {fmt(S0)} a {fmt(SPARK_MURO)} e Fireball da {fmt(F0)} a {fmt(FB_MURO)}. Flame Wall liv. 12 porta anche Spark a {fmt(d('wall12','Spark'))} e Fireball a {fmt(d('wall12','Fireball'))}.",
    "mana a lancio",prossimo_passo=f"Flame Wall liv. 12 (gemma grezza XII): muro {fmt(A['dps:Flame Wall'])} → {fmt(d('wall12','Flame Wall'))}."),
  c('Fireball','Boss e situazioni difficili, lancio lento',['Unleash','Considered Casting','Controlled Destruction'],['Fireball'],['Firestorm'],F0,d('fs_fireball','Firestorm'),
    f"Liv. 11. Firestorm al suo posto (Considered Casting + Concentrated Area + Controlled Destruction) in PoB2 fa {fmt(d('fs_fireball','Firestorm'))}: DA VERIFICARE in gioco.","mana a lancio (+50% con Unleash)",tabella=FS_TAB,
    prossimo_passo=f"Fireball liv. 13 (gemma XIII): {fmt(F0)} → {fmt(d('fireball13','Fireball'))} DPS PoB2."),
  c('Incinerate','Danno a getto, si carica con il mana speso',['Considered Casting','Searing Flame II','Burgeon II'],[],[],I0,I0,
    f"Liv. 12. Si carica con il mana speso da qualsiasi abilità: tu vedi che si carica mentre agiscono i servitori. PoB2 calcola solo il danno nel tempo ({fmt(I0)}) e non calcola Burgeon II.",
    "carburante dal mana speso, non mana a lancio",chiave='Incinerate',tabella=INC_TAB,nota=INC_NOTA,
    prossimo_passo=f"Incinerate liv. 13 (gemma XIII): {fmt(I0)} → {fmt(d('inc13','Incinerate'))} DPS PoB2."),
  c('Demon Magus','Lancia gli incantesimi che gli metti dentro (ascendenza Vassal of K\'Tash)',['Elemental Weakness','Living Bomb','Ember Fusillade'],[],[],None,None,
    f"Lancia Elemental Weakness, Living Bomb ed Ember Fusillade (liv. 11). PoB2 0.28 non calcola il suo danno, ma conta la maledizione: senza Elemental Weakness Spark scenderebbe da {fmt(S0)} a {fmt(d('ew_tolta','Spark'))}, Fireball da {fmt(F0)} a {fmt(d('ew_tolta','Fireball'))} e la Vaal Guard da {fmt(VG0)} a {fmt(d('ew_tolta',VG))}.",
    "Spirito: 0 in gioco",chiave='Demon Magus',tabella=DM_TAB,fonti=['poe2db-infernalist'],nota="Se i supporti valgono anche per lui: DA VERIFICARE in gioco."),
  c('Raging Spirits','Danno (servitori a tempo)',['Fire Exposure','Feeding Frenzy I','Infernal Legion I'],[],[],RS0,RS0,
    f"Liv. 11 con Fire Exposure. {FE_NOTA} Con Elemental Armament II al posto di Fire Exposure: {fmt(d('rs_senza_fe','Raging Spirits'))}.","30 Spirito (prima di Fire Exposure)",
    prossimo_passo=f"Raging Spirits liv. 13 (gemma XIII): {fmt(RS0)} → {fmt(d('rs13','Raging Spirits'))} DPS per spirito.",
    nota="PoB2 non calcola quanti spiriti evochi: il DPS è per singolo spirito."),
  c('Skeletal Warrior','Tank secondario (2 gratis dallo scettro, il 3° costa 23)',['Meat Shield I','Elemental Army'],[],[],A['dps:Skeletal Warrior'],A['dps:Skeletal Warrior'],
    "Non investire. Con il Clasped Sceptre spariscono: al loro posto la 2ª Vaal Guard.","23 Spirito per il terzo (in gioco)",chiave='Skeletal Warrior')],
 'nota':"Nessuna guida validata usa questa combinazione: è un calcolo PoB2, da verificare in gioco."})
G.pop('minion_pact',None)
json.dump(G,open(D+'gemme.json','w'),ensure_ascii=False,indent=1)

S=json.load(open(D+'stato.json'))
PREV={'livello':S['personaggio'].get('livello'),'difese':S.get('difese_effettive'),'dps_pob2':(S.get('ricalcolo_pob2') or {}).get('dps')}
r0=R['attuale']
S.update({'fonte':'C:\\progetti\\POE2_I\\code_12122026.txt (31/12, PoB2 0.28)','decodificato_il':NEW['decodificato_il'],'aggiornato':'2026-12-31',
 'gruppi_abilita':NEW['gruppi_abilita'],'passivi':NEW['passivi'],'attributi':NEW['attributi'],'equipaggiamento':NEW['equipaggiamento'],
 'dps_abilita_principale':NEW['dps_abilita_principale'],'difese':NEW['difese']})
S['spirito'].update({'totale':234.0,'nota':f"Totale da PoB2 (234). Costi in gioco (screenshot 29/12): Vaal Guard 32, Plague Harvester 84, Adorned Miscreation 65, Raging Spirits 30, 3° Skeletal Warrior 23. PoB2 dice {PSL:.0f} libero perché conta Vaal Guard 50 e Miscreation 71. Fire Exposure sui Raging Spirits può alzarne il costo: controlla in gioco."})
S['personaggio'].update({'livello':51,'ascendenza':'Infernalist'})
S['spettri']=[{'mostro':'Adorned Miscreation','id_pob2':'Metadata/Monsters/IgguranRaider/BladeStalker','gemma_livello':12,'supporti':['Rapid Attacks I','Elemental Armament II','Brutality II'],'spirito_pob2':71,'spirito_gioco':65,'dps_pob2':round(SC0,1),'origine':'export PoB2 31/12 (l\'import di PoB2 lo registra come Plague Harvester: corretto)'},{'mostro':'Vaal Guard (granate)','id_pob2':'Metadata/Monsters/VaalMonsters/Living/VaalGuardMortarLiving','gemma_livello':12,'supporti':['Multishot II','Fire Attunement','Feeding Frenzy II'],'spirito_pob2':50,'spirito_gioco':32,'dps_pob2':round(VG0,1),'origine':'export PoB2 31/12 (l\'import di PoB2 lo registra come Plague Harvester: corretto)'}]
S['spettro']={'mostro':'Plague Harvester','id_pob2':'Metadata/Monsters/PlagueBringer/PlagueBringer','gemma_livello':11,'supporti':['Brutality II','Minion Splash I','Elemental Army'],'spirito_pob2':84,'dps_pob2':round(SP0,1),'origine':'export PoB2 31/12'}
S['posizione']={'atto':4,'zona':None,'origine':"Giuseppe 31/12 e config del suo PoB2 (penalità Atto 4, -30%)"}
S['schermata_gioco']={'fonte':'nessuno screenshot dei valori dopo il 29/12 (Spirito)','priorita':'i valori sono solo PoB2 finché non arrivano screenshot nuovi o valori in Configurazione','valori':{},'mancanti':['resistenze e vita in gioco al liv. 51 (Atto 4)']}
S['dps_gioco']=dict(GIOCO,origine='nessuno screenshot dopo il 18/12')
S['difese_effettive']={'vita':round(r0['vita']),'scudo_energia':round(r0['es']),'armatura':round(r0['armatura']),'riduzione_fisica_pct':round(r0['rid_fisica']),
 'res_fuoco':round(r0['res_fuoco']),'res_freddo':round(r0['res_freddo']),'res_fulmine':round(r0['res_fulmine']),'res_caos':round(r0['res_caos']),'res_max':75,
 'origine':'PoB2 0.28 con penalità Atto 4 (-30%), nessuno screenshot nuovo'}
S['confronto_precedente']={'data_prima':'2026-12-28 (liv. 47, Atto 3)','prima':PREV,'dopo':{'livello':51,'difese':S['difese_effettive'],'dps_pob2':{k[4:]:v for k,v in A.items() if k.startswith('dps:')}}}
S['discrepanze_pob2']=[
 {'campo':'dps:'+HO,'pob2':round(H0,1),'gioco':None,'nota':"PoB2 conta solo il colpo: non l'ignite dell'aura né l'esplosione, e non cambia con il livello della gemma"},
 {'campo':'spirito_libero','pob2':round(PSL),'gioco':0,'nota':'PoB2 conta Vaal Guard 50 e Miscreation 71: in gioco 32 e 65 (screenshot 29/12)'}]
S['ricalcolo_pob2']={'data':'2026-12-31 export code_12122026.txt','config':'PoB2 0.28 (patch 1.0.1), Atto 4 (-30% res), nemico senza resistenze, Spark principale attraverso Flame Wall',
 'dps':{k[4:]:v for k,v in A.items() if k.startswith('dps:')},'nota':'Export liv. 51 (31/12): Vaal Guard con Fire Attunement e Feeding Frenzy II, Raging Spirits con Fire Exposure, Flame Wall di nuovo montato.'}
json.dump(S,open(D+'stato.json','w'),ensure_ascii=False,indent=1)

V=json.load(open(D+'servitori.json'))
V['aggiornato']='2026-12-31'
for m in V['servitori']:
    if m['id']=='raging-spirits': m.update({'livello':'in uso (liv. 11)','dps_pob2':RS0,'note':"Con Fire Exposure, Feeding Frenzy I e Infernal Legion I. DPS per singolo spirito."})
    if m['id']=='skeletal-warrior': m.update({'dps_pob2':A['dps:Skeletal Warrior']})
    if m['id']=='infernal-hound': m.update({'livello':'in uso (liv. 12)','dps_pob2':H0})
    if m['id']=='plague-harvester': m.update({'livello':'in uso (gemma liv. 11)','dps_pob2':SP0})
    if m['id']=='adorned-miscreation': m.update({'livello':'in uso (gemma liv. 12)','dps_pob2':SC0})
    if m['id']=='vaal-guard-granate': m.update({'livello':'in uso (gemma liv. 12)','dps_pob2':VG0,'note':'Con Multishot II, Fire Attunement e Feeding Frenzy II. Sta nelle retrovie.'})
json.dump(V,open(D+'servitori.json','w'),ensure_ascii=False,indent=1)

H=json.load(open(D+'storico.json'))
H['voci'].append({'id':'2026-12-31-liv51','data':'2026-12-31','sezione':'stato',
 'cosa':"Liv. 51, Atto 4: Vaal Guard 12 con Fire Attunement e Feeding Frenzy II, Miscreation 12, Raging Spirits con Fire Exposure, Fireball 11, Incinerate 12 con Burgeon II, Flame Wall di nuovo montato. Verificati in PoB2 Firestorm, Flameblast, gemme XIII, rune, Clasped Sceptre, tatuaggi e cintura.",
 'perche':"Nuovo export di Giuseppe (31/12). Valori solo PoB2.",'fonti':[]})
json.dump(H,open(D+'storico.json','w'),ensure_ascii=False,indent=1)
print('OK', T0, T2, PSL)
