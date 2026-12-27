# MAY yol levhasının ters dönmüş yüzünü düzeltir: +x yüzü çevrilir, pişmiş ışığı öteki yüzden alır. a9_my_pisir.py'den sonra bir kez.  python3 Tools/a9_my_levha.py
import bpy,bmesh
from mathutils import Matrix
F='/home/claude/aether9/Kaynak_Varliklar/Paket/MayDepo/SM_MY_Oda.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=F)
o=[o for o in bpy.data.objects if o.type=='MESH'][0];me=o.data;me.transform(o.matrix_world);o.matrix_world=Matrix();B=bmesh.new();B.from_mesh(me);l1=B.loops.layers.uv[1]
q=[f for f in B.faces if abs(f.calc_center_median().z-2.35)<.03 and abs(f.calc_center_median().y+7.7)<.03 and f.calc_area()>1.5 and f.normal.x<-.9]
a=[f for f in q if f.calc_center_median().x>5];b=[f for f in q if f.calc_center_median().x<4.9705 and f.calc_center_median().x>4.96];print(len(a),len(b));assert len(a)==1 and len(b)==1
k={(round(l.vert.co.y,2),round(l.vert.co.z,2)):l[l1].uv.copy() for l in b[0].loops}
for l in a[0].loops: l[l1].uv=k[(round(-15.4-l.vert.co.y,2),round(l.vert.co.z,2))]
a[0].normal_flip();B.to_mesh(me);me.transform(Matrix.Scale(100,4));o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=F,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
