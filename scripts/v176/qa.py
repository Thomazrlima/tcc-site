from common import *
from pathlib import Path
out=[]
for w in [320,390,1440]:
 ctx=b.new_context(viewport={'width':w,'height':900},is_mobile=w<700,has_touch=w<700);p=ctx.new_page();p.set_default_timeout(50000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(f'http://127.0.0.1:{server.server_port}/new/',wait_until='commit');p.wait_for_function("boardCount.innerText==='11 / 11'")
 p.click('#openFilter');p.fill('#maxAge','40');p.fill('#minutes','300');p.fill('#budget','10 milhões');p.click('#applyFilters');p.wait_for_selector('#filterDialog',state='hidden')
 p.click('[data-nav=players]:visible');p.wait_for_selector('#marketResults table',state='attached')
 def profile(n,id,role):
  p.click('#marketRolePick');p.click(f'[data-picker-value="{role}"]');p.fill('#playerSearch',n)
  p.wait_for_function(f"Array.from(document.querySelectorAll('#marketResults [data-profile]')).some(e=>e.dataset.profile==={json.dumps(id)})")
  p.locator(f'#marketResults [data-profile="{id}"]:visible').first.click();p.wait_for_selector('#profileContent .player-hero');p.wait_for_function('(name)=>document.querySelector("#profileContent .player-hero h1")?.textContent.toLowerCase().includes(name.toLowerCase())',arg=n)
 profile('Railan','752558','Right-Back')

 help=p.locator('.pct-help>summary');help.scroll_into_view_if_needed()
 p.wait_for_timeout(300)
 def bounds():
  return help.evaluate("""e=>{const r=e.getBoundingClientRect(),range=document.createRange();range.selectNodeContents(e);const q=range.getBoundingClientRect(),s=getComputedStyle(e);return {width:r.width,height:r.height,dx:(q.left+q.right-r.left-r.right)/2,dy:(q.top+q.bottom-r.top-r.bottom)/2,display:s.display,justify:s.justifyContent,align:s.alignItems}}""")
 d=bounds();assert d['width']==24 and d['height']==24 and abs(d['dx'])<=1 and abs(d['dy'])<=2,d
 help.click();assert p.locator('.pct-help').evaluate('e=>e.open');assert p.locator('.pct-help p').is_visible()
 help.click();assert not p.locator('.pct-help').evaluate('e=>e.open')
 p.locator('.pct-preview').screenshot(path=f'help-{w}.png');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
 out.append({'width':w,'box':d,'tooltip':True,'noOverflow':True,'errors':errors});print(out[-1],flush=True);ctx.close()
Path('qa.json').write_text(json.dumps(out,indent=2));b.close()
