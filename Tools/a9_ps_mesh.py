# Rampadaki alarm kutusu: direk, kutu, "ALARM" levhası (üç dilde aynı söz) ve ayrı çekme kolu. python3 Tools/a9_ps_mesh.py
# Metre; Z yukarı, yüzü +X. Kolun sıfırı menteşesidir: aşağı 80 derece iner.
import bpy,math,os
from mathutils import Matrix
K='Kaynak_Varliklar/Defense/';os.makedirs(K,exist_ok=True)
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def bitir(o,m,M=None,duz=False):
    if M is not None: o.data.transform(M)
    o.data.materials.clear();o.data.materials.append(mat(m));[setattr(p,'use_smooth',duz) for p in o.data.polygons];return o
def kutu(c,s,m,pah=.006,rot=0.):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.data.transform(Matrix.Diagonal((*s,1)));b=o.modifiers.new('b','BEVEL');b.width=pah;b.segments=2;bpy.ops.object.modifier_apply(modifier='b');return bitir(o,m,Matrix.Translation(c)@Matrix.Rotation(rot,4,'Y'),True)
def sil(c,r,h,m,eks='Z',n=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=n);o=bpy.context.object;R=Matrix.Rotation(math.pi/2,4,'Y') if eks=='X' else Matrix.Rotation(math.pi/2,4,'X') if eks=='Y' else Matrix();bitir(o,m,Matrix.Translation(c)@R);[setattr(p,'use_smooth',len(p.vertices)==4) for p in o.data.polygons];return o
def yazi(s,boy,c,m):
    cu=bpy.data.curves.new('y','FONT');cu.body=s;cu.size=boy;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.0025;cu.resolution_u=3;o=bpy.data.objects.new('y',cu);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object
    return bitir(o,m,Matrix.Translation(c)@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
def yaz(ad):
    O=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in O];bpy.context.view_layer.objects.active=O[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name=ad
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='UV0');print(ad,sum(len(p.vertices)-2 for p in o.data.polygons));bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
sil((0,0,.52),.030,1.04,'EX_Koyu');kutu((0,0,.012),(.20,.20,.024),'EX_Koyu');[sil((x,y,.030),.011,.016,'EX_Alu',n=6) for x in(-.075,.075) for y in(-.075,.075)]
kutu((.02,0,1.20),(.13,.24,.34),'EX_Turuncu',.012);kutu((.089,0,1.17),(.010,.150,.220),'EX_Koyu',.003);[sil((.088,y,z),.008,.012,'EX_Alu','X',6) for y in(-.10,.10) for z in(1.05,1.35)]
kutu((.040,0,1.455),(.018,.30,.115),'EX_Beyaz',.004);yazi('ALARM',.082,(.0495,0,1.455),'EX_Koyu');[sil((.045,y,1.455),.006,.014,'EX_Alu','X',6) for y in(-.135,.135)]
[kutu((.098,s*.060,1.25),(.030,.016,.040),'EX_Alu',.003) for s in(-1,1)];sil((-.055,.05,.60),.012,1.16,'EX_Alu')
# küçük başlık: levhayı ve kolu geceleyin okutur (ışığı A9ExpeditionWalk.cpp)
sil((.0,0,1.605),.009,.20,'EX_Koyu');sil((.125,0,1.700),.009,.262,'EX_Koyu','X');sil((.25,0,1.682),.052,.050,'EX_Koyu',n=28);sil((.25,0,1.6565),.044,.002,'EX_Beyaz',n=28)
yaz('SM_PS_Alarm');bpy.ops.wm.read_factory_settings(use_empty=True)
sil((0,0,0),.010,.115,'EX_Alu','Y');[kutu((.006,s*.040,-.070),(.010,.014,.150),'EX_Alu',.003) for s in(-1,1)];sil((.010,0,-.148),.0155,.125,'EX_Turuncu','Y');yaz('SM_PS_AlarmKol')
