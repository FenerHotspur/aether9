import bpy,sys,math,numpy as np
from mathutils import Vector
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Gelecek/';out=sys.argv[1];cam=eval(sys.argv[2]);look=eval(sys.argv[3]);lens=float(sys.argv[4]);ns=int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
img=lambda f,nc: (lambda i:(setattr(i,'alpha_mode','CHANNEL_PACKED'),setattr(i.colorspace_settings,'name','Non-Color' if nc else 'sRGB'),i)[-1])(bpy.data.images.load(K+f))
def usta(ad,boya=(1,1,1)):                                                         # oyundaki malzemenin aynısı: renk x eskitme x pişmiş ışık, üstüne hafif parlama
    m=bpy.data.materials.new(ad);m.use_nodes=True;t=m.node_tree;t.nodes.clear();A=t.nodes.new;ln=t.links.new;c=A('ShaderNodeOutputMaterial')
    def tex(f,uv,nc): i=A('ShaderNodeTexImage');i.image=img(f,nc);u=A('ShaderNodeUVMap');u.uv_map=uv;ln(u.outputs[0],i.inputs[0]);return i
    a=tex('T_FC_Ev.png','UV0',False);k=tex('T_FC_%s_Kir.png'%ad[:3].strip('_'),'UV1',True);l=tex('T_FC_%s_Isik.png'%ad[:3].strip('_'),'UV1',True);s=A('ShaderNodeSeparateColor');ln(k.outputs[0],s.inputs[0])
    def kar(fak,x,y,g,mod='MIX'):
        n=A('ShaderNodeMix');n.data_type='RGBA';n.blend_type=mod;q=A('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=g;ln(fak,q.inputs[0]);ln(q.outputs[0],n.inputs[0]);ln(x,n.inputs[6])
        if isinstance(y,tuple): n.inputs[7].default_value=(*y,1)
        else: ln(y,n.inputs[7])
        return n.outputs[2]
    r=a.outputs[0];yol=ad.startswith('Yol')
    if not yol and boya!=(1,1,1): n=A('ShaderNodeMix');n.data_type='RGBA';n.blend_type='MULTIPLY';n.inputs[0].default_value=1;ln(r,n.inputs[6]);n.inputs[7].default_value=(*boya,1);r=n.outputs[2]
    if yol: r=kar(s.outputs[0],r,(.030,.040,.018),.80);r=kar(k.outputs[1],r,(.62,.57,.50),.30,'MULTIPLY');r=kar(s.outputs[2],r,(.55,.56,.55),.42,'MULTIPLY');r=kar(s.outputs[1],r,(.55,.53,.49),.45)
    else: r=kar(s.outputs[2],r,(.42,.38,.31),.62,'MULTIPLY');r=kar(k.outputs[1],r,(.16,.115,.065),.55);r=kar(s.outputs[0],r,(.34,.30,.25),.70,'MULTIPLY');r=kar(s.outputs[1],r,(.62,.59,.53),.62)
    x=A('ShaderNodeVectorMath');x.operation='MULTIPLY';ln(l.outputs[0],x.inputs[0]);ln(l.outputs[0],x.inputs[1]);y=A('ShaderNodeVectorMath');y.operation='SCALE';y.inputs['Scale'].default_value=6.;ln(x.outputs[0],y.inputs[0]);z=A('ShaderNodeVectorMath');z.operation='MULTIPLY';ln(y.outputs[0],z.inputs[0]);ln(r,z.inputs[1])
    e=A('ShaderNodeEmission');ln(z.outputs[0],e.inputs[0]);g=A('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.22;mr=A('ShaderNodeMapRange');mr.inputs[1].default_value=.55;mr.inputs[2].default_value=.15;mr.inputs[3].default_value=0;mr.inputs[4].default_value=.22;ln(a.outputs[1],mr.inputs[0]);mx=A('ShaderNodeMixShader');ln(mr.outputs[0],mx.inputs[0]);ln(e.outputs[0],mx.inputs[1]);ln(g.outputs[0],mx.inputs[2]);ln(mx.outputs[0],c.inputs[0]);return m
O={}
for f in('Ev','Yol'):
    s=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=K+'SM_FC_%s_P.fbx'%f);o=[o for o in bpy.data.objects if o not in s][0];O[f]=o;m=usta(f)
    for q in o.material_slots: q.material=m
    if f=='Yol':
        for i in(-2,-1,1,2): c=o.copy();c.location.x+=i*24;sc.collection.objects.link(c)
for (x,y,rz,b) in((24.6,.4,0,(1.35,.98,.72)),(49,-.3,0,(1.2,1.12,1.2)),(-24,.2,0,(1.4,1.1,.9))):      # komşular: aynı ev, başka boya
    c=O['Ev'].copy();c.data=c.data.copy();c.location+=Vector((x,y,0));sc.collection.objects.link(c);m=usta('Ev_%d'%x,b)
    for q in c.material_slots: q.link='OBJECT';q.material=m
R=np.random.default_rng(5)
def mat(n,c,ro=.8,trans=0): 
    g=bpy.data.materials.new(n);g.use_nodes=True;t=g.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=ro
    if trans: d=t.nodes.new('ShaderNodeBsdfTranslucent');d.inputs[0].default_value=(c[0]*1.7,c[1]*1.5,c[2]*.8,1);x=t.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=trans;t.links.new(p.outputs[0],x.inputs[1]);t.links.new(d.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    return g
CM=[mat('c%d'%i,c,.6,.35) for i,c in enumerate(((.10,.20,.035),(.15,.25,.05),(.24,.26,.08),(.33,.28,.13)))]
yama=lambda x,y: .5+.28*math.sin(x*.71+1.3*math.sin(y*.53))+.22*math.sin(y*1.13+x*.37+2)
VV=[[] for _ in CM];FF=[[] for _ in CM]
def ot(x,y,h,k,z=-.16): a=R.uniform(0,6.28);w=.0042;c,s=math.cos(a),math.sin(a);l=R.normal(size=2)*h*.42;V=VV[k];b=len(V);V.extend([(x-c*w,y-s*w,z),(x+c*w,y+s*w,z),(x+l[0]*.5+c*w*.7,y+l[1]*.5+s*w*.7,z+h*.65),(x+l[0]*.5-c*w*.7,y+l[1]*.5-s*w*.7,z+h*.65),(x+l[0],y+l[1],z+h)]);FF[k].extend([(b,b+1,b+2,b+3),(b+3,b+2,b+4)])
Z=[(-12,-2.36,-6.6,-.05),(-1.04,3.3,-6.6,-.8),(3.3,4.16,-6.6,-1.2),(4.94,5.96,-6.6,-1.2),(6.74,12,-6.6,-1.2),(-12,3.8,-9.38,-8.1),(7.1,12,-9.38,-8.1),(-1.04,-.6,-1.1,-.05)]
for z in Z:
    n=int((z[1]-z[0])*(z[3]-z[2])*5200)
    for x,y in zip(R.uniform(z[0],z[1],n),R.uniform(z[2],z[3],n)):
        q=yama(x,y)+R.normal()*.16;k=0 if q<.45 else 1 if q<.86 else 2 if q<1.02 else 3;ot(x,y,R.uniform(.035,.075)*(1.15 if q<.4 else .85 if k<3 else .6),k)
for y0,yo in((-6.6,-1),(-8.1,1)):                                                  # kaldırıma taşan kenar otu ve derzlerdeki tutamlar
    for x in R.uniform(-12,12,9000): 
        if -2.4<x<-1.0 and y0>-7: continue
        ot(x,y0+yo*abs(R.normal())*.028,R.uniform(.05,.12),int(R.integers(0,3)),-.13)
for i in range(17):
    for _ in range(int(R.integers(20,190))): ot(-12+i*1.5+R.normal()*.008,-7.35+R.normal()*.28,R.uniform(.02,.055),int(R.integers(0,3)),-.125)
for _ in range(2600): ot(R.uniform(-7,-3.8),-.05-abs(R.normal())*.07,R.uniform(.08,.17),int(R.integers(0,3)))
for V,F,m in zip(VV,FF,CM): me=bpy.data.meshes.new('c');me.from_pydata(V,[],F);o=bpy.data.objects.new('c',me);sc.collection.objects.link(o);me.materials.append(m)
top=mat('t',(.060,.072,.026))
for z in Z: bpy.ops.mesh.primitive_plane_add(size=1,location=((z[0]+z[1])/2,(z[2]+z[3])/2,-.155));p=bpy.context.object;p.scale=(z[1]-z[0],z[3]-z[2],1);p.data.materials.append(top)
uz=mat('u',(.105,.155,.040))
for x0,x1,y0,y1 in((-80,-12,-6.6,60),(12,120,-6.6,60),(-12,12,-1.,60),(-80,-12,-9.38,-8.1),(12,120,-9.38,-8.1)): bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,(y0+y1)/2,-.16));p=bpy.context.object;p.scale=(x1-x0,y1-y0,1);p.data.materials.append(uz)
# yere düşmüş yaprak ve çiçeklikteki sardunya
yp=[mat('yp%d'%i,c,.7,.2) for i,c in enumerate(((.30,.17,.05),(.22,.10,.035),(.38,.27,.09)))]
for k,m in enumerate(yp):
    V=[];F=[]
    for _ in range(150): x=R.uniform(-12,12);y=-9.45+abs(R.normal())*.35 if R.random()<.45 else R.uniform(-9.3,-3);z=-.10 if -8.1<y<-6.6 else -.09 if y>-9.4 else -.26;a=R.uniform(0,6.28);l=R.uniform(.022,.045);c,s=math.cos(a)*l,math.sin(a)*l;b=len(V);V+= [(x-c,y-s,z),(x-s*.4,y+c*.4,z+.012),(x+c,y+s,z+.004),(x+s*.4,y-c*.4,z+.010)];F.append((b,b+1,b+2,b+3))
    me=bpy.data.meshes.new('l');me.from_pydata(V,[],F);o=bpy.data.objects.new('l',me);sc.collection.objects.link(o);me.materials.append(m)
ya=[mat('ya%d'%i,c,.45,.3) for i,c in enumerate(((.045,.115,.022),(.075,.165,.035)))];ci=[mat('cc%d'%i,c,.6,.3) for i,c in enumerate(((.72,.06,.05),(.80,.22,.20),(.85,.78,.66)))]
def bitki(cx,cy,cz,rx,rz,n,ml,sz,cicek=0):                                          # saplı, yaprakları dışa bakan küme
    for k,m in enumerate(ml):
        V=[];F=[]
        for _ in range(n//len(ml)): d=R.normal(size=3);d[2]=abs(d[2])*.9-.1;d/=np.linalg.norm(d);q=np.array((cx,cy,cz))+d*np.array((rx,rx*.85,rz))*(R.uniform(.45,1.05)**.6)*(1+.18*math.sin(d[0]*7+cx*9)+.14*math.sin(d[1]*9));t=np.cross(d,R.normal(size=3));t/=np.linalg.norm(t)+1e-6;u=d*.35+t*.6;s=sz*R.uniform(.6,1.25);w=np.cross(t,d)*.42*s;b=len(V);V+= [tuple(q-u*s),tuple(q-w),tuple(q+u*s),tuple(q+w)];F.append((b,b+1,b+2,b+3))
        me=bpy.data.meshes.new('b');me.from_pydata(V,[],F);o=bpy.data.objects.new('b',me);sc.collection.objects.link(o);me.materials.append(m)
for x in np.arange(-.12,2.9,.30): bitki(x,-.38,.36,.20,.30,420,ya,.034);bitki(x+R.uniform(-.05,.05),-.40,.44,.20,.27,46,[ci[int(R.integers(3))]],.030)
for x,s in((-6.5,.42),(-5.75,.50),(-4.95,.38),(-4.25,.46)): bitki(x,-.62,-.16,s,s*1.15,2600,ya,.036)
l=bpy.data.lights.new('s','SUN');l.energy=5.2;l.angle=.012;l.color=(1,.90,.74);L=bpy.data.objects.new('s',l);sc.collection.objects.link(L);L.rotation_euler=(math.radians(54),0,math.radians(-34))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];tc=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');E=cr.color_ramp.elements;E[0].position=0;E[0].color=(.80,.84,.86,1);E[1].position=.5;E[1].color=(.13,.32,.72,1);nt.links.new(tc.outputs['Generated'],sx.inputs[0]);nt.links.new(sx.outputs[2],cr.inputs[0])
n=nt.nodes.new('ShaderNodeTexNoise');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.2,2.2,6.5);nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],n.inputs['Vector']);n.inputs['Detail'].default_value=9;c2=nt.nodes.new('ShaderNodeValToRGB');c2.color_ramp.elements[0].position=.52;c2.color_ramp.elements[1].position=.72;mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';nt.links.new(n.outputs[0],c2.inputs[0]);nt.links.new(c2.outputs[0],mx.inputs[0]);nt.links.new(cr.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.93,.93,.92,1);nt.links.new(mx.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=1.
c=bpy.data.cameras.new('c');c.lens=lens;C=bpy.data.objects.new('c',c);sc.collection.objects.link(C);C.location=cam;C.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler();sc.camera=C
sc.render.engine='CYCLES';sc.cycles.samples=ns;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.resolution_x=1600;sc.render.resolution_y=900;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(sys.argv[6]) if len(sys.argv)>6 else 0.;sc.render.filepath=out;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93;bpy.ops.render.render(write_still=True)
