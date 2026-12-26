# SILO-4: yeraltındaki uzay aracı deposu (sahibin silo paketi, resim 02) -> Paket/Silo/SM_SL_{Kabuk,Demir,Tunel}.fbx + T_SL_*.png.  python3 Tools/a9_sl_silo.py
# Kendi ekseni, metre: sıfır kubbenin altı, zeminde; +X tünel kapısı. Yarıçap 22, duvar 14,5, kubbe tepesi 21,5. Araçların kendisi oyundaki gerçek modellerdir (iniş aracı, kapsül).
import bpy,bmesh,math,os,numpy as np,cv2
import glob
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);O=1.
exec(s_[s_.index("def ac("):s_.index("A=np.zeros")]);A=np.zeros((2048,2048,4),'uint8');A[:]=(96,98,98,150);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Silo/';os.makedirs(K,exist_ok=True)
S=cv2.resize(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/silo_hangar/asil/02_underground_silo4_spacecraft_storage.jpg'),(1600,900),interpolation=cv2.INTER_CUBIC)
rnk=lambda c,h,w,g=.06,l=1:np.float32(c[::-1])*(1+gur(h,w,l,g*l*2)+gur(h,w,9,.7))
# ------------------------------------------------ döşenir beton ve zemin (2048 = 8 m), kabartmasıyla; her şey dikişsiz (dönel gürültü)
N=2048
def don(sg,sy=None):
    a=rg.normal(0,1,(N,N)).astype('f');f=np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None];sy=sy or sg;b=np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(math.pi**2)*((f[0]*sy)**2+(f[1]*sg)**2))).real;return (b/b.std()).astype('f')
yy,xx=np.mgrid[:N,:N].astype('f')
kal=np.zeros((N,N),'f')                                                   # kalıp tahtaları: 25 cm'lik yatay sıralar, 2,4 m'lik döküm derzi
for i in range(32): y=i*64;kal[y:y+64]+=rg.uniform(-.5,.5);kal[y:y+2]-=2.2
dz=np.minimum(np.abs((yy%683)-0),683-np.abs(yy%683));kal-=3.5*np.exp(-(dz/3.)**2);dm=np.zeros((N,N),'f')
for i in range(8):
    for j in range(6): cv2.circle(dm,(int(128+i*256),int(114+j*341)),9,1.,-1)
dm=cv2.GaussianBlur(dm,(0,0),1.5);tane=.55*don(1.)+.6*don(3.5);gz=np.clip(don(2.2)-2.35,0,1);yi=don(26,90);kir=don(60);ak=np.clip(don(5,150)-1.9,0,2);pas=np.clip(don(3,110)-2.5,0,2);oy=kal+.5*tane-5*gz-4*dm+.7*don(14)
b=np.float32((138,143,146))[None,None]*(1+.055*tane+0.022*yi+.035*kir+.045*kal-.45*gz-.35*dm)[...,None]
b=b*(1-np.clip(ak*.42,0,.55))[...,None]+np.float32((186,192,196))*np.clip(ak*.42,0,.55)[...,None];b=b*(1-np.clip(pas*.4,0,.6))[...,None]+np.float32((52,78,112))*np.clip(pas*.4,0,.6)[...,None]
def kaydet(ad,c,h,puruz,g=1.6):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*g*.5;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*g*.5;n=np.dstack([-dx,dy,np.full_like(dx,6.)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    cv2.imwrite(K+'T_SL_%s.png'%ad,np.dstack([c.clip(0,255),puruz*255]).clip(0,255).astype('uint8'));cv2.imwrite(K+'T_SL_%s_N.png'%ad,cv2.resize(((n*.5+.5)[:,:,::-1]*255).astype('uint8'),(1024,1024),interpolation=cv2.INTER_AREA))
kaydet('Beton',b,oy,np.clip(.80+.05*tane,0,1))
cat=np.zeros((N,N),'f')                                                   # zemin: mastarlı beton, ince çatlak, yağ, lastik izi, su
for _ in range(13):
    p=rg.uniform(0,N,2);a=rg.uniform(0,6.28);P=[p.copy()]
    for _ in range(90): a+=rg.normal(0,.22);p=p+np.array((math.cos(a),math.sin(a)))*14;P.append(p.copy())
    for ox in(-N,0,N):
        for oy_ in(-N,0,N): cv2.polylines(cat,[np.int32(np.array(P)+(ox,oy_))],False,1.,2 if _%3 else 3,cv2.LINE_AA)
cat=cv2.GaussianBlur(cat,(0,0),.8);yag=np.clip(don(30)-1.75,0,1.0);dam=np.clip(don(7)-2.5,0,1);is_=don(90);su=np.clip((don(75)+.25*don(12)-1.45)*1.25,0,1);hz=.35*tane+.5*don(9)-7*cat
z=np.float32((112,119,123))[None,None]*(1+.06*tane+.06*don(16)+.05*is_-.55*cat)[...,None];z*=(1-.55*np.clip(yag,0,1)-.4*dam)[...,None];z*=(1-.30*su)[...,None]
kaydet('Zemin',z,hz*(1-su),np.clip(.62+.06*tane-.12*np.clip(yag,0,1),0,1)*(1-su)+.11*su)
# ------------------------------------------------ demir ve eşya atlası
def celik(c,h,w,pk=.35): t=rnk(c,h,w,.05,1);p=np.clip((cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),3)*7+gur(h,w,14,9)[...,0]-1.6+pk),0,1)[...,None];return t*(1-p*.8)+rnk((92,54,34),h,w,.12,2)*p*.8
koy('gri',celik((92,98,100),300,600),0,0,120);koy('gri2',celik((70,75,78),300,600,.1),604,0,120);koy('mavi',celik((86,100,108),300,600,.6),1208,0,130);koy('siyah',rnk((30,30,31),120,200),1812,0,120)
koy('sari',celik((186,140,36),120,300,.8),0,304,130);koy('pas',rnk((96,56,36),120,300,.12,2),304,304,215);koy('kirmizi',celik((150,34,26),120,300,.5),608,304,110);koy('krom',rnk((176,178,178),120,200,.03),912,304,30);koy('halat',rnk((40,40,40),120,200),1116,304,170);koy('muslin',rnk((112,105,92),300,400,.05,2)*(1+gur(300,400,24,3)),1320,304,235)
iz=np.full((300,300,3),26,'f');[iz.__setitem__((slice(None),slice(i*15+3,i*15+12)),14) for i in range(20)];[iz.__setitem__((slice(i*30,i*30+7),slice(None)),np.float32((92,90,84))) for i in range(10)];[iz.__setitem__((slice(None),slice(i*15,i*15+3)),np.float32((112,110,104))) for i in range(20)];koy('izgara',iz*(1+gur(300,300,2,.5)),1724,304,120)
# tabelalar: betona doğrudan boyanmış, soyulmuş
def tab(ad,L,x,y,w,h,zem_=(196,150,44)):
    I=Image.new('RGB',(w*2,h*2),zem_);d=ImageDraw.Draw(I)
    for s,py,yk in L: d.text((w,py*h*2),s,font=F_(yk*2),fill=(38,36,32),anchor='mm')
    t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(h,w,2,.5)+gur(h,w,12,2.));m=np.clip((cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),4)*9-1.15)*3,0,1)[...,None];koy(ad,t*(1-m)+np.float32((128,133,136))*m,x,y,200)
tab('t_silo',(('SILO-4',.32,92),('LEVEL 2',.74,66)),0,612,420,230);tab('t_yuk',(('MAX LOAD',.30,74),('150 TONS',.72,74)),424,612,420,230);tab('t_dik',(('CAUTION',.30,70),('SUSPENDED LOADS',.72,46)),848,612,420,230);tab('t_sec',(('SEC-60',.5,60),),1272,612,240,110);tab('t_ust',(('CAPE HALCYON',.5,62),),1516,612,380,100);tab('serit',(),1272,728,600,40)
t=np.zeros((120,600,3),'f');[cv2.fillPoly(t,[np.int32([(i*60-60,120),(i*60-30,120),(i*60+60,0),(i*60+30,0)])],(36,146,196)) for i in range(12)];t[t.sum(2)==0]=(30,30,30);koy('ikaz',t*(1+gur(120,600,2,.6)),1272,772,190)
# dev kapının levhası, dolap yüzleri: resimden
koy('dolap',ac(S,[(1088,523),(1164,528),(1164,586),(1088,580)],300,240),0,850,120);koy('dolap2',ac(S,[(88,606),(122,606),(124,662),(90,662)],180,300),304,850,120);koy('takim',ac(S,[(1530,684),(1572,690),(1572,752),(1530,742)],220,300),488,850,90);koy('kutu',ac(S,[(312,694),(376,686),(376,722),(314,746)],300,220),712,850,110)
koy('isik',np.full((60,60,3),255,'f'),1900,612,20);koy('ahsap',rnk((118,92,60),200,300,.08,2),1016,900,210)
tab('t_ana',(('MAIN LIGHTS',.30,60),('PULL',.72,72)),1240,1500,420,230,(178,176,166))
tab('t_kapak',(('ROOF HATCH',.30,62),('STAND CLEAR BELOW',.72,40)),1240,1740,420,290,(178,176,166))
# tablanın güvertesi: baklava dişli sac, 4 ayrı levha; geçilen yeri parlamış, kenarı paslı, yağ damlamış, köşesi cıvatalı (2,2 m = 500 piksel)
def baklava(toh):
    r=np.random.default_rng(toh);n=500;yy,xx=np.mgrid[0:n,0:n].astype('f');z=np.zeros((n,n),'f');ad_=25.
    for k,sg in((0,1),(1,-1)):
        u=(xx+k*ad_/2)%ad_-ad_/2;v=(yy+k*ad_/2)%ad_-ad_/2;a_=(u*.707+sg*v*.707);b_=(-sg*u*.707+v*.707);z=np.maximum(z,np.clip(1.25-((a_/8.6)**2+(b_/2.5)**2),0,1))
    g=lambda s:(lambda q:q/q.std())(cv2.GaussianBlur(r.normal(0,1,(n,n)).astype('f'),(0,0),s));is_=cv2.Sobel(z,cv2.CV_32F,1,0)*.16+cv2.Sobel(z,cv2.CV_32F,0,1)*.20
    as_=np.clip(.45+.35*g(60)+.12*g(9),0,1);c=np.float32((74,72,67))*(1+.10*g(40)+.05*g(3)+.03*g(.8))[...,None];c=c*(1+is_[...,None]*.9)+np.float32((62,62,60))*(z*as_)[...,None]
    ke=np.minimum(np.minimum(xx,n-1-xx),np.minimum(yy,n-1-yy));pas=np.clip((26-ke)/26+.42*g(7),0,1)*np.clip(.75-z,0,1);c=c*(1-.55*pas[...,None])+np.float32((34,58,92))*.55*pas[...,None];yag=np.clip(g(30)*.9-1.35,0,1);c*=(1-.55*yag)[...,None]
    for _ in range(26): p=r.uniform(0,n,2);t=r.uniform(0,3.1);L=r.uniform(20,110);cv2.line(c,tuple(int(v) for v in p),tuple(int(v) for v in p+L*np.array((math.cos(t),math.sin(t)))),(112,112,110),1,cv2.LINE_AA)
    for x in(18,n-18):
        for y in(18,n//2,n-18): cv2.circle(c,(x,y),9,(40,42,44),-1,cv2.LINE_AA);cv2.circle(c,(x-1,y-1),7,(104,104,100),-1,cv2.LINE_AA);cv2.circle(c,(x,y),3,(60,60,60),-1,cv2.LINE_AA)
    c[ke<3]*=.35;return c
for i in range(4): koy('guv%d'%i,cv2.resize(baklava(70+i),(436,436),interpolation=cv2.INTER_AREA),(i%2)*444,1156+(i//2)*444,95)
cv2.imwrite(K+'T_SL_Esya.png',A)
# ------------------------------------------------ model araçları
MT=['SL_Esya'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod)
exec('def tup('+open('/home/claude/aether9/Tools/a9_dv_bisiklet.py',encoding='utf-8').read().split('def tup(')[1].split('def egri(')[0])
UV4=((0,1),(1,1),(1,0),(0,0));T8=lambda *p:[(a/8.,b/8.) for a,b in p]
pol=lambda r,f,z:(r*math.cos(f),r*math.sin(f),z);D2R=math.radians
def bit(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.03);[x.__setattr__('smooth',True) for x in b.faces];[e.__setattr__('smooth',e.calc_face_angle(0)<.6) for e in b.edges];b.to_mesh(me);b.free();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons),ml);V.clear();F.clear();U.clear();M.clear()
RS,ZD,ZT=22.,14.5,21.5;NS=112;KG,KY=3.8,9.4;OG=[(D2R(118),1.7,3.2),(D2R(-118),1.7,3.2)]            # kapı yarı genişliği, yüksekliği; yan odalar (açı, yarı en, boy)
# ------------------------------------------------ KABUK
MT[0]='SL_Beton';fk=math.asin(KG/RS)
def duvar(f0,f1,z0,z1,r=RS): q([pol(r,f1,z0),pol(r,f0,z0),pol(r,f0,z1),pol(r,f1,z1)],T8((-f1*r,-z0),(-f0*r,-z0),(-f0*r,-z1),(-f1*r,-z1)))
kes=[(-fk,fk,KY)]+[(f-w/RS,f+w/RS,h) for f,w,h in OG]
ac_=sorted(set([2*math.pi*i/NS-math.pi for i in range(NS+1)]+[x for a,b,_ in kes for x in(a,b)]))
for f0,f1 in zip(ac_,ac_[1:]):
    if f1-f0<1e-6: continue
    m=(f0+f1)/2;b0=0.
    for a,b,h in kes:
        if a<m<b: b0=h
    for z0,z1 in zip([b0]+[z for z in(3.,6.,9.6,12.) if z>b0+.01],[z for z in(3.,6.,9.6,12.) if z>b0+.01]+[ZD]): duvar(f0,f1,z0,z1)
def kub(t): a=t*math.pi/2;return RS*math.cos(a)**.92 if t<1 else 0.,ZD+.7+(ZT-ZD-.7)*math.sin(a)
for f0,f1 in zip(ac_,ac_[1:]):                                            # kuşak kirişi ve kubbe
    if f1-f0<1e-6: continue
    for (r0,z0),(r1,z1) in(((RS,ZD),(RS-.55,ZD+.15)),((RS-.55,ZD+.15),(RS-.55,ZD+.8)),((RS-.55,ZD+.8),(RS,ZD+.8))): q([pol(r0,f1,z0),pol(r0,f0,z0),pol(r1,f0,z1),pol(r1,f1,z1)],T8((-f1*RS,-z0),(-f0*RS,-z0),(-f0*RS,-z1-abs(r1-r0)),(-f1*RS,-z1-abs(r1-r0))))
RK=5.;tk=float(np.interp(-RK,[-kub(t)[0] for t in np.linspace(0,.999,2000)],np.linspace(0,.999,2000)));kp=[(RS,ZD+.8)]+[kub(t) for t in np.linspace(.03,tk,9)[1:]];ln=np.cumsum([0]+[math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(kp,kp[1:])])      # tepe açıklığı: yarıçap 5 m, üstünde iki sürgülü kapak
for i in range(56):
    f0,f1=[2*math.pi*(i+e)/56 for e in(0,1)]
    for j in range(8): (r0,z0),(r1,z1)=kp[j],kp[j+1];q([pol(r0,f1,z0),pol(r0,f0,z0),pol(r1,f0,z1),pol(r1,f1,z1)],T8((-f1*r0,-ln[j]),(-f0*r0,-ln[j]),(-f0*r1,-ln[j+1]),(-f1*r1,-ln[j+1])))
for i in range(28):                                                       # kaburgalar
    f=2*math.pi*(i+.5)/28;t=np.array((-math.sin(f),math.cos(f),0))
    for j in range(8):
        (r0,z0),(r1,z1)=kp[j],kp[j+1];w0,w1=[.22*min(1,r/9+.35) for r in(r0,r1)];a,b=np.array(pol(r0,f,z0)),np.array(pol(r1,f,z1));n=np.cross(t,b-a);n/=np.linalg.norm(n);n*=-1 if n[2]>0 else 1;d=n*.42
        q([a+t*w0+d,a-t*w0+d,b-t*w1+d,b+t*w1+d],T8((0,ln[j]),(.44,ln[j]),(.44,ln[j+1]),(0,ln[j+1])))
        for s in(1,-1): P=[a+t*w0*s,a+t*w0*s+d,b+t*w1*s+d,b+t*w1*s];q(P if s>0 else P[::-1],T8(*((0,ln[j]),(.42,ln[j]),(.42,ln[j+1]),(0,ln[j+1])))[::1 if s>0 else -1])
r0,z0=kp[-1];ZK=z0+2.                                                      # kuyu: 2 m kalınlık; ağzında çelik halka
for i in range(56):
    f0,f1=[2*math.pi*(i+e)/56 for e in(0,1)];q([pol(r0,f1,z0),pol(r0,f0,z0),pol(r0,f0,ZK),pol(r0,f1,ZK)],T8((-f1*r0,-z0),(-f0*r0,-z0),(-f0*r0,-ZK),(-f1*r0,-ZK)))
# zemin: asansör çukuru açık
PX0,PX1,PY=-8.6,5.0,9.4;MT[0]='SL_Zemin';gx=sorted(set(list(np.arange(-22,22.1,2.2))+[PX0,PX1]));gy=sorted(set(list(np.arange(-22,22.1,2.2))+[-PY,PY]))
for x0,x1 in zip(gx,gx[1:]):
    for y0,y1 in zip(gy,gy[1:]):
        if (PX0<=x0+1e-6 and x1<=PX1+1e-6 and -PY<=y0+1e-6 and y1<=PY+1e-6) or min(abs(x0),abs(x1))**2+min(abs(y0),abs(y1))**2>23.5**2: continue
        q([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],T8((x0,y0),(x1,y0),(x1,y1),(x0,y1)))
MT[0]='SL_Beton';CZ=-5.2
for a,b in(((PX0,-PY),(PX1,-PY)),((PX1,-PY),(PX1,PY)),((PX1,PY),(PX0,PY)),((PX0,PY),(PX0,-PY))): L=math.hypot(b[0]-a[0],b[1]-a[1]);q([(*a,0),(*b,0),(*b,CZ),(*a,CZ)][::-1],T8((0,0),(L,0),(L,-CZ),(0,-CZ))[::-1])
MT[0]='SL_Zemin';q([(PX0,-PY,CZ),(PX1,-PY,CZ),(PX1,PY,CZ),(PX0,PY,CZ)],T8((0,0),(13.6,0),(13.6,18.8),(0,18.8)))
# yan odalar ve kapı boğazı
MT[0]='SL_Beton'
for f,w,h in OG:
    e=np.array((math.cos(f),math.sin(f),0));t=np.array((-e[1],e[0],0));ri=math.sqrt(RS*RS-w*w);P=lambda d,y,z:tuple(e*(ri+d)+t*y+np.array((0,0,z)));L=5.
    for y,s in((-w,1),(w,-1)): v=[P(0,y,0),P(L,y,0),P(L,y,h),P(0,y,h)];q(v[::s],T8((0,0),(L,0),(L,-h),(0,-h))[::s])
    q([P(L,-w,0),P(L,w,0),P(L,w,h),P(L,-w,h)][::-1],T8((0,0),(2*w,0),(2*w,-h),(0,-h))[::-1]);q([P(0,-w,h),P(0,w,h),P(L,w,h),P(L,-w,h)][::-1],T8((0,0),(2*w,0),(2*w,L),(0,L))[::-1]);MT[0]='SL_Zemin';q([P(-.4,-w,.004),P(L,-w,.004),P(L,w,.004),P(-.4,w,.004)],T8((0,0),(L,0),(L,2*w),(0,2*w)));MT[0]='SL_Beton'
XK=math.sqrt(RS*RS-KG*KG);XB=XK+3.;TR,TH=3.1,3.0                           # kapı boğazı 3 m; tünel: yarıçap 3,1 kemer, 3 m düz duvar
for y,s in((-KG,1),(KG,-1)): v=[(XK,y,0),(XB,y,0),(XB,y,KY),(XK,y,KY)];q(v[::s],T8((0,0),(3,0),(3,-KY),(0,-KY))[::s])
q([(XK,-KG,KY),(XK,KG,KY),(XB,KG,KY),(XB,-KG,KY)][::-1],T8((0,0),(7.6,0),(7.6,3),(0,3))[::-1]);MT[0]='SL_Zemin';q([(XK-.4,-KG,.003),(XB,-KG,.003),(XB,KG,.003),(XK-.4,KG,.003)],T8((0,0),(3.4,0),(3.4,7.6),(0,7.6)));MT[0]='SL_Beton'
kem=[(-TR,0),(-TR,TH)]+[(-TR*math.cos(a),TH+TR*math.sin(a)) for a in np.linspace(0,math.pi,17)[1:-1]]+[(TR,TH),(TR,0)]
dis=[(-KG,0),(-KG,TH)]+[(max(-KG,min(KG,-9*math.cos(a))),min(KY,TH+9*math.sin(a))) for a in np.linspace(0,math.pi,17)[1:-1]]+[(KG,TH),(KG,0)]
for (a,b),(c,d) in zip(zip(kem,kem[1:]),zip(dis,dis[1:])): v=[(XB,a[0],a[1]),(XB,b[0],b[1]),(XB,d[0],d[1]),(XB,c[0],c[1])];q(v,T8(*[(p[1],-p[2]) for p in v]))
def ice(p):                                                               # nokta silonun içindeki boşlukta mı?
    x,y,z=p;r=math.hypot(x,y)
    if PX0<x<PX1 and abs(y)<PY and CZ<z<=.001: return True
    if z<0: return False
    if XK-.5<x<XB and abs(y)<KG and z<KY: return True
    for f,w,h in OG:
        d=x*math.cos(f)+y*math.sin(f);t=-x*math.sin(f)+y*math.cos(f);ri=math.sqrt(RS*RS-w*w)
        if ri-.5<d<ri+5 and abs(t)<w and z<h: return True
    if r>=RS: return False
    if z<ZD: return True
    if z<ZD+.8: return r<RS-.55*min(1,(z-ZD)/.15)
    if r<kp[-1][0]: return z<ZK
    for (r0,z0),(r1,z1) in zip(kp,kp[1:]):
        if r1<=r<=r0: return z<z0+(z1-z0)*(r0-r)/(r0-r1)
    return z<kp[0][1]
def cevir(ice):                                                           # beton ve zemin yüzleri oyuncunun durduğu boşluğa bakar (tek yüzlü malzeme)
    n=0
    for i,f in enumerate(F):
        if M[i] not in('SL_Beton','SL_Zemin'): continue
        P=np.array([V[k] for k in f],float);c=P.mean(0);m=np.zeros(3)
        for a,b in zip(P,np.roll(P,-1,0)): m+=np.cross(a-c,b-c)
        L=np.linalg.norm(m)
        if L<1e-9: continue
        m*=.04/L
        if not ice(c+m) and ice(c-m): F[i]=tuple(f)[::-1];U[i]=list(U[i])[::-1];n+=1
    print('çevrilen yüz',n)
cevir(ice);bit('SM_SL_Kabuk')
# ------------------------------------------------ TÜNEL parçası: 14 m, uç uca dizilir (x 0..14)
TL=14.;MT[0]='SL_Beton';kl=np.cumsum([0]+[math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(kem,kem[1:])])
for i,(a,b) in enumerate(zip(kem,kem[1:])):
    for x0 in np.arange(0,TL,3.5): q([(x0,a[0],a[1]),(x0+3.5,a[0],a[1]),(x0+3.5,b[0],b[1]),(x0,b[0],b[1])],T8((x0,-kl[i]),(x0+3.5,-kl[i]),(x0+3.5,-kl[i+1]),(x0,-kl[i+1])))
for x in(3.5,10.5):                                                       # takviye kuşağı
    for a,b in zip(kem,kem[1:]):
        c=lambda p,k:(p[0]*(1-k/3.4),p[1]-(k*.0 if p[1]<=TH else k*(p[1]-TH)/3.1));A1,B1=c(a,.16),c(b,.16)
        q([(x-.25,*A1),(x+.25,*A1),(x+.25,*B1),(x-.25,*B1)],T8((0,0),(.5,0),(.5,.6),(0,.6)));q([(x-.25,*a),(x-.25,*A1),(x-.25,*B1),(x-.25,*b)],T8((0,0),(.16,0),(.16,.6),(0,.6)));q([(x+.25,*A1),(x+.25,*a),(x+.25,*b),(x+.25,*B1)],T8((0,0),(.16,0),(.16,.6),(0,.6)))
MT[0]='SL_Zemin'
for x0 in np.arange(0,TL,3.5):
    for y0,y1 in((-TR,-.9),(-.9,.9),(.9,TR)): z=0. if y0!=-.9 else -.012;q([(x0,y0,z),(x0+3.5,y0,z),(x0+3.5,y1,z),(x0,y1,z)],T8((x0,y0),(x0+3.5,y0),(x0+3.5,y1),(x0,y1)))
MT[0]='SL_Esya'
for y in(-.72,.72): ku((TL/2,y,.012),(TL,.065,.05),'krom');[ku((TL/2,y+o,.004),(TL,.05,.016),'pas') for o in(-.07,.07)]
for y,z,r in((-2.94,2.55,.055),(-2.94,2.72,.04),(-2.94,2.86,.03),(2.95,2.62,.07),(2.95,2.82,.035)): bo((0,y,z),(TL,y,z),r,'gri2',7);[ku((x,y,z),(.06,.10,.14),'pas') for x in(1.75,5.25,8.75,12.25)]
def kafes(c,ek,ad=True):                                                  # duvar lambası: ampul, kafes, gövde
    c=np.array(c,float);d=np.array(ek,float);ku(c-d*.02,(.16 if d[0]==0 else .06,.06 if d[0]==0 else .16,.16),'gri2');bo(c,c+d*.05,.075,'gri2',10);tup([c+d*.05,c+d*.15,c+d*.20],[.050,.055,.02],'isik',8);[tup([c+d*.05+np.array(o),c+d*.17+np.array(o)*.9,c+d*.235],.005,'pas',4) for o in((0,0,.075),(0,0,-.075),(.075*(d[0]==0),.075*(d[0]!=0),0),(-.075*(d[0]==0),-.075*(d[0]!=0),0))]
kafes((3.5+3.5,-3.04,3.55),(0,1,0));kafes((0+.01,3.04,3.55),(0,-1,0))
def icet(p):
    x,y,z=p
    if z<-.012: return False
    k=TR if min(abs(x-3.5),abs(x-10.5))>.25 else TR*(1-.16/3.4);u=3. if k==TR else TH
    return abs(y)<k if z<TH else math.hypot(y,z-TH)<(TR if k==TR else TR-.155)*math.cos(math.pi/32)
cevir(icet);bit('SM_SL_Tunel')
# ------------------------------------------------ DEMİR: balkonlar, merdivenler, kapı kanatları, asansör tablası, lambalar, eşya
def kork(P,ad='gri',b=1.05,ara=1.8):                                     # korkuluk: iki yatay boru, etek sacı, direkler
    P=[np.array(p,float) for p in P];u=np.array((0,0,1.))
    for h in(b,b*.55): [bo(a+u*h,c+u*h,.022,ad,6) for a,c in zip(P,P[1:])]
    for a,c in zip(P,P[1:]):
        L=np.linalg.norm(c-a);n=max(1,round(L/ara));[bo(a+(c-a)*i/n,a+(c-a)*i/n+u*b,.022,ad,6) for i in range(n)];t=(c-a)/L;q([a+u*.01,c+u*.01,c+u*.11,a+u*.11],[bol(ad,*v) for v in UV4]);q([c+u*.01,a+u*.01,a+u*.11,c+u*.11],[bol(ad,*v) for v in UV4])
    bo(P[-1],P[-1]+u*b,.022,ad,6)
def balkon(z,f0,f1,gen=1.7):
    n=int(abs(f1-f0)*RS/1.6);fs=np.linspace(f0,f1,n+1);ri=RS-gen
    for i,(a,b) in enumerate(zip(fs,fs[1:])):
        q([pol(RS,a,z),pol(ri,a,z),pol(ri,b,z),pol(RS,b,z)] if b<a else [pol(ri,a,z),pol(RS,a,z),pol(RS,b,z),pol(ri,b,z)],[bol('izgara',*v) for v in((0,0),(1,0),(1,1),(0,1))]);v=[pol(ri,a,z-.04),pol(RS,a,z-.04),pol(RS,b,z-.04),pol(ri,b,z-.04)];q(v[::-1] if b>a else v,[bol('gri2',*u) for u in UV4])
        q([pol(ri,a,z-.24),pol(ri,b,z-.24),pol(ri,b,z+.02),pol(ri,a,z+.02)][::1 if b<a else -1],[bol('gri',*u) for u in UV4][::1 if b<a else -1])
        if i%2==0: tup([pol(ri+.12,a,z-.12),pol(RS-.03,a,z-1.35)],.05,'gri',6);bo(pol(ri+.05,a,z-.12),pol(RS,a,z-.12),.05,'gri2',4)
    ag=[D2R(k) for k in((53,56.5) if z<5 else (70,73.5))];K1=[f for f in np.linspace(f0,f1,3*n+1)]
    for bolum in([f for f in K1 if abs(f)<ag[0]]+[math.copysign(ag[0],f1)],[math.copysign(ag[1],f1)]+[f for f in K1 if abs(f)>ag[1]]):
        if len(bolum)>1 and abs(bolum[0]-bolum[-1])>.02: kork([pol(ri+.03,f,z+.02) for f in bolum])
    e_=math.copysign(1,f1);(kork([pol(ri+.03,f0,z+.02),pol(RS-.04,f0,z+.02)]) if z>5 else None);kork([pol(ri+.03,f1,z+.02),pol(RS-.04,f1,z+.02)])
    return ri
def sahan(z,a0,a1,r0_,r1_,acik):                                          # sahanlık: ızgara taban, payanda; acik: korkuluksuz kenarlar
    n=4;fs=np.linspace(a0,a1,n+1)
    for a,b in zip(fs,fs[1:]): v=[pol(r0_,a,z),pol(r1_,a,z),pol(r1_,b,z),pol(r0_,b,z)];v=v if b>a else v[::-1];q(v,[bol('izgara',*u) for u in UV4]);w=[(x_,y_,z_-.04) for x_,y_,z_ in v];q(w[::-1],[bol('gri2',*u) for u in UV4]);u_=[pol(r0_,a,z-.22),pol(r0_,b,z-.22),pol(r0_,b,z+.02),pol(r0_,a,z+.02)];q(u_ if b<a else u_[::-1],[bol('gri',*u) for u in UV4])
    for f in(a0,a1): bo(pol(r0_,f,z-.12),pol(RS,f,z-.12),.05,'gri2',4);tup([pol(r0_+.1,f,z-.12),pol(RS-.03,f,z-1.75)],.05,'gri',6)
    if 'ic' not in acik: kork([pol(r0_+.03,f,z+.02) for f in fs])
    if 'a0' not in acik: kork([pol(r0_+.03,a0,z+.02),pol(r1_-.03,a0,z+.02)])
    if 'a1' not in acik: kork([pol(r0_+.03,a1,z+.02),pol(r1_-.03,a1,z+.02)])
Z1,Z2=4.3,9.0;f1_,f2_=D2R(34),D2R(46)
for s in(1,-1): balkon(Z1,s*f1_,s*D2R(178.5));balkon(Z2,s*f2_,s*D2R(178.5))
def merd(a,b,gen=.95):                                                    # a alt, b üst; açık basamak, iki limon kirişi, korkuluk
    a,b=np.array(a,float),np.array(b,float);d=b-a;h=np.array((d[0],d[1],0));L=np.linalg.norm(h);h/=L;w=np.array((-h[1],h[0],0));n=int(round(d[2]/.20))
    for i in range(n): c=a+d*(i+.5)/n;D=np.array((h,w,(0,0,1.))).T;ku(c,(.27,gen,.035),'izgara',D=D)
    for s in(-1,1): tup([a+w*s*gen/2,b+w*s*gen/2],.055,'gri',4);kork([a+w*s*gen/2,b+w*s*gen/2],ara=1.3,b=.98)
for s in(1,-1):
    a=np.array(pol(RS-.95,s*f1_,Z1));k=pol(RS-2.9,s*(f1_-D2R(9)),0);merd(np.array(pol(RS-3.0,s*D2R(52),0))+(0,0,0),np.array(pol(RS-2.15,s*(f1_+.02),Z1)))
    merd(np.array(pol(RS-2.15,s*D2R(56.4),Z1)),np.array(pol(RS-2.15,s*D2R(70.),Z2)))
    sahan(Z1,s*D2R(29.5),s*D2R(34.1),RS-3.1,RS,('a1',));sahan(Z1,s*D2R(53),s*D2R(56.5),RS-3.1,RS-1.7,('a1',));sahan(Z2,s*D2R(70),s*D2R(73.5),RS-3.1,RS-1.7,('a0',))
    f=s*D2R(100)                                                           # gemi merdiveni, sırt kafesi
    for z0,z1 in((Z1,Z2),): e=np.array((math.cos(f),math.sin(f),0));t=np.array((-e[1],e[0],0));c=e*(RS-.32);[bo(c+t*o+(0,0,z0),c+t*o+(0,0,z1+1.05),.022,'gri',6) for o in(-.22,.22)];[bo(c-t*.22+(0,0,z),c+t*.22+(0,0,z),.013,'gri2',5) for z in np.arange(z0+.3,z1+.9,.30)];[boru([c+t*(.36*math.cos(a))-e*(.70*math.sin(a))+(0,0,z) for a in np.linspace(0,math.pi,7)],.012,'gri2',4) for z in np.arange(z0+2.3,z1+.9,.9)]
# dev kapı: üst kiriş, menteşe kuleleri, iki kanat içeri açık
ku((XK-.35,0,KY+.45),(1.0,2*KG+3.2,.9),'gri2');[ku((XK-.35,y,KY/2),(.8,.55,KY),'gri2') for y in(-KG-.3,KG+.3)];ku((XK-1.0,0,KY+.30),(.35,2*KG+2.0,.28),'gri');q([(XK-.87,1.6,KY+.12),(XK-.87,-1.6,KY+.12),(XK-.87,-1.6,KY+.80),(XK-.87,1.6,KY+.80)],[bol('t_ust',*v) for v in UV4])
for s in(1,-1):
    a=D2R(72);h=np.array((XK-.85,s*(KG+.05),0));e=np.array((-math.sin(a)*1.0,s*math.cos(a),0));e=np.array((-math.cos(D2R(38)),s*math.sin(D2R(38)),0));w=np.array((-e[1],e[0],0));D=np.array((e,w,(0,0,1.))).T;c=h+e*1.95;ku(c+(0,0,KY/2),(3.8,.16,KY-.1),'mavi',D=D)
    for sy in(1,-1):
        for i in range(5): ku(h+e*(.1+i*.925)+w*sy*.16+(0,0,KY/2),(.12,.18,KY-.15),'mavi',D=D)
        for z in np.linspace(.12,KY-.15,6): ku(c+w*sy*.16+(0,0,z),(3.75,.18,.14),'gri',D=D)
    [bo(h+(0,0,z-.3),h+(0,0,z+.3),.17,'pas',10) for z in(1.2,4.7,8.2)]
# asansör tablası: 13 x 18, üstü 1,15 m; iki hidrolik silindir
TX0,TX1,TY,TZ=PX0+.45,PX1-.45,PY-.45,1.15;cx=(TX0+TX1)/2
for i in range(6):
    for j in range(8): x0,x1=[TX0+(TX1-TX0)*(i+e)/6 for e in(0,1)];y0,y1=[-TY+2*TY*(j+e)/8 for e in(0,1)];ku(((x0+x1)/2,(y0+y1)/2,TZ-.035),(x1-x0-.012,y1-y0-.012,.06),'gri2');gv='guv%d'%((i*7+j*3+i*j)%4);[q([(x0+(x1-x0)*a_/5+(.006 if a_==0 else 0),y0+(y1-y0)*b_/5+(.006 if b_==0 else 0),TZ),(x0+(x1-x0)*(a_+1)/5-(.006 if a_==4 else 0),y0+(y1-y0)*b_/5+(.006 if b_==0 else 0),TZ),(x0+(x1-x0)*(a_+1)/5-(.006 if a_==4 else 0),y0+(y1-y0)*(b_+1)/5-(.006 if b_==4 else 0),TZ),(x0+(x1-x0)*a_/5+(.006 if a_==0 else 0),y0+(y1-y0)*(b_+1)/5-(.006 if b_==4 else 0),TZ)],[bol(gv,u_/5,1-v_/5) for u_,v_ in((a_,b_),(a_+1,b_),(a_+1,b_+1),(a_,b_+1))]) for a_ in range(5) for b_ in range(5)]
# kenar kirişleri: ışık köşe noktalarında pişer; uzun tek parça simsiyah çıkıyordu. 1,2 m'lik saclar, takviye dikmeleri, perçin sırası ve ikaz bandı (26 Aralık 20:45)
def kiris(a,b,n,dis):                                                     # a, b: kirişin iki ucu (x,y); dis: dışa bakan yön
    a,b,dis=np.array(a,float),np.array(b,float),np.array(dis,float);t=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(b-a);D=np.array(((*t,0),(*dis,0),(0,0,1.))).T;g_=L/n
    for i in range(n):
        c=a+t*g_*(i+.5);ku((*c,TZ-.44),(g_-.008,.10,.66),'gri',D=D);[ku((*c,TZ-z),(g_-.008,.34,.05),'gri2',D=D) for z in(.09,.77)]
        ku((*(c+dis*.056),TZ-.185),(g_-.008,.014,.13),'ikaz',D=D);e=a+t*g_*i;ku((*(e+dis*.10),TZ-.47),(.05,.10,.52),'gri2',D=D)
        for k in range(5): f=a+t*g_*(i+.1+.2*k)+dis*.05;[bo((*f,TZ-z),(*(f+dis*.014),TZ-z),.014,'gri2',5) for z in(.30,.70)]
for y in(-1,1): kiris((TX0,y*(TY-.12)),(TX1,y*(TY-.12)),10,(0,y))
for s,x in((-1,TX0+.12),(1,TX1-.12)): kiris((x,-TY),(x,TY),15,(s,0))
kork([(TX0+.1,-TY+.1,TZ),(TX0+.1,TY-.1,TZ),(TX1-.1,TY-.1,TZ),(TX1-.1,1.2,TZ)]);kork([(TX1-.1,-1.2,TZ),(TX1-.1,-TY+.1,TZ),(TX0+.1,-TY+.1,TZ)])
merd((TX1+1.75,0,0),(TX1+.05,0,TZ),1.5)
for s in(1,-1): tup([(cx-1.5,s*1.4,CZ+.3),(cx-1.5,s*4.2,-1.9)],.26,'gri2',14);tup([(cx-1.5,s*4.2,-1.9),(cx-1.5,s*7.1,TZ-.85)],.15,'krom',12);tup([(cx+1.5,s*1.4,CZ+.3),(cx+1.5,s*4.2,-1.9)],.26,'gri2',14);tup([(cx+1.5,s*4.2,-1.9),(cx+1.5,s*7.1,TZ-.85)],.15,'krom',12)
ku((cx,0,CZ+.2),(4.4,3.6,.4),'gri2')
# çukurun ikaz çizgisi, zemin boyaları, ızgaralar
def yer_(x0,x1,y0,y1,ad,z=.006): q([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[bol(ad,*v) for v in((0,1),(1,1),(1,0),(0,0))])
G=.55;[yer_(PX0-G-.12,PX1+G+.12,y-.06,y+.06,'serit') for y in(-PY-G,PY+G)];[yer_(x-.06,x+.06,-PY-G,PY+G,'serit') for x in(PX0-G,)];[yer_(PX1+G-.06,PX1+G+.06,a,b,'serit') for a,b in((-PY-G,-1.6),(1.6,PY+G))]
for y in(-4.6,0,4.6): yer_(-20,PX0-G-.6,y-.05,y+.05,'serit')
for y in(-2.8,3.6): yer_(-13.2,-11.4,y,y+1.8,'izgara',.008)
for y in(-.72,.72): ku(((PX1+.7+XB)/2,y,.012),(XB-PX1-.7,.065,.05),'krom')
# duvardaki yazılar ve sarı hat
for f,ad,w,h in((150,'t_silo',2.3,1.26),(-150,'t_yuk',2.3,1.26),(-128,'t_dik',2.0,1.1),(133,'t_sec',1.2,.55)):
    f=D2R(f);r=RS-.02;d=w/2/RS;n=4
    for i in range(n): a,b=[f+d-2*d*(i+e)/n for e in(0,1)];q([pol(r,a,7.3-h/2),pol(r,b,7.3-h/2),pol(r,b,7.3+h/2),pol(r,a,7.3+h/2)],[bol(ad,(i+u)/n,v) for u,v in UV4])
for s in(1,-1):
    for i in range(46):
        a,b=[s*D2R(72+i*2.3+e*2.3) for e in(0,1)]
        if any(abs(math.degrees(a)-c)<k or abs(math.degrees(b)-c)<k for c,k in((150,3.4),(-150,3.4),(-128,3.0),(133,2.0))): continue
        a,b=max(a,b),min(a,b);r=RS-.015;q([pol(r,a,7.25),pol(r,b,7.25),pol(r,b,7.40),pol(r,a,7.40)],[bol('serit',*v) for v in UV4])
# sarkan kafesli lambalar ve duvar floresanları
LA=[(-6.5,7.2,11.2),(-6.5,-7.2,11.2),(5.4,5.6,12.0),(5.4,-5.6,12.0),(-14.5,0,12.4)];LF=[(150,11.6),(-150,11.6),(118,3.62),(-118,3.62),(88,11.6),(-88,11.6)]
for x,y,z in LA:
    zt=np.interp(math.hypot(x,y),[p[0] for p in kp[::-1]],[p[1] for p in kp[::-1]]);bo((x,y,z+.55),(x,y,zt),.022,'gri2',6);don=[(.09,.55),(.11,.36),(.20,.28),(.44,.06),(.46,.0)]
    for (r0,z0),(r1,z1) in zip(don,don[1:]):
        for j in range(18): a,b=[2*math.pi*(j+e)/18 for e in(0,1)];P=[(x+r0*math.cos(a),y+r0*math.sin(a),z+z0),(x+r1*math.cos(a),y+r1*math.sin(a),z+z1),(x+r1*math.cos(b),y+r1*math.sin(b),z+z1),(x+r0*math.cos(b),y+r0*math.sin(b),z+z0)];q(P,[bol('gri',*v) for v in UV4]);q([(p[0],p[1],p[2]-.012) for p in P[::-1]],[bol('krom',*v) for v in UV4])
    q([(x+.36*math.cos(2*math.pi*j/16),y+.36*math.sin(2*math.pi*j/16),z+.02) for j in range(16)][::-1],[bol('isik',.5,.5)]*16);[boru([(x+.46*math.cos(a)*k,y+.46*math.sin(a)*k,z-.20*math.sqrt(max(0,1-k*k))) for k in np.linspace(-1,1,9)],.007,'gri2',4) for a in np.arange(5)*math.pi/5]
for f,z in LF:
    f=D2R(f);e=np.array((math.cos(f),math.sin(f),0));t=np.array((-e[1],e[0],0));D=np.array((e,t,(0,0,1.))).T;c=e*(RS-.14)+(0,0,z);ku(c,(.16,1.5,.14),'gri',D=D);tup([c-e*.10-t*.68+(0,0,-.03),c-e*.10+t*.68+(0,0,-.03)],.028,'isik',8)
# duvar dibi: panolar, borular, kablolar, takım arabaları, dolaplar, variller
def dip(f,ol,ad,z=0.,kn='gri2',r=0.):
    f=D2R(f);e=np.array((math.cos(f),math.sin(f),0));t=np.array((-e[1],e[0],0));D=np.array((e,t,(0,0,1.))).T;ku(e*(RS-.06-ol[0]/2-r)+(0,0,z+ol[2]/2),ol,kn,{1:ad},D)
for f in(-62,-65.4,-68.8): dip(f,(.5,1.2,1.95),'dolap')
for f,z in((142,1.25),(145.5,1.1),(139,1.7),(-140,1.3),(-143,1.5),(100,1.3),(-96,1.35)): dip(f,(.24,.62,.95),'dolap2',z)
for f in(142,145.5,139,-140,-143,100,-96): g=D2R(f);[bo(pol(RS-.07,g+o,2.1),pol(RS-.07,g+o,Z1-.1),.022,'gri2',5) for o in(-.006,.004)]
for z,r_ in((3.45,.05),(3.6,.035),(12.3,.05)):
    for s in(1,-1): boru([pol(RS-.10,s*D2R(a),z) for a in np.arange(24 if z<5 else 14,178,4)],r_,'gri2',5)
dip(-133,(.55,1.0,1.25),'takim',.12,'kirmizi',.3);dip(-136.5,(.5,.8,.9),'takim',.12,'kirmizi',.3);dip(80,(.55,1.1,1.0),'takim',.12,'kirmizi',.3);dip(83.5,(.5,.7,.7),'takim',.1,'kirmizi',.3)
def araba(x,y,yaw):                                                       # takım arabası: iki raf, tekerler
    c,s=math.cos(yaw),math.sin(yaw);D=np.array(((c,-s,0),(s,c,0),(0,0,1.)));o=np.array((x,y,0.));[ku(o+(0,0,z),(1.1,.62,.05),'gri',D=D) for z in(.28,.86)];[bo(o+D@np.array((a*.5,b*.27,.10)),o+D@np.array((a*.5,b*.27,1.0)),.018,'gri2',5) for a in(-1,1) for b in(-1,1)];[bo(o+D@np.array((a*.5,b*.27-.025,.06)),o+D@np.array((a*.5,b*.27+.025,.06)),.06,'siyah',8) for a in(-1,1) for b in(-1,1)]
    for i in range(6): p=D@np.array((rg.uniform(-.45,.45),rg.uniform(-.2,.2),0));ku(o+p+(0,0,.86+.07),(rg.uniform(.08,.22),rg.uniform(.05,.14),.10),['kirmizi','krom','siyah','ahsap','sari','gri'][i],D=D)
for a in((-13.0,-9.2,.5),(-9.5,14.2,2.7),(-3,-15.8,.1),(9.5,-14.6,1.2),(-16.6,8.6,1.0)): araba(*a)
x,y=-13.6,7.6;D=np.eye(3);ku((x,y,.62),(1.5,.8,.95),'gri2',{3:'kutu',1:'kutu'});[bo((x+a,y+b-.05,.10),(x+a,y+b+.05,.10),.10,'siyah',10) for a in(-.5,.5) for b in(-.33,.33)]
for x,y in((-18.6,8.2),(-17.9,9.0),(-18.9,-6.4),(12.6,14.6),(13.3,14.0)): bo((x,y,0),(x,y,.88),.29,'sari' if y<0 else 'gri2',16);[bo((x,y,z-.012),(x,y,z+.012),.305,'pas',16) for z in(.29,.59,.87)]
for k,(P0) in enumerate((((-10.5,-9.9),(-12.5,-11.5),(-15,-10.2),(-16.6,-12.6),(-18,-13.4)),((-9,10.2),(-11,12),(-14,11.2),(-15.6,14.6)))):
    for w in range(3): boru([(a+.10*w+.06*math.sin(i*2+w),b+.12*w,.03) for i,(a,b) in enumerate(P0)],.024,'halat',5)
for x,y,r in((-16.2,11.9,.62),(-15.9,-11.6,.55)): [boru([(x+(r-.05*k)*math.cos(t),y+(r-.05*k)*math.sin(t),.03+.035*k) for t in np.linspace(0,2*math.pi,17)],.026,'halat',5) for k in range(4)]
def iskele(x,y,z,h):                                                      # araçların yanındaki tekerlekli çalışma iskelesi
    [bo((x+a,y+b,z),(x+a,y+b,z+h+1.0),.024,'krom',6) for a in(-.6,.6) for b in(-.5,.5)];ku((x,y,z+h),(1.3,1.1,.05),'izgara');[bo((x-.6,y+b,z+k),(x+.6,y+b,z+k),.018,'krom',5) for b in(-.5,.5) for k in(.4,h*.5,h+.5,h+1.0)];[bo((x+a,y-.5,z+k),(x+a,y+.5,z+k),.018,'krom',5) for a in(-.6,.6) for k in np.arange(.3,h+.2,.32)]
iskele(cx-3.6,1.1,TZ,1.5);iskele(cx+3.4,6.9,TZ,2.1);iskele(cx+1.6,-1.1,TZ,1.3)
[ku((x,y,z),(1.2,1.2,1.0),'ahsap') for x,y,z in((12.4,-13.2,.5),(13.7,-12.3,.5),(12.9,-12.9,1.5))]
# ------------------------------------------------ tozlu örtüler: aracın üst yüzeyine düşen bez (Tools/a9_sl_ortu.py'nin yükseklik haritası)
import json
if os.path.exists(K+'ortu.json'):
    for ad,(P,Fo) in json.load(open(K+'ortu.json')).items():               # bez bir kez bölünüp yumuşatılır
        bpy.ops.wm.read_factory_settings(use_empty=True);om=bpy.data.meshes.new('o');om.from_pydata([p[:3] for p in P],[],[tuple(f) for f in Fo]);ul=om.uv_layers.new(name='k');ul.data.foreach_set('uv',np.float32([c for f in Fo for i in f for c in P[i][3:5]]));oo=bpy.data.objects.new('o',om);bpy.context.scene.collection.objects.link(oo)
        sm=oo.modifiers.new('y','SMOOTH');sm.factor=.35;sm.iterations=2;sb=oo.modifiers.new('s','SUBSURF');sb.levels=1;ev=oo.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();ek=ev.uv_layers[0].data
        for f in ev.polygons: q([tuple(ev.vertices[i].co) for i in f.vertices],[bol('muslin',abs((ek[l].uv[0]*.25)%2-1),abs((ek[l].uv[1]*.25)%2-1)) for l in f.loop_indices])
_=0
print('LAMBA',LA,LF,'TABLA',TX0,TX1,TY,TZ);bit('SM_SL_Demir')

# ------------------------------------------------ TÜNELİN SONU: beton duvar, kapalı çelik kapı; +X'e yaslanır, yüzü -X
MT[0]='SL_Beton';kc=[(p[0],p[1]) for p in kem];mz=(0,2.6)
for a,b in zip(kc,kc[1:]): 
    for i in range(3): f=lambda p,k:(0,p[0]+(mz[0]-p[0])*k/3,p[1]+(mz[1]-p[1])*k/3);v=[f(a,i),f(b,i),f(b,i+1),f(a,i+1)];q(v[::-1],T8(*[(p[1],-p[2]) for p in v[::-1]]))
q([(0,-TR,0),(0,TR,0),(0,0,2.6)][::-1],T8((-3,0),(3,0),(0,-2.6))[::-1]);MT[0]='SL_Esya'
for s in(1,-1): ku((-.10,s*.98,1.8),(.16,1.92,3.6),'mavi');[ku((-.20,s*.98,z),(.10,1.86,.12),'gri') for z in(.10,.95,1.8,2.65,3.5)];[ku((-.20,s*y,1.8),(.10,.12,3.5),'gri') for y in(.08,.98,1.88)];bo((-.34,s*.26,1.0),(-.34,s*.26,1.5),.022,'krom',7);ku((-.05,s*2.10,1.8),(.08,.22,3.6),'ikaz')
kafes((-.02,0,4.35),(-1,0,0));cevir(lambda p:p[0]<0);bit('SM_SL_Son')
# ------------------------------------------------ GİRİŞ: yamaçtaki beton ağız; yüzü -X'e bakar, zemin z=0 (dışarıda, gün ışığında)
MT[0]='SL_Beton';OY,OZ,DER=1.75,3.5,2.2
def yuz(P,n_=None): d=[(p[1],-p[2]) for p in P];q(P,T8(*d))
for (y0,z0),(y1,z1) in(((-7.5,-.6),(-OY,4.9)),((OY,-.6),(7.5,4.9)),((-OY,OZ),(OY,4.9))): yuz([(0,y1,z0),(0,y0,z0),(0,y0,z1),(0,y1,z1)])
q([(0,7.5,4.9),(0,-7.5,4.9),(9,-7.5,3.9),(9,7.5,3.9)],T8((0,0),(15,0),(15,9),(0,9)))
for sg in(1,-1): v=[(0,sg*7.5,-.6),(9,sg*7.5,-.6),(9,sg*7.5,3.9),(0,sg*7.5,4.9)];q(v if sg<0 else v[::-1],T8((0,0),(9,0),(9,-3.9),(0,-4.9)))
q([(9,7.5,-.6),(9,-7.5,-.6),(9,-7.5,3.9),(9,7.5,3.9)][::-1],T8((0,0),(15,0),(15,-4),(0,-4))[::-1])
for s in(1,-1): v=[(0,s*OY,0),(DER,s*OY,0),(DER,s*OY,OZ),(0,s*OY,OZ)];q(v if s<0 else v[::-1],T8((0,0),(DER,0),(DER,-OZ),(0,-OZ)))
q([(0,-OY,OZ),(0,OY,OZ),(DER,OY,OZ),(DER,-OY,OZ)][::-1],T8((0,0),(3.5,0),(3.5,2.2),(0,2.2)))
for s in(1,-1):                                                           # kanat duvarı: yamaca doğru alçalır
    v=[(0,s*7.5,0),(-4.2,s*9.2,0),(-4.2,s*9.2,1.2),(0,s*7.5,4.9)];q(v if s<0 else v[::-1],T8((0,0),(4.5,0),(4.5,-1.2),(0,-4.9)));w=[(p[0]+.05,p[1]+s*.38,p[2]) for p in v];q(w[::-1] if s<0 else w,T8((0,0),(4.5,0),(4.5,-1.2),(0,-4.9)));q([v[3],v[2],w[2],w[3]][::s],T8((0,0),(5,0),(5,.4),(0,.4)))
MT[0]='SL_Zemin';q([(-5.2,-2.9,-.32),(DER,-2.9,.22),(DER,2.9,.22),(-5.2,2.9,-.32)],T8((-5.2,-2.9),(DER,-2.9),(DER,2.9),(-5.2,2.9)))
MT[0]='SL_Esya'
for s in(1,-1): ku((DER-.12,s*.88,OZ/2),(.14,1.72,OZ),'mavi');[ku((DER-.22,s*.88,z),(.08,1.68,.12),'gri') for z in(.12,.95,1.8,2.65,3.35)];[ku((DER-.22,s*y,OZ/2),(.08,.12,3.3),'gri') for y in(.10,.88,1.66)];bo((DER-.34,s*.26,1.0),(DER-.34,s*.26,1.5),.022,'krom',7)
for s in(1,-1): ku((-.02,s*(OY+.14),OZ/2),(.05,.26,OZ),'ikaz')
q([(-.02,1.5,3.62),(-.02,-1.5,3.62),(-.02,-1.5,4.62),(-.02,1.5,4.62)],[bol('t_silo',*v) for v in UV4]);tup([(-.05,2.6,4.2),(-.35,2.6,4.2),(-.42,2.6,4.05)],.03,'gri2',7);bo((-.42,2.6,3.86),(-.42,2.6,4.05),.07,'isik',10)
kork([(.1,-7.4,4.9),(.1,7.4,4.9)]);bo((-.6,-3.2,0),(-.6,-3.2,1.0),.09,'sari',10);bo((-.6,3.2,0),(-.6,3.2,1.0),.09,'sari',10)
cevir(lambda p:-.2<p[0]<DER and abs(p[1])<OY and -.1<p[2]<OZ);bit('SM_SL_Giris')

# ------------------------------------------------ ANA ŞALTER ve lamba huzmesi: köşe rengiyle doğrudan isikli/ klasörüne
def bitr(ad,renk):
    global K
    k0=K;K=K+'isikli/';bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*float(c) for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
    c=me.color_attributes.new('Isik','BYTE_COLOR','CORNER');C=[]
    for q_ in me.polygons: b=renk*(.80+.30*max(q_.normal.z,0)-.25*max(-q_.normal.z,0));C+=[b,b*.93,b*.84,1.]*len(q_.vertices)
    c.data.foreach_set('color_srgb',np.float32(C));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='SRGB');print(ad,len(F),ml);K=k0;V.clear();F.clear();U.clear();M.clear()
# Salter: sırtı y=0'da duvara dayalı, yüzü -Y'ye bakar; kolun mili (0,-.20,0)
MT[0]='SL_Esya';ku((0,-.02,0),(.74,.04,1.10),'gri2');ku((0,-.10,-.02),(.50,.16,.80),'gri')
for z in(-.40,.36): ku((0,-.185,z),(.52,.012,.05),'ikaz')
for x in(-.31,.31):
    for z in(-.48,.48): bo((x,-.04,z),(x,-.055,z),.018,'krom',6)
for x in(-.075,.075): ku((x,-.215,0),(.022,.09,.16),'siyah')
bo((-.10,-.20,0),(.10,-.20,0),.022,'krom',10)
for z in(-.27,.25):                                                      # bakır çeneler
    for x in(-.03,.03): ku((x,-.215,z),(.014,.07,.09),'pas')
tup([(.14,-.05,.40),(.14,-.05,.95),(.14,-.05,4.2)],.030,'gri2',8);[ku((.14,-.03,z),(.13,.05,.05),'pas') for z in(.75,1.9,3.0)]
q([(-.42,-.03,1.02),(.02,-.03,1.02),(.02,-.03,.72),(-.42,-.03,.72)][::-1],[bol('t_ana',*v) for v in((0,1),(1,1),(1,0),(0,0))])
bitr('SM_SL_Salter',.36)
for x in(-.045,.045): ku((x,-.01,.15),(.016,.035,.34),'krom')
ku((0,-.01,.31),(.12,.045,.05),'siyah');bo((-.10,-.02,.36),(.10,-.02,.36),.026,'kirmizi',12);ku((0,-.015,.335),(.03,.03,.06),'siyah')
bitr('SM_SL_Kol',.42)
bo((0,0,0),(0,-.05,0),.036,'gri2',12);tup([(0,-.05,0),(0,-.075,0),(0,-.09,0)],[.028,.026,.008],'isik',12);bitr('SM_SL_Pilot',.5)
# KAPAK: tepe açıklığının yarısı; düz kenarı y=0'da, +Y'ye kayar. Alttan görünen yüz: çelik sac, kirişler, conta. Orta noktası (0,0), alt yüz z=0
MT[0]='SL_Esya';RKP=RK+.35;yb=[(RKP*math.cos(a),RKP*math.sin(a)) for a in np.linspace(0,math.pi,25)]
for (x0,y0),(x1,y1) in zip(yb,yb[1:]): q([(0,0,0),(x1,y1,0),(x0,y0,0)],[bol('gri2',.5+p[0]/11.,p[1]/6.) for p in((0,0),(x1,y1),(x0,y0))]);q([(x0,y0,0),(x1,y1,0),(x1,y1,.55),(x0,y0,.55)],[bol('gri',*v) for v in UV4])
for y in(.12,1.4,2.7,4.0): L=math.sqrt(max(RKP**2-y*y,0))*2-.5;ku((0,y,-.14),(L,.10,.28),'gri');ku((0,y,-.29),(L,.30,.035),'gri2')
for x in(-3.6,-1.8,0,1.8,3.6): L=math.sqrt(RKP**2-x*x)-.3;ku((x,.12+L/2,-.08),(.08,L,.16),'gri2')
ku((0,.02,.05),(2*RKP-.1,.05,.62),'siyah');ku((0,.16,-.31),(2*RKP-1.2,.12,.02),'ikaz')
bitr('SM_SL_Kapak',.30)
# LEVHA: kapak kolunun üstündeki tabela
MT[0]='SL_Esya';q([(-.30,-.03,.21),(.30,-.03,.21),(.30,-.03,-.21),(-.30,-.03,-.21)][::-1],[bol('t_kapak',*v) for v in((0,1),(1,1),(1,0),(0,0))]);ku((0,-.012,0),(.64,.02,.46),'gri2');bitr('SM_SL_Levha',.42)
# GÜN HÜZMESİ: birim eğik silindir: tepe açıklığından +X yönüne 38 derece inen gün ışığı; u çevre, v boy (0 tepe, 1 dip)
MT[0]='SL_Gunes';n=48;LH=30.
for i in range(n):
    a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;ek_=math.cos(D2R(38)),-math.sin(D2R(38));R_=lambda a,t:(RK*.98*math.cos(a)+t*LH*ek_[0],RK*.98*math.sin(a),t*LH*ek_[1])
    for j in range(8): t0,t1=j/8,(j+1)/8;q([R_(a,t0),R_(b,t0),R_(b,t1),R_(a,t1)],[(i/n,t0),((i+1)/n,t0),((i+1)/n,t1),(i/n,t1)])
bitr('SM_SL_Gunes',.5)
MT[0]='SL_Gok';q([(14*math.cos(2*math.pi*i/24),14*math.sin(2*math.pi*i/24),0) for i in range(24)][::-1],[(0,0)]*24);bitr('SM_SL_Gok',.5)
MT[0]='SL_Huzme';n=96                                                      # birim huzme: tepe z=0'da, aşağı 10,6 m
for i in range(n):
    a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
    for j in range(6): z0,z1=j/6,(j+1)/6;R_=lambda z:.42+4.3*z;q([(R_(z0)*math.cos(a),R_(z0)*math.sin(a),-10.6*z0),(R_(z0)*math.cos(b),R_(z0)*math.sin(b),-10.6*z0),(R_(z1)*math.cos(b),R_(z1)*math.sin(b),-10.6*z1),(R_(z1)*math.cos(a),R_(z1)*math.sin(a),-10.6*z1)],[(i/n,z0),((i+1)/n,z0),((i+1)/n,z1),(i/n,z1)])
bitr('SM_SL_Huzme',.5)
