# ITV-01 mürettebat bölümü: AIRLOCK/HATCH 03 kapısının arkası. Sahibin eşyalarıyla kurulur; ışığı Cycles'ta pişer, köşede taşınır (UV1.x = karekök ışık/4, UV1.y = 1 - sıcaklık).
# python3 Tools/a9_oda_mesh.py [önizleme.jpg]     cm; +X kapı (geminin önü), oda x -220..220, y +-240, z +-140. Blender y'si Unreal'da tersine döner.
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_arg=sys.argv[1] if len(sys.argv)>1 else ''
import io,contextlib
def al(ad,bas,son):                                      # öteki dosyaların modellerini kur, dışa aktarmadan
    k=open(_d+'/'+ad,encoding='utf-8').read();return k.split(bas,1)[1].split(son)[0] if bas else k.split(son)[0]
exec(al('a9_alet3_mesh.py','','_t=_s.split'))            # Dolap, Yemek, Bitki, Medikal, Sandik
# --- uyku kabini: önü -X, 205 x 130 x 85
def kabin():
    m=M();W,H,F=205.,130.,(0,0,900,570);on=lambda p,n=None:((1.5+(p.y/W+.5)*897)/1024,1-(1.5+(1-p.z/H)*567)/1024)
    def kose(u0,u1,v0,v1,r,X,n=6):
        P=[]
        for cx,cy,a0 in((u1-r,v0+r,-90),(u1-r,v1-r,0),(u0+r,v1-r,90),(u0+r,v0+r,180)):
            for i in range(n+1): t=math.radians(a0+90*i/n);P.append((X,((cx+r*math.cos(t))/900-.5)*W,(1-(cy+r*math.sin(t))/570)*H))
        return P
    L=[kose(1,899,1,569,16,-36),kose(1,899,1,569,16,-42),kose(44,856,34,536,30,-42),kose(48,852,38,532,28,-40),kose(80,812,72,474,52,-40),kose(86,806,78,468,48,-30)]
    b=bmesh.new();G=[[b.verts.new(p) for p in l] for l in L]
    for a,c in zip(G,G[1:]):
        for k in range(len(a)): b.faces.new((a[k],a[(k+1)%len(a)],c[(k+1)%len(a)],c[k]))
    b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);q=sum(f.normal.x*f.calc_area() for f in b.faces)
    if q>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
    m.ekle(b,on);y0,y1,z0,z1=-84.,82.,21.,113.
    ic=lambda R,f:(lambda p,n:(lambda u,v:((R[0]+2+u*(R[2]-4))/1024,1-(R[1]+2+(1-v)*(R[3]-4))/1024))(*f(p)))
    K_=(0,575,170,190);tk=lambda a:abs((a%2)-1)
    levha(m,[(40,y0,z0),(40,y1,z0),(40,y1,z1),(40,y0,z1)],ic((0,640,130,125),lambda p:(tk(p.y/52),tk(p.z/46))))
    for y,R in((y0,(0,640,130,125)),(y1,(255,575,260,190))):
        b=bmesh.new();b.faces.new([b.verts.new(p) for p in((-31,y,z0),(40,y,z0),(40,y,z1),(-31,y,z1))]);b.normal_update()
        if b.faces[:][0].normal.y*y>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
        m.ekle(b,ic(R,lambda p:((40-p.x)/71 if y<0 else (40-p.x)/71,(p.z-z0)/92)))
    for z,s in((z0,1),(z1,-1)):
        b=bmesh.new();b.faces.new([b.verts.new(p) for p in((-31,y0,z),(40,y0,z),(40,y1,z),(-31,y1,z))]);b.normal_update()
        if b.faces[:][0].normal.z*s<0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
        m.ekle(b,ic((0,640,130,125),lambda p:(tk(p.y/52),tk(p.x/46))))
    m.kutu(-29,39,-82,80,22,33,3.,{},3)                  # şilte
    b=bmesh.new();bmesh.ops.create_grid(b,x_segments=14,y_segments=30,size=1.)      # tulum
    for v in b.verts: a,c=v.co.x,v.co.y;v.co=Vector((4+a*30,-2+c*76,33+9*(1-abs(a)**3.5)*(1-abs(c)**10)+.9*math.sin(a*8)*math.sin(c*23)))
    for f in b.faces: f.smooth=True
    b.normal_update();m.ekle(b,ic((0,770,600,190),lambda p:((p.y+78)/152,(p.x+26)/60)))
    b=bmesh.new();N=44;R0=[[b.verts.new((-27.5+2.2*math.sin(i*1.35),y0+3+i*60/N,z)) for i in range(N+1)] for z in(48,111)]                                # perde
    for i in range(N): b.faces.new((R0[0][i],R0[0][i+1],R0[1][i+1],R0[1][i])).smooth=True
    b.normal_update();[f.normal_flip() for f in b.faces if f.normal.x>0];m.ekle(b,ic((520,575,250,190),lambda p:((p.y-y0-3)/60,(p.z-48)/63)))
    m.yol([(-28,y0,112),(-28,y1,112)],.6,CELIK,8)
    m.yol([(38,30,86),(32,30,92),(24,28,95),(16,25,92),(12,23,86)],.7,PIRINC,8);m.sil((12.5,23.2,87),(9.5,22,80),1.2,4.2,PIRINC,16)
    y_=lambda u,v:((u/900-.5)*W,(1-v/570)*H)
    for u,v0,v1 in((52,170,410),(845,170,410)): a,zu=y_(u,v0);_,zd=y_(u,v1);m.yol([(-42,a,zu),(-46.5,a,zu),(-48,a,zu-3),(-48,a,zd+3),(-46.5,a,zd),(-42,a,zd)],1.25,CELIK,10)
    a,z=y_(160,503);c,_=y_(745,503);m.yol([(-42,a,z),(-46.5,a,z),(-48,a+3,z),(-48,c-3,z),(-46.5,c,z),(-42,c,z)],1.25,CELIK,10)
    DY=dict(rk=KREM)
    for y in(-90,88): m.kutu(-36,42,y,y+2,14,120,.6,DY,1)
    for z in(12,118): m.kutu(-36,42,-90,90,z,z+2,.6,DY,1)
    m.kutu(40.6,42,-90,90,14,120,.3,DY,1)
    return m.yaz('Yatak')
ym=kabin()
# --- masa, üç tabure (zemin z=0)
m=M();dv=m.renk(KREM);m.sil((0,0,0),(0,0,1.2),24,None,KREM,8);m.kutu(-7,7,-7,7,1,70,.8,{},2)
for k in range(4): t=k*math.pi/2+math.pi/4;m.sil((8*math.cos(t),8*math.sin(t),6),(18*math.cos(t),18*math.sin(t),1.5),2.0,1.4,KREM,6)
m.sil((0,0,70),(0,0,73),52,None,CELIK,48);m.sil((0,0,73),(0,0,73.3),51.4,None,CELIK,48,uv=lambda p,n:((300+p.y/51.4*268)/1024,1-(292-p.x/51.4*268)/1024));m.sil((0,0,69),(0,0,70),12,None,KREM,8)
for k in range(3):
    t=k*2*math.pi/3+.35;d=Vector((math.cos(t),math.sin(t),0))
    m.sil(Vector((0,0,38))+d*7,Vector((0,0,38))+d*62,2.6,2.0,KREM,8);m.sil(Vector((0,0,27))+d*7,Vector((0,0,35))+d*60,1.8,1.6,KREM,8);c=d*64
    m.sil(c+Vector((0,0,33)),c+Vector((0,0,44)),3.2,None,KREM,12);m.sil(c+Vector((0,0,43)),c+Vector((0,0,44.4)),16,None,CELIK,28)
    donuk(m,c.x,c.y,[(17,44.4),(17.6,46),(17.8,49),(17,51.2),(14,52.6),(8,53),(.05,53.1)],lambda u,v:((615+280*u)/1024,1-(20+(1-v)*250)/1024))
O.append(m.yaz('Masa'))
# --- tutamaklı pano, önü -X
m=M();W,H,F=110.,76.,(0,0,900,620);on=lambda p,n=None:((1.5+(p.y/W+.5)*897)/1024,1-(1.5+(.5-p.z/H)*617)/1024);m.kutu(-1.2,1.2,-W/2,W/2,-H/2,H/2,.5,dict(on=F),1);u_=lambda u,v:((u/900-.5)*W,(.5-v/620)*H)
def tup(P):
    n0=len(m.b.faces);m.yol(P,1.75,CELIK,10);m.b.faces.ensure_lookup_table()
    for f in m.b.faces[n0:]:
        for l in f.loops: l[m.uv].uv=on(l.vert.co)
for u in(92,342): a,z0=u_(u-14,92);b0,z1=u_(u,130);_,z2=u_(u,470);c_,z3=u_(u-14,505);tup([(-1,a,z0),(-6,a,z0),(-7.5,b0,z1),(-7.5,b0,z2),(-6,c_,z3),(-1,c_,z3)])
a,z=u_(92,318);b0,_=u_(342,318);tup([(-7.5,a,z),(-7.5,b0,z)])
a,z0=u_(560,372);b0,z1=u_(880,184);m.kutu(-9,-1,a,b0,z0,z1,.8,{},2);levha(m,[(-9.06,a+.6,z0+.6),(-9.06,b0-.6,z0+.6),(-9.06,b0-.6,z1-.6),(-9.06,a+.6,z1-.6)],on);O.append(m.yaz('Tutamak'))
# ---------------------------------------------------------------- kabuk
m=M();WY,HZ,RR=240.,140.,80.;NB=4;XL,XR=-220.,220.
kes=[(-160,-140),(160,-140)];
def kesit(k=0.):
    P=[]
    for cy,cz,a0 in((160,-60,-90),(160,60,0),(-160,60,90),(-160,-60,180)):
        for i in range(7): t=math.radians(a0+15*i);P.append((cy+(80-k)*math.cos(t),cz+(80-k)*math.sin(t)))
    return P
Q=[(0,513),(0,640)]
def serit(x0,x1,P,uvf,ters=False):
    b=bmesh.new();n=len(P);nx=max(1,round((x1-x0)/28));G=[[b.verts.new((x0+(x1-x0)*i/nx,p[0],p[1])) for p in P] for i in range(nx+1)]
    for i in range(nx):
        for k in range(n):
            f=b.faces.new((G[i][k],G[i+1][k],G[i+1][(k+1)%n],G[i][(k+1)%n]));f.smooth=True
    b.normal_update()
    for f in b.faces:
        c=f.calc_center_median();
        if (f.normal.y*c.y+f.normal.z*c.z)>0: f.normal_flip()
    m.ekle(b,uvf)
# çevre boyunca bölünmüş kesit
def sik(P,d=30):
    R=[]
    for a,b in zip(P,P[1:]+P[:1]):
        L=math.dist(a,b);n=max(1,round(L/d));R+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return R
bay=(XR-XL)/NB;dl=lambda p,n:((4+504*(((p.x-XL)/bay)%1*.999))/1024,1-(4+632*(1-(((p.y+p.z*1.0+800)/150)%1)))/1024)
def du(p,n):
    u=((p.x-XL)/bay)%1
    if abs(p.z)>139 : v=(p.y+160)/320
    elif abs(p.y)>239: v=(p.z+60)/120
    else: v=(math.atan2(abs(p.z)-60,abs(p.y)-160)/(math.pi/2))
    return ((6+500*min(.998,max(.002,u)))/1024,1-(6+628*(1-min(.998,max(.002,v))))/1024)
for i in range(NB): serit(XL+i*bay+2,XL+(i+1)*bay-2,sik(kesit()),lambda p,n,i=i:((6+500*min(1,max(0,(p.x-XL-i*bay)/bay)))/1024,du(p,n)[1]))
for i in range(NB+1):
    x=XL+i*bay;a,b_=max(XL,x-5),min(XR,x+5);P0,P1=sik(kesit(-1)),sik(kesit(8))
    b=bmesh.new();G=[[b.verts.new((X_,*p)) for p in P] for X_,P in((a,P0),(a,P1),(b_,P1),(b_,P0))]
    for A_,B_ in zip(G,G[1:]):
        for k in range(len(P0)): f=b.faces.new((A_[k],A_[(k+1)%len(P0)],B_[(k+1)%len(P0)],B_[k]));f.smooth=False
    b.normal_update()
    for f in b.faces:
        c=f.calc_center_median();d=Vector((0,-c.y,-c.z)) if abs(f.normal.x)<.5 else Vector((-1 if c.x<x else 1,0,0))
        if f.normal.dot(d)<0: f.normal_flip()
    m.ekle(b,m.renk(CELIK if i%2 else KREM))
for x,s in((XL,1),(XR,-1)):                              # uç duvarlar
    b=bmesh.new();P=sik(kesit());v=[b.verts.new((x,*p)) for p in P];b.faces.new(v);bmesh.ops.triangulate(b,faces=b.faces[:]);bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if e.calc_length()>70],cuts=2,use_grid_fill=False);b.normal_update()
    for f in b.faces:
        if f.normal.x*s<0: f.normal_flip()
    m.ekle(b,lambda p,n:((6+500*(((p.y+240)/160)%1*.998))/1024,1-(6+628*(1-(p.z+140)/280))/1024))
# zemin ızgarası, tavan ışıkları, borular
m.kutu(-212,212,-104,104,-138,-133,.5,dict(rk=KAUCUK),1)
for i in range(11): m.kutu(-206+i*38,-206+i*38+33,-98,98,-133,-131.4,.4,dict(rk=CELIK),1)
for y,r,k in((-22,2.0,CELIK),(-15,2.0,KIRMIZI),(24,2.4,CELIK),(32,1.6,PIRINC)): m.yol([(-216,y,129),(216,y,129)],r,k,10)
for x in range(-180,200,90): m.kutu(x-1.5,x+1.5,-27,37,125.6,132.6,.3,dict(rk=CELIK),1)
for s in(-1,1): m.kutu(-190,190,s*74-13,s*74+13,133,138,.6,dict(rk=CELIK),1)
kab=m.yaz('Oda');m=M()
for s in(-1,1):
    for i in range(3): m.kutu(-186+i*126,-186+i*126+120,s*74-8,s*74+8,130.6,133.4,.6,{},1)
isik=m.yaz('Isik');isik.data.materials[0]=bpy.data.materials.new('M_IV_Isik')
# ---------------------------------------------------------------- yerleşim: (nesne, x, y, z, dönüş). Blender y = -Unreal y
D_={o.name[6:]:o for o in O};YER=[(ym,-114,196,-131,90),(ym,-114,196,3,90),(ym,-114,-196,-131,-90),(D_["Dolap"],110,188,-131,90),(D_["Bitki"],150,-186,-131,-90),(D_["Sandik"],60,-196,-131,-90),(D_["Medikal"],72,-226,-20,-90),(D_["Tutamak"],-114,-238.5,52,-90),(D_['Masa'],36,0,-131.4,0)]
KP=[]
for o,x,y,z,r in YER: c=o.copy();c.data=o.data.copy();bpy.context.scene.collection.objects.link(c);c.location=(x,y,z);c.rotation_euler=(0,0,math.radians(r));KP.append(c)
for o in O+[ym]: bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT')
for o in KP+[kab,isik]: o.select_set(True)
bpy.context.view_layer.objects.active=kab;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);bpy.ops.object.join();oda=bpy.context.object;oda.name=oda.data.name='SM_AL_Oda'
b=bmesh.new();b.from_mesh(oda.data);bmesh.ops.triangulate(b,faces=b.faces[:])
for _ in range(3): bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if e.calc_length()>34],cuts=1);bmesh.ops.triangulate(b,faces=b.faces[:])
b.to_mesh(oda.data);b.free();print('oda',len(oda.data.polygons),'üçgen',[a.name for a in oda.data.materials])
# ---------------------------------------------------------------- pişirme
sc=bpy.context.scene
for a in bpy.data.materials:
    a.use_nodes=True;N=a.node_tree;N.nodes.clear();ou=N.nodes.new('ShaderNodeOutputMaterial')
    if a.name=='M_IV_Isik': e=N.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.93,.82,1);e.inputs[1].default_value=26.
    else:
        e=N.nodes.new('ShaderNodeBsdfDiffuse');t=N.nodes.new('ShaderNodeTexImage');ad=D+'Doku/T_AL_%s.png'%a.name[5:]
        if os.path.exists(ad): t.image=bpy.data.images.load(ad);t.image.alpha_mode='CHANNEL_PACKED';N.links.new(t.outputs[0],e.inputs[0])
    N.links.new(e.outputs[0],ou.inputs[0])
for (o_,x,y,z,r) in [(0,-114,196,-131,90),(0,-114,196,3,90),(0,-114,-196,-131,-90)]:   # okuma lambaları
    R_=Matrix.Rotation(math.radians(r),3,'Z');l=bpy.data.lights.new('o','SPOT');l.energy=26000;l.color=(1,.70,.40);l.spot_size=2.0;l.shadow_soft_size=2.5;q=bpy.data.objects.new('o',l);q.location=Vector((x,y,z))+R_@Vector((10,-22,81));q.rotation_euler=(R_@Vector((-.35,.25,-1))).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(q)
bitki=bpy.data.lights.new('b','AREA');bitki.energy=9000;bitki.size=50;bitki.color=(1,.72,.66);q=bpy.data.objects.new('b',bitki);q.location=(150,-156,-60);q.rotation_euler=(math.radians(-90),0,0);sc.collection.objects.link(q)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.render.engine='CYCLES';sc.cycles.max_bounces=8;sc.cycles.diffuse_bounces=8;sc.cycles.samples=300
me=oda.data;ca=me.color_attributes.new('L','FLOAT_COLOR','CORNER');me.color_attributes.active_color=ca;bpy.ops.object.select_all(action='DESELECT');oda.select_set(True);bpy.context.view_layer.objects.active=oda
sc.render.bake.target='VERTEX_COLORS';sc.render.bake.use_pass_direct=True;sc.render.bake.use_pass_indirect=True;sc.render.bake.use_pass_color=False;bpy.ops.object.bake(type='DIFFUSE')
import numpy as np
n=len(me.loops);C_=np.zeros(n*4,np.float32);ca.data.foreach_get('color',C_);C_=C_.reshape(-1,4)[:,:3];L_=C_@np.array([.3,.59,.11],np.float32)
# aynı köşenin, aynı yöne bakan yüzleri ortak ışık alır: benek kalmaz
vi=np.zeros(n,np.int32);me.loops.foreach_get('vertex_index',vi);co=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);no=np.zeros(n*3,np.float32);me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)
k=np.concatenate([np.round(co[vi]*4),np.round(no*3)],1).astype(np.int32);_,iv=np.unique(k,axis=0,return_inverse=True);iv=iv.ravel();c_=np.bincount(iv);C2=np.stack([np.bincount(iv,C_[:,q])/c_ for q in range(3)],1)[iv];L2=C2@np.array([.3,.59,.11]);med=np.median(L2);print('ışık ortanca',med,'en çok',L2.max())
E_=L2/med*.95;s=np.clip(((C2[:,0]/np.maximum(C2[:,2],1e-5))/1.25-1)/1.1,0,1)
u1=me.uv_layers.new(name='UV1');U=np.stack([np.sqrt(np.clip(E_/4,0,1)),1-s],1).astype(np.float32).ravel();u1.data.foreach_set('uv',U);me.color_attributes.remove(ca)
bpy.ops.object.select_all(action='DESELECT');oda.select_set(True);bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_AL_Oda.fbx',use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
if _arg:
    for i,(e,t) in enumerate((((200,-60,35),(-150,70,-20)),)):
        cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);cm.location=e;cm.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();cd.lens=19;cd.clip_end=9999;sc.collection.objects.link(cm);sc.camera=cm
        sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.render.resolution_x=1200;sc.render.resolution_y=675;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-1.2;sc.render.image_settings.file_format='JPEG';sc.render.filepath=_arg.replace('.jpg','_%d.jpg'%i);bpy.ops.render.render(write_still=True)
