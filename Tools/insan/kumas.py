# KUMAŞ: tulum gerçek kumaş gibi bedenin üstüne düşürülür. Kollar aşağıda, yer çekimi açık; sonuç ters deriyle duruş pozuna geri alınır.
import bpy,pickle,numpy as np,sys,math
from scipy.spatial import cKDTree
def cevir(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def matris(B,J,ac=13.,on=6.,k=1.):
    """kollar aşağı: kemik başına 4x4. k 0-1 arası ara poz"""
    M={b:np.eye(4) for b in B}
    for s in 'lr':
        u=J['lowerarm_'+s]-J['upperarm_'+s];u=u/np.linalg.norm(u);sg=np.sign(J['upperarm_'+s][0]);h=np.array([sg*math.sin(math.radians(ac)),-math.sin(math.radians(on)),-math.cos(math.radians(ac))]);h/=np.linalg.norm(h);t=u*(1-k)+h*k;R=cevir(u,t);m=np.eye(4);m[:3,:3]=R;m[:3,3]=J['upperarm_'+s]-R@J['upperarm_'+s]
        for b in B:
            a=b
            while a and a!='upperarm_'+s: a=B[a][1]
            if a: M[b]=m
    return M
def topla(W,M): 
    return np.array([sum(g*M.get(b,np.eye(4)) for b,g in w.items()) for w in W])
def uygula(P,A): return np.einsum('nij,nj->ni',A[:,:3,:3],P)+A[:,:3,3]
def ayikla(Q,T,G,GT):
    """bedenin içinde kalan kumaş dışarı alınır; sivri uçlar komşularına uyar"""
    import open3d as o3d
    sc=o3d.t.geometry.RaycastingScene();sc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(G),o3d.utility.Vector3iVector(GT))));E=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);n=len(Q);dg=np.bincount(E.ravel(),minlength=n)[:,None]
    def ort(Q): S=np.zeros_like(Q);np.add.at(S,E[:,0],Q[E[:,1]]);np.add.at(S,E[:,1],Q[E[:,0]]);return S/np.maximum(dg,1)
    for i in range(10):
        q=o3d.core.Tensor(Q.astype(np.float32));d=sc.compute_signed_distance(q).numpy();c=sc.compute_closest_points(q);y=c['points'].numpy();nn=c['primitive_normals'].numpy();m=d<.55;Q=Q.copy();Q[m]=y[m]+nn[m]*.6
        L=ort(Q)-Q;s=np.linalg.norm(L,axis=1);k=np.clip((s-.32)/.3,0,1);Q+=L*(k*.6)[:,None]
    # dikili ağızlar (kol, yaka) düz bir çizgidir: yalnız kenar halkası kendi boyunca yumuşar
    K=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,say=np.unique(K,axis=0,return_counts=True);K=u[say==1];kd=np.bincount(K.ravel(),minlength=n);kn=kd==2
    for i in range(26):
        S=np.zeros_like(Q);np.add.at(S,K[:,0],Q[K[:,1]]);np.add.at(S,K[:,1],Q[K[:,0]]);Q[kn]=Q[kn]*.5+S[kn]/2*.5
        if i%2==0:
            L=ort(Q)-Q;ks=np.zeros(n);np.add.at(ks,E[:,0],kn[E[:,1]]*1.);np.add.at(ks,E[:,1],kn[E[:,0]]*1.);m=(ks>0)&~kn;Q[m]+=L[m]*.5
    return Q
def yay(W,T,n,kac=6):
    KA=sorted({b for w in W for b in w});I={b:i for i,b in enumerate(KA)};X=np.zeros((n,len(KA)))
    for i,w in enumerate(W):
        for b,g in w.items(): X[i,I[b]]=g
    E=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);dg=np.bincount(E.ravel(),minlength=n)[:,None]
    for _ in range(kac): Q=np.zeros_like(X);np.add.at(Q,E[:,0],X[E[:,1]]);np.add.at(Q,E[:,1],X[E[:,0]]);X=.5*X+.5*Q/np.maximum(dg,1)
    return KA,X
EGIL=1.7
def dus(P,T,W,beden,J,B,BEL,kare=110,basili=True):
    KA,X=yay(W,T,len(P),10);kare0=50;OL=.01      # Blender metreyle çalışır
    GP,GT,GW=beden;P0=P.copy();P=P.copy();z=P[:,2]
    kolp=X[:,[i for i,b_ in enumerate(KA) if 'arm' in b_ or 'hand' in b_]].sum(1)
    for s in 'lr':      # kol ağzı genişler, omuz dikişinde dardır
        a,b=J['upperarm_'+s],J['lowerarm_'+s];d=b-a;L_=np.linalg.norm(d);d=d/L_;m=(np.sign(P[:,0])==np.sign(a[0]));t=((P-a)@d)/L_;v=P-(a+((P-a)@d)[:,None]*d);u=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6);P+=u*(np.clip((t-.10)/.45,0,1)*1.5*np.clip((kolp-.35)/.4,0,1)*m)[:,None]
    for s in 'lr':      # omuz dikişi: tulumun omzu kare durur, kumaş omuz başının üstünden düz geçer
        a=J['upperarm_'+s];sg=np.sign(a[0]);q=P-(a+np.array([sg*-1.5,0,5.]));P+=np.array([sg*.75,0,1.25])*np.exp(-(np.linalg.norm(q*[1.,.62,1.],axis=1)/5.2)**2)[:,None]
    REST=P.copy();dst,ii=cKDTree(GP).query(P);kem=np.exp(-((z-BEL-1.6)/2.6)**2)*(kolp<.3)*(np.abs(P[:,0])<26);ek=np.array([0,J['spine_01'][1],0]);v=(P-ek)*[1,1,0];r0=np.linalg.norm(v,axis=1);P-=v/np.maximum(r0,1e-6)[:,None]*(np.maximum(dst-1.3,0)*kem)[:,None]      # kemer beli sıkar; kumaşın kendi boyu değişmez, fazlası üstte ve altta büzülür
    def A(KA,X,k): M=matris(B,J,k=k);S=np.array([M.get(b,np.eye(4)) for b in KA]);return np.einsum('nk,kij->nij',X/X.sum(1,keepdims=True),S)
    KG,XG=yay(GW,GT,len(GP),2)
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.gravity=(0,0,-9.81);sc.frame_start=1;sc.frame_end=kare;sc.render.fps=24
    def ag(ad,P,T): m=bpy.data.meshes.new(ad);m.from_pydata((P*OL).tolist(),[],T.tolist());o=bpy.data.objects.new(ad,m);sc.collection.objects.link(o);return o
    b=ag('beden',GP,GT);b.shape_key_add(name='0')
    ad=[.25,.5,.75,1.]
    for i,k in enumerate(ad): s=b.shape_key_add(name=str(k));s.data.foreach_set('co',(uygula(GP,A(KG,XG,k))*OL).astype('f').ravel())
    N_=[0]+ad
    for i,k in enumerate(ad):
        s=b.data.shape_keys.key_blocks[str(k)]
        for f,v in ((1+kare0*N_[i],0.),(1+kare0*k,1.))+(((1+kare0*N_[i+2],0.),) if i+2<len(N_) else ()): s.value=v;s.keyframe_insert('value',frame=f)
    for fc in b.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(b.data.shape_keys.animation_data.action,'layers') else b.data.shape_keys.animation_data.action.fcurves:
        for q in fc.keyframe_points: q.interpolation='LINEAR'
    c=b.modifiers.new('c','COLLISION');b.collision.thickness_outer=.006;b.collision.thickness_inner=.02;b.collision.cloth_friction=14;b.collision.damping=.6
    o=ag('tulum',P,T);o.shape_key_add(name='0');sk=o.shape_key_add(name='kalip');sk.data.foreach_set('co',(REST*OL).astype('f').ravel());sk.value=0.
    # iğneler: kemerin altı, bot, yaka ağzının arkası
    z=P[:,2];ig=np.zeros(len(P));ig=np.maximum(ig,np.exp(-((z-BEL-1.6)/1.5)**2)*(np.abs(P[:,0])<26)*(X[:,[i for i,b_ in enumerate(KA) if 'arm' in b_ or 'hand' in b_]].sum(1)<.3));ig=np.maximum(ig,np.clip((J['foot_l'][2]+1.-z)/2.,0,1));ig[ig<.35]=0
    vg=o.vertex_groups.new(name='ig');[vg.add([int(i)],float(ig[i]),'REPLACE') for i in np.nonzero(ig)[0]]
    # çift kat dikili yerler serttir: kol ağzı, ön pat, kemer yeri, paça ağzı, yaka
    kt=np.zeros(len(P))
    for s in 'lr':
        a,b=J['upperarm_'+s],J['lowerarm_'+s];d=b-a;t=((P-a)@d)/(d@d);kt=np.maximum(kt,np.clip((t-.60)/.06,0,1)*(kolp>.6)*(np.sign(P[:,0])==np.sign(a[0])))
    kt=np.maximum(kt,np.exp(-(P[:,0]/2.2)**4)*(P[:,1]<J['spine_03'][1])*(z>BEL-8)*.8);kt=np.maximum(kt,np.exp(-((z-BEL-1.6)/2.4)**2));kt=np.maximum(kt,np.clip((z-J['neck_01'][2]+4)/4,0,1))
    ks=o.vertex_groups.new(name='sert');[ks.add([int(i)],float(kt[i]),'REPLACE') for i in np.nonzero(kt>.02)[0]]
    cl=o.modifiers.new('k','CLOTH');S=cl.settings;S.rest_shape_key=sk;S.vertex_group_bending='sert';S.bending_stiffness_max=70;S.quality=12;S.mass=.32*0+.30;S.air_damping=1.2;S.tension_stiffness=22;S.compression_stiffness=14;S.shear_stiffness=6;S.bending_stiffness=EGIL;S.bending_model='ANGULAR';S.tension_damping=8;S.compression_damping=8;S.shear_damping=8;S.bending_damping=1.;S.vertex_group_mass='ig';S.pin_stiffness=2.
    cl.collision_settings.collision_quality=6;cl.collision_settings.distance_min=.005;cl.collision_settings.use_self_collision=False;cl.collision_settings.friction=8 if hasattr(cl.collision_settings,'friction') else 0;cl.point_cache.frame_start=1;cl.point_cache.frame_end=kare
    # iğneli yerler bedenle gider: kumaşın kendi duruş anahtarları kapalı, iğneler sabit bölgede (bel, bot) olduğundan gerekmez
    dg=bpy.context.evaluated_depsgraph_get()
    for f in range(1,kare+1): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();Q=np.array([v.co[:] for v in e.vertices])/OL
    G=uygula(GP,A(KG,XG,1.));Q=ayikla(Q,T,G,GT)
    C=A(KA,X,1.);R=np.einsum('nij,nj->ni',np.linalg.inv(C)[:,:3,:3],Q-C[:,:3,3])
    return Q,R,G,uygula(P,C),(KA,X)
if __name__=='__main__':      # deneme: ara veri /tmp/ced/ara.pkl
    D=pickle.load(open('/tmp/ced/ara.pkl','rb'));Q,R,G,E,_=dus(D['P'],D['T'],D['W'],D['tam'],D['J'],D['B'],D['J']['spine_01'][2]+1,int(sys.argv[1]) if len(sys.argv)>1 else 90);pickle.dump(dict(Q=Q,R=R,G=G,E=E,T=D['T'],GT=D['tam'][1]),open('/tmp/ced/sonuc.pkl','wb'));print('dustu',np.abs(Q-E).mean(),np.abs(R-D['P']).max())
