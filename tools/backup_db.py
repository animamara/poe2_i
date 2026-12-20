"""Backup dei dati che Giuseppe inserisce nell'app (database della pagina).

1. Leggi il database con db_get/db_list (slug c3b51c8e-e3c2-428d-a060-3d554aaad16b):
   config/attuale, livelli/*, decisioni/*, guide_nuove/* (e scelte/* se c'è).
2. Salva il risultato in un file JSON: {"config": {...}|null, "livelli": [...], "decisioni": [...], "guide_nuove": [...], "scelte": [...]}
3. python3 tools/backup_db.py <dump.json> [dove,...]
   → backup/db_<AAAAMMGG_HHMM>.json, backup/db_ultimo.json e data/backup_info.json (data dell'ultimo backup, mostrata nell'app).
4. Committa nel repo e carica backup/db_<...>.json nella cartella Drive «POE2 Infernalist».
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
dump = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
dove = sys.argv[2].split(',') if len(sys.argv) > 2 else ['repo', 'Drive']
now = datetime.now(timezone.utc)
dump = {'schema': 'backup_db/v1', 'data': now.isoformat(), **dump}
(ROOT / 'backup').mkdir(exist_ok=True)
nome = f"db_{now.strftime('%Y%m%d_%H%M')}.json"
for p in [ROOT / 'backup' / nome, ROOT / 'backup' / 'db_ultimo.json']:
    p.write_text(json.dumps(dump, ensure_ascii=False, indent=1), encoding='utf-8')
info = {'schema': 'backup_info/v1', 'ultimo': now.isoformat(), 'file': f'backup/{nome}', 'dove': dove,
        'contenuto': {'config': dump.get('config') is not None, 'livelli': len(dump.get('livelli') or []),
                      'decisioni': len(dump.get('decisioni') or []), 'guide_nuove': len(dump.get('guide_nuove') or [])}}
(ROOT / 'data' / 'backup_info.json').write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf-8')
print(nome, info['contenuto'])
