from common import *
from pathlib import Path
res=[]
for w in [390]:
 ctx=b.new_context(viewport={'width':w,'height':900},is_mobile=w<700,has_touch=w<700);p=ctx.new_page();p.set_default_timeout(35000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.route('**/engine-data-v154.json.gz',lambda r:r.fulfill(status=503,body='test fallback'));p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit');p.wait_for_function("boardCount.innerText==='11 / 11'")
 p.click('#openFilter');p.fill('#maxAge','40');p.fill('#minutes','300');p.fill('#budget','30 milhões');p.click('#applyFilters');p.wait_for_selector('#filterDialog',state='hidden')
 p.click('[data-nav=players]:visible');p.wait_for_selector('#marketResults table',state='attached')
 def profile(name,id):
  p.fill('#playerSearch',name);p.wait_for_function(f"Array.from(document.querySelectorAll('#marketResults [data-profile]')).some(e=>e.dataset.profile==={json.dumps(id)})");p.locator(f'#marketResults [data-profile="{id}"]:visible').first.click();p.wait_for_selector('#profileContent .player-hero');p.wait_for_function('(name)=>document.querySelector("#profileContent .player-hero h1")?.textContent.toLowerCase().includes(name.toLowerCase())',arg=name)
 def players():
  p.click('[data-nav=players]:visible');p.wait_for_selector('#playerSearch')
 def pane():
  return p.locator('.profile-tech [data-tech-content]:visible').evaluate("""e=>({scope:e.dataset.techScopeKey,meta:e.querySelector('.tech-source-meta').textContent,metrics:Object.fromEntries([...e.querySelectorAll('[data-tech-key]')].map(r=>[r.dataset.techKey,r.querySelector('b').textContent]))})""")
 def check(name,shots=True):
  p.wait_for_selector('.profile-tech')
  box=p.locator('.profile-tech')
  box.locator('[data-tech-mode=summary]').click();a=pane()
  if shots:
   box.scroll_into_view_if_needed();p.wait_for_timeout(300);box.screenshot(path=f'{name}-{w}-summary.png')
  box.locator('[data-tech-mode=advanced]').click();c=pane()
  if shots:
   p.wait_for_timeout(300);box.screenshot(path=f'{name}-{w}-advanced.png')
  assert a['scope']==c['scope'] and a['meta']==c['meta'],(a,c)
  assert not set(a['metrics'])&set(c['metrics']), (a,c)
  assert 0<len(a['metrics'])<=6
  # full metrics are retained and scope selector persists between overview and stats
  allmetrics=box.evaluate("""el=>{const k=el.querySelector('[data-tech-content]:not([hidden])').dataset.techScope;return [...el.querySelectorAll('[data-tech-scope="'+k+'"] [data-tech-key]')].map(x=>x.dataset.techKey)}""")
  assert len(allmetrics)==len(set(allmetrics))==len(a['metrics'])+len(c['metrics'])
  p.locator('[data-profile-tab=stats]').click();assert pane()==c
  p.locator('[data-tech-mode=summary]').click();assert pane()==a
  p.locator('.tech-info').click();assert p.locator('.tech-source-info').is_visible()
  options=p.locator('[data-tech-scope-choice]').count()
  if options>1:
   p.locator('[data-tech-scope-choice]').nth(1).click();x=pane();assert x['scope']!=a['scope']
   p.locator('[data-tech-mode=advanced]').click();y=pane();assert y['scope']==x['scope'] and x['meta']==y['meta']
   assert not set(x['metrics'])&set(y['metrics'])
   p.locator('[data-profile-tab=overview]').click();assert pane()==y
   p.locator('.tech-info').click();p.locator('[data-tech-scope-choice]').first.click()
   p.locator('[data-tech-mode=summary]').click();assert pane()==a
  else:p.locator('.tech-info').click()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
  print(name,w,a['scope'],len(a['metrics']),len(c['metrics']),options,flush=True)
  return {'name':name,'width':w,'scope':a['scope'],'summary':len(a['metrics']),'advanced':len(c['metrics']),'sourceOptions':options,'parity':True,'errors':errors}
 profile('Khellven','653348');res.append(check('khellven-fallback',False))
 if False:
  players();profile('Módica','1184570');res.append(check('modica'))
  players();profile('Matheus Albino','cbf:310382');res.append(check('albino'))
  players();profile('Gabriel Pires','167291');p.click('#profileSeasonPick');p.locator('.profile-season-option').filter(has_text='2026').filter(has_text='Juventude').first.click();p.wait_for_function("document.querySelector('#profileContent .player-hero').textContent.includes('Juventude')");res.append(check('gabriel'))
  # historical selection with a real profile; preserve scoped data, even if no technical coverage
  players();profile('Khellven','653348');p.click('#profileSeasonPick')
  opt=p.locator('.profile-season-option').filter(has_text='2025')
  if opt.count():
   opt.first.click()
   p.wait_for_function("document.querySelector('#profileContent .hero-value').textContent.includes('2025')")
   p.wait_for_timeout(1800)
   if p.locator('.profile-tech').count():res.append(check('khellven-2025',False))
 ctx.close()
Path('qa-fallback.json').write_text(json.dumps(res,indent=2));b.close()
