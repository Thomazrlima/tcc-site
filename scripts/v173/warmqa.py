from common import *
for width in [320,390,1440]:
 c=b.new_context(viewport={'width':width,'height':844});p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(20000)
 url=f'http://127.0.0.1:{server.server_port}/new/'
 p.goto(url,wait_until='commit');p.wait_for_function("!document.querySelector('main').hidden&&boardCount.innerText==='11 / 11'");p.click('[data-nav=sources]');p.wait_for_selector('.coverage135-kpis');assert [int(t.replace('.','')) for t in p.locator('.coverage135-kpis strong').all_inner_texts()[:5]]==[3552,3140,3013,2511,2309];assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.click('[data-nav=board]');p.click('#openFilter');p.wait_for_selector('#filterDialog[open]');p.fill('#minutes','900');p.click('#applyFilters');p.wait_for_selector('#filterDialog',state='hidden');assert p.input_value('#minutes')=='900';p.wait_for_timeout(500)
 assert json.loads(p.evaluate("localStorage.getItem('scoutsul-v9-settings')"))['filters']['minutes']=='900'
 p.reload(wait_until='commit');p.wait_for_function("performance.getEntriesByName('live:ready').length>0");assert p.input_value('#minutes')=='900';assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 print(width,p.evaluate("performance.getEntriesByType('mark').filter(e=>/hit|live:ready|return:/.test(e.name)).map(e=>[e.name,Math.round(e.startTime)])"),errors,flush=True);assert not errors;c.close()
# simulated wire failure in own local build must recover with original exact monolith
p=b.new_page();p.route('**/engine-data-v154.json.gz',lambda r:r.abort());p.goto(url,wait_until='commit');p.click('[data-nav=sources]');p.wait_for_selector('.coverage135-kpis');assert [int(t.replace('.','')) for t in p.locator('.coverage135-kpis strong').all_inner_texts()[:5]]==[3552,3140,3013,2511,2309];p.click('[data-nav=board]');p.click('#openFilter');p.wait_for_selector('#filterDialog[open]');p.click('#applyFilters');p.wait_for_function("performance.getEntriesByName('live:ready').length>0");assert p.evaluate("performance.getEntriesByName('engine:wire-fallback').length===1");print('fallback pass',flush=True)
b.close()
