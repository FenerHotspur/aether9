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
