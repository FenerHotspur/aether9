# Motor havuzunun benzin pompası: 1950'lerin saat yüzlü pompası, beton ada -> Paket/Dis/SM_DV_{Pompa,Tabanca,Hortum,PompaIbre}.fbx + T_DV_Pompa.png.   python3 Tools/a9_dv_pompa.py [bak]
# Eksen: +X ön (yola bakar), sıfır adanın üstü. Kadranın göbeği (0,235; 0; 1,335), büyük ibrenin bir turu 10 galon. Tabancanın yuvası (0; -0,26; 1,02). Hortum: X boyunca 1 m, yarıçap 1,6 cm.
import sys
BAK='bak' in sys.argv;k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("S_=4096","S_=1024").replace("Paket/Atesleme/","Paket/Dis/"))
S_=1024;Y.clear();A=np.zeros((S_,S_,4),'uint8');A[:]=(60,60,60,150)
def kad(d,e,k):
    d.ellipse([4,4,395,395],fill=(224,220,200),outline=(40,40,40),width=5)
    for i in range(100):
        a=2*math.pi*i/100;r=150 if i%10==0 else 166 if i%5==0 else 172;d.line([(200+r*math.sin(a),200-r*math.cos(a)),(200+182*math.sin(a),200-182*math.cos(a))],fill=(30,30,30),width=5 if i%10==0 else 2)
    for i in range(10): a=2*math.pi*i/10;d.text((200+124*math.sin(a),200-124*math.cos(a)),str(i or 10),font=Fk(38),fill=(30,30,30),anchor='mm')
    d.text((200,268),'GALLONS',font=Fk(22),fill=(150,40,28),anchor='mm');d.text((200,136),'MOTOR POOL',font=Fk(16),fill=(60,60,60),anchor='mm')
cizim('kadran',0,0,400,400,(150,44,32),kad,90)
def on(d,e,k):
    d.rectangle([12,12,287,387],outline=(226,222,206),width=5);d.text((150,80),'REGULAR',font=Fk(44),fill=(232,228,212),anchor='mm');d.text((150,140),'STOP ENGINE',font=Fk(26),fill=(236,200,90),anchor='mm');d.text((150,176),'NO SMOKING',font=Fk(26),fill=(236,200,90),anchor='mm')
    d.rectangle([40,230,260,340],fill=(214,206,178));[d.text((150,h),s,font=Fk(b),fill=(50,44,36),anchor='mm') for s,h,b in(('SIGN FOR IT',254,22),('BILL COUNTS.',286,18),('BILL ALWAYS COUNTS.',314,15))]
cizim('on',404,0,300,400,(150,44,32),on,100)
cizim('sise',708,0,160,160,(222,214,190),lambda d,e,k:(d.text((80,62),'CH',font=Fk(64),fill=(150,44,32),anchor='mm'),d.text((80,120),'MOTOR',font=Fk(26),fill=(60,60,60),anchor='mm')),60)
for i,(ad,c,p,as_) in enumerate((('govde',(150,44,32),95,.35),('krem',(222,214,190),100,.2),('krom',(196,198,196),70,0),('siyah',(28,28,29),160,0),('beton',(156,152,144),215,.2),('sari',(212,160,34),140,.4),('cam',(150,170,172),60,0),('pirinc',(170,128,58),90,0))): koy(ad,c,(i%4)*254,404+(i//4)*254,250,250,p,as_,.05,None)
cv2.imwrite(K+'T_DV_Pompa.png',A)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/S_,(y+k+min(max(b,0),1)*(h-2*k))/S_)
def yaz(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('DV_Pompa'))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.005)
    for e_ in b.edges: e_.smooth=len(e_.link_faces)==2 and e_.calc_face_angle(0)<math.radians(38)
    for f in b.faces: f.smooth=True
    b.to_mesh(me);b.free();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/%s.blend'%ad)
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,sum(len(f)-2 for f in F));V.clear();F.clear();U.clear()
res=lambda ad,p:q(p,[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
ku((0,0,-.06),(1.05,2.7,.14),'beton');[tor((0,s*1.12,0),(0,0,1),[(0,.075),(.92,.075),(.98,.05)],'sari',14) for s in(1,-1)]
ku((0,0,.56),(.42,.56,1.08),'govde');ku((0,0,.03),(.46,.60,.06),'siyah');ku((0,0,1.11),(.44,.58,.03),'krom');res('on',[(.213,-.24,.14),(.213,.24,.14),(.213,.24,.98),(.213,-.24,.98)])
tor((-.215,0,1.335),(1,0,0),[(0,.0),(0,.285),(.43,.285),(.445,.27),(.445,.235,'krom'),(.436,.225,'krom')],'krem',36)
n=36
for s,x in((1,.226),): [q([(x,0,1.335),(x,.225*math.sin(a),1.335+.225*math.cos(a)),(x,.225*math.sin(b),1.335+.225*math.cos(b)),(x,0,1.335)][:3][::-1],[bol('kadran',.5+.49*u,.5-.49*v) for u,v in((0,0),(math.sin(a),math.cos(a)),(math.sin(b),math.cos(b)))][::-1]) for a,b in((2*math.pi*i/n,2*math.pi*(i+1)/n) for i in range(n))]
tor((.226,0,1.335),(1,0,0),[(0,.018),(.012,.016),(.014,.008)],'krom',12);ku((0,0,1.64),(.16,.16,.05),'krom')
tor((-.045,0,1.85),(1,0,0),[(0,.0),(0,.155),(.02,.185),(.045,.195),(.07,.185),(.09,.155),(.09,.0)],'krem',30)
for s,x in((1,.0465),(-1,-.0465)): res('sise',[(x,-s*.115,1.735),(x,s*.115,1.735),(x,s*.115,1.965),(x,-s*.115,1.965)])
ku((0,-.30,1.02),(.10,.05,.16),'krom');ku((0,.30,.62),(.12,.05,.12),'krom');boru([(0,-.24,.32),(.02,-.36,.30),(.06,-.46,.14),(.10,-.50,.03),(.16,-.42,.02),(.20,-.30,.10)],.016,'siyah',8)
yaz('SM_DV_Pompa')
boru([(-.12,0,-.10),(-.06,0,-.02),(.02,0,.0)],.020,'krom',10);ku((-.01,0,.0),(.12,.034,.045),'krom');boru([(.04,0,0),(.12,0,.0),(.19,0,-.03),(.235,0,-.075)],.0105,'pirinc',10);boru([(-.10,0,-.115),(-.03,0,-.09),(.035,0,-.03)],.006,'siyah',6);yaz('SM_DV_Tabanca')
boru([(i/4.,0,0) for i in range(5)],.016,'siyah',8);yaz('SM_DV_Hortum')
q([(0,-.007,-.045),(0,.007,-.045),(0,.0028,.186),(0,-.0028,.186)],[bol('siyah',.5,.5)]*4);tor((-.001,0,0),(1,0,0),[(0,.016),(.003,.012)],'siyah',12);yaz('SM_DV_PompaIbre')
if BAK:
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;im=bpy.data.images.load(K+'T_DV_Pompa.png');im.alpha_mode='CHANNEL_PACKED';m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;x=t.nodes.new('ShaderNodeTexImage');x.image=im;b=t.nodes['Principled BSDF'];t.links.new(x.outputs[0],b.inputs[0]);t.links.new(x.outputs[1],b.inputs['Roughness'])
    for ad,loc,r in(('SM_DV_Pompa',(0,0,0),(0,0,0)),('SM_DV_Tabanca',(.02,-.34,1.06),(0,math.radians(60),math.radians(-90)))):
        with bpy.data.libraries.load('/tmp/t/%s.blend'%ad) as (a,c): c.objects=[ad]
        o=c.objects[0];sc.collection.objects.link(o);o.scale=(.01,)*3;o.location=loc;o.rotation_euler=r;o.data.materials.clear();o.data.materials.append(m)
    l=bpy.data.lights.new('s','SUN');l.energy=3.2;w=bpy.data.objects.new('s',l);sc.collection.objects.link(w);w.rotation_euler=(math.radians(50),0,math.radians(120));sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;N_=sc.world.node_tree.nodes['Background'].inputs;N_[0].default_value=(.5,.62,.85,1);N_[1].default_value=.7
    c=bpy.data.cameras.new('c');c.lens=40;w=bpy.data.objects.new('c',c);sc.collection.objects.link(w);sc.camera=w;w.location=(2.9,-1.7,1.6);w.rotation_euler=(Vector((0,0,.95))-w.location).to_track_quat('-Z','Y').to_euler();sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.render.resolution_x=760;sc.render.resolution_y=900;sc.view_settings.view_transform='Standard';sc.render.filepath='/tmp/pompa.png';bpy.ops.render.render(write_still=True)
