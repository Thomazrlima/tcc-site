from common import *
import re,base64,gzip,subprocess
root=pathlib.Path('new')
html=open('base.html').read()
(root/'index.html').write_text(html)
p=page()
p.on("pageerror",lambda e:sys.exit(str(e)))
p.wait_for_function("boardCount.innerText==='11 / 11'&&boardResults.querySelector('button')!==null")
def snapshot(v):
 return p.evaluate("""v=>{
 let node=document.getElementById(v),copy=node.cloneNode(true);
 for(let c of copy.querySelectorAll('input,select')) {
 const val=document.getElementById(c.id).value;
 if(c.tagName==='SELECT')for(let o of c.options)o.toggleAttribute('selected',o.value===val);
 else c.setAttribute('value',val)
 }
 return copy.innerHTML
 }""",v)
views={'board':snapshot('board')}
saved=p.evaluate('({...localStorage})')
for v in ['players','clubs']:
 p.click('[data-nav='+v+']')
 p.wait_for_selector('#marketResults tbody tr' if v=='players' else '#clubPanel [data-profile]')
 views[v]=snapshot(v)
 if v=="players": expectedCount=int(p.inner_text("#marketCount").split()[0]);print(expectedCount)
print([len(v) for v in views.values()])
exec(open('market.py').read())
b.close()
payload=base64.b64encode(gzip.compress(json.dumps([views,saved],ensure_ascii=False).encode(),mtime=0)).decode()
shell=open('fast.js').read().replace('PACKED',payload).replace('SEARCHDATA',base64.b64encode((root/'search-fast.json.gz').read_bytes()).decode())
(root/'shell-v138.mjs').write_text(shell)
html=html.replace('<main>','<main hidden>').replace('./app-v139.mjs','./shell-v138.mjs').replace('<head>','<head><link rel="modulepreload" href="./shell-v138.mjs">')
assert '<main hidden>' in html
(root/'index.html').write_text(html)
app=(root/'app-v139.mjs').read_text().replace("const clubOptions=","window.prepareLive();const clubOptions=").replace("const initialView=new URLSearchParams(location.search).get('view')","const initialView=window.startView")
app=app.replace("if(view==='clubs')renderClub();","if(view==='clubs')window.clubReady=renderClub();")
app=app.replace("takeStartup('score-recovery-v137.json').catch(()=>null)", "Promise.resolve("+ (root/'score-recovery-v137.json').read_text()+")")
app=app.replace("takeStartup('season-general-v139.json').catch(()=>({}))","Promise.resolve("+(root/"season-general-v139.json").read_text()+")")
pack=(root/'startup-pack-v136.mjs').read_text().replace("const r=await fetch('./'+name)","performance.mark(name+':start');const r=await fetch('./'+name)").replace("const items=await new Response(stream).json()","const text=await new Response(stream).text();performance.mark(name+':decoded');const items=JSON.parse(text);performance.mark(name+':parsed')").replace('return JSON.parse(raw);','const item=JSON.parse(raw);performance.mark(file+":parsed");return item;')
(root/'engine-src.mjs').write_text(app.replace('./startup-pack-v136.mjs','./instrument.mjs'))
(root/'instrument.mjs').write_text(pack)
subprocess.run(['node_modules/.bin/esbuild','new/engine-src.mjs','--bundle','--format=esm','--minify','--outfile=new/engine-v138.mjs'],check=True)
