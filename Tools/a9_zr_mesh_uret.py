# Zarya-1 (1957) kabin seti, tamami bu projede uretildi. Goz (0,0,0), panel +X.  python3 Tools/a9_zr_mesh_uret.py Kaynak_Varliklar/Cinematics/Modeller
import sys,math,os
sys.argv=[sys.argv[0],sys.argv[1],'-']
import bpy
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_er_mesh_uret.py'),encoding='utf-8').read().split('# ---- Komuta modulu')[0])
def silindir(ad,c,r,d,mat,ek='X',n=40,dz=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=c,rotation=(0,pi/2,0) if ek=='X' else (pi/2,0,0) if ek=='Y' else (0,0,0));o=bpy.context.object;o.name=ad
    o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
def halka3(ad,c,R,r,mat,yon=(1,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=56,minor_segments=12,location=c);o=bpy.context.object;o.rotation_euler=Vector(yon).to_track_quat('Z','Y').to_euler()
    o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    for p in o.data.polygons:p.use_smooth=True
    return o
def disk(ad,c,R,mat,n=48):
    # panele bakan (–X) yuzey; UV 0..1 kare
    V=[c];F=[];U=[]
    for i in range(n): a=2*pi*i/n;V.append((c[0],c[1]+R*math.cos(a),c[2]+R*math.sin(a)))
    uv=lambda q:(.5,.5) if q==0 else (.5+.5*math.cos(2*pi*(q-1)/n),.5+.5*math.sin(2*pi*(q-1)/n))
    for i in range(n): f=(0,1+(i+1)%n,1+i);F.append(f);U.append([uv(q) for q in f])
    return mesh(ad,V,F,U,0,[mat])
def yazi(t,c,h,mat):
    bpy.ops.object.text_add(location=c,rotation=(pi/2,0,-pi/2));o=bpy.context.object;o.data.body=t;o.data.size=h;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.extrude=.0016;o.data.resolution_u=3
    bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.data.materials.clear();o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat));return o
yeni()
# kabuk: kapali kure + kaburgalar + kapitone kusak
pr=[(max(1.12*math.sin(pi*i/28),.0001),-1.12*math.cos(pi*i/28),i/28) for i in range(29)];o=lathe('kabuk',pr,56,['ZR_Kabuk'],0,lambda a,p,m:(a*18,p[2]*12));o.data.flip_normals()
for a in(-.62,-.2,.2,.62): halka3('kab',(1.09*math.sin(a),0,0),1.09*math.cos(a),.016,'ZR_Boya',(1,0,0))
# panel
P=.74
kutu('panel',(P+.03,0,-.12),(.05,1.02,.50),'ZR_Boya');kutu('cer1',(P,0,.135),(.035,1.04,.02),'ZR_Metal');kutu('cer2',(P,0,-.375),(.035,1.04,.02),'ZR_Metal')
for s in(-1,1): kutu('cer3',(P,s*.515,-.12),(.035,.02,.52),'ZR_Metal')
for y,z,R,m in((-.33,-.02,.088,'ZR_Kadran1'),(-.11,-.02,.088,'ZR_Kadran2'),(.33,-.02,.088,'ZR_Kadran3'),(-.40,-.24,.055,'ZR_Kadran1'),(-.26,-.24,.055,'ZR_Kadran2')):
    silindir('g',(P,y,z),R*1.12,.03,'ZR_Metal');disk('d',(P-.0165,y,z),R,m);halka3('b',(P-.016,y,z),R*1.03,.007,'ZR_Metal')
# yer izi kuresi (Globus)
silindir('gk',(P,.12,-.02),.115,.035,'ZR_Metal');bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=22,radius=.095,location=(P+.03,.12,-.02));o=bpy.context.object;o.data.materials.append(bpy.data.materials.new('ZR_Kure'))
for p in o.data.polygons:p.use_smooth=True
halka3('gb',(P-.018,.12,-.02),.098,.009,'ZR_Metal')
# vakum tupleri: metal yuva, cam, flaman
kutu('tuptaban',(P-.045,-.17,.158),(.075,.52,.022),'ZR_Metal')
for i in range(6):
    y=-.38+i*.084;silindir('ty',(P-.045,y,.178),.017,.022,'ZR_Metal','Z',20);silindir('tc',(P-.045,y,.226),.0145,.080,'ZR_Tup','Z',20)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=.0145,location=(P-.045,y,.266));o=bpy.context.object;o.data.materials.append(bpy.data.materials['ZR_Tup'])
    for p in o.data.polygons:p.use_smooth=True
# salterler + sinyal lambasi
for i in range(9):
    y=-.13+i*.062
    silindir('sy',(P-.004,y,-.24),.013,.018,'ZR_Metal','X',20);o=silindir('sk',(P-.030,y,-.24+(.011 if i%3 else -.011)),.0042,.046,'ZR_Metal','X',12);o.rotation_euler[1]+=(.45 if i%3 else -.45)
silindir('lsy',(P-.002,.455,-.18),.026,.022,'ZR_Metal');bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.019,location=(P-.014,.455,-.18));o=bpy.context.object;o.data.materials.append(bpy.data.materials.new('ZR_Lamba'))
for p in o.data.polygons:p.use_smooth=True
# kabartma levha
kutu('levha',(P-.002,.02,-.325),(.012,.34,.066),'ZR_Pirinc');yazi('ZARYA-1  /  1957',(P-.0085,.02,-.325),.040,'ZR_Kabartma')
for y in(-.14,.18):
    for z in(-.35,-.30): silindir('pv',(P-.009,y,z),.004,.004,'ZR_Metal','X',12)
# lombar: sagda yukarida, kabuga gomulu
N=Vector((.62,.52,.42)).normalized()
def don(o):
    q=(-N).to_track_quat('X','Z') if 0 else Vector((-1,0,0)).rotation_difference(-N);o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.location=N*1.02;return o
def loc_disk(R,mat,x):
    o=disk('p',(x,0,0),R,mat);return don(o)
loc_disk(.17,'ZR_Pencere',0.)
halka3('lh',tuple(N*1.0),.185,.024,'ZR_Metal',tuple(N));halka3('lh2',tuple(N*.985),.158,.007,'ZR_Conta',tuple(N))
T1=N.cross(Vector((0,0,1))).normalized();T2=N.cross(T1)
for i in range(10):
    a=2*pi*i/10;bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.009,location=N*.982+(T1*math.cos(a)+T2*math.sin(a))*.192);bpy.context.object.data.materials.append(bpy.data.materials['ZR_Metal'])
# kablo demeti
def boru(ad,pts,r,mat,n=8):
    V=[];F=[];U=[];Q=[Vector(p) for p in pts]
    for q,p in enumerate(Q):
        t=(Q[min(q+1,len(Q)-1)]-Q[max(q-1,0)]).normalized();u=t.cross(Vector((0,.3,1))).normalized();w=t.cross(u)
        for i in range(n): a=2*pi*i/n;V.append(tuple(p+(u*math.cos(a)+w*math.sin(a))*r))
    for j in range(len(Q)-1):
        for i in range(n): k=(i+1)%n;F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i));U.append([(0,0)]*4)
    return mesh(ad,V,F,U,0,[mat])
for k in range(5):
    pts=[]
    for i in range(17): t=i/16;pts.append((.80-.05*k*.3-.30*t*t,.535+.30*t+.012*k,-.30+.42*t+.02*math.sin(t*7+k)))
    boru('kb%d'%k,pts,.0065,'ZR_Conta')
yaz('SM_ZR_Kabin')
