# Odaların yüz yönü: kapalı parçalar dışa, açık yüzeyler (duvar, zemin, resim) odanın içine bakmalı; oyun yüzün arkasını çizmez, ışık da arka yüze göre pişerse kara çıkar.
# a9_oda_pisir.py her açılışta çağırır: duzelt(nesne) -> çevrilen yüz sayısı, alan (m2)
import bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def duzelt(ob,n=48,yaz=True):
    me=ob.data;bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();T=BVHTree.FromBMesh(bm);r=np.random.default_rng(7);D=r.normal(size=(n,3));D/=np.linalg.norm(D,axis=1)[:,None]
    gor=set();cev=0;alan=0.;N=[0,0]
    def acik(p,nn):                                                            # bu yandan 3 cm'den uzakta bir yüzeye çarpan ışınların payı
        k=0
        for d in D:
            d=Vector(d);d=d if d.dot(nn)>0 else -d;h=T.ray_cast(p+nn*.002,d,60.);k+=1 if h[0] is not None and h[3]>.03 else 0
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
            N[0]+=1;c=A[0].calc_center_median();v=0.
            for f in A:
                p=[l.vert.co-c for l in f.loops]
                for i in range(1,len(p)-1): v+=p[0].dot(p[i].cross(p[i+1]))
            ters=v<0
        else:
            N[1]+=1;B=sorted(A,key=lambda f:-f.calc_area())[:5];o=sum((acik(f.calc_center_median(),f.normal)-acik(f.calc_center_median(),-f.normal))*f.calc_area() for f in B);ters=o<-.15*sum(f.calc_area() for f in B)
        if ters: cev+=len(A);alan+=sum(f.calc_area() for f in A);[f.normal_flip() for f in A]
    if yaz and cev: bm.to_mesh(me);me.update()
    bm.free();return dict(kapali=N[0],acik=N[1],cevrilen=cev,alan=round(alan,1))
