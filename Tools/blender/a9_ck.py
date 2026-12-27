# AĞIR ÇEKİCİ (ağır kurtarma görevi, 28 Aralık 2026). Biçim: sahibin resmi AgirKurtarma/sahip/05; ölçü: yan görünüşte teker çapı 1,085 m (11.00-20) kabul edilip 190,8 piksel/m'den okundu; tampon genişliği yasal 2,44 m.
# +X ön, +Y sol, metre, ön dingil x=0, yer z=0. Parça yapıcılar Motor Pool 08'den gelir (a9_mp08.py). Kurum amblemi ve gerçek firma adı yoktur.     python3 Tools/blender/a9_ck.py [bak [ad]] [ad]
import os,sys;_k=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_mp08.py'),encoding='utf-8').read();exec(_k[:_k.index("if __name__=='__main__':")])
from shapely.geometry import Polygon as Pg
px=lambda x,y:((236-x)/190.8,.543+(510-y)/190.8)
RT,RJ=.5425,.262;A1,A2=-3.62,-4.91;SY=.43;BO,KR='CK_Boya','CK_Krem';b=.0025;IZ=1.02      # arka dingiller, şasi kolunun yeri, ön iz yarısı
HZ=1.81      # iki rengin sınırı
def ayn(f,ad,*a,**k): f(ad+'_L',*a,**k);aynala(ad+'_L')
# ------------------------------------------------ yüzeyler
KUST=[(-.60,2.035),(-.30,2.030),(.10,2.012),(.45,1.985),(.62,1.965),(.70,1.945)]
def kap(x,v):      # v 0 orta .. 1 yan sacın altı; üst geniş yayla, omuz yuvarlak, yan dik
    x,v=np.asarray(x,float),np.asarray(v,float);a=np.abs(v);z0=egri(KUST,x);w=egri([(-.62,.66),(-.2,.60),(.3,.545),(.70,.515)],x);S=[0,.18,.32,.40,.46,.52,.60,1.]
    Y=np.stack([0*w,.45*w,.78*w,.93*w,.985*w,1.0*w,1.002*w,1.0*w]);Z=np.stack([z0,z0-.012,z0-.036,z0-.075,z0-.125,z0-.175,0*z0+HZ,0*z0+1.36]);y=np.empty(len(x));z=np.empty(len(x))
    for i in range(len(x)): y[i]=egri(np.c_[S,Y[:,i]],[a[i]])[0];z[i]=egri(np.c_[S,Z[:,i]],[a[i]])[0]
    return np.c_[x,y*np.sign(v),z]
PC_=[(1.0,.885),(1.15,.900),(1.5,.905),(1.80,.898),(1.95,.880),(2.03,.862),(2.25,.835),(2.50,.800),(2.58,.775)]
def yk(x,z): x,z=np.asarray(x,float),np.asarray(z,float);return np.c_[x,egri(PC_,z)*egri([(-2.14,.965),(-2.06,.995),(-1.8,1.),(-1.1,1.),(-.90,.985)],x),z]
def oc(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[-.765-(z-2.04)*.47-.13*(np.abs(y)/.80)**2.4,y,z]
def ark(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[-2.125+.02*(np.abs(y)/.8)**3+np.clip(z-2.1,0,1)*.03,y,z]
def tav(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);z=egri([(-2.13,2.545),(-2.08,2.60),(-1.95,2.645),(-1.6,2.675),(-1.3,2.672),(-1.10,2.645),(-1.0,2.60),(-.955,2.545)],x);return np.c_[x,y,z-.025*(np.abs(y)/.7)**2-.075*np.clip((np.abs(y)-.62)/.19,0,1)**2]
def gec(ad,A,B,mt,**k):      # iki eğri arasını örten saç (aynı sayıda nokta)
    n=len(A);return bit(ad,[tuple(p) for p in A]+[tuple(p) for p in B],[(i,i+1,n+i+1,n+i) for i in range(n-1)],mt,**k)
def lastik11(ad,G=.143):      # 11.00-20: üç boyuna oluk, omuzda yan çentik
    n=180;yn=[(-.105,RJ-.004),(-.118,RJ+.012),(-.140,.330),(-.1455,.385),(-.143,.405),(-.1455,.412),(-.140,.450),(-.128,.500),(-.112,.524)];olu=(-.060,-.020,.020,.060);P=[];F=[]
    for k in range(n):
        a=2*math.pi*k/n;zz=.0042*(1 if k%6<3 else -1);pr=[(h,r-(.012 if .110<abs(h)<.135 and r>.49 and k%4<1 else 0)) for h,r in yn]
        for q in olu: pr+=[(q-.0066+zz,RT-.012*(q/.112)**2),(q-.0042+zz,RT-.018),(q+.0042+zz,RT-.018),(q+.0066+zz,RT-.012*(q/.112)**2)]
        pr+=[(-h,r-(.012 if .110<abs(h)<.135 and r>.49 and k%4<1 else 0)) for h,r in yn[::-1]];m=len(pr);P+=[(r*math.cos(a),h,r*math.sin(a)) for h,r in pr]
    for k in range(n): F+=[(k*m+j,k*m+j+1,((k+1)%n)*m+j+1,((k+1)%n)*m+j) for j in range(m-1)]
    return bit(ad,P,F,'MP_Lastik',aci=40)
def jant20(ad,ters=False):      # 20 inç disk jant: on bijon, on el deliği. ters: arka dış teker, göbek içeri çukur
    s=-1 if ters else 1;o=.060 if not ters else .118;L=[don(ad+'0',[(-.108,RJ-.002),(-.122,RJ+.010),(-.114,RJ-.012),(-.05,RJ-.022),(.05,RJ-.022),(.100,RJ-.014),(.112,RJ-.004),(.124,RJ+.010),(.118,RJ+.014),(.108,RJ-.001)],'CK_Jant',64)]
    pr=[(.050,.240),(.052*1,.232),(o-.034 if not ters else -.020,.214),(o if not ters else -.052,.180),(o+.004 if not ters else -.056,.150),(o+.004 if not ters else -.056,.085)];d=don(ad+'d',pr,'CK_Jant',80);L.append(d)
    y0=pr[-1][0]
    for k in range(10):
        a=2*math.pi*k/10;x,z=.1425*math.cos(a),.1425*math.sin(a);L.append(don(ad+'b%d'%k,[(y0,.0215),(y0+.020,.0205),(y0+.024,.014),(y0+.044,.0125),(y0+.046,0)],'MP_Pas',6,yer=(x,0,z),duz=True));c=a+math.pi/10;x,z=.205*math.cos(c),.205*math.sin(c);ye=egri([(q[1],q[0]) for q in pr[::-1]],[.205])[0];L.append(don(ad+'e%d'%k,[(ye+.004,.0),(ye+.004,.022),(ye-.001,.0235)],'MP_Kara',14,yer=(x,0,z)))
    L.append(don(ad+'g',[(y0,.088),(y0+.035,.084),(y0+.045,.070),(y0+.085,.062),(y0+.092,.052),(y0+.094,0)] if not ters else [(y0,.088),(y0+.05,.086),(y0+.10,.080),(y0+.108,.092),(y0+.120,.092),(y0+.126,.084),(y0+.130,0)],'MP_Pas',32))
    if ters: L+=[don(ad+'s%d'%k,[(y0+.118,.010),(y0+.134,.009),(y0+.135,0)],'MP_Pas',6,yer=(.074*math.cos(math.pi*k/4),0,.074*math.sin(math.pi*k/4)),duz=True) for k in range(8)]
    return birles(ad,L)
def kesit(ad,P2,x0,x1,mt,eks='x',r=0.):      # düz profil: P2 iki boyutlu kesit
    P2=[tuple(p) for p in (kavis(P2,r,3) if r else P2)];n=len(P2);f={'x':lambda t,p:(t,p[0],p[1]),'y':lambda t,p:(p[0],t,p[1]),'z':lambda t,p:(p[0],p[1],t)}[eks];return bit(ad,[f(x0,p) for p in P2]+[f(x1,p) for p in P2],[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mt,aci=30)
def civ(ad,L,r=.011,mt='MP_Pas'):      # perçin/cıvata dizisi: (yer, yön)
    Q=[]
    for i,(p,e) in enumerate(L): s={'x':1,'y':1,'z':1,'-x':-1,'-y':-1,'-z':-1}[e];Q.append(don('%s%d'%(ad,i),[(0,r),(s*r*.55,r*.92),(s*r*.75,r*.5),(s*r*.78,0)],mt,8,e[-1],p,duz=False))
    return birles(ad,Q)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # ================= KAPUT (ortadan menteşeli, iki yana açılır) ve yan saclar
    levha('Kaput_L',kavis([(-.565,.012),(.655,.012),(.655,.597),(-.565,.597)],[.004,.02,.004,.004]),kap,BO,bosluk=b,e=.05,ayna=True,cizgi=(.40,.46));boru('Kaput_Mil',[(-.56,0,2.040),(-.3,0,2.036),(.1,0,2.018),(.45,0,1.991),(.645,0,1.968)],.009,'MP_Krom',10)
    levha('Kaput_Yan_L',kavis([(-.565,.603),(.655,.603),(.655,.997),(-.565,.997)],.006),kap,KR,bosluk=b,e=.06,ayna=True)
    for i,x in enumerate((-.40,.45)): ayn(lambda ad,x:birles(ad,[kutu(ad+'a',(x-.016,.55+.045*(x<0),1.40),(x+.016,.575+.045*(x<0),1.47),'MP_Pas',.004),boru(ad+'b',[(x,.578+.045*(x<0),1.47),(x,.592+.045*(x<0),1.50),(x,.585+.045*(x<0),1.545)],.006,'MP_Pas',8),kutu(ad+'c',(x-.022,.545+.045*(x<0),1.535),(x+.022,.572+.045*(x<0),1.56),'MP_Pas',.004)]),'Kaput_Mandal%d'%i,x)
    # radyatör kabuğu: öne doğru yuvarlanan burun, ızgara boşluğu
    def bur(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[.745-.030*(np.abs(y)/.5)**4-.085*np.clip((z-1.84)/.13,0,1)**2.2,y,z]
    levha('Burun',kavis([(-.512,1.02),(.512,1.02),(.512,1.80),(.470,1.93),(.0,1.952),(-.470,1.93),(-.512,1.80)],[.01,.01,.16,.08,0,.08,.16],8),bur,BO,delik=[kavis([(-.390,1.07),(.390,1.07),(.390,1.795),(-.390,1.795)],.022)],e=.05,kiv=.05)
    def bant(ad,s):      # burnun arkaya dönen yanı
        Y=[(s*.512,1.02),(s*.512,1.80),(s*.500,1.86),(s*.470,1.905)] if 0 else None
    n=26;q=kavis([(.512,1.02),(.512,1.79),(.470,1.93),(0,1.952)],[0,.16,.08,0],10);A=[tuple(bur([y],[z])[0]+np.array((-.004,0,0))) for y,z in q];B=[(.645,y*1.005,z+.012*max(0,(z-1.8)/.15)) for y,z in q];gec('Burun_Yan_L',A,B,BO,aci=50);aynala('Burun_Yan_L')
    kutu('Izgara_Dip',(.660,-.40,1.06),(.668,.40,1.80),'MP_Kara',0);L=[kesit('iz%d'%k,[(.694,1.090+.0455*k),(.742,1.078+.0455*k),(.746,1.082+.0455*k),(.744,1.090+.0455*k),(.697,1.098+.0455*k)],-.388,.388,'CK_Izgara','y') for k in range(16)]+[kutu('izd%d'%k,(.690,y-.006,1.07),(.700,y+.006,1.795),'CK_Izgara',0) for k,y in enumerate((-.2,0,.2))];birles('Izgara',L)
    c=kavis([(-.390,1.07),(.390,1.07),(.390,1.795),(-.390,1.795)],.022);boru('Izgara_Cerceve',[tuple(bur([y],[z])[0]+np.array((.003,0,0))) for y,z in sik(c,.04)+[c[0]]],.009,'CK_Izgara',8,False)
    don('Radyator_Kapak',[(1.955,.030),(1.985,.030),(1.99,.058),(2.012,.062),(2.022,.054),(2.030,.02),(2.031,0)],'MP_Krom',28,'z',(.585,0,0));kesit('Isim_Yuva',[(-.105,1.842),(.105,1.842),(.105,1.888),(-.105,1.888)],.735,.752,'MP_Krom','x',.021);kesit('Isim_Zemin',[(-.095,1.850),(.095,1.850),(.095,1.880),(-.095,1.880)],.752,.7535,'MP_Kara','x',.014)
    # ================= ÇAMURLUK: önü dik ve yuvarlak, üstü yatay, arkası basamağa iner
    q=[px(*p) for p in((97,436),(100,372),(112,350),(150,343),(260,343),(300,352),(330,376),(356,418),(372,452),(390,492))];ust=kemer(q,40);q2=[px(*p) for p in((130,436),(142,405),(170,384),(215,376),(262,380),(300,398),(330,428),(350,462),(364,492))];alt=kemer(q2,40)
    def cam_(t,o):      # t 0..1 boyuna; o 0..1: iç kenardan dış dudağa
        i=t*(len(ust)-1);k=min(int(i),len(ust)-2);f=i-k;x=ust[k][0]*(1-f)+ust[k+1][0]*f;z=ust[k][1]*(1-f)+ust[k+1][1]*f;return x,z
    P=[];F=[];K=[(.505,0),(.70,.004),(.90,0),(1.02,-.010),(1.10,-.034),(1.150,-.075),(1.172,-.130),(1.178,-.19)];n=len(ust);m=len(K)
    for i in range(n):
        x,z=ust[i];t=np.array(ust[min(i+1,n-1)])-np.array(ust[max(i-1,0)]);t/=np.linalg.norm(t);nn=np.array((t[1],-t[0]));nn=nn if nn[1]*1>0 or nn[0]>0 and i<8 else -nn
        if i>n//2 and nn[0]>0: nn=-nn
        for y,d in K: P.append((x+nn[0]*d,y-(.03 if i<4 else 0)*(4-i)/4,z+nn[1]*d))
    for i in range(n-1): F+=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for j in range(m-1)]
    bit('Camurluk_L',P,F,BO,aci=50);aynala('Camurluk_L');L=[P[i*m+m-1] for i in range(n)];boru('Camurluk_Dudak_L',L,.010,BO,8);aynala('Camurluk_Dudak_L')
    # yan yüz: üst eğri ile teker boşluğu arası
    yz=Pg([tuple(p) for p in ust]+[tuple(p) for p in alt[::-1]]).buffer(0);yz=max(getattr(yz,'geoms',[yz]),key=lambda g:g.area);yz=yz.buffer(-.012);yz=max(getattr(yz,'geoms',[yz]),key=lambda g:g.area)
    # ön yüz: farın oturduğu dik sac
    def ony(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[.718-.055*np.clip((y-.95)/.23,0,1)**2.2-.10*np.clip((z-1.30)/.12,0,1)**2.4,y,z]
    levha('Camurluk_On_L',kavis([(.505,.955),(1.165,.955),(1.165,1.33),(1.09,1.405),(.505,1.415)],[.01,.05,.09,.06,.01],8),ony,BO,delik=[[(.90+.108*math.cos(a),1.215+.108*math.sin(a)) for a in np.linspace(0,2*math.pi,40,endpoint=False)]],e=.05,ayna=True,kiv=.03)
    ayn(lambda ad:don(ad,[(.60,0),(.605,.045),(.635,.085),(.690,.104)],'MP_Ayna',40,'x',(0,.90,1.215)),'Far_Ayna');ayn(lambda ad:don(ad,[(.690,.104),(.722,.118),(.736,.116),(.738,.106),(.728,.098)],'MP_Krom',44,'x',(0,.90,1.215)),'Far_Halka');ayn(lambda ad:don(ad,[(.722,.100),(.736,.080),(.744,.050),(.747,0)],'MP_FarCam',40,'x',(0,.90,1.215)),'Far_Cam')
    ayn(lambda ad:birles(ad,[don(ad+'a',[(1.408,.026),(1.440,.020),(1.446,.030)],'MP_Pas',16,'z',(.36,.98,0)),don(ad+'b',[(-.028,.030),(-.026,.050),(.004,.053),(.020,.046),(.030,.026),(.033,0)],'MP_Turuncu',28,'x',(.36,.98,1.487))]),'Sinyal');ayn(lambda ad:don(ad,[(1.148,.024),(1.166,.024),(1.176,.018),(1.181,0)],'MP_Turuncu',20,'y',(.52,0,1.23)),'Yan_Lamba')
    # ================= KABİN: kapı tek çizgi, kasa aynı çizgiden kesilir
    KD=kavis([(-.955,1.125),(-1.795,1.125),(-1.795,1.95),(-1.735,2.505),(-1.095,2.505),(-.955,2.06)],[.03,.03,.02,.05,.06,.05],8);PC=kavis([(-1.030,2.055),(-1.700,2.055),(-1.672,2.465),(-1.125,2.465),(-1.030,2.09)],[.02,.03,.05,.05,.01],8)
    def iki(ad,poly,delik=()):      # aynı yüzey, HZ'de iki renk
        G=Pg([tuple(p) for p in poly])
        for mt,z0,z1,ek in((KR,0,HZ,'A'),(BO,HZ,2.045,'B'),(KR,2.045,9,'C')):
            g=G.intersection(Pg([(-3,z0),(1,z0),(1,z1),(-3,z1)]))
            for i,s_ in enumerate(getattr(g,'geoms',[g])):
                if s_.area<1e-4: continue
                dl=[d for d in delik if Pg([tuple(p) for p in d]).within(s_)];levha('%s%s%s_L'%(ad,ek,i or ''),[tuple(p) for p in list(s_.exterior.coords)[:-1]],yk,mt,delik=dl,e=.045,ayna=True,kiv=.012 if ek!='B' else .0)
    iki('Kapi',daralt(KD,b) if 0 else [tuple(p) for p in daralt(KD,b)],[PC]);es=Pg([(-.905,1.10),(-2.095,1.10),(-2.095,2.545),(-1.06,2.545),(-.905,2.075)]).difference(Pg([tuple(p) for p in daralt(KD,-b)]));AC=kavis([(-1.905,2.13),(-2.03,2.13),(-2.02,2.42),(-1.900,2.42)],.03,5);es=es.difference(Pg([tuple(p) for p in AC]))
    for mt,z0,z1,ek in((KR,0,HZ,'A'),(BO,HZ,2.045,'B'),(KR,2.045,9,'C')):
        g=es.intersection(Pg([(-3,z0),(1,z0),(1,z1),(-3,z1)]))
        for i,s_ in enumerate(getattr(g,'geoms',[g])):
            if s_.area>1.5e-4: levha('Kabin%s%s_L'%(ek,i or ''),[tuple(p) for p in list(s_.exterior.coords)[:-1]],yk,mt,delik=[list(r_.coords)[:-1] for r_ in s_.interiors],e=.045,ayna=True,kiv=.010)
    levha('Kose_Cam_L',list(AC),lambda x,z:yk(x,z)-[[0,.014,0]],'MP_Cam',e=.09,kiv=0,ayna=True);q=[tuple(yk([x],[z])[0]-np.array((0,.006,0))) for x,z in sik(list(AC),.03)];boru('Kose_Fitil_L',q+q[:1],.009,'MP_Kaucuk',8,False);aynala('Kose_Fitil_L')
    levha('Yan_Cam_L',kavis([(-1.215,2.05),(-1.705,2.05),(-1.676,2.47),(-1.215,2.47)],.01),lambda x,z:yk(x,z)-[[0,.028,0]],'MP_Cam',e=.09,kiv=0,ayna=True);levha('Kelebek_L',kavis([(-1.03,2.06),(-1.205,2.06),(-1.205,2.462),(-1.125,2.462)],.008),lambda x,z:yk(x,z)-[[0,.022,0]],'MP_Cam',e=.09,kiv=0,ayna=True)
    q=[tuple(yk([x],[z])[0]-np.array((0,.012,0))) for x,z in sik(PC,.03)];boru('Cam_Fitil_L',q+q[:1],.0085,'MP_Kaucuk',8,False);aynala('Cam_Fitil_L');q=[tuple(yk([-1.21],[z])[0]-np.array((0,.018,0))) for z in np.linspace(2.055,2.465,8)];boru('Kelebek_Dikme_L',q,.009,'MP_Krom',8);aynala('Kelebek_Dikme_L')
    # kapı aralığının arkası, fitil
    q=[tuple(yk([x],[z])[0]-np.array((0,.022,0))) for x,z in sik(list(daralt(KD,-.002)),.03)];boru('Kapi_Fitil_L',q+q[:1],.012,'MP_Kaucuk',8,False);aynala('Kapi_Fitil_L')
    levha('OnCam_Cerceve',kavis([(-.855,2.00),(.855,2.00),(.800,2.545),(-.800,2.545)],.03),oc,KR,delik=[kavis([(s*.028,2.060),(s*.765,2.060),(s*.725,2.495),(s*.028,2.495)],[.02,.09,.10,.02],8) for s in(-1,1)],e=.05)
    for s,S in((1,'L'),(-1,'R')):
        c=kavis([(s*.020,2.052),(s*.773,2.052),(s*.733,2.503),(s*.020,2.503)],[.02,.09,.10,.02],8);levha('OnCam_'+S,c,lambda y,z:oc(y,z)-[[.012,0,0]],'MP_Cam',e=.09,kiv=0);q=[tuple(oc([y],[z])[0]+np.array((.002,0,0))) for y,z in sik(kavis([(s*.028,2.060),(s*.765,2.060),(s*.725,2.495),(s*.028,2.495)],[.02,.09,.10,.02],8),.03)];boru('OnCam_Fitil_'+S,q+q[:1],.011,'MP_Kaucuk',8,False)
    levha('Arka_Panel',kavis([(-.86,1.10),(.86,1.10),(.855,1.95),(.775,2.55),(-.775,2.55),(-.855,1.95)],.03),ark,KR,delik=[kavis([(-.42,2.12),(.42,2.12),(.42,2.42),(-.42,2.42)],.06)],e=.06);levha('ArkaCam',kavis([(-.43,2.11),(.43,2.11),(.43,2.43),(-.43,2.43)],.06),lambda y,z:ark(y,z)+[[.012,0,0]],'MP_Cam',e=.1,kiv=0);q=[tuple(ark([y],[z])[0]-np.array((.002,0,0))) for y,z in sik(kavis([(-.42,2.12),(.42,2.12),(.42,2.42),(-.42,2.42)],.06),.04)];boru('ArkaCam_Fitil',q+q[:1],.011,'MP_Kaucuk',8,False)
    levha('Tavan',kavis([(-.965,-.60),(-.955,0),(-.965,.60),(-1.05,.80),(-2.03,.80),(-2.125,.70),(-2.13,0),(-2.125,-.70),(-2.03,-.80),(-1.05,-.80)],[.05,0,.05,.12,.12,.08,0,.08,.12,.12]),tav,KR,e=.05,kiv=.03)
    # kaputla ön cam arası (kaporta): iki kesit arası geçiş
    m=25;vv=np.linspace(-.60,.60,m);A=[tuple(kap([-.572],[v])[0]) for v in vv];zz=[p[2] for p in A];B=[]
    for v in vv: a=abs(v)/.60;y=np.sign(v)*(.862*math.sin(min(1,a*1.02)*math.pi/2)**.85 if a else 0);z=2.030-.004*a if a<.72 else 2.030-(2.030-HZ)*((a-.72)/.28)**1.3;X=-.905 if a>.80 else float(oc([y],[2.03])[0][0]);B.append((X,y,z))
    P=[];K=6
    for i in range(K+1): t=i/K;s=t*t*(3-2*t);P+=[tuple(np.array(A[j])*(1-s)+np.array(B[j])*s+np.array(((A[j][0]*(1-t)+B[j][0]*t)-(A[j][0]*(1-s)+B[j][0]*s),0,0))) for j in range(m)]
    bit('Kaporta',P,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(K) for j in range(m-1)],BO,aci=60)
    A=[tuple(kap([-.572],[v])[0]) for v in np.linspace(.60,1.,12)];B=[tuple(yk([-.905],[z])[0]) for z in np.linspace(HZ,1.36,12)];P=[];K=6
    for i in range(K+1): t=i/K;s=t*t*(3-2*t);P+=[(A[j][0]*(1-t)+B[j][0]*t,A[j][1]*(1-s)+B[j][1]*s,A[j][2]*(1-t)+B[j][2]*t) for j in range(12)]
    bit('Kaporta_Yan_L',P,[(i*12+j,i*12+j+1,(i+1)*12+j+1,(i+1)*12+j) for i in range(K) for j in range(11)],KR,aci=60);aynala('Kaporta_Yan_L')
    A=[tuple(kap([-.572],[1.])[0])]*2;P=[];K=5;ZZ=(1.36,1.28,1.19,1.10)
    for i in range(K+1): t=i/K;s_=t*t*(3-2*t);P+=[(A[0][0]*(1-t)-.905*t,A[0][1]*(1-s_)+.897*s_,z) for z in ZZ]
    bit('Kaporta_Alt_L',P,[(i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j) for i in range(K) for j in range(3)],KR,aci=60);aynala('Kaporta_Alt_L');levha('Ates_On',[(-.86,.95),(.86,.95),(.86,1.80),(.62,1.99),(-.62,1.99),(-.86,1.80)],lambda y,z:np.c_[0*np.asarray(y,float)-.905,y,z],BO,e=.1)
    kv=kavis([(-.665,1.50),(-.775,1.50),(-.775,1.76),(-.665,1.76)],.03,5);ay=lambda x,z:float(np.interp(-x,[.572,.905],[.655,.885]));ayn(lambda ad:boru(ad,[(x,ay(x,z)+.002,z) for x,z in sik(kv,.03)+[kv[0]]],.005,KR,6,False),'Hava_Kapagi')
    # ================= TAMPON, KORUMA, VİNÇ
    q=[(1.045,.0),(1.045,.72),(1.030,.86),(.935,1.22)];T=[(x,-y) for x,y in q[::-1]]+q[1:];supur('Tampon',[(0,.652),(.012,.652),(.012,.930),(0,.930),(-.085,.930),(-.085,.918),(-.012,.918),(-.012,.664),(-.085,.664),(-.085,.652)],T[::-1],'CK_Celik')
    kutu('Tampon_Dil',(.55,-.44,.905),(1.035,.44,.930),'CK_Celik',.004);kesit('Levha_Genis',[(-.465,.672),(.465,.672),(.465,.912),(-.465,.912)],1.058,1.064,'CK_Levha','x',.012);civ('Levha_Civata',[((1.064,y,z),'x') for y in(-.44,.44) for z in(.695,.888)],.010)
    for s,S in((1,'L'),(-1,'R')):
        kutu('Cekme_Yuva_'+S,(1.050,s*.565-.055,.735),(1.061,s*.565+.055,.845),'MP_Kara',.006);boru('Cekme_Halka_'+S,kavis([(1.0,s*.47-.0,.66),(1.0,s*.47,.52),(1.0,s*.66,.52),(1.0,s*.66,.66)],[0,.03,.03,0],5),.014,'MP_Pas',10)
        boru('Kilavuz_Cubuk_'+S,[(.965,s*1.185,.93),(.955,s*1.205,.98),(.95,s*1.215,1.10),(.95,s*1.215,1.70)],.0095,'MP_Pas',8);don('Kilavuz_Top_'+S,[(-.024,0),(-.020,.013),(0,.024),(.020,.013),(.024,0)],'CK_Boya',16,'z',(.95,s*1.215,1.715))
    boru('Koruma_Boru',kavis([(.985,-.555,.93),(.985,-.555,1.615),(.985,.555,1.615),(.985,.555,.93)],[0,.09,.09,0],8),.0255,'CK_Celik',14);boru('Koruma_Orta',[(.985,-.555,1.385),(.985,.555,1.385)],.0215,'CK_Celik',12)
    for s,S in((1,'L'),(-1,'R')): boru('Koruma_Destek_'+S,[(.985,s*.555,1.385),(1.00,s*.915,.93)],.0215,'CK_Celik',12);boru('Koruma_Dikme_'+S,[(.985,s*.40,.93),(.985,s*.40,1.385)],.0190,'CK_Celik',12)
    L=[don('v0',[(-.21,0),(-.21,.105),(-.198,.108),(-.196,.052),(.146,.052),(.148,.108),(.160,.105),(.160,0)],'CK_Celik',40,'y',(.865,-.02,1.045))]+[don('vh%d'%k,[(q*1.,.0) for q in(0,)]+[(-.190+.0215*k,.058),(-.186+.0215*k,.072),(-.179+.0215*k,.0745),(-.172+.0215*k,.072),(-.168+.0215*k,.058)],'CK_Halat',30,'y',(.865,-.02,1.045)) for k in range(15)]+[don('v2',[(.165,0),(.165,.080),(.29,.080),(.31,.060),(.36,.055),(.365,0)],'CK_Celik',28,'y',(.865,-.02,1.045)),kutu('v3',(.79,-.30,.93),(.94,-.262,1.07),'CK_Celik',.006),kutu('v4',(.79,.335,.93),(.94,.372,1.07),'CK_Celik',.006),don('v5',[(-.36,0),(-.36,.045),(-.285,.045),(-.285,0)],'CK_Celik',20,'y',(.865,-.02,1.045))]
    for k in range(15): pass
    birles('Vinc',L)
    # ================= ŞASİ: iki C kol, traversler
    for s,S in((1,'L'),(-1,'R')):
        kesit('Sase_'+S,[(s*(SY-.085),.790),(s*SY,.790),(s*SY,1.075),(s*(SY-.085),1.075),(s*(SY-.085),1.065),(s*(SY-.010),1.065),(s*(SY-.010),.800),(s*(SY-.085),.800)],-5.60,.98,'MP_Sase');kesit('Sase_Takviye_'+S,[(s*SY,.800),(s*(SY+.010),.800),(s*(SY+.010),1.065),(s*SY,1.065)],-5.45,-2.55,'MP_Sase')
        civ('Sase_Percin_'+S,[((x,s*(SY+.010),z),'y' if s>0 else '-y') for x in np.arange(-5.35,-2.6,.31) for z in(.835,1.03)],.012,'MP_Sase')
    birles('Traversler',[kutu('t%d'%k,(x-.05,-SY+.01,.82),(x+.05,SY-.01,1.045),'MP_Sase',.008) for k,x in enumerate((-5.55,-4.265,-2.95,-2.0,.80))]);kesit('Sase_Arka',[(-5.60,.79),(-5.60,1.075),(-5.72,.985),(-5.72,.86)],-SY-.02,SY+.02,'MP_Sase','y')
    birles('Cekme_Kancasi',[kutu('ck',(-5.80,-.09,.86),(-5.60,.09,.96),'MP_Dokum',.01),boru('ck2',[(-5.76,0,.91),(-5.84,0,.94),(-5.90,0,.99),(-5.88,0,1.05),(-5.82,0,1.06)],[.032,.032,.028,.024,.018],'MP_Dokum',12)])
    # beşinci teker: ayaklar, at nalı tabla, kilit boğazı
    X5=-4.20;q=[(X5+.46*math.cos(a),.44*math.sin(a)) for a in np.linspace(math.radians(152),math.radians(-152),44)];T=q+[(X5-.62,-.150),(X5-.30,-.060),(X5-.05,-.034),(X5-.05,.034),(X5-.30,.060),(X5-.62,.150)]
    kesit('Besinci_Tabla',T,1.245,1.285,'CK_Gres','z');birles('Besinci_Ayak',[kesit('b5%s'%s,[(X5-.16,1.085),(X5+.16,1.085),(X5+.07,1.215),(X5+.05,1.248),(X5-.05,1.248),(X5-.07,1.215)],s*.33-.022,s*.33+.022,'MP_Sase','y') for s in(-1,1)]+[kutu('b5a',(X5-.36,-.50,1.075),(X5+.36,.50,1.090),'MP_Sase',.004),don('b5m',[(-.40,0),(-.40,.028),(.40,.028),(.40,0)],'MP_Pas',20,'y',(X5,0,1.222))]);boru('Besinci_Kol',[(X5+.12,.40,1.235),(X5+.10,.56,1.235),(X5+.06,.62,1.235)],.012,'MP_Pas',10)
    # ================= DİNGİLLER, YAYLAR
    def yay(ad,x,y,L_,n,z0,cuk,dik=1,mt='MP_Sase'):
        Q=[]
        for k in range(n):
            l=L_*(1-.72*k/n);u=np.linspace(-l,l,13);w=.038;P=[];F=[]
            for i,q in enumerate(u): zc=z0+cuk*(q/L_)**2-.0135*k*dik;P+=[(x+q,y-w,zc-.0055),(x+q,y+w,zc-.0055),(x+q,y+w,zc+.0055),(x+q,y-w,zc+.0055)]
            for i in range(12): F+=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for j in range(4)]
            F+=[(0,1,2,3),(48,49,50,51)];Q.append(bit('%s%d'%(ad,k),P,F,mt,duz=True))
        for q in(-.055,.055): Q.append(kutu(ad+'u%d'%(q>0),(x+q-.009,y-.052,z0-.0135*n-.05),(x+q+.009,y+.052,z0+.03),'MP_Pas',.004))
        return birles(ad,Q)
    boru('On_Dingil',kavis([(0,-.90,.555),(0,-.62,.50),(0,-.40,.415),(0,.40,.415),(0,.62,.50),(0,.90,.555)],[0,.1,.1,.1,.1,0],5),.052,'MP_Sase',12)
    for s,S in((1,'L'),(-1,'R')):
        yay('On_Yay_'+S,0.,s*.40,.62,9,.66,.10);don('On_Kampana_'+S,[(s*.80,0),(s*.80,.205),(s*.815,.213),(s*.93,.213),(s*.94,.190),(s*.955,.10),(s*.985,0)],'MP_Dokum',48,'y',(0,0,RT));kutu('Rot_Kol_'+S,(-.19,s*.70-.02,.44),(-.02,s*.70+.02,.49),'MP_Dokum',.01)
        yay('Arka_Yay_'+S,(A1+A2)/2,s*.505,.63,12,.80,-.12,1);don('Denge_Mili_'+S,[(s*.43,0),(s*.43,.085),(s*.56,.085),(s*.575,.060),(s*.58,0)],'MP_Dokum',28,'y',((A1+A2)/2,0,.66))
        for i,x in enumerate((A1,A2)): don('Arka_Kampana%d_%s'%(i,S),[(s*.60,0),(s*.60,.215),(s*.615,.222),(s*.78,.222),(s*.79,.190),(s*.80,0)],'MP_Dokum',48,'y',(x,0,RT))
    boru('Rot',[(-.16,-.70,.465),(-.16,.70,.465)],.020,'MP_Pas',12)
    for i,x in enumerate((A1,A2)):
        birles('Arka_Dingil%d'%i,[boru('ad%d'%i,[(x,-.66,RT),(x,-.36,RT),(x,-.24,RT),(x,.24,RT),(x,.36,RT),(x,.66,RT)],[.066,.075,.12,.12,.075,.066],'MP_Dokum',18),don('ae%d'%i,[(-.22,0),(-.205,.10),(-.15,.175),(-.06,.205),(.06,.205),(.14,.17),(.19,.11),(.24,.085),(.30,.080),(.305,.0)],'MP_Dokum',32,'x',(x+.02,0,RT+.01)),don('af%d'%i,[(-.255,0),(-.245,.09),(-.21,.165),(-.20,.165)],'MP_Dokum',28,'x',(x,0,RT))])
        for s,S in((1,'L'),(-1,'R')): birles('Fren_Kutusu%d_%s'%(i,S),[don('fk',[(-.075,0),(-.070,.060),(-.045,.078),(-.012,.082),(0,.092),(.012,.082),(.045,.078),(.070,.055),(.075,0)],'CK_Boya',28,'x',(x+.27,s*.33,RT+.12)),boru('fl',[(x+.20,s*.33,RT+.12),(x+.08,s*.33,RT+.12)],.010,'MP_Pas',8)])
    boru('Saft_1',[(-2.05,0,.80),(-2.85,0,.735),(A1+.33,0,RT+.03)],.050,'MP_Sase',18);boru('Saft_2',[(A1-.26,0,RT+.05),(A2+.33,0,RT+.03)],.045,'MP_Sase',18)
    # ================= TEKERLER: ön tek, arka çift
    lastik11('L1');jant20('J1');birles('Teker_On',['L1','J1']);lastik11('L2');jant20('J2',True);birles('Teker_Arka_Dis',['L2','J2'])
    # ================= DEPO, AKÜ, HAVA TÜPLERİ, BASAMAK
    for s,S in((1,'L'),(-1,'R')):
        x0,x1=(-2.10,-.945);q=kavis([(.56,.415),(1.115,.415),(1.115,1.015),(.56,1.015)],[.10,.10,.10,.10],7);bs=kavis([(-1.73,.60),(-1.28,.60),(-1.28,.93),(-1.73,.93)],.02,4)
        kesit('Depo_'+S,[(s*y,z) for y,z in q],x0,x1,'CK_Depo');birles('Depo_Basamak_'+S,[kutu('db0',(-1.74,s*1.02,.60) if s>0 else (-1.74,-1.125,.60),(-1.27,1.125,.615) if s>0 else (-1.27,-1.02,.615),'CK_Celik',.002),kutu('db1',(-1.74,min(s*1.108,s*1.122),.60),(-1.725,max(s*1.108,s*1.122),.93),'CK_Depo',.002),kutu('db2',(-1.285,min(s*1.108,s*1.122),.60),(-1.27,max(s*1.108,s*1.122),.93),'CK_Depo',.002),kutu('db3',(-1.725,min(s*1.112,s*1.1165),.615),(-1.285,max(s*1.112,s*1.1165),.93),'MP_Kara',0),kutu('db4',(-1.74,min(s*1.108,s*1.122),.918),(-1.27,max(s*1.108,s*1.122),.932),'CK_Depo',.002)])
        for k,x in enumerate((-1.95,-1.09)): q2=[(x,s*y,z) for y,z in kavis([(.553,.408),(1.122,.408),(1.122,1.022),(.553,1.022)],.104,7)];P=[];F=[];n=len(q2);[P.extend([(x-.022,p[1],p[2]),(x+.022,p[1],p[2])]) for p in q2];F=[(2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)) for i in range(n)];bit('Depo_Kemer%d_%s'%(k,S),P,F,'MP_Pas',aci=50)
        don('Depo_Kapak_'+S,[(1.005,.040),(1.035,.040),(1.036,.052),(1.058,.052),(1.064,.044),(1.066,0)],'MP_Pas',24,'z',(-1.86,s*.84,0));kutu('Kabin_Basamak_'+S,(-1.80,min(s*.90,s*1.13),1.030),(-.95,max(s*.90,s*1.13),1.045),'CK_Celik',.004)
    kutu('Aku_Kutusu',(-2.80,.46,.79),(-2.19,1.10,1.100),'CK_Celik',.012);birles('Aku_Kapak',[kutu('ak0',(-2.815,.45,1.095),(-2.175,1.115,1.118),'CK_Celik',.008),kutu('ak1',(-2.52,1.108,.98),(-2.47,1.122,1.105),'MP_Pas',.003)])
    birles('Hava_Tupleri',[don('ht%d'%k,[(-2.78,0),(-2.775,.07),(-2.74,.112),(-2.70,.120),(-2.28,.120),(-2.24,.112),(-2.205,.07),(-2.20,0)],'MP_Sase',30,'x',(0,.60+.27*k,.645)) for k in(0,1)]+[kutu('hk%d'%k,(x-.018,.46,.76),(x+.018,.99,.795),'MP_Sase',.003) for k,x in enumerate((-2.66,-2.32))])
    for s,S in((1,'L'),(-1,'R')): kesit('Paspas_Arka_'+S,[(-5.585,.30),(-5.575,.30),(-5.575,.86),(-5.585,.86)],s*.62,s*1.20,'MP_Kaucuk','y');kutu('Paspas_Kol_'+S,(-5.60,min(s*.42,s*1.21),.85),(-5.56,max(s*.42,s*1.21),.885),'MP_Sase',.004)
    birles('Stop_L',[don('st0',[(-5.62,.0),(-5.62,.055),(-5.66,.055),(-5.668,.045)],'MP_Pas',28,'x',(0,.33,.93)),don('st1',[(-5.664,.050),(-5.672,.040),(-5.676,0)],'MP_Kirmizi',28,'x',(0,.33,.93))]);aynala('Stop_L')
    # ================= EGZOZ (sağda, kabinin arkasında), HAVA FİLTRESİ, KORNA, TAVAN LAMBALARI, AYNALAR, SİLECEK
    ex,ey=-2.245,-.80;birles('Egzoz',[boru('eg0',kavis([(-.35,-.36,1.0),(-.95,-.40,.93),(-2.10,-.60,.93),(ex,ey,1.02),(ex,ey,1.36)],[0,.1,.15,.12,0],6),.052,'MP_Egzoz',16),don('eg1',[(1.33,.054),(1.345,.082),(2.18,.082),(2.195,.054)],'MP_Egzoz',30,'z',(ex,ey,0)),boru('eg2',[(ex,ey,2.18),(ex,ey,2.62),(ex,ey,2.74),(ex-.018,ey,2.83),(ex-.055,ey,2.90),(ex-.105,ey,2.945)],.054,'MP_Egzoz',18,False)]+[don('ek%d'%k,[(z-.016,.084),(z+.016,.084)],'MP_Pas',30,'z',(ex,ey,0)) for k,z in enumerate((1.44,2.07))]);boru('Egzoz_Kol',[(ex,ey+.08,2.07),(-2.13,-.66,2.07)],.012,'MP_Pas',8)
    birles('Hava_Filtresi',[don('hf0',[(1.40,0),(1.40,.135),(1.415,.150),(1.80,.150),(1.815,.140),(1.86,.140),(1.875,.165),(1.93,.165),(1.945,.150),(1.955,0)],'CK_Boya',36,'z',(-.62,-.90,0)),boru('hf1',kavis([(-.62,-.80,1.62),(-.62,-.62,1.62),(-.45,-.45,1.60)],[0,.08,0],5),.060,'MP_Kaucuk',16)]+[don('hfk%d'%k,[(z-.012,.152),(z+.012,.152)],'MP_Pas',36,'z',(-.62,-.90,0)) for k,z in enumerate((1.50,1.72))])
    for i,y in enumerate((-.66,-.20,0,.20,.66)): z0=float(tav([-1.085],[y])[0][2]);birles('Tavan_Isik%d'%i,[kutu('ti',(-1.15,y-.022,z0-.004),(-1.05,y+.022,z0+.012),'MP_Pas',.004),don('tj',[(-.045,0),(-.040,.016),(-.01,.026),(.020,.029),(.034,.027),(.040,.016),(.042,0)],'MP_Turuncu',20,'x',(-1.09,y,z0+.030))])
    z0=float(tav([-1.4],[.42])[0][2]);birles('Korna',[boru('ko0',[(-1.62,.42,z0+.075),(-1.30,.42,z0+.075),(-1.18,.42,z0+.075),(-1.10,.42,z0+.075),(-1.06,.42,z0+.075)],[.010,.014,.026,.048,.075],'MP_Krom',24,False),don('ko1',[(-.035,0),(-.035,.042),(0,.046),(.02,.03),(.022,0)],'MP_Krom',24,'x',(-1.63,.42,z0+.075)),kutu('ko2',(-1.34,.41,z0-.004),(-1.30,.43,z0+.07),'MP_Krom',.003),kutu('ko3',(-1.60,.41,z0-.004),(-1.56,.43,z0+.07),'MP_Krom',.003)])
    boru('Anten',[(-1.66,-.45,2.63),(-1.67,-.45,3.02)],.0035,'MP_Krom',6);don('Anten_Dip',[(2.62,.018),(2.66,.014),(2.67,0)],'MP_Kaucuk',14,'z',(-1.66,-.45,0))
    for s,S in((1,'L'),(-1,'R')):
        ym=s*1.165;birles('Ayna_'+S,[kutu('ay0',(-1.055,ym-.078,2.075),(-1.022,ym+.078,2.475),'MP_Krom',.012),kutu('ay1',(-1.060,ym-.068,2.088),(-1.054,ym+.068,2.462),'MP_Ayna',.002)]);birles('Ayna_Kol_'+S,[boru('ak0',kavis([(-1.03,s*.80,2.515),(-1.03,s*1.262,2.515),(-1.03,s*1.262,2.02),(-1.00,s*.875,1.965)],[0,.03,.03,0],5),.0095,'MP_Krom',8),boru('ak1',[(-1.03,s*.80,2.49),(-1.015,s*1.13,2.03)],.007,'MP_Krom',8)])
        boru('Tutamak_'+S,kavis([(-1.845,s*.905,1.50),(-1.845,s*.955,1.50),(-1.845,s*.955,1.98),(-1.845,s*.875,1.98)],[0,.02,.02,0],4),.011,'MP_Krom',10)
        birles('Kapi_Kolu_'+S,[don('kk0',[(s*.895,.026),(s*.912,.024),(s*.914,0)],'MP_Krom',18,'y',(-1.71,0,1.90)),kutu('kk1',(-1.74,min(s*.914,s*.932),1.888),(-1.60,max(s*.914,s*.932),1.912),'MP_Krom',.008,3)]);birles('Mentese_'+S,[don('me%d'%k,[(z-.045,0),(z-.045,.015),(z+.045,.015),(z+.045,0)],BO if z>HZ else KR,14,'z',(-.948,s*.905,0)) for k,z in enumerate((1.26,1.72))])
        y0=s*.36;p0=np.array(oc([y0],[2.030])[0])+np.array((.02,0,0));p1=np.array(oc([y0-s*.02+s*.33],[2.085])[0])+np.array((.018,0,0));birles('Silecek_'+S,[don('si0',[(0,.016),(.014,.014),(.016,0)],'MP_Pas',16,'x',tuple(p0)),boru('si1',[p0+(.012,0,0),(p0*.5+p1*.5)+(.022,0,0),p1],.0045,'MP_Pas',6),boru('si2',[np.array(oc([y0+s*(.31-.0)*u],[2.075+.012*u])[0])+np.array((.006,0,0)) for u in np.linspace(-.1,1.05,8)],.006,'MP_Kaucuk',6)])
    # hava ve elektrik hortumları: kabinin arkasından tablaya
    boru('Hortum_Direk',[(-2.42,0,1.08),(-2.42,0,2.10)],.018,'MP_Pas',10)
    for k,(y,mt) in enumerate(((-.12,'MP_Kaucuk'),(0,'CK_KirmiziHortum'),(.12,'CK_MaviHortum'))):
        p=[(-2.42,y*.4,2.02-.05*k),(-2.55,y,2.04-.05*k),(-2.75,y,1.80),(-2.95,y,1.52),(-3.15,y,1.40),(-3.35,y,1.38),(-3.45,y,1.40)];t=np.linspace(0,6,70);q=np.c_[[egri(np.c_[np.arange(7),[a[i] for a in p]],t) for i in range(3)]].T
        if k==1: q=q+np.c_[0*t,.032*np.cos(t*22),.032*np.sin(t*22)]*np.clip(np.minimum(t-1,5-t),0,1)[:,None]
        boru('Hortum%d'%k,[tuple(a) for a in q],.0105,mt,8)
    print('parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons))
    if 'ad' in sys.argv:
        for k,o in sorted(PAR.items()): b_=[V(c) for c in o.bound_box];print('AD',k,sum(len(p.vertices)-2 for p in o.data.polygons),'%.2f..%.2f %.2f..%.2f %.2f..%.2f'%(min(c.x for c in b_),max(c.x for c in b_),min(c.y for c in b_),max(c.y for c in b_),min(c.z for c in b_),max(c.z for c in b_)))
    if 'bak' in sys.argv:
        REN=dict(CK_Boya=((.185,.205,.175),.45,0),CK_Krem=((.52,.50,.44),.45,0),CK_Celik=((.115,.10,.085),.65,.3),CK_Izgara=((.10,.105,.09),.5,.2),CK_Levha=((.62,.42,.03),.5,0),CK_Halat=((.10,.09,.08),.6,.6),CK_Jant=((.30,.27,.23),.55,.3),CK_Gres=((.03,.028,.025),.35,.5),CK_Depo=((.13,.13,.11),.55,.2),CK_KirmiziHortum=((.30,.02,.015),.5,0),CK_MaviHortum=((.02,.05,.20),.5,0),MP_Sase=((.050,.046,.042),.72,.3),MP_Dokum=((.085,.055,.042),.75,.4),MP_Egzoz=((.20,.13,.095),.62,.7),MP_Krom=((.55,.54,.52),.28,1),MP_Lastik=((.022,.022,.022),.85,0),MP_Pas=((.10,.06,.04),.7,.4),MP_Kara=((.01,.01,.01),.8,0),MP_Kaucuk=((.015,.015,.015),.7,0),MP_Turuncu=((.55,.12,.01),.15,0),MP_Kirmizi=((.35,.01,.01),.15,0),MP_Ayna=((.85,.85,.85),.12,1),MP_Cam=((.05,.06,.06),.05,0),MP_FarCam=((.8,.8,.75),.1,0),MP_Yer=((.62,.62,.62),.9,0))
        s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.64,.66,1)
        for T_,(xs,s_) in dict(Teker_On=(((0,1),),0),Teker_Arka_Dis=(((A1,1),(A2,1)),1)).items():
            for x,_ in xs:
                for y in(1,-1):
                    for ic in((0,) if T_=='Teker_On' else (0,1)): q=PAR[T_].copy();q.location=(x,y*(IZ if T_=='Teker_On' else (1.06 if ic==0 else .745)),RT);q.rotation_euler=(0,.3*x,0 if (y>0)!=(ic==1) else math.pi);s.collection.objects.link(q)
            PAR[T_].hide_render=True
        bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(mal('MP_Yer'))
        for ad,m in MB.items(): m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];c,r_,me_=REN.get(ad,((.8,0,.8),.5,0));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=r_;q.inputs['Metallic'].default_value=me_
        for p,e,en in(((5,7,7),1500,5),((6,-6,6),900,6),((-8,5,6),900,6)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=en;q=bpy.data.objects.new('l',l);q.location=p;q.rotation_euler=(V((-2,0,1))-V(p)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(q)
        c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=560;c.clip_start=.02
        KAM=dict(uc=((6.6,4.6,2.1),(-1.0,-.1,1.22),52),yan=((-2.3,15,1.3),(-2.3,0,1.35),70),on=((9.5,0,1.5),(0,0,1.45),78),arka=((-9.5,4.6,2.8),(-3.0,0,1.0),50))
        for k in([a for a in sys.argv if a in KAM] or ['uc','yan']): p,h,f=KAM[k];co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=f;s.render.filepath='/tmp/ck_%s.png'%k;bpy.ops.render.render(write_still=True)
