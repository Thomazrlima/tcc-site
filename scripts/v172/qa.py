from common import *
from pathlib import Path
res=[]
for w in [320,390,1440]:
 c=b.new_context(viewport={'width':w,'height':844},is_mobile=w!=1440,has_touch=w!=1440);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_default_timeout(60000)
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit')
 p.wait_for_function("boardResults.querySelector('[data-profile]')");p.click("#openFilter");p.fill("#maxAge","40");p.click("#applyFilters");p.wait_for_selector("#filterDialog",state="hidden")
 p.locator('[data-nav=players]:visible').first.click();p.wait_for_selector('#marketResults table',state='attached')
 p.fill("#marketBudgetInput","3 milhões");p.wait_for_timeout(1000)
 def role(r):
  p.click('#marketRolePick');p.click('[data-picker-value="'+r+'"]')
 def search(name):
  p.fill('#playerSearch',name)
 def find(id):
  p.wait_for_function(f"Array.from(document.querySelectorAll('#marketResults [data-profile]')).some(e=>e.dataset.profile==={json.dumps(id)})")
  return p.locator('#marketResults .market-cards article').filter(has=p.locator('[data-profile="'+id+'"]')).first
 role('Central Midfield');search('Guilherme Lobo')
 a=find('1151724');assert 'Guilherme Lobo' in a.inner_text()
 if w<761:a.scroll_into_view_if_needed()
 p.screenshot(path=f'role-lobo-{w}.png')
 p.locator('#marketResults [data-profile="1151724"]:visible').first.click()
 p.wait_for_selector('#profileContent .player-hero')
 txt=p.locator('#profileContent').inner_text();print(w,'lobo',txt[:500],flush=True)
 assert 'Guilherme Lobo' in txt and 'FotMob · cadastro principal' in txt
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.screenshot(path=f'profile-lobo-{w}.png')
 p.locator('[data-nav=players]:visible').first.click()
 role('Goalkeeper');search('Matheus Albino')
 a=find('cbf:310382')
 t=a.locator('.candidate-metrics').inner_text();scope=a.locator('.current-recorte').text_content()
 print(w,'albino',t,scope,flush=True)
 assert '2,2' in t and '58,6%' in t and '694' in t and '8' in t and scope=='FotMob · 2026'
 if w<761:a.scroll_into_view_if_needed()
 p.screenshot(path=f'role-keeper-{w}.png')
 p.locator('#marketResults [data-profile="cbf:310382"]:visible').first.click()
 p.wait_for_selector('#profileContent .player-hero')
 txt=p.locator('#profileContent').inner_text();print(w,'albino profile',txt[:500],flush=True)
 assert 'Matheus Albino' in txt and '8/8 aparições na escalação' in txt
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
 p.screenshot(path=f'profile-keeper-{w}.png')
 res.append({'width':w,'gk':t,'gkScope':scope,'errors':errors})
 c.close()
Path('qa.json').write_text(json.dumps(res,ensure_ascii=False,indent=2));b.close()
