import pathlib,json,functools,http.server,threading,statistics
from playwright.sync_api import sync_playwright
root=pathlib.Path.cwd()
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)));threading.Thread(target=server.serve_forever,daemon=True).start()
rows=[]
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path=str(root/'serie-b-v135/runtime/chromium'),args=['--disable-gpu'])
 for stage in ['ht168identity','ht169filter']:
  for rep in range(3):
   c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);p=c.new_page();err=[];p.on('pageerror',lambda e:err.append(str(e)));p.set_default_timeout(70000)
   d=c.new_cdp_session(p);d.send('Network.enable');d.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':500000,'uploadThroughput':100000});d.send('Emulation.setCPUThrottlingRate',{'rate':4})
   p.goto(f'http://127.0.0.1:{server.server_port}/{stage}/new/',wait_until='commit');p.wait_for_function("!document.querySelector('main').hidden&&boardCount.innerText==='11 / 11'&&!!boardResults.querySelector('[data-profile]')")
   initial=p.evaluate('performance.now()');p.wait_for_timeout(2500);t=p.evaluate('performance.now()');p.click('#openFilter');p.wait_for_selector('#filterDialog[open]');opened=p.evaluate('performance.now()')
   p.click('[data-budget="500000"]');p.fill('#minutes','900');p.wait_for_timeout(3000)
   t2=p.evaluate('performance.now()');p.click('#applyFilters');p.wait_for_function("performance.getEntriesByName('live:ready').length>0 && JSON.parse(localStorage.getItem('scoutsul-v9-settings')||'{}').filters?.minutes==='900' && JSON.parse(localStorage.getItem('scoutsul-v9-settings')||'{}').filters?.budget===500000 && !document.querySelector('#filterDialog').open")
   end=p.evaluate('performance.now()');assert not err,err
   row={'stage':stage,'repeat':rep,'initialMs':initial,'openMs':opened-t,'applyMs':end-t2,'totalActionMs':opened-t+end-t2,'errors':err}
   rows.append(row);print(json.dumps(row),flush=True);json.dump(rows,open('halftime-filter-v169/bench.json','w'),indent=2);c.close()
 b.close()
