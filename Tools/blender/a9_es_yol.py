# Kasabanın yolu, toprak sokak için: SM_KB_Yol'un çimi, çakılı ve asfaltı atılır, kaldırım ve betonları kalır -> EskiSehir/SM_ES_Kaldirim.fbx; asfaltın ve betonun planı -> yol_plan.json (kasabanın ekseni, m)
import bpy,json,os
R='/home/claude/aether9/Kaynak_Varliklar/';C=R+'Florida/EskiSehir/';os.makedirs(C,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R+'Paket/Kasaba/SM_KB_Yol.fbx');o=[x for x in bpy.context.scene.objects if x.type=='MESH'][0];me=o.data;ad=[m.name for m in me.materials];W=o.matrix_world
pl={k:[[[round(c,3) for c in(W@me.vertices[i].co)[:2]] for i in p.vertices] for p in me.polygons if ad[p.material_index]==k] for k in('EV_Yol','KB_Bina')}
json.dump(pl,open(C+'yol_plan.json','w'),separators=(',',':'))
import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.delete(b,geom=[f for f in b.faces if ad[f.material_index]!='KB_Bina'],context='FACES');k=ad.index('KB_Bina')
for f in b.faces: f.material_index=0
b.to_mesh(me);b.free();m=me.materials[k];me.materials.clear();me.materials.append(m);o.name=me.name='SM_ES_Kaldirim'
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
me.transform(o.matrix_world);[setattr(v,'co',v.co*100.) for v in me.vertices];o.matrix_world=__import__('mathutils').Matrix.Identity(4)
bpy.ops.export_scene.fbx(filepath=C+'SM_ES_Kaldirim.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('kaldırım',len(me.polygons),{k:len(v) for k,v in pl.items()},o.scale[:],o.rotation_euler[:],[round(v,2) for v in o.dimensions])
