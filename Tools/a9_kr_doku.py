# Yeraltı koridoru dokuları: duvar ve zemin sahibin 02 numaralı tesis resminden, eşyalar 25 Aralık eşya paketinden düzleme açılır. NASA yazıları bizimkilerle değişir.  python3 Tools/a9_kr_doku.py
import cv2,glob,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';P2=R+'Kaynak_Varliklar/Paketler_2412/';K=R+'Kaynak_Varliklar/Paket/Koridor/';rg=np.random.default_rng(12)
yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0];F_=lambda b:ImageFont.truetype(FN,int(b))
ES=lambda n:cv2.imread(P2+'esya_1969/asil/buyuk/%s.jpg'%n)
# ---- koridor
a=cv2.imread(P2+'tesis_1969/asil/buyuk/02_koridor.jpg');s=2576/1600;VX,VY,F,CH=790*s,409*s,784*s,1.45;D=360
al=lambda X,Y,Z:cv2.remap(a,(VX+F*X/Z).astype('f'),(VY-F*(Y-CH)/Z).astype('f'),cv2.INTER_CUBIC,borderValue=(0,0,0))
z_,y_=np.meshgrid(np.linspace(1.58,5.6,int(4.02*D)),np.linspace(2.85,0,int(2.85*D)));L=al(np.full_like(z_,-1.57),y_,z_);q=L.shape[1]/1200
c=lambda v:int(v*q)
W=L[:,:c(455)].copy();h,w=W.shape[:2];yy,xx=np.mgrid[:h,:w]
for ay,alt in((330,0),(215,1)):                                                      # resmin dışında kalan köşeler komşu duvarın aynasıyla dolar
    m=cv2.dilate((W.max(2)<4).astype('uint8'),np.ones((5,5)))>0;xm=np.clip(2*c(ay)-xx,0,w-1);m&=(xx<c(ay))&((yy>h/2)==bool(alt));o_=W[yy,xm].astype('f');al_=np.maximum(cv2.GaussianBlur(cv2.dilate(m.astype('uint8'),np.ones((41,41))).astype('f'),(0,0),14),m)[...,None];d_=np.median(W[(~m)&(cv2.dilate(m.astype('uint8'),np.ones((61,61)))>0)],0)-np.median(o_[m],0);W=np.clip(W*(1-al_)+(o_+d_)*al_,0,255).astype('uint8')
def yama(t,x0,x1,y0,y1,src,k=9):
    m=np.zeros(t.shape[:2],'f');m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),k)[...,None];u=t.copy();r_=cv2.resize(src,(x1-x0,y1-y0)).astype('f');cv_=np.concatenate([t[max(y0-24,0):max(y0-4,1),x0:x1].reshape(-1,3),t[y1+4:y1+24,x0:x1].reshape(-1,3)]);r_+=np.median(cv_,0)-np.median(r_.reshape(-1,3),0);u[y0:y1,x0:x1]=np.clip(r_,0,255);return np.clip(t*(1-m)+u*m,0,255).astype('uint8')
W=yama(W,c(88),c(322),c(325),c(486),W[c(500):c(661),c(88):c(322)])         # levhalar gerçek parçadır
W=W[c(112):];ust=W[:c(107)][::-1];W=np.vstack([ust,W]).astype('f')
l=cv2.GaussianBlur(np.pad(W,((300,300),(300,300),(0,0)),'reflect'),(0,0),130)[300:-300,300:-300];W=np.clip(W*(np.median(l,(0,1))/l)**.7,0,255);W=np.hstack([W,W[:,::-1]]).astype('uint8')
x_,z_=np.meshgrid(np.linspace(-1.57,1.62,int(3.19*D)),np.linspace(2.35,7.4,int(5.05*D)));Y=cv2.rotate(al(x_,np.zeros_like(x_),z_),cv2.ROTATE_90_COUNTERCLOCKWISE)[:,:int(5.05*D*680/1200)].astype('f')
l=cv2.GaussianBlur(np.pad(Y,((400,400),(400,400),(0,0)),'reflect'),(0,0),90)[400:-400,400:-400].mean(2,keepdims=True);Y=np.clip(Y*(np.median(l)/l)**.95,0,255);Y=np.hstack([Y,Y[:,::-1]]).astype('uint8')
cv2.imwrite(K+'T_KR_Duvar.png',cv2.resize(W,(1024,1024),interpolation=cv2.INTER_AREA));cv2.imwrite(K+'T_KR_Yol.png',cv2.resize(Y,(2048,1024),interpolation=cv2.INTER_AREA))
# ---- eşya açılımı: köşeler resmin 1659 piksel (dik) / 2212 piksel (yatık) enindeki yerleri
def ac(ad,kose,en,boy,olcek=1.04157): 
    t=ES(ad);M=cv2.getPerspectiveTransform(np.float32(kose)*olcek,np.float32([(0,0),(en,0),(en,boy),(0,boy)]));return cv2.warpPerspective(t,M,(en,boy),flags=cv2.INTER_AREA)
def yaz(t,is_):                                                          # is_: (metin,x,y,boy,renk)
    im=Image.fromarray(t[:,:,::-1]);d=ImageDraw.Draw(im)
    for m,x,y,b,r in is_: d.text((x,y),m,font=F_(b),fill=r,anchor='mm')
    return np.asarray(im)[:,:,::-1].copy()
KP=ac('04_kapi',[(434,136),(1286,247),(1286,1965),(434,2087)],680,1360)
def kapi(m):
    t=KP.copy();y0,y1=172,312;t=yama(t,120,548,y0,y1,t[1000:1140,120:548],7)
    im=Image.new('L',(680,1360));d=ImageDraw.Draw(im);b=78
    while d.textlength(m,font=F_(b))>390: b-=2
    d.text((335,244),m,font=F_(b),fill=255,anchor='mm');k=np.asarray(im)/255.;as_=cv2.GaussianBlur(rg.normal(0,1,k.shape),(0,0),1.6)*3;k=k*np.clip(1.15-as_*.35,.35,1)[...]
    for x in range(120,600,46): k[:,x:x+3]*=.25                           # şablon köprüleri
    return np.clip(t*(1-k[...,None]*.85)+np.float32((196,204,206))*k[...,None]*.85,0,255).astype('uint8')
cv2.imwrite(K+'T_KR_Kapi.png',cv2.resize(np.hstack([kapi(m) for m in('PAD TUNNEL','SECTION 5-9','SUIT ROOM')]),(2048,1024),interpolation=cv2.INTER_AREA))
A=np.full((2048,2048,3),128,'uint8');BK=(38,44,58)
def koy(t,x,y): A[y:y+t.shape[0],x:x+t.shape[1]]=t
def kose_boya(t,r):                                                       # yuvarlak köşede kalan stüdyo grisi pas rengi olur
    h,w=t.shape[:2];m=np.zeros((h,w),'uint8');cv2.rectangle(m,(r,0),(w-r,h),255,-1);cv2.rectangle(m,(0,r),(w,h-r),255,-1);[cv2.circle(m,p,r,255,-1) for p in((r,r),(w-r,r),(r,h-r),(w-r,h-r))];t=t.copy();t[m==0]=BK;return t
for i,k in enumerate(([(410,166),(1793,240),(1793,606),(410,583)],[(411,632),(1793,650),(1793,1018),(411,1048)],[(411,1097),(1793,1059),(1793,1422),(411,1514)])): koy(kose_boya(ac('03_levha',k,1000,265),26),0,i*270)
koy(ac('01_yangin',[(536,316),(1287,378),(1281,1838),(542,1921)],520,900),1010,0);koy(ac('01_yangin',[(383,376),(532,316),(538,1920),(387,1840)],170,900),1535,0)
# pano: kadranlar yeniden çizilir, değerler tutarlıdır (480 V, 212 A, güç katsayısı 0,85 -> 150 kW, 60 Hz)
pn=ac('06_pano',[(516,258),(1379,358),(1374,1868),(526,2000)],620,1130);M=cv2.getPerspectiveTransform(np.float32([(516,258),(1379,358),(1374,1868),(526,2000)]),np.float32([(0,0),(620,0),(620,1130),(0,1130)]))
nk=lambda *p:cv2.perspectiveTransform(np.float32([p]),M)[0]
def kadran(k,ad,mx,deger,alt=0):
    b=nk(*k);x0,y0=b.min(0);x1,y1=b.max(0);S=4;w,h=int(x1-x0),int(y1-y0);im=Image.new('RGB',(w*S,h*S),(214,214,204));d=ImageDraw.Draw(im);cx,cy,r=w*S/2,h*S*1.02,h*S*.86
    for i in range(21):
        t=math.radians(215+110*i/20-90+0);an=math.radians(-55+110*i/20);u=(math.sin(an),-math.cos(an));k0=.86 if i%5 else .78;d.line([(cx+u[0]*r*k0,cy+u[1]*r*k0),(cx+u[0]*r*.95,cy+u[1]*r*.95)],fill=(25,25,25),width=S)
    for i in(0,2,4): an=math.radians(-55+110*i/4);v=alt+(mx-alt)*i/4;d.text((cx+math.sin(an)*r*.64,cy-math.cos(an)*r*.64),('%g'%v),font=F_(h*S*.13),fill=(25,25,25),anchor='mm')
    d.text((cx,cy-r*.32),ad,font=F_(h*S*.15),fill=(25,25,25),anchor='mm');an=math.radians(-55+110*(deger-alt)/(mx-alt));d.line([(cx,cy),(cx+math.sin(an)*r*.90,cy-math.cos(an)*r*.90)],fill=(150,24,16),width=int(1.6*S))
    t=np.asarray(im.resize((w,h),Image.LANCZOS))[:,:,::-1];pn[int(y0):int(y0)+h,int(x0):int(x0)+w]=t
kadran([(650,402),(760,412),(760,490),(650,480)],'VOLTS',600,480);kadran([(814,418),(918,428),(918,502),(814,494)],'AMPS',400,212);kadran([(1052,444),(1152,455),(1152,520),(1052,513)],'KW',300,150);kadran([(1197,455),(1291,464),(1291,530),(1197,524)],'HZ',65,60,55);kadran([(1197,636),(1291,643),(1291,708),(1197,702)],'P.F.',1,.85)
b=nk((918,1023),(1044,1028),(1044,1118),(918,1114));x0,y0=b.min(0).astype(int);x1,y1=b.max(0).astype(int);pn[y0:y1,x0:x1]=(34,33,32);cv2.rectangle(pn,(x0+1,y0+1),(x1-2,y1-2),(150,150,146),1)
pn=yaz(pn,[('CAPE HALCYON',(x0+x1)/2,y0+(y1-y0)*.25,13,(214,212,200)),('ELECTRICAL DIST.',(x0+x1)/2,y0+(y1-y0)*.52,10,(214,212,200)),('UNIT NO. 14-B',(x0+x1)/2,y0+(y1-y0)*.77,10,(214,212,200))]);koy(pn,0,820)
koy(ac('06_pano',[(290,335),(512,258),(522,2000),(294,1880)],230,1130),630,820)
# kanal yan yüzü
koy(ac('07_boru',[(1548,1038),(1890,818),(1890,1000),(1548,1236)],700,420,1.),1340,1624)
# saat kadranı: akrep ve yelkovan gerçek parçadır, kadranda yoktur
S=2;n=440;im=Image.new('RGB',(n*S,n*S),(222,214,188));d=ImageDraw.Draw(im);c0=n*S/2;rr=c0*.93
for i in range(60):
    an=i*math.pi/30;u=(math.sin(an),-math.cos(an));k0,wd=(.86,9) if i%5==0 else (.91,4);d.line([(c0+u[0]*rr*k0,c0+u[1]*rr*k0),(c0+u[0]*rr*.97,c0+u[1]*rr*.97)],fill=(24,24,24),width=wd*S//2)
for i in range(1,13): an=i*math.pi/6;d.text((c0+math.sin(an)*rr*.70,c0-math.cos(an)*rr*.70),str(i),font=F_(c0*.23),fill=(24,24,24),anchor='mm')
d.text((c0,c0+rr*.36),'CAPE HALCYON',font=F_(c0*.065),fill=(110,104,90),anchor='mm')
t=np.asarray(im.resize((n,n),Image.LANCZOS))[:,:,::-1].astype('f');g=cv2.GaussianBlur(rg.normal(0,1,(n,n)).astype('f'),(0,0),22)*22;yy,xx=np.mgrid[:n,:n];r=np.hypot(xx-n/2,yy-n/2)/(n/2);t*=(1+.05*g)[...,None]*np.clip(1.05-.35*np.maximum(r-.72,0),.7,1)[...,None]*np.float32((np.ones_like(r)*.96,np.ones_like(r),np.ones_like(r)*1.02)).transpose(1,2,0);koy(np.clip(t,0,255).astype('uint8'),880,910)
# borular: renk + döküntü + şablon yazı. Koridorda sıvı oksijen borusu olmaz; yeşil hat soğutma suyudur.
for i,(rk,mt,yr) in enumerate((((62,104,70),'SYS-07  COOLING WATER',(205,212,205)),((40,150,196),'SYS-11  N2 PURGE',(34,34,34)),((178,198,206),'SYS-02  AIR SUPPLY',(40,40,40)))):
    t=np.full((200,680,3),rk,'uint8');t=yaz(t,[(mt,340,100,46,yr[::-1])]).astype('f');k=cv2.GaussianBlur(rg.normal(0,1,(200,680)).astype('f'),(0,0),2.2)*5;k2=cv2.GaussianBlur(rg.normal(0,1,(200,680)).astype('f'),(0,0),26)*30;m=np.clip((k+k2*.35-2.1)*3,0,1)[...,None];t=t*(1+.10*k2*.5)[...,None];t=t*(1-m)+np.float32((52,66,92))*m;koy(np.clip(t,0,255).astype('uint8'),1340,910+i*210)
cv2.imwrite(K+'T_KR_Esya.png',A)
f=lambda t,w:cv2.resize(t,(w,int(t.shape[0]*w/t.shape[1])),interpolation=cv2.INTER_AREA);kk=cv2.imread(K+'T_KR_Kapi.png')
cv2.imwrite('/tmp/w.jpg',np.vstack([np.hstack([cv2.resize(W,(500,500)),cv2.resize(Y,(1000,500))]),f(kk,1500),f(A,1500)]))
