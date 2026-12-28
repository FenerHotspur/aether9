# Oyuncunun evinin önündeki sokak parçasından çalışmayan eski posta kutusunu çıkarır (34 yüz); yerine çalışanı gelir (A9Mailbox). Kopyaya yazar, asıl model (eski şehir onu kullanır) değişmez. -> Florida/Posta/SM_KB_FcYol.fbx   python3 Tools/a9_pk_sokak.py
import bpy,bmesh
K='/home/claude/aether9/Kaynak_Varliklar/';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+'Paket/Kasaba/SM_KB_FcYol.fbx');o=[o for o in bpy.data.objects if o.type=='MESH'][0]
b=bmesh.new();b.from_mesh(o.data);L=[f for f in b.faces if (lambda c:3.1<c.x<3.6 and -9.2<c.y<-8.4)(o.matrix_world@f.calc_center_median())];assert len(L)==34,len(L);bmesh.ops.delete(b,geom=L,context='FACES');b.to_mesh(o.data);b.free()
o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);o.data.transform(__import__('mathutils').Matrix.Scale(100,4))
bpy.ops.export_scene.fbx(filepath=K+'Florida/Posta/SM_KB_FcYol.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('kalan yuz',len(o.data.polygons))
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in('Paket/Kasaba','Florida/Posta'): bpy.ops.import_scene.fbx(filepath=K+f+'/SM_KB_FcYol.fbx');q=[q for q in bpy.context.selected_objects if q.type=='MESH'][0];print(f,q.dimensions[:],[tuple(round(v,3) for v in (q.matrix_world@q.data.vertices[0].co))])
