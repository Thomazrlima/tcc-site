s=open('build.py').read()
s=s[:s.index('def inline')] + s[s.index('payload='):]
s=s[:s.index("html=html.replace(")]+'''shell=open('fast.js').read().replace('PACKED',payload).replace('SEARCHDATA',base64.b64encode((root/'search-fast.json.gz').read_bytes()).decode())
(root/'shell-v138.mjs').write_text(shell)
html=html.replace('<main>','<main hidden>').replace('./app-v137.mjs','./shell-v138.mjs').replace('<head>','<head><link rel="modulepreload" href="./shell-v138.mjs">')
assert '<main hidden>' in html
'''+s[s.index("(root/'index.html').write_text(html)\napp="):]
s=s.replace("pack=(root",'''app=app.replace("takeStartup('score-recovery-v137.json').catch(()=>null)", "Promise.resolve("+ (root/'score-recovery-v137.json').read_text()+")")
pack=(root''')
open('build.py','w').write(s)
s=open('fast.js').read()
s=s[:s.index('request??=')]+"""request??=new Response(new Blob([Uint8Array.from(atob('SEARCHDATA'),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).json().then(rows=>{
"""+s[s.index('  index=rows;'):]
s=s.replace("el('guard')?.remove()","document.querySelector('main').hidden=false").replace("el('guard').remove()","document.querySelector('main').hidden=false")
s=s.replace("status('Carregando critérios", """if(!fast)document.addEventListener('click',e=>{
   const nav=e.target.closest('[data-nav],.halftime-brand');
   if(nav){e.preventDefault();view=nav.dataset.nav||'board'}
 },opts);
 status('Carregando critérios""")
open('fast.js','w').write(s)
