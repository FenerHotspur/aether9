# Gazete dağıtan çocuğun çıplak elleri ve ön kolu (Temmuz sabahı deri eldiven olmaz). MetaHuman'ın eli, eldivenin iskeletine (16 kemik) duruşuyla oturtulur: oyunun parmak hesabı aynen çalışır.
#   python3 Tools/insan/cocuk_el.py   -> Kaynak_Varliklar/Florida/Bisiklet/SK_BK_El_{Sag,Sol}.fbx, SM_BK_OnKol.fbx, SM_BK_UstKol.fbx, T_BK_El_BC.png, T_BK_El_N.png
import bpy,os,json,numpy as np,cv2
from mathutils import Vector
KO='/home/claude/aether9/Kaynak_Varliklar/';C=KO+'Florida/Bisiklet/';os.makedirs(C,exist_ok=True);G='/tmp/disao/A9_64/'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=G+'SKM_A9_64_BodyMesh.fbx')
ar=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ms=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices));m=ms.data;MW=np.array(ms.matrix_world);AW=np.array(ar.matrix_world)
P=np.array([v.co[:] for v in m.vertices])@MW[:3,:3].T+MW[:3,3];J={b.name:np.array((ar.matrix_world@b.head_local)[:])*100 for b in ar.data.bones};P=P*100;gn=[g.name for g in ms.vertex_groups]
print(ms.name,len(P),'malzeme',[x.name for x in m.materials],'uv',[u.name for u in m.uv_layers])
KJ=json.load(open(KO+'Eller/kemikler.json'));AD=[k[0] for k in KJ];BAS=np.array([k[2] for k in KJ],float)*[1,-1,1];UC=np.array([k[3] for k in KJ],float)*[1,-1,1]      # dosya Unreal eksenindedir, burası Blender
MH=['hand']+['%s_%02d'%(f,i) for f in('index','middle','ring','pinky','thumb') for i in(1,2,3)]
nr=lambda v:v/max(np.linalg.norm(v),1e-9)
def cer(x,z): x=nr(x);y=nr(np.cross(z,x));return np.stack([x,y,np.cross(x,y)],1)
W=[]
for v in m.vertices: W.append([(gn[g.group],g.weight) for g in v.groups if g.weight>.001])
def kemik(n,e):      # MetaHuman kemiği -> 16'dan biri; -1 ön kol, None ilgisiz
    if not n.endswith(e): return None
    b=n[:-2]
    for i,(f,k) in enumerate([(f,j) for f in('index','middle','ring','pinky','thumb') for j in(1,2,3)]):
        if b.startswith('%s_%02d'%(f,k)): return i+1
    if b.startswith(('hand','index_meta','middle_meta','ring_meta','pinky_meta','wrist')): return 0
    if b.startswith('lowerarm'): return -1
    return None
me_uv=np.array([d.uv[:] for d in m.uv_layers[0].data]);YU=[(p.vertices[:],p.loop_indices[:]) for p in m.polygons]
def el(e,sol):
    ayna=np.array([1,-1,1.]) if sol else np.ones(3);J_=lambda n:J[n+e];elj=J_('hand');orta=J_('middle_01');parmak=nr(orta-elj);yan=nr(J_('pinky_01')-J_('index_01'));sirt=nr(np.cross(parmak,yan))*(-1 if not sol else 1)
    Jr=BAS*ayna;Ur=UC*ayna;olc=np.linalg.norm(Jr[4]-Jr[0])/np.linalg.norm(orta-elj);T=[]
    for i in range(16):
        n=MH[i];p0=J_(n);son=i>0 and (i-1)%3==2
        if i==0: d0=orta-elj;d1=Jr[4]-Jr[0]
        elif not son: d0=J_(MH[i+1])-p0;d1=Jr[i+1]-Jr[i]
        else: d0=nr(p0-J_(MH[i-1]))*1.;d0=d0*np.linalg.norm(p0-J_(MH[i-1]))*.86;d1=Ur[i]-Jr[i]
        z0=sirt;z1=np.array([0,0,1.])
        if i>=13: z0=nr(np.cross(nr(J_('thumb_02')-J_('thumb_01')),nr(J_('index_01')-J_('thumb_01'))));z1=nr(np.cross(nr(Jr[14]-Jr[13]),nr(Jr[1]-Jr[13])))
        A=cer(d0,z0);B=cer(d1,z1);L=np.linalg.norm(d1)/np.linalg.norm(d0);S=np.diag([L,olc,olc]);T.append((B@S@A.T,p0,Jr[i]))
    Kn=-np.array([1,0,0.]);on=[];yeni=np.zeros_like(P);ag=np.zeros((len(P),16));use=np.zeros(len(P),bool)
    kol0=J_('lowerarm');bil=elj
    for i,w in enumerate(W):
        s=0
        for n,g in w:
            k=kemik(n,e)
            if k is None: continue
            ag[i,max(k,0)]+=g;s+=g
        if s>.55: ag[i]/=ag[i].sum();use[i]=True
    use&=((P-elj)@nr(kol0-elj))<5.2      # bilekten geriye: kesik kenar ön kolun içinde kalır
    for k,(M,a,b) in enumerate(T): yeni+=ag[:,k:k+1]*((P-a)@M.T+b)
    # eldivenin kemikleri büyüktür; el ona oturunca bilek 8 x 7 cm olmuş, ön kolun üstünde kesik eldiven ağzı gibi duruyordu (gz4, 29 Aralık). Bilek insan ölçüsüne iner ve ön kolun içine girer
    X_=[-5.5,-3.,-1.,1.,3.];fy=np.interp(yeni[:,0],X_,[.58,.64,.74,.90,1.]);fz=np.interp(yeni[:,0],X_,[.58,.66,.78,.92,1.]);yeni[:,1]=(yeni[:,1]+.3)*fy-.3;yeni[:,2]*=fz
    F=[f for f in YU if all(use[v] for v in f[0])];ku=sorted({v for f in F for v in f[0]});no={v:i for i,v in enumerate(ku)}
    print(e,'köşe',len(ku),'yüz',len(F),'ölçek %.3f'%olc,'sınır',yeni[ku].min(0).round(1),yeni[ku].max(0).round(1));return yeni[ku],[[no[v] for v in f[0]] for f in F],[[me_uv[l] for l in f[1]] for f in F],ag[ku]
KUTU=None
def uv_kutu(U): a=np.array([q for f in U for q in f]);return a.min(0),a.max(0)
S={e:el(e,e=='_l') for e in('_r','_l')};a,b=uv_kutu(S['_r'][2]+S['_l'][2]);print('uv kutusu',a.round(3),b.round(3))
bc=cv2.imread(G+'T_Body_BC.png');nm=cv2.imread(G+'T_Body_N.png');print('gövde dokusu',bc.shape)
json.dump([a.tolist(),b.tolist()],open('/tmp/cocuk_uv.json','w'))
np.savez('/tmp/cocuk_el.npz',**{'%s%s'%(k,e):np.array(S[e][i],dtype=object) if i in(1,2) else S[e][i] for e in S for i,k in enumerate(('P','F','U','A'))})
# ---- doku: yalnız el ve ön kolun olduğu parça, 1024
H=bc.shape[0];u0,v0=a%1.0001;u1,v1=(a[0]%1.0001)+(b[0]-a[0]),b[1]
def kes(I,ad):
    H=I.shape[0]
    X=np.arange(int(u0*H),int(u1*H))%H;Y=slice(int((1-v1)*H),int((1-v0)*H));t=cv2.resize(I[Y][:,X],(2048,1024),interpolation=cv2.INTER_AREA);t=np.clip(((t/255.)**2.2*np.array((1.74,1.64,1.15)))**(1/2.2)*255,0,255).astype(np.uint8) if ad.endswith('BC.png') else t;cv2.imwrite(C+ad,t)      # ten gün doğumunda turuncuya kaçıyordu: kırmızı/mavi oranı 3,9'dan 2,6'ya
kes(bc,'T_BK_El_BC.png');kes(nm,'T_BK_El_N.png')
for e,yn in(('_r','Sag'),('_l','Sol')):
    Y_,F,U,A=S[e];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=KO+'Eller/SK_HD_Ic_%s.fbx'%yn);ar=bpy.data.objects['Iskelet'];o=[x for x in bpy.data.objects if x.type=='MESH'][0];eski=o.data;yer=np.linalg.inv(np.array(o.matrix_world))
    q=np.c_[Y_*.01,np.ones(len(Y_))]@yer.T;me=bpy.data.meshes.new('El');me.from_pydata(q[:,:3].tolist(),[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([((t[0]-a[0])/(b[0]-a[0]),(t[1]-v0)/(v1-v0)) for f in U for t in f]).ravel());me.materials.append(bpy.data.materials.new('BK_El'));o.vertex_groups.clear();o.data=me
    for i,n in enumerate(AD):
        g=o.vertex_groups.new(name=n)
        for j in np.nonzero(A[:,i]>.004)[0]: g.add([int(j)],float(A[j,i]),'REPLACE')
    for f in me.polygons: f.use_smooth=True
    for x in bpy.data.objects: x.select_set(x in(o,ar))
    bpy.context.view_layer.objects.active=ar;bpy.ops.export_scene.fbx(filepath=C+'SK_BK_El_%s.fbx'%yn,use_selection=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP');print(yn,'yazıldı')
    if e=='_r':
        t=bpy.data.textures.new('t','NONE') if 0 else None;im=bpy.data.images.load(C+'T_BK_El_BC.png');mt=me.materials[0];mt.use_nodes=True;n=mt.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;mt.node_tree.links.new(n.outputs[0],mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.render.resolution_x=900;sc.render.resolution_y=500;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);s_=bpy.data.lights.new('s','SUN');s_.energy=3;so=bpy.data.objects.new('s',s_);sc.collection.objects.link(so);so.rotation_euler=(.6,.4,0);k=bpy.data.cameras.new('k');ko=bpy.data.objects.new('k',k);sc.collection.objects.link(ko);sc.camera=ko;ko.location=(.0,-.32,.42);ko.rotation_euler=(Vector((.06,0,0))-ko.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/cel.png';bpy.ops.render.render(write_still=True)
