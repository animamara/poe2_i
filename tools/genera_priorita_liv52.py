"""Voci di data/priorita.json per l'export liv. 52 (01/01/2027). Numeri da upgrade_liv52.tsv (PoB2 0.28, Atto 4).
Uso: python3 tools/genera_priorita_liv52.py tools/pob2_headless/upgrade_liv52.tsv tools/pob2_headless/ehp_liv52.json"""
import json,sys
R={}
for l in open(sys.argv[1]):
    k,_,j=l.partition('\t')
    try: R[k]=json.loads(j)
    except ValueError: pass
E=json.load(open(sys.argv[2]))
def g(k,nome):
    for x in R[k]['gruppi']:
        if x['nome']==nome: return x['minion_dps'] if x['minion_dps'] is not None else (x['dps'] or x['dot'])
f=lambda v: f"{v:,.0f}".replace(',','.')
PH,MI,VG,HO='Spectre: Plague Harvester','Spectre: Adorned Miscreation','Spectre: Vaal Guard','Summon Infernal Hound'
def ar(k,nome,quando): return f"{f(g('attuale',nome))} → {f(g(k,nome))}. {quando}".strip()
def team(k):
    t=0
    for x in R[k]['gruppi']:
        if x['nome'].startswith('Spectre') or x['nome'] in (HO,'Raging Spirits','Skeletal Warrior'): t+=(x['minion_dps'] or 0)
    return t
T0=team('attuale'); a=R['attuale']
V={
 'runa_stivali_body':{'classe':1,'n':1,'perche':f"Resistenze già tutte al 75%: ora conta la vita. Body Rune al posto della Desert negli stivali: vita {f(a['vita'])} → {f(R['runa_stivali_body']['vita'])}, il fuoco resta al limite (102 prima del limite)."},
 'runa_guanti_body':{'classe':1,'n':2,'perche':f"Body Rune al posto della Lesser Storm nei guanti: vita {f(a['vita'])} → {f(R['runa_guanti_body']['vita'])}, fulmine resta al limite (89 prima del limite)."},
 'runa_corazza_body_g':{'classe':1,'n':3,'perche':f"Greater Body Rune al posto della Lesser Iron nella corazza: vita {f(a['vita'])} → {f(R['runa_corazza_body_g']['vita'])}, ma scudo {f(a['es'])} → {f(R['runa_corazza_body_g']['es'])}. La Glacial resta."},
 'runa_elmo_robust_g':{'classe':1,'n':4,'perche':f"Forza {f(a['str'])} → {f(R['runa_elmo_robust_g']['str'])} (ne servono {f(a['req_str'])}): ti serve solo se in gioco la Forza non basta per un supporto."},
 'runa_corazza_glacial_g':{'no':'il freddo è già al limite (78 prima del limite): la Greater Glacial non aggiunge nulla'},
 'hound_ms2_al_posto_ma':{'classe':2,'n':1,'perche':f"Solo se il segugio muore spesso: vita effettiva {f(E['attuale_ho']['ehp'])} → {f(E['hound_ms2_al_posto_ma']['ehp'])}, colpo {f(g('attuale',HO))} → {f(g('hound_ms2_al_posto_ma',HO))}."},
 'spectre':{'classe':2,'n':2,'perche':'La tua prima linea: prima gemma XIII per lui (più danno e più vita).'},
 'spectre13':{'classe':2,'n':2,'perche':f"{ar('spectre13',PH,'Vita effettiva')} {f(E['attuale_ph']['ehp'])} → {f(E['spectre13']['ehp'])}."},
 'misc':{'classe':2,'n':3,'perche':'Prima linea con il Plague Harvester.'},
 'misc13':{'classe':2,'n':3,'perche':f"{ar('misc13',MI,'Vita effettiva')} {f(E['attuale_mi']['ehp'])} → {f(E['misc13']['ehp'])}."},
 'ex_danno_fuoco':{'classe':3,'n':1,'perche':f"Exalted Orb sullo scettro (1 prefisso libero). Se esce danno fuoco agli alleati: squadra {f(T0)} → {f(team('ex_danno_fuoco'))}. Esce a caso tra i prefissi possibili: provalo una volta sola.",'guadagno':f"Squadra {f(T0)} → {f(team('ex_danno_fuoco'))}"},
 'ex_livelli':{'classe':3,'n':2,'perche':f"Stesso Exalted: se esce +1 livello servitori, squadra {f(T0)} → {f(team('ex_livelli'))}.",'guadagno':f"Squadra {f(T0)} → {f(team('ex_livelli'))}"},
 'vg':{'classe':3,'n':3,'perche':'Il servitore che fa più danno (sono due): gemma XIII dopo i due in prima linea.'},
 'vg13':{'classe':3,'n':3,'perche':ar('vg13',VG,'Vale per ciascuna delle due.')},
 'nuovo_spirito_livelli':{'classe':3,'n':4,'perche':f"Scettro nuovo (livello oggetto 55+, almeno 30% Spirito + livelli servitori): squadra {f(T0)} → {f(team('nuovo_spirito_livelli'))}. Da cercare, non da fabbricare ora.",'guadagno':f"Squadra {f(T0)} → {f(team('nuovo_spirito_livelli'))}"},
 'nuovo_spirito_danno':{'classe':3,'n':5,'perche':f"Scettro nuovo con 47% Spirito + 70% danno alleati: squadra {f(T0)} → {f(team('nuovo_spirito_danno'))}.",'guadagno':f"Squadra {f(T0)} → {f(team('nuovo_spirito_danno'))}"},
 'nuovo_pieno':{'classe':3,'n':6,'perche':f"Scettro ideale (Spirito + danno alleati + livelli): squadra {f(T0)} → {f(team('nuovo_pieno'))}. Obiettivo a lungo termine.",'guadagno':f"Squadra {f(T0)} → {f(team('nuovo_pieno'))}"},
 'fs_fireball':{'classe':3,'n':7,'perche':f"Hai scelto Flameblast al posto di Fireball. Se non ti convince, Firestorm: {f(g('fs_fireball','Firestorm'))} in PoB2 contro {f(g('attuale','Fireball'))} di Fireball.",'guadagno':f"Firestorm {f(g('fs_fireball','Firestorm'))} DPS"},
 'rs':{'classe':3,'n':8,'perche':'Per singolo spirito.'},
 'rs13':{'classe':3,'n':8,'perche':ar('rs13','Raging Spirits','Per singolo spirito.')},
 'wall':{'classe':3,'n':9,'perche':'Alza anche Spark che passa nel muro.'},
 'wall13':{'classe':3,'n':9,'perche':f"Spark {f(g('attuale','Spark'))} → {f(g('wall13','Spark'))}."},
 'spark':{'classe':3,'n':10,'perche':'Il tuo lancio frequente con i critici.'},
 'spark13':{'classe':3,'n':10,'perche':ar('spark13','Spark','')},
 'inc':{'classe':3,'n':11,'perche':'Danno nel tempo (PoB2).'},
 'inc13':{'classe':3,'n':11,'perche':ar('inc13','Incinerate','')},
 'fireball':{'classe':4,'n':1,'perche':'Solo se torni a Fireball: la sostituisci con Flameblast.'},
 'fireball13':{'classe':4,'n':1,'perche':ar('fireball13','Fireball','Solo se torni a Fireball.')},
 'misc_muster':{'classe':3,'n':12,'perche':f"Muster al posto di Elemental Armament II (2 tipi di servitori: spettri e Warrior): {f(g('attuale',MI))} → {f(g('misc_muster',MI))}."},
 'misc_army':{'classe':4,'n':2,'perche':f"Solo se la Miscreation cade: vita effettiva {f(E['attuale_mi']['ehp'])} → {f(E['misc_army']['ehp'])}, danno {f(g('attuale',MI))} → {f(g('misc_army',MI))}."},
 'vg_ff_army':{'classe':4,'n':3,'perche':f"Solo se le Vaal Guard muoiono spesso: vita effettiva {f(E['attuale_vg']['ehp'])} → {f(E['vg_ff_army']['ehp'])}, danno {f(g('attuale',VG))} → {f(g('vg_ff_army',VG))}."},
 'rs_senza_fe':{'classe':4,'n':4,'perche':'PoB2 non conta l\'esposizione al fuoco: tieni Fire Exposure se in gioco vedi più danno.'},
 'clasped':{'no':f"con 2 Vaal Guard lo Spirito ti basta già (248): il Clasped toglie i Warrior e il 46% di danno agli alleati, squadra {f(T0)} → {f(team('clasped'))}"},
 'ph_muster':{'classe':2,'no':"l'hai scartato tu (01/01): preferisci il danno ad area di Minion Splash I"},
 'tatuaggi_attr':{'no':'resistenze già al limite; Int 98 basta per le gemme XIII'},
 'cintura_wide':{'no':'perdi freddo, vita e Forza: tieni la Cataclysm Locket'},
 'p-int':{'no':'hai 98 Intelligenza: bastano per le gemme a liv. 13 (92)'},
 'p-int8':{'no':'hai 98 Int: bastano per le gemme XIII'},
}
for k,nome in [('spectre14',PH),('misc14',MI),('vg14',VG),('rs14','Raging Spirits'),('spark14','Spark'),('inc14','Incinerate'),('fireball14','Fireball')]:
    V[k]={'classe':4,'n':9,'perche':ar(k,nome,'Dal liv. 58.')}
V['wall14']={'classe':4,'n':9,'perche':f"Spark {f(g('attuale','Spark'))} → {f(g('wall14','Spark'))}. Dal liv. 58."}
V['flameblast14']={'classe':4,'n':9,'perche':'PoB2 non calcola le cariche di Flameblast: guadagno da vedere in gioco. Dal liv. 58.','guadagno':'DPS non calcolabile in PoB2'}
V['flameblast']=V['flameblast14']
P=json.load(open('data/priorita.json'))
vec=P['voci']
for k in ('p-melding','p-smd2','p-manab'):
    if k in vec: V.setdefault(k,vec[k])
P['voci']=V; P['note_aggiornamento']='01/01 liv. 52: voci rifatte sull\'export del liv. 52 (resistenze al limite: prima la vita).'
json.dump(P,open('data/priorita.json','w'),ensure_ascii=False,indent=1)
print(f(T0),len(V))
