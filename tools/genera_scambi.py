"""Aggiunge a ogni fascia di data/upgrade.json l'atto (`atto`) e le gemme da togliere/sostituire e da aggiungere.

Solo da guide validate (piano.json) o da opzioni già calcolate con PoB2 (campo `opzione`).
L'abbinamento fascia → atto segue i livelli tipici delle guide: DA VERIFICARE.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
f = ROOT / 'data' / 'upgrade.json'
up = json.loads(f.read_text(encoding='utf-8'))

ATTO = {'f51': 4}  # liv. 52 al 01/01 con la penalità dell'Atto 4 nel PoB2 di Giuseppe
TOGLI = {
    'f51': [
        {'gemma': 'fireball', 'titolo': 'Fireball → Flameblast', 'testo': "Scelta tua (01/01): Flameblast 13 è già montato con Searing Flame II e Burgeon I. PoB2 0.28 non calcola le cariche: provalo in gioco sui boss. Alternativa calcolata: Firestorm.", 'opzione': 'fs_fireball', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
        {'gemma': 'hound', 'titolo': 'Segugio: Magnified Area I → Meat Shield II (solo se muore spesso)', 'testo': "Con Hulking Minions il segugio colpisce di più ma è più fragile di prima. Se muore spesso, Meat Shield II al posto di Magnified Area I lo rende il più resistente della squadra.", 'opzione': 'hound_ms2_al_posto_ma', 'fonti': [], 'affidabilita': 'DA VERIFICARE'},
    ],
}
AGGIUNGI = {
    'f51': [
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
