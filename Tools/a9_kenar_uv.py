# Kenar bilgisi: düz çelik yüzlerin her birine UV2 = yüzdeki yer (cm), UV3 = yüzün boyu (cm) yazılır. Malzeme bununla kenara uzaklığı kesin bilir:
# yuvarlatılmış kenar, kenardan soyulan boya, altından çıkan astar ve pas (a9_yz_kur.py, KENAR). Boru ve eğri yüzlerde 0'dır (kenar yok).
#   python3 Tools/a9_kenar_uv.py         Yuruyus/SM_KS_{Kule,KolDis,Kol,Rampa}.fbx yerinde; a9_kule_kapi.py'den sonra
import bpy,bmesh,math,os,sys
from mathutils import Vector
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Kaynak_Varliklar','EarthSide','Yuruyus','');MZ={'ED_Kule','ED_Beyaz','ED_Gri','ED_Koyu','ED_Turuncu','ED_Krem','ED_Kirmizi','ED_Aluminyum'}
for ad in sys.argv[1:] or('SM_KS_Kule','SM_KS_KolDis','SM_KS_Kol','SM_KS_Rampa'):
    if not os.path.exists(K+ad+'.fbx'): print('yok',ad);continue
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+ad+'.fbx');o=[q for q in bpy.context.selected_objects if q.type=='MESH'][0]
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);n0=len(bm.faces);kl=[bm.loops.layers.uv[i] for i in range(len(bm.loops.layers.uv))];print(ad,'uv',[k.name for k in kl])
    ix={i for i,m in enumerate(o.data.materials) if m.name.split('.')[0] in MZ}
    duz=[f for f in bm.faces if f.material_index in ix and len(f.verts)==3]
    if duz and len(kl)<2:                                                                     # NASA modeli üçgenlidir: aynı düzlemdeki çiftler birleşir (ışık haritalı ağlara dokunulmaz)
        bmesh.ops.remove_doubles(bm,verts=list({v for f in duz for v in f.verts}),dist=.0005);duz=[f for f in bm.faces if f.material_index in ix and len(f.verts)==3]
        bmesh.ops.join_triangles(bm,faces=duz,angle_face_threshold=math.radians(.6),angle_shape_threshold=math.radians(25))
    while len(bm.loops.layers.uv)<2: bm.loops.layers.uv.new('UV%d'%len(bm.loops.layers.uv))
    u2=bm.loops.layers.uv.new('KenarYer');u3=bm.loops.layers.uv.new('KenarBoy');s=0;al=0
    for f in bm.faces:
        if f.material_index not in ix or len(f.verts)!=4: continue
        # komşu yüzle açı küçükse (boru dilimi) kenar değildir
        yum=0
        for e in f.edges:
            for g in e.link_faces:
                if g is not f and 2<math.degrees(f.normal.angle(g.normal,0))<50: yum+=1
        if yum>=2: continue
        P=[v.co for v in f.verts];E=[P[(i+1)%4]-P[i] for i in range(4)];i=max(range(4),key=lambda k:E[k].length);x=E[i].normalized();y=f.normal.cross(x).normalized();a=[p.dot(x) for p in P];b=[p.dot(y) for p in P];W,H=max(a)-min(a),max(b)-min(b)
        if W<.004 or H<.004: continue
        for l in f.loops: p=l.vert.co;l[u2].uv=((p.dot(x)-min(a))*100,(p.dot(y)-min(b))*100);l[u3].uv=(W*100,H*100)
        s+=1;al+=f.calc_area()
    me=bpy.data.meshes.new(ad);[me.materials.append(m) for m in o.data.materials];bm.to_mesh(me);o2=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o2);bpy.data.objects.remove(o);o2.name=ad
    bpy.ops.object.select_all(action='DESELECT');o2.select_set(True);bpy.context.view_layer.objects.active=o2;bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
    print(ad,'yüz',n0,'->',len(me.polygons),'kenarlı',s,'%.0f m2'%al,[u.name for u in me.uv_layers])
