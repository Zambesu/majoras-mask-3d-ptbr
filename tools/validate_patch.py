#!/usr/bin/env python3
"""Valida patch.json contra um use.gmsg do usuário (contagem de segmentos)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import gmsg, gmsg_text
if len(sys.argv) != 3:
    print(__doc__); raise SystemExit(2)
patch = json.loads(Path(sys.argv[1]).read_text())
archive = gmsg.Archive.parse(Path(sys.argv[2]).read_bytes())
entries = {e.message_id: e for e in archive.entries}
ok = bad = missing = 0
for key, segments in patch['messages'].items():
    entry = entries.get(int(key))
    if entry is None: missing += 1; continue
    count = sum(1 for t in gmsg_text.decode(entry.payload) if t.kind == 'text')
    if count == len(segments): ok += 1
    else: bad += 1; print('divergente', key, len(segments), count)
print(f'ok={ok} divergentes={bad} ausentes={missing}')
raise SystemExit(0 if bad == 0 and missing == 0 else 1)
