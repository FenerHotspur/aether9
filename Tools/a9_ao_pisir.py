# Ateşleme odasının ışığı (Cycles, sekmeli): gün = camdan gök ve güneş (rgb), lamba = tavan floresanları (alfa); köşe rengine, karekök, aralık 4.
# python3 Tools/a9_ao_pisir.py bak cikti.jpg gun|lamba|iki "x,y,z,yaw,egim,mm|..."   ya da   python3 Tools/a9_ao_pisir.py pisir [örnek]
import bpy,math,sys,time,os,numpy as np
from mathutils import Vector,Matrix
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Atesleme/';NE=sys.argv[1];t0=time.time()
bpy.ops.wm.open_mainfile(filepath='/tmp/t/ao.blend');sc=bpy.context.scene;ob=bpy.data.objects['SM_AO_Oda'];m=ob.data.materials[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();L=t.links.new
o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_AO_Esya.png');x.image.alpha_mode='CHANNEL_PACKED';u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';L(u.outputs[0],x.inputs[0])
b=t.nodes.new('ShaderNodeBsdfPrincipled' if NE=='bak' else 'ShaderNodeBsdfDiffuse');L(x.outputs[0],b.inputs[0]);e=t.nodes.new('ShaderNodeEmission');L(x.outputs[0],e.inputs[0])
if NE=='bak': L(x.outputs[1],b.inputs['Roughness'])
c=t.nodes.new('ShaderNodeMath');c.operation='LESS_THAN';L(x.outputs[1],c.inputs[0]);c.inputs[1].default_value=45/255;mx=t.nodes.new('ShaderNodeMixShader');L(c.outputs[0],mx.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(e.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0])
sun=bpy.data.lights.new('s','SUN');sun.angle=.02;sun.color=(1,.80,.56);so=bpy.data.objects.new('s',sun);sc.collection.objects.link(so);so.rotation_euler=Vector((-.378,-.90,-.21)).to_track_quat('-Z','Y').to_euler()
LO=[]
for y in np.arange(-11,11.1,2.75):
    for X in(-7.6,-3.0,1.6,6.2): l=bpy.data.lights.new('f','AREA');l.shape='RECTANGLE';l.size=3.2;l.size_y=.26;l.color=(1,.96,.86);q=bpy.data.objects.new('f',l);sc.collection.objects.link(q);q.location=(X,y,5.14);LO.append(l)
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;W=sc.world.node_tree.nodes['Background'];W.inputs[0].default_value=(.60,.76,1,1)
def kur(g,la): sun.energy=6.*g;W.inputs[1].default_value=1.3*g;[setattr(l,'energy',21.*la) for l in LO];e.inputs[1].default_value=(1.6 if NE=='bak' else .5)*max(la,.0)
sc.render.engine='CYCLES';sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=5;sc.cycles.use_denoising=False;exec(open(R+'Tools/a9_oidn.py').read().split('if __name__')[0])
if NE=='bak':
    import cv2;cik,mod,VW=sys.argv[2:5];kur(1. if mod!='lamba' else 0.,1. if mod!='gun' else 0.);c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.cycles.samples=int(os.environ.get('OR','24'));sc.render.resolution_x=900;sc.render.resolution_y=506;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.3;sc.render.image_settings.file_format='PNG';S=[]
    for i,v in enumerate(VW.split('|')): x_,y_,z_,yaw,eg,mm=map(float,v.split(','));c.lens=mm;q.location=(x_,y_,z_);q.rotation_euler=(math.radians(90+eg),0,math.radians(yaw-90));sc.render.filepath='/tmp/t/_a%d.png'%i;bpy.ops.render.render(write_still=True);S.append(cv2.bilateralFilter(cv2.imread(sc.render.filepath),5,18,3))
    if len(S)%2: S.append(S[-1]*0)
    cv2.imwrite(cik,np.vstack([np.hstack(S[i:i+2]) for i in range(0,len(S),2)]));sys.exit()
sc.cycles.samples=int(sys.argv[2]) if len(sys.argv)>2 else 64;sc.render.bake.use_pass_color=False;me=ob.data;W_=[];FY=[];UV=[];u0=me.uv_layers['UV0'].data;kk=lambda a:np.sqrt(np.clip(a/4,0,1))
for p in me.polygons:
    P=[me.vertices[i].co.copy() for i in p.vertices];c_=sum(P,Vector())/len(P);n0=len(W_);W_+=[q+(c_-q)*.30+p.normal*.004 for q in P];FY.append(tuple(range(n0,n0+len(P))));UV+=[tuple(u0[k].uv) for k in p.loop_indices]
g=bpy.data.meshes.new('g');g.from_pydata([tuple(w) for w in W_],[],FY);g.materials.append(m);g.uv_layers.new(name='UV0').data.foreach_set('uv',[c for u in UV for c in u]);G_=bpy.data.objects.new('g',g);sc.collection.objects.link(G_);G_.hide_render=False
bpy.ops.object.select_all(action='DESELECT');G_.select_set(True);bpy.context.view_layer.objects.active=G_;c=g.color_attributes.new('Col','FLOAT_COLOR','CORNER');g.color_attributes.active_color=c;sc.render.bake.target='VERTEX_COLORS';S=[]
LP=np.array([me.vertices[l.vertex_index].co for l in me.loops]);LN=np.repeat(np.array([p.normal[:] for p in me.polygons]),[len(p.vertices) for p in me.polygons],0);_,ky=np.unique(np.round(LP/.004).astype(np.int64),axis=0,return_inverse=True);ky=ky.ravel();sr=np.argsort(ky,kind='stable');sn=np.flatnonzero(np.diff(ky[sr]))+1
for gu,la in((1,0),(0,1)):
    kur(gu,la);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});a=np.empty(len(W_)*4,np.float32);c.data.foreach_get('color',a);a=a.reshape(-1,4)[:,:3].copy()
    for f in FY: k=list(f);x=a[k];a[k]=x*.7+x.mean(0)*.3
    c0=a.copy()
    for q_ in np.split(sr,sn):
        if len(q_)>1: w=(LN[q_]@LN[q_].T>.62).astype('f');a[q_]=w@c0[q_]/w.sum(1)[:,None]
    print('yüzdelik',np.percentile(a.mean(1),[2,20,50,80,98]),'%.0f sn'%(time.time()-t0),flush=True);S.append(a)
r=np.concatenate([kk(S[0]),kk(S[1].mean(1))[:,None]],1);d=me.color_attributes.new('Isik','BYTE_COLOR','CORNER');d.data.foreach_set('color_srgb',np.float32(r).ravel());bpy.data.objects.remove(G_)
me.transform(Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.export_scene.fbx(filepath=K+'SM_AO_Oda.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='SRGB');print('bitti %.0f sn'%(time.time()-t0))
