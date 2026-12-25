# Yaz bulutları: sahibin gökyüzü ve yol resimlerinden kesilen kümülüsler, kalkış sahasının çevresinde 3-7,5 km uzakta halka -> Paket/Dis/T_DV_Bulut.png (A örtü) + SM_DV_Bulut.fbx (UV1.x: tane payı)
import cv2,math,bpy,numpy as np
R='/home/claude/aether9/';G=R+'Kaynak_Varliklar/Paketler_2412/dis_1969/asil/buyuk/';K=R+'Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(21)
PL=[('20_gok',[(490,650),(550,490),(700,470),(975,470),(985,600),(1190,590),(1300,800),(1150,890),(600,845),(490,770)]),('20_gok',[(1805,650),(2050,600),(2180,535),(2350,560),(2480,690),(2465,910),(2200,945),(1940,895),(1805,770)]),('20_gok',[(1375,900),(1510,860),(1690,828),(1770,890),(1930,890),(2000,1000),(1850,1070),(1500,1045)]),('20_gok',[(165,1010),(280,920),(480,920),(570,930),(740,1030),(630,1080),(430,1115),(220,1090)]),('22_yaz_yolu',[(1440,330),(1600,180),(1740,95),(1900,150),(2050,115),(2180,260),(2120,430),(1970,500),(1800,540),(1560,520),(1460,430)]),('22_yaz_yolu',[(1120,440),(1290,345),(1400,380),(1490,470),(1580,560),(1480,660),(1250,660),(1140,570)])]
B=[(n,max(min(a for a,_ in P)-12,0),max(min(b for _,b in P)-12,0),max(a for a,_ in P)+12,max(b for _,b in P)+12) for n,P in PL]
A=np.zeros((1024,2048,4),'uint8');A[...,:3]=(235,232,228);Y=[];x=y=2;sh=0;I={}
def kes(n,x0,y0,x1,y1,P=None):
    a=I.setdefault(n,cv2.imread(G+n+'.jpg'));c=a[y0:y1,x0:x1].astype('f');h,w=c.shape[:2];cs=cv2.GaussianBlur(c,(0,0),2.2);o=cs[...,2]/np.maximum(cs[...,0],1.);y_=cs[...,1]/255       # kırmızı/mavi: gökte düşük, bulutta 1'e yakın
    ke=o[:8].ravel();g0=np.percentile(ke,50);pm=np.zeros((h,w),'uint8');cv2.fillPoly(pm,[np.int32([(a_-x0,b_-y0) for a_,b_ in P])],1);dg=cv2.distanceTransform(pm,cv2.DIST_L2,5)+14*cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(h//4+1,w//4+1)).astype('f'),(0,0),4)*12,(w,h));pm=np.clip(dg/34.,0,1)*pm;al=np.clip((o-g0-.05)/(max(.84-g0,.12)-.05),0,1);al=al*al*(3-2*al)
    al*=np.clip(pm*2,0,1);m=(al>.45).astype('uint8');k_,L,st,_=cv2.connectedComponentsWithStats(m);bu=1+int(np.argmax(st[1:,4]));m=(L==bu).astype('uint8');ff=np.pad(1-m,1,constant_values=1).copy();mk=np.zeros((ff.shape[0]+2,ff.shape[1]+2),'uint8');cv2.floodFill(ff,mk,(0,0),2);ic=(ff[1:-1,1:-1]!=2).astype('uint8');al=np.maximum(al*(cv2.GaussianBlur(cv2.dilate(ic,np.ones((17,17))).astype('f'),(0,0),4)),cv2.GaussianBlur(cv2.erode(ic,np.ones((7,7))).astype('f'),(0,0),3))
    # ışık çizgileri ve ufuk pusu değil, bulut kalsın: kenara doğru söner
    al*=pm*pm*(3-2*pm)
    al=np.clip(al,0,1);m=(al>.75).astype('f');b=cv2.GaussianBlur(c*m[...,None],(0,0),14)/(cv2.GaussianBlur(m,(0,0),14)[...,None]+1e-3);c=np.where(m[...,None]>0,c,np.clip(b,190,255));return np.dstack([c,al*255]).clip(0,255).astype('uint8')
for b in B:
    t=kes(*b,P=PL[B.index(b)][1]);s=.92;t=cv2.resize(t,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    if x+t.shape[1]>2046: x=2;y+=sh+4;sh=0
    assert y+t.shape[0]<1024,(b,y);A[y:y+t.shape[0],x:x+t.shape[1]]=t;Y.append((x,y,t.shape[1],t.shape[0]));x+=t.shape[1]+4;sh=max(sh,t.shape[0])
print('son',y+sh);cv2.imwrite(K+'T_DV_Bulut.png',A);k=A[...,3:]/255.;cv2.imwrite('/tmp/bu.jpg',(A[...,:3]*k+np.array((170,105,40))*(1-k)).astype('uint8'))
V=[];F=[];U=[];n=26
for i in range(n):
    q=(4,1,0,5,2,3,1,4)[i%8] if i<16 else int(rg.integers(0,6));x,y,w,h=Y[q];az=2*math.pi*(i+rg.uniform(-.3,.3))/n*1.;D=rg.uniform(3000,5200) if q in(0,1,4,5) else rg.uniform(4800,7500);W=D*(rg.uniform(.30,.44) if q in(0,1,4,5) else rg.uniform(.16,.30));Hh=W*h/w;z0=D*(rg.uniform(.03,.14) if q in(4,5) else rg.uniform(.09,.30));t=np.array((-math.sin(az),math.cos(az)))*(1 if rg.random()<.5 else -1);c=np.array((math.cos(az),math.sin(az)))*D;b=len(V)
    for a,e in((-.5,0),(.5,0),(.5,1),(-.5,1)): p=c+t*W*a;V.append((100*p[0],100*p[1],100*(z0+Hh*e)));U.append(((x+2+(a+.5)*(w-4))/2048,1-(y+2+(1-e)*(h-4))/1024))
    F.append((b,b+1,b+2,b+3))
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_DV_Bulut');me.from_pydata([tuple(map(float,v)) for v in V],[],F);me.materials.append(bpy.data.materials.new('DV_Bulut'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32(U).ravel());o=bpy.data.objects.new('SM_DV_Bulut',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_Bulut.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
