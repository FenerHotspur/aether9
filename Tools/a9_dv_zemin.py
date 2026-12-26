# Rampanın yükselen arazisi, tünel ekseninde (metre, x çıkış, y sol): SM_ED_Zemin.fbx modelinden okunur -> Tools/a9_dv_zemin.json (Python modelleri) ve Source/.../A9BaseGround.inl (oyun). python3 Tools/a9_dv_zemin.py
import bpy,math,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
R='/home/claude/aether9/';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R+'Kaynak_Varliklar/EarthSide/Modeller/SM_ED_Zemin.fbx');o=bpy.context.selected_objects[0]
v=[o.matrix_world@p.co for p in o.data.vertices];t=BVHTree.FromPolygons(v,[tuple(p.vertices) for p in o.data.polygons]);c,s=math.cos(math.radians(260)),math.sin(math.radians(260))
def h(x,y): a=57+x*c+y*s;b=325+x*s-y*c;k=t.ray_cast(Vector((a,-b,500)),Vector((0,0,-1)))[0];z=max(k.z,0.) if k else 0.;return round(z+.12*min(1.,z/.5),2)  # 12 cm pay: iri arazi üçgenleri yolun üstüne çıkmasın
          # Unreal'in y'si ters
X0,Y0,D,NX,NY=80,-120,10,19,35;G=[[h(X0+i*D,Y0+j*D) for i in range(NX)] for j in range(NY)];json.dump(dict(x0=X0,y0=Y0,d=D,nx=NX,ny=NY,g=G),open(R+'Tools/a9_dv_zemin.json','w'))
open(R+'Source/Aether9/Private/Expedition/A9BaseGround.inl','w',encoding='utf-8').write('// Tools/a9_dv_zemin.py yazar: rampanın yükselen arazisi, tünel ekseninde (m). x %d + 10 i, y %d + 10 j.\nconstexpr double BaseGroundX = %d.0, BaseGroundY = %d.0, BaseGroundStep = %d.0;\nconstexpr int32 BaseGroundNX = %d, BaseGroundNY = %d;\nconst float BaseGround[BaseGroundNY][BaseGroundNX] = {\n%s\n};\n'%(X0,Y0,X0,Y0,D,NX,NY,'\n'.join('	{ '+', '.join('%.2ff'%q for q in r)+' },' for r in G)))
# Rampanın çevresindeki bütün arazi (saha ekseni, 20 m): ağaç ve çalı buna oturur. Önceden dar ızgaranın kenarı dışarı taşıyordu, uzak ağaçlar 12 m havada duruyordu (sahibin gördüğü, 27 Aralık 2026).
def g2(a,b): k=t.ray_cast(Vector((a,-b,500)),Vector((0,0,-1)))[0];return round(max(k.z,0.),2) if k else 0.
n=25;Q=[[g2((i-n)*20,(j-n)*20) for i in range(2*n+1)] for j in range(2*n+1)]
open(R+'Source/Aether9/Private/Expedition/A9PadGround.inl','w',encoding='utf-8').write('// Tools/a9_dv_zemin.py yazar: rampanın çevresindeki arazi, saha ekseninde (Unreal x, y; m). -%d + 20 i.\nconstexpr int32 PadGroundN = %d;\nconstexpr double PadGroundStep = 20.0;\nconst float PadGround[PadGroundN][PadGroundN] = {\n%s\n};\n'%(n*20,2*n+1,'\n'.join('	{ '+', '.join('%.2ff'%q for q in r)+' },' for r in Q)))
print(max(map(max,G)),[G[12][i] for i in range(NX)])
import sys
if 'olc' in sys.argv:                                          # ölçü: ızgara ile gerçek arazi arasındaki en büyük fark, yollar ve sahalar boyunca
    import random
    def b(x,y): a=min(max((x-X0)/D,0),NX-1.001);e=min(max((y-Y0)/D,0),NY-1.001);i,j=int(a),int(e);a-=i;e-=j;return (G[j][i]*(1-a)+G[j][i+1]*a)*(1-e)+(G[j+1][i]*(1-a)+G[j+1][i+1]*a)*e
    random.seed(1);f=[(h(x,y)-b(x,y),x,y) for x,y in((random.uniform(80,220),random.uniform(-100,200)) for _ in range(6000))];f.sort();print('gercek-izgara: en cok',f[-1],'%99',f[-60][0],'en az',f[0])
