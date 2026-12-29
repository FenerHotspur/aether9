# a9_cv_dis.py'nin ikinci yarısı: kulübe, kümes, bostan, tulumba, yol kenarı (resim 04, 05, 07, 08)
import json
def kutev(cx,cy,wx,wy,h0,rz,ad,bw,bh,zb,D_o=(),D_a=(),D_s=(),ic='boz'):      # beşik çatılı ahşap yapı: mahya y boyunca; ön -y
    L=wx;ust=lambda x:h0+(rz-h0)*(1-abs(x-L/2)/(L/2));dz_=lambda x:h0;x0,x1,y0,y1=cx-wx/2,cx+wx/2,cy-wy/2,cy+wy/2;t=.05
    n=len(V);duv9((x0,y0),(1,0),wx,0.,ust,(ad,ad),bw,bh,D_o);duv9((x1,y1),(-1,0),wx,0.,ust,(ad,ad),bw,bh,D_a);duv9((x1,y0),(0,1),wy,0.,dz_,(ad,ad),bw,bh,D_s);duv9((x0,y1),(0,-1),wy,0.,dz_,(ad,ad),bw,bh,())
    duv9((x1-t,y0+t),(-1,0),wx-2*t,0.,lambda x:ust(x+t)-.03,(ic,ic),bw,bh,ters(D_o,wx-0*t) if D_o else ());duv9((x0+t,y1-t),(1,0),wx-2*t,0.,lambda x:ust(x+t)-.03,(ic,ic),bw,bh,ters(D_a,wx) if D_a else ());duv9((x1-t,y1-t),(0,-1),wy-2*t,0.,dz_,(ic,ic),bw,bh,ters(D_s,wy) if D_s else ());duv9((x0+t,y0+t),(0,1),wy-2*t,0.,dz_,(ic,ic),bw,bh,())
    V[n:]=[(a,b,c+zb) for a,b,c in V[n:]]
    s9=(rz-h0)/(wx/2)
    for s in(-1,1):
        n=len(V);cati9(-wy/2-.30,wy/2+.30,-(wx/2+.32),h0-.32*s9+.05,0,rz+.05,'oluk');M=don(-s*math.pi/2);V[n:]=[tuple(M@np.array(p)+np.array((cx,cy,zb))) for p in V[n:]]
    boru([(cx,y0-.3,zb+rz+.06),(cx,y1+.3,zb+rz+.06)],.05,'pas',8)
    for x in(x0,x1):
        for y in(y0,y1): ku((x,y,zb+h0/2),(.13,.13,h0),'eski',olc=1.4)
    return x0,x1,y0,y1
# ---- kulübe: 5,2 x 4,9 m, kapısı eve bakar
BX9,BY9=15.5,5.0;ZB=max(kot(BX9+a,BY9+b) for a in(-2.6,2.6) for b in(-2.4,2.4))+.04;DK=(1.35,3.85)
x0,x1,y0,y1=kutev(BX9,BY9,5.2,4.9,2.85,4.75,'boz',2.9,2.54,ZB,D_o=((*DK,-.01,2.40),(2.25,2.95,3.05,3.90)),D_s=((3.2,4.2,1.95,2.45),))
[ku((BX9,y,ZB-.15),(5.2,.14,.32),'eski',olc=1.4) for y in(y0,y1)];[ku((x,BY9,ZB-.15),(.14,4.9,.32),'eski',olc=1.4) for x in(x0,x1)];ku((BX9,BY9,ZB-.03),(5.05,4.75,.05),'toprak',olc=1.6)
for a in DK: ku((x0+a,y0-.02,ZB+1.2),(.12,.08,2.44),'eski',olc=1.4)
ku((x0+sum(DK)/2,y0-.02,ZB+2.46),(DK[1]-DK[0]+.2,.08,.13),'eski',olc=1.4);[ku((x0+x,y0-.02,ZB+3.47),(.08,.06,.95),'eski',olc=1.) for x in(2.21,2.99)];[ku((x0+2.6,y0-.02,ZB+z),(.86,.06,.08),'eski',olc=1.) for z in(3.01,3.94)]
for s in(-1,1): L=math.hypot(2.92,2.92*1.9/2.6);[ku((BX9+s*1.46,y+t*.32,ZB+3.80-.10),(L,.05,.14),'eski',don(s*math.atan(1.9/2.6),1),olc=1.4) for y,t in((y0,-1),(y1,1))]
# içi: raf, saman balyaları, el arabası, aletler, yem çuvalı, sandıklar
ku((x1-.32,BY9+.6,ZB+1.0),(.42,2.2,.04),'eski',olc=1.4);ku((x1-.32,BY9+.6,ZB+1.6),(.42,2.2,.04),'eski',olc=1.4);[tor((x1-.32,BY9-.2+.32*k9,ZB+1.02),(0,0,1),[(0,0),(.001,.07),(.15+.03*(k9%3),.07),(.16+.03*(k9%3),.0)],('kirmizi','celik','pas','koyu','celik')[k9%5],14) for k9 in range(6)]
for x,y,z,a in((x0+.65,y1-.55,.22,0),(x0+.70,y1-1.05,.22,.05),(x0+.66,y1-.75,.66,.1)): ku((x,y,ZB+z),(.95,.46,.43),'kum',don(a),.03,olc=.9);[ku((x+t*.25,y,ZB+z),(.012,.468,.438),'eski',don(a)) for t in(-1,1)]
def arab():      # tahta el arabası (05)
    tor((-.03,-.86,.26),(1,0,0),[(0,.24),(0.,.26),(.05,.26),(.05,.235),(0,.235)],'pas',24);[boru([(-.005,-.86,.26),(-.005,-.86+.24*math.cos(a),.26+.24*math.sin(a))],.008,'pas',5) for a in np.arange(8)*math.pi/4]
    for s in(-1,1): boru([(s*.07,-.86,.26),(s*.20,-.3,.40),(s*.28,.9,.60)],.024,'eski',7);boru([(s*.24,.35,.50),(s*.27,.42,.0)],.024,'eski',7);ku((s*.25,0,.60),(.025,.95,.30),'eski',don(-s*.25,1),olc=1.)
    ku((0,0,.47),(.44,.95,.025),'eski',olc=1.);ku((0,-.46,.60),(.52,.025,.30),'eski',olc=1.);ku((0,.46,.60),(.52,.025,.26),'eski',olc=1.)
yer(arab,BX9+.9,BY9+1.4,ZB,2.6)
def sap(L=1.25,ad='eski'): boru([(0,0,0),(0,0,L)],.016,ad,7)
def capa(): sap();boru([(0,0,1.25),(0,-.03,1.33),(0,-.10,1.35)],.010,'pas',6);ku((0,-.13,1.28),(.15,.008,.16),'pas',don(.2,0))
def tirm(): sap();ku((0,0,1.27),(.38,.02,.022),'pas');[boru([(-.17+.043*k9,0,1.27),(-.17+.043*k9,-.05,1.20)],.005,'pas',5) for k9 in range(9)]
def kurek(): sap(1.05);ku((0,-.0,1.22),(.21,.012,.29),'pas',don(.08,0));boru([(-.05,0,-.02),(.05,0,-.02)],.014,'eski',6)
def dirg(): sap(1.2);[boru([(0,0,1.20),(.06*k9,0,1.28),(.07*k9,-.03,1.58)],.006,'pas',5) for k9 in(-1.2,0,1.2)]
for k9,f in enumerate((capa,tirm,dirg)): yer(f,x0+.18,BY9-1.4+.35*k9,ZB,0.,don(math.pi/2)@don(-.12,0))
yaz('CvKulube')
# ---- kümes (04): ayaklı ahşap kutu, eğik oluklu dam, telli avlu; folluk yanda. Ön açık: tavuklar girer çıkar
CX9,CY9=-13.5,4.5;ZC=kot(CX9,CY9)
def kumes():
    w9,d9,hh=2.0,1.45,.62
    for x in(-w9/2,w9/2):
        for y in(-d9/2,d9/2): ku((x,y,1.05-.15),(.09,.09,2.3 if y<0 else 2.0),'eski',olc=1.4)
    ku((0,0,hh),(w9,d9,.06),'eski',olc=1.4);ust=lambda x:2.05;bo=((-.18+w9/2,.18+w9/2,hh+.03,hh+.55),(w9/2-.38,w9/2+.38,1.62,1.88))
    duv9((-w9/2,-d9/2),(1,0),w9,hh,ust,('bozdik','bozdik'),2.1,1.27,bo);duv9((w9/2,d9/2),(-1,0),w9,hh,lambda x:1.78,('bozdik','bozdik'),2.1,1.27,());duv9((w9/2,-d9/2),(0,1),d9,hh,lambda x:2.05-.27*x/d9,('bozdik','bozdik'),2.1,1.27,());duv9((-w9/2,d9/2),(0,-1),d9,hh,lambda x:1.78+.27*x/d9,('bozdik','bozdik'),2.1,1.27,())
    duv9((w9/2-.03,-d9/2+.03),(-1,0),w9-.06,hh,ust,('bozdik','bozdik'),2.1,1.27,ters(bo,w9));duv9((-w9/2+.03,d9/2-.03),(1,0),w9-.06,hh,lambda x:1.78,('bozdik','bozdik'),2.1,1.27,())
    n=len(V);cati9(-w9/2-.22,w9/2+.22,d9/2+.22,1.76,-d9/2-.28,2.12,'oluk');[ku((x,-d9/2-.02,hh+.29),(.05,.05,.56),'eski',olc=1.) for x in(-.205,.205)];ku((0,-d9/2-.42,.32),(.34,1.02,.025),'eski',don(math.atan2(.60,.85),0),olc=1.);[ku((0,-d9/2-.08-.13*k9,.60-.092*k9),(.34,.02,.03),'eski',don(math.atan2(.60,.85),0)) for k9 in range(7)]
    ku((-w9/2-.20,.05,hh+.28),(.40,.95,.46),'boz',olc=1.6);n=len(V);cati9(-.55,.55,-.52,hh+.50,0,hh+.70,'oluk');M=don(-math.pi/2);V[n:]=[tuple(M@np.array(p)+np.array((-w9/2+.02,.05,0))) for p in V[n:]]
    ku((0,-.0,hh+.08),(w9-.1,d9-.1,.05),'kum',olc=1.);boru([(-w9/2+.05,.35,1.12),(w9/2-.05,.35,1.12)],.022,'eski',7)
yer(kumes,CX9,CY9,ZC,0.)
# telli avlu: 5 x 4 m, 1,5 m yüksek; tel örgü altıgen (geometri 6 cm'lik baklava: yakından tel, uzaktan ince dokudur)
RX0,RX1,RY0,RY1=CX9-1.0,CX9+3.8,CY9-5.0,CY9-.72;HT=1.45
def tel9(a,b,za,zb):      # iki direk arası baklava tel
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);u=(b-a)/L;m=.105;n=np.array((-u[1],u[0]))*.0012
    for s in(-1,1):
        for k9 in range(int((L+HT)/m)+1):
            x=k9*m-(HT if s>0 else 0);p0=[x,0.];p1=[x+HT,HT] if s>0 else None
            if s<0: p0=[k9*m,0.];p1=[k9*m-HT,HT]
            (xa,ya),(xb,yb)=p0,p1;t0,t1=0.,1.;d=xb-xa
            for lim,sg in((0.,1),(L,-1)):
                A9,B9=(xa-lim)*sg,(xb-lim)*sg
                if A9<0 and B9<0: t1=-1
                elif A9<0: t0=max(t0,-A9/(B9-A9))
                elif B9<0: t1=min(t1,A9/(A9-B9))
            if t1-t0<.02: continue
            P=[a+u*(xa+d*t) for t in(t0,t1)];Z=[ (za+(zb-za)*((xa+d*t)/L)+HT*t) for t in(t0,t1)];w9=.0016;nn=np.array((-u[1],u[0],0))
            q([(*P[0],Z[0]-w9),(*P[1],Z[1]-w9),(*P[1],Z[1]+w9),(*P[0],Z[0]+w9)],[bol('celik',*t) for t in T4]);q([(*P[0],Z[0]+w9),(*P[1],Z[1]+w9),(*P[1],Z[1]-w9),(*P[0],Z[0]-w9)],[bol('celik',*t) for t in T4])
GP=(RX1,RY0+.4,RY0+1.35)      # avlu kapısı sağ yanda, eve bakar... boşluk açık durur
SG=[((RX0,RY1),(RX0,RY0)),((RX0,RY0),((RX0+RX1)/2,RY0)),(((RX0+RX1)/2,RY0),(RX1,RY0)),((RX1,RY0),(RX1,GP[1])),((RX1,GP[2]),(RX1,RY1)),((RX1,RY1),(CX9+1.0,RY1))]
DD_=set()
for a,b in SG:
    za,zb=kot(*a),kot(*b);tel9(a,b,za+.02,zb+.02)
    for p,z in((a,za),(b,zb)):
        if p in DD_: continue
        DD_.add(p);ku((*p,z+.60),(.085,.085,1.9),'eski',olc=1.4)
    for h9 in(.06,HT+.02): c=((a[0]+b[0])/2,(a[1]+b[1])/2);L=math.hypot(b[0]-a[0],b[1]-a[1]);ku((*c,(za+zb)/2+h9),(L,.045,.07),'eski',don(math.atan2(b[1]-a[1],b[0]-a[0]))@don(-math.atan2(zb-za,L),1),olc=1.4)
tor((CX9+2.6,RY0+1.6,kot(CX9+2.6,RY0+1.6)),(0,0,1),[(0,0),(.001,.20),(.05,.21),(.052,.18),(.012,.17),(.0121,0,'koyu')],'celik',20);yaz('CvKumes')
# ---- bostan, tulumba, çamaşır ipi, çit, posta kutusu, direk: hepsi ölçülmüş zemine oturur
GX0,GX1,GY0,GY1=-19.5,-9.5,-17.,-6.5
for r in range(6):      # toprak sırtlar: 1,7 m arayla
    y=GY0+.9+1.7*r;n9=14
    for k9 in range(n9):
        xa,xb=GX0+(GX1-GX0)*k9/n9,GX0+(GX1-GX0)*(k9+1)/n9;za,zb=kot(xa,y),kot(xb,y);S=((-.70,-.12),(-.30,.13),(.0,.17),(.30,.13),(.70,-.12))
        for (d0,h0),(d1,h1) in zip(S,S[1:]): q([(xa,y+d0,za+h0),(xb,y+d0,zb+h0),(xb,y+d1,zb+h1),(xa,y+d1,za+h1)],[bol('toprak',(k9%2)/2,.5+d0*.7),bol('toprak',(k9%2+1)/2,.5+d0*.7),bol('toprak',(k9%2+1)/2,.5+d1*.7),bol('toprak',(k9%2)/2,.5+d1*.7)])
PMX,PMY=5.2,7.4;zp=kot(PMX,PMY);ku((PMX,PMY,zp+.05),(.75,.75,.24),'beton',olc=1.)
def tulumba():      # dökme demir el tulumbası (05); kolu ayrı parça, oyunda çalışır
    tor((0,0,.17),(0,0,1),[(0,.0),(.001,.15),(.022,.15),(.030,.08),(.05,.075),(.09,.085),(.12,.055),(.16,.055),(.18,.075),(.20,.075),(.22,.055),(.56,.055),(.58,.078),(.78,.082),(.80,.11),(.825,.11),(.826,.02),(.90,.018)],'koyu',22);[boru([(.12*math.cos(a),.12*math.sin(a),.18),(.055*math.cos(a),.055*math.sin(a),.29)],.014,'koyu',6) for a in np.arange(4)*1.57+.4];boru([(0,-.06,.83),(0,-.16,.86),(0,-.23,.84),(0,-.26,.74)],.036,'koyu',12);boru([(0,.07,.96),(0,.13,1.05),(0,.12,1.14)],.020,'koyu',8)
# tulumba ve kova artık ayrı, yakından yapılmış modeller (Tools/a9_cv_alet.py, 29 Aralık): A9Farmhouse yerine koyar
def kova(): tor((0,0,0),(0,0,1),[(0,0),(.001,.105),(.27,.15),(.28,.158),(.281,.146),(.02,.10),(.0201,0)],'celik',24)
for x,y in((8.6,9.),(8.6,15.)): z=kot(x,y);boru([(x,y,z-.4),(x,y,z+2.05)],.05,'eski',8);ku((x,y,z+1.95),(1.1,.07,.07),'eski',olc=1.)
for dx in(-.45,0.,.45): boru([(8.6+dx,9.+t*6.,kot(8.6,9.+t*6)*1.+1.98-.28*math.sin(t*math.pi)) for t in np.linspace(0,1,9)],.003,'celik',4)
for k9,(t0,w9,h9,ad) in enumerate(((.14,1.5,1.15,'aski'),(.46,.55,.62,'mavibez'),(.60,.55,.62,'bezk'),(.74,.9,.5,'aski'))):      # çamaşır: sahibinin iki gömleği ve bir çarşaf
    n=8;f=lambda s:9.+6.*(t0+s*w9/6.);zz9=lambda y:kot(8.6,y)+1.97-.28*math.sin((y-9.)/6.*math.pi)
    for a in range(n):
        s0,s1=a/n,(a+1)/n;P=[(8.6+.03*math.sin(a*1.3+k9),f(s0),zz9(f(s0))-h9),(8.6+.03*math.sin((a+1)*1.3+k9),f(s1),zz9(f(s1))-h9),(8.6,f(s1),zz9(f(s1))),(8.6,f(s0),zz9(f(s0)))];q(P,[bol(ad,*t) for t in T4]);q([(p[0]-.006,p[1],p[2]) for p in P][::-1],[bol(ad,*t) for t in T4][::-1])
# yol ağzı: y -124; dikenli tel çit iki yanda, tahta kapı açık durur, posta kutusu ve gazete borusu
RYL=-122.;LX9=3.
def direk9(x,y,h9=1.35): z=kot(x,y);boru([(x,y,z-.4),(x,y,z+h9)],.062,'eski',8);return z
for s in(-1,1):
    X_=[LX9+s*(2.1+3.2*k9) for k9 in range(11)];Z_=[direk9(x,RYL) for x in X_]
    for (xa,za),(xb,zb) in zip(zip(X_,Z_),list(zip(X_,Z_))[1:]):
        for h9 in(.35,.65,.95,1.22): P=[(xa+(xb-xa)*t,RYL-.066,za+(zb-za)*t+h9-.05*math.sin(t*math.pi)) for t in(0,.33,.67,1)];boru(P,.0028,'pas',4);[ (boru([(x-.02,RYL-.066,z-.02),(x+.02,RYL-.066,z+.02)],.0018,'pas',3),boru([(x-.02,RYL-.05,z+.02),(x+.02,RYL-.08,z-.02)],.0018,'pas',3)) for t in np.linspace(.08,.92,8) for x,z in((xa+(xb-xa)*t,za+(zb-za)*t+h9-.05*math.sin(t*math.pi)),)]
def ckapi(): [ku((1.75,0,z),(3.4,.028,.13),'eski',olc=1.4) for z in(.25,.52,.79,1.06,1.33)];[ku((x,.03,.79),(.13,.03,1.24),'eski',olc=1.4) for x in(.12,3.38)];ku((1.75,.03,.79),(3.45,.028,.11),'eski',don(-.32,1),olc=1.4);[ku((.25,-.02,z),(.55,.012,.05),'pas') for z in(.30,1.30)]
yer(ckapi,LX9-2.02,RYL+.02,kot(LX9-2.,RYL+1.),1.42)
MXB,MYB=LX9+3.4,RYL-3.4;zm=kot(MXB,MYB)      # direği artık kutunun kendi parçasıdır (SM_PK_Direk): kamyon çarpınca birlikte devrilir
def posta():
    n9=9;P=[(-.085,0.)]+[(.085*-math.cos(a),.13+.085*math.sin(a)) for a in np.linspace(0,math.pi,n9)]+[(.085,0.)]
    for (x0_,z0),(x1_,z1) in zip(P,P[1:]): q([(x1_,-.24,z1),(x1_,.24,z1),(x0_,.24,z0),(x0_,-.24,z0)][::-1],[bol('celik',*t) for t in T4])
    q([(x,-.24,z) for x,z in P][::-1],[bol('celik',.5+x*4,.5-z*2) for x,z in P][::-1]);q([(x,.24,z) for x,z in P],[bol('celik',.5+x*4,.5-z*2) for x,z in P]);ku((.092,.10,.22),(.010,.018,.20),'kirmizi');ku((.092,.075,.30),(.010,.07,.05),'kirmizi')
# kutunun kendisi artık çalışan bir eşyadır (A9Mailbox, Tools/a9_pk_kutu.py); burada yalnız direği ve tablası kalır
# elektrik ve telefon direği: evin yanında, yolda; aralarında iki tel
DR=[(-8.,-118.),(-8.,-62.),(-7.,-8.)];TP=[]
for x,y in DR:
    z=kot(x,y);boru([(x,y,z-.6),(x,y,z+7.2)],.13,'eski',10);ku((x,y,z+6.8),(2.0,.10,.12),'eski',olc=1.4);[boru([(x+s*.55,y,z+6.8),(x,y,z+6.2)],.018,'pas',5) for s in(-1,1)]
    for dx in(-.8,-.4,.4,.8): tor((x+dx,y,z+6.86),(0,0,1),[(0,.012),(.05,.012),(.051,.04),(.09,.042),(.10,.026),(.13,.034),(.16,.012),(.161,0)],'celik',12)
    TP.append((x,y,z+7.0))
for a,b in zip(TP,TP[1:]):
    for dx in(-.8,.8): boru([(a[0]+dx+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-1.1*4*t*(1-t)) for t in np.linspace(0,1,13)],.007,'koyu',4)
a=TP[-1];boru([(a[0]+.8+(5.2-a[0]-.8)*t,a[1]+(-3.2-a[1])*t,a[2]+(3.0-a[2])*t-.35*4*t*(1-t)) for t in np.linspace(0,1,9)],.007,'koyu',4)
yaz('CvBahce')
# oyunun sahneye ayrı koyacağı parçalar: tulumba kolu (menteşe sıfırda), yem kovası, gazete
boru([(0,0,0),(0,.10,.05),(0,.20,-.02),(0,.27,-.20),(0,.31,-.42),(0,.36,-.50)],.018,'koyu',9);boru([(0,0,0),(0,-.12,.0)],.012,'koyu',7);boru([(0,-.12,.0),(0,-.12,-.22)],.008,'celik',6);yaz('CvTulumbaKol')
kova();tor((0,0,.17),(0,0,1),[(0,.128),(.02,.09),(.03,0)],'kum',18);yaz('CvYemKova')
yer=lambda *a,**k:None
json.dump(dict(tulumba=[PMX,PMY,zp],kova=[PMX,PMY-.27,zp+.17],bostan=[GX0,GX1,GY0,GY1],kumes=[RX0,RX1,RY0,RY1,CX9,CY9],posta=[MXB,MYB,zm+1.055],yolagzi=[LX9,RYL],kulube=[BX9,BY9,ZB]),open(K+'avlu.json','w'))
json.dump({'CvEv':['CvBahce'],'CvKulube':['CvBahce'],'CvKumes':['CvBahce'],'CvBahce':['CvEv','CvKulube','CvKumes'],'CvKapi':[],'CvKapiArka':[],'CvTelKapi':[]},open(K+'komsu.json','w'))
json.dump({'Ciftlik':dict(klasor='Ciftlik',doku='T_FL_Cv',dis=['CvEv','CvKulube','CvKumes','CvBahce','CvDirek','CvKomsuA','CvKomsuB','CvKomsuC','CvKapi'],ic='CV',sinif='A9Farmhouse',kapi=dict(model='CvKapi',m=[KO[0],Y0+.06,0.],aci=-100.),x=YX,y=YY,z=YZ,yaw=180.,cam='CvCam',yansi=dict(kutu=[-5.1,-3.55,0.,5.1,3.55,2.6],yer=[-1.2,-1.9,1.5],kabart=.8,mat=.35))},open(K+'yer.json','w'),indent=1)
