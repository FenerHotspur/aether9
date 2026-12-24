# Terk edilmiş Ay arabası (sahibin resmi: Alet/Arac/aether9_veh_lunar_rover_broken): sağlam modelden türetilir. python3 Tools/a9_kirik_mesh.py [önizleme.jpg]
import bpy,bmesh,math,random,sys,os
from mathutils import Vector,Matrix,noise
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Expedition/Modeller/';random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
def al(n):
    e=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+n+'.fbx');o=[q for q in bpy.data.objects if q not in e and q.type=='MESH'][0];o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
    for q in o.material_slots:                              # ikinci içe aktarma adlara .001 ekler
        a=q.material.name.split('.')[0];q.material=bpy.data.materials.get(a) or q.material
    return o
g=al('SM_EX_Arac_Govde');d=g.dimensions;print('govde',d[:]);OL=1. if d.x<20 else 100.     # metre ya da cm
m=[s.material.name.split('.')[0] if s.material else '' for s in g.material_slots];print(m)
b=bmesh.new();b.from_mesh(g.data);ix={n:i for i,n in enumerate(m)};sil=[]
sg=1 if max(v.co.x for v in b.verts)>-min(v.co.x for v in b.verts) else -1
for v in b.verts:
    p=v.co/OL;x=p.x
    if p.z>1.15 and x>1.05:                              # çanak ve direk: bükülmüş
        t=min(1,(p.z-1.15)/.5);p=Vector((1.36,.30,1.15))+Matrix.Rotation(-.75*t,3,'X')@Matrix.Rotation(.55*t,3,'Y')@(p-Vector((1.36,.30,1.15)));n=noise.noise(p*5)*.05*t;p.z+=n;p.y+=n
    if x>.55 and p.z<1.1: n=noise.noise_vector(p*4.2);p+=Vector(n)*.030
    p+=Vector(noise.noise_vector(p*2.1))*.010;v.co=p*OL
for f in b.faces:
    c=f.calc_center_median()/OL;n=m[f.material_index]
    if 'Kumas' in n and .55<c.z<1.35 and -.7<c.x<.25 and noise.noise(c*7+Vector((3,0,0)))>.02: sil.append(f)
    elif 'Tel' in n and c.z>1.3 and noise.noise(c*6)>.30: sil.append(f)
    elif 'Turuncu' in n and c.x>.6 and c.y>0 and noise.noise(c*9)>.38: sil.append(f)
    elif 'Folyo' in n and c.x>.7 and noise.noise(c*5+Vector((0,9,0)))>-.08 and 'EX_ArKoyu' in ix: f.material_index=ix['EX_ArKoyu']
bmesh.ops.delete(b,geom=sil,context='FACES');b.to_mesh(g.data);b.free();print('silinen',len(sil))
L=[g]
for k,(x,y) in enumerate(((1.14,.92),(1.14,-.92),(-1.14,.92),(-1.14,-.92))):
    w=al('SM_EX_Arac_Teker') if k==0 else w0.copy()
    if k==0: w0=w
    else: w.data=w0d.copy();bpy.context.scene.collection.objects.link(w)
    if k==0: w0d=w.data.copy()
    b=bmesh.new();b.from_mesh(w.data);s=[]
    for v in b.verts:
        p=v.co/OL
        if k==0:                                         # çökmüş tekerlek: altı yassı, örgüsü yırtık
            if p.z<-.13: p.z=-.13+(p.z+.13)*.28;p.y*=1.35;p.x*=1.06
            p+=Vector(noise.noise_vector(p*6))*.028
        elif k==2: p+=Vector(noise.noise_vector(p*5))*.012
        v.co=p*OL
    if k in(0,2):
        mw=[q.material.name if q.material else '' for q in w.material_slots]
        for f in b.faces:
            if 'Tel' in mw[f.material_index] and noise.noise(f.calc_center_median()/OL*7+Vector((k,0,0)))>.22: s.append(f)
        bmesh.ops.delete(b,geom=s,context='FACES')
    b.to_mesh(w.data);b.free();w.data.transform(Matrix.Translation(Vector((x,y,.41-(.12 if k==0 else 0)))*OL)@Matrix.Rotation({0:.42,1:.10}.get(k,0),4,'X')@Matrix.Rotation(k*1.1 if k else .3,4,'Y'));L.append(w)
bpy.ops.object.select_all(action='DESELECT')
for o in L: o.select_set(True)
bpy.context.view_layer.objects.active=g;bpy.ops.object.join();g.name=g.data.name='SM_EX_Arac_Kirik'
g.data.transform(Matrix.Translation(Vector((0,0,-.10))*OL)@Matrix.Rotation(-.085,4,'X')@Matrix.Rotation(.075,4,'Y'))
print('üçgen',sum(len(f.vertices)-2 for f in g.data.polygons),g.dimensions[:])
bpy.ops.object.select_all(action='DESELECT');g.select_set(True)
bpy.ops.export_scene.fbx(filepath=K+'SM_EX_Arac_Kirik.fbx',use_selection=True,mesh_smooth_type='FACE',add_leaf_bones=False,bake_anim=False)
if len(sys.argv)>1:
    R=dict(Alu=(.55,.55,.56),Krem=(.7,.67,.6),Turuncu=(.75,.25,.08),Koyu=(.03,.03,.03),Kumas=(.35,.32,.26),Folyo=(.7,.45,.12),Tel=(.4,.4,.4),Panel=(.6,.6,.58),Bant=(.5,.5,.48),Cam=(.1,.1,.12))
    for a in bpy.data.materials: a.use_nodes=True;q=a.node_tree.nodes.get('Principled BSDF');c=next((v for k,v in R.items() if k in a.name),(.5,.5,.5));q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=.6
    sc=bpy.context.scene;bpy.ops.mesh.primitive_plane_add(size=60*OL);bpy.ops.object.camera_add();cm=bpy.context.object;cm.location=Vector((4.2,-4.4,2.3))*OL;cm.rotation_euler=(Vector((0,0,.7))*OL-cm.location).to_track_quat('-Z','Y').to_euler();cm.data.lens=48;cm.data.clip_end=99999;sc.camera=cm;bpy.ops.object.light_add(type='SUN',rotation=(.9,.2,.6));bpy.context.object.data.energy=4;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.2,.2,.22,1)
    sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.render.resolution_x=1200;sc.render.resolution_y=750;sc.render.image_settings.file_format='JPEG';sc.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
