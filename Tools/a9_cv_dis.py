# EARL'ÜN EVİ VE ÇİFTLİĞİ, dışı (sahibin resimleri Ciftlik/sahip/01, 04, 05, 07, 08) -> Florida/Ciftlik/{SM_FL_CvEv,CvKulube,CvKumes,CvBahce,CvKapi,CvKapiArka,CvTelKapi,CvCam}.fbx + T_FL_Cv.png, lamba.json, yer.json
#   python3 Tools/a9_cv_dis.py;  python3 Tools/a9_fl_isik.py Ciftlik CvEv 2048  (CvKulube, CvKumes, CvBahce 1024; kapılar 512).  Eksen a9_cv_oda.py ile aynıdır.
# Yer: dünya (-560, -800), yön 180: ön yüz kuzeye, A1A bağlantı yoluna bakar; yatak odası doğuda, güneşi ilk o alır. Dünya = (-560 - x, -800 + y). KURGUDUR.
s_=open('/home/claude/aether9/Tools/a9_so_oda.py',encoding='utf-8').read();i=s_.index('RM={k:cv2');j=s_.index("FB='/root");k=s_.index('# ---- duvar: 40 x 20')
exec(s_[:i].replace('Florida/SirenOda/','Florida/Ciftlik/').replace('Florida/Siren/sahip/','Florida/Ciftlik/sahip/'));RM={k9:cv2.imread(KS+k9+'.jpg').astype('f') for k9 in('01_ev','04_kulube_kumes','05_tulumba_aletler','08_posta_yol')};exec(s_[j:k])
d_=open('/home/claude/aether9/Tools/a9_so_dis.py',encoding='utf-8').read()
YX,YY=-560.,-800.
AR=(np.fromfile('/home/claude/aether9/Kaynak_Varliklar/Florida/arazi_3km_rampa.r16','<u2').reshape(3025,3025).astype('f')-32768)*15/12800
def yuk(X,Y_): c,d=X+1150,Y_+1700;i9,j9=int(d),int(c);f,g=c-j9,d-i9;return float((AR[i9,j9]*(1-f)+AR[i9,j9+1]*f)*(1-g)+(AR[i9+1,j9]*(1-f)+AR[i9+1,j9+1]*f)*g)
KV=[yuk(YX-x,YY+y) for x in np.linspace(-5,5,6) for y in np.linspace(-6,4,6)];YZ=round(max(KV)+.62,3);print('zemin',round(min(KV),2),round(max(KV),2),'ev kotu',YZ)
kot=lambda x,y:yuk(YX-x,YY+y)-YZ      # yerel kot: ev döşemesi 0
# ---- yüzeyler: bindirme tahta (01), bozlaşmış tahta ve oluklu sac (04'ün kendisi), tuğla
def bind(h,w,renk):      # 1,6 m kare: 11,4 cm'lik bindirme tahta; altı gölgeli, boyası yer yer kalkmış
    yy,xx=np.mgrid[0:h,0:w].astype('f');px=w/1.6;b=px*.1143;k9=np.floor(yy/b);u=(yy%b)/b;ton=rg.normal(0,1,int(h/b)+2)[k9.astype(int)];ek=np.zeros((h,w),bool)
    for r in range(int(h/b)+1): x0=int(rg.integers(0,w));ek[int(r*b):int((r+1)*b),x0:x0+2]=True
    c=duz(renk,h,w)*(1+.016*ton+.020*gr(h,w,70)+.012*gr(h,w,2.))[...,None];c*=(1-.42*sm(.93,1.,u)-.10*sm(.80,.93,u)+.03*sm(.12,0,u))[...,None];c[ek]*=.62
    g=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=34,sigmaY=2.2);g/=g.std();dk=(g+.45*gr(h,w,26)+.35*sm(.55,1.,u)>2.05);ah=duz((150,140,124),h,w)*(1+.10*gr(h,w,1.4)+.08*g*.3)[...,None];c=np.where(dk[...,None],ah*(1-.3*sm(.93,1.,u))[...,None],c);hh=(1-u)*9.-1.2*dk;return c,hh,dk
for k9,x0 in((0,2),(1,1026)): c,hh,dk=bind(1020,1020,(226,223,212));koy('tahta%d'%k9,x0,2,c,170+50*dk,hh,1.6)
def buyut(r,x0,y0,x1,y1,w,h,s=60,det=.05): t=isiksiz(kes(r,x0,y0,x1,y1,w,h),s);n=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=10,sigmaY=.8);return t*(1+det*n/n.std()+.03*gr(h,w,1.2))[...,None]
t=buyut('04_kulube_kumes',532,216,706,368,1020,892,160);koy('boz',2050,2,t,215,ayr(t,1.5,9)*18.,2.9)
t=buyut('04_kulube_kumes',1006,130,1130,205,1020,617,160);koy('bozdik',3074,2,np.rot90(cv2.resize(buyut('04_kulube_kumes',532,216,706,368,612,1020,160),(612,1020))).copy() if 0 else t,215,ayr(t,1.5,9)*18.,2.1)
t=buyut('04_kulube_kumes',505,98,840,202,1020,317,200,.0);koy('oluk',3074,630,t,150,6*np.sin(np.mgrid[0:317,0:1020][1]/1020*2*math.pi*72),5.6)
t=buyut('01_ev',116,86,584,176,1020,196,200,.0);koy('evcati',3074,960,t,120,2.*(np.abs((np.mgrid[0:196,0:1020][1]/1020*26)%1-.5)>.46),10.9)
def tugla():
    h=w=508;yy,xx=np.mgrid[0:h,0:w].astype('f');px=w/.8;kt=np.floor(yy/px/.075);ka=(xx/px+.1*(kt%2))%.2;ke=np.minimum(np.minimum(ka,.2-ka),np.minimum((yy/px)%.075,.075-(yy/px)%.075))*1000;tn=rg.normal(0,1,(12,8));tt=tn[(kt%12).astype(int),((xx/px+.1*(kt%2))//.2).astype(int)%8];m=sm(6,3,ke);c=duz((146,78,58),h,w)*(1+.13*tt+.06*gr(h,w,3))[...,None];return c*(1-m[...,None])+duz((172,164,148),h,w)*(1+.05*gr(h,w,2))[...,None]*m[...,None],-4*m
c,hh=tugla();koy('tugla',2,1026,c,220,hh,.8)
L9=[isiksiz(kes('05_tulumba_aletler',*c9,508,127),50) for c9 in((982,556,1258,588),(982,610,1258,642),(982,662,1258,694))];L9=[t9*(118/t9.mean()) for t9 in L9];t=np.vstack([L9[0],L9[1][:,::-1],L9[2],L9[0][::-1,::-1]])[:508];koy('eski',514,1026,t*(1+.05*gr(508,508,1.4))[...,None],215,ayr(t,1.,6)*10.,.9)
koy('toprak',1026,1026,duz((92,70,50),508,508)*(1+.12*gr(508,508,3)+.10*gr(508,508,12)+.06*gr(508,508,1))[...,None],235,gr(508,508,3)*5,1.6)
for i9,(ad,c,p) in enumerate((('dograma',(224,221,210),150),('beton',(160,156,146),220),('celik',(150,154,156),110),('pas',(112,70,50),190),('koyu',(34,34,35),170),('ampul',(255,232,180),12),('kirmizi',(176,40,34),120),('yaprak',(86,122,60),200),('kum',(176,160,126),230),('aski',(226,226,222),215),('mavibez',(92,120,150),225),('bezk',(170,80,66),225))): w_=252;koy(ad,1538+256*(i9%2) if i9<4 else 2050+256*((i9-4)%4),1026+256*(i9//2) if i9<4 else 900+256*((i9-4)//4),duz(c,w_,w_)*(1+.05*gr(w_,w_,30)+.025*gr(w_,w_,1.4))[...,None],p)
# komşuların boyası: her evin kendi solmuş rengi; boyası kalkan yerde altından sahibin resmindeki boz tahta (04) görünür. Rastgele sayı sırası korunur ki öteki yüzeyler değişmesin.
rg_=rg;rg=np.random.default_rng(77);bz_=cv2.resize(A[2:894,2050:3070,:3].astype('f'),(1020,1020))
for k9,(ad,c9_,es) in enumerate((('boyaA',(170,184,158),1.35),('boyaB',(214,196,146),1.6),('boyaC',(150,172,180),1.15))):
    c,hh,dk=bind(1020,1020,c9_);n9=cv2.GaussianBlur(rg.normal(0,1,(1020,1020)).astype('f'),(0,0),sigmaX=46,sigmaY=5);n9/=n9.std();n8=cv2.GaussianBlur(rg.normal(0,1,(1020,1020)).astype('f'),(0,0),sigmaX=12,sigmaY=1.4);n8/=n8.std();kal=np.clip((n9+.7*n8-es)/.18,0,1);sol=1+.05*n9.clip(-2,2)-.05*np.clip(cv2.GaussianBlur(kal,(0,0),9),0,1)
    c=c*sol[...,None]*(1-kal[...,None])+bz_*1.25*kal[...,None];koy(ad,2+1024*k9,1600,c,190+30*kal,hh-1.0*kal,1.6)
rg=rg_
cv2.imwrite(K+'T_FL_Cv.png',A[:2048] if 0 else A,[cv2.IMWRITE_PNG_COMPRESSION,4]);j=s_.index('# ================ biçimler');k=s_.index('# ---- kabuk');exec(s_[j:k]);exec(d_[d_.index('def yaz(ad)'):d_.index('X0,X1,Y0,Y1,H=')])
def yuz9(P,ad,bw,bh,o,u,v,kr=None):      # düz çokgen: doku metreyle döşenir (köşeler dışarıdan saat yönünün tersine)
    o,u,v=map(lambda z:np.array(z,float),(o,u,v));UV=[(float((np.array(p)-o)@u)/bw,float((np.array(p)-o)@v)/bh) for p in P];a=math.floor(min(x for x,_ in UV)+1e-6);b=math.floor(min(y for _,y in UV)+1e-6);q(P,[bol(ad if isinstance(ad,str) else ad[int(a)%2],x-a,1-(y-b)) for x,y in UV])
def duv9(o,u,L,z0,ust,ad,bw,bh,D_=()):      # ust(x): duvarın üst kotu; karolar bw x bh, boşluklar D_
    o=np.array((*o,0.));u=np.array((*u,0.));XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(bw,L,bw),L/2});zt=max(ust(0),ust(L),ust(L/2));ZK=sorted({z0,*[v for d in D_ for v in d[2:]],*np.arange(math.ceil(z0/bh)*bh,zt,bh),zt})
    for a,b in zip(XK,XK[1:]):
        for c,d in zip(ZK,ZK[1:]):
            if b-a<1e-4 or d-c<1e-4 or any(e[0]<(a+b)/2<e[1] and e[2]<(c+d)/2<e[3] for e in D_): continue
            ta,tb=ust(a),ust(b)
            if min(d,max(ta,tb))<=c+1e-6: continue
            P=[(a,c),(b,c)]
            if d<=min(ta,tb)+1e-6: P+=[(b,d),(a,d)]
            else:      # eğik üst: karoyu eğimle kes
                Z=lambda x:ta+(tb-ta)*(x-a)/(b-a);xk=lambda z:a+(b-a)*(z-ta)/(tb-ta);P=[]
                for (x1,z1),(x2,z2) in zip([(a,c),(b,c),(b,d),(a,d)],[(b,c),(b,d),(a,d),(a,c)]):
                    i1,i2=z1<=Z(x1)+1e-9,z2<=Z(x2)+1e-9
                    if i1: P.append((x1,z1))
                    if i1!=i2: t=(Z(x1)-z1)/((z2-z1)-(Z(x2)-Z(x1)));P.append((x1+(x2-x1)*t,z1+(z2-z1)*t))
                if len(P)<3: continue
            yuz9([tuple(o+u*x+np.array((0,0,z))) for x,z in P],ad,bw,bh,o,u,(0,0,1))
TH=('tahta0','tahta1');X0,X1,Y0,Y1=-5.25,5.25,-3.70,3.70;H,RZ=2.78,5.05;KH=2.05;W0,W1=.78,2.10
KO=(-.45,.45);KA=(.95,1.85);PO=((-4.40,-3.60),(-2.70,-1.90),(1.80,2.60),(3.55,4.35));PB=((-2.17,-1.37),);PY=((.86,1.60),(1.70,2.44));PM=(-.47,.33);PK=(-3.9,-3.1);PBA=(3.12,3.82);PBY=(1.45,2.15);PKB=(-2.10,-1.30)      # son: kapalı odanın yan penceresi
W=lambda p,a=W0,b=W1:(*p,a,b);ters=lambda D_,L:[(L-d[1],L-d[0],*d[2:]) for d in D_];kay=lambda D_,s:[(d[0]-s,d[1]-s,*d[2:]) for d in D_]
ED=[W(p) for p in PO]+[(*KO,-.02,KH)];AD_=[(*KA,-.02,KH),W(PM,1.08),W(PK),W(PBA,1.35,2.10)];SD=[W(PBY,1.35,2.10),W(PKB)];BD=[W(PB[0])]+[W(p) for p in PY]
dz=lambda x:H;be=lambda L:(lambda x:H+(RZ-H)*(1-abs(x-L/2)/(L/2)))
duv9((X0,Y0),(1,0),X1-X0,-.22,dz,TH,1.6,1.6,kay(ED,X0));duv9((X1,Y1),(-1,0),X1-X0,-.22,dz,TH,1.6,1.6,ters(kay(AD_,X0),X1-X0));duv9((X1,Y0),(0,1),Y1-Y0,-.22,be(Y1-Y0),TH,1.6,1.6,kay(SD,Y0));duv9((X0,Y1),(0,-1),Y1-Y0,-.22,be(Y1-Y0),TH,1.6,1.6,ters(kay(BD,Y0),Y1-Y0))
for x in(X0,X1):
    for y in(Y0,Y1): ku((x-math.copysign(.03,x),y-math.copysign(.03,y),1.28),(.14,.14,3.0),'dograma',olc=2.)
def cati9(x0,x1,ya,za,yb,zb,ad,kal=.05,tek=True):      # eğik sac levha: (ya,za) saçak, (yb,zb) mahya
    s=1 if yb>ya else -1;P=[(x0,ya,za),(x1,ya,za),(x1,yb,zb),(x0,yb,zb)];P=P if s>0 else P[::-1];T=[(0,1),(1,1),(1,0),(0,0)] if s>0 else [(1,0),(0,0),(0,1),(1,1)];q(P,[bol(ad,*t) for t in T]);A9=[(p[0],p[1],p[2]-kal) for p in P];q(A9[::-1],[bol('eski',*t) for t in T4])
    for a,b in((0,1),(1,2),(2,3),(3,0)): q([A9[a],A9[b],P[b],P[a]],[bol('celik',.1,.6),bol('celik',.9,.6),bol('celik',.9,.4),bol('celik',.1,.4)])
OV=.42;eg=(RZ-H)/3.7
for s in(-1,1): cati9(X0-.38,X1+.38,s*(3.7+OV),H-OV*eg+.07,0,RZ+.07,'evcati');[ku((x,s*(3.7+.19),H-.19*eg-.04),(.05,.46,.10),'dograma',don(-s*math.atan(eg),0),olc=1.) for x in np.arange(X0+.3,X1,.62)]
boru([(X0-.38,0,RZ+.075),(X1+.38,0,RZ+.075)],.045,'celik',8)
for x in(X0-.36,X1+.36):
    for s in(-1,1): L=math.hypot(3.7+OV,(3.7+OV)*eg);ku((x,s*(3.7+OV)/2,(H-OV*eg+RZ)/2-.03),(.035,L,.16),'dograma',don(-s*math.atan(eg),0),olc=2.)
ku((0,0,-.13),(X1-X0-.04,Y1-Y0-.04,.16),'eski',olc=1.)
def ayak9(x,y,s=.40): z=kot(x,y)-.12;ku((x,y,(z-.20)/2),(s,s,-.20-z),'tugla',olc=.8,pah=.006)
for x in np.linspace(X0+.25,X1-.25,6):
    for y in(Y0+.22,0.,Y1-.22): ayak9(float(x),float(y))
# pencere kasaları (dış) ve kanatlar iç modeldedir; dışta pervaz, damlalık
def pv9(a,c,z0,z1,yan,o,s):
    f=(lambda u,w:(o+s*w,u)) if yan else (lambda u,w:(u,o+s*w));bx=lambda u,z,du,dz_,w,dw:ku((*f(u,w),z),((dw,du,dz_) if yan else (du,dw,dz_)),'dograma',olc=1.)
    for u in(a-.055,c+.055): bx(u,(z0+z1)/2,.11,z1-z0+.02,.012,.03)
    bx((a+c)/2,z1+.065,c-a+.26,.13,.014,.034);bx((a+c)/2,z0-.035,c-a+.28,.05,.035,.11);[bx(u,(z0+z1)/2,.02,z1-z0,-.06,.13) for u in(a+.01,c-.01)];[bx((a+c)/2,z,c-a,.02,-.06,.13) for z in(z0+.01,z1-.01)]
def kan9(a,c,z0,z1,yan,o,s):      # kapalı odanın pencereleri: kanat, cam, arkasında çekili perde
    f=(lambda u,w:(o+s*w,u)) if yan else (lambda u,w:(u,o+s*w));bx=lambda u,z,du,dz_,w,dw,ad='dograma':ku((*f(u,w),z),((dw,du,dz_) if yan else (du,dw,dz_)),ad,olc=1.);zm=(z0+z1)/2
    for za,zb,w in((zm-.01,z1-.03,-.05),(z0+.03,zm+.02,-.085)):
        [bx(u,(za+zb)/2,.042,zb-za,w,.032) for u in(a+.045,c-.045)];[bx((a+c)/2,z,c-a-.05,.040,w,.032) for z in(za+.018,zb-.018)]
        if w>-.06: [bx(a+(c-a)*k9/3,(za+zb)/2,.016,zb-za,w,.026) for k9 in(1,2)]
    for k9 in range(12): u=a+(c-a)*(k9+.5)/12;bx(u,zm,(c-a)/12+.012,z1-z0,-.16-.012*(k9%2),.012,'aski')
    CAMD.append([(*f(u,-.066),z) for u,z in((a,z0),(c,z0),(c,z1),(a,z1))])
CAMD=[]
for p in PO: pv9(*p,W0,W1,False,Y0,-1)
for p in PO[2:]: kan9(*p,W0,W1,False,Y0,-1)
pv9(*PB[0],W0,W1,True,X0,-1);[pv9(*p,W0,W1,True,X0,-1) for p in PY];pv9(*PM,1.08,W1,False,Y1,1);pv9(*PK,W0,W1,False,Y1,1);pv9(*PBA,1.35,2.10,False,Y1,1);pv9(*PBY,1.35,2.10,True,X1,1);pv9(*PKB,W0,W1,True,X1,1);kan9(*PKB,W0,W1,True,X1,1)
for (a,c),o,s in((KO,Y0,-1),(KA,Y1,1)): [ku((u,o+s*.012,KH/2+.03),(.11,.03,KH+.08),'dograma',olc=2.) for u in(a-.055,c+.055)];ku(((a+c)/2,o+s*.014,KH+.08),(c-a+.26,.034,.13),'dograma',olc=1.);ku(((a+c)/2,o+s*.06,-.012),(c-a+.02,.26,.03),'eski',olc=1.)
# telli veranda: x ±3,35, y -3,7..-6,0; döşemesi 5 cm aşağıda; orta gözü telli kapı
PX,PYD=3.35,-6.0;[ku((x,(Y0+PYD)/2,-.075),(.128,Y0-PYD,.03),'eski',olc=1.6) for x in np.arange(-PX+.065,PX,.1335)];ku((0,PYD+.02,-.19),(2*PX,.05,.22),'dograma',olc=2.);[ku((s*(PX-.02),(Y0+PYD)/2,-.19),(.05,Y0-PYD,.22),'dograma',olc=2.) for s in(-1,1)]
for x in(-PX+.2,-1.15,1.15,PX-.2): z=kot(x,PYD+.2)-.12;ku((x,PYD+.24,(z-.30)/2),(.40,.40,-.30-z),'tugla',olc=.8,pah=.006)
DX=(-PX+.05,-2.25,-1.35,-.47,.47,1.35,2.25,PX-.05);ZT9=2.18
for x in DX: ku((x,PYD+.05,ZT9/2-.05),(.085,.085,ZT9+.0),'dograma',olc=2.)
for a,b in zip(DX,DX[1:]): 
    if a<0<b: continue
    ku(((a+b)/2,PYD+.05,.82),(b-a,.05,.07),'dograma',olc=1.);ku(((a+b)/2,PYD+.05,.02),(b-a,.05,.10),'dograma',olc=1.)
ku((0,PYD+.05,ZT9),(2*PX,.10,.14),'dograma',olc=2.);ku((0,PYD+.05,KH-.01),(.86,.06,.06),'dograma',olc=1.)
for s in(-1,1):
    x=s*(PX-.05)
    for y in(-4.85,): ku((x,y,ZT9/2-.05),(.085,.085,ZT9),'dograma',olc=2.)
    ku((x,(Y0+PYD)/2,.82),(.05,Y0-PYD,.07),'dograma',olc=1.);ku((x,(Y0+PYD)/2,.02),(.05,Y0-PYD,.10),'dograma',olc=1.);ku((x,(Y0+PYD)/2,ZT9),(.10,Y0-PYD,.14),'dograma',olc=2.)
    P=[(x+s*.01,Y0,2.24),(x+s*.01,PYD,2.24),(x+s*.01,Y0,2.70)];q(P if s<0 else P[::-1],[bol('tahta0',.1,.9),bol('tahta0',.9,.9),bol('tahta0',.1,.6)] if s<0 else [bol('tahta0',.1,.6),bol('tahta0',.9,.9),bol('tahta0',.1,.9)])
cati9(-PX-.38,PX+.38,PYD-.36,2.22,Y0,2.80,'evcati');[ku((x,(Y0+PYD)/2-.1,2.44),(.05,2.6,.09),'dograma',don(math.atan(.58/2.66),0),olc=1.) for x in np.arange(-PX+.3,PX,.66)]
def bas9(x,y0,yon,n,w9,zu):      # basamaklar, yan kiriş
    for k9 in range(n): z=zu-(k9+1)*zd;ku((x,y0+yon*(.14+.28*k9),z),(w9,.29,.04),'eski',olc=1.4)
    g=kot(x,y0+yon*.28*n)-.05
    for s in(-1,1): L=math.hypot(.28*n,zd*n);ku((x+s*(w9/2-.03),y0+yon*(.28*n)/2,zu-zd*(n/2+.5)-.10),(.045,L+.1,.18),'eski',don(-yon*math.atan2(zd,.28),0),olc=1.4)
zg=kot(0,PYD-.8);zd=(-.09-zg)/4.;bas9(0.,PYD,-1,3,1.9,-.09);zg=kot(1.4,4.6);ku((1.4,Y1+.45,-.06),(1.25,.90,.05),'eski',olc=1.4);[ku((1.4+s*.55,Y1+.82,(kot(1.4,4.5)-.08)/2-.04),(.09,.09,-kot(1.4,4.5)),'eski',olc=1.) for s in(-1,1)];zd=(-.06-zg)/4.;bas9(1.4,Y1+.90,1,3,1.2,-.06);boru([(1.98,Y1+.85,-.08),(1.98,Y1+.85,.85),(1.98,Y1+1.7,.85-.62)],.022,'eski',6);boru([(1.98,Y1+.02,.85),(1.98,Y1+.85,.85)],.022,'eski',6)
cati9(.62,2.18,Y1+.95,2.30,Y1,2.62,'oluk');[boru([(x,Y1,1.95),(x,Y1+.72,2.34)],.028,'dograma',6) for x in(.72,2.08)]
# arkadaki alçak dolap (kazan), tuğla baca (odun sobası), havalandırma borusu, gaz tüpleri, elektrik saati
zq=kot(-1.8,4.2);[duv9(o,u,L,zq-.05,lambda x:1.62-.0*x,('dograma','dograma'),1.,1.) for o,u,L in(((-1.05,Y1+.95),(-1,0),1.5),((-2.55,Y1+.95),(0,-1),.95),((-1.05,Y1),(0,1),.95))];cati9(-2.70,-.90,Y1+1.12,1.58,Y1,1.98,'oluk');[ku((-1.05-.25*k9,Y1+.955,.55),(.012,.014,2.1),'eski',olc=1.) for k9 in range(1,6)]
ku((1.35,-.72,5.0),(.46,.46,2.0),'tugla',olc=.8);ku((1.35,-.72,6.02),(.56,.56,.10),'tugla',olc=.8);tor((1.35,-.72,6.06),(0,0,1),[(0,.13),(.22,.12),(.221,.09)],'pas',14);boru([(3.9,2.2,3.4),(3.9,2.2,4.35)],.045,'pas',8)
for y in(2.55,2.98): z=kot(X1+.35,y)-.03;tor((X1+.32,y,z),(0,0,1),[(0,0),(.001,.17),(.03,.185),(.98,.185),(1.08,.12),(1.12,.05),(1.18,.05),(1.181,0)],'celik',20);boru([(X1+.32,y,z+1.18),(X1+.32,y,z+1.26),(X1+.03,2.76,z+1.36)],.010,'pas',6)
ku((X1+.05,-3.1,1.45),(.10,.22,.30),'celik');tor((X1+.10,-3.1,1.62),(1,0,0),[(0,.075),(.05,.075),(.08,.05),(.081,0)],'celik',16);boru([(X1+.05,-3.1,1.6),(X1+.05,-3.1,2.7)],.018,'celik',7)
LM=[];tor((0.75,Y0-.02,2.02),(0,-1,0),[(0,.05),(.02,.05),(.03,.02),(.09,.02)],'koyu',12);tor((.75,Y0-.12,2.03),(0,0,-1),[(-.02,.02),(.0,.05),(.05,.055),(.09,.03),(.10,0)],'ampul',14);LM.append([.75,Y0-.35,1.95,.7])
# verandada: salıncaklı sandalye, bot kazıyacağı, saksı, asılı fener
def sals():
    for s in(-1,1): boru([(s*.26,-.45,.05),(s*.26,-.2,.012),(s*.26,.1,.012),(s*.26,.45,.07)],.018,'eski',7);boru([(s*.25,-.24,.02),(s*.25,-.24,.60)],.018,'eski',7);boru([(s*.25,.20,.02),(s*.24,.24,.44),(s*.23,.42,1.10)],.018,'eski',7);ku((s*.26,-.03,.62),(.07,.52,.025),'eski',olc=1.)
    [ku((0,-.22+.075*k9,.40),(.50,.065,.018),'eski',olc=1.) for k9 in range(7)];[ku((0,.27+.035*k9,.55+.13*k9),(.44,.016,.07),'eski',don(-.25,0),olc=1.) for k9 in range(5)]
yer(sals,-2.35,-4.55,-.06,.35);tor((2.7,-5.4,-.06),(0,0,1),[(0,0),(.001,.12),(.20,.16),(.22,.17),(.23,.15),(.20,.13),(.2001,0,'toprak')],'tugla',18)
for k9 in range(26): a=rg.uniform(0,6.28);r=rg.uniform(.05,.30);h9=rg.uniform(.2,.55);boru([(2.7,-5.4,.10),(2.7+.5*r*math.cos(a),-5.4+.5*r*math.sin(a),.14+h9*.7),(2.7+r*math.cos(a),-5.4+r*math.sin(a),.14+h9)],.006,'yaprak',4)
yaz('CvEv')
# ================ kapılar: yerel eksende menteşe sıfırda (a9_fl_bina kapıyı m noktasına koyar)
def kpd(ad,w9):
    ku((w9/2,0,1.02),(w9-.02,.022,2.02),'dograma',olc=2.);[ku((x,0,1.02),(.11,.044,2.02),'dograma',olc=2.) for x in(.065,w9-.065)];[ku((w9/2,0,z),(w9-.2,.044,h9),'dograma',olc=1.) for z,h9 in((.14,.24),(.92,.14),(1.96,.13))];ku((w9/2,0,1.45),(w9-.24,.024,.80),'koyu',pah=0.) if ad=='CvKapiArka' else [ku((w9/2,0,z),(w9-.30,.034,.16),'dograma',olc=1.) for z in(1.25,1.58)];[tor((w9-.09,s*.022,.98),(0,s,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'celik',12) for s in(-1,1)];yaz(ad)
kpd('CvKapi',.90);kpd('CvKapiArka',.90)
for x in(.045,.815): ku((x,0,1.0),(.08,.032,1.98),'dograma',olc=2.)
for z,h9 in((.10,.18),(.80,.08),(1.95,.08)): ku((.43,0,z),(.70,.032,h9),'dograma',olc=1.)
[ku((.43+s*.0,0,z),(.70,.022,.03),'dograma',olc=1.) for s,z in((0,.45),)];ku((.43,0,.45),(.03,.022,.62),'dograma',olc=1.);boru([(.76,-.02,1.02),(.76,-.05,1.0),(.76,-.05,.90),(.76,-.02,.88)],.007,'celik',6);yaz('CvTelKapi')
for P in CAMD: q(P,[(0,1),(1,1),(1,0),(0,0)])
yaz('CvCam')
exec(open('/home/claude/aether9/Tools/a9_cv_avlu.py',encoding='utf-8').read())
json.dump(LM,open(K+'lamba.json','w'))
