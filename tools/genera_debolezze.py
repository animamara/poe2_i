"""Genera data/debolezze.json: le categorie di debolezza trovate dai dati (export PoB2 + equipaggiamento) e le mosse calcolate.
Uso: python3 tools/genera_debolezze.py tools/pob2_headless/debolezze_liv38.json tools/pob2_headless/debolezze_req_liv38.json
Il primo file viene da tools/pob2_headless/debolezze.lua (passivi raggiungibili in 1-3 punti e loro effetto), il secondo dai requisiti
di attributo con le gemme alzate. Lo stato di ogni categoria (critica / da tenere d'occhio / a posto / dato mancante) segue soglie fisse
scritte qui sotto: sono scelte mie, DA VERIFICARE con Giuseppe.
"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent / 'data'
deb = json.load(open(sys.argv[1])); req = json.load(open(sys.argv[2]))
b = deb['base']; C = deb['candidati']
up = json.load(open(R / 'upgrade.json')); A = up['attuale']
eq = json.load(open(R / 'equipaggiamento.json')); st = json.load(open(R / 'stato.json'))
f = lambda v, d=1: f"{v:.{d}f}".replace('.', ',')
def best(k, maxp=3):
    L = [c for c in C if c['v'][k] - b[k] > 0 and len(c['path']) <= maxp]
    L.sort(key=lambda c: -(c['v'][k] - b[k]) / len(c['path']))
    return L
cats = []
# Resistenze
RM = 75; res = {k: A['res_' + k] for k in ('fuoco', 'freddo', 'fulmine', 'caos')}
gap = {k: RM - v for k, v in res.items() if k != 'caos'}
col = lambda v: 'bad' if RM - v > 20 else 'warn' if v < RM else 'ok'
peggiore = max(gap, key=gap.get)
solo_fuoco = [s for s in eq['slot'] if set(k for k in s['valori'] if k in ('fuoco', 'freddo', 'fulmine', 'caos')) == {'fuoco'}]
mosse = []
# ordine dei pezzi = pagina Crafting (data/crafting.json, confermato da Giuseppe il 26/12: guanti per primi)
cr = json.load(open(R / 'crafting.json'))
# prima gli interventi subito sui pezzi che hai (rune, essenze), dal guadagno più alto sulla resistenza peggiore
for x in sorted([x for x in cr.get('subito', []) if x['res'] == peggiore], key=lambda x: -x['a'])[:3]:
    mosse.append({'t': x['t'], 'd': f"{x['res']} +{x['da']}%" if x['da'] == x['a'] else f"{x['res']} +{x['da']}-{x['a']}%", 'n': f"{x['d']} Oggi il {peggiore} è a {f(res[peggiore],0)}%, limite {RM}%."})
for p in cr['pezzi']:
    if p['verdetto'][0] == 'rifai' and not p['verdetto'][1].startswith('Marcatore'):
        mosse.append({'t': f"{p['nome']} ({p['ora']})", 'd': p['verdetto'][1].lower(), 'n': f"{p['verdetto'][2]} Rifallo con resistenza al {peggiore}: oggi il fuoco è a {f(res['fuoco'],0)}% e il freddo a {f(res['freddo'],0)}%. I passi sono nella pagina Crafting."})
TIENI = {p['nome'].lower() for p in cr['pezzi'] if p['verdetto'][0] == 'tieni'}
solo_fuoco = [s for s in solo_fuoco if s['slot'].lower() not in TIENI]
GIA = {m['t'].split(' (')[0].lower() for m in mosse}
solo_fuoco = [s for s in solo_fuoco if s['slot'].lower() not in GIA and not any(p['nome'].lower()==s['slot'].lower() and p['verdetto'][1].startswith('Marcatore') for p in cr['pezzi'])]
for s in solo_fuoco:
    mosse.append({'t': f"{s['slot']} ({s['nome']})", 'd': 'slot da cambiare', 'n': f"Oggi dà solo fuoco +{s['valori']['fuoco']}, e il fuoco è a {f(res['fuoco'],0)}%: un pezzo con {peggiore} chiude il buco più grande.{' Il nuovo amuleto deve tenere anche +1 al livello degli incantesimi.' if s['k']=='Amulet' else ''}"})
for s in eq['slot']:
    if s['nome'] == 'Gale Bond': mosse.append({'t': 'Cintura Gale Bond', 'd': f"fulmine +{s['valori'].get('fulmine')}", 'n': f'Tienila. Sui prossimi pezzi cerca {peggiore} prima di tutto.'})
cats.append({'id': 'res', 'gruppo': 'Difesa', 'nome': 'Resistenze', 'stato': 'critica' if max(gap.values()) > 20 else 'occhio' if max(gap.values()) > 0 else 'ok',
  'vedo': [{'k': n.capitalize(), 'v': f"{f(res[n],0)}% su {RM}%", 'c': col(res[n])} for n in ('freddo', 'fulmine', 'fuoco')] + [{'k': 'Caos', 'v': f"{f(res['caos'],0)}%", 'c': 'bad' if res['caos'] < 0 else 'warn'}],
  'mosse': mosse, 'opzioni': []})
# Mana
reg, cost = b['ManaRegenRecovery'], b['ManaPerSecondCost']
mb = best('ManaRegenRecovery')
mosse = [{'t': f"Passivo {c['nome']} ({len(c['path'])} punt{'o' if len(c['path'])==1 else 'i'})", 'd': f"{f(reg)} → {f(c['v']['ManaRegenRecovery'])} /s",
          'n': c['stats'].replace(' · ', ', ') + f" (nodo {c['id']})."} for c in mb[:2]]
cats.append({'id': 'mana', 'gruppo': 'Risorse', 'nome': 'Mana', 'stato': 'critica' if reg < cost else 'occhio' if reg < cost * 1.2 else 'ok',
  'vedo': [{'k': 'Rigenerazione', 'v': f"{f(reg)} al secondo", 'c': 'ink'}, {'k': 'Spark lanciato di continuo', 'v': f"{f(cost)} al secondo", 'c': 'ink'},
           {'k': 'Saldo', 'v': f"{'+' if reg>=cost else '−'}{f(abs(reg-cost))} al secondo", 'c': 'bad' if reg < cost else 'ok'}, {'k': 'Mana massimo', 'v': f(b['Mana'], 0), 'c': 'ink'}],
  'mosse': mosse + [{'t': 'Attenzione quando alzi le gemme', 'd': 'il costo sale con il livello', 'n': f"Ogni livello di Spark alza il costo in mana: oggi lanciato di continuo consuma {f(cost)} al secondo e ne rigeneri {f(reg)}. Fireball con Unleash costa il 50% in più: usala sui boss, non di continuo."}], 'opzioni': ['fireball_fa', 'p-manab']})
# Attributi
I, S = b['Int'], b['Str']; ir = req['int_req']
cap = st.get('capacita_supporti')  # non nell'export: valori da Configurazione nell'app
attr1 = [c for c in C if c['nome'] == 'Attribute' and len(c['path']) == 1]
ib = [c for c in best('Int') if c['nome'] != 'Attribute']
mosse = [{'t': '«+5 a un attributo» (1 punto)', 'd': '+5 Int o For', 'n': f"{len(attr1)} nodi così a 1 punto dal tuo albero: uno su Intelligenza porta a {f(I+5,0)}: le gemme a liv. 13 (liv. 52) ne chiedono {ir['13']}."}]
mosse += [{'t': f"{c['nome']} ({len(c['path'])} punti)", 'd': f"+{f(c['v']['Int']-I,0)} Int", 'n': c['stats'].replace(' · ', ', ') + '.'} for c in ib[:1]]
# Pezzi che «tengono» gli attributi (nota di Giuseppe 21/12: non può cambiarli senza perdere Forza/Intelligenza richieste)
RS, RI = req['str_req'], ir['12']
legati = []
for sl in eq['slot']:
    fz, it = sl['valori'].get('forza', 0), sl['valori'].get('intelligenza', 0)
    if fz and S - fz < RS: legati.append((sl, 'Forza', fz, RS - (S - fz)))
    if it and I - it < RI: legati.append((sl, 'Intelligenza', it, RI - (I - it)))
for sl, at, v, serve in legati:
    mosse.insert(0, {'t': f"{sl['slot']} {sl['nome']}: ti tiene {'la Forza' if at=='Forza' else "l'Intelligenza"}", 'd': f"+{v} {at[:3]}",
      'n': f"Senza questo pezzo scendi a {f((S if at=='Forza' else I)-v,0)}, sotto i {RS if at=='Forza' else RI} richiesti{'' if at=='Forza' else ' dalle gemme a liv. 11'}: il sostituto deve darne almeno {f(serve,0)}. Ogni punto «+5 {at}» preso nell'albero abbassa questa soglia di 5."})
cats.append({'id': 'attr', 'gruppo': 'Attributi', 'nome': 'Intelligenza e Forza', 'stato': 'critica' if I < ir['11'] else 'occhio' if I < ir['12'] else 'ok',
  'vedo': [{'k': 'Intelligenza', 'v': f(I, 0), 'c': 'ink'}, {'k': 'Serve per gemme liv. 11 / 12', 'v': f"{ir['11']} / {ir['12']}", 'c': 'warn' if I < ir['12'] else 'ok'},
           {'k': f"Forza (serve {req['str_req']})", 'v': f"{f(S, 0)} · margine {f(S-RS,0)}", 'c': 'warn' if S - RS < 10 else 'ok'},
           {'k': 'Pezzi da cui dipendi per gli attributi', 'v': ', '.join(f"{x[0]['slot']} ({x[1][:3]} +{x[2]})" for x in legati) or 'nessuno', 'c': 'warn' if legati else 'ok'},
           {'k': 'Supporti Forza / Destrezza', 'v': 'cap', 'c': 'cap'}],
  'mosse': mosse, 'opzioni': ['p-int'],
  'nota': f"Hai segnalato che i pezzi con Forza e Intelligenza ti bloccano i cambi: con un margine di {f(S-RS,0)} Forza non puoi togliere un pezzo che ne dà di più. «Valuta un oggetto» ora ti avvisa se un oggetto ti porta sotto il richiesto."})
# Vita ed ES
eb = best('EnergyShield')
mosse = [{'t': f"Passivo Energy Shield ({len(c['path'])} punt{'o' if len(c['path'])==1 else 'i'}, nodo {c['id']})", 'd': f"ES {f(b['EnergyShield'],0)} → {f(c['v']['EnergyShield'],0)}", 'n': c['stats'] + '.'} for c in eb[:2]]
# 01/01 liv. 52: con le resistenze al limite le rune di resistenza in eccesso diventano vita (upgrade.json, opzioni runa_*)
_up = {o['id']: o for fa in json.load(open(R / 'upgrade.json'))['fasce'] for o in fa['opzioni']}
for _k, _t in (('runa_stivali_body', 'Body Rune negli stivali al posto della Desert'), ('runa_guanti_body', 'Body Rune nei guanti al posto della Lesser Storm')):
    if _k in _up and _up[_k].get('dopo', {}).get('vita'):
        mosse.insert(0, {'t': _t, 'd': f"vita {f(A['vita'],0)} → {f(_up[_k]['dopo']['vita'],0)}", 'n': 'La resistenza che perdi resta sopra il limite (PoB2).'})
cats.append({'id': 'vita', 'gruppo': 'Difesa', 'nome': 'Vita ed Energy Shield', 'stato': 'occhio',
  'vedo': [{'k': 'Vita', 'v': f(A['vita'], 0), 'c': 'ink'}, {'k': 'Energy Shield', 'v': f(A['es'], 0), 'c': 'ink'}, {'k': 'Armatura / Evasione', 'v': f"{f(b['Armour'],0)} / {f(st['difese'].get('evasione') or 0,0)}", 'c': 'warn'},
           {'k': f"Riferimento delle guide al liv. {st['personaggio']['livello']}", 'v': 'manca', 'c': 'miss'}],
  'mosse': mosse, 'opzioni': ['runa_stivali_body', 'runa_guanti_body', 'p-es1', 'p-es2', 'p-melding', 'p-recoup']})
# Spirito (calcolato nell'app dalla Configurazione)
cats.append({'id': 'spirito', 'gruppo': 'Risorse', 'nome': 'Spirito', 'stato': 'app', 'vedo': [{'k': 'Totale (PoB2)', 'v': f(b['Spirit'], 0), 'c': 'ink'}, {'k': 'Libero', 'v': 'sp', 'c': 'sp'}],
  'mosse': [{'t': 'Spirito libero in gioco', 'd': 'da inserire', 'n': 'PoB2 non conta tutti i servitori (gli Skeletal Warrior gratis dello scettro, il segugio): inserisci lo Spirito libero in Configurazione.'}], 'opzioni': []})
# Danno
cats.append({'id': 'danno', 'gruppo': 'Danno', 'nome': 'Danno sul bersaglio singolo', 'stato': 'ok',
  'vedo': [{'k': 'Spark (attraverso Flame Wall)', 'v': f(A['dps:Spark']), 'c': 'ink'}, {'k': 'Fireball', 'v': f(A['dps:Fireball']), 'c': 'ink'}, {'k': 'Plague Harvester', 'v': f(A['dps:Spectre: Plague Harvester']), 'c': 'ink'}],
  'mosse': [{'t': 'Nessuna priorità', 'd': '', 'n': 'Non vedo un buco nei dati: resta fuori dalle priorità finché non lo segnali.'}], 'opzioni': ['ex_danno_fuoco', 'wall13', 'p-smd2']})
# Piano «Attributi dagli oggetti» (mockup approvato da Giuseppe 21/12): attuale / alternativa per slot.
# Alternative dai dati di PoB2 (Bases, ModItem): Amber Amulet implicito +10-15 For; suffissi For/Int +9-12 (liv. 11), +13-16 (liv. 22).
SL = {x['k']: x for x in eq['slot']}
def bon(k):
    v = SL.get(k, {}).get('valori', {}); r = []
    if v.get('forza'): r.append(f"+{v['forza']} Forza")
    if v.get('intelligenza'): r.append(f"+{v['intelligenza']} Int")
    return ' · '.join(r) or '—'
base_f = S - sum(x['valori'].get('forza', 0) for x in eq['slot']); base_i = I - sum(x['valori'].get('intelligenza', 0) for x in eq['slot'])
righe = [
 {'k': 'Belt', 'tipo': 'libera', 'altro': 'freddo +15, armatura +166, carica fiaschette', 'alt': None, 'nota': f"Libera: vita e {peggiore} ({f(res[peggiore],0)}%, la tua resistenza più bassa)."},
 {'k': 'Ring 2', 'tipo': 'libera', 'altro': 'fuoco +49, tutte le resistenze +9, fulmine +10, danno fuoco e freddo (raro)', 'alt': None, 'nota': 'Libera solo se il nuovo anello tiene le resistenze: senza il Gale Knot il fuoco scende sotto il limite.'},
 {'k': 'Gloves', 'tipo': 'libera', 'altro': 'fuoco +20, freddo +20, fulmine +10 (runa), Energy Shield', 'alt': None, 'nota': 'Libera: diventano da resistenze.'},
 {'k': 'Weapon 1', 'tipo': 'libera', 'altro': 'la runa resta con lo scettro', 'alt': None, 'nota': 'Libera: puoi cambiare scettro senza pensare alla runa.'},
 {'k': 'Amulet', 'tipo': 'riceve', 'altro': 'Spirito +14, danno incantesimi +18%, ES +10%, freddo +25, Destrezza +19', 'alt': {'nome': 'Amber Amulet', 'bonus': '+10-15 Forza', 'altro': 'implicito; deve avere anche Spirito'}, 'nota': "Prende la Forza della Cintura, ma perdi i 14 Spirito del Solar Amulet: senza, la 2ª Vaal Guard non ci sta."},
 {'k': 'Helmet', 'tipo': 'riceve', 'altro': '+2 servitori, fulmine +19, Robust Rune +9 Forza', 'alt': {'nome': 'elmo raro', 'bonus': '+13-16 Int', 'altro': 'suffisso (oggetti liv. 22+); deve tenere +1 servitori'}, 'nota': "Havoc Visor dà già +9 Int: un elmo con +13-16 ne darebbe 4-7 in più."},
 {'k': 'Ring 1', 'tipo': 'riceve', 'altro': 'fulmine +28, mana +24, Destrezza +14 (magico, suffisso già pieno)', 'alt': {'nome': 'anello raro', 'bonus': '+9-12 Forza', 'altro': 'con fulmine ~+28 e Destrezza (ti dà gli slot supporto Destrezza)'}, 'nota': "Prende la Forza dell'Anello 2, ma deve tenere anche la Destrezza. In alternativa 2 nodi «+5 a un attributo»."},
]
for r in righe:
    sl = SL.get(r['k'], {}); r['slot'] = sl.get('slot', r['k']); r['nome'] = sl.get('nome', '—'); r['bonus'] = bon(r['k'])
piano = {'righe': righe, 'base_forza': base_f, 'base_int': base_i,
  'totali': [{'n': 'Forza', 'att': S, 'alt': f"{f(base_f+10+9,0)}-{f(base_f+15+12,0)}", 'req': f"{RS} richiesti"},
             {'n': 'Intelligenza', 'att': I, 'alt': f"{f(base_i+13,0)}-{f(base_i+16,0)}", 'req': f"{RI} per le gemme a liv. 12 ({ir['13']} al liv. 13)"},
             {'n': 'Destrezza', 'att': b['Dex'], 'alt': f(b['Dex'],0), 'req': f"{f(b['ReqDex'],0)} richiesti; l'Anello 1 dà +14 e l'amuleto +19 (slot supporto Destrezza)"}],
  'nota': f"Gli attributi sono suffissi, come le resistenze. Basi, impliciti e livelli degli affissi dai dati di PoB2: DA VERIFICARE in gioco. Totali «alternativa» = {f(base_f,0)} Forza e {f(base_i,0)} Int di base (classe + albero) più i nuovi pezzi."}
out = {'attributi': {'forza': S, 'intelligenza': I, 'destrezza': b['Dex'], 'req_forza': RS, 'req_int': b['ReqInt'], 'req_int_gemme9': RI, 'req_destrezza': b['ReqDex'], 'piano': piano},
  'schema': 'debolezze/v1', 'aggiornato': up['aggiornato'], 'categorie': cats,
  'origine': "Calcolato con PoB2 0.28 sul tuo export (passivi raggiungibili in 1-3 punti, requisiti di attributo delle gemme) e sull'equipaggiamento. Soglie: resistenza critica se più di 20 punti sotto il limite; mana critico se rigeneri meno di quanto consuma Spark lanciato di continuo. Consigli DA VERIFICARE."}
json.dump(out, open(R / 'debolezze.json', 'w'), ensure_ascii=False, indent=1)
# opzioni nuove nel Piano (fascia attuale): stesso build, effetto fuori dalle misure del riquadro
fa = up['fasce'][0]; ids = [o['id'] for o in fa['opzioni']]
nuove = []
if mb:
    c = mb[0]; nuove.append({'id': 'p-manab', 'tipo': 'passivo', 'titolo': f"Passivo {c['nome']}", 'descrizione': f"{len(c['path'])} punto (nodo {c['id']}): {c['stats'].replace(' · ', ', ')}",
      'fonti': [], 'nota': None, 'effetto': f"mana {f(reg)} → {f(c['v']['ManaRegenRecovery'])} al secondo, mana massimo {f(b['Mana'],0)} → {f(c['v']['Mana'],0)}"})
nuove.append({'id': 'p-int', 'tipo': 'passivo', 'titolo': 'Passivo «+5 a un attributo» su Intelligenza', 'descrizione': f"1 punto: {len(attr1)} nodi così accanto al tuo albero, scegli Intelligenza",
  'fonti': [], 'nota': None, 'effetto': f"Intelligenza {f(I,0)} → {f(I+5,0)} (gemme a liv. 12 ne chiedono {ir['12']})"})
for o in nuove:
    o['dopo'] = dict(A)
    if o['id'] in ids: fa['opzioni'][ids.index(o['id'])] = o
    else: fa['opzioni'].insert(0, o)
json.dump(up, open(R / 'upgrade.json', 'w'), ensure_ascii=False, indent=1)
print([(c['id'], c['stato']) for c in cats], [o['id'] for o in nuove])
