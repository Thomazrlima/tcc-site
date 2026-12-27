"""Index verified athlete identities across 2026 club-season match rosters.
Raw roster observations remain in original files; no name matching or imputation."""
import collections, json
from pathlib import Path
root = Path(__file__).resolve().parents[1] / 'dist'
identity = json.loads((root/'identity-2026.json').read_text())['links']
index = collections.defaultdict(set)
for path in sorted((root/'historical-rosters').glob('*.json')):
    for key, roster in json.loads(path.read_text()).items():
        if roster['season'] != 2026:
            continue
        for p in roster['players']:
            sid=str(p['sourceId'])
            if not sid.startswith('cbf:'):
                continue
            tm=identity.get(sid.removeprefix('cbf:'),{}).get('tm')
            index[sid].add(key)
            if tm: index[str(tm)].add(key)
out={k:sorted(v) for k,v in sorted(index.items())}
(root/'player-history-2026.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
print(f'{len(out)} identity keys; {sum(len(v) for v in out.values())} pointers; Gustavo Coutinho: {out.get("612340")}')
