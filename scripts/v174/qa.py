from common import *
from pathlib import Path
res=[]
for w in [320,390,1440]:
 ctx=b.new_context(viewport={'width':w,'height':900},is_mobile=w<700,has_touch=w<700);p=ctx.new_page();p.set_default_timeout(50000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit');p.wait_for_function("boardCount.innerText==='11 / 11'")
 p.click('#openFilter');p.fill('#maxAge','40');p.fill('#minutes','300');p.fill('#budget','30 milhões');p.click('#applyFilters');p.wait_for_selector('#filterDialog',state='hidden')
 p.click('[data-nav=players]:visible');p.wait_for_selector('#marketResults table',state='attached')
 def profile(name,id):
  p.fill('#playerSearch',name);p.wait_for_function(f"Array.from(document.querySelectorAll('#marketResults [data-profile]')).some(e=>e.dataset.profile==={json.dumps(id)})");p.locator(f'#marketResults [data-profile="{id}"]:visible').first.click();p.wait_for_selector('#profileContent .player-hero');p.wait_for_function('(name)=>document.querySelector("#profileContent .player-hero h1")?.textContent.toLowerCase().includes(name.toLowerCase())',arg=name)
 def players():
  p.click('[data-nav=players]:visible');p.wait_for_selector('#playerSearch')
 def indicators():
  p.wait_for_selector('.pct-preview');return p.locator('.pct-preview').inner_text()
 profile('Khellven','653348');s=indicators();assert 'P94' in s and 'P29' in s and 'P65' in s
 assert p.locator('.pct-preview > .pct-grid .pct-chip.high').count()==1 and p.locator('.pct-preview > .pct-grid .pct-chip.low').count()==1 and p.locator('.pct-preview > .pct-grid .pct-chip.mid').count()==2
 p.locator('.pct-help summary').click();assert p.locator('.pct-help').evaluate('d=>d.open');p.locator('.pct-help summary').click()
 p.evaluate("document.querySelector('.club-fit-profile').scrollIntoView({block:'start'});window.scrollBy(0,-80)");p.screenshot(path=f'khellven-{w}.png')
 p.locator('.pct-more summary').click();assert p.locator('.pct-preview .pct-item').count()==9
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 players();profile('Módica','1184570');s=indicators();assert 'P96' in s and 'P84' in s and 'P1' in s and 'P4' in s
 assert '1.219 min' in s and 'Clausura' in s
 p.evaluate("document.querySelector('.club-fit-profile').scrollIntoView({block:'start'});window.scrollBy(0,-80)");p.screenshot(path=f'modica-{w}.png')
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 players();profile('Neymar','68290');first=indicators();roles=p.locator('[data-fm-profile-role]').all_text_contents();assert len(roles)>=2
 p.locator('[data-fm-profile-role="CF"]').click();after=indicators();assert first!=after
 p.locator('.pct-more summary').click();assert p.locator('.pct-more').evaluate('d=>d.open')
 players();profile('Matheus Albino','cbf:310382');s=indicators();assert 'Gols evitados' in s or 'Passes' in s or 'Saídas' in s
 assert '694 min' in s
 p.evaluate("document.querySelector('.club-fit-profile').scrollIntoView({block:'start'});window.scrollBy(0,-80)");p.screenshot(path=f'albino-{w}.png')
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
 # No new note is fabricated for a player without a validated candidate.
 players();profile('Patrick de Paula','737821');assert 'Remo' in p.locator('#profileContent .player-hero').inner_text();assert 'Série A' in indicators()
 p.click('#profileSeasonPick');print('season options',p.locator('.profile-season-option').all_inner_texts(),flush=True);p.locator('.profile-season-option').filter(has_text='2026').filter(has_text='Sport').click()
 p.wait_for_function("document.querySelector('#profileContent .player-hero').textContent.includes('Sport')&&document.querySelector('#profileContent .player-hero').textContent.includes('Série B')")
 assert p.locator('.pct-preview').count()==0
 p.click('#profileSeasonPick');print('season options',p.locator('.profile-season-option').all_inner_texts(),flush=True);p.locator('.profile-season-option').filter(has_text='2022').first.click()
 p.wait_for_function("document.querySelector('#profileContent .hero-value').textContent.includes('2022')")
 assert p.locator('.pct-preview').count()==0
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
 res.append({'width':w,'khellven':True,'modica':True,'roleSwitch':True,'goalkeeper':True,'missing':True,'errors':errors});print(res[-1],flush=True);ctx.close()
Path('qa.json').write_text(json.dumps(res,indent=2));b.close()
