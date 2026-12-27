# OYUNCUNUN EVİNİN BAHÇESİ (4. aşama): çim öbeği modeli, dikim yerleri, yere pişmiş gök gölgesi -> Kaynak_Varliklar/Florida/Bahce/{SM_FL_Cim0,1.fbx, bahce.json, T_FL_EvGolge.png}
#   python3 Tools/a9_ye_bahce.py        Eksen evinkidir (a9_fc_ev.py): x doğu, y kuzey (arka bahçe), metre; dünya: (700+x, 102,6-y).
# Çim: St. Augustine (Florida bahçelerinin olağan çimi): 6-8 cm biçilmiş, geniş (6-8 mm), küt uçlu yaprak. Dikimlerin nedeni Documentation/YERLESIM_DEFTERI.csv'dedir.
import bpy,math,json,os,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Kasaba/';O=R+'Kaynak_Varliklar/Florida/Bahce/';os.makedirs(O,exist_ok=True);r=np.random.default_rng(1961);YER=-.165
def disa(o,f): 
    for x in bpy.data.objects: x.select_set(x is o)
    bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=f,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
def cim(ad,say):
    V=[];F=[];U=[]
    for i in range(say):
        x,y=(r.random(2)-.5)*.56;a,e=r.random(2)*2*math.pi;h=r.uniform(.045,.082);w=r.uniform(.0028,.0042);eg=r.uniform(.25,.95);t=r.random();b=len(V);c,s=math.cos(a),math.sin(a);dx,dy=-s*eg,c*eg
        for hh,ww,by in((0,.75,0.),(.45,1.,.18),(.85,.80,.62),(1.,.28,.95)):
            for q in(-1,1): V.append((x+dx*h*by+c*w*ww*q,y+dy*h*by+s*w*ww*q,h*hh*(1-.35*eg*hh)-.012));U.append((t,hh))
        F+=[(b+2*k,b+2*k+1,b+2*k+3,b+2*k+2) for k in range(3)]
    me=bpy.data.meshes.new(ad);me.from_pydata([[100*c for c in v] for v in V],[],F);me.materials.append(bpy.data.materials.new('FL_CimYap'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for f in F for i in f for c in U[i]]));me.polygons.foreach_set('use_smooth',[True]*len(F));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);disa(o,O+ad+'.fbx');bpy.data.objects.remove(o);print(ad,len(F)*2,'üçgen')
bpy.ops.wm.read_factory_settings(use_empty=True);cim('SM_FL_Cim0',105);cim('SM_FL_Cim1',80)
def al(n):
    b=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+'SM_KB_%s.fbx'%n);o=[o for o in bpy.data.objects if o not in b and o.type=='MESH'][0];return o
EV,YOL=al('FcEv'),al('FcYol');bpy.context.view_layer.update();T=[]
for o in(EV,YOL): me=o.data.copy();me.transform(o.matrix_world);import bmesh;bm=bmesh.new();bm.from_mesh(me);T.append(BVHTree.FromBMesh(bm))
def bos(x,y,pay=.10):      # yer açık mı: döşeme, kaldırım, tuğla, direk yok; evin içi değil
    if -7.0-pay<x<3.5+pay and -.02-pay<y<7.95+pay: return False
    if 4.2-pay<x<7.9+pay and 5.9<y<7.95+pay: return False
    for dx,dy in((0,0),(pay,0),(-pay,0),(0,pay),(0,-pay)):
        for t in T:
            h=t.ray_cast(Vector((x+dx,y+dy,1.6)),Vector((0,0,-1)),1.72)
            if h[0] is not None: return False
    return True
C=[[],[]];n=0
for yy in np.arange(-10.0,15.6,.40):      # biçilmiş çim: ön, yan ve arka bahçe; parsel sınırında biter
    for xx in np.arange(-12.0,12.1,.40):
        x,y=xx+r.uniform(-.13,.13),yy+r.uniform(-.13,.13)
        if not bos(x,y,.24): 
            if not bos(x,y,.07): continue
            C[1].append((x,y,int(r.integers(0,360)),.10));continue
        C[int(r.random()<.45)].append((x,y,int(r.integers(0,360)),float(r.uniform(.35,.70))))
DK=[('Mese0',-6.2,18.6,35,1.0,'arka bahçenin gölgesi: ikindi güneşi batıdan yatak odasına ve bahçe kapısına vurur'),('Mese1',11.6,20.5,140,.86,'komşu parselle sınır; iki meşe Brevard bahçelerinin olağan gölge ağacı'),
('Egrelti',-3.95,.42,0,.9,'delikli blok perdenin ardı: gölgeli ve nemli köşe'),('Egrelti',-3.55,.62,70,.75,'aynı küme'),('Egrelti',-2.75,.40,130,.8,'aynı küme'),
('Kutucali',-6.4,-.65,10,.82,'yatak odası penceresinin altı: temel çalısı, pencere altında budanmış'),('Kutucali',-5.45,-.62,100,.78,'aynı sıra'),('Kutucali',-4.5,-.66,200,.80,'aynı sıra'),
('Kutucali',.15,-.36,0,.46,'tuğla çiçeklik: resim penceresinin altında alçak yeşil'),('Kutucali',.95,-.36,80,.42,'aynı çiçeklik'),('Kutucali',1.75,-.36,170,.47,'aynı çiçeklik'),('Kutucali',2.55,-.36,260,.43,'aynı çiçeklik'),
('Ot',8.05,-1.9,0,.5,'araba yolunun kenarı: tekerleğin ve makinenin ulaşamadığı yer'),('Ot',8.25,3.2,90,.6,'sundurma direğinin dibi'),('Ot',4.1,8.35,40,.7,'deponun arka köşesi: biçilmeyen dip'),('Ot',-7.35,8.1,10,.6,'evin arka köşesi')]
json.dump(dict(cim=C,dikim=DK,yer=YER,golge=[-22.,-22.,44.]),open(O+'bahce.json','w'));print('çim öbeği',[len(c) for c in C])
# yere pişmiş gök gölgesi: evin, sundurmanın, çalının ve ağacın kapattığı gök (güneş hariç; onu oyun verir)
import cv2;ti=bpy.data.images.load(K+'T_KB_Bitki.png');mb=bpy.data.materials.new('yap');mb.use_nodes=True;t=mb.node_tree;t.nodes.clear();df=t.nodes.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.10,.16,.05,1);tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');ix=t.nodes.new('ShaderNodeTexImage');ix.image=ti;ux=t.nodes.new('ShaderNodeUVMap');ux.uv_map='UV0';t.links.new(ux.outputs[0],ix.inputs[0]);gt=t.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.27;t.links.new(ix.outputs[1],gt.inputs[0]);t.links.new(gt.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(df.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
md=bpy.data.materials.new('d');md.use_nodes=True
for o in(EV,YOL): o.data.materials.clear();o.data.materials.append(md)
YOL.hide_render=True;ku=bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.75,3.97,1.2));bpy.context.object.scale=(10.4,7.9,2.7)
for ad,x,y,a,s,_ in DK: g=al(ad);g.location=(x,y,YER if ad in('Mese0','Mese1','Ot') or y<-.5 else (.30 if -.6<y<0 else -.02));g.rotation_euler[2]+=math.radians(a);g.scale=[v*s for v in g.scale];g.data.materials.clear();g.data.materials.append(mb)
N=704;bpy.ops.mesh.primitive_plane_add(size=44,location=(0,0,YER+.01));p=bpy.context.object;im=bpy.data.images.new('I',N,N,float_buffer=True);mp=bpy.data.materials.new('p');mp.use_nodes=True;i=mp.node_tree.nodes.new('ShaderNodeTexImage');i.image=im;mp.node_tree.nodes.active=i;p.data.materials.append(mp)
sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.max_bounces=3;sc.cycles.transparent_max_bounces=16
[x.select_set(x is p) for x in bpy.data.objects];bpy.context.view_layer.objects.active=p;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True);a=np.empty(N*N*4,'f');im.pixels.foreach_get(a);a=a.reshape(N,N,4)[::-1,:,0];a=cv2.bilateralFilter(cv2.medianBlur(a.astype('f'),3),7,.10,2.5)
h=22;e=np.clip(np.minimum(np.minimum(np.arange(N),N-1-np.arange(N))[None,:],np.minimum(np.arange(N),N-1-np.arange(N))[:,None])/48.,0,1);a=1-(1-np.clip(a,0,1))*e;cv2.imwrite(O+'T_FL_EvGolge.png',(np.sqrt(a)*255+.5).astype('uint8'));print('gölge',a.min(),a.mean())      # resmin üstü kuzey
