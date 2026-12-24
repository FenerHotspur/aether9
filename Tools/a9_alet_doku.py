# Sahibin resimlerinden (Gemini, Kaynak_Varliklar/Alet/Kaynak) eşya dokuları: görünen yüzler düzeltilir, gerçek kurum adları ve bozuk yazılar değişir.
# Alfa kanalı metal maskesidir. python3 Tools/a9_alet_doku.py
import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';K=D+'Kaynak_Varliklar/Alet/'
def oku(n):
    i=cv2.imread(K+'Kaynak/aether9_%s.png'%n,-1);m=(i[...,3]<250).astype(np.uint8);b=i[...,:3].copy()
    g=cv2.dilate(b*(1-m[...,None]),np.ones((3,3)));q=b*(1-m[...,None])                      # kenar dışını en yakın renkle doldur
    for _ in range(60): g=cv2.dilate(q,np.ones((3,3)));k=m>0;q=np.where(k[...,None]&(q.sum(2,keepdims=True)==0),g,q)
    return q
def duz(i,P,w,h): return cv2.warpPerspective(i,cv2.getPerspectiveTransform(np.array(P,np.float32),np.array([[0,0],[w,0],[w,h],[0,h]],np.float32)),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def sil(a,x0,y0,x1,y1,esik=16,parlak=False,buyut=5):
    r=a[y0:y1,x0:x1];l=r.astype(np.float32).mean(2);z=cv2.medianBlur(l.astype(np.uint8),31).astype(np.float32);m=((l-z>esik) if parlak else (z-l>esik)).astype(np.uint8)
    a[y0:y1,x0:x1]=cv2.inpaint(r,cv2.dilate(m,np.ones((buyut,buyut))),5,cv2.INPAINT_TELEA)
def yaz(a,m,cx,cy,pt,renk=(52,50,48),ad='BarlowCondensed-Medium',ank='mm'):
    F=ImageFont.truetype(D+'Content/Slate/Fonts/%s.ttf'%ad,pt*3);L=Image.new('L',(a.shape[1]*3,a.shape[0]*3),0);ImageDraw.Draw(L).text((cx*3,cy*3),m,font=F,fill=235,anchor=ank)
    l=cv2.resize(np.asarray(L),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255;a[:]=(a*(1-l)+np.array(renk,np.float32)*l).astype(np.uint8)
# düz renk örnekleri: krem, çelik, bakalit, pirinç, kauçuk, haki bez, kehribar, kırmızı
R=[((196,206,212),0),((128,130,130),255),((40,42,44),0),((70,112,140),255),((34,34,34),0),((52,78,82),0),((20,92,176),0),((36,34,150),0)]
def kaydet(ad,par):
    T=np.zeros((1024,1024,4),np.uint8);T[...,:3]=R[0][0];rg=np.random.default_rng(5)
    for a,x,y in par: T[y:y+a.shape[0],x:x+a.shape[1],:3]=a
    for n,(c,me) in enumerate(R):
        g=cv2.GaussianBlur(rg.normal(0,1,(60,128)).astype(np.float32),(0,0),(6,.6)[n in(1,3)] if n not in(1,3) else 1.4,sigmaY=6 if n not in(1,3) else .7);g=g/g.std()*5
        T[964:1024,n*128:n*128+128,:3]=np.clip(np.array(c,np.float32)+g[...,None],0,255);T[964:1024,n*128:n*128+128,3]=me
    cv2.imwrite(K+'Doku/T_AL_%s.png'%ad,T);cv2.imwrite('/tmp/al_%s.jpg'%ad,T[...,:3])
def ayna(s):                                            # temiz yarıyı aynala
    w=s.shape[1]//2;q=s[:,:w];return np.hstack([q,q[:,::-1]])
def ton(a,h=(192,204,208)):                             # yan yüzün gölgesini al: ortancası ön yüzün boyasına gelsin
    f=a.astype(np.float32);b=cv2.GaussianBlur(f,(0,0),70);m=np.median(b.reshape(-1,3),0);return np.clip(f*(np.array(h,np.float32)/(.55*b+.45*m)),0,255).astype(np.uint8)
# --- osiloskop 42 x 30 x 44
i=oku('uhf_oscilloscope');o=duz(i,[(86,184),(903,232),(899,800),(104,703)],900,640);y=duz(i,[(905,232),(1062,128),(1046,602),(901,798)],440,300)
u=duz(i,[(350,68),(1062,112),(903,230),(86,182)],500,300);u=ton(u);y=ton(y)
for q in range(20,232): t=np.linspace(0,1,372)[:,None];u[q,62:434]=(u[q,50:58].mean(0)*(1-t)+u[q,440:448].mean(0)*t)
u[20:232,62:434]=np.clip(u[20:232,62:434]+cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(212,372)).astype(np.float32),(0,0),3)[...,None]*14,0,255)
def P2(p): return cv2.perspectiveTransform(np.array([[p]],np.float32),cv2.getPerspectiveTransform(np.array([(86,184),(903,232),(899,800),(104,703)],np.float32),np.array([[0,0],[900,0],[900,640],[0,640]],np.float32)))[0,0]
def deg(a,p,m,w,h,pt):
    x,y_=map(int,P2(p));sil(a,x-w,y_-h,x+w,y_+h,14);yaz(a,m,x,y_,pt)
deg(o,(810,288),'COAXIAL ANTENNA',34,17,12);deg(o,(707,294),'ON',14,7,12);deg(o,(705,543),'ON',14,7,12);deg(o,(705,524),'SCAN PAGE',44,9,13);deg(o,(707,272),'BEAM',16,8,13)
kaydet('Osiloskop',[(o,0,0),(y,0,650),(u,450,650)])
# --- dozimetre 20 x 26 x 20
i=oku('dosimeter_rd64');F=[(72,172),(612,230),(604,980),(92,866)];o=duz(i,F,690,900);y=duz(i,[(612,230),(860,176),(846,812),(604,980)],320,420)
M=cv2.getPerspectiveTransform(np.array(F,np.float32),np.array([[0,0],[690,0],[690,900],[0,900]],np.float32));p=lambda q:cv2.perspectiveTransform(np.array([[q]],np.float32),M)[0,0].astype(int)
x,z=p((500,392));sil(o,x-78,z-34,x+78,z+44,10,buyut=7);yaz(o,'AETHER',x,z-10,34,(44,44,46));yaz(o,'DOSIMETER',x,z+17,17,(44,44,46));yaz(o,'SURFACE UNIT',x,z+36,14,(44,44,46))
x,z=p((254,430));sil(o,x-74,z-20,x+74,z+20,12,buyut=5);yaz(o,'AETHER SURFACE UNIT',x,z-4,13)
y=y[:,:112];y[300:420,40:]=y[180:300,40:];y=ton(cv2.resize(np.hstack([y,y[:,::-1]]),(320,420),interpolation=cv2.INTER_CUBIC))
kaydet('Dozimetre',[(o,0,0),(y,695,0)])
# --- bant kartuşu 18 x 20 x 5
i=oku('uhf_log_cartridge');F=[(275,108),(836,184),(828,792),(288,684)];o=duz(i,F,800,880);y=duz(i,[(838,184),(884,164),(871,748),(829,790)],180,880);y=ton(y);u=duz(i,[(345,87),(884,158),(836,184),(275,108)],800,74)
M=cv2.getPerspectiveTransform(np.array(F,np.float32),np.array([[0,0],[800,0],[800,880],[0,880]],np.float32))
x,z=p((402,554));x2,z2=p((590,612));sil(o,x-6,z-12,x2+30,z2+24,14,buyut=5)
for n,t in enumerate(('AETHER  /  FLIGHT LOG SYSTEM','PART No. 604-019-B','MAGNETIC TAPE CARTRIDGE','DO NOT EXPOSE TO STRONG MAGNETIC FIELDS')): yaz(o,t,x,z+n*18+2,16,ank='lm')
kaydet('Kartus',[(o,0,0),(y,810,0),(u,0,885)])
# --- telsiz 8 x 24 x 7
i=oku('uhf_transceiver');F=[(437,312),(672,292),(658,918),(448,988)];o=duz(i,F,340,920);y=duz(i,[(358,306),(437,312),(448,988),(368,934)],300,920);y=ton(y);y[:,276:]=y[:,252:276][:,::-1]
M=cv2.getPerspectiveTransform(np.array(F,np.float32),np.array([[0,0],[340,0],[340,920],[0,920]],np.float32));x,z=p((566,868));sil(o,x-92,z-26,x+92,z+26,14,buyut=5);yaz(o,'AETHER',x,z-11,20);yaz(o,'UHF TRANSCEIVER',x,z+10,18)
kaydet('Telsiz',[(o,0,0),(y,350,0)])
# --- tablet 22 x 25 x 5: menü dokusunun önü
t=cv2.imread(D+'Kaynak_Varliklar/Menu/T_A9_Tablet.png')[48:1650,92:1496];kaydet('Tablet',[(cv2.resize(t,(830,946),interpolation=cv2.INTER_AREA),0,0),(cv2.resize(t[:,20:110],(100,946),interpolation=cv2.INTER_AREA),840,0)])
# --- numune tüpü: etiket ve basınç saati
i=oku('core_sample_tube');e=duz(i,[(303,500),(442,602),(394,672),(252,538)],300,150);g=duz(i,[(648,178),(782,178),(782,272),(648,272)],200,200);kaydet('Tup',[(e,0,0),(g,320,0)])
