"""Aggiunge a ogni fascia di data/upgrade.json l'atto (`atto`) e le gemme da togliere/sostituire e da aggiungere.

Solo da guide validate (piano.json) o da opzioni già calcolate con PoB2 (campo `opzione`).
L'abbinamento fascia → atto segue i livelli tipici delle guide: DA VERIFICARE.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
f = ROOT / 'data' / 'upgrade.json'
up = json.loads(f.read_text(encoding='utf-8'))

ATTO = {'f36': 3}  # liv. 37 al 25/12 con la penalità dell'Atto 3 nel PoB2 di Giuseppe; f36/f41: atto non indicato dalle guide validate
TOGLI = {
    'f36': [
        {'gemma': 'spectre', 'titolo': 'Plague Harvester: Minion Splash I → Muster', 'testo': "Muster è tier 3 e ce l'hai: più danno, Elemental Army resta. DA VERIFICARE quanti tipi di servitori conta il gioco.", 'opzione': 'ph_muster', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'spark', 'titolo': 'Spark: Projectile Acceleration → Controlled Destruction', 'testo': 'Nel terzo castone: in PoB2 Projectile Acceleration non aggiunge danno; Controlled Destruction sì, e consuma meno mana. Spark non fa più critici.', 'opzione': 'spark_cd', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'fireball', 'titolo': 'Fireball: Unleash → Considered Casting', 'testo': 'Stesso danno o di più, con meno mana al secondo: Unleash costa il 50% in più. Lanci più piano.', 'opzione': 'fireball_cc', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'hound', 'titolo': 'Segugio: Meat Shield I → Brutality II (solo se non muore)', 'testo': "Meat Shield I gli dà +54% di vita effettiva ma dimezza quasi il colpo. Se il segugio regge, Brutality II rende molto di più.", 'opzione': 'hound_ms_brut2', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'flamewall', 'titolo': 'Prolonged Duration I → Concentrated Area', 'testo': 'Su Flame Wall: libera 1 supporto di Forza, ne usa 1 di Intelligenza.', 'opzione': 'fw_ignite_ca', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
    ],
}
AGGIUNGI = {
    'f36': [
        {'gemma': None, 'titolo': 'Flammability (maledizione)', 'testo': 'Al posto di Enfeeble. Non la trovo nei dati di PoB2 per la 1.0: controlla in gioco che esista ancora.', 'opzione': None, 'fonti': [], 'fonti_archivio': ['maxroll-minion-army-leveling'], 'affidabilita': 'DA VERIFICARE', 'pre_1_0': True},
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
