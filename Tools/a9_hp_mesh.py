# Basınç kapısı (sahibin yaşam alanı paketi, 03 numaralı resim) -> SM_HP_Kapi (kanat 186x242x10 cm, iki yüzü de aynı) ve SM_HP_Cark (elle dönen çark) + T_HP_Kapi.png
# Eksen: +-X yüzler, Z yukarı, pivot taban ortası (SM_MB_Kapak ile aynı yer). Çarkın pivotu kendi ortasıdır, dönme ekseni X.   python3 Tools/a9_hp_mesh.py
import bpy,cv2,math,numpy as np
from mathutils import Matrix,Vector
R0='/home/claude/aether9/Kaynak_Varliklar/';P=R0+'Paket/Habitat/'
a=cv2.imread(R0+'Paketler_2412/habitat/asil/buyuk/03_hava_kilidi.jpg');MX,MY,RR=1252,734,449;K=90./RR                  # cm/piksel: sarı-siyah halkanın dışı 180 cm
w,h=int(round(186/K)),int(round(242/K));BX=1236;x0=int(BX-w/2);y0=int(MY-121/K)
t=a[y0:y0+h,x0:x0+w].copy();cy=MY-y0;cx=MX-x0
# alt şerit resimde döşemedir: üst şeridin aynası konur
alt=int(cy+RR+6);yy,xx=np.mgrid[0:h,0:w];d=np.hypot(xx-cx,yy-cy);ay=t[::-1].copy();dis=(d>RR+3)&(yy>cy+120);m=cv2.GaussianBlur(dis.astype('f'),(0,0),2)[...,None];g=int(2*cy)-yy;g=np.clip(g,0,h-1);t=(t*(1-m)+t[g,xx]*m).astype('uint8')
# resimdeki çark silinir (gerçek çark önünde döner): yerine kapının kendi sacı, halka halka
cw=(1234-x0,737-y0);dw=np.hypot(xx-cw[0],yy-cw[1]);sac=np.median(t[(dw>150)&(dw<162)],0);rg=np.random.RandomState(3);n=cv2.resize(rg.rand(40,40).astype('f'),(w,h),interpolation=2)+.5*cv2.resize(rg.rand(260,200).astype('f'),(w,h),interpolation=2)
ic=sac*(.80+.16*n)[...,None]*(1-.25*np.exp(-((dw-92)/5.)**2)-.35*np.exp(-((dw-40)/4.)**2))[...,None];m=cv2.GaussianBlur((dw<148).astype('f'),(0,0),3)[...,None];t=np.clip(t*(1-m)+ic*m,0,255).astype('uint8')

# halkanın dışında resimde yan panonun yazıları ve hortumlar kesiliyor: köşeler düz sac olur, ek yerleri ve perçinleriyle
kose=np.clip(np.median(t[(d>RR+8)&(np.abs(xx-cx)<200)],0)*(1.16+.16*n)[...,None],0,255)
for f_ in(45,135,225,315):
    c_,s_=math.cos(math.radians(f_)),math.sin(math.radians(f_));u=(xx-cx)*c_+(yy-cy)*s_;v_=-(xx-cx)*s_+(yy-cy)*c_
    for q in(-210,210): kose*=(1-.45*np.exp(-((v_-q)/2.2)**2)*(u>0))[...,None]
kose=kose.astype('uint8').copy()
for x_ in(26,w-26):
    for y_ in range(40,h-20,95):
        if math.hypot(x_-cx,y_-cy)>RR+18: cv2.circle(kose,(x_+1,y_+2),8,(70,74,78),-1,cv2.LINE_AA);cv2.circle(kose,(x_,y_),7,(150,156,160),-1,cv2.LINE_AA);cv2.circle(kose,(x_-2,y_-2),3,(196,202,206),-1,cv2.LINE_AA)
m=cv2.GaussianBlur((d>RR+4).astype('f'),(0,0),1.5)[...,None];t=np.clip(t*(1-m)+kose*m,0,255).astype('uint8')
T=cv2.resize(t,(1024,1024),interpolation=cv2.INTER_AREA);cv2.imwrite(P+'T_HP_Kapi.png',T)
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n):
    q=bpy.data.materials.get(n)
    if q: return q
    q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.55
    if n=='HP_Kapi': x=q.node_tree.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(P+'T_HP_Kapi.png');q.node_tree.links.new(x.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(.45,.46,.47,1);b.inputs['Metallic'].default_value=1.
    return q
L=[]
def koy(o,m,M,pah=0.):
    if pah: b=o.modifiers.new('b','BEVEL');b.width=pah;b.segments=2;b.limit_method='ANGLE';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='b')
    o.data.transform(M);o.data.materials.append(mat(m));L.append(o);return o
def kutu(x,y,z,sx,sy,sz,m='HP_Kapi',pah=.5,rot=0.): bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.data.transform(Matrix.Diagonal((sx,sy,sz,1)));return koy(o,m,Matrix.Translation((x,0,0))@Matrix.Translation((0,y,z))@Matrix.Rotation(rot,4,'X'),pah)
def sil(x,y,z,r,h,m='HP_Kapi',n=64,pah=.4): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=n);o=bpy.context.object;return koy(o,m,Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'Y'),pah)
def halka(x,y,z,R,r,m,n=64,k=12): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=n,minor_segments=k);return koy(bpy.context.object,m,Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'Y'))
ZC=121.;YC=0.;OF=(MX-BX)*K                                      # kanat merkezi; resimde kapı ortadan biraz soldadır
kutu(0,0,ZC,7.,186,242,pah=.8)
for s in(-1,1):
    yk=lambda y:y*s                                       # her yüz kendi önünden bakınca resimdeki gibi
    halka(s*3.6,yk(OF),ZC,78.5,2.2,'HP_Kapi',72,10);sil(s*4.2,yk(YC),ZC,64,3.4,n=72,pah=1.)
    sil(s*6.2,yk(YC),ZC,31,1.4,n=56);sil(s*7.6,yk(YC),ZC,6.5,3.2,'HP_Celik',32)
    for i in range(8):
        f=math.radians(22.5+45*i);kutu(s*6.3,yk(YC+math.cos(f)*47),ZC+math.sin(f)*47,1.8,29,4.2,rot=(f if s>0 else math.pi-f),pah=.7)
    for y,z in((-57,59),(58,59),(-57,-60),(58,-60)): kutu(s*5.4,yk(y+OF),ZC+z,4.,14,14,rot=math.radians(45),pah=1.);sil(s*8.,yk(y+OF),ZC+z,2.6,2.4,'HP_Celik',24)
    for z in(29,-27): kutu(s*6.6,yk(-54+OF),ZC+z,4.4,36,11,pah=1.2)
    ty=yk((1488-BX)*K);[kutu(s*7.4,ty,ZC+z,5.6,2.2,2.6,'HP_Celik',.4) for z in(14,-17)];bpy.ops.mesh.primitive_cylinder_add(radius=1.1,depth=33,vertices=16);koy(bpy.context.object,'HP_Celik',Matrix.Translation((s*9.8,ty,ZC-1.5)))
def birlestir(ad,uv):
    global L
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in L];bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name=ad;me=o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    l=me.uv_layers.new(name='u')
    for p in me.polygons:
        s=1 if p.center.x>0 else -1;p.use_smooth=True
        for i in p.loop_indices: v=me.vertices[me.loops[i].vertex_index].co;l.data[i].uv=(.5+s*v.y/186*.998,v.z/242*.998+.001) if uv else (v.y/60,v.z/60)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_auto_smooth(angle=math.radians(38)) if hasattr(bpy.ops.object,'shade_auto_smooth') else None
    [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)];print(ad,sum(len(p.vertices)-2 for p in me.polygons),'üçgen',[round(v,1) for v in o.dimensions]);L=[];return o
A=birlestir('SM_HP_Kapi',True)
for s in(-1,1):
    halka(s*14,0,0,27,1.5,'HP_Celik',72,12);sil(s*13,0,0,5.6,5.,'HP_Celik',32,.8);sil(s*16.2,0,0,2.4,1.6,'HP_Celik',6,.2)
    for i in range(6): f=math.radians(60*i+30);kutu(s*13.6,math.cos(f)*15.6,math.sin(f)*15.6,1.5,22.5,2.6,'HP_Celik',.6,f)
sil(0,0,0,2.2,28,'HP_Celik',20)
B=birlestir('SM_HP_Cark',False)
for o in(A,B): bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=P+o.name+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
sc=bpy.context.scene;B.location=(0,0,ZC)
cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);sc.collection.objects.link(c);sc.camera=c;cd.clip_end=5000;bak=lambda o,z:setattr(o,'rotation_euler',(Vector(z)-o.location).to_track_quat('-Z','Y').to_euler())
for lo,e in(((260,-160,300),7e5),((-260,160,300),7e5)): l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=90;x=bpy.data.objects.new('l',l);x.location=lo;sc.collection.objects.link(x);bak(x,(0,0,120))
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.3,.31,.32,1)
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=560,640;sc.view_settings.view_transform='Standard';J=[]
for i,lo in enumerate(((420,0,125),(270,190,150),(-420,0,125))): c.location=lo;cd.lens=52;bak(c,(0,0,121));sc.render.filepath='/tmp/hp%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/hp%d.png'%i))
cv2.imwrite('/tmp/hp.jpg',cv2.hconcat(J))
