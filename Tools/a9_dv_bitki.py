# Florida bitkileri sahibin resminden kesilir -> Paket/Dis/T_DV_Bitki.png (A örtü) + SM_DV_<ad>.fbx (çapraz yüzler).  python3 Tools/a9_dv_bitki.py
import cv2,json,os,numpy as np
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Dis/';os.makedirs(K,exist_ok=True)
a=cv2.imread(R+'Kaynak_Varliklar/Paketler_2412/dis_1969/asil/buyuk/13_bitki.jpg').astype('f');h,w=a.shape[:2]
# zemin: belli nesneler çıkarılır, kalan yumuşakça doldurulur
hsv=cv2.cvtColor((a/255).astype('f'),cv2.COLOR_BGR2HSV);m=((hsv[...,1]>.13)|(hsv[...,2]<.42)).astype('uint8');m=cv2.dilate(m,np.ones((25,25)));y=(1-m).astype('f');g=lambda x:cv2.GaussianBlur(cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),26);pay=g(y)[...,None]+1e-4;bg=cv2.resize(g(a*y[...,None])/pay,(w,h))
# örtü: zeminden renk ve koyuluk farkı; stüdyo gölgesi (gri mavi) sayılmaz
d=a-bg;kr=np.abs((d-d.mean(2,keepdims=True))).max(2);ko=np.clip(-d.mean(2),0,255);al=np.clip((kr*1.6+ko*.75-15)/26,0,1);gri=(kr<7)&(ko<62);al[gri]*=np.clip((ko[gri]-34)/28,0,1)
c=np.clip((a-bg*(1-al[...,None]))/np.maximum(al[...,None],.25),0,255);c=np.where(al[...,None]>.9,a,c)
B=dict(Cam1=(55,65,560,915,14.),Cam2=(450,330,860,915,9.),Cam3=(858,430,1118,915,7.5),Cam4=(1108,550,1468,912,5.6),Palm1=(1428,190,1758,912,10.5),Palm2=(1744,355,2036,908,8.),Palm3=(2014,518,2252,915,5.5),Palm4=(2222,660,2508,915,3.4),Sabal1=(100,955,592,1200,1.7),Sabal2=(594,978,864,1186,1.4),Sabal3=(870,1015,1104,1184,1.1),Yulaf1=(1380,938,1628,1196,1.5),Yulaf2=(1628,958,1838,1192,1.3),Yulaf3=(1834,1018,1988,1188,1.0),Yulaf4=(1998,1078,2178,1192,.7))
def kes(n):
    x0,y0,x1,y1,_=B[n];p=al.copy()
    if n=='Cam1': p[505:,452:]=0;p[380:,545:]=0;p[440:505,520:]=0
    if n=='Cam2': p[:470,:560]=0;p[470:505,:530]=0;p[505:560,:456]=0
    q=p[y0:y1,x0:x1].copy();r=c[y0:y1,x0:x1].copy()
    # tek başına kalan lekeler atılır
    H_,W_=q.shape;hs=cv2.cvtColor((r/255).astype('f'),cv2.COLOR_BGR2HSV);yy,xx=np.mgrid[:H_,:W_];alt=yy>H_-(34 if n=='Palm4' else 78 if n[:3] in('Cam','Pal') else 28 if n=='Yulaf4' else 62)
    if n[:3] in('Cam','Pal'): sat_=q[H_-95:H_-80].sum(0);gx=(sat_*np.arange(W_)).sum()/max(sat_.sum(),1e-3);gx={'Cam4':56,'Palm4':136}.get(n,gx);q[alt&(np.abs(xx-gx)>30+.55*np.maximum(yy-(H_-24),0))]=0
    else: q[alt&(hs[...,1]<.24)]=0;q*=np.clip((H_-yy)/7.,0,1)
    k,L,st,_=cv2.connectedComponentsWithStats((q>.35).astype('uint8'),connectivity=8);bu=st[1:,4].max();at=np.isin(L,[i for i in range(1,k) if st[i,4]<max(30,bu*.0008) or (st[i,4]<bu*.5 and (st[i,0]<=1 or st[i,0]+st[i,2]>=W_-1))]);q[at]=0
    # renk kenardan dışa taşar (mip hatası olmasın)
    w_=(q>.6).astype('f');b1=cv2.GaussianBlur(r*w_[...,None],(0,0),6)/(cv2.GaussianBlur(w_,(0,0),6)[...,None]+1e-4);b2=(r*w_[...,None]).sum((0,1))/w_.sum();t=np.clip(cv2.GaussianBlur(w_,(0,0),6)*30,0,1)[...,None];d_=b1*t+b2*(1-t);r=np.where(q[...,None]>.6,r,d_)
    return np.dstack([r,q*255]).clip(0,255).astype('uint8')
A=np.zeros((2048,2048,4),'uint8');A[...,:3]=(40,70,60);Y={};x=y=2;sh=0
for n in sorted(B,key=lambda n:B[n][1]-B[n][3]):
    t=kes(n);
    if n[:3] in('Cam','Pal'): s=.92;t=cv2.resize(t,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    if x+t.shape[1]>2046: x=2;y+=sh+6;sh=0
    A[y:y+t.shape[0],x:x+t.shape[1]]=t;Y[n]=(x,y,t.shape[1],t.shape[0],B[n][4]);x+=t.shape[1]+6;sh=max(sh,t.shape[0])
print('son satır',y+sh);cv2.imwrite(K+'T_DV_Bitki.png',A);json.dump(Y,open(K+'bitki.json','w'))
z=np.full((2048,2048,3),(200,150,110),'uint8');k=A[...,3:]/255.;cv2.imwrite('/tmp/bi.jpg',cv2.resize((A[...,:3]*k+z*(1-k)).astype('uint8'),(1400,1400),interpolation=3))

# ---- model: çapraz düzlemler; kök ortada, z=0 yerde (3 cm gömülü)
import bpy
def yaz(ad,n,duz,egik=0.):
    x,y,w,h_,m=Y[n];g=m*w/h_;V=[];F=[];U=[]
    # gövde yeri: alttaki örtünün ortası
    t=A[y+int(h_*.93):y+h_-2,x:x+w,3].astype('f').sum(0);gx=float((t*np.arange(w)).sum()/t.sum()/w) if n[:3] in('Cam','Pal') else .5
    for k in range(duz):
        f=np.pi*k/duz+.3;d=np.array((np.cos(f),np.sin(f)));b=len(V);c_=lambda u,z:(100*g*(u-gx)*d[0],100*g*(u-gx)*d[1],100*(z*m-.03));V+=[c_(0,0),c_(1,0),c_(1,1),c_(0,1)];F.append((b,b+1,b+2,b+3));e=1.5;U+=[((x+e)/2048,1-(y+h_-e)/2048),((x+w-e)/2048,1-(y+h_-e)/2048),((x+w-e)/2048,1-(y+e)/2048),((x+e)/2048,1-(y+e)/2048)]
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_DV_'+n);me.from_pydata([tuple(map(float,v)) for v in V],[],F);me.materials.append(bpy.data.materials.new('DV_Bitki'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32(U).ravel());o=bpy.data.objects.new('SM_DV_'+n,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+'SM_DV_%s.fbx'%n,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
for n in B: yaz(n,n,3 if n[:5]=='Sabal' else 2)
