# SILO-4'ün ışığını önceden hesaplar (Cycles, sekmeli): kabuk ve tünel ışık dokusuna, demirler köşe rengine. Karekök, aralık 4.  python3 Tools/a9_sl_pisir.py kabuk|tunel|demir [örnek]
# Kabuk ve demirde ikinci geçiş: tepe kapağı açıkken gün (güneş 38 derece, üsteki yönünde; gök). Kabukta T_SL_Kabuk_Gun.png, demirde UV2 (u güneş payı, v gök payı; karekök, aralık 16 / 4).
import bpy,math,sys,time,os,numpy as np,cv2
from mathutils import Vector
R='/home/claude/aether9/Kaynak_Varliklar/';K=R+'Paket/Silo/';NE=sys.argv[1];OR=int(sys.argv[2]) if len(sys.argv)>2 else 64
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def al(f,kaydir=(0,0,0)):
    a=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=f);n=[o for o in bpy.data.objects if o not in a];bpy.context.view_layer.update()
    for o in n: o.data.transform(o.matrix_world);o.parent=None;o.matrix_world.identity();o.location=kaydir
    return n
XB=24.67;ob={}
if NE in('kabuk','demir'): ob['kabuk']=al(K+'SM_SL_Kabuk.fbx')[0];ob['demir']=al(K+'SM_SL_Demir.fbx')[0]
TN=[al(K+'SM_SL_Tunel.fbx',(XB+14*i,0,0))[0] for i in(range(-1,2) if NE in('tunel','son') else range(3))];ob['tunel']=TN[1]
if NE=='son': ob['son']=al(K+'SM_SL_Son.fbx',(XB+28,0,0))[0]
if NE in('kabuk','demir'):
    B=R+'Blender/Aether9_Dis/UE_M2/SM_A9_LM_'
    def yer(fs,x,y,a):
        L=[o for f in fs for o in al(f)];z=min(v.co.z for o in L for v in o.data.vertices);a=math.radians(a)
        for o in L: o.rotation_mode='XYZ';o.rotation_euler=(0,0,a);o.location=(x,y,1.15-z)
    yer([B+p+'.fbx' for p in('Govde','Bacak_On','Bacak_Arka','Bacak_Sol','Bacak_Sag')],-1.8,4.0,200);yer([R+'EarthReturn/Modeller/SM_ER_Kapsul.fbx'],-1.8,-5.2,0)
RN=dict(MLI_Altin_Kapton=(.50,.27,.07),CM_Exterior=(.5,.5,.5),Havacilik_Aluminyumu_Mat=(.45,.45,.45),MLI_Gumus_Folyo=(.5,.5,.5))
for m in list(bpy.data.materials):
    n=m.name.split('.')[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');t.links.new(b.outputs[0],o.inputs[0]);b.inputs[0].default_value=(*RN.get(n,(.12,.12,.12)),1)
    if n[:3]=='SL_': x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_%s.png'%n,check_existing=True);x.image.alpha_mode='CHANNEL_PACKED';u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV0';t.links.new(u.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],b.inputs[0])
LMB=[]
def isik(loc,g,s,c,tip='POINT',aci=160):
    l=bpy.data.lights.new('l',tip);l.energy=g;l.color=c;l.shadow_soft_size=s
    if tip=='SPOT': l.spot_size=math.radians(aci);l.spot_blend=.6
    o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc;LMB.append(o);return o
AK=(1,.74,.46);FL=(.93,1,.86)
if NE in('kabuk','demir'):
    for x,y,z in((-6.5,7.2,11.2),(-6.5,-7.2,11.2),(5.4,5.6,12.0),(5.4,-5.6,12.0),(-14.5,0,12.4)): isik((x,y,z-.02),3300,.32,AK,'SPOT')
    for f,z in((150,11.6),(-150,11.6),(118,3.62),(-118,3.62),(88,11.6),(-88,11.6)):
        f=math.radians(f)
        for d in(-.45,0,.45): isik((21.68*math.cos(f)-d*math.sin(f),21.68*math.sin(f)+d*math.cos(f),z-.12),170,.10,FL)
    for f in(118,-118): f=math.radians(f);isik((24.6*math.cos(f),24.6*math.sin(f),2.7),260,.2,FL)
    isik((0,0,20.6),500,1.4,(.78,.88,1))
a0,a1=(XB-14,XB+28) if NE in('tunel','son') else (XB,XB+42)
for i in range(int((a1-a0)/7)+1): isik((a0+7*i+.02,(2.78 if i%2==0 else -2.78),3.55),170,.06,AK)
if NE=='son': isik((XB+27.72,0,4.35),170,.06,AK)
sc.render.engine='CYCLES';sc.cycles.samples=OR;sc.cycles.max_bounces=8;sc.cycles.diffuse_bounces=6;sc.cycles.use_denoising=False;sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
o=ob[NE];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;sc.render.bake.use_pass_color=False
def gun(ne):      # 0 lambalar, 1 güneş, 2 gök
    for q_ in LMB: q_.hide_render=ne!=0
    SU.hide_render=ne!=1;b_=sc.world.node_tree.nodes['Background'];b_.inputs[0].default_value=(.42,.62,1,1);b_.inputs[1].default_value=1. if ne==2 else 0.
SU=bpy.data.objects.new('su',bpy.data.lights.new('su','SUN'));SU.data.energy=math.pi*4;SU.data.color=(1,.90,.74);SU.data.angle=.0095;c3=math.cos(math.radians(38));SU.rotation_euler=Vector((c3*.70711,c3*.70711,-math.sin(math.radians(38)))).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(SU);gun(0)
exec(open('/home/claude/aether9/Tools/a9_oidn.py').read().split('if __name__')[0]);t0=time.time()
if NE in('demir','son'):
    # köşeler çoğu kez başka parçanın içindedir ve kararır: ölçü, her yüzün ortasına doğru %30 içeride alınır, sonra asıl köşeye yazılır
    me=o.data;W=[];FY=[];UV=[];u0=me.uv_layers['UV0'].data
    for p in me.polygons:
        P=[me.vertices[i].co.copy() for i in p.vertices];m_=sum(P,Vector())/len(P);n0=len(W);W+=[q+(m_-q)*.30+p.normal*.004 for q in P];FY.append(tuple(range(n0,n0+len(P))));UV+=[tuple(u0[k].uv) for k in p.loop_indices]
    g=bpy.data.meshes.new('g');g.from_pydata([tuple(w) for w in W],[],FY);[g.materials.append(m) for m in me.materials];g.polygons.foreach_set('material_index',[p.material_index for p in me.polygons]);g.uv_layers.new(name='UV0').data.foreach_set('uv',[c for u in UV for c in u]);G_=bpy.data.objects.new('g',g);sc.collection.objects.link(G_);G_.location=o.location;G_.visible_diffuse=False;G_.visible_shadow=False
    bpy.ops.object.select_all(action='DESELECT');G_.select_set(True);bpy.context.view_layer.objects.active=G_;c=g.color_attributes.new('Col','FLOAT_COLOR','CORNER');g.color_attributes.active_color=c;sc.render.bake.target='VERTEX_COLORS';GK=[]
    for ne in((1,2,0) if NE=='demir' else (0,)): gun(ne);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});a=np.empty(len(c.data)*4,'f');c.data.foreach_get('color',a);a=a.reshape(-1,4).copy();GK.append(a[:,:3].mean(1));print('geçiş',ne,np.percentile(GK[-1],[20,50,80,98]),'%.0f sn'%(time.time()-t0),flush=True)
    for f in FY: k=list(f);x=a[k,:3];a[k,:3]=x*.75+x.mean(0)*.25                    # gürültü yüz içinde yatışır
    # bez ve boru: komşu yüzler aynı köşede ortalanır (yüz yüz kesilmesin); içeride kalmış kara köşe komşusunun ışığını alır
    LP=np.array([me.vertices[l.vertex_index].co for l in me.loops]);LN=np.repeat(np.array([p.normal[:] for p in me.polygons]),[len(p.vertices) for p in me.polygons],0);_,ky=np.unique(np.round(LP/.004).astype(np.int64),axis=0,return_inverse=True);ky=ky.ravel();sr=np.argsort(ky);sn=np.flatnonzero(np.diff(ky[sr]))+1;c0=a[:,:3].copy()
    for q_ in np.split(sr,sn):
        if len(q_)<2: continue
        w=(LN[q_]@LN[q_].T>.62).astype('f');a[q_,:3]=w@c0[q_]/w.sum(1)[:,None]
    ya=np.array([(1318/2048<u<1722/2048) and (302/2048<1-v<606/2048) for u,v in UV]) if NE=='demir' else np.zeros(len(a),bool);print('branda köşesi',ya.sum())
    if ya.any():
        kv=ky.copy();n=kv.max()+1
        for _ in range(5):                                                 # brandanın üstünde ışık yumuşar
            t=np.zeros((n,3));k=np.zeros(n);yb=np.flatnonzero(ya);np.add.at(t,kv[yb],a[yb,:3]);np.add.at(k,kv[yb],1);v_=t/np.maximum(k,1)[:,None];a[yb,:3]=v_[kv[yb]]
            for f in FY:
                if ya[f[0]]: g_=list(f);x=a[g_,:3];o_=x.mean(0);a[g_,:3]=np.maximum(x*.45+o_*.55,o_*.6)
    print('yüzdelik',np.percentile(a[:,:3].mean(1),[2,20,50,80,98]));a[:,:3]=np.sqrt(np.clip(a[:,:3]/4,0,1));a[:,3]=1
    if NE=='demir':
        for f in FY:
            k=list(f)
            for g_ in GK[:2]: g_[k]=g_[k]*.7+g_[k].mean()*.3
        l2=me.uv_layers.new(name='UV1');l2.data.foreach_set('uv',np.stack([np.sqrt(np.clip(GK[0]/16,0,1)),np.sqrt(np.clip(GK[1]/4,0,1))],1).astype('f').ravel())
    d=me.color_attributes.new('Isik','BYTE_COLOR','CORNER');d.data.foreach_set('color_srgb',a.ravel());bpy.data.objects.remove(G_)
else:
    B_=2048 if NE=='kabuk' else 1024;l=o.data.uv_layers.new(name='UV1');o.data.uv_layers.active=l;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(40),island_margin=.0018,area_weight=.2,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    li=bpy.data.images.new('LM',B_,B_,float_buffer=True);li.colorspace_settings.name='Non-Color'
    for m in o.data.materials: t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=li;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UV1';t.links.new(u.outputs[0],i.inputs[0]);t.nodes.active=i
    
    def pis(ne): gun(ne);bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,margin_type='EXTEND');a=np.empty(B_*B_*4,np.float32);li.pixels.foreach_get(a);print('geçiş',ne,'%.0f sn'%(time.time()-t0),flush=True);return a.reshape(B_,B_,4)[::-1,:,:3].copy()
    if NE=='kabuk': gs,gg=[oidn(np.minimum(pis(k),30.)) for k in(1,2)];print('gün',np.percentile(gs[gs.sum(2)>1e-6].mean(1),[20,50,80,98]),np.percentile(gg[gg.sum(2)>1e-6].mean(1),[20,50,80,98]));cv2.imwrite(K+'T_SL_Kabuk_Gun.png',(np.dstack([np.zeros((B_,B_)),np.sqrt(np.clip(gg.mean(2)/4,0,1)),np.sqrt(np.clip(gs.mean(2)/16,0,1))])*255+.5).astype('uint8'))      # R güneş, G gök
    a=pis(0);d=a.sum(2)>1e-6;print('yüzdelik',np.percentile(a[d].mean(1),[2,20,50,80,98]),'dolu',d.mean());a=oidn(a);cv2.imwrite(K+'T_SL_%s_Isik.png'%NE.capitalize(),(np.sqrt(np.clip(a/4,0,1))[:,:,::-1]*255+.5).astype('uint8'))
print('pişti %.0f sn'%(time.time()-t0))
o.location=(0,0,0);o.data.transform(__import__('mathutils').Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
bpy.ops.export_scene.fbx(filepath=K+'isikli/SM_SL_%s.fbx'%NE.capitalize(),use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='SRGB')
