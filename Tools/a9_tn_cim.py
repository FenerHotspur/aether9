# Tünel ağzının çimeni -> SM_TN_Cim (tünelin ekseninde). Yol kıyısı ve kanat duvarlarının önü; sabahın alçak güneşinde ışığı arkadan alır.  python3 Tools/a9_tn_cim.py
import bpy,math,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Tunel/';r=np.random.default_rng(1969);V=[];F=[];U=[];C=[]
def ot(x,y,z,h,w,a,e,t):                                                 # üç kırıklı tek yaprak; u: rastgele ton, v: dipten uca
    b=len(V);c,s=math.cos(a),math.sin(a);dx,dy=math.cos(e),math.sin(e)
    for k,(hh,ww) in enumerate(((0,1.),(.5,.75),(1.,0))):
        kx,ky=x+dx*h*.45*hh*hh,y+dy*h*.45*hh*hh
        for q in((-1,1) if ww else (0,)): V.append((kx+c*w*ww*q,ky+s*w*ww*q,z+h*hh));U.append((t,hh))
    F.extend([(b,b+1,b+3,b+2),(b+2,b+3,b+4)])
def yer(x,y):
    sol=3.65+.35+2.6*max(0,min((x-.7)/7.5,1));sag=-3.95-.35-2.6*max(0,min((x-.7)/7.5,1))          # kanat duvarlarının içi
    ic=x<8.6 and not(sag+.1<y<sol-.1);return not ic and not(-2.75<y<4.05 and x<31.2)
n=0
while n<4300:                                                            # öbek öbek
    x=1.+34*r.random()**1.4;y=r.normal(0,1)*7+(.6 if r.random()<.5 else -.3);y=y if abs(y)>2 else y*3
    if not yer(x,y) or abs(y)>22: continue
    uz=min(abs(y-4.05),abs(y+2.75));s=.10+.17*r.random()+.12*min(uz/5,1)
    for _ in range(int(r.integers(3,7))): ot(x+r.normal(0,.09),y+r.normal(0,.09),-.13,s*r.uniform(.6,1.25),.006+.006*r.random(),r.uniform(0,6.28),r.uniform(0,6.28),r.random())
    n+=1
for _ in range(500):                                                     # duvar dibi ve toprak setin alın çizgisi
    x=.75;y=r.uniform(4.4,9) if r.random()<.5 else r.uniform(-9,-4.5);ot(x+r.uniform(0,.1),y,7.05,r.uniform(.15,.4),.007,r.uniform(0,6.28),r.normal(0,.6),r.random())
# çimenlik: yolun iki yanı (yerden 7 cm yukarıda, yolun ve duvarların altında kalır)
for y0,y1 in((-75,-2.55),(3.85,75)):
    for x0,x1 in((.7,20),(20,48),(48,82)): b=len(V);V.extend([(x0,y0,-.055),(x1,y0,-.055),(x1,y1,-.055),(x0,y1,-.055)]);U.extend([(9,0)]*4);F.append((b,b+1,b+2,b+3))
b=len(V);V.extend([(31,-2.55,-.055),(82,-2.55,-.055),(82,3.85,-.055),(31,3.85,-.055)]);U.extend([(9,0)]*4);F.append((b,b+1,b+2,b+3))
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_TN_Cim');me.from_pydata([tuple(100*c for c in v) for v in V],[],F);[me.materials.append(bpy.data.materials.new(k)) for k in('TN_Cim','TN_Cayir')];me.polygons.foreach_set('material_index',[int(len(f)==4 and U[f[0]][0]==9) for f in F]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for f in F for i in f for c in(U[i][0],1-U[i][1])]));o=bpy.data.objects.new('SM_TN_Cim',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_TN_Cim.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('üçgen',sum(len(f)-2 for f in F))
