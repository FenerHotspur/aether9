# SILO-4'teki araçların örtüleri: gerçek iniş aracı ve kapsül modelinin üstüne düşen bez, Blender kumaş hesabıyla -> Paket/Silo/ortu.json.  python3 Tools/a9_sl_ortu.py
import bpy,math,json,numpy as np
from mathutils import Vector
R='/home/claude/aether9/Kaynak_Varliklar/';K=R+'Paket/Silo/';TZ=1.15;YER=dict(LM=((-1.8,4.0),200.),CM=((-1.8,-5.2),0.))    # oyunla aynı yerler
def al(fs,ad):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in fs: bpy.ops.import_scene.fbx(filepath=R+f)
    o=[o for o in bpy.data.objects if o.type=='MESH'];bpy.context.view_layer.update()
    for x in o: x.data.transform(x.matrix_world);x.parent=None;x.matrix_world.identity()
    bpy.ops.object.select_all(action='DESELECT');[x.select_set(True) for x in o];bpy.context.view_layer.objects.active=o[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active
    z=min(v.co.z for v in o.data.vertices);(x,y),a=YER[ad];a=math.radians(a);c,s=math.cos(a),math.sin(a)
    for v in o.data.vertices: p=v.co.copy();v.co=(x+p.x*c-p.y*s,y+p.x*s+p.y*c,TZ+p.z-z)
    m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,9000/len(o.data.polygons));bpy.ops.object.modifier_apply(modifier='d');return o
def ort(o,mer,boy,yuk,don,n,kare=70,kes=None):
    o.modifiers.new('c','COLLISION');o.collision.thickness_outer=.03;o.collision.cloth_friction=28;bpy.ops.mesh.primitive_grid_add(x_subdivisions=n,y_subdivisions=int(n*boy[1]/boy[0]),size=1,location=(0,0,0));b=bpy.context.object;c,s=math.cos(don),math.sin(don);uv=[]
    for v in b.data.vertices: x,y=v.co.x*boy[0],v.co.y*boy[1];uv.append((x,y));v.co=(mer[0]+x*c-y*s,mer[1]+x*s+y*c,yuk+.25*math.sin(x*1.3)*math.sin(y*1.1))
    m=b.modifiers.new('k','CLOTH');k=m.settings;k.quality=7;k.mass=.5;k.tension_stiffness=18;k.compression_stiffness=18;k.bending_stiffness=.35;k.air_damping=2.;m.collision_settings.distance_min=.02;m.collision_settings.use_self_collision=False;m.point_cache.frame_end=kare+1;sc=bpy.context.scene;sc.frame_end=kare+1
    for f in range(1,kare+1): sc.frame_set(f)
    e=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();P=[(round(v.co.x,3),round(v.co.y,3),round(max(v.co.z,TZ+.02),3),round(uv[i][0],3),round(uv[i][1],3)) for i,v in enumerate(e.vertices)];return P,[tuple(p.vertices) for p in e.polygons]
B='Blender/Aether9_Dis/UE_M2/SM_A9_LM_';D={}
o=al([B+p+'.fbx' for p in('Govde','Bacak_On','Bacak_Arka','Bacak_Sol','Bacak_Sag')],'LM');zt=max(v.co.z for v in o.data.vertices);D['LM']=ort(o,(-2.3,4.9),(6.4,5.2),zt+.35,.5,52);print('LM üst',zt,'örtü',min(p[2] for p in D['LM'][0]))
o=al(['EarthReturn/Modeller/SM_ER_Kapsul.fbx'],'CM');zt=max(v.co.z for v in o.data.vertices);D['CM']=ort(o,(-1.65,-5.35),(4.4,4.0),zt+.3,.35,44);print('CM üst',zt,'örtü',min(p[2] for p in D['CM'][0]))
json.dump(D,open(K+'ortu.json','w'))
