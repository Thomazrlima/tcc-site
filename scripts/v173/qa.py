from common import *
from pathlib import Path
res=[]
for w in [320,390,1440]:
 c=b.new_context(viewport={'width':w,'height':844},is_mobile=w!=1440,has_touch=w!=1440);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(60000)
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit')
 p.click('[data-nav=sources]:visible');p.wait_for_selector('.coverage135-kpis')
 txt=p.locator('.valuation-audit').inner_text();print(txt,flush=True);assert '2.511 notas esportivas' in txt and '37 posições' in txt and '1.798 notas gerais reproduzidas' not in txt
 assert [int(t.replace('.','')) for t in p.locator('.coverage135-kpis strong').all_inner_texts()[:5]]==[3552,3140,3013,2511,2309]
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.screenshot(path=f'dados-{w}.png')
 p.locator('a[href="./metodologia-v120.html"]:visible').first.click();p.wait_for_selector('#auditoria-v173')
 intro=p.locator('.intro').inner_text();assert 'V173' in intro and '2.511 scores' in intro and '2.309 recortes' in intro
 assert p.locator('tr').filter(has_text='Brasil C').count()==0 and p.locator('tr').filter(has_text='Brasil D').count()==0
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.screenshot(path=f'metodo-{w}.png')
 p.go_back(wait_until='commit');p.wait_for_function("!document.querySelector('main').hidden")
 p.click('[data-nav=players]:visible');p.wait_for_selector('#marketResults table',state='attached');p.fill('#marketBudgetInput','3 milhões');p.wait_for_timeout(1000);p.fill('#playerSearch','Claudio Baeza')
 # 33 years > default max; set criteria through actual modal.
 p.click('#marketFilter');p.fill('#maxAge','40');p.click('#applyFilters');p.wait_for_selector('#filterDialog',state='hidden')
 p.wait_for_function("Array.from(document.querySelectorAll('#marketResults [data-profile]')).some(e=>e.textContent.includes('Claudio Baeza'))")
 sr=p.locator('#marketResults tbody tr').filter(has_text='Claudio Baeza').locator('.sr-only').first.text_content()
 assert 'Sem posição' not in sr and 'Recorte' in sr,(sr,w)
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
 res.append({'width':w,'kpis':True,'method':True,'sourceLabel':sr,'errors':errors});print(w, sr,flush=True)
 c.close()
Path('qa.json').write_text(json.dumps(res,indent=2,ensure_ascii=False));b.close()
