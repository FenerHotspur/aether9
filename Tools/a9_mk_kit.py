# MİMARİ VE SAHA KİTİ (sahibin 26 Aralık paftaları): projektör direği, pist ekipmanı, hangar kapısı, takım dolabı -> Paket/Hava/SM_HV_Mk*.fbx + T_HV_Mk*.png   python3 Tools/a9_mk_kit.py [Dis Ic]
# Pafta pikselleri 2576x1449. Metre; z=0 yer, ön yüz -y.
import sys;AR=sys.argv[1:] or ['Dis'];sys.argv=['x','hic']
s_=open('/home/claude/aether9/Tools/a9_hv_ucak.py',encoding='utf-8').read();exec(s_[:s_.index("def avci()")])
M_=R_+'Paketler_2612/mimari_kiti/asil/';P_=R_+'Paketler_2612/recovery_one/asil/'
def kes(I,x0,y0,x1,y1,w,h=None): h=h or round(w*(y1-y0)/(x1-x0));return cv2.resize(I[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC)
_renk=Is.renk
def renk2(s,*a,**k):                                                          # sıra dolunca bir üst sıraya geç
    if s.im[0]+104>s.NX: s.im=[0,s.im[1]-110]
    _renk(s,*a,**k)
Is.renk=renk2
def bas(ad,n):
    s=Is(ad,n,n);s.im=[0,n-120];ortak(s);[s.renk(*z) for z in(('galv',(138,142,142),120),('pas',(108,72,50),220),('sari',(196,150,44),150),('kirmizi',(152,42,34),130),('lastik',(38,38,38),235),('beton',(150,146,134),235),('ip',(150,128,96),230))];return s
def kutu(s,a,b,yz,var='galv'):                                                # a,b köşeler; yz: yüz -> (ad, u0,v0,u1,v1) ya da ad.  yüzler: x-,x+,y-,y+,z-,z+
    (x0,y0,z0),(x1,y1,z1)=a,b;Y={'y-':[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],'y+':[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],'x+':[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],'x-':[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],'z+':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],'z-':[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)]}
    for k,P in Y.items():
        t=yz.get(k,var)
        if t is None: continue
        ad,U=(t,(0,0,1,1)) if isinstance(t,str) else (t[0],t[1:]);u0,v0,u1,v1=U;s.q(P,[s.u(ad,*z) for z in((u0,v1),(u1,v1),(u1,v0),(u0,v0))])
def dondur(s,i0,c,ax,a):                                                      # i0'dan sonraki köşeleri c çevresinde döndür
    c=np.array(c,float);k=math.cos(a);z=math.sin(a);R={'x':((1,0,0),(0,k,-z),(0,z,k)),'z':((k,-z,0),(z,k,0),(0,0,1))}[ax]
    for i in range(i0,len(s.V)): s.V[i]=tuple(c+np.array(R)@(np.array(s.V[i])-c))
if 'Dis' in AR:
    s=bas('MkDis',4096);I=cv2.imread(M_+'09_projektor.jpg')
    s.koy('direk',kes(I,676,460,722,1296,300,1900),0,0,235);s.koy('kaide',kes(I,216,1312,376,1374,600,234),310,0,235);s.koy('kaideust',kes(I,1300,1180,1385,1200,300,120),310,240,220);s.koy('lonF',kes(I,1780,1085,2074,1312,1,1) if 0 else kes(I,153,72,257,158,640,530),920,0,40);s.koy('lonB',kes(I,955,76,1049,158,560,490),1570,0,120)
    s.koy('kap',kes(I,1070,1116,1124,1186,240,312),310,370,120);g_=kes(cv2.imread(M_+'07_kafes_kule.jpg'),1500,392,1690,560,400,160).astype('f');g_=np.where(g_.min(2,keepdims=True)>168,g_*.16,g_*.95);s.koy('izgara',g_,560,370,140);s.koy('kiris',kes(I,160,178,434,194,900,54),310,700,130)
    pz=lambda b:(1379-b)/164.
    # kaide, ankraj, sekizgen gövde
    kutu(s,(-.525,-.525,0),(.525,.525,.48),{k:'kaide' for k in('x-','x+','y-','y+')}|{'z+':'beton'});kutu(s,(-.42,-.42,.48),(.42,.42,.52),{},'pas')
    for a in(-.33,.33):
        for b in(-.33,.33): s.boru([(a,b,.5),(a,b,.70)],.028,'pas',6);s.boru([(a,b,.52),(a,b,.58)],.055,'pas',6)
    H=[(.50,.243),(3.,.205),(6.0,.158),(7.45,.128),(7.55,.08)];n=8
    for (z0,r0),(z1,r1) in zip(H,H[1:]):
        for j in range(n):
            f=lambda z,r,j:(r*math.cos(2*math.pi*(j+.5)/n),r*math.sin(2*math.pi*(j+.5)/n),z);a,b=(j%3)/3+.02,(j%3+1)/3-.02;s.q([f(z0,r0,j),f(z0,r0,j+1),f(z1,r1,j+1),f(z1,r1,j)],[s.u('direk',a,1-(z0-.5)/7.1),s.u('direk',b,1-(z0-.5)/7.1),s.u('direk',b,1-(z1-.5)/7.1),s.u('direk',a,1-(z1-.5)/7.1)])
    for z in(1.2,2.2,3.8,5.6): r=float(np.interp(z,[h[0] for h in H],[h[1] for h in H]))+.012;s.boru([(0,0,z-.03),(0,0,z+.03)],r,'galv',8)
    s.boru([(0,.30,.9),(0,.265,2.2),(0,.23,5.),(0,.20,6.2)],.028,'galv',6);kutu(s,(-.17,.20,1.2),(.17,.42,1.66),{'y+':'kap'})
    # platform, korkuluk, merdiven, dört lamba
    kutu(s,(-.96,-.30,6.22),(.96,.80,6.36),{'z+':'izgara','z-':'izgara'},'kiris')
    for x in(-.94,0,.94):
        if x: s.boru([(x,-.26,6.36),(x,-.26,7.15)],.02,'galv',5)
        s.boru([(x,.78,6.36),(x,.78,7.15)],.02,'galv',5)
    for z in(6.75,7.15): s.boru([(-.94,-.26,z),(-.94,.78,z),(.94,.78,z),(.94,-.26,z)],.02,'galv',5)
    for x in(-.75,.75): s.boru([(x,.3,6.22),(x*.18,.05,5.78)],.028,'galv',5)
    for x in(-.2,.2): s.boru([(x,.32,4.7),(x,.32,6.3)],.018,'galv',5)
    for i in range(6): s.boru([(-.2,.32,4.8+i*.27),(.2,.32,4.8+i*.27)],.013,'galv',4)
    kutu(s,(-.85,-.30,7.22),(.85,-.20,7.34),{},'kiris')
    for x in(-.56,.56):
        for z in(6.80,7.70):
            i0=len(s.V);kutu(s,(x-.32,-.62,z-.27),(x+.32,-.30,z+.27),{'y-':'lonF','y+':'lonB'},'galv')
            for g in(-1,1): s.boru([(x+g*.35,-.46,z),(x+g*.35,-.46,z-.36),(x,-.40,z-.40)],.018,'galv',5)
            dondur(s,i0,(x,-.46,z),'x',.42)
    s.yaz('SM_HV_MkProjektor',False);s.V,s.F,s.U=[],[],[]
    # pist ekipmanı: söndürücü arabası, güç arabası, takozlar, hortum dolabı (merkezleri ayrı ayrı; hepsi tek model, pist kenarında)
    J=cv2.imread(P_+'12_pist_ekipmani.jpg');s.koy('tup',kes(J,992,376,1082,640,420,1230),0,1920,130);s.koy('gucF',kes(J,1786,416,1902,602,560,900),440,1920,150);s.koy('gucY',kes(J,2000,416,2216,592,1060,864),1010,1920,150);s.koy('takoz',kes(J,84,1092,276,1178,480,215),2080,1920,220);s.koy('dolF',kes(J,1786,1016,1972,1216,900,968),2080,2150,170);s.koy('dolY',kes(J,2054,1016,2162,1216,520,962),2990,2150,190)
    def oteki(f,x,y,a): i0=len(s.V);f();dondur(s,i0,(0,0,0),'z',a);s.V[i0:]=[(p[0]+x,p[1]+y,p[2]) for p in s.V[i0:]]
    def sondur():
        N=18;K=[(.12,.10),(.17,.19),(.98,.19),(1.06,.15),(1.10,.06)]
        for (z0,r0),(z1,r1) in zip(K,K[1:]):
            for j in range(N): f=lambda z,r,j:(r*math.sin(2*math.pi*j/N),-r*math.cos(2*math.pi*j/N),z);w=lambda j,e=.44 if z1<1. else .22:.5+e*math.sin(2*math.pi*j/N);s.q([f(z0,r0,j),f(z0,r0,j+1),f(z1,r1,j+1),f(z1,r1,j)],[s.u('tup',w(j),1-min(z0-.1,.9)),s.u('tup',w(j+1),1-min(z0-.1,.9)),s.u('tup',w(j+1),1-min(z1-.1,.9)),s.u('tup',w(j),1-min(z1-.1,.9))])
        s.boru([(0,0,1.08),(0,0,1.18),(.02,0,1.22)],.035,'galv',8)
        for g in(-1,1): s.boru([(g*.26,-.30,.05),(g*.26,.16,.06),(g*.26,.16,1.20),(g*.24,.38,1.46)],.02,'kirmizi',6);s.teker((g*.36,.16,.23),.23,.09,'kirmizi') if 0 else None
        s.boru([(-.24,.38,1.46),(.24,.38,1.46)],.02,'kirmizi',6);s.boru([(-.26,-.30,.05),(.26,-.30,.05)],.02,'kirmizi',6);s.boru([(-.40,.16,.23),(.40,.16,.23)],.018,'galv',5)
        for g in(-1,1): s.boru([(g*.36-.05,.16,.23),(g*.36+.05,.16,.23)],.23,'lastik',20);s.boru([(g*.36-.055,.16,.23),(g*.36+.055,.16,.23)],.12,'kirmizi',14)
        for k in range(4): s.boru([(.22*math.cos(t),-.24-.04*k,.62+.36*math.sin(t)) for t in np.linspace(0,2*math.pi,21)],.021,'lastik',6)
    def guc():
        kutu(s,(-.45,-.26,.32),(.45,.26,1.04),{'y-':'gucY','y+':'gucY','x+':'gucF','x-':'gucF'},'sari')
        for x in(-.34,.34):
            s.boru([(x,-.33,.16),(x,.33,.16)],.02,'pas',5);s.boru([(x,0,.16),(x,0,.33)],.03,'sari',5)
            for g in(-1,1): s.boru([(x,g*.33-.05,.16),(x,g*.33+.05,.16)],.16,'lastik',18);s.boru([(x,g*.33-.055,.16),(x,g*.33+.055,.16)],.08,'sari',12)
        s.boru([(-.45,-.2,.98),(-.60,-.2,1.16),(-.60,.2,1.16),(-.45,.2,.98)],.02,'sari',6)
    def takoz(): P=[(-.10,0),(.10,0),(.10,.03),(.03,.17),(-.03,.17),(-.10,.03)];A=[(-.20,y,z) for y,z in P];B=[(.20,y,z) for y,z in P];[s.q([A[i],B[i],B[(i+1)%6],A[(i+1)%6]][::-1],[s.u('takoz',*z) for z in((0,1),(1,1),(1,0),(0,0))][::-1]) for i in range(6)];s.q(A,[s.u('takoz',.5+.4*(i%2),.5) for i in range(6)]);s.q(B[::-1],[s.u('takoz',.5+.4*(i%2),.5) for i in range(6)]);s.boru([(-.21,0,.09),(-.26,.10,.03),(0,.24,.02),(.26,.10,.03),(.21,0,.09)],.012,'ip',5)
    def dolap(): kutu(s,(-.45,-.28,.16),(.45,.28,1.08),{'y-':'dolF','x-':'dolY','x+':'dolY','y+':'dolY'},'galv');[kutu(s,(a-.05,b-.05,0),(a+.05,b+.05,.17),{},'pas') for a in(-.38,.38) for b in(-.21,.21)]
    oteki(sondur,0,0,.5);oteki(guc,2.2,.3,-.35);oteki(takoz,.9,-1.3,.7);oteki(takoz,1.4,-1.55,.4);oteki(dolap,-1.8,.6,.12);s.yaz('SM_HV_MkPist')
if 'Yer' in AR:                                                               # çekici, azot arabası, bakım merdiveni; +X ön, +Y sol
    s=bas('MkYer',4096);T=cv2.imread(M_+'16_cekici.jpg');N=cv2.imread(M_+'17_azot_arabasi.jpg');W=cv2.imread(M_+'18_bakim_merdiveni.jpg')
    def bos(I,x0,y0,x1,y1,w,h,k=0):                                            # stüdyo zemini en yakın boyayla dolar
        t=kes(I,x0,y0,x1,y1,w,h);hv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);m=((hv[...,1]<26)&(hv[...,2]>172)).astype('uint8');m=cv2.dilate(m,np.ones((7,7),'uint8'));q_=cv2.resize(t,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);mq=cv2.dilate(cv2.resize(m,(q_.shape[1],q_.shape[0]),interpolation=cv2.INTER_NEAREST),np.ones((3,3),'uint8'));q_=cv2.resize(cv2.inpaint(q_,mq,5,cv2.INPAINT_TELEA),(w,h));return np.where(m[...,None]>0,q_,t)
    TY=lambda x:(x-568)/258.                                                    # yan görünüş (ön solda): 568..1318 = 2,9 m
    s.koy('yan',bos(T,568,480,1272,745,2200,828),0,0,130);s.koy('on',bos(T,74,480,476,750,1000,672),2210,0,130);s.koy('arka',bos(T,1380,480,1788,745,1000,650),2210,680,130);s.koy('boya',kes(T,600,520,840,540,300,60) if 0 else kes(T,60,1040,320,1280,420,388),0,840,140);s.koy('tekerY',kes(T,1036,614,1226,804,640,640),430,840,215);s.koy('tekerO',kes(T,637,648,795,803,560,560),1080,840,215);s.koy('sirt',kes(T,1236,1000,1300,1060,60,60) if 0 else np.full((60,200,3),36,'uint8')+np.random.default_rng(1).integers(0,14,(60,200,1),dtype='uint8'),1650,840,235);s.koy('koltuk',kes(T,2342,462,2408,536,300,300),1650,910,170);s.koy('lamba',kes(T,2444,338,2476,376,120,140),1960,910,40)
    px=258.;zz=lambda b:(803-b)/px;ux=lambda x,z:s.u('yan',(2.9-x-0)*0+(-x*px+1318-568-0)/704 if 0 else ((1.33-x)*px)/704,(803-480-z*px)/265)      # x=0 gövde ortası; ön +X
    X=lambda a:1.33-(a-568)/px
    def govdeT(P,y0,y1,ust='boya'):                                             # yan siluet (pafta pikselleri, saat yönü) -> kalın levha
        A=[(X(a),zz(b)) for a,b in P];n=len(A);uv=lambda p:s.u('yan',(1.33-p[0])*px/704,(323-p[1]*px)/265)
        s.q([(x,y1,z) for x,z in A][::-1],[uv(p) for p in A][::-1]);s.q([(x,y0,z) for x,z in A],[uv(p) for p in A])
        for i in range(n):
            (a,b),(c,d)=A[i],A[(i+1)%n];L=math.hypot(c-a,d-b);s.q([(a,y0,b),(a,y1,b),(c,y1,d),(c,y0,d)],[s.u(ust,*z) for z in((0,0),(min(1,(y1-y0)/1.2),0),(min(1,(y1-y0)/1.2),min(1,L)),(0,min(1,L)))])
    ark=lambda cx,cz,r,a0,a1,n=9:[(cx+r*math.cos(math.radians(a)),cz-r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
    govdeT([(590,515),(612,508),(905,486),(918,520),(888,636),(590,636)],-.42,.42)                  # kaput
    for g in(1,-1):
        y0,y1=sorted((g*.42,g*.745))
        govdeT([(606,606),(822,606),(850,640),(880,700),(1008,700),(1036,640),(1060,586),(1100,570),(1222,568),(1258,630),(1262,728),(1238,728)]+ark(1131,709,104,-8,188)+[(1020,742),(822,742)]+ark(716,725,92,-8,188)+[(608,700)],y0,y1)
    kutu(s,(X(905),-.42,zz(742)),(X(590),.42,zz(636)),{},'is');kutu(s,(X(1262),-.42,zz(728)),(X(1030),.42,zz(600)),{'z+':'boya','x-':('arka',.20,.45,.80,.94)},'boya');kutu(s,(X(1040),-.42,zz(742)),(X(880),.42,zz(690)),{'z+':'sirt'},'boya')
    s.q([(1.335,-.76,zz(735)),(1.335,.76,zz(735)),(1.335,.76,zz(668)),(1.335,-.76,zz(668))],[s.u('on',*z) for z in((0,.945),(.99,.945),(.99,.70),(0,.70))]);kutu(s,(1.18,-.76,zz(735)),(1.33,.76,zz(668)),{},'boya')
    s.q([(X(589),-.42,zz(668)),(X(589),.42,zz(668)),(X(589),.40,zz(514)),(X(589),-.40,zz(514))],[s.u('on',*z) for z in((.22,.70),(.77,.70),(.75,.15),(.24,.15))])
    for g in(1,-1): a,b=((.02,.215) if g<0 else (.775,.97));y0,y1=sorted((g*.42,g*.745));s.q([(X(604),y0,zz(668)),(X(604),y1,zz(668)),(X(604),y1,zz(604)),(X(604),y0,zz(604))],[s.u('on',*z) for z in((a,.70),(b,.70),(b,.45),(a,.45))]);s.q([(X(1262)-.004,y1,zz(728)),(X(1262)-.004,y0,zz(728)),(X(1262)-.004,y0,zz(576)),(X(1262)-.004,y1,zz(576))],[s.u('arka',*z) for z in(((.0,.94),(.2,.94),(.2,.37),(.0,.37)) if g>0 else ((.8,.94),(1,.94),(1,.37),(.8,.37)))])
    def tek(cx,cz,r,ad,g):
        n=26;y0,y1=(g*.50,g*.735);A=[2*math.pi*j/n for j in range(n)];P=lambda y,r_,a:(cx+r_*math.cos(a),y,cz+r_*math.sin(a));f=[P(y1,r*.985,a) for a in A];s.q(f if g<0 else f[::-1],([s.u(ad,.5+.49*math.cos(a),.5-.49*math.sin(a)) for a in A])[::1 if g<0 else -1])
        for j in range(n): Q=[P(y0,r*.97,A[j]),P(y1,r*.985,A[j]),P(y1,r*.985,A[(j+1)%n]),P(y0,r*.97,A[(j+1)%n])];s.q(Q,[s.u('lastik',.5,.5)]*4)
    for g in(1,-1): tek(X(1131),zz(709),.366,'tekerY',g);tek(X(716),zz(725),.30,'tekerO',g)
    s.boru([(X(716),-.6,zz(725)),(X(716),.6,zz(725))],.04,'is',6);s.boru([(X(1131),-.6,zz(709)),(X(1131),.6,zz(709))],.05,'is',6)
    i0=len(s.V);kutu(s,(X(1112),.06,zz(578)),(X(1010),.50,zz(544)),{'z+':'koltuk'},'sirt');s.q([(X(1108),.10,zz(560)),(X(1108),.46,zz(560)),(X(1146),.46,zz(454)),(X(1146),.10,zz(454))][::-1],[s.u('koltuk',*z) for z in((0,1),(1,1),(1,0),(0,0))][::-1]);kutu(s,(X(1158),.10,zz(560)),(X(1134),.46,zz(456)),{},'sirt')
    s.boru([(X(905),.28,zz(560)),(X(950),.28,zz(480))],.018,'koyu',6);DT_=(X(960),.28,zz(468));d=np.array((X(1002)-X(918),0,zz(498)-zz(438)));d/=np.linalg.norm(d)
    def direksiyon(c0): c0=np.array(c0,float);s.boru([tuple(c0+.17*(math.cos(t)*d+math.sin(t)*np.array((0,1.,0)))) for t in np.linspace(0,2*math.pi,21)],.013,'koyu',6);[s.boru([tuple(c0),tuple(c0+.17*(math.cos(t)*d+math.sin(t)*np.array((0,1.,0))))],.008,'koyu',4) for t in(0,2.1,4.2)]
    for a,b in((952,535),(968,560)): s.boru([(X(938),.02,zz(640)),(X(a),.02,zz(b))],.008,'koyu',5)
    s.boru([(X(1194),.62,zz(575)),(X(1194),.62,zz(388))],.018,'boya',6);s.boru([(X(1194),.62,zz(388)),(X(1194),.62,zz(372))],.07,'koyu',10);s.boru([(X(1194),.62,zz(372)),(X(1194),.62,zz(340))],[.058,.05],'lamba',10);kutu(s,(X(1212),-.60,zz(566)),(X(1150),-.24,zz(530)),{},'koyu')
    for g in(1,-1): s.boru([(X(1058),g*.55,zz(575)),(X(1058),g*.55,zz(526)),(X(1130),g*.55,zz(526)),(X(1130),g*.55,zz(570))],.012,'boya',5)
    for z in(655,712): kutu(s,(X(1312),-.06,zz(z+6)),(X(1262),.06,zz(z-6)),{},'pas')
    s.boru([(X(1300),0,zz(722)),(X(1300),0,zz(642))],.018,'pas',7);kutu(s,(X(1268),-.15,zz(740)),(X(1262),.15,zz(652)),{'x-':('arka',.40,.62,.60,.98)},'pas');ON_=X(716);G0=(list(s.V),list(s.F),list(s.U))      # ön dingil x = 0: sürüş kodu böyle ister
    def kaydir(dx,dy=0.,dz=0.): s.V[:]=[(x-dx,y-dy,z-dz) for x,y,z in s.V]
    direksiyon(DT_);kaydir(ON_);s.yaz('SM_HV_MkCekici',False)
    s.V,s.F,s.U=[list(v) for v in G0];kaydir(ON_);s.yaz('SM_DV_Kabin7',False);s.V,s.F,s.U=[],[],[]
    aci=math.degrees(math.atan2(d[2],d[0]));print('direksiyon yatikligi %.1f'%aci,'yer',(DT_[0]-ON_,DT_[1],DT_[2]),'dingil arasi',X(716)-X(1131));d0=d.copy();d=np.array((0,0,1.));direksiyon((0,0,0));s.yaz('SM_DV_Direksiyon7',False);d=d0;s.V,s.F,s.U=[],[],[]
    s.boru([(0,0,0),(.02,0,.16)],.007,'koyu',5);s.boru([(.02,0,.155),(.024,0,.19)],.017,'koyu',8);s.yaz('SM_DV_Vites7');s.V,s.F,s.U=[],[],[]
    # azot arabası: x=0 ortası, +X çeki okunun yönü
    p2=330.;X2=lambda a:(989-a)/p2;Z2=lambda b:(848-b)/p2
    s.koy('tup',kes(N,742,412,1192,524,1300,324),0,1490,150);s.koy('tupuc',kes(N,156,410,270,524,320,320),1310,1490,150);s.koy('teker3',kes(N,1120,711,1256,848,440,440),1640,1490,215);s.koy('sarib',kes(N,960,1035,960+1,1036,1,1) if 0 else kes(N,740,672,1240,692,1300,52),0,1820,150);s.renk('bakir',(170,96,66),90);s.renk('pirinc',(150,122,66),90);s.renk('kadran',(226,224,214),90)
    n=20
    for y in(-.206,.206):
        for b in(467,604):
            c=Z2(b);KS_=[(X2(1204),.03),(X2(1198),.09),(X2(1186),.14),(X2(1166),.172),(X2(772),.172),(X2(750),.14),(X2(738),.09),(X2(733),.03)]
            for (x0,r0),(x1,r1) in zip(KS_,KS_[1:]):
                for j in range(n): f=lambda x,r,j:(x,y+r*math.cos(2*math.pi*j/n),c+r*math.sin(2*math.pi*j/n));v=lambda j:.5-.48*math.sin(2*math.pi*j/n);u_=lambda x:min(max((X2(742)-x)*p2/450,.07),.92);s.q([f(x0,r0,j),f(x0,r0,j+1),f(x1,r1,j+1),f(x1,r1,j)],[s.u('tup',u_(x0),v(j)),s.u('tup',u_(x0),v(j+1)),s.u('tup',u_(x1),v(j+1)),s.u('tup',u_(x1),v(j))])
            s.boru([(X2(735),y,c),(X2(712),y,c)],.035,'koyu',8);s.boru([(X2(1200),y,c),(X2(1235),y,c)],.028,'pirinc',8)
            for a in(866,1104): s.boru([(X2(a)-.035,y,c),(X2(a)+.035,y,c)],.178,'pas',18)
    kutu(s,(X2(1270),-.49,Z2(693)),(X2(708),-.42,Z2(668)),{},'sarib');kutu(s,(X2(1270),.42,Z2(693)),(X2(708),.49,Z2(668)),{},'sarib')
    for a in(712,860,990,1110,1262): kutu(s,(X2(a)-.03,-.42,Z2(690)),(X2(a)+.03,.42,Z2(670)),{},'sarib')
    for a in(724,1254):
        s.boru([(X2(a),-.45,Z2(670)),(X2(a),-.45,Z2(390)),(X2(a),-.38,Z2(360)),(X2(a),-.30,Z2(350)),(X2(a),.30,Z2(350)),(X2(a),.38,Z2(360)),(X2(a),.45,Z2(390)),(X2(a),.45,Z2(670))],.032,'boya',8)
        for b in(535,)+((455,) if a>1000 else ()): kutu(s,(X2(a)-.014,-.45,Z2(b+12)),(X2(a)+.014,.45,Z2(b-12)),{},'sarib')
    def tek3(cx,g):
        n=22;y0,y1=g*.38,g*.55;r=.206;A=[2*math.pi*j/n for j in range(n)];P=lambda y,r_,a:(cx+r_*math.cos(a),y,Z2(780)+r_*math.sin(a));f=[P(y1,r*.96,a) for a in A];s.q(f if g<0 else f[::-1],([s.u('teker3',.5+.48*math.cos(a),.5-.48*math.sin(a)) for a in A])[::1 if g<0 else -1])
        for j in range(n): s.q([P(y0,r,A[j]),P(y1,r*.96,A[j]),P(y1,r*.96,A[(j+1)%n]),P(y0,r,A[(j+1)%n])],[s.u('lastik',.5,.5)]*4)
    for a in(794,1188):
        [tek3(X2(a),g) for g in(1,-1)];s.boru([(X2(a),-.46,Z2(780)),(X2(a),.46,Z2(780))],.026,'boya',6)
        for g in(1,-1): s.boru([(X2(a),g*.34,Z2(780)),(X2(a)+.06,g*.34,Z2(692))],.028,'boya',5);s.boru([(X2(a),g*.30,Z2(775)),(X2(a),0,Z2(700))],.02,'boya',5)
    s.boru([(X2(794),0,Z2(775)),(X2(724),0,Z2(745)),(X2(530),0,Z2(826))],.03,'boya',6);s.boru([(X2(530)+.05*math.cos(t)+.05,.045*math.sin(t),Z2(832)) for t in np.linspace(0,2*math.pi,13)],.012,'pas',5)
    xb=X2(1254)-.03
    for y in(-.26,0,.22): s.boru([(xb,y,Z2(455)),(xb-.07,y,Z2(455))],.032,'pirinc',8);s.boru([(xb-.10,y-.05,Z2(455)),(xb-.10,y+.05,Z2(455))],.012,'pirinc',5);s.boru([(xb-.10,y,Z2(455)-.05),(xb-.10,y,Z2(455)+.05)],.012,'pirinc',5)
    s.boru([(xb-.04,-.30,Z2(455)),(xb-.04,.30,Z2(455))],.018,'pirinc',7);s.boru([(xb-.04,-.26,Z2(455)),(xb-.04,-.26,Z2(395)),(xb-.04,-.06,Z2(395)),(xb-.04,-.06,Z2(455))],.011,'bakir',6);s.boru([(xb-.04,-.26,Z2(470)),(xb-.04,-.24,Z2(530)),(xb-.04,.02,Z2(548)),(xb-.04,.06,Z2(575)),(xb-.04,.20,Z2(580))],.011,'bakir',6)
    for y in(.10,.24): s.boru([(xb-.04,y,Z2(455)),(xb-.04,y,Z2(425))],.012,'pirinc',6);s.boru([(xb,y,Z2(408)),(xb-.05,y,Z2(408))],.056,'pirinc',14);s.boru([(xb-.05,y,Z2(408)),(xb-.053,y,Z2(408))],.048,'kadran',14);s.boru([(xb-.055,y,Z2(408)),(xb-.055,y+.022,Z2(408)+.028)],.003,'koyu',4)
    for k in range(4): s.boru([(xb-.08-.03*k,.40+.19*math.cos(t),Z2(560)+.27*math.sin(t)) for t in np.linspace(0,2*math.pi,21)],.016,'lastik',6)
    s.yaz('SM_HV_MkAzot',False);s.V,s.F,s.U=[],[],[]
    # bakım merdiveni: x=0 ortası, basamaklar +X'ten çıkılır (paftada solda)
    p3=255.;X3=lambda a:(936-a)/p3;Z3=lambda b:(980-b)/p3
    t_=cv2.warpPerspective(W,cv2.getPerspectiveTransform(np.float32([(300,1200),(676,1108),(800,1168),(300,1310)]),np.float32([(0,0),(900,0),(900,260),(0,260)])),(900,260));s.koy('baklava',t_,1310,1940,110)
    gz=np.full((400,400,3),(128,126,122),'uint8');[cv2.circle(gz,(20+40*i,20+40*j),11,(30,30,30),-1,cv2.LINE_AA) for i in range(10) for j in range(10)];s.koy('delik',gz,2220,1500,140);s.koy('etek',kes(W,1040,404,1260,460,900,229),2640,1500,120)
    HW=.55;IW=.42
    for g in(1,-1):
        s.boru([(X3(625),g*IW,Z3(905)),(X3(1035),g*IW,Z3(440))],.035,'galv',6);s.boru([(X3(690),g*IW,Z3(905)),(X3(1045),g*IW,Z3(500))],.022,'galv',5)
        for a in(1036,1246): s.boru([(X3(a),g*HW*.93,Z3(895)),(X3(a),g*HW*.93,Z3(455))],.032,'galv',8)
        s.boru([(X3(640),g*HW*.86,Z3(895)),(X3(1246),g*HW*.93,Z3(895))],.032,'galv',8);s.boru([(X3(1050),g*HW*.93,Z3(470)),(X3(1235),g*HW*.93,Z3(880))],.024,'galv',7);s.boru([(X3(845),g*HW*.9,Z3(720)),(X3(1036),g*HW*.93,Z3(885))],.024,'galv',7)
        s.boru([(X3(612),g*(IW+.04),Z3(890)),(X3(612),g*(IW+.04),Z3(690)),(X3(620),g*(IW+.04),Z3(655)),(X3(1010),g*(IW+.04),Z3(210)),(X3(1035),g*(IW+.06),Z3(205)),(X3(1036),g*(IW+.10),Z3(300))],.024,'boya',7);s.boru([(X3(615),g*(IW+.04),Z3(780)),(X3(1030),g*(IW+.06),Z3(310))],.02,'boya',6);s.boru([(X3(775),g*(IW+.04),Z3(484)),(X3(915),g*IW,Z3(612))],.02,'boya',6)
        s.boru([(X3(1040),g*HW,Z3(405)),(X3(1040),g*HW,Z3(190)),(X3(1060),g*HW,Z3(163)),(X3(1230),g*HW,Z3(163)),(X3(1250),g*HW,Z3(190)),(X3(1250),g*HW,Z3(405))],.024,'boya',7);s.boru([(X3(1040),g*HW,Z3(292)),(X3(1250),g*HW,Z3(292))],.02,'boya',6)
        for a in(700,1200):
            s.boru([(X3(a),g*.46,Z3(895)),(X3(a),g*.46,Z3(925))],.045,'galv',8);kutu(s,(X3(a)-.05,g*.46-.035,Z3(950)),(X3(a)+.05,g*.46+.035,Z3(915)),{},'galv');s.boru([(X3(a),g*.46-.028,.105),(X3(a),g*.46+.028,.105)],.105,'lastik',16);s.boru([(X3(a),g*.46-.03,.105),(X3(a),g*.46+.03,.105)],.055,'galv',12)
        for a in(745,1248): s.boru([(X3(a),g*(HW+.13),.02),(X3(a),g*(HW+.13),Z3(845)),(X3(a),g*(HW+.13)+.06,Z3(845)),(X3(a),g*(HW+.13)+.06,Z3(825))],.016,'galv',6);s.boru([(X3(a),g*(HW+.13),0),(X3(a),g*(HW+.13),.025)],.065,'galv',12);s.boru([(X3(a),g*HW*.9,Z3(895)),(X3(a),g*(HW+.13),Z3(895))],.028,'galv',6)
    s.boru([(X3(1250),-HW,Z3(200)),(X3(1250),-HW,Z3(163)),(X3(1250),HW,Z3(163)),(X3(1250),HW,Z3(200))],.024,'boya',7);s.boru([(X3(1250),-HW,Z3(292)),(X3(1250),HW,Z3(292))],.02,'boya',6);s.boru([(X3(1246),-HW*.93,Z3(470)),(X3(1246),HW*.93,Z3(880))],.022,'galv',6);s.boru([(X3(1246),HW*.93,Z3(470)),(X3(1246),-HW*.93,Z3(880))],.022,'galv',6)
    s.boru([(X3(1036),y,Z3(212)-.16*(1-(y/(IW+.05))**2)) for y in np.linspace(-IW-.05,IW+.05,9)],.010,'koyu',5);kutu(s,(X3(1268),-HW-.02,Z3(460)),(X3(1030),HW+.02,Z3(425)),{'z+':'delik','y-':'etek','y+':'etek','x-':'etek','x+':'etek'},'galv')
    for y0,y1,a0,a1 in((-HW-.02,-HW,1268,1030),(HW,HW+.02,1268,1030),(-HW,HW,1268,1262)): kutu(s,(X3(a0),y0,Z3(425)),(X3(a1),y1,Z3(405)),{},'etek')
    for i in range(8): t=(i+.25)/8.2;a=625+(1035-625)*t;b=905-(905-440)*t;kutu(s,(X3(a+30),-IW,Z3(b)-.03),(X3(a-26),IW,Z3(b)),{'z+':'baklava'},'galv')
    s.yaz('SM_HV_MkMerdiven');s.V,s.F,s.U=[],[],[]
if 'Cev' in AR:                                                               # hoparlör ve siren direği, sarı duba, beton tekerlek durdurucu, ahşap bariyer (paftalar 19, 20)
    s=bas('MkCev',2048);D_=cv2.imread(M_+'19_siren_diregi.jpg');B_=cv2.imread(M_+'20_duba_bariyer.jpg')
    s.koy('boru',kes(D_,272,860,306,1240,150,1500),0,0,120);s.koy('kaide',kes(D_,160,1346,394,1400,600,140),160,0,235);s.koy('kutuF',kes(D_,1162,856,1262,984,300,384),160,150,130);s.koy('kutuY',kes(D_,660,856,712,984,156,384),470,150,130);s.koy('govde',kes(D_,244,140,334,200,330,220),640,150,120);s.koy('dis',kes(D_,572,232,690,350,360,360),980,0,150)
    s.koy('ic',kes(D_,1444,1112,1670,1346,400,414),1350,0,190);s.koy('cam',kes(D_,260,70,318,128,200,200),1760,0,60);s.koy('duba',kes(B_,152,268,264,826,260,1290),160,550,130);s.koy('kub',kes(B_,170,234,246,258,200,64),430,550,220);s.koy('flans',kes(B_,118,848,296,866,400,42),430,620,170)
    s.koy('betY',kes(B_,972,264,1606,370,1300,217),430,680,235);s.koy('betU',kes(B_,972,450,1606,520,1300,144),430,905,235);s.koy('betE',kes(B_,985,760,1056,880,150,254),1740,680,235);s.koy('tahta',kes(B_,1762,502,1984,566,900,260),430,1060,200);s.koy('tahta2',kes(B_,1762,722,1984,776,900,220),430,1330,200);s.koy('ayak',kes(B_,1758,580,1768,840,40,800),1400,1060,150);s.koy('flas',kes(B_,1908,398,1968,456,200,200),1460,1060,70);s.koy('arka',kes(B_,1768,694,1940,712,580,64),1460,1280,210)
    def torna(c,ax,prof,uv,n=16,ters=False,kap=()):                           # c'den ax boyunca (uzaklık, yarıçap); uv(açı, i) -> (ad,u,v)
        a=np.array(ax,float);a/=np.linalg.norm(a);e1=np.cross((0,0,1.) if abs(a[2])<.9 else (0,1.,0),a);e1/=np.linalg.norm(e1);e2=np.cross(a,e1);c=np.array(c,float)
        f=lambda i,j:tuple(c+a*prof[i][0]+prof[i][1]*(e1*math.cos(2*math.pi*j/n)+e2*math.sin(2*math.pi*j/n)))
        for i in range(len(prof)-1):
            for j in range(n):
                Q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];P=[f(*k) for k in Q];T_=[s.u(*uv(2*math.pi*k[1]/n,k[0])) for k in Q];s.q(P[::-1] if ters else P,T_[::-1] if ters else T_)
    ON=lambda ad,Z0,Z1,pr:(lambda t,i:(ad,.5+.48*math.cos(t),1-min(max((pr[i][0]-Z0)/(Z1-Z0),0),1)*.98-.01))     # öne bakan resim iki yana da sarılır
    zs=lambda b:(1408-b)/302.
    # ---- direk
    kutu(s,(-.40,-.40,0),(.40,.40,.29),{k:'kaide' for k in('x-','x+','y-','y+')}|{'z+':'beton'});kutu(s,(-.28,-.28,.29),(.28,.28,.315),{},'pas')
    for a in(-.22,.22):
        for b in(-.22,.22): s.boru([(a,b,.30),(a,b,.42)],.018,'pas',6);s.boru([(a,b,.32),(a,b,.36)],.036,'pas',6)
    P1=[(.31,.076),(zs(652),.076)];torna((0,0,0),(0,0,1),P1,ON('boru',.31,3.4,P1),12);P2=[(zs(620),.062),(zs(228),.062)];torna((0,0,0),(0,0,1),P2,ON('boru',1.6,4.0,P2),12)
    for b in(626,644): s.boru([(0,0,zs(b)-.02),(0,0,zs(b)+.02)],.125,'galv',14)
    for k in range(8): t=k*math.pi/4;s.boru([(.10*math.cos(t),.10*math.sin(t),zs(654)),(.10*math.cos(t),.10*math.sin(t),zs(616))],.010,'pas',5)
    for b in(408,565,762,1130): s.boru([(0,0,zs(b)-.02),(0,0,zs(b)+.02)],.090,'galv',10)
    for t in range(4):
        i0=len(s.V);s.q([(.07,-.008,.315),(.19,-.008,.315),(.10,-.008,.52),(.07,-.008,.52)],[s.u('galv',.5,.5)]*4);s.q([(.07,.008,.315),(.07,.008,.52),(.10,.008,.52),(.19,.008,.315)],[s.u('galv',.5,.5)]*4);dondur(s,i0,(0,0,0),'z',t*math.pi/2)
    # kutu arkada (+Y), kablo solda
    kutu(s,(-.165,.11,zs(984)),(.165,.33,zs(856)),{'y+':'kutuF','x-':'kutuY','x+':'kutuY'},'galv')
    for b in(866,974): kutu(s,(-.20,.07,zs(b)-.025),(.20,.11,zs(b)+.025),{},'pas')
    s.boru([(0,.22,zs(856)),(0,.20,zs(800)),(0,.11,zs(740)),(0,.13,zs(640)),(0,.095,zs(560)),(0,.090,zs(360)),(0,.14,zs(335))],.020,'galv',7);s.boru([(0,.22,zs(984)),(0,.20,zs(1050)),(0,.10,zs(1110)),(0,.10,zs(1230)),(0,.20,.32)],.018,'galv',7)
    kutu(s,(-.095,-.095,zs(328)),(.095,.095,zs(258)),{},'galv')
    # dört hoparlör
    H_=[(.0,.068),(.10,.068),(.16,.078),(.25,.102),(.33,.140),(.40,.195),(.43,.232)]
    for k in range(4):
        t=math.pi/4+k*math.pi/2;d=np.array((math.cos(t),math.sin(t),0));c=d*.30+np.array((0,0,zs(288)))
        torna(c,d,H_,lambda a,i:('dis',1-(H_[i][0]/.43)*.96-.02,.5+.46*math.cos(a)*(H_[i][1]/.232)),18);I_=[(.42,.226),(.38,.175),(.31,.120),(.20,.080),(.12,.06)];R_i=lambda a,i:('ic',.5+.48*math.cos(a)*I_[i][1]/.226,.5+.48*math.sin(a)*I_[i][1]/.226);torna(c,d,I_,R_i,18)
        torna(c,d,[(.43,.232),(.42,.226)],lambda a,i:('galv',.5,.5),18);torna(c,d,[(.12,.045),(.34,.040),(.352,.028),(.352,.001)],lambda a,i:('kaide',.3+.2*math.cos(a),.4),10);torna(c,d,[(0,.001),(0,.068)],lambda a,i:('galv',.5+.3*math.cos(a),.5),12)
        for g in(-1,1): n_=np.array((-d[1],d[0],0))*g*.085;s.boru([tuple(d*.08+n_*.6+np.array((0,0,zs(288)))),tuple(d*.38+n_+np.array((0,0,zs(288))))],.014,'galv',5)
        s.boru([tuple(d*.34+np.array((0,0,zs(312)))),tuple(d*.24+np.array((0,0,zs(338)))),tuple(d*.08+np.array((0,0,zs(345))))],.008,'koyu',5)
    # siren gövdesi ve kafesli lamba
    G=[(zs(228),.085),(zs(206),.085)];torna((0,0,0),(0,0,1),G,lambda a,i:('galv',.5+.4*math.cos(a),.5),14);G2=[(zs(206),.085),(zs(206),.162),(zs(199),.162),(zs(199),.150),(zs(142),.150),(zs(142),.162),(zs(134),.162),(zs(134),.02)];torna((0,0,0),(0,0,1),G2,ON('govde',zs(206),zs(134),G2),20)
    L_=[(zs(134),.100),(zs(100),.100),(zs(80),.090),(zs(68),.060),(zs(63),.002)];torna((0,0,0),(0,0,1),L_,ON('cam',zs(134),zs(63),L_),16)
    for k in range(8): t=k*math.pi/4;s.boru([(r*math.cos(t),r*math.sin(t),z) for r,z in((.115,zs(134)),(.115,zs(92)),(.10,zs(70)),(.055,zs(56)),(0,zs(53)))],.006,'galv',4)
    for b,r in((108,.115),(82,.110)): s.boru([(r*math.cos(t),r*math.sin(t),zs(b)) for t in np.linspace(0,2*math.pi,17)],.006,'galv',4)
    s.yaz('SM_HV_MkSiren',False);s.V,s.F,s.U=[],[],[]
    # ---- duba: 105 cm, 18 cm; flanş ve altı cıvata
    K_1=[(.03,.09),(.985,.09)];torna((0,0,0),(0,0,1),K_1,ON('duba',.03,.985,K_1),20);K_2=[(.985,.09),(1.01,.082),(1.035,.060),(1.05,.001)];torna((0,0,0),(0,0,1),K_2,lambda a,i:('kub',.5+.45*math.cos(a)*K_2[i][1]/.09,.5+.45*math.sin(a)*K_2[i][1]/.09),20);K_3=[(0,.15),(.025,.15),(.03,.142),(.03,.088)];torna((0,0,0),(0,0,1),K_3,lambda a,i:('flans',.5+.48*math.cos(a),(.9,.4,.2,.05)[i]),20)
    for k in range(6): t=k*math.pi/3;p=(.122*math.cos(t),.122*math.sin(t));s.boru([(*p,.03),(*p,.052)],.016,'pas',6);s.boru([(*p,.03),(*p,.066)],.008,'pas',5)
    s.yaz('SM_HV_MkDuba',False);s.V,s.F,s.U=[],[],[]
    # ---- beton durdurucu: 180 x 25 x 20, kesiti eğik omuzlu; iki demir halka
    kes_=[(-.125,0),(.125,0),(.125,.05),(.075,.20),(-.075,.20),(-.125,.05)];n=6;X0,X1=-.90,.90
    for i in range(1,n):
        (y0,z0),(y1,z1)=kes_[i],kes_[(i+1)%n];ad,v0,v1=('betU',.95,.05) if i==3 else ('betY',1-z0/.2,1-z1/.2);W_=[(X0,y0,z0),(X1,y0,z0),(X1,y1,z1),(X0,y1,z1)];T_=[(0,v0),(1,v0),(1,v1),(0,v1)];s.q(W_[::-1],[s.u(ad,*t) for t in T_][::-1])
    for x,g in((X0,1),(X1,-1)): W_=[(x,y,z) for y,z in kes_];T_=[(.5+y/.26*g*-1,1-z/.2*.96-.02) for y,z in kes_];s.q(W_ if g<0 else W_[::-1],[s.u('betE',*t) for t in (T_ if g<0 else T_[::-1])])
    for x in(-.50,.50): s.boru([(x+.07*math.cos(t),0,.19+.085*math.sin(t)) for t in np.linspace(0,math.pi,9)],.009,'pas',6)
    s.yaz('SM_HV_MkBeton',False);s.V,s.F,s.U=[],[],[]
    # ---- bariyer: 120 x 60 x 95; açılır A ayak, dört tahta, çakar
    for g in(-1,1):
        y=lambda z:g*(.30-.27*z/.93)
        for x in(-.52,.52):
            i0=len(s.V);kutu(s,(x-.022,-.006,0),(x+.022,.006,.97),{'y-':'ayak','y+':'ayak'},'galv');kutu(s,(x-.022*(1 if x>0 else -1)-.005,-.022,0),(x-.022*(1 if x>0 else -1)+.005,.022,.97),{},'galv');dondur(s,i0,(0,0,0),'x',g*math.atan2(.27,.93));s.V[i0:]=[(p[0],p[1]+g*.30,p[2]) for p in s.V[i0:]]
        for z,h,ad in((.72,.19,'tahta'),(.26,.16,'tahta2')):
            i0=len(s.V);oy='y-' if g<0 else 'y+'
            for x0,x1 in((-.60,0),(0,.60)): kutu(s,(x0,-.012 if g>0 else -.030,z),(x1,.030 if g>0 else .012,z+h),{oy:ad,'y+' if g<0 else 'y-':'arka'},'arka')
            for x in(-.52,.52): [s.boru([(x,g*.030,z+h*v),(x,g*.038,z+h*v)],.012,'pas',6) for v in(.22,.78)]
            dondur(s,i0,(0,0,0),'x',g*math.atan2(.27,.93)*1.);s.V[i0:]=[(p[0],p[1]+g*.30,p[2]) for p in s.V[i0:]]
    s.boru([(-.54,0,.945),(.54,0,.945)],.010,'pas',6);kutu(s,(.30,-.035,.955),(.42,.035,1.06),{},'sari')
    for g in(-1,1): torna((.36,0,1.145),(0,g,0),[(0,.085),(.030,.083),(.042,.070),(.046,.001)],lambda a,i:('flas',.5+.47*math.cos(a)*(1,.97,.8,0)[i],.5+.47*math.sin(a)*(1,.97,.8,0)[i]),20)
    s.yaz('SM_HV_MkBariyer');s.V,s.F,s.U=[],[],[]
def torna(c,ax,prof,uv,n=16,ters=False,kap=()):                           # c'den ax boyunca (uzaklık, yarıçap); uv(açı, i) -> (ad,u,v)
    a=np.array(ax,float);a/=np.linalg.norm(a);e1=np.cross((0,0,1.) if abs(a[2])<.9 else (0,1.,0),a);e1/=np.linalg.norm(e1);e2=np.cross(a,e1);c=np.array(c,float)
    f=lambda i,j:tuple(c+a*prof[i][0]+prof[i][1]*(e1*math.cos(2*math.pi*j/n)+e2*math.sin(2*math.pi*j/n)))
    for i in range(len(prof)-1):
        for j in range(n):
            Q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];P=[f(*k) for k in Q];T_=[s.u(*uv(2*math.pi*k[1]/n,k[0])) for k in Q];s.q(P[::-1] if ters else P,T_[::-1] if ters else T_)
def dolgun(t):                                                                  # kesitin kenarında kalan açık fon komşu renkle kapanır
    m=cv2.dilate(((t.min(2)>150)&(t.max(2).astype(int)-t.min(2)<26)).astype('uint8'),np.ones((7,7)));return cv2.inpaint(t,m,5,cv2.INPAINT_TELEA)
if 'San' in AR:                                                               # sandık ve palet (pafta 24): gövde, arkadan menteşeli kapak, iki mandal, yonga dolgu
    s=bas('MkSan',2048);I=cv2.imread(M_+'24_sandik_palet.jpg');W,D,H,L=1.20,.90,.79,.06
    on=I[377:735,118:614].copy()
    for a,o in((84,58),(369,-60)): on[0:118,a-4:a+50]=on[0:118,a-4+o:a+50+o]                  # mandalın yeri: yanındaki tahta (mandal ayrı parçadır)
    s.koy('on',cv2.resize(dolgun(on),(1010,724),interpolation=cv2.INTER_CUBIC),0,0,215);s.koy('yan',dolgun(kes(I,740,377,1158,735,860,728)),0,730,215);s.koy('ust',cv2.resize(cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32([(2130,285),(2490,352),(2214,432),(1880,352)]),np.float32([(0,0),(800,0),(800,600),(0,600)])),(800,600)),(800,600)),1014,0,215)
    s.koy('mandal',kes(I,206,376,246,487,160,444),1820,0,110);s.koy('pOn',kes(I,92,738,638,820,1010,152),1014,604,225);s.koy('pYan',kes(I,705,738,1190,820,900,152),864,760,225);s.koy('lata',kes(I,166,690,568,734,900,98),864,916,225);s.koy('ic',kes(I,175,445,338,680,420,300),864,1020,225)
    r_=np.random.default_rng(8);y_=np.full((420,560,3),(70,112,146),'uint8')     # ince talaş (excelsior)
    for k in range(5200): p=r_.uniform(0,(560,420));t=r_.uniform(0,6.3);e=r_.uniform(14,46);b=r_.uniform(-.9,.9);Q=[p+e*u*np.array((math.cos(t+b*u),math.sin(t+b*u))) for u in np.linspace(0,1,6)];g=.45+.75*k/5200+r_.uniform(-.12,.12);cv2.polylines(y_,[np.int32(Q)],False,tuple(int(min(255,v*g)) for v in(118,176,214)),1,cv2.LINE_AA)
    s.koy('talas',y_,1300,1020,235)
    v=L/(H+L);u4=((0,1),(1,1),(1,0),(0,0));F4=lambda P,ad,T: s.q(P,[s.u(ad,*t) for t in T])
    def dort(z0,z1,v0,v1):
        a,b=W/2,D/2;T=((0,v1),(1,v1),(1,v0),(0,v0))
        F4([(-a,-b,z0),(a,-b,z0),(a,-b,z1),(-a,-b,z1)],'on',T);F4([(a,b,z0),(-a,b,z0),(-a,b,z1),(a,b,z1)],'on',T);F4([(a,-b,z0),(a,b,z0),(a,b,z1),(a,-b,z1)],'yan',T);F4([(-a,b,z0),(-a,-b,z0),(-a,-b,z1),(-a,b,z1)],'yan',T)
    dort(0,H,v,1);a,b,k=W/2-.035,D/2-.035,.30                                    # iç yüzler, kenar kalınlığı, dolgu
    for P in([(a,-b),(-a,-b)],[(a,b),(a,-b)],[(-a,b),(a,b)],[(-a,-b),(-a,b)]): F4([(*P[0],k),(*P[1],k),(*P[1],H),(*P[0],H)],'ic',u4)
    for P in([(-W/2,-D/2),(W/2,-D/2),(a,-b),(-a,-b)],[(W/2,-D/2),(W/2,D/2),(a,b),(a,-b)],[(W/2,D/2),(-W/2,D/2),(-a,b),(a,b)],[(-W/2,D/2),(-W/2,-D/2),(-a,-b),(-a,b)]): F4([(*p,H) for p in P],'lata',u4)
    n=6;hz=lambda i,j:k+.055*math.sin(i*1.9+j*.7)*math.cos(j*1.4+i*.3)-.05*math.exp(-((i-3)**2+(j-3)**2)/1.2)
    for i in range(n):
        for j in range(n): f=lambda i,j:(-a+2*a*i/n,-b+2*b*j/n,hz(i,j));F4([f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)],'talas',((i/n,1-j/n),((i+1)/n,1-j/n),((i+1)/n,1-(j+1)/n),(i/n,1-(j+1)/n)))
    F4([(-W/2,D/2,0),(W/2,D/2,0),(W/2,-D/2,0),(-W/2,-D/2,0)],'ic',u4);s.yaz('SM_HV_MkSandik',False);s.V,s.F,s.U=[],[],[]
    dort(0,L,0,v);F4([(-W/2,-D/2,L),(W/2,-D/2,L),(W/2,D/2,L),(-W/2,D/2,L)],'ust',u4);F4([(-W/2,D/2,.0),(W/2,D/2,.0),(W/2,-D/2,.0),(-W/2,-D/2,.0)],'ic',u4);s.V[:]=[(x,y-D/2,z) for x,y,z in s.V];s.yaz('SM_HV_MkKapak',False);s.V,s.F,s.U=[],[],[]      # sıfır: arka alt kenar, menteşe
    kutu(s,(-.030,-.016,-.145),(.030,0,.0),{'y-':'mandal'},'galv');s.yaz('SM_HV_MkMandal',False);s.V,s.F,s.U=[],[],[]                                                        # sıfır: üst kenarı; öne döner
    P,Q,z0=1.22,1.02,.142                                                        # palet 122 x 102 x 14
    for i in range(7): y=-Q/2+.055+i*(Q-.11)/6;kutu(s,(-P/2,y-.055,.118),(P/2,y+.055,z0),{k:'lata' for k in('z+','z-','y-','y+')},'lata')
    for x in(-P/2+.05,0,P/2-.05): kutu(s,(x-.05,-Q/2,.024),(x+.05,Q/2,.118),{'x-':'pYan','x+':'pYan','y-':('lata',0,0,.12,1),'y+':('lata',.5,0,.62,1)},'lata')
    for y in(-Q/2+.06,0,Q/2-.06): kutu(s,(-P/2,y-.06,0),(P/2,y+.06,.024),{k:'lata' for k in('z+','z-','y-','y+')},'lata')
    s.yaz('SM_HV_MkPalet');s.V,s.F,s.U=[],[],[]
if 'Fork' in AR:                                                              # forklift (pafta 25): gövde, direk, çatal arabası, direksiyon, kol; ön dingil x = 0, +X ön, metre
    from mathutils.geometry import tessellate_polygon
    s=bas('MkFork',2048);I=cv2.imread(M_+'25_forklift.jpg');k_=.003485;X=lambda p:(828-p)*k_;Z=lambda p:(897-p)*k_
    s.koy('yan',dolgun(kes(I,790,588,1356,862,1130,547)),0,0,140);s.koy('arka',dolgun(kes(I,1452,592,1780,866,640,535)),1140,0,140);s.koy('sar',kes(I,1240,1020,1300,1150,200,160) if 0 else kes(I,960,745,1130,840,400,220),1140,545,140)
    s.koy('direk',kes(I,742,330,770,700,110,900),0,560,170);s.koy('catal',kes(I,126,738,418,862,700,297),120,560,150);s.koy('dis',kes(I,560,878,712,890,500,60),120,865,110);s.koy('teker',kes(I,1650,1040,1912,1340,460,460) if 0 else kes(I,746,735,910,899,470,470),1560,545,200);s.koy('teker2',kes(I,1162,765,1297,899,400,400),120,935,200)
    s.koy('zincir',kes(I,246,560,256,800,40,760),1140,775,120);s.renk('kilit_',(46,44,42),190);s.renk('kara',(44,46,48),150);s.renk('lamba',(214,210,190),70);s.renk('kir_',(160,30,26),70)
    def levha(P,y0,y1,ad,x0,z0,w,h,kenar='sar',ark=()):                       # yan görünüşteki çokgen: iki yüz + kenar
        p2=[(X(a),Z(b)) for a,b in P];T=tessellate_polygon([[(x,0,z) for x,z in p2]])
        uv=lambda x,z:s.u(ad,((828-x/k_)-x0)/w,((897-z/k_)-z0)/h)
        for t in T:
            a=[p2[i] for i in t];c=(a[1][0]-a[0][0])*(a[2][1]-a[0][1])-(a[2][0]-a[0][0])*(a[1][1]-a[0][1]);a=a if c>0 else a[::-1]
            s.q([(x,y0,z) for x,z in a],[uv(x,z) for x,z in a]);s.q([(x,y1,z) for x,z in a[::-1]],[uv(x,z) for x,z in a[::-1]])
        n=len(p2);yon=1 if sum(p2[i][0]*p2[(i+1)%n][1]-p2[(i+1)%n][0]*p2[i][1] for i in range(n))>0 else -1
        for i in range(n):
            a,b=p2[i],p2[(i+1)%n];Q=[(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])];Q=Q if yon<0 else Q[::-1]
            if i in ark: g=lambda p:s.u('arka',.5-p[1]/(y1-y0)*.94,1-(p[2]-Z(857))/(Z(590)-Z(857)));s.q(Q,[g(p) for p in Q])
            else: s.q(Q,[s.u(kenar,*t) for t in((.05,.95),(.95,.95),(.95,.05),(.05,.05))])
    G=[(843,706),(886,590),(922,597),(905,690),(1005,690),(1018,632),(1040,612),(1165,612),(1190,596),(1318,598),(1340,625),(1352,715),(1352,830),(1345,846),(1300,848),(1297,800),(1262,752),(1195,752),(1165,790),(1143,855),(935,855),(905,745),(870,722)]
    levha(G,-.50,.50,'yan',790,588,566,274,ark=(9,10,11,12))
    for g in(-1,1): levha([(790,706),(843,706),(870,718),(905,745),(922,790),(912,792),(896,755),(862,728),(790,714)],*( (-.575,-.50) if g<0 else (.50,.575)),'yan',790,588,566,274)
    kutu(s,(X(1140),-.42,Z(840)),(X(760),.42,Z(720)),{},'kara')
    def teker(x,z,r,w,ad):
        for g in(-1,1):
            y=g*.51;torna((x,y-w/2*g,z),(0,g,0),[(0,r*.96),(.015,r),(w-.015,r),(w,r*.96)],lambda a,i:('lastik',.5+.4*math.cos(a),.2+.2*i),22);torna((x,y+w/2*g,z),(0,g,0),[(0,r*.96),(.002,.001)],lambda a,i:(ad,.5+(.485 if i==0 else 0)*math.cos(a),.5-(.485 if i==0 else 0)*math.sin(a)*1),22)
    teker(0,Z(817),.286,.17,'teker');teker(X(1229),Z(832),.234,.15,'teker2')
    for g in(-1,1): s.boru([(X(860),g*.46,Z(700)),(X(925),g*.46,Z(372)),(X(945),g*.46,Z(336)),(X(985),g*.46,Z(325)),(X(1168),g*.46,Z(330)),(X(1200),g*.46,Z(352)),(X(1229),g*.46,Z(604))],.028,'kara',8);torna((X(903),g*.52,Z(395)),(1,0,0),[(-.05,.03),(0,.065),(.03,.068)],lambda a,i:('kara',.5+.3*math.cos(a),.5),14);torna((X(903),g*.52,Z(395)),(1,0,0),[(.03,.062),(.032,.001)],lambda a,i:('lamba',.5+.3*math.cos(a),.5),14);torna((X(1350),g*.36,Z(690)),(-1,0,0),[(0,.035),(.02,.030),(.022,.001)],lambda a,i:('kir_',.5+.3*math.cos(a),.5),12)
    for p in np.linspace(985,1168,8): kutu(s,(X(p)-.012,-.46,Z(327)-.02),(X(p)+.012,.46,Z(327)+.02),{},'kara')
    kutu(s,(X(1165),-.24,Z(612)),(X(1040),.24,Z(588)),{},'kilit_');[kutu(s,(X(1160),y-.075,Z(590)),(X(1046),y+.075,Z(580)),{},'kilit_') for y in(-.155,0,.155)]
    i0=len(s.V);kutu(s,(-.06,-.23,0),(0,.23,.34),{},'kilit_');[kutu(s,(0,y-.07,.04),(.035,y+.07,.32),{},'kilit_') for y in(-.15,0,.15)];q0=.20;s.V[i0:]=[(X(1142)+a*math.cos(q0)-c*math.sin(q0),b,Z(590)+a*math.sin(q0)+c*math.cos(q0)) for a,b,c in s.V[i0:]]
    s.boru([(X(905),0,Z(640)),(X(975),0,Z(520))],.032,'kara',8);kutu(s,(X(1000),-.40,Z(692)),(X(905),.40,Z(688)),{},'kara')
    # direk: iki dış ray, üst ve orta bağ, silindir, iki zincir
    for g in(-1,1):
        for a,b in((.215,.262),(.300,.345)): kutu(s,(X(800),g*b if g<0 else a,.10),(X(742),g*a if g<0 else b,Z(280)),{y:'direk' for y in('x+','x-','y+','y-')},'direk')
        s.boru([(X(785),g*.055,.30),(X(785),g*.055,1.28)],.010,'zincir',5);s.boru([(X(800),g*.30,Z(660)),(X(850),g*.34,Z(686))],.028,'kara',8)
    for z in(Z(300),Z(383)): kutu(s,(X(832),-.36,z-.022),(X(800),.36,z+.022),{},'kara')
    s.boru([(X(785),0,.16),(X(785),0,.92)],.050,'kara',10);s.boru([(X(785),0,.92),(X(785),0,1.26)],.030,'galv',10);s.boru([(X(785),-.07,1.28),(X(785),.07,1.28)],.045,'kara',12)
    G0=(list(s.V),list(s.F),list(s.U));dx,dz=X(983),Z(507);d=np.array((.0,0,1.))
    def simit(c,e): c=np.array(c,float);e=np.array(e,float);s.boru([tuple(c+.165*(math.cos(t)*e+math.sin(t)*np.array((0,1.,0)))) for t in np.linspace(0,2*math.pi,21)],.013,'kara',6);[s.boru([tuple(c),tuple(c+.165*(math.cos(t)*e+math.sin(t)*np.array((0,1.,0))))],.008,'kara',4) for t in(0,2.1,4.2)]
    simit((dx,0,dz),(-.84,0,.0+.54*-1));s.yaz('SM_HV_MkFork',False)
    s.V,s.F,s.U=[list(v) for v in G0];s.yaz('SM_DV_Kabin8',False);s.V,s.F,s.U=[],[],[]
    simit((0,0,0),(0,0,1.));s.yaz('SM_DV_Direksiyon8',False);s.V,s.F,s.U=[],[],[]
    s.boru([(0,0,0),(.03,0,.17)],.007,'kara',5);s.boru([(.03,0,.165),(.034,0,.20)],.016,'kara',8);s.yaz('SM_DV_Vites8',False);s.V,s.F,s.U=[],[],[]
    x0=X(740)+.012                                                               # çatal arabası: sıfır yerde; iki çatal, ızgara
    for z in(.13,.47): kutu(s,(x0,-.50,z),(x0+.045,.50,z+.10),{'x+':('catal',0,.0,1,.24)},'direk')
    for y in(-.49,-.02,.45): kutu(s,(x0,y,.13),(x0+.03,y+.04,.57),{},'direk')
    for g in(-1,1):
        y=g*.28;kutu(s,(x0+.045,y-.055,.03),(x0+.085,y+.055,.60),{},'direk');P=[(x0+.045,.0),(x0+.085,.045),(x0+.25,.045),(1.26,.018),(1.27,.008),(1.26,.0)]
        s.q([(a,y-.055,z) for a,z in P],[s.u('dis',(a-x0)/.97,.5)]*len(P));s.q([(a,y+.055,z) for a,z in P[::-1]],[s.u('dis',(a-x0)/.97,.5) for a,z in P[::-1]])
        for (a,za),(b,zb) in zip(P,P[1:]+P[:1]): s.q([(a,y-.055,za),(a,y+.055,za),(b,y+.055,zb),(b,y-.055,zb)],[s.u('dis',(a-x0)/.97,1),s.u('dis',(a-x0)/.97,0),s.u('dis',(b-x0)/.97,0),s.u('dis',(b-x0)/.97,1)])
    s.yaz('SM_HV_MkCatal');s.V,s.F,s.U=[],[],[]
    print('direksiyon',(dx,0,dz),'goz',(X(1090),0,Z(330)-.35),'burun',X(742),'arka',X(1352))

if 'Jen' in AR:                                                               # römorklu dizel jeneratör (pafta 26) ve variller (pafta 27); dingil x = 0, +X çeki oku, metre
    s=bas('MkJen',2048);I=cv2.imread(M_+'26_jenerator.jpg');k_=.00614;e=1.61;R_=lambda x0,y0,x1,y1,w,h:kes(I,round(x0*e),round(y0*e),round(x1*e),round(y1*e),w,h);X=lambda p:(643-p)*k_;Z=lambda p:(487-p)*k_
    on=R_(84,221,264,398,560,560);on[240:,280:]=on[240:,:280][:,::-1]
    s.koy('yan',R_(473,222,769,397,950,560),0,0,150);s.koy('on',on,960,0,150);s.koy('arka',R_(876,221,1052,397,520,560),1525,0,150);s.koy('teker',R_(585,380,701,492,460,460),0,570,200);s.koy('sac',R_(630,300,720,350,500,280),470,570,150);s.koy('camur',R_(600,362,690,384,420,120),470,860,160);s.koy('boru',R_(512,178,528,216,120,300),980,570,170);s.koy('direk',R_(399,372,408,470,60,420),1110,570,170)
    s.renk('kara',(26,26,27),190);s.renk('kir_',(120,22,20),80);s.renk('tur_',(170,84,16),80);s.renk('ibre',(12,12,12),160);s.renk('kol',(168,166,160),90)
    b0,b1,h=X(769),X(473),.55;zb,zt=Z(397),Z(222);kutu(s,(b0,-h,zb),(b1,h,zt),{'y+':'yan','y-':'yan','x+':'on','x-':'arka'},'sac');kutu(s,(b0-.03,-h-.02,zt),(b1+.02,h+.02,zt+.03),{},'sac')
    kutu(s,(X(787),-h-.01,Z(414)),(X(473),h+.01,Z(397)),{},'sac');kutu(s,(-.05,-.62,Z(438)-.03),(.05,.62,Z(438)+.03),{},'kara')
    for g in(-1,1):
        r=.335;w=.17;y=g*.69;torna((0,y-w/2*g,Z(438)+.035),(0,g,0),[(0,r*.80),(.0,r*.95),(.02,r),(w-.02,r),(w,r*.95)],lambda a,i:('kara',.5+.4*math.cos(a),.2+.15*i),24);torna((0,y+w/2*g,Z(438)+.035),(0,g,0),[(0,r*.95),(-.035,r*.55),(-.02,.001)],lambda a,i:('teker',.5+(.47,.27,0)[i]*math.cos(a),.5-(.47,.27,0)[i]*math.sin(a)),24)
        P=[(X(572),Z(412)),(X(585),Z(380)),(X(606),Z(363)),(X(676),Z(363)),(X(700),Z(385)),(X(713),Z(414))]
        for a,b in zip(P,P[1:]):
            Q=[(a[0],g*h,a[1]),(a[0],g*.79,a[1]),(b[0],g*.79,b[1]),(b[0],g*h,b[1])];T=[s.u('sac',*t) for t in((.02,.02),(.02,.98),(.98,.98),(.98,.02))]
            s.q(Q if g<0 else Q[::-1],T);s.q([(x,y,z-.012) for x,y,z in(Q[::-1] if g<0 else Q)],T);kn=[(a[0],g*.79,a[1]),(a[0],g*.79,a[1]-.05),(b[0],g*.79,b[1]-.05),(b[0],g*.79,b[1])];s.q(kn if g<0 else kn[::-1],T);s.q(kn[::-1] if g<0 else kn,T)
        s.boru([(X(473),g*.42,Z(410)),(X(365),g*.05,Z(410))],.040,'sac',4);yj=g*.60;s.boru([(X(760),yj,.02),(X(760),yj,Z(384))],.026,'direk',8);kutu(s,(X(760)-.07,yj-.06,0),(X(760)+.07,yj+.06,.015),{},'sac')
        for q in(.40,.52): torna((X(787),g*q,Z(406)),(-1,0,0),[(0,.034),(.018,.030),(.02,.001)],lambda a,i:('kir_',.5+.3*math.cos(a),.5),12)
        torna((X(486),g*(h+.01),Z(405)),(0,g,0),[(0,.026),(.014,.022),(.016,.001)],lambda a,i:('tur_',.5+.3*math.cos(a),.5),12)
        yc=-.27*g+.0;[s.boru([(b0-.03-.016*q,yc+(.135-.008*q)*math.cos(t),Z(346)+(.20-.010*q)*math.sin(t)) for t in np.linspace(0,2*math.pi,23)],.0105,'kara',5) for q in range(3)]
    kutu(s,(X(392),-.06,Z(418)),(X(365),.06,Z(400)),{},'sac');s.boru([(X(343)+.055*math.cos(t)-.01,0+.055*math.sin(t),Z(409)) for t in np.linspace(0,2*math.pi,17)],.018,'direk',6)
    s.boru([(X(403),.09,.02),(X(403),.09,Z(368))],.030,'direk',8);kutu(s,(X(403)-.07,.03,0),(X(403)+.07,.15,.015),{},'sac');s.boru([(X(403),.09,Z(368)),(X(403)-.13,.09,Z(367)),(X(403)-.13,.09,Z(353))],.010,'kara',5)
    s.boru([(X(520),.30,zt),(X(520),.30,Z(188)),(X(536),.30,Z(172))],.046,'boru',12);s.boru([(X(617)+.05*math.cos(t),0,zt+.055+.045*math.sin(t)) for t in np.linspace(0,2*math.pi,15)],.011,'direk',5)
    s.yaz('SM_HV_MkJen');s.V,s.F,s.U=[],[],[]
    kutu(s,(-.002,-.0015,-.004),(0,.0015,.036),{},'ibre');s.yaz('SM_HV_MkIbre');s.V,s.F,s.U=[],[],[]
    s.boru([(0,0,0),(-.045,0,.0)],.007,'kol',8);s.boru([(-.040,0,0),(-.055,0,0)],.011,'kol',8);s.yaz('SM_HV_MkSalter');s.V,s.F,s.U=[],[],[]
    s.boru([(.72,-1.015,1.215),(.72,-1.02,1.16),(.72,-.96,1.02),(.72,-.80,.95),(.72,-.66,1.02),(.72,-.60,1.10),(.72,-.55,1.12)],.013,'kara',7);torna((.72,-.55,1.12),(0,-1,0),[(0,.040),(.012,.040),(.014,.026),(.045,.024),(.047,.013)],lambda a,i:('direk',.5+.3*math.cos(a),.5),14);s.yaz('SM_HV_MkHortum');s.V,s.F,s.U=[],[],[]   # pompadan depoya, jeneratörün ekseninde
    py=lambda p:(964-p)/176*2*h;print('arka yuz x',b0,'gosterge y,z',[(round(py(a),3),round(Z(b),3)) for a,b in((919,262),(944,262),(966,261),(1013,280))],'egzoz',(X(536),.30,Z(172)),'kanca x',X(343))
if 'Var' in AR:
    s=bas('MkVar',1024);I=cv2.imread(M_+'27_variller.jpg');e=1.61;R_=lambda x0,y0,x1,y1,w,h:kes(I,round(x0*e),round(y0*e),round(x1*e),round(y1*e),w,h)
    def boya(t,c): g=cv2.cvtColor(t,cv2.COLOR_BGR2GRAY).astype(float);hs=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);m=np.clip((hs[...,1].astype(float)-60)/60,0,1)*(abs(hs[...,0].astype(int)-104)<16);k=np.array(c)/60.;return np.clip(t*(1-m[...,None])+g[...,None]*k*m[...,None],0,255).astype('uint8')
    ma=R_(112,275,306,556,340,480);us=R_(104,631,312,839,300,300);us[:,150:]=us[:,:150][:,::-1];ye=R_(664,275,858,556,340,480);kz=boya(ma,(34,38,104))
    s.koy('ma',ma,0,0,130);s.koy('ye',ye,340,0,130);s.koy('kz',kz,680,0,150);s.koy('uma',us,0,490,130);s.koy('uye',boya(us,(38,62,56)),300,490,130);s.koy('ukz',boya(us,(34,38,104)),600,490,150);s.koy('dokum',R_(233,140,266,190,120,180),900,490,120);s.koy('boru',R_(256,195,268,238,60,100),900,675,110);s.renk('jant',(70,68,64),130);s.renk('yakit',(40,120,190),40)
    H,r=.88,.285
    PR=[(0,r*.96),(0,r+.005),(.012,r+.005),(.016,r-.004)]+[(z,r-(.004 if q%2 else .0)) for q,z in enumerate((.10,.115,.13,.145,.16,.175,.19,.205))]+[(.272,r-.002),(.284,r+.008),(.296,r-.002),(.574,r-.002),(.586,r+.008),(.598,r-.002)]+[(z,r-(.004 if q%2 else .0)) for q,z in enumerate((.665,.68,.695,.71,.725,.74,.755,.77))]+[(.864,r-.004),(.868,r+.005),(.88,r+.005),(.88,r*.97),(.862,r*.965)]
    for ad,al,ul in(('Mavi','ma','uma'),('Yesil','ye','uye'),('Kirmizi','kz','ukz')):
        torna((0,0,0),(0,0,1),PR,lambda a,i:(al,.5+.48*math.cos(a),1-min(max(PR[i][0]/H,.01),.99)),28)
        for z,sg in((.862,1),(.012,-1)): torna((0,0,z),(0,0,1),[(0,r*.966),(.0004*sg,.001)],lambda a,i:(ul,.5+(.47 if i==0 else 0)*math.cos(a),.5-(.47 if i==0 else 0)*math.sin(a)),28,ters=sg<0)
        for x in((-.19,.19) if ad!='Mavi' else(-.19,)): torna((x,0,.861),(0,0,1),[(0,.034),(.016,.034),(.016,.022),(.008,.021),(.008,.001)],lambda a,i:('jant',.5+.3*math.cos(a),.5),14)
        s.yaz('SM_HV_MkVaril'+ad);s.V,s.F,s.U=[],[],[]
    s.boru([(0,0,0),(0,0,.155)],.017,'boru',10);torna((0,0,0),(0,0,1),[(-.004,.036),(.022,.034),(.022,.018)],lambda a,i:('jant',.5+.3*math.cos(a),.5),14)
    torna((0,-.045,.225),(0,1,0),[(0,.001),(0,.074),(.012,.080),(.078,.080),(.09,.074),(.09,.001)],lambda a,i:('dokum',.5+(0,.42,.46,.46,.42,0)[i]*math.cos(a),.5-(0,.42,.46,.46,.42,0)[i]*math.sin(a)),18)
    for t in range(6): a=t*math.pi/3;s.boru([(.080*math.cos(a),-.05,.225+.080*math.sin(a)),(.080*math.cos(a),.05,.225+.080*math.sin(a))],.010,'dokum',6)
    s.boru([(0,0,.295),(0,0,.36)]+[(-.055+.055*math.cos(t),0,.36+.062*math.sin(t)) for t in np.linspace(.2,math.pi*.86,9)]+[(-.125,0,.345)],.016,'boru',10);s.yaz('SM_HV_MkPompa');s.V,s.F,s.U=[],[],[]
    s.boru([(0,0,0),(0,-.035,0)],.012,'dokum',8);s.boru([(0,-.030,0),(.135,-.038,0)],.010,'dokum',7);s.boru([(.135,-.030,0),(.135,-.125,0)],.013,'jant',8);s.yaz('SM_HV_MkPompaKol');s.V,s.F,s.U=[],[],[]
def halka(c,d,yan,L,B,r,ad='zin'):                                       # tek bakla: iki yarım daire, iki kol
    c=np.array(c,float);d=np.array(d,float);d/=np.linalg.norm(d);u=np.array(yan,float);u=u-d*(u@d);u/=np.linalg.norm(u);P=[]
    for sg,a0 in((1,0),(-1,math.pi)):
        for a in np.linspace(0,math.pi,4): P.append(tuple(c+sg*d*(L/2-B/2)+B/2*(math.cos(a+a0)*u+math.sin(a+a0)*d)))
    P.append(P[0]);s.boru(P,r,ad,4)
if 'Vin' in AR:                                                               # zincirli vinç ve ray arabası (pafta 22), taşınır portal; +X ray boyu, sıfır: rayın alt yüzü (vinç), yer (portal), bağ (kanca)
    s=bas('MkVin',1024);I=cv2.imread(M_+'22_zincirli_vinc.jpg');e=1.61;k_=.00213;R_=lambda x0,y0,x1,y1,w,h:kes(I,round(x0*e),round(y0*e),round(x1*e),round(y1*e),w,h);X=lambda p:(p-243)*k_;Z=lambda p:(136-p)*k_
    s.koy('araba',dolgun(R_(184,90,304,184,380,300)),0,0,130);s.koy('govde',dolgun(R_(170,202,318,378,380,452)),0,305,130);s.koy('govark',dolgun(R_(894,202,1042,378,380,452)),385,305,130);s.koy('ray',R_(96,50,176,132,300,300),385,0,170);s.koy('blok',dolgun(R_(247,484,293,520,150,120)),770,305,130);s.koy('celik_',R_(500,790,590,850,200,130),770,430,70);s.koy('teker',R_(570,80,606,134,110,150),690,0,110);s.koy('san',R_(1370,345,1420,400,200,220),770,565,140);s.renk('zin',(92,88,84),90);s.renk('boya',(178,132,40),150)
    def pl(P,y0,y1,ad,b):                                                     # dışbükey ön yüz çokgeni, iki yüzü resimli
        x0,z0,w,h=b;p2=[(X(a),Z(c)) for a,c in P];uv=lambda a,c,g:s.u(ad,((a-x0)/w if g else 1-(a-x0)/w),(c-z0)/h);n=len(P);sa=sum(p2[i][0]*p2[(i+1)%n][1]-p2[(i+1)%n][0]*p2[i][1] for i in range(n));o=list(range(n)) if sa>0 else list(range(n))[::-1]
        s.q([(p2[i][0],y0,p2[i][1]) for i in o],[uv(*P[i],True) for i in o]);s.q([(p2[i][0],y1,p2[i][1]) for i in o[::-1]],[uv(*P[i],True) for i in o[::-1]])
        for i,j in zip(o,o[1:]+o[:1]): a,c=p2[i],p2[j];s.q([(a[0],y0,a[1]),(a[0],y1,a[1]),(c[0],y1,c[1]),(c[0],y0,c[1])],[s.u('san',*t) for t in((.1,.1),(.1,.3),(.9,.3),(.9,.1))])
    TP=[(184,92),(302,92),(302,137),(262,183),(226,183),(184,137)];GP=[(175,243),(200,232),(225,205),(262,205),(288,232),(312,243),(315,290),(303,345),(243,376),(186,345),(172,290)]
    for g in(-1,1):
        pl(TP,g*.088-.006,g*.088+.006,'araba',(184,90,120,94))
        for px in(203,284): torna((X(px),g*.030,Z(104)),(0,g,0),[(0,.072),(.004,.074),(.010,.074),(.012,.060),(.038,.056),(.040,.001)],lambda a,i:('teker',.5+.45*math.cos(a),.2+.1*i),20);torna((X(px),g*.094,Z(104)),(0,g,0),[(0,.019),(.012,.019),(.013,.001)],lambda a,i:('zin',.5+.3*math.cos(a),.5),6)
        torna((X(243),g*.094,Z(162)),(0,g,0),[(0,.026),(.020,.026),(.021,.001)],lambda a,i:('zin',.5+.3*math.cos(a),.5),6)
        pl(GP,g*.052-.006,g*.052+.006,'govde' if g<0 else 'govark',(170,202,148,176))
        c=(X(243),g*.058,Z(297));torna(c,(0,g,0),[(0,.118),(.045,.116),(.062,.104),(.070,.074),(.071,.030),(.073,.001)],lambda a,i:('govde' if g<0 else 'govark',(243-170)/148.+(.118,.116,.104,.074,.030,0)[i]/k_/148*math.cos(a),(297-202)/176.-(.118,.116,.104,.074,.030,0)[i]/k_/176*math.sin(a)),30);torna((c[0],g*.129,c[2]),(0,g,0),[(0,.026),(.018,.026),(.019,.001)],lambda a,i:('zin',.5+.3*math.cos(a),.5),6)
        for px,py in((187,254),(300,254),(302,331),(186,331),(243,367)): torna((X(px),g*.058,Z(py)),(0,g,0),[(0,.016),(.012,.016),(.013,.001)],lambda a,i:('zin',.5+.3*math.cos(a),.5),6)
    s.boru([(X(243),-.095,Z(162)),(X(243),.095,Z(162))],.013,'zin',8);kutu(s,(X(190),-.045,Z(345)),(X(296),.045,Z(238)),{},'zin')
    s.boru([(X(243),-.022,Z(162)),(X(243),-.024,Z(196)),(X(243),-.012,Z(218)),(X(243),.012,Z(218)),(X(243),.024,Z(196)),(X(243),.022,Z(162))],.011,'zin',7)
    for j in range(6): halka((X(210),0,Z(362)-.030*j-.01),(0,0,1),((1,0,0),(0,1,0))[j%2],.044,.030,.0052)
    s.yaz('SM_HV_MkVinc');s.V,s.F,s.U=[],[],[]
    for j in range(8): halka((0,0,-.015-.030*j),(0,0,1),((1,0,0),(0,1,0))[j%2],.044,.030,.0052)
    s.yaz('SM_HV_MkZincir');s.V,s.F,s.U=[],[],[]                                # 24 cm'lik yük zinciri parçası, aşağı sarkar
    yol=[(-.128,0,-.02)]+[(-.128+.010*t,0,-.02-1.62*t) for t in np.linspace(.1,1,16)]+[(-.118+.236*(1-math.cos(a))/2,0,-1.64-.075*math.sin(a)) for a in np.linspace(.2,math.pi-.2,9)]+[(.118+.010*(1-t),0,-.02-1.62*t) for t in np.linspace(1,.1,16)]+[(.128,0,-.02)]
    yol=[np.array(p) for p in yol];uz=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(yol,yol[1:])]);n=int(uz[-1]/.030)
    for j in range(n):
        t=(j+.5)*uz[-1]/n;i=min(int(np.searchsorted(uz,t))-1,len(yol)-2);d=yol[i+1]-yol[i];c=yol[i]+d*(t-uz[i])/max(uz[i+1]-uz[i],1e-6);halka(c,d,(0,1,0) if j%2 else np.cross(d,(0,1,0)),.040,.024,.0034)
    s.yaz('SM_HV_MkElZincir',False);s.V,s.F,s.U=[],[],[]
    hx=lambda p:(p-270)*k_;hz=lambda p:(475-p)*k_
    kutu(s,(hx(249),-.030,hz(520)),(hx(291),.030,hz(482)),{'y-':'blok','y+':'blok'},'san');torna((0,-.034,hz(490)),(0,1,0),[(0,.001),(0,.020),(.068,.020),(.068,.001)],lambda a,i:('zin',.5+.3*math.cos(a),.5),6);torna((0,0,hz(520)),(0,0,-1),[(0,.017),(.012,.017)],lambda a,i:('zin',.5+.3*math.cos(a),.5),12)
    s.boru([(hx(a),0,hz(b)) for a,b in((270,520),(270,535),(264,547),(250,558),(241,572),(243,587),(254,599),(270,604),(287,599),(299,586),(303,571),(301,560))],[.013,.013,.015,.018,.021,.023,.023,.023,.021,.017,.012,.007],'celik_',10);s.boru([(hx(268),0,hz(541)),(hx(284),0,hz(556)),(hx(297),0,hz(566))],.006,'galv',6);s.yaz('SM_HV_MkKanca');s.V,s.F,s.U=[],[],[]
    # portal: 4,2 m'lik I kiriş, iki A ayak, tekerler; rayın altı 2,95 m
    zr=2.95;L=2.1;kutu(s,(-L,-.065,zr),(L,.065,zr+.012),{},'ray');kutu(s,(-L,-.065,zr+.188),(L,.065,zr+.20),{},'ray');kutu(s,(-L,-.005,zr+.012),(L,.005,zr+.188),{'y-':'ray','y+':'ray'},'ray')
    for g in(-1,1):
        x=g*1.98
        for h in(-1,1): s.boru([(x,h*.06,zr+.02),(x,h*.80,.13)],.038,'boya',10);torna((x-.025,h*.80,.065),(1,0,0),[(0,.001),(0,.065),(.05,.065),(.05,.001)],lambda a,i:('lastik',.5+.4*math.cos(a),.5),18);kutu(s,(x-.045,h*.80-.04,.10),(x+.045,h*.80+.04,.17),{},'galv')
        s.boru([(x,-.60,.88),(x,.60,.88)],.026,'boya',8);kutu(s,(x-.06,-.09,zr-.05),(x+.06,.09,zr),{},'boya');[s.boru([(x,h*.42,1.62),(x-g*.62,0,zr)],.020,'boya',8) for h in(-1,1)]
    s.yaz('SM_HV_MkPortal');s.V,s.F,s.U=[],[],[]
if 'Kay' in AR:                                                               # oksi-asetilen kaynak arabası (pafta 23); sıfır: dingilin altı yerde, ön yüz -Y; şaloma +X'e uzanır, sıfır: kabza
    s=bas('MkKay',2048);I=cv2.imread(M_+'23_kaynak_arabasi.jpg');e=1.61;k_=.00306;R_=lambda x0,y0,x1,y1,w,h:kes(I,round(x0*e),round(y0*e),round(x1*e),round(y1*e),w,h);X=lambda p:(p-233)*k_;Z=lambda p:(577-p)*k_;Y=lambda p:-(p-568)*k_
    for x0,x1,a,b in((140,340,286,344),): d_=round((b-a)*e);I[round(a*e):round(a*e)+d_,round(x0*e):round(x1*e)]=I[round((b+4)*e):round((b+4)*e)+d_,round(x0*e):round(x1*e)]      # boyalı zincirin yeri: altındaki tüp yüzü
    s.koy('oks',dolgun(R_(144,134,224,561,400,1500)),0,0,105);s.koy('ase',dolgun(R_(238,246,324,561,460,1100)),404,0,110);s.koy('tekY',dolgun(R_(480,404,656,582,560,560)),870,0,150);s.koy('tekS',R_(90,420,117,560,120,620),1434,0,215);s.koy('sac',R_(124,565,342,581,700,66),870,564,190);s.koy('boru',R_(334,150,342,380,40,500),1560,0,120);s.koy('pirinc',R_(1390,750,1470,800,300,190),1610,0,70);s.koy('uc',R_(1120,745,1170,825,130,200),1610,200,130);s.koy('krom',R_(345,704,410,722,260,72),1610,410,80);s.koy('regl',R_(200,745,300,835,300,270),1610,490,70)
    s.renk('hy',(44,104,62),175);s.renk('hk',(150,44,52),175);s.renk('zin',(104,92,80),120)
    kd=np.full((300,300,3),(206,226,232),'uint8');c_=(150,150);r_=np.random.default_rng(4)     # kadran: ibresi ayrı parça
    for i in range(41):
        a=math.radians(-135+270*i/40);u,v=math.sin(a),-math.cos(a);b=118 if i%5 else 104;cv2.line(kd,(int(150+u*b),int(150+v*b)),(int(150+u*130),int(150+v*130)),(30,30,34),2 if i%5 else 4,cv2.LINE_AA)
        if i%10==0: t='%d'%(i//10);w_=cv2.getTextSize(t,0,.8,2)[0];cv2.putText(kd,t,(int(150+u*84-w_[0]/2),int(150+v*84+w_[1]/2)),0,.8,(30,30,34),2,cv2.LINE_AA)
    cv2.circle(kd,c_,140,(60,120,150),14,cv2.LINE_AA);kd=np.clip(kd*(.90+.10*cv2.resize(r_.random((9,9)).astype('f'),(300,300),interpolation=cv2.INTER_CUBIC))[...,None],0,255).astype('uint8');s.koy('kad',kd,870,634,60)
    m=lambda ad,o=.3:(lambda a,i:(ad,.5+o*math.cos(a),.5+o*math.sin(a)))
    ON=lambda ad,Z0,Z1,pr:(lambda t,i:(ad,.5+.47*math.cos(t),1-min(max((pr[i][0]-Z0)/(Z1-Z0),0),1)*.98-.01))
    # tabla, sap borusu, kuşaklar
    kutu(s,(X(121),Y(700),Z(583)),(X(346),.02,Z(577)),{},'sac');kutu(s,(X(121),Y(700),Z(583)),(X(346),Y(700)+.008,Z(556)),{},'sac');kutu(s,(X(121),.012,Z(583)),(X(346),.02,Z(556)),{},'sac')
    for px in(121,343): x=X(px);s.q([(x,Y(700),Z(580)),(x,Y(700),Z(556)),(x,0,Z(486)),(x,0,Z(580))],[s.u('sac',*t) for t in((0,1),(0,0),(1,0),(1,1))]);s.q([(x,0,Z(580)),(x,0,Z(486)),(x,Y(700),Z(556)),(x,Y(700),Z(580))],[s.u('sac',*t) for t in((1,1),(1,0),(0,0),(0,1))])
    s.boru([(X(131),0,Z(580)),(X(131),0,Z(196)),(X(131),.018,Z(172)),(X(131),.19,Z(96)),(X(136),.225,Z(80)),(X(150),.238,Z(74)),(X(317),.238,Z(74)),(X(332),.225,Z(80)),(X(338),.19,Z(96)),(X(338),.018,Z(172)),(X(338),0,Z(196)),(X(338),0,Z(580))],.0165,'boru',10)
    for pz in(239,395): kutu(s,(X(131),-.012,Z(pz+7)),(X(338),.004,Z(pz-7)),{},'sac')
    for px,g in((126,-1),(343,1)): s.boru([(X(px),.0,Z(236)),(X(px)+g*.055,.0,Z(236)),(X(px)+g*.072,.0,Z(228)),(X(px)+g*.075,.0,Z(196))],.007,'boru',6)
    # tüpler
    P=[(Z(561),.118),(Z(558),.125),(Z(192),.125),(Z(176),.121),(Z(160),.105),(Z(149),.080),(Z(141),.054),(Z(134),.048)];torna((X(184),-.165,0),(0,0,1),P,ON('oks',Z(561),Z(134),P),26);torna((X(184),-.165,0),(0,0,1),[(Z(134),.048),(Z(127),.046),(Z(126),.001)],m('zin'),14)
    P=[(Z(561),.126),(Z(556),.132),(Z(300),.132),(Z(284),.130),(Z(270),.114),(Z(259),.080),(Z(253),.050),(Z(246),.044)];torna((X(281),-.165,0),(0,0,1),P,ON('ase',Z(561),Z(246),P),26);torna((X(281),-.165,0),(0,0,1),[(Z(246),.044),(Z(242),.001)],m('zin'),14)
    # vana gövdeleri, regülatör, iki manometre
    for px,z0,z1 in((187,127,100),(283,242,214)): torna((X(px),-.165,0),(0,0,1),[(Z(z0),.018),(Z(z0-8),.018),(Z(z0-9),.012),(Z(z1+8),.012),(Z(z1+7),.016),(Z(z1),.014),(Z(z1),.001)],m('pirinc'),8);torna((X(px)-.030,-.165,Z((z0+z1)/2)),(1,0,0),[(0,.010),(.060,.010)],m('pirinc'),8)
    torna((X(184),-.165,Z(114)),(-1,0,0),[(0,.013),(.03,.013),(.031,.020),(.055,.020),(.056,.012),(.10,.012)],m('pirinc'),6);c=(X(132),-.145,Z(115));torna(c,(0,-1,0),[(0,.040),(.018,.052),(.034,.052),(.044,.040),(.058,.026),(.060,.018),(.085,.015),(.105,.013),(.106,.001)],lambda a,i:('regl',.5+(.42,.46,.46,.36,.25,.18,.13,.1,0)[i]*math.cos(a),.5-(.42,.46,.46,.36,.25,.18,.13,.1,0)[i]*math.sin(a)),20);s.boru([(X(132)-.030,-.245,Z(115)-.022),(X(132)+.030,-.245,Z(115)+.022)],.005,'krom',6);torna((X(132)+.01,-.145,Z(115)),(0,1,0),[(0,.040),(.012,.001)],m('pirinc'),12)
    for px,pz in((114,82),(151,82)):
        c=(X(px),-.172,Z(pz));s.boru([(X(px),-.158,Z(pz)),((X(px)+X(132))/2,-.158,Z(100)),(X(132),-.158,Z(112))],.008,'pirinc',6);torna((c[0],-.150,c[2]),(0,-1,0),[(0,.001),(0,.041),(.024,.043),(.030,.043),(.030,.039),(.026,.038)],m('pirinc'),20)
        n=20;s_=[(c[0]+.038*math.sin(2*math.pi*j/n),-.176,c[2]+.038*math.cos(2*math.pi*j/n)) for j in range(n)]
        for j in range(n): p,q_=s_[j],s_[(j+1)%n];uv=lambda p:s.u('kad',.5+.46*(p[0]-c[0])/.038,.5-.46*(p[2]-c[2])/.038);s.q([(c[0],-.176,c[2]),q_,p],[s.u('kad',.5,.5),uv(q_),uv(p)])
    # zincir, hortum kangalı, regülatörden inen hortum
    zy=[(X(130),0,Z(289)),(X(140),-.21,Z(312)),(X(165),-.298,Z(325)),(X(200),-.302,Z(333)),(X(233),-.262,Z(336)),(X(262),-.305,Z(333)),(X(300),-.300,Z(323)),(X(326),-.21,Z(306)),(X(338),0,Z(289))];zy=[np.array(p) for p in zy];uz=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(zy,zy[1:])]);n_=int(uz[-1]/.027)
    for j in range(n_):
        t=(j+.5)*uz[-1]/n_;i=min(int(np.searchsorted(uz,t))-1,len(zy)-2);d=zy[i+1]-zy[i];halka(zy[i]+d*(t-uz[i])/max(uz[i+1]-uz[i],1e-6),d,(0,0,1) if j%2 else np.cross(d,(0,0,1)),.040,.026,.0042)
    for i,(r,o,ad) in enumerate(((.385,.030,'hy'),(.372,.052,'hk'),(.392,.074,'hy'),(.376,.096,'hk'),(.388,.118,'hy'))): s.boru([(X(238)+r*(1+.02*math.sin(3*a+i))*math.cos(a),o+.012*math.sin(2*a+i),Z(278)+r*.68*math.sin(a)-.012*i) for a in np.linspace(0,2*math.pi,37)],.0075,ad,7)
    s.boru([(X(119),-.150,Z(122)),(X(108),-.140,Z(140)),(X(98),-.10,Z(175)),(X(97),-.04,Z(215)),(X(108),.02,Z(250)),(X(122),.05,Z(270))],.0075,'hk',7);s.boru([(X(275),-.165,Z(228)),(X(262),-.10,Z(222)),(X(250),.02,Z(225)),(X(240),.06,Z(200)+.0)],.0075,'hy',7)
    s.yaz('SM_HV_MkKaynak');s.V,s.F,s.U=[],[],[]
    s.boru([(-.42,0,.272),(.42,0,.272)],.012,'boru',8)
    for g in(-1,1):
        x=g*.345;torna((x,0,.272),(g,0,0),[(0,.205),(.004,.250),(.018,.268),(.045,.272),(.072,.268),(.086,.250),(.090,.205)],lambda a,i:('tekS',(i+.5)/7,(a/math.pi)%1.),30)
        for o,h in((.070,g),(.020,-g)): torna((x+g*o,0,.272),(h,0,0),[(0,.206),(.004,.001)],lambda a,i:('tekY',.5+(.372 if i==0 else 0)*math.cos(a),.5-(.372 if i==0 else 0)*math.sin(a)),30)
        torna((x+g*.05,0,.272),(g,0,0),[(0,.034),(.045,.030),(.052,.016),(.066,.014),(.067,.001)],m('zin'),12)
    s.yaz('SM_HV_MkKayTeker');s.V,s.F,s.U=[],[],[]
    torna((0,0,0),(0,0,1),[(0,.006),(.018,.008)],m('pirinc'),6)                  # vana başı: sekiz boğumlu
    n=32;F_=lambda z,q:[(z0*math.cos(a),z0*math.sin(a),z) for a in [2*math.pi*j/n for j in range(n)] for z0 in [q*(.034+.0045*math.cos(8*a))]];a_,b_=F_(.018,1),F_(.032,1)
    for j in range(n): i=(j+1)%n;s.q([a_[j],a_[i],b_[i],b_[j]],[s.u('krom',*t) for t in((.2,.9),(.3,.9),(.3,.1),(.2,.1))]);s.q([(0,0,.034),b_[j],b_[i]],[s.u('krom',.5,.5),s.u('krom',.5+.4*b_[j][0]/.04,.5+.4*b_[j][1]/.04),s.u('krom',.5+.4*b_[i][0]/.04,.5+.4*b_[i][1]/.04)]);s.q([(0,0,.018),a_[i],a_[j]],[s.u('krom',.5,.5)]*3)
    s.yaz('SM_HV_MkVanaBas');s.V,s.F,s.U=[],[],[]
    s.q([(-.0022,0,-.008),(.0022,0,-.008),(.0005,0,.029),(-.0005,0,.029)],[s.u('zin',*t) for t in((.1,.9),(.3,.9),(.3,.1),(.1,.1))]);torna((0,.001,0),(0,-1,0),[(0,.004),(.002,.001)],m('zin'),8);s.yaz('SM_HV_MkKayIbre');s.V,s.F,s.U=[],[],[]
    # şaloma: kabza, iki ince boru, dirsek, uç; ucu (.395,0,-.085), aşağı ve öne bakar
    torna((-.10,0,0),(1,0,0),[(0,.001),(0,.012),(.02,.013),(.022,.016),(.17,.017),(.175,.013),(.20,.013),(.201,.001)],lambda a,i:('pirinc',.5+.45*math.cos(a),(i%2)*.5+.2),14)
    for g in(-1,1): s.boru([(-.10,g*.009,-.004),(-.15,g*.018,-.010),(-.24,g*.020,-.045),(-.34,g*.016,-.16)],.0075,'hy' if g<0 else 'hk',7);torna((-.085,g*.014,0),(0,g,0),[(0,.005),(.012,.005),(.013,.010),(.024,.010),(.025,.001)],m('pirinc'),8)
    s.boru([(.10,0,.008),(.33,0,.008)],.0048,'krom',7);s.boru([(.10,0,-.009),(.33,0,-.009)],.0055,'krom',7);s.boru([(-.06,0,.018),(.0,0,.030),(.10,0,.026),(.115,0,.014)],.0035,'krom',6)
    kutu(s,(.32,-.013,-.018),(.372,.013,.018),{},'pirinc');s.boru([(.362,0,.004),(.372,0,-.012),(.380,0,-.034)],.013,'pirinc',10);torna((.379,0,-.032),(.19,0,-.98),[(0,.016),(.014,.016),(.015,.010),(.045,.008),(.056,.0055),(.056,.001)],lambda a,i:('uc',.5+.35*math.cos(a),(0,.1,.2,.7,.98,1)[i]*.98),12);s.yaz('SM_HV_MkSaloma');s.V,s.F,s.U=[],[],[]
    # alev: sıfır uçta, +X boyunca 1 birim; U boyu, V çevresi. Dikiş: +X boyunca 1 birim, yarım boru
    s.v_=None
    def yz(ad,f,nu,nv):
        for i in range(nu):
            for j in range(nv): Q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];s.q([f(a/nu,b/nv) for a,b in Q],[(a/nu,b/nv) for a,b in Q])
        s.yaz(ad,False);s.V,s.F,s.U=[],[],[]
    al=lambda u,v:(u,(.018+.16*math.sin(math.pi*min(u*1.05+.02,1))**.8*(1-.55*u))*math.cos(2*math.pi*v)*(1-u**6),(.018+.16*math.sin(math.pi*min(u*1.05+.02,1))**.8*(1-.55*u))*math.sin(2*math.pi*v)*(1-u**6));yz('SM_HV_MkAlev',al,24,14)
    yz('SM_HV_MkDikis',lambda u,v:(.034*math.sin((v-.5)*math.pi*1.25),.0,.0) if 0 else (math.sin((u-.5)*math.pi)*.0+u,(.5-v)*1.,.22*math.cos((v-.5)*math.pi)),40,8)
