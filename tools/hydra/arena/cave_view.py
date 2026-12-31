"""Pictures of the hydra's cave, taken from its page (needs playwright).  python3 tools/hydra/arena/cave_view.py : writes images/cenote.jpg"""
import sys,http.server,threading,functools,time
from playwright.sync_api import sync_playwright
from PIL import Image
import os; H=os.path.dirname(os.path.abspath(__file__)); d=os.path.join(H,'../game'); JS=sys.argv[1:] or ["()=>cave.view('above')","()=>cave.view('shaft')","()=>cave.view('floor')","()=>cave.view('whole')"]
class Hn(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hn,directory=d)); threading.Thread(target=s.serve_forever,daemon=True).start(); u=f'http://127.0.0.1:{s.server_port}/cave.html'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); c=b.new_context(viewport=dict(width=390,height=760),device_scale_factor=1.5,has_touch=True,is_mobile=True); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print(m.type,m.text[:300]) if m.type in('error','warning') and 'GPU' not in m.text and 'GL Driver' not in m.text else 0); t=time.time(); g.goto(u); g.wait_for_function('window.ready',timeout=120000); print('ready',round(time.time()-t,1)); ims=[]
    for n,js in enumerate(JS):
        g.evaluate(js); g.add_style_tag(content='#say,#stick,#jump{visibility:hidden}'); g.wait_for_timeout(1800); g.locator('canvas').screenshot(path=f'/tmp/cv{n}.png'); ims.append(Image.open(f'/tmp/cv{n}.png').convert('RGB'))
    w,h=ims[0].size; k=min(4,len(ims)); r=-(-len(ims)//k); o=Image.new('RGB',(w*k,h*r)); [o.paste(im,(i%k*w,i//k*h)) for i,im in enumerate(ims)]; o.resize((o.width*2//3,o.height*2//3)).save(os.path.join(H,'../../../images/cenote.jpg'),quality=86); b.close()
