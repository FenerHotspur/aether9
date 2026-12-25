# Hurdalık köşesi: paslı variller, demirli beton parçaları, paletler, kafesli lambalar, kablo, kova, kutular, levhalar (sahibin aşınma paketi 03) -> Paket/Dis/SM_DV_Hurda.fbx + T_DV_Hurda.png.  python3 Tools/a9_dv_hurda.py
# Eksen: ortası 0,0; açık yüzü -x; arkası tel örgü. 11 x 7 m eski beton döşeme.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);O=1.
exec(s_[s_.index("def ac("):s_.index("A=np.zeros")]);A=np.zeros((2048,2048,4),'uint8');A[:]=(120,126,130,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
S=cv2.imread(glob.glob('/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/asinma/asil/03_*')[0]);S=cv2.resize(S,(2576,1449),interpolation=cv2.INTER_CUBIC)
v1=ac(S,[(1518,572),(1625,572),(1625,765),(1518,765)],420,560).astype('f');v2=ac(S,[(1040,585),(1172,565),(1192,700),(1052,712)],420,560).astype('f')
def duzle(t): k=cv2.GaussianBlur(t.mean((0,2))[None],(0,0),40)[0] if 0 else t.mean((0,2));k=np.convolve(np.pad(k,40,'edge'),np.ones(81)/81,'valid');return t*(k.mean()/k)[None,:,None]
v1,v2=duzle(v1),duzle(v2);koy('varil',np.hstack([v1,v1[:,::-1]]),0,0);koy('varil2',np.hstack([v2,v2[:,::-1]]),844,0)
koy('moloz',np.float32((136,148,156))+.38*(-np.float32((136,148,156))+ac(S,[(872,848),(1075,905),(1055,950),(885,905)],340,340).astype('f')*(1+gur(340,340,1.5,.5)+gur(340,340,9,2.))),1688,0);koy('kova',ac(S,[(1376,885),(1526,888),(1508,1035),(1388,1030)],340,216),1688,344)
koy('kutu',ac(S,[(98,705),(308,692),(308,868),(112,878)],420,340),0,564);koy('takim',ac(S,[(1678,803),(1893,793),(1888,880),(1682,886)],420,200),424,564)
S4=cv2.resize(cv2.imread(glob.glob('/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/asinma/asil/04_*')[0]),(2576,1449),interpolation=cv2.INTER_CUBIC);z=ac(S4,[(1000,712),(2190,388),(2540,900),(1190,1378)],1000,620).astype('f');koy('zemin',z,848,564)
def levha_(sat,bg,ust=None):
    im=Image.new('RGB',(840,1000),bg);d=ImageDraw.Draw(im)
    if ust: d.rectangle([0,0,840,330],fill=ust)
    for s,y,b,c in sat: d.text((420,y),s,font=F_(b),fill=c,anchor='mm')
    return im
def pasla(im,h=500,w=420):
    t=np.asarray(im.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(h,w,20,2.)*.3);m=np.clip(gur(h,w,7,9)[...,0]+gur(h,w,2,1.2)[...,0]-.55,0,1);yy,xx=np.mgrid[:h,:w];k=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy));m=np.maximum(m,np.clip(1-k/14.+gur(h,w,4,3)[...,0],0,1));m=np.maximum(m,cv2.blur(m,(1,61))*.55)[...,None];return t*(1-m)+np.float32((38,66,118))*(1+gur(h,w,2,1.))*m
im=levha_([('CAUTION',120,170,(116,30,50)),('RADIATION',760,120,(116,30,50)),('AREA',890,120,(116,30,50))],(222,172,40));d=ImageDraw.Draw(im)
[d.pieslice([230,240,610,620],a,a+60,fill=(116,30,50)) for a in(0,120,240)];d.ellipse([360,370,480,490],fill=(222,172,40));d.ellipse([378,388,462,472],fill=(116,30,50));koy('uyari',pasla(im),0,1190)
koy('yasak',pasla(levha_([('RESTRICTED',110,140,(226,222,210)),('AREA',240,140,(226,222,210)),('CAPE',520,170,(34,42,52)),('HALCYON',700,170,(34,42,52)),('BADGE REQUIRED',890,84,(34,42,52))],(214,208,190),(132,34,30))),424,1190)
t=np.float32((104,120,134))*(1+gur(300,600,1.2,.35))+cv2.blur(rg.normal(0,1,(300,600)).astype('f'),(121,1))[...,None]*170;koy('tahta',t,848,1190)
for i,(ad,c) in enumerate(dict(pas=(112,62,34),koyupas=(70,42,28),celik=(134,138,138),kablo=(34,34,35),cam=(176,190,186),beton=(158,152,140),koyu=(40,40,40)).items()): koy(ad,np.float32(c[::-1])*(1+gur(120,120,3,1.0)),848+i*124,1494)
cv2.imwrite(K+'T_DV_Hurda.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Hurda'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")]);UV4=((0,1),(1,1),(1,0),(0,0))
def don(a,b=0,c=0): x,y,z=[math.radians(k) for k in(a,b,c)];X=lambda t:np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]]);Yy=lambda t:np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]]);Z=lambda t:np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]]);return Z(x)@Yy(y)@X(z)
def tasi(n0,D,at):
    for i in range(n0,len(V)): V[i]=tuple(np.array(at)+D@np.array(V[i]))
def varil(at,ad='varil',D=np.eye(3),ezik=0.):                             # 55 galon: çap 58,5 cm, boy 88 cm
    n=len(V);R=.2925;lat((0,0,0),[(R*.94,.02,1),(R,.0,.99),(R,.27,.69),(R+.012,.293,.67),(R,.316,.64),(R,.56,.36),(R+.012,.585,.335),(R,.61,.31),(R,.875,.01),(R*.95,.88,0),(R*.94,.862,.0)],ad,20)
    k=20;q([(math.cos(2*math.pi*j/k)*R*.945,math.sin(2*math.pi*j/k)*R*.945,.862) for j in range(k)],[bol('pas',.5+.45*math.cos(2*math.pi*j/k),.5+.45*math.sin(2*math.pi*j/k)) for j in range(k)]);q([(math.cos(-2*math.pi*j/k)*R*.945,math.sin(-2*math.pi*j/k)*R*.945,.02) for j in range(k)],[bol('koyupas',.5+.45*math.cos(2*math.pi*j/k),.5) for j in range(k)]);bo((.17,.05,.862),(.17,.05,.885),.03,'koyupas',8)
    if ezik:
        for i in range(n,len(V)): x,y,z=V[i];g=math.exp(-((z-.52)/.2)**2)*ezik*max(-x/R,0);V[i]=(x+g*.3,y,z-(.10*ezik*(1-x/R)*z))
    tasi(n,D,at)
def moloz(at,s,D,to):                                                    # kırık beton: köşeleri rastgele kaymış kutu, yüzü parçalı
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=2,use_grid_fill=True);r=np.random.default_rng(to)
    for v in bm.verts: e=sum(abs(abs(c)-.5)<.01 for c in v.co);a=.05 if e<2 else .16;v.co=[c+r.uniform(-a,a) for c in v.co]
    for f_ in bm.faces:
        p=[np.array(v.co[:])*s for v in f_.verts];n_=int(np.argmax(np.abs(f_.normal)));o=[i for i in range(3) if i!=n_];q([tuple(np.array(at)+D@k) for k in p],[bol('moloz',.5+v.co[o[0]]*.8,.5+v.co[o[1]]*.8) for v in f_.verts])
    bm.free()
def palet(at,a=0,D=None):                                                # 1,22 x 1,02 m
    n=len(V);D=don(a) if D is None else D
    [ku((x,0,.115+0*x),(.19 if i in(0,3,6) else .12,1.02,.018),'tahta') for i,x in enumerate(np.linspace(-.51,.51,7))]
    [ku((0,y,.062),(1.22,.045,.088),'tahta') for y in(-.485,0,.485)];[ku((x,0,.009),(.12,1.02,.018),'tahta') for x in(-.5,0,.5)];tasi(n,D,at)
def kova(at,D=np.eye(3)):
    n=len(V);lat((0,0,0),[(.105,0,1),(.150,.27,.04),(.156,.275,.02),(.150,.28,0),(.143,.272,.02),(.10,.012,.95)],'kova',18);k=18;q([(math.cos(2*math.pi*j/k)*.102,math.sin(2*math.pi*j/k)*.102,.012) for j in range(k)],[bol('kova',.5,.9)]*k);boru([(.15*math.cos(t),.17,.25+.14*math.sin(t)-.13) if 0 else (.155*math.cos(t),.03+.10*math.sin(t),.262-.02*math.sin(t)) for t in np.linspace(0,math.pi,9)],.004,'koyupas',4);tasi(n,D,at)
def halka(at,R,r,tur,ad='kablo',to=1):
    g=np.random.default_rng(to);P=[]
    for i in range(int(tur*18)+1): t=2*math.pi*i/18;k=R+.05*math.sin(t*.37+to)+g.uniform(-.008,.008);P.append((at[0]+k*math.cos(t),at[1]+k*math.sin(t)*.93,at[2]+r+ (i/18%3)*r*1.5))
    boru(P,r,ad,6);return P[-1]
def lamba(at,D):                                                          # kafesli sanayi lambası, camı kırık
    n=len(V);lat((0,0,0),[(.03,-.10,1),(.05,-.10,.9),(.075,-.04,.6),(.105,0,.3),(.108,.03,0)],'celik',14);lat((0,0,0),[(.078,.03,1),(.082,.14,.5),(.06,.17 ,.3)],'cam',9)
    for j in range(8): t=2*math.pi*j/8;boru([(.105*math.cos(t),.105*math.sin(t),.03),(.108*math.cos(t),.108*math.sin(t),.17),(.075*math.cos(t),.075*math.sin(t),.25),(0,0,.285)],.0035,'pas',4)
    for z,r_ in((.09,.108),(.17,.109),(.235,.086)): boru([(r_*math.cos(2*math.pi*j/12),r_*math.sin(2*math.pi*j/12),z) for j in range(13)],.0035,'pas',4)
    tasi(n,D,at)
def kutu(at,s,a,ad,kapak=0): D=don(a);ku(np.array(at)+(0,0,s[2]/2),s,ad,D=D);ku(np.array(at)+D@np.array((0,-s[1]*.5*math.sin(math.radians(kapak)) if kapak else 0,s[2]+.012+(s[1]*.3 if kapak else 0))),(s[0]*1.02,s[1]*1.02,.025),ad,D=D@don(0,0,kapak))
# --- döşeme
n0=0
for i in range(3):
    for j in range(3): x0,x1,y0,y1=-3.5+i*7/3,-3.5+(i+1)*7/3,-5.5+j*11/3,-5.5+(j+1)*11/3;uv=[((0,0),(0,1),(1,1),(1,0)),((1,0),(1,1),(0,1),(0,0)),((1,1),(1,0),(0,0),(0,1)),((0,1),(0,0),(1,0),(1,1))][(i*2+j*3)%4];q([(x0,y0,.05),(x1,y0,.05),(x1,y1,.05),(x0,y1,.05)],[bol('zemin',*k) for k in uv])
for a,b,c_,d_ in((-3.5,-5.5,-3.5,5.5),(3.5,5.5,3.5,-5.5),(-3.5,5.5,3.5,5.5),(3.5,-5.5,-3.5,-5.5)): q([(a,b,-.12),(c_,d_,-.12),(c_,d_,.05),(a,b,.05)],[bol('beton',*k) for k in UV4])
Z0=.05
# --- variller: arkada sıra, biri devrik, biri ezik
for x,y,ad in((2.5,-2.7,'varil'),(1.9,-2.0,'varil'),(2.6,-1.95,'varil'),(2.5,.7,'varil'),(1.75,1.2,'varil'),(2.55,1.45,'varil2'),(2.2,2.3,'varil'),(2.8,-.1,'varil2')): varil((x,y,Z0),ad,don(rg.uniform(0,360)))
varil((1.75,-1.05,Z0),'varil2',don(200),1.);varil((.55,.05,Z0+.30),'varil',don(62)@don(0,90))
# --- paletler ve üstündekiler
palet((-1.4,-1.2,Z0),12);palet((-1.5,1.5,Z0),-14);palet((2.1,4.2,Z0),4);palet((2.1,4.2,Z0+.125),9);palet((1.9,-4.4,Z0),-6);T=Z0+.125
moloz((-1.55,-1.35,T+.22),(.95,.55,.26),don(25,-24,8),1);moloz((-1.0,-.85,T+.20),(.85,.5,.24),don(-20,14,-10),2);moloz((-1.9,-.85,T+.11),(.38,.34,.22),don(50),3);moloz((-2.55,-.35,Z0+.10),(.30,.26,.20),don(10),4);moloz((-.6,-1.7,Z0+.13),(.42,.30,.26),don(70),5)
for i in range(26): r=rg.uniform(.02,.055);moloz((rg.uniform(-3.0,-.3),rg.uniform(-2.3,.1),Z0+r*.4),(r,r*.9,r*.7),don(rg.uniform(0,360)),20+i)
for a,(p,e) in enumerate((((-1.15,-1.2,T+.34),(-.55,-1.0,T+.22)),((-1.1,-1.45,T+.36),(-.45,-1.7,T+.05)),((-1.35,-.8,T+.30),(-1.5,-.2,T-.02)),((-1.9,-1.75,T+.12),(-2.45,-1.95,T+.10)))): p,e=np.array(p),np.array(e);boru([p+(e-p)*t+np.array((0,0,.14*math.sin(math.pi*t))) for t in np.linspace(0,1,7)],.008,'pas',5)
s_n=halka((-1.45,1.45,T),.42,.021,3.6);boru([s_n,(-1.0,.75,T),(-1.35,.35,Z0+.03),(-2.3,.45,Z0+.03),(-2.7,1.2,Z0+.03),(-2.35,2.3,Z0+.03)],.021,'kablo',6);kova((-1.62,1.95,T));kova((-1.2,1.35,T+.10),don(30,4));kova((-2.6,3.1,Z0+.15),don(40,86))
lamba((-2.35,-1.0,Z0+.11),don(200,82));lamba((-2.05,.15,Z0+.11),don(130,84));lamba((-2.2,-2.5,Z0+.11),don(250,80))
kutu((2.1,4.2,T+.125),(.62,.40,.42),12,'kutu');kutu((1.75,3.35,Z0),(.55,.26,.28),-20,'takim',0);kutu((1.0,3.0,Z0),(.55,.26,.26),35,'takim',38);kutu((1.9,-4.4,T),(.8,.6,.72),4,'kutu');halka((1.9,-4.4,T+.75),.30,.018,2.6,to=4);kutu((.55,1.9,Z0),(.40,.34,.24),60,'kutu');kutu((.9,-1.9,Z0),(.36,.30,.22),15,'kutu')
for p,e,r in(((.2,-.9,Z0+.07),(-.35,-2.6,Z0+.07),.065),((.6,3.9,Z0+.05),(2.0,2.9,Z0+.05),.045),((-.1,2.7,Z0+.045),(.9,4.6,Z0+.045),.04)): bo(p,e,r,'celik',10);[bo(np.array(c_)-(np.array(e)-np.array(p))*.012,np.array(c_)+(np.array(e)-np.array(p))*.012,r*1.75,'pas',12) for c_ in(p,e)]
# --- levhalar varillere dayalı
for ad,x,y,w,h_,a in(('uyari',1.35,-2.75,.62,.76,8),('yasak',1.15,-3.35,.55,.66,-6)): D=don(a)@don(0,14);P=[np.array((x,y,Z0))+D@np.array(k) for k in((0,w/2,0),(0,-w/2,0),(0,-w/2,h_),(0,w/2,h_))];q(P,[bol(ad,*k) for k in UV4]);q([p+D@np.array((.006,0,0)) for p in P[::-1]],[bol('pas',*k) for k in((1,1),(0,1),(0,0),(1,0))])
# --- arka tel örgü: dikmeler ve gergi ve ağ
for y in np.linspace(-5.4,5.4,5): bo((3.35,y,0),(3.35,y,2.1),.03,'celik',8);boru([(3.35,y,2.1),(3.15,y,2.42)],.016,'celik',5)
[bo((3.35,-5.4,z),(3.35,5.4,z),.018 if z in(.12,2.08) else .003,'celik',5) for z in(.12,1.1,2.08)];[bo((x,-5.4,z),(x,5.4,z),.003,'pas',3) for x,z in((3.29,2.2),(3.22,2.31),(3.15,2.42))]
q([(3.35,-5.4,.12),(3.35,5.4,.12),(3.35,5.4,2.08),(3.35,-5.4,2.08)],[(0,0),(10.8,0),(10.8,1.96),(0,1.96)],'DV_Orgu')
fbx('SM_DV_Hurda')
