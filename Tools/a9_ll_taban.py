# Lokantanın dış kabuğundaki taban levhasının üst yüzü iç zeminle aynı yükseklikteydi (z = 0): iç zeminin ışığı kapkara pişti ve iki yüz oyunda çakıştı (27 Aralık).
# Yalnız o yüzü 3 cm indirir.  a9_fl_lokanta.py / a9_fl_isik.py kabuğu yeniden yaparsa bundan sonra bir kez çalıştır.   python3 Tools/a9_ll_taban.py
import bpy,bmesh
from mathutils import Matrix
F='/home/claude/aether9/Kaynak_Varliklar/Florida/Lokanta/SM_FL_LnEv.fbx'
def oku():
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=F);o=[x for x in bpy.data.objects if x.type=='MESH'][0]
    o.data.transform(Matrix.Scale(100,4)@o.matrix_world);o.matrix_world=Matrix.Identity(4);return o
o=oku();ilk=[round(v,2) for v in o.dimensions];bm=bmesh.new();bm.from_mesh(o.data)
Y=[f for f in bm.faces if f.normal.z>.99 and f.calc_area()>500000 and abs(f.calc_center_median().z)<.05];print('indirilecek yüz',len(Y))
if Y:
    s=bmesh.ops.split(bm,geom=Y);bmesh.ops.translate(bm,verts=[g for g in s['geom'] if isinstance(g,bmesh.types.BMVert)],vec=(0,0,-3.));bm.to_mesh(o.data)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=F,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
o=oku();print('önce',ilk,'sonra',[round(v,2) for v in o.dimensions],'yüz',len(o.data.polygons),'uv',[u.name for u in o.data.uv_layers],'taban',[round((p.center).z,2) for p in o.data.polygons if p.normal.z>.99 and p.area>500000])
