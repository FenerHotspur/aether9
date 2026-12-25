# Mürettebat tulumu: sahibin A7L paketindeki tulum resmi (04) modelin ön yüzüne yansıtılır. python3 Tools/a9_tulum.py [00 01 ...]
# Girdi/çıktı: Kaynak_Varliklar/Ekip/Beden/Dokular/T_A9_XX_Tulum_BC.png ve _N.png (ilk halleri Dokular/onceki/ altında). Gövde ve bacak resimden, kollar ve sırt düz kumaş.
import bpy,cv2,os,sys,shutil,numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
K='Kaynak_Varliklar/Ekip/Beden/';S=1024
P=cv2.imread('Kaynak_Varliklar/Paketler_2412/apollo_a7l/temiz/04_tulum.jpg').astype(np.float32)/255.;h,w=P.shape[:2];Q=h/900.
L=cv2.cvtColor(P,cv2.COLOR_BGR2LAB);bg=np.abs(L[...,2]-L[40:200,40:200,2].mean());mask=(cv2.GaussianBlur(bg,(0,0),3)>4.5).astype(np.uint8);mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((25,25)))
def sinir(y,sol):                                                         # gövdenin/bacağın o yükseklikteki dış kenarı (kol hariç), 900 ölçeğinde
    T=[(60,(300,372)),(115,(240,436)),(160,(238,440)),(250,(243,434)),(335,(245,428)),(400,(238,440)),(500,(231,446)),(560,(230,446)),(700,(228,446)),(850,(236,440))]
    return np.interp(y,[t[0] for t in T],[t[1][0 if sol else 1] for t in T])
def ic(y): return np.interp(y,[505,560,700,850],[338,330,318,300]),np.interp(y,[505,560,700,850],[338,350,362,374])      # bacak araları: sol bacağın sağı, sağ bacağın solu
renk=np.median(P[int(300*Q):int(480*Q),int(260*Q):int(320*Q)].reshape(-1,3),0);dus=cv2.GaussianBlur(P,(0,0),26*Q);kus=np.clip(P/np.maximum(dus,.05),.35,1.7)
def yap(no):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=K+'Modeller/SK_A9_%s.fbx'%no)
    o=[x for x in bpy.data.objects if x.type=='MESH'][0];me=o.data;me.calc_loop_triangles();mi=[m.name for m in me.materials].index('MH_Tulum')
    V=np.array([o.matrix_world@v.co for v in me.vertices]);N=np.array([(o.matrix_world.to_3x3()@v.normal).normalized() for v in me.vertices]);kol={g.index for g in o.vertex_groups if any(a in g.name.lower() for a in('upperarm','lowerarm','hand','clavicle'))};bac={g.index for g in o.vertex_groups if any(a in g.name.lower() for a in('thigh','calf','foot'))}
    kw=np.array([sum(g.weight for g in v.groups if g.group in kol) for v in me.vertices]);U=me.uv_layers[0].data
    A=np.zeros((S,S,8),np.float32);T=[t for t in me.loop_triangles if t.material_index==mi]
    for t in T:
        uv=np.array([U[l].uv for l in t.loops])*[S,-S]+[0,S];vi=list(t.vertices);D=np.c_[V[vi],N[vi],kw[vi],[1]*3]
        x0,y0=np.floor(uv.min(0)).astype(int)-1;x1,y1=np.ceil(uv.max(0)).astype(int)+1;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,S-1),min(y1,S-1)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(uv[1,1]-uv[2,1])*(uv[0,0]-uv[2,0])+(uv[2,0]-uv[1,0])*(uv[0,1]-uv[2,1])
        if abs(d)<1e-9: continue
        a=((uv[1,1]-uv[2,1])*(X-uv[2,0])+(uv[2,0]-uv[1,0])*(Y-uv[2,1]))/d;b=((uv[2,1]-uv[0,1])*(X-uv[2,0])+(uv[0,0]-uv[2,0])*(Y-uv[2,1]))/d;c=1-a-b;q=(a>-.02)&(b>-.02)&(c>-.02);A[y0:y1+1,x0:x1+1][q]=(a[...,None]*D[0]+b[...,None]*D[1]+c[...,None]*D[2])[q]
    var=A[...,7]>.5;px,py,pz=A[...,0],A[...,1],A[...,2];on=-A[...,4]                       # öne bakan yüz: -Y
    tv=np.unique([i for t in T for i in t.vertices]);G=V[tv];gk=kw[tv];gv=G[gk<.25]
    z=lambda f:np.quantile(gv[:,2],f);zt,zb=gv[:,2].max(),gv[:,2].min()
    ort=gv[(np.abs(gv[:,0])<.03)];zk=ort[ort[:,2]<zb+.62*(zt-zb)][:,2].min()                                  # ağ: ortadaki en alçak nokta
    y=np.where(pz>zk,np.interp(pz,[zk,zt],[505,62]),np.interp(pz,[zb+.105,zk],[846,505]))
    # her yükseklikte modelin yarı genişliği
    B=np.linspace(zb,zt,60);gen=np.array([np.abs(gv[np.abs(gv[:,2]-b)<.03][:,0]).max() if (np.abs(gv[:,2]-b)<.03).any() else .15 for b in B]);gen=gaussian_filter(gen,1.5);yg=np.interp(pz,B,gen)
    s=np.clip(px/yg,-1,1);so,sa=sinir(y,True),sinir(y,False);or_=(so+sa)/2;gx=np.where(s<0,337+(337-so)*s*.94,337+(sa-337)*s*.94)
    # aşağıda bacak kendi eninde: iç kenar bilinmiyorsa aynı oran yeter, araya düşen örnek kumaşla dolar
    mx=(gx*Q).astype(np.float32);my=(y*Q).astype(np.float32);r=cv2.remap(kus,mx,my,cv2.INTER_AREA);m=cv2.remap(cv2.erode(mask,np.ones((23,23))).astype(np.float32),mx,my,cv2.INTER_LINEAR);sat=cv2.remap(P,mx,my,cv2.INTER_AREA)
    pay=np.clip((on-.34)/.30,0,1)*np.clip((.45-A[...,6])/.30,0,1)*np.clip(m*2-1,0,1)*np.clip((pz-zb-.118)/.012,0,1)*var
    # patch ve isim yeri modelde ayrı parçadır: resimdeki armanın ve cırtın yeri kumaş kalır
    ay=((gx-285)/24)**2+((y-158)/24)**2;ci=np.maximum(np.abs(gx-388)/30,np.abs(y-162)/18);pay*=np.clip((ay-1)*3,0,1)*np.clip((ci-1)*4,0,1)
    f=os.path.join(K,'Dokular/T_A9_%s_Tulum_'%no);os.makedirs(K+'Dokular/onceki',exist_ok=True)
    for e in('BC','N'):
        if not os.path.exists(K+'Dokular/onceki/T_A9_%s_Tulum_%s.png'%(no,e)): shutil.copy(f+e+'.png',K+'Dokular/onceki/')
    E=cv2.imread(K+'Dokular/onceki/T_A9_%s_Tulum_BC.png'%no).astype(np.float32)/255.;EN=cv2.imread(K+'Dokular/onceki/T_A9_%s_Tulum_N.png'%no).astype(np.float32)/255.
    hs=cv2.cvtColor(E,cv2.COLOR_BGR2HSV);mavi=((hs[...,0]>190)&(hs[...,0]<250)&(hs[...,1]>.08)).astype(np.float32);mavi=cv2.GaussianBlur(cv2.morphologyEx(mavi,cv2.MORPH_OPEN,np.ones((3,3))),(0,0),1)
    mavi=np.maximum(mavi,np.clip(pay*4-.6,0,1))
    mavi=np.maximum(mavi,np.clip((.6-A[...,6])*6,0,1)*np.clip((pz-zb-.118)/.012,0,1)*var)                 # eski ceplerin düğmeleri kalmasın
    # kumaş: dimi dokuma ve hafif solma (modelin gerçek yerinden, dikiş yerinde kopmaz)
    rg=np.random.default_rng(int(no));dim=.5+.5*np.sin((px+pz*1.0+py)*2*np.pi/.0042);sol=np.zeros((S,S),np.float32)
    for a,b in((.09,.05),(.021,.03)):
        kf=rg.normal(size=(9,3));kf/=np.linalg.norm(kf,axis=1,keepdims=True);ph=rg.uniform(0,6.28,9);sol+=b*np.mean([np.sin((px*q[0]+py*q[1]+pz*q[2])*2*np.pi/a+g) for q,g in zip(kf,ph)],0)*2
    taban=renk*1.04*(1+sol[...,None])*(.965+.05*dim[...,None]);arka=np.clip(-on*3,0,1)*(A[...,6]<.5)        # sırt: omuz robası, bel ve orta dikiş
    zw=np.interp(335,[62,505],[zt,zk]);zo=zt-.17*(zt-zk)
    for u in(pz-zw,pz-zw-.035,pz-zo,np.where((pz<zo)&(pz>zk),px,1.)): taban*=(1-.42*np.exp(-(u/.0016)**2)*arka-.20*np.exp(-((np.abs(u)-.0045)/.0012)**2)*arka*(np.sin((px+pz)*2*np.pi/.007)>0))[...,None]
    son=taban*(1-pay[...,None])+(renk*1.04*r)*pay[...,None]
    pir=np.clip((sat[...,2]-sat[...,0])*6-.1,0,1)*pay;son=son*(1-pir[...,None])+sat*pir[...,None]                                    # pirinç fermuar kendi renginde
    ek=np.where(var[...,None],E*(1-mavi[...,None])+son*mavi[...,None],E)
    i=distance_transform_edt(~var,return_distances=False,return_indices=True);ek=ek[i[0],i[1]]
    y2=cv2.cvtColor(np.clip(r,0,2).astype(np.float32),cv2.COLOR_BGR2GRAY)*pay+(1-pay);y2=cv2.GaussianBlur(y2,(0,0),.7);ax,az=cv2.Sobel(y2,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(y2,cv2.CV_32F,0,1,ksize=3)
    n=EN[...,::-1]*2-1;n[...,0]-=ax*.55*pay;n[...,1]+=az*.55*pay*0+ -az*.55*pay;n/=np.linalg.norm(n,axis=-1,keepdims=True)
    cv2.imwrite(f+'BC.png',(np.clip(ek,0,1)*255).astype(np.uint8));cv2.imwrite(f+'N.png',(np.clip(n[...,::-1]*.5+.5,0,1)*255).astype(np.uint8));print(no,'pay %.2f'%pay[var].mean(),'ağ %.2f boy %.2f-%.2f'%(zk,zb,zt));return V,me
if __name__=='__main__':
    for no in sys.argv[1:] or ['00','01','02','03','05','21','24','25','26']: yap(no)
