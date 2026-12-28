# Dış kabuğun beton döşemesi odanın zemininden 3 cm aşağı iner: ikisi aynı yükseklikteyken (z=0) zemin her karede titriyordu (sahip gördü, 28 Aralık 2026 14:56). Işık haritası ve köşe sırası değişmez.
#   python3 Tools/blender/a9_doseme_indir.py SirenOda/SM_FL_SoEv Bakkal/SM_FL_BkEv
import bpy,sys,os
from mathutils import Matrix
K=os.path.dirname(os.path.abspath(__file__))+'/../../Kaynak_Varliklar/Florida/'
for f in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+f+'.fbx');o=[x for x in bpy.data.objects if x.type=='MESH'][0];W=o.matrix_world.copy();n=0;S=set();B0=[tuple(W@v.co) for v in o.data.vertices];uz=100. if max(abs(v[0]) for v in B0)>60 else 1.
    for p in o.data.polygons:
        if (W.to_3x3()@p.normal).normalized().z>.9 and abs((W@p.center).z/uz)<.004: S|=set(p.vertices)
    yer={tuple(round(c,4) for c in B0[i]) for i in S};Ws=W.inverted()
    for v in o.data.vertices:
        g=W@v.co
        if tuple(round(c,4) for c in g) in yer: g.z-=.03*uz;v.co=Ws@g;n+=1
    print(f,'uv',[u.name for u in o.data.uv_layers],'mal',[m.name for m in o.data.materials],'inen köşe',n,'ölçek',W.to_scale()[:],'birim',uz)
    for q in bpy.context.selected_objects: q.select_set(False)
    o.data.transform(W);o.matrix_world=Matrix.Identity(4)
    if uz==1.: o.data.transform(Matrix.Scale(100,4))
    o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+f+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+f+'.fbx');o=[x for x in bpy.data.objects if x.type=='MESH'][0];B1=[tuple(o.matrix_world@v.co) for v in o.data.vertices];m=lambda B:[(round(min(v[i] for v in B),3),round(max(v[i] for v in B),3)) for i in range(3)];print('önce',m(B0),len(B0),'sonra',m(B1),len(B1))
