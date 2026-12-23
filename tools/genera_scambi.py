"""Aggiunge a ogni fascia di data/upgrade.json l'atto (`atto`) e le gemme da togliere/sostituire e da aggiungere.

Solo da guide validate (piano.json) o da opzioni già calcolate con PoB2 (campo `opzione`).
L'abbinamento fascia → atto segue i livelli tipici delle guide: DA VERIFICARE.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
f = ROOT / 'data' / 'upgrade.json'
up = json.loads(f.read_text(encoding='utf-8'))

ATTO = {'f24': 2, 'f26': 2, 'f31': 3}  # f36: atto non indicato dalle guide validate
TOGLI = {
    'f26': [
        {'gemma': 'spectre', 'titolo': 'Spettro: Minion Splash I → Feeding Frenzy I', 'testo': 'Sul Plague Harvester: +31% sul bersaglio singolo in PoB2, ma perdi il danno sui nemici vicini. Feeding Frenzy è tier 3.', 'opzione': 'spec_ff', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'hound', 'titolo': 'Segugio: Magnified Area I → Searing Flame I (da provare)', 'testo': "Sull'Infernal Hound: rinforza l'ignite, che PoB2 non calcola (in PoB2 il colpo scende). Provalo in gioco sui boss.", 'opzione': None, 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'flamewall', 'titolo': 'Prolonged Duration I → Concentrated Area', 'testo': 'Su Flame Wall: libera 1 supporto di Forza, ne usa 1 di Intelligenza.', 'opzione': 'fw_ignite_ca', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'arson', 'titolo': 'Multishot I: toglilo solo contro i boss', 'testo': 'Su Skeletal Arsonist: 1 bomba invece di 3, ma ognuna fa più del doppio. PoB2 misura UNA bomba: conta quante colpiscono.', 'opzione': 'ars_senza_multishot', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
    ],
}
AGGIUNGI = {
    'f26': [
        {'gemma': None, 'titolo': 'Flammability (maledizione)', 'testo': 'Al posto di Enfeeble. Non la trovo nei dati di PoB2 per la 1.0: controlla in gioco che esista ancora.', 'opzione': None, 'fonti': [], 'fonti_archivio': ['maxroll-minion-army-leveling'], 'affidabilita': 'DA VERIFICARE', 'pre_1_0': True},
    ],
    'f31': [
        {'gemma': 'rs', 'titolo': 'Feeding Frenzy su Raging Spirits', 'testo': "Terzo slot con un Lesser Jeweller's Orb.", 'opzione': None, 'fonti': ['metaroad-minion-army-1.0'], 'affidabilita': 'DA GUIDA'},
        {'gemma': 'arson', 'titolo': 'Fire Penetration su Skeletal Arsonist', 'testo': "Terzo slot con un Lesser Jeweller's Orb.", 'opzione': None, 'fonti': [], 'fonti_archivio': ['maxroll-minion-army-leveling'], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'cleric', 'titolo': 'Skeletal Cleric', 'testo': 'Solo con Spirito avanzato: Metaroad lo aggiunge negli Atti 5 e 6.', 'opzione': None, 'fonti': ['metaroad-minion-army-1.0', 'rankedboost-minion-infernalist-1.0'], 'affidabilita': 'DA GUIDA'},
    ],
}
for fa in up['fasce']:
    fa['atto'] = ATTO.get(fa['id'])
    fa['togli'] = TOGLI.get(fa['id'], [])
    fa['aggiungi'] = AGGIUNGI.get(fa['id'], [])
up['atto_nota'] = "Fasce di livello collegate all'atto in base ai livelli tipici delle guide: DA VERIFICARE."
f.write_text(json.dumps(up, ensure_ascii=False, indent=1), encoding='utf-8')
print([(x['id'], x['atto'], len(x['togli']), len(x['aggiungi'])) for x in up['fasce']])
