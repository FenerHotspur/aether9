# Koridor ve tünelin ışığını önceden hesaplar (Cycles, sekmeli, gerçek gölge). RGB: lambalar; A: ağızdan giren gök. Karekök, aralık 4.  python3 Tools/a9_tn_pisir.py [koridor|tunel] [örnek]
import bpy,math,os,sys,time,numpy as np,cv2
P='/home/claude/aether9/Kaynak_Varliklar/Paket/';HANGI=sys.argv[1];OR=int(sys.argv[2]);B_=int(sys.argv[3]) if len(sys.argv)>3 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def al(f): 
    a=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f);return [o for o in bpy.data.objects if o not in a][0]
T=al(P+'Tunel/ham/SM_TN_Tunel.fbx');Kd=al(P+'Koridor/ham/SM_KR_Koridor.fbx');Kn=al(P+'Koridor/SM_KR_Kanat.fbx');Br=al(P+'Brifing/ham/SM_BR_Oda.fbx') if HANGI=='brifing' else None
bpy.context.view_layer.update()
for o in filter(None,(T,Kd,Kn,Br)): o.data.transform(o.matrix_world);o.matrix_world.identity()
bb=np.array(Kd.bound_box);print('koridor sınır',bb.min(0),bb.max(0));OL=1.
import bmesh
for o in filter(None,(T,Kd,Br)):
    b_=bmesh.new();b_.from_mesh(o.data);
    # uzun tünel kaburgaların altından üç parçaya bölünür: ışık dokusu sık kalsın
    for x0,x1 in(((-99,-20.42),(-20.42,-6.84),(-6.84,99)) if o is T else ((-99,99),)): bmesh.ops.remove_doubles(b_,verts=list({v for f in b_.faces if x0<=f.calc_center_median().x<x1 for v in f.verts}),dist=.0006)
    b_.to_mesh(o.data);b_.free()
Kn.location=(-34.22*OL,.566*OL,0)
if Br: Kn.location=(-52.1,.566,0);[bpy.data.objects.remove(o) for o in(T,Kd)]      # kapısı kapalı oda: komşular gerekmez
S.render.engine='CYCLES';S.cycles.samples=OR;S.cycles.max_bounces=8;S.cycles.diffuse_bounces=6;S.cycles.use_denoising=False;S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;W=S.world.node_tree.nodes['Background'];W.inputs[0].default_value=(1,1,1,1);W.inputs[1].default_value=0
DK=dict(TN_Sol='Tunel',TN_Sag='Tunel',TN_Yol='Tunel',TN_Tavan='Tunel',TN_Kapi='Tunel',KR_Duvar='Koridor',KR_Yol='Koridor',KR_Kapi='Koridor',KR_Esya='Koridor',KR_Saat='Koridor',TN_Dis='Tunel',TN_YolDis='Tunel',BR_Duvar='Brifing',BR_Ahsap='Brifing',BR_Karo='Brifing',BR_Esya='Brifing');AD=dict(KR_Saat='KR_Esya',TN_Dis='TN_Sag',TN_YolDis='TN_Yol')
RK=dict(KR_Celik=(.24,.25,.26),KR_Koyu=(.045,.047,.052),KR_Kirmizi=(.5,.02,.015),TN_Boya=(.42,.43,.40),TN_Sari=(.5,.33,.035),TN_Koyu=(.035,.035,.032),TN_Tup=(.8,.8,.8),TN_Toprak=(.08,.09,.04))
KZ=dict(TN_Kapi=1.25,KR_Duvar=1.25,KR_Yol=1.25,KR_Kapi=1.3,KR_Esya=1.2,BR_Duvar=1.15,BR_Ahsap=1.2,BR_Karo=1.1,BR_Esya=1.15);HE=[]
for m in list(bpy.data.materials):
    n=m.name.split('.')[0]
    if not m.users: continue
    m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');t.links.new(b.outputs[0],o.inputs[0]);HE.append((m,n,t,o,b))
    if n in DK: x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(P+DK[n]+'/T_%s.png'%AD.get(n,n),check_existing=True);uv=t.nodes.new('ShaderNodeUVMap');uv.uv_map='UV0';t.links.new(uv.outputs[0],x.inputs[0]);g=t.nodes.new('ShaderNodeMix');g.data_type='RGBA';g.blend_type='MULTIPLY';g.inputs[0].default_value=1;kz=KZ.get(n,1.7);g.inputs[7].default_value=(kz,kz,kz,1);t.links.new(x.outputs[0],g.inputs[6]);t.links.new(g.outputs[2],b.inputs[0])
    else: b.inputs[0].default_value=(*RK.get(n,(.3,.3,.3)),1)
    if n=='BR_Ampul': e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1.,.72,.40,1);e.inputs[1].default_value=95;t.links.new(e.outputs[0],o.inputs[0])
    if n=='TN_Tup': e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(.95,1.,.90,1);e.inputs[1].default_value=10;t.links.new(e.outputs[0],o.inputs[0]);m['e']=1
o=Br or (T if HANGI=='tunel' else Kd);ml=[m.name.split('.')[0] for m in o.data.materials];DIS={i for i,n in enumerate(ml) if n in('TN_Dis','TN_YolDis','TN_Toprak')}
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
l=o.data.uv_layers.new(name='UV1');o.data.uv_layers.active=l;[p.__setattr__('select',p.material_index not in DIS) for p in o.data.polygons];bpy.ops.object.mode_set(mode='EDIT');bpy.context.tool_settings.mesh_select_mode=(False,False,True);bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=.0016,area_weight=.2,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
l=o.data.uv_layers['UV1'];pi=np.zeros(len(o.data.loops),int)
for p in o.data.polygons:
    if p.material_index in DIS:
        for k in p.loop_indices: l.data[k].uv=(.0003,.0003)
li=bpy.data.images.new('LM',B_,B_,float_buffer=True);li.colorspace_settings.name='Non-Color'
for m in o.data.materials: t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';t.links.new(u.outputs[0],i.inputs[0]);t.nodes.active=i
exec(open('/home/claude/aether9/Tools/a9_oidn.py').read().split('if __name__')[0])
def pis():
    t0=time.time();bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,margin_type='EXTEND');a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);a=a.reshape(B_,B_,4)[::-1,:,:3].copy();print('pişti %.0f sn'%(time.time()-t0),flush=True);d=a.sum(2)>1e-6;return oidn(a),d
a,d=pis();k=float(os.environ.get('KAT','0')) or 1.;print('lamba yüzdelik',np.percentile(a[d].mean(1),[2,20,50,80,98]))
g=np.zeros((B_,B_),'f')
if HANGI=='tunel':
    for m,n,t,ou,b in HE:
        if n=='TN_Tup': t.links.new(b.outputs[0],ou.inputs[0])
    W.inputs[1].default_value=1.;S.cycles.samples=max(16,OR//2);s_,d2=pis();g=s_.mean(2);print('gök yüzdelik',np.percentile(g[d2],[2,20,50,80,98]))
gn=np.zeros((B_,B_,3),'f')
if HANGI=='tunel':
    # sabah: mavi gök + çimenden seken ışık (doğrudan ve dolaylı), sonra güneşin yalnız sekmesi; doğrudan güneş oyunda formülle çizilir
    W.inputs[0].default_value=(.30,.42,.60,1);W.inputs[1].default_value=1.;bpy.ops.mesh.primitive_plane_add(size=120,location=(62,0,-.06));ci=bpy.context.object;cm_=bpy.data.materials.new('cimen');cm_.use_nodes=True;t=cm_.node_tree;t.nodes.clear();ou=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(.13,.18,.06,1);t.links.new(b.outputs[0],ou.inputs[0]);ci.data.materials.append(cm_)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;gk_,_=pis()
    W.inputs[1].default_value=0.;sl=bpy.data.lights.new('gs','SUN');sl.energy=1.45*math.pi;sl.color=(1.,.84,.62);sl.angle=.009;so_=bpy.data.objects.new('gs',sl);S.collection.objects.link(so_);from mathutils import Vector;so_.rotation_euler=Vector((.6917,.6917,.2079)).to_track_quat('Z','Y').to_euler();S.cycles.samples=OR*2
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'INDIRECT'},margin=6,margin_type='EXTEND');a_=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a_);gs=oidn(a_.reshape(B_,B_,4)[::-1,:,:3].copy());gn=gk_+gs;print('güneş sekmesi',np.percentile(gs[d].mean(1),[20,50,80,98]),'gök',np.percentile(gk_[d].mean(1),[20,50,80,98]))
np.savez_compressed('/tmp/pis_%s.npz'%HANGI,a=a,g=g,d=d,gn=gn)
for m in bpy.data.materials: m.name=m.name.split('.')[0]
o.data.uv_layers.active=o.data.uv_layers['UV0'];o.data.uv_layers['UV0'].active_render=True
o.data.transform(__import__('mathutils').Matrix.Scale(100,4))      # dosya santimetre
bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
nm='SM_BR_Oda' if Br else 'SM_TN_Tunel' if HANGI=='tunel' else 'SM_KR_Koridor';o.name=nm;bpy.ops.export_scene.fbx(filepath=P+('Brifing/' if Br else 'Tunel/' if HANGI=='tunel' else 'Koridor/')+nm+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,path_mode='STRIP');print('BITTI',HANGI,flush=True)
