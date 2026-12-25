"""data/consulta_pob2.json dalle righe di pob2_headless/supporti_migliori.lua.
Uso: python3 -I tools/genera_consulta_pob2.py <full*.out> ... data/consulta_pob2.json <data>"""
import json, sys, os
*src, out, data = sys.argv[1:]
D = os.path.dirname(os.path.abspath(out))
cat = {x['id']: x for x in json.load(open(D + '/gemme_catalogo.json'))['gemme']}
# svantaggi che il numero del DPS non mostra, dalla descrizione della gemma
MP = "toglie vita a un tuo servitore a ogni uso. Su un'abilità che lanci di continuo può farli morire."
FF = 'i servitori fanno più danno ma ne subiscono anche di più. Per la prima linea è un rischio.'
C = {'MinionPactSupport': MP, 'MinionPactSupportTwo': MP, 'FeedingFrenzySupport': FF, 'FeedingFrenzySupportTwo': FF,
 'ConsideredCastingSupport': 'lanci più lentamente.', 'ExtractionSupport': 'sacrifichi una parte della tua vita a ogni lancio.',
 'ConcentratedAreaSupport': "l'area diventa più piccola: meno adatta ai gruppi.", 'DeliberationSupport': 'ti muovi più piano mentre la usi.',
 'AmbrosiaSupport': 'consuma le cariche della fiasca di mana.', 'AmbrosiaSupportTwo': 'consuma le cariche della fiasca di mana.',
 'ControlledDestructionSupport': 'niente colpi critici.', 'SwiftAfflictionSupport': 'la durata si accorcia.', 'SwiftAfflictionSupportTwo': 'la durata si accorcia.',
 'ElementalFocusSupport': 'non applica più ignite, shock e altre alterazioni elementali.', 'HourglassSupport': "aggiunge una lunga ricarica: non la lanci più di continuo.",
 'SwiftAfflictionSupportThree': 'vale solo per gli effetti che durano un secondo o meno.',
 'AddedFireDamageSupport': 'riduce il danno di freddo e fulmine.', 'AddedColdDamageSupport': 'riduce il danno di fuoco e fulmine.', 'AddedLightningDamageSupport': 'riduce il danno di freddo e fuoco.',
 'BrutalitySupport': 'aumenta solo il danno fisico, a spese degli altri tipi.', 'BrutalitySupportTwo': 'aumenta solo il danno fisico, a spese degli altri tipi.', 'BrutalitySupportThree': 'aumenta solo il danno fisico, a spese degli altri tipi.',
 'MultishotSupport': 'PoB2 conta un solo colpo a segno: se ne colpiscono di più, il danno vero è più alto di quello mostrato.', 'MultishotSupportTwo': 'PoB2 conta un solo colpo a segno: se ne colpiscono di più, il danno vero è più alto di quello mostrato.',
 'SpellEchoSupport': 'aumenta il consumo di mana.',
 'MeatShieldSupport': 'il servitore resiste di più ma fa meno danno.', 'MeatShieldSupportTwo': 'il servitore resiste di più ma fa meno danno.',
 'MusterSupport': 'rende solo se hai evocato tipi diversi di servitori non morti che rinascono.'}
V, usati = {}, set()
for f in src:
    for l in open(f):
        if l.startswith('ERR'): print(l[:200])
        if not l.startswith('ROW '): continue
        r = json.loads(l[4:]); k = r.pop('k'); r.pop('nome', None)
        for x in r['sup']:
            while len(x) < 4: x.append(None)
            if r.get('servitore'): x[3] = None
        r['sup'] = [[a, b if b is None or isinstance(b, (int, float)) else None, c, d] for a, b, c, d in r['sup']]
        if not isinstance(r['l'].get('v'), list) or not any(r['l']['v']): r['l']['v'] = []
        for o in (r.get('ora'), r.get('poi')):
            if o: usati |= set(o['sup']) | ({o['terzo']} if o.get('terzo') else set())
        V[k] = r
json.dump(dict(schema='consulta_pob2/v1', aggiornato=data,
    origine='PoB2 0.28 sul tuo build liv. 37 (export 25/12 sera), Atto 3, nemico senza resistenze. Ogni abilità è provata da sola, con ogni supporto e poi con le coppie migliori. Per i tuoi incantesimi scarto le coppie che consumano più mana di quanto ne rigeneri. Conta solo il danno: gli effetti che PoB2 non vede non entrano.',
    costi=C, voci=V), open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(V), 'voci', os.path.getsize(out), 'byte; senza DPS:', [k for k, r in V.items() if not r.get('dps0')])
print('supporti consigliati senza nota:', [(i, cat[i]['nome'], cat[i]['desc'][:200]) for i in sorted(usati - set(C))])
