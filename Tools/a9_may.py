# MAY: sahibin tankeri (Documentation/MAY.md; resim A9_VEH_039, 720 x 250 x 301 cm) -> Paket/Dis/SM_DV_May*.fbx + T_DV_May.png.   python3 Tools/a9_may.py [bak]
# +X ön, +Y sol, metre, ön dingil x=0, yer z=0. Bütün ölçüler dört görünüşten okundu: 130,1 piksel = 1 m. Boya, pas ve aşınma resmin kendisidir (dört kat büyütülmüş, izdüşürülmüş); arkada kalan yüzeyler aynı boyadan sentezlenir.
import bpy,bmesh,math,sys,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Dis/';B='/home/claude/buyut/';rg=np.random.default_rng(1966)
s_=open(R+'Tools/a9_dv_kamyonet.py',encoding='utf-8').read();exec(s_[s_.index('g=lambda h,w,s'):s_.index('# ----')])
PX=130.1;N=4096;EL=R+'Content/Slate/Fonts/BarlowCondensed-Medium.ttf';A=np.zeros((N,N,4),'uint8');A[:]=(150,156,156,150);Y={}
def koy(ad,t,x,y,a): h,w=t.shape[:2];assert x+w<=N and y+h<=N,(ad,x+w,y+h);A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=np.clip(a,0,255);Y[ad]=(x,y,w,h)
yan=cv2.imread(B+'yan.png');on=cv2.imread(B+'on.png');ark=cv2.imread(B+'arka.png')            # 3840x1680 (450,400), 1440x1560 (60,430), 1380x1680 (1440,400)
def kap(t,P,r=7):                                                             # resimde öndeki parçayı (ayna, merdiven, gölge) sil: çevresinden doldur
    m=np.zeros(t.shape[:2],'uint8')
    for p in P: cv2.fillPoly(m,[np.int32(p)],255)
    k=.25;q=cv2.inpaint(cv2.resize(t,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST),r,cv2.INPAINT_TELEA);q=cv2.resize(q,t.shape[1::-1],interpolation=cv2.INTER_CUBIC).astype('f');h,w=m.shape;q+=(g(h,w,1.3)*3+g(h,w,6)*2)[...,None]
    f=cv2.GaussianBlur(m.astype('f')/255,(0,0),4)[...,None];return np.clip(t*(1-f)+q*f,0,255).astype('uint8')
S=lambda x,z:((x-450)*4,(z-400)*4);O=lambda x,z:((x-60)*4,(z-430)*4);AR=lambda x,z:((x-1440)*4,(z-400)*4)      # özgün piksel -> büyütülmüş
yan=kap(yan,[[S(652,540),S(700,540),S(700,560),S(672,560),S(652,602),S(638,602),S(638,572)],[S(668,476),S(690,476),S(690,552),S(668,552)]])
ark=kap(ark,[[AR(1558,440),AR(1642,440),AR(1642,650),AR(1558,650)]],9)
def parlak(t,taban,ek=0): l=cv2.cvtColor(np.clip(t,0,255).astype('uint8'),cv2.COLOR_BGR2HSV).astype('f');pas=np.clip((l[...,1]-60)/70,0,1)*(l[...,0]<24);return taban+ek*(1-l[...,2]/255)+90*pas
on=kap(on,[[O(124,578),O(142,578),O(142,599),O(124,599)],[O(336,578),O(356,578),O(356,600),O(336,600)]]);a=parlak(yan,96,30);tx0,tx1=int((795-450)*4),int((1370-450)*4);a[int(56*4):int(196*4),tx0:tx1]-=36;koy('yan',yan,0,0,a);koy('on',on,0,1684,parlak(on,92,40));koy('ark',ark,1444,1684,parlak(ark,80,40))
# ---- arkada kalan boyanın sentezi: kapının düz boyası, sonra yumuşak kir
def sen(kay,h,w,kir=.10):
    q=kay.reshape(-1,3).astype('f');o=np.median(q,0);t=o[None,None]*(1+.030*g(h,w,70)+.018*g(h,w,11)+.012*g(h,w,1.3))[...,None];k=np.clip(g(h,w,34)*.5+g(h,w,4)*.35-.75,0,1)[...,None]*kir*4;t=t*(1-k*.5)+np.float32((74,96,112))*k*.5;p=(g(h,w,1.2)+.7*g(h,w,6))>3.25;t[p]=np.float32((52,72,108));return t,np.where(p,215,104+8*g(h,w,20))
bk=yan[(600-400)*4:(650-400)*4,(690-450)*4:(735-450)*4];t,a=sen(bk,900,1240);koy('boya',t,2828,1684,a)
al=yan[(520-400)*4:(560-400)*4,(1000-450)*4:(1140-450)*4]
def alu(h,w): t,a=sen(al,h,w,.16);s=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=.8,sigmaY=26);t*=(1+.035*s/s.std())[...,None];return t,a-48
t,a=alu(700,1240);koy('alu',t,2828,2588,a)
i=0
for ad,c,al_,m in(('siyah',(30,30,31),200,.05),('lastik',(48,50,51),228,.10),('cam',(58,54,50),26,.03),('krom',(150,152,150),52,.05),('pirinc',(70,122,150),70,.045),('kirmizi',(38,52,150),110,.09),('amber',(22,104,214),44,.05),('stop',(30,34,176),44,.05),('gri',(128,132,128),128,.07),('pas',(52,78,116),214,.16),('sac',(98,102,100),150,.10),('hortum',(38,38,38),150,.06),('kadran',(206,216,218),60,.02),('jant',(112,122,126),130,.13),('sari',(96,196,226),104,.05)):
    t=np.float32(c)[None,None]*(1+m*.6*g(150,300,16)+m*.4*g(150,300,2))[...,None]
    if ad in('gri','jant','sac','pirinc','krom'): p=np.clip((g(150,300,3)+.5*g(150,300,9)-1.7)*1.3,0,.8)[...,None];t=t*(1-p)+np.float32((46,70,104))*p
    koy(ad,t,2828+(i%4)*304,3292+(i//4)*154,np.full((150,300),al_));i+=1
# resimden kesilen parçalar: ön ve arka jant, lastik yanağı (tek tekerin tamamı), kadranlar
def daire(ad,cx,cz,r,x,y,n=560):
    M=np.float32([[n/2/(r*4),0,n/2-(cx-450)*4*n/2/(r*4)],[0,n/2/(r*4),n/2-(cz-400)*4*n/2/(r*4)]]);koy(ad,cv2.warpAffine(cv2.imread(B+'yan.png'),M,(n,n),flags=cv2.INTER_AREA),x,y,np.full((n,n),200))
daire('tekO',565.5,738,69.5,0,3368);daire('tekA',1070.5,739,69.5,564,3368)
t=np.full((300,300,3),(214,222,224),'f');im=Image.new('L',(600,600),255);d=ImageDraw.Draw(im)
for q in range(41): b_=math.radians(225-270*q/40);u=q%5==0;d.line([(300+math.cos(b_)*(200 if u else 226),300-math.sin(b_)*(200 if u else 226)),(300+math.cos(b_)*250,300-math.sin(b_)*250)],fill=20,width=9 if u else 4)
d.line([(300,300),(180,430)],fill=16,width=12);d.ellipse([275,275,325,325],fill=16);m=np.asarray(im.resize((300,300),Image.LANCZOS)).astype('f')[...,None]/255;koy('gost',t*m+np.float32((30,30,30))*(1-m),1132,3368,np.full((300,300),70))
bol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/N,1-(y+2+min(max(b_,0),1)*(h-4))/N))(*Y[ad])
exec(s_[s_.index('bpy.ops.wm.read_factory'):s_.index("exec(open(R+'Tools/a9_dv_kamyonet_ic.py'")]);exec(s_[s_.index('def yol('):s_.index('for s in(-1,1):\n    for x in(0,-DB): yol(')])
px=lambda p:(565.5-p)/PX;pz=lambda p:(807.5-p)/PX                              # resmin yan görünüşü -> metre
UVK={}                                                                        # parçaya özel UV
def ayna(f):                                                                  # iki yana birden
    for s in(1,-1): f(s)
LX=lambda a,b,u:a+(b-a)*u
# ================================================= KABİN: yanları düz, köşeleri yuvarlak; ön cam iki parça ve kavisli
def kabin():
    # yatay halkalar: her yükseklikte süper-elips köşeli dikdörtgen. xo ön, xa arka, w yarım en
    def hal(z,xo,xa,w,ro,ra,n=9):
        P=[];k=lambda cx,cy,r,a0,a1:[(cx+r*math.cos(t_),cy+r*math.sin(t_),z) for t_ in np.linspace(a0,a1,n)]
        P+=[(xo+.10*(1-(y_/max(w-ro,.01))**2)*(1 if z>2.0 else .0),y_,z) for y_ in np.linspace(0,w-ro,8)[:-1]];P+=k(xo-ro,w-ro,ro,0,math.pi/2);P+=[(x_,w,z) for x_ in np.linspace(xo-ro,xa+ra,14)[1:-1]];P+=k(xa+ra,w-ra,ra,math.pi/2,math.pi);P+=[(xa,y_,z) for y_ in np.linspace(w-ra,0,7)[1:]]
        return P+[(a_,-b_,c_) for a_,b_,c_ in P[-2:0:-1]]
    L=[hal(.985,-.545,-1.690,.935,.06,.10),hal(1.02,-.545,-1.705,.955,.06,.10),hal(1.45,-.545,-1.715,.960,.06,.12),hal(1.74,-.545,-1.715,.960,.06,.12),hal(1.86,-.520,-1.715,.952,.07,.13),hal(1.97,-.470,-1.712,.930,.10,.14),hal(2.045,-.425,-1.708,.905,.13,.15),hal(2.12,-.462,-1.704,.893,.13,.16),hal(2.30,-.552,-1.694,.860,.14,.17),hal(2.46,-.632,-1.680,.825,.15,.19),hal(2.555,-.690,-1.665,.795,.16,.22),hal(2.61,-.750,-1.630,.745,.18,.25),hal(2.655,-.850,-1.560,.640,.22,.28),hal(2.685,-.985,-1.44,.46,.22,.28),hal(2.695,-1.10,-1.32,.22,.10,.10)]
    n=len(L[0]);V=sum(L,[]);F=[]
    for i in range(len(L)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(range(n)),tuple(range((len(L)-1)*n,len(L)*n))];return nes('kabin',V,F,'boya')
ic_=kabin();so=ic_.modifiers.new('s','SOLIDIFY');so.thickness=.035;so.offset=-1;uyg(ic_)
def prizma(P,eks,a,b,ad='boya'):                                               # P: düzlemde çokgen, eksen boyunca a..b
    n=len(P);f=(lambda q,t:(q[0],t,q[1])) if eks=='y' else (lambda q,t:(t,q[0],q[1]));V=[f(q,a) for q in P]+[f(q,b) for q in P];return nes('p',V,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],ad)
def yuv(P,r,n=5):                                                             # köşeleri yuvarla
    Q=[];m=len(P)
    for i in range(m):
        p,a,b=(np.array(P[k%m],float) for k in(i,i-1,i+1));u=(a-p)/np.linalg.norm(a-p);v=(b-p)/np.linalg.norm(b-p);d_=min(r,np.linalg.norm(a-p)*.45,np.linalg.norm(b-p)*.45)
        for t_ in np.linspace(0,1,n): Q.append(tuple((1-t_)**2*(p+u*d_)+2*t_*(1-t_)*p+t_**2*(p+v*d_)))
    return Q
CY=yuv([(px(654),pz(545)),(px(749),pz(546)),(px(749),pz(487)),(px(681),pz(486))],.05)      # yan cam
CO=yuv([(-.752,2.075),(.752,2.075),(.725,2.40),(.63,2.545),(-.63,2.545),(-.725,2.40)],.08)   # ön cam (y,z)
CA=yuv([(-.62,2.10),(.62,2.10),(.60,2.43),(-.60,2.43)],.08)
for P,e_,a_,b_ in((CY,'y',.70,1.2),(CY,'y',-1.2,-.70),(CO,'x',-.80,-.20),(CA,'x',-1.85,-1.55)): oy(ic_,prizma(P,e_,a_,b_))
pah(ic_,.008,1,.9);KAB=ic_

# camlar ve lastik fitilleri
CAMLAR=[]
def cam_(ad,P): o=nes(ad,P,[tuple(range(len(P)))],'cam');CAMLAR.append(o);return o
xo_=lambda z:np.interp(z,[2.045,2.12,2.30,2.46,2.555],[-.425,-.462,-.552,-.632,-.690]);wo_=lambda z:np.interp(z,[1.86,1.97,2.045,2.12,2.30,2.46,2.555],[.952,.930,.905,.893,.860,.825,.795])
on_x=lambda y,z:xo_(z)+.10*(1-(y/(wo_(z)-.14))**2)-.012
CO3=[(on_x(y,z)+.010,y,z) for y,z in CO];yol(CO3,.016,'siyah');V=[];F=[]
ny,nz_=13,6;yl=lambda z:np.interp(z,[2.075,2.40,2.545],[.752,.725,.63])
for i in range(nz_):
    z=LX(2.078,2.542,i/(nz_-1))
    for j in range(ny): y=LX(-yl(z)+.01,yl(z)-.01,j/(ny-1));V.append((on_x(y,z)-.012,y,z))
F=[(i*ny+j,i*ny+j+1,(i+1)*ny+j+1,(i+1)*ny+j) for i in range(nz_-1) for j in range(ny-1)];CAMLAR.append(nes('oncam',V,F,'cam'));yol([(on_x(0,z)+.004,0,z) for z in np.linspace(2.075,2.545,6)],.017,'krom',False)
for s in(1,-1): P=[(x,s*(wo_(z)-.004),z) for x,z in CY];yol(P,.013,'siyah');cam_('yc',[(x,y-s*.018,z) for x,y,z in P]);yol([(px(690),s*(wo_(z)-.006),z) for z in(pz(545),pz(487))],.010,'krom',False)
yol([(-1.712,y,z) for y,z in CA],.014,'siyah');cam_('ac',[(-1.700,y,z) for y,z in CA])
# ================================================= KAPUT ve BURUN
def kesit2(ST,ad): return kesit(ST,ad)
W_=lambda x:np.interp(x,[-.56,-.1,.15,.35,.48,.58,.645,.665],[.957,.952,.94,.905,.845,.745,.655,.60]);ZT=lambda x:np.interp(x,[-.56,-.40,0,.40,.55,.62,.65,.665],[2.055,2.030,2.000,1.965,1.925,1.885,1.855,1.825])
ST=[]
for x in(-.56,-.40,-.2,0,.15,.30,.42,.50,.56,.61,.645,.665):
    w,t=W_(x),ZT(x);o_=1.80 if x<.6 else LX(1.80,1.775,(x-.6)/.065);ST.append((x,[(w,1.38),(w,o_-.03),(w-.006,o_),(w-.022,o_+.022*min(1,(t-o_)/.1)),(w*.86,LX(o_,t,.50)),(w*.66,LX(o_,t,.80)),(w*.36,LX(o_,t,.955)),(0,t)]))
kesit2(ST,'boya')
nb=lambda z:np.interp(z,[.86,1.40,1.70,1.83],[.573,.578,.605,.60])                                        # beyaz çıtalı burun, ızgaranın iki yanı
V=[];F=[];kz=(.86,1.05,1.25,1.45,1.62,1.75,1.815)
for z in kz: w=nb(z);x=LX(.690,.660,(z-.86)/.955);V+=[(.30,w,z),(x-.06,w,z),(x-.018,w-.018,z),(x,w-.06,z),(x,.405,z)]
for i in range(len(kz)-1):
    for j in range(4): F.append((i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j))
nes('burun',V,F,'boya');nes('burun',[(a_,-b_,c_) for a_,b_,c_ in V],[f[::-1] for f in F],'boya')
kutu((.60,0,1.36),(.05,.83,.92),'siyah',0);gx=lambda z:LX(.690,.660,(z-.86)/.955)
for i in range(17):
    z=LX(.945,1.775,i/16.)
    for s in(1,-1): kutu((gx(z)-.018,s*.199,z),(.034,.372,.026),'krom',.004,np.array([[math.cos(.35),0,math.sin(.35)],[0,1,0],[-math.sin(.35),0,math.cos(.35)]]))
for y in(-.392,0,.392): kutu((.665,y,1.355),(.045,.026,.92),'gri',.006)
kutu((.678,0,.905),(.05,.81,.035),'gri',.006);kutu((.655,0,1.812),(.045,.81,.022),'gri',.006)
kesit([(.655,[(.075,1.835),(.075,1.845),(0,1.85)]),(.672,[(.090,1.835),(.070,1.862),(0,1.93)]),(.63,[(.050,1.88),(.030,1.95),(0,1.965)]),(.40,[(.012,1.955),(.010,1.985),(0,1.990)]),(-.30,[(.008,2.01),(.006,2.030),(0,2.034)])],'krom')      # kaputun ortasındaki kabartma ve burun süsü (marka arması değil)
for s in(1,-1):
    kutu((.70,s*.565,.93),(.035,.03,.11),'pas',.006)
    for x,z in((px(515),pz(578)),(px(604),pz(573))): kutu((x,s*(W_(x)+.006),z),(.055,.022,.026),'krom',.007)
    for x,z in((px(510),pz(610)),(px(595),pz(609))): kutu((x,s*(W_(x)+.008),z),(.030,.026,.085),'gri',.008)
    kutu(((px(558)+px(596))/2,s*(W_(.1)+.004),pz(591)),(.29,.020,.050),'gri',.018)
# ================================================= ÇAMURLUK
DIS=[(.695,.865),(.700,1.02),(.697,1.24),(.665,1.36),(.59,1.425),(.45,1.450),(.25,1.452),(0,1.442),(-.20,1.418),(-.36,1.350),(-.50,1.225),(-.61,1.075),(-.685,.90),(-.728,.70),(-.745,.515)]
IC_=[(-.625,.515),(-.600,.70),(-.555,.87),(-.470,1.02),(-.350,1.150),(-.210,1.228),(-.040,1.265),(.140,1.265),(.300,1.225),(.420,1.130),(.520,.985),(.600,.850),(.640,.815)]
def camurluk(s):
    n=len(DIS);V=[];F=[];Yk=[(.56,0.),(1.06,0.),(1.14,.012),(1.195,.045),(1.225,.095),(1.238,.16)]          # dış omuz içe doğru yuvarlanır
    mx,mz=-.02,.80
    def ic2(p,d): v=np.array([mx-p[0],mz-p[1]]);v/=np.linalg.norm(v);return(p[0]+v[0]*d,p[1]+v[1]*d)
    dn=[np.array(q) for q in DIS];nr=[]
    for i in range(n): t_=dn[min(i+1,n-1)]-dn[max(i-1,0)];v=np.array([t_[1],-t_[0]]);v/=np.linalg.norm(v);nr.append(v if v@(np.array([mx,mz])-dn[i])>0 else -v)
    for y,d_ in Yk: V+=[(q[0]+m_[0]*d_,s*y,q[1]+m_[1]*d_) for q,m_ in zip(dn,nr)]
    for k in range(len(Yk)-1):
        for i in range(n-1): F.append((k*n+i,k*n+i+1,(k+1)*n+i+1,(k+1)*n+i))
    b0=(len(Yk)-1)*n;m_=len(IC_);e0=len(V);V+=[(x,s*1.240,z) for x,z in IC_];V+=[(x,s*1.205,z) for x,z in IC_];V+=[(x,s*.56,z) for x,z in IC_]
    # yan yüz: dış omuz kenarı ile teker ağzı arası şerit
    j=0;ic=list(range(m_))[::-1]
    for i in range(n-1):
        k0=int(round(i*(m_-1)/(n-1)));k1=int(round((i+1)*(m_-1)/(n-1)));f=[b0+i,b0+i+1]+[e0+ic[k] for k in range(k1,k0-1,-1)];F.append(tuple(f))
    for q in range(2):
        for i in range(m_-1): F.append((e0+q*m_+i,e0+q*m_+i+1,e0+(q+1)*m_+i+1,e0+(q+1)*m_+i))
    o=nes('camur',V,F,'boya');yol([(x,s*1.236,z) for x,z in IC_],.012,'sari',False)
    # farlar: resimdeki hap çerçeve, iki cam
    P=[(.075*math.cos(t_)+(.103 if math.cos(t_)>0 else -.103),.100*math.sin(t_)) for t_ in np.linspace(0,2*math.pi,28,endpoint=False)];V=[];F=[]
    for x,k in((.690,1.10),(.712,1.0),(.706,.80),(.694,.78)): V+=[(x,s*.905+a_*k,1.193+b_*k) for a_,b_ in P]
    for i in range(3):
        for j in range(28): F.append((i*28+j,i*28+(j+1)%28,(i+1)*28+(j+1)%28,(i+1)*28+j))
    F.append(tuple(range(84,112)));nes('farc',V,F,'krom')
    for y in(1.005,.805): don((.70,s*y,1.193),'x',[(.082,0),(.082,.010),(.074,.014),(.066,.022),(.040,.032),(.012,.036)],'far',24)
    don((.36,s*1.05,1.450),'z',[(.030,0),(.022,.02),(.018,.04)],'gri',12);don((.36,s*1.05,1.530),'x',[(.058,-.03),(.066,-.01),(.066,.014),(.058,.022)],'krom',20);don((.36,s*1.05,1.530),'x',[(.056,.018),(.052,.034),(.030,.046),(.008,.050)],'amber',20)
ayna(camurluk)
kutu((.10,0,1.05),(.95,1.14,.66),'siyah',.02)                                       # motor bölmesi: tekerin arkasından boşluk görünmesin
# tampon: kalın sac, uçları hafif geri kıvrık, iki çekme deliği
V=[];F=[];yy=[-1.255,-1.235,-1.10,-.7,0,.7,1.10,1.235,1.255];xk=[.66,.745,.785,.80,.803,.80,.785,.745,.66];Z4=[(.595,-.035),(.615,0),(.632,.004),(.812,.004),(.832,0),(.850,-.035)]
for z,d_ in Z4: V+=[(x+d_,y,z) for x,y in zip(xk,yy)]
for i in range(5):
    for j in range(8): F.append((i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j))
o=nes('tampon',V,F,'boya');so=o.modifiers.new('s','SOLIDIFY');so.thickness=.03;so.offset=-1;uyg(o)
for s in(1,-1): oy(o,prizma(yuv([(s*.555,.665),(s*.765,.665),(s*.765,.765),(s*.555,.765)],.045),'x',.70,.90)); kutu((.72,s*.66,.715),(.02,.26,.15),'siyah',0); kutu((.55,s*.42,.74),(.42,.07,.16),'siyah',.01)
# ================================================= KABİN ÜSTÜ: lambalar, havalı korna, ayna, silecek, kollar
def tav(y): return -.80-.02*abs(y)
for y,x,z in((0,-.80,2.655),(.19,-.80,2.652),(-.19,-.80,2.652),(.64,-.80,2.585),(-.64,-.80,2.585)):
    kesit([(x+.075,[(.012,z-.020),(.010,z-.006),(0,z-.004)]),(x+.045,[(.045,z-.012),(.040,z+.018),(0,z+.026)]),(x+.02,[(.050,z),(.046,z+.034),(0,z+.050)])],'amber');kesit([(x+.02,[(.052,z-.01),(.048,z+.036),(0,z+.052)]),(x-.04,[(.040,z+.0),(.034,z+.034),(0,z+.044)]),(x-.09,[(.010,z+.01),(.008,z+.02),(0,z+.022)])],'krom');k_=PAR[-1];k2=PAR[-2]
    for q in(k_,k2):
        for v in q.data.vertices: v.co.y+=y
don((-1.06,.46,2.765),'x',[(.012,-.20),(.016,-.05),(.022,.06),(.034,.15),(.060,.20),(.063,.205),(.050,.200),(.020,.12)],'krom',20);don((-1.24,.46,2.765),'x',[(.045,-.02),(.050,-.005),(.050,.015),(.030,.03)],'krom',18)
for x in(-.95,-1.18): kutu((x,.46,2.715),(.025,.05,.08),'krom',.005)
def yanlar(s):
    ym=s*1.215;kutu((-.855,ym,2.245),(.055,.165,.45),'krom',.024);kutu((-.884,ym,2.245),(.004,.138,.41),'ayna',0)
    yol([(-.70,s*.855,2.47),(-.80,s*1.00,2.50),(-.85,ym,2.51),(-.855,ym,2.46)],.009,'krom',False);yol([(-.66,s*.940,1.955),(-.78,s*1.08,1.965),(-.85,ym,1.985),(-.855,ym,2.03)],.009,'krom',False);yol([(-.62,s*.945,1.935),(-1.02,s*.955,1.925)],.010,'krom',False)
    kutu((-1.335,s*.988,pz(574)),(.195,.020,.026),'krom',.009);[kutu((x,s*.972,pz(574)),(.03,.03,.022),'krom',.005) for x in(-1.255,-1.42)]
    yol([(-1.545,s*.955,pz(529)),(-1.545,s*1.01,pz(533)),(-1.545,s*1.015,pz(560)),(-1.545,s*1.01,pz(586)),(-1.545,s*.955,pz(590))],.011,'krom',False)
    for z in(pz(565),pz(640)): kutu((px(640),s*.966,z),(.030,.024,.075),'boya',.006)
    # basamak: düşey sac, oluklu tabla
    kutu((-1.20,s*.915,.745),(.86,.11,.42),'boya',.012);kutu((-1.20,s*1.085,.538),(.88,.33,.045),'boya',.016)
    for q in range(7): kutu((-1.20,s*(.985+.036*q),.564),(.82,.016,.010),'sac',.003)
    # silecek
    y0,y1=s*.42,s*.10;yol([(on_x(y0,2.075)+.035,y0*1.06,2.060),(on_x(y1*2.6,2.14)+.030,y1*2.6,2.135)],.007,'krom',False);yol([(on_x(y0*.8,2.11)+.026,y0*.86,2.105),(on_x(y1*.6,2.19)+.026,y1*.6,2.178)],.006,'siyah',False)
ayna(yanlar)
# ================================================= DEPO
def depo():
    TA_,TB,TZ=1.115,.770,1.995;ST=[(-1.768,.02),(-1.770,.35),(-1.776,.60),(-1.786,.80),(-1.802,.915),(-1.828,.975),(-1.86,1.),(-3.065,1.),(-3.070,1.012),(-3.150,1.012),(-3.155,1.),(-4.615,1.),(-4.620,1.012),(-4.700,1.012),(-4.705,1.),(-5.98,1.),(-6.02,.985),(-6.065,.94),(-6.105,.84),(-6.140,.66),(-6.160,.40),(-6.168,.02)];n=56;V=[];F=[]
    for x,k in ST: V+=[(x,TA_*k*math.cos(t_),TZ+TB*k*math.sin(t_)) for t_ in np.linspace(0,2*math.pi,n,endpoint=False)]
    for i in range(len(ST)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(range(n)),tuple(range((len(ST)-1)*n,len(ST)*n))];return nes('depo',V,F,'depo')
DEPO=depo()
kesit([(-1.89,[(.475,2.60),(.475,2.735),(.440,2.845),(0,2.845)]),(-5.97,[(.475,2.60),(.475,2.735),(.440,2.845),(0,2.845)])],'alu')
for x in(-2.66,-3.90,-5.15): don((x,0,2.845),'z',[(.21,0),(.21,.018),(.185,.026),(.185,.045),(.16,.060),(.03,.068)],'krom',28);kutu((x,.20,2.875),(.06,.05,.03),'pirinc',.006);kutu((x,-.20,2.875),(.06,.05,.03),'pirinc',.006)
def ust(s):
    kutu((-3.905,s*.675,2.738),(3.87,.35,.028),'sac',.006);kutu((-3.905,s*.848,2.745),(3.87,.018,.060),'gri',.004)
    for q in range(5): kutu((-3.905,s*(.56+.058*q),2.756),(3.80,.014,.010),'krom',.003)
    yol([(px(838),s*.848,2.775),(px(843),s*.848,2.845),(px(852),s*.848,2.880),(px(1287),s*.848,2.880),(px(1297),s*.848,2.850),(px(1303),s*.848,2.775)],.015,'krom',False,8)
    for p_ in(952.5,1072.5,1192.5): yol([(px(p_),s*.848,2.760),(px(p_),s*.848,2.880)],.011,'krom',False)
    for p_ in(831,952.5,1072.5,1192.5,1316): kesit([(px(p_)-.018,[(.0,0),(.0,.001),(0,.002)]),(px(p_)+.018,[(.0,0),(.0,.001),(0,.002)])],'gri') if 0 else kutu((px(p_),s*.815,2.63),(.035,.05,.20),'gri',.005)
    # yan kiriş: resimdeki iki kademeli profil, uçlarda kırmızı lamba
    o=prizma([(s*1.203,1.405),(s*1.203,1.430),(s*1.190,1.438),(s*1.190,1.595),(s*1.203,1.603),(s*1.203,1.625),(s*.86,1.625),(s*.86,1.405)],'x',-1.86,-6.0)
    for p_ in(821,1332): don((px(p_),s*1.196,pz(611)),'y',[(.045,0),(.047,s*.010),(.040,s*.018),(.012,s*.024)],'stop',18)
    # arka çamurluk: tek sac, kenarı kıvrık
    P=[(-3.262,.665),(-3.300,.79),(-3.375,.94),(-3.475,1.08),(-3.60,1.178),(-3.76,1.224),(-4.20,1.232),(-4.80,1.232),(-5.22,1.222),(-5.40,1.176),(-5.54,1.075),(-5.645,.93),(-5.70,.80),(-5.735,.695)];n=len(P);V=[];F=[]
    for y,d_ in((.64,0),(1.17,0),(1.215,-.012),(1.228,-.045),(1.222,-.060),(1.20,-.030),(.64,-.022)):
        for i in range(n): t_=np.array(P[min(i+1,n-1)])-np.array(P[max(i-1,0)]);v=np.array([t_[1],-t_[0]])/np.linalg.norm(t_);v=v if v[1]>0 or abs(v[1])<.02 and v[0]*(P[i][0]+4.5)>0 else -v;V.append((P[i][0]+v[0]*d_,s*y,P[i][1]+v[1]*d_))
    for k in range(6):
        for i in range(n-1): F.append((k*n+i,k*n+i+1,(k+1)*n+i+1,(k+1)*n+i))
    nes('arkac',V,F,'gri2')
    for p_ in(1007,1170,1310): kutu((px(p_),s*1.02,1.31),(.045,.34,.22),'sac',.006)
    kutu((-5.775,s*.925,.515),(.018,.57,.475),'arkaz',.004)
    # arka lamba kutusu
    kutu((-5.93,s*.948,1.225),(.14,.345,.17),'gri',.010)
    for y in(1.04,.855): don((-6.0,s*y,1.225),'x',[(.066,0),(.070,-.012),(.062,-.022),(.030,-.034),(.006,-.038)],'stop',24)
    # pompa dolabı
    x0,x1,z0,z1,y0,y1=-1.86,-3.19,.515,1.405,.60,1.20
    for c,b_ in((((x0+x1)/2,(y0+y1)/2,z0+.012),(x0-x1,y1-y0,.024)),(((x0+x1)/2,(y0+y1)/2,z1-.012),(x0-x1,y1-y0,.024)),((x0-.012,(y0+y1)/2,(z0+z1)/2),(.024,y1-y0,z1-z0)),((x1+.012,(y0+y1)/2,(z0+z1)/2),(.024,y1-y0,z1-z0)),(((x0+x1)/2,y0+.012,(z0+z1)/2),(x0-x1,.024,z1-z0))): kutu((c[0],s*c[1],c[2]),b_,'dolap',0)
    for c,b_ in(((x0-.030,(z0+z1)/2),(.062,z1-z0)),((x1+.026,(z0+z1)/2),(.052,z1-z0)),(((x0+x1)/2,z1-.022),(x0-x1-.10,.046)),(((x0+x1)/2,z0+.024),(x0-x1-.10,.050))): kutu((c[0],s*(1.196 if b_[1]>.1 else 1.194),c[1]),(b_[0]+(.012 if b_[1]>.1 else 0),.022,b_[1]+(.012 if b_[1]>.1 else 0)),'boya',.003)
    Q=.80                                                                       # borular bu düzlemde
    don((0,s*Q,1.053),'x',[(.034,-1.90),(.034,-2.50)],'pirinc',14);[don((x,s*Q,1.053),'x',[(.046,-.022),(.050,-.015),(.050,.015),(.046,.022)],'pirinc',6) for x in(-1.96,-2.07,-2.15,-2.33,-2.42)];don((-2.24,s*Q,1.053),'y',[(.066,-.06),(.066,.06),(.050,.075),(.020,.080)],'pirinc',20)
    don((-2.24,s*Q,0),'z',[(.040,1.08),(.040,1.20),(.052,1.20),(.052,1.24),(.034,1.25),(.034,1.36)],'pirinc',14);don((0,s*Q,1.345),'x',[(.028,-2.24),(.028,-3.10)],'gri',12);don((-2.50,s*Q,0),'z',[(.028,.66),(.028,1.04)],'gri',12)
    for x in(-2.068,-2.421): don((x,s*Q,0),'z',[(.016,1.08),(.016,1.16)],'pirinc',10);don((x,s*(Q+.02),1.218),'y',[(.064,-.03*s),(.066,.018*s),(.060,.024*s),(.056,.018*s)],'krom',26);o=nes('gost',[(x+.057*math.cos(t_)*-s,s*(Q+.02+.0185),1.218+.057*math.sin(t_)) for t_ in np.linspace(0,2*math.pi,26,endpoint=False)],[tuple(range(26))],'gost')
    for x in(-2.083,-2.329):
        don((x,s*Q,0),'z',[(.026,.60),(.026,1.03)],'pirinc',12);don((x,s*Q,.753),'y',[(.056,-.05*s),(.078,.0),(.080,.05*s),(.062,.085*s),(.058,.110*s),(.030,.116*s),(.028,.135*s),(.010,.140*s)],'pirinc',22);don((x,s*(Q+.03),0),'z',[(.018,.83),(.014,.90)],'pirinc',10)
        yol([(x+.072*math.cos(t_),s*(Q+.03)+.072*math.sin(t_),.900) for t_ in np.linspace(0,2*math.pi,18,endpoint=False)],.009,'kirmizi');[yol([(x-.07*c_,s*(Q+.03)-.07*q_,.900),(x+.07*c_,s*(Q+.03)+.07*q_,.900)],.007,'kirmizi',False) for c_,q_ in((1,0),(0,1))]
        don((x,s*(Q+.06),0),'z',[(.013,.42),(.013,.66)],'pirinc',8)
    rx,rz=-2.83,.900;ry=s*.90
    for x in(-2.585,-3.075): don((x,ry,rz),'x',[(.03,-.012),(.285,-.010),(.292,0),(.285,.010),(.03,.012)],'sac',32)
    don((rx,ry,rz),'x',[(.11,-.24),(.11,.24)],'sac',20)
    for q in range(10):
        for r_ in(.245,): don((-2.622-.0462*q,ry,rz),'x',[(r_+.0232*math.cos(t_),.0232*math.sin(t_)) for t_ in np.linspace(0,2*math.pi,7,endpoint=False)],'hortum',28,True)
    for x in(-2.545,-3.115): yol([(x,ry-.20,.555),(x,ry,.90),(x,ry+.20,.555)],.016,'gri',False)
    yol([(-3.03,ry+s*.235,.98),(-3.05,ry+s*.262,.82),(-3.05,ry+s*.255,.68)],.0225,'hortum',False);don((-3.05,ry+s*.255,0),'z',[(.018,.585),(.026,.60),(.026,.66),(.030,.665),(.030,.70)],'krom',12)
ayna(ust)
# merdiven
def sp(P,n=22): P=np.array(P,float);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as H_;return [tuple(q) for q in H_(u,P)(np.linspace(0,u[-1],n))]
for y in(.204,-.203): yol([(-6.225,y,.755),(-6.225,y,1.30)]+sp([(-6.235,y,2.10),(-6.262,y,2.50),(-6.215,y,2.70),(-6.10,y,2.89),(-6.02,y,2.970),(-5.91,y,3.000),(-5.80,y,2.988),(-5.735,y,2.95),(-5.705,y,2.88),(-5.700,y,2.80)]),.017,'krom',False,8)
for z in(2.50,2.215,1.918,1.608,1.31,1.03): x=np.interp(z,[1.30,2.10,2.50],[-6.225,-6.235,-6.262]);yol([(x,-.2,z),(x,.2,z)],.012,'krom',False)
# ================================================= ŞASİ, arka tampon, aks, teker
for s in(1,-1): kutu((-2.95,s*.42,.90),(6.6,.075,.22),'siyah',.012);kutu((-4.48,s*.52,.72),(1.5,.09,.10),'pas',.02);kutu((-3.9,s*.55,1.16),(3.9,.20,.30),'siyah',.02);kutu((-2.4,s*.45,.62),(.30,.30,.30),'siyah',.03)
prizma([(-.5,1.0),(-.5,1.10),(-1.16,1.40),(-1.16,1.52),(1.16,1.52),(1.16,1.40),(.5,1.10),(.5,1.0)],'x',-5.90,-5.96,'arkaz')
o=kutu((-6.345,0,.880),(.09,2.52,.245),'arkaz',.012);kutu((-6.30,0,.612),(.05,1.24,.065),'arkaz',.008);[kutu((-6.28,s*.44,.71),(.05,.075,.17),'arkaz',.006) for s in(1,-1)];[kutu((-6.12,s*.42,.88),(.40,.075,.20),'pas',.01) for s in(1,-1)]
don((-6.03,.62,1.145),'x',[(.05,.10),(.05,-.02),(.085,-.03),(.085,-.055),(.06,-.07)],'sac',18)
for x in(0,-3.880,-5.070): don((x,0,.53),'y',[(.055,-1.0),(.055,1.0)],'siyah',14);don((x,0,.53),'y',[(.06,-.26),(.20,-.10),(.20,.10),(.06,.26)],'siyah',18) if x else kutu((0,0,.60),(.16,1.7,.10),'siyah',.03)
kutu((-3.2,.0,.62),(1.6,.10,.10),'siyah',.03)
def teker(x,s,yd,ad):                                                         # yd: dış yanak; ad: tekO tekA ya da None (iç teker)
    W2=.285;P=[(.300,0),(.330,.012),(.42,.020),(.485,.012),(.515,-.012),(.530,-.045),(.532,-.10),(.532,-W2+.10),(.530,-W2+.045),(.515,-W2+.012),(.485,-W2-.012),(.42,-W2-.018),(.33,-W2)]
    don((x,0,.53),'y',[(r_,s*(yd+t_)) for r_,t_ in P],'lastik' if ad is None else 'L'+ad,44,True)
    for q in range(4): don((x,0,.53),'y',[(.534,s*(yd-.040-.065*q)),(.534,s*(yd-.050-.065*q)),(.520,s*(yd-.045-.065*q))],'siyah',44,True)
    if ad: J=[(.335,.006),(.322,.014),(.306,.004),(.296,-.045),(.250,-.060),(.190,-.040 if ad=='tekO' else -.085),(.150,-.020 if ad=='tekO' else -.095),(.095,.030 if ad=='tekO' else -.060),(.060,.075 if ad=='tekO' else -.010),(.030,.085 if ad=='tekO' else .012),(.004,.087 if ad=='tekO' else .014)];don((x,0,.53),'y',[(r_,s*(yd+t_)) for r_,t_ in J],'L'+ad,40)
for s in(1,-1):
    teker(0,s,1.195,'tekO')
    for x in(-3.880,-5.070): teker(x,s,1.215,'tekA');teker(x,s,.895,None)
# kapıdaki ad: elle yazılmış, küçük
AD={}
def firca(d,cx,cy):                                                           # fırçayla, elle: M A Y; her darbe basıp kalkar
    r_=np.random.default_rng(5)
    for ox,P in((-265,[(0,105),(18,-100),(78,42),(140,-104),(158,102)]),(-45,[(0,106),(74,-102),(150,104)]),(-45,[(34,38),(120,30)]),(160,[(0,-102),(66,4)]),(160,[(138,-108),(66,4),(52,108)])):
        for (x0,y0),(x1,y1) in zip(P,P[1:]):
            for t_ in np.linspace(0,1,90): q=13+4*math.sin(math.pi*t_)+r_.normal(0,.5);b_=5*math.sin(math.pi*t_);x=cx+ox+x0+(x1-x0)*t_+b_;y=cy+y0+(y1-y0)*t_+b_*.4;d.ellipse([x-q,y-q,x+q,y+q],fill=255)
for s in(1,-1):
    cx,cz,gw,gh=-1.055,1.600,.34,.15;x0_,y0_=(565.5-(cx+gw/2)*PX-450)*4,(807.5-(cz+gh/2)*PX-400)*4;W3,H3=600,264;M=np.float32([[W3/(gw*PX*4),0,-x0_*W3/(gw*PX*4)],[0,H3/(gh*PX*4),-y0_*H3/(gh*PX*4)]]);q=cv2.warpAffine(yan,M,(W3,H3),flags=cv2.INTER_CUBIC)
    if s<0: q=q[:,::-1]
    im=Image.new('L',(W3*2,H3*2),0);d=ImageDraw.Draw(im);firca(d,W3,H3);m=np.asarray(im.resize((W3,H3),Image.LANCZOS)).astype('f')/255;m=(m*np.clip(1-.6*(g(H3,W3,1.6)>1.55),0,1)*.90)[...,None]
    koy('ad%d'%s,q*(1-m)+np.float32((92,52,34))*m,1132+(s<0)*604,3672,np.full((H3,W3),104));AD[s]=(cx,cz,gw,gh);nes('ad%d'%s,[(cx+gw/2*a_,s*.9604,cz+gh/2*b_) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'ad%d'%s)

exec(open(R+'Tools/a9_may_ic.py',encoding='utf-8').read())
DIS_N=len(PAR);ic_kur();DR=direksiyon();VT=vites()
exec(open(R+'Tools/a9_may_acilir.py',encoding='utf-8').read())
# ================================================= UV
def iz(ad,c):
    if ad=='yan': return bol2('yan',(565.5-c.x*PX-450)*4,(807.5-c.z*PX-400)*4)
    if ad=='on': return bol2('on',(240+c.y*PX-60)*4,(807.5-c.z*PX-430)*4)
    return bol2('ark',(1612.3-c.y*PX-1440)*4,(807.5-c.z*PX-400)*4)
bol2=lambda ad,u,v:(lambda x,y,w,h:((x+min(max(u,2),w-2))/N,1-(y+min(max(v,2),h-2))/N))(*Y[ad])
MT=bpy.data.materials.new('DV_May');IC=bpy.data.materials.new('DV_MayIc');CM=bpy.data.materials.new('DV_Cam');bpy.ops.object.select_all(action='DESELECT')
for o in PAR:
    me=o.data;l=me.uv_layers.new(name='UV0');r_=o['renk'];bb=[min(v.co[i] for v in me.vertices) for i in range(3)],[max(v.co[i] for v in me.vertices) for i in range(3)]
    if r_[:2]=='i_':
        h=HI.get(o.name);d_=[max(bb[1][q]-bb[0][q],1e-4) for q in range(3)]
        for f in me.polygons:
            for i in f.loop_indices: c=me.vertices[me.loops[i].vertex_index].co;a_=[(c[q]-bb[0][q])/d_[q] for q in range(3)];l.data[i].uv=ibol(*h(c,f.normal)) if h else ibol(r_,a_[0] if abs(f.normal.x)<.7 else a_[1],a_[2] if abs(f.normal.z)<.7 else a_[1])
        me.materials.clear();me.materials.append(IC);continue
    for f in me.polygons:
        n=f.normal;m=f.center;ic=o in KABS and (m.x+1.15)*n.x*.9+m.y*n.y+(m.z-1.85)*n.z<0 and m.z>1.0
        if r_=='boya': k='yan' if abs(n.y)>.52 else 'on' if n.x>.45 and m.x>-.9 else 'boya'
        if r_=='boya' and abs(m.y)>.5 and .30<m.x<.67 and n.x>.12 and 1.38<m.z<1.90 and o.name[:1]=='g': k='on' if n.x>.50 else 'boya'
        if r_=='boya': pass
        elif r_=='depo': k='ark' if n.x<-.30 and m.x<-5 else 'alu' if abs(n.x)>.5 or abs(n.y)<.42 else 'yan'
        elif r_=='arkaz': k='ark' if n.x<-.5 else 'sac'
        elif r_=='gri2': k='yan' if abs(n.y)>.6 and abs(m.y)>1.1 else 'gri'
        else: k=r_
        if ic: k='boya'
        if o.name[:3]=='tam' and n.x<=.45: k='gri'
        for i in f.loop_indices:
            c=me.vertices[me.loops[i].vertex_index].co
            if k in('yan','on','ark'): w=iz(k,c)
            elif k in('boya','alu'): p_=(c.x*.17+.9,.5+c.y*.30) if abs(n.z)>.6 else (c.y*.30+.5,c.z*.33) if abs(n.x)>.6 else (c.x*.17+1.1 if k=='alu' else c.x*.4+.8,c.z*.33);w=bol(k,p_[0]%1.0001,p_[1]%1.0001)
            elif k[:4]=='Ltek': x_=0 if m.x>-2 else -3.880 if m.x>-4.47 else -5.070;a_,b_=(c.x-x_)/1.069,(c.z-.53)/1.069;rr=math.hypot(a_,b_);w=bol(k[1:],.5-a_*min(1,.488/max(rr,.01)),.5-b_*min(1,.488/max(rr,.01)))
            elif k=='far': w=iz('on',c)
            elif k=='ayna': w=bol('cam',.5,.5)
            elif k=='gost': a_=[(c[q]-bb[0][q])/max(bb[1][q]-bb[0][q],1e-5) for q in(0,2)];w=bol('gost',a_[0] if m.y<0 else 1-a_[0],1-a_[1])
            elif k[:2]=='ad': cx,cz,gw,gh=AD[int(k[2:])];a_=(cx+gw/2-c.x)/gw;w=bol(k,a_ if k=='ad1' else 1-a_,(cz+gh/2-c.z)/gh)
            elif k in('dolap',): w=bol('sac',.1+.4*((c.x+3.2)/1.4),.2+.5*c.z/1.5)
            else: d_=[max(bb[1][q]-bb[0][q],1e-4) for q in range(3)];a_=[(c[q]-bb[0][q])/d_[q] for q in range(3)];w=bol(k,a_[0] if abs(n.x)<.7 else a_[1],a_[2] if abs(n.z)<.7 else a_[1])
            l.data[i].uv=w
    me.materials.clear();me.materials.append(CM if o in CAMLAR else MT)
cv2.imwrite(K+'T_DV_May.png',A)
MX=__import__('mathutils').Matrix
def keskin(o,a_=.62):
    for f in o.data.polygons: f.use_smooth=True
    b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',e.calc_face_angle(0)<a_) for e in b.edges];b.to_mesh(o.data);b.free()
def fbx(o,ad): bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
def birlik(L,ad,suz=None,yaz=True):
    C=[]
    for o in L:
        k=o.copy();k.data=o.data.copy();sc.collection.objects.link(k)
        if suz: b=bmesh.new();b.from_mesh(k.data);bmesh.ops.delete(b,geom=[f for f in b.faces if suz(f.calc_center_median(),o)],context='FACES');b.to_mesh(k.data);b.free()
        if len(k.data.polygons): C.append(k)
        else: bpy.data.objects.remove(k)
    bpy.ops.object.select_all(action='DESELECT');[k.select_set(True) for k in C];bpy.context.view_layer.objects.active=C[0];bpy.ops.object.join();k=bpy.context.object;k.name=k.data.name=ad;keskin(k);print(ad,'üçgen',sum(len(p.vertices)-2 for p in k.data.polygons),[m.name for m in k.data.materials])
    k.data.transform(MX.Scale(100,4))
    if yaz: fbx(k,ad)
    bpy.data.objects.remove(k)
birlik(DR,'SM_DV_Direksiyon9');birlik(VT,'SM_DV_Vites9')
for o in DR: o.data.transform(MX.Translation((-.90,.405,1.777))@MX.Rotation(math.radians(28),4,'Y'))
for o in VT: o.data.transform(MX.Translation((-.90,0,1.21)))
TEK=set(id(o) for o in DR+VT+MOT)
birlik([o for o in PAR if o not in CAMLAR and id(o) not in TEK and o['renk'] not in('lastik','LtekO','LtekA','jant')],'SM_DV_Kabin9',lambda c,o:c.x<-1.80 or (c.z<.95 and o['renk'][:2]!='i_'))
if 'bak' not in sys.argv: acilir_yaz()
if 'acik' in sys.argv:      # sınama resmi: kapılar ve kapaklar açık
    from mathutils import Matrix as M_
    for o in PAR:
        g_=GRUP.get(o.name)
        if g_: s=g_[1];c_=(-.575,s*.950,0) if g_[0]=='Kapi' else (0,s*.945,1.792);o.data.transform(M_.Translation(c_)@M_.Rotation(math.radians(-s*62 if g_[0]=='Kapi' else s*138),4,'Z' if g_[0]=='Kapi' else 'X')@M_.Translation([-q for q in c_]))
AYRI=set() if 'bak' in sys.argv else set(GRUP);PAR=[o for o in PAR if o.name not in AYRI]
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in PAR];bpy.context.view_layer.objects.active=PAR[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name='SM_DV_May'
for f in o.data.polygons: f.use_smooth=True
b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',e.calc_face_angle(0)<.62) for e in b.edges];b.to_mesh(o.data);b.free()
print('üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),[tuple(round(c,2) for c in o.bound_box[i]) for i in(0,6)])
if 'bak' in sys.argv:
    from mathutils import Vector
    im=bpy.data.images.load(K+'T_DV_May.png');im.alpha_mode='CHANNEL_PACKED';MT.use_nodes=True;t=MT.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);t.links.new(x.outputs[1],p.inputs['Roughness']);im2=bpy.data.images.load(K+'T_DV_MayIc.png');im2.alpha_mode='CHANNEL_PACKED';IC.use_nodes=True;t=IC.node_tree;p2=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im2;t.links.new(x.outputs[0],p2.inputs[0]);t.links.new(x.outputs[1],p2.inputs['Roughness']);CM.use_nodes=True;q_=CM.node_tree.nodes['Principled BSDF'];q_.inputs['Base Color'].default_value=(.03,.04,.045,1);q_.inputs['Alpha'].default_value=.18;q_.inputs['Roughness'].default_value=.05
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.82,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.85
    L_=bpy.data.lights.new('s','SUN');L_.energy=2.2;L_.angle=.1;lo=bpy.data.objects.new('s',L_);sc.collection.objects.link(lo);lo.rotation_euler=(.65,.25,.6)
    bpy.ops.mesh.primitive_plane_add(size=80);z=bpy.context.object;zm=bpy.data.materials.new('z');zm.use_nodes=True;zm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.62,.62,.61,1);z.data.materials.append(zm)
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;c.clip_start=.05
    sc.render.engine='CYCLES';sc.cycles.samples=20 if 'ic' in sys.argv else 16;sc.cycles.use_denoising=True;sc.render.resolution_x=1200;sc.render.resolution_y=620;sc.view_settings.view_transform='Standard';S_=[]
    for i,(e,h_,mm) in enumerate((((5.6,-6.2,2.0),(-2.6,0,1.35),42),((-2.75,12.5,1.45),(-2.75,0,1.45),52),((8.5,0,1.6),(0,0,1.45),60),((-1.4,4.0,1.6),(-2.2,1.0,1.15),40),((-10.5,4.2,2.6),(-3.6,0,1.4),42),((-1.26,.405,2.24),(-.55,.30,1.98),17),((-1.45,.62,2.30),(-.75,-.25,1.50),15),((.9,2.6,2.15),(.05,.3,1.55),40),((.7,-2.6,2.15),(.05,-.3,1.55),40),((-2.9,2.9,1.70),(-1.0,1.1,1.55),34),((-1.45,3.2,1.75),(-.85,1.2,1.6),40))):
        if 'acik' in sys.argv and i<7: continue
        if 'ic' in sys.argv and i<5: continue
        q.location=e;q.rotation_euler=(Vector(h_)-Vector(e)).to_track_quat('-Z','Y').to_euler();c.lens=mm;sc.render.filepath='/tmp/x/_m%d.png'%i;bpy.ops.render.render(write_still=True)
    print('resimler /tmp/x/_m*.png');sys.exit()
o.data.transform(__import__('mathutils').Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_May.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
