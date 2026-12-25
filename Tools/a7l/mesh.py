# Kişisel donanım dolabı (sahibin A7L resmi) -> SM_A7_Dolap / Giysi / Kask / KapiSag / KapiSol + dokular.  python3 Tools/a7l/mesh.py
# Eksen: -X ön yüz, Z yukarı, cm; pivot tabanın ortası. Resmin çekildiği göz: ön yüzün 250 cm önünde, ortadan 70 cm solda.
import bpy,cv2,numpy as np,os
from mathutils import Matrix
P='/home/claude/aether9/Kaynak_Varliklar/Paket/A7L/';os.makedirs(P,exist_ok=True)
a=cv2.imread('/tmp/dolap/on.png');ar=cv2.imread('/tmp/dolap/arka.png');K=np.load('/tmp/dolap/kat.npz');M=dict(np.load('/tmp/dolap/m.npz'));tam=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/apollo_a7l/temiz/01_dolap.jpg');S=1728/1659
W,H=1024,2048;BG,BY,Z0=94.,196.,12.                          # açıklığın eni, boyu (cm), alt kenarı
Q=np.float32([(22,58),(778,118),(778,1702),(22,1768)]);h=cv2.getPerspectiveTransform(Q,np.float32([(0,0),(W,0),(W,H),(0,H)]))
w=lambda x,f=cv2.INTER_AREA,b=cv2.BORDER_REPLICATE:cv2.warpPerspective(x,h,(W,H),flags=f,borderMode=b)
on,arka=w(a),w(ar);D=w(K['on'],0);B=w(K['arka'],0);MM={k:w(v,0) for k,v in M.items()};giysi=np.any([MM[k]>0 for k in('govde','kol_sol','kol_sag','ayak_sol','ayak_sag')],0);kask=MM['kask']>0
# giysinin arkası boş kalınca duvar görünür: aynı duvarın rengi, levha ekleri ve perçinler
KU=w(K['kutu'],0);bos=cv2.dilate(((D>=0)|(KU>0)).astype('uint8'),np.ones((33,33)));rg=np.random.RandomState(4);yy,xx=np.mgrid[0:H,0:W].astype('f');n1=cv2.resize(rg.rand(40,20).astype('f'),(W,H),interpolation=2);n2=cv2.resize(rg.rand(260,130).astype('f'),(W,H),interpolation=2)
duv=(np.float32([96,106,108])*(.74+.22*n1+.12*n2+.10*np.clip(1-yy/H,0,1))[...,None]);
for y in(520,1010,1500): duv[y:y+4]*=.45;duv[y+4:y+6]*=1.3
for y in(500,540,990,1030,1480,1520):
    for x in range(30,W,62): cv2.circle(duv,(x,y),6,(70,78,80),-1,cv2.LINE_AA);cv2.circle(duv,(x-1,y-2),4,(142,152,154),-1,cv2.LINE_AA)
k=cv2.GaussianBlur((bos*(B>50)).astype('f'),(0,0),7)[...,None];arka=np.clip(arka*(1-k)+duv*k,0,255).astype('uint8')
on=np.where(cv2.dilate(((D>=0)|(KU>0)).astype('uint8'),np.ones((5,5)))[...,None]>0,on,cv2.erode(on,np.ones((3,3))))
cv2.imwrite(P+'T_A7_On.png',on);cv2.imwrite(P+'T_A7_Arka.png',arka)
def duz(q,ww,hh): return cv2.warpPerspective(tam,cv2.getPerspectiveTransform(np.float32(q)*S,np.float32([(0,0),(ww,0),(ww,hh),(0,hh)])),(ww,hh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
dis=np.zeros((1024,1024,3),'uint8');dis[:]=(168,178,180)
dis[:,0:400]=duz([(1237,316),(1533,280),(1534,1942),(1233,1886)],400,1024)            # kapının içi
dis[:,404:704]=duz([(158,306),(288,258),(290,2040),(162,1902)],300,1024)               # yan yüz
c=duz([(500,216),(1180,272),(1180,300),(500,252)],1024,40);dis[984:1024,:]=cv2.resize(c,(1024,40));bo=dis[300:560,440:560].copy();dis[0:980,708:1024]=cv2.resize(cv2.GaussianBlur(bo,(0,0),1.2),(316,980),interpolation=2)
nn=cv2.resize(rg.rand(60,20).astype('f'),(316,980),interpolation=2);z=np.clip((nn-.86)*9,0,1)[...,None];dis[0:980,708:1024]=(dis[0:980,708:1024]*(1-.45*z)).astype('uint8');cv2.imwrite(P+'T_A7_Dis.png',dis)
UZ,SX,SZ=250.,-70.,105.                                     # göz
def nokta(px,py,d):
    y=(px/W-.5)*BG;z=Z0+(1-py/H)*BY;t=(UZ+d)/UZ;return np.stack([np.clip(d,0,61.),np.clip(SX+(y-SX)*t,-BG/2-.0,BG/2+1.5),np.clip(SZ+(z-SZ)*t,Z0+.3,Z0+BY-.3)],-1)      # hiçbir parça gövdeden taşmaz
bpy.ops.wm.read_factory_settings(use_empty=True);O={}
MT={n:bpy.data.materials.new('M_A7_'+n) for n in('On','Arka','Dis')}
for n,m in MT.items():
    m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(P+'T_A7_%s.png'%n);m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.75
def yaz(ad,parca):
    """parca: [(köşeler, yüzler, uv, malzeme)]"""
    V=[];F=[];U=[];I=[];ml=[];b=0
    for v,f,u,mt in parca:
        if mt not in ml: ml.append(mt)
        V+=[(x,-y,z) for x,y,z in v];F+=[tuple(int(i)+b for i in q[::-1]) for q in f];U+=[tuple(u[i]) for q in f for i in q[::-1]];I+=[ml.index(mt)]*len(f);b+=len(v)
    me=bpy.data.meshes.new(ad);me.from_pydata(V,[],F);l=me.uv_layers.new(name='u');l.data.foreach_set('uv',np.float32(U).ravel());[me.materials.append(MT[m]) for m in ml];me.polygons.foreach_set('material_index',I)
    me.polygons.foreach_set('use_smooth',[ad in('Giysi','Kask') or ml[i]!='Dis' for i in I]);me.validate();me.update();o=bpy.data.objects.new('SM_A7_'+ad,me);bpy.context.scene.collection.objects.link(o);O[ad]=o;print(ad,sum(len(q)-2 for q in F),'üçgen',[round(v,1) for v in o.dimensions]);return o
def kat(d,m,adim,mt,kop):
    ys=np.arange(0,H+1,adim).clip(0,H-1);xs=np.arange(0,W+1,adim).clip(0,W-1);d_=d[np.ix_(ys,xs)];m_=m[np.ix_(ys,xs)];px,py=np.meshgrid(xs.astype('f'),ys.astype('f'));V=nokta(px,py,d_);n=len(xs);F=[]
    for j in range(len(ys)-1):
        for i in range(n-1):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)];ok=[m_[k] for k in q]
            if sum(ok)<3: continue
            if sum(ok)==3: q=[k for k,o in zip(q,ok) if o]
            z=[d_[k] for k in q]
            if max(z)-min(z)>kop: continue
            F.append([k[0]*n+k[1] for k in q])
    kul=np.unique(np.concatenate([np.array(f) for f in F]));no=-np.ones(n*len(ys),int);no[kul]=np.arange(len(kul));u=np.stack([px/W,1-py/H],-1).reshape(-1,2)
    return V.reshape(-1,3)[kul],[no[f] for f in map(np.array,F)],u[kul],mt
R=lambda x0,y0,x1,y1:lambda s,t:((x0+(x1-x0)*s)/1024,1-(y0+(y1-y0)*(1-t))/1024)
IC,YAN,BOYA,CER=R(3,3,397,1021),R(407,3,701,1021),R(712,4,1020,976),R(4,988,1020,1020)
def dort(p,uv=BOYA,mt='Dis'): return (p,[(0,1,2,3)],[uv(0,0),uv(1,0),uv(1,1),uv(0,1)],mt)
def kutu(x0,x1,y0,y1,z0,z1,yuz={}):
    r=[]                                                    # yüz sırası: dışarı bakar
    for ad,p in dict(on=[(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],arka=[(x1,y1,z0),(x1,y0,z0),(x1,y0,z1),(x1,y1,z1)],sol=[(x1,y0,z0),(x0,y0,z0),(x0,y0,z1),(x1,y0,z1)],sag=[(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],ust=[(x0,y0,z1),(x0,y1,z1),(x1,y1,z1),(x1,y0,z1)],alt=[(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z0)]).items():
        if yuz.get(ad,BOYA) is not None: r.append(dort(p,yuz.get(ad,BOYA)))
    return r
YG,YZ,DR=BG/2+6,Z0+BY+7,64.
g=[]
g+=kutu(-3,DR,-YG,-YG+2,5,YZ,dict(sol=YAN,on=None))+kutu(-3,DR,YG-2,YG,5,YZ,dict(sag=YAN,on=None))+kutu(-3,DR,-YG,YG,YZ-2,YZ,dict(on=None))+kutu(-3,DR,-YG,YG,5,7,dict(on=None))+kutu(DR-1,DR,-YG,YG,5,YZ)
for y0,y1,z0,z1 in((-YG,-BG/2,5,YZ),(BG/2,YG,5,YZ),(-BG/2,BG/2,Z0+BY,YZ),(-BG/2,BG/2,5,Z0)): g+=kutu(-3,.6,y0,y1,z0,z1,dict(on=CER if y1-y0>40 else BOYA))
for y in(-YG+9,YG-9):
    for x in(6,DR-8): g+=kutu(x-4,x+4,y-4,y+4,0,5.2)
xL=-BG/2;yl=nokta(np.float32([0,0]),np.float32([H,0]),np.float32([0,0]))                       # resimde görünmeyen sol iç duvar
g+=[dort([(0,xL,Z0),(DR-2,xL,Z0),(DR-2,xL,Z0+BY),(0,xL,Z0+BY)]),dort([(0,xL,Z0+BY),(DR-2,xL,Z0+BY),(DR-2,-xL,Z0+BY),(0,-xL,Z0+BY)]),dort([(DR-2,xL,Z0),(0,xL,Z0),(0,-xL,Z0),(DR-2,-xL,Z0)])]
sabit=(D>=0)&~giysi&~kask
def levha(P,n=5):
    q=cv2.perspectiveTransform(np.float32(P)[None,:,:2],h)[0];z=np.float32(P)[:,2];V=[];U=[];F=[]
    for j in range(n+1):
        for i in range(n+1):
            s_,t=i/n,j/n;c=np.float32([(1-s_)*(1-t),s_*(1-t),s_*t,(1-s_)*t]);x,y=c@q;V.append(nokta(np.float32(x),np.float32(y),np.float32(c@z)));U.append((x/W,1-y/H))
    for j in range(n):
        for i in range(n): k=j*(n+1)+i;F.append((k,k+1,k+n+2,k+n+1))
    return np.float32(V),F,U,'On'
yaz('Dolap',g+[kat(np.maximum(B,.3),np.ones((H,W),bool),32,'Arka',40),kat(D,sabit,10,'On',7)]+[levha(P_) for P_ in K['levha']])
yaz('Giysi',[kat(D,giysi,9,'On',7)]);yaz('Kask',[kat(D,kask,9,'On',8)])
kg=YG-.4
for ad,s in(('KapiSag',1),('KapiSol',-1)):                   # menteşe: x=-3, y=±YG; mesh kapalı durur, kenarı kendi sıfırında
    y0,y1=(-kg,0) if s>0 else (0,kg);ic=IC if s>0 else (lambda a_,t:IC(1-a_,t))
    ic2=(lambda a_,t:IC(a_,t)) if s>0 else (lambda a_,t:IC(1-a_,t))
    p=kutu(-4,0,y0,y1,5,YZ,dict(arka=ic2,on=BOYA));m=y0+4 if s>0 else y1-4;p+=kutu(-7.5,-6,m-1.2,m+1.2,96,122)+kutu(-6,-4,m-1,m+1,97,100)+kutu(-6,-4,m-1,m+1,118,121);yaz(ad,p)
for n,o in O.items():
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=P+'SM_A7_%s.fbx'%n,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
# önizleme
sc=bpy.context.scene;O['KapiSag'].location=(-3,-YG,0);O['KapiSag'].rotation_euler=(0,0,np.radians(115));O['KapiSol'].location=(-3,YG,0);O['KapiSol'].rotation_euler=(0,0,np.radians(-115))
cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);sc.collection.objects.link(cm);sc.camera=cm;cd.clip_end=5000;cd.lens=58
for loc,e in(((-300,150,300),1.3e6),((-260,-200,160),6e5)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=120;x=bpy.data.objects.new('l',l);x.location=loc;sc.collection.objects.link(x);from mathutils import Vector;x.rotation_euler=(Vector((20,0,100))-x.location).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.38,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.8
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=520,640;sc.view_settings.view_transform='Standard'
I=[]
for i,(loc,gz) in enumerate((((-430,60,120),1),((-330,-230,170),1),((-330,240,150),0))):
    O['Giysi'].hide_render=O['Kask'].hide_render=not gz;cm.location=loc;cm.rotation_euler=(Vector((20,0,108))-cm.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/dolap/r%d.png'%i;bpy.ops.render.render(write_still=True);I.append(cv2.imread('/tmp/dolap/r%d.png'%i))
cv2.imwrite('/tmp/w.jpg',cv2.hconcat(I))
