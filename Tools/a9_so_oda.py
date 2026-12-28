# SİREN ODASI'NIN İÇİ (yeni harita, fırlatma üssünün kapısı): sahibin dört resminden (Kaynak_Varliklar/Florida/Siren/sahip, 28 Aralık 2026 06:09) -> Florida/SirenOda/{T_SO_Esya,T_SO_Kabart}.png, parca.json, /tmp/t/so.blend, so_isik.json
#   python3 Tools/a9_so_oda.py;  python3 Tools/a9_oda_pisir.py so bak cikti.jpg gun "x,y,z,yaw,egim,mm|..." ;  python3 Tools/a9_oda_pisir.py so pisir 48
# Eksen: metre, +Z yukarı, kapı ön yüzde (-Y), x = 1,15. Oda 3,8 x 3,2 x 2,55 m. Doku alfası pürüzdür: .18 altı ışıklı, .225-.268 metal (a9_fl_kur.py ic_mal2).
import bpy,bmesh,math,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R0='/home/claude/aether9/';K=R0+'Kaynak_Varliklar/Florida/SirenOda/';KS=R0+'Kaynak_Varliklar/Florida/Siren/sahip/'
HX,HY,ZT=1.9,1.6,2.55;N=4096;A=np.zeros((N,N,4),'uint8');A[...,3]=150;KB=np.full((N,N,3),128,'uint8');Y={};rg=np.random.default_rng(1969)
RM={k:cv2.imread(KS+k+'.jpg').astype('f') for k in('02_dolap','03_oda','04_esyalar')}
FB='/root/.fonts/barlow-condensed-latin-600-normal.ttf';FC='/root/.fonts/Caveat.ttf';fo=lambda b,f=FB:ImageFont.truetype(f,b)
def gr(h,w,s):
    a=cv2.GaussianBlur(rg.normal(0,1,(h//max(1,int(s/3))+2,w//max(1,int(s/3))+2)).astype('f'),(0,0),min(s,3.)) if s>3 else cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s);a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC);return (a-a.mean())/a.std()
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
duz=lambda c,h,w:np.float32(c[::-1])[None,None]*np.ones((h,w,1),'f')
def koy(ad,x,y,t,p,h_mm=None,boy=1.,pz=None):      # doku karesi; t BGR, p pürüz (0-255), boy: karenin eni kaç metre
    h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=np.clip(p,0,255);Y[ad]=(x,y,w,h)
    if h_mm is not None:
        mm=boy*1000/w;gx=np.gradient(h_mm,axis=1)/mm;gy=np.gradient(h_mm,axis=0)/mm;n=1/np.sqrt(1+gx*gx+gy*gy);KB[y:y+h,x:x+w,0]=np.clip(128-127*gx*n,0,255);KB[y:y+h,x:x+w,1]=np.clip(128-127*gy*n,0,255)
    if pz is not None: KB[y:y+h,x:x+w,2]=np.clip(128*pz,20,255)
def al(r,P,w,h): return cv2.warpPerspective(RM[r],cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA if w<(P[1][0]-P[0][0]) else cv2.INTER_CUBIC)
kes=lambda r,x0,y0,x1,y1,w,h:cv2.resize(RM[r][y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_AREA if w<x1-x0 else cv2.INTER_CUBIC)
def ayr(t,s1=.7,s2=7.): g=cv2.cvtColor(np.clip(t,0,255).astype('uint8'),cv2.COLOR_BGR2GRAY).astype('f')/255;return cv2.GaussianBlur(g,(0,0),s1)-cv2.GaussianBlur(g,(0,0),s2)
def isiksiz(t,s): o=cv2.GaussianBlur(t.mean(2),(0,0),s);return t*(o.mean()/np.maximum(o,6))[...,None]
def ciz(w,h,zem,fn):
    m=Image.new('RGB',(w,h),tuple(int(v) for v in zem));fn(ImageDraw.Draw(m));return np.asarray(m)[:,:,::-1].astype('f')
# ---- duvar: 40 x 20 cm briket, altı yeşil üstü krem yağlıboya; renk ve kabarma resimden (03). 1,6 m en, 2,6 m boy
for k,x0 in((0,2),(1,1026)):
    w,h=1020,1658;px=w/1.6;yy,xx=np.mgrid[0:h,0:w].astype('f');zz=2.6-yy/px;kat=np.floor(yy/px/.2);ka=((xx/px+.2*(kat%2))%.4);ke=np.minimum(np.minimum(ka,.4-ka),np.minimum((yy/px)%.2,.2-(yy/px)%.2))*1000      # mm, derze uzaklık
    ton=np.zeros((h,w),'f')
    for j in range(14):
        for i in range(5): ton[(kat==j)&(np.floor((xx/px+.2*(j%2))/.4)==i)]=rg.normal()
    c=np.where((zz>1.2)[...,None],duz((206,197,172),h,w),duz((128,152,128),h,w));pur=gr(h,w,2.2)*.6+gr(h,w,5)*.5;kir=np.clip(gr(h,w,70)*.5+.5,0,1)*sm(.7,0.,zz)
    hh=.55*pur+3.2*sm(1.,9.,ke)+.6*ton
    dk=(gr(h,w,34)+.35*gr(h,w,8)+.9*sm(.75,.2,zz)*sm(.0,.12,zz)>2.62+.55*(zz>1.2)+3.*sm(30.,0.,np.minimum(xx,w-xx)));kn=cv2.dilate(dk.astype('uint8'),np.ones((5,5)))>0      # kalkmış boya: altında eski krem ve sıva
    c=c*(1+.022*ton+.030*pur*.5+.018*gr(h,w,120))[...,None];c[kn&~dk]*=.80;c[dk]=(duz((196,184,158),h,w)*(1+.06*gr(h,w,4))[...,None])[dk];hh=hh-1.1*cv2.GaussianBlur(dk.astype('f'),(0,0),1.2)
    c*=(1-.30*sm(5.,0.,ke)*(.6+.4*sm(1.3,0,zz)))[...,None];c*=(1-.16*kir)[...,None];c[(np.abs(zz-1.2)<.004)]*=.86
    koy('duvar%d'%k,x0,2,c,168+14*pur*.3+30*dk,hh*.45,1.6,1+.08*gr(h,w,40)+.3*dk)
# zemin: 30 cm'lik damarlı karo, sandalyenin tekerlekleri altında aşınmış (03). 1,2 m
w=1020;z_=isiksiz(al('03_oda',[(420,1190),(760,1160),(1010,1240),(560,1290)],w//2,w//2),60);ort=z_.mean((0,1));t=np.zeros((w,w,3),'f');hh=np.zeros((w,w),'f');s=w//4
for j in range(4):
    for i in range(4):
        dv=np.clip(gr(s,s,2.2)*(gr(s,s,16)>.3)+.8*(cv2.GaussianBlur(rg.normal(0,1,(s,s)).astype('f'),(0,0),sigmaX=14,sigmaY=1.3)*7),-2,2);b=np.float32((118,142,152))[None,None]*(1+.016*rg.normal()+.045*dv)[...,None]
        if (i+j)%2: b=np.transpose(b,(1,0,2))      # damar yönü karodan karoya döner
        b[:3]*=.62;b[:,:3]*=.62;t[j*s:j*s+s,i*s:i*s+s]=b;u=np.minimum(np.minimum(*np.mgrid[0:s,0:s]),s-1-np.maximum(*np.mgrid[0:s,0:s])).astype('f');hh[j*s:j*s+s,i*s:i*s+s]=-.7*(1-sm(1,5,u))+(np.mgrid[0:s,0:s][0]-s/2)*rg.normal()*.004
koy('zemin',2050,2,t,96,hh,1.2,1+.22*gr(w,w,60));t=duz((206,200,184),w,w)*(1+.02*gr(w,w,50)+.03*gr(w,w,1.6))[...,None];dl=np.zeros((w,w),'f')
for j in range(4):
    for i in range(4):
        x0,y0=i*255,j*255;t[y0:y0+4,x0:x0+255]*=.72;t[y0:y0+255,x0:x0+4]*=.72
        for _ in range(170): cv2.circle(dl,(x0+int(rg.integers(10,246)),y0+int(rg.integers(10,246))),int(rg.integers(1,3)),1.,-1,cv2.LINE_AA)
t*=(1-.45*dl)[...,None];lk=np.hypot(*(np.mgrid[0:w,0:w].astype('f')-np.float32((700,330))[:,None,None]))+40*gr(w,w,30);t*=(1-.13*np.exp(-((lk-150)/14)**2)-.05*(lk<150))[...,None];koy('tavan',3074,2,t,222,-1.5*dl,1.2)
# çekiçlenmiş boya (dolap, telsiz, masa): resmin kendisi (02, kapağın boş yeri)
t=isiksiz(kes('02_dolap',1215,560,1540,885,640,640),40);t=np.vstack([np.hstack([t[:320,:320],t[:320,:320][:,::-1]]),np.hstack([t[:320,:320][::-1],t[:320,:320][::-1,::-1]])]);koy('cekic',2050,1026,t[:636,:636],104,ayr(t[:636,:636],.8,6)*9.,.55)
t=isiksiz(kes('03_oda',1060,885,1130,925,636,363),50);w=636;t=duz((122,124,118),w,w)*(1+.05*gr(w,w,40)+.02*gr(w,w,1.2))[...,None];cz=np.zeros((w,w),'f')
for _ in range(150): a=rg.uniform(0,6.28);l=rg.uniform(10,120);x,y=rg.uniform(0,w,2);cv2.line(cz,(int(x),int(y)),(int(x+l*math.cos(a)),int(y+l*math.sin(a))),float(rg.uniform(.2,1)),1,cv2.LINE_AA)
halka=np.zeros((w,w),'f');[cv2.ellipse(halka,(int(x),int(y)),(34,34),0,int(q),int(q)+290,1.,3,cv2.LINE_AA) for x,y,q in((470,180,20),(494,214,200),(150,430,90))];koy('ust',2690,1026,t*(1+.18*cz-.16*halka)[...,None],84,-.03*cz,1.,1+.3*gr(w,w,50)+.5*cz)
# menzil haritası: siren ortada, ses çemberleri (343 m/s; her çember 5 saniye). Yerler kurgudur, uzaklıklar oyunun haritasındandır
def harita(d):
    d.rectangle([14,14,747,621],outline=(96,90,74),width=3);cx,cy=372,330;d.polygon([(560,14),(610,140),(596,300),(660,470),(640,621),(747,621),(747,14)],fill=(172,194,196))
    for i in range(0,760,54): d.line([i,14,i,621],fill=(206,200,178),width=1);d.line([14,i,747,i],fill=(206,200,178),width=1)
    d.line([(120,14),(170,180),(150,360),(230,621)],fill=(150,132,96),width=6);d.line([(150,300),(372,330),(470,240)],fill=(150,132,96),width=4)
    for i in range(1,5): r=70*i;d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(176,44,34),width=3);d.text((cx+r*.72+6,cy-r*.72-4),'%d s'%(5*i),font=fo(24),fill=(150,36,28),anchor='lm')
    d.ellipse([cx-7,cy-7,cx+7,cy+7],fill=(176,44,34));d.text((cx,cy+24),'SIREN 1',font=fo(26),fill=(40,40,44),anchor='mm')
    for x,y,s_ in((470,226,'PAD'),(118,250,'TOWN'),(150,480,'DINER'),(200,110,'HOME')): d.rectangle([x-5,y-5,x+5,y+5],fill=(40,40,44));d.text((x+10,y),s_,font=fo(24),fill=(40,40,44),anchor='lm')
    d.rectangle([14,560,540,621],fill=(238,230,206),outline=(96,90,74),width=2);d.text((276,580),'HOW LONG UNTIL THEY HEAR IT',font=fo(28),fill=(40,40,44),anchor='mm');d.text((276,606),'sound walks 343 meters each second. wind argues',font=fo(20),fill=(70,66,60),anchor='mm');d.text((640,560),'they fish here',font=fo(32,FC),fill=(40,60,130),anchor='mm');d.text((640,588),'ring 2 twice',font=fo(30,FC),fill=(40,60,130),anchor='mm')
koy('harita',3330,1026,ciz(762,636,(226,218,192),harita)*(1+.03*gr(636,762,60))[...,None],190)
# ---- dolap: kapak ve iç pano resmin kendisi (02). Hareket eden parçalar panodan silinir, yerlerine gerçekleri konur
t=kes('02_dolap',1047,268,1597,1186,600,1002)
def ortu(t,x0,y0,x1,y1,kx,ky):      # küçük bir yeri aynı resmin boş boyasıyla kapat
    h_,w_=y1-y0,x1-x0;b=t[ky:ky+h_,kx:kx+w_].copy();m=np.zeros((h_,w_),'f');cv2.rectangle(m,(6,6),(w_-7,h_-7),1.,-1);m=cv2.GaussianBlur(m,(0,0),3)[...,None];ust=t[y0:y1,x0:x1];b*=(ust[:4].mean((0,1))+ust[-4:].mean((0,1)))/2/b.mean((0,1));t[y0:y1,x0:x1]=ust*(1-m)+b*m
ortu(t,30,440,150,690,300,440)      # kol: gerçeği takılır
im_=Image.fromarray(np.clip(t[:,:,::-1],0,255).astype('uint8'));d=ImageDraw.Draw(im_);d.text((299,192),'WARNING SIREN No. 1',font=fo(20),fill=(52,54,52),anchor='mm');d.text((299,214),'TESTED MONDAYS AT NOON',font=fo(15),fill=(52,54,52),anchor='mm');d.text((299,282),'KEY ON THE HOOK',font=fo(13),fill=(60,62,60),anchor='mm');t=np.asarray(im_)[:,:,::-1].astype('f');koy('dolap_kapak',2,1666,t,112,ayr(t,.8,6)*6.,.40)
t=kes('02_dolap',165,318,635,1138,600,1046);mk_=np.zeros((1046,600),'uint8');ilk_=t.copy();OL=600/470.;P9=lambda x,y:(int((x-165)*OL),int((y-318)*OL))
for (x0,y0,x1,y1),(kx,ky) in(((214,362,372,556),(376,404)),((448,380,606,538),(376,404)),((440,580,614,750),(376,404)),((450,958,608,1112),(376,404)),((440,800,614,954),(376,404)),((196,586,428,906),(376,404))):
    a,b=P9(x0,y0);c,e=P9(x1,y1);c,e=min(c,600),min(e,1046);x9,y9=P9(424,480);bs=BS0 if 'BS0' in globals() else t[y9:y9+60,x9-14:x9+14].mean((0,1));BS0=bs;t[b:e,a:c]=bs*(1+.030*gr(e-b,c-a,3.)+.035*gr(e-b,c-a,7.))[...,None]      # çekiçli boya, resmin renginde
    mk_[max(0,b-6):e+6,max(0,a-6):min(600,c+6)]=255
# silinen yerler: ışığı çevresinden tamamlanır, dokusu kapağın temiz boyasındandır (dikdörtgen izi kalmaz)
kc_=cv2.resize(ilk_,(75,131),interpolation=cv2.INTER_AREA).clip(0,255).astype('uint8');lk_=cv2.inpaint(kc_,cv2.resize(mk_,(75,131),interpolation=cv2.INTER_LINEAR)//1,9,cv2.INPAINT_TELEA);lk_=cv2.GaussianBlur(cv2.resize(lk_,(600,1046),interpolation=cv2.INTER_CUBIC).astype('f'),(0,0),9)
dt_=isiksiz(kes('02_dolap',1215,560,1540,885,415,415),30);dt_=dt_/dt_.mean((0,1));dt_=np.tile(np.vstack([np.hstack([dt_,dt_[:,::-1]]),np.hstack([dt_[::-1],dt_[::-1,::-1]])]),(2,1,1))[:1046,:600];w_=cv2.GaussianBlur((mk_>0).astype('f'),(0,0),4)[...,None];t=ilk_*(1-w_)+lk_*dt_*w_
koy('dolap_ic',606,1666,t[:1016],108,ayr(t[:1016],.8,6)*5.,.36)
pt=[(1524,964),(1727,996),(1727,1312),(1505,1254)];t=isiksiz(al('03_oda',[(1528,985),(1723,1015),(1723,1300),(1508,1245)],440,600),200);koy('cekmece',1210,1666,t,108,ayr(t,.8,6)*3.,.42)
t=al('04_esyalar',[(893,874),(1204,944),(1052,1340),(720,1216)],480,640);t=isiksiz(t,300)
def tahta(ust,L,el=()):
    im_=Image.fromarray(np.clip(t[:,:,::-1],0,255).astype('uint8'));d=ImageDraw.Draw(im_);d.text((262,210),ust,font=fo(40),fill=(44,44,48),anchor='mm');d.line([90,236,436,236],fill=(150,44,34),width=3);[d.text((92,268+34*i),s,font=fo(26),fill=(54,54,58),anchor='lm') for i,s in enumerate(L)];[d.text((x,y),s,font=fo(b,FC),fill=(36,56,128),anchor='lm') for x,y,b,s in el];return np.asarray(im_)[:,:,::-1].astype('f')
koy('tahta0',1656,1666,tahta('MONDAY TEST',('1  Lift the cover.','2  Selector on TEST.','3  Press. 38 seconds.','4  Watch the red lamp.','5  Write it down.'),((92,470,33,'6  Wave to the fishermen'),)),150,None);koy('tahta1',2140,1666,tahta('IF IT IS REAL',('Selector on FULL.','Press. Do not stop at 38.','Lift the red telephone.','Then walk. Do not run.'),((92,440,36,'and take the plant'),)),150,None);koy('tahta2',2624,1666,tahta('WEATHER',('Mon  NE 8   clear','Tue  E 11   haze','Wed  E 14   showers','Thu  SE 9   clear','Fri  S 6   clear'),((92,460,36,'Fri: good day to fly'),)),150,None)
# mantar pano: resmin mantarı, kâğıtlar bizim
mt_=isiksiz(kes('03_oda',1535,535,1568,612,130,300),30);mt_=np.tile(np.vstack([np.hstack([mt_,mt_[:,::-1]])]*2),(1,3,1))[:440,:620]
def pano(d): pass
im_=Image.fromarray(np.clip(mt_[:,:,::-1],0,255).astype('uint8'));d=ImageDraw.Draw(im_)
for x,y,w_,h_,c,L in((24,24,170,210,(238,232,214),((20,'SHIFT'),(17,'Mon  R. Hale'),(17,'Tue  R. Hale'),(17,'Wed  R. Hale'),(17,'Thu  R. Hale'),(17,'Fri  R. Hale'),(17,'Sat  the cat'))),(214,18,184,130,(246,232,160),((22,'LOST'),(17,'one glove, left'),(17,'found: one glove, right'))),(420,30,176,200,(226,234,238),((20,'COMPLAINTS'),(16,'too loud: 41'),(16,'too short: 1'),(16,'(Mrs. Ortega, she likes it)'))),(214,170,184,240,(240,236,222),((22,'SPARE FUSES'),(17,'top drawer'),(17,'bottom drawer'),(17,'in the coffee tin'),(17,'ask Ruth'))),(24,256,170,160,(236,226,206),((20,'PIE'),(17,'Thursday, Diner'),(17,'bring the plant'))),(420,252,176,160,(238,232,214),((20,'BIRTHDAYS'),(17,'Ruth  Mar 9'),(17,'Siren  Mar 9')))):
    d.rectangle([x+4,y+5,x+w_+4,y+h_+5],fill=(84,60,36));d.rectangle([x,y,x+w_,y+h_],fill=c);yy_=y+26
    for b,s in L: d.text((x+w_/2,yy_),s,font=fo(b if b>18 else 21,FB if b>18 else FC),fill=(150,40,34) if b>18 else (40,52,104),anchor='mm');yy_+=b+12
    d.ellipse([x+w_/2-5,y+2,x+w_/2+5,y+12],fill=(190,44,34))
koy('mantar',3108,1666,np.asarray(im_)[:,:,::-1].astype('f'),205)
t=al('03_oda',[(1156,1093),(1284,1042),(1442,1088),(1308,1140)],340,340);koy('minder',3732,1666,isiksiz(t,120)*1.05,225,ayr(t,1.,9.)*8.,.42)
t=kes('03_oda',836,486,990,984,300,676);koy('palto',3732,2010,np.clip(isiksiz(t,200)*1.1,8,120),120)
# saat, kadranlar, levhalar
def saat(d):
    d.ellipse([0,0,399,399],fill=(232,226,204))
    for i in range(60):
        a=math.pi*i/30;r0,r1,w_=(150,184,10) if i%5==0 else (172,184,3);d.line([(200+r0*math.sin(a),200-r0*math.cos(a)),(200+r1*math.sin(a),200-r1*math.cos(a))],fill=(30,30,32),width=w_)
koy('saat',1210,2270,ciz(400,400,(232,226,204),saat),120)
def olcek(d,ust,alt,sayi,yay,kirmizi=None):
    d.ellipse([0,0,255,255],fill=(226,218,188));a0,a1=yay
    for i in range(41):
        a=math.radians(a0+(a1-a0)*i/40);r=92 if i%10 else 78;d.line([(128+r*math.sin(a),128-r*math.cos(a)),(128+104*math.sin(a),128-104*math.cos(a))],fill=(30,30,32),width=2 if i%10 else 4)
    for i,s in enumerate(sayi): a=math.radians(a0+(a1-a0)*i/(len(sayi)-1));d.text((128+62*math.sin(a),128-62*math.cos(a)),s,font=fo(24),fill=(30,30,32),anchor='mm')
    if kirmizi: d.arc([18,18,237,237],a0-90+(a1-a0)*kirmizi,a1-90,fill=(180,40,30),width=6)
    d.text((128,158),ust,font=fo(24),fill=(30,30,32),anchor='mm');d.text((128,206 if a1<100 else 214),alt,font=fo(17),fill=(90,84,70),anchor='mm')
koy('k_devir',1620,2320,ciz(256,256,(226,218,188),lambda d:olcek(d,'RPM','x 100',('0','8','16','24','32'),(-135,135),.955)),118);koy('k_akim',1884,2320,ciz(256,256,(226,218,188),lambda d:olcek(d,'AMPERES','',('0','20','40','60','80'),(-60,60),.72)),118)
def levha(ad,x,y,w_,h_,L,zem=(176,178,174),kk=(40,42,42),p=66): koy(ad,x,y,ciz(w_,h_,zem,lambda d:([d.text((w_/2,yy_),s,font=fo(b),fill=kk,anchor='mm') for yy_,b,s in L],[d.ellipse([a-4,h_/2-4,a+4,h_/2+4],fill=(110,104,90)) for a in(12,w_-12)]))*(1+.03*gr(h_,w_,20))[...,None],p)
levha('l_dugme',1620,2584,240,52,((27,30,'SIREN'),));levha('l_sec',1868,2584,240,52,((27,30,'RUN TIME'),));levha('l_guc',2116,2584,240,52,((27,30,'MAIN POWER'),));levha('l_lamba',2364,2584,300,52,((27,26,'LINE   MOTOR   RUNNING'),));levha('l_cam',2672,2584,300,52,((27,27,'IN CASE OF THE REAL ONE'),),(150,34,28),(240,230,210),110);levha('l_el',2980,2584,300,52,((27,27,'POWER OUT: TURN BY HAND'),),(226,200,70),(30,30,30),120)
koy('k_sec',2148,2320,ciz(256,256,(30,30,31),lambda d:(d.rectangle([4,4,251,251],outline=(150,150,146),width=5),[d.text((128+100*math.sin(a),134-100*math.cos(a)),s,font=fo(34),fill=(226,224,214),anchor='mm') for a,s in((-.85,'15'),(0,'TEST'),(.85,'FULL'))])),110)
def takvim(d):
    d.rectangle([0,0,319,70],fill=(150,40,34));d.text((160,36),'MONDAYS',font=fo(46),fill=(240,232,214),anchor='mm')
    for i in range(5):
        for j in range(7): x,y=14+42*j,88+44*i;d.rectangle([x,y,x+38,y+40],outline=(150,144,128));n=i*7+j-1;0<n<32 and d.text((x+19,y+20),str(n),font=fo(24),fill=(150,40,34) if j==1 else (60,60,64),anchor='mm')
        i<3 and (d.line([14+42+6,92+44*i,14+42+32,122+44*i],fill=(36,56,128),width=4),d.line([14+42+32,92+44*i,14+42+6,122+44*i],fill=(36,56,128),width=4))
koy('takvim',2412,2320,ciz(320,320,(238,232,214),takvim)[:256],190)
def gunluk(d):
    d.line([256,0,256,320],fill=(170,160,136),width=4)
    for s_ in(0,262):
        for i in range(12): d.line([12+s_,30+24*i,240+s_,30+24*i],fill=(170,184,196),width=1)
    for i,s in enumerate(('Mon 12:00  38 s. good','wind NE, gulls annoyed','Mon 12:00  38 s. good','boy on dock covered ears','Mon 12:00  38 s. good','same boy, waved','Mon 12:00  37 s.','(sneezed)')): d.text((16,20+30*i),s,font=fo(24,FC),fill=(36,56,128),anchor='lm')
    for i,s in enumerate(('Mon 12:00  38 s. good','nobody looked up.','that is the job.','','Launch tomorrow.','Leave the light on.')): d.text((276,20+30*i),s,font=fo(24,FC),fill=(36,56,128),anchor='lm')
koy('gunluk',2740,2320,ciz(512,256,(238,230,208),gunluk),200)
# ---- küçük yüzeyler
def k_(ad,i,c,p,as_=0.,h=None,yon=False):
    w_=252;x,y=2+256*(i%16),2690+256*(i//16);n=gr(w_,w_,30)*.03+gr(w_,w_,1.4)*.015
    if yon: f=cv2.GaussianBlur(rg.normal(0,1,(w_,w_)).astype('f'),(0,0),sigmaX=26,sigmaY=.8);n=n*.5+.05*f/f.std()
    t=duz(c,w_,w_)*(1+n)[...,None];pz=np.ones((w_,w_),'f')+.12*gr(w_,w_,30)
    if as_: m=gr(w_,w_,14)+.5*gr(w_,w_,3)>2.-as_;t[m]=np.float32((62,78,104))*.8;pz[m]=1.6
    koy(ad,x,y,t,p,h,.3,pz)
for i,(ad,c,p,as_,yn) in enumerate((('celik',(176,178,176),62,0,1),('krom',(214,214,212),59,0,0),('pirinc',(176,138,72),64,0,1),('bakir',(178,104,66),64,0,1),('gri',(116,128,118),112,.25,0),('masa',(112,116,108),108,.45,0),('koyu',(40,41,40),140,0,0),('siyah',(20,20,21),84,0,0),('lastik',(30,30,31),190,0,0),('supurge',(26,26,27),110,0,0),('kirmizi',(156,24,26),58+20,0,0),('dugme',(206,34,26),76,0,0),('porselen',(228,226,216),74,0,0),('kahverengi',(48,28,16),70,0,0),('saksi',(168,88,54),205,0,0),('toprak',(54,40,28),230,0,0),
    ('kapi',(134,150,136),110,.35,0),('cerceve',(196,192,176),104,.3,0),('kasa',(96,112,102),116,.5,0),('ahsap',(136,92,54),130,0,1),('kagit',(236,230,212),205,0,0),('defter',(40,44,46),150,0,0),('isik',(255,232,190),20,0,0),('floresan',(250,246,230),20,0,0),('kehribar',(206,112,22),72,0,0),('lens',(150,20,18),72,0,0),('kablo',(158,132,92),215,0,1),('slate',(48,50,56),120,0,0),('minder_yan',(208,192,164),225,0,0),('vinil',(104,112,96),110,0,0),('zincir',(120,100,64),64,0,0),('jaluzi',(206,200,180),96,0,0),
    ('yap0',(70,128,46),120,0,0),('yap1',(104,158,60),120,0,0),('yap2',(150,176,84),120,0,0),('dal',(98,120,54),150,0,0),('kalem0',(184,46,36),110,0,0),('kalem1',(226,180,60),110,0,0),('kalem2',(46,90,140),110,0,0),('zarf',(216,198,158),205,0,0),('camkoyu',(26,30,30),50,0,0),('gozluk',(74,40,24),70,0,0),('bez',(150,70,54),225,0,0),('beyaz',(226,222,210),104,0,0),('elsiren',(112,114,106),100,0,0),('fener',(198,200,200),59,0,1),('mercek',(236,232,214),30+30,0,0),('telsiz',(128,132,128),108,.2,0))): k_(ad,i,c,p,as_,None,yn)
t=duz((128,132,128),252,252)
for j in range(21):
    for i in range(21): cv2.circle(t,(6+12*i,6+12*j),4,(16,16,16),-1,cv2.LINE_AA)
koy('hoparlor',2+256*0,2690+256*3,t,110)
cv2.imwrite(K+'T_SO_Esya.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]);cv2.imwrite(K+'T_SO_Kabart.png',KB[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,4])
# ================ biçimler
V,F,U,PR,CAM=[],[],[],[],[]
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/N,(y+k+min(max(b,0),1)*(h-2*k))/N)
def q(P,uv): n=len(V);V.extend(tuple(map(float,p)) for p in P);F.append(tuple(range(n,n+len(P))));U.append(list(uv))
T4=((0,1),(1,1),(1,0),(0,0))
def don(a,e=2):
    c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]] if e==0 else [[c,0,s],[0,1,0],[-s,0,c]] if e==1 else [[c,-s,0],[s,c,0],[0,0,1]])
def yer(fn,X,Y_,Z,a=0.,M=None):      # fn'nin çizdiğini taşı ve döndür
    n=len(V);fn();M=don(a) if M is None else M
    for i in range(n,len(V)): V[i]=tuple(M@np.array(V[i])+np.array((X,Y_,Z)))
def ku(c,s,ad,D=None,pah=.004,yuz=None,olc=.4):      # pahlı kutu; yuz: {'-y':'doku'} o yüze tam resim
    c=np.array(c,float);s=np.array(s,float)/2;D=np.eye(3) if D is None else D;p=min(pah,.45*float(s.min()));p=0. if s.min()<.0025 else p
    r=rg.uniform(0,.5,2)
    for ax in range(3):
        a,b=[i for i in range(3) if i!=ax]
        for sg in(-1,1):
            L=[]
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)): w=np.zeros(3);w[ax]=sg*s[ax];w[a]=u*(s[a]-p);w[b]=v*(s[b]-p);L.append(w)
            if (sg>0)==(ax==1): L=L[::-1]
            ek=(yuz or {}).get(('-' if sg<0 else '+')+'xyz'[ax])
            if ek:      # dışarıdan bakınca sağ yön
                sag=np.array({(0,-1):(0,-1,0),(0,1):(0,1,0),(1,-1):(1,0,0),(1,1):(-1,0,0),(2,1):(1,0,0),(2,-1):(1,0,0)}[(ax,sg)],float);yk=np.array((0,0,1.) if ax<2 else (0,1.,0));uv=[bol(ek,.5+float(w@sag)/(2*float(s@np.abs(sag))),.5-float(w@yk)/(2*float(s@np.abs(yk)))) for w in L]
            else: uv=[bol(ad,min(1,r[0]*max(0,1-2*s[a]/olc)+(w[a]+s[a])/max(olc,2*s[a])),min(1,r[1]*max(0,1-2*s[b]/olc)+(w[b]+s[b])/max(olc,2*s[b]))) for w in L]
            q([c+D@w for w in L],uv)
    if p:
        for ax in range(3):      # kenar pahları
            a,b=[i for i in range(3) if i!=ax]
            for sa in(-1,1):
                for sb in(-1,1):
                    P=[]
                    for t,(ka,kb) in((-1,(0,1)),(1,(0,1)),(1,(1,0)),(-1,(1,0))): w=np.zeros(3);w[ax]=t*(s[ax]-p);w[a]=sa*(s[a]-p*ka);w[b]=sb*(s[b]-p*kb);P.append(c+D@w)
                    q(P,[bol(ad,.3,.3),bol(ad,.6,.3),bol(ad,.6,.33),bol(ad,.3,.33)])
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1): q([c+D@(np.array((sx,sy,sz))*(s-np.array(e))) for e in((0,p,p),(p,0,p),(p,p,0))],[bol(ad,.4,.4),bol(ad,.42,.4),bol(ad,.4,.42)])
def cer(n): n=np.array(n,float);n/=np.linalg.norm(n);a=np.cross(n,(0,0,1.) if abs(n[2])<.9 else (1.,0,0));a/=np.linalg.norm(a);return n,a,np.cross(n,a)
def tor(o,n,L,ad,m=20,yuz=None):      # torna: L=[(yükseklik, yarıçap[, doku])]; yuz: son düz kapağa resim
    n,a,b=cer(n);o=np.array(o,float);H=[o+n*l[0] for l in L]
    for i in range(len(L)-1):
        t=L[i+1][2] if len(L[i+1])>2 else ad;r0,r1=L[i][1],L[i+1][1]
        for j in range(m):
            f0,f1=2*math.pi*j/m,2*math.pi*(j+1)/m;d0,d1=a*math.cos(f0)+b*math.sin(f0),a*math.cos(f1)+b*math.sin(f1);k=.12*(j%6)
            if r1<1e-4: q([H[i]+d0*r0,H[i]+d1*r0,H[i+1]],[bol(t,.5+.4*math.cos(f0),.5+.4*math.sin(f0)),bol(t,.5+.4*math.cos(f1),.5+.4*math.sin(f1)),bol(t,.5,.5)])
            elif r0<1e-4: q([H[i],H[i+1]+d1*r1,H[i+1]+d0*r1],[bol(t,.5,.5),bol(t,.5+.4*math.cos(f1),.5+.4*math.sin(f1)),bol(t,.5+.4*math.cos(f0),.5+.4*math.sin(f0))])
            else: q([H[i]+d0*r0,H[i]+d1*r0,H[i+1]+d1*r1,H[i+1]+d0*r1],[bol(t,k,.2+.5*i/len(L)),bol(t,k+.12,.2+.5*i/len(L)),bol(t,k+.12,.2+.5*(i+1)/len(L)),bol(t,k,.2+.5*(i+1)/len(L))])
def boru(P,r,ad,m=8,kap=True):
    P=[np.array(p,float) for p in P];ta=[(P[min(i+1,len(P)-1)]-P[max(i-1,0)]) for i in range(len(P))];ta=[t/np.linalg.norm(t) for t in ta];_,a,_b=cer(ta[0]);H=[]
    for p,t in zip(P,ta): a=a-t*(a@t);a/=np.linalg.norm(a);b=np.cross(t,a);H.append([p+r*(a*math.cos(2*math.pi*j/m)+b*math.sin(2*math.pi*j/m)) for j in range(m)])
    for i in range(len(H)-1):
        for j in range(m): j1=(j+1)%m;u0,u1=j/m,(j+1)/m;v0,v1=(i%4)/4,(i%4+1)/4;q([H[i][j],H[i][j1],H[i+1][j1],H[i+1][j]],[bol(ad,u0,v0),bol(ad,u1,v0),bol(ad,u1,v1),bol(ad,u0,v1)])
    if kap: q(H[0][::-1],[bol(ad,.5+.1*math.cos(6.28*j/m),.5+.1*math.sin(6.28*j/m)) for j in range(m)][::-1]);q(H[-1],[bol(ad,.5+.1*math.cos(6.28*j/m),.5+.1*math.sin(6.28*j/m)) for j in range(m)])
def disk(o,n,r,ad,m=32,yuk=(0,0,1)):      # yuvarlak resim; n izleyene bakar, yuk resmin yukarısı
    n=np.array(n,float);n/=np.linalg.norm(n);y_=np.array(yuk,float);y_-=n*(y_@n);y_/=np.linalg.norm(y_);x_=np.cross(y_,n);o=np.array(o,float);A_=[2*math.pi*j/m for j in range(m)];q([o+r*(x_*math.cos(a)+y_*math.sin(a)) for a in A_],[bol(ad,.5+.5*math.cos(a),.5-.5*math.sin(a)) for a in A_])
def res(ad,o,sag,yuk,w,h):      # düz resim: o merkez
    o,s_,y_=np.array(o,float),np.array(sag,float),np.array(yuk,float);q([o-s_*w/2-y_*h/2,o+s_*w/2-y_*h/2,o+s_*w/2+y_*h/2,o-s_*w/2+y_*h/2],[bol(ad,*t) for t in T4])
def par(ad,tur,m,e,mik,fn,**k): f0=len(F);fn();PR.append(dict(ad=ad,tur=tur,yuz=[f0,len(F)],m=[float(x) for x in m],e=[float(x) for x in e],mik=mik,**k))
def cam(P): CAM.append([tuple(map(float,p)) for p in P])
def yay(p0,p1,p2,n=8): p0,p1,p2=map(np.array,(p0,p1,p2));return [tuple((1-t)**2*p0+2*t*(1-t)*p1+t*t*p2) for t in np.linspace(0,1,n)]
# ---- kabuk
def duvar(o,u,L,D_=(),kay=0.):      # içeriden bakınca u sağa; D_: (a,b,z0,z1) boşluklar
    o=np.array((*o,0.));u=np.array((*u,0.));XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(1.6-kay,L,1.6)});ZK=sorted({0.,ZT,*[v for d in D_ for v in d[2:]]})
    for a,b in zip(XK,XK[1:]):
        for z0,z1 in zip(ZK,ZK[1:]):
            if any(d[0]<(a+b)/2<d[1] and d[2]<(z0+z1)/2<d[3] for d in D_): continue
            k=int(((a+b)/2+kay)/1.6);t='duvar%d'%(k%2);f=lambda x,z:bol(t,(x+kay-k*1.6)/1.6,(2.6-z)/2.6);q([o+u*x+np.array((0,0,z)) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))],[f(x,z) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))])
def dose(ad,z,ters,b=1.2):
    for i in range(int(math.ceil(2*HX/b))):
        for j in range(int(math.ceil(2*HY/b))):
            x0,y0=-HX+i*b,-HY+j*b;x1,y1=min(HX,x0+b),min(HY,y0+b);P=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];uv=[bol(ad,(p[0]-x0)/b,1-(p[1]-y0)/b) for p in P];q(P[::-1] if ters else P,uv[::-1] if ters else uv)
KX0,KX1,KZ=.70,1.60,2.08;PY0,PY1,PZ0,PZ1=-.45,.55,.95,2.10      # kapı ve pencere boşluğu
dose('zemin',0.,False);dose('tavan',ZT,True)
duvar((-HX,HY),(1,0),2*HX);duvar((HX,HY),(0,-1),2*HY,kay=.6);duvar((HX,-HY),(-1,0),2*HX,((HX-KX1,HX-KX0,0.,KZ),),kay=.6);duvar((-HX,-HY),(0,1),2*HY,((PY0+HY,PY1+HY,PZ0,PZ1),),kay=1.0)
for (x,y,sx,sy) in((0,HY-.008,2*HX,.016),(HX-.008,0,.016,2*HY),(-HX+.008,0,.016,2*HY),((-HX+KX0)/2,-HY+.008,KX0+HX-.06,.016),((HX+KX1)/2+.03,-HY+.008,HX-KX1-.06,.016)): ku((x,y,.05),(sx,sy,.10),'supurge',pah=.003,olc=1.)
for (x,y,sx,sy) in((0,HY-.012,2*HX,.024),(HX-.012,0,.024,2*HY),(-HX+.012,0,.024,2*HY),(0,-HY+.012,2*HX,.024)): ku((x,y,ZT-.018),(sx,sy,.036),'cerceve',pah=.004,olc=1.)
# pencere: derin beton yan yüzler, alüminyum kanat, camın yarısına inen jaluzi
for y,s_ in((PY0,1),(PY1,-1)): q([(-HX,y,PZ0),(-HX-.16,y,PZ0),(-HX-.16,y,PZ1),(-HX,y,PZ1)][::s_],[bol('cerceve',*t) for t in T4][::s_])
q([(-HX,PY0,PZ0),(-HX,PY1,PZ0),(-HX-.16,PY1,PZ0),(-HX-.16,PY0,PZ0)],[bol('cerceve',*t) for t in T4]);q([(-HX,PY0,PZ1),(-HX-.16,PY0,PZ1),(-HX-.16,PY1,PZ1),(-HX,PY1,PZ1)],[bol('cerceve',*t) for t in T4]);ku((-HX+.03,.05,PZ0-.015),(.10,1.10,.03),'cerceve')
for y in(PY0+.022,PY1-.022): ku((-HX-.11,y,1.525),(.04,.044,1.15),'celik')
for z in(PZ0+.022,1.50,PZ1-.022): ku((-HX-.11,.05,z),(.045,1.0,.040),'celik')
cam([(-HX-.11,PY0,PZ0),(-HX-.11,PY1,PZ0),(-HX-.11,PY1,PZ1),(-HX-.11,PY0,PZ1)]);ku((-HX-.03,.05,PZ1-.022),(.05,.98,.040),'jaluzi')
for i in range(17): z=PZ1-.06-.030*i;ku((-HX-.03,.05,z),(.026,.96,.0022),'jaluzi',don(-.42,1),0.)
ku((-HX-.03,.05,PZ1-.06-.030*17),(.030,.96,.018),'jaluzi');[ku((-HX-.016,y,PZ1-.31),(.0015,.022,.52),'cerceve',pah=0.) for y in(-.25,.35)];boru([(-HX+.004,-.38,PZ1-.03),(-HX+.004,-.38,1.30)],.0018,'kagit',5);tor((-HX+.004,-.38,1.30),(0,0,-1),[(0,.003),(.02,.008),(.035,.006),(.036,0)],'ahsap',8)
# kapı kasası (kanat dış modeldedir)
for x in(KX0-.02,KX1+.02): ku((x,-HY-.05,KZ/2),(.05,.22,KZ+.04),'kasa',olc=1.)
ku(((KX0+KX1)/2,-HY-.05,KZ+.02),(KX1-KX0+.09,.22,.05),'kasa',olc=1.)
# tavan armatürü: iki tüp, emaye yansıtıcı
ku((-.1,.35,ZT-.03),(1.24,.20,.05),'beyaz');[boru([(-.68,.35+s_*.05,ZT-.075),(.48,.35+s_*.05,ZT-.075)],.014,'floresan',10) for s_ in(-1,1)];[ku((x,.35,ZT-.07),(.03,.16,.04),'beyaz') for x in(-.70,.50)]
ISIK=[(-.1,.35,ZT-.10,1.),(-.55,1.18,1.12,.0)]
# ---- masa: çelik, iki çekmeceli ayak; ön yüzü sahibin resmi
MX,MY=-.28,1.20;ku((MX,MY,.745),(1.56,.74,.036),'ust',pah=.012,yuz={'+z':'ust'});ku((MX,MY,.722),(1.52,.70,.03),'masa');boru([(MX-.77,MY-.372,.745),(MX+.77,MY-.372,.745)],.008,'celik',8)
def ayak(x,sag):
    w=.40;ku((x,MY+.01,.42),(w,.66,.56),'masa',olc=.8);z=.70
    for i,h_ in enumerate((.145,.185,.185)):
        z-=h_;zc=z+h_/2;on=lambda x=x,zc=zc,h_=h_:(ku((x,MY-.335,zc),(w-.03,.018,h_-.012),'masa',pah=.004),ku((x,MY-.10,zc-.02),(w-.06,.45,h_-.06),'gri') if 0 else kutu_ac(x,MY-.10,zc-.012,w-.06,.45,h_-.055),boru([(x-.055,MY-.344,zc),(x-.055,MY-.366,zc),(x+.055,MY-.366,zc),(x+.055,MY-.344,zc)],.0055,'celik',7),icerik(sag*3+i,x,zc-.012-(h_-.055)/2))
        par('Cek%d%d'%(sag,i),'Cekmece',(x,MY-.335,zc),(0,-1,0),.30,on)
    for sx in(-1,1):
        for sy in(-1,1): tor((x+sx*.15,MY+.01+sy*.27,.14),(0,0,-1),[(0,.026),(.10,.020),(.105,.024),(.139,.024),(.14,0)],'masa',10)
def kutu_ac(x,y,z,w,d,h):      # üstü açık çekmece gövdesi
    t=.006;ku((x,y,z-h/2),(w,d,t),'gri',pah=0.);[ku((x+s_*(w/2),y,z),(t,d,h),'gri',pah=0.) for s_ in(-1,1)];ku((x,y+d/2,z),(w,t,h),'gri',pah=0.)
def icerik(i,x,z):
    y=MY-.18
    if i==0: [tor((x-.10+.045*j,y+.02*(j%2),z+.02),(0,1,.0),[(0,.0),(.001,.012,'pirinc'),(.012,.012,'pirinc'),(.013,.011,'porselen'),(.05,.011,'porselen'),(.051,.012,'pirinc'),(.062,.012,'pirinc'),(.063,0,'pirinc')],'porselen',10) for j in range(5)]      # yedek sigortalar
    elif i==1: ku((x-.04,y,z+.02),(.22,.16,.03),'defter');ku((x-.02,y+.01,z+.045),(.20,.15,.02),'bez')
    elif i==2: tor((x+.06,y,z+.004),(0,0,1),[(0,.045),(.10,.045),(.101,.048,'kirmizi'),(.12,.048,'kirmizi'),(.121,0,'kirmizi')],'porselen',18)      # kahve kutusu
    elif i==3: [ku((x-.08+.03*j,y,z+.008),(.022,.05,.008),'kalem%d'%(j%3)) for j in range(6)]
    elif i==4: ku((x,y,z+.03),(.24,.18,.05),'zarf');ku((x,y,z+.058),(.10,.08,.004),'kagit')
    else: tor((x-.05,y,z+.03),(1,0,0),[(0,.028),(.10,.028),(.102,.0)],'celik',14);boru([(x-.10,y+.08,z+.01),(x+.10,y+.05,z+.01)],.008,'kirmizi',8)      # tornavida, bant
ayak(MX-.55,0);ayak(MX+.55,1);par('CekOrta','Cekmece',(MX,MY-.335,.68),(0,-1,0),.26,lambda:(ku((MX,MY-.335,.675),(.66,.018,.07),'masa'),kutu_ac(MX,MY-.12,.675,.62,.40,.05),tor((MX,MY-.344,.675),(0,-1,0),[(0,.012),(.006,.012),(.012,.008),(.013,0)],'celik',12),ku((MX-.1,MY-.22,.66),(.20,.14,.006),'kagit'),[boru([(MX+.08+.02*j,MY-.28,.660),(MX+.10+.02*j,MY-.16,.660)],.0035,'kalem%d'%j,6) for j in range(3)]))
ku((MX,MY+.34,.45),(.72,.012,.50),'masa',olc=.8)
TZ=.764      # masa üstü
# masa lambası: ağır taban, kıvrık boyun, çan
LX,LY=MX-.42,MY+.20
def lamba():
    tor((LX,LY,TZ),(0,0,1),[(0,.080),(.012,.080),(.020,.060),(.026,.016),(.05,.012)],'pirinc',24);boru([(LX,LY,TZ+.04),(LX-.02,LY,TZ+.16),*yay((LX-.02,LY,TZ+.22),(LX,LY-.01,TZ+.38),(LX+.12,LY-.04,TZ+.37),7)],.007,'pirinc',8)
    n=(.34,-.30,-.89);tor((LX+.12,LY-.04,TZ+.385),n,[(0,.018),(.03,.022),(.04,.050),(.075,.082),(.11,.092),(.112,.089,'beyaz'),(.075,.076,'beyaz'),(.05,.03,'beyaz')],'pirinc',24);nn,_a,_b=cer(n);p=np.array((LX+.12,LY-.04,TZ+.385))+nn*.055;tor(p,n,[(0,.012,'porselen'),(.012,.022,'mercek'),(.030,.028,'mercek'),(.046,.018,'mercek'),(.052,0,'mercek')],'mercek',14)
par('LmbMasa','Lamba',(LX,LY,TZ),(0,0,1),0,lamba)
# defter, kalemlik, kupa, gözlük, kitap, not
D=don(.06);ku((MX+.02,MY-.10,TZ+.006),(.50,.27,.010),'defter',D);res('gunluk',(MX+.02,MY-.10,TZ+.0125),D@np.array((1,0,0)),D@np.array((0,1,0)),.47,.25);boru([(MX+.10,MY-.15,TZ+.018),(MX+.20,MY-.07,TZ+.020)],.0038,'siyah',7)
tor((MX+.02,MY+.23,TZ),(0,0,1),[(0,.0),(.0005,.034),(.095,.034),(.095,.031),(.01,.031),(.0105,0)],'celik',20);[boru([(MX+.02+.012*math.cos(a),MY+.23+.012*math.sin(a),TZ+.012),(MX+.02+.034*math.cos(a),MY+.23+.034*math.sin(a),TZ+.15+.012*(i%3))],.0036,'kalem%d'%(i%3),6) for i,a in enumerate((.3,1.5,2.6,3.9,5.2))]
KXY=(MX+.36,MY+.02);tor((*KXY,TZ),(0,0,1),[(0,0.),(.0005,.036),(.006,.040),(.085,.040),(.092,.041),(.092,.037),(.070,.036),(.0701,.0,'kahverengi')],'porselen',24);boru([(KXY[0]+.038,KXY[1],TZ+.075),(KXY[0]+.066,KXY[1],TZ+.070),(KXY[0]+.070,KXY[1],TZ+.045),(KXY[0]+.060,KXY[1],TZ+.024),(KXY[0]+.038,KXY[1],TZ+.020)],.0055,'porselen',8)
ku((MX-.44,MY-.10,TZ+.018),(.24,.17,.034),'defter',don(.2));ku((MX-.45,MY-.09,TZ+.043),(.12,.09,.012),'bez',don(.5))
GX,GY=MX+.38,MY-.18
for s_ in(-1,1): c=(GX+s_*.033,GY,TZ+.022);boru([(c[0]+.027*math.cos(a),c[1]-.004*abs(math.cos(a)),c[2]+.020*math.sin(a)) for a in np.linspace(0,2*math.pi,15)],.0022,'gozluk',6,False);boru([(GX+s_*.060,GY,TZ+.032),(GX+s_*.066,GY+.02,TZ+.030),(GX+s_*.050,GY+.13,TZ+.006)],.0022,'gozluk',6)
boru(yay((GX-.007,GY-.003,TZ+.028),(GX,GY-.004,TZ+.036),(GX+.007,GY-.003,TZ+.028),5),.0022,'gozluk',6)
# kırmızı telefon (kadransız): gövde ve ahize ayrı parça
TX,TY=MX+.60,MY-.10
def tel():
    P0=[(-.105,-.115,0),(.105,-.115,0),(.105,.115,0),(-.105,.115,0)];P1=[(-.105,-.115,.035),(.105,-.115,.035),(.105,.115,.035),(-.105,.115,.035)];P2=[(-.080,.010,.105),(.080,.010,.105),(.080,.100,.112),(-.080,.100,.112)];f=lambda i:bol('kirmizi',.2+.2*(i%3),.3)
    for a,b in((P0,P1),(P1,P2)): [q([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],[f(0),f(1),f(2),f(1)]) for i in range(4)]
    q(P2,[f(0),f(1),f(2),f(1)]);n=np.cross(np.array(P1[1])-P1[0],np.array(P2[0])-P1[0]);n/=np.linalg.norm(n);m=(np.array(P1[0])+P1[1]+P2[0]+P2[1])/4;tor(m,n,[(0,.058),(.004,.058),(.006,.052),(.004,.048),(.0045,0)],'kirmizi',28)
    for sx in(-1,1): ku((sx*.052,.050,.122),(.016,.030,.030),'kirmizi');ku((sx*.052,.092,.124),(.016,.014,.040),'kirmizi')
    boru([(-.105,.02,.02),(-.13,.01,.012),*[(-.150-.010*math.cos(t*1.2),-.02-.010*t+.008*math.sin(t*6),.012+.007*math.cos(t*6)) for t in np.linspace(0,9,56)]],.0024,'kirmizi',5)
yer(tel,TX,TY,TZ,-.25)
def ahize():
    boru([(-.085,.0,.004),(-.05,0,.022),(0,0,.027),(.05,0,.022),(.085,0,.004)],.0145,'kirmizi',10);[tor((s_*.090,0,.012),(0,0,-1),[(0,.010),(.006,.026),(.022,.031),(.036,.031),(.038,.026),(.0385,0,'siyah')],'kirmizi',18) for s_ in(-1,1)]
par('Telefon','Telefon',(TX,TY,TZ+.145),(1,0,0),-14,lambda:yer(lambda:yer(ahize,0,.068,.145),TX,TY,TZ,-.25))
# ---- sandalye: çelik kol, yama işi minder (ona birisi dikmiş)
SX,SY=MX+.02,.50
def san():
    for i in range(4): a=.5+math.pi/2*i;c,s_=math.cos(a),math.sin(a);boru([(.03*c,.03*s_,.12),(.14*c,.14*s_,.095),(.265*c,.265*s_,.070)],.017,'masa',8);tor((.265*c-.012*s_,.265*s_+.012*c,.030),(-s_,c,0),[(-.012,0),(-.011,.028),(.011,.028),(.012,0)],'siyah',14)
    tor((0,0,.10),(0,0,1),[(0,.034),(.05,.030),(.055,.018),(.27,.018),(.28,.05),(.30,.05)],'masa',14);ku((0,0,.415),(.42,.40,.035),'vinil',pah=.014)
    for s_ in(-1,1): boru([(s_*.19,-.02,.41),(s_*.235,-.10,.52),(s_*.235,-.19,.64),(s_*.20,-.225,.70)],.011,'masa',8)
    for i in range(5):      # kavisli sırt
        for (a,b) in((i,i+1),): x0,x1=-.20+.08*a,-.20+.08*b;y0,y1=-.225-.035*math.cos(x0*6),-.225-.035*math.cos(x1*6);q([(x0,y0,.62),(x1,y1,.62),(x1,y1,.86),(x0,y0,.86)],[bol('vinil',a/5,1),bol('vinil',b/5,1),bol('vinil',b/5,0),bol('vinil',a/5,0)]);q([(x1,y1-.022,.62),(x0,y0-.022,.62),(x0,y0-.022,.86),(x1,y1-.022,.86)],[bol('masa',*t) for t in T4]);[q([(x0,y0,z),(x0,y0-.022,z),(x1,y1-.022,z),(x1,y1,z)][::(1 if z>.7 else -1)],[bol('masa',*t) for t in T4]) for z in(.62,.86)]
    for x,s_ in((-.20,-1),(.20,1)): y0=-.225-.035*math.cos(x*6);q([(x,y0,.62),(x,y0,.86),(x,y0-.022,.86),(x,y0-.022,.62)][::s_],[bol('masa',*t) for t in T4])
par('Koltuk','Koltuk',(SX,SY,.45),(0,1,0),0,lambda:yer(san,SX,SY,0,.12))
def minder():
    n=8;z=lambda i,j:.452+.034*(1-abs(2*i/n-1)**4)*(1-abs(2*j/n-1)**4)-.004*((i*3+j*5)%2);x=lambda i:-.205+.41*i/n
    for i in range(n):
        for j in range(n): q([(x(i),x(j),z(i,j)),(x(i+1),x(j),z(i+1,j)),(x(i+1),x(j+1),z(i+1,j+1)),(x(i),x(j+1),z(i,j+1))],[bol('minder',a/n,1-b/n) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    for k in range(n):
        for P in([(x(k),-.205,.435),(x(k+1),-.205,.435),(x(k+1),-.205,z(k+1,0)),(x(k),-.205,z(k,0))],[(x(k+1),.205,.435),(x(k),.205,.435),(x(k),.205,z(k,n)),(x(k+1),.205,z(k+1,n))],[(-.205,x(k+1),.435),(-.205,x(k),.435),(-.205,x(k),z(0,k)),(-.205,x(k+1),z(0,k+1))],[(.205,x(k),.435),(.205,x(k+1),.435),(.205,x(k+1),z(n,k+1)),(.205,x(k),z(n,k))]): q(P,[bol('minder_yan',*t) for t in T4])
    for s_ in(-1,1): boru([(s_*.20,-.19,.44),(s_*.222,-.17,.41),(s_*.226,-.18,.33)],.005,'minder_yan',6);boru([(s_*.21,-.18,.43),(s_*.235,-.20,.40),(s_*.240,-.20,.36)],.005,'minder_yan',6)
yer(minder,SX,SY,0,.12)
# ---- duvardakiler: arka duvar
def tahta(ad,x,z): ku((x,HY-.010,z),(.225,.006,.30),'ahsap',yuz={'-y':ad});boru([(x,HY-.004,z+.16),(x,HY-.03,z+.165)],.003,'celik',5)
tahta('tahta0',-1.08,1.62);tahta('tahta1',-.80,1.62);tahta('tahta2',-.52,1.62)
ku((.06,HY-.012,1.62),(.66,.020,.50),'celik',yuz={'-y':'mantar'});[ku((.06+s_*.327,HY-.016,1.62),(.018,.028,.51),'celik') for s_ in(-1,1)];[ku((.06,HY-.016,1.62+s_*.247),(.66,.028,.018),'celik') for s_ in(-1,1)]
SAX,SAZ=.08,2.16;tor((SAX,HY,SAZ),(0,-1,0),[(0,.17),(.035,.17),(.045,.160),(.045,.150),(.026,.148),(.0261,.001,'beyaz')],'telsiz',40);disk((SAX,HY-.027,SAZ),(0,-1,0),.147,'saat',48)
def ibre(w,L,g,o,ad='siyah',kuy=.03): return lambda:ku((o[0],o[1],o[2]+(L-kuy)/2),(w,g,L+kuy),ad,pah=0.)
par('Akrep','Saat',(SAX,HY-.030,SAZ),(0,-1,0),0,ibre(.010,.085,.002,(SAX,HY-.030,SAZ)));par('Yelkovan','Saat',(SAX,HY-.033,SAZ),(0,-1,0),0,ibre(.007,.128,.002,(SAX,HY-.033,SAZ)));par('Saniye','Saat',(SAX,HY-.036,SAZ),(0,-1,0),0,ibre(.003,.132,.0015,(SAX,HY-.036,SAZ),'kirmizi'))
# ---- kumanda dolabı (02): gövde, pano, her parça ayrı
DX,DZ,DW,DH,DD=1.10,1.58,.52,.84,.20;y0=HY-DD;PY_=HY-.055      # pano yüzü
for s_ in(-1,1): ku((DX+s_*(DW/2-.006),HY-DD/2,DZ),(.012,DD,DH),'cekic',olc=.6);ku((DX,HY-DD/2,DZ+s_*(DH/2-.006)),(DW,DD,.012),'cekic',olc=.6)
for s_ in(-1,1): ku((DX+s_*(DW/2-.019),y0,DZ),(.040,.012,DH+.002),'cekic',olc=.6);ku((DX,y0,DZ+s_*(DH/2-.022)),(DW-.078,.0115,.044),'cekic',olc=.6);[ku((DX+s_*.16,HY-.004,DZ+t_*(DH/2+.018)),(.045,.006,.040),'cekic') for t_ in(-1,1)]
PW,PH=.43,.43*1016/600;PZ_=DZ;ku((DX,PY_+.010,PZ_),(PW,.018,PH),'cekic',yuz={'-y':'dolap_ic'})
px=lambda x,y:(DX-PW/2+PW*(x-165)/470.,PY_,PZ_+PH/2-PH*(y-318)/(1016/OL))      # 02 resmindeki nokta -> pano
def etiket(ad,x,y,w=.080,h=.018): p=px(x,y);ku((p[0],p[1]-.0015,p[2]),(w,.003,h),'celik',yuz={'-y':ad},pah=0.)
# düğme ve saydam kapağı
B_=px(292,460);ku((B_[0],PY_-.004,B_[2]),(.105,.008,.105),'celik');tor((B_[0],PY_-.008,B_[2]),(0,-1,0),[(0,.030),(.012,.030),(.013,.022)],'celik',20);etiket('l_dugme',292,560)
par('Dugme','Dugme',(B_[0],PY_-.020,B_[2]),(0,1,0),.007,lambda:tor((B_[0],PY_-.016,B_[2]),(0,-1,0),[(0,.020),(.010,.020),(.011,.032),(.017,.035),(.024,.032),(.030,.020),(.032,0)],'dugme',28))
def kapak_():      # saydam kapak: ince çerçevesi parçadır, camı koyu değil boşluktur
    x,z=B_[0],B_[2];[ku((x+s_*.050,PY_-.032,z),(.004,.050,.104),'kirmizi',pah=0.) for s_ in(-1,1)];ku((x,PY_-.032,z-.050),(.104,.050,.004),'kirmizi',pah=0.);ku((x,PY_-.032,z+.050),(.104,.050,.004),'kirmizi',pah=0.);[ku((x+s_*.043,PY_-.056,z),(.018,.004,.104),'kirmizi',pah=0.) for s_ in(-1,1)];[ku((x,PY_-.056,z+s_*.043),(.104,.004,.018),'kirmizi',pah=0.) for s_ in(-1,1)];ku((x,PY_-.060,z-.050),(.03,.010,.012),'kirmizi')
    [ku((x+s_*.018,PY_-.0565,z),(.004,.003,.075),'kirmizi',pah=0.) for s_ in(-1,1)]
tor((B_[0]-.04,PY_-.010,B_[2]+.058),(1,0,0),[(0,0),(.001,.005),(.079,.005),(.08,0)],'pirinc',10);par('DugmeKapak','Kapak',(B_[0],PY_-.010,B_[2]+.058),(1,0,0),-112,kapak_)
# üç konumlu şalter
S_=px(526,460);ku((S_[0],PY_-.005,S_[2]),(.115,.010,.115),'siyah',yuz={'-y':'k_sec'});etiket('l_sec',526,560);par('Secici','Secici',(S_[0],PY_-.010,S_[2]-.004),(0,-1,0),45,lambda:(tor((S_[0],PY_-.010,S_[2]-.004),(0,-1,0),[(0,.027),(.010,.026),(.011,.0)],'siyah',24),ku((S_[0],PY_-.024,S_[2]-.001),(.013,.022,.060),'siyah'),ku((S_[0],PY_-.0355,S_[2]+.018),(.003,.0015,.016),'beyaz',pah=0.)))
# iki kadran ve ibreleri
for ad,x,y,r,kd in(('Devir',526,664,.056,'k_devir'),('Akim',526,1032,.056,'k_akim')):
    p=px(x,y);tor((p[0],PY_,p[2]),(0,-1,0),[(0,r+.010),(.006,r+.010),(.008,r+.004),(.024,r+.004),(.028,r),(.022,r-.003),(.0221,.001,'beyaz')],'pirinc' if ad=='Devir' else 'siyah',36);disk((p[0],PY_-.0232,p[2]),(0,-1,0),r-.003,kd,40);par('Ibre'+ad,'Ibre',(p[0],PY_-.025,p[2]),(0,-1,0),270 if ad=='Devir' else 120,ibre(.0022,.040,.0010,(p[0],PY_-.025,p[2]),kuy=.010))
etiket('l_lamba',526,775,.115,.020)
for ad,x,y,c in(('LensHat',479,842,'kehribar'),('LensMotor',574,842,'kehribar'),('LensCalisir',526,916,'lens')):
    p=px(x,y);tor((p[0],PY_,p[2]),(0,-1,0),[(0,.021),(.004,.021),(.006,.017),(.006,.0145)],'krom',22);par(ad,'Lens',(p[0],PY_-.006,p[2]),(0,-1,0),0,lambda p=p,c=c:tor((p[0],PY_-.004,p[2]),(0,-1,0),[(0,.0145),(.004,.0140),(.009,.010),(.012,.004),(.0125,0)],c,18))
# bıçak şalter: taş levha, bakır çeneler, ebonit kol
G_=px(311,745);ku((G_[0],PY_-.008,G_[2]),(.200,.016,.270),'slate');etiket('l_guc',311,926,.10,.018)
for s_ in(-1,1):
    for z,h_ in((.090,.030),(-.075,.034)): x=G_[0]+s_*.055;[ku((x+k*.007,PY_-.030,G_[2]+z),(.003,.030,h_),'bakir',pah=0.) for k in(-1,1)];ku((x,PY_-.018,G_[2]+z),(.030,.004,h_+.008),'bakir');ku((x,PY_-.020,G_[2]+z+(.032 if z>0 else -.034)),(.020,.008,.026),'pirinc');tor((x,PY_-.024,G_[2]+z+(.032 if z>0 else -.034)),(0,-1,0),[(0,.007),(.004,.007),(.005,0)],'pirinc',10)
def bicak():
    for s_ in(-1,1): ku((G_[0]+s_*.055,PY_-.034,G_[2]+.008),(.006,.016,.178),'bakir',pah=.001)
    n=len(V);tor((G_[0]-.075,PY_-.052,G_[2]+.050),(1,0,0),[(0,0),(.001,.0105),(.149,.0105),(.150,0)],'siyah',14);boru([(G_[0],PY_-.052,G_[2]+.050),(G_[0],PY_-.080,G_[2]+.066),(G_[0],PY_-.108,G_[2]+.078)],.0115,'siyah',12)
par('Bicak','Bicak',(G_[0],PY_-.034,G_[2]-.075),(1,0,0),58,bicak)
for i,x in enumerate((240,332,414)):      # porselen sigortalar
    p=px(x,1036);ku((p[0],PY_-.011,p[2]),(.030 if i==2 else .046,.022,.100),'porselen');[tor((p[0],PY_-.022,p[2]+s_*.030),(0,-1,0),[(0,.016),(.010,.016),(.011,.010),(.012,.0,'pirinc')],'pirinc' if i==2 else 'porselen',14) for s_ in(-1,1)]
W=lambda *P:boru([(*px(a,b)[:1],PY_-c,px(a,b)[2]) for a,b,c in P],.0040,'kablo',7)      # bez kaplı kablolar
W((250,600,.03),(246,560,.012),(200,556,.010),(180,590,.010),(176,900,.010),(200,934,.010),(240,940,.012),(241,975,.02));W((370,600,.03),(368,562,.012),(206,564,.014),(188,600,.014),(184,890,.014),(210,940,.014),(330,944,.012),(332,975,.02));W((250,892,.03),(252,930,.014),(330,950,.018),(400,944,.012),(413,975,.02));W((241,1100,.02),(250,1130,.012),(330,1136,.012),(332,1100,.02))
for x in(DX-.13,DX-.09,DX+.10,DX+.14): boru([(x,HY-.10,DZ+DH/2),(x,HY-.10,ZT)],.0125,'cerceve',9);ku((x,HY-.05,2.22),(.034,.10,.018),'celik')
boru([(DX+.02,HY-.05,DZ-DH/2),(DX+.02,HY-.05,.30),*yay((DX+.02,HY-.05,.24),(DX+.02,HY-.05,.16),(DX+.10,HY-.05,.16),5),(HX,HY-.05,.16)],.0125,'cerceve',9)
def kapi_():      # dolap kapağı: menteşe sağda
    ku((DX,y0-.010,DZ),(.445,.018,.765),'cekic',yuz={'-y':'dolap_kapak'},olc=.6);x=DX-.168;z=DZ-.02;tor((x,y0-.019,z),(0,-1,0),[(0,.017),(.010,.015),(.016,.012),(.017,0)],'krom',18);ku((x,y0-.034,z-.050),(.018,.010,.110),'krom',pah=.005);[tor((DX+.232,y0-.012,DZ+s_*.27-.03),(0,0,1),[(0,0),(.001,.008),(.059,.008),(.06,0)],'celik',10) for s_ in(-1,1)]
par('DolapKapak','Kapak',(DX+.228,y0-.004,DZ),(0,0,1),-118,kapi_)
kx=DX-DW/2-.07;ku((kx,HY-.006,1.62),(.05,.010,.04),'ahsap');boru([(kx,HY-.01,1.62),(kx,HY-.035,1.612),(kx,HY-.038,1.625)],.0025,'pirinc',6);boru([(kx+.012*math.sin(a),HY-.034,1.600+.012*math.cos(a)) for a in np.linspace(0,6.28,13)],.0014,'krom',5,False);ku((kx+.004,HY-.030,1.545),(.034,.006,.070),'ahsap',don(.12,1));ku((kx-.018,HY-.028,1.555),(.006,.002,.050),'pirinc',don(-.2,1),0.);tor((kx-.012,HY-.027,1.585),(0,-1,0),[(0,0),(.0003,.012),(.002,.012),(.0023,0)],'pirinc',14)      # anahtar, askısında
# ---- sol duvar: raf ve sarmaşık, askılık ve yağmurluk
ku((-HX+.13,.05,.80),(.26,.90,.022),'celik',olc=1.);[(boru([(-HX+.012,y,.79),(-HX+.012,y,.60)],.008,'celik',6),boru([(-HX+.012,y,.62),(-HX+.22,y,.785)],.008,'celik',6)) for y in(-.25,.35)]
PX,PY=-HX+.14,-.10;tor((PX,PY,.811),(0,0,1),[(0,0),(.001,.085),(.014,.095),(.016,.088),(.010,.075),(.0101,.0)],'saksi',22);tor((PX,PY,.822),(0,0,1),[(0,.058),(.095,.078),(.096,.086),(.130,.088),(.130,.078),(.118,.076),(.1181,0,'toprak')],'saksi',24)
def yaprak(p,yon,eg,b,ad):      # kalp biçimli yaprak, ortasından katlı, ucu sarkık
    c,s_=math.cos(yon),math.sin(yon);L=[(0,0,0),(.10,.30,.03),(.32,.46,.05),(.62,.36,.02),(1.,0,-.18)];f=lambda u,v,h:np.array(p)+b*np.array((c*(u*math.cos(eg))-s_*v,s_*(u*math.cos(eg))+c*v,u*math.sin(eg)+h))
    for sg in(-1,1):
        P=[f(u,v*sg*.9,h*1.2) for u,v,h in L];O=[f(u,0,0 if u<1 else -.18) for u,_,_ in L]
        for i in range(4):
            for R_ in((O[i],O[i+1],P[i+1],P[i]),): R_=list(R_);uv=[bol(ad,L[i][0],.5),bol(ad,L[i+1][0],.5),bol(ad,L[i+1][0],.5+.5*L[i+1][1]),bol(ad,L[i][0],.5+.5*L[i][1])];q(R_,uv);q([r_-np.array((0,0,.0006)) for r_ in R_[::-1]],uv[::-1])
r2=np.random.default_rng(4)
for i in range(46): a=r2.uniform(0,6.28);r_=r2.uniform(.02,.10);z=.96+r2.uniform(.02,.19);p=(max(PX+r_*1.3*math.cos(a),-HX+.03),PY+r_*1.6*math.sin(a),z);boru([(PX+.02*math.cos(a),PY+.02*math.sin(a),.935),p],.0017,'dal',5,False);yaprak(p,a if math.cos(a)>-.5 else a+1.2,r2.uniform(-.2,.7),r2.uniform(.055,.095),'yap%d'%r2.integers(0,3))
for k,(y,x,dz_) in enumerate(((.12,.10,.62),(-.24,.13,.40),(.02,.15,.80))):      # rafın kenarından sarkan dallar
    P=[(PX+.05,PY+.03*(k-1),.96),(-HX+.27,PY+(y-PY)*.7,.92),(-HX+.285,y,.80-dz_*.4),(-HX+.27,y+.03,.80-dz_*.75),(-HX+.29,y-.02,.80-dz_)];boru(P,.0022,'dal',5,False)
    for t in np.linspace(.25,3.95,11): i=min(3,int(t));f=t-i;p=np.array(P[i])*(1-f)+np.array(P[i+1])*f;yaprak(p,r2.uniform(-1.3,1.3),r2.uniform(-.9,.1),r2.uniform(.045,.075),'yap%d'%r2.integers(0,3))
AY=1.02;ku((-HX+.012,AY,1.62),(.022,.44,.07),'cerceve')
for i in range(4): y=AY-.165+.11*i;boru([(-HX+.022,y,1.615),(-HX+.060,y,1.600),(-HX+.070,y,1.625)],.0042,'krom',7);boru([(-HX+.022,y,1.630),(-HX+.075,y,1.665)],.0042,'krom',7)
def palto():      # omuzdan etek ucuna yumuşak kesitler; yüzü resmin kendisi
    pr=[(1.655,.030,.030),(1.60,.085,.070),(1.52,.110,.085),(1.44,.125,.075),(1.36,.180,.080),(1.20,.200,.090),(1.0,.195,.098),(.80,.190,.104),(.62,.195,.110),(.60,.190,.104)];m=16;H=[]
    for i,(z,w,d) in enumerate(pr): H.append([(-HX+.024+max(0.,d*math.sin(a))*(1+.10*math.sin(7*a+i*.4)*(i>3)),AY-.055+w*-math.cos(a)*(1+.03*math.sin(5*a+i)),z) for a in np.linspace(-.02,math.pi+.02,m)])
    for i in range(len(H)-1):
        for j in range(m-1): f=lambda i_,j_:bol('palto',.5-.5*math.cos(math.pi*j_/(m-1)),(1.655-pr[i_][0])/1.055);q([H[i+1][j],H[i+1][j+1],H[i][j+1],H[i][j]],[f(i+1,j),f(i+1,j+1),f(i,j+1),f(i,j)])
    q(H[-1],[bol('siyah',.5,.5)]*m)
palto()
# ---- sağ duvar: cam kutudaki zarf, menzil haritası; ön duvar: takvim, düğme, fener
ku((HX-.010,-.55,1.62),(.016,.80,.66),'ahsap',yuz={'-x':'harita'})
ZY,ZZ=.42,1.56;x0=HX-.10
for s_ in(-1,1): ku((HX-.05,ZY+s_*.112,ZZ),(.10,.010,.32),'telsiz');ku((HX-.05,ZY,ZZ+s_*.155),(.10,.234,.010),'telsiz');ku((x0+.006,ZY+s_*.098,ZZ),(.012,.030,.32),'telsiz');ku((x0+.006,ZY,ZZ+s_*.140),(.012,.234,.030),'telsiz')
ku((HX-.004,ZY,ZZ),(.004,.22,.31),'koyu');ku((HX-.012,ZY,ZZ-.215),(.010,.26,.045),'kirmizi',yuz={'-x':'l_cam'},pah=0.)
par('Cam','Cam',(x0+.003,ZY,ZZ),(-1,0,0),0,lambda:ku((x0+.004,ZY,ZZ),(.0015,.170,.254),'camkoyu',pah=0.) if 0 else [ku((x0+.003,ZY+sy*.084,ZZ),(.003,.004,.254),'krom',pah=0.) for sy in(-1,1)]+[ku((x0+.003,ZY,ZZ+sz*.125),(.003,.170,.004),'krom',pah=0.) for sz in(-1,1)]+[ku((x0+.003,ZY+.01,ZZ),(.0012,.0025,.30),'krom',don(.62,0),0.)])
def cekicc(): z=ZZ+.02;y=ZY-.150;boru([(HX-.05,y,z),(HX-.05,y,z-.17)],.0055,'pirinc',9);tor((HX-.082,y,z+.004),(1,0,0),[(0,0),(.001,.011),(.018,.011),(.022,.008),(.042,.008),(.046,.011),(.063,.011),(.064,0)],'pirinc',14)
par('Cekic','Cekic',(HX-.05,ZY-.150,ZZ-.15),(0,1,0),-38,cekicc);boru([(HX-.05,ZY-.150,ZZ-.150),(HX-.06,ZY-.155,ZZ-.24),(HX-.04,ZY-.125,ZZ-.25),(HX-.02,ZY-.112,ZZ-.12)],.0018,'zincir',5)
ku((HX-.016,1.20,1.25),(.03,.075,.12),'celik');par('LmbSalon','Lamba',(HX-.032,1.20,1.25),(0,1,0),-30,lambda:ku((HX-.036,1.20,1.25),(.014,.011,.024),'beyaz'),oda=0)      # ışık düğmesi, dolabın yanında
ku((-.10,-HY+.006,1.62),(.30,.006,.26),'kagit',yuz={'+y':'takvim'});boru([(-.10,-HY+.01,1.76),(-.10,-HY+.012,1.78)],.004,'celik',5)
# ---- elle çevrilen siren (04): üçayak, tambur, kol
EX,EY=-1.28,-.92
def elsiren():
    for i in range(4): a=.78+math.pi/2*i;c,s_=math.cos(a),math.sin(a);boru([(.035*c,.035*s_,.56),(.21*c,.21*s_,.02)],.0125,'elsiren',9);tor((.21*c,.21*s_,.0),(0,0,1),[(0,.0),(.0005,.032),(.006,.030),(.014,.014),(.0145,0)],'elsiren',14);boru([(.155*c,.155*s_,.17),(0,0,.17)],.007,'elsiren',7)
    tor((0,0,.55),(0,0,1),[(0,.0),(.001,.055),(.018,.055),(.019,.0)],'elsiren',16);ku((0,0,.585),(.15,.12,.022),'elsiren');ku((0,0,.62),(.09,.10,.06),'elsiren')
    tor((0,-.075,.745),(0,1,0),[(0,.0),(.001,.050),(.003,.118),(.010,.124),(.030,.124),(.031,.112,'koyu'),(.075,.112,'koyu'),(.076,.124),(.140,.124),(.148,.116),(.150,.060),(.158,.040),(.165,.022),(.1651,0)],'elsiren',30)
    for i in range(10): a=2*math.pi*i/10;c,s_=math.cos(a),math.sin(a);ku((.118*c,-.022,.745+.118*s_),(.006,.046,.026),'elsiren',don(-a,1),0.)
    for i in range(8): a=2*math.pi*i/8+.2;c,s_=math.cos(a),math.sin(a);ku((.062*c,-.0765,.745+.062*s_),(.052,.003,.018),'koyu',don(-a,1),0.)      # önündeki sekiz yarık
    boru([(-.06,0,.86),(-.062,0,.925),(-.05,0,.935),(.05,0,.935),(.062,0,.925),(.06,0,.86)],.008,'elsiren',8);tor((-.045,0,.935),(1,0,0),[(0,0),(.001,.014),(.045,.017),(.089,.014),(.09,0)],'ahsap',14)
yer(elsiren,EX,EY,0,-.6);M_=don(-.6);kol_o=np.array((EX,EY,0))+M_@np.array((0,.095,.745))
def krank(): boru([(0,.090,.745),(0,.112,.745),(0,.122,.735),(0,.126,.62)],.0080,'celik',8);tor((0,.120,.62),(0,1,0),[(0,0),(.001,.011),(.03,.016),(.085,.014),(.09,.008),(.091,0)],'ahsap',14)
par('Krank','Krank',kol_o,M_@np.array((0,1,0)),0,lambda:yer(krank,EX,EY,0,-.6));ku((-HX+.006,-1.0,1.30),(.008,.30,.055),'kalem1',yuz={'+x':'l_el'},pah=0.)
# telsiz ve fener: sandığın üstünde (arka sağ köşe değil, haritanın altı)
CX,CY=HX-.24,-.55;ku((CX,CY,.26),(.40,.74,.50),'telsiz',olc=.9);ku((CX,CY,.525),(.42,.76,.03),'telsiz',olc=.9);[ku((CX-.205,CY+s_*.20,.44),(.012,.05,.07),'krom') for s_ in(-1,1)];[ku((CX-.202,CY,z),(.006,.70,.012),'gri') for z in(.12,.30)]
def telsiz():
    ku((0,0,.095),(.26,.13,.17),'telsiz',pah=.012);tor((-.055,-.065,.095),(0,-1,0),[(0,.060),(.003,.060),(.004,.055)],'telsiz',28);disk((-.055,-.0685,.095),(0,-1,0),.055,'hoparlor',28);boru([(-.09,0,.18),(-.08,0,.225),(.08,0,.225),(.09,0,.18)],.005,'celik',7);[tor((.095,-.065,.145-.050*i),(0,-1,0),[(0,.019),(.006,.019),(.018,.016),(.019,0,'krom')],'siyah',18) for i in range(3)];tor((.052,-.065,.145),(0,-1,0),[(0,.007),(.004,.006),(.006,0)],'lens',10);[ku((x,y,.006),(.03,.03,.012),'lastik') for x in(-.10,.10) for y in(-.04,.04)]
MT=don(-math.pi/2-.15);par('Telsiz','Telsiz',(CX,CY-.18,.54),(0,0,1),0,lambda:yer(telsiz,CX,CY-.18,.54,-math.pi/2-.15))
def fener(): tor((-.09,0,.030),(1,0,0),[(0,0),(.001,.017),(.02,.019),(.022,.017),(.12,.017),(.125,.021),(.15,.030),(.175,.030),(.176,.026),(.168,.024,'mercek'),(.1681,0,'mercek')],'fener',22);ku((-.02,0,.049),(.030,.010,.006),'celik')
par('Fener','Fener',(CX-.02,CY+.18,.57),(-.80,.60,0),0,lambda:yer(fener,CX-.02,CY+.18,.54,2.5))
tor((-1.42,1.30,0),(0,0,1),[(0,0),(.001,.110),(.30,.135),(.312,.142),(.312,.134),(.03,.105),(.0301,0)],'gri',24);[ku((-1.42+.05*math.cos(i*2.1),1.30+.05*math.sin(i*2.1),.10+.05*i),(.07,.06,.05),'kagit',don(i)@don(i*.7,0)) for i in range(4)]      # çöp kutusu: buruşmuş kâğıtlar
# ================ çıktı
import os
if os.environ.get('ACIK'):      # yalnız bakmak için: kapaklar ve çekmeceler açık, bıçak kapalı durumda
    for p in PR:
        if p['tur'] not in('Kapak','Cekmece'): continue
        ix=sorted({i for f in F[p['yuz'][0]:p['yuz'][1]] for i in f});e=np.array(p['e']);e/=np.linalg.norm(e);m=np.array(p['m']);a=math.radians(p['mik']);c_,s_=math.cos(a),math.sin(a);X_=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]);R_=np.eye(3)+s_*X_+(1-c_)*X_@X_
        for i in ix: V[i]=tuple(np.array(V[i])+e*p['mik'] if p['tur']=='Cekmece' else m+R_@(np.array(V[i])-m))
print('parça',len(PR),'yüz',len(F),'üçgen',sum(len(f)-2 for f in F));json.dump(PR,open(K+'parca.json','w'),indent=0);json.dump([l for l in ISIK if l[3]>0],open('/tmp/t/so_isik.json','w'))
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_SO_Oda');me.from_pydata(V,[],F);at=me.attributes.new('parca','INT','FACE');pn=np.zeros(len(F),np.int32)
for i,p in enumerate(PR): pn[p['yuz'][0]:p['yuz'][1]]=i+1
at.data.foreach_set('value',pn);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('M_SO_Esya'));o=bpy.data.objects.new('SM_SO_Oda',me);bpy.context.scene.collection.objects.link(o);bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/so.blend')
me=bpy.data.meshes.new('SM_SO_Cam');me.from_pydata([v for f in CAM for v in f],[],[tuple(range(4*i,4*i+4)) for i in range(len(CAM))]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(0,0),(1,0),(1,1),(0,1)]*len(CAM)).ravel());me.materials.append(bpy.data.materials.new('M_SO_Cam'));c=bpy.data.objects.new('SM_SO_Cam',me);bpy.context.scene.collection.objects.link(c);me.transform(__import__('mathutils').Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');c.select_set(True);bpy.context.view_layer.objects.active=c
bpy.ops.export_scene.fbx(filepath=K+'SM_SO_Cam.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('bitti')
