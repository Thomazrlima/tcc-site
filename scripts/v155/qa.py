from common import *
for width in [390,1440]:
 c=b.new_context(viewport={'width':width,'height':844},is_mobile=width==390,has_touch=width==390);p=c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.set_default_timeout(20000)
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit')
 p.click('[data-nav=sources]');p.wait_for_selector('.coverage135-kpis');assert [int(t.replace('.',''))for t in p.locator('.coverage135-kpis strong').all_inner_texts()[:5]]==[3552,3140,3013,2501,2301]
 p.click('[data-nav=players]');p.click('#marketFilter')
 for id,v in [('maxAge','50'),('minAge','15'),('budget','3 milhões'),('minutes','0')]:p.fill('#'+id,v)
 p.click('#leagueClear');p.locator('#leagueOptions input[value="COL1"]').check()
 p.click('#applyFilters');p.wait_for_selector('#filterDialog',state='hidden')
 print('year controls',p.locator('#boardYear').evaluate('(e)=>[e.outerHTML.slice(0,1200), e.value]'),flush=True)
 p.select_option('#boardYear','2025',force=True)
 p.wait_for_timeout(1700)
 print(width,p.locator('#marketResults').inner_text()[:1000],flush=True)
 print('rows',p.locator('#marketResults tr').count(),'card',p.locator('#marketResults .market-cards').inner_text()[:1000],flush=True)
 assert 'Recorte ESPN (18 clubes)' in p.locator('#marketResults').inner_text()
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errs,errs
 p.screenshot(path=f'../halftime-history-v155/colombia-{width}.png')
 # actual history button on responsive card / desktop table
 q=p.locator('#marketResults [data-profile]:visible')
 print('profile buttons',q.count(),flush=True)
 if q.count():
  q.first.click();p.wait_for_timeout(500);print('profile',p.locator('#profile').inner_text()[:600],flush=True)
  assert 'Kelvin Flórez' in p.locator('#profile').inner_text()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.screenshot(path=f'../halftime-history-v155/colombia-profile-{width}.png')
 else:raise AssertionError('profile button missing')
 c.close()
b.close()
