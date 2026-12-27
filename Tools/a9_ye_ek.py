# EVİN DIŞ EKLERİ (4. aşama): görünen beton temel kenarı ve yatak odası klimasının dışarıda kalan yarısı -> Kaynak_Varliklar/Florida/Bahce/SM_FL_EvEk.fbx   (Kasaba'nın ev modeli korunur, ona dokunulmaz)
import bpy,numpy as np
R='/home/claude/aether9/';YER=-.165;V=[];F=[];U=[];N=4096.;BET=(830,1025,470,480);KRM=(2030,1995,370,140);PNJ=(10,2345,465,270)
def yuz(p,b,u0=0.,u1=1.,v0=0.,v1=1.):      # p: sol alt, sağ alt, sağ üst, sol üst (dışarıdan bakınca)
    i=len(V);V.extend(p);F.append((i,i+1,i+2,i+3));x,y,w,h=b;U.append([((x+w*u)/N,1-(y+h*(1-v))/N) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))])
def temel(a,b,n):      # a'dan b'ye, dışarı n; 1,2 cm dışarıda, üstü pahlı
    a,b,n=map(np.array,(a,b,n));L=np.linalg.norm(b-a);k=max(1,int(round(L/1.2)));P=lambda t,o,z:tuple(np.append(a+(b-a)*t+n*o,z))
    for i in range(k):
        s,e=i/k,(i+1)/k;u=(i*.37)%.35;yuz([P(s,.022,YER-.10),P(e,.022,YER-.10),P(e,.018,-.012),P(s,.018,-.012)],BET,u,u+.6,.06,.24);yuz([P(s,.018,-.012),P(e,.018,-.012),P(e,-.02,.004),P(s,-.02,.004)],BET,u,u+.6,.24,.28)
temel((-7.,7.95),(-7.,0.),(-1.,0.));temel((3.5,7.95),(-7.,7.95),(0.,1.));temel((-7.,0.),(-2.,0.),(0.,-1.));temel((.6,0.),(3.5,0.),(0.,-1.));temel((3.5,0.),(3.5,7.95),(1.,0.));temel((7.9,7.95),(4.2,7.95),(0.,1.));temel((7.9,5.95),(7.9,7.95),(1.,0.))
# klimanın dış yarısı: sac kutu, arkada petek; yağmur suyu aksın diye 2 cm öne eğik
x0,x1,y0,y1,z0,z1=-5.56,-4.54,-.34,.02,.20,.70;e=.02
yuz([(x0,y0,z0-e),(x1,y0,z0-e),(x1,y0,z1-e),(x0,y0,z1-e)],KRM);yuz([(x0+.05,y0-.004,z0+.03),(x1-.05,y0-.004,z0+.03),(x1-.05,y0-.004,z1-.07),(x0+.05,y0-.004,z1-.07)],PNJ)
yuz([(x0,y0,z1-e),(x1,y0,z1-e),(x1,y1,z1),(x0,y1,z1)],KRM);yuz([(x0,y1,z0),(x1,y1,z0),(x1,y0,z0-e),(x0,y0,z0-e)],KRM)
for x,s in((x0,1),(x1,-1)):
    q=[(x,y1,z0),(x,y0,z0-e),(x,y0,z1-e),(x,y1,z1)];yuz(q if s>0 else [q[1],q[0],q[3],q[2]],KRM);d=-.004*s;q=[(x+d,y1-.08,z0+.10),(x+d,y0+.06,z0+.08),(x+d,y0+.06,z1-.14),(x+d,y1-.08,z1-.12)];yuz(q if s>0 else [q[1],q[0],q[3],q[2]],PNJ,0,.4)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_FL_EvEk');me.from_pydata([[100*c for c in v] for v in V],[],F);me.materials.append(bpy.data.materials.new('FL_EvEk'))
a=me.uv_layers.new(name='UV0');a.data.foreach_set('uv',np.float32([c for u in U for t in u for c in t]));b=me.uv_layers.new(name='UV1');b.data.foreach_set('uv',np.float32([1043.5/2048,1-413.5/2048]*(4*len(F))))      # dış ışık haritasında açık gölgeli, temiz bir yer
o=bpy.data.objects.new('SM_FL_EvEk',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=R+'Kaynak_Varliklar/Florida/Bahce/SM_FL_EvEk.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
bad=0
for p in me.polygons:      # yüzler dışarı mı bakıyor
    c=p.center/100;bad+=(p.normal.dot(c-(__import__('mathutils').Vector((-5.05,-.1,.45)) if -.36<c.y<.03 and c.z>.05 else __import__('mathutils').Vector((-1.7 if c.x<3.6 else 6.,4. if c.x<3.6 else 6.9,-3.))))<0)
print('yüz',len(F),'ters',bad)
