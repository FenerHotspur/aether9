# Arıza direği: uyarı lambası, açılan kutu, yanmış parçalar. Önü -X. python3 Tools/a9_alet6_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);exec('def bolge'+open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read().split("def bolge")[1].split('# --- AETHER-9 CORE')[0]);exec('def levha'+open(_d+'/a9_alet3_mesh.py',encoding='utf-8').read().split('def levha')[1].split('# --- üçlü')[0])
# --- lamba 20 x 20 x 7; pivot arkanın ortası; mercek çerçeveden 1.2 cm içeride
m=M();L=20.;fl=lambda p,n=None:((1.5+(p.y/L+.5)*253)/1024,1-(1.5+(.5-p.z/L)*253)/1024);x0,x1,z0,z1=-.57*L/2,.57*L/2,-.60*L/2,.60*L/2
m.kutu(-5,0,-L/2,L/2,-L/2,L/2,.5,{},2)
levha(m,[(-5.05,x0,z0),(-5.05,x1,z0),(-5.05,x1,z1),(-5.05,x0,z1)],fl)
b=bmesh.new();H=[]
for x,q in((-5.0,(x0,x1,z0,z1)),(-6.6,(x0-.3,x1+.3,z0-.3,z1+.3)),(-6.4,(-L/2+.2,L/2-.2,-L/2+.2,L/2-.2)),(-4.5,(-L/2,L/2,-L/2,L/2))): H.append([b.verts.new((x,y,z)) for y,z in((q[0],q[2]),(q[1],q[2]),(q[1],q[3]),(q[0],q[3]))])
for A,C in zip(H,H[1:]):
    for k in range(4): b.faces.new((A[k],A[(k+1)%4],C[(k+1)%4],C[k]))
b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);b.faces.ensure_lookup_table()
if b.faces[4].normal.x>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
m.ekle(b,fl)
for y in(-.40,.40):
    for z in(-.40,.40): m.sil((-6.4,y*L,z*L),(-7.0,y*L,z*L),.75,None,CELIK,6)
O.append(m.yaz('Uyari'))
# --- direk ve kutu: kutu 40 x 52 x 15, alt kenarı 82 cm'de; önü açık
m=M();P0=lambda X,Y,w,h:(X,Y,w,h);ZA,ZU,YB=82.,134.,20.
m.sil((4,0,0),(4,0,160),3.2,None,CELIK,12);m.sil((4,0,0),(4,0,2),17,None,CELIK,4)
for q in((-13,-13),(13,-13),(13,13),(-13,13)): m.sil((4+q[0],q[1],0),(4+q[0],q[1],4),1.6,None,BAK,6)
m.yol([(4,0,60),(4,14,40),(6,30,8),(10,52,2),(18,90,2),(20,140,1)],1.6,KAUCUK,8);m.kutu(-1,2,-11,11,140,162,.6,{},1)
ic=lambda p,n:((260+(p.y/40+.5)*298)/1024,1-(201+(1-(p.z-ZA)/52)*397)/1024)
m.kutu(-1,1,-YB,YB,ZA,ZU,.4,{},1);levha(m,[(-1.1,-19,ZA+1),(-1.1,19,ZA+1),(-1.1,19,ZU-1),(-1.1,-19,ZU-1)],ic)
for a in((-15,1,-YB,-YB+1,ZA,ZU),(-15,1,YB-1,YB,ZA,ZU),(-15,1,-YB,YB,ZA,ZA+1),(-17,1,-YB-1,YB+1,ZU-1,ZU+.6)): m.kutu(*a,.3,{},1)
# şalterler: siyah gövde, çıkmış düğme ve beyaz-kırmızı halka gerçek hacim
for n,(X,Y,w,h,y,cik) in enumerate(((410,0,98,170,-12.5,3.6),(510,0,99,170,-4.2,1.6),(610,0,68,171,4.1,3.6))):
    z=119;m.kutu(-7,-1,y-3.4,y+3.4,z-5,z+4.5,.4,dict(on=(X+3,Y+56,w-6,h-78),yan=(X+3,Y+56,w-6,h-78),rk=KAUCUK),1);m.sil((-4,y,z+4.5),(-4,y,z+5.2),2.0,None,KREM,14);m.sil((-4,y,z+5.2),(-4,y,z+5.6),2.0,None,KIRMIZI,14);m.sil((-4,y,z+5.5),(-4,y,z+5.8+cik),1.1,None,KAUCUK,12)
# cam sigortalar: silindir, resmi çevresine sarılı
def cam(m,y0,z,Y,x=-3.6): m.sil((x,y0,z),(x,y0+17,z),1.9,None,PIRINC,18,uv=lambda p,n:((201+min(max((p.y-y0)/17,0),1)*201)/1024,1-(Y+2+(.5-max(min((p.z-z)/3.9,.5),-.5))*43)/1024))
for z in(105.6,100.6,95.6):
    for e in(-13.4,.4): m.kutu(-3.4,-1,e-1.1,e+1.1,z-2.3,z+2.3,.2,dict(rk=PIRINC),1)
# yanmış iki şalter ve erimiş düğme
for X,y in((0,8.4),(100,15)): m.kutu(-2,-1,y-2.9,y+2.9,92,102.2,.25,dict(on=(X+2,2,93,164)),1);m.sil((-2,y,97.6),(-3.1,y,97.6),1.5,None,CELIK,6);m.sil((-3.1,y,97.6),(-6.6,y,99.6),.55,.75,CELIK,10)
m.sil((-1,-11,87.6),(-4,-11,87.6),2.9,2.6,BAK,22,.05);m.sil((-1,0,87.6),(-3.2,0,87.6),2.6,None,PIRINC,6)
# kopmuş kablo: telleri dağılmış
import random;rr=random.Random(3);m.yol([(-1.5,14,117),(-4,14,113),(-7,12.5,110)],.75,HAKI,8);m.yol([(-1.5,17,125),(-3,16.5,120),(-1.5,14,117)],.75,HAKI,8);m.yol([(-2,11,86),(-6,11.5,90),(-8,11.4,94)],.75,KAUCUK,8)
for c,d in(((-7,12.5,110),(-.55,-.35,-.8)),((-8,11.4,94),(-.4,0,.95))):
    for q in range(9): v=Vector(d)+Vector((rr.uniform(-.45,.45),rr.uniform(-.6,.6),rr.uniform(-.3,.3)));e=Vector(c);m.yol([e,e+v*1.4,e+v*rr.uniform(2.2,3.4)+Vector((0,rr.uniform(-.5,.5),rr.uniform(-.5,.5)))],.11,PIRINC,4)
O.append(m.yaz('ArizaKutu'))
for ad,Y in(('SigortA',0),('SigortB',60)): m=M();cam(m,0,0,Y,0);O.append(m.yaz(ad))
# --- kapak: menteşesi y=0'da, 40 cm sağa uzanır
m=M();m.kutu(-1.4,0,.2,39.8,0,51,.5,{},2);m.kutu(-2.0,-1.3,4,36,5,46,.5,{},2);m.sil((-1.3,35.6,25),(-4,35.6,25),1.5,None,CELIK,14);m.kutu(-5,-4,34.6,36.6,19,31,.4,dict(rk=KIRMIZI),2)
for z in(8,43): m.sil((-.7,0,z-3),(-.7,0,z+3),.8,None,CELIK,10)
O.append(m.yaz('ArizaKapak'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((-1,0,151,0),(0,0,0,0),(-3.6,15,105.6,0),(-3.6,15,95.6,0),(-15,-20,83,115))").replace("cm.location=(-120,-8,52)","cm.location=(-120,30,128)").replace("(0,4,12)","(0,0,118)").replace("cd.lens=42","cd.lens=46").replace("energy=260000","energy=420000").replace("(-80,-110,130)","(-140,90,230)").replace("a.name[5:]","a.name[5:].replace('ArizaKapak','ArizaKutu').replace('SigortA','ArizaKutu').replace('SigortB','ArizaKutu')").replace("sc.render.resolution_x=1400","sc.render.resolution_x=1100").replace("sc.render.resolution_y=760","sc.render.resolution_y=900")
exec(_t)
