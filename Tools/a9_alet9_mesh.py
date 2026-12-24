# Şişme barınak HAB-01: taban yarıçapı 330, yükseklik 330; kapısı -X'te. python3 Tools/a9_alet9_mesh.py [önizleme.jpg]
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_s=open(_d+'/a9_alet_mesh.py',encoding='utf-8').read();exec(_s.split('# --- osiloskop')[0]);exec('def bolge'+open(_d+'/a9_alet2_mesh.py',encoding='utf-8').read().split("def bolge")[1].split('# --- AETHER-9 CORE')[0]);exec('def levha'+open(_d+'/a9_alet3_mesh.py',encoding='utf-8').read().split('def levha')[1].split('# --- üçlü')[0])
m=M();N_,RB,ZB,HT=10,300.,62.,262.;px=lambda x,y:(x/1024,1-y/1024)
SAT=[0,.095,.22,.395,.60,.825,1.]                        # dikiş sıraları (resimdeki yerleri)
def nok(t,s):                                             # t: tepeden kenara 0..1, s: dilimde -1..1; yastık gibi şişkin
    k=max(q for q in range(6) if t>=SAT[q]-1e-9);w=(t-SAT[k])/(SAT[k+1]-SAT[k]);sis=(math.sin(math.pi*min(1,max(0,w)))**.55)*13*min(1,t*3)+(1-abs(s)**2.6)*11*min(1,t*2)
    f=math.radians(4+88*t);r=RB*math.sin(f);z=HT*math.cos(f);n=Vector((math.sin(f)/RB,math.cos(f)/HT)).normalized();return r+n.x*sis,ZB+z+n.y*sis
for g in range(N_):
    c=math.pi+(g+.5)*2*math.pi/N_ if 0 else math.pi+g*2*math.pi/N_;col={1:602,2:301,5:301,8:301}.get(g,0);b=bmesh.new();NU,NV=8,30;P={}
    T=sorted({SAT[q]+(SAT[q+1]-SAT[q])*w for q in range(6) for w in(0,.12,.35,.65,.88)}|{1.})
    for i,t in enumerate(T):
        for j in range(NU+1):
            s=-1+2*j/NU;r,z=nok(t,s);a=c+s*math.pi/N_;P[i,j]=(b.verts.new((r*math.cos(a),r*math.sin(a),z)),(s,t))
    for i in range(len(T)-1):
        for j in range(NU): b.faces.new((P[i,j][0],P[i+1,j][0],P[i+1,j+1][0],P[i,j+1][0])).smooth=True
    b.normal_update();bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
    if sum(f.normal.dot(f.calc_center_median()-Vector((0,0,ZB))) for f in b.faces)<0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
    H={tuple(round(q,3) for q in v.co):k for v,k in P.values()}
    def uv(p,n,col=col,H=H): s,t=H[tuple(round(q,3) for q in p)];return px(col+150-s*147,12+t*745)      # resim dışarıdan bakınca doğru okunur
    m.ekle(b,uv)
    # kayış: dilimlerin arasında, düz şerit; tokası ve germe kolu
    a=c+math.pi/N_;L=[]
    b=bmesh.new()
    for t in T:
        r,z=nok(t,1.);r+=2.5;z+=1.;e=Vector((-math.sin(a),math.cos(a),0))*5.5;q=Vector((r*math.cos(a),r*math.sin(a),z));L.append((b.verts.new(q-e),b.verts.new(q+e)))
    for A,C in zip(L,L[1:]): b.faces.new((A[0],C[0],C[1],A[1]))
    b.normal_update()
    if sum(f.normal.dot(f.calc_center_median()-Vector((0,0,ZB))) for f in b.faces)<0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
    m.ekle(b,m.renk(HAKI))
    for t in(.33,.62):
        r,z=nok(t,1.);q=Vector(((r+4)*math.cos(a),(r+4)*math.sin(a),z+1));m.sil(q-Vector((-math.sin(a),math.cos(a),0))*8,q+Vector((-math.sin(a),math.cos(a),0))*8,4.5,None,CELIK,6)
    q=Vector((math.cos(a),math.sin(a),0));m.sil(q*318+Vector((0,0,72)),q*334+Vector((0,0,8)),6,None,CELIK,4);m.sil(q*313+Vector((0,0,46)),q*313+Vector((0,0,84)),8,None,CELIK,4)
# taban halkası, tehlike şeridi, ayak
def hal(P,uv,n=60):
    b=bmesh.new();H=[[b.verts.new((r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n),z)) for k in range(n)] for r,z in P]
    for A,C in zip(H,H[1:]):
        for k in range(n): b.faces.new((A[k],A[(k+1)%n],C[(k+1)%n],C[k])).smooth=True
    b.normal_update()
    if sum(f.normal.dot(Vector((f.calc_center_median().x,f.calc_center_median().y,40.))) for f in b.faces)<0: bmesh.ops.reverse_faces(b,faces=b.faces[:])
    m.ekle(b,uv)
an=lambda p:(math.atan2(p.y,p.x)/(2*math.pi)+.5)
dal=lambda u:abs((u*18)%2-1)
hal([(318,6),(312,52)],lambda p,n:px(202+196*dal(an(p)),818+136*(1-(p.z-6)/46)));hal([(313,52),(317,53),(317,67),(311,68),(300,66)],lambda p,n:px(203+412*dal(an(p)),770+40*(1-min(1,max(0,(p.z-52)/15)))))
hal([(360,-6),(360,3),(318,7)],lambda p,n:px(203+412*dal(an(p)),770+40*min(1,max(0,(math.hypot(p.x,p.y)-318)/42))));hal([(20,ZB+HT+6),(16,ZB+HT+12),(.1,ZB+HT+13)],m.renk(CELIK),20)
# hava kilidi: yatay silindir; kapı yüzü resimden
CZ=132.;m.sil((-262,0,CZ),(-418,0,CZ),92,None,CELIK,36,uv=lambda p,n:px(627+196*abs(((math.atan2(p.y,p.z-CZ)/math.pi)*2)%2-1),770+186*min(1,max(0,(p.x+418)/156))))
for x,r in((-418,99),(-408,99),(-300,98),(-290,98)): m.sil((x,0,CZ),(x-6,0,CZ),r,None,CELIK,36)
b=bmesh.new();v=[b.verts.new((-424.5,92*math.sin(2*math.pi*k/40),CZ+92*math.cos(2*math.pi*k/40))) for k in range(40)];f=b.faces.new(v);b.normal_update();f.normal.x>0 and f.normal_flip();m.ekle(b,lambda p,n:px(95+p.y/92*93,863-(p.z-CZ)/92*93))
m.b.faces.ensure_lookup_table();simit(m,(-430,0,CZ),24,2.6,CELIK,28,8)
for k in range(3): a=k*math.pi/3;m.sil((-430,-24*math.cos(a),CZ-24*math.sin(a)),(-430,24*math.cos(a),CZ+24*math.sin(a)),1.6,None,CELIK,8)
m.sil((-422,0,CZ),(-433,0,CZ),5,None,CELIK,12);m.yol([(-300,60,CZ+76),(-300,66,CZ+90),(-395,66,CZ+90),(-395,60,CZ+76)],2.2,CELIK,8)
for q,(x,w) in enumerate(((-455,34),(-482,20))): m.kutu(x-14,x+14,-60,60,w-5,w,1,{},1)
O.append(m.yaz('Kubbe'))
_t=_s.split("m.ekle(b,et)")[1].split("O.append(m.yaz('Tup'))\n")[1]
_t=_t.replace("((20,0,0,0),(4,-38,0,-18),(-8,30,0,22),(-16,-14,0,-12),(0,49,0,24),(-24,8,0,70))","((0,0,0,-35),)").replace("cm.location=(-120,-8,52)","cm.location=(-1350,-150,330)").replace("(0,4,12)","(-40,0,150)").replace("cd.lens=42","cd.lens=48").replace("energy=260000","energy=26000000").replace("(-80,-110,130)","(-700,-900,1000)").replace("(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)","(-3000,-3000,0),(3000,-3000,0),(3000,3000,0),(-3000,3000,0)")
exec(_t)
