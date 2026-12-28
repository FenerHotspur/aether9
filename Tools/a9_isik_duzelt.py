# Işık haritasını adaları tanıyarak temizler: her ada kendi ortalamasına bölünür, gürültü giderilir, geri çarpılır (27 Aralık: karanlık odaların gürültüsü OIDN'den geçiyordu).
#   python3 Tools/a9_isik_duzelt.py <FBX klasörü> <isik.npy> <cikti.png>      kanallar: R gök, G doğu, B batı, A lamba; dördüncü kök, bkz. M_YE_Esya
import bpy,sys,glob,numpy as np,cv2
R='/home/claude/aether9/';exec(open(R+'Tools/a9_oidn.py').read().split('if __name__')[0])
K_,N_,C_=sys.argv[1:4];ON_=sys.argv[4] if len(sys.argv)>4 else 'SM_YE_';K=np.load(N_);B=K.shape[1];AD=np.zeros((B,B),np.int32);n=0
for f in sorted(glob.glob(K_+'/'+ON_+'*.fbx')):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f)
    for o in [x for x in bpy.data.objects if x.type=='MESH']:
        me=o.data
        if len(me.uv_layers)<2: print('UV1 yok',f);continue
        u=me.uv_layers[1].data;P=list(range(len(me.polygons)));E={}
        def bul(i):
            while P[i]!=i: P[i]=P[P[i]];i=P[i]
            return i
        T=[]
        for p in me.polygons:
            q=np.array([u[l].uv[:] for l in p.loop_indices])*B;q[:,1]=B-q[:,1];T.append(q);m=len(q)
            for i in range(m):
                k=tuple(sorted((tuple(np.round(q[i],1)),tuple(np.round(q[(i+1)%m],1)))));j=E.setdefault(k,p.index);P[bul(p.index)]=bul(j)
        g={}
        for i,q in enumerate(T): k=g.setdefault(bul(i),n+len(g)+1);cv2.fillPoly(AD,[np.round((q-.5)*16).astype(np.int32)],k,shift=4)
        n+=len(g)
BK={}
for k in range(1,n+1): BK[k]=None
def kutu():
    ys,xs=np.nonzero(AD);k=AD[ys,xs];r=np.argsort(k,kind='stable');k,ys,xs=k[r],ys[r],xs[r];b=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]])
    y0,y1,x0,x1=np.minimum.reduceat(ys,b),np.maximum.reduceat(ys,b),np.minimum.reduceat(xs,b),np.maximum.reduceat(xs,b)
    for j,kk in enumerate(k[b]): BK[int(kk)]=(slice(y0[j],y1[j]+1),slice(x0[j],x1[j]+1))
kutu()
print('ada',n,'dolu %.2f'%(AD>0).mean());C=[]
D=AD.ravel()
for i,ust in enumerate((.5,.06,.06,4.)):
    a=K[i];S=np.bincount(D,a.ravel(),n+1);w=np.bincount(D,minlength=n+1);o=np.maximum(S/np.maximum(w,1),ust*1e-6);O=o[AD]
    # aşırı parlak tek dokucuk (ateş böceği) adanın ışığını lekelemesin
    r=np.minimum(a/O,12.);r[AD==0]=1.
    d=oidn(np.repeat(r[...,None],3,2).astype(np.float32)).mean(2)
    # hâlâ gürültülü adada (dokucuklar arası fark büyük) ada içinde yumuşatma
    y=np.abs(d[:,1:]-d[:,:-1])*((AD[:,1:]==AD[:,:-1])&(AD[:,1:]>0));v=np.bincount(AD[:,1:].ravel(),y.ravel(),n+1)/np.maximum(w,1);gk=np.clip((v-.03)/.06,0,1)[AD]
    m=np.zeros_like(d);t=np.zeros_like(d)
    for yk in range(-4,5):
        for xk in range(-4,5):
            g=np.float32(np.exp(-(xk*xk+yk*yk)/9.));M=np.float32([[1,0,xk],[0,1,yk]]);d2=np.roll(d,(yk,xk),(0,1));e=(np.roll(AD,(yk,xk),(0,1))==AD);m+=g*e*d2;t+=g*e
    d=d*(1-gk)+m/np.maximum(t,1e-6)*gk
    # ışığı çok az olan geniş ada (kapısı aralık banyo, giysi odası): kalan leke alçak frekanslıdır, geniş süzgeç; ada dışından ışık karışmaz
    for k in np.where((w>300)&(o<ust*(.012 if i<3 else .004)))[0]:
        if k==0: continue
        ys,xs=BK[k];M=(AD[ys,xs]==k).astype(np.float32);sg=min(18.,max(2.,.16*min(M.shape)));z=cv2.GaussianBlur(d[ys,xs].astype(np.float32)*M,(0,0),sg);q=cv2.GaussianBlur(M,(0,0),sg);d[ys,xs]=np.where(M>0,z/np.maximum(q,1e-4),d[ys,xs])
    # seyrek ışık (güneşin yalnız seken payı): dokucukların çoğuna hiç ışın değmez, benek benek kalır (siren odası, 28 Aralık 13:27, oyunda görüldü). Adanın isabet sıklığına göre geniş süzgeç: her nokta en az 400 isabet görür
    vur=np.bincount(D,(a>1e-7).ravel(),n+1);sik=vur/np.maximum(w,1);gen=S.sum()/w[1:].sum();nz=0
    for k in np.where((w>40)&(sik<.60))[0]:
        if k==0: continue
        ys,xs=BK[k];M=(AD[ys,xs]==k).astype(np.float32);ob=max(o[k],1e-9);dg=(vur[k]*o[k]+20*.5*gen)/(vur[k]+20)/ob;nz+=1
        if vur[k]<60: d[ys,xs]=np.where(M>0,dg,d[ys,xs]);continue
        sg=min(np.sqrt(400/(12.57*sik[k])),.45*min(M.shape)+1.);y=np.minimum(a[ys,xs]/ob,60.)*M;z=cv2.GaussianBlur(y,(0,0),sg,borderType=cv2.BORDER_CONSTANT);q=cv2.GaussianBlur(M,(0,0),sg,borderType=cv2.BORDER_CONSTANT);d[ys,xs]=np.where(M>0,z/np.maximum(q,1e-3)*.92+.08*dg,d[ys,xs])
    print(i,'seyrek ada',nz,'isabet %.2f'%(vur[1:].sum()/w[1:].sum()),flush=True)
    a=np.maximum(d,0)*O
    for _ in range(4):      # ada kenarının dışına taşır
        z=(AD==0) if _==0 else z;b=cv2.blur(np.where(z,0,a),(3,3));c=cv2.blur((~z).astype(np.float32),(3,3));h=z&(c>0);a=np.where(h,b/np.maximum(c,1e-6),a);z=z&~h
    print(i,'gürültülü ada %d'%(v>.06).sum(),flush=True);C.append(np.clip(a/ust,0,1)**.25)
q=np.dstack([C[2],C[1],C[0],C[3]])*255;q=np.clip(q+np.random.default_rng(1).uniform(-.5,.5,q.shape),0,255);cv2.imwrite(C_,np.round(q).astype('uint8'));np.save('/tmp/t/ye_temiz.npy',np.stack(C))
