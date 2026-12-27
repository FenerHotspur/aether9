# BOYA HARİTASI: aracın nereleri boya tutar ve tabancanın önündeki yüzey nerededir.   python3 Tools/a9_boya_harita.py
# Çıktı: Paket/Dis/T_DV_MayBoya.png (UV0, beyaz = boya tutar; cam, lastik, krom, lamba, pirinç, saat ve MAY yazısı tutmaz) + Content/Data/A9_Boya_May.bin
# Kaplama beş yüzden bakılır (sol, sağ, üst, ön, arka), 3 cm'lik kareler: 256 x 384. Sıra A9ExpeditionPaint.cpp ve M_DV_May ile aynıdır.
import bpy,numpy as np,cv2,struct,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Dis/';W,H,A=256,384,.03;X0,Z1,Y0=-6.6,3.03,-1.44;SONUC='SM_DV_May.fbx'
T=cv2.imread(K+'T_DV_May.png',-1);N=T.shape[0];h=cv2.cvtColor(T[:,:,:3],cv2.COLOR_BGR2HSV).astype('f');k=N/1400.
m=((h[...,1]<62)&(h[...,2]>92)).astype(np.uint8)      # beyaz boya, çıplak alüminyum: soluk ve açık; pas, sarı şerit, lastik, cam koyu ya da renkli
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(27*k),int(27*k))))      # panjur, menteşe, dikiş ve pas lekesi de boyanır: gerçek tabanca onları atlamaz
def dol(P,v=0): cv2.fillPoly(m,[np.int32(np.array(P)*k)],v)
def kare(a,b,c,d,v=0): dol([(a,b),(c,b),(c,d),(a,d)],v)
def yuv(x,y,r): cv2.circle(m,(int(x*k),int(y*k)),int(r*k),0,-1)
kare(966,1124,1390,1340);kare(0,1150,800,1350)      # renk kareleri, tekerler, saat, yazı
kare(1070,1282,1172,1334,0);kare(966,1282,1068,1334,1)
dol([(226,192),(262,106),(284,106),(262,192)]);dol([(276,206),(306,116),(410,114),(411,200),(300,208)])      # yan camlar
for x,y in((160,462),(848,464),(1062,464)): yuv(x,y,98)
kare(484,305,726,468);yuv(1233,340,16);kare(376,232,416,246)      # vana dolabı, kapı kolu
dol([(118,634),(372,634),(380,722),(114,722)]);kare(174,768,318,930);yuv(82,878,40);yuv(112,878,40);yuv(388,878,40);yuv(420,878,40);kare(20,936,472,984);kare(12,648,48,738);kare(446,648,480,738);kare(48,806,74,834);kare(420,806,448,834);kare(30,980,470,1110)      # ön cam, ızgara, farlar, tampon, aynalar
kare(526,898,594,934);kare(864,898,930,934);kare(505,998,952,1150);kare(508,700,542,770);kare(916,700,952,770)
m[:,:]=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));m=cv2.GaussianBlur(m*255,(0,0),1.6);cv2.imwrite(K+'T_DV_MayBoya.png',cv2.resize(m,(2048,2048),interpolation=cv2.INTER_AREA))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+SONUC)
V=[];F=[];U=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    d=o.data;d.calc_loop_triangles();b=len(V);M=o.matrix_world;V+=[M@v.co for v in d.vertices];u=d.uv_layers[0].data
    for t in d.loop_triangles: F.append(tuple(b+i for i in t.vertices));U.append([tuple(u[l].uv) for l in t.loops])
P=np.array([v[:] for v in V]);s=1. if P[:,2].max()<20 else .01;P*=s;print('sinir',P.min(0).round(2),P.max(0).round(2));V=[Vector(p) for p in P];bv=BVHTree.FromPolygons(V,F)
from mathutils.interpolate import poly_3d_calc
Q=np.zeros((H,W,7),np.float32);nb=0
def at(r,c,o,d):
    global nb
    p,n,i,_=bv.ray_cast(Vector(o),Vector(d))
    if p is None: return
    w=poly_3d_calc([V[j] for j in F[i]],p);uu=sum(a*q[0] for a,q in zip(w,U[i]));vv=sum(a*q[1] for a,q in zip(w,U[i]));z=m[int((1-vv)*N)%N,int(uu*N)%N]/255.
    if n.dot(Vector(d))>0: n=-n
    Q[r,c]=(*p,*n,z);nb+=z>.5
for r in range(96):
    z=Z1-(r+.5)*A
    for c in range(W): x=X0+(c+.5)*A;at(r,c,(x,3,z),(0,-1,0));at(96+r,c,(x,-3,z),(0,1,0))
    for c in range(96): y=Y0+(c+.5)*A;at(288+r,c,(3,y,z),(-1,0,0));at(288+r,128+c,(-9,y,z),(1,0,0))
    for c in range(W): x=X0+(c+.5)*A;at(192+r,c,(x,Y0+(r+.5)*A,5),(0,0,-1))
with open(R+'Content/Data/A9_Boya_May.bin','wb') as f: f.write(b'A9BY'+struct.pack('<II',W,H));f.write(np.concatenate([np.round(Q[...,:3]*1000),np.round(Q[...,3:6]*1000),np.round(Q[...,6:]*1000)],-1).astype('<i2').tobytes())
print('boya tutan kare',nb,'/',W*H);cv2.imwrite('/tmp/x/boya.jpg',np.vstack([Q[...,6]*255]).astype(np.uint8));cv2.imwrite('/tmp/x/boyam.jpg',cv2.resize((T[:,:,:3]*(.35+.65*(m/255.)[...,None])).astype(np.uint8),(1100,1100),interpolation=cv2.INTER_AREA))
