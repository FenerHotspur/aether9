# Lagün gölü (sahibin göl paketi, 25 Aralık): çukur arazi, su, iskele, kıyı eşyası, sazlar -> Paket/Dis/SM_DV_Gol{Zemin,Su,Esya,Bitki}.fbx, SM_ED_ZeminGol.fbx, T_DV_Gol{,Bitki,Kum,Camur}.png
# Tünel ekseni, metre: x çıkış, y sol. Kıyı eğrisi oyunla aynıdır (A9ExpeditionLake.cpp, A9Base::Shore).  python3 Tools/a9_dv_gol.py
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);O=1.
exec(s_[s_.index("def ac("):s_.index("A=np.zeros")]);A=np.zeros((2048,2048,4),'uint8');A[:]=(120,126,130,200);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
G_L='/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/gol/asil/';im=lambda n:cv2.imread(glob.glob(G_L+n+'_*')[0]);S3,S4,S5,S6,S7,S8,S9,S10=map(im,('03','04','05','06','07','08','09','10'))
def renk(c,h,w,g=.05,l=1): return np.float32(c[::-1])*(1+gur(h,w,l,g*l*2)+gur(h,w,9,.5))
def dikdort(S,x0,y0,x1,y1,w,h): return ac(S,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],w,h)
# --- kıyı
CX,CY,RX,RY,SU,GEN=84.,-105.,26.,18.,-.55,5.
def kiyi(x,y): u=(x-CX)/RX;v=(y-CY)/RY;t=math.atan2(v,u);return (math.hypot(u,v)/(1+.10*math.sin(2*t+.6)+.07*math.sin(3*t+1.9)+.04*math.sin(5*t+.4))-1)*22.
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Gol'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def yer(x,y):
    s=kiyi(x,y);g=zem(x,y)
    if s>=GEN: return g
    if s>0: k=s/GEN;k=k*k*(3-2*k);return SU+(g-SU)*k
    return SU-min(1.7,-.16*s)
DX0,DX1,DY0,DY1=40,130,-140,-70
_=[(x,y) for x in range(20,150) for y in range(-160,-50) if kiyi(x,y)<GEN];print('çukur',min(p[0] for p in _),max(p[0] for p in _),min(p[1] for p in _),max(p[1] for p in _));assert all(DX0<p[0]<DX1 and DY0<p[1]<DY1 for p in _)
def cik(ad,V_,F_2,uv0,uv1,mat):                                          # iki UV'li, cm
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*float(c) for c in p) for p in V_],[],F_2);me.materials.append(bpy.data.materials.new(mat))
    for n,u in(('UV0',uv0),('UV1',uv1)):
        if u is not None: l=me.uv_layers.new(name=n);l.data.foreach_set('uv',np.float32([u[i] for f in F_2 for i in f]).ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(F_2));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(f)-2 for f in F_2))
def izgara(x0,x1,y0,y1,d,f,tut=lambda *a:True):
    X=np.arange(x0,x1+d/2,d);Y_=np.arange(y0,y1+d/2,d);n=len(X);P=[(x,y) for y in Y_ for x in X];Q=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(Y_)-1) for i in range(n-1)];Q=[q_ for q_ in Q if tut([P[i] for i in q_])];k=sorted({i for q_ in Q for i in q_});e={a:b for b,a in enumerate(k)};return [f(*P[i]) for i in k],[tuple(e[i] for i in q_) for q_ in Q],[P[i] for i in k]
pay=lambda x,y:max(DX0-x,x-DX1,DY0-y,y-DY1,0.)                            # kesikten dışarı taşan 8 metre: gölgelendirici orada seyreltir
VV,FF,PP=izgara(DX0-8,DX1+8,DY0-8,DY1+8,1.,lambda x,y:(x,y,yer(x,y)-.05+.02*(pay(x,y)>0)))
cik('SM_DV_GolZemin',VV,FF,[(x/8,y/8) for x,y in PP],[(np.clip((kiyi(x,y)+20)/40,0,1),pay(x,y)/8) for x,y in PP],'DV_GolZemin')
VV,FF,PP=izgara(DX0,DX1,DY0,DY1,1.5,lambda x,y:(x,y,SU),lambda q_:min(kiyi(*p) for p in q_)<1.2)
cik('SM_DV_GolSu',VV,FF,[(x/8,y/8) for x,y in PP],[(np.clip((SU-yer(x,y)+.4)/2.1,0,1),0) for x,y in PP],'DV_GolSu')
# --- büyük arazi: göl dikdörtgeni kesilir (asıl SM_ED_Zemin'e dokunulmaz)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R+'Kaynak_Varliklar/EarthSide/Modeller/SM_ED_Zemin.fbx' if R.endswith('/') else '/home/claude/aether9/Kaynak_Varliklar/EarthSide/Modeller/SM_ED_Zemin.fbx');o=bpy.context.selected_objects[0];c,s=math.cos(math.radians(260)),math.sin(math.radians(260))
D2=lambda x,y:(57+x*c+y*s,-(325+x*s-y*c));bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);from mathutils import Vector
KS=[D2(DX0,DY0),D2(DX1,DY0),D2(DX1,DY1),D2(DX0,DY1)];mer=np.mean(KS,0);ic_=lambda p,e=1e-4:all(((KS[(i+1)%4][0]-KS[i][0])*(p[1]-KS[i][1])-(KS[(i+1)%4][1]-KS[i][1])*(p[0]-KS[i][0]))*sg>-e for i in range(4));sg=1;sg=1 if ic_(mer) else -1
def yakin(f): b=[v.co for v in f.verts];return min(p.x for p in b)<max(k[0] for k in KS) and max(p.x for p in b)>min(k[0] for k in KS) and min(p.y for p in b)<max(k[1] for k in KS) and max(p.y for p in b)>min(k[1] for k in KS)
for i in range(4):
    a,b=KS[i],KS[(i+1)%4];fs=[f for f in bm.faces if yakin(f)];g=set(fs)|{e for f in fs for e in f.edges}|{v for f in fs for v in f.verts};bmesh.ops.bisect_plane(bm,geom=list(g),dist=1e-5,plane_co=(a[0],a[1],0),plane_no=(b[1]-a[1],a[0]-b[0],0))
sil=[f for f in bm.faces if ic_(f.calc_center_median())];al=sum(f.calc_area() for f in sil);print('kesilen',len(sil),round(al),'m2; beklenen',(DX1-DX0)*(DY1-DY0));bmesh.ops.delete(bm,geom=sil,context='FACES');bm.faces.ensure_lookup_table();bm.verts.index_update()
cik('SM_ED_ZeminGol',[tuple(v.co) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],[(0,0)]*len(bm.verts),None,'ED_Zemin')
# --- döşenir zemin dokuları: kenarlar karşı kenarla karıştırılır
def dose(t,n,w=110):
    t=t.astype('f');h,b=t.shape[:2];k=np.linspace(0,1,w)[None,:,None];t[:,:w]=t[:,:w]*k+t[:,b-w:]*(1-k);t=t[:,:b-w];k=k.transpose(1,0,2);t[:w]=t[:w]*k+t[h-w:]*(1-k);t=t[:h-w];t=t-cv2.GaussianBlur(t,(0,0),70,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)+t.mean((0,1));return cv2.resize(t.clip(0,255).astype('uint8'),(n,n),interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite(K+'T_DV_GolKum.png',dose(S4[4:374,4:666],1024));cv2.imwrite(K+'T_DV_GolCamur.png',dose(S4[384:752,4:666],1024))
# dip: kum dalgası (resim 11 sol üst; kehribarı suyun kendisi verir, burada nötrlenir), ışık ağları (sağ alt), kıyı köpüğü ve yosun (sol alt)
S11=im('11');t=S11[120:372,60:640].astype('f');t*=np.float32((118,150,176))/cv2.GaussianBlur(t,(0,0),60).clip(8,None);cv2.imwrite(K+'T_DV_GolDip.png',dose(t.clip(0,255).astype('uint8'),1024,60))
t=S11[384:752,680:1340].astype('f').mean(2);t=t-cv2.GaussianBlur(t,(0,0),16);t=cv2.GaussianBlur(np.clip(t-6,0,None)/60,(0,0),.8)*255;t=np.dstack([t]*3).clip(0,255).astype('uint8');cv2.imwrite(K+'T_DV_GolAg.png',dose((t*.9).astype('uint8')+20,1024,80))
# --- eşya atlası
KA=[(677,780),(788,890),(900,1005),(1013,1119),(1128,1233),(1243,1340)]
for i,(a,b) in enumerate(KA): t=S4[384:754,a:b];koy('ta%d'%i,cv2.resize(cv2.rotate(t,cv2.ROTATE_90_CLOCKWISE),(740,200),interpolation=cv2.INTER_CUBIC),0 if i%2==0 else 744,(i//2)*204,215)
koy('kaz',ac(S6,[(556,250),(581,250),(583,335),(556,335)],160,420),1488,0,220);koy('kabuk',ac(S6,[(556,318),(584,318),(588,368),(556,368)],160,260),1652,0,225)
koy('kutuk',np.hstack([(t_:=ac(S3,[(1090,128),(1245,118),(1250,160),(1080,172)],300,200)),t_[:,::-1]]),0,616,225);koy('uc',ac(S3,[(1088,238),(1108,236),(1106,258),(1088,260)],90,90),1816,0,230)
koy('tas',ac(S3,[(560,95),(660,90),(680,165),(540,165)],420,300),604,616,120);koy('beton',ac(S3,[(110,520),(230,540),(200,600),(100,575)],420,300),1028,616,230);koy('betic',ac(S3,[(255,600),(320,580),(320,650),(250,655)],200,200),1452,616,235);koy('kesit',ac(S3,[(322,560),(340,590),(330,650),(316,650)],80,300),1656,616,235)
koy('smk',ac(S3,[(448,590),(585,600),(580,628),(444,610)],600,110),0,920,190);koy('smb',ac(S3,[(438,618),(590,642),(585,680),(445,650)],600,150),0,1034,220);koy('smko',ac(S3,[(512,498),(578,510),(566,606),(490,578)],420,420),604,920,190)
koy('lyan',ac(S3,[(745,650),(880,645),(870,668),(752,674)],600,110),1028,920,150);koy('lust',ac(S3,[(752,528),(870,526),(862,548),(764,552)],600,100),1028,1034,140)
for i,(ad,c_) in enumerate(dict(siyah=(26,26,27),pas=(92,52,34),halat=(168,146,108),krom=(190,190,186),battaniye=(126,38,32),kagit=(214,204,178),kapak=(38,64,58),termos=(52,84,64),deri=(92,58,36)).items()): koy(ad,renk(c_,90,90,.07),1028+i*94,1140,90 if ad in('krom','siyah') else 220)
w=renk((126,38,32),240,360,.05);w[::1]=w;[w.__setitem__((slice(a,a+b),slice(None)),np.float32(c_[::-1])*(1+gur(b,360,1,.1))) for a,b,c_ in((18,16,(206,190,150)),(44,8,(40,40,44)),(188,8,(40,40,44)),(206,16,(206,190,150)))];koy('ekose',w,0,1190,245)
Q=3;W_,H_=540,330;I=Image.new('RGB',(W_*Q,H_*Q),(196,184,150));d=ImageDraw.Draw(I)            # transistörlü radyo: ön yüz
d.rectangle([0,0,W_*Q,H_*Q],outline=(150,146,136),width=14*Q);d.rectangle([24*Q,24*Q,330*Q,306*Q],fill=(120,112,92))
for i in range(30):
    for j in range(28): d.ellipse([(32+i*10)*Q,(31+j*10)*Q,(37+i*10)*Q,(36+j*10)*Q],fill=(34,32,28))
d.rectangle([346*Q,28*Q,516*Q,120*Q],fill=(28,34,32),outline=(200,196,184),width=3*Q)
for i,n in enumerate(('54','70','90','120','160')): d.text(((364+i*33)*Q,52*Q),n,font=F_(15*Q),fill=(232,222,188),anchor='mm')
for i in range(21): d.line([(360+i*7)*Q,66*Q,(360+i*7)*Q,(80 if i%5 else 88)*Q],fill=(232,222,188),width=Q)
d.text((431*Q,104*Q),'AM  KILOCYCLES x10',font=F_(12*Q),fill=(232,222,188),anchor='mm');d.text((431*Q,144*Q),'HALCYON 6',font=F_(26*Q),fill=(120,30,26),anchor='mm');d.text((431*Q,296*Q),'SIX TRANSISTOR',font=F_(13*Q),fill=(60,54,44),anchor='mm')
koy('radyo',np.asarray(I.resize((W_,H_),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(H_,W_,1.2,.05)),364,1240,120)
koy('orgu',ac(S10,[(76,264),(191,257),(216,378),(84,392)],360,420),920,1240,170);koy('beyaz',ac(S10,[(592,320),(836,289),(836,307),(592,338)],700,90),1290,1240,200);koy('beyaz2',ac(S10,[(588,287),(834,259),(834,275),(588,303)],700,90),1290,1336,200);koy('buz',ac(S10,[(1200,408),(1286,388),(1283,474),(1198,492)],300,280),1290,1432,110);koy('kapakk',ac(S10,[(1125,366),(1215,351),(1275,362),(1190,382)],300,200),1596,1432,110)
cv2.imwrite(K+'T_DV_Gol.png',A)
# --- iskele: batı kıyısından suya 11,5 m; güverte 0,18
UV4=((0,1),(1,1),(1,0),(0,0));exec(open('/home/claude/aether9/Tools/a9_dv_bisiklet.py',encoding='utf-8').read().split('def tup(')[1].join(['def tup(','']).split('def don2(')[0])
x_=next(x for x in np.arange(40,84,.05) if kiyi(x,-105)<0);X0=round(x_-2.6,1);X1=round(X0+11.6,1);YD=-105.;ZD=.18;print('ISKELE',X0,X1,'kıyı',round(x_,2),'uçta derinlik',round(SU-yer(X1,YD),2))
n=int((X1-X0)/.205)
for i in range(n):
    x=X0+(i+.5)*(X1-X0)/n;a=rg.uniform(-.006,.006);y=YD+rg.uniform(-.025,.025)
    if i==n-9: continue                                                   # bir tahta eksik: altından su görünür
    ad='ta%d'%rg.integers(6);z=ZD-.022+rg.uniform(-.004,.004);P=[(x+sx*.094+a*sy,y+sy*1.10,z+sz*.022) for sz in(-1,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    q([P[4],P[5],P[6],P[7]],[bol(ad,*u) for u in((0,1),(0,0),(1,0),(1,1))]);q([P[3],P[2],P[1],P[0]],[bol(ad,*u) for u in((1,1),(1,0),(0,0),(0,1))])
    for j,k in((0,1),(1,2),(2,3),(3,0)): q([P[j],P[k],P[k+4],P[j+4]],[bol(ad,*u) for u in((0,.16),(1,.16),(1,.04),(0,.04))])
for y in(-.85,.85): ku(((X0+X1)/2,YD+y,ZD-.14),(X1-X0,.09,.19),'ta1')
KX=[X0+1.0,X0+4.2,X0+7.6,X1-.35]
for i,x in enumerate(KX):
    for s in(-1,1): t=ZD+(.62 if i==3 else .10+.08*(i%2));bo((x,YD+s*1.2,-.45),(x,YD+s*1.2,t),.105,'kaz',12);bo((x,YD+s*1.2,yer(x,YD+s*1.2)-.4),(x,YD+s*1.2,-.45),.115,'kabuk',12)
    ku((x,YD,ZD-.32),(.10,2.6,.16),'ta3')
for i in range(5): boru([(KX[3]+.125*math.cos(t),YD+1.2+.125*math.sin(t),ZD+.24+i*.034) for t in np.arange(15)*2*math.pi/14],.016,'halat',5)
for s in(-1,1):                                                           # iki koç boynuzu
    x=X1-2.2;y=YD+s*.92;ku((x,y,ZD+.012),(.24,.09,.024),'pas');[bo((x+o_,y,ZD+.02),(x+o_,y,ZD+.09),.018,'pas',7) for o_ in(-.05,.05)];tup([(x-.17,y,ZD+.115),(x-.08,y,ZD+.095),(x+.08,y,ZD+.095),(x+.17,y,ZD+.115)],[.012,.020,.020,.012],'pas',8)
# oturma yeri: örgülü sandalye rokete bakar (22 derece sola), yanında buzluk; üstünde radyo ve kitap, yerde termos
def kut(c_,ol,yaw,ad,on=None):                                            # döndürülmüş kutu; ön yüz +x
    c1,s1=math.cos(yaw),math.sin(yaw);D=lambda x,y,z:(c_[0]+x*c1-y*s1,c_[1]+x*s1+y*c1,c_[2]+z);h=[v/2 for v in ol];C=[D(sx*h[0],sy*h[1],sz*h[2]) for sz in(-1,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for f,a in(((4,5,6,7),ad),((3,2,1,0),ad),((0,1,5,4),ad),((2,3,7,6),ad),((3,0,4,7),ad),((1,2,6,5),on or ad)): q([C[i] for i in f],[bol(a,*u) for u in UV4])
    return D
SY=math.radians(21.7);SX,SYY=X1-1.15,YD-.10;c1,s1=math.cos(SY),math.sin(SY);W3=lambda x,y,z:(SX+x*c1-y*s1,SYY+x*s1+y*c1,ZD+z)
for sg in(-1,1):                                                          # alüminyum boru: yan çerçeveler
    y=sg*.27;tup([W3(.27,y,.62),W3(.25,y,.40),W3(.22,y,.05),W3(.18,y,.013),W3(.10,y*.96,.013)],.012,'krom',8);tup([W3(-.10,y,.62),W3(-.20,y,.38),W3(-.30,y,.05),W3(-.27,y,.013),W3(-.20,y*.96,.013)],.012,'krom',8);tup([W3(.24,y*.93,.40),W3(-.20,y*.93,.36)],.012,'krom',8);tup([W3(-.20,y*.93,.36),W3(-.36,y*.93,.84),W3(-.38,y*.80,.88)],.012,'krom',8);tup([W3(.31,y*1.04,.635),W3(.10,y*1.06,.642),W3(-.16,y*1.04,.632)],[.017,.021,.016],'beyaz',8)
tup([W3(-.38,-.22,.88),W3(-.385,.22,.88)],.012,'krom',8);[tup([W3(x,-.26,.013),W3(x,.26,.013)],.012,'krom',8) for x in(.10,-.20)];tup([W3(.24,-.25,.40),W3(.24,.25,.40)],.012,'krom',8)
def ag(P0,P1,sark,v0,v1,m_=6):                                             # sarkan örgü yüzey
    for i in range(m_):
        for j in range(m_): f=lambda i,j:tuple(np.array(P0)*(1-i/m_)+np.array(P1)*(i/m_)+np.array((0,0,-sark*math.sin(math.pi*i/m_)))+np.array((-s1,c1,0))*(j/m_-.5)*.50);q([f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)],[bol('orgu',(j+v)/m_,v0+(v1-v0)*(i+u)/m_) for u,v in((0,0),(1,0),(1,1),(0,1))])
ag(W3(.24,0,.41),W3(-.20,0,.37),.03,0,1);ag(W3(-.20,0,.37),W3(-.375,0,.875),0,1,0)
BC_=W3(.02,.62,.185);D_=kut(BC_,(.32,.50,.35),SY,'kapakk','buz');kut(W3(.02,.62,.375),(.335,.515,.045),SY,'kapakk');RC=W3(-.04,.70,.495);D_=kut(RC,(.075,.29,.19),SY+math.radians(-140),'deri','radyo')
for y,z in((-.075,-.035),(-.112,-.035)): bo(D_(.036,-y,z),D_(.052,-y,z),.017,'krom',14)
tup([D_(0,-.12,.095),D_(0,-.12,.135),D_(0,.12,.135),D_(0,.12,.095)],.007,'deri',6);bo(D_(-.02,.125,.09),D_(-.02,.34,.50),.0028,'krom',6)
KP=W3(.06,.50,.413);kut(KP,(.20,.135,.030),SY+.3,'kapak');kut(KP,(.194,.139,.022),SY+.3,'kagit');t_=W3(.10,-.46,0);bo(t_,(t_[0],t_[1],ZD+.23),.045,'termos',16);bo((t_[0],t_[1],ZD+.23),(t_[0],t_[1],ZD+.31),.040,'krom',16)
print('SANDALYE göz',[round(v,3) for v in W3(-.02,0,1.16)],'radyo',[round(v,3) for v in RC])
# kıyıdaki beyaz bank: meşenin gölgesinde, göle bakar
BKX,BKY=X0-1.2,YD+7.2;BY=math.atan2(CY-BKY,CX-BKX)+.12;bz=yer(BKX,BKY)-.05;E3=lambda x,y,z:(BKX+x*math.cos(BY)-y*math.sin(BY),BKY+x*math.sin(BY)+y*math.cos(BY),bz+z)
def tahta(a,b,gen,kal,yon,ad):                                            # iki uç arasında tahta; yon: genişlik yönü
    a,b,yon=[np.array(v,float) for v in(a,b,yon)];n3=np.cross(b-a,yon);n3/=np.linalg.norm(n3);yon/=np.linalg.norm(yon);C=[p+yon*i*gen/2+n3*k*kal/2 for k in(-1,1) for p,i in((a,-1),(b,-1),(b,1),(a,1))]
    for f in((4,5,6,7),(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): q([C[i] for i in f],[bol(ad,*u) for u in UV4])
yv=lambda *v:np.array(E3(*v))-np.array(E3(0,0,0))
for i,x in enumerate((-.13,.0,.13)): tahta(E3(x,-.75,.44),E3(x,.75,.44),.115,.028,yv(1,0,0),'beyaz' if i%2 else 'beyaz2')
for i,z in enumerate((.58,.71,.84)): tahta(E3(-.215-.10*(z-.5),-.75,z),E3(-.215-.10*(z-.5),.75,z),.105,.024,yv(-.10,0,1),'beyaz2' if i%2 else 'beyaz')
for y in(-.55,.55): tahta(E3(.14,y,0),E3(.12,y,.42),.07,.07,yv(1,0,0),'beyaz');tahta(E3(-.17,y,0),E3(-.26,y,.90),.07,.06,yv(1,0,.1),'beyaz2');tahta(E3(-.18,y,.20),E3(.13,y,.20),.06,.03,yv(0,0,1),'beyaz')
tahta(E3(-.02,-.55,.20),E3(-.02,.55,.20),.06,.03,yv(0,0,1),'beyaz2');print('BANK',BKX,BKY,round(math.degrees(BY),1))
# --- kıyı eşyası, her biri bir sebeple
def su_kenari(t,s): 
    for r in np.arange(.5,2.2,.002):
        x=CX+RX*r*math.cos(t);y=CY+RY*r*math.sin(t)
        if kiyi(x,y)>=s: return x,y,yer(x,y)-.05
def simit(c_,egim,yaw,R1,r1):                                             # lastik: x ekseninde yatırılmış halka
    n=40;m=14;e1=np.array((math.cos(yaw),math.sin(yaw),0));e2=np.array((-math.sin(yaw)*math.cos(egim),math.cos(yaw)*math.cos(egim),math.sin(egim)));e3=np.cross(e1,e2)
    def P(i,j): a=2*math.pi*i/n;b=2*math.pi*j/m;rr=R1+r1*(math.cos(b) if abs(math.cos(b))<.8 else .84*np.sign(math.cos(b)));return tuple(np.array(c_)+(e1*math.cos(a)+e2*math.sin(a))*rr+e3*r1*1.05*math.sin(b))
    for i in range(n):
        for j in range(m): dis=j<2 or j>=m-2;ic=5<=j<9;u=lambda a:(a%5)/5 if a%5 or a==i else 1.;v=lambda b:(((b+2)%m)/4) if dis else (0 if ic else ((b-2)/3 if b<=5 else (12-b)/3));q([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],[bol('siyah' if ic else 'lyan' if dis else 'lust',np.clip(a,0,1),np.clip(b,0,1)) for a,b in((u(i),v(j)),(u(i+1),v(j)),(u(i+1),v(j+1)),(u(i),v(j+1)))])
lx,ly=X0+1.6,YD+4.2;simit((lx,ly,yer(lx,ly)+.02),.42,.5,.25,.085);LAST=(lx,ly)
def don3(c_,e,P,k=20):                                                   # eksen e boyunca döner cisim: (s,r,ad,v)
    e=np.array(e,float);e/=np.linalg.norm(e);w=np.cross(e,(0,0,1.));w/=np.linalg.norm(w);v_=np.cross(w,e);D=lambda s,r,j:np.array(c_)+e*s+(w*math.cos(2*math.pi*j/k)+v_*math.sin(2*math.pi*j/k))*r
    for (s0,r0,_,v0),(s1,r1,ad,v1) in zip(P,P[1:]):
        for j in range(k): u0,u1=(j%10)/10,(j%10+1)/10;q([D(s0,r0,j),D(s1,r1,j),D(s1,r1,j+1),D(s0,r0,j+1)],[bol(ad,u0,v0),bol(ad,u0,v1),bol(ad,u1,v1),bol(ad,u1,v0)])
sx,sy,sz=su_kenari(1.95,.9);don3((sx,sy,sz+.24),(.75,.5,.30),[(-.34,.01,'smb',1),(-.32,.30,'smb',1),(-.10,.46,'smb',.05),(-.10,.46,'smk',1),(.06,.46,'smk',.5),(.09,.42,'smk',.3),(.10,.27,'smk',0),(.10,.27,'smko',1),(.78,.15,'smko',0),(.79,.02,'pas',.5)]);boru([(sx+.60+.07*math.cos(t),sy+.42,sz+.50+.07*math.sin(t)) for t in np.arange(11)*math.pi/5],.016,'pas',6)
bx_,by_,bz_=su_kenari(1.25,.4);e=np.array((CX-bx_,CY-by_,0));e/=np.linalg.norm(e);don3((bx_,by_,bz_+.42),(e[0],e[1],-.10),[(-3.6,.50,'beton',0),(-2.4,.50,'beton',1),(-1.2,.50,'beton',0),(.35,.50,'beton',1),(.35,.50,'kesit',0),(.35,.40,'kesit',1),(-1.4,.40,'betic',0),(-1.42,.01,'siyah',.5)],22);BORU=(bx_,by_)
def kutuk(t,s,yaw,b,r,dal):
    x,y,z=su_kenari(t,s);d=np.array((math.cos(yaw),math.sin(yaw),.05));w=np.array((-d[1],d[0],0));P=[np.array((x,y,z+r*.7))+d*u*b+w*.10*b*math.sin(3*u+1)+np.array((0,0,.05*math.sin(5*u))) for u in np.linspace(-.5,.5,7)];tup(P,[r*k for k in(.75,1.05,1,.95,.9,.8,.62)],'kutuk',10)
    for u,h_,yo in dal: p=P[u];o_=w*yo*h_+d*h_*.4+np.array((0,0,h_*.55));tup([p,p+o_*.5+d*.05,p+o_],[r*.5,r*.36,r*.18],'kutuk',7)
kutuk(3.75,.5,1.0,2.6,.15,((2,.7,1),(4,.6,-1)));kutuk(2.55,1.0,-.35,2.1,.12,((3,.6,1),(5,.4,-1)));kutuk(5.35,.3,.5,3.0,.17,((1,.6,-1),(4,.9,1)))
def kaya(x,y,z,r):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);d=rg.normal(0,1,(3,3));ka=lambda c_:1+.09*sum(math.sin(2.6*(c_.x*a+c_.y*b_+c_.z*g_)+i) for i,(a,b_,g_) in enumerate(d));P={v.index:(lambda k,c_:(x+c_.x*r*1.2*k,y+c_.y*r*k,z+c_.z*r*.7*k,c_.copy()))(ka(v.co),v.co) for v in bm.verts}
    for f in bm.faces: q([P[v.index][:3] for v in f.verts],[bol('tas',.5+.42*P[v.index][3].x+.05*P[v.index][3].y,.5-.42*P[v.index][3].z) for v in f.verts])
    bm.free()
for t in np.arange(0,6.28,.16):
    if abs(math.atan2(math.sin(t-math.pi),math.cos(t-math.pi)))<.30 or rg.random()<.45: continue
    x,y,z=su_kenari(t+rg.uniform(-.05,.05),rg.uniform(-1.3,.7));r=rg.uniform(.12,.42);kaya(x,y,z+r*.15,r)
for a in(-.35,.1,.5): kaya(bx_+e[0]*.6+a*2*-e[1],by_+e[1]*.6+a*2*e[0],bz_-.02,.26)
fbx('SM_DV_GolEsya')
# --- bitkiler, ağaçlar, su üstü, canlılar: resimden kesilir
def ortu(S,golge=True):
    a=cv2.resize(S,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).astype('f');h,w=a.shape[:2];hs=cv2.cvtColor((a/255).clip(0,1),cv2.COLOR_BGR2HSV);m=cv2.dilate(((hs[...,1]>.15)|(hs[...,2]<.42)).astype('uint8'),np.ones((31,31)));y_=(1-m).astype('f');g=lambda x:cv2.GaussianBlur(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),26);bg=cv2.resize(g(a*y_[...,None])/(g(y_)[...,None]+1e-4),(w,h))
    b_,g_,r_=a[...,0],a[...,1],a[...,2];al=np.clip((np.maximum(g_,r_)-b_-16)/20,0,1);k=bg.mean(2)-a.mean(2);return a,np.maximum(al,np.clip((k-70)/30,0,1)),bg
P5=ortu(S5);a7,al7,bg7=ortu(S7);k7=bg7.mean(2)-a7.mean(2);al7=np.maximum(al7,np.clip((k7-42)/24,0,1)*(np.mgrid[:a7.shape[0],:a7.shape[1]][0]<1110));mor=np.clip((a7[...,0]-a7[...,1]-14)/14,0,1)*(np.mgrid[:a7.shape[0],:a7.shape[1]][1]>1440);al7=np.maximum(al7,mor)
for x0,y0,x1,y1 in((862,172,912,218),(948,142,988,174)): al7[2*y0:2*y1,2*x0:2*x1]=np.maximum(al7[2*y0:2*y1,2*x0:2*x1],np.clip((a7[2*y0:2*y1,2*x0:2*x1].min(2)-bg7[2*y0:2*y1,2*x0:2*x1].mean(2)-4)/10,0,1))
a8=cv2.resize(S8,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).astype('f')
al8=np.zeros(a8.shape[:2],'f');cg=np.zeros(S8.shape[:2],'uint8')           # balıkların çevresi elle çizilir: gümüş karın ile açık zemin birbirine çok yakın
cv2.fillPoly(cg,[np.int32([(731,403),(760,372),(820,350),(900,340),(950,338),(985,293),(1003,310),(1002,338),(1060,345),(1108,313),(1130,360),(1185,367),(1277,326),(1240,395),(1270,461),(1190,420),(1122,428),(1108,478),(1058,450),(1000,456),(944,460),(948,498),(930,501),(895,457),(820,445),(765,428),(735,411)]),np.int32([(169,633),(190,618),(225,613),(258,601),(270,615),(305,622),(334,612),(324,634),(334,655),(303,640),(268,648),(244,655),(240,662),(232,655),(200,650),(178,642)])],255)
t=S8[478:740,554:926];hv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);m=((hv[...,1]>48)|(hv[...,2]<120)).astype('uint8');m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'uint8'));k,Lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);cg[478:740,554:926]=np.isin(Lb,[i for i in range(1,k) if st[i,4]>60])*255
al8=cv2.GaussianBlur(cv2.resize(cg.astype('f')/255,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),(0,0),1.6).clip(0,1)
B=dict(Mang1=(5,1030,272,1216,492,3.6),Mang2=(5,1166,444,1316,690,2.6),Uzum=(5,842,310,1132,664,3.0),Saz1=(5,690,318,842,478,2.0),Saz2=(5,704,540,876,692,1.9),Yulaf1=(5,502,294,686,488,1.7),Yulaf2=(5,476,574,660,692,1.0),Pal1=(5,338,342,510,470,1.6),Pal2=(5,232,514,444,690,1.7),
 Mese=(7,28,320,424,664,9.5),Cam=(7,280,72,548,616,15.),Servi=(7,456,216,704,676,12.),Sumbul1=(7,724,300,1062,470,.55),Sumbul2=(7,1088,314,1272,450,.45),Nil=(7,716,94,1084,274,0),Mercimek=(7,722,546,1002,680,0),Kefal=(8,726,286,1284,508,0),Yavru=(8,164,596,336,666,0),Yengec=(8,554,478,926,740,0))
AB=np.zeros((2048,2048,4),'uint8');AB[...,:3]=(30,70,62);YB={};xx=yy=2;sh=0
OL=dict(Mese=1.0,Cam=.80,Servi=.90,Kefal=.6,Yavru=.8,Yengec=.5,Sumbul1=.75);
def boyu(k): n,(kay,x0,y0,x1,y1,_)=k;return -(y1-y0)*OL.get(n,.72)
for ad,(kay,x0,y0,x1,y1,mt) in sorted(B.items(),key=boyu):
    a,al=(P5[0],P5[1]) if kay==5 else (a7,al7) if kay==7 else (a8,al8);t=a[2*y0:2*y1,2*x0:2*x1].copy();p=al[2*y0:2*y1,2*x0:2*x1].copy();H,Wd=p.shape;yy_,xx_=np.mgrid[:H,:Wd];yx,xx1=yy_/2+y0,xx_/2+x0
    if ad=='Mang1': p[int(H*.93):]=0;p[int(H*.80):,:int(Wd*.03)]=0
    if ad=='Mang2': p[(yx<480)&(xx1<1202)]=0;p[:int(H*.44),:int(Wd*.10)]=0;p[int(H*.93):]=0
    if ad=='Uzum': p[int(H*.96):]=0;p[(xx1>1034)&(yx<494)]=0;p[:int(H*.35),int(Wd*.70):]=0;p[int(H*.5):,:int(Wd*.09)]=0
    if ad=='Pal1': p[int(H*.93):]=0
    if ad=='Mese': p[(yx>628)&((xx1<205)|(xx1>262))]=0;p[(yx>656)]=0;p[(xx1>318)&(yx<352)]=0;p[(xx1>330)&(yx<405)&(xx1-330>(yx-322)*.75)]=0;p[xx1>413]=0;p[(xx1>345)&(yx>602)]=0
    if ad=='Cam': p[(yx>330)&(xx1<352)]=0;p[(yx>366)&(xx1<405)]=0;p[(yx>300)&(xx1>498)]=0;p[(yx>338)&(xx1>470)]=0;p[(yx>606)&((xx1<410)|(xx1>446))]=0;p[(yx>614)]=0
    if ad=='Servi': p[(yx<330)&(xx1<500)]=0;p[(yx<302)&(xx1<534)]=0;p[(yx>666)]=0;p[(xx1<474)&(yx<372)]=0
    if ad in('Saz1','Saz2','Pal1','Pal2','Yulaf2'): q1=np.random.default_rng(3);us=cv2.resize(q1.uniform(.02,.34,(1,Wd//9)).astype('f'),(Wd,1),interpolation=cv2.INTER_LINEAR)[0]+.30*np.abs(np.linspace(-1,1,Wd))**2.2;p*=(yy_>us[None]*H)
    if ad=='Nil': p[(yx>256)&(xx1>1006)]=0
    k,Lb,st,_=cv2.connectedComponentsWithStats((p>.4).astype('uint8'),connectivity=8);bu=st[1:,4].max()
    if ad not in('Nil','Mercimek'): p[np.isin(Lb,[i for i in range(1,k) if st[i,4]<max(40,bu*.002) or (st[i,4]<bu*.3 and (st[i,0]<=1 or st[i,0]+st[i,2]>=Wd-1 or st[i,1]<=1))])]=0
    for c0 in range(6): p[:,c0]=0;p[:,Wd-1-c0]=0
    w1=(p>.7).astype('f');d1=cv2.GaussianBlur(t*w1[...,None],(0,0),5)/(cv2.GaussianBlur(w1,(0,0),5)[...,None]+1e-4);o2=(t*w1[...,None]).sum((0,1))/w1.sum();tt=np.clip(cv2.GaussianBlur(w1,(0,0),5)*30,0,1)[...,None];t=np.where(p[...,None]>.7,t,d1*tt+o2*(1-tt))
    r1=OL.get(ad,.72);t=cv2.resize(np.dstack([t,p*255]).clip(0,255).astype('uint8'),None,fx=r1,fy=r1,interpolation=cv2.INTER_AREA);H,Wd=t.shape[:2]
    if xx+Wd>2046: xx=2;yy+=sh+6;sh=0
    AB[yy:yy+H,xx:xx+Wd]=t;YB[ad]=(xx,yy,Wd,H,mt);xx+=Wd+6;sh=max(sh,H)
print('bitki atlası',yy+sh);assert yy+sh<2048;cv2.imwrite(K+'T_DV_GolBitki.png',AB);__import__('json').dump(YB,open(K+'golbitki.json','w'));k_=AB[...,3:]/255.;cv2.imwrite('/tmp/gb.jpg',cv2.resize((AB[...,:3]*k_+np.full_like(AB[...,:3],(200,150,210))*(1-k_)).astype('uint8'),(1300,1300),interpolation=3))
VB=[];FB=[];U0=[];U1=[];r=np.random.default_rng(7)
def dik(ad,x,y,z,b,yaw):
    X_,Y_,W1,H1,mt=YB[ad];g1=mt*b*W1/H1;fa=r.random()
    for k in range(3):
        f=yaw+math.pi*k/3;d=(math.cos(f),math.sin(f));n0=len(VB)
        for u,v in((0,0),(1,0),(1,1),(0,1)): VB.append((x+g1*(u-.5)*d[0],y+g1*(u-.5)*d[1],z-.06+v*mt*b));U0.append(((X_+1.5+u*(W1-3))/2048,1-(Y_+H1-1.5-v*(H1-3))/2048));U1.append((v*mt*b/5,fa))
        FB.append((n0,n0+1,n0+2,n0+3))
aci=lambda t,m_:abs(math.atan2(math.sin(t-m_),math.cos(t-m_)))
def bos(x,y): return (X0-3<x<X1+2 and abs(y-YD)<2.4) or (x<X0+3 and abs(y-YD)<6 and x>X0-14) or math.hypot(x-bx_,y-by_)<1.6 or math.hypot(x-sx,y-sy)<1.3 or (43<x<53 and y>-104)
sa=0
for i in range(2600):
    t=r.random()*2*math.pi;ku_=math.sin(3*t+.7)+.8*math.sin(7*t+2)+r.normal(0,.35);ro=aci(t,math.atan2((-60+105)/RY,1.0))
    s=r.choice([r.uniform(-2.6,.6),r.uniform(.4,4.),r.uniform(3,9)],p=[.55,.25,.20]);x=y=None
    for q_ in np.arange(.6,1.9,.01):
        x=CX+RX*q_*math.cos(t);y=CY+RY*q_*math.sin(t)
        if kiyi(x,y)>=s: break
    if bos(x,y) or not(DX0-6<x<DX1+6 and DY0-6<y<DY1+2): continue
    if s<.6: ad='Saz1' if r.random()<.5 else 'Saz2';ok=ku_>.25;b=r.uniform(.65,1.05)
    elif s<4: ad=r.choice(['Yulaf1','Yulaf2','Pal1','Pal2','Uzum'],p=[.25,.35,.14,.14,.12]);ok=ku_>-.1;b=r.uniform(.6,1.)
    else: ad=r.choice(['Pal1','Pal2','Uzum','Yulaf1'],p=[.3,.3,.2,.2]);ok=ku_>.2;b=r.uniform(.7,1.15)
    if ro<.75 and ad in('Uzum',): ok=False                               # roketin önü alçak kalır
    if ok: dik(ad,x,y,yer(x,y)-.05,b,r.random()*3);sa+=1
    if sa>520: break
for t,ad,b in((.55,'Mang2',.8),(-.35,'Mang1',1.),(-.75,'Mang2',1.),(-1.4,'Mang1',1.1),(-2.2,'Mang2',1.05),(2.2,'Mang1',.9),(2.75,'Mang2',.9),(-2.75,'Mang1',.85)): x,y,z=su_kenari(t,-.4);dik(ad,x,y,z,b,t)
for k in range(7): dik('Yulaf2',LAST[0]+r.uniform(-.16,.16),LAST[1]+r.uniform(-.16,.16),yer(*LAST)-.1,r.uniform(.35,.6),k)
def yat(ad,x,y,z,gen,boy_,yaw,sal=0.):                                     # suya yatan yaprak
    X_,Y_,W1,H1,_=YB[ad];n0=len(VB);fa=r.random()
    for u,v in((0,0),(1,0),(1,1),(0,1)): dx,dy=(u-.5)*gen,(v-.5)*boy_;VB.append((x+dx*math.cos(yaw)-dy*math.sin(yaw),y+dx*math.sin(yaw)+dy*math.cos(yaw),z));U0.append(((X_+1.5+u*(W1-3))/2048,1-(Y_+H1-1.5-v*(H1-3))/2048));U1.append((sal,fa))
    FB.append((n0,n0+1,n0+2,n0+3))
# ağaçlar: meşe bankın arkasında, serviler suyun içinde, çamlar kuzey ve batı sırtta
dik('Mese',BKX-3.4,BKY+2.4,yer(BKX-3.4,BKY+2.4)-.1,1.,.4);dik('Mese',X0-6.5,YD-9.5,yer(X0-6.5,YD-9.5)-.1,.85,1.6)
for t,s1_,b in((-2.45,-1.6,.95),(-2.15,-3.2,.8),(-1.05,-1.3,1.05),(1.75,-1.8,.8)): x,y,z=su_kenari(t,s1_);dik('Servi',x,y,z-.1,b,t)
for t,s1_,b in((2.55,9,.95),(2.95,11,1.05),(-2.7,9,1.),(-1.7,8,.9),(-.85,9,1.),(1.5,8.5,.8)): x,y,z=su_kenari(t,s1_);dik('Cam',x,y,z-.1,b,t*2)
# nilüferler güneybatı koyunda, su mercimeği sazların dibinde, sümbüller kuzey kıyıda
for i in range(16): t=-2.55+r.normal(0,.22);x,y,_=su_kenari(t,-r.uniform(1.6,5.5));yat('Nil',x,y,SU+.012+.0015*i,r.uniform(1.5,2.4),r.uniform(1.4,2.2),r.random()*6.28)
for i in range(26): t=r.choice([-2.5,-1.5,1.9,.6])+r.normal(0,.25);x,y,_=su_kenari(t,-r.uniform(.5,2.4));bos(x,y) or yat('Mercimek',x,y,SU+.006+.0004*i,r.uniform(.8,1.9),r.uniform(.8,1.7),r.random()*6.28)
for i in range(18): t=1.95+r.normal(0,.20);x,y,_=su_kenari(t,-r.uniform(1.,3.4));dik('Sumbul1' if i%3 else 'Sumbul2',x,y,SU+.03,r.uniform(.8,1.15),r.random()*3)
for x,y,d_ in((X0+2.9,YD-1.9,.7),(X0+4.4,YD+2.1,2.4)): yat('Yengec',x,y,yer(x,y)-.035,.21,.15,d_)
print('bitki',sa);cik('SM_DV_GolBitki',VB,FB,U0,U1,'DV_GolBitki')

# --- kefal ve yavru balık: resmin iki yüzü, gövde şişkin; burun +x
def balikm(ad,sp,boy_,kal):
    X_,Y_,W1,H1,_=YB[sp];n=14;m_=6;Vb=[];Fb=[];Ub=[];hb=boy_*H1/W1
    for yn in(1,-1):
        n0=len(Vb)
        for i in range(n+1):
            for j in range(m_+1): u=i/n;v=j/m_;e=max(0,1-((v-.52)/.34)**2)**.5*(max(0,math.sin(math.pi*min(1,u/.86)**.75)) if u<.86 else 0);Vb.append((boy_*(.5-u),yn*kal/2*e,hb*(.5-v)));Ub.append(((X_+1.5+u*(W1-3))/2048,1-(Y_+1.5+v*(H1-3))/2048))
        for i in range(n):
            for j in range(m_): a_=n0+i*(m_+1)+j;f=(a_,a_+1,a_+m_+2,a_+m_+1);Fb.append(f if yn<0 else f[::-1])
    cik(ad,Vb,Fb,Ub,[(0,0)]*len(Vb),'DV_GolBitki')
balikm('SM_DV_Kefal','Kefal',.46,.075);balikm('SM_DV_Yavru','Yavru',.075,.010)
# --- bot izleri: patikadan iskeleye; dokunun kenarı yumuşar
t=ac(S9,[(60,560),(330,425),(372,500),(100,625)],512,220).astype('f');o_=np.median(t[:14].reshape(-1,3),0);yy_,xx_=np.mgrid[:220,:512];e=np.clip((1-((xx_-256)/250)**4-((yy_-110)/106)**4)*3,0,1);cv2.imwrite(K+'T_DV_GolIz.png',np.dstack([t,e*230]).clip(0,255).astype('uint8'))
Vi=[];Fi=[];Ui=[];P=[(47.6,-76.),(48.2,-86.),(50.5,-96.),(53.6,-103.),(X0+.2,YD)];L=[]
for (x0,y0),(x1,y1) in zip(P,P[1:]): n=int(math.hypot(x1-x0,y1-y0)/.72);L+=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,math.atan2(y1-y0,x1-x0)) for i in range(n)]
for i,(x,y,f) in enumerate(L):
    sg=1 if i%2 else -1;x-=sg*.11*math.sin(f);y+=sg*.11*math.cos(f);f+=sg*.12+rg.normal(0,.04);n0=len(Vi)
    for u,v in((0,0),(1,0),(1,1),(0,1)): dx,dy=(u-.5)*.33,(v-.5)*.14*sg;X_=x+dx*math.cos(f)-dy*math.sin(f);Y_=y+dx*math.sin(f)+dy*math.cos(f);Vi.append((X_,Y_,yer(X_,Y_)-.05+.012));Ui.append((u,1-v))
    Fi.append((n0,n0+1,n0+2,n0+3) if sg>0 else (n0+3,n0+2,n0+1,n0))
cik('SM_DV_GolIz',Vi,Fi,Ui,None,'DV_GolIz')
# su halkası: 1 m yarıçaplı düz kare; halkayı gölgelendirici çizer
cik('SM_DV_Halka',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],None,'DV_Halka')
