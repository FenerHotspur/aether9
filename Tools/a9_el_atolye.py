# ELEKTRİK ATÖLYESİ: Hangar B'nin batı yüzündeki kapıdan girilir (sahibin paketi, Paketler_2612/atolye_elektrik) -> Paket/Elektrik/T_EL_Esya.png + /tmp/t/el.blend
#   python3 Tools/a9_el_atolye.py;  python3 Tools/a9_oda_pisir.py el pisir     Oda 8,4 x 5,6 x 3,0 m; sıfır ortası. Kapı -X duvarında, y = +1,9. Tezgâhlar -Y yanında, dolaplar +X ve +Y yanında.
# Cihaz yüzleri a9_el_doku.py'de (paftalardan, yazıları bizim). Osiloskobun ışını ve ölçü aletinin ibresi ayrı parçadır, oyun yürütür.
b0=open('/home/claude/aether9/Tools/a9_br_bar.py',encoding='utf-8').read();i_=b0.index('# ---- kabuk')
exec(b0[:i_].replace("Paket/Bar/","Paket/Elektrik/").replace("T_BA_Esya","T_EL_Esya").replace("HX,HY,ZT=4.7,3.1,2.9","HX,HY,ZT=4.2,2.8,3.0"))
import importlib.util as iu_;sp_=iu_.spec_from_file_location('eld','/home/claude/aether9/Tools/a9_el_doku.py');eld=iu_.module_from_spec(sp_);sp_.loader.exec_module(eld)
rs=lambda t,w,h:cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA if t.shape[1]>w else cv2.INTER_CUBIC)
PAR=[]                                                                                 # (ad, resim, pürüz): atlasın alt yarısına sırayla dizilir
def ek(ad,t,p=120): PAR.append((ad,np.clip(t,0,255).astype('uint8'),p))
ek('osilo',rs(eld.osilo(),1000,855),105);OL=rs(eld.olcu(),640,964);[cv2.fillPoly(OL,[np.int32([(cx,cy),(cx+sx_*46,cy),(cx+sx_*20,cy+sy_*18),(cx,cy+sy_*46)])],(30,30,30)) for cx,sx_ in((0,1),(639,-1)) for cy,sy_ in((0,1),(963,-1))];op=np.full((964,640),92,'uint8');op[74:374,75:563]=66;ek('olcu',OL,op);ek('dolap',rs(eld.dolap(),640,1434),120)
k_=eld.kes('03_osiloskop',664,472,1232,848,640);cv2.rectangle(k_,(54,176),(161,243),(196,204,206),-1);I=eld.Yz(k_);[I(59,186+15*i,t,13,(40,42,44),'lm') for i,t in enumerate(('CAPE HALCYON','ELECTRICAL SHOP','SCOPE 1 OF 2','RETURN IT WARM'))];ek('osilo_yan',I.al())
k_=eld.kes('03_osiloskop',1369,472,1813,848,500);cv2.rectangle(k_,(326,232),(452,292),(40,38,36),-1);I=eld.Yz(k_);[I(389,244+16*i,t,13,(214,212,200)) for i,t in enumerate(('CAPE HALCYON','117 V  60 Hz  95 W','No. 68-0411'))];ek('osilo_arka',I.al())
o_=eld.kes('02_multimetre',1205,403,1708,1161,420);o_=eld.sil(o_,[(96,346,326,440)],7);cv2.rectangle(o_,(134,474),(282,552),(186,196,198),-1);I=eld.Yz(o_);I(208,492,'CALIBRATED',24,(30,32,34));I(208,518,'CAPE HALCYON',20,(30,32,34));I(208,540,'1969',20,(30,32,34));ek('olcu_arka',I.al(),92)
ek('dolap_yan',eld.kes('05_dolap',736,254,936,1232,200));ek('mese',rs(eld.kes('01_tezgah',1318,1046,1678,1294,1100),900,620),92)
def dose(t,W,H):                                                                       # küçük parçadan yamasız geniş yüzey: kaydırılıp yumuşak karıştırılır
    h,w=t.shape[:2];o=np.zeros((H,W,3),'f');s=np.zeros((H,W,1),'f');r=np.random.default_rng(4);kn=lambda n:np.minimum(np.arange(n),np.arange(n)[::-1])/(n*.35);ww=np.minimum(kn(w)[None,:],kn(h)[:,None]).clip(.001,1)[...,None]
    for y in range(-h//2,H,h//2):
        for x in range(-w//2,W,w//2):
            u=t[:,::-1] if r.random()<.5 else t;u=u[::-1] if r.random()<.5 else u;y0,x0,y1,x1=max(y,0),max(x,0),min(y+h,H),min(x+w,W)
            if y1>y0 and x1>x0: o[y0:y1,x0:x1]+=u[y0-y:y1-y,x0-x:x1-x]*ww[y0-y:y1-y,x0-x:x1-x];s[y0:y1,x0:x1]+=ww[y0-y:y1-y,x0-x:x1-x]
    return o/np.maximum(s,1e-3)
MZ=cv2.imread(eld.AS+'06_malzemeler.jpg');mz=lambda i,j,w,h,p=26:rs(MZ[j*644+p:(j+1)*644-p-8,i*644+p:(i+1)*644-p-8],w,h)
gb=cv2.imread(eld.AS+'05_dolap.jpg')[280:960,745:930];ek('kursuni',dose(gb,400,400),130);ek('su_yesil',mz(0,0,400,400,40));ek('alu',mz(1,0,400,240),80);ek('paspas',mz(1,1,400,240,30),225);ek('fildisi',mz(2,1,240,240),110);ek('pasli',mz(2,0,300,240,60),96);ek('meseu',mz(1,2,400,240,30),110);ek('beton2',np.float32(mz(0,1,400,240,60))*.95,215)
r=np.random.default_rng(12);t=np.zeros((508,1016,3),'f')                               # vinil karo: krem, tek tük kum rengi, damarlı (sahibin odası)
for j in range(4):
    for i in range(8): c=np.float32((150,172,182) if r.random()>.16 else (104,128,142));n_=cv2.GaussianBlur(r.normal(0,1,(127,127)).astype('f'),(0,0),sigmaX=1.1,sigmaY=9);n_/=n_.std();t[j*127:j*127+127,i*127:i*127+127]=(c*(1+.05*r.normal()))[None,None]*(1-.16*np.clip(n_-.9,0,2)[...,None]);t[j*127:j*127+2]*=.55;t[:,i*127:i*127+2]*=.55
ek('vinil',t*(1-(np.clip(ncd(508,1016,46)-.4,0,2)*.10+np.clip(ncd(508,1016,9)-1.1,0,2)*.13))[...,None],112)
bl=np.float32((176,186,186))[None,None]*(1+.05*ncd(508,508,60)+.035*ncd(508,508,1.3)+.03*ncd(508,508,8))[...,None]      # boyalı briket: 40 x 20 cm
for j in range(4):
    y=j*127;bl[y:y+5]*=.72;bl[y+5:y+7]*=1.08
    for i in range(3): x=(i*254+(127 if j%2 else 0))%508;bl[y:y+127,x:x+5]*=.74
yuzey('briket',2,446,508,508,bl,205)
I=eld.Yz(np.full((330,1000,3),(98,138,168),'uint8'));[I.d.ellipse([x-3,y-3,x+3,y+3],fill=(74,56,38)) for x in range(12,1000,20) for y in range(10,330,20)];ek('delikli',I.al()*(1+.05*ncd(330,1000,30)+.02*ncd(330,1000,1.5))[...,None],205)
# ---- raf modülleri: 482 mm genişlik; yüz çizilir, düğme, gösterge ve sap üç boyutludur
MH={}
def modul(ad,h,bas,fn):
    t=np.float32((178,186,184))[None,None]*(1+.04*ncd(h,520,40)+.02*ncd(h,520,1.4))[...,None]*np.ones((h,520,1),'f');r=np.random.default_rng(len(bas)*7+h)
    for _ in range(26): a,b_=int(r.integers(520)),int(r.integers(h));cv2.line(t,(a,b_),(a+int(r.integers(-26,26)),b_+int(r.integers(-9,9))),(150,152,148) if r.random()<.7 else (206,210,208),1,cv2.LINE_AA)
    for a in(12,508):
        for b_ in(14,h-14): cv2.circle(t,(a,b_),6,(120,126,128),-1,cv2.LINE_AA);cv2.line(t,(a-4,b_),(a+4,b_),(50,52,54),1,cv2.LINE_AA)
    t[:2]*=.6;t[-2:]*=.55;I=eld.Yz(np.clip(t,0,255).astype('uint8'));bas and I(260,16,bas,19);fn(I);ek(ad,I.al());MH[ad]=h
def m_guc(I): [I(110+150*i,146,t,15) for i,t in enumerate(('VOLTS DC','AMPERES','RIPPLE mV'))];I(68,196,'28 V BUS',16,eld.KR);[I(150+70*i,196,t,13) for i,t in enumerate(('COARSE','FINE','LIMIT','XFER','SENSE'))]
def m_yama(I):
    for j in range(4):
        for i in range(12): x,y_=64+36*i,52+38*j;I.d.ellipse([x-10,y_-10,x+10,y_+10],fill=(82,84,84));I.d.ellipse([x-6,y_-6,x+6,y_+6],fill=(16,16,18))
    [I(38,52+38*j,t,13) for j,t in enumerate('ABCD')];[I(64+36*i,34,str(i+1),11) for i in range(12)]
def m_dugme(I): [I(70+76*(i%6),42+62*(i//6),t,13) for i,t in enumerate(('GAIN','BAL','ZERO','SPAN','DAMP','TEST','INPUT','FILTER','PHASE','SYNC','LEVEL','CAL'))]
def m_kayit(I): I.d.rectangle([60,34,300,170],fill=(236,234,220));[I.d.line([60,34+8*i,300,34+8*i],fill=(168,196,188)) for i in range(17)];I.d.line([(60+2*i,102+(18 if (i//9)%4 else 34)*math.sin(i*.7)*(1 if i%40<14 else .15)) for i in range(120)],fill=(170,40,34),width=2);I(400,60,'STRIP RECORDER',17);I(400,84,'1 IN / MIN',14);I(400,150,'PEN LIFT',13)
def m_sigorta(I): [(I.d.rounded_rectangle([44+54*i,40,82+54*i,98],4,fill=(34,34,34)),I(63+54*i,111,('5 A','5 A','10 A','10 A','15 A','20 A','20 A','SPARE')[i],12)) for i in range(8)]
def m_bos(I): [I.d.rounded_rectangle([90+176*k,34+14*i,250+176*k,41+14*i],3,fill=(60,64,64)) for i in range(6) for k in(0,1)]
modul('m_guc',210,'POWER SUPPLY  No. 3',m_guc);modul('m_yama',196,'PATCH FIELD  E-2',m_yama);modul('m_dugme',150,'SIGNAL CONDITIONER',m_dugme);modul('m_kayit',190,'',m_kayit);modul('m_sigorta',126,'BRANCH FUSES',m_sigorta);modul('m_bos',140,'BLOWER',m_bos)
def yazili(ad,w,h,z,fn,p=150): I=eld.Yz((np.float32(z[::-1])*(1+.03*ncd(h,w,20))[...,None]*np.ones((h,w,1),'f')).clip(0,255).astype('uint8'));fn(I);ek(ad,I.al(),p)
yazili('raf_ad',420,36,(26,28,28),lambda I:I(210,18,'ELECTRICAL MAINTENANCE   RACK E-2',23,(224,222,210)),110)
def defter_(I):
    I.d.line([300,0,300,380],fill=(140,130,110),width=4);[I.d.line([16+300*k,50+24*i,284+300*k,50+24*i],fill=(176,196,206)) for i in range(13) for k in(0,1)];k=(46,54,110)
    [I(20,40+24*i,t,20,k,'lm',eld.GR) for i,t in enumerate(('Jul 9   Rack E-2 hums. Not in key.','Jul 10  Hum found. It was Bill.','Jul 11  400 Hz inverter, good.','Jul 12  Scope 2 lent to Medical.','Jul 13  They want to see his heart.','Jul 14  Scope 2 back. Heart fine.','Jul 15  Swept. Checked the 28 V bus.','        Checked it again.'))]
    [I(320,40+24*i,t,20,k,'lm',eld.GR) for i,t in enumerate(('Jul 16  09:32. Everything worked.','        Sat down on the floor.','','To do:','  fuse, bench 2','  ring my mother'))]
yazili('gunluk',600,380,(236,230,206),defter_,215)
def sema(I): [I.d.line(p,fill=(50,54,60),width=2) for p in([20,60,380,60],[60,60,60,220],[140,60,140,220],[220,60,220,220],[300,60,300,220],[20,220,380,220])];[I.d.rectangle([x-16,120,x+16,150],outline=(50,54,60),width=2) for x in(60,140,220,300)];I(200,24,'28 V DC BUS, BENCH FEED',20);I(330,250,'68-E-04  REV C',15);I(80,250,'FUSE BEFORE YOU THINK',15,eld.KR)
yazili('sema',400,270,(232,232,222),sema,215)
yazili('etiket',300,110,(214,208,188),lambda I:(I.d.rectangle([4,4,295,105],outline=(150,40,34),width=4),I(150,34,'ONE HAND IN YOUR POCKET',22,eld.KR),I(150,72,'IF IT CAN BE LIVE, IT IS',20)),140)
def kad_(I):
    [I.d.line([(75+a*math.sin(t),100-a*math.cos(t)),(75+b*math.sin(t),100-b*math.cos(t))],fill=(30,32,34),width=2 if i%5==0 else 1) for i in range(21) for t in(-.87+.087*i,) for a,b in((62,72 if i%5==0 else 67),)];I.d.arc([13,38,137,162],-140,-40,fill=(30,32,34),width=2);[I(75+50*math.sin(t),100-50*math.cos(t),str(v),14) for v,t in((0,-.80),(5,0),(10,.80))]
yazili('kadran',150,150,(236,236,226),kad_,70)
# ---- dizme
A=np.vstack([A[:2048],np.full((2048,4096,4),(120,124,120,150),A.dtype)]);PAR.sort(key=lambda e:-e[1].shape[0]);sx=0;sy=2050;RF=[]
BOS=[[0,2050,4096,2046]]                                                               # boş dikdörtgenler; her parça en az artık bırakana girer
for ad,t,p in PAR:
    h,w=t.shape[:2];c=[(min(b[2]-w-4,b[3]-h-4),i) for i,b in enumerate(BOS) if b[2]>=w+4 and b[3]>=h+4]
    if not c: raise SystemExit('atlas doldu: %s %dx%d'%(ad,w,h))
    x,y,bw,bh=BOS.pop(min(c)[1]);A[y:y+h,x:x+w,:3]=t;A[y:y+h,x:x+w,3]=p;Y[ad]=(x,y,w,h)
    if bw-w<bh-h: BOS+=[[x+w+4,y,bw-w-4,h+4],[x,y+h+4,bw,bh-h-4]]
    else: BOS+=[[x+w+4,y,bw-w-4,bh],[x,y+h+4,w+4,bh-h-4]]
A[2048:,:,3]=np.where((A[2048:,:,3]>40)&(A[2048:,:,3]<62),62,A[2048:,:,3]);cv2.imwrite(K+'T_EL_Esya.png',A)
exec(b0[i_:b0.index("dose_('karo'")])
exec(h0[h0.index('exec(k0[k0.index("def don(a)")'):h0.index("dose_('terra'")])
def bol(ad,a,b,k=2): x,y,w,h=Y.get(ad) or Y[dict(kehribar='pirinc').get(ad,'koyu')];return((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/4096)
# ================================================ kabuk
YER={};KY=1.9
dose_('vinil',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,2.44,1.22);izgara('beton2',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,1.4)
def duv(o,u,L,z0=0,z1=ZT): dose_('briket',np.array(o,float)+(0,0,z0),u,(0,0,1),L,z1-z0,.8,.8)
duv((-HX,-HY,0),(1,0,0),2*HX);duv((HX,HY,0),(-1,0,0),2*HX);duv((HX,-HY,0),(0,1,0),2*HY);duv((-HX,HY,0),(0,-1,0),HY-KY-.5);duv((-HX,KY-.5,0),(0,-1,0),HY+KY-.5);duv((-HX,KY+.5,0),(0,-1,0),1.,2.12)
for a,b_,L in(((0,-HY+.008,.05),(2*HX,.016,.10),0),((0,HY-.008,.05),(2*HX,.016,.10),0),((HX-.008,0,.05),(.016,2*HY,.10),0),((-HX+.008,(-HY+KY-.5)/2,.05),(.016,HY+KY-.5,.10),0)): ku(a,b_,'siyah')
ku((-HX-.03,KY,1.05),(.05,1.0,2.10),'kursuni');[ku((-HX+.01,KY+s*.53,1.07),(.10,.07,2.14),'kursuni') for s in(-1,1)];ku((-HX+.01,KY,2.15),(.10,1.13,.07),'kursuni');tor((-HX+.0,KY-.40,1.02),(1,0,0),[(0,.032),(.03,.030),(.05,.012),(.055,.026),(.09,.026),(.10,.002)],'pirinc',14);ku((-HX+.002,KY,.16),(.012,.9,.24),'alu')
# ================================================ parçalar; hepsinin yüzü -Y'ye bakar
def yuz(ad,w,h,y=0.,z=0.,x=0.): q([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
def dugme(x,z,r_,y=0.,L=.022,c='siyah',n=14): tor((x,y,z),(0,-1,0),[(0,r_*1.12,c),(L*.25,r_*1.10,c),(L*.27,r_*.92,c),(L*.92,r_*.86,c),(L,r_*.74,'gri'),(L*1.02,.0005,'gri')],c,n)
def gosterge(x,z,r_,y=0.): tor((x,y,z),(0,-1,0),[(0,r_),(.014,r_),(.016,r_*.86,'beyaz'),(.0145,.0005,'beyaz')],'siyah',20);yuz('kadran',r_*1.2,r_*1.2,y-.0163,z-r_*.6,x);ku((x-r_*.24,y-.0172,z+r_*.12),(r_*.9,.0008,.0016),'kirmizi',np.array(((.8,0,-.6),(0,1,0),(.6,0,.8))));ku((x,y-.017,z-r_*.62),(r_*.9,.003,r_*.42),'siyah')
def sap(x,z,h,y=0.): tor((x,y-.035,z-h/2-.006),(0,0,1),[(0,.0004),(0,.0065),(h+.012,.0065),(h+.012,.0004)],'alu',8);[ku((x,y-.016,z+s*h/2),(.011,.034,.011),'alu') for s in(-1,1)]
MOD=dict(m_guc=[('g',110,88,44),('g',260,88,44),('g',410,88,44)]+[('d',150+70*i,176,11) for i in range(5)]+[('l',68,170,8)],m_yama=[],m_dugme=[('d',70+76*(i%6),66+62*(i//6),15) for i in range(12)],m_kayit=[('d',400,122,18)],m_sigorta=[('k',63+54*i,69,0) for i in range(8)],m_bos=[])
KBL=[]
def raf(L,ad='raf_ad'):
    W=.56;D=.62;H=2.02
    for s in(-1,1): ku((s*(W/2-.017),D/2,H/2+.05),(.034,D,H),'su_yesil')
    ku((0,D/2,H+.045),(W,D,.05),'su_yesil');ku((0,D-.012,H/2+.05),(W-.07,.02,H),'su_yesil');ku((0,D/2,.05),(W,D-.03,.10),'siyah');yuz(ad,.44,.038,-.002,H+.026)
    z=H+.01
    for m in L:
        h=MH[m]*.482/520;z-=h
        if m=='bosluk': continue
        yuz(m,.482,h,-.006,z);ku((0,.013,z+h/2),(.486,.024,h-.004),'gri');fx=lambda x:(x-260)*.482/520;fz=lambda y:z+h-y*.482/520;[sap(s*.226,z+h/2,min(.12,h-.05),-.006) for s in(-1,1)]
        for t,x,y,r_ in MOD[m]:
            if t=='g': gosterge(fx(x),fz(y),r_*.482/520,-.006)
            elif t=='d': dugme(fx(x),fz(y),r_*.482/520,-.006)
            elif t=='l': tor((fx(x),-.006,fz(y)),(0,-1,0),[(0,.010,'celik'),(.004,.010,'celik'),(.005,.008),(.012,.006),(.015,.001)],'isik',10)
            else: ku((fx(x),-.012,fz(y)+.004),(.018,.02,.022),'siyah')
        if m=='m_yama':
            r=np.random.default_rng(int(z*1000))
            for k in range(7): a,b_=int(r.integers(12)),int(r.integers(12));j0,j1=int(r.integers(4)),int(r.integers(4));p0=(fx(64+36*a),-.02,fz(52+38*j0));p1=(fx(64+36*b_),-.02,fz(52+38*j1));s_=.10+.05*r.random();c=('kirmizi','siyah','sari_','gri')[k%4] if 'sari_' in Y else ('kirmizi','siyah','gri')[k%3];boru([p0]+[(p0[0]+(p1[0]-p0[0])*u,-.05-.012*math.sin(math.pi*u),p0[2]+(p1[2]-p0[2])*u-s_*(1-(2*u-1)**4)) for u in np.linspace(0,1,11)]+[p1],.0033,c,5);[tor((p[0],-.004,p[2]),(0,-1,0),[(0,.006),(.02,.006),(.024,.003)],c,8) for p in(p0,p1)]
    if z>.14: ku((0,.012,(z+.10)/2),(.486,.02,z-.104),'su_yesil')
def osiloskop(sayi=0):
    W,H,D=.300,.256,.392;f=.022;ku((0,D/2,f+H/2),(W-.006,D-.02,H-.006),'su_yesil')
    yuz('osilo',W,H,0,f);q([(W/2,.006,f),(W/2,D,f),(W/2,D,f+H),(W/2,.006,f+H)],[bol('osilo_yan',*t) for t in((0,1),(1,1),(1,0),(0,0))]);q([(-W/2,D,f),(-W/2,.006,f),(-W/2,.006,f+H),(-W/2,D,f+H)],[bol('osilo_yan',*t) for t in((1,1),(0,1),(0,0),(1,0))])
    q([(W/2,D,f),(-W/2,D,f),(-W/2,D,f+H),(W/2,D,f+H)],[bol('osilo_arka',*t) for t in((0,1),(1,1),(1,0),(0,0))]);[ku((s*(W/2-.001),.012,f+H/2),(.006,.026,H),'alu') for s in(-1,1)];[ku((0,.012,z),(W,.026,.006),'alu') for z in(f+.002,f+H-.002)]
    [tor((s*.115,y,0),(0,0,1),[(0,.013),(f,.016)],'siyah',10) for s in(-1,1) for y in(.05,D-.05)]
    fx=lambda x:(x-550)*W/1100;fz=lambda y:f+H-y*H/940
    for x,y,r_ in((160,690,56),(431,690,56),(727,690,59),(953,690,53),(727,152,46),(727,344,48),(951,344,61)): dugme(fx(x),fz(y),r_*W/1100*.93,-.001,.020)
    for x in(162,432,726,953): tor((fx(x),0,fz(842)),(0,-1,0),[(0,.0105),(.004,.0105),(.005,.0075),(.018,.0075),(.018,.005,'siyah')],'celik',12)
    cx,cz=fx(351),fz(320);[ku((cx,-.004,cz+s*.0475),(.128,.010,.007),'gri') for s in(-1,1)];[ku((cx+s*.0605,-.004,cz),(.007,.010,.102),'gri') for s in(-1,1)]
    boru([(0,.10,f+H),(0,.125,f+H+.055),(0,D-.125,f+H+.055),(0,D-.10,f+H)],.009,'alu',7);boru([(0,.135,f+H+.055),(0,D-.135,f+H+.055)],.014,'siyah',9)
def olcualet():
    W,H,D=.135,.2035,.077;ku((0,D/2,H/2),(W-.002,D-.016,H-.002),'siyah');yuz('olcu',W,H,0,0);q([(W/2,D,0),(-W/2,D,0),(-W/2,D,H),(W/2,D,H)],[bol('olcu_arka',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    fx=lambda x:(x-450)*W/900;fz=lambda y:H-y*H/1356;dugme(fx(447),fz(1028),.0165,0,.013);ku((fx(465),-.0145,fz(985)),(.0022,.002,.011),'beyaz',np.array(((.93,0,.37),(0,1,0),(-.37,0,.93))));[dugme(fx(x),fz(1034),.0085,0,.012) for x in(152,740)];[dugme(fx(x),fz(830),.0055,0,.008) for x in(156,741)]
    [ku((fx(449),-.003,fz(s)),(.107,.007,.0045),'siyah') for s in(96,532)];boru([(s*(W/2+.003),D/2,H*.80) if k==0 else (s*(W/2+.003),D/2,H+.045) for s,k in((-1,0),(-1,1),(1,1),(1,0))],.0045,'siyah',6)
    for x,c in((107,'siyah'),(234,'kirmizi')): tor((fx(x),0,fz(1256)),(0,-1,0),[(0,.0045),(.022,.0045),(.028,.003)],c,8)
def kablo(P,c='siyah',r_=.003): boru(P,r_,c,5)
def tezgah(cek=1):
    W,D,H=2.4,.85,.92;ku((0,D/2,H-.037),(W-.002,D-.002,.070),'meseu')
    for i in range(2): q([(-W/2+W/2*i,0,H+.002),(W/2*i,0,H+.002),(W/2*i,D,H+.002),(-W/2+W/2*i,D,H+.002)],[bol('mese',*t) for t in(((0,1),(1,1),(1,0),(0,0)) if i==0 else ((1,0),(0,0),(0,1),(1,1)))]);q([(-W/2+W/2*i,-.0015,H-.07),(W/2*i,-.0015,H-.07),(W/2*i,-.0015,H+.002),(-W/2+W/2*i,-.0015,H+.002)],[bol('mese',*t) for t in((0,.14),(1,.14),(1,0),(0,0))])
    for sx_ in(-1,1):
        for y in(.09,D-.09): ku((sx_*(W/2-.14),y,(H-.07)/2),(.09,.09,H-.07),'kursuni');ku((sx_*(W/2-.14),y,.006),(.14,.14,.012),'pasli')
        ku((sx_*(W/2-.14),D/2,.80),(.05,D-.2,.09),'kursuni');ku((sx_*(W/2-.24),.045,.76),(.18,.012,.14),'kursuni');[tor((sx_*(W/2-.14-a),.038,b_),(0,-1,0),[(0,.011),(.008,.011),(.009,.001)],'pasli',6) for a,b_ in((0,.80),(0,.72),(.12,.80))]
    ku((0,D/2,.30),(W-.3,D-.1,.03),'kursuni');ku((0,.055,.80),(W-.3,.03,.08),'kursuni');ku((0,D+.012,H+.06),(W,.024,.20),'kursuni')
    for i in range(2*cek): x=-.42+.84*i;ku((x,.33,.70),(.80,.58,.19),'kursuni');ku((x,.035,.70),(.76,.014,.165),'kursuni');boru([(x-.10,.028,.70),(x-.10,-.008,.70),(x+.10,-.008,.70),(x+.10,.028,.70)],.008,'alu',7);res('raf_ad',[(x-.15,.0275,.745),(x+.15,.0275,.745),(x+.15,.0275,.771),(x-.15,.0275,.771)])
def dagitim():
    W,H,D,f=.892,2.0,.42,.11;ku((0,D/2,f+H/2),(W-.004,D-.016,H-.002),'kursuni');yuz('dolap',W,H,-.001,f);[q([(s*W/2,y0,f),(s*W/2,y1,f),(s*W/2,y1,f+H),(s*W/2,y0,f+H)],[bol('dolap_yan',*t) for t in((0,1),(1,1),(1,0),(0,0))]) for s,y0,y1 in((1,0,D),(-1,D,0))]
    [ku((s*.38,D/2,f/2),(.12,D+.06,f),'kursuni') for s in(-1,1)];[tor((s*.40,y,f+H),(0,0,1),[(0,.018),(.02,.018),(.03,.008)],'alu',8) for s in(-1,1) for y in(.06,D-.06)]
    fx=lambda x:(x-400)*W/800;fz=lambda y:f+H-y*H/1792
    for x in(144,298,502,656): gosterge(fx(x),fz(174),.070,-.001)
    for x in(341,455): tor((fx(x),0,fz(893)),(0,-1,0),[(0,.030),(.018,.026),(.03,.016)],'alu',12);ku((fx(x),-.034,fz(955)),(.026,.012,.15),'alu')
    for x in(500,654): dugme(fx(x),fz(335),.026,0,.03)
    for x in(134,217,301): dugme(fx(x),fz(438),.022,0,.022);boru([(fx(x),0,fz(338)),(fx(x),-.03,fz(330))],.006,'alu',6)
    for b_ in(566,700):
        for i in range(6):
            for o in(0,360): ku((fx(118+40.5*i+o),-.008,fz(b_)+(.008 if b_>600 else 0)),(.030,.016,.045),'fildisi' if b_<600 and i not in(2,3) else 'siyah')
def anahtar_(x,z,L,y=0.): ku((x,y-.006,z-L/2),(.014,.007,L*.8),'alu');tor((x,y-.002,z),(0,-1,0),[(0,.013),(.009,.013)],'alu',10);ku((x,y-.006,z-L+.012),(.034,.009,.026),'alu')
def tornavida(x,z,c,y=0.): tor((x,y-.02,z),(0,0,-1),[(0,.004,c),(.004,.013,c),(.075,.014,c),(.09,.007,c),(.092,.0035,'alu'),(.20,.0035,'alu'),(.202,.0005,'alu')],c,8)
def pense(x,z,c,y=0.): [boru([(x+s*.002,y-.012,z-.055),(x+s*.022,y-.012,z-.10),(x+s*.018,y-.012,z-.17)],.0065,c,6) for s in(-1,1)];ku((x,y-.012,z-.03),(.022,.010,.06),'alu')
def halka(x,z,R_,c,y=0.,n=4,r_=.005): [boru([(x+(R_+.006*k)*math.cos(a),y-.012-.006*(k%2),z-R_+(R_+.006*k)*math.sin(a)) for a in np.linspace(0,2*math.pi,19)],r_,c,5) for k in range(n)]
def pano_():
    W,H=2.4,.79;ku((0,.012,H/2),(W+.02,.02,H+.02),'meseu');yuz('delikli',W,H,0,0)
    halka(-1.06,.74,.09,'siyah');pense(-.82,.72,'kirmizi');tor((-.66,-.016,.40),(0,0,1),[(0,.013,'sari_'),(.14,.012,'sari_'),(.15,.008),(.27,.008)],'meseu',8);ku((-.66,-.016,.69),(.11,.026,.028),'alu')
    [anahtar_(-.48+.105*i,.72-.01*i,.17+.028*i) for i in range(5)];[tornavida(-1.02+.075*i,.34,('kirmizi','siyah','sari_','kirmizi','siyah')[i]) for i in range(5)];ku((-.87,-.02,.265),(.46,.03,.012),'kursuni')
    [pense(-.30+.12*i,.34,('sari_','kirmizi','siyah')[i]) for i in range(3)];halka(.98,.75,.115,'siyah',n=6,r_=.006);halka(.68,.72,.07,'kirmizi');res('etiket',[(.10,-.004,.14),(.40,-.004,.14),(.40,-.004,.25),(.10,-.004,.25)]);res('sema',[(.52,-.004,.06),(.86,-.004,.06),(.86,-.004,.29),(.52,-.004,.29)])
    [ (ku((1.02+.10*(i-.5),-.045,.10),(.095,.09,.012),'kursuni'),ku((1.02+.10*(i-.5),-.088,.125),(.095,.006,.05),'kursuni')) for i in range(2)]
def kutucuk(x,y,z,ic,r):
    ku((x,y,z+.004),(.135,.20,.008),'kursuni');[ku((x+s*.066,y,z+.045),(.005,.20,.082),'kursuni') for s in(-1,1)];ku((x,y+.098,z+.05),(.135,.005,.095),'kursuni');ku((x,y-.098,z+.03),(.135,.005,.055),'kursuni')
    for _ in range(9): a=r.uniform(0,6.28);tor((x+r.uniform(-.045,.045),y+r.uniform(-.07,.07),z+.016+r.uniform(0,.012)),(math.cos(a),math.sin(a),.2),[(0,.010),(.008,.010),(.009,.006),(.028,.006),(.029,.001)],ic,6)
def tabure(): tor((0,0,.60),(0,0,1),[(0,.17,'siyah'),(.035,.175,'siyah'),(.045,.165,'siyah'),(.047,.001,'siyah')],'siyah',22);[boru([(.10*math.cos(a),.10*math.sin(a),.60),(.20*math.cos(a),.20*math.sin(a),0)],.012,'kursuni',7) for a in(.78,2.36,3.93,5.5)];boru([(.165*math.cos(a),.165*math.sin(a),.24) for a in np.linspace(0,2*math.pi,17)],.008,'kursuni',6)
# ================================================ yerleşim
TB=-HY+.035;PX=math.pi                                                                 # tezgâhların arkası; yüzleri +Y'ye bakar
for i,x in enumerate((-.75,1.655)): yer(lambda:tezgah(1),x,TB+.85,0,PX)
yer(pano_,.45,-HY+.03,1.34,PX);ZM=.92
def koyk(fn,x,y,a,ad=None,z=ZM): yer(fn,x,y,z,PX+a);ad and YER.__setitem__(ad,(x,y,z,a))
koyk(osiloskop,.10,-2.05,.10,'osilo');koyk(olcualet,.62,-2.13,-.16,'olcu');koyk(osiloskop,2.25,-2.10,-.22,'osilo2');koyk(olcualet,-.36,-2.22,.30)
kablo([(.60,-2.02,.955),(.56,-1.92,.926),(.42,-1.90,.924),(.30,-1.98,.924),(.20,-2.0,.95),(.177,-2.03,.965)],'kirmizi');kablo([(.64,-2.02,.955),(.70,-1.93,.925),(.95,-1.94,.924),(1.18,-1.99,.924)],'siyah')
def acikdefter(): ku((0,.13,.006),(.44,.28,.012),'yesil' if 'yesil' in Y else 'koyu');q([(-.21,0,.0135),(.21,0,.0135),(.21,.266,.0135),(-.21,.266,.0135)],[bol('gunluk',*t) for t in((0,1),(1,1),(1,0),(0,0))])
yer(acikdefter,-.86,-1.98,ZM,PX+.08);yer(lambda:q([(-.15,0,.001),(.15,0,.001),(.15,.2,.001),(-.15,.2,.001)],[bol('sema',*t) for t in((0,1),(1,1),(1,0),(0,0))]),1.38,-2.02,ZM,PX-.22);bardak(-1.20,-2.10,ZM)
r=np.random.default_rng(6);[kutucuk(2.62+.02+.0*i,-2.44+0*i,ZM+.1*i,'pirinc',r) if 0 else None for i in range(2)];[yer(lambda i=i:kutucuk(0,0,0,('pirinc','alu','pirinc')[i],r),1.02+.145*i,-2.50,ZM,PX) for i in range(3)]
tor((1.72,-2.16,ZM),(0,0,1),[(0,.032,'yesil_' if 'yesil_' in Y else 'gri'),(.004,.032),(.005,.022,'alu'),(.044,.022,'alu'),(.045,.032),(.049,.032),(.050,.006)],'gri',18);yer(lambda:pense(0,.17,'sari_'),1.66,-1.98,ZM+.012,0) if 0 else None
[boru([(-1.55+.075*math.cos(a)+.004*k,-2.08+.075*math.sin(a),ZM+.006+.007*k) for a in np.linspace(0,6.28,19)],.0045,'siyah',5) for k in range(4)]
yer(tabure,.28,-1.42,0,.4);yer(tabure,2.0,-1.35,0,1.1);ku((.45,-1.48,.008),(3.2,.02,.0),'siyah') if 0 else None
q([(-1.35,-1.86,.012),(1.65,-1.86,.012),(1.65,-1.02,.012),(-1.35,-1.02,.012)],[bol('paspas',*t) for t in((0,1),(1,1),(1,0),(0,0))]);ku((.15,-1.44,.006),(3.0,.84,.0105),'siyah')
for x,w,h in((-1.35,.42,.30),(-.80,.36,.24),(1.35,.44,.34),(1.86,.34,.22)): ku((x,-2.35,.315+h/2),(w,.36,h),'mantar' if 'mantar' in Y else 'kagit')
# raflar: arka duvarda dört, sağda üç; aralarında dağıtım dolabı
RAF=(('m_guc','m_yama','m_dugme','m_kayit','m_sigorta','m_dugme','m_yama','m_guc','m_bos','m_bos'),('m_dugme','m_kayit','m_yama','m_guc','m_yama','m_bos','m_sigorta','m_dugme','m_kayit','m_bos'),('m_kayit','m_dugme','m_guc','m_sigorta','m_yama','m_dugme','m_guc','m_bos'),('m_yama','m_guc','m_dugme','m_dugme','m_kayit','m_yama','m_guc','m_sigorta','m_bos','m_bos'))
for i in range(4): yer(lambda i=i:raf(RAF[i]),.20+.575*i,HY-.66,0,0)
YER['raf']=(.20,HY-.66,0,0)
for i in range(3): yer(lambda i=i:raf(RAF[(i+1)%4]),HX-.66,1.62-.575*i-.0,0,-math.pi/2)
yer(dagitim,HX-.46,-.85,0,-math.pi/2);YER['dolap']=(HX-.46,-.85,0,-math.pi/2)
# duvarlar: telefon, saat, şalter kutusu, çöp, borular
def duvartel(): ku((0,.05,0),(.20,.10,.26),'siyah');tor((0,-.002,-.02),(0,-1,0),[(0,.056,'siyah'),(.012,.052,'siyah'),(.013,.026,'beyaz'),(.014,.001,'beyaz')],'siyah',20);boru([(-.09,-.04,.115),(0,-.055,.135),(.09,-.04,.115)],.017,'siyah',8);[tor((s*.09,-.02,.115),(0,-1,0),[(0,.030),(.03,.034),(.031,.001)],'siyah',12) for s in(-1,1)];boru([(.09,-.02,.10)]+[(.10+.015*math.sin(i*2.),-.02,.02-.05*i) for i in range(7)]+[(.03,.02,-.13)],.0045,'siyah',5)
yer(duvartel,-HX+.10,.70,1.42,math.pi/2) if 0 else yer(duvartel,-HX+.10,.70,1.42,-math.pi/2+math.pi)
tor((-HX+.0,.05,2.12),(1,0,0),[(0,.17,'siyah'),(.035,.17,'siyah'),(.04,.155,'siyah')],'siyah',26);res('saat',[(-HX+.044,.05-.15,1.97),(-HX+.044,.05+.15,1.97),(-HX+.044,.05+.15,2.27),(-HX+.044,.05-.15,2.27)])
ku((-HX+.09,-.62,1.45),(.18,.34,.50),'kursuni');ku((-HX+.19,-.50,1.45),(.03,.03,.22),'kirmizi');boru([(-HX+.06,-.62,1.70),(-HX+.06,-.62,2.86)],.016,'alu',8)
tor((-HX+.36,-1.25,0),(0,0,1),[(0,.20),(.02,.205),(.56,.235),(.57,.245),(.60,.245),(.62,.20),(.68,.08),(.685,.001)],'alu',24);boru([(-HX+.30,-1.25,.67),(-HX+.33,-1.25,.72),(-HX+.39,-1.25,.72),(-HX+.42,-1.25,.67)],.007,'alu',6)
boru([(-HX+.04,-HY+.05,1.16),(HX-.04,-HY+.05,1.16)],.013,'alu',8);[ku((x,-HY+.05,1.16),(.12,.07,.09),'gri') for x in(-1.6,-.2,1.2,2.6)]
for y in(.55,.75,.95): boru([(-HX+.02,y,2.82),(HX-.02,y,2.82)],.022,'alu',8)
tor((-HX,-1.6,2.68),(1,0,0),[(k*.7+d_,.15+(.008 if d_ in(.0,.02) else 0)) for k in range(12) for d_ in(.0,.02,.021,.69)],'alu',18)
for y in(1.95,2.35): ku((.6,y,2.60),(2*HX-1.6,.02,.09),'gri')
[ku((-3.0+.35*i,2.15,2.57),(.03,.40,.02),'gri') for i in range(20)];[boru([(-3.2,2.03+.07*k,2.60),(1.5+.5*k,2.03+.07*k,2.60),(1.62+.5*k,2.10+.06*k,2.45),(1.65+.5*k,2.30,2.10)],.017,('siyah','kirmizi','siyah','gri')[k],7) for k in range(4)]
# ---- ışık: kafesli çift tüp
ISK=[]
for x,y in((-1.9,-.35),(.75,-.35),(-1.9,1.55),(.95,-1.75),(-1.2,-1.75)):
    ku((x,y,ZT-.14),(1.26,.17,.05),'beyaz');[boru([(x+s*.5,y,ZT-.02),(x+s*.5,y,ZT-.12)],.006,'alu',5) for s in(-1,1)];[boru([(x-.60,y+o,ZT-.185),(x+.60,y+o,ZT-.185)],.017,'isik',8) for o in(-.045,.045)]
    for k in range(9): boru([(x-.6+.15*k,y+.085*math.cos(a),ZT-.17-.075*math.sin(a)) for a in np.linspace(0,math.pi,7)],.0022,'alu',4)
    [boru([(x-.62,y+.085*math.cos(a),ZT-.17-.075*math.sin(a)),(x+.62,y+.085*math.cos(a),ZT-.17-.075*math.sin(a))],.0022,'alu',4) for a in(.5,1.57,2.64)];ISK+=[(x-.3,y,ZT-.27,.4),(x+.3,y,ZT-.27,.4)]
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F),YER);json.dump(YER,open('/tmp/t/el_yer.json','w'))
k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_EL_Oda").replace("M_AO_Esya","M_EL_Esya").replace("/tmp/t/ao.blend","/tmp/t/el.blend"))
json.dump(ISK,open('/tmp/t/el_isik.json','w'))
