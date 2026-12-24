# Ay üssünün dışı, gerçek hacimle. python3 Tools/a9_alet5_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);_s2=open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read();exec('def bolge'+_s2.split("def bolge")[1].split('# --- AETHER-9 CORE')[0]);exec('def levha'+open(_d+'/a9_alet3_mesh.py',encoding='utf-8').read().split('def levha')[1].split('# --- üçlü')[0])
SARI=6
# --- küre tank: yarıçap 150, merkez z 235
m=M();R_,ZC=150.,235.;b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=56,v_segments=32,radius=R_)
for v in b.verts: v.co.z+=ZC
for f in b.faces: f.smooth=True
b.normal_update()
def ku(p,n):
    y,z=p.y/R_,(p.z-ZC)/R_;z=z if z>-.62 else -1.24-z;y=y if p.x<=1e-3 else -y;return ((450+y*425)/1024,1-(446-z*420)/1024)
m.ekle(b,ku);dk=lambda p,n:((912+76*((p.y*.05+p.x*.05)%1))/1024,1-(4+690*((p.z*.0025)%1))/1024)
A4=[math.radians(a) for a in(180+9,90+9,9,-90+9)]
for a in A4:
    c=Vector((math.cos(a),math.sin(a),0));s=Vector((-c.y,c.x,0));P=c*168
    for q in(-1,1): m.sil(P+s*q*8+Vector((0,0,4)),P+s*q*8+Vector((0,0,ZC+18)),3.4,None,CELIK,4,uv=dk)
    m.sil(P+Vector((0,0,4)),P+Vector((0,0,ZC+18)),6.5,None,CELIK,4,uv=dk);m.sil(P,P+Vector((0,0,4)),24,None,CELIK,4,uv=dk);m.sil(c*146+Vector((0,0,ZC)),c*170+Vector((0,0,ZC)),20,None,CELIK,4,uv=dk)
for a,b_ in zip(A4,A4[1:]+A4[:1]):
    p,q=Vector((math.cos(a),math.sin(a),0))*168,Vector((math.cos(b_),math.sin(b_),0))*168
    for z0,z1 in((34,34),(40,170),(170,40)): m.sil(p+Vector((0,0,z0)),q+Vector((0,0,z1)),4.6,None,CELIK,4,uv=dk)
def yz(px,py,d=0): y,z=(px-512)/326*R_,ZC-(py-383)/336*R_;x=-math.sqrt(max(0,R_*R_-y*y-(z-ZC)**2));return Vector((x,y,z)).lerp(Vector((0,0,ZC)),-d/R_)
for P in([(603,400,0),(603,400,14),(618,402,16),(618,490,15),(560,492,15),(545,490,0)],[(695,378,0),(695,378,14),(716,390,16),(716,600,15),(690,602,0)],[(618,482,15),(716,476,16),(785,462,16),(785,395,17)],[(785,462,16),(840,440,17)]): m.yol([yz(*q) for q in P],3.6,PIRINC,10)
vana(m,yz(652,502,26),12.5);vana(m,yz(830,470,26),12.5);c=yz(788,374,20);m.sil(c+Vector((3,0,0)),c-Vector((3,0,0)),10,None,CELIK,24);m.sil((0,0,ZC+R_-2),(0,0,ZC+R_+5),12,None,PIRINC,24)
H_=[Vector((-40+math.cos(i*.42)*(46+i*.25),70+math.sin(i*.42)*(46+i*.25),4+i*.16)) for i in range(48)];m.yol([(-60,30,ZC-140),(-70,40,40),(-30,70,12)]+H_,3.2,CELIK,8);O.append(m.yaz('Kure'))
# --- ikmal ünitesi 90 x 126 x 78
m=M();F=(0,0,640,900);m.kutu(-39,39,-45,45,16,142,.9,dict(on=F,yan=(650,0,370,900),ust=(650,0,370,380)),2);fi=lambda px,py:yer(px,py,F,-45,45,16,142)
from numpy import array,linalg
def ks(s,w_,h_):
    d=[(0,0),(w_,0),(w_,h_),(0,h_)];A=[];B=[]
    for (x,y),(u,v) in zip(s,d): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    h=linalg.solve(array(A,float),array(B,float));return lambda px,py:((h[0]*px+h[1]*py+h[2])/(h[6]*px+h[7]*py+1),(h[3]*px+h[4]*py+h[5])/(h[6]*px+h[7]*py+1))
k_=ks([(360,190),(795,138),(772,898),(362,1050)],640,900);K=lambda px,py:fi(*k_(px,py))
for px,py in((482,325),(630,303)): a,z=K(px,py);simit(m,(-40,a,z),12.4,1.6,PIRINC,36,8)
a,z=K(538,535);vana(m,(-50,a,z),14);m.sil((-39,a,z),(-50,a,z),3.2,None,CELIK,12);a,z=K(692,500)
n0=len(m.b.faces);vana(m,(-50,a,z),14);m.b.faces.ensure_lookup_table()
for f in m.b.faces[n0:]:
    for l in f.loops:
        u,v=l[m.uv].uv
        if u*8>7: l[m.uv].uv=((u*8-7+6)/8,v)          # sarı boya
m.sil((-39,a,z),(-50,a,z),3.2,None,CELIK,12);a,z=K(425,440);m.sil((-43,a,z-7),(-43,a,z+7),2.6,None,PIRINC,10);m.yol([(-43,a,z-7),(-43,a,z-22),(-39,a-3,z-25)],1.2,PIRINC,8)
for x in(-28,28):
    for y in(-34,34): m.sil((x,y,0),(x,y,2),13,None,CELIK,4);m.sil((x,y,2),(x,y,17),7,8.5,CELIK,4)
for x in(-34,34):
    for y in(-40,40): simit(m,(x,y,148),4.2,1.4,KREM,18,6)
for x,z,r in((12,44,7),(-12,34,8.5)):
    m.sil((x,-45,z),(x,-49,z),r*1.5,None,CELIK,16);m.sil((x,-49,z),(x,-62,z),r*.8,None,PIRINC,8);m.yol([(x,-60,z),(x,-78,z-1),(x-4,-98,z-12),(x-14,-116,8),(x-34,-130,5),(x-62,-134,5),(x-92,-120,5),(x-110,-88,5)],r*.62,CELIK,12)
O.append(m.yaz('Ikmal'))
# --- üs kapısı 186 x 241; +X dışarı (eski SM_MB_Kapak'ın yeri ve ekseni)
m=M();KW,KH=186.,241.;fu=lambda p,n=None:((1.5+(p.y/KW+.5)*749)/1024,1-(1.5+(1-p.z/KH)*949)/1024)
def ko(x0,x1,y0,y1,r,X,n=7):
    P=[]
    for cx,cy,a0 in((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
        for i in range(n+1): t=math.radians(a0+90*i/n);P.append((X,((cx+r*math.cos(t))/752-.5)*KW,(1-(cy+r*math.sin(t))/952)*KH))
    return P
L=[ko(1,751,1,951,138,5),ko(1,751,1,951,138,-7.5),ko(4,748,4,948,136,-8.2),ko(38,712,38,914,112,-8.2),ko(42,708,42,910,110,-11.5),ko(58,694,54,900,102,-11.5),ko(66,684,92,850,84,-3),ko(114,650,98,844,74,-3),ko(120,644,104,838,70,-5.4)]
b=bmesh.new();H=[[b.verts.new(p) for p in l] for l in L]
for a,c in zip(H,H[1:]):
    for k in range(len(a)): b.faces.new((a[k],a[(k+1)%len(a)],c[(k+1)%len(a)],c[k]))
b.faces.new(H[-1]);b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);b.faces.ensure_lookup_table()
if b.faces[-1].normal.x>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
m.ekle(b,fu);kp=lambda px,py:(((px-140)/746-.5)*KW,(1-(py-40)/946)*KH)
levha(m,[(5,-KW/2+12,8),(5,KW/2-12,8),(5,KW/2-12,KH-8),(5,-KW/2+12,KH-8)],m.renk(KREM));n0=len(m.b.faces);m.b.faces.ensure_lookup_table();m.b.faces[n0-1].normal_flip()
y,z=kp(633,294);simit(m,(-6.5,y,z),19,2.2,KREM,36,8);y,z=kp(512,512);simit(m,(-16,y,z),31,2.3,KIRMIZI,48,10)
for k in range(6): t=k*math.pi/3+math.pi/2;m.sil((-15,y+6*math.cos(t),z+6*math.sin(t)),(-16,y+31*math.cos(t),z+31*math.sin(t)),2.6,1.8,KIRMIZI,8)
m.sil((-18,y,z),(-14,y,z),9,None,KIRMIZI,24);m.sil((-20,y,z),(-5,y,z),4.6,None,CELIK,16);m.sil((-8.5,y,z),(-5,y,z),14,None,CELIK,24)
for px,py in((330,280),(330,745)): a,z=kp(px,py);m.kutu(-10,-5,a-20,a+17,z-5,z+5,.8,{},1);m.sil((-9,kp(228,py)[0],z-9),(-9,kp(228,py)[0],z+9),3.2,None,CELIK,12)
for py in(290,514,745): a,z=kp(800,py);m.kutu(-10.5,-5,a-13,a+3,z-3,z+3,.6,dict(rk=CELIK),1)
a,z=kp(648,752);m.sil((-11,a,z),(-5,a,z),12,None,PIRINC,28);m.sil((-9,a,z+10),(-9,a,z+26),4,2.4,PIRINC,12);m.yol([(-9,a-8,z),(-9,a-19,z),(-9,a-19,z-16)],2.2,PIRINC,8)
O.append(m.yaz('UsKapi'));O[-1].data.transform(Matrix.Rotation(math.pi,4,'Z'))
# --- sigorta kutusu 62 x 86 x 26, önü -X
m=M();F=(0,0,620,860);m.kutu(-13,13,-31,31,0,86,1.2,dict(on=F,yan=(630,0,200,860),ust=None),2);fs=lambda px,py:yer(px,py,F,-31,31,0,86);k_=ks([(200,188),(764,226),(762,924),(203,980)],620,860);K=lambda px,py:fs(*k_(px,py))
(a,z1),(c,z0)=K(432,236),K(746,905);m.kutu(-18,-13.2,a,c,z0,z1,.8,dict(),2);levha(m,[(-18.05,a,z0),(-18.05,c,z0),(-18.05,c,z1),(-18.05,a,z1)],lambda p,n:((1.5+(p.y/62+.5)*617)/1024,1-(1.5+(1-p.z/86)*857)/1024))
y,z=K(620,400);simit(m,(-18.4,y,z),6.2,.8,BAK,28,8);y,z=K(552,597);m.kutu(-21,-18,y-4,y+4,z-9,z+9,.5,dict(rk=KIRMIZI),1)
for s in(-1,1): m.yol([(-18,y+s*3.4,z+8),(-24,y+s*3.4,z+7),(-24,y+s*3.4,z-7),(-18,y+s*3.4,z-8)],.5,CELIK,8)
for yy,r,rk in((-20,4.2,CELIK),(-9,2.0,KAUCUK),(15,4.6,CELIK)):
    for z0,z1 in((86,122),(0,-36)): m.sil((0,yy,z0),(0,yy,z0+(6 if z1>0 else -6)),r*1.35,None,CELIK,14);m.sil((0,yy,z0),(0,yy,z1),r,None,rk,14)
for y in(-26,26):
    for z in(-4,90): m.kutu(11,13,y-4,y+4,z-5,z+5,.6,{},1)
O.append(m.yaz('Sigorta'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((60,-170,0,0),(-60,20,0,-18),(60,190,0,180),(-120,130,60,10))").replace("cm.location=(-120,-8,52)","cm.location=(-760,-40,190)").replace("(0,4,12)","(0,0,150)").replace("cd.lens=42","cd.lens=42").replace("energy=260000","energy=9000000").replace("(-80,-110,130)","(-500,-300,500)").replace("samples=24","samples=12")
exec(_t)
