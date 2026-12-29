# EARL'ÜN YOLU: çiftlikten limana giden yolun kenarı (sahip, 28 Aralık 18:48: posta kutuları, direkler, ahşap evler, küçük çiftlikler) -> Florida/Ciftlik/SM_FL_{CvDirek,CvKomsuA,CvKomsuB,CvKomsuC}.fbx + yol.json
#   python3 Tools/a9_cv_yol.py;  python3 Tools/a9_fl_isik.py Ciftlik CvKomsuA 1024 (B, C aynı);  CvDirek ışık haritası istemez.
# Direkler evin elektriğiyle aynı hattır: liman yolundan gelir, çiftliğin direğine bağlanır. Komşular yaşayan evlerdir: her birinin bahçesi, çiti, posta kutusu ve bir işi vardır. KURGUDUR.
T_='/home/claude/aether9/Tools/';c_=open(T_+'a9_cv_dis.py',encoding='utf-8').read();a_=open(T_+'a9_cv_avlu.py',encoding='utf-8').read()
sus=lambda t:t.replace("yaz('","yazma('").replace(";yaz(ad)",";yazma(ad)").replace("json.dump(","(lambda *a,**k:None)(").replace("cv2.imwrite(K+'T_FL_Cv.png'","(lambda *a,**k:None)(K+'T_FL_Cv.png'")
def yazma(ad): V.clear();F.clear();U.clear()
c9=sus(c_);i=c9.index("exec(open('/home/claude/aether9/Tools/a9_cv_avlu.py'");exec(c9[:i]);a9_=sus(a_);exec(a9_[:a9_.index('yer=lambda *a')]);yazma('');CAMD.clear()
L=lambda X,Y_:(-560.-X,Y_+800.)      # dünya -> çiftliğin yerel ekseni
# ---- direk hattı: yolun doğu ve güney kenarı, 42 m arayla; köşelerde gergi teli
KS=[(-552.,-920.5),(-346.,-920.5),(-346.,-1272.),(-575.,-1272.)];DR=[]      # asfaltın kenarından en az 3,5 m (sahip, 29 Aralık 11:01: ikinci çekici ilk direğe çarpıyordu)
for (xa,ya),(xb,yb) in zip(KS,KS[1:]):
    n=max(1,round(math.hypot(xb-xa,yb-ya)/42.));DR+=[(xa+(xb-xa)*k/n,ya+(yb-ya)*k/n,math.atan2(yb-ya,xb-xa)) for k in range(0 if not DR else 1,n+1)]
AGIZ=[(-478.,-920.5),(-346.,-1052.),(-360.,-1168.5)]      # bahçe ağızları: direk ağzın içine düşerse hat boyunca 8 m kayar (gz7, 29 Aralık 15:12: B'nin yolunun ortasındaydı, bisiklet çarpıyordu)
DR=[(X+8.*math.cos(a),Y_+8.*math.sin(a),a) if any(math.hypot(X-p,Y_-q)<6.5 for p,q in AGIZ) else (X,Y_,a) for X,Y_,a in DR]
UC=[]
for k,(X,Y_,a) in enumerate(DR):
    x,y=L(X,Y_);z=kot(x,y);h9=8.2+rg.uniform(-.2,.2);yt=rg.uniform(-.06,.06);boru([(x,y,z-.7),(x+yt,y+yt*.5,z+h9)],.135,'eski',10);yn=a+math.pi/2+(0 if k in(0,len(DR)-1) else 0);c,d=-math.cos(yn),math.sin(yn)
    ku((x+yt,y+yt*.5,z+h9-.45),(2.1,.10,.12),'eski',don(math.atan2(d,c)),olc=1.4);[boru([(x+yt+s*.55*c,y+s*.55*d,z+h9-.45),(x+yt*.8,y,z+h9-1.05)],.018,'pas',5) for s in(-1,1)];u=[]
    for t in(-.9,-.45,.45,.9): p=(x+yt+c*t,y+yt*.5+d*t,z+h9-.39);tor(p,(0,0,1),[(0,.012),(.05,.012),(.051,.04),(.09,.042),(.10,.026),(.13,.034),(.16,.012),(.161,0)],'celik',9);u.append((p[0],p[1],p[2]+.14))
    [boru([(x+.13*math.cos(j*2.6),y+.13*math.sin(j*2.6),z+2.4+.38*j),(x+.26*math.cos(j*2.6),y+.26*math.sin(j*2.6),z+2.4+.38*j)],.009,'pas',4) for j in range(9)];UC.append(u)
    if (X,Y_) in KS[1:3]: b=(x+3.2*(1 if X<-400 else -1),y+3.2*(1 if Y_>-1000 else -1));boru([(x,y,z+h9-.9),(*b,kot(*b))],.008,'celik',4)      # köşe gergisi
def dz9(A9,B9):      # tel uçlarını kesişmeyecek sırayla eşle
    A=np.array(A9);B=np.array(B9);d=A[-1]-A[0];return B9 if d[:2]@(B[-1]-B[0])[:2]>=0 else B9[::-1]
for A9,B9 in zip(UC,UC[1:]):
    B9=dz9(A9,B9)
    for a,b in zip(A9,B9): boru([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-.95*4*t*(1-t)) for t in np.linspace(0,1,11)],.007,'koyu',4)
# posta kutuları: yolun kenarında, komşuların ağzında
def pk(X,Y_,a): x,y=L(X,Y_);z=direk9(x,y,1.02);ku((x,y,z+1.03),(.16,.50,.05),'eski',don(a),olc=1.);yer(posta,x,y,z+1.055,a)
pk(-473.2,-923.4,0.);pk(-346.9,-1047.2,math.pi/2);pk(-358.0,-1163.2,-math.pi/2)      # bahçe ağzının kenarı, çit direğinin yanı (gz6, 29 Aralık 14:55: ortadaydılar, gazeteci çocuk çarpıyordu)
def cit9(P):      # dikenli tel çit, köşeden köşeye
    for (Xa,Ya),(Xb,Yb) in zip(P,P[1:]):
        n=max(1,round(math.hypot(Xb-Xa,Yb-Ya)/3.4));Q=[L(Xa+(Xb-Xa)*k/n,Ya+(Yb-Ya)*k/n) for k in range(n+1)];Z=[direk9(*p) for p in Q]
        for (p,za),(r,zb) in zip(zip(Q,Z),list(zip(Q,Z))[1:]):
            for h9 in(.40,.80,1.20): boru([(p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t,za+(zb-za)*t+h9-.04*math.sin(t*math.pi)) for t in(0,.5,1)],.003,'pas',3)
cit9([(-545.,-922.4),(-484.,-922.4)]);cit9([(-472.,-922.4),(-420.,-922.4)]);cit9([(-344.,-1000.),(-344.,-1046.)]);cit9([(-344.,-1058.),(-344.,-1110.)]);cit9([(-362.,-1120.),(-362.,-1162.)]);cit9([(-362.,-1175.),(-362.,-1225.)])
yaz('CvDirek')
# ---- üç komşu: A iki odalı ahşap ev ve mısır tarlası, B narenciye bahçesi ve römork, C balıkçı: tersine çevrilmiş sandal, ağ askısı
def pen9(x0,z0,w9,h9,y,s,isikli=False):
    ku((x0,y+s*.02,z0),(w9+.16,.03,h9+.16),'dograma',olc=1.);ku((x0,y+s*.032,z0),(w9,.012,h9),'koyu',pah=0.);[ku((x0+t*w9*.24,y+s*.040,z0+.0),(w9*.40,.006,h9*.96),'aski',pah=0.) for t in(-1,1)];ku((x0,y+s*.046,z0),(w9,.02,.035),'dograma',olc=1.);ku((x0,y+s*.046,z0),(.03,.02,h9),'dograma',olc=1.)
def ev9(ad,wx,wy,renk,kapi='eski'):      # kendi ekseninde: ön -y
    n=len(V);z0=.0;x0,x1,y0,y1=kutev(0,0,wx,wy,2.75,4.15,renk,1.6 if renk!='boz' else 2.9,1.6 if renk!='boz' else 2.54,.55)
    for x in np.linspace(x0+.2,x1-.2,4):
        for y in(y0+.2,0,y1-.2): ku((x,y,.22),(.34,.34,.66),'tugla' if ad!='C' else 'beton',olc=.8)
    ku((0,0,.50),(wx,wy,.12),'eski',olc=1.4);ku((-.6,y0-.02,.55+1.02),(1.0,.05,2.12),'dograma',olc=1.);ku((-.6,y0-.045,.55+1.0),(.84,.03,2.0),kapi,olc=1.4);[ku((-.6+s*.19,y0-.064,.55+z9),(.27,.012,h9),kapi,olc=1.) for s in(-1,1) for z9,h9 in((.42,.56),(1.02,.40),(1.62,.50))];tor((-.27,y0-.06,1.53),(0,-1,0),[(0,.012),(.03,.012),(.032,.028),(.055,.026),(.066,0)],'celik',10);pen9(1.15,.55+1.45,.8,1.1,y0,-1);pen9(-1.9 if wx>5.6 else 2.1,.55+1.45,.7,1.1,y0,-1) if wx>5.6 else None
    for s,x in((1,x1),(-1,x0)): ku((x+s*.02,-.4,.55+1.45),(.03,.96,1.26),'dograma',olc=1.);ku((x+s*.034,-.4,.55+1.45),(.012,.8,1.1),'koyu',pah=0.);ku((x+s*.044,-.4,.55+1.45),(.02,.8,.035),'dograma',olc=1.)
    # sundurma
    ku((0,y0-.85,.46),(wx*.8,1.7,.08),'eski',olc=1.4);[ku((s*wx*.37,y0-1.6,.55+1.0),(.10,.10,2.2),'eski',olc=1.4) for s in(-1,1)];cati9(-wx*.43,wx*.43,y0-1.95,2.62,y0,3.12,'oluk');[ku((-.6,y0-1.85-.28*k,.34-.17*k),(1.1,.28,.05),'eski',olc=1.4) for k in range(2)];[[ku((-.6+s*.50,y0-1.85-.28*k,.145-.085*k),(.05,.27,.36-.17*k),'eski',olc=1.4) for k in range(2)] for s in(-1,1)]
    tor((wx*.28,.6,4.0),(0,0,1),[(0,.11),(.75,.11),(.751,.15),(.80,.15),(.81,0)],'pas',12)
def koyev(ad,X,Y_,yon,fn):      # yon: ön yüzün baktığı dünya yönü (derece, 0 doğu, 90 güney)
    x,y=L(X,Y_);z=min(kot(x+a,y+b) for a in(-3,3) for b in(-3,3));a=math.radians(yon);dx,dy=-math.cos(a),math.sin(a);yer(fn,x,y,z,math.atan2(dy,dx)+math.pi/2)
def koltuk(): ku((0,0,.42),(.55,.52,.05),'eski',olc=1.4);[boru([(a*.25,b*.24,0),(a*.25,b*.24,.42 if b<0 else 1.0)],.018,'eski',6) for a in(-1,1) for b in(-1,1)];[ku((0,.24,.60+.14*k),(.5,.02,.08),'eski',olc=1.) for k in range(3)]
koyev('A',-478.,-898.,270.,lambda:(ev9('A',6.2,5.0,'boyaA','bezk'),yer(koltuk,1.6,-3.4,.50,.2)));x,y=L(-489.,-896.);tor((x,y,kot(x,y)),(0,0,1),[(0,1.0),(.02,1.02),(1.7,1.02),(2.0,.9),(2.35,.1),(2.36,0)],'oluk',24)      # yağmur suyu sarnıcı
yaz('CvKomsuA')
def romork(): ku((0,0,.78),(1.7,3.4,.08),'eski',olc=1.4);[ku((s*.85,0,1.02),(.04,3.4,.40),'eski',olc=1.4) for s in(-1,1)];ku((0,1.7,1.02),(1.7,.04,.40),'eski',olc=1.4);[tor((s*.98,.4,.38),(s,0,0),[(-.08,.0),(-.08,.36),(.08,.36),(.081,.18),(.05,0)],'koyu',20) for s in(-1,1)];boru([(0,-1.7,.70),(0,-3.1,.42)],.04,'pas',8);[tor((rg.uniform(-.7,.7),rg.uniform(-1.5,1.5),.80),(0,0,1),[(0,0),(.001,.18),(.26,.22),(.27,.20),(.18,.19),(.1801,0,'kum')],'eski',12) for _ in range(6)]
koyev('B',-318.,-1052.,180.,lambda:ev9('B',5.4,4.6,'boyaB','yaprak'));yer(romork,*L(-326.,-1039.),kot(*L(-326.,-1039.)),.4);yaz('CvKomsuB')
def sandal():      # ters çevrilmiş sandal, iki sehpa üstünde: tekne kesitleri
    Q=[]
    for t in np.linspace(-1,1,13): w9=.68*(1-abs(t)**2.6)+.02;h9=.52*(1-.35*abs(t)**3);Q.append([(w9*math.cos(a)*(1 if 1 else 0),t*2.2,.62+h9*math.sin(a)**.8) for a in np.linspace(0,math.pi,11)])
    for A9,B9 in zip(Q,Q[1:]):
        for j in range(10): P=[A9[j],B9[j],B9[j+1],A9[j+1]];uv=[bol('mavibez',.1,.1+.08*j),bol('mavibez',.9,.1+.08*j),bol('mavibez',.9,.18+.08*j),bol('mavibez',.1,.18+.08*j)];q(P,uv);q(P[::-1],uv[::-1])
    boru([(0,-2.15,.70),(0,-1.4,1.12),(0,0,1.18),(0,1.4,1.12),(0,2.15,.70)],.03,'eski',6)
    for y in(-1.2,1.2): ku((0,y,.60),(1.5,.09,.09),'eski',olc=1.4);[boru([(s*.55,y-.25*b,0),(s*.55,y,.58)],.03,'eski',6) for s in(-1,1) for b in(-1,1)]
def ag():      # ağ askısı: iki direk, bir sırık, sarkan ağ
    [boru([(s*2.,0,-.4),(s*2.,0,2.1)],.05,'eski',8) for s in(-1,1)];boru([(-2.2,0,2.08),(2.2,0,2.08)],.035,'eski',7)
    for k in range(34): x=-1.9+3.8*k/33;boru([(x,.03*math.sin(k),2.06),(x+.10*math.sin(k*1.7),.10*math.sin(k*.9),1.2),(x+.16*math.sin(k*2.3),.16*math.sin(k*.6),.45+.15*math.sin(k*.8))],.0035,'koyu',3)
    for j in range(9): boru([(-1.9+3.8*t,.08*math.sin(9*t+j),2.0-.17*j-.10*math.sin(5*t+j)) for t in np.linspace(0,1,14)],.003,'koyu',3)
    [tor((-1.7+.55*k,.1,.42),(1,0,0),[(0,0),(.01,.05),(.09,.05),(.10,0)],'kum',8) for k in range(7)]
koyev('C',-391.,-1170.,0.,lambda:ev9('C',5.2,4.6,'boyaC','mavibez'));yer(sandal,*L(-380.,-1182.),kot(*L(-380.,-1182.)),.7);yer(ag,*L(-378.,-1157.),kot(*L(-378.,-1157.)),1.2);yaz('CvKomsuC')
# ---- verandanın sineklik teli: çerçevelerin arası; ince tel, uzaktan yalnız bir gölgedir
T1=[(0,1),(1,1),(1,0),(0,0)]
for a,b in zip(DX,DX[1:]):
    for z0,z1 in((.06,.79),(.85,2.12)):
        if a<0<b: continue
        q([(a+.04,PYD+.05,z0),(b-.04,PYD+.05,z0),(b-.04,PYD+.05,z1),(a+.04,PYD+.05,z1)],T1)
for s in(-1,1):
    x=s*(PX-.05)
    for y0_,y1_ in((PYD+.09,-4.89),(-4.81,Y0-.02)): [q([(x,y0_,z0),(x,y1_,z0),(x,y1_,z1),(x,y0_,z1)],T1) for z0,z1 in((.06,.79),(.85,2.12))]
yaz('CvTel')
kmi={k:v for k,v in json.load(open(K+'komsu.json')).items()};[kmi.setdefault(k,[]) for k in('CvKomsuA','CvKomsuB','CvKomsuC','CvDirek')];json.dump(kmi,open(K+'komsu.json','w'))
json.dump(dict(direk=[[x,y] for x,y,_ in DR],komsu=[[-478,-898],[-318,-1052],[-391,-1170]]),open(K+'yol.json','w'))
