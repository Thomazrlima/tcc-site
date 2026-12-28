from common import *
from pathlib import Path
out=Path('../halftime-keeper-v171')
res=[]
for w in [320,390,1440]:
 c=b.new_context(viewport={'width':w,'height':844},is_mobile=w!=1440,has_touch=w!=1440);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(60000)
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit')
 p.wait_for_function("boardResults.querySelector('[data-profile]')")
 p.click('#openFilter');p.fill('#budget','3 milhões');p.click('#applyFilters');p.wait_for_function("performance.getEntriesByName('live:ready').length")
 before=p.locator('#boardResults article').first.locator('.candidate-metrics').inner_text();assert 'GOLS' in before and 'ASSIST.' in before
 p.click('#slots button[title*="Goleiro"]')
 p.wait_for_selector('#boardResults article .candidate-metrics')
 metrics=p.locator('#boardResults article .candidate-metrics').first.inner_text();print(w,'first gk',metrics,flush=True)
 assert 'DEFESAS' in metrics and '% DEFESAS' in metrics and 'GOLS' not in metrics
 assert '3,7' in metrics and '75,51%' in metrics
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not p.locator('#keeperModes').is_visible();p.locator('#boardResults article').first.scroll_into_view_if_needed();p.screenshot(path=str(out/f'gk-board-{w}.png'))
 p.locator('[data-nav=players]:visible').first.click();p.wait_for_selector('#marketResults table',state='attached')
 p.click('#marketRolePick');p.click('[data-picker-value="Goalkeeper"]')
 p.wait_for_function("document.querySelector('#marketResults thead')?.textContent.includes('Def./90')")
 row=p.locator('#marketResults tbody tr').first.inner_text();print(w,'market',row[:400],flush=True)
 assert p.locator('#marketResults th').all_text_contents()[6:8]==['Def./90','% defesas']
 assert p.locator('#marketResults table.keeper-market-table').count()==1
 if w==1440:
  assert p.locator('#marketResults th:nth-child(7),#marketResults th:nth-child(8),#marketResults tbody tr:first-child td:nth-child(8)').evaluate_all('els=>els.every(el=>el.scrollWidth<=el.clientWidth+1)')
 assert p.locator('#marketResults .market-cards article .candidate-metrics').first.inner_text().count('DEFESAS')==2
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not p.locator('#marketKeeperMode').is_visible();p.screenshot(path=str(out/f'gk-market-{w}.png'))
 p.fill('#playerSearch','Mauro Silveira')
 p.wait_for_function("Array.from(document.querySelectorAll('#marketResults [data-profile]')).some(e=>e.dataset.profile==='465682')")
 fm=p.locator('#marketResults .market-cards article').filter(has=p.locator('[data-profile="465682"]')).first
 fmt=fm.locator('.candidate-metrics').inner_text();scope=fm.locator('.current-recorte').text_content()
 assert '3,1' in fmt and '72,9%' in fmt and '1.259' in fmt and '14' in fmt and scope=='FotMob · 2026 - Clausura',(fmt,scope)
 if w<761:fm.scroll_into_view_if_needed()
 p.screenshot(path=str(out/f'gk-fm-{w}.png'))
 p.fill('#playerSearch','')
 p.click('#marketRolePick');p.click('[data-picker-value="Centre-Forward"]')
 p.wait_for_function("document.querySelector('#marketResults thead')?.textContent.includes('Gols')")
 assert p.locator('#marketResults th').all_text_contents()[6:8]==['Gols','Ass.']
 assert not errors
 res.append({'width':w,'outfieldCard':before,'gkCard':metrics,'gkMarket':row,'fmCard':fmt,'fmScope':scope,'errors':errors})
 (out/'qa.json').write_text(json.dumps(res,ensure_ascii=False,indent=2));c.close()
b.close()
