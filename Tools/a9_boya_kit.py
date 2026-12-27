# BOYA TAKIMI (MAY'ın garajı): elde tutulan tabanca, altı renk, üç yeni teneke, zımpara takozu + sesleri -> Paket/Dis/SM_DV_Boya*.fbx, T_DV_BoyaKit.png, SW_MG_*.wav.   python3 Tools/a9_boya_kit.py
# Tezgâhtaki tabanca pişmiş odadan çıkarılır (gölgesi kalır): oyuncu onu gerçekten eline alır. Renkler 1960'ların tamirhane renkleridir; sıra A9ExpeditionPaint.cpp ile aynıdır.
import bpy,bmesh,math,os,numpy as np,cv2,wave
from mathutils import Vector
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(60)
RENK=[(224,214,186),(232,208,128),(146,152,150),(116,164,146),(124,166,194),(152,72,54)]      # krem, soluk sarı, gri, deniz yeşili, gök mavisi, tuğla
KARE={};A=np.zeros((512,512,4),np.uint8);A[:]=(120,124,122,150)
def sw(ad,rgb,al,lek=.05,cz=0.):
    i=len(KARE);x,y=(i%5)*100+4,(i//5)*100+4;n=cv2.GaussianBlur(rg.normal(0,1,(96,96)).astype('f'),(0,0),7);n/=n.std();f=rg.normal(0,1,(96,96));t=np.float32(rgb[::-1])*(1+lek*n+min(.018,lek)*.5*f)[...,None]
    if cz: s=cv2.GaussianBlur(rg.normal(0,1,(96,96)).astype('f'),(0,0),sigmaX=9,sigmaY=.7);t*=(1+cz*s/s.std())[...,None]
    A[y:y+96,x:x+96,:3]=np.clip(t,0,255);A[y:y+96,x:x+96,3]=al;KARE[ad]=(x+4,y+4,88,88)
for i,c in enumerate(RENK): sw('r%d'%i,c,170,.02)
sw('krom',(168,166,160),104,.012);sw('teneke',(166,164,156),112,.08,.04);sw('koyu',(38,38,40),190);sw('mese',(148,104,66),190,.08,.10);sw('zimpara',(116,72,48),235,.10);sw('kirmizi',(150,44,36),130);sw('cam',(196,204,200),40,.02);sw('kagit',(222,214,190),200,.04);cv2.imwrite(K+'T_DV_BoyaKit.png',A)
class Is:
    def __init__(s): s.V=[];s.F=[];s.U=[]
    def q(s,P,ad):
        x,y,w,h=KARE[ad];n=len(s.V);s.V+=[tuple(p) for p in P];s.F.append(tuple(range(n,n+len(P))));c=[(0,0),(1,0),(1,1),(0,1)] if len(P)==4 else [(.5+.5*math.cos(2*math.pi*i/len(P)),.5+.5*math.sin(2*math.pi*i/len(P))) for i in range(len(P))];s.U+=[((x+a*w)/512,1-(y+b*h)/512) for a,b in c]
    def tor(s,o,e,L,ad,n=18):
        o,e=Vector(o),Vector(e).normalized();u=e.orthogonal().normalized();v=e.cross(u);H=[]
        for l in L: H.append(([o+e*l[0]+(u*math.cos(2*math.pi*i/n)+v*math.sin(2*math.pi*i/n))*l[1] for i in range(n)],l[2] if len(l)>2 else ad))
        for (a,_),(b,k) in zip(H,H[1:]):
            for i in range(n): j=(i+1)%n;s.q([a[i],a[j],b[j],b[i]],k)
    def boru(s,P,r,ad,n=8):
        for a,b in zip(P,P[1:]): a,b=Vector(a),Vector(b);s.tor(a,b-a,[(0,.0005),(0,r),((b-a).length,r),((b-a).length,.0005)],ad,n)
    def ku(s,c,d,ad):
        c=Vector(c);x,y,z=[v/2 for v in d];p=lambda a,b,e:c+Vector((a*x,b*y,e*z))
        for f in(((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)),((-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1))): s.q([p(*v) for v in f],ad)
    def yaz(s,ad,yum=True):
        bpy.ops.wm.read_factory_settings(use_empty=True);m=bpy.data.meshes.new(ad);m.from_pydata([[c*100 for c in v] for v in s.V],[],s.F);u=m.uv_layers.new(name='UV0');[setattr(u.data[i],'uv',c) for i,c in enumerate(s.U)];b=bmesh.new();b.from_mesh(m);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-3);b.to_mesh(m);m.materials.append(bpy.data.materials.new('DV_BoyaKit'));m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
        o=bpy.data.objects.new(ad,m);bpy.context.scene.collection.objects.link(o);m.set_sharp_from_angle(angle=.7);o.select_set(True);bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward=AF,axis_up=AU,global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,sum(len(f)-2 for f in s.F))
# öteki SM_DV modelleri hangi eksenle yazıldıysa öyle
t_=open(R+'Tools/a9_dv_kamyonet.py',encoding='utf-8').read();import re;x_=re.search(r"export_scene\.fbx\(([^\n]*)",t_).group(1);AF=(re.search(r"axis_forward='([^']+)'",x_) or [0,'-Z'])[1];AU=(re.search(r"axis_up='([^']+)'",x_) or [0,'Y'])[1];print('eksen',AF,AU,x_[:260])
g=Is()      # tabanca: +X namlu, memenin ucu (.205,0,.05); kabza -Z'ye iner; altta asma kap bağlantısı
g.tor((0,0,.05),(1,0,0),[(-.02,.001),(-.02,.016),(0,.021),(.14,.019),(.15,.026),(.172,.028),(.19,.019),(.198,.008),(.205,.006),(.205,.001)],'krom',20);[g.ku((.196,s*.018,.05),(.022,.007,.012),'krom') for s in(-1,1)]
g.boru([(.022,0,.045),(-.012,0,-.075)],.0155,'krom',12);g.boru([(.024,0,.030),(-.010,0,-.070)],.0175,'koyu',12);g.boru([(.085,0,.040),(.070,0,.0),(.040,0,-.040)],.0055,'krom',8);g.tor((-.045,0,.05),(1,0,0),[(0,.001),(0,.012),(.018,.012),(.025,.008)],'krom',14);g.tor((.03,0,.071),(0,0,1),[(0,.006),(.016,.006),(.018,.001)],'krom',10)
g.boru([(.105,0,.045),(.105,0,-.012)],.010,'krom',12);g.tor((.105,0,-.012),(0,0,-1),[(0,.012),(.002,.043),(.014,.043)],'krom',22);g.boru([(-.012,0,-.075),(-.016,0,-.098),(-.05,.02,-.17),(-.12,.05,-.30),(-.26,.09,-.44),(-.50,.12,-.56)],.0075,'kirmizi',8);g.yaz('SM_DV_BoyaTabanca')
for i in range(6):
    k=Is();k.tor((.105,0,-.026),(0,0,-1),[(0,.041),(.028,.0415,'cam'),(.030,.0415),(.095,.0415),(.100,.036),(.100,.001)],'r%d'%i,22);k.yaz('SM_DV_BoyaKap_%d'%i)
for i in(3,4,5):
    k=Is();k.tor((0,0,0),(0,0,1),[(0,.001),(0,.082),(.004,.085),(.060,.085),(.060,.0856,'kagit'),(.140,.0856,'kagit'),(.140,.085),(.185,.085),(.19,.090),(.196,.088),(.196,.078),(.165,.077,'r%d'%i),(.165,.001,'r%d'%i)],'teneke',26);k.boru([(-.088,0,.15),(-.07,.05,.09),(0,.092,.055),(.07,.05,.09),(.088,0,.15)],.003,'krom',6)
    for a,l in((.3,.09),(.8,.05),(1.7,.12),(2.6,.06),(4.0,.10),(5.2,.07)): k.ku((.0866*math.cos(a),.0866*math.sin(a),.186-l/2),(.004+.010*abs(math.sin(a)),.004+.010*abs(math.cos(a)),l),'r%d'%i)
    k.yaz('SM_DV_BoyaTeneke_%d'%i)
k=Is();k.ku((0,0,.030),(.125,.068,.036),'mese');k.ku((0,0,.006),(.127,.070,.012),'zimpara');[k.ku((s*.0635,0,.022),(.003,.070,.030),'zimpara') for s in(-1,1)];k.yaz('SM_DV_BoyaZimpara')
# pişmiş odadan tezgâhtaki tabancayı ayır: x -3,05+(.30 ± ), y 2,95+.62, z .945
f=R+'Kaynak_Varliklar/Paket/MayGaraj/SM_MG_Oda.fbx';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);o=[o for o in bpy.data.objects if o.type=='MESH'][0];M=o.matrix_world;b=bmesh.new();b.from_mesh(o.data);S=[]
ada=set()
for v0 in b.verts:
    if v0.index in ada: continue
    y=[v0];ada.add(v0.index);i=0
    while i<len(y):
        for e in y[i].link_edges:
            w=e.other_vert(y[i])
            if w.index not in ada: ada.add(w.index);y.append(w)
        i+=1
    P=np.array([(M@v.co)[:] for v in y])
    if P[:,0].min()>-3.02 and P[:,0].max()<-2.30 and P[:,1].min()>3.40 and P[:,1].max()<4.2 and P[:,2].min()>.88 and P[:,2].max()<1.09 and P[:,1].min()<3.80 and not(P[:,1].max()>3.86 and P[:,1].min()>3.72): S+=y
print('tabanca kosesi',len(S))
if len(S)>40:
    bmesh.ops.delete(b,geom=S,context='VERTS');b.to_mesh(o.data);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.scale=[1,1,1];x=open(R+'Tools/a9_oda_pisir.py',encoding='utf-8').read();e=re.search(r"bpy\.ops\.export_scene\.fbx\([^\n;]*\)",x).group(0);print(e[:300]);open('/tmp/x/mg_fbx.txt','w').write(e)
    bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(**eval('dict('+e[e.index('(')+1:-1]+')',dict(K=R+'Kaynak_Varliklar/Paket/MayGaraj/',AD='MG')))
# --- sesler (kendi sentezimiz)
SR=44100;AU_=R+'Kaynak_Varliklar/08_Ses/Expedition/'
def yaz(ad,x,db):
    x=x/np.abs(x).max()*10**(db/20);w=wave.open(AU_+ad+'.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
def dongu(N,S_): f=np.fft.rfftfreq(N,1/SR);y=np.fft.irfft(np.fft.rfft(rg.standard_normal(N))*S_(np.maximum(f,1)),N);return y/y.std()
lg=lambda f,c,w:np.exp(-(np.log(f/c)/w)**2);N=3*SR;t=np.arange(N)/SR
x=dongu(N,lambda f:lg(f,5200,.75)+.35*lg(f,1500,.5))*(1+.06*np.sin(2*np.pi*7*t)+.05*np.sin(2*np.pi*11*t))+.25*dongu(N,lambda f:lg(f,380,.4));yaz('SW_MG_Puskur',x,-9)      # 40 psi hava dar memeden: geniş bant tıslama
N=4*SR;t=np.arange(N)/SR;v=np.abs(np.sin(2*np.pi*1.25*t));x=(dongu(N,lambda f:lg(f,2600,.7)+.5*lg(f,900,.5))*v**1.3+.35*dongu(N,lambda f:lg(f,330,.35))*v**2);yaz('SW_MG_Zimpara',x,-10)      # gidiş geliş: hız sıfırdan geçerken susar
