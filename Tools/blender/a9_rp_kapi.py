# Rampa kapısının yeni haritadaki hâli: anayolu kesen beton engeller kalkar (yalnız ilki kalır), kol yukarı açıktır. Asıl SM_US_Kapi değişmez.   python3 Tools/blender/a9_rp_kapi.py
import bpy,bmesh,os,math,numpy as np
from mathutils import Matrix,Vector
K=os.path.dirname(os.path.abspath(__file__))+'/../../Kaynak_Varliklar/'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+'EarthSide/Halcyon/SM_US_Kapi.fbx');o=[x for x in bpy.data.objects if x.type=='MESH'][0]
o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4);V=[v.co.copy() for v in o.data.vertices];sil=set();kol=set()
for p in o.data.polygons:
    q=[V[i] for i in p.vertices];a=[min(v[k] for v in q) for k in range(3)];b=[max(v[k] for v in q) for k in range(3)]
    if b[0]<-9.45 and a[1]>9. and b[1]<9.8 and b[2]<1.1: sil.add(p.index)
    if a[0]>2.94 and b[0]<3.06 and b[1]<8.71 and a[1]>1.09 and a[2]>.92 and b[2]<1.08: kol|=set(p.vertices)
R=Matrix.Translation(Vector((3.,8.7,1.)))@Matrix.Rotation(math.radians(-82),4,'X')@Matrix.Translation(Vector((-3.,-8.7,-1.)))
for i in kol: o.data.vertices[i].co=R@V[i]
P=np.array([o.data.vertices[i].co for i in kol]);print('kol',len(kol),P.min(0).round(2),P.max(0).round(2),'silinen yuz',len(sil));assert P[:,2].max()>8. and len(sil)>20
b=bmesh.new();b.from_mesh(o.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.faces[i] for i in sil],context='FACES');b.to_mesh(o.data);b.free()
o.name='SM_RP_Kapi';o.data.transform(Matrix.Scale(100,4))
for q in bpy.context.selected_objects: q.select_set(False)
o.select_set(True);bpy.context.view_layer.objects.active=o;C=K+'Florida/Rampa/SM_RP_Kapi.fbx';bpy.ops.export_scene.fbx(filepath=C,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=C);o=[x for x in bpy.data.objects if x.type=='MESH'][0];Q=np.array([o.matrix_world@v.co for v in o.data.vertices]);print(Q.min(0).round(2),Q.max(0).round(2),[m.name for m in o.data.materials],[u.name for u in o.data.uv_layers])
