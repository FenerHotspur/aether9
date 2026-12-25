# Bakım hangarının ışığı (Cycles, sekmeli). gün: kapıdan güneş ve gök, pencereler; gece: asılı lambalar. Gün rgb'ye, lamba alfaya yazılır (karekök, aralık 4).
# python3 Tools/a9_bh_pisir.py bak cikti.png gun|lamba x y z yaw egim | kabuk [örnek] | demir [örnek]
import bpy,math,sys,time,os,numpy as np,cv2
from mathutils import Vector
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Hangar/';SK='/home/claude/aether9/Kaynak_Varliklar/Paket/Silo/';NE=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def al(ad):
    a=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+ad+'.fbx');o=[o for o in bpy.data.objects if o not in a][0];bpy.context.view_layer.update();o.data.transform(o.matrix_world);o.parent=None;o.matrix_world.identity();return o
ob=dict(kabuk=al('SM_BH_Kabuk'),demir=al('SM_BH_Demir'))
if NE=='bak': ob['huzme']=al('SM_BH_Huzme') if len(sys.argv)>9 else None
RS=dict(BH_Zemin=SK+'T_SL_Zemin.png',BH_Blok=SK+'T_SL_Beton.png',BH_Sac=K+'T_BH_Sac.png',BH_Esya=K+'T_BH_Esya.png');GOK=[]
for m in list(bpy.data.materials):
    n=m.name.split('.')[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial')
    if n not in RS: b=t.nodes.new('ShaderNodeBsdfTransparent');t.links.new(b.outputs[0],o.inputs[0]);continue
    b=t.nodes.new('ShaderNodeBsdfDiffuse') if NE!='bak' else t.nodes.new('ShaderNodeBsdfPrincipled');x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(RS[n]);x.image.alpha_mode='CHANNEL_PACKED';u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';t.links.new(u.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],b.inputs[0]);s=b.outputs[0]
    if NE=='bak': t.links.new(x.outputs[1],b.inputs['Roughness'])
    if n=='BH_Esya':                                                       # cam bölgesi gök gibi parlar
        sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(u.outputs[0],sp.inputs[0]);k=[]
        for c_,op,v in((0,'GREATER_THAN',1836/2048),(0,'LESS_THAN',1900/2048),(1,'LESS_THAN',1-252/2048),(1,'GREATER_THAN',1-316/2048)): q=t.nodes.new('ShaderNodeMath');q.operation=op;t.links.new(sp.outputs[c_],q.inputs[0]);q.inputs[1].default_value=v;k.append(q)
        a=k[0]
        for q in k[1:]: z=t.nodes.new('ShaderNodeMath');z.operation='MULTIPLY';t.links.new(a.outputs[0],z.inputs[0]);t.links.new(q.outputs[0],z.inputs[1]);a=z
        e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(.80,.90,1,1);GOK.append(e);mx=t.nodes.new('ShaderNodeMixShader');t.links.new(a.outputs[0],mx.inputs[0]);t.links.new(s,mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);s=mx.outputs[0]
    t.links.new(s,o.inputs[0])
sun=bpy.data.lights.new('s','SUN');sun.angle=.02;sun.color=(1,.86,.66);so=bpy.data.objects.new('s',sun);sc.collection.objects.link(so);so.rotation_euler=Vector((-.69,.69,-.21)).to_track_quat('-Z','Y').to_euler()
LB=[(x,y,8.35) for x in(-15.,-5.,5.,15.) for y in(-8.2,0.,8.2)];LO=[]
for p in LB:
    l=bpy.data.lights.new('l','SPOT');l.shadow_soft_size=.14;l.color=(1,.80,.54);l.spot_size=math.radians(150);l.spot_blend=.7;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=(p[0],p[1],p[2]-.12);LO.append(l)
l=bpy.data.lights.new('a','POINT');l.color=(1,.86,.62);l.shadow_soft_size=.1;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=(-21.5,8.4,3.3);LO.append(l)
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;W=sc.world.node_tree.nodes['Background'];W.inputs[0].default_value=(.62,.78,1,1)
def kur(gun,lam): sun.energy=9.*gun;W.inputs[1].default_value=1.5*gun;[setattr(e.inputs[1],'default_value',2.4*gun) for e in GOK];[setattr(l,'energy',(620 if l.type=='SPOT' else 60)*lam) for l in LO]
sc.render.engine='CYCLES';sc.cycles.max_bounces=8;sc.cycles.diffuse_bounces=6;sc.cycles.use_denoising=False
if NE=='bak':
    cik,mod,x,y,z,yaw,eg=sys.argv[2],sys.argv[3],*map(float,sys.argv[4:9]);kur(1. if mod!='lamba' else .0,1. if mod!='gun' else 0.)
    c=bpy.data.cameras.new('c');c.lens=20;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);sc.camera=o;o.location=(x,y,z);o.rotation_euler=(math.radians(90+eg),0,math.radians(yaw-90));sc.cycles.samples=int(os.environ.get('OR','40'));sc.render.resolution_x=1100;sc.render.resolution_y=620;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.2;sc.render.filepath=cik;sc.render.image_settings.file_format='PNG'
    exec(open('/home/claude/aether9/Tools/a9_oidn.py').read().split('if __name__')[0]);bpy.ops.render.render(write_still=True);sys.exit()
OR=int(sys.argv[2]) if len(sys.argv)>2 else 64;sc.cycles.samples=OR;sc.render.bake.use_pass_color=False;exec(open('/home/claude/aether9/Tools/a9_oidn.py').read().split('if __name__')[0]);o=ob[NE];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;t0=time.time();kk=lambda a:np.sqrt(np.clip(a/4,0,1))
if NE=='kabuk':
    B_=2048;l=o.data.uv_layers.new(name='UV1');o.data.uv_layers.active=l;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(40),island_margin=.0018,area_weight=.2,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');S=[]
    li=bpy.data.images.new('LM',B_,B_,float_buffer=True);li.colorspace_settings.name='Non-Color'
    for m in o.data.materials: t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';t.links.new(u.outputs[0],i.inputs[0]);t.nodes.active=i
    for g,la in((1,0),(0,1)):
        kur(g,la);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,margin_type='EXTEND');a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);a=a.reshape(B_,B_,4)[::-1,:,:3].copy();d=a.sum(2)>1e-6;print('yüzdelik',np.percentile(a[d].mean(1),[2,20,50,80,98]),'dolu',d.mean(),'%.0f sn'%(time.time()-t0),flush=True);S.append(oidn(a))
    cv2.imwrite(K+'T_BH_Isik.png',(np.dstack([kk(S[0])[:,:,::-1],kk(S[1].dot([.45,.45,.10]))])*255+.5).astype('uint8'))
else:
    me=o.data;W_=[];FY=[];UV=[];u0=me.uv_layers['UV0'].data
    for p in me.polygons:
        P=[me.vertices[i].co.copy() for i in p.vertices];m_=sum(P,Vector())/len(P);n0=len(W_);W_+=[q+(m_-q)*.30+p.normal*.004 for q in P];FY.append(tuple(range(n0,n0+len(P))));UV+=[tuple(u0[k].uv) for k in p.loop_indices]
    g=bpy.data.meshes.new('g');g.from_pydata([tuple(w) for w in W_],[],FY);[g.materials.append(m) for m in me.materials];g.polygons.foreach_set('material_index',[p.material_index for p in me.polygons]);g.uv_layers.new(name='UV0').data.foreach_set('uv',[c for u in UV for c in u]);G_=bpy.data.objects.new('g',g);sc.collection.objects.link(G_)
    bpy.ops.object.select_all(action='DESELECT');G_.select_set(True);bpy.context.view_layer.objects.active=G_;c=g.color_attributes.new('Col','FLOAT_COLOR','CORNER');g.color_attributes.active_color=c;sc.render.bake.target='VERTEX_COLORS';S=[]
    LP=np.array([me.vertices[l.vertex_index].co for l in me.loops]);LN=np.repeat(np.array([p.normal[:] for p in me.polygons]),[len(p.vertices) for p in me.polygons],0);_,ky=np.unique(np.round(LP/.004).astype(np.int64),axis=0,return_inverse=True);ky=ky.ravel();sr=np.argsort(ky,kind='stable');sn=np.flatnonzero(np.diff(ky[sr]))+1
    for gu,la in((1,0),(0,1)):
        kur(gu,la);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});a=np.empty(len(W_)*4,np.float32);c.data.foreach_get('color',a);a=a.reshape(-1,4)[:,:3].copy()
        for f in FY: k=list(f);x=a[k];a[k]=x*.75+x.mean(0)*.25
        c0=a.copy()
        for q_ in np.split(sr,sn):
            if len(q_)>1: w=(LN[q_]@LN[q_].T>.62).astype('f');a[q_]=w@c0[q_]/w.sum(1)[:,None]
        print('yüzdelik',np.percentile(a.mean(1),[2,20,50,80,98]),'%.0f sn'%(time.time()-t0),flush=True);S.append(a)
    r=np.concatenate([kk(S[0]),kk(S[1].mean(1))[:,None]],1);d=me.color_attributes.new('Isik','BYTE_COLOR','CORNER');d.data.foreach_set('color_srgb',np.float32(r).ravel());bpy.data.objects.remove(G_)
o.data.transform(__import__('mathutils').Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);os.makedirs(K+'isikli',exist_ok=True)
bpy.ops.export_scene.fbx(filepath=K+'isikli/SM_BH_%s.fbx'%NE.capitalize(),use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='SRGB');print('bitti %.0f sn'%(time.time()-t0))
