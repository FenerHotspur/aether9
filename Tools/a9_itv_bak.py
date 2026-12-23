import bpy, math, sys
from mathutils import Matrix, Vector
D='/home/claude/aether9/Kaynak_Varliklar/Itv/Modeller/'
bpy.ops.wm.read_factory_settings(use_empty=True)
P={}
for n in '1_Komuta 2_Yasam 3_Lab 4_Kilit 4_Kol 5_Kimya 6_Kafes 6_Ksenon 6_Kol 6_Itici 6_Isi 7_Panel 7_Uretec 8_Reaktor'.split():
    s=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=D+'SM_ITV_%s.fbx'%n); o=[x for x in bpy.data.objects if x not in s and x.type=='MESH'][0]; bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world=Matrix(); P[n]=o.data; bpy.data.objects.remove(o)
def koy(n,M=Matrix()): o=bpy.data.objects.new(n,P[n]); o.matrix_world=M; bpy.context.scene.collection.objects.link(o)
T=Matrix.Translation; R=Matrix.Rotation
for n in ('1_Komuta','2_Yasam','3_Lab','4_Kilit','4_Kol','5_Kimya','7_Uretec','8_Reaktor'): koy(n)
for i in range(11): koy('6_Kafes',T((-57-i*5,0,0)))
for i in range(4):
    a=math.pi/4+i*math.pi/2
    for x in (-59.5,-64.0): koy('6_Ksenon',T((x,3.55*math.cos(a),3.55*math.sin(a)))@R(a-math.pi/2,4,'X'))
for s in (1,-1):
    M=T((-69,0,0))@(R(math.pi,4,'X') if s<0 else Matrix()); koy('6_Kol',M)
    for i in range(5):
        for z in (-.6,.6): koy('6_Itici',M@T((-.30,11.5+i*.70,z))); koy('6_Isi',M@T((-.30,11.5+i*.70,z)))
for x,n in ((-107,3),(-97,5),(-87,7),(-77,8),(-67,9)):
    for s in (1,-1):
        for i in range(n): koy('7_Panel',(R(math.pi,4,'X') if s<0 else Matrix())@T((x,0,2.6+i*2.5)))
C={'IS_Dis':(.5,.49,.45,0,.5),'IS_DisBeyaz':(.6,.59,.56,0,.45),'IS_DisAlu':(.45,.45,.45,.9,.4),'IS_Alu':(.5,.5,.5,.9,.4),'IS_Folyo':(.62,.42,.14,1,.3),'IS_Koyu':(.03,.03,.03,0,.6),'IS_Turuncu':(.5,.15,.02,0,.5),'IS_Sari':(.6,.36,.03,0,.5),'IS_Radyator':(.10,.105,.115,0,.6),'IS_Pencere':(.02,.03,.04,0,.05),'IS_KumasDis':(.42,.38,.29,0,.9),'IS_Meme':(.10,.09,.085,.8,.4),'IS_Seramik':(.6,.55,.45,0,.7),'IS_Kalkan':(.16,.17,.17,.3,.6),'IS_Reaktor':(.2,.19,.18,.8,.45)}
for m in bpy.data.materials:
    c=C.get(m.name.split('.')[0]); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF') or m.node_tree.nodes[0]
    if c: b.inputs['Base Color'].default_value=(*c[:3],1); b.inputs['Metallic'].default_value=c[3]; b.inputs['Roughness'].default_value=c[4]
    if m.name.startswith('IS_Iyon'): b.inputs['Emission Color'].default_value=(.35,.45,1,1); b.inputs['Emission Strength'].default_value=6
    if m.name.startswith('IS_Isik'): b.inputs['Emission Color'].default_value=(1,.9,.7,1); b.inputs['Emission Strength'].default_value=5
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=False; s.render.resolution_x,s.render.resolution_y=1400,600
try: s.cycles.use_denoising=True
except: pass
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.022,.028,1)
L=bpy.data.lights.new('g','SUN'); L.energy=4.5; L.angle=.009; lo=bpy.data.objects.new('g',L); lo.rotation_euler=(math.radians(50),math.radians(18),math.radians(35)); s.collection.objects.link(lo)
s.view_settings.view_transform='AgX'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.clip_end=2000
def cek(ad,at,bak,f): cam.location=at; cam.rotation_euler=(Vector(bak)-Vector(at)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=f; s.render.filepath='/tmp/itv_%s.png'%ad; bpy.ops.render.render(write_still=True)
K=[('yan',(-62,-190,18),(-63,0,0),50),('on',(26,-34,14),(-40,0,0),32),('orta',(-38,-26,14),(-60,0,0),28),('arka',(-150,-38,20),(-90,0,0),30)]
for k in K:
    if len(sys.argv)<2 or k[0] in sys.argv[1:]: cek(*k)
