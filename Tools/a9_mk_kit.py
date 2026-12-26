# MİMARİ VE SAHA KİTİ (sahibin 26 Aralık paftaları): projektör direği, pist ekipmanı, hangar kapısı, takım dolabı -> Paket/Hava/SM_HV_Mk*.fbx + T_HV_Mk*.png   python3 Tools/a9_mk_kit.py [Dis Ic]
# Pafta pikselleri 2576x1449. Metre; z=0 yer, ön yüz -y.
import sys;AR=sys.argv[1:] or ['Dis'];sys.argv=['x','hic']
s_=open('/home/claude/aether9/Tools/a9_hv_ucak.py',encoding='utf-8').read();exec(s_[:s_.index("def avci()")])
M_=R_+'Paketler_2612/mimari_kiti/asil/';P_=R_+'Paketler_2612/recovery_one/asil/'
def kes(I,x0,y0,x1,y1,w,h=None): h=h or round(w*(y1-y0)/(x1-x0));return cv2.resize(I[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC)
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
    s.boru([(X(905),.28,zz(560)),(X(950),.28,zz(480))],.018,'koyu',6);d=np.array((X(1002)-X(918),0,zz(498)-zz(438)));c0=np.array((X(960),.28,zz(468)));d/=np.linalg.norm(d);s.boru([tuple(c0+.17*(math.cos(t)*d+math.sin(t)*np.array((0,1.,0)))) for t in np.linspace(0,2*math.pi,21)],.013,'koyu',6);[s.boru([tuple(c0),tuple(c0+.17*(math.cos(t)*d+math.sin(t)*np.array((0,1.,0))))],.008,'koyu',4) for t in(0,2.1,4.2)]
    for a,b in((952,535),(968,560)): s.boru([(X(938),.02,zz(640)),(X(a),.02,zz(b))],.008,'koyu',5)
    s.boru([(X(1194),.62,zz(575)),(X(1194),.62,zz(388))],.018,'boya',6);s.boru([(X(1194),.62,zz(388)),(X(1194),.62,zz(372))],.07,'koyu',10);s.boru([(X(1194),.62,zz(372)),(X(1194),.62,zz(340))],[.058,.05],'lamba',10);kutu(s,(X(1212),-.60,zz(566)),(X(1150),-.24,zz(530)),{},'koyu')
    for g in(1,-1): s.boru([(X(1058),g*.55,zz(575)),(X(1058),g*.55,zz(526)),(X(1130),g*.55,zz(526)),(X(1130),g*.55,zz(570))],.012,'boya',5)
    for z in(655,712): kutu(s,(X(1312),-.06,zz(z+6)),(X(1262),.06,zz(z-6)),{},'pas')
    s.boru([(X(1300),0,zz(722)),(X(1300),0,zz(642))],.018,'pas',7);kutu(s,(X(1268),-.15,zz(740)),(X(1262),.15,zz(652)),{'x-':('arka',.40,.62,.60,.98)},'pas');s.yaz('SM_HV_MkCekici');s.V,s.F,s.U=[],[],[]
