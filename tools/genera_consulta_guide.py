"""data/consulta_guide.json: cosa dicono le 4 guide in uso su incantesimi, servitori e spettri, per fascia di livello.
Trascrizione a mano (lettura del 29/12/2026). Si aggiorna qui a ogni rilettura delle guide, poi: python3 tools/genera_consulta_guide.py
Riga: r(guida, da, a, tappa, supporti, nota, v) — da/a = livelli coperti; tappa = come la scrive la guida;
v: 'usa' (consigliata), 'lascia' (la guida dice di toglierla o non aggiungerla), 'cita' (la nomina e basta)."""
import json, os
MR, MO, RB, OL = 'metaroad-minion-army-1.0', 'mobalytics-aaron-levelling', 'rankedboost-minion-infernalist-1.0', 'outputlag-witch-class-1.0'
V = []
def voce(nome, gruppo, k, ruolo, righe, dedotto=True, da=None, alias=None, avviso=None):
    V.append(dict(nome=nome, gruppo=gruppo, k=k, ruolo=dict(testo=ruolo, origine='dedotto' if dedotto else 'guida', da=da), righe=righe, **({'alias': alias} if alias else {}), **({'avviso': avviso} if avviso else {})))
def r(g, da, a, tappa, sup=None, nota=None, v='usa'):
    return dict(g=g, da=da, a=a, tappa=tappa, sup=sup or [], nota=nota, v=v)
F = 100
SENZA = 'livello non indicato (gemma liv. 5)'
VECCHIA = 'letto il 12/12: oggi la pagina non mostra più questi supporti'
FIN = 'build completa, dal liv. 43'

# ---------- incantesimi ----------
voce('Flame Wall', 'incantesimi', 'g:Flame Wall', 'Crea i Raging Spirits e rinforza i proiettili che la attraversano', [
    r(MR, 1, 9, 'Atto 1, inizio', ['Arcane Surge', 'Rapid Casting I'], 'Serviva al posto di Volcano: dal 26/12 la guida non la indica più, perché Volcano è stato corretto.', 'cita'),
    r(MR, 10, F, 'dal liv. 10', nota='Ogni lancio evoca due Raging Spirits. Dal 26/12 la guida torna a Volcano, che la 1.0.0c ha corretto.', v='cita'),
    r(MO, 1, 29, 'livello non indicato (gemma liv. 1)', ['Ignite I']),
    r(MO, 1, 13, 'Atto 1', ['Rapid Casting I', 'Wall Fortress', 'Mobility'], VECCHIA),
    r(RB, 10, 42, 'dall\'Atto 1', nota='Solo per salire di livello. Gemma a livello basso per risparmiare mana.')])
voce('Volcano', 'incantesimi', 'g:Volcano', 'Crea i Raging Spirits', [
    r(MR, 1, 39, 'Atto 1, inizio', ['Overabundance I'], 'Di nuovo consigliato: la 1.0.0c ha corretto il lancio troppo lento.'),
    r(MR, 40, 64, 'Atto 4, liv. 40', ['Overabundance I', 'Mobility']),
    r(MR, 65, F, 'mappe', nota='Esce dalla barra: i Raging Spirits li crea il Demon Magus.', v='lascia')], dedotto=False, da=[MR])
voce('Unearth', 'incantesimi', 'g:Unearth', 'Trasforma i cadaveri in altri servitori', [
    r(MR, 1, 14, 'Atto 1', nota='Nessun supporto indicato.'),
    r(MR, 15, F, 'Atto 2, liv. 15', ['Brutality II']),
    r(MO, 1, 29, SENZA, ['Prolonged Duration I']),
    r(RB, 1, 42, 'dal liv. 1', nota='Sui cadaveri. Mai sul cadavere di un mostro che vuoi legare come spettro.'),
    r(RB, 43, F, FIN, ['Feeding Frenzy II', 'Rage III', 'Rapid Attacks II'], 'È l\'unico tasto da premere nelle mappe.')], dedotto=False, da=[MR, RB], alias='bone construct')
voce('Frost Bomb', 'incantesimi', 'g:Frost Bomb', 'Exposure: abbassa le resistenze dei boss', [
    r(MR, 1, 14, 'Atto 1', nota='Per applicare Exposure.'),
    r(MR, 15, 39, 'Atto 2, liv. 15', ['Potent Exposure'], 'Su nemici rari e boss, prima di Pain Offering.'),
    r(MR, 40, F, 'Atto 4, liv. 40', nota='Sostituita da Vulnerability quando hai le Vaal Guard.', v='lascia'),
    r(MO, 1, 29, SENZA, nota='Nessun supporto indicato.'),
    r(RB, 6, 39, 'dal liv. 6', nota='Sui boss.'),
    r(RB, 40, F, 'Atto 4', nota='Sostituita da Vulnerability sui boss.', v='lascia')], dedotto=False, da=[MR])
voce('Pain Offering', 'incantesimi', 'g:Pain Offering', 'Potenzia tutti i servitori', [
    r(MO, 1, 29, 'Atto 1', ['Efficiency I', 'Prolonged Duration I', 'Magnified Area I'], VECCHIA),
    r(RB, 15, 42, 'Atto 2', nota='Sui boss. Ha bisogno di uno scheletro vicino.'),
    r(MR, 30, 39, 'Atto 3, liv. 30', ['Meat Shield II', 'Elemental Army']),
    r(MR, 40, F, 'Atto 4, liv. 40', ['Meat Shield II', 'Elemental Army', 'Danse Macabre']),
    r(RB, 43, F, FIN, ['Danse Macabre', 'Meat Shield II', 'Prolonged Duration II', 'Elemental Army'], 'Ha bisogno di uno scheletro vicino.'),
    r(OL, 14, F, 'gemma liv. 5', nota='Indica solo quando si sblocca.', v='cita')], dedotto=False, da=[RB])
voce('Elemental Weakness', 'incantesimi', 'g:Elemental Weakness', 'Maledizione: abbassa le resistenze elementali', [
    r(MO, 22, 39, 'Atto 1', ['Rapid Casting I', 'Heightened Curse', 'Efficiency I'], VECCHIA + '. Per PoB2 la gemma parte dal liv. 7 (personaggio 22).')])
voce('Vulnerability', 'incantesimi', 'g:Vulnerability', 'Maledizione: più danno fisico ricevuto', [
    r(RB, 40, F, 'Atto 4', ['Cursed Ground', 'Ritualistic Curse'], 'Sui boss al posto di Frost Bomb. Lanciala presto, dove il nemico sta per arrivare.'),
    r(MR, 40, F, 'Atto 4, liv. 40', nota='Al posto di Frost Bomb quando hai le Vaal Guard.'),
    r(OL, 22, F, 'gemma liv. 7', nota='Indica solo quando si sblocca.', v='cita')],
    avviso='Aiuta i servitori fisici, non i tuoi incantesimi di fuoco e fulmine.')
voce('Contagion', 'incantesimi', 'g:Contagion', 'Danno caos sui gruppi, solo all\'inizio', [
    r(MR, 1, 9, 'Atto 1, inizio'), r(MR, 10, F, 'Atto 1, liv. 10', nota='La toglie dalla barra.', v='lascia'),
    r(MO, 1, 14, SENZA, nota='Nessun supporto indicato.'),
    r(RB, 1, 9, 'dal liv. 1', nota='Sui gruppi.'), r(RB, 10, F, 'Atto 1', nota='La toglie quando arriva Flame Wall.', v='lascia'),
    r(OL, 1, F, 'gemma liv. 1', nota='Solo per la strada caos con Essence Drain, non per i servitori.', v='cita')])
voce('Essence Drain', 'incantesimi', 'g:Essence Drain', 'Danno caos nel tempo', [
    r(OL, 6, F, 'liv. 6 (gemma liv. 3)', nota='Solo per la strada caos, non per quella dei servitori.', v='cita')])
voce('Chaos Bolt', 'incantesimi', None, 'Colpo iniziale', [
    r(MO, 1, 5, 'prime zone dell\'Atto 1', nota='Utile nelle prime zone.'),
    r(MO, 6, F, 'dopo le prime zone', nota='La guida dice che non serve più.', v='lascia'),
    r(OL, 1, 5, 'liv. 1-5', nota='Arriva con la Withered Wand, fino a Essence Drain.', v='cita')])
voce('Detonate Dead', 'incantesimi', 'g:Detonate Dead', 'Fuoco sui cadaveri: crea i Raging Spirits', [
    r(RB, 65, F, 'mappe', ['Romira\'s Requital', 'Efficiency II'], 'Lanciato dal Demon Magus al posto di Bonestorm. Gemma non oltre il liv. 12: usa il tuo mana. Finché non hai Romira\'s Requital, Loyalty.'),
    r(MR, 65, F, 'mappe', nota='Lanciato dal Demon Magus insieme a Living Bomb, per creare i Raging Spirits.'),
    r(OL, 22, F, 'gemma liv. 7', nota='Indica solo quando si sblocca.', v='cita')])
voce('Living Bomb', 'incantesimi', 'g:Living Bomb', 'Fuoco sul nemico: crea i Raging Spirits', [
    r(MR, 65, F, 'mappe', nota='Lanciata dal Demon Magus insieme a Detonate Dead, per creare i Raging Spirits.')], dedotto=False, da=[MR])
voce('Bonestorm', 'incantesimi', 'g:Bonestorm', 'Danno a distanza', [
    r(MR, 36, 64, 'Atto 3, liv. 36', nota='Lanciata dal Demon Magus.'),
    r(RB, 15, 64, 'fino alle mappe', nota='Lanciata dal Demon Magus, poi lascia il posto a Detonate Dead.'),
    r(OL, 14, F, 'gemma liv. 5', nota='Nella strada caos, dall\'Atto 1.', v='cita')])
voce('Thunderstorm', 'incantesimi', 'g:Thunderstorm', 'Fulmine ad area', [
    r(MR, 15, F, 'Atto 2, liv. 15', nota='Lanciata dal Demon Magus.')])
voce('Entangle', 'incantesimi', 'g:Entangle', 'Rallenta i nemici', [
    r(MR, 15, F, 'Atto 2, liv. 15', nota='Lanciata dal Demon Magus. Fermala al liv. 9 della gemma.')])
voce('Convalescence', 'incantesimi', 'g:Convalescence', 'Recupero di emergenza dell\'Energy Shield', [
    r(RB, 43, F, FIN, ['Cooldown Recovery II', 'Rapid Casting II', 'Prolonged Duration II'], 'Per la guida non compare più nella pagina Witch del menu di taglio delle gemme.')], dedotto=False, da=[RB])
voce('Incinerate', 'incantesimi', 'g:Incinerate', 'Fuoco canalizzato', [
    r(OL, 31, F, 'nessun livello indicato', nota='La cita solo per dire che Pyromantic Pact non ha effetto su Incinerate.', v='cita')])

# ---------- servitori ----------
voce('Skeletal Arsonist', 'servitori', 'g:Skeletal Arsonist', 'Danno di fuoco a distanza', [
    r(MR, 6, 14, 'Atto 1, prima gemma liv. 3', ['Multishot I', 'Last Gasp']),
    r(MR, 15, 29, 'Atto 2, liv. 15', ['Multishot II', 'Elemental Armament II']),
    r(MR, 30, 39, 'Atto 3, liv. 30', ['Feeding Frenzy I'], 'Si aggiunge agli altri supporti.'),
    r(MR, 40, F, 'Atto 4, liv. 40', nota='Li sostituisce la Vaal Guard. Restano la scelta di riserva, con meno danno, se gli effetti degli spettri rallentano il gioco.', v='cita'),
    r(MO, 1, 29, SENZA, ['Multishot I', 'Elemental Armament I'], 'È il centro della build.'),
    r(MO, 1, 13, 'Atto 1', ['Multishot I', 'Elemental Armament I', 'Rapid Attacks I'], VECCHIA),
    r(RB, 6, 42, 'dal liv. 6', nota='Al posto degli Sniper. Togline uno se ti mancano 30 Spirito.'),
    r(RB, 43, F, 'liv. 43', nota='Li toglie: lo Spirito va alle Vaal Guard.', v='lascia'),
    r(OL, 6, F, 'gemma liv. 3', nota='Li prende appena si sbloccano.')], dedotto=False, da=[MR], alias='arsonists piromante')
voce('Skeletal Warrior', 'servitori', 'g:Skeletal Warrior', 'Scheletri per Pain Offering', [
    r(MR, 1, 29, 'Atto 1', nota='Un secondo Warrior dallo Spirito della Rattling Sceptre, da togliere per fare posto a due Arsonist. Nessun supporto indicato.'),
    r(MR, 30, F, 'Atto 3, liv. 30', ['Sacrificial Lamb I', 'Essence Harvest']),
    r(MO, 1, 29, SENZA, ['Last Gasp']),
    r(RB, 43, F, FIN, ['Sacrificial Lamb I', 'Meat Shield II', 'Elemental Army'], 'Non aggiungerne altri: bastano i due gratis della Rattling Sceptre.')], dedotto=False, da=[RB])
voce('Skeletal Sniper', 'servitori', 'g:Skeletal Sniper', 'Danno a distanza, solo all\'inizio', [
    r(MO, 1, 9, 'inizio Atto 1', ['Brutality I', 'Rapid Attacks I']),
    r(MO, 10, F, 'durante l\'Atto 1', nota='Passa agli Arsonist: Gas Arrow è cambiato nella 1.0.', v='lascia'),
    r(RB, 1, 5, 'liv. 1', ['Multishot I', 'Fire Attunement']),
    r(RB, 6, F, 'liv. 6', nota='Li sostituisce con gli Arsonist.', v='lascia'),
    r(OL, 1, 5, 'liv. 1', nota='Fino agli Arsonist.')])
voce('Skeletal Cleric', 'servitori', 'g:Skeletal Cleric', 'Cura e rianima i servitori', [
    r(MR, 52, F, 'Atti 5-6', nota='Uno o due. Rinforza anche Muster. Nessun supporto indicato.'),
    r(RB, 52, F, FIN, ['Rapid Casting II', 'Meat Shield II'], 'Solo se ti avanza Spirito.'),
    r(OL, 52, F, 'gemma liv. 13', nota='Indica solo quando si sblocca.', v='cita')], dedotto=False, da=[MR, RB])
voce('Skeletal Storm Mage', 'servitori', 'g:Skeletal Storm Mage', 'Shock sui nemici, rinforza Muster', [
    r(RB, 43, F, FIN, ['Muster', 'Shock', 'Lightning Attunement'], 'Ne basta uno.'),
    r(MR, 65, F, 'mappe', nota='Dal 26/12 al posto dello Skeletal Reaver. Nessun supporto indicato.'),
    r(OL, 41, F, 'gemma liv. 11', nota='Indica solo quando si sblocca.', v='cita')], dedotto=False, da=[RB])
voce('Skeletal Reaver', 'servitori', 'g:Skeletal Reaver', 'Danno in mischia', [
    r(MR, 65, F, 'mappe', nota='Dal 26/12 la guida lo sostituisce con lo Skeletal Storm Mage.', v='lascia'),
    r(OL, 31, F, 'gemma liv. 9', nota='Indica solo quando si sblocca.', v='cita')])
voce('Skeletal Brute', 'servitori', 'g:Skeletal Brute', 'Mischia pesante', [
    r(MR, 65, F, 'mappe', nota='Nessun supporto indicato.'),
    r(OL, 52, F, 'gemma liv. 13', nota='Indica solo quando si sblocca.', v='cita')])
voce('Skeletal Frost Mage', 'servitori', 'g:Skeletal Frost Mage', 'Freddo a distanza', [
    r(OL, 14, F, 'gemma liv. 5', nota='Indica solo quando si sblocca.', v='cita')])
voce('Raise Zombie', 'servitori', 'g:Raise Zombie', 'Corpi in prima linea', [
    r(OL, 14, F, 'gemma liv. 5', nota='Fa parte del percorso a servitori.')])
voce('Infernal Hound', 'servitori', 'g:Summon Infernal Hound', 'Servitore in più', [
    r(MR, 30, F, 'Atto 3, liv. 30', nota='Entra nella barra. Nessun supporto indicato.'),
    r(RB, 43, F, 'variante con oggetti più deboli', ['Feeding Frenzy II', 'Rage III'], 'Serve Loyal Hellhound al posto di Beidat\'s Hand.'),
    r(OL, 1, F, 'ascendenza', nota='Loyal Pack aggiunge altri due segugi.', v='cita')], dedotto=False, da=[RB], alias='summon infernal hound segugio')
voce('Demon Magus', 'servitori', None, 'Lancia incantesimi al posto tuo', [
    r(MR, 15, 35, 'Atto 2, prima prova', nota='Incantesimi: Thunderstorm ed Entangle.'),
    r(MR, 36, 64, 'Atto 3, liv. 36', nota='Aggiunge Bonestorm.'),
    r(MR, 65, F, 'mappe', nota='Lancia Detonate Dead e Living Bomb per creare i Raging Spirits.'),
    r(RB, 15, 64, 'Atto 2, prima prova', nota='Lancia Bonestorm.'),
    r(RB, 65, F, 'mappe', ['Romira\'s Requital', 'Efficiency II'], 'Lancia Detonate Dead, con la gemma non oltre il liv. 12.'),
    r(OL, 15, F, 'ascendenza', nota='Lancia solo gli incantesimi incastonati; dalla 1.0.0c quelli di fuoco creano anche Raging Spirits.', v='cita')], dedotto=False, da=[MR, RB], alias='vassal of k\'tash')

# ---------- spettri e gemme Spirito ----------
voce('Raging Spirits', 'spiriti', 'g:Raging Spirits', 'Danno di fuoco: nascono dai tuoi incantesimi di fuoco', [
    r(MR, 10, 14, 'Atto 1, liv. 10', ['Rapid Attacks I', 'Last Gasp']),
    r(MR, 15, 29, 'Atto 2, liv. 15', ['Minion Splash I']),
    r(MR, 30, F, 'Atto 3, liv. 30', ['Feeding Frenzy I'], 'Punta ad averne circa 10 nei combattimenti con i boss.'),
    r(MO, 10, 29, 'livello non indicato (gemma liv. 4)', ['Fire Attunement', 'Elemental Armament I']),
    r(RB, 10, 42, 'Atto 1, liv. 10', ['Last Gasp', 'Rapid Attacks I'], 'Fire Attunement in alternativa a Rapid Attacks I.'),
    r(RB, 43, F, FIN, ['Feeding Frenzy II', 'Muster', 'Rapid Attacks II', 'Fire Attunement'], '30 Spirito. Terzo nell\'ordine, dopo Vaal Guard e Ravenous Swarm.'),
    r(OL, 10, F, 'gemma liv. 4', nota='Appena hai Spirito.')], dedotto=False, da=[RB])
voce('Ravenous Swarm', 'spiriti', 'g:Ravenous Swarm', 'Sciame: toglie armatura ai nemici e sfrutta Impale', [
    r(MR, 15, 29, 'Atto 2, liv. 15', nota='Con una gemma Spirito in più. Nessun supporto indicato.'),
    r(MR, 30, F, 'Atto 3, liv. 30', ['Rapid Attacks I'], 'Più avanti Overabundance I, poi Heft.'),
    r(RB, 15, 42, 'Atto 2', nota='30 Spirito.'),
    r(RB, 43, F, FIN, ['Feeding Frenzy II', 'Rage III', 'Brutality II', 'Uruk\'s Smelting', 'Heavy Swing'], '30 Spirito, subito dopo gli spettri. Finché non hai Uruk\'s Smelting, Armour Demolisher II.'),
    r(OL, 10, F, 'gemma liv. 4', nota='Lo indica nella strada caos, dall\'Atto 1.', v='cita')], dedotto=False, da=[RB],
    avviso='Dalla 1.0.1 conta come servitore non danneggiabile: Feeding Frenzy non vale su di lui, anche se RankedBoost lo elenca ancora.')
voce('Vaal Guard', 'spiriti', 's:Metadata/Monsters/VaalMonsters/Living/VaalGuardMortarLiving', 'Danno a distanza con granate di fuoco', [
    r(MR, 40, F, 'Atto 4, liv. 40', ['Feeding Frenzy I', 'Brutality II', 'Multishot II', 'Muster'], '32 Spirito per la guida. Lega quella che lancia Explosive Grenade, a Utzaal, non le altre due.'),
    r(RB, 30, 42, 'Atti 3-4', nota='A Utzaal quella con le granate, poi una in più ogni 32 Spirito liberi.'),
    r(RB, 43, F, 'liv. 43', ['Multishot II', 'Feeding Frenzy II', 'Brutality II', 'Muster', 'Heft'], 'Quattro o cinque, con 188 o 220 Spirito. Restano fino alle mappe.'),
    r(OL, 22, F, 'Atti 2-3', nota='Bind Spectre sulle Vaal Guard.')], dedotto=False, da=[MR], alias='bind spectre spettro granate')
voce('Plague Harvester', 'spiriti', 's:Metadata/Monsters/PlagueBringer/PlagueBringer', 'Danno principale; in mischia sta tra te e i nemici', [
    r(RB, 65, F, 'mappe', ['Muster', 'Feeding Frenzy II', 'Brutality II', 'Rage III', 'Impale'], 'Almeno tre, meglio quattro (84 Spirito l\'uno). Varianti: Minion Splash II al posto di Brutality II, Heavy Swing al posto di Impale.'),
    r(RB, 43, 64, 'prima delle mappe', nota='La guida resta sulle Vaal Guard finché gli oggetti non reggono tre Plague Harvester.', v='cita'),
    r(MR, 92, F, 'dal liv. 92', nota='Sostituisce le Vaal Guard. Nessun supporto indicato.')], dedotto=False, da=[RB], alias='bind spectre spettro')

# elenco usato anche per gli altri spettri
note_spettri = [
    dict(se='caster', testo='Outputlag: gli spettri che lanciano incantesimi fanno circa il 25% di danno in meno a gemma 10 e il 55% in meno a gemma 20 rispetto a prima della 1.0. Quelli che attaccano reggono meglio.', g=OL),
    dict(nome='Vaal Guard', tranne='Metadata/Monsters/VaalMonsters/Living/VaalGuardMortarLiving', testo='Metaroad: delle Vaal Guard lega solo quella che lancia Explosive Grenade, non le altre due.', g=MR, v='lascia')]
fasce = [dict(id='f1', nome='1-9', da=1, a=9, tappa='Atto 1'), dict(id='f2', nome='10-14', da=10, a=14, tappa='fine Atto 1'), dict(id='f3', nome='15-29', da=15, a=29, tappa='Atto 2'),
         dict(id='f4', nome='30-39', da=30, a=39, tappa='Atto 3'), dict(id='f5', nome='40-51', da=40, a=51, tappa='Atto 4'), dict(id='f6', nome='52-64', da=52, a=64, tappa='Atti 5-6'), dict(id='f7', nome='65+', da=65, a=100, tappa='mappe')]
out = dict(schema='consulta_guide/v1', aggiornato='2026-12-29',
    nota='Le guide danno tappe o atti, non ogni livello. Dove c\'è solo l\'atto, i livelli della fascia sono una mia approssimazione.',
    limiti=['Metaroad: le tabelle dei supporti non si caricano; uso il testo della guida.', 'Mobalytics: le schede per atto non si leggono; i supporti valgono per l\'inizio del gioco.', 'Outputlag: dice quando si sblocca una gemma, non i supporti.'],
    fasce=fasce, note_spettri=note_spettri, voci=V)
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
cat = {x['nome']: x for x in json.load(open(R + '/gemme_catalogo.json'))['gemme']}
senza = sorted({s for v in V for x in v['righe'] for s in x['sup'] if s not in cat})
out['supporti_senza_dati'] = senza
json.dump(out, open(R + '/consulta_guide.json', 'w'), ensure_ascii=False, indent=1)
print(len(V), 'voci', sum(len(v['righe']) for v in V), 'righe; supporti non in PoB2:', senza)
for v in V:
    if v['k'] and v['k'][0] == 'g' and v['k'][2:] not in cat: print('gemma non in catalogo:', v['k'])
