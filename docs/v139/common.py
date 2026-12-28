from playwright.sync_api import sync_playwright
import threading,sys,time,json,pathlib,functools,http.server
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory='.'))
threading.Thread(target=server.serve_forever,daemon=True).start()
pw=sync_playwright().start()
b=pw.chromium.launch(executable_path=str(pathlib.Path('../serie-b-v135/runtime/chromium').resolve()),args=['--disable-gpu']+(['--blink-settings=imagesEnabled=false'] if sys.argv[0]=='build.py' else []))
def page(path='new'):
 p=b.new_page()
 p.on('pageerror',lambda e:print('ERROR',e))
 p.set_default_timeout(10000)
 p.goto(f'http://127.0.0.1:{server.server_port}/{path}/',wait_until='commit')
 return p
