from common import *
import re,gzip,base64
p=page();p.click('[data-nav=sources]');p.wait_for_selector('.coverage135-kpis')
assert [int(t.replace('.',''))for t in p.locator('.coverage135-kpis strong').all_inner_texts()[:5]]==[3552,3140,3013,2501,2301]
node=p.locator('#sources').evaluate('(e)=>e.innerHTML')
assert 'coverage135-kpis' in node
text=pathlib.Path('entry.js').read_text();m=re.search(r"const bytes=Uint8Array.from\(atob\('([^']+)'\)",text);assert m
views,saved=json.loads(gzip.decompress(base64.b64decode(m[1])));assert sorted(views)==['board','clubs','players']
views['sources']=node
old=m[1];new=base64.b64encode(gzip.compress(json.dumps([views,saved],ensure_ascii=False,separators=(',',':')).encode(),mtime=0)).decode()
text=text.replace(old,new).replace('v155-history-','v156-sources-')
pathlib.Path('entry.js').write_text(text)
print('snapshot bytes',len(old),len(new),'added',len(new)-len(old),'sources',len(node),flush=True)
b.close()
