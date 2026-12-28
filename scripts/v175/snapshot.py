from common import *
import re,base64,gzip,subprocess
root=pathlib.Path('new')
url=f'http://127.0.0.1:{server.server_port}/new/build.html'
p=b.new_page();p.set_default_timeout(25000);errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.route('**/app-v168.mjs',lambda route:route.fulfill(content_type='text/javascript',body=(root/'app-v175.mjs').read_text()));p.goto(url,wait_until='commit')
p.wait_for_function("boardCount.innerText==='11 / 11'&&boardResults.querySelector('button')!==null")
def snapshot(v):
 return p.evaluate("""v=>{let node=document.getElementById(v),copy=node.cloneNode(true);const live=node.querySelectorAll('input,select');for(let [i,c] of [...copy.querySelectorAll('input,select')].entries()){const src=live[i],val=src.value;if(c.tagName==='SELECT')for(let o of c.options)o.toggleAttribute('selected',o.value===val);else {c.setAttribute('value',val);if(c.type==='checkbox'||c.type==='radio')c.toggleAttribute('checked',src.checked);c.toggleAttribute('disabled',src.disabled)}}return copy.innerHTML}""",v)
views={'board':snapshot('board')};saved=p.evaluate('({...localStorage})')
for v,sel in [('players','#marketResults tbody tr'),('clubs','#clubPanel [data-profile]'),('sources','.coverage135-kpis strong')]:
 p.click('[data-nav='+v+']');p.wait_for_selector(sel);views[v]=snapshot(v)
 if v=='players':expectedCount=int(p.inner_text('#marketCount').split()[0])
 if v=='sources':
  nums=[int(t.replace('.',''))for t in p.locator('.coverage135-kpis strong').all_inner_texts()[:5]];print('KPIs',nums,flush=True);assert nums==[3552,3140,3013,2511,2309]
p.click('[data-nav=board]');p.click('#openFilter');p.wait_for_selector('#filterDialog[open]');views['filterDialog']=snapshot('filterDialog');p.click('#closeFilter');assert not p.locator('#filterDialog').evaluate('d=>d.open')
# Render search index using exact current filters and the same engine ordering,
# before deduplication (aliases kept in the same order), as done V153.
p.unroute('**/app-v168.mjs');p.route('**/app-v168.mjs',lambda route:route.fulfill(content_type='text/javascript',body=(root/'app-v175.mjs').read_text().replace('let res=distinctClubCandidates([...f.ranked,...f.unscored])','let res=([...f.ranked,...f.unscored])').replace('state.marketResults=rs;', 'state.marketResults=rs;window.keys=rs.map(r=>[String(r.id),[r.name,...(r.identityAliases||[])].map(normName)]);').replace('rs.slice(0,state.marketLimit)','rs')))
p.reload(wait_until='commit');p.wait_for_selector('#boardResults button');p.click('[data-nav=players]');p.wait_for_selector('#marketResults tbody tr')
rows=p.evaluate("""()=>{let tr=marketResults.querySelectorAll('tbody tr'),cards=marketResults.querySelector('.market-cards').children;return window.keys.map(([id,names],i)=>[id,names,tr[i].outerHTML,cards[i].outerHTML])}""")
assert len(set(r[0]for r in rows))==expectedCount
payload=base64.b64encode(gzip.compress(json.dumps([views,saved],ensure_ascii=False,separators=(',',':')).encode(),mtime=0)).decode()
search=base64.b64encode(gzip.compress(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode(),mtime=0)).decode()
text=pathlib.Path('entry.js').read_text()
a=re.search(r"const bytes=Uint8Array.from\(atob\('([^']+)'\)",text);b0=re.search(r"request\?\?=new Response\(new Blob\(\[Uint8Array.from\(atob\('([^']+)'\)",text);assert a and b0
text=text.replace(a[1],payload).replace(b0[1],search)
pathlib.Path('entry.js').write_text(text);print('views',list(views),'rows',len(rows),'unique',expectedCount,'errors',errs,flush=True);assert not errs
b.close()
