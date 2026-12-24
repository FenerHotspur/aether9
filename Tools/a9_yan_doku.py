# ITV-01'in yan odaları (sahibin oval/halka oda paketi) + konsol ve koltuk (sahibin iç mekân paketi). python3 Tools/a9_yan_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
# --- konsol: ön pano, eğik şerit, temiz tabla, kapaklı gövde
i=oku('indoor_control_console');p=duz(i,[(167.5,145.6),(907.5,86),(943,252.5),(196,354)],1000,300);s=duz(i,[(196,354),(943,252.5),(977.5,315),(235,437)],1000,120)
t=ton(duz(i,[(760,366),(975,326),(1062,356),(845,408)],300,300));d=duz(i,[(238.7,541),(430.6,525.6),(422.5,732),(229,779)],300,340)
s[:,535:752]=s[:,207:424]                                # kolun örttüğü yer: aynı şeritteki üç düğmeli modül
k=np.zeros(p.shape[:2],np.uint8);k[236:300,566:632]=255;p=cv2.inpaint(p,k,5,cv2.INPAINT_TELEA)
kaydet('Konsol',[(p,0,0),(s,0,304),(t,0,430),(d,304,430)])
# --- koltuk: sırt (sol yarı aynalı), baş, oturak, kemer rengi
i=oku('indoor_crew_chair');b=ayna(duz(i,[(495,203),(768,211),(691.5,541),(422,530)],400,480));h=duz(i,[(580,56),(732,64),(734,182),(552,170)],400,200);o=duz(i,[(286,545),(650,598),(484,706),(236,626)],400,400);y=duz(i,[(742,70),(772,110),(800,560),(735,640)],120,400)
kaydet('Koltuk',[(b,0,0),(h,0,484),(o,404,0),(y,810,0)])
# --- yan odaların kabuğu: duvar levhası (mürettebat bölümünün boyası), ızgara zemin, kaburga, saksı toprağı, yaprak, çelik masa, RING HUB levhası
import numpy as np
od=cv2.imread(K+'Doku/T_AL_Oda.png',-1)[...,:3];wa=cv2.resize(od[0:640,0:510],(400,500),interpolation=cv2.INTER_AREA)
rg=np.random.default_rng(9);nz=lambda h,w,s:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype(np.float32),(0,0),s)
def norm(a): return a/max(a.std(),1e-6)
g=np.full((300,300,3),(92,98,100),np.float32)+norm(nz(300,300,14))[...,None]*7
for y in range(10,300,30):
    for x in range(-20,300,60): x0=x+(30 if (y//30)%2 else 0);cv2.rectangle(g,(x0,y),(x0+44,y+13),(26,26,27),-1,cv2.LINE_AA);cv2.line(g,(x0,y+14),(x0+44,y+14),(150,156,160),1,cv2.LINE_AA)
g+=np.where(norm(nz(300,300,1.2))[...,None]>2.1,38,0);g=np.clip(g,0,255).astype(np.uint8)
kb=np.full((500,90,3),(176,186,190),np.float32)+norm(nz(500,90,18))[...,None]*7;kb-=np.where(norm(nz(500,90,1.6))[...,None]>1.9,70,0)
for y in range(18,500,44):
    for x in(12,77): cv2.circle(kb,(x,y),6,(120,126,130),-1,cv2.LINE_AA);cv2.circle(kb,(x-1,y-1),3,(206,212,214),-1,cv2.LINE_AA)
kb[:,:3]*=.6;kb[:,-3:]*=.6;kb=np.clip(kb,0,255).astype(np.uint8)
tp=np.clip(np.full((140,200,3),(28,40,58),np.float32)*(1+.35*norm(nz(140,200,1.4))[...,None]),0,255).astype(np.uint8)
yp=np.zeros((140,300,3),np.float32)
for i,c in enumerate(((44,112,62),(40,128,92),(58,92,48))):          # üç yaprak: BGR; damar ortada açık
    x=np.linspace(-1,1,100)[None,:];y=np.linspace(0,1,140)[:,None];d=np.exp(-(x/.05)**2)+.5*np.exp(-((np.abs(x)*1.2+y*6)%1-.5)**2/.006);yp[:,i*100:(i+1)*100]=np.array(c,np.float32)*(.72+.35*(1-np.abs(x))+.28*d)[...,None]*(1+.05*norm(nz(140,100,3))[...,None])
yp=np.clip(yp,0,255).astype(np.uint8)
ms=np.clip(np.full((140,300,3),(168,170,168),np.float32)+norm(cv2.GaussianBlur(rg.normal(0,1,(140,300)).astype(np.float32),(0,0),12,sigmaY=.6))[...,None]*9,0,255).astype(np.uint8)
lv=np.full((140,400,3),(196,206,210),np.uint8);cv2.rectangle(lv,(3,3),(396,136),(60,60,60),3)
for x in range(-140,420,44): cv2.fillPoly(lv,[np.array([(x,112),(x+22,112),(x+42,132),(x+20,132)])],(30,150,205))
yaz(lv,'RING HUB 01',200,58,62)
kaydet('Yan',[(wa,0,0),(kb,404,0),(g,500,0),(tp,804,0),(ms,500,304),(yp,500,448),(lv,0,504)])
