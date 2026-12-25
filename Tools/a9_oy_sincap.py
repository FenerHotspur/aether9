# Sincap: sahibin paftasındaki beş poz -> T_OY_Sincap.png + SM_OY_Sincap0..4.fbx (kameraya dönen kart; 1 birim = gerçek boy).  python3 Tools/a9_oy_sincap.py
import cv2,numpy as np,bpy
R='/home/claude/aether9/Kaynak_Varliklar/';K=R+'Paket/Orman/';I=cv2.imread(R+'Paketler_2412/orman_yolu/asil/05_sincap.jpg');H,W=I.shape[:2]
# kutular: x0,x1,y0,y1; boy (m) pozun kutu yüksekliğinin gerçek karşılığı
P=[('bind',34,380,370,536),('dik',368,562,266,532),('kos',572,908,322,520),('tirman',880,1092,228,612),('ye',1096,1306,308,534)]
f=I.astype('f');bg=cv2.GaussianBlur(f,(0,0),3);X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));m=np.zeros((H,W),bool);m[60:250,40:360]=m[560:740,60:980]=m[60:200,560:860]=1;m[300:540,0:26]=1;m[20:220,1100:1330]=1;m[560:740,1110:1330]=1;m[230:360,60:300]=1;m[300:480,1316:]=1
A=np.stack([np.ones_like(X),X,Y,X*Y,X*X,Y*Y,Y**3,X*X*Y,X*Y*Y],-1);co,_,_,_=np.linalg.lstsq(A[m][::7],f[m][::7],rcond=None);B=A@co
d=f-B;kr=np.abs(d-d.mean(2,keepdims=True)).max(2);ko=-(d.mean(2));T=[]
for ad,x0,x1,y0,y1 in P:
    g=np.full((H,W),cv2.GC_BGD,'uint8');b=np.s_[y0:y1,x0:x1];kes=np.clip(kr/10,0,2)+np.clip((ko-34)/30,0,2);g[b]=np.where(kes[b]>1.1,cv2.GC_FGD,np.where(kes[b]>.35,cv2.GC_PR_FGD,cv2.GC_PR_BGD))
    cv2.grabCut(I,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);a=((g==1)|(g==3)).astype('uint8')
    if ad!='tirman':                                                      # ayakların arasında kalan aydınlık zemin ve gölgesi
        yy=y0+int((y1-y0)*(.62 if ad in('bind','kos') else .78));q=I.astype('f');du=np.sqrt(np.maximum(cv2.GaussianBlur(q.mean(2)**2,(0,0),1.6)-cv2.GaussianBlur(q.mean(2),(0,0),1.6)**2,0));z=((q.max(2)-q.min(2))<13)&(q.mean(2)>118)&(du<9);z[:yy]=0;a[cv2.dilate(cv2.morphologyEx(z.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3),'uint8')),np.ones((3,3),'uint8'))>0]=0
    n,l,s,_=cv2.connectedComponentsWithStats(a);a=(l==1+s[1:,4].argmax()).astype('uint8');a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((3,3),'uint8'))
    c=I.copy();ic=cv2.erode(a,np.ones((5,5),'uint8'));c=cv2.inpaint(c,((1-ic)*cv2.dilate(a,np.ones((25,25),'uint8'))),5,cv2.INPAINT_TELEA);al=np.clip(cv2.GaussianBlur(a.astype('f'),(0,0),1.)*1.25-.12,0,1);k=np.dstack([c,al*255]).astype('uint8')[b];T.append((ad,cv2.resize(k,None,fx=1.2,fy=1.2,interpolation=cv2.INTER_CUBIC)))
D=np.zeros((1024,1024,4),'uint8');D[...,:3]=(70,82,92);yer={};x=y=4;sh=0
for ad,t in sorted(T,key=lambda q:-q[1].shape[0]):
    h,w=t.shape[:2]
    if x+w>1020: x=4;y+=sh+8;sh=0
    D[y:y+h,x:x+w]=t;yer[ad]=(x,y,w,h);x+=w+8;sh=max(sh,h)
x,y,w,h=yer['bind'];D[y+138:y+h+2,x+258:x+w+2,3]=0                       # kuyruğun altındaki gölge
cv2.imwrite(K+'T_OY_Sincap.png',D);print(yer)
px=.205/((531-272)*1.2)                                                 # dik duran gri sincap ~20,5 cm görünür boy
for i,(ad,t) in enumerate(T):
    x,y,w,h=yer[ad];bpy.ops.wm.read_factory_settings(use_empty=True);gw,gh=w*px*50,h*px*100;z0=-h*px*100*.5 if ad=='tirman' else -.4
    me=bpy.data.meshes.new('s');me.from_pydata([(0,-gw,z0),(0,gw,z0),(0,gw,z0+gh),(0,-gw,z0+gh)],[],[(0,1,2,3)]);me.materials.append(bpy.data.materials.new('OY_Sincap'));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(x+w)/1024,1-(y+h)/1024,x/1024,1-(y+h)/1024,x/1024,1-y/1024,(x+w)/1024,1-y/1024]))
    o=bpy.data.objects.new('SM_OY_Sincap%d'%i,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+'SM_OY_Sincap%d.fbx'%i,use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
