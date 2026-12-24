# Görev tableti gövdesi: sahibin Gemini resmi (Kaynak_Varliklar/Menu/Kaynak/tablet_gemini.png) düz karşıdan bakışa çevrilir, camı boşaltılır,
# lambalar söndürülür, tuş ve plaka yazıları Aether9'a uyarlanır. python3 Tools/a9_tablet_uret.py  -> T_A9_Tablet.png, T_A9_Tablet_Lamba.png, T_A9_Tablet_Ay.png
import cv2,numpy as np,cairocffi as c,os
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';M=D+'Kaynak_Varliklar/Menu/'
a=cv2.imread(M+'Kaynak/tablet_gemini.png',-1);k=a.shape[1]/2212
P=np.array([[527,437],[1262,240],[1450,552],[690,757]],np.float32)*k
W=1000;H=int(W/1.63);x0,y0=300,190;TW,TH=1540,2100
H0=cv2.getPerspectiveTransform(P,np.array([[x0,y0],[x0+W,y0],[x0+W,y0+H],[x0,y0+H]],np.float32))
f=a.astype(np.float32);f[...,:3]*=f[...,3:]/255
o=cv2.warpPerspective(f,H0,(TW,TH),flags=cv2.INTER_CUBIC);al=np.clip(o[...,3:]/255,0,1)
g=np.clip(np.where(al>.004,o[...,:3]/np.maximum(al,.004),90),0,255).astype(np.float32)
# --- cam: mürekkepsiz piksellerden düzgün zemin
gx0,gy0,gx1,gy1=x0-2,y0-4,x0+W-2,y0+H+2
r=g[gy0:gy1,gx0:gx1].copy();h,w=r.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32);u,v=X/w*2-1,Y/h*2-1
gray=r.mean(2);yer=cv2.morphologyEx(gray,cv2.MORPH_CLOSE,np.ones((25,25)))
ok=(gray>yer-7)&(gray>105)&(X>45)&(X<w-60)&(Y>45)&(Y<h-25);ok=cv2.erode(ok.astype(np.uint8),np.ones((5,5)))>0
ok&=~(((X-268)/145)**2+((Y-330)/160)**2<1)
B=np.stack([u**i*v**j for i in range(4) for j in range(4-i)],-1);i=np.random.default_rng(1).choice(np.flatnonzero(ok),20000)
z=np.stack([B@np.linalg.lstsq(B.reshape(-1,10)[i],r[...,q].ravel()[i],rcond=None)[0] for q in range(3)],-1)
z+=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(h,w)).astype(np.float32),(0,0),1.2)[...,None]*2.2
ken=np.minimum(np.minimum(X-6,w-1-X-22),np.minimum(Y-26,h-1-Y-4));t=np.clip(ken/16,0,1)[...,None];g[gy0:gy1,gx0:gx1]=r*(1-t)+z*t
# --- yazı yardımcısı
def yaz(p,m,cx,cy,rk,pt,ad='BarlowCondensed-Medium',egim=0,ara=0):
    F=ImageFont.truetype(D+'Content/Slate/Fonts/%s.ttf'%ad,pt*3);L=Image.new('L',(TW,240*1),0);d=ImageDraw.Draw(L)
    ws=[d.textlength(ch,font=F)+ara*3 for ch in m];tx=TW/2-sum(ws)/2
    for ch,q in zip(m,ws): d.text((tx,120),ch,font=F,fill=255,anchor='lm');tx+=q
    A=np.array([[1/3,0,cx-TW/6],[egim/3,1/3,cy-40-egim*TW/6]],np.float32);l=cv2.warpAffine(np.asarray(L),A,(p.shape[1],p.shape[0]),flags=cv2.INTER_AREA).astype(np.float32)[...,None]/255
    p[:]=p*(1-l*.92)+np.array(rk,np.float32)*l*.92
def bul(x,y): return cv2.perspectiveTransform(np.array([[np.array([x,y])*k]],np.float32),H0)[0,0]
def doldur(x0,y0,x1,y1,esik,koyu):          # yazıyı siler
    x0,y0,x1,y1=map(int,(x0,y0,x1,y1));q=np.clip(g[y0:y1,x0:x1],0,255).astype(np.uint8);l=q.mean(2);m=((l<esik) if koyu else (l>esik)).astype(np.uint8);m=cv2.dilate(m,np.ones((5,5)));g[y0:y1,x0:x1]=cv2.inpaint(q,m,5,cv2.INPAINT_TELEA)
# --- lambalar
L=[bul(792,868),bul(880,845),bul(971,821)];kare=[]
gri=None
for n,(lx,ly) in enumerate(L):
    lx,ly=int(lx),int(ly);s=(slice(ly-42,ly+42),slice(lx-52,lx+52));q=np.clip(g[s],0,255).astype(np.uint8)
    m=np.zeros(q.shape[:2],np.uint8);l=q.astype(np.float32).mean(2);ic=np.zeros_like(m);ic[13:-13,13:-13]=1
    yr=cv2.morphologyEx(l,cv2.MORPH_CLOSE,np.ones((21,21)));m=((l<yr-9)&(ic>0)).astype(np.uint8);tem=cv2.inpaint(q,cv2.dilate(m,np.ones((5,5))),6,cv2.INPAINT_TELEA);kare.append((s,tem,lx,ly))
gri=cv2.GaussianBlur(cv2.morphologyEx(kare[0][1],cv2.MORPH_CLOSE,np.ones((33,33),np.uint8)),(0,0),6).astype(np.float32);yan=kare[2][1].astype(np.float32)
MA=np.zeros(gri.shape[:2],np.float32);cv2.rectangle(MA,(4,3),(MA.shape[1]-5,MA.shape[0]-4),1,-1);MA=cv2.GaussianBlur(MA,(0,0),2.)[...,None]
ADL=[('COMP','ACTY'),('MASTER','ALARM'),('NEW','TASK')];S=np.zeros((84,104*3,4),np.uint8)
for n,((s,tem,lx,ly),ad) in enumerate(zip(kare,ADL)):
    q=g[s]*(1-MA)+gri*MA;g[s]=q
    ya=yan.copy()
    if n==0: l_=ya.mean(2,keepdims=True)/255;ya=l_*np.array([196,250,214],np.float32)
    e=np.zeros((84,104,3),np.float32)+ya
    for p,cx,cy in((g,lx,ly),(e,52,42)): yaz(p,ad[0],cx,cy-11,(38,42,44),20,ara=1);yaz(p,ad[1],cx,cy+12,(38,42,44),20,ara=1)
    S[:,n*104:(n+1)*104,:3]=np.clip(e,0,255);S[:,n*104:(n+1)*104,3]=(MA[...,0]*255)
# --- üç siyah tuş: sayfalar
for (sx,sy),m in zip(((821,937),(916,911),(1010,884)),('MISSION','SHIP','LOG')):
    x,y=bul(sx,sy);doldur(x-42,y-20,x+42,y+20,78,False);yaz(g,m,x,y,(214,226,230),25,ara=1)
# --- plaka: gerçek kurum adı yerine kendi plakamız
p0=[bul(*q) for q in((1254,1288),(1530,1219),(1530,1312),(1262,1377))];q=np.array([(p0[0]+np.array([22,14])),(p0[1]+np.array([-22,14])),(p0[2]+np.array([-22,-10])),(p0[3]+np.array([22,-10]))])
m=np.zeros((TH,TW),np.float32);cv2.fillPoly(m,[q.astype(np.int32)],1.);m=cv2.GaussianBlur(m,(0,0),2)[...,None];n_=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(TH,TW)).astype(np.float32),(0,0),2)[...,None]*10
g=g*(1-m)+(np.array([44,42,40],np.float32)+n_)*m;or_=q.mean(0);e=(q[1]-q[0]);e=e[1]/e[0]
for dy,t,pt in((-24,'AETHER PROGRAM',26),(0,'LUNAR MISSION TABLET',21),(23,'PART A9-1107   SERIAL 009',18)): yaz(g,t,or_[0],or_[1]+dy,(190,202,206),pt,egim=e,ara=1)
out=np.dstack([np.clip(g,0,255),np.clip(al*255,0,255)]).astype(np.uint8);cv2.imwrite(M+'T_A9_Tablet.png',out);cv2.imwrite(M+'T_A9_Tablet_Lamba.png',S)
print('cam',(x0+4)/TW,(y0+22)/TH,(x0+W-22)/TW,(y0+H-2)/TH,'lamba',[(lx/TW,ly/TH) for _,_,lx,ly in kare],'tus',[tuple(bul(*s)/np.array([TW,TH])) for s in((821,937),(916,911),(1010,884))])
# --- Ay: aynı resimdeki disk, sıvı kristal grisi
x,y=x0+268-2,y0+330-4;q=o[int(y-138):int(y+138),int(x-124):int(x+124),:3];l=cv2.resize(q,(256,256),interpolation=cv2.INTER_AREA).mean(2);Y,X=np.mgrid[0:256,0:256]
ma=np.clip(121-np.hypot(X-127.5,Y-127.5),0,1);A=np.clip((214-l)/150,0.04,.85)*ma;cv2.imwrite(M+'T_A9_Tablet_Ay.png',np.dstack([np.full((256,256,3),(38,44,42),np.uint8),(A*255).astype(np.uint8)]))
