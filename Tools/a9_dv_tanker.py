# Yakıt tankeri (sahibin tanker ve vinç paketi 01) -> Paket/Dis/SM_DV_Tanker.fbx + T_DV_Tanker.png.  python3 Tools/a9_dv_tanker.py
# Yöntem vagonla aynı: kamera 18 noktadan çözüldü (sapma çoğunda 4 pikselin altında), gövde ölçülerle kuruldu, doku aynı kameradan geri yansıtıldı. +X ön, +Y aracın solu, metre, ön dingil x=0. Dingil arası 4,17 m.
# Gerçek marka ve amblemler silindi, yerine üssün kendi yazıları geldi.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
KAM=(6878.383343,2.332254,-0.031993,0.000471,10.566678,-13.273534,1.834929)
def proj(X):
    f,yaw,pit,rol,*c=KAM;cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);fw=np.array((cy*cp,sy*cp,sp));r=np.array((sy,-cy,0.));u=np.cross(r,fw);a=np.cos(rol)*r+np.sin(rol)*u;b=-np.sin(rol)*r+np.cos(rol)*u;d=np.asarray(X,float)-c;w=d@fw;return np.stack([1288+f*(d@a)/w,724.5-f*(d@b)/w],-1)
S=cv2.imread(G_+'42_tanker.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(196,204,206,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
def doldur(t,bg,ss=(4,12,40,110)):
    k=(~bg).astype('f');f=t.copy();bos=bg.copy()
    for s in ss:
        a=cv2.GaussianBlur(t*k[...,None],(0,0),s);b=cv2.GaussianBlur(k,(0,0),s)[...,None];d=a/(b+1e-5);m=bos&(b[...,0]>.04);f[m]=d[m];bos&=~m
    return f
t=S.astype('f');h,w=t.shape[:2];m=np.zeros((h,w),'uint8')
for P in([(1190,745),(1200,690),(1240,655),(1290,642),(1335,655),(1375,655),(1375,672),(1350,715),(1350,770),(1320,820),(1285,838),(1235,832),(1220,830),(1200,790)],[(1334,812),(1428,812),(1428,842),(1334,842)],       # kapı
 [(280,500),(965,500),(965,565),(280,565)],[(950,610),(985,565),(1022,608),(985,655)],[(240,580),(300,580),(300,634),(240,634)],                       # tank yazısı, levha
 [(2010,624),(2320,624),(2320,656),(2010,656)],[(1725,642),(1790,642),(1790,672),(1725,672)],[(2310,935),(2410,935),(2410,975),(2310,975)],               # marka, plaka
 [(1526,290),(1537,290),(1542,585),(1552,602),(1524,602),(1530,585)]): cv2.fillPoly(m,[np.int32(P)],1)                                                     # anten
t=doldur(t,cv2.dilate(m,np.ones((5,5)))>0);t[m>0]+=(gur(h,w,2,6)+gur(h,w,14,30))[m>0]
# kapı camı: resimdeki ayna silinir, ayna ayrı modeldir
c=np.zeros((h,w),'uint8');cv2.fillPoly(c,[np.int32([(1219,588),(1244,434),(1258,418),(1400,413),(1428,588)])],1);y=np.linspace(0,1,h)[:,None,None];g=np.float32([(92,86,80)])*(1.55-1.6*(np.arange(h)[:,None,None]-410)/400)+gur(h,w,30,60);t[c>0]=(np.broadcast_to(g,t.shape))[c>0]
for a,b in(((1330,413),(1372,588)),((1400,413),(1428,588))): cv2.line(t,a,b,(50,52,54),7,cv2.LINE_AA)
v=np.zeros((h,w),'uint8');cv2.fillPoly(v,[np.int32([(1255,588),(1425,588),(1425,625),(1255,625)])],1);t[v>0]=(np.float32((206,212,214))+gur(h,w,8,20))[v>0]
bg=((t.max(2)-t.min(2)<9)&(t.mean(2)>205)).astype('uint8');bg=cv2.morphologyEx(bg,cv2.MORPH_OPEN,np.ones((7,7)));ff=bg.copy();n_,Lb,st,_=cv2.connectedComponentsWithStats(ff);B_=set(np.unique(np.r_[Lb[0],Lb[-1],Lb[:,0],Lb[:,-1]]))-{0};dis=np.isin(Lb,list(B_));dis=cv2.dilate(dis.astype('uint8'),np.ones((5,5)))>0
OX,OY,SK=160,260,.86;t=t[OY:OY+1050,OX:OX+2290];koy('foto',cv2.resize(np.clip(doldur(t,dis[OY:OY+1050,OX:OX+2290]),0,255),None,fx=SK,fy=SK,interpolation=cv2.INTER_AREA),0,0,205);FW,FH=int(2290*SK),int(1050*SK)
def yazi(ad,W,H,x,y,L,z=(206,212,214)):
    im=Image.new('RGB',(W,H),z[::-1]);d=ImageDraw.Draw(im);[d.text(p,s,font=F_(b),fill=r,anchor='mm') for p,s,b,r in L];a=np.asarray(im)[:,:,::-1].astype('f');as_=cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype('f'),(0,0),1.6);k=(as_>.42)[...,None];koy(ad,np.where(k,np.float32(z),a)*(1+gur(H,W,9,.35)),x,y,215)
yazi('tankyazi',1400,120,0,FH+8,[((700,62),'FLAMMABLE  -  AVIATION FUEL  RP-1 / JP-4',74,(150,30,28))]);yazi('kapiyazi',420,200,1410,FH+8,[((210,50),'CAPE HALCYON',52,(30,58,96)),((210,110),'FUEL SERVICE',44,(30,58,96)),((210,162),'69-0412',46,(40,40,42))]);yazi('plaka',200,60,1840,FH+8,[((100,32),'CH 69-402',36,(30,40,60))])
im=Image.new('RGB',(128,128),(206,212,214)[::-1]);d=ImageDraw.Draw(im);d.polygon([(64,3),(125,64),(64,125),(3,64)],fill=(176,34,30),outline=(240,240,236));d.rectangle([22,48,106,80],fill=(238,238,232));d.text((64,64),'1223',font=F_(30),fill=(20,20,20),anchor='mm');koy('levha',np.asarray(im)[:,:,::-1],1840,FH+76)
for i,(ad,c) in enumerate(dict(beyaz=(214,212,204),koyu=(28,28,28),krom=(150,152,152),amber=(214,120,20),lastik=(38,37,36),cam=(60,72,78),pas=(96,74,58),gri=(120,122,120),kirmizi=(140,24,20)).items()): koy(ad,np.float32(c[::-1])*(1+gur(120,120,5,.35)),i*126,FH+230,90 if ad in('krom','cam') else 235)
cv2.imwrite(K+'T_DV_Tanker.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Tanker'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def fu(P): p=(proj(np.array(P,float))-(OX,OY))*SK;return [(min(max(a,1),FW-2)/2048,min(max(b,1),FH-2)/2048) for a,b in p]
def iki(P,ters=False,uv=None):                       # sağ yan resimden, sol yan onun aynası
    P=[tuple(p) for p in P];uv=uv or fu(P);R_=[(a,-b,c) for a,b,c in P];s=-1 if ters else 1;q(P[::s],uv[::s]);q(R_[::-s],uv[::-s])
def ag(G,**k):
    G=np.array(G,float)
    for i in range(G.shape[0]-1):
        for j in range(G.shape[1]-1): iki([G[i,j],G[i,j+1],G[i+1,j+1],G[i+1,j]],**k)
def ara(a,b,n): return [np.array(a,float)*(1-i/n)+np.array(b,float)*i/n for i in range(n+1)]
# kabin
R=[(.84,1.0,-1.62,-.65),(1.1,1.02,-1.65,-.65),(1.34,1.02,-1.66,-.64),(1.64,.965,-1.67,-.62),(2.08,.80,-1.62,-.90),(2.15,.76,-1.56,-.93)];ag([ara((b,-y,z),(o,-y,z),6)[::-1] for z,y,b,o in R],ters=True)
RT=[(2.15,.76,-1.56,-.93),(2.195,.62,-1.52,-.96),(2.215,.3,-1.50,-.98),(2.22,0,-1.50,-.98)];ag([ara((b,-y,z),(o,-y,z),4)[::-1] for z,y,b,o in RT],ters=True,uv=[bol('beyaz',.5,.5)]*4)
W=[(1.64,.965,-.62),(1.86,.885,-.76),(2.08,.80,-.90),(2.15,.76,-.93),(2.22,.5,-.98)]
for (z,y,x),(z2,y2,x2) in zip(W,W[1:]):
    a,b=ara((x,-y,z),(x,y,z),8),ara((x2,-y2,z2),(x2,y2,z2),8)
    for i in range(8): P=[a[i],a[i+1],b[i+1],b[i]];q(P,fu(P))
P=[(b,-y,z) for z,y,b,o in R+RT];q(P+[(a,-b,c) for a,b,c in P[::-1]],[bol('beyaz',.5,.5)]*len(P)*2)
q([(-1.675,-.62,1.68),(-1.63,-.52,2.02),(-1.63,.52,2.02),(-1.675,.62,1.68)][::-1],[bol('cam',.5,.5)]*4)
# ön çamurluk ve kaput
xs=np.linspace(-.65,.74,22);kem=lambda x:max(.84 if x>.5 or x<-.6 else .5,1.17*1-.0) if False else (.62+.565*math.sqrt(max(0,1-((x+.045)/.60)**2)) if abs(x+.045)<.60 else (.84 if x>.4 else .52))
ag([[(x,-(1.075 if abs(x+.045)<.6 else 1.055),kem(x)),(x,-1.07,max(kem(x)+.03,1.12)),(x,-1.055,1.31),(x,-1.04,1.385),(x,-.98,1.415)] for x in xs],ters=True)
def kap(x): f=(x+.65)/1.39;return [(x,-.98,1.415),(x,-.915+.0*f,1.50-.045*f),(x,-.88,1.615-.135*f),(x,-.60,1.655-.155*f),(x,-.25,1.668-.165*f),(x,0,1.67-.165*f)]
ag([kap(x) for x in np.linspace(-.65,.74,8)],ters=True)
for x,x2 in zip(xs,xs[1:]): iki([(x,-1.075,kem(x)),(x2,-1.075,kem(x2)),(x2,-.55,kem(x2)),(x,-.55,kem(x))],ters=True,uv=[bol('koyu',.5,.5)]*4)
q([(-.64,-1.0,.5),(-.64,1.0,.5),(-.64,1.0,1.4),(-.64,-1.0,1.4)],[bol('koyu',.5,.5)]*4)
# ön yüz: ızgara resimden
ZF=[(.84,1.05,.72),(1.0,1.06,.74),(1.2,1.06,.745),(1.36,1.055,.745),(1.415,.98,.74),(1.44,.93,.80),(1.505,.60,.76)]
for (z,y,x),(z2,y2,x2) in zip(ZF,ZF[1:]):
    a,b=ara((x,-y,z),(x,y,z),14),ara((x2,-y2,z2),(x2,y2,z2),14)
    for i in range(14): P=[a[i],a[i+1],b[i+1],b[i]];q(P,fu(P))
q([(.76,-.60,1.505),(.76,.60,1.505),(.74,.60,1.50),(.74,-.60,1.50)],[bol('beyaz',.5,.5)]*4)
for a,b in zip(ara((.80,-1.107,.635),(.80,1.107,.635),10),ara((.80,-1.107,.635),(.80,1.107,.635),10)[1:]): P=[a,b,b+(0,0,.19),a+(0,0,.19)];q(P,fu(P))
ku((.60,0,.73),(.39,2.21,.188),'beyaz',{0:None});q([(.804,.70,.665),(.804,1.05,.665),(.804,1.05,.795),(.804,.70,.795)],[bol('plaka',*v) for v in((0,1),(1,1),(1,0),(0,0))])
# basamak
for s in(-1,1): ku((-1.18,s*.93,.535),(1.04,.26,.035),'gri');ku((-1.18,s*.81,.69),(1.04,.03,.30),'beyaz')
# yazılar
def yap(ad,P):                                                   # P sağ yan: sol alt, sağ alt, sağ üst, sol üst (dışarıdan bakınca)
    u=[bol(ad,*v) for v in((0,1),(1,1),(1,0),(0,0))];q(P,u);a,b,c,d=[(x,-y,z) for x,y,z in P];q([b,a,d,c],u)
yap('kapiyazi',[(-1.50,-1.026,1.02),(-.86,-1.026,1.02),(-.86,-1.028,1.32),(-1.50,-1.028,1.32)])
# tank
ZC,HW,HH,N_=1.77,1.14,.52,2.2;sek=lambda a:(HW*math.copysign(abs(math.cos(a))**(2/N_),math.cos(a)),ZC+HH*math.copysign(abs(math.sin(a))**(2/N_),math.sin(a)))
an=np.linspace(-math.pi/2,math.pi/2,25);G=[[(x,-sek(a)[0],sek(a)[1]) for a in an] for x in np.linspace(-5.20,-1.95,14)];ag(G,ters=True)
def uc(x0,x1,on):
    Z=[(1,x0),(.94,x0+(x1-x0)*.55),(.80,x0+(x1-x0)*.85),(0,x1)];al=np.linspace(0,2*math.pi,49)
    for (r,x),(r2,x2) in zip(Z,Z[1:]):
        for a,b in zip(al,al[1:]):
            p=lambda r,x,a:(x,r*sek(a)[0],ZC+r*(sek(a)[1]-ZC));P=[p(r,x,a),p(r,x,b),p(r2,x2,b),p(r2,x2,a)];uv=fu([(c[0],-abs(c[1]),c[2]) for c in P]) if on and abs(P[0][1])>.75 and P[0][2]>1.45 else [bol('beyaz',.5,.5)]*4;q(P if on else P[::-1],uv if on else uv[::-1])
uc(-1.95,-1.76,True);uc(-5.20,-5.36,False)
L=lambda z:-(HW*(1-abs((z-ZC)/HH)**N_)**(1/N_)+.006)
for ad,x0,x1,z0,z1,n in(('tankyazi',-4.95,-2.35,1.68,1.92,8),('levha',-2.26,-1.97,1.47,1.76,8)):
    for i in range(n):
        a,b=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n;P=[(x0,L(a)-.004,a),(x1,L(a)-.004,a),(x1,L(b)-.004,b),(x0,L(b)-.004,b)];u=[bol(ad,*v) for v in((0,1-i/n),(1,1-i/n),(1,1-(i+1)/n),(0,1-(i+1)/n))];q(P,u);c,d,e,f=[(x,-y,z) for x,y,z in P];q([d,c,f,e],u)
for x in(-4.62,-3.90,-3.18,-2.46):                               # kaynak kuşakları
    for a,b in zip(an[4:],an[5:]): (y,z),(y2,z2)=sek(a),sek(b);k=1.006;iki([(x-.014,-y*k,z),(x+.014,-y*k,z),(x+.014,-y2*k,z2+.003),(x-.014,-y2*k,z2+.003)],uv=[bol('beyaz',.2,.9)]*4)
ku((-3.70,0,2.27),(3.30,1.0,.13),'beyaz')
for x in(-4.65,-2.50): bo((x,0,2.32),(x,0,2.39),.25,'beyaz',18);bo((x,0,2.39),(x,0,2.41),.27,'krom',18);ku((x,0,2.44),(.56,.05,.035),'krom');[bo((x+s*.27,0,2.36),(x+s*.27,0,2.47),.02,'krom',6) for s in(-1,1)]
for s in(-1,1):
    boru([(-5.15,s*.66,2.16),(-5.10,s*.66,2.31),(-2.25,s*.66,2.33),(-2.15,s*.66,2.19)],.022,'beyaz',8);[bo((x,s*.66,2.2),(x,s*.66,2.32),.016,'beyaz',6) for x in(-4.3,-3.6,-2.9)]
    boru([(-5.44,s*.24,.95),(-5.44,s*.24,2.42),(-5.36,s*.24,2.52),(-5.1,s*.24,2.52),(-5.02,s*.24,2.42),(-5.02,s*.24,2.3)],.02,'beyaz',8)
[bo((-5.44,-.24,z),(-5.44,.24,z),.014,'beyaz',6) for z in np.arange(1.05,2.35,.28)]
# kasa çerçevesi, dolap, arka çamurluk
for a,b in zip(ara((-5.25,-1.196,1.25),(-1.80,-1.196,1.25),8),ara((-5.25,-1.196,1.25),(-1.80,-1.196,1.25),8)[1:]): iki([a,b,b+(0,0,.17),a+(0,0,.17)])
q([(-5.25,-1.196,1.42),(-1.8,-1.196,1.42),(-1.8,1.196,1.42),(-5.25,1.196,1.42)],[bol('gri',.5,.5)]*4);q([(-5.25,-1.196,1.25),(-1.8,-1.196,1.25),(-1.8,1.196,1.25),(-5.25,1.196,1.25)][::-1],[bol('koyu',.5,.5)]*4);q([(-5.25,1.196,1.25),(-5.25,-1.196,1.25),(-5.25,-1.196,1.42),(-5.25,1.196,1.42)],[bol('beyaz',.5,.5)]*4);q([(-1.8,-1.196,1.25),(-1.8,1.196,1.25),(-1.8,1.196,1.42),(-1.8,-1.196,1.42)],[bol('beyaz',.5,.5)]*4)
xa=np.linspace(-3.42,-1.92,7);za=np.linspace(.54,1.25,5)
for i in range(6):
    for j in range(4): P=[(xa[i],-1.197,za[j]),(xa[i+1],-1.197,za[j]),(xa[i+1],-1.197,za[j+1]),(xa[i],-1.197,za[j+1])];q(P,fu(P))
yy=np.linspace(-1.197,-.55,4);[q(P,fu(P)) for a,b in zip(yy,yy[1:]) for P in([(-1.92,a,.54),(-1.92,b,.54),(-1.92,b,1.25),(-1.92,a,1.25)],)]
q([(-3.42,-.55,.54),(-3.42,-1.197,.54),(-3.42,-1.197,1.25),(-3.42,-.55,1.25)],[bol('beyaz',.5,.5)]*4);q([(-3.42,-1.197,.54),(-1.92,-1.197,.54),(-1.92,-.55,.54),(-3.42,-.55,.54)][::-1],[bol('koyu',.5,.5)]*4)
ku((-2.67,.873,.895),(1.5,.647,.71),'beyaz')
for x in(-3.04,-2.30): ku((x,1.202,.895),(.70,.012,.62),'beyaz');ku((x+.22,1.215,.90),(.05,.02,.10),'krom')
ka=lambda r,a:(-4.12+r*math.cos(a),.56+r*math.sin(a));al=np.linspace(math.pi*.98,.04,15)
for a,b in zip(al,al[1:]):
    (x,z),(x2,z2),(x3,z3),(x4,z4)=ka(.555,a),ka(.555,b),ka(.62,b),ka(.62,a);iki([(x,-1.195,z),(x2,-1.195,z2),(x3,-1.195,z3),(x4,-1.195,z4)]);iki([(x4,-1.195,z4),(x3,-1.195,z3),(x3,-.56,z3),(x4,-.56,z4)],uv=[bol('beyaz',.5,.5)]*4);iki([(x,-.56,z),(x2,-.56,z2),(x2,-1.195,z2),(x,-1.195,z)],uv=[bol('koyu',.5,.5)]*4)
for s in(-1,1): ku((-4.72,s*.88,.42),(.015,.60,.36),'koyu');ku((-5.262,s*1.05,1.335),(.02,.12,.09),'kirmizi')
# şasi, dingil, tampon
for s in(-1,1): ku((-2.6,s*.42,.76),(5.9,.08,.20),'koyu');bo((-3.6,s*.42,.62),(-.0,s*.42,.62),.03,'koyu',6) if False else None
bo((0,-.8,.46),(0,.8,.46),.06,'koyu',8);bo((-4.12,-.7,.50),(-4.12,.7,.50),.09,'koyu',10);bo((-4.12,-.17,.50),(-4.12,.17,.50),.21,'koyu',14);bo((-4.0,0,.52),(-.5,0,.70),.05,'koyu',8);ku((-.2,0,.80),(1.1,.7,.40),'koyu');ku((-5.50,0,.80),(.12,2.0,.20),'pas');ku((-1.75,-.62,.60),(.02,.2,.1),'koyu')
bo((-3.2,.55,.50),(-2.0,.55,.50),.07,'pas',10)
# tekerler
def teker(x,y0,y1,r,zc,foto):
    k=32
    for s in(-1,1):
        bo((x,s*y0,zc),(x,s*(y1-.03),zc),r,'lastik',k);c=lambda rr,y,j:(x+rr*math.cos(2*math.pi*j/k),-y,zc+rr*math.sin(2*math.pi*j/k))
        for j in range(k):
            for (r1,ya),(r2,yb) in zip([(r,y1-.03),(r*.93,y1),(r*.60,y1),(r*.40,y1-.024),(r*.22,y1-.024)],[(r*.93,y1),(r*.60,y1),(r*.40,y1-.024),(r*.22,y1-.024),(.001,y1+.0)]):
                P=[c(r1,ya,j),c(r1,ya,j+1),c(r2,yb,j+1),c(r2,yb,j)];uv=fu(P) if foto and r1<r*.99 else [bol('lastik',.5,.5)]*4;P=[(a,-b if s>0 else b,e) for a,b,e in P];q(P if s<0 else P[::-1],uv if s<0 else uv[::-1])
teker(0,.74,1.0,.50,.50,True);teker(-4.15,.86,1.155,.495,.495,True);teker(-4.15,.56,.83,.495,.495,False)
# lambalar, ayna, anten
for s in(-1,1):
    bo((-1.227,s*.57,2.20),(-1.227,s*.57,2.235),.085,'krom',14);bo((-1.227,s*.57,2.235),(-1.227,s*.57,2.37),.072,'amber',14,.062);bo((.60,s*1.04,1.455),(.70,s*1.04,1.455),.062,'krom',12);bo((.70,s*1.04,1.455),(.725,s*1.04,1.455),.056,'amber',12)
    ku((-.95,s*1.20,1.85),(.05,.16,.34),'krom');ku((-.98,s*1.20,1.85),(.012,.14,.31),'cam');boru([(-1.05,s*.80,2.10),(-.95,s*1.20,2.09),(-.95,s*1.20,1.62),(-.75,s*.96,1.58)],.011,'krom',6);bo((-1.45,s*1.03,1.50),(-1.33,s*1.03,1.50),.016,'krom',6)
[ku((-1.0,y,2.225),(.10,.075,.035),'amber') for y in(-.62,-.31,0,.31,.62)];bo((-.42,-.80,1.62),(-.46,-.80,2.62),.004,'krom',4)
q([(-5.8,-1.5,.012),(1.2,-1.5,.012),(1.2,1.5,.012),(-5.8,1.5,.012)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge');fbx('SM_DV_Tanker')
