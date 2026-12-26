# ÜSSÜN DIŞ IŞIĞI: açık havadaki her katı eşyanın göğü ne kadar gördüğü, yerden ne kadar ışık aldığı ve köşe karanlığı önceden hesaplanır (Cycles),
# köşe rengine yazılır (R gök, G yer, B yakın köşe; karekök). Oyunda bedeli yoktur: malzeme yalnız okur (M_DV_*, a9_tn_kur.py 'Isikli').
# Büyük yüzlü yapılar önce bölünür, çevrelerine yumuşak yer gölgesi konur. Asıl modeller değişmez.   Paket/Dis/SM_DV_X.fbx -> Paket/Dis/isikli/SM_DV_X.fbx
#   python3 Tools/a9_dv_isik.py [ad ...]
import bpy,bmesh,sys,os,time,numpy as np
from mathutils import Vector,Matrix
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Kaynak_Varliklar','Paket','Dis')+'/';C=K+'isikli/';os.makedirs(C,exist_ok=True)
YAPI=dict(Kontrol=.9,Postane=.6,Ev=.5,Lojman=.7,Hangar=1.6,EvA=.6,EvB=.6,EvC=.6,EvD=.6,Blok=.8)                      # en uzun kenar, m
AD=list(YAPI)+['Basin','Vagon','Tanker','Romork','VincAlt','VincUst','VincBom','VincKanca','Paletli','OptikTaban','OptikBoyun','OptikBas','Iskele','Hurda','SuKulesi','Trafo','CanakTaban','CanakBoyun','Canak','Pist','Tulum','Bahce','Borular','EvBahceA','EvBahceB','BisikletRaf','Otobus','Durak']
ISIK=('DV_Kontrol','DV_Kasaba','DV_Mahalle','DV_Hangar','DV_Basin','DV_Vagon','DV_Tanker','DV_Romork','DV_Vinc','DV_Agir','DV_Iskele','DV_Hurda','DV_Uzak','DV_Pist','DV_Renk','DV_Otobus')
def dunya(sc,yon):
    w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;t=w.node_tree;b=t.nodes['Background'];x=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');m=t.nodes.new('ShaderNodeMath');m.operation='GREATER_THAN' if yon>0 else 'LESS_THAN';m.inputs[1].default_value=0.;t.links.new(x.outputs['Generated'],s.inputs[0]);t.links.new(s.outputs[2],m.inputs[0]);t.links.new(m.outputs[0],b.inputs[1]);b.inputs[0].default_value=(1,1,1,1)
for ad in(sys.argv[1:] or AD):
    t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;bpy.ops.import_scene.fbx(filepath=K+'SM_DV_%s.fbx'%ad);o=[x for x in bpy.data.objects if x.type=='MESH'][0];bpy.context.view_layer.update();o.data.transform(o.matrix_world);o.parent=None;o.matrix_world.identity();me=o.data
    if ad in YAPI:
        bm=bmesh.new();bm.from_mesh(me)
        for _ in range(9):
            e=[x for x in bm.edges if x.calc_length()>YAPI[ad]]
            if not e: break
            bmesh.ops.subdivide_edges(bm,edges=e,cuts=1,use_grid_fill=True)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free()
    ad_=[m.name.split('.')[0] for m in me.materials];al=np.array([ad_[p.material_index] in ISIK for p in me.polygons])
    W=[];F=[]
    for p in me.polygons:
        P=[me.vertices[i].co.copy() for i in p.vertices];m_=sum(P,Vector())/len(P);n0=len(W);W+=[q+(m_-q)*.22+p.normal*.004 for q in P];F.append(tuple(range(n0,n0+len(P))))
    g=bpy.data.meshes.new('g');g.from_pydata([tuple(w) for w in W],[],F);G=bpy.data.objects.new('g',g);sc.collection.objects.link(G);m=bpy.data.materials.new('b');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.41,.38,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1.;g.materials.append(m)
    # gölge veren gövde: yalnız katı yüzler (yer gölgesi, tel örgü ve cam ışık kesmez)
    s=bpy.data.meshes.new('s');s.from_pydata([v.co[:] for v in me.vertices],[],[tuple(p.vertices) for p,a in zip(me.polygons,al) if a]);s.materials.append(m);S=bpy.data.objects.new('s',s);sc.collection.objects.link(S);[q.objects.unlink(o) for q in list(o.users_collection)]
    # alıcı yüzler birbirini gölgelemesin diye G yalnız ışık alır
    G.visible_diffuse=False;G.visible_shadow=False
    sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.max_bounces=3;sc.render.bake.use_pass_color=False;sc.render.bake.target='VERTEX_COLORS';c=g.color_attributes.new('C','FLOAT_COLOR','CORNER');g.color_attributes.active_color=c;bpy.ops.object.select_all(action='DESELECT');G.select_set(True);bpy.context.view_layer.objects.active=G;R=[]
    for tur in(1,-1,0):
        dunya(sc,tur or 1)
        if tur: bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
        else: sc.world.light_settings.distance=.55;bpy.ops.object.bake(type='AO')
        a=np.empty(len(W)*4,np.float32);c.data.foreach_get('color',a);R.append(a.reshape(-1,4)[:,0].copy())
    R=np.stack(R,1);LP=np.array([me.vertices[l.vertex_index].co for l in me.loops]);LN=np.repeat(np.array([p.normal[:] for p in me.polygons]),[len(p.vertices) for p in me.polygons],0)
    for f in F: k=list(f);R[k]=R[k]*.8+R[k].mean(0)*.2
    _,ky=np.unique(np.round(LP/.004).astype(np.int64),axis=0,return_inverse=True);ky=ky.ravel();sr=np.argsort(ky,kind='stable');sn=np.flatnonzero(np.diff(ky[sr]))+1;R0=R.copy()
    for q in np.split(sr,sn):
        if len(q)>1: w=(LN[q]@LN[q].T>.7).astype('f');R[q]=w@R0[q]/w.sum(1)[:,None]
    R=np.sqrt(np.clip(R,0,1));bpy.data.objects.remove(G);bpy.data.objects.remove(S);sc.collection.objects.link(o)
    if ad in YAPI and ad!='Hangar':      # yapının dibinde göğü kesilen yer: yumuşak gölge, kenarda koyu, 3-4 m'de sıfır
        x0,y0,x1,y1=dict(Ev=(-6,-.4,11.2,8),Blok=(-14.5,-1.5,12.5,10),Kontrol=(-18.7,-12.7,18.7,12.7),Postane=(-9,-1.2,9,13)).get('Ev' if ad[:2]=='Ev' else ad,(LP[:,0].min(),LP[:,1].min(),LP[:,0].max(),LP[:,1].max()));mx,my=(x1-x0)*.10+.9,(y1-y0)*.10+.9;bm=bmesh.new();bm.from_mesh(me);u=bm.loops.layers.uv[0];f=bm.faces.new([bm.verts.new(v) for v in((x0-mx,y0-my,.035),(x1+mx,y0-my,.035),(x1+mx,y1+my,.035),(x0-mx,y1+my,.035))]);f.material_index=len(me.materials)
        for l,t in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[u].uv=t
        bm.to_mesh(me);bm.free();me.materials.append(bpy.data.materials.new('TN_Golge'));R=np.concatenate([R,np.ones((4,3),'f')])
    d=me.color_attributes.new('Isik','BYTE_COLOR','CORNER');me.color_attributes.active_color=d;me.color_attributes.render_color_index=0;d.data.foreach_set('color_srgb',np.float32(np.concatenate([R,np.ones((len(R),1),'f')],1)).ravel())
    me.transform(Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=C+'SM_DV_%s.fbx'%ad,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='SRGB')
    print('ISIK',ad,len(me.polygons),'yüz  gök %.2f yer %.2f köşe %.2f'%tuple((R**2).mean(0)),'%.0f sn'%(time.time()-t0),flush=True)
