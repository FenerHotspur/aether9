# yüz noktaları: chromium içinde MediaPipe Face Mesh (Apache 2.0, npm paketi). yer.py a.png b.png ... -> a.npy (478x3, piksel)
import sys,asyncio,http.server,threading,functools,os,json,numpy as np
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
os.makedirs('/tmp/cn/www',exist_ok=True)
if not os.path.exists('/tmp/cn/www/fm'): os.symlink('/tmp/cn/fm/package','/tmp/cn/www/fm')
open('/tmp/cn/www/i.html','w').write('<script src="fm/face_mesh.js"></script><body></body>')
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8931),functools.partial(Q,directory='/tmp/cn/www'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page();g.on('console',lambda m:print('js',m.text[:160]) if 'rror' in m.text else None);g.goto('http://127.0.0.1:8931/i.html')
    g.evaluate("""()=>{window.F=new FaceMesh({locateFile:f=>'/fm/'+f});F.setOptions({staticImageMode:true,maxNumFaces:1,refineLandmarks:true,minDetectionConfidence:.2});F.onResults(r=>{window.S=r.multiFaceLandmarks});}""")
    for f in sys.argv[1:]:
        import shutil;shutil.copy(f,'/tmp/cn/www/x.img')
        r=g.evaluate("""async(u)=>{const i=new Image();i.src=u;await i.decode();window.S=null;await F.send({image:i});return [i.width,i.height,(S&&S[0])?S[0].map(p=>[p.x,p.y,p.z]):null]}""",'x.img?'+os.path.basename(f)+str(os.path.getmtime(f)))
        if r[2]: a=np.array(r[2])*[r[0],r[1],r[0]];np.save(f.rsplit('.',1)[0]+'.npy',a);print(f,len(a),a.min(0).round(),a.max(0).round())
        else: print(f,'YOK')
    b.close()
