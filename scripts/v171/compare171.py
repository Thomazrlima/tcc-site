from common import *
from pathlib import Path
out=Path('../halftime-keeper-v171')
results=[]
for w in [320,390,1440]:
 c=b.new_context(viewport={'width':w,'height':844},is_mobile=w!=1440,has_touch=w!=1440);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(30000)
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit')
 p.wait_for_function("boardResults.querySelector('[data-profile]')")
 p.click('#openFilter');p.fill('#budget','3 milhões');p.click('#applyFilters');p.wait_for_function("performance.getEntriesByName('live:ready').length")
 p.locator('[data-nav=players]:visible').first.click();p.wait_for_selector('#marketResults table',state='attached')
 p.click('#marketRolePick');p.click('[data-picker-value="Goalkeeper"]')
 p.fill('#playerSearch','Gabriel Delfim');p.wait_for_function("marketResults.querySelector('[data-profile]')?.textContent.includes('Gabriel Delfim')")
 p.locator('#marketResults [data-compare]:visible').first.click()
 p.fill('#playerSearch','Mauro Silveira');p.wait_for_function("marketResults.querySelector('[data-profile]')?.textContent.includes('Mauro Silveira')")
 p.locator('#marketResults [data-compare]:visible').first.click()
 p.fill('#playerSearch','Federico Abadía');p.wait_for_function("marketResults.querySelector('[data-profile]')?.textContent.includes('Federico Abadía')")
 f=p.locator('#marketResults .market-cards article').first
 assert f.locator('.candidate-metrics b').all_text_contents()==['19','1.710','4,6','—']
 p.locator('#marketResults [data-compare]:visible').first.click()
 p.locator('[data-nav=compare]:visible').first.click();p.wait_for_selector('#comparison table')
 content=p.locator('#comparison').inner_text();print(w, content[:900],flush=True)
 def row(label):
  return p.locator('#comparison tbody tr').filter(has=p.locator('td:first-child',has_text=label)).first.locator('td').all_text_contents()
 assert row('Defesas /90 (recorte técnico)')[1:]==['3,7','3,1','4,6']
 assert row('Taxa de defesas (recorte técnico)')[1:]==['75,51%','72,9%','—']
 assert row('Jogos do recorte técnico')[1:]==['10','14','19']
 assert row('Minutos do recorte técnico')[1:]==['900','1.259','1.710']
 assert row('Defesas registradas ESPN (total)')[1:]==['37','—','—']
 assert 'Defesas: ESPN · 2026' in content and 'Defesas: FotMob · 2026 - Clausura' in content
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
 p.screenshot(path=str(out/f'gk-compare-{w}.png'))
 results.append({'width':w,'text':content,'errors':errors});(out/'compare-qa.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));c.close()
b.close()
