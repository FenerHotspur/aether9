# Sahibin eşyaları, gerçek hacimle: düğme, sap, prob, anten ayrı parçadır; ön yüz onun resmidir. python3 Tools/a9_alet_mesh.py [önizleme.jpg]
# Eksen: X öne bakar (-X ön yüz), Z yukarı, birim cm; pivot tabanın ortası.
import bpy,bmesh,sys,os,math
from mathutils import Vector,Matrix
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Alet/'
KREM,CELIK,BAK,PIRINC,KAUCUK,HAKI,KEHRI,KIRMIZI=range(8)
class M:
    def __init__(s): s.b=bmesh.new();s.uv=s.b.loops.layers.uv.new('u')
    def ekle(s,b,f,duz=False):
        n={}
        for v in b.verts: n[v]=s.b.verts.new(v.co)
        L=b.loops.layers.uv.active
        for q in b.faces:
            try: g=s.b.faces.new([n[v] for v in q.verts])
            except ValueError: continue
            g.smooth=q.smooth
            for l,k in zip(g.loops,q.loops): l[s.uv].uv=f(k.vert.co,q.normal)
        b.free()
    def renk(s,n): return lambda p,no:((n+.15+.7*((p.y*.05+p.x*.05)%1))/8,(60-8-44*((p.z*.05+p.y*.03)%1))/1024)
    def kutu(s,x0,x1,y0,y1,z0,z1,r,yuz,seg=3):
        """yuz: {'on':(x,y,w,h),'yan':...,'ust':...} doku pikseli"""
        b=bmesh.new();bmesh.ops.create_cube(b,size=1.);
        for v in b.verts: v.co=Vector((x0 if v.co.x<0 else x1,y0 if v.co.y<0 else y1,z0 if v.co.z<0 else z1))
        bmesh.ops.bevel(b,geom=b.edges[:],offset=r,segments=seg,affect='EDGES',profile=.5,clamp_overlap=True);b.normal_update()
        for q in b.faces: q.smooth=True
        def f(p,n):
            a=max(range(3),key=lambda i:abs(n[i]));u,v=[((p.y-y0)/(y1-y0),(p.z-z0)/(z1-z0)),((p.x-x0)/(x1-x0),(p.z-z0)/(z1-z0)),((p.y-y0)/(y1-y0),(p.x-x0)/(x1-x0))][a]
            k='on' if a==0 and n.x<0 else ('yan' if a<2 else 'ust');R=yuz.get(k)
            if a==0 and n.x<0: u=1-u if 0 else u
            if a==1 and n.y<0: u=1-u
            if R is None: return s.renk(yuz.get('rk',KREM))(p,n)
            return ((R[0]+1.5+u*(R[2]-3))/1024,1-(R[1]+1.5+(1-v)*(R[3]-3))/1024)
        s.ekle(b,f)
    def sil(s,a,c,r,r2=None,rk=CELIK,n=18,tirtik=0,uv=None):
        a,c=Vector(a),Vector(c);b=bmesh.new();d=c-a;bmesh.ops.create_cone(b,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=d.length)
        if tirtik:
            for v in b.verts:
                i=round(math.atan2(v.co.y,v.co.x)/(2*math.pi)*n)
                if i%2: v.co.x*=1-tirtik;v.co.y*=1-tirtik
        for q in b.faces: q.smooth=not tirtik and n>6 and len(q.verts)==4
        b.transform(Matrix.Translation((a+c)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4());b.normal_update();s.ekle(b,uv or s.renk(rk))
    def yol(s,P,r,rk,n=8):
        P=[Vector(p) for p in P];b=bmesh.new();H=[]
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();e=t.orthogonal().normalized() if not H else (e-t*e.dot(t)).normalized();g=t.cross(e);H.append([b.verts.new(p+(e*math.cos(k/n*2*math.pi)+g*math.sin(k/n*2*math.pi))*r) for k in range(n)])
        for a,c in zip(H,H[1:]):
            for k in range(n): b.faces.new((a[k],a[(k+1)%n],c[(k+1)%n],c[k])).smooth=True
        b.faces.new(H[0][::-1]);b.faces.new(H[-1]);b.normal_update();s.ekle(b,s.renk(rk))
    def yaz(s,ad):
        bmesh.ops.triangulate(s.b,faces=s.b.faces[:]);bmesh.ops.scale(s.b,vec=(1,-1,1),verts=s.b.verts[:]);bmesh.ops.reverse_faces(s.b,faces=s.b.faces[:]);me=bpy.data.meshes.new(ad);s.b.to_mesh(me);n=len(s.b.faces);s.b.free();me.materials.append(bpy.data.materials.get('M_AL_'+ad) or bpy.data.materials.new('M_AL_'+ad));o=bpy.data.objects.new('SM_AL_'+ad,me);bpy.context.scene.collection.objects.link(o);print(ad,n,'üçgen');return o
def yay(a,c,h,n=9,duz=.0):                              # iki uç arasında kemer
    a,c=Vector(a),Vector(c);return [a.lerp(c,i/n)+Vector((0,0,h*math.sin(math.pi*i/n)**.6)) for i in range(n+1)]
bpy.ops.wm.read_factory_settings(use_empty=True);O=[]
# ön yüzde piksel -> cm: yüz (x,y,w,h), kutu y0..y1, z1
def yer(px,py,F,y0,y1,z0,z1): return (y0+(px-F[0])/F[2]*(y1-y0),z1-(py-F[1])/F[3]*(z1-z0))
# --- osiloskop
m=M();F=(0,0,900,640);m.kutu(-22,22,-21,21,1.6,31.6,1.1,dict(on=F,yan=(0,650,440,300),ust=(450,650,500,300)));Y=lambda x,y:yer(x*1024/660,y*1024/660,F,-21,21,1.6,31.6)
for x,y,r in((380,78,1.45),(376,172,1.45),(446,172,1.45),(376,264,1.45),(376,352,1.45),(445,348,1.45),(60,66,1.15),(296,72,1.15),(60,332,1.15),(293,338,1.15)):
    a,z=Y(x,y);m.sil((-22,a,z),(-23.7,a,z),r,r*.92,BAK,24,.07);m.sil((-23.7,a,z),(-23.95,a,z),r*.6,None,BAK,16);m.kutu(-24.05,-23.6,a-.07,a+.07,z,z+r*.85,.02,{},1)
for x,y in((517,82),(514,176),(514,268),(514,353)): a,z=Y(x,y);m.sil((-22,a,z),(-23.1,a,z),1.05,None,CELIK,16);m.sil((-23.1,a,z),(-23.5,a,z),.55,None,BAK,12)
for x,y in((451,82),(449,266)): a,z=Y(x,y);m.sil((-22,a,z),(-22.35,a,z),.8,None,CELIK,6);m.sil((-22.3,a,z),(-23.6,a,z-.7),.2,.28,CELIK,10)
a,z=Y(182,200)
for i in range(40):                                       # tüpün halkası dışarı çıkar
    t0,t1=i/40*2*math.pi,(i+1)/40*2*math.pi;rr=136*1024/660/900*42
for r0,h in((rr*1.0,1.0),(rr*.86,1.5)): m.yol([(-22-h+.35,a+r0*math.cos(i/40*2*math.pi),z+r0*math.sin(i/40*2*math.pi)) for i in range(41)],.42,BAK,8)
for y in(-16,16):
    for x in(-17,17): m.kutu(x-2.2,x+2.2,y-2.6,y+2.6,0,1.8,.3,{},1)
for y in(-9.5,9.5): m.kutu(-3,3,y-2.6,y+2.6,31.4,32.6,.35,{},2)
m.yol([(0,-9.5,32.4),(0,-8.4,34.0),(0,-6.6,34.9)]+[(0,i*1.1,35.1+.15*math.cos(i)) for i in range(-5,6)]+[(0,6.6,34.9),(0,8.4,34.0),(0,9.5,32.4)],.75,BAK,10);O.append(m.yaz('Osiloskop'))
# --- dozimetre
m=M();F=(0,0,690,900);m.kutu(-10,10,-10,10,0,26,1.0,dict(on=F,yan=(695,0,320,420),ust=(695,0,320,420)));Y=lambda x,y:yer((x-660)*1024/660,y*1024/660,F,-10,10,0,26)
a,z=Y(811,180);rr=126*1024/660/690*20
for r0,h,q in((rr*.95,.55,.42),(rr*.80,.75,.30)): m.yol([(-10-h+.25,a+r0*math.cos(i/40*2*math.pi),z+r0*math.sin(i/40*2*math.pi)) for i in range(41)],q,CELIK,8)
for x,y in((803,440),(945,440)): a,z=Y(x,y);m.sil((-10,a,z),(-10.3,a,z),1.95,None,CELIK,24);m.sil((-10.3,a,z),(-12.1,a,z),1.6,1.5,CELIK,36,.05);m.sil((-12.1,a,z),(-12.2,a,z),1.4,None,CELIK,24)
for x,y in((714,425),(1046,425)): a,z=Y(x,y);m.sil((-10,a,z),(-10.35,a,z),.85,None,CELIK,6);m.sil((-10.3,a,z),(-11.8,a,z-.8),.22,.3,CELIK,10)
a,z=Y(1017,277);m.sil((-10,a,z),(-10.5,a,z),1.25,None,CELIK,20);m.sil((-10.4,a,z),(-11.1,a,z),.95,.6,KEHRI,18)
P=yay((0,-6.5,26.4),(0,6.5,26.4),4.2,12)
b=bmesh.new();H=[[b.verts.new(p+Vector((w*1.6,0,h*.18))) for w,h in((-1,-1),(1,-1),(1,1),(-1,1))] for p in P]
for p,q in zip(H,H[1:]):
    for k in range(4): b.faces.new((p[k],p[(k+1)%4],q[(k+1)%4],q[k])).smooth=False
b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);m.ekle(b,m.renk(HAKI))
for y in(-6.7,6.7): m.kutu(-2,2,y-1.3,y+1.3,25.9,26.35,.1,{},1);m.sil((-1.9,y,26.7),(1.9,y,26.7),.28,None,CELIK,10)
for x,y in((-6,-7),(6,6),(-6,7)): m.sil((x,y,26),(x,y,27.0),.8,None,PIRINC,24,.05)
for z in(8.6,17.5): m.kutu(-1.2,1.2,10,12.0,z-1.5,z+1.5,.15,{},1)
m.sil((0,13.4,6.2),(0,13.4,21.0),1.75,None,CELIK,28);m.sil((0,13.4,21.0),(0,13.4,23.2),1.85,None,PIRINC,28);m.sil((0,13.4,4.2),(0,13.4,6.3),1.85,None,PIRINC,32,.03)
for z in(8.6,12.2,14.6,17.5): m.sil((0,13.4,z-.75),(0,13.4,z+.75),1.92,None,CELIK,28)
m.sil((0,13.4,3.4),(0,13.4,4.3),.6,None,CELIK,12);m.sil((-4,10,3.6),(-4,12.2,3.6),1.3,1.1,CELIK,20)
m.yol([(0,13.4,3.6),(0,13.5,2.4),(-.4,13.9,1.2)]+[(-.7-i*.055+.0,14.4+1.0*math.cos(i*.9),1.35+.85*math.sin(i*.9)) for i in range(0,52)]+[(-4,13.6,3.2),(-4,12.1,3.6)],.26,KAUCUK,6);O.append(m.yaz('Dozimetre'))
# --- kartuş
m=M();m.kutu(-2.5,2.5,-9,9,0,20,.45,dict(on=(0,0,800,880),yan=(810,0,180,880),ust=(0,885,800,74)));m.yol([(0,-3.4,20),(0,-3.0,20.7),(0,-2.4,20.95),(0,2.4,20.95),(0,3.0,20.7),(0,3.4,20)],.28,KREM,8)
for i in range(12): a,z=yer((1448-1320+i*22.4)*1024/660,(541+i*.2)*1024/660,(0,0,800,880),-9,9,0,20);m.sil((-2.45,a,z),(-3.1,a,z),.16,.12,PIRINC,8)
O.append(m.yaz('Kartus'))
# --- telsiz
m=M();F=(0,0,340,920);m.kutu(-3.4,3.4,-4,4,0,22,.55,dict(on=F,yan=(350,0,300,920),ust=None));Y=lambda x,y:yer(x*1024/660,(y-660)*1024/660,F,-4,4,0,22)
a,z=Y(138,787);rr=66*1024/660/340*8;m.yol([(-3.45,a+rr*math.cos(i/36*2*math.pi),z+rr*.93*math.sin(i/36*2*math.pi)) for i in range(37)],.24,KREM,8)
m.sil((-1.6,1.9,22),(-1.6,1.9,22.5),.62,None,PIRINC,6);m.sil((-1.6,1.9,22.4),(-1.6,1.9,23.6),.52,None,KAUCUK,20,.05);m.sil((-1.6,1.9,23.5),(-1.6,1.9,31),.42,.36,KAUCUK,14);m.sil((-1.6,1.9,30.8),(-1.6,1.9,32),.45,.40,KAUCUK,14)
m.sil((1.2,2.6,22),(1.2,2.6,23.4),.5,None,CELIK,14)
for z0,z1,r in((23.2,29,.30),(29,30.2,.24),(30.2,31.0,.17)): m.sil((1.2,2.6,z0),(1.2,2.6,z1),r,None,CELIK,12)
m.sil((1.2,2.6,31.0),(1.2,2.6,31.3),.36,None,CELIK,12);m.sil((-1.4,-.4,22),(-1.4,-.4,23.2),.85,None,CELIK,28,.05);m.sil((.6,-2.8,22),(.6,-2.8,23.3),.55,None,CELIK,24,.06);m.sil((-1.6,-2.5,22),(-1.6,-2.5,22.3),.42,None,CELIK,6);m.sil((-1.6,-2.5,22.2),(-1.8,-2.6,23.4),.13,.17,CELIK,8)
m.yol([(2.4,-2.8,22),(2.4,-2.8,23.6),(2.4,-2.4,24.1),(2.4,.2,24.1),(2.4,.6,23.6),(2.4,.6,22)],.2,CELIK,8);O.append(m.yaz('Telsiz'))
# --- tablet
m=M();F=(0,0,830,946);m.kutu(-2.6,2.6,-11,11,0,25,.7,dict(on=F,yan=(840,0,100,946)));Y=lambda x,y:yer((x-660)*1024/660,(y-660)*1024/660,F,-11,11,0,25)
a,z=Y(798,1160);m.sil((-2.6,a,z),(-2.9,a,z),.85,None,CELIK,20);m.sil((-2.9,a,z),(-4.2,a,z),.62,None,CELIK,28,.05);m.sil((0,-6.8,0),(0,-6.8,-1.5),1.1,None,CELIK,20);O.append(m.yaz('Tablet'))
# --- numune tüpü (yatık, X boyunca); içindeki çekirdek Ay taşıdır
m=M();E=lambda x0,x1,r,rk,**k:m.sil((x0,0,5),(x1,0,5),r,None,rk,**k)
for s in(-1,1):
    E(s*14.0,s*11.4,4.6,CELIK,n=60,tirtik=.035);E(s*11.5,s*11.0,4.25,CELIK,n=32);E(s*11.1,s*5.6,4.0,KREM,n=32);E(s*6.0,s*5.0,4.7,CELIK,n=36);E(s*14.0,s*14.3,2.6,CELIK,n=24)
    for k in range(8): t=k*math.pi/4;m.sil((s*6.0,4.25*math.cos(t),5+4.25*math.sin(t)),(s*6.25,4.25*math.cos(t),5+4.25*math.sin(t)),.26,None,CELIK,6)
E(-5.2,5.2,2.9,BAK,n=22)
for k in range(4): t=k*math.pi/2+.6;m.sil((-5.1,4.1*math.cos(t),5+4.1*math.sin(t)),(5.1,4.1*math.cos(t),5+4.1*math.sin(t)),.2,None,CELIK,8)
def et(p,n): t=math.atan2(p.y,p.z-5);return ((2+min(1,max(0,.5+t/1.5))*296)/1024,1-(2+min(1,max(0,(p.x+10.4)/4.0))*146)/1024)
b=bmesh.new();H=[[b.verts.new((x,4.04*math.sin(t),5+4.04*math.cos(t))) for t in [(-.75+1.5*i/12) for i in range(13)]] for x in(-10.4,-6.4)]
for i in range(12): b.faces.new((H[0][i],H[1][i],H[1][i+1],H[0][i+1]))
b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
if b.faces[6].normal if 0 else (b.faces.ensure_lookup_table() or b.faces[6].normal.z<0): bmesh.ops.reverse_faces(b,faces=b.faces[:])
m.ekle(b,et);m.sil((8.2,0,8.8),(8.2,0,10.6),1.7,None,CELIK,24);m.sil((8.2,0,10.6),(8.2,0,10.65),1.6,None,CELIK,24,uv=lambda p,n:((420+(p.y)/1.6*78)/1024,1-(100-(p.x-8.2)/1.6*78)/1024));m.sil((8.4,-3.2,7.6),(8.4,-4.6,8.8),.55,None,PIRINC,6);O.append(m.yaz('Tup'))
for o in O:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=D+'Modeller/%s.fbx'%o.name,use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
if len(sys.argv)>1 and sys.argv[1].endswith('jpg'):
    sc=bpy.context.scene
    for o,(x,y,z,r) in zip(O,((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))): o.location=(x,y,z);o.rotation_euler=(0,0,math.radians(r))
    for a in bpy.data.materials:
        a.use_nodes=True;N=a.node_tree;b=N.nodes['Principled BSDF'];t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+'Doku/T_AL_%s.png'%a.name[5:]);t.image.alpha_mode='CHANNEL_PACKED';N.links.new(t.outputs[0],b.inputs['Base Color']);N.links.new(t.outputs[1],b.inputs['Metallic']);b.inputs['Roughness'].default_value=.45
    p=bpy.data.meshes.new('p');p.from_pydata([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[],[(0,1,2,3)]);sc.collection.objects.link(bpy.data.objects.new('p',p))
    cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);cm.location=(-120,-8,52);cm.rotation_euler=(Vector((0,4,12))-cm.location).to_track_quat('-Z','Y').to_euler();cd.lens=42;cd.clip_end=9999;sc.collection.objects.link(cm);sc.camera=cm
    s=bpy.data.lights.new('s','AREA');s.energy=260000;s.size=90;q=bpy.data.objects.new('s',s);q.location=(-80,-110,130);q.rotation_euler=(-q.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(q)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.26,.28,1)
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.resolution_x=1400;sc.render.resolution_y=760;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG';sc.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)
