# Vantilatör kanadının ışığı: UV1, göbeğin yanındaki tavan ışığının tek noktasını gösterir (salon piştikten sonra bir kez).   python3 Tools/a9_is_kanat.py
import bpy,cv2,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Istasyon/';I=cv2.imread(K+'T_IS_Isik.png',-1).astype('f');h,w=I.shape[:2]
def al(f): bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);return [o for o in bpy.data.objects if o.type=='MESH'][0]
o=al(K+'SM_IS_Oda.fbx');me=o.data;M=o.matrix_world;P=np.array([M@v.co for v in me.vertices]);s=100. if abs(P).max()>50 else 1.;P/=s;print(P.min(0),P.max(0),[u.name for u in me.uv_layers]);U=me.uv_layers['UV1'].data;R=[]
for p in me.polygons:
    c=P[list(p.vertices)].mean(0)
    if c[2]>3.7 and p.normal.length and abs(abs(c[0])-2.05)<1.6 and abs(c[1])<2.: u=np.mean([U[i].uv for i in p.loop_indices],0);t=I[int((1-u[1])*h)%h,int(u[0]*w)%w];R.append((t[3]+t[:3].mean(),u[0],u[1]))
R.sort();v=R[len(R)*2//3];print(len(R),v)
o=al(K+'SM_IS_Kanat.fbx');me=o.data;l=me.uv_layers.get('UV1') or me.uv_layers.new(name='UV1');[setattr(d,'uv',v[1:]) for d in l.data]
o.select_set(True);bpy.context.view_layer.objects.active=o;print(o.scale,o.dimensions)
bpy.ops.export_scene.fbx(filepath=K+'SM_IS_Kanat.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01 if o.dimensions.x>50 else 1.,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',add_leaf_bones=False)
