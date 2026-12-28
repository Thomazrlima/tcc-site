# Run in a copy of V153 stage, with its entry.js, new/ and node_modules/.bin/esbuild.
from pathlib import Path
import re, hashlib, subprocess, shutil
root=Path('new'); src=Path('wire-src');src.mkdir(exist_ok=True)
subprocess.run(['python',str(Path(__file__).with_name('wire.py'))],check=True)
for p in root.glob('*.mjs'):shutil.copy2(p,src/p.name)
for k in ['role-repair-v144','neutral-score-v145','short-score-v148','role-calibration-v150','residual-v151','finance-recovery-v152','espn-role-bridge-v153']:
 p=src/(k+'-data.mjs');name=re.match(r'export const (\w+)=',p.read_text())[1];p.write_text('export const '+name+'=(await window.loadEngineData()).'+name+';\n')
import gzip,json
manifest={}
for i in [1,2,3]:
 old=f'startup-v136-{i}.json.gz';new=f'startup-v154-{i}.json.gz';data=json.loads(gzip.decompress((root/old).read_bytes()))
 raw=('{'+','.join(json.dumps(k)+':'+v for k,v in data.items())+'}').encode()
 b=gzip.compress(raw,9,mtime=0);assert json.loads(gzip.decompress(b))=={k:json.loads(v) for k,v in data.items()}
 (root/new).write_bytes(b);manifest[new]=hashlib.sha256(b).hexdigest()
p=src/'return-pack.mjs';s=p.read_text().replace('startup-v136-','startup-v154-')
a="if(typeof p[file]==='string'){const raw=p[file];delete p[file];const item=JSON.parse(raw);";b="if(Object.hasOwn(p,file)){const item=p[file];delete p[file];";assert a in s;p.write_text(s.replace(a,b))
subprocess.run(['node_modules/.bin/esbuild','wire-src/return-engine.mjs','--bundle','--format=esm','--minify','--outfile=new/engine-v154.mjs'],check=True)
p=Path('entry.js');s=p.read_text()
a="mark('shell:interactive');if(restored)activate();";assert a in s
s=s.replace(a,a+"""else{
 const warm=()=>{if(loading||document.visibilityState==='hidden'||navigator.connection?.saveData||/^(slow-2g|2g)$/.test(navigator.connection?.effectiveType||''))return;
  mark('prefetch:start');warmPacks();
  const link=document.createElement('link');Object.assign(link,{rel:'modulepreload',href:'./engine-v154.mjs'});link.fetchPriority='low';document.head.append(link);
 };
 setTimeout(warm,400);
}""")
hash=hashlib.sha256((root/'engine-data-v154.json.gz').read_bytes()).hexdigest()
code="""let engineData;
window.loadEngineData=()=>engineData??=(async()=>{
 const file='engine-data-v154.json.gz',expected='HASH';
 const cached=await read(file);
 let bytes=cached instanceof ArrayBuffer&&await hex(cached)===expected?cached:null;
 if(!bytes){const r=await fetch('./'+file);if(!r.ok)throw Error('Pacote técnico '+r.status);
 bytes=await r.arrayBuffer();if(await hex(bytes)!==expected)throw Error('Pacote técnico divergente');access(file,bytes)}
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
})().catch(e=>{engineData=null;throw e});
function warmEngineData(){window.loadEngineData().catch(()=>{})}
""".replace('HASH',hash)
s=s.replace('function warmPacks(){',code+'\nfunction warmPacks(){\n warmEngineData();')
a=" return loading=import('./engine-v153.mjs').then(async()=>{";assert a in s
s=s.replace(a,""" const preload=document.createElement('link');Object.assign(preload,{rel:'modulepreload',href:'./engine-v154.mjs'});document.head.append(preload);
 return loading=window.loadEngineData().then(()=>import('./engine-v154.mjs'),()=>{mark('engine:wire-fallback');return import('./engine-v153.mjs')}).then(async()=>{""")
s=re.sub(r'manifest=\{.*?\};',lambda _: 'manifest='+json.dumps(manifest)+';',s,count=1)
s=s.replace('window.returnPack=file=>warm.get(file);',"window.returnPack=file=>warm.get(file)??fetch('./'+file);")
s=s.replace("const build='","const build='v154-fast-");p.write_text(s)
subprocess.run(['node_modules/.bin/esbuild','entry.js','--bundle','--format=esm','--minify','--external:./engine-v154.mjs','--external:./engine-v153.mjs','--outfile=new/shell-v154.mjs'],check=True)
p=root/'index.html';p.write_text(p.read_text().replace('shell-v153.mjs','shell-v154.mjs'))
