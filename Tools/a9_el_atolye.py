# ELEKTRİK ATÖLYESİ: Hangar B'nin batı yüzündeki kapıdan girilir (sahibin paketi, Paketler_2612/atolye_elektrik) -> Paket/Elektrik/T_EL_Esya.png + /tmp/t/el.blend
#   python3 Tools/a9_el_atolye.py;  python3 Tools/a9_oda_pisir.py el pisir     Oda 8,4 x 5,6 x 3,0 m; sıfır ortası. Kapı -X duvarında, y = +1,9. Tezgâhlar -Y yanında, dolaplar +X ve +Y yanında.
# Cihaz yüzleri a9_el_doku.py'de (paftalardan, yazıları bizim). Osiloskobun ışını ve ölçü aletinin ibresi ayrı parçadır, oyun yürütür.
b0=open('/home/claude/aether9/Tools/a9_br_bar.py',encoding='utf-8').read();i_=b0.index('# ---- kabuk')
exec(b0[:i_].replace("Paket/Bar/","Paket/Elektrik/").replace("T_BA_Esya","T_EL_Esya").replace("HX,HY,ZT=4.7,3.1,2.9","HX,HY,ZT=4.2,2.8,3.0"))
import importlib.util as iu_;sp_=iu_.spec_from_file_location('eld','/home/claude/aether9/Tools/a9_el_doku.py');eld=iu_.module_from_spec(sp_);sp_.loader.exec_module(eld)
rs=lambda t,w,h:cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA if t.shape[1]>w else cv2.INTER_CUBIC)
PAR=[]                                                                                 # (ad, resim, pürüz): atlasın alt yarısına sırayla dizilir
def ek(ad,t,p=120): PAR.append((ad,np.clip(t,0,255).astype('uint8'),p))
ek('osilo',rs(eld.osilo(),900,770),105);OL=rs(eld.olcu(),640,964);[cv2.fillPoly(OL,[np.int32([(cx,cy),(cx+sx_*46,cy),(cx+sx_*20,cy+sy_*18),(cx,cy+sy_*46)])],(30,30,30)) for cx,sx_ in((0,1),(639,-1)) for cy,sy_ in((0,1),(963,-1))];op=np.full((964,640),92,'uint8');op[74:374,75:563]=66;ek('olcu',OL,op);ek('dolap',rs(eld.dolap(),560,1254),120)
k_=eld.kes('03_osiloskop',664,472,1232,848,640);cv2.rectangle(k_,(54,176),(161,243),(196,204,206),-1);I=eld.Yz(k_);[I(59,186+15*i,t,13,(40,42,44),'lm') for i,t in enumerate(('CAPE HALCYON','ELECTRICAL SHOP','SCOPE 1 OF 2','RETURN IT WARM'))];ek('osilo_yan',I.al())
k_=eld.kes('03_osiloskop',1369,472,1813,848,500);cv2.rectangle(k_,(326,232),(452,292),(40,38,36),-1);I=eld.Yz(k_);[I(389,244+16*i,t,13,(214,212,200)) for i,t in enumerate(('CAPE HALCYON','117 V  60 Hz  95 W','No. 68-0411'))];ek('osilo_arka',I.al())
o_=eld.kes('02_multimetre',1205,403,1708,1161,420);o_=eld.sil(o_,[(96,346,326,440)],7);cv2.rectangle(o_,(134,474),(282,552),(186,196,198),-1);I=eld.Yz(o_);I(208,492,'CALIBRATED',24,(30,32,34));I(208,518,'CAPE HALCYON',20,(30,32,34));I(208,540,'1969',20,(30,32,34));ek('olcu_arka',I.al(),92)
ek('dolap_yan',eld.kes('05_dolap',736,254,936,1232,200));ek('mese',cv2.warpPerspective(rs(eld.kes('01_tezgah',1318,1046,1678,1294,1100),900,500),cv2.getPerspectiveTransform(np.float32([(0,228),(900,30),(900,288),(0,496)]),np.float32([(0,0),(900,0),(900,500),(0,500)])),(900,500),flags=cv2.INTER_CUBIC),92)
def dose(t,W,H):                                                                       # küçük parçadan yamasız geniş yüzey: kaydırılıp yumuşak karıştırılır
    h,w=t.shape[:2];o=np.zeros((H,W,3),'f');s=np.zeros((H,W,1),'f');r=np.random.default_rng(4);kn=lambda n:np.minimum(np.arange(n),np.arange(n)[::-1])/(n*.35);ww=np.minimum(kn(w)[None,:],kn(h)[:,None]).clip(.001,1)[...,None]
    for y in range(-h//2,H,h//2):
        for x in range(-w//2,W,w//2):
            u=t[:,::-1] if r.random()<.5 else t;u=u[::-1] if r.random()<.5 else u;y0,x0,y1,x1=max(y,0),max(x,0),min(y+h,H),min(x+w,W)
            if y1>y0 and x1>x0: o[y0:y1,x0:x1]+=u[y0-y:y1-y,x0-x:x1-x]*ww[y0-y:y1-y,x0-x:x1-x];s[y0:y1,x0:x1]+=ww[y0-y:y1-y,x0-x:x1-x]
    return o/np.maximum(s,1e-3)
MZ=cv2.imread(eld.AS+'06_malzemeler.jpg');mz=lambda i,j,w,h,p=26:rs(MZ[j*644+p:(j+1)*644-p-8,i*644+p:(i+1)*644-p-8],w,h)
gb=cv2.imread(eld.AS+'05_dolap.jpg')[640:975,748:928];ek('kursuni',dose(gb,400,400),130);ek('su_yesil',mz(0,0,400,400,40));ek('alu',mz(1,0,400,240),80);ek('paspas',mz(1,1,400,240,30),225);ek('fildisi',mz(2,1,240,240),110);ek('pasli',mz(2,0,300,240,60),96);ek('meseu',mz(1,2,400,240,30),110);ek('beton2',np.float32(mz(0,1,400,240,60))*.95,215)
r=np.random.default_rng(12);t=np.zeros((508,1016,3),'f')                               # vinil karo: krem, tek tük kum rengi, damarlı (sahibin odası)
for j in range(4):
    for i in range(8): c=np.float32((150,172,182) if r.random()>.16 else (104,128,142));n_=cv2.GaussianBlur(r.normal(0,1,(127,127)).astype('f'),(0,0),sigmaX=1.1,sigmaY=9);n_/=n_.std();t[j*127:j*127+127,i*127:i*127+127]=(c*(1+.05*r.normal()))[None,None]*(1-.16*np.clip(n_-.9,0,2)[...,None]);t[j*127:j*127+2]*=.55;t[:,i*127:i*127+2]*=.55
ek('vinil',(t*(1-(np.clip(ncd(508,1016,46)-.4,0,2)*.10+np.clip(ncd(508,1016,9)-1.1,0,2)*.13))[...,None])[:502],112)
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
# ---- ikinci paket: röle dolabı, interkom, telefon, alet panosu, yangın tüpü
ek('role',rs(eld.role(),560,1504),110);IK=eld.interkom();ek('interkom',rs(IK,500,790),130);ek('kol_',rs(IK[832:922,84:562],478,90),80);ek('kadran_t',eld.telkadran(400),70)
TAH,ALR,ALC=eld.alet();ek('tahta',rs(TAH,960,591),200);ek('aletler',rs(ALR[80:812,24:1332],1120,627),96)
ek('tup',rs(eld.kes('11_yangin_tupu',272,830,528,1190,300),256,360),88);ek('hortum',np.full((60,60,3),(34,34,36),'f')*(1+.10*np.sin(np.arange(60)*1.3))[:,None,None],190)
ek('amber_',np.full((60,60,3),(70,176,255),'f'),24);yazili('tup_ad',300,210,(228,220,198),lambda I:(I.d.rectangle([6,6,293,203],outline=(60,56,50),width=2),I(150,34,'15 LB  CO2',34,eld.KR),I(150,66,'CAPE HALCYON',20),I(150,100,'PULL PIN.  AIM LOW.',21),I(150,128,'SQUEEZE.  SWEEP.',21),I(150,166,'ELECTRICAL FIRES',18,eld.KR),I(150,186,'DO NOT USE ON TOAST',17)),120)
# ---- dizme
A=np.vstack([A[:2048],np.full((2048,4096,4),(120,124,120,150),A.dtype)]);PAR.sort(key=lambda e:-e[1].shape[0]);sx=0;sy=2050;RF=[]
BOS=[[0,2050,4096,2046],[0,0,2412,444],[1028,446,1268,508],[2560,1536,1530,506],[2720,0,1370,342]]                                                               # boş dikdörtgenler; her parça en az artık bırakana girer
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
from mathutils.geometry import tessellate_polygon
PM=1.694/1370                                                                          # panonun bir pikseli, m
def pano_():                                                                           # sahibin panosu: çelik çerçeve, delikli tahta; her alet resmin çevre çizgisinden kendi kalınlığıyla kesilir
    W,H=1.694,1.044;yuz('tahta',W,H,0,0);ku((0,.030,H/2),(W+.04,.022,H+.04),'meseu')
    for a,b_ in(((0,.012,-.022),(W+.106,.046,.050)),((0,.012,H+.022),(W+.106,.046,.050)),((-W/2-.028,.012,H/2),(.050,.046,H)),((W/2+.028,.012,H/2),(.050,.046,H))): ku(a,b_,'kursuni')
    [ku((sx_*.62,.028,H/2+sz*(H/2+.075)),(.07,.008,.07),'kursuni') for sx_ in(-1,1) for sz in(-1,1)];[tor((sx_*(W/2+.028),-.011,z),(0,-1,0),[(0,.009),(.004,.007),(.005,.0004)],'celik',8) for sx_ in(-1,1) for z in(.10,H-.10)]
    KA=dict(k0=.030,k1=.020,k2=.016,k3=.022);x0,y0=24,80;w,h=1308,732;uv=lambda p:bol('aletler',(p[0]-x0)/w,(p[1]-y0)/h);yr=lambda p,t:((p[0]-685)*PM,-t,(844-p[1])*PM)
    for L in ALC:
        c=L[0].mean(0);t=.030 if 380<c[0]<556 else .022 if c[0]>560 and c[1]<440 and c[0]<700 else .024 if 730<c[0]<990 and c[1]<330 else .016
        L=[np.float64(q_) for q_ in L];pts=np.concatenate(L);n=len(V)
        for a,b_,e in tessellate_polygon([[(p[0],p[1],0) for p in q_] for q_ in L]):
            T=[pts[a],pts[b_],pts[e]];ar=(T[1][0]-T[0][0])*(T[2][1]-T[0][1])-(T[1][1]-T[0][1])*(T[2][0]-T[0][0]);T=T if ar<0 else T[::-1];q([yr(p,t) for p in T],[uv(p) for p in T])
        for m_,q_ in enumerate(L):
            ar=sum(q_[i][0]*q_[(i+1)%len(q_)][1]-q_[(i+1)%len(q_)][0]*q_[i][1] for i in range(len(q_)));o=q_ if (ar<0)==(m_==0) else q_[::-1];ce=pts.mean(0)
            for i in range(len(o)): a,b_=o[i],o[(i+1)%len(o)];ia,ib=(uv(a+(ce-a)*.03),uv(b_+(ce-b_)*.03));q([yr(a,.002),yr(b_,.002),yr(b_,t),yr(a,t)],[ia,ib,ib,ia])
    for a,b_ in(((172,88),(120,768)),((268,88),(322,768))): boru([yr(a,.001),yr(a,.006),yr(b_,.006),yr(b_,.001)],.0022,'celik',5)
    boru([yr((748,250),.002),yr((748,278),.026),yr((973,278),.026),yr((973,250),.002)],.0022,'celik',5);[boru([yr((x,440),.001),yr((x,446),.030),yr((x,505),.030),yr((x,498),.034)],.0024,'celik',5) for x in(812,874)];boru([yr((1060,200),.001),yr((1060,206),.024),yr((1060,262),.024)],.0024,'celik',5)
def role(sayi):
    W,D,H,f=.62,.65,1.905,.150;ku((0,D/2+.006,f+H/2),(W,D-.012,H),'su_yesil');fx=lambda x:(x-400)*W/800;fz=lambda y:f+H-y*H/2148;K_=W/800
    yuz('role',W,H,-.001,f);[ku((s*(W/2-.022),-.008,f+H/2),(.044,.018,H),'su_yesil') for s in(-1,1)];[ku((0,-.008,z),(W-.088,.018,.046),'su_yesil') for z in(f+.023,f+H-.023)]
    [tor((s*.24,y,.0),(0,0,1),[(0,.0)],'siyah',4) for s in() for y in()];[(tor((s*.24-.017,y,.055),(1,0,0),[(0,.012),(0,.052),(.034,.052),(.034,.012)],'siyah',14),ku((s*.24,y,.128),(.06,.07,.045),'celik')) for s in(-1,1) for y in(.10,D-.10)]
    [tor((s*.26,y,f+H+.028),(1,0,0) if s>0 else (1,0,0),[(-.004,.020),(-.004,.030),(.004,.030),(.004,.020),(-.004,.020)],'celik',12) for s in(-1,1) for y in(.06,D-.06)]
    for y0,y1 in((190,378),(455,598),(668,812),(880,996),(1058,1180),(1240,1366),(1425,1562)): [sap(fx(x),fz((y0+y1)/2),(y1-y0)*H/2148-.012) for x in(133,668)]
    r=np.random.default_rng(3+sayi)
    for y in(477,690):
        for i in range(8): x=fx(184+62.2*i);on=r.random()<.45;tor((x,-.001,fz(y)),(0,-1,0),[(0,.0135,'celik'),(.004,.0135,'celik'),(.005,.0105),(.010,.0085),(.0135,.0004)],'amber_' if on else 'pirinc',12);tor((x,-.001,fz(y+104)),(0,-1,0),[(0,.0135,'celik'),(.004,.0135,'celik'),(.005,.0105),(.010,.0085),(.0135,.0004)],'kirmizi',12);tor((x,-.001,fz(y+52)),(0,-1,0),[(0,.0085),(.003,.0085),(.004,.004),(.018,.0032),(.0185,.0004)],'celik',8)
    for j in range(6):
        for i in range(12): tor((fx(174+39.5*i+(20 if i>5 else 0)),-.001,fz(186+37.8*j)),(0,-1,0),[(0,.0075),(.005,.0070),(.0055,.0035,'siyah'),(.001,.0004,'siyah')],'celik',8)
    for y,b in((945,(188,278,522)),(1131,(190,)),(1311,(190,))): [tor((fx(x),-.001,fz(y)),(0,-1,0),[(0,.010),(.004,.010),(.005,.0045),(.022,.0035),(.0225,.0004)],'celik',8) for x in b]
    for y in(1131,1311): [dugme(fx(x),fz(y),.0175,-.001,.022) for x in(278,518,611)]
    dugme(fx(612),fz(945),.013,-.001,.02);dugme(fx(608),fz(1531),.013,-.001,.02);tor((fx(188),-.001,fz(1531)),(0,-1,0),[(0,.017,'celik'),(.004,.017,'celik'),(.005,.0135),(.014,.012),(.015,.0004)],'kirmizi',14)
    for y,u in((940,54),(1120,59),(1304,59),(1474,59)): w_=2*u*K_;[ku((fx(400),-.007,fz(y+s*(u-5))),(w_,.012,.010 if s<0 else .010),'siyah') for s in(-1,1)];[ku((fx(400)+s*(w_/2-.004),-.007,fz(y)),(.008,.012,2*u*H/2148),'siyah') for s in(-1,1)]
def interkom():
    W,H,D=.18,.284,.10;ku((0,D/2+.004,0),(W-.006,D-.006,H-.006),'kursuni');yuz('interkom',W,H,0,-H/2);ku((0,D+.004,0),(.174,.008,.36),'kursuni');tor((0,D/2,-H/2-.034),(0,0,1),[(0,.019),(.034,.019)],'gri',12);boru([(0,D/2,-H/2-.03),(0,D/2,-1.0),(0,D/2+.03,-1.05)],.011,'alu',8)
    fx=lambda x:(x-400)*W/800;fz=lambda y:H/2-y*H/1264;a,b_=fx(86),fx(560);z0,z1=fz(920),fz(834);ku(((a+b_)/2,-.016,(z0+z1)/2),(b_-a,.010,z1-z0),'alu');q([(a,-.0215,z0),(b_,-.0215,z0),(b_,-.0215,z1),(a,-.0215,z1)],[bol('kol_',*t) for t in((0,1),(1,1),(1,0),(0,0))]);ku((fx(196),-.006,(z0+z1)/2),(.018,.014,.016),'alu')
    dugme(fx(632),fz(1066),.0155,0,.018);tor((fx(642),0,fz(806)),(0,-1,0),[(0,.0135,'pirinc'),(.006,.0135,'pirinc'),(.007,.0105),(.012,.0075),(.014,.0004)],'kirmizi',14);[ku((0,-.0035,fz(213+53.6*i)),(.112,.008,.0062),'kursuni') for i in range(8)]
def masatel():                                                                         # 1965 masa telefonu: gövde yandan çizgisiyle, kadran eğik yüzde, ahize beşikte
    P=[(0,0),(0,.034),(.012,.050),(.112,.112),(.130,.118),(.158,.118),(.168,.082),(.196,.074),(.208,.062),(.210,0)];hw=lambda z:.084-.022*min(z/.118,1)
    for i in range(len(P)): a,b_=P[i],P[(i+1)%len(P)];q([(-hw(a[1]),a[0],a[1]+.008),(-hw(b_[1]),b_[0],b_[1]+.008),(hw(b_[1]),b_[0],b_[1]+.008),(hw(a[1]),a[0],a[1]+.008)][::-1],[bol('siyah',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for s in(-1,1): o=[(s*hw(a[1]),a[0],a[1]+.008) for a in P];q(o if s<0 else o[::-1],[bol('siyah',a[0]/.21,1-a[1]/.12) for a in (P if s<0 else P[::-1])])
    u_=np.array((0,.100,.062));u_/=np.linalg.norm(u_);nn=np.array((0,-u_[2],u_[1]));c=np.array((0,.062,.0815+.008))+nn*.001;R_=.053
    tor(tuple(c-nn*.002),tuple(nn),[(0,R_*1.03),(.006,R_*1.01),(.007,R_*.97)],'siyah',24);o=c+nn*.0062;q([tuple(o-np.array((R_,0,0))-u_*R_),tuple(o+np.array((R_,0,0))-u_*R_),tuple(o+np.array((R_,0,0))+u_*R_),tuple(o-np.array((R_,0,0))+u_*R_)],[bol('kadran_t',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for s in(-1,1): ku((s*.040,.122,.134),(.012,.010,.030),'siyah');ku((s*.040,.166,.134),(.012,.010,.030),'siyah')
    boru([(-.095,.144,.142),(-.060,.144,.156),(0,.144,.161),(.060,.144,.156),(.095,.144,.142)],.0125,'siyah',9);[tor((s*.098,.144,.100),(0,0,1),[(0,.024),(.010,.029),(.026,.027),(.044,.016),(.048,.002)],'siyah',16) for s in(-1,1)]
    T=np.linspace(0,1,150);K_=[(-.098-.05*math.sin(math.pi*t)-.0*t,.13-.10*t,.100-.092*min(1,t*2.2)) for t in T];boru([(x+.0052*math.cos(i*1.05),y+.0052*math.sin(i*1.05)*.6,max(z,.007)+.0052*math.sin(i*1.05)) for i,(x,y,z) in enumerate(K_)],.0019,'siyah',4);boru([(0,.208,.02),(.02,.25,.004),(.10,.30,.004)],.0026,'siyah',5)
def yangin():
    r_=.0876;tor((0,0,0),(0,0,1),[(0,r_*.94),(.006,r_),(.045,r_),(.047,r_*1.02),(.050,r_)],'tup',24);[tor((0,0,.05+.142*i),(0,0,1),[(0,r_),(.142,r_)],'tup',24) for i in range(3)];tor((0,0,.476),(0,0,1),[(0,r_),(.002,r_*1.02),(.005,r_),(.030,r_*.93),(.052,r_*.74),(.068,r_*.45),(.074,.0245),(.092,.0245)],'tup',24);tor((0,0,.300),(0,0,1),[(0,r_*1.015),(.018,r_*1.015)],'celik',24)
    N_=6;[q([(-math.sin(a0)*-1*(r_+.0008),-math.cos(a0)*(r_+.0008),.348),(math.sin(a1)*(r_+.0008),-math.cos(a1)*(r_+.0008),.348),(math.sin(a1)*(r_+.0008),-math.cos(a1)*(r_+.0008),.436),(math.sin(a0)*(r_+.0008),-math.cos(a0)*(r_+.0008),.436)],[bol('tup_ad',i/N_,1),bol('tup_ad',(i+1)/N_,1),bol('tup_ad',(i+1)/N_,0),bol('tup_ad',i/N_,0)]) for i in range(N_) for a0,a1 in((-.82+1.64*i/N_,-.82+1.64*(i+1)/N_),)]
    tor((0,0,.566),(0,0,1),[(0,.017),(.020,.017),(.022,.013),(.050,.013),(.052,.002)],'pirinc',10);boru([(-.010,0,.622),(.020,0,.640),(.075,0,.668),(.100,0,.672)],.0085,'pirinc',7);boru([(.0,0,.606),(.045,0,.606),(.085,0,.590),(.108,0,.578)],.0075,'pirinc',7);boru([(-.012,0,.592),(-.040,0,.592)],.011,'pirinc',8)
    boru([(-.036,0,.592),(-.072,0,.586),(-.100,0,.555),(-.108,-.01,.48),(-.104,-.02,.40),(-.100,-.02,.30),(-.102,-.02,.20)],.0095,'hortum',8);tor((.112,-.02,.42),(0,0,-1),[(0,.008,'pirinc'),(.03,.010,'pirinc'),(.031,.013),(.10,.016),(.12,.022),(.245,.036),(.246,.032),(.13,.018)],'siyah',14);boru([(.020,-.012,.585),(.050,-.02,.560),(.095,-.02,.50),(.112,-.02,.425)],.008,'hortum',7)
    tor((.030,-.014,.618),(0,1,0),[(-.0012,.010),(-.0012,.013),(.0012,.013),(.0012,.010),(-.0012,.010)],'celik',12);ku((0,r_+.01,.50),(.05,.02,.10),'celik')
def kutucuk(x,y,z,ic,r):
    ku((x,y,z+.004),(.135,.20,.008),'kursuni');[ku((x+s*.066,y,z+.045),(.005,.20,.082),'kursuni') for s in(-1,1)];ku((x,y+.098,z+.05),(.135,.005,.095),'kursuni');ku((x,y-.098,z+.03),(.135,.005,.055),'kursuni')
    for _ in range(9): a=r.uniform(0,6.28);tor((x+r.uniform(-.045,.045),y+r.uniform(-.07,.07),z+.016+r.uniform(0,.012)),(math.cos(a),math.sin(a),.2),[(0,.010),(.008,.010),(.009,.006),(.028,.006),(.029,.001)],ic,6)
def tabure(): tor((0,0,.60),(0,0,1),[(0,.17,'siyah'),(.035,.175,'siyah'),(.045,.165,'siyah'),(.047,.001,'siyah')],'siyah',22);[boru([(.10*math.cos(a),.10*math.sin(a),.60),(.20*math.cos(a),.20*math.sin(a),0)],.012,'kursuni',7) for a in(.78,2.36,3.93,5.5)];boru([(.165*math.cos(a),.165*math.sin(a),.24) for a in np.linspace(0,2*math.pi,17)],.008,'kursuni',6)
# ================================================ yerleşim
TB=-HY+.035;PX=math.pi                                                                 # tezgâhların arkası; yüzleri +Y'ye bakar
for i,x in enumerate((-.75,1.655)): yer(lambda:tezgah(1),x,TB+.85,0,PX)
yer(pano_,.36,-HY+.06,1.30,PX);ZM=.92
def koyk(fn,x,y,a,ad=None,z=ZM): yer(fn,x,y,z,PX+a);ad and YER.__setitem__(ad,(x,y,z,a))
koyk(osiloskop,.10,-2.05,.10,'osilo');koyk(olcualet,.62,-2.13,-.16,'olcu');koyk(osiloskop,2.25,-2.10,-.22,'osilo2');koyk(olcualet,-.36,-2.22,.30)
kablo([(.60,-2.02,.955),(.56,-1.92,.926),(.42,-1.90,.924),(.30,-1.98,.924),(.20,-2.0,.95),(.177,-2.03,.965)],'kirmizi');kablo([(.64,-2.02,.955),(.70,-1.93,.925),(.95,-1.94,.924),(1.18,-1.99,.924)],'siyah')
def acikdefter(): ku((0,.13,.006),(.44,.28,.012),'yesil' if 'yesil' in Y else 'koyu');q([(-.21,0,.0135),(.21,0,.0135),(.21,.266,.0135),(-.21,.266,.0135)],[bol('gunluk',*t) for t in((0,1),(1,1),(1,0),(0,0))])
yer(acikdefter,-.86,-1.98,ZM,PX+.08);yer(lambda:q([(-.15,0,.001),(.15,0,.001),(.15,.2,.001),(-.15,.2,.001)],[bol('sema',*t) for t in((0,1),(1,1),(1,0),(0,0))]),1.38,-2.02,ZM,PX-.22);bardak(-1.20,-2.10,ZM)
r=np.random.default_rng(6);[kutucuk(2.62+.02+.0*i,-2.44+0*i,ZM+.1*i,'pirinc',r) if 0 else None for i in range(2)];[yer(lambda i=i:kutucuk(0,0,0,('pirinc','alu','pirinc')[i],r),1.02+.145*i,-2.50,ZM,PX) for i in range(3)]
tor((1.72,-2.16,ZM),(0,0,1),[(0,.032,'yesil_' if 'yesil_' in Y else 'gri'),(.004,.032),(.005,.022,'alu'),(.044,.022,'alu'),(.045,.032),(.049,.032),(.050,.006)],'gri',18);yer(lambda:pense(0,.17,'sari_'),1.66,-1.98,ZM+.012,0) if 0 else None
[boru([(1.96+.075*math.cos(a)+.004*k,-1.98+.075*math.sin(a),ZM+.006+.007*k) for a in np.linspace(0,6.28,19)],.0045,'siyah',5) for k in range(4)]
yer(tabure,.28,-1.42,0,.4);yer(tabure,2.0,-1.35,0,1.1);ku((.45,-1.48,.008),(3.2,.02,.0),'siyah') if 0 else None
q([(-1.35,-1.86,.012),(1.65,-1.86,.012),(1.65,-1.02,.012),(-1.35,-1.02,.012)],[bol('paspas',*t) for t in((0,1),(1,1),(1,0),(0,0))]);ku((.15,-1.44,.006),(3.0,.84,.0105),'siyah')
for x,w,h in((-1.35,.42,.30),(-.80,.36,.24),(1.35,.44,.34),(1.86,.34,.22)): ku((x,-2.35,.315+h/2),(w,.36,h),'mantar' if 'mantar' in Y else 'kagit')
# raflar: arka duvarda dört, sağda üç; aralarında dağıtım dolabı
RAF=(('m_guc','m_yama','m_dugme','m_kayit','m_sigorta','m_dugme','m_yama','m_guc','m_bos','m_bos'),('m_dugme','m_kayit','m_yama','m_guc','m_yama','m_bos','m_sigorta','m_dugme','m_kayit','m_bos'),('m_kayit','m_dugme','m_guc','m_sigorta','m_yama','m_dugme','m_guc','m_bos'),('m_yama','m_guc','m_dugme','m_dugme','m_kayit','m_yama','m_guc','m_sigorta','m_bos','m_bos'))
for i in range(4): yer(lambda i=i:raf(RAF[i]),.20+.575*i,HY-.66,0,0)
YER['raf']=(.20,HY-.66,0,0)
for i in range(3): yer(lambda i=i:role(i),HX-.67,1.62-.635*i,0,-math.pi/2)
yer(interkom,-HX+.108,.24,1.46,math.pi/2);YER['interkom']=(-HX+.108,.24,1.46,math.pi/2);yer(yangin,-HX+.115,1.13,.42,math.pi/2);yer(masatel,-1.70,-2.10,ZM,PX-.25)
yer(dagitim,HX-.46,-.92,0,-math.pi/2);YER['dolap']=(HX-.46,-.92,0,-math.pi/2)
# duvarlar: telefon, saat, şalter kutusu, çöp, borular
def duvartel(): ku((0,.05,0),(.20,.10,.26),'siyah');tor((0,-.002,-.02),(0,-1,0),[(0,.056,'siyah'),(.012,.052,'siyah'),(.013,.026,'beyaz'),(.014,.001,'beyaz')],'siyah',20);boru([(-.09,-.04,.115),(0,-.055,.135),(.09,-.04,.115)],.017,'siyah',8);[tor((s*.09,-.02,.115),(0,-1,0),[(0,.030),(.03,.034),(.031,.001)],'siyah',12) for s in(-1,1)];boru([(.09,-.02,.10)]+[(.10+.015*math.sin(i*2.),-.02,.02-.05*i) for i in range(7)]+[(.03,.02,-.13)],.0045,'siyah',5)
yer(duvartel,-HX+.10,.70,1.42,math.pi/2) if 0 else yer(duvartel,-HX+.10,.70,1.42,-math.pi/2+math.pi)
tor((-HX+.0,.05,2.12),(1,0,0),[(0,.17,'siyah'),(.035,.17,'siyah'),(.04,.155,'siyah')],'siyah',26);q([(-HX+.044,.05+.148*math.cos(a),2.12+.148*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]],[bol('saat',.5+.485*math.cos(a),.5-.485*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]])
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
