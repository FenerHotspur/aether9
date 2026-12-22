# VisualEvolution modelleri (Blender bpy), tamami bu projede uretildi: kask ici, vizor cami, inis isareti.
# python3 Tools/a9_ve_mesh_uret.py Kaynak_Varliklar/VisualEvolution/Modeller       Olculer metre; +X ileri, +Z yukari.
import sys,math,os
sys.argv=[sys.argv[0],sys.argv[1],'-']
import bpy
_=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_er_mesh_uret.py'),encoding='utf-8').read().split('# ---- Komuta modulu')[0]
exec(_)
E=.45;N=112
def halka(x,ty,tz,dz=-.012):
    r=[]
    for i in range(N):
        a=2*pi*i/N;c,s=math.cos(a),math.sin(a)
        r.append((x,x*ty*math.copysign(abs(c)**E,c),x*(tz*math.copysign(abs(s)**E,s)+dz)))
    return r
def serit(ad,hs,mat):
    V=[p for h in hs for p in h];F=[];U=[]
    for j in range(len(hs)-1):
        for i in range(N):
            k=(i+1)%N;F.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i));U.append([(i/N*12,j/3),((i+1)/N*12,j/3),((i+1)/N*12,(j+1)/3),(i/N*12,(j+1)/3)])
    return mesh(ad,V,F,U,0,[mat])
def boru(ad,pts,r,mat,n=10):
    V=[];F=[];U=[];P=[Vector(p) for p in pts]
    for q,p in enumerate(P):
        t=(P[min(q+1,len(P)-1)]-P[max(q-1,0)]).normalized();u=t.cross(Vector((0,0,1))).normalized();w=t.cross(u)
        for i in range(n): a=2*pi*i/n;V.append(tuple(p+(u*math.cos(a)+w*math.sin(a))*r))
    for j in range(len(P)-1):
        for i in range(n): k=(i+1)%n;F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i));U.append([(0,0),(0,1),(1,1),(1,0)])
    return mesh(ad,V,F,U,0,[mat])
# ---- Kask ici: metal cerceve, conta, kumas dolgu, percin, iki mikrofon kolu
yeni()
serit('cerceve',[halka(.186,.892,.482),halka(.1825,.900,.488),halka(.179,.926,.507),halka(.176,.934,.513)],'VE_Metal')
serit('conta',[halka(.176,.934,.513),halka(.1745,.945,.521),halka(.171,.952,.527),halka(.168,.972,.541)],'VE_Conta')
serit('dolgu',[halka(.168,.972,.541),halka(.163,.985,.552),halka(.152,1.08,.635),halka(.138,1.32,.83),halka(.122,1.85,1.22)],'VE_Dolgu')
h=halka(.1795,.913,.4975)
for i in range(0,N,8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.0017,location=h[i+4]);bpy.context.object.data.materials.append(bpy.data.materials['VE_Metal'])
for s in(-1,1):
    boru('kol',[(.128,s*.150,-.088),(.138,s*.128,-.084),(.146,s*.100,-.0805),(.150,s*.074,-.0775),(.152,s*.058,-.0765)],.0021,'VE_Metal')
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=12,radius=.0052,location=(.1525,s*.052,-.0765));o=bpy.context.object;o.scale=(1,1.5,1);o.data.materials.append(bpy.data.materials.get('VE_Kopuk') or bpy.data.materials.new('VE_Kopuk'))
    for p in o.data.polygons:p.use_smooth=True
yaz('SM_VE_KaskIci')
# ---- Vizor cami: kubbe, UV = ekran duzlemi
yeni();K=14;V=[(.232,0,-.012*.232)];F=[];U=[];uv=[(.5,.5)]
for j in range(1,K+1):
    r=j/K;x=.232-.045*r*r
    for i in range(N):
        a=2*pi*i/N;c,s=math.cos(a),math.sin(a);y,z=math.copysign(abs(c)**E,c)*r,math.copysign(abs(s)**E,s)*r
        V.append((x,x*.905*y,x*(.492*z-.012)));uv.append((.5+y*.5,.5+z*.5))
for i in range(N): F.append((0,1+i,1+(i+1)%N))
for j in range(K-1):
    for i in range(N): k=(i+1)%N;F.append((1+j*N+i,1+(j+1)*N+i,1+(j+1)*N+k,1+j*N+k))
mesh('v',V,F,[[uv[q] for q in f] for f in F],0,['VE_Vizor']);yaz('SM_VE_Vizor')
# ---- Inis isareti: ucayak, direk, yansitici bant, flas
yeni()
lathe('direk',[(.022,.12,0),(.022,1.5,1)],12,['VE_Direk'])
for i in range(3): lathe('bant%d'%i,[(.024,.45+i*.32,0),(.024,.60+i*.32,1)],12,['VE_Bant'])
for i in range(3): a=2*pi*i/3;boru('ayak',[(0,0,.42),(.22*math.cos(a),.22*math.sin(a),.2),(.46*math.cos(a),.46*math.sin(a),.0)],.014,'VE_Direk');kutu('t%d'%i,(.46*math.cos(a),.46*math.sin(a),.01),(.13,.13,.02),'VE_Direk',rz=a)
lathe('kafa',[(.05,1.5,0),(.06,1.53,.5),(.05,1.56,1)],14,['VE_Direk'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.07,location=(0,0,1.62));o=bpy.context.object;o.data.materials.append(bpy.data.materials.new('VE_Isik'))
for p in o.data.polygons:p.use_smooth=True
yaz('SM_VE_Isaret')
