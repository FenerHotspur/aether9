# RECOVERY ONE modelleri (sahibin paftaları, Paketler_2612/recovery_one): suya inmiş kapsül, doğrultma balonu, yakalık, yedi kişilik sal, kurtarma ağı, vinç -> Paket/Hava/SM_HV_Rc*.fbx + T_HV_Rc.png
# Kapsülün yüzü dört görünüşten açılıma çevrildi (açı x yükseklik). Metre; kapsülün sıfırı tabanın en altı, +X ambar kapağı. Balon: birim küre, yarıçap 0,55 m.   python3 Tools/a9_rc_kurtarma.py
import sys;sys.argv=['x','hic']
s_=open('/home/claude/aether9/Tools/a9_hv_ucak.py',encoding='utf-8').read();exec(s_[:s_.index("def avci()")])
AS=R_+'Paketler_2612/recovery_one/asil/';s=Is('Rc',4096,4096);s.im=[0,3976];ortak(s)
for z in(('sari',(206,160,38),130),('turuncu',(206,88,44),150),('ip',(142,126,100),225),('yesil',(120,132,60),150),('bakir',(142,84,58),110),('kayis',(110,104,70),220),('gumus',(172,176,176),80),('zeytin',(104,110,92),150)): s.renk(*z)
I=cv2.imread(AS+'01_kapsul.jpg').astype('f');M=136.3;ZB=606.;CX=(370.5,982.,1594.)                                # ön, yan, arka görünüşün ekseni
KS=[(0.,.02),(.02,.45),(.07,.90),(.15,1.35),(.25,1.68),(.36,1.87),(.47,1.945),(.56,1.952),(.63,1.93),(2.36,1.02)]   # yükseklik, yarıçap: paftadan
rz=lambda z:float(np.interp(z,[k[0] for k in KS],[k[1] for k in KS]))
W,H=3600,1360;th=np.linspace(0,2*math.pi,W,endpoint=False)[None,:].astype('f');zz=np.linspace(2.36,.02,H)[:,None].astype('f');rr=np.interp(zz[:,0],[k[0] for k in KS],[k[1] for k in KS])[:,None].astype('f')
top=np.zeros((H,W,3),'f');ag=np.zeros((H,W,1),'f')
for i,(cx,a,yon) in enumerate(((CX[0],0,1),(CX[1],90,1),(CX[2],180,1),(CX[1],270,-1))):
    d_=th-math.radians(a);x=(cx+yon*rr*np.sin(d_)*M*.985)*np.ones((H,1),'f');y=(ZB-zz*M)*np.ones((1,W),'f');t=cv2.remap(I,x.astype('f'),y.astype('f'),cv2.INTER_CUBIC);w=np.clip(np.cos(d_)-.42,0,1)*np.ones((H,1),'f');w=(w**2.2)[...,None]+1e-6;top+=t*w;ag+=w
U=np.clip(top/ag,0,255);U=U*(1+.02*rg.normal(0,1,U.shape[:2]).astype('f')[...,None]);s.koy('kap',U,0,0,140);x,y,_,_=s.Y['kap'];g_=U.mean(2);s.A[y:y+H,x:x+W,3]=np.clip(190-(g_-70)*.55,90,225)
n=64
def donel(K_,ad,uvf,n=n):
    P=lambda z,r,j:(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),z)
    for (z0,r0),(z1,r1) in zip(K_,K_[1:]):
        for j in range(n): s.q([P(z0,r0,j),P(z0,r0,j+1),P(z1,r1,j+1),P(z1,r1,j)],[uvf(z0,j/n),uvf(z0,(j+1)/n),uvf(z1,(j+1)/n),uvf(z1,j/n)])
ek=[(z,rz(z)) for z in np.linspace(.63,2.36,8)][1:];donel(KS[:-1]+ek,'kap',lambda z,a:s.u('kap',a if 1 else a,(2.36-max(z,.03))/2.34))
# üst güverte: üstten görünüşün göbeği, tünel, yeşil destekler, paraşüt kovanları
cv2.imwrite('/tmp/x/_u.png',I[380-150:380+150,2209-150:2209+150]);s.koy('ust',cv2.resize(I[395-135:395+135,2209-135:2209+135],(700,700),interpolation=cv2.INTER_CUBIC),0,1380,150)
A=np.linspace(0,2*math.pi,n+1);s.q([(1.02*math.cos(a),1.02*math.sin(a),2.36) for a in A[:-1]],[s.u('ust',.5-.48*math.sin(a),.5+.48*math.cos(a)) for a in A[:-1]])
sb=lambda ad:(lambda z,a:s.u(ad,.5,.5));donel([(2.36,.36),(2.92,.36)],'b',sb('bakir'),32);donel([(2.90,.44),(2.92,.48),(3.00,.48),(3.02,.46),(3.02,.36),(2.70,.34)],'g',sb('gumus'),32);donel([(2.70,.34),(2.70,.01)],'k',sb('koyu'),32)
for a in(45,135,225,315):
    c,q_=math.cos(math.radians(a)),math.sin(math.radians(a));P=[(.36,2.36),(.92,2.36),(.92,2.44),(.48,2.90),(.36,2.90)]
    for e in(.03,-.03): Q=[(r*c-e*q_,r*q_+e*c,z) for r,z in P];s.q(Q if e<0 else Q[::-1],[s.u('yesil',.5,.5)]*5)
    s.boru([(r*c,r*q_,z) for r,z in((.93,2.38),(.92,2.46),(.48,2.92))],.034,'yesil',6)
for g in(1,-1): s.boru([(.48,g*.24,2.40),(.66,g*.24,2.78)],.15,'gumus',18);s.boru([(.665,g*.24,2.79),(.60,g*.24,2.66)],.13,'koyu',18)
for a in(15,60,110,160,200,250,300,340): c,q_=math.cos(math.radians(a)),math.sin(math.radians(a));s.boru([(.70*c,.70*q_,2.36),(.70*c,.70*q_,2.52)],[.09,.08],('gumus','bakir','koyu')[a%3],10)
s.boru([(-.5,.55,2.36),(-.62,.68,3.15)],.012,'celik',6);s.boru([(-.62,.68,3.13),(-.62,.68,3.20)],.045,'beyaz',10)
for y0,z0,z1 in((.42,.80,1.14),(-.42,.80,1.14),(.82,1.18,1.42),(-.82,1.18,1.42)):                                    # tutamaklar gerçek çubuk: dalgıç buna tutunur
    f=lambda z,o:(lambda r:(math.sqrt(max(r*r-y0*y0,0)),y0,z))(rz(z)+o);s.boru([f(z0,0),f(z0,.06),f(z1,.06),f(z1,0)],.014,'gumus',7)
s.yaz('SM_HV_RcKapsul')
# balon
b=I[925:1235,2140:2440];b=cv2.resize(b,(620,640),interpolation=cv2.INTER_CUBIC);s.koy('balon',b[60:560,60:560],720,1380,120);nb,nl=12,20
Sp=lambda i,j:(lambda t,f:(math.cos(t)*math.cos(f),math.cos(t)*math.sin(f),math.sin(t)))(math.pi*(i/nb-.5),2*math.pi*j/nl)
for i in range(nb):
    for j in range(nl):
        P=[Sp(i,j),Sp(i,j+1),Sp(i+1,j+1),Sp(i+1,j)];s.q([(p[0],p[1],p[2]) for p in P],[s.u('balon',.5+.42*(p[1] if abs(p[0])>.7 else p[0]),.5-.42*p[2]) for p in P])
s.yaz('SM_HV_RcBalon',False)
# yakalık: üstten resmin halkası, yarıçapa göre açılır; iç 1,86, dış 2,56
J=cv2.imread(AS+'02_yakalik_sal_demir.jpg').astype('f');cx,cy=430.,470.;W2,H2=2400,360;a=np.linspace(0,2*math.pi,W2,endpoint=False)[None,:].astype('f');r=np.linspace(303,192,H2)[:,None].astype('f');s.koy('yaka',cv2.remap(J,(cx+r*np.cos(a)).astype('f'),(cy-r*np.sin(a)).astype('f'),cv2.INTER_CUBIC),1240,1380,130)
m_=14
for j in range(48):
    for k in range(m_):
        P=[((2.21+.345*math.cos(b_))*math.cos(a_),(2.21+.345*math.cos(b_))*math.sin(a_),.36*math.sin(b_)) for a_,b_ in((2*math.pi*(j+e)/48,2*math.pi*(k+f)/m_) for e,f in((0,0),(1,0),(1,1),(0,1)))]
        s.q(P,[s.u('yaka',(j+e)/48,(2.555-math.hypot(p[0],p[1]))/.69) for p,e in zip(P,(0,1,1,0))])
s.boru([(2.57*math.cos(t),2.57*math.sin(t),.04+.05*math.cos(t*16)) for t in np.linspace(0,2*math.pi,65)],.014,'ip',5)
for k in range(12): t=2*math.pi*k/12;s.boru([(1.90*math.cos(t),1.90*math.sin(t),.10),(1.80*math.cos(t),1.80*math.sin(t),.52)],.022,'kayis',4)
s.yaz('SM_HV_RcYakalik',False)
# sal: 2,5 x 1,5 x 0,45 m; üst yüz resmin kendisi
s.koy('sal',cv2.resize(J[205:675,890:1690],(1200,705),interpolation=cv2.INTER_CUBIC),0,2100,130)
def oval(t,ex,ey,e=2.7): c,q_=math.cos(t),math.sin(t);return(math.copysign(abs(c)**(2/e),c)*ex,math.copysign(abs(q_)**(2/e),q_)*ey)
uvs=lambda p:s.u('sal',.5+p[0]/2.52*.97,.5-p[1]/1.50*.95);nN=48;rm=.205
for j in range(nN):
    for k in range(12):
        P=[]
        for e,f in((0,0),(1,0),(1,1),(0,1)): t=2*math.pi*(j+e)/nN;b_=2*math.pi*(k+f)/12;x,y=oval(t,1.25-rm+rm*math.cos(b_),.75-rm+rm*math.cos(b_));P.append((x,y,.0+rm*1.05*math.sin(b_)))
        s.q(P,[uvs(p) for p in P])
s.q([(*oval(2*math.pi*j/nN,.92,.42),-.10) for j in range(nN)],[uvs(oval(2*math.pi*j/nN,.92,.42)) for j in range(nN)]);s.boru([(*oval(t,1.262,.762),.05+.035*math.cos(t*14)) for t in np.linspace(0,2*math.pi,57)],.011,'ip',5);s.boru([(-.35,-.74,.13),(.15,-.74,.13)],.055,'zeytin',10);s.yaz('SM_HV_RcSal',False)
# ağ: 1,0 m çap, 1,9 m; ayakta bir kişi, +X yanı açık. Sıfır askı halkasında, taban z=-2,85
Z0,Z1=-2.85,-1.05;R1=.50;hl=lambda r,z,ad,q_,n=30,a0=0,a1=2*math.pi:s.boru([(r*math.cos(t),r*math.sin(t),z) for t in np.linspace(a0,a1,n)],q_,ad,8)
hl(R1,Z0,'sari',.026);hl(R1,Z1,'sari',.020)
for y in np.linspace(-.42,.42,11): x=math.sqrt(R1*R1-y*y)-.02;s.boru([(-x,y,Z0),(x,y,Z0)],.012,'gumus',4)
for x in(-.25,0,.25): y=math.sqrt(R1*R1-x*x);s.boru([(x,-y,Z0-.014),(x,y,Z0-.014)],.013,'sari',4)
B0,B1=math.radians(38),math.radians(322)
for k in range(-14,22):
    for yon in(1,-1):
        P=[]
        for f in np.linspace(0,1,13):
            a_=B0+(B1-B0)*(k/14.+yon*f*.55+(0 if yon>0 else .55))
            if B0-1e-6<=a_<=B1+1e-6: r=R1*(1-.05*math.sin(f*math.pi));P.append((r*math.cos(a_),r*math.sin(a_),Z0+(Z1-Z0)*f))
        if len(P)>1: s.boru(P,.0055,'ip',3)
for a_ in(B0,B1,math.radians(110),math.radians(250),math.pi): s.boru([(R1*math.cos(a_),R1*math.sin(a_),Z0),(R1*math.cos(a_),R1*math.sin(a_),Z1)],.012,'ip',5)
hl(R1*.985,(Z0+Z1)/2,'ip',.011,24,B0,B1)
for k in range(7): a_=B0+.18+(B1-B0-.36)*k/6;s.boru([((R1+.0)*math.cos(t),(R1+.0)*math.sin(t),Z1) for t in(a_-.20,a_,a_+.20)],.072,'turuncu',10)
for a_ in(45,135,225,315): c,q_=math.cos(math.radians(a_)),math.sin(math.radians(a_));s.boru([(R1*c,R1*q_,Z1),(.03*c,.03*q_,-.10)],.010,'ip',5);s.boru([(R1*c*.95,R1*q_*.95,Z1+.05),(R1*c*.80,R1*q_*.80,Z1+.20)],.017,'gumus',7)
s.boru([(0,.045*math.cos(t),-.04+.055*math.sin(t)) for t in np.linspace(-.9,math.pi+.9,14)],.012,'gumus',7);s.boru([(0,-.06,-.095),(0,.06,-.095)],.011,'gumus',7);s.yaz('SM_HV_RcAg',False)
# vinç kolu: sıfır kapı direğindeki menteşe, +Y dışarı 1,25 m; tambur ve motor, halat deliği uçta
s.boru([(0,0,-.10),(0,0,.12)],.045,'gumus',10);s.boru([(0,0,0),(0,1.30,.10)],.038,'gumus',12);s.boru([(0,.48,.24),(0,.50,.24),(0,.78,.265),(0,.80,.265)],[.10,.12,.12,.10],'zeytin',18);s.boru([(0,.80,.265),(0,.82,.265)],.135,'gumus',18);s.boru([(0,.82,.265),(0,1.10,.29)],.090,'celik',18);s.boru([(0,1.10,.29),(0,1.12,.29)],.135,'gumus',18);s.boru([(0,1.12,.29),(0,1.25,.305),(0,1.28,.305)],[.12,.12,.08],'turuncu',18)
s.boru([(0,.12,.03),(-.08,.30,.14),(-.07,.44,.22),(-.02,.50,.26)],.012,'koyu',6);s.boru([(0,1.20,.06),(0,1.20,-.04)],.045,'lastik',12);s.yaz('SM_HV_RcVinc',False)
s.boru([(0,0,0),(0,0,-1)],.0075,'celik',5);s.yaz('SM_HV_RcHalat')
# deniz: merkezden dışa açılan ağ, 16 km; uv.x = uzaklık/16 km. Dalga malzemededir (a9_hv_kur.py M_RC_Deniz), aynı toplam A9ExpeditionRecovery.cpp SeaUp'ta
r_=[0.];ad_=.7
while r_[-1]<16000: r_.append(r_[-1]+ad_);ad_*=1.0 if r_[-1]<26 else 1.075
import bpy as b_;N_=96;V_=[(0,0,0)]+[(r*math.cos(2*math.pi*j/N_),r*math.sin(2*math.pi*j/N_),0) for r in r_[1:] for j in range(N_)];F_=[(0,1+j,1+(j+1)%N_) for j in range(N_)]+[(1+i*N_+j,1+(i+1)*N_+j,1+(i+1)*N_+(j+1)%N_,1+i*N_+(j+1)%N_) for i in range(len(r_)-2) for j in range(N_)]
b_.ops.wm.read_factory_settings(use_empty=True);me=b_.data.meshes.new('d');me.from_pydata([tuple(100*c for c in v) for v in V_],[],F_);me.materials.append(b_.data.materials.new('RC_Deniz'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for f in F_ for v in f for c in(math.hypot(*V_[v][:2])/16000,0)]));o=b_.data.objects.new('SM_HV_RcDeniz',me);b_.context.scene.collection.objects.link(o);o.select_set(True);b_.context.view_layer.objects.active=o
b_.ops.export_scene.fbx(filepath=K+'SM_HV_RcDeniz.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('SM_HV_RcDeniz üçgen',2*len(F_)-N_,len(r_))
# ---- KURTARMA GEMİSİ (pafta 11): gövde yan ve üst görünüşten; 180 m. x=0 gemi ortası, +X pruva, z=0 su hattı, güverte 13,3 m. Ayrı doku T_HV_RcGemi (malzeme M_HV_RcGemi)
g_=Is('RcGemi',4096,4096);s=g_;s.im=[0,3976];ortak(s);s.renk('gri',(116,128,134),190);s.renk('guv',(70,72,76),220);s.renk('dip',(66,58,54),190);s.renk('turuncu',(200,92,46),160)
Q=cv2.imread(AS+'11_gemi.jpg');px=9.54                                             # yan görünüş 428..2145 = 180 m
def dol(t,dn=3):                                                                 # stüdyo zeminini en yakın gemi rengiyle doldur
    h=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);m=((h[...,1]<16)&(h[...,2]>205)).astype('uint8');m=cv2.dilate(m,np.ones((dn,dn),'uint8'));q_=cv2.resize(t,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);mq=cv2.resize(m,(q_.shape[1],q_.shape[0]),interpolation=cv2.INTER_NEAREST);q_=cv2.inpaint(q_,cv2.dilate(mq,np.ones((3,3),'uint8')),5,cv2.INPAINT_TELEA);q_=cv2.resize(q_,(t.shape[1],t.shape[0]),interpolation=cv2.INTER_CUBIC);return np.where(m[...,None]>0,q_,t)
yan_=dol(Q[648:852,420:2152].copy());s.koy('yan',cv2.resize(yan_,(4096,482),interpolation=cv2.INTER_CUBIC),0,0,185);us_=dol(Q[60:380,410:2152].copy());s.koy('ust',cv2.resize(us_,(4096,752),interpolation=cv2.INTER_CUBIC),0,490,215)
ada=dol(Q[540:660,1176:1480].copy(),2);s.koy('ada',cv2.resize(ada,(1824,720),interpolation=cv2.INTER_CUBIC),0,1250,185);on_=dol(Q[1085:1172,185:305].copy(),2);s.koy('onada',cv2.resize(on_,(720,522),interpolation=cv2.INTER_CUBIC),1840,1250,185)
X_=lambda a:(a-1286.5)/px;Zs=lambda b:(784.-b)/px;Yu=lambda b:(222.-b)/px              # yan: su hattı 784; üst: eksen 222 (üst kenar iskele = +Y)
uy=lambda p:s.u('yan',(p[0]*px+1286.5-420)/1732,(784-p[2]*px-648)/204);uu=lambda p:s.u('ust',(p[0]*px+1286.5-410)/1742,(222-p[1]*px-60)/320)
GB=[(430,2.0,10.8,656),(452,6.5,11.0,780),(480,9.0,11.0,800),(600,11.2,11.2,840),(900,11.8,11.8,850),(1300,11.8,11.8,850),(1600,11.2,11.8,850),(1800,9.0,11.6,850),(1960,5.2,10.0,850),(2060,2.2,6.8,850),(2100,.5,4.4,846),(2143,.12,.5,690)]      # x, su hattında yarı en, güvertede yarı en, dip
for (a,w0,d0,b0),(c,w1,d1,b1) in zip(GB,GB[1:]):
    zt=lambda q:Zs(657 if q<1955 else 690-14*(q-1955)/190)
    for g in(1,-1):
        L=[[(X_(q),g*d,zt(q)),(X_(q),g*(w*.5+d*.5),Zs(720)),(X_(q),g*w,0.),(X_(q),g*w*.86,min(Zs(b)*.6,-.1)),(X_(q),0,min(Zs(b),-.2))] for q,w,d,b in((a,w0,d0,b0),(c,w1,d1,b1))]
        for k in range(4):
            P=[L[0][k],L[0][k+1],L[1][k+1],L[1][k]];P=P if g>0 else P[::-1];s.q(P,[uy(p) for p in P])
    if c<=1960: P=[(X_(a),-d0,zt(a)),(X_(c),-d1,zt(c)),(X_(c),d1,zt(c)),(X_(a),d0,zt(a))];s.q(P,[uu(p) for p in P])
GU=[(484,-10.2),(484,10.9),(640,11.6),(1296,11.6),(1296,16.3),(1424,16.3),(1424,11.6),(1690,11.6),(1955,8.8),(1955,-8.6),(1690,-11.6),(640,-11.6)];zg=13.3      # uçuş güvertesi
s.q([(X_(a),y,zg) for a,y in GU][::-1],[uu((X_(a),y)) for a,y in GU][::-1])
for (a,y),(c,e) in zip(GU,GU[1:]+GU[:1]): s.q([(X_(a),y,zg-.9),(X_(a),y,zg),(X_(c),e,zg),(X_(c),e,zg-.9)],[s.u('gri',.5,.5)]*4)
FO=[(1955,6.6),(2060,5.2),(2110,3.0),(2143,.2),(2110,-3.0),(2060,-5.2),(1955,-6.6)];s.q([(X_(a),y,Zs(690)) for a,y in FO][::-1],[uu((X_(a),y)) for a,y in FO][::-1])
def blok(x0,x1,y0,y1,z0,z1,yt=None,on=None):                                    # ada kutusu: yanlar resimden
    ut=lambda p:s.u('ada',(p[0]*px+1286.5-1176)/304,(784-p[2]*px-540)/120);C=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for k in range(4):
        (a,b),(c,e)=C[k],C[(k+1)%4];P=[(a,b,z0),(c,e,z0),(c,e,z1),(a,b,z1)];s.q(P,[ut(p) for p in P] if k in(0,2) else [s.u('onada',(p[1]-y0)/(y1-y0),(z1-p[2])/(z1-z0)) for p in P])
    s.q([(a,b,z1) for a,b in C],[uu((a,b)) for a,b in C])
Y0,Y1=-13.4,-6.0;blok(X_(1222),X_(1476),Y0,Y1,zg,Zs(612));blok(X_(1300),X_(1474),Y0+.6,Y1-.6,Zs(612),Zs(574));blok(X_(1376),X_(1470),Y0+.2,Y1-.2,Zs(596),Zs(584))
s.boru([(X_(1294),-9.6,Zs(612)),(X_(1294),-9.6,Zs(556)),(X_(1297),-9.6,Zs(550))],[3.1,2.9,2.8],'gri',18);s.boru([(X_(1297),-9.6,Zs(552)),(X_(1297),-9.6,Zs(549))],2.85,'koyu',18)
mx=X_(1366);[s.boru([(mx+a,-9.6+b,Zs(576)),(mx+a*.3,-9.6+b*.3,Zs(462))],.16,'gri',6) for a,b in((1.9,1.6),(1.9,-1.6),(-1.9,0))];s.boru([(mx-2.4,-9.6,Zs(462)),(mx-2.6,-9.6,Zs(408))],.10,'gri',6)
for z in(545,515,485): s.boru([(mx-1.2,-9.6,Zs(z)),(mx+1.4,-9.6,Zs(z-4))],.09,'gri',5)
s.boru([(mx,-14.6,Zs(505)),(mx,-4.6,Zs(505))],.10,'gri',5)
for x,z,w in((1373,447,3.0),(1405,489,2.6)): s.q([(X_(x),-9.6-w/2,Zs(z)-.8),(X_(x),-9.6+w/2,Zs(z)-.8),(X_(x)-.4,-9.6+w/2,Zs(z)+.8),(X_(x)-.4,-9.6-w/2,Zs(z)+.8)],[s.u('gri',.5,.5)]*4)
kx=X_(1060);s.boru([(kx,-9.4,zg),(kx,-9.4,zg+7.8)],1.55,'gri',10);s.boru([(kx+.6,-9.4,zg+7.8),(kx+.6,-9.4,zg+9.6)],.5,'gri',8)
for e,f in((-.5,0),(.5,0),(0,.9)): s.boru([(kx-1.2,-9.4+e,zg+2.0+f),(X_(876),-9.4+e*.3,Zs(537)+f*.4)],.13,'gri',5)
for i in range(10): t=i/10;a=(kx-1.2+(X_(876)-kx+1.2)*t,zg+2+(Zs(537)-zg-2)*t);s.boru([(a[0],-9.9+.35*t,a[1]),(a[0]-.9,-9.4,a[1]+1.0-.5*t),(a[0],-8.9-.35*t,a[1])],.06,'gri',4)
s.boru([(X_(874),-9.4,Zs(537)),(X_(874),-9.4,Zs(598))],.04,'koyu',4);s.boru([(X_(874),-9.4,Zs(598)),(X_(874),-9.4,Zs(612))],.35,'turuncu',8)
for x in(722,748,774,1052,1082,1112,1140): s.boru([(X_(x)-1.0,12.6,zg-1.6),(X_(x)+1.0,12.6,zg-1.6)],.75,'beyaz',9)
for x in(1636,1676,1950,1252): s.boru([(X_(x),-11.9,zg),(X_(x),-11.9,zg+10.4)],.05,'gri',4)
for g in(1,-1):                                                                 # güverte kenarı ağları
    for x in range(660,1690,24):
        if (g<0 and 1200<x<1500) or (g>0 and 1290<x<1430): continue
        s.boru([(X_(x),g*11.6,zg-.1),(X_(x),g*12.9,zg+.15)],.05,'gri',4)
    for a,b in(((640,1200),(1500,1690)) if g<0 else ((640,1290),(1430,1690))): s.boru([(X_(a),g*12.9,zg+.15),(X_(b),g*12.9,zg+.15)],.05,'gri',4);s.boru([(X_(a),g*12.25,zg+.02),(X_(b),g*12.25,zg+.02)],.03,'gri',4)
K_=K;s.yaz('SM_HV_RcGemi')
