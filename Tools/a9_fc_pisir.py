# FUTURE CITY pişirme: ışığın tamamı (güneş + gök + çimden ve komşu yüzeyden seken) ile eskitme, ikinci UV'ye. Girdi SM_FC_{Ev,Yol}.fbx (a9_fc_ev.py), çıktı aynı fbx + T_FC_{Ev,Yol}_Isik.png (karekök, 1/6) ve _Kir.png (R kir/yosun, G kenar aşınması, B su izi, A sıçrama)
#   python3 Tools/a9_fc_pisir.py [N] [örnek]
import bpy,sys,math,time,numpy as np,cv2
from mathutils import Vector
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Gelecek/';N=int(sys.argv[1]) if len(sys.argv)>1 else 2048;SP=int(sys.argv[2]) if len(sys.argv)>2 else 96;t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.bake.margin=8
O={}
for f in('Ev','Yol'):
    s=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+'SM_FC_%s.fbx'%f);o=[o for o in bpy.data.objects if o not in s][0];O[f]=o;me=o.data
    while len(me.uv_layers)>1: me.uv_layers.remove(me.uv_layers[-1])
    me.uv_layers[0].name='UV0';u=me.uv_layers.new(name='UV1');me.uv_layers.active=u;[x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0011,area_weight=0.,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
at=bpy.data.images.load(K+'T_FC_Ev.png');at.alpha_mode='CHANNEL_PACKED'
def mal(ad): m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;t.nodes.clear();return m,t,t.nodes.new('ShaderNodeOutputMaterial')
def renkli(ad,im):                                                                  # gerçek renk: seken ışık renkli olur
    m,t,c=mal(ad);d=t.nodes.new('ShaderNodeBsdfDiffuse');i=t.nodes.new('ShaderNodeTexImage');i.image=at;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';t.links.new(u.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],d.inputs[0]);t.links.new(d.outputs[0],c.inputs[0]);h=t.nodes.new('ShaderNodeTexImage');h.image=im;t.nodes.active=h;return m
def duz(ad,k): m,t,c=mal(ad);d=t.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*k,1);t.links.new(d.outputs[0],c.inputs[0]);return m
IM={f:bpy.data.images.new('I'+f,N,N,float_buffer=True) for f in O}
for f,o in O.items():
    m=renkli('r'+f,IM[f])
    for s in o.material_slots: s.material=m
cim=duz('cim',(.085,.14,.035));bpy.ops.mesh.primitive_plane_add(size=160,location=(0,0,-.155));z=bpy.context.object;z.data.materials.append(cim)
# çim, kaldırım ve yolun üstünü örtmesin: yer düzlemi sokağın altına iner
z.location=(0,73.4,-.155);bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-8.,-.36));y2=bpy.context.object;y2.scale=(160,18,1);y2.data.materials.append(cim)
for x0,x1,a,b in((-12,-2.36,-6.6,-1.),(-1.04,3.3,-6.6,-.8),(3.3,4.16,-6.6,-1.2),(4.94,5.96,-6.6,-1.2),(6.74,12,-6.6,-1.2),(-12,3.8,-9.38,-8.1),(7.1,12,-9.38,-8.1)): bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,(a+b)/2,-.15));p=bpy.context.object;p.scale=(x1-x0,b-a,1);p.data.materials.append(cim)
# gölge veren dallar: kareye girmez, yalnız benekli gölgesi pişer (meşe, sokağın köşesinde ve kameranın arkasında)
R=np.random.default_rng(7)
def dal(cx,cy,h,r,n,nk):
    V=[];F=[]
    for j in range(nk):
        a=R.uniform(0,6.28);d=r*math.sqrt(R.uniform(.02,1));c=np.array((cx+math.cos(a)*d,cy+math.sin(a)*d,h+R.uniform(-.8,1.4)));s=R.uniform(.5,1.05)
        for _ in range(n): q=c+R.normal(size=3)*np.array((s,s,s*.5))*.62;e=R.normal(size=3);e/=np.linalg.norm(e);k=np.cross(e,R.normal(size=3));k/=np.linalg.norm(k);l=R.uniform(.045,.09);b=len(V);V+= [tuple(q-e*l),tuple(q-k*l*.55),tuple(q+e*l),tuple(q+k*l*.55)];F.append((b,b+1,b+2,b+3))
    me=bpy.data.meshes.new('d');me.from_pydata(V,[],F);o=bpy.data.objects.new('d',me);sc.collection.objects.link(o);me.materials.append(duz('yap',(.06,.11,.03)));bpy.ops.mesh.primitive_cylinder_add(radius=.24,depth=h,location=(cx,cy,h/2));bpy.context.object.data.materials.append(duz('gv',(.1,.08,.06)));return o
dal(-9.8,-14.6,6.4,3.4,420,34);dal(8.6,-15.2,6.8,3.0,420,26)
l=bpy.data.lights.new('s','SUN');l.energy=5.2;l.angle=.012;l.color=(1,.90,.74);L=bpy.data.objects.new('s',l);sc.collection.objects.link(L);L.rotation_euler=(math.radians(54),0,math.radians(-34))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.40,.58,.90,1);bg.inputs[1].default_value=.95
pl=bpy.data.lights.new('l','POINT');pl.energy=26;pl.color=(1,.70,.40);pl.shadow_soft_size=.16;po=bpy.data.objects.new('l',pl);po.location=(2.95,3.72,1.5);sc.collection.objects.link(po)
def pis(o,im,tip,ns,**k):
    sc.cycles.samples=ns;[x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type=tip,use_clear=True,**k);a=np.empty(N*N*4,'f');im.pixels.foreach_get(a);return a.reshape(N,N,4)[::-1].copy()
def temiz(a):                                                                       # gürültü süz, gölge kenarı kalsın
    a=np.maximum(a[...,:3],0);l=np.log1p(a*4).astype('f');l=cv2.bilateralFilter(cv2.medianBlur(l,3),9,.16,3.2);return np.expm1(l)/4
for f,o in O.items():
    a=temiz(pis(o,IM[f],'DIFFUSE',SP,pass_filter={'DIRECT','INDIRECT'}));print(f,'isik',a.mean((0,1)),np.percentile(a,99),'%.0f sn'%(time.time()-t0),flush=True);cv2.imwrite(K+'T_FC_%s_Isik.png'%f,(np.clip(a/6,0,1)**.5*255)[:,:,::-1].round().astype('uint8'))
# ---- eskitme: köşede kir, kenarda dökülme, saçak ve denizlik altında su izi, yerden sıçrayan toprak
def kirmal(ad,im,yol):
    m,t,c=mal(ad);A=t.nodes.new;ln=t.links.new;e=A('ShaderNodeEmission');ln(e.outputs[0],c.inputs[0]);h=A('ShaderNodeTexImage');h.image=im
    g=A('ShaderNodeNewGeometry');sx=A('ShaderNodeSeparateXYZ');ln(g.outputs['Position'],sx.inputs[0]);nz=A('ShaderNodeSeparateXYZ');ln(g.outputs['Normal'],nz.inputs[0])
    def mat(op,a,b=None,cl=False):
        n=A('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: ln(v,n.inputs[i])
        return n.outputs[0]
    def gur(sx_,sy_,sz_,det=5.,bas=0.):
        mp=A('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sx_,sy_,sz_);mp.inputs['Location'].default_value=(bas,bas*.7,bas*.3);ln(g.outputs['Position'],mp.inputs[0]);n=A('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.;n.inputs['Detail'].default_value=det;ln(mp.outputs[0],n.inputs['Vector']);return n.outputs[0]
    ara=lambda v,a,b: (lambda n:(setattr(n,'interpolation_type','SMOOTHSTEP'),[n.inputs[i].__setattr__('default_value',x) for i,x in((1,a),(2,b),(3,0.),(4,1.))],ln(v,n.inputs[0]),n.outputs[0])[-1])(A('ShaderNodeMapRange'))
    ao=A('ShaderNodeAmbientOcclusion');ao.samples=16;ao.inputs['Distance'].default_value=.10 if yol else .55;k=mat('SUBTRACT',1.,ao.outputs['AO']);kir=mat('MULTIPLY',ara(mat('ADD',k,mat('MULTIPLY',mat('SUBTRACT',gur(5,5,5),.5),.55)),.16,.62),1.,True)
    bv=A('ShaderNodeBevel');bv.samples=8;bv.inputs['Radius'].default_value=.022;d=A('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';ln(bv.outputs[0],d.inputs[0]);ln(g.outputs['Normal'],d.inputs[1]);ke=mat('SUBTRACT',1.,d.outputs['Value']);ken=ara(mat('MULTIPLY',ke,mat('ADD',.2,mat('MULTIPLY',gur(14,14,14,6.,3.),1.9))),.05,.20)
    dik=mat('SUBTRACT',1.,mat('ABSOLUTE',nz.outputs[2]),True)
    ak=ara(gur(7.,7.,.32,4.,9.),.53,.74);yuk=ara(sx.outputs[2],.3,2.5);su=mat('MULTIPLY',mat('MULTIPLY',ak,dik),mat('ADD',.25,mat('MULTIPLY',yuk,.9)),True)
    si=mat('MULTIPLY',ara(mat('ADD',sx.outputs[2],mat('MULTIPLY',mat('SUBTRACT',gur(3.5,3.5,6.,6.,5.),.5),.75)),.42,-.12),dik,True) if not yol else ara(gur(.55,.55,.55,7.,2.),.52,.72)
    cb=A('ShaderNodeCombineColor');ln(kir,cb.inputs[0]);ln(ken,cb.inputs[1]);ln(su if not yol else ara(gur(2.2,2.2,2.2,8.,6.),.55,.70),cb.inputs[2]);ln(cb.outputs[0],e.inputs[0]);t.nodes.active=h
    m2,t2,c2=mal(ad+'2');return m,(e,si,ln)
for f,o in O.items():
    m,(e,si,ln)=kirmal('k'+f,IM[f],f=='Yol')
    for s in o.material_slots: s.material=m
    a=pis(o,IM[f],'EMIT',24)[...,:3];[e.inputs[0].links and None];[m.node_tree.links.remove(x) for x in list(e.inputs[0].links)];ln(si,e.inputs[0]);b=pis(o,IM[f],'EMIT',12)[...,0]
    a=np.dstack([cv2.medianBlur(a[...,i].astype('f'),3) for i in range(3)]);print(f,'kir',a.mean((0,1)),b.mean(),'%.0f sn'%(time.time()-t0),flush=True);cv2.imwrite(K+'T_FC_%s_Kir.png'%f,(np.dstack([a[...,2],a[...,1],a[...,0],b]).clip(0,1)*255).astype('uint8'))
for f,o in O.items():
    n=bpy.data.materials.new('FC_'+f)
    for s in o.material_slots: s.material=n
    o.data.uv_layers.active=o.data.uv_layers[0];o.data.uv_layers[0].active_render=True;[x.select_set(x is o) for x in bpy.data.objects];bpy.context.view_layer.objects.active=o;o.matrix_world.identity()
    bpy.ops.export_scene.fbx(filepath=K+'SM_FC_%s_P.fbx'%f,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
print('bitti %.0f sn'%(time.time()-t0))
