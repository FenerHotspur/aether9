# Ortak geometri yazıcısı (a9_mc_mesh.py ile aynı). Kullanan önce px, pal, V, M, math, pi, bpy tanımlar.
class G:
    def __init__(s): s.v=[];s.f=[];s.u=[]
    def yuz(s,p,u):                                     # u: palet adı ya da uv listesi
        i=len(s.v);s.v+=[V(q) for q in p];s.f.append(tuple(range(i,i+len(p))));s.u.append([pal(u)]*len(p) if isinstance(u,str) else list(u))
    def izgara(s,R,u,kap=False,cift=False):              # R: halkalar listesi (eşit sayıda nokta)
        for a,b in zip(R,R[1:]):
            n=len(a)
            for i in range(n if kap else n-1): j=(i+1)%n;s.ek4(a[i],a[j],b[j],b[i],u)
    def ek4(s,a,b,c,d,u): s.yuz([a,b,c,d],u)
    def kutu(s,o,b,u,m=None,r=.4,on=None):               # merkez, boyut, pahlı; on: +X' yüzünün uv'si (4)
        m=m or M();h=[x/2 for x in b];r=min(r,min(h)*.9);T=lambda x,y,z:V(o)+m@V((x,y,z))
        for e in range(3):
            for q in(-1,1):
                a,c=(e+1)%3,(e+2)%3;P=[]
                for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): p=[0,0,0];p[e]=q*h[e];p[a]=x*(h[a]-r);p[c]=y*(h[c]-r);P.append(T(*p))
                if q<0: P=P[::-1]
                s.yuz(P,on if on and e==0 and q<0 else u)
        n0=len(s.f)
        for e in range(3):                               # pahlar
            a,c=(e+1)%3,(e+2)%3
            for x in(-1,1):
                for y in(-1,1):
                    P=[]
                    for z,w in((-1,0),(1,0),(1,1),(-1,1)):
                        p=[0,0,0];p[e]=z*(h[e]-r);p[a]=x*(h[a]-(r if w else 0));p[c]=y*(h[c]-(0 if w else r));P.append(T(*p))
                    s.yuz(P if x*y>0 else P[::-1],u)
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):
                    P=[T(x*h[0],y*(h[1]-r),z*(h[2]-r)),T(x*(h[0]-r),y*h[1],z*(h[2]-r)),T(x*(h[0]-r),y*(h[1]-r),z*h[2])];s.yuz(P if x*y*z>0 else P[::-1],u)
        s.__dict__.setdefault('ph',set()).update(range(n0,len(s.f)))       # pah yüzleri: boya önce kenardan aşınır
    def don(s,o,ek,P,u,n=20,uv=None):                      # P: (eksen boyu, yarıçap)
        ek=V(ek).normalized();a=ek.orthogonal().normalized();b=ek.cross(a);R=[[V(o)+ek*z+(a*math.cos(t)+b*math.sin(t))*r for t in[2*pi*i/n for i in range(n)]] for z,r in P]
        for q,(A,B) in enumerate(zip(R,R[1:])):
            for i in range(n):
                j=(i+1)%n;p=[A[i],A[j],B[j],B[i]]
                if P[q][1]<1e-4: p=[A[i],B[j],B[i]]
                elif P[q+1][1]<1e-4: p=[A[i],A[j],B[i]]
                s.yuz(p,u)
    def sil(s,a,b,r,u,n=14,p=.25):
        a,b=V(a),V(b);h=(b-a).length;p=min(p,r*.6,h*.3);s.don(a,b-a,[(0,0),(0,r-p),(p,r),(h-p,r),(h,r-p),(h,0)],u,n)
    def boru(s,P,r,u,n=10,kap=True):
        P=[V(p) for p in P];R=[];q=None
        for i,p in enumerate(P):
            t=((P[min(i+1,len(P)-1)]-p).normalized() if i<len(P)-1 else V())+((p-P[i-1]).normalized() if i else V());t.normalize()
            q=t.orthogonal().normalized() if q is None else (q-t*q.dot(t)).normalized();w=t.cross(q);R.append([p+(q*math.cos(a)+w*math.sin(a))*r for a in[2*pi*k/n for k in range(n)]])
        s.izgara([x for x in R],u,True)
        if kap: s.yuz(R[0][::-1],u);s.yuz(R[-1],u)
    def yastik(s,o,b,u,m=None,sis=2.5,us=2.6,dilim=0,u2=None,oluk=.0):   # yumuşak minder: süper elipsoit; dilim: yatay dikişler
        m=m or M();N1,N2=28,14;R=[]
        sg=lambda c,e:math.copysign(abs(c)**e,c)
        for i in range(N2+1):
            t=-pi/2+pi*i/N2;z=sg(math.sin(t),2/us/1.6);c=sg(math.cos(t),2/us/1.6);R.append([V(o)+m@V((c*sg(math.cos(a),2/us/1.4)*b[0]/2,c*sg(math.sin(a),2/us/1.4)*b[1]/2,z*b[2]/2)) for a in[2*pi*k/N1 for k in range(N1)]])
        s.izgara(R,u,True)
    def yaz(s,ad,pis=False):
        me=bpy.data.meshes.new(ad);me.from_pydata([(q.x,-q.y,q.z) for q in s.v],[],[f[::-1] for f in s.f]);l=me.uv_layers.new(name='UV0');i=0
        for q in s.u:
            for w in q[::-1]: l.data[i].uv=w;i+=1
        o=bpy.data.objects.new(ad,me);bpy.context.collection.objects.link(o)
        import bmesh
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=.002);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        for f in bm.faces: f.smooth=True
        for e in bm.edges: e.smooth=not(len(e.link_faces)!=2 or e.calc_face_angle(0)>math.radians(24))
        bm.to_mesh(me);bm.free();return o
def civata(g,p,n,r=.75,u='ALUK'):
    n=V(n).normalized();g.don(p,n,[(0,r),(r*.45,r*.9),(r*.6,r*.6),(r*.35,r*.45),(r*.35,0)],u,8)
