# AĞIR ÇEKİCİ (ağır kurtarma görevi, 28 Aralık 2026). Biçim: sahibin resmi AgirKurtarma/sahip/05; ölçü: yan görünüşte teker çapı 1,085 m (11.00-20) kabul edilip 190,8 piksel/m'den okundu; tampon genişliği yasal 2,44 m.
# +X ön, +Y sol, metre, ön dingil x=0, yer z=0. Parça yapıcılar Motor Pool 08'den gelir (a9_mp08.py). Kurum amblemi ve gerçek firma adı yoktur.     python3 Tools/blender/a9_ck.py [bak [ad]] [ad]
import os,sys;_k=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_mp08.py'),encoding='utf-8').read();exec(_k[:_k.index("if __name__=='__main__':")].replace('(-1.25,0,1.35) if kb','(-1.5,0,1.95) if kb'))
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
    # ================= KABİN İÇİ (resim 11 ve 12): zeytin gri düz pano, sol gösterge kutusu, iki vites kolu, iki tek koltuk, tünel
    from mathutils import Matrix as Mx
    IC='CK_Ic';ZT=1.135
    def dose(x,y): x,y=np.asarray(x,float),np.asarray(y,float);tn=.30*yum(.33,.21,np.abs(y))*egri([(-2.12,.62),(-1.75,.72),(-1.35,1.),(-.90,1.05)],x);return np.c_[x,y,ZT+tn+.10*yum(-1.12,-.915,x)*yum(.20,.34,np.abs(y))]
    levha('Doseme',kavis([(-.912,-.845),(-.912,.845),(-2.10,.845),(-2.10,-.845)],.01),dose,IC,e=.034,kiv=0)
    for s_,ad,y0,y1 in((1,'Sol',.36,.80),(-1,'Sag',-.80,-.36)): levha('Paspas_'+ad,kavis([(-.95,y0),(-.95,y1),(-1.72,y1),(-1.72,y0)],.03),lambda x,y:(lambda p:np.c_[p[:,0],p[:,1],p[:,2]+.006+.0022*np.clip(np.sin(p[:,1]*2*math.pi/.018)*3,-1,1)])(dose(x,y)),'MP_Paspas',e=.0045 if 0 else .012,kiv=.004)
    yi=lambda x,z,d:yk(x,z)-np.c_[0*np.asarray(x,float),d+0*np.asarray(x,float),0*np.asarray(x,float)]
    KI=Pg([tuple(p) for p in KD]).buffer(-.045,join_style=1);ga=Pg([(-.905,1.12),(-2.09,1.12),(-2.09,2.55),(-1.06,2.55),(-.905,2.06)]).difference(KI.union(Pg([tuple(p) for p in AC])))
    for k,s_ in enumerate(q for q in getattr(ga,'geoms',[ga]) if q.area>4e-3): levha('Yan_Ic%d_L'%k,[tuple(p) for p in list(s_.exterior.coords)[:-1]],lambda x,z:yi(x,z,.055),IC,delik=[list(r_.coords)[:-1] for r_ in s_.interiors],e=.05,kiv=0,ayna=True)
    q=list(sik([tuple(p) for p in list(KI.exterior.coords)[:-1]],.03));gec('Kapi_Pervaz_L',[tuple(yk([x],[z])[0]-np.array((0,.020,0))) for x,z in q+q[:1]],[tuple(yk([x],[z])[0]-np.array((0,.060,0))) for x,z in q+q[:1]],IC,aci=60);aynala('Kapi_Pervaz_L')
    def ozk(x,z):      # kapının içi: iki basma çerçeve, alt cep (resim 11 panel "door interior")
        x,z=np.asarray(x,float),np.asarray(z,float);p1=np.minimum.reduce([x+1.745,-1.005-x,z-1.50,1.915-z]);p2=np.minimum.reduce([x+1.745,-1.005-x,z-1.175,1.455-z]);d=.075+.012*(yum(-.006,.005,p1)+yum(-.006,.005,p2))-.006*(yum(.03,.04,p1)+yum(.03,.04,p2));return yk(x,z)-np.c_[0*x,d,0*x]
    levha('Kapi_Ic_L',kavis([(-.968,1.14),(-.968,2.035),(-1.78,2.035),(-1.78,1.14)],[.04,.01,.01,.04]),ozk,IC,e=.032,kiv=0,ayna=True);yp=float(ozk([-1.4],[1.70])[0][1])
    levha('Kapi_CerceveIc_L',kavis([(-.985,2.035),(-1.755,2.035),(-1.715,2.485),(-1.11,2.485),(-.985,2.10)],[.01,.01,.05,.05,.01],8),lambda x,z:yi(x,z,.045),IC,delik=[PC],e=.05,kiv=0,ayna=True)
    ayn(lambda ad:birles(ad,[boru('kc0',[(-1.60,yp+.004,1.66),(-1.59,yp-.036,1.665),(-1.52,yp-.052,1.668),(-1.34,yp-.052,1.668),(-1.27,yp-.036,1.665),(-1.26,yp+.004,1.66)],[.018,.021,.023,.023,.021,.018],'MP_Vinil',14)]),'Kolcak')
    ayn(lambda ad:birles(ad,[don('ka0',[(0,.021),(-.014,.019),(-.020,.012),(-.020,0)],'MP_Krom',20,'y',(-1.20,yp,1.845)),boru('ka1',[(-1.20,yp-.018,1.845),(-1.25,yp-.030,1.842),(-1.335,yp-.032,1.832)],[.009,.0095,.007],'MP_Krom',10)]),'Kapi_Ac')
    ayn(lambda ad:birles(ad,[don('kd0',[(0,.020),(-.016,.018),(-.022,.012),(-.022,0)],'MP_Krom',20,'y',(-1.10,yp,1.79)),boru('kd1',[(-1.10,yp-.020,1.79),(-1.125,yp-.030,1.760),(-1.165,yp-.034,1.705)],[.009,.008,.007],'MP_Krom',10),don('kd2',[(-.024,.0095),(-.034,.0135),(-.056,.014),(-.066,.010),(-.067,0)],'MP_Bakalit',16,'y',(-1.168,yp-.002,1.70))]),'Cam_Kolu')
    ayn(lambda ad:civ(ad,[((x,float(ozk([x],[z])[0][1]),z),'-y') for x,z in((-1.75,1.505),(-1.50,1.505),(-1.25,1.505),(-1.0,1.505),(-1.75,1.91),(-1.50,1.91),(-1.25,1.91),(-1.0,1.91),(-1.75,1.18),(-1.38,1.18),(-1.0,1.18))],.0068,'MP_Krom'),'Kapi_Vida')
    levha('Arka_Ic',kavis([(-.83,1.12),(.83,1.12),(.82,1.95),(.745,2.53),(-.745,2.53),(-.82,1.95)],.03),lambda y,z:ark(y,z)+np.c_[.045+.008*yum(0,.01,np.minimum(np.abs(np.asarray(y,float))-.03,1.85-np.asarray(z,float))),0*np.asarray(y),0*np.asarray(y)],IC,delik=[kavis([(-.41,2.13),(.41,2.13),(.41,2.41),(-.41,2.41)],.055)],e=.05,kiv=.03)
    levha('Tavan_Ic',kavis([(-1.04,-.66),(-1.04,.66),(-1.10,.74),(-2.06,.74),(-2.10,.6),(-2.10,-.6),(-2.06,-.74),(-1.10,-.74)],.03),lambda x,y:tav(x,y)-[[0,0,.040]],IC,e=.06,kiv=0)
    levha('Direk_Ic_L',kavis([(.70,2.03),(.86,2.03),(.80,2.53),(.66,2.53)],.01),lambda y,z:oc(y,z)-[[.030,0,0]],IC,e=.05,ayna=True)
    # ---- pano
    def gog(y,z): y,z=np.asarray(y,float),np.asarray(z,float);return np.c_[egri([(1.565,-1.030),(1.580,-1.058),(1.600,-1.064),(1.660,-1.064),(1.668,-1.052),(1.90,-1.030),(1.925,-1.018),(1.940,-.985),(1.944,-.93)],z),y,z]
    gk=kavis([(.155,1.690),(.700,1.690),(.700,1.905),(.155,1.905)],.035);to=kavis([(-.775,1.690),(-.400,1.690),(-.400,1.905),(-.775,1.905)],.03);RD=[kavis([(-.355,1.843),(-.200,1.843),(-.200,1.888),(-.355,1.888)],.005),kavis([(-.370,1.762),(-.185,1.762),(-.185,1.812),(-.370,1.812)],.006),kavis([(-.355,1.705),(-.200,1.705),(-.200,1.737),(-.355,1.737)],.005)]
    levha('Gogus',kavis([(-.850,1.566),(.850,1.566),(.850,1.910),(-.850,1.910)],.004),gog,IC,delik=[to]+RD,e=.034,kiv=.018,cizgi=(1.585,1.595,1.664))
    pr=[tuple(gog([0],[z])[0]) for z in(1.908,1.916,1.923,1.929,1.934,1.938,1.941,1.943,1.944)];pr=[(x,z) for x,_,z in pr]+[(-.932,1.9445)];yy=np.linspace(-.85,.85,18);bit('Gogus_Kivrim',[(x,y,z) for y in yy for x,z in pr],[(i*10+j,i*10+j+1,(i+1)*10+j+1,(i+1)*10+j) for i in range(17) for j in range(9)],IC,aci=70);levha('Gogus_Ust',kavis([(-.93,-.84),(-.93,.84),(-.86,.82),(-.775,.5),(-.752,0),(-.775,-.5),(-.86,-.82)],.01),lambda x,y:np.c_[x,y,1.944+.098*yum(-.935,-.765,x)],IC,e=.07,kiv=0)
    q=[tuple(gog([a],[b_])[0]+np.array((-.005,0,0))) for a,b_ in sik(gk,.02)];levha('Gosterge_Dip',list(gk),lambda y,z:gog(y,z)-[[.005,0,0]],IC,e=.04,kiv=.008);boru('Gosterge_Cerceve',q+q[:1],.0055,IC,8,False)
    SA=[('Hiz',.485,1.800,.066),('Devir',.330,1.800,.066),('Hava',.627,1.851,.034),('Yag',.627,1.757,.034),('Isi',.211,1.851,.034),('Yakit',.211,1.757,.034),('Amper',.095,1.812,.038),('Sanz',.000,1.812,.038),('Dife',-.095,1.812,.038)]
    for i,(ad,y0,z0,r) in enumerate(SA):
        x0=float(gog([y0],[z0])[0][0])-(.006 if y0>.15 else .001);don('Sh_'+ad,[(x0+.004,r+.005),(x0-.008,r+.005),(x0-.012,r+.002),(x0-.008,r-.002),(x0,r-.004)],'MP_Krom',44,'x',(0,y0,z0));o=don('Sk_'+ad,[(x0-.0005,r-.002),(x0-.0007,0)],'CK_Kadran',44,'x',(0,y0,z0));h=(i%4*.25,1-(i//4+1)/3)
        for p_ in o.data.polygons:
            for li in p_.loop_indices: c_=o.data.vertices[o.data.loops[li].vertex_index].co;o.data.uv_layers[0].data[li].uv=(h[0]+.125-(c_.y-y0)/r*.118,h[1]+1/6+(c_.z-z0)/r*.1573)
        kutu('Ibre_'+ad,(x0-.0034,y0-.0012,z0-.12*r),(x0-.0022,y0+.0012,z0+.80*r),'MP_Ibre',0);don('Ig_'+ad,[(x0-.005,0),(x0-.0048,.10*r),(x0-.001,.12*r)],'MP_Kara',14,'x',(0,y0,z0));don('Sc_'+ad,[(x0-.0095,r-.001),(x0-.0105,r*.5),(x0-.0108,0)],'MP_GostergeCam',32,'x',(0,y0,z0))
    birles('Gosterge',[q for q in PAR if q[:3] in('Sh_','Sk_','Ig_')]+['Gosterge_Dip','Gosterge_Cerceve'])
    def dugme(ad,y0,z0,r=.012,b_=.028,mt='MP_Krom',halka=True): x0=float(gog([y0],[z0])[0][0]);L=[don(ad+'a',[(x0+.004,.005),(x0-b_+.010,.005)],'MP_Krom',10,'x',(0,y0,z0)),don(ad+'b',[(x0-b_+.012,r*.8),(x0-b_+.010,r),(x0-b_-.002,r),(x0-b_-.006,r*.8),(x0-b_-.007,0)],mt,20,'x',(0,y0,z0)),don(ad+'c',[(x0+.002,r*1.4),(x0-.004,r*1.25),(x0-.004,.004)],'MP_Krom',20,'x',(0,y0,z0))];return birles(ad,L)
    for ad,y0,mt in(('Far',.745,'MP_Krom'),('Jikle',.655,'MP_Bakalit'),('Gaz',.575,'MP_Bakalit'),('Silecek',.255,'MP_Bakalit'),('Tepe',.085,'MP_Krom'),('Pano',.010,'MP_Krom'),('Isitici',-.065,'MP_Krom')): dugme('Dugme_'+ad,y0,1.630,mt=mt)
    for k,ad in enumerate(('Kemer','Klaket','Sis','Hava','Diferansiyel')):
        y0=.115-.060*k;x0=float(gog([y0],[1.726])[0][0]);birles('Salter_'+ad,[don('sa0',[(x0+.003,.012),(x0-.006,.011),(x0-.010,.0075),(x0-.010,0)],'MP_Krom',16,'x',(0,y0,1.726)),boru('sa1',[(x0-.008,y0,1.726),(x0-.026,y0,1.738)],[.0032,.0052],'MP_Krom',10)]);kutu('Etiket_'+ad,(x0-.0015,y0-.020,1.744),(x0+.002,y0+.020,1.754),'MP_Kara',0)
    for k,y0 in enumerate((.408,.448)): x0=float(gog([y0],[1.887])[0][0])-.006;don('Uyari%d'%k,[(x0,.012),(x0-.006,.0115),(x0-.011,.007),(x0-.0125,0)],'MP_Kirmizi',20,'x',(0,y0,1.887))
    y0,z0=.175,1.630;x0=float(gog([y0],[z0])[0][0]);don('Kontak',[(x0+.004,.017),(x0-.007,.0165),(x0-.010,.013),(x0-.010,0)],'MP_Krom',24,'x',(0,y0,z0));birles('Anahtar',[kutu('an1',(x0-.032,y0-.001,z0-.004),(x0-.007,y0+.001,z0+.004),'MP_Celik',.0006,1),don('an2',[(-.001,0),(-.001,.013),(.001,.013),(.001,0)],'MP_Celik',18,'y',(x0-.041,y0,z0)),kutu('an3',(x0-.052,y0-.0025,z0-.092),(x0-.034,y0+.0025,z0-.020),'MP_Pirinc',.003)])
    L=[]
    for k,c in enumerate(RD):
        c=np.array(c);a_,b_=c.min(0),c.max(0);x0=float(gog([a_[0]],[a_[1]])[0][0]);L.append(kutu('rd%d'%k,(x0-.004,a_[0]+.002,a_[1]+.002),(x0+.05,b_[0]-.002,b_[1]-.002),'MP_Kara',.002))
        if k<2: L.append(kutu('re%d'%k,(x0-.0055,a_[0]+.030,(a_[1]+b_[1])/2),(x0-.003,b_[0]-.030,b_[1]-.007),'MP_RadyoCam',.001));L+=[kutu('rf%d%d'%(k,j),(x0-.012,a_[0]+.030+j*.0195,a_[1]+.006),(x0-.003,a_[0]+.046+j*.0195,a_[1]+.018),'MP_Krom',.002) for j in range(5 if k else 0)]
        else: L+=[kutu('rg%d'%j,(x0-.012,a_[0]+.035+.055*j,a_[1]+.004+.014*j),(x0-.003,a_[0]+.047+.055*j,a_[1]+.014+.014*j),'MP_Krom',.002) for j in range(2)]
        q=[tuple(gog([u],[v_])[0]-(.002,0,0)) for u,v_ in sik([tuple(p) for p in c],.02)];L.append(boru('rh%d'%k,q+q[:1],.0042,'MP_Krom',8,False))
    birles('Radyo',L);dugme('Radyo_Ses',-.171,1.787,.013,.022);dugme('Radyo_Ayar',-.384,1.787,.013,.022)
    levha('Torpido_Kapak',daralt(to,.003),lambda y,z:gog(y,z)+[[-.003,0,0]],IC,e=.03,kiv=.012);birles('Torpido',['Torpido_Kapak',don('tk',[(0,.014),(-.012,.013),(-.015,.009),(-.015,0)],'MP_Krom',20,'x',(float(gog([-.6],[1.875])[0][0])-.002,-.59,1.875)),boru('tk2',[(-1.056,-.59,1.875),(-1.060,-.59,1.845)],.005,'MP_Krom',8)])
    # ---- direksiyon: üç kalın kol, siyah bakalit, pirinç göbek
    don('Kolon',[(-.62,.036),(0,.036),(.004,.044),(.050,.050),(.060,.044),(.060,0)],IC,28,'x');R_=.262;t=np.linspace(0,2*math.pi,97);L=[boru('di0',[(.045,R_*math.cos(q),R_*math.sin(q)) for q in t],[.0150+.0010*(k%4==0) for k in range(97)],'MP_Bakalit',14,False)]
    for k,a in enumerate((math.radians(4),math.radians(176),math.radians(270))): L.append(boru('dk%d'%k,[(.030,.050*math.cos(a),.050*math.sin(a)),(.036,.13*math.cos(a),.13*math.sin(a)),(.044,.255*math.cos(a),.255*math.sin(a))],[.027,.019,.015],'MP_Bakalit',12))
    birles('Direksiyon',L+[don('dg',[(-.004,.062),(.030,.064),(.052,.058),(.056,.050)],'MP_Bakalit',40,'x'),don('dg2',[(.054,.052),(.062,.050),(.068,.040),(.066,.030),(.068,.018),(.0675,0)],'MP_Pirinc',40,'x')]);birles('Sinyal_Kolu',[boru('si',[(-.030,.030,.0),(-.026,.110,.004),(-.024,.215,.008)],[.006,.0055,.010],'MP_Bakalit',10),kutu('sj',(-.060,.022,-.018),(-.010,.090,.018),IC,.006)])
    GOB=V((-1.265,.42,1.800));EG=math.radians(44);dn=Mx.Translation(GOB)@Mx.Rotation(math.pi,4,'Z')@Mx.Rotation(-EG,4,'Y')
    for ad in('Kolon','Direksiyon','Sinyal_Kolu'): PAR[ad].data.transform(dn);PAR[ad].data.update()
    # ---- pedallar, vitesler, el freni
    for ad,y0 in(('Debriyaj',.575),('Fren',.405)):
        xp=-1.115;L=[boru('pa',[(-.945,y0,1.60),(-.985,y0,1.46),(-1.06,y0,1.345),(xp+.012,y0,1.300)],[.0115,.011,.0105,.0105],'MP_Demir',10),kutu('pb',(xp-.012,y0-.050,1.250),(xp+.008,y0+.050,1.338),'MP_Celik',.007,3)]+[kutu('pc%d'%k,(xp-.0185,y0-.0425+k*.0095,1.258),(xp-.011,y0-.0365+k*.0095,1.330),'MP_Kaucuk',.0012,1) for k in range(10)];birles('Pedal_'+ad,L)
    L=[kutu('ga',(-.012,-.030,0),(.004,.030,.255),'MP_Kaucuk',.006,3)]+[kutu('gb%d'%k,(-.0165,-.024+k*.010,.012),(-.010,-.0190+k*.010,.243),'MP_Kaucuk',.001,1) for k in range(5)];birles('Pedal_Gaz',L);PAR['Pedal_Gaz'].data.transform(Mx.Translation((-1.19,.275,ZT+.022+.16*.0))@Mx.Rotation(math.radians(42),4,'Y'))
    for ad,x0,y0,eg,mt in(('Ana',-1.355,.045,.11,'MP_Bakalit'),('Yardimci',-1.375,-.085,.09,'MP_Bakalit')):
        z0=float(dose([x0],[y0])[0][2]);ko=[]
        for k in range(5): r=.070-.0110*k;ko+=[(.008+k*.019,r),(.018+k*.019,r+.004),(.024+k*.019,r-.004)]
        birles('Vites_Koruk_'+ad,[don('vk',ko+[(.110,.015),(.116,.011)],'MP_Kaucuk',30,'z',(x0,y0,z0)),kutu('vh',(x0-.078,y0-.066,z0-.02),(x0+.078,y0+.066,z0+.008),'MP_Celik',.004)]+[don('vv%d'%k,[(z0+.008,.006),(z0+.012,.005),(z0+.012,0)],'MP_Krom',8,'z',(x0+a*.068,y0+c*.056,0)) for k,(a,c) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1)))])
        L_=.40 if ad=='Ana' else .34;c_=(x0-eg,y0+.01,z0+.09+L_);birles('Vites_'+ad,[boru('vt',[(x0,y0,z0+.09),(x0-.004,y0,z0+.22),(x0-eg*.55,y0+.006,z0+.09+L_*.66),(x0-eg*.93,y0+.009,z0+.09+L_*.94)],[.0105,.0100,.0092,.0088],'MP_Demir',12),don('vu',[(-.034,.011),(-.026,.024),(-.009,.031),(.007,.032),(.020,.0265),(.029,.014),(.0305,0)],mt,28,'z',c_)])
    birles('ElFreni',[boru('ef0',[(-1.335,.205,1.22),(-1.350,.205,1.40),(-1.360,.205,1.50)],.009,'MP_Demir',10),boru('ef1',[(-1.360,.205,1.50),(-1.375,.205,1.61)],.0135,'MP_Bakalit',12)]);kutu('ElFreni_Taban',(-1.375,.185,1.14),(-1.295,.228,1.26),'MP_Demir',.008)
    # ---- koltuklar: ayaklı, dikişli tek kişilik iki koltuk
    def koltuk(ad,y0):
        def yas(k_,prof,w):
            n=29;P=[];F=[];m=len(prof);pc=np.mean(prof,0)
            for i in range(n+1):
                t=-1+2*i/n;y=w*math.copysign(1-(1-abs(t))**1.5,t);k=1-max(0,(abs(y)-(w-.06))/.06)**2.4*.36;di=1-.028*math.exp(-((abs(y)-w*.70)/.010)**2)
                for x,z in prof: P.append((pc[0]+(x-pc[0])*k*di,y0+y,pc[1]+(z-pc[1])*k*di))
            for i in range(n): F+=[(i*m+q,i*m+(q+1)%m,(i+1)*m+(q+1)%m,(i+1)*m+q) for q in range(m)]
            return bit(k_,P,F+[tuple(range(m)),tuple(n*m+q for q in range(m))],'CK_Vinil',aci=60)
        a=yas('ya',kavis([(-1.420,1.470),(-1.405,1.585),(-1.46,1.625),(-1.72,1.608),(-1.905,1.565),(-1.910,1.475)],[.03,.045,.05,.2,.03,.03],8),.250);c=yas('yb',kavis([(-1.850,1.570),(-1.785,1.60),(-1.835,1.86),(-1.880,2.045),(-1.935,2.065),(-1.965,2.02),(-1.945,1.58)],[.02,.04,.25,.045,.03,.03,.02],8),.245)
        L=[a,c]+[boru('yc%d'%k,[(x,y0-.235,1.468),(x,y0+.235,1.468)],.013,'MP_Pas',8) for k,x in enumerate((-1.47,-1.86))]+[boru('yd%d%d'%(k,j),[(x,y0+s_*.215,1.468),(x+dx,y0+s_*.215,1.145)],.012,'MP_Pas',8) for k,(x,dx) in enumerate(((-1.47,.03),(-1.86,-.02))) for j,s_ in enumerate((-1,1))]+[kutu('ye%d'%j,(-1.93,y0+s_*.215-.018,1.137),(-1.40,y0+s_*.215+.018,1.152),'MP_Pas',.003) for j,s_ in enumerate((-1,1))]
        u=np.linspace(-.20,.24,14);L.append(boru('yf',[(-1.66+.03*math.sin(q*9),y0+q,1.628+.004*math.sin(q*14)) for q in u],[.011]*14,'MP_Dokuma',6));L.append(kutu('yg',(-1.690,y0-.03,1.628),(-1.632,y0+.035,1.646),'MP_Celik',.004));return birles(ad,L)
    koltuk('Koltuk_L',.42);koltuk('Koltuk_R',-.46)
    for S,s_ in(('L',1),('R',-1)): kutu('Guneslik_'+S,(-1.27,s_*.40-.27,2.495),(-1.085,s_*.40+.27,2.512),IC,.007,3)
    birles('Tavan_Lamba',[kutu('tl0',(-1.60,-.075,2.612),(-1.48,.075,2.638),'MP_Krom',.010,3)]);kutu('Tavan_Lamba_Cam',(-1.585,-.060,2.600),(-1.495,.060,2.620),'MP_FarCam',.007,3)
    birles('Telsiz',[kutu('te0',(-1.24,-.335,2.520),(-1.07,-.095,2.600),'MP_Kara',.006),kutu('te1',(-1.246,-.320,2.530),(-1.238,-.110,2.590),'MP_Celik',.003)]+[don('te%d'%(k+2),[(-1.246,.011),(-1.262,.010),(-1.264,0)],'MP_Bakalit',16,'x',(0,-.300+.045*k,2.548)) for k in range(3)]+[kutu('te6',(-1.248,-.17,2.548),(-1.245,-.12,2.578),'MP_RadyoCam',.001)])
    t=np.linspace(0,1,90);birles('Telsiz_El',[boru('th',[(-1.225-.03*u+.012*math.cos(u*95),-.075+.010*math.sin(u*95)+.05*u,2.52-.42*math.sin(u*math.pi)*.55-.12*u) for u in t],.0030,'MP_Kaucuk',6),kutu('ti',(-1.285,-.062,2.330),(-1.240,.002,2.425),'MP_Bakalit',.010,3)])
    # ================= MOTOR (resim 05, "diesel engine compartment"): sıralı altı dizel; sol yanda yakıt pompası ve filtreler, sağda paslı egzoz manifoldu
    MT='CK_Motor';X0,X1=-.52,.40;ZB=1.02      # blok
    L=[kutu('m0',(X0,-.150,.86),(X1,.150,1.34),MT,.018,3),kutu('m1',(X0-.03,-.175,.70),(X1+.02,.175,.87),'MP_Dokum',.03,3),kutu('m2',(X0+.005,-.145,1.335),(X1-.005,.145,1.475),MT,.012,3)]
    L+=[kutu('m3%d'%k,(X0+.015+.307*k,-.115,1.470),(X0+.297+.307*k,.115,1.560),MT,.030,4) for k in range(3)]+[don('m4%d%d'%(k,j),[(1.555,.013),(1.572,.012),(1.573,.006),(1.590,.006),(1.591,0)],'MP_Pas',6,'z',(X0+.09+.307*k+.13*j,0,0),duz=True) for k in range(3) for j in(0,1)]
    L+=[kutu('m5%d'%k,(X0+.040+.150*k,.148,.90),(X0+.130+.150*k,.160,1.29),MT,.010) for k in range(6)]+[don('m6%d'%k,[(.150,.038),(.164,.036),(.166,.028),(.160,.026),(.160,0)],'MP_Pas',18,'y',(X0+.10+.30*k,0,1.10)) for k in range(3)]
    L+=[don('m7',[(X0-.17,0),(X0-.17,.20),(X0-.13,.235),(X0-.03,.245),(X0,.245)],'MP_Dokum',36,'x',(0,0,.93)),don('m8',[(X1+.02,.060),(X1+.05,.150),(X1+.075,.150),(X1+.080,.135),(X1+.10,.135),(X1+.105,.150),(X1+.125,.150),(X1+.13,.05),(X1+.135,0)],'MP_Pas',36,'x',(0,0,.90))]
    birles('Motor',L)
    # egzoz manifoldu: altı kol, orta çıkış, iki takoz contalı ek
    L=[boru('mm%d'%k,[(X0+.085+.150*k,-.140,1.41),(X0+.085+.150*k,-.205,1.405),(X0+.085+.150*k,-.245,1.375)],[.030,.030,.034],'CK_Pasli',14) for k in range(6)]+[boru('mn',[(X0+.05,-.250,1.370),(-.20,-.252,1.365),(-.06,-.255,1.358),(.08,-.252,1.365),(X1-.09,-.250,1.370)],[.036,.042,.050,.042,.036],'CK_Pasli',18),boru('mo',kavis([(-.06,-.255,1.35),(-.06,-.30,1.15),(-.20,-.34,1.02),(-.36,-.36,1.0)],[0,.08,.08,0],6),.046,'CK_Pasli',18),don('mp',[(1.20,.062),(1.225,.062)],'MP_Pas',20,'z',(-.06,-.287,0))]
    L+=[kutu('mq%d'%k,(X0+.050+.150*k,-.152,1.372),(X0+.120+.150*k,-.140,1.448),'CK_Pasli',.004) for k in range(6)];birles('Manifold',L)
    # emme borusu ve iki silindir filtre başlığı (resimdeki iki krom kutu)
    L=[kutu('e0',(X0+.05,.150,1.375),(X1-.06,.235,1.460),MT,.028,4)]
    for k,x in enumerate((-.27,.02)): L+=[boru('e1%d'%k,[(x,.19,1.45),(x,.20,1.56)],[.042,.036],MT,18),don('e2%d'%k,[(1.555,.045),(1.565,.105),(1.575,.112),(1.700,.112),(1.708,.118),(1.722,.118),(1.732,.108),(1.742,.060),(1.750,.016),(1.768,.014),(1.770,0)],'CK_Celik',36,'z',(x,.20,0))]
    birles('Emme',L)
    L=[kutu('p0',(-.40,.170,1.12),(-.02,.255,1.215),'MP_Dokum',.012),don('p1',[(-.02,.075),(.03,.078),(.06,.070),(.065,0)],'MP_Dokum',28,'x',(0,.212,1.150))]
    for k in range(6): x=-.365+.058*k;xs=X0+.085+.150*k;L+=[don('p2%d'%k,[(1.21,.013),(1.245,.012),(1.248,.007),(1.262,.007)],'MP_Pas',8,'z',(x,.212,0)),boru('p3%d'%k,[(x,.212,1.262),(x,.225,1.310),(x*.5+xs*.5,.262,1.345+.006*k),(xs,.200,1.36),(xs,.148,1.40)],.0042,'MP_Celik',6)]
    birles('Yakit_Pompasi',L);birles('Filtreler',[don('f%d%d'%(k,j),q,mt,32,'z',(.16+.125*k,.235,0)) for k,mt in enumerate(('CK_Celik','CK_Celik')) for j,q in enumerate(([(1.03,0),(1.03,.040),(1.045,.052),(1.235,.052),(1.245,.056)],[(1.245,.058),(1.275,.058),(1.285,.045),(1.300,.014),(1.315,.013),(1.316,0)]))]+[kutu('fk',(.10,.150,1.245),(.35,.240,1.275),'MP_Dokum',.006)])
    birles('Alternator',[don('al0',[(.24,.0),(.24,.072),(.26,.082),(.365,.082),(.385,.068),(.39,.03),(.43,.028),(.43,.058),(.445,.058),(.45,.046),(.455,.058),(.47,.058),(.47,0)],'CK_Celik',32,'x',(0,-.27,1.17)),kutu('al1',(.27,-.22,1.10),(.31,-.13,1.14),'MP_Pas',.005)]);birles('Kompresor',[kutu('ko0',(.13,-.33,.90),(.33,-.18,1.03),'MP_Dokum',.012)]+[kutu('ko%d'%(k+1),(.125,-.335,1.032+.016*k),(.335,-.175,1.040+.016*k),'MP_Dokum',.002) for k in range(5)])
    # kayış, pervane, su
    def teget(C_):
        P=[(cy+r*math.cos(a),cz+r*math.sin(a)) for cy,cz,r in C_ for a in np.linspace(0,2*math.pi,48,endpoint=False)];return list(Pg(P).convex_hull.exterior.coords) if 0 else list(__import__('shapely').MultiPoint(P).convex_hull.exterior.coords)
    q=teget([(0,.90,.152),(0,1.36,.085),(-.27,1.17,.060)]);n=len(q);w=.013;gec('Kayis',[(X1+.115-w,y,z) for y,z in q],[(X1+.115+w,y,z) for y,z in q],'MP_Kaucuk',aci=60)
    don('Su_Pompasi',[(X1-.01,.070),(X1+.06,.062),(X1+.065,.030),(X1+.095,.030),(X1+.10,.084),(X1+.13,.084),(X1+.135,.0)],'MP_Dokum',32,'x',(0,0,1.36));L=[don('pv0',[(.545,.055),(.562,.055),(.563,0)],'MP_Pas',24,'x',(0,0,1.36))]
    for k in range(6):
        a=k*math.pi/3;P=[];F=[]
        for i,r in enumerate(np.linspace(.05,.300,8)):
            w=.045+.055*min(1,(r-.05)/.12);tw=math.radians(38-14*(r/.3))
            for j,u in enumerate((-1,0,1)): xx=.555+u*w*math.sin(tw)+.008*(1-u*u);tt=u*w*math.cos(tw);P.append((xx,r*math.cos(a)-tt*math.sin(a),1.36+r*math.sin(a)+tt*math.cos(a)))
        for i in range(7): F+=[(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j) for j in(0,1)]
        L.append(bit('pv%d'%(k+1),P,F,'CK_Celik',aci=60))
    birles('Pervane',L);birles('Radyator',[kutu('ra0',(.600,-.43,1.00),(.655,.43,1.76),'MP_Kara',.004),kutu('ra1',(.585,-.44,1.755),(.660,.44,1.885),'MP_FiltreKara',.02,3),kutu('ra2',(.585,-.44,.955),(.660,.44,1.02),'MP_FiltreKara',.012)]+[kutu('rp%d'%k,(.5975,-.425,1.030+.0145*k),(.600,.425,1.0335+.0145*k),'MP_RadPirinc',0) for k in range(50)]);L=[]
    boru('Hortum_Ust',kavis([(X1-.02,.03,1.50),(X1+.04,.06,1.62),(X1+.10,.12,1.80),(.600,.14,1.82)],[0,.06,.08,0],6),.030,'MP_Kaucuk',16);boru('Hortum_Alt',kavis([(X1+.03,-.06,1.31),(X1+.06,-.20,1.12),(.50,-.26,1.02),(.60,-.26,1.0)],[0,.08,.06,0],6),.030,'MP_Kaucuk',16)
    for k,(p0,p1) in enumerate((((X1+.10,.12,1.80),(.600,.14,1.82)),)): don('Kelepce%d'%k,[(.560,.0335),(.572,.0335)],'MP_Celik',20,'x',(0,.135,1.815))
    exec(compile(open(_d+'/a9_ck_motor.py' if '_d' in globals() else os.path.dirname(os.path.abspath(__file__))+'/a9_ck_motor.py',encoding='utf-8').read(),'a9_ck_motor','exec'),globals())
    boru('Ic_Boru_Yag',[(-.45,.165,.95),(-.45,.20,1.02),(-.10,.262,1.06),(.18,.29,1.05),(.18,.26,1.06)],.0065,'MP_Pas',8);boru('Ic_Kablo',[(-.88,.30,1.62),(-.62,.30,1.60),(-.40,.22,1.50),(-.10,.12,1.50),(.20,-.10,1.40),(.30,-.26,1.27)],.0085,'MP_Kaucuk',8);boru('Ic_Kablo2',[(-.88,-.10,1.70),(-.55,-.05,1.66),(-.30,-.02,1.62),(.10,.05,1.63),(.30,.08,1.52)],.006,'MP_Kaucuk',8)
    birles('Sanziman',[don('sz0',[(-1.42,0),(-1.42,.15),(-1.36,.185),(-1.10,.19),(-1.06,.205),(-.75,.225),(-.69,.245)],'MP_Dokum',30,'x',(0,0,.90)),don('sz1',[(-2.02,0),(-2.02,.10),(-1.96,.14),(-1.70,.155),(-1.60,.13),(-1.42,.11)],'MP_Dokum',28,'x',(0,0,.86))])
    print('parça',len(PAR),'üçgen',sum(len(p.vertices)-2 for o in PAR.values() for p in o.data.polygons))
    if 'cik' in sys.argv:
        sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from a9_cikis import cikar
        CK=os.path.dirname(os.path.abspath(__file__))+'/../../Kaynak_Varliklar/Florida/AgirKurtarma/cekici/';os.makedirs(CK,exist_ok=True);G={};kul=set()
        def ekle(ad,L,pv,ust='Govde'): L=[k for k in L if k in PAR and k not in kul];assert L,ad;kul.update(L);G[ad]=(L,tuple(map(float,pv)),ust)
        yer=lambda k:tuple(sum((V(q) for q in PAR[k].bound_box),V((0,0,0)))/8)
        for S,s_ in(('L',1),('R',-1)):
            ekle('YanCam_'+S,['Yan_Cam_'+S],yer('Yan_Cam_'+S),'Kapi_'+S);ekle('Kelebek_'+S,['Kelebek_'+S],(-1.205,s_*.86,2.26),'Kapi_'+S);ekle('Cam_Kolu_'+S,['Cam_Kolu_'+S],(-1.10,s_*yp,1.79),'Kapi_'+S);ekle('Kapi_Ac_'+S,['Kapi_Ac_'+S],(-1.20,s_*yp,1.845),'Kapi_'+S)
            ekle('Kapi_'+S,[k for k in PAR if k.endswith('_'+S) and k.startswith(('KapiA','KapiB','KapiC','Kapi_Ic','Kapi_Cerceve','Kapi_Vida','Kapi_Kolu','Cam_Fitil','Kelebek_Dikme','Kolcak','Ayna'))],(-.955,s_*.898,1.50))
            ekle('Kaput_'+S,['Kaput_'+S],(0,0,2.010));ekle('Silecek_'+S,['Silecek_'+S],yer('Silecek_'+S)[:0] or tuple(np.array(oc([s_*.36],[2.030])[0])+np.array((.02,0,0))));ekle('Guneslik_'+S,['Guneslik_'+S],(-1.085,s_*.40,2.512))
            for k in('Far_Cam','Sinyal','Stop'): ekle(k+'_'+S,[k+'_'+S],yer(k+'_'+S))
        for k,z in(('Direksiyon',GOB),('Sinyal_Kolu',GOB),('Pedal_Debriyaj',(-.945,.575,1.60)),('Pedal_Fren',(-.945,.405,1.60)),('Pedal_Gaz',(-1.19,.275,ZT+.022)),('ElFreni',(-1.335,.205,1.22)),('Torpido',(-1.06,-.5875,1.694)),('Anahtar',(-1.055,.175,1.630)),('Pervane',(.555,0,1.36)),('Telsiz_El',yer('Telsiz_El'))): ekle(k,[k],z)
        for ad,x0,y0 in(('Ana',-1.355,.045),('Yardimci',-1.375,-.085)): ekle('Vites_Kolu' if ad=='Ana' else 'Vites_Yardimci',['Vites_'+ad],(x0,y0,float(dose([x0],[y0])[0][2])+.09))
        for ad,y0,z0,r in SA: ekle('Ibre_'+ad,['Ibre_'+ad],(yer('Ibre_'+ad)[0],y0,z0))
        for k in [q for q in PAR if q.startswith(('Dugme_','Salter_','Radyo_'))]: ekle(k,[k],yer(k))
        ekle('Uyari',['Uyari0','Uyari1'],yer('Uyari0'));ekle('Teker_On',['Teker_On'],(0,0,0),'');ekle('Teker_Arka',['Teker_Arka_Dis'],(0,0,0),'')
        ekle('Alt',[k for k in PAR if k.startswith(('Sase','Travers','On_Dingil','On_Yay','Rot','Arka_Yay','Denge','Arka_Dingil','Fren_Kutusu','Saft','Hava_Tupleri','Paspas_Arka','Paspas_Kol','Cekme_Kancasi','On_Kampana','Arka_Kampana','Sanziman','Besinci_Ayak'))],(0,0,0))
        ekle('Motor',[k for k in PAR if k.startswith(('Motor','Manifold','Emme','Yakit_Pompasi','Filtreler','Alternator','Kompresor','Kayis','Su_Pompasi','Radyator','Hortum_Ust','Hortum_Alt','Kelepce','Ic_','Ates_On')) and k!='Radyator_Kapak'],(0,0,0))
        ekle('Yarik',['Yarik'],(0,0,0));ekle('Yag_Cubugu',['Yag_Cubugu'],(.114,.300,1.19))
        ekle('Kabin',[k for k in PAR if k.startswith(('Doseme','Paspas_S','Yan_Ic','Arka_Ic','Tavan_','Direk_Ic','Gogus','Gosterge','Etiket','Kontak','Radyo','Kolon','Vites_Koruk','ElFreni_Taban','Koltuk','Telsiz','Kapi_Pervaz','Sc_'))],(0,0,0))
        ekle('Camlar',[k for k in PAR if [m.name for m in PAR[k].data.materials]==['MP_Cam']],(0,0,0));ekle('Govde',list(PAR),(0,0,0),'')
        print('gövde',G['Govde'][0]);TEK=[('Teker_On',0,IZ,RT,0),('Teker_On',0,-IZ,RT,1)]+[('Teker_Arka_Dis',x,s_*y,RT,(s_>0)==(y<1)) for x in(A1,A2) for s_ in(1,-1) for y in(1.06,.745)]
        cikar(PAR,G,TEK,'CK',CK,'A9_CK.json',dict(dingil=[0,A1*100,A2*100],iz=[IZ*100,106,74.5],yaricap=RT*100,egim=44.,goz=[-168.,-42.,221.],besinci=[X5*100,0,128.5]),('MP_Cam','MP_FarCam','MP_GostergeCam'))
    if 'ad' in sys.argv:
        for k,o in sorted(PAR.items()): b_=[V(c) for c in o.bound_box];print('AD',k,sum(len(p.vertices)-2 for p in o.data.polygons),'%.2f..%.2f %.2f..%.2f %.2f..%.2f'%(min(c.x for c in b_),max(c.x for c in b_),min(c.y for c in b_),max(c.y for c in b_),min(c.z for c in b_),max(c.z for c in b_)))
    if 'bak' in sys.argv:
        REN=dict(MP_Bakir=((.42,.16,.08),.35,.9),CK_Motor=((.12,.135,.10),.5,.1),CK_Pasli=((.18,.075,.04),.8,.3),MP_FiltreKara=((.012,.012,.013),.35,0),MP_RadPirinc=((.30,.21,.07),.45,.9),CK_Ic=((.165,.170,.130),.5,0),CK_Vinil=((.030,.030,.032),.45,0),CK_Kadran=((.02,.02,.02),.6,0),MP_Paspas=((.02,.02,.02),.85,0),MP_Vinil=((.05,.05,.04),.5,0),MP_Bakalit=((.012,.012,.013),.3,0),MP_Pirinc=((.42,.29,.085),.38,.9),MP_Celik=((.35,.35,.34),.4,.9),MP_Demir=((.09,.08,.07),.5,.8),MP_Ibre=((.7,.2,.05),.5,0),MP_RadyoCam=((.10,.08,.04),.2,0),MP_Dokuma=((.10,.10,.09),.9,0),CK_Boya=((.185,.205,.175),.45,0),CK_Krem=((.52,.50,.44),.45,0),CK_Celik=((.115,.10,.085),.65,.3),CK_Izgara=((.10,.105,.09),.5,.2),CK_Levha=((.62,.42,.03),.5,0),CK_Halat=((.10,.09,.08),.6,.6),CK_Jant=((.30,.27,.23),.55,.3),CK_Gres=((.03,.028,.025),.35,.5),CK_Depo=((.13,.13,.11),.55,.2),CK_KirmiziHortum=((.30,.02,.015),.5,0),CK_MaviHortum=((.02,.05,.20),.5,0),MP_Sase=((.050,.046,.042),.72,.3),MP_Dokum=((.085,.055,.042),.75,.4),MP_Egzoz=((.20,.13,.095),.62,.7),MP_Krom=((.55,.54,.52),.28,1),MP_Lastik=((.022,.022,.022),.85,0),MP_Pas=((.10,.06,.04),.7,.4),MP_Kara=((.01,.01,.01),.8,0),MP_Kaucuk=((.015,.015,.015),.7,0),MP_Turuncu=((.55,.12,.01),.15,0),MP_Kirmizi=((.35,.01,.01),.15,0),MP_Ayna=((.85,.85,.85),.12,1),MP_Cam=((.05,.06,.06),.05,0),MP_FarCam=((.8,.8,.75),.1,0),MP_Yer=((.62,.62,.62),.9,0))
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
        KAM=dict(uc=((6.6,4.6,2.1),(-1.0,-.1,1.22),52),yan=((-2.3,15,1.3),(-2.3,0,1.35),70),on=((9.5,0,1.5),(0,0,1.45),78),mo=((1.55,1.35,2.35),(-.08,.05,1.42),42),mo2=((.9,-1.7,2.3),(-.08,-.08,1.35),42),ic=((-1.98,.42,2.20),(-1.0,.16,1.72),17),ic2=((-1.12,-.72,2.36),(-1.62,.45,1.55),18),arka=((-9.5,4.6,2.8),(-3.0,0,1.0),50))
        for k in([a for a in sys.argv if a in KAM] or ['uc','yan']): p,h,f=KAM[k];co.location=p;co.rotation_euler=(V(h)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=f;[setattr(PAR[q],'hide_render',k[:2]=='ic') for q in PAR if q[:3]=='Sc_' or [m.name for m in PAR[q].data.materials]==['MP_Cam']];[setattr(PAR[q],'hide_render',k[:2]=='mo') for q in PAR if q[:6] in('Kaput_','Hava_F')];w.node_tree.nodes['Background'].inputs[1].default_value=2.6 if k[:2]=='ic' else 1.;s.render.filepath='/tmp/ck_%s.png'%k;bpy.ops.render.render(write_still=True)
