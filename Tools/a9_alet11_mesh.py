# Monitörler: gövde sahibin resminden, ekran ayrı bombeli cam (SM_AL_Cam, 1 x 1 cm ölçeklenir). python3 Tools/a9_alet11_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);exec('def bolge'+open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read().split("def bolge")[1].split('# --- AETHER-9 CORE')[0]);exec('def levha'+open(_d+'/a9_alet3_mesh.py',encoding='utf-8').read().split('def levha')[1].split('# --- üçlü')[0])
px=lambda x,y:(x/1024,1-y/1024)
def cerceve(m,F,b,bx,uv,t=1.1):                          # ekran çevresinde çıkıntılı çerçeve
    (a0,z1),(a1,z0)=b;x=bx;h=[(x,a0,z0),(x,a1,z0),(x,a1,z1),(x,a0,z1)]
    for q in((x-t,x,a0-.9,a0,z0-.9,z1+.9),(x-t,x,a1,a1+.9,z0-.9,z1+.9),(x-t,x,a0-.9,a1+.9,z1,z1+.9),(x-t,x,a0-.9,a1+.9,z0-.9,z0)): m.kutu(*q,.35,dict(rk=BAK),2)
# --- üçlü banka 100 x 44 x 20
m=M();F=(0,0,1000,440);m.kutu(-10,10,-50,50,0,44,1.0,dict(on=F),3);Y=lambda x,y:yer(x,y,F,-50,50,0,44)
for x0,y0,x1,y1 in((40,68,292,298),(334,62,608,300),(660,56,966,300)): cerceve(m,F,(Y(x0,y0),Y(x1,y1)),-10,None)
for k,(x,y) in enumerate(((60,370),(112,370),(366,374),(422,374),(705,378),(765,378))): a,z=Y(x,y);m.sil((-10,a,z),(-11.6,a,z),1.55,1.4,BAK,20,.06)
for x in(165,478,822): a,z=Y(x,372);m.kutu(-11.4,-10,a-1.5,a+1.5,z-2.6,z+2.6,.3,dict(rk=KIRMIZI),1);m.sil((-11.2,a,z-.6),(-13.2,a,z+.5),.36,.5,CELIK,8)
for s in(-1,1):
    for z in(12,30): m.kutu(-2,2,s*50 if s>0 else -54,54 if s>0 else -50,z-2.5,z+2.5,.4,dict(rk=CELIK),1)
    for d in(0,3): m.yol([(-4+d,s*50,34-d*2),(-4+d,s*55,33-d*2),(-4+d,s*57,26),(-4+d,s*56,10),(-4+d,s*53,6)],.8,CELIK,8)
O.append(m.yaz('Uclu'))
# --- tavandan asılı radar: gövde 34 x 34 x 26, kolu yukarı 62 cm; pivot tavan flanşı
m=M();F=(0,0,600,600);Z=-96.;m.kutu(-13,13,-17,17,Z,Z+34,1.2,dict(on=F,yan=(612,4,380,590),ust=(612,4,380,400)),3);Y=lambda x,y:yer(x,y,F,-17,17,Z,Z+34);a,z=Y(196,232)
b=bmesh.new();n=36;H=[]
for x,r,kes in((-13,12.6,0),(-20.5,13.2,1),(-20.5,12.5,1),(-13.2,11.9,0)): H.append([b.verts.new((x+(1.9*max(0,-math.cos(t))+.7*math.sin(3*t))*kes,a+r*math.sin(t),z+r*math.cos(t))) for t in[2*math.pi*k/n for k in range(n)]])
for A,C in zip(H,H[1:]):
    for k in range(n): b.faces.new((A[k],A[(k+1)%n],C[(k+1)%n],C[k])).smooth=True
b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);m.ekle(b,m.renk(KAUCUK))
for x,y,r in((505,92,2.3),(520,235,1.7),(526,382,1.7),(522,520,2.4),(64,526,2.0)): q,w=Y(x,y);m.sil((-13,q,w),(-15.6,q,w),r,r*.9,CELIK if r>1.8 else BAK,22,.05)
m.sil((0,0,0),(0,0,-2.6),12,None,BAK,32);m.sil((0,0,-2.6),(0,0,-5),7.5,6.5,BAK,28)
for k in range(6): t=k*math.pi/3;m.sil((9.6*math.cos(t),9.6*math.sin(t),-2.6),(9.6*math.cos(t),9.6*math.sin(t),-3.8),1.0,None,CELIK,6)
for A,C,r in(((0,0,-5),(0,0,-14),2.6),((0,0,-14),(0,13,-34),2.4),((0,13,-34),(0,0,-52),2.4),((0,0,-52),(0,0,-62),2.6)): m.sil(A,C,r,None,BAK,4)
for c in((0,0,-14),(0,13,-34),(0,0,-52)): m.sil((-4.6,c[1],c[2]),(4.6,c[1],c[2]),3.4,None,CELIK,22);m.sil((-6.4,c[1],c[2]),(-4.6,c[1],c[2]),1.5,None,CELIK,6)
m.yol([(3,4,-4),(5,8,-12),(6,17,-28),(7,18,-44),(8,16,-60),(13,17,-72),(14,17,-88)],.9,HAKI,8);O.append(m.yaz('Radar'))
# --- kamera monitörü 38 x 39 x 38
m=M();F=(0,0,620,640);m.kutu(-19,19,-19,19,0,39,1.0,dict(on=F,yan=(632,4,384,630),ust=(640,250,360,150)),3);Y=lambda x,y:yer(x,y,F,-19,19,0,39);cerceve(m,F,(Y(46,58),Y(566,492)),-19,None)
for x in(270,318,364): q,w=Y(x,572);m.sil((-19,q,w),(-20.6,q,w),1.05,.95,CELIK,16,.06)
for k in range(6): q,w=Y(68+k*29,584);m.kutu(-20.1,-19,q-.72,q+.72,w-.8,w+.8,.15,dict(rk=PIRINC),1)
for y in(-7,7): m.kutu(-2,2,y-1,y+1,39,42,.3,dict(rk=CELIK),1)
m.kutu(-1.2,1.2,-8.5,8.5,42,43.6,.4,dict(rk=CELIK),2);O.append(m.yaz('Kamera'))
# --- cam: 1 x 1 cm, bombeli, UV 0..1 (sol üst köşe 0,0)
m=M();b=bmesh.new();NU=12;V=[[b.verts.new((-.07*(1-abs(2*j/NU-1)**2.4)*(1-abs(2*i/NU-1)**2.4),j/NU-.5,i/NU-.5)) for j in range(NU+1)] for i in range(NU+1)]
for i in range(NU):
    for j in range(NU): b.faces.new((V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j])).smooth=True
b.normal_update()
b.faces.ensure_lookup_table()
if b.faces[0].normal.x>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
m.ekle(b,lambda p,n:(p.y+.5,p.z+.5));O.append(m.yaz('Cam'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((0,14,40,10),(-10,-38,132,-16),(0,-10,0,-14),(200,0,0,0))").replace("cm.location=(-120,-8,52)","cm.location=(-190,-20,72)").replace("(0,4,12)","(0,2,62)").replace("cd.lens=42","cd.lens=38").replace("energy=260000","energy=700000").replace("a.name[5:]","a.name[5:].replace('Cam','Uclu')")
exec(_t)
