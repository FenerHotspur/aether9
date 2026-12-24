# ARES kabininde ipe asılı kalem: gerçek sarkaç (A9MarsCockpit.cpp Swing). Pivot ipin üstü, -Z'ye sarkar, boy 24 cm. python3 Tools/a9_mc_kalem.py
import sys
sys.argv=[sys.argv[0]];s=open('Tools/a9_mc_mesh.py',encoding='utf-8').read();b=s.index('# ---------------------------------------------------------------- hareketliler');exec(s[:b].replace("sabit=g.yaz('SM_MC_Kokpit')",'pass'))
[bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects)]
h=G();h.boru([(0,0,0),(.05,0,-6),(-.05,0,-12)],.09,'BEYAZ',6);h.sil((0,0,-11.7),(0,0,-12.3),.28,'ALU',10);h.sil((0,0,-12.2),(0,0,-13.2),.40,'KIRMIZI',12);h.sil((0,0,-13.1),(0,0,-14.3),.42,'ALU',12);h.sil((0,0,-14.2),(0,0,-22.6),.38,'SARI',6);h.sil((0,0,-22.6),(0,0,-23.6),.36,'BEZ' if 'BEZ' in s else 'BEYAZ',6,.0);h.don((0,0,-23.6),(0,0,-1),[(0,.18),(.55,0)],'SIYAH',8)
o=h.yaz('SM_MC_Kalem');m=bpy.data.materials.new('M_MC_Parca');o.data.materials.clear();o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_MC_Kalem.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);print('KALEM',len(o.data.polygons),[round(v,2) for v in o.dimensions])
