# VİNÇ HELİKOPTERİ (ağır kurtarma, sahibin resimleri AgirKurtarma/sahip/04, 15, 16, 19, 20, 21). Dış gövde, iki türbin, altı palalı göbek, kuyruk, iniş takımı, vinç.
# Yayımlanmış ölçü (sikorskyarchives.com, ericksoninc.com S-64E broşürü, flugzeuginfo.net): rotor 21,95 m, kuyruk rotoru 4,88 m, gövde boyu 21,41 m, dingil arası 7,43 m, iniş takımı eni 6,67 m, göbek yüksekliği 5,67 m, kuyruk rotoruyla 7,75 m, kabin eni 2,13 m.
# Temmuz 1969: tek ana tekerli A türü (çift teker B türüyle, 1969'da başladı; migflug.com). Resimdeki çift teker bu yüzden tek yapıldı. Yazı ve amblem kurgusal: CAPE HALCYON.
# +X ön, +Y sol, metre; x=0 ana rotor ekseni, z=0 yer.      python3 Tools/blender/a9_vh.py [bak [ad..]] [cik]
import os,sys;_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_mp08.py',encoding='utf-8').read();exec(_s[:_s.index('def lastik(ad)')].replace("(-1.7,0,.7)","MER"));MER=(6.1,0,2.1);r_=np.random.default_rng(64)
ZY,BE,TU,TI,KO,PO,KR='VH_Zeytin','VH_Beyaz','VH_Turuncu','VH_Titan','VH_Koyu','MP_Demir','MP_Krom'
def lerp(L,x): L=sorted(L);return [float(np.interp(x,[q[0] for q in L],[q[k] for q in L])) for k in range(1,len(L[0]))]
def percin(ad,H,ar=.105,r=.0055,mt=ZY):      # sıra perçin: küçük basık kubbe (6 kenar); H: (a, b, dış yön)
    P=[];F=[]
    for a,b,n in H:
        a,b,n=[np.array(q,float) for q in(a,b,n)];n/=np.linalg.norm(n);L=np.linalg.norm(b-a);t=(b-a)/L;s=np.cross(n,t)
        for k in range(1,int(L/ar)):
            p=a+t*k*ar;i=len(P);P+=[p+n*r*.55]+[p+r*(math.cos(q)*t+math.sin(q)*s) for q in np.arange(6)*math.pi/3];F+=[(i,i+1+j,i+1+(j+1)%6) for j in range(6)]
    return bit(ad,P,F,mt,duz=False,aci=80)
def civata(ad,C,r=.012,h=.010,mt='MP_Pas'):      # altıgen başlar; C: (merkez, yön)
    P=[];F=[]
    for c,n in C:
        c,n=np.array(c,float),np.array(n,float);n/=np.linalg.norm(n);t=np.cross(n,(0,0,1.) if abs(n[2])<.9 else (1.,0,0));t/=np.linalg.norm(t);s=np.cross(n,t);i=len(P)
        for hh in(0,h): P+=[c+n*hh+r*(math.cos(q)*t+math.sin(q)*s) for q in np.arange(6)*math.pi/3]
        F+=[(i+j,i+(j+1)%6,i+6+(j+1)%6,i+6+j) for j in range(6)]+[tuple(i+6+j for j in range(6))]
    return bit(ad,P,F,mt,duz=True)
def loft(ad,K,mt,kapak=True,aci=30):      # K: aynı sayıda noktalı kapalı kesitler
    n=len(K[0]);P=[p for k in K for p in k];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(K)-1) for j in range(n)]
    if kapak: F+=[tuple(range(n)),tuple((len(K)-1)*n+j for j in range(n))]
    return bit(ad,P,F,mt,aci=aci)
# ================================================= OMURGA: kutu kesit, altı düz, omuzlu
OM=[(5.35,.56,2.98,3.60),(4.6,.62,2.93,3.70),(3.0,.68,2.87,3.80),(0,.70,2.84,3.84),(-3.0,.67,2.86,3.83),(-6.2,.47,2.97,3.76),(-9.2,.33,3.10,3.70),(-11.2,.24,3.20,3.66)]
def om(x): return lerp(OM,x)
def kes(x): w,a,b=om(x);c=.17*w;return [(x,-w+c,a),(x,w-c,a),(x,w,a+c),(x,w,b-c*1.4),(x,w-c*1.4,b),(x,-w+c*1.4,b),(x,-w,b-c*1.4),(x,-w,a+c)]
XS=[5.35,4.6,3.8,3.0,2.2,1.4,.7,0,-.7,-1.5,-2.3,-3.0,-3.9,-4.8,-5.6,-6.2,-7.0,-7.8,-8.5,-9.2]
def omurga():
    loft('Om_Govde',[kes(x) for x in XS],ZY);loft('Om_Kuyruk',[kes(x) for x in(-9.2,-10.1,-10.8,-11.2)],TU)
    H=[]
    for x in XS[1:-1]:      # çerçeve şeritleri ve iki yanında perçin
        k=[np.array(p) for p in kes(x)]
        for a,b in zip(k,k[1:]+k[:1]):
            d=b-a;n=np.cross((1.,0,0),d);n=n if n@(((a+b)/2)-np.array((x,0,(k[0][2]+k[5][2])/2)))>0 else -n
            for dx in(-.022,.022): H.append((a+(dx,0,0),b+(dx,0,0),n))
    birles('Om_Kusak',[loft('ok%d'%i,[[tuple(np.array(p)*(1,1.004,1)+(dx,0,.0022*(1 if p[2]>3.3 else -1))) for p in kes(x)] for dx in(-.040,.040)],ZY,False) for i,x in enumerate(XS[1:-1])])
    for x0,x1 in zip(XS,XS[1:]):      # boyuna dikişler
        A,B=kes(x0),kes(x1)
        for j,n in((2,(0,1,0)),(3,(0,1,0)),(6,(0,-1,0)),(7,(0,-1,0)),(1,(0,0,-1)),(0,(0,0,-1))): H.append((np.array(A[j])+(-.05,0,.03 if j in(2,7) else -.03 if j in(3,6) else 0),np.array(B[j])+(.05,0,.03 if j in(2,7) else -.03 if j in(3,6) else 0),n))
    percin('Om_Percin',H)
    # bakım kapakları: ince levha, mandallı
    L=[];C=[]
    for x,z,a,b,s in((2.6,3.30,.62,.44,1),(1.0,3.34,.50,.40,1),(-2.2,3.32,.58,.42,1),(-4.4,3.34,.44,.34,1),(-6.6,3.38,.36,.26,1),(2.6,3.30,.62,.44,-1),(.9,3.34,.46,.40,-1),(-2.4,3.32,.58,.42,-1),(-5.2,3.36,.40,.30,-1)):
        w=om(x)[0];L.append(kutu('kp',(x-a/2,min(s*w,s*(w+.006)),z-b/2),(x+a/2,max(s*w,s*(w+.006)),z+b/2),ZY,.004));C+=[((x+i*(a/2-.03),s*(w+.005),z+j*(b/2-.03)),(0,s,0)) for i in(-1,1) for j in(-1,0,1)]
    birles('Om_Kapak',L);civata('Om_KapakVida',C,.010,.004)
    # borular ve kablolar: yan yüzde kelepçeli demet
    L=[]
    for s,zz in((1,(3.12,3.155,3.19,3.225)),(-1,(3.10,3.14,3.175))):
        for i,z in enumerate(zz): L.append(boru('br',[(x,s*(om(x)[0]+.020+.004*(i%2)),z+.012*math.sin(x*1.7+i)*(i%3==0)) for x in np.arange(4.4,-8.9,-.55)],(.011,.008,.013,.009)[i],(KO,'MP_Pas',KR,KO)[i],7))
        for x in np.arange(4.1,-8.6,-.80): L.append(kutu('kl',(x-.012,min(s*om(x)[0],s*(om(x)[0]+.040)),zz[0]-.03),(x+.012,max(s*om(x)[0],s*(om(x)[0]+.040)),zz[-1]+.03),KO,.003))
    birles('Om_Boru',L)
    # kuyruk mili: omurganın sırtında, yataklı
    L=[boru('ml',[(-1.35,0,4.10),(-3.1,0,4.06),(-10.55,0,3.86)],.052,KR,14)]
    for x in(-2.0,-3.6,-5.2,-6.8,-8.4,-9.9): z=float(np.interp(x,[-10.55,-3.1,-1.35],[3.86,4.06,4.10]));b=om(x)[2];L+=[kutu('yt',(x-.05,-.10,b-.01),(x+.05,.10,z-.02),KO,.01),don('yh',[(x-.05,0),(x-.05,.085),(x+.05,.085),(x+.05,0)],KO,18,'x',(0,0,z)),don('kf',[(x+.10,0),(x+.10,.075),(x+.16,.075),(x+.16,0)],KR,16,'x',(0,0,z))]
    birles('Kuyruk_Mili',L)
# ================================================= KUYRUK: pilon, ara dişli, dengeleyici, kızak
KZ_=(-13.10,5.31)
def kuyruk():
    def pk(u):      # u 0 dip, 1 tepe: kalın kanat kesiti
        x,z=ya(-10.75,KZ_[0]+.10,u),ya(3.40,KZ_[1]-.05,u);c,t=ya(1.25,.74,u),ya(.23,.15,u);d=np.array((-.72,0,-.69)) if 0 else np.array((1.,0,.0));O=[]
        for a in np.arange(16)*2*math.pi/16: q=math.cos(a);O.append((x+c*.5*q-(.10*c),t*math.sin(a)*(1-.35*(q<0)*abs(q)),z+c*.5*q*-.62))
        return O
    loft('Kq_Pilon',[pk(u) for u in np.linspace(0,1,9)],TU);H=[]
    for u in(.12,.30,.48,.66,.84):
        k=[np.array(p) for p in pk(u)]
        for j in(2,3,4,5,10,11,12,13): H.append((k[j],k[(j+1)%16],(0,1 if k[j][1]>0 else -1,0)))
    percin('Kq_Percin',H,.075,.005,TU)
    birles('Kq_AraDisli',[don('a0',[(-.26,0),(-.26,.13),(-.16,.20),(.10,.21),(.22,.14),(.26,.10),(.26,0)],KO,28,'x',(-10.72,0,3.86)),boru('a1',[(-10.85,0,3.95),(KZ_[0]+.18,0,KZ_[1]+.05)],.045,KR,12)]+[don('a2',[(-.03,.13),(-.03,.17),(.03,.17),(.03,.13)],'MP_Pas',20,'x',(-10.52,0,3.86))])
    birles('Kq_Disli',[don('d0',[(-.24,0),(-.24,.12),(-.20,.19),(-.02,.23),(.10,.20),(.20,.13),(.36,.10),(.36,0)],KO,30,'y',(KZ_[0],0,KZ_[1])),don('d1',[(-.16,0),(-.16,.20),(-.10,.215),(.12,.19),(.12,0)],KO,26,'x',(KZ_[0]+.10,0,KZ_[1]))]);civata('Kq_Civata',[((KZ_[0]+.215*math.cos(a),.02,KZ_[1]+.215*math.sin(a)),(0,1,0)) for a in np.arange(14)*2*math.pi/14])
    # yatay dengeleyici: yalnız sağda, payandalı
    def dk(y): c=ya(.92,.70,abs(y)/2.7);return [(-13.0+c*.5*math.cos(a)-.05*abs(y),y,5.02+.050*math.sin(a)*(1+.5*math.cos(a))) for a in np.arange(18)*2*math.pi/18]
    loft('Kq_Yatay',[dk(y) for y in(-.08,-.7,-1.35,-2.0,-2.62,-2.70)],ZY);boru('Kq_Payanda',[(-12.35,-.10,4.45),(-12.95,-1.15,4.98)],.028,KO,10);percin('Kq_YatayPercin',[(dk(y)[4],dk(y)[1],(0,0,1)) for y in(-.7,-1.35,-2.0)]+[(dk(y)[4],dk(y)[7],(0,0,1)) for y in(-.7,-1.35,-2.0)],.07,.005)
    birles('Kq_Kizak',[boru('k0',[(-10.95,0,3.20),(-11.75,0,2.55),(-12.05,0,2.42)],[.030,.026,.030],KO,10),boru('k1',[(-11.75,0,3.62),(-11.85,0,2.52)],.018,KO,8)]);don('Kq_Isik',[(0,.030),(.03,.030),(.055,.018),(.062,0)],'VH_IsikK',14,'z',(-13.05,0,5.50))
# ================================================= İNİŞ TAKIMI
def teker(ad,R,w,rj):      # yüksek basınçlı uçak lastiği: üç çevre oluğu, dolgun yanak; eksen y, merkez 0
    pr=[(-w*.36,rj),(-w*.47,rj+.03),(-w*.5,R*.72),(-w*.47,R*.86),(-w*.38,R*.955),(-w*.27,R*.985)]
    for y in(-w*.18,0,w*.18): pr+=[(y-.012,R*.997),(y-.009,R*.965),(y+.009,R*.965),(y+.012,R*.997)]
    pr+=[(-a,b) for a,b in pr[5::-1]];o=[don('l',pr,'MP_Lastik',72,'y')]
    o+=[don('j%d'%s,[(s*w*.34,rj+.004),(s*w*.37,rj-.004),(s*w*.36,rj-.030),(s*w*.24,rj-.045),(s*w*.20,rj*.55),(s*w*.30,rj*.42),(s*w*.33,rj*.20),(s*w*.33,0)],BE if s>0 else KO,48,'y') for s in(1,-1)]
    o.append(civata('c',[((rj*.62*math.cos(a),w*.205,rj*.62*math.sin(a)),(0,1,0)) for a in np.arange(9)*2*math.pi/9],.014,.02));return birles(ad,o)
AW,NW=(-1.53,3.02,.56),(5.90,0,.38)
def takim():
    for s,S in((1,'L'),(-1,'R')):      # dışa ve aşağı inen kutu kol
        K=[]
        for y,z,a,b in((.60,3.36,.42,.30),(.95,3.30,.38,.27),(1.9,3.02,.29,.21),(2.72,2.74,.21,.16),(3.02,2.66,.17,.15)): K.append([(AW[0]+i*a,s*y,z+j*b) for i,j in((-1,-1),(1,-1),(1,.55),(.75,1),(-.75,1),(-1,.55))])
        loft('Tk_Kol_'+S,K,ZY);percin('Tk_KolPercin_'+S,[(np.array(K[i][j])+(0,0,.03*(1 if j<2 else -1)),np.array(K[i+1][j])+(0,0,.03*(1 if j<2 else -1)),(1 if j in(1,2) else -1,0,0)) for i in range(3) for j in(1,2,0,5)],.085)
        L=[don('t0',[(1.86,0),(1.86,.105),(1.92,.125),(2.95,.125),(3.02,.105),(3.18,.06),(3.24,.02),(3.24,0)],ZY,26,'z',(AW[0],s*AW[1],0)),don('t1',[(1.02,0),(1.02,.074),(1.88,.074),(1.88,0)],KR,24,'z',(AW[0],s*AW[1],0)),don('t2',[(1.80,.13),(1.80,.150),(1.90,.150),(1.90,.13)],KO,26,'z',(AW[0],s*AW[1],0))]
        L+=[boru('t3',[(AW[0]+.12,s*AW[1],1.92),(AW[0]+.36,s*AW[1],1.52)],[.034,.026],ZY,8),boru('t4',[(AW[0]+.36,s*AW[1],1.52),(AW[0]+.08,s*AW[1],1.10)],[.026,.034],ZY,8),don('t5',[(-.05,0),(-.05,.034),(.05,.034),(.05,0)],KR,12,'y',(AW[0]+.36,s*AW[1],1.52))]
        L+=[kutu('t6',(AW[0]-.09,s*AW[1]-.10,.92),(AW[0]+.09,s*AW[1]+.10,1.10),ZY,.03),boru('t7',[(AW[0],s*(AW[1]-.02),1.0),(AW[0],s*(AW[1]-.30),.86),(AW[0],s*(AW[1]-.30),.56),(AW[0],s*(AW[1]+.02),.56)],[.075,.080,.075,.055],ZY,14)]
        L+=[boru('t8',[(AW[0]-.10,s*(AW[1]-.10),2.70),(AW[0]-.14,s*(AW[1]-.09),1.9),(AW[0]-.12,s*(AW[1]-.16),1.2),(AW[0]-.05,s*(AW[1]-.26),.72)],.010,KO,6)]
        birles('Tk_Dikme_'+S,L);boru('Tk_Payanda_'+S,[(AW[0]+1.75,s*.62,3.02),(AW[0]+.12,s*2.62,2.66)],.050,ZY,14)
    birles('Tk_Burun',[don('n0',[(1.10,0),(1.10,.075),(1.02,.085),(.86,.085),(.80,.060),(.80,0)],ZY,22,'z',(NW[0]+.10,0,0)),don('n1',[(.62,0),(.62,.046),(.86,.046),(.86,0)],KR,18,'z',(NW[0]+.10,0,0)),boru('n2',[(NW[0]+.10,0,.66),(NW[0]+.02,.14,.60),(NW[0],.17,.38),(NW[0],-.02,.38)],[.055,.052,.046,.036],ZY,12),boru('n3',[(NW[0]+.18,0,.84),(NW[0]+.33,0,.72),(NW[0]+.16,0,.62)],.018,ZY,8)])
    teker('Teker_Ana',.56,.36,.25);teker('Teker_Burun',.38,.20,.165)
# ================================================= MOTORLAR VE DİŞLİ KUTUSU
MZ=4.42
def motor(s,S):
    y=s*.53;L=[]
    L.append(don('m0',[(2.72,.235),(2.86,.262),(2.98,.318),(3.02,.355),(3.00,.392),(2.90,.420),(2.70,.432),(2.55,.425)],TI,56,'x',(0,y,MZ)))      # giriş ağzı
    L.append(don('m1',[(2.70,.235),(2.52,.235),(2.52,.10)],KO,48,'x',(0,y,MZ)));L.append(don('m2',[(2.60,.115),(2.78,.10),(2.92,.055),(2.965,.018),(2.97,0)],TI,28,'x',(0,y,MZ)))
    P=[];F=[]      # giriş kanatçıkları
    for k in range(22):
        a=2*math.pi*k/22;i=len(P)
        for r,t in((.10,.0),(.24,.0)):
            for dx,da in((.10,.045),(.0,-.045)): P.append((2.62+dx,y+r*math.cos(a+da),MZ+r*math.sin(a+da)))
        F.append((i,i+1,i+3,i+2))
    L.append(bit('m3',P,F,KR,duz=True))
    L.append(don('m4',[(2.56,.425),(2.50,.440),(2.44,.440),(2.42,.395),(1.86,.375),(1.84,.420),(1.78,.420),(1.76,.360),(1.34,.345),(1.33,.395),(1.27,.395),(1.26,.350),(.92,.365)],TI,56,'x',(0,y,MZ)))
    L.append(don('m5',[(.92,.365),(.90,.415),(.84,.415),(.83,.372),(.46,.392),(.45,.435),(.40,.435),(.39,.400),(.10,.415)],'VH_Yanik',56,'x',(0,y,MZ)))
    for x,r,n in((2.47,.443,26),(1.81,.422,24),(1.30,.397,24),(.87,.417,28),(.425,.437,28)): L.append(civata('mc',[((x+.034,y+(r-.018)*math.cos(a),MZ+(r-.018)*math.sin(a)),(1,0,0)) for a in np.arange(n)*2*math.pi/n],.010,.012))
    # egzoz: dışa ve geriye döner, ince saçlı, içi açık
    K=[]
    for x,dy,r in((.10,0,.415),(-.12,.05,.420),(-.34,.20,.425),(-.52,.44,.430),(-.62,.70,.435)): K.append((np.array((x,y+s*dy,MZ)),r))
    P=[];F=[];n=40
    for ic in(0,1):
        for i,(c,r) in enumerate(K):
            t=K[min(i+1,4)][0]-K[max(i-1,0)][0];t/=np.linalg.norm(t);u=np.cross(t,(0,0,1.));u/=np.linalg.norm(u);P+=[c+(r-.010*ic)*(math.cos(q)*u+math.sin(q)*np.array((0,0,1.))) for q in np.arange(n)*2*math.pi/n]
        b=ic*5*n
        for i in range(4): F+=[(b+i*n+j,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j) for j in range(n)]
    F+=[(4*n+j,4*n+(j+1)%n,9*n+(j+1)%n,9*n+j) for j in range(n)];L.append(bit('m6',P,F,'VH_Yanik',aci=50));c=K[4][0];L.append(don('m7',[(-.02,.425),(-.02,.448),(.02,.448),(.02,.425)],'VH_Yanik',40,'y',(c[0]+.012,c[1]-s*.02,MZ)))
    # yardımcı dişli kutusu, borular, yağ deposu
    L+=[kutu('m8',(1.55,y-.20,MZ-.60),(2.15,y+.20,MZ-.34),KO,.05,3),don('m9',[(1.62,0),(1.62,.10),(1.96,.10),(2.02,.06),(2.02,0)],PO,20,'x',(0,y+s*.24,MZ-.42)),don('ma',[(-.13,0),(-.13,.09),(.13,.09),(.13,0)],TI,20,'y',(1.42,y+s*.10,MZ-.44))]
    for k in range(9): a=r_.uniform(.15*math.pi,1.0*math.pi)*(1 if k%2 else -1);x0,x1=sorted(r_.uniform(.7,2.4,2));rr=.415+.03*r_.random();L.append(boru('mb',[(x0,y+(rr-.04)*math.cos(a),MZ+(rr-.04)*math.sin(a)),(x0+.05,y+rr*math.cos(a),MZ+rr*math.sin(a)),((x0+x1)/2,y+rr*math.cos(a+.18),MZ+rr*math.sin(a+.18)),(x1-.05,y+rr*math.cos(a+.3),MZ+rr*math.sin(a+.3)),(x1,y+(rr-.04)*math.cos(a+.3),MZ+(rr-.04)*math.sin(a+.3))],r_.choice([.008,.011,.015]),r_.choice([KR,'MP_Pas',KO,'VH_Hortum']),7))
    # taşıyıcı payandalar
    L+=[boru('mp',[(x,y+s*dy,3.80),(x+dx,y+s*.30,MZ-.28)],.024,ZY,9) for x,dx,dy in((2.45,-.10,.10),(1.9,.28,.10),(1.1,.10,.10),(.7,.30,.06))]
    birles('Motor_'+S,L)
def disli():
    L=[kutu('g0',(-1.05,-.52,3.78),(.62,.52,4.16),ZY,.06,3),don('g1',[(4.10,.56),(4.22,.58),(4.34,.50),(4.56,.40),(4.74,.30),(4.78,.26),(4.78,0)],PO,44,'z'),don('g2',[(4.76,0),(4.76,.22),(5.02,.17),(5.44,.16),(5.44,0)],KR,32,'z')]
    L+=[boru('g3',[(.30*math.cos(a),.30*math.sin(a),4.66),(.62*math.cos(a),.62*math.sin(a),4.14)],.035,PO,8) for a in np.arange(8)*math.pi/4+.39]
    L+=[boru('g4',[(.60,s*.52,MZ),(.30,s*.40,MZ-.02),(.12,s*.18,MZ)],[.10,.12,.14],PO,16) for s in(1,-1)]
    # yağ soğutucu ve iki tambur (resim 21, panel 1)
    L+=[don('g5',[(4.10,0),(4.10,.235),(4.54,.235),(4.60,.20),(4.61,0)],TI,36,'z',(-.98,.30,0)),don('g6',[(4.12,0),(4.12,.17),(4.42,.17),(4.46,.14),(4.47,0)],TI,30,'z',(-1.42,-.26,0)),kutu('g7',(-2.05,-.40,3.80),(-1.18,.44,4.12),ZY,.04,3),kutu('g8',(-1.72,.10,4.12),(-1.34,.44,4.30),KO,.03)]
    L+=[boru('g9',[(-.98+.24*math.cos(a),.30+.24*math.sin(a),4.20),(-.75+.1*math.cos(a),.36,4.05),(-.5,.44,4.12)],.014,r_.choice(['VH_Hortum',KO]),7) for a in(0,.9,2.2,3.6)]
    birles('Disli_Kutusu',L);civata('Disli_Civata',[((.555*math.cos(a),.555*math.sin(a),4.215),(0,0,1)) for a in np.arange(28)*2*math.pi/28],.014,.018)
    # motorların üstündeki tepe platformu ve yangın bölmesi
    birles('Motor_Tavan',[kutu('h0',(.25,-1.02,4.90),(1.55,1.02,4.925),ZY,.008)]+[kutu('h1',(x-.02,-1.02,4.86),(x+.02,1.02,4.905),ZY,.004) for x in(.30,.90,1.50)]+[boru('h2',[(x,s*.98,4.88),(x+dx,s*.72,3.84)],.022,ZY,9) for s in(1,-1) for x,dx in((.35,.30),(1.45,.35))]+[kutu('h3',(.20,-1.0,3.84),(.225,1.0,4.90),KO,.004)])
    boru('Tirabzan',kavis([(4.4,.50,3.72),(4.4,.50,4.02),(2.95,.92,4.10),(2.95,.92,3.78)],[0,.08,.08,0],5),.014,ZY,8)
# ================================================= ROTOR: göbek, salyangoz tablası, altı pala
HZ=5.50
def rotor():
    L=[don('r0',[(-.14,0),(-.14,.30),(-.10,.36),(.10,.36),(.14,.30),(.14,0)],PO,48,'z',(0,0,HZ))]
    for z in(HZ-.155,HZ+.135):      # yıldız tabla
        c=[]
        for k in range(6): a=k*math.pi/3;c+=[(.72*math.cos(a-.17),.72*math.sin(a-.17)),(.72*math.cos(a+.17),.72*math.sin(a+.17)),(.42*math.cos(a+math.pi/6),.42*math.sin(a+math.pi/6))]
        c=kavis(c,[.05,.05,.12]*6,4);n=len(c);L.append(bit('r1',[(*p,z) for p in c]+[(*p,z+.028) for p in c],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],KR,aci=35))
    for k in range(6):
        a=k*math.pi/3;R=lambda x,y,z:(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),HZ+z)
        L+=[boru('r2',[R(.64,0,-.17),R(.64,0,.18)],.060,KR,18),boru('r3',[R(.56,0,0),R(.98,0,0)],[.105,.095],PO,20),boru('r4',[R(.80,-.12,0),R(.80,.12,0)],.045,KR,14),boru('r5',[R(1.0,0,0),R(1.03,0,0),R(1.03,0,0.0),R(1.24,0,0)],[.120,.120,.092,.088],KR,22)]
        L+=[boru('r6',[R(.92,.10,.02),R(.70,.34,.02),R(.52,.36,.02)],[.035,.045,.030],TI,12),boru('r7',[R(1.10,-.09,-.02),R(1.12,-.30,-.05)],[.030,.026],KR,10)]      # sönümleyici ve pala açı kolu
    L+=[don('r8',[(.30,0),(.30,.12),(.34,.16),(.40,.62),(.44,.66),(.50,.62),(.57,.44),(.60,.20),(.61,0)],ZY,56,'z',(0,0,HZ))]      # göbek şapkası
    L+=[boru('r9',[(.30*math.cos(q),.30*math.sin(q),HZ+.14),(.40*math.cos(q),.40*math.sin(q),HZ+.42)],.018,KR,8) for q in np.arange(6)*math.pi/3+.5]
    civata('rc',[((.655*math.cos(k*math.pi/3+d),.655*math.sin(k*math.pi/3+d),HZ+.163),(0,0,1)) for k in range(6) for d in(-.10,0,.10)],.017,.022,PO);birles('Rotor',L+['rc'])
    # döner ve duran tabla: açı çubukları; tabla oyunda çubukla birlikte yatar
    L=[don('s0',[(-.05,.20),(-.05,.40),(.0,.43),(.05,.40),(.05,.20)],PO,40,'z',(0,0,5.02))]
    for k in range(6): a=k*math.pi/3-.27;L+=[boru('s1',[(.36*math.cos(a),.36*math.sin(a),5.03),(.56*math.cos(a),.56*math.sin(a),5.03)],[.05,.035],PO,10),boru('s2',[(.56*math.cos(a),.56*math.sin(a),5.03),(1.14*math.cos(a)*.99,1.14*math.sin(a)*.99,HZ-.06)],.020,KR,10)]
    birles('Tabla_Doner',L)
    birles('Tabla_Duran',[don('s3',[(-.06,.19),(-.06,.38),(.0,.41),(.0,.19)],KO,40,'z',(0,0,4.95))]+[q for a in(.3,2.4,4.5) for q in(boru('s4',[(.42*math.cos(a),.42*math.sin(a),4.93),(.50*math.cos(a),.50*math.sin(a),4.62)],.024,KR,10),boru('s5',[(.50*math.cos(a),.50*math.sin(a),4.64),(.56*math.cos(a),.56*math.sin(a),4.20)],.046,TI,14))])
    # pala: 0,60 m genişlik, NACA 0012, kökten uca 13 derece burulma; ucu sarı şeritli. +X boyunca, menteşesi x=1,24
    st=[1.24,1.62,2.1,3.2,4.6,6.0,7.4,8.8,9.8,10.35,10.80,10.975];na=lambda c:.6*(.2969*math.sqrt(c)-.126*c-.3516*c*c+.2843*c**3-.1015*c**4);cs=[(1-math.cos(q))/2 for q in np.linspace(0,math.pi,12)];K=[]
    for x in st:
        g=yum(1.30,2.0,x);tw=math.radians(8.-13.*(x-1.24)/9.7);C_=ya(.20,.60,g);kl=ya(.42,1.,g) if 0 else 1.;pr=[(c,na(c)*(1+1.2*(1-g))) for c in cs]+[(c,-na(c)*(1+1.2*(1-g))) for c in cs[-2:0:-1]];K.append([(x,-(c-.27)*C_*math.cos(tw)+q*C_*math.sin(tw),q*C_*math.cos(tw)+(c-.27)*C_*-math.sin(tw)*-1*-1) for c,q in pr])
    loft('pl0',K[:-3],'VH_Pal',aci=45);loft('pl1',K[-4:-1],'VH_Sari',aci=45);loft('pl2',K[-2:],'VH_Pal',aci=45);boru('pl3',[(1.20,0,0),(1.50,0,0)],[.085,.070],KR,18);birles('pl4',[kutu('pk%d'%q,(1.34,-.10,q*.046-.010),(2.02,.10,q*.046+.010),KR,.006) for q in(1,-1)]);civata('pl5',[((x,y,.056),(0,0,1)) for x in(1.46,1.60,1.74,1.88) for y in(-.055,.055)],.014,.014);birles('Pala',['pl0','pl1','pl2','pl3','pl4','pl5'])
    for o in('Pala',): PAR[o].data.transform(__import__('mathutils').Matrix.Translation((0,0,0)))
def krotor():      # kuyruk rotoru: eksen y, merkez 0
    L=[don('q0',[(-.10,0),(-.10,.10),(.05,.13),(.12,.12),(.22,.06),(.24,0)],PO,28,'y'),don('q1',[(-.22,0),(-.22,.055),(-.10,.055),(-.10,0)],KR,18,'y')]
    na=lambda c:.62*(.2969*math.sqrt(c)-.126*c-.3516*c*c+.2843*c**3-.1015*c**4);cs=[(1-math.cos(q))/2 for q in np.linspace(0,math.pi,10)]
    for k in range(4):
        a=k*math.pi/2+.4;ek=np.array((math.cos(a),0,math.sin(a)));te=np.array((-math.sin(a),0,math.cos(a)));up=np.array((0,1.,0));W=lambda r,c,h:tuple(ek*r+te*c+up*h);K=[]
        for r in(.50,.62,.80,1.4,2.02,2.20,2.36,2.44): C_=ya(.15,.39,yum(.5,.80,r));tw=math.radians(9-6*r/2.44);K.append([W(r,-(c-.27)*C_*math.cos(tw)+q*C_*math.sin(tw),q*C_*math.cos(tw)+(c-.27)*C_*math.sin(tw)) for c,q in [(c,na(c)) for c in cs]+[(c,-na(c)) for c in cs[-2:0:-1]]])
        L+=[loft('qa%d'%k,K[:5],'VH_Pal',aci=45),loft('qb%d'%k,K[4:6],'VH_Kirmizi',aci=45),loft('qc%d'%k,K[5:7],BE,aci=45),loft('qd%d'%k,K[6:],'VH_Kirmizi',aci=45),boru('qe%d'%k,[W(.08,0,.03),W(.52,0,.02)],[.055,.045],KR,14),kutu('qf%d'%k,(0,0,0),(.01,.01,.01),KO,0),boru('qg%d'%k,[W(.12,.10,.14),W(.44,.13,.05)],.014,KR,8)]
        c_=[W(r,c,h) for h in(.040,) for r in(.46,.60,.74) for c in(-.05,.05)];L.append(civata('qh%d'%k,[(p,(0,1,0)) for p in c_],.012,.012))
    birles('Kuyruk_Rotor',L)
# ================================================= VİNÇ
WX,WZ=0.,2.60
def vinc():
    L=[kutu('w0',(WX-.52,-.44,2.80),(WX+.52,.44,2.86),KO,.01)]
    for s in(1,-1): L.append(bit('w1',[(WX+a,s*.36+t,z) for t in(-.014,.014) for a,z in((-.42,2.82),(.42,2.82),(.20,2.36),(-.20,2.36))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],KO,duz=True))
    L+=[don('w2',[(.38,0),(.38,.17),(.66,.17),(.70,.13),(.70,0)],KO,28,'y',(WX,0,WZ)),don('w3',[(-.62,0),(-.62,.12),(-.38,.14),(-.38,0)],PO,24,'y',(WX,0,WZ)),boru('w4',[(WX,.60,WZ+.12),(WX+.2,.62,2.84)],.016,'VH_Hortum',8),boru('w5',[(WX,-.55,WZ+.10),(WX-.25,-.58,2.84)],.016,'VH_Hortum',8)];birles('Vinc_Yatak',L)
    birles('Vinc_Tambur',[don('v0',[(-.335,0),(-.335,.255),(-.315,.255),(-.315,.150),(.315,.150),(.315,.255),(.335,.255),(.335,0)],KO,44,'y')]+[don('v1',[(-.308+.0236*k,.150),(-.303+.0236*k,.168),(-.2962+.0236*k,.174),(-.2894+.0236*k,.168),(-.2844+.0236*k,.150)],'CK_Halat',34,'y') for k in range(26)])
    don('Halat',[(0,0),(0,.0127),(-1,.0127),(-1,0)],'CK_Halat',10,'z')      # 1 m: oyunda boyu uzar
    B=[];
    for s in(1,-1): c=kavis([(-.15,.30),(.15,.30),(.17,-.05),(.07,-.24),(-.07,-.24),(-.17,-.05)],[.10,.10,.05,.04,.04,.05],4);n=len(c);B.append(bit('kb',[(a,s*.050-.012,b) for a,b in c]+[(a,s*.050+.012,b) for a,b in c],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],'VH_Sari',aci=35))
    B+=[don('kd',[(-.034,0),(-.034,.135),(-.016,.115),(.016,.115),(.034,.135),(.034,0)],PO,32,'y',(0,0,.08)),boru('ke',[(0,-.09,.08),(0,.09,.08)],.028,KR,14),don('kf',[(-.40,0),(-.40,.045),(-.30,.050),(-.24,.050),(-.24,0)],PO,20,'z')]
    hk=[(0,0,-.40),(0,0,-.50),(.02,0,-.56),(.095,0,-.63),(.125,0,-.73),(.085,0,-.83),(0,0,-.87),(-.085,0,-.83),(-.120,0,-.745),(-.115,0,-.68)];B.append(boru('kg',yum3_(hk),[ya(.030,.050,min(q/18.,1)) if q<20 else ya(.052,.016,(q-20)/25.) for q in range(len(yum3_(hk)))],PO,16));B.append(boru('kh',[(-.02,.0,-.52),(-.105,0,-.67)],[.016,.012],KR,8));birles('Kanca_Blok',B)
    # dört askı kolu: yük sabitlenince uzanır
    L=[]
    for x in(2.35,-3.05):
        for s in(1,-1): w=om(x)[0];L+=[boru('ak',[(x+.28,s*(w-.10),2.90),(x,s*(w-.02),2.52)],.026,KO,9),boru('al',[(x-.28,s*(w-.10),2.90),(x,s*(w-.02),2.52)],.026,KO,9),don('am',[(-.05,0),(-.05,.07),(.05,.07),(.05,0)],PO,16,'x',(x,s*(w-.02),2.49)),boru('an',[(x,s*(w-.02),2.46),(x+.03,s*(w-.02),2.38),(x,s*(w-.02),2.32),(x-.05,s*(w-.02),2.37)],.018,KR,8)]
    birles('Aski_Kolu',L)
def yum3_(P,n=5): P=np.array(P,float);t=np.arange(len(P));u=np.linspace(0,len(P)-1,(len(P)-1)*n+1);return [tuple(float(egri(np.c_[t,P[:,k]],[q])[0]) for k in range(3)) for q in u]
# ================================================= KABİN SACI: planda süper elips burun; u çevre boyunca (0 burun, + sol), z yükseklik
HW=[(.70,.66),(.80,.80),(.95,.93),(1.15,1.02),(1.4,1.06),(2.2,1.065),(2.9,1.02),(3.25,.95),(3.45,.86),(3.58,.72)];XF=[(.70,6.95),(.80,7.18),(.95,7.45),(1.15,7.70),(1.4,7.88),(1.7,7.96),(1.95,7.92),(2.15,7.78),(2.6,7.42),(3.0,7.12),(3.3,6.90),(3.45,6.76),(3.58,6.55)];LN,XB=1.95,6.15;ZA,ZU=.70,3.58
def kab(u,z,ic=0.):
    u,z=np.asarray(u,float),np.asarray(z,float);b=egri(HW,np.clip(z,ZA,ZU))-ic;a=egri(XF,np.clip(z,ZA,ZU))-XB-ic;t=np.clip(np.abs(u)/LN,0,1)*math.pi/2;x=XB+a*np.abs(np.cos(t))**.62;y=b*np.abs(np.sin(t))**.70;x=np.where(np.abs(u)>LN,XB-(np.abs(u)-LN),x);return np.c_[x,y*np.sign(u),z]
UA=LN+XB-4.62      # arka duvar x=4,62
def pen():      # pencereler (u,z), sol yan; sağı aynadır
    return dict(On=kavis([(.055,2.12),(1.20,2.10),(1.24,2.20),(1.13,3.20),(.055,3.24)],[.05,.05,.05,.09,.07],4),Ceyrek=kavis([(1.36,1.72),(1.93,1.62),(1.93,3.16),(1.25,3.17)],[.10,.06,.08,.07],4),Kapi=kavis([(2.12,1.86),(2.78,1.86),(2.78,3.12),(2.12,3.12)],.10,5),Yan=kavis([(3.02,2.02),(3.36,2.02),(3.36,3.00),(3.02,3.00)],.09,5),Alt=kavis([(.42,1.55),(1.16,1.52),(1.22,1.98),(.40,2.00)],.07,4))
def kabin_dis():
    W=pen();ku=[(.70,1.18,ZY),(1.18,1.30,BE),(1.30,1.50,TU),(1.50,ZU,BE)]
    KP=kavis([(1.99,.98),(2.92,.98),(2.92,3.26),(1.99,3.26)],[.10,.10,.14,.14],5);Q=__import__('shapely.geometry',fromlist=['Polygon']);Pg=Q.Polygon
    for s,S in((1,'L'),(-1,'R')):
        kp=Pg([(a*s,b) for a,b in KP])
        for i,(z0,z1,mt) in enumerate(ku):
            q=Q.box(min(0,s*UA),z0,max(0,s*UA),z1);q=q.difference(kp.buffer(.006))
            for ad in('On','Ceyrek','Yan','Alt'): q=q.difference(Pg([(a*s,b) for a,b in W[ad]]))
            for j,g in enumerate(getattr(q,'geoms',[q])):
                if g.area>.0005: levha('Kb_%d%d_%s'%(i,j,S),list(g.exterior.coords)[:-1],kab,mt,delik=[list(h.coords)[:-1] for h in g.interiors],e=.075,kiv=.0)
            g=kp.intersection(Q.box(-9,z0,9,z1)).difference(Pg([(a*s,b) for a,b in W['Kapi']]))
            for j,g in enumerate(getattr(g,'geoms',[g])):
                if g.area>.0005: levha('KpS_%d%d_%s'%(i,j,S),list(g.exterior.coords)[:-1],kab,mt,delik=[list(h.coords)[:-1] for h in g.interiors],e=.075,kiv=.0)
        for ad,c in W.items():      # cam, lastik fitil, çerçeve
            cc=[(a*s,b) for a,b in c];f=[tuple(p) for p in kab(*np.array(sik(cc,.05)).T)];o='Kp' if ad=='Kapi' else 'Kb'
            levha(o+'_Cam_%s_%s'%(ad,S),cc,lambda a,b:kab(a,b,.012),'MP_Cam',e=.09,kiv=0);boru(o+'F_%s_%s'%(ad,S),f+f[:2],.013,'MP_Kaucuk',7,False)
        f=[tuple(p) for p in kab(*np.array(sik([(a*s,b) for a,b in KP],.05)).T)];boru('Kb_KapiFitil_'+S,f+f[:2],.009,'MP_Kaucuk',6,False)
        a=kab([s*2.86],[2.02])[0];birles('KpS_Kol_'+S,[kutu('ko',(a[0]-.015,min(a[1],a[1]+s*.035),1.98),(a[0]+.13,max(a[1],a[1]+s*.035),2.02),KR,.008),don('kt',[(0,.03),(s*.012,.03),(s*.014,0)],KR,16,'y',(a[0]+.12,a[1],2.0))]);birles('Kb_Mentese_'+S,[boru('mn',[tuple(kab([s*1.985],[z])[0]+(0,s*.012,0)),tuple(kab([s*1.985],[z+.12])[0]+(0,s*.012,0))],.013,KO,8) for z in(1.35,2.9)])
        birles('Kb_Basamak_'+S,[boru('ba',kavis([(5.75,s*.72,.80),(5.75,s*.86,.52),(5.35,s*.86,.52),(5.35,s*.72,.80)],[0,.05,.05,0],4),.016,ZY,8)]);don('Kb_Isik_'+S,[(0,.034),(.02,.034),(.045,.020),(.052,0)],'VH_IsikK' if s>0 else 'VH_IsikY',14,'z',(4.95,s*.98,3.42))
    # orta direk, tavan, karın, arka duvar
    f=lambda x,y:np.c_[x,y,ZU+.085*(1-(np.abs(y)/.74)**2.2)*np.clip((6.75-np.asarray(x))/.6,0,1)**.5];c=[tuple(p[:2]) for p in kab(np.linspace(-UA,UA,80),np.full(80,ZU))];levha('Kb_Tavan',c,f,BE,e=.10,kiv=0)
    g=lambda x,y:np.c_[x,y,ZA-.06*(1-(np.abs(y)/.68)**2)];c=[tuple(p[:2]) for p in kab(np.linspace(-UA,UA,80),np.full(80,ZA))];levha('Kb_Karin',c,g,ZY,e=.12,kiv=0)
    ar=[(-.98,.95),(.98,.95),(1.05,1.4),(1.05,2.3),(.98,3.05),(.72,ZU),(-.72,ZU),(-.98,3.05),(-1.05,2.3),(-1.05,1.4)];ap=kavis([(-.80,1.16),(.80,1.16),(.86,1.7),(.80,2.72),(-.80,2.72),(-.86,1.7)],.10,5);d=lambda y,z:np.c_[4.62-.10*np.clip((np.asarray(z)-.95)/1.2,0,1),y,z]
    levha('Kb_Arka',ar,d,ZY,delik=[ap],e=.10,kiv=0);levha('Kb_Cam_Arka',ap,d,'MP_Cam',e=.12,kiv=0);q=[tuple(p) for p in d(*np.array(sik(ap,.06)).T)];boru('KbF_Arka',q+q[:2],.014,'MP_Kaucuk',7,False)
    alt=[(4.62,y,z) for y,z in((-.98,.95),(.98,.95),(.66,ZA),(-.66,ZA))];bit('Kb_ArkaAlt',alt,[(0,1,2,3)],ZY,duz=True)
    H=[]
    for s in(1,-1):
        for u in(1.62+.0,2.97,3.44): H.append((kab([s*u],[.80])[0],kab([s*u],[1.50])[0],kab([s*u],[1.2])[0]-np.array((5.5,0,1.2))))
        for z in(.90,1.17): 
            U=np.linspace(.1,UA-.05,24);T=kab(s*U,np.full(24,z));H+=[(a,b,(a+b)/2-np.array((5.6,0,z))) for a,b in zip(T,T[1:])]
    percin('Kb_Percin',H,.08,.005);boru('Kb_Pitot',[(7.70,.34,1.02),(8.02,.36,1.00),(8.34,.36,1.00)],[.016,.013,.011],KR,8)
    birles('Kb_Silecek',[q for s in(1,-1) for q in(boru('sl',[tuple(kab([s*.62],[2.06])[0]+(.035,0,0)),tuple(kab([s*.40],[2.78])[0]+(.035,0,.02))],.007,KO,6),boru('sm',[tuple(kab([s*.40],[2.40])[0]+(.025,0,0)),tuple(kab([s*.40],[3.02])[0]+(.025,0,0))],.009,'MP_Kaucuk',6))])
    for i,(y,z) in enumerate(((.22,1.00),(-.22,1.00))): x=float(egri(XF,[z])[0])-.16;don('Kb_Far%d'%i,[(x-.05,0),(x+.03,.10),(x+.065,.112),(x+.075,.105),(x+.060,.098),(x+.05,0)],KR,28,'x',(0,y,z));don('Kb_FarCam%d'%i,[(x+.066,.10),(x+.085,.06),(x+.090,0)],'MP_FarCam',28,'x',(0,y,z))
# ================================================= KABİN İÇİ (resim 15, 16). Pilot sağda (y<0), yardımcı solda, üçüncü pilot arkaya bakar ve yükü görür (resim 20, panel 4)
IC='VH_Ic';PN='VH_Pano';DZ=1.06;GZ=[];LV={}      # GZ: ibreler; LV: menteşeli kollar {ad:(parçalar, menteşe)}
def saat(ad,c,n,u,r,yuva,ibre=None,uz=.80,koyu=True):      # c merkez, n dışa bakan yön (pilota), u yukarı; yuva: dokudaki yer
    c,n,u=[np.array(q,float) for q in(c,n,u)];n/=np.linalg.norm(n);u-=n*(u@n);u/=np.linalg.norm(u);s=np.cross(u,n);k_=40      # s: okuyanın sağı
    P=[c+n*.002]+[c+n*.002+r*(math.sin(a)*s+math.cos(a)*u) for a in np.arange(k_)*2*math.pi/k_];U0,V0=yuva%4*.25+.125,1-(yuva//4+.5)/4
    uv=[(U0,V0)]+[(U0+.1185*math.sin(a),V0+.1185*math.cos(a)) for a in np.arange(k_)*2*math.pi/k_];F=[(0,1+(i+1)%k_,1+i) for i in range(k_)]
    if np.cross(P[2]-P[0],P[1]-P[0])@n<0: F=[f[::-1] for f in F]
    L=[nesne(ad+'_y',P,F,'VH_Kadran',uv=uv,duz=True)]
    Q=[];G=[]      # çerçeve halkası
    for i in range(k_):
        a=i*2*math.pi/k_;d=math.sin(a)*s+math.cos(a)*u
        for rr,h in((r*.99,.0025),(r*1.0,.010),(r*1.09,.010),(r*1.12,.0)): Q.append(c+d*rr+n*h)
        for j in range(3): G.append((i*4+j,((i+1)%k_)*4+j,((i+1)%k_)*4+j+1,i*4+j+1))
    L.append(bit(ad+'_c',Q,G,'MP_Bakalit'));L.append(civata(ad+'_v',[(c+(s*i+u*j)*r*.96+n*.001,n) for i in(-1,1) for j in(-1,1)],.0035,.002,'MP_Celik'))
    if ibre:
        for t,(an,w,l) in enumerate(ibre): 
            W=lambda x,y,h:tuple(c+s*x+u*y+n*h);h=.0045+.0014*t;q=bit('%s'%an,[W(-w,-r*.18,h),W(w,-r*.18,h),W(w*.45,r*l*.86,h),W(0,r*l,h),W(-w*.45,r*l*.86,h)]+[W(r*.10*math.cos(a),r*.10*math.sin(a),h+.0012) for a in np.arange(12)*math.pi/6],[(0,1,2,3,4),tuple(range(5,17))],'VH_IbreB',duz=True);GZ.append((an,tuple(c),tuple(n)))
    return L
def salter(ad,c,n,u,boy=.017,mt='MP_Celik'):      # metal mandallı şalter
    c,n,u=[np.array(q,float) for q in(c,n,u)];n/=np.linalg.norm(n);return [boru(ad+'t',[tuple(c),tuple(c+n*.006)],.0062,mt,8),boru(ad+'k',[tuple(c+n*.004),tuple(c+n*(boy)+u*boy*.42),tuple(c+n*(boy+.006)+u*boy*.52)],[.0022,.0034,.0036],mt,7)]
def etiket(ad,c,n,u,w,h,k):      # panel yazısı: dokunun k numaralı yuvası
    c,n,u=[np.array(q,float) for q in(c,n,u)];n/=np.linalg.norm(n);u-=n*(u@n);u/=np.linalg.norm(u);s=np.cross(u,n);U0,V0=k%8/8,1-(k//8)/16
    P=[c+n*.0012+s*a*w/2+u*b*h/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];uv=[(U0+.004,V0-.060),(U0+.121,V0-.060),(U0+.121,V0-.0025),(U0+.004,V0-.0025)];F=[(0,1,2,3)]
    if np.cross(P[1]-P[0],P[2]-P[0])@n<0: F=[(3,2,1,0)]
    return nesne(ad,P,F,'VH_Yazi',uv=uv,duz=True)
def koltuk(ad,x,y,yon):      # boru iskelet, yeşil döşeme, bel ve omuz kemeri. yon +1 öne bakar
    q=lambda a,b,c:(x+yon*a,y+b,DZ+c);L=[]
    def yas(ad,a,b,mt,r): p,q_=q(*a),q(*b);return kutu(ad,tuple(min(i,j) for i,j in zip(p,q_)),tuple(max(i,j) for i,j in zip(p,q_)),mt,r,4)
    L+=[yas('ko0',(-.20,-.23,.36),(.26,.23,.47),'VH_Doseme',.045),yas('ko0b',(-.17,-.20,.455),(.22,.20,.485),'VH_Doseme',.03)]
    L.append(loft('ko1',[[q(-.20-.17*t-.012*math.sin(math.pi*t)+d,b*w,.42+.66*t) for d,b in((.0,-1),(.075,-.92),(.075,.92),(0,1),(-.05,.94),(-.05,-.94))] for t,w in((0,.21),(.12,.225),(.5,.23),(.85,.215),(1.,.17))],'VH_Doseme',aci=50))
    for k in range(1,6): t=k/6.;L.append(boru('kd',[q(-.20-.17*t+.066,b,.42+.66*t) for b in(-.205,0,.205)],.0045,IC,6))
    for s in(1,-1):
        L+=[boru('kb',kavis([q(.24,s*.235,.05),q(.24,s*.235,.38),q(-.24,s*.235,.40),q(-.44,s*.235,1.12)],[0,.05,.08,0],5),.014,IC,9),boru('kc',[q(-.22,s*.235,.05),q(-.24,s*.235,.40)],.014,IC,9),kutu('kr',q(-.30,s*.235-.02,.0)[:0] or (x-.32,y+s*.235-.022,DZ),(x+.32,y+s*.235+.022,DZ+.045),'VH_Koyu',.006)]
        L+=[boru('ke',[q(-.36,s*.085,1.04),q(-.27,s*.085,.92),q(-.17,s*.080,.66),q(-.06,s*.060,.505)],.0,'VH_Kemer',4) if 0 else bit('ke',[q(a,s*b+d,c) for a,b,c in((-.43,.085,1.10),(-.315,.09,1.075),(-.255,.085,.90),(-.175,.075,.62),(-.09,.05,.505)) for d in(-.022,.022)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)],'VH_Kemer',duz=False)]
        L+=[bit('kf',[q(a,s*b,c) for a,b,c in((-.20,.235,.42),(-.14,.235,.42),(-.10,.15,.497),(-.16,.15,.497),(-.055,.03,.503),(-.115,.03,.503))],[(0,1,2,3),(3,2,4,5)],'VH_Kemer')]
    L.append(don('kt',[(DZ+.500,0),(DZ+.500,.036),(DZ+.512,.036),(DZ+.516,.024),(DZ+.516,0)],'MP_Celik',20,'z',(q(-.09,0,0)[0],y,0)));L.append(yas('ka',(-.10,.255,.60),(.20,.315,.645),'VH_Doseme',.02));L.append(boru('ka2',[q(-.30,.25,.62),q(-.08,.285,.62)],.013,IC,8));return birles(ad,L)
def kol_cyc(ad,x,y,yon=1):      # silindirik çubuk: körük, S boyun, topuzunda dört düğme
    q=lambda a,b,c:(x+yon*a,y+b,DZ+c);L=[boru('cy0',yum3_([q(0,0,.04),q(.02,0,.24),q(.075,0,.42),q(.06,0,.56),q(.0,0,.64)],6),.0135,IC,12),boru('cy1',yum3_([q(.0,0,.62),q(-.012,0,.69),q(-.006,0,.76),q(.012,0,.815)],5),[ya(.021,.025,k/15) for k in range(16)],'MP_Bakalit',16),kutu('cy2',(x-.022+yon*.010,y-.026,DZ+.800),(x+.022+yon*.010,y+.026,DZ+.842),'MP_Bakalit',.012,3)]
    L+=[boru('cy3',[q(-.018,.013,.826),q(-.034,.013,.832)],.0065,'VH_Kirmizi',12),boru('cy4',[q(-.018,-.013,.826),q(-.032,-.013,.831)],.0062,'MP_Kara',12),boru('cy5',[q(.026,0,.755),q(.040,0,.752)],.007,'MP_Kara',10),boru('cy6',[q(0,.024,.818),q(0,.036,.820)],.005,'MP_Kara',10)]
    birles(ad,L);LV[ad]=([ad],(x,y,DZ+.05));return don('Ks_'+ad,[(DZ,.0),(DZ,.075),(DZ+.018,.070),(DZ+.03,.058),(DZ+.045,.060),(DZ+.058,.044),(DZ+.072,.046),(DZ+.088,.028),(DZ+.11,.020),(DZ+.11,.0)],'MP_Kaucuk',24,'z',(x,y,0))
def kol_col(ad,x,y):      # kolektif: dipten menteşeli, ucunda gaz tutamağı ve küçük kutu
    L=[boru('co0',[(x,y,DZ+.20),(x+.36,y,DZ+.30)],.016,IC,12),boru('co1',[(x+.30,y,DZ+.283),(x+.46,y,DZ+.328)],.023,'MP_Bakalit',18),kutu('co2',(x+.45,y-.030,DZ+.312),(x+.525,y+.030,DZ+.362),'MP_Bakalit',.010,3)]+[boru('co3',[(x+.355+.018*k,y,DZ+.2985+.005*k),(x+.363+.018*k,y,DZ+.3008+.005*k)],.0248,'MP_Bakalit',18) for k in range(5)]
    L+=salter('co4',(x+.47,y+.014,DZ+.362),(0,0,1),(1,0,0),.014)+salter('co5',(x+.495,y-.012,DZ+.362),(0,0,1),(1,0,0),.014)+[boru('co6',[(x+.518,y+.012,DZ+.340),(x+.534,y+.012,DZ+.342)],.006,'VH_Kirmizi',10)];birles(ad,L);LV[ad]=([ad],(x,y,DZ+.20));return kutu('Ks_'+ad,(x-.07,y-.045,DZ),(x+.07,y+.045,DZ+.24),IC,.012)
def pedal(ad,x,y):
    L=[boru('pe0',[(x-.10,y,DZ+.02),(x-.02,y,DZ+.15)],.014,'MP_Celik',10),kutu('pe1',(x-.035,y-.065,DZ+.135),(x-.018,y+.065,DZ+.265),'MP_Celik',.006)]+[kutu('pe2',(x-.0385,y-.062,DZ+.150+.022*k),(x-.034,y+.062,DZ+.158+.022*k),'VH_Koyu',.001) for k in range(5)];birles(ad,L);LV[ad]=([ad],(x-.02,y,DZ+.20))
def kabin_ic():
    W=pen();Q=__import__('shapely.geometry',fromlist=['Polygon']);Pg=Q.Polygon;KP=kavis([(1.99,.98),(2.92,.98),(2.92,3.26),(1.99,3.26)],[.10,.10,.14,.14],5)
    for s,S in((1,'L'),(-1,'R')):      # iç sac: aynı pencereler, 45 mm içeride
        kp=Pg([(a*s,b) for a,b in KP]);q=Q.box(min(0,s*(UA-.03)),DZ-.02,max(0,s*(UA-.03)),ZU-.05).difference(kp.buffer(.004))
        for ad in('On','Ceyrek','Yan','Alt'): q=q.difference(Pg([(a*s,b) for a,b in W[ad]]))
        for j,g in enumerate(getattr(q,'geoms',[q])):
            if g.area>.0005: levha('Yan_Ic_%d_%s'%(j,S),list(g.exterior.coords)[:-1],lambda a,b:kab(a,b,.045),IC,delik=[list(h.coords)[:-1] for h in g.interiors],e=.085,kiv=0)
        g=kp.buffer(-.012).difference(Pg([(a*s,b) for a,b in W['Kapi']]));levha('Kapi_Ic_'+S,list(g.exterior.coords)[:-1],lambda a,b:kab(a,b,.040),IC,delik=[list(h.coords)[:-1] for h in g.interiors],e=.08,kiv=0)
        for ad,c in W.items():      # pencerenin et kalınlığı: dıştan içe
            C_=np.array(sik([(a*s,b) for a,b in c],.06));A,B=kab(C_[:,0],C_[:,1]),kab(C_[:,0],C_[:,1],.045);n=len(C_);bit(('KpIc_' if ad=='Kapi' else 'Ic_')+'Pervaz_%s_%s'%(ad,S),list(A)+list(B),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],IC)
        # kaburgalar
        R=[]
        for u,z0,z1 in((1.28,2.10,3.50),(1.965,DZ,3.50),(2.955,DZ,3.50),(3.42,DZ,3.50)):
            zz=np.linspace(z0,z1,14);A=kab(np.full(14,s*u),zz,.045);B=kab(np.full(14,s*u),zz,.085);t=kab(np.full(14,s*(u+.02)),zz,.045)-kab(np.full(14,s*(u-.02)),zz,.045);t/=np.linalg.norm(t,axis=1)[:,None]*1.;K=[[tuple(a-d*.018),tuple(b-d*.018),tuple(b+d*.018),tuple(a+d*.018)] for a,b,d in zip(A,B,t)];R.append(loft('kbr',K,IC))
        birles('Ic_Kaburga_'+S,R)
        a=kab([s*2.72],[1.72],.045)[0];birles('KpIc_Kol_'+S,[boru('kk',[(a[0],a[1],1.72),(a[0],a[1]-s*.045,1.72),(a[0]+.13,a[1]-s*.045,1.70)],.009,'MP_Celik',9),boru('kk2',kavis([(a[0]+.42,a[1],1.50),(a[0]+.42,a[1]-s*.05,1.50),(a[0]+.42,a[1]-s*.05,1.74),(a[0]+.42,a[1],1.74)],[0,.02,.02,0],4),.011,'VH_Koyu',9)])
        kutu('Ic_Cep_'+S,(5.86,min(s*.93,s*1.0),1.24),(6.36,max(s*.93,s*1.0),1.56),IC,.02)
    # orta direk, tavan, döşeme
    c=[tuple(p[:2]) for p in kab(np.linspace(-UA+.03,UA-.03,60),np.full(60,ZU-.06),.05)];levha('Tavan_Ic',c,lambda x,y:np.c_[x,y,ZU-.045+.04*(1-(np.abs(y)/.8)**2)],IC,e=.12,kiv=0);birles('Ic_TavanKaburga',[kutu('tk',(x-.018,-.86,ZU-.085),(x+.018,.86,ZU-.03),IC,.004) for x in(5.05,5.65,6.2)])
    c=[tuple(p[:2]) for p in kab(np.linspace(-UA+.03,UA-.03,70),np.full(70,DZ),.045)];levha('Doseme',c,lambda x,y:np.c_[x,y,np.full(len(np.atleast_1d(x)),DZ)],'VH_Zemin',e=.14,kiv=0);birles('Ic_ZeminVida',[civata('zv',[((x,y,DZ),(0,0,1)) for x in np.arange(4.75,7.1,.24) for y in(-.62,0,.62)],.008,.002,'MP_Celik')])
    ar=[(-.93,DZ),(.93,DZ),(1.0,1.4),(1.0,2.3),(.94,3.05),(.72,3.46),(-.72,3.46),(-.94,3.05),(-1.0,2.3),(-1.0,1.4)];ap=kavis([(-.80,1.16),(.80,1.16),(.86,1.7),(.80,2.72),(-.80,2.72),(-.86,1.7)],.10,5);levha('Arka_Ic',ar,lambda y,z:np.c_[4.665-.10*np.clip((np.asarray(z)-.95)/1.2,0,1),y,z],IC,delik=[ap],e=.10,kiv=0)
    # ---- gösterge panosu: kemerli, hafif yatık
    PX0,e_=6.98,math.radians(12);nn=np.array((-math.cos(e_),0,math.sin(e_)));uu=np.array((math.sin(e_),0,math.cos(e_)));O=np.array((PX0,0,1.62));W3=lambda y,v,h=0.:tuple(O+np.array((0,y,0))+uu*v+nn*h)
    cz=[(-.80,-.20),(.80,-.20),(.82,.10),(.72,.27),(.40,.345),(-.40,.345),(-.72,.27),(-.82,.10)];ck=[tuple(p) for p in kavis(cz,[.04,.04,.10,.12,.15,.15,.12,.10],5)];n=len(ck);bit('Gg_Pano',[W3(a,b,0) for a,b in ck]+[W3(a,b,-.10) for a,b in ck],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],PN)
    ust=[p for p in ck if p[1]>.02];ust=sorted(ust,key=lambda p:-math.atan2(p[1]+.6,p[0]));m=len(ust);bit('Gg_Siperlik',[W3(a*.995,b-.006,h) for h in(-.02,.085) for a,b in ust]+[W3(a*1.02,b+.022,h) for h in(-.12,.088) for a,b in ust],[(i,i+1,m+i+1,m+i) for i in range(m-1)]+[(2*m+i,3*m+i,3*m+i+1,2*m+i+1) for i in range(m-1)]+[(m+i,m+i+1,3*m+i+1,3*m+i) for i in range(m-1)],'MP_Bakalit',aci=50)
    # panonun arkasından buruna uzanan siyah örtü: camda yansıma yapmaz, pano ile cam arasını kapatır
    A=[W3(a*1.02,b+.012,0) for a,b in ust];yb=np.linspace(-1.55,1.55,len(ust));B=[tuple(kab([-u_],[1.93+.10*(1-(u_/1.55)**2)],.05)[0]) for u_ in(yb if ust[0][0]>0 else -yb)];B=[min([tuple(kab([k],[a_[2]-.04],.05)[0]) for k in np.linspace(-1.75,1.75,71)],key=lambda q:abs(q[1]-a_[1]*1.12)) for a_ in A];bit('Gg_Ortu',A+B,[(i,i+1,m+i+1,m+i) for i in range(m-1)],'MP_Kara',aci=60)
    L=[];S_=lambda ad,y,v,r,yv,ib=None:L.extend(saat('g'+ad,W3(y,v),nn,uu,r,yv,ib))
    for s,T in((-1,'R'),(1,'L')):      # iki uçuş takımı
        q=lambda a:s*.55+a*-1.      # okuyanın solu +y
        S_('hiz'+T,q(-.135),.165,.056,0,[('Ibre_Hiz_'+T,.0032,.80)]);S_('uf'+T,q(0),.180,.062,14);S_('irt'+T,q(.135),.165,.056,1,[('Ibre_Irtifa_'+T,.0032,.82),('Ibre_IrtBin_'+T,.0045,.52)])
        S_('dik'+T,q(-.135),.028,.056,2,[('Ibre_Dikey_'+T,.0032,.80)]);S_('pus'+T,q(0),.030,.060,3);S_('dev'+T,q(.135),.028,.056,4,[('Ibre_Rotor_'+T,.0034,.80),('Ibre_Dev1_'+T,.0026,.70),('Ibre_Dev2_'+T,.0026,.64)]);S_('sa'+T,q(-.135),-.105,.042,15,[('Ibre_Saat_'+T,.0036,.52),('Ibre_Dakika_'+T,.0028,.80)]);S_('yk'+T,q(.0),-.105,.046,13,[('Ibre_Yuk_'+T,.0032,.80)]);S_('ht'+T,q(.135),-.105,.042,12,[('Ibre_Halat_'+T,.0028,.80)])
        for ad_,m_,rr,yv in(('Ufuk_'+T,W3(q(0),.180),.062*.80,14),('Pusula_'+T,W3(q(0),.030),.060*.97,3)):      # dönen kartlar: ufuk yatış ve yunuslamayla, pusula yönle döner
            c_,n_,u_=[np.array(z_,float) for z_ in(m_,nn,uu)];n_/=np.linalg.norm(n_);u_-=n_*(u_@n_);u_/=np.linalg.norm(u_);s_=np.cross(u_,n_);t_=np.arange(40)*2*math.pi/40;f_=.80 if yv==14 else .97;U0,V0=yv%4*.25+.125,1-(yv//4+.5)/4
            P_=[c_+n_*.0042]+[c_+n_*.0042+rr*(math.sin(a)*s_+math.cos(a)*u_) for a in t_];F_=[(0,1+(i+1)%40,1+i) for i in range(40)]
            if np.cross(P_[2]-P_[0],P_[1]-P_[0])@n_<0: F_=[g[::-1] for g in F_]
            nesne(ad_,P_,F_,'VH_Kadran',uv=[(U0,V0)]+[(U0+.1185*f_*math.sin(a),V0+.1185*f_*math.cos(a)) for a in t_],duz=True);GZ.append((ad_,tuple(c_),tuple(n_)))
        # yapay ufkun uçağı
        c=W3(q(0),.180,.007);L.append(birles('ucak'+T,[bit('uc0',[W3(q(a),.180+b,.008) for a,b in((-.030,.0015),(-.010,.0015),(-.010,-.0015),(-.030,-.0015))],[(0,1,2,3)],'VH_Sari',duz=True),bit('uc1',[W3(q(a),.180+b,.008) for a,b in((.010,.0015),(.030,.0015),(.030,-.0015),(.010,-.0015))],[(0,1,2,3)],'VH_Sari',duz=True),don('uc2',[(0,0),(0,.002),(.001,.002),(.001,0)],'VH_Sari',8,'x',c)]))
    for j,(yv,ad) in enumerate(((5,'Tork'),(6,'Isi'),(7,'Gaz'),(8,'YagB'),(9,'YagI'))):      # motor sütunları: 1 sol, 2 sağ
        for k,y in((1,.060),(2,-.060)): S_('%s%d'%(ad,k),y+.09,.245-.098*j,.040,yv,[('Ibre_%s%d'%(ad,k),.0026,.80)])
    S_('yak',-.115,.245,.040,10,[('Ibre_Yakit',.0026,.80)]);S_('hd1',-.115,.147,.036,11,[('Ibre_Hid1',.0024,.80)]);S_('hd2',-.115,.055,.036,11,[('Ibre_Hid2',.0024,.80)])
    birles('Gg_Saatler',L);L=[];E_=[]
    for k_,y,v,w in((36,-.55,.275,.10),(37,.55,.275,.10),(32,-.30,-.165,.13),(33,.30,-.165,.14),(34,.02,-.180,.13),(31,-.112,-.020,.09),(20,-.16,.147,.045),(21,-.16,.055,.045)): E_.append(etiket('pe%d'%k_,W3(y,v),nn,uu,w,w*.20,k_))
    E0=list(E_)
    for i in range(5):      # uyarı lambaları: iki yangın kolu, on lamba
        for k in range(2): p=W3(-.090-.045*k,-.040-.030*i,.0);L.append(kutu('uy',(p[0]-.012,p[1]-.019,p[2]-.012),(p[0]+.004,p[1]+.019,p[2]+.012),'VH_IsikT',.003))
    birles('Uyari',L);birles('Gg_Yangin',[q for k,y in((0,.055),(1,-.02)) for q in(boru('yk0',[W3(y+.02,.300,0),W3(y+.02,.300,.030)],.008,'MP_Celik',10),kutu('yk1',(W3(y+.02,.3,.030)[0]-.012,y-.012,W3(0,.3,.03)[2]-.010),(W3(y+.02,.3,.03)[0]+.008,y+.052,W3(0,.3,.03)[2]+.010),'VH_Kirmizi',.004))])
    # ---- orta konsol: eğik telsiz tepsileri, şalterler
    kn=[(6.92,1.42),(6.62,1.40),(6.20,1.36),(5.72,1.36),(5.72,DZ),(6.92,DZ)];bit('Gg_Konsol',[(a,s*.17,b) for s in(1,-1) for a,b in kn],[tuple(range(6)),tuple(range(6,12))[::-1]]+[(i,6+i,6+(i+1)%6,(i+1)%6) for i in range(6)],PN,duz=True);L=[];E_=E0
    yz=lambda x:float(np.interp(x,[5.72,6.20,6.62,6.92],[1.36,1.36,1.40,1.42]));k=0
    for x in(6.80,6.66,6.50,6.34,6.18,6.02,5.86):
        z=yz(x);L.append(kutu('tp',(x-.065,-.155,z-.004),(x+.065,.155,z+.006),PN,.003));L+=[civata('tv',[((x+a,b,z+.006),(0,0,1)) for a in(-.055,.055) for b in(-.145,.145)],.005,.002,'MP_Celik')]
        if k%3==0:      # telsiz: iki büyük, iki küçük düğme, döner numara penceresi
            for y in(-.11,.11): L.append(don('td',[(z+.006,0),(z+.006,.019),(z+.024,.017),(z+.026,.0)],'MP_Bakalit',18,'z',(x,y,0)))
            for y in(-.055,.055): L.append(don('tk',[(z+.006,0),(z+.006,.010),(z+.022,.009),(z+.023,.0)],'MP_Bakalit',14,'z',(x-.025,y,0)))
            L.append(kutu('tn',(x+.012,-.045,z+.004),(x+.036,.045,z+.0075),'MP_Kara',.001));E_.append(etiket('et',(x-.05,0,z+.0062),(0,0,1),(1,0,0),.09,.016,24+k//3))
        else:
            for i,y in enumerate((-.12,-.072,-.024,.024,.072,.12)): L+=salter('ks',(x-.005,y,z+.006),(0,0,1),(1 if (i+k)%4 else -1,0,0));E_.append(etiket('et',(x+.030,y,z+.0062),(0,0,1),(1,0,0),.042,.011,(k*6+i)%24))
        k+=1
    birles('Gg_Konsol_Ust',L)
    # ---- tepe paneli: motor kolları, rotor freni, sigortalar
    TZ=3.36;kutu('Gg_Tepe',(5.95,-.30,TZ),(6.62,.30,TZ+.12),PN,.012);L=[]
    for i in range(6):
        for j in range(9):
            x,y=6.02+.052*i,-.255+.064*j
            if j<4: L.append(boru('sg',[(x,y,TZ),(x,y,TZ-.013)],.006,'MP_Kara',8))
            else: L+=salter('ts',(x,y,TZ),(0,0,-1),(1 if (i*3+j)%5 else -1,0,0));E_.append(etiket('et',(x+.024,y,TZ-.0002),(0,0,-1),(-1,0,0),.052,.012,(i*5+j)%24)) if i%2 else None
    birles('Gg_Tepe_Alt',L)
    for k,y in((1,.10),(2,-.10)): birles('Kol_Motor%d'%k,[boru('mk0',[(6.45,y,TZ-.01),(6.41,y,TZ-.13)],.008,'MP_Celik',10),don('mk1',[(-.028,0),(-.028,.013),(.028,.013),(.028,0)],'MP_Bakalit' if k==1 else 'MP_Bakalit',14,'y',(6.41,y,TZ-.135))]);LV['Kol_Motor%d'%k]=(['Kol_Motor%d'%k],(6.45,y,TZ+.01))
    birles('Kol_RotorFren',[boru('rf0',[(6.45,-.24,TZ-.01),(6.36,-.24,TZ-.16)],.009,'VH_Kirmizi',10),don('rf1',[(-.03,0),(-.03,.014),(.03,.014),(.03,0)],'VH_Kirmizi',14,'y',(6.36,-.24,TZ-.165))]);LV['Kol_RotorFren']=(['Kol_RotorFren'],(6.45,-.24,TZ+.01));birles('Gg_Yazilar',E_)
    birles('Ic_Tutamak',[boru('tt',kavis([(6.62,s*.36,3.44),(6.62,s*.36,3.30),(6.36,s*.40,3.28),(6.36,s*.40,3.44)],[0,.04,.04,0],5),.013,'VH_Sari',10) for s in(1,-1)])
    # ---- arka duvarın iki yanı: sigorta ve telsiz dolapları
    L=[]
    for s in(1,-1):
        y0,y1=sorted((s*.80,s*.99));L.append(kutu('dl',(4.80,y0,1.30),(5.16,y1,2.70),PN,.012))
        for i in range(10):
            for j in range(4): L.append(boru('dg',[(4.85+.085*j,s*.80,1.75+.075*i),(4.85+.085*j,s*.787,1.75+.075*i)],.0062,'MP_Kara' if (i+j)%5 else 'VH_Kirmizi',8))
        L+=[don('dd',[(0,0),(0,.026),(-s*.02,.024),(-s*.022,0)],'MP_Bakalit',18,'y',(4.90+.11*j,s*.80,1.52)) for j in range(3)]
    birles('Gg_Dolap',L)
    koltuk('Koltuk_R',6.02,-.50,1);koltuk('Koltuk_L',6.02,.50,1);koltuk('Koltuk_Arka',5.22,0.,-1)
    for s,S in((1,'L'),(-1,'R')):
        kol_cyc('Cubuk_'+S,6.42,s*.50);kol_col('Kolektif_'+S,5.92,s*.50+.30)
        for k,d in((1,.13),(2,-.13)): pedal('Pedal%d_%s'%(k,S),6.98,s*.50+d)
        boru('Ks_PedalMil_'+S,[(6.88,s*.50-.22,DZ+.02),(6.88,s*.50+.22,DZ+.02)],.016,IC,10)
    # ---- arka istasyon: vinç kolu, kanca bırakma (kırmızı kapaklı), iki gösterge
    kutu('Gg_ArkaKutu',(4.72,-.72,DZ),(5.00,-.42,1.52),PN,.015);kol_cyc('Cubuk_A',4.86,0.,-1);L=saat('hal2',(4.80,-.64,1.523),(0,0,1),(-1,0,0),.045,12,[('Ibre_Halat_A',.0028,.80)])+saat('yuk2',(4.80,-.50,1.523),(0,0,1),(-1,0,0),.045,13,[('Ibre_Yuk_A',.0028,.80)]);birles('Gg_ArkaSaat',L)
    birles('Kol_Vinc',[boru('vk0',[(4.92,-.57,1.52),(4.91,-.57,1.66)],.008,'MP_Celik',10),don('vk1',[(1.655,0),(1.655,.014),(1.68,.020),(1.70,.018),(1.708,0)],'VH_Sari',18,'z',(4.91,-.57,0))]);LV['Kol_Vinc']=(['Kol_Vinc'],(4.92,-.57,1.51))
    birles('Salter_Birak',salter('sb',(4.94,-.46,1.522),(0,0,1),(1,0,0),.02,'VH_Kirmizi'));LV['Salter_Birak']=(['Salter_Birak'],(4.94,-.46,1.522));birles('Kapak_Birak',[kutu('kbk',(4.922,-.476,1.524),(4.966,-.444,1.562),'VH_Kirmizi',.004)]);LV['Kapak_Birak']=(['Kapak_Birak'],(4.922,-.46,1.526))
    kutu('Ic_Kask',(5.30,-.86,DZ),(5.62,-.66,DZ+.28),'VH_Doseme',.05,3);don('Ic_Sondurucu',[(DZ+.02,0),(DZ+.02,.052),(DZ+.34,.052),(DZ+.38,.02),(DZ+.42,.02),(DZ+.42,0)],'VH_Kirmizi',22,'z',(5.46,.86,0))
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
omurga();kuyruk();takim();motor(1,'L');motor(-1,'R');disli();rotor();krotor();vinc();kabin_dis();kabin_ic()
print('parça',len(PAR),'üçgen',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in PAR.values()))
REN=dict(VH_Ic=((.105,.120,.062),.55,0),VH_Pano=((.022,.023,.024),.55,0),VH_Zemin=((.095,.105,.060),.6,0),VH_Doseme=((.085,.090,.055),.92,0),VH_Kemer=((.17,.16,.115),.9,0),VH_IbreB=((.85,.83,.76),.5,0),VH_IsikT=((.35,.12,.01),.25,0),VH_Kadran=((.02,.02,.02),.5,0),VH_Yazi=((.6,.6,.55),.5,0),MP_Bakalit=((.013,.013,.013),.3,0),MP_Celik=((.42,.42,.42),.34,1),MP_Kara=((.012,.012,.012),.6,0),VH_Zeytin=((.150,.155,.118),.50,0),VH_Beyaz=((.60,.59,.55),.40,0),VH_Turuncu=((.55,.115,.025),.42,0),VH_Titan=((.42,.41,.39),.34,1),VH_Yanik=((.22,.155,.135),.36,1),VH_Koyu=((.050,.052,.046),.52,.2),VH_Pal=((.030,.031,.032),.55,0),VH_Sari=((.60,.38,.03),.45,0),VH_Kirmizi=((.42,.028,.018),.45,0),VH_Hortum=((.03,.045,.09),.5,0),VH_IsikK=((.7,.02,.01),.2,0),VH_IsikY=((.02,.5,.08),.2,0),MP_Demir=((.17,.165,.155),.45,.8),MP_Krom=((.50,.49,.47),.28,1),MP_Pas=((.20,.18,.155),.5,.7),MP_Lastik=((.022,.022,.021),.85,0),MP_Kaucuk=((.018,.018,.018),.7,0),CK_Halat=((.14,.135,.125),.5,.7),MP_Cam=((.45,.55,.52),.05,0),MP_FarCam=((.8,.8,.76),.05,0))
def kopya(k,M): q=PAR[k].copy();q.matrix_world=M;q.hide_render=False;bpy.context.collection.objects.link(q);return q
if 'cik' in sys.argv:
    from a9_cikis import cikar
    CK=_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/helikopter/';os.makedirs(CK,exist_ok=True);G={};kul=set()
    def ekle(ad,L,pv,ust=''):
        L=[k for k in L if k in PAR and k not in kul]
        if L: G[ad]=(L,pv,ust);kul.update(L)
    for ad in('Pala','Kuyruk_Rotor','Teker_Ana','Teker_Burun','Vinc_Tambur','Kanca_Blok','Halat'): ekle(ad,[ad],(0,0,0))
    ekle('Rotor',['Rotor'],(0,0,HZ));ekle('Tabla_Doner',['Tabla_Doner'],(0,0,5.02));ekle('Tabla_Duran',['Tabla_Duran'],(0,0,4.95))
    for ad,(L,pv) in LV.items(): ekle(ad,L,pv)
    for ad,c,n in GZ: ekle(ad,[ad],c)
    for s_,S in((1,'L'),(-1,'R')): a=kab([s_*1.985],[2.1])[0];ekle('Kapi_'+S,[k for k in PAR if k.startswith(('KpS_','KpF_','KpIc_','Kapi_Ic_')) and k.endswith('_'+S)],tuple(a));ekle('Kapi_Cam_'+S,[k for k in PAR if k.startswith('Kp_Cam') and k.endswith('_'+S)],tuple(a),'Kapi_'+S)
    ekle('Uyari',['Uyari'],(0,0,0));ekle('Isiklar',[k for k in PAR if k.startswith(('Kb_Isik','Kq_Isik'))],(0,0,0));ekle('Far_Cam',[k for k in PAR if k.startswith('Kb_FarCam')],(0,0,0));ekle('Camlar',[k for k in PAR if '_Cam_' in k],(0,0,0))
    ekle('Kabin',[k for k in PAR if k.startswith(('Ic_','Gg_','Ks_','Koltuk','Yan_Ic','Arka_Ic','Tavan_Ic','Doseme'))],(0,0,0));ekle('Takim',[k for k in PAR if k.startswith('Tk_')],(0,0,0));ekle('Motorlar',[k for k in PAR if k.startswith(('Motor_','Disli_','Tirabzan','Kuyruk_Mili'))],(0,0,0));ekle('Govde',list(PAR),(0,0,0))
    TEK=[('Teker_Ana',AW[0],AW[1],AW[2],0),('Teker_Ana',AW[0],-AW[1],AW[2],1),('Teker_Burun',NW[0],0,NW[2],0),('Vinc_Tambur',WX,0,WZ,0)]
    for k in('Pala','Kuyruk_Rotor','Kanca_Blok','Halat'): TEK.append((k,0,0,-9,0))
    ek=dict(ibre={a:[round(v,4) for v in(n[0],-n[1],n[2])] for a,c,n in GZ},gobek=[0,0,HZ*100],kuyruk=[KZ_[0]*100,-42,KZ_[1]*100],teker=[AW[0]*100,AW[1]*100,AW[2]*100,NW[0]*100,NW[2]*100],vinc=[WX*100,0,WZ*100],goz={'R':[593,50,220],'L':[593,-50,220],'A':[512,0,216]})
    cikar(PAR,G,TEK,'VH',CK,'A9_VH.json',ek,('MP_Cam','MP_FarCam'),14);print({k:len(v[0]) for k,v in G.items() if k in('Kabin','Govde','Camlar','Motorlar')})
if 'bak' in sys.argv:
    from mathutils import Matrix as Mx
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.60,.65,.72,1)
    for k in range(6): kopya('Pala',Mx.Translation((0,0,HZ))@Mx.Rotation(k*math.pi/3+.25,4,'Z')@Mx.Rotation(math.radians(1.6),4,'Y'))
    PAR['Rotor'].matrix_world=Mx.Rotation(.25,4,'Z');PAR['Tabla_Doner'].matrix_world=Mx.Rotation(.25,4,'Z');kopya('Kuyruk_Rotor',Mx.Translation((KZ_[0],.42,KZ_[1])))
    for q in(1,-1): kopya('Teker_Ana',Mx.Translation((AW[0],q*AW[1],AW[2]))@Mx.Rotation(0 if q>0 else math.pi,4,'Z'))
    kopya('Teker_Burun',Mx.Translation(NW));kopya('Vinc_Tambur',Mx.Translation((WX,0,WZ)));kopya('Kanca_Blok',Mx.Translation((WX+.17,0,1.75)));kopya('Halat',Mx.Translation((WX+.17,0,WZ))@Mx.Scale(.8,4,(0,0,1)))
    for k in('Pala','Kuyruk_Rotor','Teker_Ana','Teker_Burun','Vinc_Tambur','Kanca_Blok','Halat'): PAR[k].hide_render=True
    for ad,m in MB.items():
        m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];c,ro,me_=REN.get(ad,((.8,0,.8),.5,0));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=ro;q.inputs['Metallic'].default_value=me_
        if ad in('VH_Kadran','VH_Yazi'):
            tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(_d+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/doku/T_%s.png'%ad);m.node_tree.links.new(tx.outputs[0],q.inputs['Base Color'])
        if ad=='MP_Cam': q.inputs['Alpha'].default_value=.28
    bpy.ops.mesh.primitive_plane_add(size=120);bpy.context.object.data.materials.append(mal('Yer'));m=mal('Yer');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.25,.24,.22,1)
    l=bpy.data.lights.new('l','SUN');l.energy=3.2;l.angle=.02;q=bpy.data.objects.new('l',l);q.rotation_euler=(.7,.35,.6);s.collection.objects.link(q)
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1200;s.render.resolution_y=680;c.clip_start=.02
    KAM=dict(uc=((17,15,4.2),(-1.2,0,3.0),42),yan=((-2.4,38,3.4),(-2.4,0,3.4),48),motor=((4.6,5.2,6.2),(.6,.2,4.6),38),alt=((4.4,4.6,1.5),(-.6,0,2.9),30),kuyruk=((-9.0,6.5,4.8),(-12.4,0,4.6),45),burun=((12.4,3.8,2.1),(6.4,0,2.1),42),pilot=((5.93,-.50,2.20),(7.2,-.36,1.92),17),genis=((4.95,0,2.45),(7.2,0,1.95),15),arka=((5.12,0,2.16),(2.2,0,1.45),17))
    for k in([a for a in sys.argv if a in KAM] or list(KAM)):
        for ad in PAR:
            if '_Cam' in ad: PAR[ad].hide_render=k in('pilot','genis','arka')
        p,h,f=KAM[k];co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=f;s.render.filepath='/tmp/vh_%s.png'%k;bpy.ops.render.render(write_still=True)
