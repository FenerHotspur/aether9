# Pişmiş SM_CV_Oda.fbx'te ikinci duvar resminin karesini yeni kuş baskısına çevirir (ışık haritası aynı kalır). Bir kez, 28 Aralık'ın 21:04 pişirmesi için: yeni üretimde a9_cv_oda.py zaten doğru kareyi yazar.
import bpy,numpy as np
f='/home/claude/aether9/Kaynak_Varliklar/Florida/Ciftlik/SM_CV_Oda.fbx';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);o=[o for o in bpy.data.objects if o.type=='MESH'][0];me=o.data;U=me.uv_layers['UV0'].data;n=0
E0,E1=(3074,1120,700,556),(2044,1032,512,404)
for p in me.polygons:
    q=np.array([U[l].uv[:] for l in p.loop_indices])*4096;x,y=q[:,0],4096-q[:,1]
    if abs(x.min()-E0[0])<6 and abs(x.max()-E0[0]-E0[2])<6 and abs(y.min()-E0[1])<6 and abs(y.max()-E0[1]-E0[3])<6:
        n+=1
        for l,a,b in zip(p.loop_indices,x,y): U[l].uv=((E1[0]+(a-E0[0])/E0[2]*E1[2])/4096,1-(E1[1]+(b-E0[1])/E0[3]*E1[3])/4096)
print('resim yüzü',n);assert n==1
print(o.matrix_world,[u.name for u in me.uv_layers]);o.matrix_world.identity();o.select_set(True);bpy.context.view_layer.objects.active=o
V=np.array([v.co[:] for v in me.vertices]);print('boy',V.max(0)-V.min(0))
bpy.ops.export_scene.fbx(filepath=f,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
