# Orman yolu (sahibin orman yolu paketi, 25 Aralık 16:44): 24 m'lik asfalt ve toprak parçaları, orman kümeleri, direk, çit, levha -> Paket/Orman/SM_OY_*.fbx + T_OY_*.png.  python3 Tools/a9_oy_orman.py
# Parça ekseni, metre: +X gidiş yönü, x 0..24; +Y sol; yolun ortası y=0. Oyun bu parçaları yolcunun çevresinde dizer (A9ExpeditionTrail.cpp).
import bpy,bmesh,math,os,json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);O=1.
exec(s_[s_.index("def ac("):s_.index("A=np.zeros")]);A=np.zeros((2048,2048,4),'uint8');A[:]=(96,98,98,200);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
KD='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';K='/home/claude/aether9/Kaynak_Varliklar/Paket/Orman/';os.makedirs(K,exist_ok=True);G_L='/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/orman_yolu/asil/'
im=lambda n:cv2.imread(glob.glob(G_L+n+'_*')[0]);S1,S2,S3=im('01'),im('02'),im('03')
g_=open('/home/claude/aether9/Tools/a9_dv_gol.py',encoding='utf-8').read();exec(g_[g_.index("def dose("):g_.index("cv2.imwrite(K+'T_DV_GolKum")])
def boyuna(t,w=60):                                                       # yalnız gidiş yönünde dikişsiz (dikey eksen)
    t=t.astype('f');h=t.shape[0];k=np.linspace(0,1,w)[:,None,None];t[:w]=t[:w]*k+t[h-w:]*(1-k);return t[:h-w]
# --- asfalt: iki şerit 6,4 m; ortası resim 02 sol üst, kenarı sağ alt (ufalanan omuz). Doku: yatay 9 m, dikey 6 m
W=1024;as_=boyuna(S2[4:372,4:300],50);as2=boyuna(S2[4:372,368:664],50);ke=boyuna(S2[384:752,680:1340],50);bant=boyuna(S2[4:372,306:366],50)
H0=as_.shape[0];kuru=lambda t,w_:cv2.resize(t.astype('uint8'),(w_,1024),interpolation=cv2.INTER_CUBIC).astype('f')
yol=np.zeros((1024,1024,3),'f');px=1024/9.
sol=int(1.3*px);ser=int(3.2*px)
def yan(t,k,w=60):                                                        # yan yana iki kopya: ikincisi boyuna kaydırılır, araları karışır (ayna izi olmasın)
    u=np.roll(t,k,0);g=np.linspace(0,1,w)[None,:,None];m_=t[:,-w:]*(1-g)+u[:,:w]*g;return np.hstack([t[:,:-w],m_,u[:,w:]])
a1=kuru(yan(as_,H0//2)[:,:520],ser+20);a2=kuru(yan(as2,H0//3)[:,60:580],ser+20);kn=kuru(ke,int(3.4*px));o=512
esit=lambda t:t/cv2.GaussianBlur(t,(0,0),90).clip(8,None)*np.float32((122,126,128))
yol[:,o-ser-20:o]=esit(a1);yol[:,o:o+ser+20]=esit(a2);kr=int(3.4*px*.30)
def kar(dst,src,x0,ters):                                                 # omuz: asfalttan çakıla
    src=src[:,::-1] if ters else src;w=src.shape[1];x1=x0+w;a=max(0,-x0);b=min(w,1024-x0);m=np.ones((1024,w,1),'f');g=np.linspace(0,1,70)[None,:,None];m[:,-70:] if ters else 0
    if ters: m[:,w-70:]=1-g
    else: m[:,:70]=g
    d=dst[:,x0+a:x0+b];dst[:,x0+a:x0+b]=d*(1-m[:,a:b])+src[:,a:b]*m[:,a:b]
kar(yol,kn,o+ser-kr-10,False);kar(yol,kn[::-1],o-ser+kr+10-kn.shape[1],True)
b=kuru(bant,int(.16*px*1.5));mk=((b[...,2]-b[...,0])>55).astype('f');mk=cv2.GaussianBlur(mk,(0,0),1.)[...,None];x0=o-b.shape[1]//2;ks=np.zeros((1024,1,1),'f');ks[:512]=1;yol[:,x0:x0+b.shape[1]]=yol[:,x0:x0+b.shape[1]]*(1-mk*ks)+b*mk*ks    # kesik sarı çizgi: 3 m dolu 3 m boş
for x in(o-ser+34,o+ser-34):                                              # aşınmış beyaz kenar çizgisi
    w=11;m=np.clip((cv2.GaussianBlur(rg.normal(0,1,(1024,w)).astype('f'),(0,0),2.5)*4+.35)*1.6,0,.82)[...,None];yol[:,x-w//2:x-w//2+w]=yol[:,x-w//2:x-w//2+w]*(1-m)+np.float32((188,194,196))*m
cv2.imwrite(K+'T_OY_Asfalt.png',yol.clip(0,255).astype('uint8'))
# --- toprak: 3,6 m iz, ortada ot; doku 6 x 4 m. Kuru iz sağ üst; kenar iğne yaprak sol alt
to=boyuna(S2[4:372,680:1338],50);t=kuru(to,int(1024*3.9/6));cm=boyuna(S2[384:752,4:120],50);cm=kuru(cm,220);cm2=kuru(boyuna(S2[384:752,520:664],50),240);top=np.zeros((1024,1024,3),'f');x0=(1024-t.shape[1])//2;top[:]=np.median(t.reshape(-1,3),0);top[:,x0:x0+t.shape[1]]=t
def ker(src,x0,ters): kar(top,src,x0,ters)
ker(cm,-10,True);ker(cm2,1024-230,False);cv2.imwrite(K+'T_OY_Toprak.png',top.clip(0,255).astype('uint8'))
cv2.imwrite(K+'T_OY_Orman_Zemin.png',dose(np.vstack([S2[384:752,520:664],S2[384:752,520:664][::-1]]).repeat(1,1) if False else cv2.resize(S2[384:752,520:664],(620,620),interpolation=cv2.INTER_CUBIC),512,110))
# --- eşya atlası (resim 01)
D=lambda x0,y0,x1,y1,w,h:ac(S1,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],w,h)
koy('direk',D(140,120,170,680,160,1500),0,0,225);koy('kol',ac(S1,[(66,98),(255,118),(255,132),(66,112)],900,70),164,0,225);koy('seramik',D(76,78,86,96,60,100),1070,0,40);koy('oluk',ac(S1,[(262,505),(408,498),(408,540),(262,552)],700,190),164,74,130);koy('dikme',D(254,622,284,690,140,320),164,268,225);koy('beton',D(684,600,712,684,200,560),308,268,225);koy('cubuk',ac(S1,[(705,518),(995,538),(995,552),(705,532)],1100,60),900,268,150);koy('levha',D(1090,376,1170,458,360,360),900,332,130);koy('levdik',D(1124,470,1134,680,50,500),1264,332,140);koy('kutu',D(1218,484,1268,552,300,400),1318,332,220);koy('kutdik',D(1220,560,1238,680,90,420),1622,332,225);koy('cati',ac(S1,[(1198,452),(1262,450),(1274,472),(1200,474)],300,120),1716,332,220)
for i,(ad,c) in enumerate(dict(tel=(40,40,42),pas=(98,58,38),su=(60,64,58)).items()): koy(ad,np.float32(c[::-1])*(1+gur(80,80,2,.4)),512+i*84,268)
def yazi(ad,L,x,y,w,h,z):
    I=Image.new('RGB',(w*2,h*2),z);d=ImageDraw.Draw(I);[d.text((w,py*h*2),s,font=F_(yk*2),fill=(44,44,42),anchor='mm') for s,py,yk in L];t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(h,w,1.5,.5)+gur(h,w,14,2.));p=np.clip((cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),5)*11-1.5)*2,0,1)[...,None]*.7;koy(ad,t*(1-p)+np.float32((40,66,104))*p,x,y,150)
yazi('l_gol',(('ULUMAY',.30,66),('LAGOON',.56,66),('2 MI',.82,48)),0,1510,360,300,(196,196,184));yazi('l_yol',(('PAVEMENT',.34,58),('ENDS',.66,72)),364,1510,360,300,(206,164,46));yazi('l_us',(('CAPE HALCYON',.36,44),('GATE 3',.68,58)),728,1510,360,300,(196,196,184))
cv2.imwrite(K+'T_OY_Esya.png',A)
# --- bitki atlası: temiz kesilmiş çizimler (T_DV_Bitki, T_DV_GolBitki) tek dokuda
SB=cv2.imread(KD+'T_DV_Bitki.png',-1);SG=cv2.imread(KD+'T_DV_GolBitki.png',-1);JB=json.load(open(KD+'bitki.json'));JG=json.load(open(KD+'golbitki.json'))
AL=[('Cam1','B',.9),('Cam2','B',.9),('Palm1','B',.8),('Palm2','B',.85),('Palm3','B',.85),('Mese','G',1.),('Cam','G',.72),('Uzum','G',.8),('Pal1','G',.9),('Pal2','G',.8),('Sabal1','B',1.),('Sabal2','B',1.),('Cali1','B',1.),('Cali2','B',1.),('Cali4','B',1.),('Yulaf1','G',.9),('Yulaf2','G',.9),('Ot1','B',1.),('Ot2','B',1.)]
AB=np.zeros((2048,2048,4),'uint8');AB[...,:3]=(30,66,54);YB={};xx=yy=2;sh=0;PR=[]
for ad,k,f in AL: x,y,w,h,m=(JB if k=='B' else JG)[ad];t=cv2.resize((SB if k=='B' else SG)[y:y+h,x:x+w],None,fx=f,fy=f,interpolation=cv2.INTER_AREA);PR.append((ad,t,m))
for ad,t,m in sorted(PR,key=lambda p:-p[1].shape[0]):
    h,w=t.shape[:2]
    if xx+w>2046: xx=2;yy+=sh+6;sh=0
    if yy+h>2046: print('SIGMADI',ad);continue
    AB[yy:yy+h,xx:xx+w]=t;YB[ad]=(xx,yy,w,h,m);xx+=w+6;sh=max(sh,h)
print('orman atlası',yy+sh);cv2.imwrite(K+'T_OY_Bitki.png',AB)
# --- modeller
MT=['OY_Esya'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);UV4=((0,1),(1,1),(1,0),(0,0))
def yaz_(ad,u1=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*float(c) for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
    if u1 is not None: l=me.uv_layers.new(name='UV1');l.data.foreach_set('uv',np.float32([c for f in F for i in f for c in u1[i]]))
    me.polygons.foreach_set('use_smooth',[u1 is None and False]*len(F));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(f)-2 for f in F),ml);V.clear();F.clear();U.clear();M.clear()
L=24.
def zemin(ad,mat,gen,boy,prof,dis):                                       # yol şeridi ve iki yanda orman tabanı; iki ucu 40 cm taşar (viraj derzini örter)
    ys=[p[0] for p in prof]
    for i in range(12):
        x0,x1=L*i/12-(.4 if i==0 else 0),L*(i+1)/12+(.4 if i==11 else 0)
        for (y0,z0),(y1,z1) in zip(prof,prof[1:]): MT[0]=mat;q([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],[(.5-y0/gen,-x0/boy),(.5-y0/gen,-x1/boy),(.5-y1/gen,-x1/boy),(.5-y1/gen,-x0/boy)])
    MT[0]='OY_Taban'
    for s in(1,-1):
        yk=[abs(prof[0][0])-.35,7.5,11.,18.,30.,52.];zk=[prof[0][1]-.02,.0,-.10,-.05,.10,.0]
        for i in range(4):
            x0,x1=6.*i-(.4 if i==0 else 0),6.*(i+1)+(.4 if i==3 else 0)
            for a in range(5): P=[(x0,s*yk[a],zk[a]),(x1,s*yk[a],zk[a]),(x1,s*yk[a+1],zk[a+1]),(x0,s*yk[a+1],zk[a+1])];uv=[(p[0]/3.,p[1]/3.) for p in P];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
    yaz_(ad)
zemin('SM_OY_Asfalt','OY_Asfalt',9.,6.,[(-4.5,.02),(-3.2,.07),(0,.12),(3.2,.07),(4.5,.02)],0)
zemin('SM_OY_Toprak','OY_Toprak',6.,4.,[(-3.,.06),(-1.35,.05),(-.95,-.02),(-.65,-.02),(-.35,.07),(.35,.07),(.65,-.02),(.95,-.02),(1.35,.05),(3.,.06)],0)
U1=[]
GOV=[]
def dik(ad,x,y,z,b,yaw,n=2,eg=0.):
    if ad in('Cam1','Cam2','Cam') and 8<y<15 and n==2: GOV[-1:]and GOV[-1].append((float(x),float(y)))
    X_,Y_,W1,H1,m=YB[ad];g=m*b*W1/H1;fa=r.random()
    for k in range(n):
        f=yaw+math.pi*k/n;d=(math.cos(f),math.sin(f));b0=len(V);uv=[]
        for u,v in((0,0),(1,0),(1,1),(0,1)): V.append((x+g*(u-.5)*d[0]+eg*v,y+g*(u-.5)*d[1],z-.08+v*m*b));uv.append(((X_+1.5+u*(W1-3))/2048,(Y_+H1-1.5-v*(H1-3))/2048));U1.append((v*m*b/5,fa))
        F.append((b0,b0+1,b0+2,b0+3));U.append(uv);M.append('OY_Bitki')
# altı küme, her biri 24 m; +Y yanı içindir, sağ yanda döndürülerek kullanılır. y yolun ortasından ölçülür.
for v_ in range(6):
    r=np.random.default_rng(100+v_)
    GOV.append([])
    for x in np.arange(.6,24,1.25): dik(r.choice(['Ot1','Ot2','Yulaf2','Yulaf1'],p=[.4,.3,.2,.1]),x+r.uniform(-.4,.4),r.uniform(5.0,7.2),0,r.uniform(.45,.9),r.random()*3)
    for x in np.arange(.8,24,2.1): dik(r.choice(['Pal1','Pal2','Sabal1','Sabal2']),x+r.uniform(-.7,.7),r.uniform(7.4,10.5),0,r.uniform(.8,1.25),r.random()*3)
    for x in np.arange(.5,24,2.4): dik(r.choice(['Uzum','Cali1','Cali2','Cali4']),x+r.uniform(-.8,.8),r.uniform(9.5,14),0,r.uniform(1.1,1.7),r.random()*3)
    for k in range(3 if v_%3 else 2): dik(r.choice(['Palm2','Palm3','Palm1'],p=[.4,.4,.2]),r.uniform(1,23),r.uniform(8.2,13),0,r.uniform(.75,1.05),r.random()*3)
    for k in range(4 if v_ in(0,3) else 3): dik(r.choice(['Cam1','Cam2','Cam']),r.uniform(1,23),r.uniform(9.5,17),0,r.uniform(.95,1.25),r.random()*3)
    if v_ in(1,2,4,5): dik('Mese',r.uniform(6,18),r.uniform(9.0,10.5),0,r.uniform(1.05,1.3),r.uniform(-.4,.4)+math.pi/2*0,2)    # dalları yolun üstüne uzanır
    for x in np.arange(1,24,3.1): dik(r.choice(['Mese','Uzum','Cam2','Palm1'],p=[.5,.2,.2,.1]),x+r.uniform(-1,1),r.uniform(17,23),0,r.uniform(1.0,1.6) if True else 1,r.uniform(-.25,.25),1)
    for x in np.arange(2,24,5.): dik(r.choice(['Cam1','Cam','Mese']),x,r.uniform(24,30),0,r.uniform(1.0,1.3),r.uniform(-.2,.2),1)
    for k,x in enumerate(np.arange(1.2,24,2.4)): dik(['Uzum','Cali1','Cali2','Cali4'][k%4],x+r.uniform(-.3,.3),r.uniform(31,34),0,r.uniform(3.0,3.8),r.uniform(-.15,.15),1)   # arka çalı duvarı: gövdelerin altından ufuk görünmesin
    yaz_('SM_OY_Kume%d'%v_,U1);U1.clear()
open('/home/claude/aether9/Source/Aether9/Private/Expedition/A9TrailTrees.inl','w',encoding='utf-8').write('// Tools/a9_oy_orman.py yazar: her orman kümesinde yola yakın çam gövdeleri (parça ekseni, m).\nconst TArray<FVector2D> TrailTrees[6] = {\n'+''.join('\t{ '+', '.join('{ %.2f, %.2f }'%t for t in g)+' },\n' for g in GOV)+'};\n');GOV.append([])
# --- direk (10,5 m), teller 48 m aralıkla sarkar; kazıklı dikenli tel çit 24 m
MT[0]='OY_Esya';bo((0,0,-.3),(0,0,10.2),.15,'direk',12,.115);ku((0,0,9.35),(.10,2.6,.13),'kol')
for y in(-1.15,-.55,.55,1.15): bo((0,y,9.42),(0,y,9.50),.018,'pas',6);bo((0,y,9.50),(0,y,9.62),.055,'seramik',10,.035)
for s in(1,-1): bo((.06,s*.75,9.30),(.06,0,8.75),.016,'pas',5)
yaz_('SM_OY_Direk')
for y in(-1.15,-.55,.55,1.15): boru([(48*t,y,9.62-1.1*4*t*(1-t)) for t in np.linspace(0,1,17)],.012,'tel',4)
yaz_('SM_OY_Tel')
r=np.random.default_rng(5)
for i in range(8): x=1.5+3*i;bo((x+r.normal(0,.03),r.normal(0,.03),-.2),(x+r.normal(0,.05),r.normal(0,.05),1.25+r.uniform(-.08,.08)),.065,'dikme',8)
for z in(.45,.80,1.12): boru([(x,0,z-.03*math.sin(math.pi*((x-1.5)/3%1))) for x in np.arange(0,24.1,1.5)],.004,'tel',3)
yaz_('SM_OY_Cit')
# --- tek parçalar: kilometre taşı, levhalar, çağrı kutusu, bariyer, menfez, çelik korkuluk
ku((0,0,.42),(.18,.18,1.0),'beton');yaz_('SM_OY_Tas')
for ad,l in(('Gol','l_gol'),('Son','l_yol'),('Us','l_us')): ku((0,0,1.15),(.05,.07,2.3),'levdik');ku((-.045,0,2.15),(.012,.90,.76),'levha',{1:l});yaz_('SM_OY_Levha'+ad)
ku((0,0,.65),(.10,.10,1.3),'kutdik');ku((0,0,1.58),(.36,.42,.56),'kutu');q([(-.24,-.27,1.86),(-.24,.27,1.86),(.24,.27,1.98),(.24,-.27,1.98)][::-1],[bol('cati',*v) for v in UV4]);yaz_('SM_OY_Kutu')
ku((0,-3.9,.62),(.16,.16,1.24),'cubuk');ku((0,.2,1.12),(.10,8.2,.12),'cubuk');ku((0,-4.5,1.12),(.34,.40,.34),'pas');bo((0,-3.8,.35),(0,-1.4,1.08),.045,'cubuk',6);ku((0,4.2,.52),(.18,.18,1.04),'beton');yaz_('SM_OY_Bariyer')

# --- Ulumay Lagünü: x=0 kıyı çizgisi, +X suya doğru. Kumsal ve sığlık TrailUp ile aynı eğri; su ufka gider
kz=lambda x:-.9*(lambda t:t*t*(3-2*t))(min(1,max(0,(x+74)/134.)))
MT[0]='OY_Kum';xs=[-80,-74,-60,-45,-30,-18,-9,0,9,20,35,60,100,160];ys=[-420,-200,-110,-60,-30,-14,-5,5,14,30,60,110,200,420]
for a,b in zip(xs,xs[1:]):
    for c,d in zip(ys,ys[1:]): e=lambda x,y:kz(x)+(.12*math.sin(x*.13+y*.07)*math.sin(y*.05) if abs(y)>62 and x<-8 else 0);q([(a,c,e(a,c)),(b,c,e(b,c)),(b,d,e(b,d)),(a,d,e(a,d))],[(p_[0]/4.,p_[1]/4.) for p_ in((a,c),(b,c),(b,d),(a,d))])
yaz_('SM_OY_GolKum')
MT[0]='OY_Su';wz=kz(0);xs=[-3,20,60,160,500,1500,4200];ys=[-4200,-1500,-500,-160,-60,0,60,160,500,1500,4200]
for a,b in zip(xs,xs[1:]):
    for c,d in zip(ys,ys[1:]): q([(a,c,wz),(b,c,wz),(b,d,wz),(a,d,wz)],[(a,c),(b,c),(b,d),(a,d)])
yaz_('SM_OY_GolSu')
r=np.random.default_rng(900)
for s in(1,-1):
    for y in np.arange(8,330,3.4): dik(r.choice(['Mese','Cam1','Cam2','Palm1','Palm2']),-88+r.uniform(-9,9)+.02*y,s*(y+r.uniform(-1,1)),0,r.uniform(.95,1.35),r.random()*3)
    for y in np.arange(6.5,330,2.2): dik(r.choice(['Pal1','Pal2','Uzum','Cali1','Cali2']),-77+r.uniform(-4,4),s*(y+r.uniform(-.8,.8)),0,r.uniform(.9,1.5),r.random()*3)
    for y in np.arange(9,300,1.5): x=r.uniform(-70,-16);dik(r.choice(['Yulaf1','Yulaf2','Ot1','Ot2']),x,s*(y+r.uniform(-.6,.6)+4),kz(x),r.uniform(.7,1.2),r.random()*3)
for x,y in((-34,11),(-41,-13),(-26,24),(-30,-31),(-22,-52),(-37,47),(-20,78),(-28,-88),(-24,120),(-31,-140)): dik(r.choice(['Palm2','Palm3','Sabal1']) if abs(y)<60 else 'Palm1',x,y,kz(x),r.uniform(.8,1.1),r.random()*3,2,r.uniform(.2,.9))
yaz_('SM_OY_GolKiyi',U1);U1.clear()
