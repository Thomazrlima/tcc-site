from pathlib import Path
import json,gzip,hashlib,re
files=set('data.json clubs.json enrichment-manifest.json lineups.json assets/verified.json current-market-index.json league-calibration-v99.json market-asof-packed-v135.json market-asof-update-v99.json current-players-2026.json current-latam-tactical-2026.json current-biometry-2026.json fotmob-role-evidence-v105.json fotmob-latam-candidates-v115.json fotmob-ranking-index-v115.json score-identity-manifest-v129.json score-recovery-v136.json technical-counts-manifest-v131.json annual-display-v131.json lower-uru1-01-v110.json display-name-patches-v115.json photo-patches-v115.json current-market-patch-v123.json market-identity-v129.json profile-finance-patches-v130.json new-prices-v132.json historical-roster-index.json current-club-catalog-2026.json historical-position-fallback.json lineup-positions-2026.json identity-2026.json espn-observations-2026-verified.json lineups-macro-2025.json macro-position-evidence.json team-style.json espn-team-style-2026.json goalkeepers.json latam-data/index-v133.json incumbent-benchmarks.json'.split())
files.update(json.load(open('score-identity-manifest-v129.json'))['chunks'])
files.update(json.load(open('technical-counts-manifest-v131.json'))['files'])
s=Path('app-v136.mjs').read_text()
files.update(re.findall(r"loadProjectionPayload\('([^']+)',",s))
data={}
for f in files:
 t=Path(f).read_text();json.loads(t);data[f]=t
# balanced compressed sizes across three transfer channels. Each part is self-contained and file content is kept byte-equivalent.
parts=[{}, {}, {}];sizes=[0]*3
for f,t in sorted(data.items(),key=lambda kv:len(gzip.compress(kv[1].encode(),compresslevel=1)),reverse=True):
 i=min(range(3),key=lambda k:sizes[k]);parts[i][f]=t;sizes[i]+=len(gzip.compress(t.encode(),compresslevel=1))
manifest={}
for i,part in enumerate(parts):
 name=f'startup-v136-{i+1}.json.gz';buf=gzip.compress(json.dumps(part,ensure_ascii=False,separators=(',',':')).encode(),compresslevel=9,mtime=0);Path(name).write_bytes(buf)
 for f in part:manifest[f]=name
 print(name,len(buf),len(part),'items')
Path('startup-pack-v136.mjs').write_text('''// Immutable, versioned startup assets. Each bundle is an exact copy of the individual JSON documents.
const map=Object.freeze('''+json.dumps(manifest,separators=(',',':'))+''');
const packs=new Map();
async function loadPack(name){const r=await fetch('./'+name);if(!r.ok)throw Error('Bundle '+r.status);
 const stream=r.body.pipeThrough(new DecompressionStream('gzip'));const items=await new Response(stream).json();if(!items||typeof items!=='object')throw Error('Invalid bundle');return items;}
export function startPack(){if(typeof DecompressionStream!=='function')return;for(const name of new Set(Object.values(map))){const p=loadPack(name);p.catch(()=>{});packs.set(name,p);}}
export async function fetchStartup(file){const name=map[file];if(name&&packs.has(name)){try{const p=await packs.get(name);if(typeof p[file]==='string'){const raw=p[file];delete p[file];return JSON.parse(raw);}}catch(e){console.warn('Bundle indisponível, usando arquivos individuais',name);packs.delete(name);}}
 const r=await fetch('./'+file);if(!r.ok)throw Error(file+' HTTP '+r.status);return r.json();}
''')
# Rewrite only startup request sites; original optional defaults and retries remain.
a=s.index('const startupPrefetch=new Map()');b=s.index('const [data,archive',a)
s=s[:a]+"""import {startPack,fetchStartup} from './startup-pack-v136.mjs';
startPack();
const takeStartup=fetchStartup;
"""+s[b:]
s=s.replace(".map(f=>fetch('./'+f).then(r=>{if(!r.ok)throw Error('Base indisponível: '+f);return r.json()}))",".map(takeStartup)")
s=s.replace("const r=await fetch('./'+file,{cache:i?'reload':'default'});if(!r.ok)throw Error(file+' HTTP '+r.status);const p=await r.json();","const p=i===0?await takeStartup(file):await fetch('./'+file,{cache:'reload'}).then(r=>{if(!r.ok)throw Error(file+' HTTP '+r.status);return r.json()});")
s=s.replace("if(i===0&&startupPrefetch.has(file))return await takeStartup(file);","if(i===0)return await takeStartup(file);")
# explicit top-level reads only, not lazy historical/profile requests
for f in files:
 s=re.sub(r"await fetch\('\./"+re.escape(f)+r"'\)\.then\(r=>r\.ok\?r\.json\(\):(?:null|\{[^;]*?\})\)(?=\.catch)",lambda _:f"await takeStartup('{f}')",s)
Path('app-v136.mjs').write_text(s)
p=Path('index.html');p.write_text(p.read_text().replace('app-v135.mjs','app-v136.mjs'))
# source evidence for reproduction and proof exact
report={'files':len(data),'rawBytes':sum(len(t.encode()) for t in data.values()),'packedBytes':sum(Path(f'startup-v136-{i}.json.gz').stat().st_size for i in range(1,4)),'sha256':{f:hashlib.sha256(t.encode()).hexdigest() for f,t in data.items()}}
for i,part in enumerate(parts,1):
 j=json.loads(gzip.decompress(Path(f'startup-v136-{i}.json.gz').read_bytes()));assert j==part
Path('../docs/v136').mkdir(parents=True,exist_ok=True);Path('../docs/v136/startup-audit.json').write_text(json.dumps(report,indent=2))
print('TOTAL',report['files'],report['rawBytes'],report['packedBytes'])
