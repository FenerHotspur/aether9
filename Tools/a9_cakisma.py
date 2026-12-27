# Çakışan yüzey arar: iki ayrı yüz aynı düzlemde ve üst üste ise ekran kartı ikisini sırayla çizer (parlayıp sönen zemin) ve ışığı kara pişer (Countdown Diner, 27 Aralık).
# Yalnız okur.   python3 Tools/a9_cakisma.py a.fbx b.fbx ...      Aynı yere konan modeller birlikte verilir; her çift arasındaki çakışan alan yazılır. Çıkış kodu 1: 0,02 m2'den büyük çakışma var.
import bpy,sys,numpy as np
from mathutils import Vector
ESIK=.0015;T=[]
for f in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f)
    for o in [x for x in bpy.data.objects if x.type=='MESH']:
        M=o.matrix_world;me=o.data;me.calc_loop_triangles();V=np.array([(M@v.co)[:] for v in me.vertices])
        for t in me.loop_triangles: T.append((V[list(t.vertices)],f.split('/')[-1].split('.')[0],t.polygon_index))
A=np.array([t[0] for t in T]);n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);al=np.linalg.norm(n,axis=1)/2;k=al>.004;A=A[k];n=n[k]/(2*al[k])[:,None];al=al[k];ad=[T[i][1:] for i in np.where(k)[0]]
d=(n*A[:,0]).sum(1);R={}
KK={}
for i in range(len(A)):
    s=1. if tuple(np.round(n[i],3))>=tuple(np.round(-n[i],3)) else -1.;KK.setdefault((*np.round(n[i]*s,2)+0.,round(d[i]*s/.01)),[]).append(i)
def kirp(P,Q):      # iki boyutta üçgen kesişimi (Sutherland-Hodgman)
    o=list(P);c=lambda a,b,p:(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    if c(*Q)<0: Q=Q[::-1]
    for i in range(3):
        a,b=Q[i],Q[(i+1)%3];y=[]
        for j in range(len(o)):
            p,q=o[j-1],o[j];x,z=c(a,b,p),c(a,b,q)
            if (x>=0)!=(z>=0): y.append(p+(q-p)*(x/(x-z)))
            if z>=0: y.append(q)
        o=y
        if len(o)<3: return 0.
    o=np.array(o);return abs(np.dot(o[:,0],np.roll(o[:,1],1))-np.dot(o[:,1],np.roll(o[:,0],1)))/2
for (nx,ny,nz,dd),L in KK.items():
    if len(L)<2: continue
    e=max(range(3),key=lambda q:abs((nx,ny,nz)[q]));ek=[q for q in range(3) if q!=e];P=A[L][:,:,ek];lo,hi=P.min(1),P.max(1);co=abs(n[L][:,e])
    for a in range(len(L)):
        h=np.where((lo[a+1:]<hi[a]-.002).all(1)&(hi[a+1:]>lo[a]+.002).all(1))[0]+a+1
        for b in h:
            i,j=L[a],L[b]
            if ad[i]==ad[j] or abs(np.dot(n[i],A[j].mean(0)-A[i][0]))>ESIK: continue
            if n[i]@n[j]<0: continue      # sırt sırta duran yüzler: ikisi birden görünmez
            s=kirp(P[a],P[b])/max(co[a],.1)
            if s>.0004: q=tuple(sorted((ad[i][0],ad[j][0])));r=R.setdefault(q,[0.,[]]);r[0]+=s;r[1].append((s,A[i].mean(0).round(2).tolist(),n[i].round(1).tolist()))
kotu=0
for q,(s,Y) in sorted(R.items(),key=lambda x:-x[1][0]):
    print('%-14s %-14s %.3f m2, %d yer; en büyük:'%(*q,s,len(Y)),[y[1:] for y in sorted(Y,key=lambda y:-y[0])[:4]]);kotu|=s>.02
print('üçgen',len(A),'ÇAKIŞMA VAR' if kotu else 'temiz');sys.exit(int(kotu))
