from common import *
for w in [320,390,1440]:
 c=b.new_context(viewport={'width':w,'height':844},is_mobile=w!=1440,has_touch=w!=1440);p=c.new_page();e=[];p.on('pageerror',lambda x:e.append(str(x)));p.set_default_timeout(30000)
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit');p.wait_for_function("performance.getEntriesByName('shell:interactive').length>0")
 t=p.evaluate('performance.now()');p.click('#openFilter');p.wait_for_selector('#filterDialog[open]');elapsed=p.evaluate('performance.now()')-t
 assert p.evaluate("performance.getEntriesByName('filter:shell-open').length===1&&performance.getEntriesByName('live:ready').length===0")
 assert p.locator('#leagueOptions input:checked').count()==10 and p.locator('#boardBudgetPresets button').count()==6
 p.screenshot(path=f'../halftime-filter-v169/filter-shell-{w}.png');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.fill('#budget','banana');p.click('#applyFilters');assert 'Informe um teto válido' in p.locator('#filterError').inner_text()
 p.click('[data-budget="500000"]');assert p.input_value('#budget')=='500 mil'
 p.click('#leagueClear');p.click('#applyFilters');assert 'Selecione pelo menos' in p.locator('#filterError').inner_text()
 p.click('#leagueSelectAll');assert p.locator('#leagueOptions input:checked').count()==10
 p.fill('#minAge','35');p.fill('#maxAge','20');p.click('#applyFilters');assert 'idade mínima' in p.locator('#filterError').inner_text()
 p.click('#closeFilter');assert not p.locator('#filterDialog').evaluate('d=>d.open');assert not p.evaluate("performance.getEntriesByName('live:ready').length")
 p.click('#openFilter');p.wait_for_selector('#filterDialog[open]');assert p.input_value('#budget')=='300 mil'and p.input_value('#minAge')=='18'
 p.click('[data-budget="500000"]');p.fill('#minutes','900');p.fill('#minAge','19');p.fill('#maxAge','31')
 p.click('#leagueClear');p.check('#leagueOptions input[value="BRA1"]');p.check('#leagueOptions input[value="BRA2"]');assert '2 de 10' in p.locator('#leagueSelectedCount').inner_text()
 p.locator('#advancedFilters summary').click();p.check('#customWeights');p.fill('#w0','70');assert p.locator('#w0v').inner_text()=='70%';p.click('#resetWeights');assert not p.is_checked('#customWeights')and p.input_value('#w0')=='55'
 p.click('#applyFilters');p.wait_for_function("performance.getEntriesByName('filter:live-applied').length===1")
 p.wait_for_function("!!localStorage.getItem('scoutsul-v9-settings')")
 f=json.loads(p.evaluate("localStorage.getItem('scoutsul-v9-settings')"))['filters'];print(w,'openMs',elapsed,'filters',f,'errors',e,flush=True)
 assert f['budget']==500000 and f['minutes']=='900'and f['minAge']=='19'and f['maxAge']=='31'and set(f['leagues'])=={'BRA1','BRA2'}and f['customWeights']is False
 assert not p.locator('#filterDialog').evaluate('d=>d.open')
 p.reload(wait_until='commit');p.wait_for_function("performance.getEntriesByName('live:ready').length>0");assert p.input_value('#minutes')=='900'and p.input_value('#boardBudget')=='500 mil'
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not e;c.close()
# Players view and wire fallback.
c=b.new_context(viewport={'width':390,'height':844});p=c.new_page();p.set_default_timeout(30000);p.route('**/engine-data-v154.json.gz',lambda r:r.abort());p.goto(f'http://127.0.0.1:{server.server_port}/new/?view=players',wait_until='commit');p.wait_for_function("performance.getEntriesByName('shell:interactive').length>0");p.click('#marketFilter');p.wait_for_selector('#filterDialog[open]');p.fill('#minutes','600');p.click('#applyFilters');p.wait_for_function("performance.getEntriesByName('filter:live-applied').length===1");assert p.evaluate("performance.getEntriesByName('engine:wire-fallback').length===1");f=json.loads(p.evaluate("localStorage.getItem('scoutsul-v9-settings')"))['filters'];assert f['minutes']=='600';print('players fallback pass',flush=True);c.close();b.close()
