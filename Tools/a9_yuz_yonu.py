# Odaların yüz yönü: kapalı parçalar dışa, açık yüzeyler (duvar, zemin, resim) odanın içine bakmalı; oyun yüzün arkasını çizmez, ışık da arka yüze göre pişerse kara çıkar.
# a9_oda_pisir.py her açılışta çağırır: duzelt(nesne) -> çevrilen yüz sayısı, alan (m2)
import bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def duzelt(ob,n=48,yaz=True,sabit=()):      # sabit: (x0,x1,y0,y1,z0,z1) kutuları; içindeki yüzler çizildiği yönde kalır (pirinç çemberin içindeki saat yüzleri dönüp kara pişiyordu, BAY 3, 29 Aralık)
    me=ob.data;ilk=[(p.center.copy(),p.normal.copy()) for p in me.polygons] if sabit else [];bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();T=BVHTree.FromBMesh(bm);r=np.random.default_rng(7);D=r.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None]
    gor=set();cev=0;alan=0.;N=[0,0]
    def acik(p,nn,us=False):                                                            # bu yandan 3 cm'den uzakta bir yüzeye çarpan ışınların payı; üstüne konmuş, aynı yana bakan resim ya da kapak da açık sayılır (BAY 3 ölçerinin üstü ters dönmüştü, 28 Aralık)
        k=0
        for d in D:
            d=Vector(d);d=d if d.dot(nn)>0 else -d;h=T.ray_cast(p+nn*.002,d,60.);k+=1 if h[0] is not None and (h[3]>.03 or (us and h[1].dot(nn)>.96)) else 0
        return k/n
    for f0 in bm.faces:
        if f0.index in gor: continue
        S=[f0];gor.add(f0.index);A=[]
        while S:
            f=S.pop();A.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in gor: gor.add(g.index);S.append(g)
        kapali=all(len(e.link_faces)==2 for f in A for e in f.edges)
        if kapali:
            N[0]+=1;es=[f.normal.copy() for f in A];bmesh.ops.recalc_face_normals(bm,faces=A);[f.normal_update() for f in A];dg=[f for f,e in zip(A,es) if f.normal.dot(e)<0];cev+=len(dg);alan+=sum(f.calc_area() for f in dg);c=A[0].calc_center_median();v=0.      # içinde ters yüz karışmış kapalı parça (bar tezgâhının üstü) önce tutarlı olur
            for f in A:
                p=[l.vert.co-c for l in f.loops]
                for i in range(1,len(p)-1): v+=p[0].dot(p[i].cross(p[i+1]))
            ters=v<0
        else:
            # Açık yüzeyler düzlem düzlem yargılanır: köşede birleşen zemin ve duvarlar tek parça sayılınca ters duvar gözden kaçıyordu (26 Aralık 2026, giriş holü duvarsız göründü).
            N[1]+=1;kal=set(A);ters=False
            while kal:
                f0_=kal.pop();G=[f0_];Q=[f0_]
                while Q:
                    f=Q.pop()
                    for e in f.edges:
                        for g in e.link_faces:
                            if g in kal and abs(g.normal.dot(f0_.normal))>.996: kal.discard(g);G.append(g);Q.append(g)
                nm=f0_.normal.copy();nm=nm if sum(g.calc_area()*(1 if g.normal.dot(nm)>0 else -1) for g in G)>=0 else -nm      # çoğunluğun baktığı yan
                for g in G:
                    if g.normal.dot(nm)<0: g.normal_flip();cev+=1;alan+=g.calc_area()
                B=sorted(G,key=lambda f:-f.calc_area())[:4];t=sum(f.calc_area() for f in B)
                fk=lambda us:sum((acik(f.calc_center_median(),f.normal,us)-acik(f.calc_center_median(),-f.normal,us))*f.calc_area() for f in B)<-.12*t      # iki ölçü de ters derse çevrilir: çizildiği yön, şüphede kazanır
                if fk(False) and fk(True): cev+=len(G);alan+=sum(f.calc_area() for f in G);[f.normal_flip() for f in G]
        if ters: cev+=len(A);alan+=sum(f.calc_area() for f in A);[f.normal_flip() for f in A]
    if sabit:
        bm.faces.ensure_lookup_table()
        for f,(c,nn) in zip(bm.faces,ilk):
            if any(k[0]<c.x<k[1] and k[2]<c.y<k[3] and k[4]<c.z<k[5] for k in sabit): f.normal_update();(f.normal_flip() if f.normal.dot(nn)<0 else None)
    if yaz and cev: bm.to_mesh(me);me.update()
    bm.free();return dict(kapali=N[0],acik=N[1],cevrilen=cev,alan=round(alan,1))
def denetle(ob,noktalar,n=4000):
    """odanın içinden atılan ışınların kaçı bir yüzün arkasına (oyunda görünmeyen yan) çarpıyor: pay ve en kötü yerler"""
    bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table();T=BVHTree.FromBMesh(bm);r=np.random.default_rng(3);D=r.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None];k=t=0;K={}
    for i,d in enumerate(D):
        h=T.ray_cast(Vector(noktalar[i%len(noktalar)]),Vector(d),80.)
        if h[0] is None: continue
        t+=1
        if h[1].dot(Vector(d))>0: k+=1;c=tuple(round(v,1) for v in h[0])+('n',)+tuple(round(v,1) for v in h[1]);K[c]=K.get(c,0)+1
    bm.free();return k/max(t,1),sorted(K.items(),key=lambda a:-a[1])[:6]

def ince(ob,noktalar,n=90000):
    """odadan bakınca yalnız arkası görünen açık yüzler çevrilir (yatak örtüsü, askıdaki giysi); kapalı parçalara dokunmaz"""
    bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table();T=BVHTree.FromBMesh(bm);r=np.random.default_rng(5);D=r.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None];K={}
    for i,d in enumerate(D):
        d=Vector(d);h=T.ray_cast(Vector(noktalar[i%len(noktalar)]),d,80.)
        if h[0] is not None: a=K.setdefault(h[2],[0,0]);a[1 if bm.faces[h[2]].normal.dot(d)>0 else 0]+=1
    c=[bm.faces[i] for i,(o,a) in K.items() if a>o and not all(len(e.link_faces)==2 for e in bm.faces[i].edges)];[f.normal_flip() for f in c];bm.to_mesh(ob.data);ob.data.update();bm.free();return len(c)
