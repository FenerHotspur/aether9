# Gösterge panosu ve etiketler. Önü -X. python3 Tools/a9_alet8_mesh.py [önizleme.jpg]
import os,sys,json
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);exec('def bolge'+open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read().split("def bolge")[1].split('# --- AETHER-9 CORE')[0]);exec('def levha'+open(_d+'/a9_alet3_mesh.py',encoding='utf-8').read().split('def levha')[1].split('# --- üçlü')[0])
# --- pano 72 x 50 x 5; kadran çapı 20: dış halka öne çıkar, kâğıt 1.6 cm içeride. Merkezler: y = -23, 0, 23; z = 36.5, 13.5
m=M();m.kutu(-3,0,-36,36,0,50,1.,{},3)
for y in(-34,-11.5,11.5,34):
    for z in(2,48): m.sil((-3,y,z),(-3.5,y,z),.7,None,CELIK,6)
def halka(P,c,uv,n=40):
    b=bmesh.new();H=[[b.verts.new((x,c[0]+r*math.sin(2*math.pi*k/n),c[1]+r*math.cos(2*math.pi*k/n))) for k in range(n)] for x,r in P]
    for A,C in zip(H,H[1:]):
        for k in range(n): b.faces.new((A[k],A[(k+1)%n],C[(k+1)%n],C[k])).smooth=True
    b.faces.new(H[-1]);b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);b.faces.ensure_lookup_table()
    if b.faces[-1].normal.x>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
    m.ekle(b,uv)
for n in range(6):
    cy,cz=(-23,0,23)[n%3],(36.5,13.5)[n//3];ox,oz=(n%3)*341+170,(n//3)*341+170
    uv=lambda p,no,cy=cy,cz=cz,ox=ox,oz=oz:((ox+(p.y-cy)/10*160)/1024,1-(oz-(p.z-cz)/10*160)/1024)
    halka([(-3,10),(-4.2,10),(-4.9,9.6),(-4.9,9.1),(-4.5,8.9),(-4.6,7.9),(-5.1,7.5),(-5.1,7.15),(-3.4,6.95),(-3.4,.01)],(cy,cz),uv)
O.append(m.yaz('Panel'))
m=M();b=bmesh.new();P=[(-.42,-1.9),(.42,-1.9),(.30,-.3),(.16,3.5),(0,5.9),(-.16,3.5),(-.30,-.3)];f=[b.verts.new((-.12,y,z)) for y,z in P];q=[b.verts.new((0,y,z)) for y,z in P];b.faces.new(f);[b.faces.new((f[k],f[(k+1)%7],q[(k+1)%7],q[k])) for k in range(7)];b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);b.faces.ensure_lookup_table()
if b.faces[0].normal.x>0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
m.ekle(b,m.renk(BAK));m.sil((.2,0,0),(-.5,0,0),.75,.6,CELIK,18);O.append(m.yaz('Ibre'))
# --- etiketler: ince levha (yazılı yüz) ya da boya (tek yüz)
Y=json.load(open(D+'Doku/isaret.json'));BOY=dict(Yama=24,Cikis=32,Duman=30,Basinc=44,Ok=70,Oklar=90,Bol1=26,Bol2=26,Bol3=26,Bol4=26)
for ad,(X,Z,w,h) in Y.items():
    m=M();W=BOY[ad];H=W*h/w;uv=lambda p,n:((X+(p.y/W+.5)*w)/1024,1-(Z+(.5-p.z/H)*h)/1024);x=-.35 if ad in('Cikis','Basinc') else -.12
    levha(m,[(x,-W/2,-H/2),(x,W/2,-H/2),(x,W/2,H/2),(x,-W/2,H/2)],uv)
    if x<-.3:
        for a,c in(((-W/2+.6,-H/2+.4),(W/2-.6,-H/2+.4)),((W/2-.4,-H/2+.6),(W/2-.4,H/2-.6)),((W/2-.6,H/2-.4),(-W/2+.6,H/2-.4)),((-W/2+.4,H/2-.6),(-W/2+.4,-H/2+.6))):
            b=bmesh.new();v=[b.verts.new(p) for p in((x,*a),(x,*c),(0,*c),(0,*a))];b.faces.new(v);b.faces.new([b.verts.new(p.co) for p in v][::-1]);b.normal_update();m.ekle(b,uv)
    O.append(m.yaz('Is_'+ad))
json.dump({o.name:len(o.data.polygons) for o in O},open('/tmp/al8.json','w'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((0,0,0,0),(-3.6,23,36.5,0),(0,62,36,0),(0,-62,38,0),(0,-62,10,0),(0,68,12,0),(0,0,64,0),(0,0,80,0),(0,110,20,0),(0,140,20,0))").replace("cm.location=(-120,-8,52)","cm.location=(-120,-30,46)").replace("(0,4,12)","(0,4,32)").replace("cd.lens=42","cd.lens=30").replace("energy=260000","energy=500000").replace("a.name[5:]","('Isaret' if 'Is_' in a.name else a.name[5:].replace('Ibre','Panel'))")
_t=_t.replace("b.inputs['Roughness'].default_value=.45","b.inputs['Roughness'].default_value=.45;('Is_' in a.name) and (N.links.new(t.outputs[1],b.inputs['Alpha']),[N.links.remove(l) for l in b.inputs['Metallic'].links])")
exec(_t)
