# Koridorun arka duvarındaki boyalı kapı gerçek kapı boşluğu olur; hesaplanmış ışık (UV1) yerinde kalır. Bir kez çalışır.  python3 Tools/a9_br_delik.py
import bpy,bmesh
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Koridor/SM_KR_Koridor.fbx';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K);o=bpy.context.selected_objects[0];o.matrix_basis.identity();b=bmesh.new();b.from_mesh(o.data)
ad=lambda f:o.data.materials[f.material_index].name
kp=[f for f in b.faces if ad(f).startswith('KR_Kapi') and all(v.co.x<-5190 for v in f.verts)];du=[f for f in b.faces if ad(f).startswith('KR_Duvar') and all(v.co.x<-5199 for v in f.verts)];print('kapı',len(kp),'duvar',len(du),[tuple(round(c) for c in v.co) for f in du for v in f.verts])
if kp:
    y0=min(v.co.y for v in du[0].verts);y1=max(v.co.y for f in du for v in f.verts);U=[b.loops.layers.uv[n] for n in('UV0','UV1')];f=du[0];L=list(f.loops);mi=f.material_index
    P=[l.vert.co.copy() for l in L];uv=[[l[u].uv.copy() for l in L] for u in U];ex=lambda i:P[(i+1)%len(P)]-P[i]
    A=[k for k in range(len(P))];o0=min(A,key=lambda k:(P[k].z,P[k].y));oy=min(A,key=lambda k:(P[k].z,-P[k].y));oz=min(A,key=lambda k:(-P[k].z,P[k].y));DY=P[oy].y-P[o0].y;DZ=P[oz].z-P[o0].z
    ara=lambda t,y,z:t[o0]+(t[oy]-t[o0])*((y-P[o0].y)/DY)+(t[oz]-t[o0])*((z-P[o0].z)/DZ);x=P[0].x;n=f.normal.copy();bmesh.ops.delete(b,geom=kp+du,context='FACES')
    for a,c,z0,z1 in((P[o0].y,56,0,216),(164,P[oy].y,0,216),(P[o0].y,P[oy].y,216,P[oz].z)):
        p=[(a,z0),(c,z0),(c,z1),(a,z1)];p=p if n.x>0 else p[::-1];g=b.faces.new([b.verts.new((x,y,z)) for y,z in p]);g.material_index=mi
        for l,(y,z) in zip(g.loops,p):
            for u,t in zip(U,uv): l[u].uv=ara(t,y,z)
    b.normal_update();b.to_mesh(o.data);o.data.uv_layers.active=o.data.uv_layers['UV0'];o.data.uv_layers['UV0'].active_render=True;bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',colors_type='LINEAR',bake_anim=False,path_mode='STRIP');print('açıldı')
