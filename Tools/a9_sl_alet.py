# SILO-4'ün dokunulan aletleri: sayım tezgâhı, sandık, köşe başlı el feneri, anahtar, tornavida, çekiç, yağdanlık, baret, emaye kupa
# -> Paket/Silo/isikli/SM_SL_{Tezgah,Sandik,Fener,Anahtar,Tornavida,Cekic,Yagdanlik,Baret,Kupa}.fbx + T_SL_Alet.png.  python3 Tools/a9_sl_alet.py
# Aletler kendi ortasında, +X ileri. Panodaki boyalı gölgeler aletlerin gerçek siluetinden çizilir: her aletin yeri bellidir, eksik olan hemen görülür.
import bpy,bmesh,math,os,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Silo/';rg=np.random.default_rng(7);S_=1024;A=np.zeros((S_,S_,4),'uint8');A[:]=(90,92,92,150);Y={}
def gur(h,w,s,g): a=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s);return (a/a.std()*g)[...,None]
def koy(ad,rgb,x,y,w,h,p,asin=.0,kir=.06,uz=None):
    t=np.float32(rgb[::-1])[None,None]*(1+gur(h,w,1,.035)+gur(h,w,18,kir));t=np.broadcast_to(t,(h,w,3)).copy();pr=np.full((h,w),float(p),'f')
    if asin:                                                               # kullanılan yerde boya gider, altından çelik çıkar
        m=np.clip((gur(h,w,5,1.)[...,0]*.6+gur(h,w,1.3,1.)[...,0]*.5-(1.9-asin))*2.2,0,1);t=t*(1-m[...,None])+np.float32((132,134,134))*m[...,None];pr=pr*(1-m)+105*m
    if uz is not None: t=t*(1+uz(h,w)[...,None])
    A[y:y+h,x:x+w,:3]=t.clip(0,255);A[y:y+h,x:x+w,3]=pr;Y[ad]=(x,y,w,h)
ciz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.55
koy('haki',(74,78,52),0,0,250,250,165,.75);koy('celik',(150,150,146),254,0,250,120,92,0,.10,ciz);koy('krom',(182,184,184),254,124,250,120,58,0,.05,ciz)
koy('ahsap',(150,112,70),508,0,512,250,190,0,.12,lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=60,sigmaY=1.6)*1.1);koy('siyah',(30,30,30),0,254,120,120,180);koy('sari',(206,150,28),124,254,250,120,120,.6)
koy('kirmizi',(150,34,26),378,254,250,120,110,.7);koy('beyaz',(214,210,196),632,254,250,120,80,.35);koy('mavi',(38,58,96),886,254,120,120,90);koy('sap',(168,96,38),0,378,120,120,120,0,.10,ciz);koy('mercek',(255,236,200),124,378,60,60,40);koy('gri',(104,110,108),188,378,250,120,150,.55)
koy('pano',(196,190,170),0,512,1024,512,170,.25,.05)
Ftn=lambda z:ImageFont.truetype(next(p for p in('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p)),z)
V=[];F=[];U=[]
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/S_,(y+k+min(max(b,0),1)*(h-2*k))/S_)
def q(p,uv): b=len(V);V.extend([tuple(map(float,v)) for v in p]);F.append(tuple(range(b,b+len(p))));U.append(uv)
def ku(c,s,ad,D=None):
    c=np.array(c,float);s=np.array(s,float)/2;D=np.eye(3) if D is None else D;ol=.5
    for ax in range(3):
        for sg in(1,-1):
            i,j=(ax+1)%3,(ax+2)%3;P=[]
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): v=np.zeros(3);v[ax]=sg*s[ax];v[i]=a*s[i];v[j]=b*s[j];P.append(c+D@v)
            uv=[(0,0),(min(2*s[i]/ol,1),0),(min(2*s[i]/ol,1),min(2*s[j]/ol,1)),(0,min(2*s[j]/ol,1))];uv=[bol(ad,*t) for t in uv];q(P if sg>0 else P[::-1],uv if sg>0 else uv[::-1])
def tor(a,yon,P,ad,k=24,uc=True):                                          # dönel gövde: P=(uzaklık, yarıçap[, renk])
    a=np.array(a,float);t=np.array(yon,float);t/=np.linalg.norm(t);w=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));w/=np.linalg.norm(w);v=np.cross(t,w);c=lambda d,r,j:a+t*d+r*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v);L=P[-1][0]-P[0][0] or 1
    for p0,p1 in zip(P,P[1:]):
        n=p1[2] if len(p1)>2 else ad
        for j in range(k): q([c(p0[0],p0[1],j),c(p0[0],p0[1],j+1),c(p1[0],p1[1],j+1),c(p1[0],p1[1],j)],[bol(n,j/k,(p0[0]-P[0][0])/L),bol(n,(j+1)/k,(p0[0]-P[0][0])/L),bol(n,(j+1)/k,(p1[0]-P[0][0])/L),bol(n,j/k,(p1[0]-P[0][0])/L)])
    if uc:
        for p,s in((P[-1],1),(P[0],-1)):
            if p[1]>1e-4: n=p[2] if len(p)>2 else ad;R=[c(p[0],p[1],j) for j in range(k)];q(R if s>0 else R[::-1],[bol(n,.5+.4*math.cos(2*math.pi*j/k),.5+.4*math.sin(2*math.pi*j/k)) for j in range(k)])
def boru(P,r,ad,k=8): [tor(a,np.subtract(b,a),[(0,r),(float(np.linalg.norm(np.subtract(b,a))),r)],ad,k) for a,b in zip(P,P[1:])]
def levha(P,d,ad):                                                        # düzlem kesit (x,z) -> y yönünde kalınlık; P saat yönünün tersine, dışbükey parçalar
    lo=np.min(P,0);sp=float(np.max(np.ptp(np.array(P),0)));f=lambda p:bol(ad,(p[0]-lo[0])/sp,(p[1]-lo[1])/sp*.45)
    q([(x,-d/2,z) for x,z in P],[f(p) for p in P]);q([(x,d/2,z) for x,z in P[::-1]],[f(p) for p in P[::-1]])
    for a,b in zip(P,P[1:]+P[:1]): q([(a[0],-d/2,a[1]),(a[0],d/2,a[1]),(b[0],d/2,b[1]),(b[0],-d/2,b[1])],[f(a),f(a),f(b),f(b)])
SIL={}
def yaz(ad,sil=False):
    if sil: SIL[ad]=[[(V[i][0],V[i][2]) for i in f] for f in F]
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);me.materials.append(bpy.data.materials.new('SL_Alet'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for(a,b) in k for c in(a,1-b)]))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.002)
    for e in b.edges: e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<math.radians(38)
    for f in b.faces: f.smooth=True
    b.to_mesh(me);b.free();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+'isikli/'+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='EDGE',bake_anim=False,path_mode='STRIP')
    p=np.array(V);print(ad,'üçgen',sum(len(f)-2 for f in F),'boy',np.round(np.ptp(p,0),3),'alt',round(float(p[:,2].min()),3));V.clear();F.clear();U.clear()
# --- fener: köşe başlı, zeytin yeşili; dik durur, ışığı +X'e verir. Gövde ortası sıfır
tor((0,0,-.098),(0,0,1),[(0,.0195),(.004,.0215),(.026,.0215),(.028,.0200),(.150,.0200),(.153,.0215),(.158,.0215)],'haki');[tor((0,0,-.093+.0045*i),(0,0,1),[(0,.0222),(.0018,.0222)],'haki') for i in range(5)]
tor((0,0,.060),(0,0,1),[(0,.0205),(.030,.0235),(.044,.0215),(.052,.012)],'haki');tor((-.014,0,.078),(1,0,0),[(0,.018),(.022,.0235),(.030,.0275),(.050,.0275),(.052,.0250),(.047,.0235,'krom'),(.043,.0225,'mercek')],'haki',28)
ku((0,-.0235,.022),(.013,.006,.034),'siyah');ku((0,-.0275,.026),(.009,.004,.012),'krom');levha([(-.029,-.055),(-.027,-.055),(-.027,.045),(-.029,.045)],.012,'celik');ku((-.024,0,.044),(.010,.012,.003),'celik');yaz('SM_SL_Fener',True)
# --- açık ağız + yıldız anahtar, 26 cm, boyu Z'de
levha([(-.009,-.095),(.009,-.095),(.0075,.095),(-.0075,.095)],.0065,'krom');levha([(-.0035,-.080),(.0035,-.080),(.0035,.080),(-.0035,.080)],.0080,'celik')
for a0,a1 in((205,335),): pass
for s,P in enumerate(([(-.009,.092),(.009,.092),(.021,.108),(.022,.118),(-.022,.118),(-.021,.108)],[(-.022,.118),(-.0085,.118),(-.0085,.134),(-.0125,.139),(-.020,.131)],[(.0085,.118),(.022,.118),(.020,.131),(.0125,.139),(.0085,.134)])): levha(P,.0095,'krom')
n=20
for i in range(n):
    a,b=[2*math.pi*(i+e)/n for e in(0,1)];c=(0,-.110);r0,r1=.0105,.0185;P=[(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for r,t in((r0,a),(r1,a),(r1,b),(r0,b))];levha(P,.0110,'krom')
yaz('SM_SL_Anahtar',True)
# --- tornavida: ahşap sap, boyu Z'de
tor((0,0,-.135),(0,0,1),[(0,.0030),(.012,.0042),(.150,.0035)],'krom',12);tor((0,0,.013),(0,0,1),[(0,.009),(.012,.010),(.016,.0085)],'celik',16);tor((0,0,.026),(0,0,1),[(0,.0095),(.010,.0150),(.040,.0165),(.080,.0170),(.100,.0140),(.106,.0070)],'sap',16);yaz('SM_SL_Tornavida',True)
# --- yuvarlak başlı çekiç
tor((0,0,-.165),(0,0,1),[(0,.0130),(.02,.0155),(.12,.0135),(.25,.0095),(.315,.0095)],'ahsap',14);tor((-.045,0,.140),(1,0,0),[(0,.0060),(.004,.0120),(.012,.0150),(.022,.0120),(.032,.0145),(.056,.0145),(.066,.0120),(.074,.0150),(.092,.0150),(.094,.0138)],'celik',20);yaz('SM_SL_Cekic',True)
# --- yağdanlık: dibi basılan, uzun gagalı
tor((0,0,-.070),(0,0,1),[(0,.036),(.004,.040),(.020,.040),(.045,.030),(.058,.014),(.066,.011)],'kirmizi',24);tor((0,0,-.004),(.30,0,1),[(0,.0075),(.05,.0055),(.14,.0024)],'krom',12);boru([(-.036,0,-.055),(-.060,0,-.045),(-.060,0,-.010),(-.018,0,-.012)],.003,'celik',8);yaz('SM_SL_Yagdanlik',True)
# --- baret: beyaz, önünde siper
tor((0,0,-.055),(0,0,1),[(0,.128),(.004,.130),(.030,.127),(.065,.112),(.095,.082),(.115,.042),(.121,.004)],'beyaz',32,False);tor((0,0,-.054),(0,0,1),[(0,.124),(.065,.108),(.110,.045),(.118,.004)][::1],'siyah',24,False)
for y in(-.03,0,.03): boru([(.128*math.cos(t),y,-.052+.121*math.sin(t)+.002) for t in np.linspace(.35,math.pi-.35,14)],.0035,'beyaz',6)
for i in range(12):
    a,b=[math.radians(-62+124*(i+e)/12) for e in(0,1)];g=lambda t,r:(r*math.cos(t),r*math.sin(t)*.97,-.055-.012*(r-.128)/.045);w=lambda t:.128+.045*math.cos(t*1.35)
    P=[g(a,.127),g(a,w(a)),g(b,w(b)),g(b,.127)];q(P,[bol('beyaz',.3,.3)]*4);q([(x,y,z-.003) for x,y,z in P[::-1]],[bol('beyaz',.3,.3)]*4)
yaz('SM_SL_Baret')
# --- emaye kupa
tor((0,0,-.042),(0,0,1),[(0,.036),(.003,.040),(.080,.041),(.084,.0425,'mavi'),(.084,.0395,'mavi'),(.006,.0385),(.005,.001,'siyah')],'beyaz',26,False);tor((0,0,-.042),(0,0,1),[(0,.0005),(.0001,.036)],'beyaz',26,False);boru([(0,-.040,.026),(0,-.062,.022),(0,-.068,.004),(0,-.060,-.014),(0,-.040,-.020)],.0042,'mavi',8);yaz('SM_SL_Kupa')
# --- sandık: el fenerinin durduğu tahta kutu
for z in(.07,.21,.35): [ku((0,s*.215,z),(.78,.02,.125),'ahsap') for s in(-1,1)];[ku((s*.38,0,z),(.02,.41,.125),'ahsap') for s in(-1,1)]
[ku((x,0,.435),(.185,.45,.022),'ahsap') for x in np.arange(-.3,.31,.2)];[ku((s*.30,t*.231,.21),(.07,.018,.42),'ahsap') for s in(-1,1) for t in(-1,1)];ku((0,-.232,.28),(.10,.012,.05),'celik');yaz('SM_SL_Sandik')
# --- sayım tezgâhı: yüzü +X. Pano 1,56 x 0,78 m; aletlerin gölgesi siluetinden boyanır
YER=dict(SM_SL_Anahtar=(-.60,1.50),SM_SL_Tornavida=(-.32,1.49),SM_SL_Cekic=(-.02,1.49),SM_SL_Yagdanlik=(.32,1.385),SM_SL_Fener=(.62,1.42));PZ0,PZ1,PW=1.12,1.90,1.56
pn=Image.fromarray(np.zeros((512*2,1024*2),'uint8'));d=ImageDraw.Draw(pn);px=lambda y,z:((y/PW+.5)*2048,(1-(z-PZ0)/(PZ1-PZ0))*1024)
for ad,(y,z) in YER.items():
    for f in SIL[ad]: d.polygon([px(y+a,z+b) for a,b in f],fill=255)
m=np.asarray(pn.resize((1024,512),Image.LANCZOS)).astype('f')/255;m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),.8)*np.clip(1-np.clip(gur(512,1024,2,1.)[...,0]*.5+gur(512,1024,9,1.)[...,0]*.5-1.3,0,1),0,1)
R_=A[512:,:,:3].astype('f');R_=R_*(1-m[...,None])+np.float32((30,40,158))*m[...,None]
yz=Image.new('L',(2048,1024),0);d=ImageDraw.Draw(yz);d.text((1024,70),'SILO-4  TOOL COUNT',font=Ftn(92),fill=255,anchor='mm');d.text((1024,966),'COUNT THEM BACK BEFORE THE HATCH IS CLOSED',font=Ftn(50),fill=255,anchor='mm')
for i,(ad,t) in enumerate(zip(YER,('1  WRENCH','2  SCREWDRIVER','3  HAMMER','4  OIL','5  LAMP'))): d.text((px(YER[ad][0],0)[0],868),t,font=Ftn(38),fill=255,anchor='mm')
m=np.asarray(yz.resize((1024,512),Image.LANCZOS)).astype('f')[...,None]/255*.9;A[512:,:,:3]=(R_*(1-m)+np.float32((36,36,38))*m).clip(0,255)
cv2.imwrite(K+'T_SL_Alet.png',A)
Px=-.33;q([(Px+.012,-PW/2,PZ0),(Px+.012,PW/2,PZ0),(Px+.012,PW/2,PZ1),(Px+.012,-PW/2,PZ1)],[bol('pano',u,v,1) for u,v in((0,1),(1,1),(1,0),(0,0))])
ku((Px,0,(PZ0+PZ1)/2),(.022,PW+.02,PZ1-PZ0+.02),'gri');[ku((Px-.03,s*.74,.97),(.04,.05,1.94),'gri') for s in(-1,1)]
ku((0,0,.89),(.74,1.72,.05),'ahsap');[ku((x,y,.43),(.055,.055,.87),'gri') for x in(-.32,.32) for y in(-.80,.80)];ku((0,0,.22),(.66,1.62,.03),'gri');[ku((x,0,.83),(.03,1.62,.07),'gri') for x in(-.32,.32)]
ku((0,-.42,.42),(.42,.60,.36),'kirmizi');[(ku((.214,-.42,z),(.012,.56,.10),'kirmizi'),ku((.226,-.42,z+.02),(.014,.16,.014),'krom')) for z in(.30,.42,.54)]
y,z=YER['SM_SL_Yagdanlik'];ku((Px+.075,y,z-.079),(.13,.16,.014),'celik');y,z=YER['SM_SL_Fener'];ku((Px+.06,y,z-.106),(.10,.10,.012),'celik')
for ad in('SM_SL_Anahtar','SM_SL_Tornavida','SM_SL_Cekic'): y,z=YER[ad];zz=z+dict(SM_SL_Anahtar=-.092,SM_SL_Tornavida=.022,SM_SL_Cekic=.122)[ad];[boru([(Px+.012,y+o,zz),(Px+.055,y+o,zz),(Px+.058,y+o,zz+.012)],.0032,'krom',6) for o in((0,) if ad=='SM_SL_Anahtar' else(-.020,.020))]
yaz('SM_SL_Tezgah');print('PANO',Px,YER)
