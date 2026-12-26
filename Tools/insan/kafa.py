# MetaHuman yüz ağını okur (cm): python3 kafa.py 03 -> /tmp/cn/kafa_03.npz
import bpy,sys,numpy as np
no=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath='/tmp/disao/A9_%s/SKM_A9_%s_FaceMesh.fbx'%(no,no),use_anim=False)
o=[x for x in bpy.data.objects if x.type=='MESH' and 'LOD0' in x.name][0];m=o.data;m.calc_loop_triangles()
P=np.array([v.co[:] for v in m.vertices]);T=np.array([t.vertices[:] for t in m.loop_triangles]);L=np.array([t.loops[:] for t in m.loop_triangles]);mi=np.array([t.material_index for t in m.loop_triangles]);uv=np.array([d.uv[:] for d in m.uv_layers[0].data])[L]
np.savez('/tmp/cn/kafa_%s.npz'%no,P=P,T=T,mi=mi,UV=uv);print(no,np.bincount(mi))
