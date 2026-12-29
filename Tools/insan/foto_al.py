import bpy,numpy as np,math
from mathutils import Matrix,Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='/tmp/ced/zip4/Kaynak_Varliklar/Ekip/Beden/Modeller/SK_A9_64.fbx')
for o in bpy.data.objects: print(o.type,o.name,[round(v,3) for v in o.matrix_world.to_scale()],len(o.data.vertices) if o.type=='MESH' else '')
ar=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH'][0]
print([s.name for s in me.material_slots])
def al():
    dg=bpy.context.evaluated_depsgraph_get();e=me.evaluated_get(dg);m=e.to_mesh();n=len(m.vertices);P=np.zeros(n*3,'f');m.vertices.foreach_get('co',P);P=P.reshape(-1,3);M=np.array(e.matrix_world);return P@M[:3,:3].T+M[:3,3]
P0=al();print('rest',P0.min(0),P0.max(0))
for s in 'lr':
    b=ar.pose.bones['upperarm_'+s];l=ar.pose.bones['lowerarm_'+s];M=ar.matrix_world;a=M@b.head;c=M@l.head;u=(c-a).normalized();sg=1 if a.x>0 else -1;t=Vector((sg*math.sin(math.radians(13)),-math.sin(math.radians(4)),-math.cos(math.radians(13)))).normalized();R=u.rotation_difference(t).to_matrix().to_4x4();T=Matrix.Translation(a)@R@Matrix.Translation(-a);b.matrix=M.inverted()@T@M@b.matrix;bpy.context.view_layer.update()
P1=al();m=me.data;G={g.index:g.name for g in me.vertex_groups};kol=np.array([sum(g.weight for g in v.groups if any(k in G[g.group] for k in('arm','hand','index','thumb','middle','ring','pinky'))) for v in m.vertices]);m.calc_loop_triangles();T=np.array([t.vertices[:] for t in m.loop_triangles]);L=np.array([t.loops[:] for t in m.loop_triangles]);mi=np.array([t.material_index for t in m.loop_triangles]);uv=np.zeros(len(m.loops)*2,'f');m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[L]
np.savez('/tmp/ek2/m.npz',P0=P0,P1=P1,T=T,mi=mi,uv=uv,kol=kol,ad=[s.name for s in me.material_slots]);print('poz',P1.min(0),P1.max(0),np.bincount(mi))
