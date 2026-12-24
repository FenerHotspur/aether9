# Mars gemisinin iç eşyaları, gerçek hacimle. python3 Tools/a9_alet2_mesh.py [önizleme.jpg]    Eksen: a9_alet_mesh.py ile aynı (-X ön yüz)
import os,sys
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_mesh.py'),encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0])
def bolge(R): return lambda u,v:((R[0]+1.5+u*(R[2]-3))/1024,1-(R[1]+1.5+(1-v)*(R[3]-3))/1024)
def donuk(m,x,y,P,uv,duz=True):                          # P: (yarıçap, z) profili, düşey eksen
    n=28;b=bmesh.new();H=[[b.verts.new((x+r*math.cos(k/n*2*math.pi),y+r*math.sin(k/n*2*math.pi),z)) for k in range(n)] for r,z in P]
    for a,c in zip(H,H[1:]):
        for k in range(n): b.faces.new((a[k],a[(k+1)%n],c[(k+1)%n],c[k])).smooth=True
    b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);z0,z1=P[0][1],P[-1][1];L=b.loops.layers.uv.new('t')
    for q in b.faces:                                    # açı yüzün kendi ortasından okunur: dikişte ters sarmaz
        o=q.calc_center_median();a0=math.atan2(o.y-y,-(o.x-x))
        for l in q.loops:
            a=math.atan2(l.vert.co.y-y,-(l.vert.co.x-x));a=a0+((a-a0+math.pi)%(2*math.pi)-math.pi);t=a/(2*math.pi);l[L].uv=uv(abs(t)*.98+.01,(l.vert.co.z-z0)/(z1-z0))
    n_={}
    for v in b.verts: n_[v]=m.b.verts.new(v.co)
    for q in b.faces:
        g=m.b.faces.new([n_[v] for v in q.verts]);g.smooth=True
        for l,k in zip(g.loops,q.loops): l[m.uv].uv=k[L].uv
    b.free()
def simit(m,c,R,r,rk,n=36,k=8,eks='x'):
    b=bmesh.new();H=[]
    for i in range(n):
        t=i/n*2*math.pi;d=Vector((0,math.cos(t),math.sin(t)));H.append([b.verts.new(Vector(c)+d*(R+r*math.cos(q/k*2*math.pi))+Vector((r*math.sin(q/k*2*math.pi),0,0))) for q in range(k)])
    for i in range(n):
        for q in range(k): b.faces.new((H[i][q],H[(i+1)%n][q],H[(i+1)%n][(q+1)%k],H[i][(q+1)%k])).smooth=True
    b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);m.ekle(b,m.renk(rk))
def vana(m,c,R,yon=-1):
    x,y,z=c;simit(m,c,R,R*.13,KIRMIZI,24,6)
    for k in range(6): t=k*math.pi/3;m.sil((x,y,z),(x,y+R*math.cos(t),z+R*math.sin(t)),R*.09,None,KIRMIZI,6)
    m.sil((x+yon*R*.16,y,z),(x-yon*R*.9,y,z),R*.2,None,PIRINC,8)
# --- AETHER-9 CORE 62 x 190 x 50
m=M();F=(0,0,460,950);m.kutu(-25,25,-31,31,5,190,1.2,dict(on=F,yan=(470,0,300,950),ust=None),2);Y=lambda x,y:yer(x,y,F,-31,31,5,190)
M_=[]
def fot(px,py):                                          # kaynak resim pikselinden ön yüze
    from numpy import array,linalg
    s=[(161,106),(603,60),(601,1078),(163,1032)];d=[(0,0),(460,0),(460,950),(0,950)];A=[];B=[]
    for (x,y),(u,v) in zip(s,d): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    h=linalg.solve(array(A,float),array(B,float));w=h[6]*px+h[7]*py+1;return Y((h[0]*px+h[1]*py+h[2])/w,(h[3]*px+h[4]*py+h[5])/w)
def kol(a,b,o=3.2,r=.45): (y0,z0),(y1,z1)=fot(*a),fot(*b);m.yol([(-25,y0,z0),(-25-o*.8,y0,z0),(-25-o,y0*.93+y1*.07,z0*.93+z1*.07),(-25-o,y0*.07+y1*.93,z0*.07+z1*.93),(-25-o*.8,y1,z1),(-25,y1,z1)],r,CELIK,8)
kol((543,238),(543,320));[kol((210,a),(210,b),2.4,.35) for a,b in((495,580),(600,626),(640,692))];[kol((544,a),(544,b),2.4,.35) for a,b in((493,580),(603,630),(640,702))]
for x,y in((230,612),(247,612),(263,612),(279,612),(295,613),(311,613),(327,613),(343,614),(368,614),(383,614),(397,615),(411,615),(230,653),(247,653)): a,z=fot(x,y);m.sil((-25,a,z),(-26.6,a,z+.5),.16,.22,CELIK,6)
for x,y,r in((327,658,1.2),(355,659,1.2),(383,660,1.2),(422,661,1.2),(454,662,1.2),(485,663,1.2),(516,664,1.2),(445,571,1.0),(469,571,1.0),(494,571,.8),(517,571,.8)): a,z=fot(x,y);m.sil((-25,a,z),(-26.7,a,z),r,r*.85,BAK,14)
for q in((180,120),(566,90),(180,1005),(575,1050)): pass
for i,yy in enumerate(range(3)): pass
for x in(-20,20):
    for y in(-26,26): m.sil((x,y,0),(x,y,1.4),3.4,None,BAK,18);m.sil((x,y,1.4),(x,y,5.2),1.3,None,CELIK,10)
for y in(-29.5,29.5):
    for z in(7,188): m.kutu(-25.7,-22,y-2.4,y+2.4,z-3.4,z+3.4,.5,{},2)
for sx,sy in(((240,915),(262,1040)),((282,915),(275,1044))): a,z=fot(*sx);m.yol([(-24.6,a,z),(-27.5,a,z+.3),(-28.6,a-.6,z-3),(-28.4,a-1,z-14),(-27.4,a,z-21),(-26,a+2,z-24),(-24,a+4,5.4)],.62,KAUCUK,8)
a,z=fot(545,790);m.kutu(-27,-25,a-2.6,a+2.6,z-1.2,z+1.2,.3,{},1);a,z=fot(535,892);m.kutu(-27.2,-25,a-4.6,a+2.4,z-1,z+1,.3,{},1);O.append(m.yaz('Bilgisayar'))
# --- yaşam destek rafı 62 x 200 x 45
m=M();D_=(972,0,50,950);W_=(410,460,200,300);dir_=dict(on=D_,yan=D_,ust=None)
for x in(-22.5,18.5):
    for y in(-31,27): m.kutu(x,x+4,y,y+4,3,200,.35,dir_,1)
for z0,z1 in((3,8),(195,200)):
    for x in(-22.5,18.5): m.kutu(x+.1,x+3.9,-30,30,z0,z1,.35,{},1)
    for y in(-31,27): m.kutu(-20,20,y+.1,y+3.9,z0,z1,.35,{},1)
m.kutu(19,20,-28,28,6,197,.2,dict(on=W_,yan=None,ust=None),1);m.kutu(-21,20,-28,28,5,6.4,.2,{},1)
m.kutu(-21.5,17,-26.8,26.8,166,194,.6,dict(on=(0,0,600,190),yan=W_,ust=None),2)
m.kutu(-20.5,8,-1.5,26.8,121,163,.8,dict(on=(610,0,360,440),yan=W_,ust=None),2);m.kutu(4,19,-25,-9,124,146,.8,{},2)
for y0,z0,z1 in((-25.4,170,188),(25.4,170,188)): m.yol([(-21.4,y0,z0),(-24,y0,z0),(-24,y0,z1),(-21.4,y0,z1)],.45,CELIK,8)
for y0 in(.8,25.6): m.yol([(-20.4,y0,126),(-23,y0,126),(-23,y0,158),(-20.4,y0,158)],.4,CELIK,8)
def pb(px,py): return yer(px,py,(0,0,600,190),-26.8,26.8,166,194)
def pp(px,py): return yer(px-610,py,(0,0,360,440),-1.5,26.8,121,163)
a,z=yer(130,62,(0,0,600,190),-26.8,26.8,166,194);simit(m,(-21.7,a,z),4.4,.45,CELIK)
for y in(-12.5,12.5):
    P=[(1.0,8.5),(6.5,7.6),(10.2,11),(11.0,16),(11.0,92),(10.4,98),(8.2,103.5),(4.6,107),(2.8,108.2),(2.8,111)]
    donuk(m,-6,y,P,bolge((0,200,200,430)))
    for z in(34,82):
        m.sil((-6,y,z-2.6),(-6,y,z+2.6),11.35,None,BAK,28);m.sil((-6,y,z-1.8),(-6,y,z+1.8),11.6,None,CELIK,28);m.kutu(-19,-16.6,y+3,y+7,z-2,z+2,.4,{},1);m.sil((-19.6,y+5,z),(-19,y+5,z),.7,None,CELIK,6)
    m.sil((-6,y,110),(-6,y,117),1.7,None,PIRINC,10);m.sil((-6,y,117),(-6,y,118.4),3.3,None,CELIK,20);m.sil((-6,y,113),(-15,y,113),1.1,None,PIRINC,8);vana(m,(-15.5,y+2 if 0 else y,113),4.3)
    m.yol([(-6,y-1.5,113),(-6,y-5,113),(-5,y-8,115),(-4,y-9.5,120),(-3,y-8,130),(-1,y-5,138),(3,y-4+(8 if y>0 else 0),142)],1.15,CELIK,10)
for z in(34,82):
    for x in(-20,): pass
    m.kutu(9,19,-27,27,z-2.5,z+2.5,.3,{},1)
    for y in(-29.5,29.5): m.kutu(-18.6,18.6,y-1,y+1,z-3,z+3,.3,{},1)
m.yol([(6,-17,146),(6,-17,152),(4,-14,158),(0,-8,160),(0,-1.4,160)],1.2,CELIK,10);vana(m,(-3,-17,150),3.6);m.sil((-3,-17,150),(6,-17,150),1.0,None,PIRINC,8)
for x in(-20.5,20.5):
    for y in(-33,33): m.kutu(x-3,x+3,y-4,y+4,2,3.2,.2,{},1)
O.append(m.yaz('Yasam'))
# --- hava kilidi kapısı 165 x 200; pivot kapının ortasında, arkası x=+4
m=M();KW,KH=165.,200.;fu=lambda p:((1.5+(p.y/KW+.5)*777)/1024,1-(1.5+(.5-p.z/KH)*947)/1024)
def kose(x0,x1,y0,y1,r,X,n=8):
    P=[]
    for cx,cy,a0 in((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
        for i in range(n+1): t=math.radians(a0+90*i/n);P.append((X,((cx+r*math.cos(t))/780-.5)*KW,(.5-(cy+r*math.sin(t))/950)*KH))
    return P
L=[kose(1,779,1,949,14,4),kose(1,779,1,949,14,-1.5),kose(4,776,4,946,14,-2.0),kose(92,671,88,868,118,-2.0),kose(96,667,92,864,114,-5.4),kose(140,622,136,822,86,-5.4),kose(148,612,146,812,80,3.0),kose(182,583,176,783,62,3.0),kose(188,577,182,777,58,.2)]
b=bmesh.new();H=[[b.verts.new(p) for p in l] for l in L]
for a,c in zip(H,H[1:]):
    for k in range(len(a)): b.faces.new((a[k],a[(k+1)%len(a)],c[(k+1)%len(a)],c[k]))
b.faces.new(H[-1]);b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
if b.faces[-1].normal.x>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
m.ekle(b,lambda p,n:fu(p))
def kp(px,py):
    from numpy import array,linalg
    s=[(148,38),(883,92),(883,938),(148,1000)];d=[(0,0),(780,0),(780,950),(0,950)];A=[];B=[]
    for (x,y),(u,v) in zip(s,d): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    h=linalg.solve(array(A,float),array(B,float));w=h[6]*px+h[7]*py+1;return ((h[0]*px+h[1]*py+h[2])/w/780-.5)*KW,(.5-(h[3]*px+h[4]*py+h[5])/w/950)*KH
y,z=kp(515,352);simit(m,(.0,y,z),15.4,1.5,KREM,40,8);simit(m,(-.6,y,z),13.0,.6,CELIK,40,6)
def mandal(a,b,g=3.2,uz=1):
    (y0,z0),(y1,z1)=kp(*a),kp(*b);d=Vector((0,y1-y0,z1-z0));n=d.normalized();s=n.cross(Vector((1,0,0)));c=Vector((-1.6,(y0+y1)/2,(z0+z1)/2));Lk=d.length
    b_=bmesh.new();bmesh.ops.create_cube(b_,size=1.)
    for v in b_.verts: q=v.co.copy();v.co=c+n*q.x*Lk+s*q.y*g+Vector((q.z*4.2,0,0))
    bmesh.ops.bevel(b_,geom=b_.edges[:],offset=.5,segments=1,affect='EDGES');b_.normal_update();bmesh.ops.recalc_face_normals(b_,faces=b_.faces[:]);m.ekle(b_,lambda p,no:fu(p) if abs(no.x)>.6 else m.renk(CELIK)(p,no))
    m.sil(c+n*Lk*.28+Vector((-2.4,0,0))-s*g*.62,c+n*Lk*.28+Vector((-2.4,0,0))+s*g*.62,.8,None,CELIK,10)
for a,b in(((305,192),(375,255)),((515,172),(515,248)),((700,210),(645,268)),((735,356),(640,358)),((735,521),(655,522)),((735,688),(640,690)),((700,825),(645,772)),((516,862),(516,785)),((302,850),(375,795)),((270,350),(385,350)),((270,522),(365,522)),((270,698),(385,698))): mandal(a,b)
y,z=kp(847,458);m.kutu(-7,-2,y-6,y+6,z-9,z+9,.6,dict(on=None),2)
b=bmesh.new();v=[b.verts.new((-7.05,y+a*5.6,z+c*8.6)) for a,c in((-1,-1),(-1,1),(1,1),(1,-1))];b.faces.new(v);b.normal_update()
if b.faces[:][0].normal.x>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
m.ekle(b,lambda p,n:fu(p));O.append(m.yaz('Kapi'))
m=M();R_=19.;simit(m,(0,0,0),R_,1.35,KIRMIZI,48,10)
for k in range(6): t=k*math.pi/3+.52;m.sil((-.2,3*math.cos(t),3*math.sin(t)),(0,R_*math.cos(t),R_*math.sin(t)),1.15,.95,KIRMIZI,8)
m.sil((-1.6,0,0),(1.6,0,0),4.4,None,KIRMIZI,24);m.sil((-2.6,0,0),(9,0,0),2.2,None,CELIK,16);m.sil((-3.2,0,0),(-2.6,0,0),1.5,None,CELIK,6);O.append(m.yaz('Cark'));bpy.data.materials['M_AL_Cark'].name='M_AL_Kapi_c'
cy,cz=((375/780-.5)*KW,(.5-508/950)*KH);print('çark yeri',cy,cz)
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((0,125,0,0),(0,-125,0,0),(0,0,100,0),(-8.5,-cy,100+cz,0))").replace("cm.location=(-120,-8,52)","cm.location=(-430,-60,130)").replace("(0,4,12)","(0,0,98)").replace("cd.lens=42","cd.lens=44").replace("energy=260000","energy=3000000").replace("(-80,-110,130)","(-330,-200,330)").replace("a.name[5:]","a.name[5:].replace('Kapi_c','Kapi')")
exec(_t)
