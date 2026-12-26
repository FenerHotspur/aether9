# Park önizlemesi (Blender, model doğruluğu için; oyun görüntüsü değildir).  python3 Tools/a9_pk_onizle.py
import bpy,math,sys
from mathutils import Vector
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Kasaba/';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mt(n,maske):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+n+'.png');x.image.alpha_mode='CHANNEL_PACKED';t.links.new(x.outputs[0],p.inputs[0]);p.inputs['Roughness'].default_value=.8;p.inputs['Specular IOR Level'].default_value=.1
    g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN' if maske else 'LESS_THAN';g.inputs[1].default_value=.35 if maske else .15;t.links.new(x.outputs[1],g.inputs[0])
    if maske: t.links.new(g.outputs[0],p.inputs['Alpha'])
    else: t.links.new(x.outputs[0],p.inputs['Emission Color']);h=t.nodes.new('ShaderNodeMath');h.operation='MULTIPLY';h.inputs[1].default_value=9.;t.links.new(g.outputs[0],h.inputs[0]);t.links.new(h.outputs[0],p.inputs['Emission Strength'])
    return m
MP,MB=mt('T_KB_Park',0),mt('T_KB_Bitki',1);D={}
def al(n,m):
    bpy.ops.import_scene.fbx(filepath=K+n+'.fbx');o=bpy.context.selected_objects[0];o.data.materials.clear();o.data.materials.append(m);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
P=al('SM_KB_Park',MP);bb=[tuple(round(v,1) for v in f(zip(*[tuple(q) for q in P.bound_box])) ) if 0 else None for f in()];print('boyut',P.dimensions)
AG=[('Mese0',111.8,20.5),('Mese0',136.2,17.2),('Mese0',121.6,34.6),('Mese0',143.6,20.8),('Mese1',134.2,37.2),('Mese1',113.2,37.),('Cinar',143.8,43.6),('Cinar',153.6,36.),('Mese1',127,24.5),('Ortanca',119.3,28.2),('Ortanca',120.3,29.6),('Kutucali',133.4,30.5),('Kutucali',135.9,30.9),('Egrelti',124.2,15.2),('Egrelti',125.4,16.5),('Ot',141.6,33.)]
for i,(n,x,y) in enumerate(AG):
    if n not in D: D[n]=al('SM_KB_'+n,MB);o=D[n]
    else: o=D[n].copy();sc.collection.objects.link(o)
    o.location=(x,y,0);o.rotation_euler[2]=i*1.9
gz=bpy.data.meshes.new('z');gz.from_pydata([(60,-20,-.03),(200,-20,-.03),(200,120,-.03),(60,120,-.03)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.04,.075,.018,1);gz.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',gz))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.30,.42,.80,1);b.inputs[1].default_value=.55;l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=1.1;l.data.color=(1,.6,.35);l.rotation_euler=(1.25,.0,-.9);sc.collection.objects.link(l)
c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.cycles.transparent_max_bounces=20;sc.cycles.max_bounces=3;sc.render.resolution_x=1200;sc.render.resolution_y=675;sc.render.image_settings.file_format='JPEG';c.angle=math.radians(74);sc.view_settings.exposure=.9
for i,(y0,b0) in enumerate((((117.3,11.5,1.7),(128,26,2.2)),((139.5,28.4,1.7),(125,22,1.9)))): q.location=y0;q.rotation_euler=(Vector(b0)-q.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/park%d.jpg'%i;bpy.ops.render.render(write_still=True)
