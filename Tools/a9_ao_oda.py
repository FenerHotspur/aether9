# ATEŞLEME ODASI: üssün kontrol binasının üst katı (sahibin iç mekân paketi 1, resim 01) -> Paket/Atesleme/SM_AO_Oda.fbx + T_AO_Esya.png.   python3 Tools/a9_ao_oda.py
# Kendi ekseni, metre, sağ elli: +X rampaya bakan pencere duvarı, sıfır odanın ortası, z=0 ön kat. 20 x 26 m. Arka sıra 0,54 m yüksekte. Oyunda gerçek yerinde durur: camdan gerçek roket görünür.
# Doku alfası: 0-40 kendi ışığı olan yer (fosfor yazı, lamba, tavan ışığı), üstü pürüzlülük. İşaretler Cape Halcyon; NASA işareti yok.
s0=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(s0[s0.index("import bpy"):s0.index("SIL={}")].replace("S_=1024","S_=4096").replace("Paket/Silo/","Paket/Atesleme/"))
Y.clear();A=np.zeros((S_,S_,4),'uint8');A[:]=(120,128,122,170);rr=np.random.default_rng(1969)
MONO=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',z)
Fk=Ftn
def cizim(ad,x,y,w,h,z,fn,pz=150,k_=1,g=.02):                                # fn boyar; is_ listesine yazılan dikdörtgenlerde parlak yerler kendi ışığını verir
    I=Image.new('RGB',(w*k_,h*k_),z);E=Image.new('L',(w*k_,h*k_),0);fn(ImageDraw.Draw(I),ImageDraw.Draw(E),k_)
    t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f');e=np.asarray(E.resize((w,h),Image.LANCZOS)).astype('f')/255
    t=t*(1+(gur(h,w,1.2,g)+gur(h,w,30,.05))*(1-e[...,None]));A[y:y+h,x:x+w,:3]=t.clip(0,255);A[y:y+h,x:x+w,3]=np.where(e>.35,(40*(1-e)).clip(0,40),pz);Y[ad]=(x,y,w,h)
SAGE=(126,140,130);KREM=(196,190,172)
# ------------------------------------------------ konsol yüzleri: 4,2 x 0,60 m -> 2800 x 400
LAMBA=((255,196,92),(255,232,170),(120,230,140),(255,120,70),(230,236,240))
def yuz(tip):
    def f(d,e,k):
        rk=np.random.default_rng(40+tip);W,H=2800,400
        def vida(x,y): d.ellipse([x-5,y-5,x+5,y+5],fill=(170,172,166));d.line([x-3,y-2,x+3,y+2],fill=(70,72,70),width=2)
        def modul(x0,x1,ad):
            d.rectangle([x0,8,x1,392],fill=(158,160,146),outline=(92,98,92),width=3);[vida(x,y) for x in(x0+14,x1-14) for y in(22,378)];d.rectangle([x0+40,14,x1-40,38],fill=(38,42,42));d.text(((x0+x1)/2,26),ad,font=Fk(18),fill=(226,226,212),anchor='mm')
        def ekran(x,y,w,h,sat,renk):
            d.rounded_rectangle([x-20,y-18,x+w+20,y+h+18],34,fill=(58,62,60),outline=(30,32,32),width=4);d.rounded_rectangle([x,y,x+w,y+h],28,fill=(8,26,20));fs=min(int(h/(len(sat)+1.1)),int((w-34)/(.602*max(map(len,sat)))/.74))
            for i,s in enumerate(sat): yy=y+h/(len(sat)+1.1)*(i+.95);d.text((x+18,yy),s,font=MONO(int(fs*.74)),fill=renk,anchor='lm');e.text((x+18,yy),s,font=MONO(int(fs*.74)),fill=255,anchor='lm')
        def dugme(x,y,nx,ny,w=34,h=26,p=.42,yaz=None):
            for j in range(ny):
                for i in range(nx):
                    X,Z=x+i*(w+8),y+j*(h+8);on=rk.random()<p;c=LAMBA[int(rk.choice(5,p=(.34,.3,.2,.04,.12)))];o=tuple(int(v*(1 if on else .30)) for v in c);d.rectangle([X-2,Z-2,X+w+2,Z+h+2],fill=(40,42,42));d.rectangle([X,Z,X+w,Z+h],fill=o)
                    if on: e.rectangle([X+1,Z+1,X+w-1,Z+h-1],fill=215)
                    d.line([X+6,Z+h*.38,X+w-6,Z+h*.38],fill=(40,34,24),width=2);d.line([X+9,Z+h*.64,X+w-9,Z+h*.64],fill=(40,34,24),width=2);e.line([X+6,Z+h*.38,X+w-6,Z+h*.38],fill=60,width=2);e.line([X+9,Z+h*.64,X+w-9,Z+h*.64],fill=60,width=2)
        def kadran(x,y,r,ad,a):
            d.ellipse([x-r,y-r,x+r,y+r],fill=(36,38,38));d.ellipse([x-r+7,y-r+7,x+r-7,y+r-7],fill=(228,224,206))
            for i in range(11): t=math.radians(225-27*i);[d.line([x+q_*math.cos(t),y-q_*math.sin(t),x+(r-10)*math.cos(t),y-(r-10)*math.sin(t)],fill=(30,30,32),width=3) for q_ in(r-(22 if i%5==0 else 17),)]
            t=math.radians(225-270*a);d.line([x-8*math.cos(t),y+8*math.sin(t),x+(r-18)*math.cos(t),y-(r-18)*math.sin(t)],fill=(176,40,28),width=4);d.ellipse([x-5,y-5,x+5,y+5],fill=(30,30,30));d.text((x,y+r*.52),ad,font=Fk(14),fill=(40,40,42),anchor='mm')
        d.rectangle([0,0,W,H],fill=SAGE);YS,MV=(118,255,164),(150,214,255)
        SAT=[(('LOX REPLENISH   99.8 %','RP-1  FLIGHT MASS OK','LH2 STAGE 2     99.6 %','LH2 STAGE 3     99.7 %','TANK PRESS  NOMINAL'),('HALCYON LAUNCH CONTROL','VEHICLE  AETHER 9','PAD WIND    SEE BOARD','RANGE       CLEAR','CREW ACCESS  OPEN'),('GUIDANCE  ALIGN HOLD','PLATFORM  ERECT','AZIMUTH   072.06','DRIFT     0.004','LVDC      LOADED')),
             (('HOLD-DOWN ARMS  4/4','SWING ARM 9  EXTENDED','SERVICE ARMS  CONNECTED','WATER DELUGE  READY','FLAME PIT  CLEAR'),('CABIN PRESS  14.7','SUIT LOOP    OK','O2 / N2      60 / 40','COOLANT      45 F','CREW   NOT YET ABOARD'),('TELEMETRY  LOCK','S-BAND    -84 DBM','VHF A     GOOD','C-BAND    TRACK','TAPE 3 OF 8 RUNNING'))][tip]
        modul(10,470,('PROPELLANT','PAD SYSTEMS')[tip]);d.rectangle([40,60,215,370],fill=(236,234,222),outline=(120,120,110),width=2);[d.line([52,86+i*17,60+int(rk.integers(80,140)),86+i*17],fill=(70,72,80),width=2) for i in range(16)];d.text((127,72),('LOX LOADING','SWING ARMS')[tip],font=Fk(15),fill=(30,30,34),anchor='mm')
        kadran(290,110,54,'PSI',.62);kadran(405,110,54,'DEG F',.31);dugme(236,190,5,5,p=.5)
        for i,(x,ad) in enumerate(((490,('STAGE MONITOR','ARM MONITOR')[tip]),(1130,('CONTROL','LIFE SUPPORT')[tip]),(1770,('GUIDANCE','TRACKING')[tip]))):
            modul(x,x+300+310,ad);ekran(x+44,70,340,250,SAT[i],(YS,MV,YS)[(i+tip)%3]);dugme(x+430,56,4,4,34,30,.45);[(d.ellipse([x+420+j*46,226,x+456+j*46,262],fill=(44,46,46)),d.line([x+438+j*46,244,x+438+j*46+int(12*math.cos(j*1.3)),244-int(12*math.sin(j*1.3))],fill=(230,230,220),width=4)) for j in range(4)]
            d.rectangle([x+420,280,x+594,372],fill=(150,152,140),outline=(96,98,92),width=2);[(d.rectangle([x+430+j*41,300,x+456+j*41,352],fill=(46,48,48)),(lambda z:d.rectangle([x+435+j*41,z,x+451+j*41,z+18],fill=(206,206,200)))((306,328)[int(rk.random()<.5)])) for j in range(4)];d.text((x+214,352),'BRIGHT    FOCUS    CHANNEL',font=Fk(15),fill=(40,42,42),anchor='mm')
        modul(2400,2790,'STATION STATUS');dugme(2426,60,8,8,34,30,.55);d.rectangle([2426,350,2766,382],fill=(30,34,34));d.text((2596,366),('PROPELLANTS  GO','PAD  GO')[tip],font=Fk(24),fill=(255,206,110),anchor='mm');e.text((2596,366),('PROPELLANTS  GO','PAD  GO')[tip],font=Fk(24),fill=230,anchor='mm')
    return f
import importlib.util as _iu;_sp=_iu.spec_from_file_location('kon','/home/claude/aether9/Tools/a9_ao_konsol.py');_m=_iu.module_from_spec(_sp);_sp.loader.exec_module(_m)
for t_ in(0,1):                                                              # istasyon yüzü: sahibin yakın çekim resminden (florida70/21), etiketleri yenilenmiş
    g_,e_=_m.istasyon(t_);hh_,ww_=e_.shape;x_,y_=1824*t_,2960;A[y_:y_+hh_,x_:x_+ww_,:3]=np.clip(g_*1.06,0,255);A[y_:y_+hh_,x_:x_+ww_,3]=np.where(e_>.35,(40*(1-e_)).clip(0,40),118);Y['ist%d'%t_]=(x_,y_,ww_,hh_)
# ------------------------------------------------ duvar panoları, saatler, tabelalar
def pano(bas,sat):
    def f(d,e,k):
        d.rectangle([0,0,1000,640],fill=(16,20,20));d.rectangle([10,10,990,630],outline=(70,76,74),width=6);d.text((500,46),bas,font=Fk(38),fill=(214,214,200),anchor='mm')
        for i,(a_,b_,c_) in enumerate(sat): y=106+i*52;d.line([24,y+26,976,y+26],fill=(40,46,46),width=2);[(d.text((x,y),s,font=MONO(34),fill=r,anchor='lm'),e.text((x,y),s,font=MONO(34),fill=235,anchor='lm')) for x,s,r in((40,a_,(255,190,84)),(560,b_,(255,190,84)),(850,c_,(110,240,140) if c_=='GO' else (255,176,60)))]
    return f
cizim('pano1',2804,0,1000,640,(16,20,20),pano('LAUNCH STATUS',[('PROPELLANT','99.8 PCT','GO'),('GUIDANCE','ALIGNED','GO'),('PAD SYSTEMS','ARM 9 OUT','GO'),('LIFE SUPPORT','SUIT LOOP','GO'),('TRACKING','LOCK','GO'),('RANGE SAFETY','SEA CLEAR','GO'),('RECOVERY','ON STATION','GO'),('WEATHER','LOOK OUTSIDE','--'),('CREW','WALKING IN','--'),('COFFEE','CRITICAL','GO')]),190)
cizim('pano2',2804,644,1000,640,(16,20,20),pano('COUNT SEQUENCE',[('T-9H00','CREW WAKE','GO'),('T-8H30','TANKS CHILLED','GO'),('T-4H00','PROPELLANT IN','GO'),('T-3H00','CREW TO PAD','--'),('T-2H40','CREW ABOARD','--'),('T-0H43','ARM 9 BACK','--'),('T-0H05','ARM 9 AWAY','--'),('T-0M50','INTERNAL PWR','--'),('T-0M08','IGNITION','--'),('T-0','LIFT-OFF','--')]),190)
def saat(ad,sa,dk):
    def f(d,e,k):
        d.ellipse([4,4,296,296],fill=(30,32,32));d.ellipse([18,18,282,282],fill=(234,230,214))
        for i in range(60): t=math.radians(6*i);r0=112 if i%5==0 else 122;d.line([150+r0*math.sin(t),150-r0*math.cos(t),150+128*math.sin(t),150-128*math.cos(t)],fill=(26,28,30),width=6 if i%5==0 else 2)
        for i in range(1,13): t=math.radians(30*i);d.text((150+92*math.sin(t),150-92*math.cos(t)),str(i),font=Fk(28),fill=(26,28,30),anchor='mm')
        for a_,L_,w in((30*sa+dk/2,62,11),(6*dk,100,7)): t=math.radians(a_);d.line([150-14*math.sin(t),150+14*math.cos(t),150+L_*math.sin(t),150-L_*math.cos(t)],fill=(20,22,24),width=w)
        d.ellipse([142,142,158,158],fill=(170,40,30));d.rectangle([90,176,210,206],fill=(234,230,214));d.text((150,190),ad,font=Fk(24),fill=(40,60,90),anchor='mm')
    return f
for i,(n_,sa,dk) in enumerate((('CAPE',6,12),('GMT',11,12),('SHIP',7,12))): cizim('saat%d'%i,i*304,812,300,300,KREM,saat(n_,sa,dk),70)
def tb(bas,alt,z,r,b=1.):
    def f(d,e,k): d.rectangle([6,6,794,194],outline=r,width=6);d.text((400,78 if alt else 100),bas,font=Fk(int(84*b)),fill=r,anchor='mm');d.text((400,150),alt,font=Fk(38),fill=r,anchor='mm')
    return f
cizim('t_oda',916,812,800,200,(40,62,84),tb('FIRING ROOM 1','CAPE HALCYON  LAUNCH CONTROL',None,(232,228,212)),150)
def cikis(d,e,k): d.text((200,75),'EXIT',font=Fk(110),fill=(170,255,190),anchor='mm');e.text((200,75),'EXIT',font=Fk(110),fill=250,anchor='mm')
cizim('t_cik',1720,812,400,150,(18,70,44),cikis,120)
def isim(L):
    def f(d,e,k): [ (d.rectangle([4,4+i*60,476,56+i*60],fill=(30,34,36)),d.text((240,30+i*60),s,font=Fk(34),fill=(234,230,214),anchor='mm')) for i,s in enumerate(L)]
    return f
ISIM=('PROPELLANT','GUIDANCE','PAD SYSTEMS','LIFE SUPPORT','TRACKING','TEST CONDUCTOR','FLIGHT SURGEON','LAUNCH DIRECTOR','WEATHER');cizim('isim',2124,812,480,540,(60,62,60),isim(ISIM),130)
def beyaz(d,e,k):                                                           # yazı tahtası: herkesin yazdığı bir şey
    T=(214,218,206);d.text((600,44),'POLL ORDER.  NOBODY SAYS "GO" BECAUSE THE OTHERS DID.',font=Fk(36),fill=T,anchor='mm');d.line([40,82,1160,82],fill=T,width=4)
    for i,s in enumerate(('1  PROPELLANT      8  TRACKING','2  GUIDANCE        9  WEATHER','3  PAD SYSTEMS    10  SURGEON','4  LIFE SUPPORT   11  CREW  (ask THEM)')): d.text((60,126+i*46),s,font=MONO(34),fill=T,anchor='lm')
    d.line([40,316,1160,316],fill=T,width=3);d.text((60,352),'If you are not sure, the word is "HOLD".',font=ELI(38),fill=(244,214,130),anchor='lm');d.text((60,404),'It has never cost anyone a life. The other word has.',font=ELI(38),fill=(244,214,130),anchor='lm');d.text((1130,404),'M.',font=ELI(38),fill=(244,214,130),anchor='rm')
ELI=lambda z:ImageFont.truetype(next(f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f)),z)
cizim('tahta',0,1116,1200,440,(38,66,54),beyaz,215)
def harita(d,e,k):
    d.rectangle([0,0,700,440],fill=(214,206,176));rk=np.random.default_rng(4);P=[(430+60*math.sin(i*.7)+14*rk.normal(),i*24) for i in range(20)];d.polygon(P+[(700,456),(700,0)],fill=(150,184,192));[d.line([0,y,700,y],fill=(190,182,152),width=1) for y in range(0,440,40)];[d.line([x,0,x,440],fill=(190,182,152),width=1) for x in range(0,700,40)]
    d.line([60,400,180,300,300,250,380,190],fill=(150,60,40),width=6);d.rectangle([340,160,400,220],outline=(170,40,30),width=5);d.text((370,140),'PAD',font=Fk(24),fill=(170,40,30),anchor='mm');d.rectangle([150,270,210,330],fill=(70,84,96));d.text((180,350),'YOU',font=Fk(22),fill=(40,50,60),anchor='mm');[d.arc([370-r,190-r,370+r,190+r],300,60,fill=(40,70,120),width=3) for r in(90,150,210,270)];d.text((560,400),'DOWNRANGE 072',font=Fk(22),fill=(40,70,120),anchor='mm')
cizim('harita',1204,1116,700,440,(214,206,176),harita,200)
def kagit(n_):
    def f(d,e,k):
        rk=np.random.default_rng(n_);d.rectangle([0,0,300,400],fill=(238,235,222));d.text((150,30),('CHECKLIST','LOG','MEMO','PROCEDURE 7')[n_%4],font=Fk(26),fill=(34,36,44),anchor='mm');[d.line([24,64+i*22,24+int(rk.integers(120,250)),64+i*22],fill=(84,88,100),width=3) for i in range(14)];[d.rectangle([262,58+i*22,276,72+i*22],outline=(84,88,100),width=2) for i in range(14)]
        if n_==2: d.ellipse([150,240,270,360],outline=(170,130,84),width=9)
        if n_==1: d.line([180,330,270,300],fill=(170,40,30),width=5);d.text((150,370),'who drew a duck here',font=ELI(20),fill=(40,60,130),anchor='mm')
    return f
for i,(x_,y_) in enumerate(((3128,1600),(2212,1356),(2516,1356),(2820,1356))): cizim('kagit%d'%i,x_,y_,300,400,(238,235,222),kagit(i),220)
def dosya(d,e,k):
    rk=np.random.default_rng(8);x=0
    while x<880: w=int(rk.integers(34,60));c=[(44,58,84),(120,40,34),(60,82,62),(40,42,44),(168,150,110),(196,190,174)][int(rk.integers(6))];d.rectangle([x,0,x+w-3,300],fill=c);d.rectangle([x+6,40,x+w-9,120],fill=(226,222,206));d.text((x+w/2,80),str(int(rk.integers(1,99))),font=Fk(18),fill=(40,40,44),anchor='mm');x+=w
cizim('dosya',3124,1288,880,300,(40,42,44),dosya,170)
# ------------------------------------------------ döşenen yüzeyler ve düz renkler
def yuzey(ad,x,y,w,h,t,p): A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=p;Y[ad]=(x,y,w,h)
n1=lambda h,w,s:gur(h,w,s,1.)[...,0];hal=np.float32((74,92,112))[None,None]*(1+.16*n1(600,600,1.)+.10*n1(600,600,2.2)+.04*n1(600,600,30))[...,None];hal[n1(600,600,1.3)>2.1]*=1.35;yuzey('hali',0,1580,600,600,hal,240)
tk=np.float32((206,216,218))[None,None]*(1+.03*n1(600,600,1.2))[...,None]*np.ones((600,600,1),'f');m_=n1(600,600,2.0)>1.75;tk[m_]*=.66;tk[n1(600,600,1.)>2.6]*=.6
for q_ in(slice(0,7),slice(593,600)): tk[q_]=tk[q_]*0+(168,176,178);tk[:,q_]=tk[:,q_]*0+(168,176,178)
tk[7:10]*=.72;tk[:,7:10]*=.72;yuzey('tavan',604,1580,600,600,tk,235)
dv=np.float32((160,182,192))[None,None]*(1+.025*n1(600,600,1.4)+.05*n1(600,600,60))[...,None]*np.ones((600,600,1),'f');dv[:,:4]*=.45;dv[:,4:8]*=1.12;dv[:,-4:]*=.7;yuzey('duvar',1208,1580,600,600,dv,190)
isk=np.zeros((200,600,3),'f')+(232,246,255);isk[:,::46]*=.86;isk[::50]*=.86;yuzey('isik',1812,1980,600,200,isk,4)
for i,(ad,c,p,as_) in enumerate((('sage',SAGE,140,.35),('sagek',(74,88,82),150,.4),('masa',(206,202,184),120,.12),('koyu',(46,50,50),150,.4),('siyah',(26,27,28),110,0),('celik',(156,158,154),95,.0),('kumas',(104,110,104),225,0),('kumasm',(66,86,104),225,0),('beyaz',(222,218,204),150,.1),('bej',(178,170,148),160,.2),('kirmizi',(158,36,28),110,.3),('sari',(214,164,40),130,.3),('ahsap',(142,104,66),170,0),('pirinc',(150,124,70),110,.1),('cop',(120,116,98),160,.1),('kahve',(52,32,20),30+60,0),('kehribar',(136,84,14),66,.1),('kahve_',(150,112,72),130,.1))):
    koy(ad,c,(i%8)*254,2190+(i//8)*254,250,250,p,as_,.05)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<60),60,A[:,:,3])
cv2.imwrite(K+'T_AO_Esya.png',A)
# ================================================ geometri
def don(a): c,s=math.cos(a),math.sin(a);return np.array(((c,-s,0),(s,c,0),(0,0,1.)))
def yer(fn,x,y,z=0.,a=0.,*k):
    n=len(V);fn(*k);D=don(a)
    for i in range(n,len(V)): p=D@np.array(V[i]);V[i]=(p[0]+x,p[1]+y,p[2]+z)
def res(ad,p): q(p,[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])                         # p: sol alt, sağ alt, sağ üst, sol üst (bakana göre)
def izgara(ad,o,u,v,L,H,adim,don_=True,dik=False):                                         # düz yüzey: adim boyunda kareler; normal = u x v
    o,u,v=(np.array(t,float) for t in(o,u,v));n=max(1,round(L/adim));m=max(1,round(H/(adim if not dik else H)));
    for i in range(n):
        for j in range(m):
            c=[o+u*L*(i+a)/n+v*H*(j+b)/m for a,b in((0,0),(1,0),(1,1),(0,1))];t=[(0,1),(1,1),(1,0),(0,0)];k=int(rr.integers(4)) if don_ else 0;q(c,[bol(ad,*w) for w in t[k:]+t[:k]])
HX,HY,ZT,KT=10.,13.,5.2,.54;XB=-3.6
izgara('hali',(XB,-HY,0),(1,0,0),(0,1,0),HX-XB,2*HY,.5);izgara('hali',(-HX,-HY,KT),(1,0,0),(0,1,0),HX+XB,2*HY,.5)
MER=((-4.3,-2.1),(2.1,4.3))                                                                # iki geçitte basamak
def onyuz(y0,y1): izgara('sagek',(XB,y0,0),(0,1,0),(0,0,1),y1-y0,KT,.6,False);ku((XB+.01,(y0+y1)/2,KT-.02),(.05,y1-y0,.045),'celik')
for y0,y1 in((-HY,-4.3),(-2.1,2.1),(4.3,HY)): onyuz(y0,y1)
for y0,y1 in MER:
    for i in range(3): z=KT-.18*(i+0);x=XB+.30*i;ku((x+.15,(y0+y1)/2,(z-.18)/2+.0),(.30,y1-y0,z-.18+.0001),'hali') if i<2 else None;ku((x+.30*(i<2)+.0,(y0+y1)/2,z-.18-.012),(.045,y1-y0,.03),'sari') if i<2 else None
    izgara('sagek',(XB,y0,KT-.18),(0,1,0),(0,0,1),y1-y0,.18,.6,False);ku((XB+.01,(y0+y1)/2,KT-.012),(.045,y1-y0,.03),'sari')
def korkuluk(P,z):
    for a_,b_ in zip(P,P[1:]):
        L=math.dist(a_,b_);n=max(1,round(L/1.5));[boru([(*a_,z+h),(*b_,z+h)],r,'celik',8) for h,r in((.98,.024),(.52,.014))]
        for i in range(n+1): p=np.array(a_)+(np.array(b_)-a_)*i/n;boru([(*p,z),(*p,z+.98)],.020,'celik',8)
for y0,y1 in((-HY+.1,-4.35),(-2.05,2.05),(4.35,HY-.1)): korkuluk([(XB-.08,y0),(XB-.08,y1)],KT)
# duvarlar: arka (kapılı), yanlar; pencere duvarı eğik camlı
izgara('duvar',(-HX,HY,0),(0,-1,0),(0,0,1),HY-.55,ZT,1.3,False);izgara('duvar',(-HX,-.55,0),(0,-1,0),(0,0,1),HY-.55,ZT,1.3,False);izgara('duvar',(-HX,.55,KT+2.2),(0,-1,0),(0,0,1),1.1,ZT-KT-2.2,1.3,False)
izgara('duvar',(HX,HY,0),(-1,0,0),(0,0,1),2*HX,ZT,1.25,False);izgara('duvar',(-HX,-HY,0),(1,0,0),(0,0,1),2*HX,ZT,1.25,False)
[ku((0,s*(HY-.02),z),(2*HX,.04,h),'koyu') for s in(1,-1) for z,h in((.06,.12),)];[ku((-HX+.02,s*(HY+.55)/2,KT+.06),(.04,HY-.55,.12),'koyu') for s in(1,-1)]
SB,SU,EG=.95,3.55,.55                                                                      # denizlik, üst, dışa eğim
izgara('duvar',(HX,-HY,0),(0,1,0),(0,0,1),2*HY,SB,.95,False);ku((HX-.02,0,SB+.02),(.34,2*HY,.05),'masa');izgara('duvar',(HX+EG,-HY,SU),(0,1,0),(0,0,1),2*HY,ZT-SU,.95,False)
V_=V;n0=len(V);N=9
for i in range(N+1):
    y=-HY+2*HY*i/N;w=.12 if 0<i<N else .30
    for s in(1,-1): q([(HX-.07,y-w/2,SB) if s>0 else (HX-.07,y+w/2,SB),(HX-.07,y+w/2,SB) if s>0 else (HX+.12,y+w/2,SB),(HX+EG-.07,y+w/2,SU) if s>0 else (HX+EG+.12,y+w/2,SU),(HX+EG-.07,y-w/2,SU) if s>0 else (HX+EG-.07,y+w/2,SU)][::-1 if s>0 else 1],[bol('beyaz',*t) for t in((0,1),(.2,1),(.2,0),(0,0))])
    q([(HX+.12,y-w/2,SB),(HX-.07,y-w/2,SB),(HX+EG-.07,y-w/2,SU),(HX+EG+.12,y-w/2,SU)],[bol('beyaz',*t) for t in((0,1),(.2,1),(.2,0),(0,0))])
[ku((HX+EG*(z-SB)/(SU-SB),0,z),(.20,2*HY,.09),'beyaz') for z in(SB+.05,SU-.04)];izgara('duvar',(HX-.02,HY,SB),(1,0,0),(0,0,1),EG+.05,ZT-SB,1.2,False);izgara('duvar',(HX+EG,-HY,SB),(-1,0,0),(0,0,1),EG+.05,ZT-SB,1.2,False)
# pencere üstü panolar, öne eğik
def asili(ad,y,w,z,h,x=HX+.36): b=.16;P=[(x-b,y+w/2,z),(x-b,y-w/2,z),(x,y-w/2,z+h),(x,y+w/2,z+h)];res(ad,P);ku((x+.10,y,z+h/2),(.16,w+.10,h+.10),'koyu')
asili('pano2',-7.6,2.5,3.62,1.45);asili('pano1',7.6,2.5,3.62,1.45);[asili('saat%d'%i,y,.86,3.86,.86) for i,y in enumerate((-4.4,-3.2,3.2))];asili('t_oda',4.9,2.2,4.0,.55)
# tavan, ışık bantları, menfez, borular
izgara('tavan',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX+EG,2*HY,.62)
for y in np.arange(-11,11.1,2.75):
    for x in(-7.6,-3.0,1.6,6.2): ku((x,y,ZT-.02),(3.3,.34,.05),'beyaz');res('isik',[(x-1.6,y+.13,ZT-.048),(x+1.6,y+.13,ZT-.048),(x+1.6,y-.13,ZT-.048),(x-1.6,y-.13,ZT-.048)][::1])
for x,y in((-5.3,-9.6),(-5.3,4.1),(3.9,-4.1),(3.9,9.6),(-.7,0.)): ku((x,y,ZT-.015),(.62,.62,.03),'beyaz');[ku((x,y-.24+.08*i,ZT-.036),(.52,.018,.02),'koyu') for i in range(7)]
tor((-HX+.2,HY-.55,4.35),(1,0,0),[(0,.42),(2*HX-1.2,.42)],'bej',20);[ku((x,HY-1.0,4.35),(.62,.08,.26),'beyaz') for x in(-7,-3.4,.2,3.8,7.)];[ku((x,HY-1.045,4.27+.05*i),(.54,.012,.012),'koyu') for x in(-7,-3.4,.2,3.8,7.) for i in range(4)];[tor((x,HY-.55,4.35),(1,0,0),[(0,.45),(.05,.45)],'celik',20) for x in np.arange(-8.8,8.9,2.2)]
# ------------------------------------------------ konsol: operatör -x tarafında oturur
def konsol(t,W=4.2):
    P=[(-.06,.76),(.24,1.27),(.66,1.27),(.66,0)];h=W/2
    n=6                                                                                    # eğik yüz: dokusu parçalı, ışığı köşeye yazılacak
    for i in range(n): a,b=i/n,(i+1)/n;q([(-.06,h-W*a,.76),(-.06,h-W*b,.76),(.24,h-W*b,1.27),(.24,h-W*a,1.27)],[bol('ist%d'%((t+int(a*3+1e-6))%2),*w) for w in((a*3-int(a*3+1e-6),1),((b*3-1e-6)%1,1),((b*3-1e-6)%1,0),(a*3-int(a*3+1e-6),0))])
    izgara('sage',(.24,-h,1.27),(1,0,0),(0,1,0),.42,W,.6,False);izgara('sage',(.66,-h,0),(0,1,0),(0,0,1),W,1.27,.6,False)
    for s in(1,-1):
        K_=[(-.10,0),(.66,0),(.66,1.27),(.24,1.27),(-.08,.74),(-.58,.74),(-.58,.69),(-.10,.66)]
        for tr in((0,1,2),(0,2,3),(0,3,4),(0,4,7),(7,4,5),(7,5,6)): p=[(K_[i][0],s*(h+.02),K_[i][1]) for i in tr];q(p if s<0 else p[::-1],[bol('sage',.2+K_[i][0]*.7,1-K_[i][1]*.7) for i in (tr if s<0 else tr[::-1])])
        ku((.27,s*(h+.02),.02),(.80,.05,.05),'koyu')
    ku((-.31,0,.715),(.54,W+.04,.045),'masa');ku((-.585,0,.715),(.018,W+.04,.05),'celik');izgara('sagek',(.02,h,0),(0,-1,0),(0,0,1),W,.70,.7,False);ku((.04,0,.05),(.05,W,.10),'siyah')
    for i in range(7): y=-h+.35+i*.58;[ku((.45,y,1.272),(.30,.40,.006),'sagek') if j<1 else ku((.33+.035*j,y,1.277),(.010,.38,.008),'siyah') for j in range(8)]
    for x_ in(700,1340,1980): y=h-W*x_/2800;D=np.array(((.507,0,-.862),(0,1,0),(.862,0,.507)));
    for g in range(3):                                                                     # kulaklığın kıvırcık kablosu: panelden masaya iner, deftere doğru kıvrılır
        y0=h-W*(g+.222)/3;P=[]
        for i in range(34): u=i/33;x=-.062-.05*u-.16*u*u;z=.775-.030*min(1,u*5);y=y0-.05*u-.20*u*u;P.append((x+.0075*math.cos(i*2.2),y+.0075*math.sin(i*2.2)*.5,z+.0075*(1+math.sin(i*2.2))-.008))
        boru(P,.0042,'siyah',4)
    [ku((-.32,h-W*x_,.7385+.001),(.06,.26,.002),'siyah') for x_ in()]
def telefon():
    ku((0,0,.045),(.20,.17,.09),'siyah');P=[(-.07,-.075,.09),(.10,-.075,.09),(.10,.075,.09),(-.07,.075,.09)];tor((-.03,0,.085),(-.25,0,1),[(0,.052),(.012,.050),(.014,.02,'beyaz')],'celik',18);tor((.055,-.12,.135),(0,1,0),[(0,.030),(.03,.034),(.055,.016),(.185,.016),(.21,.034),(.24,.030)],'siyah',12);boru([(.055,-.12,.12)]+[(.08+.02*math.sin(i*2.1),-.13-.012*i,.10-.018*i if i<5 else .012) for i in range(9)],.006,'siyah',5)
def sandalye(ad='kumas'):
    ku((0,0,.46),(.47,.48,.075),ad);ku((-.23,0,.74),(.06,.42,.36),ad,np.array(((.985,0,.174),(0,1,0),(-.174,0,.985))));boru([(-.10,0,.42),(-.27,0,.44),(-.285,0,.70)],.016,'celik',6);tor((0,0,.08),(0,0,1),[(0,.03),(.10,.03),(.10,.018),(.35,.018)],'celik',10)
    for i in range(5): t=2*math.pi*i/5+.3;c,s=math.cos(t),math.sin(t);boru([(0,0,.11),(.28*c,.28*s,.07)],.018,'koyu',6);tor((.29*c-.02*s,.29*s+.02*c,.030),(s,-c,0),[(0,.030),(.04,.030)],'siyah',10)
    for s in(1,-1): boru([(-.12,s*.24,.44),(-.14,s*.275,.64),(.14,s*.275,.66),(.12,s*.24,.44)],.011,'celik',6);ku((0,s*.275,.67),(.27,.05,.03),'siyah')
def kgt(n,x,y,z,a=0.): yer(lambda:res('kagit%d'%n,[(-.14,.105,0),(-.14,-.105,0),(.14,-.105,0),(.14,.105,0)]),x,y,z,a)
def klasor(x,y,z,a=0.): yer(lambda:(ku((0,.125,.008),(.30,.24,.016),'koyu'),ku((0,-.125,.008),(.30,.24,.016),'koyu'),ku((0,.12,.022),(.28,.21,.014),'beyaz'),ku((0,-.12,.020),(.28,.21,.010),'beyaz'),res('kagit3',[(-.139,.222,.0305),(-.139,.018,.0305),(.139,.018,.0305),(.139,.222,.0305)]),res('kagit0',[(-.139,-.018,.0265),(-.139,-.222,.0265),(.139,-.222,.0265),(.139,-.018,.0265)]),[boru([(o,-.012,.02),(o,-.006,.040),(o,.006,.040),(o,.012,.02)],.0025,'celik',4) for o in(-.09,0,.09)]),x,y,z,a)
def bardak(x,y,z): boru([(x,y-.040,z+.070),(x,y-.066,z+.062),(x,y-.066,z+.030),(x,y-.038,z+.020)],.006,'beyaz',5);ku((x-.0385,y+.006,z+.060),(.0012,.009,.038),(('kahve_' if 'kahve_' in Y else 'koyu')));tor((x,y,z),(0,0,1),[(0,.028,'beyaz'),(.085,.038,'beyaz'),(.085,.034,'beyaz'),(.070,.033,'kahve')],'beyaz',14)
def kul(x,y,z):                                                                      # kehribar cam küllük, içinde izmaritler (sahibin resmi)
    tor((x,y,z),(0,0,1),[(0,.058),(.012,.074),(.036,.080),(.040,.074),(.026,.060),(.012,.050,'koyu')],'kehribar',10);[boru([(x+.03*math.cos(a),y+.03*math.sin(a),z+.020),(x+.052*math.cos(a+1.1),y+.052*math.sin(a+1.1),z+.026+.006*(a%2))],.0042,('beyaz','sari')[int(a*3)%2],4) for a in(.3,1.5,2.4,3.9,5.2)]
def cop(x,y,z): tor((x,y,z),(0,0,1),[(0,.13),(.36,.17),(.36,.155,'siyah'),(.05,.12,'siyah')],'cop',16)
def kulaklik(x,y,z,a): yer(lambda:(boru([(.0,-.075,.02),(-.06,-.06,.025),(-.09,0,.028),(-.06,.06,.025),(0,.075,.02)],.006,'celik',5),tor((.0,-.075,.0),(0,0,1),[(0,.034),(.035,.034)],'siyah',12),tor((.0,.075,.0),(0,0,1),[(0,.034),(.035,.034)],'siyah',12),boru([(.02,.075,.02),(.08,.05,.03),(.10,.0,.03)],.004,'siyah',4)),x,y,z,a)
KON=[(5.2,y,0,i) for i,y in enumerate((-6.4,0.,6.4))]+[(.8,y,0,3+i) for i,y in enumerate((-6.4,0.,6.4))]+[(-6.3,y,KT,6+i) for i,y in enumerate((-6.4,0.,6.4))]
for x,y,z,i in KON:
    yer(lambda:konsol(i%2),x,y,z);MZ=z+.7385
    yer(telefon,x-.24,y-1.78,MZ-.001,math.pi*.96)
    for k,o in enumerate((-1.35,-.05,1.3)):
        if (i,k) in((1,1),(7,1),(3,2)): yer(lambda:sandalye('kumas'),x-1.55,y+o+.35,z,rr.uniform(-1.2,-.5))
        else: dx_,dy_,da_=rr.normal(0,.05),rr.normal(0,.06),rr.normal(0,.22);s_=0. if (i,k) in((1,0),(3,1)) else 1.;yer(lambda:sandalye(('kumas','kumasm')[(i+k)%2]),x-.98+dx_*s_,y+o+dy_*s_,z,da_*s_)      # iki sandalyede görevli oturur (A9ExpeditionFiring.cpp FiringSeat)
        w=(i*3+k)%5
        if w in(0,3): klasor(x-.34,y+o+.05,MZ,rr.normal(0,.10))
        elif w in(1,4): [kgt(int(rr.integers(4)),x-.36+rr.normal(0,.03),y+o+d_,MZ+.0015*(j+1),rr.normal(0,.16)) for j,d_ in enumerate((-.13,.12))]
        else: kgt(2,x-.35,y+o,MZ+.002,.12);kulaklik(x-.22,y+o+.35,MZ,rr.uniform(0,6))
        if (i+k)%3==0: bardak(x-.20,y+o-.32,MZ)
        if (i+k)%4==1: kul(x-.24,y+o+.42,MZ)
        ku((x-.40+rr.normal(0,.04),y+o-.20,MZ+.004),(.17,.008,.008),('sari','kirmizi')[(i+k)%2],don(rr.uniform(-1,1)))
    a_=i/9;x0_,y0_,w0_,h0_=Y['isim'];Y['ism']=(x0_+4,y0_+4+60*i,472,52);[res('ism',[(x+.225,y+.45,z+1.30),(x+.225,y-.45,z+1.30),(x+.245,y-.45,z+1.40),(x+.245,y+.45,z+1.40)])];ku((x+.262,y,z+1.345),(.03,.94,.13),'koyu')
    cop(x-.55,y+2.45*(1 if i%2 else -1),z)
# arka duvar: kapı, çıkış, tahta, harita, dolaplar, kahve
ku((-HX+.03,0,KT+1.10),(.05,1.06,2.18),'ahsap');[ku((-HX+.05,s*.60,KT+1.13),(.12,.10,2.28),'koyu') for s in(1,-1)];ku((-HX+.05,0,KT+2.25),(.12,1.30,.10),'koyu');tor((-HX+.055,-.42,KT+1.02),(1,0,0),[(0,.032),(.04,.014),(.06,.03),(.085,.022)],'pirinc',14);ku((-HX+.06,0,KT+.14),(.012,.90,.24),'pirinc')
def duv(ad,y,w,z,h,c='koyu'): ku((-HX+.03,y,z+h/2),(.05,w+.08,h+.08),c);res(ad,[(-HX+.057,y-w/2,z),(-HX+.057,y+w/2,z),(-HX+.057,y+w/2,z+h),(-HX+.057,y-w/2,z+h)])
duv('t_cik',0,.60,KT+2.42,.225);duv('tahta',-3.4,3.0,KT+.95,1.10,'ahsap');duv('harita',3.2,2.1,KT+1.0,1.32,'ahsap');ku((-HX+.10,-3.4,KT+.90),(.10,3.0,.025),'ahsap');[ku((-HX+.10,-4.2+.3*i,KT+.92),(.02,.08,.02),'beyaz') for i in range(3)]
def dolap(): ku((0,0,.67),(.62,.47,1.34),'sage');[(ku((.315,0,.17+.33*i),(.02,.43,.30),'sage'),ku((.332,0,.23+.33*i),(.02,.12,.02),'celik'),ku((.327,0,.29+.33*i),(.004,.10,.035),'beyaz')) for i in range(4)]
[yer(dolap,-HX+.34,-6.1-.5*i,KT) for i in range(4)];ku((-HX+.34,-6.85,KT+1.36),(.5,1.2,.02),'bej');res('dosya',[(-HX+.62,-7.45,KT+1.37),(-HX+.62,-6.25,KT+1.37),(-HX+.62,-6.25,KT+1.72),(-HX+.62,-7.45,KT+1.72)]);ku((-HX+.45,-6.85,KT+1.54),(.33,1.2,.34),'koyu')
ku((-HX+.45,6.7,KT+.74),(.75,2.2,.04),'masa');[ku((-HX+.12+.62*a,6.7+s*1.02,KT+.36),(.05,.05,.72),'celik') for a in(0,1) for s in(1,-1)];tor((-HX+.40,6.1,KT+.76),(0,0,1),[(0,.15),(.44,.15),(.46,.12),(.50,.04,'siyah')],'celik',20);tor((-HX+.56,6.1,KT+.84),(1,0,0),[(0,.012),(.05,.012)],'siyah',8);[bardak(-HX+.50+.09*(i%2),6.65+.09*(i//2),KT+.76) for i in range(5)];ku((-HX+.40,7.35,KT+.80),(.30,.36,.08),'beyaz');[tor((-HX+.36+.10*(i%2),7.24+.10*(i//2),KT+.85),(0,0,1),[(0,.035),(.012,.048),(.028,.040),(.030,.016)],'pirinc',12) for i in range(5)]
# yan duvar kitaplığı ve gözlem yeri: ziyaretçi sırası
for x in(-1.,1.2,3.4): ku((x,-HY+.20,.45),(2.0,.36,.90),'sage');[res('dosya',[(x+.94,-HY+.385,z),(x-.94,-HY+.385,z),(x-.94,-HY+.385,z+.32),(x+.94,-HY+.385,z+.32)]) for z in(.10,.48)];ku((x,-HY+.20,.92),(2.04,.40,.03),'masa')
for x in(-1.8,.0,1.8): ku((x,HY-.55,.44),(1.6,.42,.06),'kumasm');ku((x,HY-.33,.72),(1.6,.05,.42),'kumasm');[ku((x+s*.7,HY-.55,.21),(.05,.38,.42),'celik') for s in(1,-1)]
ku((HX-.55,-10.6,.38),(.7,.7,.76),'koyu');ku((HX-.62,-10.6,.80),(.42,.30,.06),'celik')
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F))
me=bpy.data.meshes.new('AO');bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_AO_Oda');me.from_pydata(V,[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('M_AO_Esya'));o=bpy.data.objects.new('SM_AO_Oda',me);bpy.context.scene.collection.objects.link(o)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free();[setattr(p,'use_smooth',False) for p in me.polygons]
bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/ao.blend')
json.dump([(float(x),float(y)) for y in np.arange(-11,11.1,2.75) for x in(-7.6,-3.0,1.6,6.2)],open('/tmp/t/ao_isik.json','w'))
