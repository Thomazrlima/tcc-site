from pathlib import Path
import hashlib,json,subprocess,re
root=Path('new')
sha=lambda data:hashlib.sha256(data).hexdigest()
manifest={p.name:sha(p.read_bytes()) for p in root.glob('startup-v136-*.json.gz')}
cache=Path('cache.js').read_text()
app=(root/'engine-src.mjs').read_text().replace('persist()}\n// Explain','''persist();window.rememberBoard(!projectionDataPartial&&scoreDataVersion==='v115'&&state.boardLimit===12&&($('boardYear').value==='2026'||playerStyleStatus==='ready'))}
 // Explain''')
assert 'window.rememberBoard' in app
(root/'return-engine.mjs').write_text(app.replace('./instrument.mjs','./return-pack.mjs'))
(root/'return-pack.mjs').write_text((root/'instrument.mjs').read_text().replace("await fetch('./'+name)","await window.returnPack(name)"))
def bundle(src,out):
 subprocess.run(['../ht138/node_modules/.bin/esbuild',src,'--bundle','--format=esm','--minify','--outfile=new/'+out],check=True)
bundle('new/return-engine.mjs','engine-v140.mjs')
s=Path('new/shell-v138.mjs').read_text()
s=s[:s.index(' for(const file of [')]+""" warmPacks();
"""+s[s.index(' return loading=import'):]
s=s.replace('engine-v138.mjs','engine-v140.mjs')
s=s.replace('const [views,saved]','let [views,saved]')
s=s.replace('if(!Object.hasOwn(views,view)||Object.entries(saved).some(([k,v])=>localStorage.getItem(k)!==null&&localStorage.getItem(k)!==v))return activate();',"""if(!Object.hasOwn(views,view))return activate();
 if(names.some(k=>localStorage.getItem(k)!==null&&localStorage.getItem(k)!==saved[k])){
  warmPacks();
  if(view!=='board'||!await resumeBoard(prefs()))return activate();
  views={board:null};
 }
 window.addEventListener('storage',e=>{if(e.key===null||names.includes(e.key)){document.querySelector('main').hidden=true;location.reload()}},opts);""")
s=s.replace('el(k).innerHTML=html','if(html!==null)el(k).innerHTML=html').replace("mark('shell:interactive');","mark('shell:interactive');if(restored)activate();")
s=s.replace("document.querySelector('main').hidden=false;\n mark('live:render');","document.querySelector('main').hidden=true;\n mark('live:render');").replace("mark('live:ready');","document.querySelector('main').hidden=false;mark('live:ready');")
assert 'resumeBoard' in s and 'warmPacks' in s
tag=sha((root/'engine-v140.mjs').read_bytes()+(cache+s+json.dumps(manifest)).encode())
Path('entry.js').write_text(cache.replace('BUILD_HASH',tag).replace('PACK_HASHES',json.dumps(manifest))+s)
bundle('entry.js','shell-v140.mjs')
(root/'index.html').write_text(Path('new/index.html').read_text().replace('shell-v138','shell-v140'))
