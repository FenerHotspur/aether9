# Oyuncunun çevresindeki canlı çimen: 0,8 m'lik öbek (Source .../A9ExpeditionLawn.cpp onu ızgaraya dizer) -> Paket/Ot/SM_OT_Cim.fbx.  python3 Tools/a9_ot_mesh.py
# UV0: u yaprağın tonu (0-1; 2 beyaz çiçek, 3 sarı çiçek), v dipten uca.  UV1: u yaprak noktasının yüksekliği (m), v rüzgâr evresi
import bpy,math,os,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Ot/';os.makedirs(K,exist_ok=True);r=np.random.default_rng(1966);V=[];F=[];U=[];W=[]
def ot(x,y,h,w,a,e,t,eg):                                                # iki kırıklı tek yaprak
    b=len(V);c,s=math.cos(a),math.sin(a);dx,dy=math.cos(e),math.sin(e);ev=r.random()
    for hh,ww in((0,.8),(.52,1.),(1.,0)):
        kx,ky=x+dx*h*eg*hh*hh,y+dy*h*eg*hh*hh;z=h*hh*(1-.30*eg*hh)
        for q in((-1,1) if ww else (0,)): V.append((kx+c*w*ww*q,ky+s*w*ww*q,z-.012));U.append((t,hh));W.append((z,ev))
    F.extend([(b,b+1,b+3),(b,b+3,b+2),(b+2,b+3,b+4)])
B=.8;g=6                                                                  # ızgara üstüne serpilmiş kümeler: boşluk ve yığılma birlikte
for i in range(g):
    for j in range(g):
        cx,cy=(np.array((i,j))+r.uniform(.05,.95,2))/g*B-B/2;top=r.uniform(.72,1.25);kuru=r.random()<.10
        for _ in range(int(r.integers(3,7))):
            a=r.uniform(0,6.28);ot(cx+r.normal(0,.022),cy+r.normal(0,.022),.058*top*r.uniform(.55,1.35),r.uniform(.0022,.0040),a,a+1.57+r.normal(0,.5),(r.uniform(.86,1.) if kuru else r.uniform(0,.85)),r.uniform(.25,1.1))
for t in(2.,2.,3.):                                                       # çiçekler: üç yassı yaprak
    x,y=r.uniform(-.33,.33,2);h=.055;b=len(V);ev=r.random()
    for k in range(6): a=k*1.047;V.append((x+.0085*math.cos(a),y+.0085*math.sin(a),h+.002*(k%2)));U.append((t,1.));W.append((h,ev))
    F.extend([(b,b+1,b+2),(b,b+2,b+3),(b,b+3,b+4),(b,b+4,b+5)])
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_OT_Cim');me.from_pydata([tuple(100*c for c in v) for v in V],[],F);me.materials.append(bpy.data.materials.new('OT_Cim'))
for ad,D in(('UV0',U),('UV1',W)): l=me.uv_layers.new(name=ad);l.data.foreach_set('uv',np.float32([c for f in F for i in f for c in(D[i][0],1-D[i][1])]))
o=bpy.data.objects.new('SM_OT_Cim',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_OT_Cim.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('üçgen',len(F))
