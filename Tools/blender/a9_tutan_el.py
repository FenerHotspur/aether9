# ELDE TUTULAN DONDURMANIN ELİ (29 Aralık 2026): SK_BK_El_Sag'ın parmakları çubuğa (Ince, yarıçap 1,1 cm) ve külaha (Kalin, 2,6 cm) sarılır, ön kol eklenir -> Florida/Bisiklet/SM_BK_Tut_{Ince,Kalin}.fbx.   python3 Tools/blender/a9_tutan_el.py [bak]
# Eksen: Unreal cm. Sıfır noktası tutulan çubuğun ekseni, Z çubuğun yukarısı (başparmak yanı); +Y ileri (AA9Treat'in ekseni: bakışın ilerisi +Y, sağı -X). Yuva 0 BK_El, 1 Ten
import bpy,sys,math,numpy as np
R='/home/claude/aether9/';sys.path.insert(0,R+'Tools');sys.argv,AV=['x'],sys.argv
import a9_el_tutus as E
def oku(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);o=[x for x in bpy.data.objects if x.type=='MESH'][0];me=o.data;V=np.array([o.matrix_world@v.co for v in me.vertices])*100;gn={g.index:(g.name.replace('Bas','Basparmak') if g.name[:3]=='Bas' and g.name[3:].isdigit() else g.name) for g in o.vertex_groups};W=np.zeros((len(V),16))
    for v in me.vertices:
        for g in v.groups:
            if gn.get(g.group) in E.AD: W[v.index,E.AD.index(gn[g.group])]+=g.weight
    F=[tuple(p.vertices) for p in me.polygons];u=me.uv_layers[0].data;U=[[tuple(u[l].uv) for l in p.loop_indices] for p in me.polygons];return V,W/np.maximum(W.sum(1,keepdims=True),1e-6),F,U
K=R+'Kaynak_Varliklar/Florida/Bisiklet/';V,W,F,U=oku(K+'SK_BK_El_Sag.fbx');J=E.RIG[:,:3]
# içe aktarılan el Blender eksenindedir (Y ters): kemik eklemleriyle hangi işaretin oturduğu ölçülür
def uz(s): P=V*[1,s,1];return sum(np.linalg.norm(P[W[:,i]>.6].mean(0)-(E.RIG[i,:3]+E.RIG[i,3:])/2) for i in range(1,16) if (W[:,i]>.6).any())
s=min((1.,-1.),key=uz);V=V*[1,s,1];print('eksen',s,uz(1.),uz(-1.) if s<0 else '');A,_,AF,AU=oku(K+'SM_BK_OnKol.fbx');A=A*[1,-1,1]
def yap(ad,r,c,bp,op):      # başparmak çözücüden değil, gidondaki tutuştan (kökü kırılıyordu)
    bend,opp,h=E.tut(r,np.array((c[0],0.,c[1])));bend[9:12]=np.minimum(bend[9:12],bend[6:9]+12);bend[12:]=bp;opp=op;O=E.coz(bend,opp,False);print(ad,'hata %.2f'%h,np.round(bend),round(opp))
    P=sum(W[:,i:i+1]*(V@O[i][0].T+O[i][1]) for i in range(16));bil=V[:,0]>-4.6      # bilekten gerisi ön kolun içindedir
    a=math.radians(12);Ry=np.array([[-math.cos(a),0,math.sin(a)],[0,-1,0],[math.sin(a),0,math.cos(a)]])      # ön kol geriye ve biraz aşağı
    B=A@np.diag([1.,1.,1.])@Ry.T+np.array([.6,0.,-.2]);P-=np.array([c[0],0,c[1]]);B-=np.array([c[0],0,c[1]])
    f=math.radians(38);X=np.array([math.sin(f),math.cos(f),0.]);Y=np.array([0,0,-1.]);Z=np.cross(X,Y);M=np.stack([X,Y,Z],1);P=P@M.T;B=B@M.T
    k=[i for i,q in enumerate(F) if any(bil[list(q)])];Vv=np.vstack([P,B]);FF=[F[i] for i in k]+[tuple(q+len(P) for q in p) for p in AF];UU=[U[i] for i in k]+AU;mi=[0]*len(k)+[1]*len(AF);return Vv,FF,UU,mi
def cik(ad,Vv,FF,UU,mi):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([(v[0],-v[1],v[2]) for v in Vv],[],FF)
    for n in('BK_El','Ten'): me.materials.append(bpy.data.materials.new(n))
    me.polygons.foreach_set('material_index',mi);me.uv_layers.new(name='UV0').data.foreach_set('uv',np.float32([c for p in UU for t in p for c in t]));me.polygons.foreach_set('use_smooth',[True]*len(FF));vc=me.color_attributes.new('Col','BYTE_COLOR','CORNER');vc.data.foreach_set('color',np.ones(4*sum(map(len,FF)),np.float32))
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');b.to_mesh(me);o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,path_mode='STRIP')
    if 'bak' in AV:
        from mathutils import Vector
        im=bpy.data.images.load(K+'T_BK_El_BC.png')
        for i,m in enumerate(me.materials):
            m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.355,.141,.095,1);bs.inputs['Roughness'].default_value=.55
            if i==0: t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.links.new(t.outputs[0],bs.inputs[0])
        bpy.ops.import_scene.fbx(filepath=R+'Kaynak_Varliklar/Florida/Ismaend/SM_IS_%s.fbx'%('Cubuk0' if 'Ince' in ad else 'Vanilya0'));q=[x for x in bpy.context.selected_objects if x.type=='MESH'][0];q.scale*=100;q.location=(0,0,-3. if 'Ince' in ad else -6.)
        sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.render.resolution_x=640;sc.render.resolution_y=480;sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.75,1)
        l=bpy.data.lights.new('s','SUN');l.energy=3;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.7,.3,.5);sc.collection.objects.link(lo);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;c.lens=52
        E9=Vector((13.5,40.,21.5));co.location=E9;co.rotation_euler=(Vector((6.,0.,8.))-E9).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/tut/%s.png'%ad;bpy.ops.render.render(write_still=True);E9=Vector((38.,14.,16.));co.location=E9;co.rotation_euler=(Vector((0.,0.,4.))-E9).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/tut/%s_y.png'%ad;bpy.ops.render.render(write_still=True)
for ad,r,c,bp,op in(('SM_BK_Tut_Ince',1.1,(8.6,-2.6),(12,40,34),24),('SM_BK_Tut_Kalin',2.4,(8.8,-3.9),(50,20,0),30)): cik(ad,*yap(ad,r,c,bp,op))
