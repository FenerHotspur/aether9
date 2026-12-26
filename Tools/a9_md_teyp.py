# Makaralı teyp (sahibin medya paketi, resim 17'den esin; çizim ve yazılar bizim, marka yok) -> Paket/Medya/SM_MD_{Teyp,Makara,Bant,TeypIbre}.fbx + T_MD_Teyp.png.   python3 Tools/a9_md_teyp.py [bak]
# Eksen: +X ön yüz, z=0 taban, cm'ye çevrilir. Gövde 0,43 x 0,20 x 0,46 m. Makara göbeği (0,115; ±0,108; 0,352), VU ibreleri (0,1035; -0,062 ve 0,006; 0,118).
# Ölçüler oyunda: A9TapeDeck.cpp. Göstergeler çalan kaydın gerçek zarfını gösterir (Content/Data/Media/zarf.txt).
k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("S_=4096","S_=1024").replace("Paket/Atesleme/","Paket/Medya/"))
S_=1024;Y.clear();A=np.zeros((S_,S_,4),'uint8');A[:]=(120,124,124,150);n1=lambda h,w,s:gur(h,w,s,1.)[...,0]
def yuzey(ad,x,y,w,h,t,p): A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=p;Y[ad]=(x,y,w,h)
kaz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=40,sigmaY=.7)*.5
def on(d,e,k):                                                              # ön yüz 430 x 460 mm -> 688 x 736
    q_=1.6;R=lambda x0,y0,x1,y1,**a:d.rectangle([x0*q_,y0*q_,x1*q_,y1*q_],**a);T=lambda s,x,y,z=9,r=(40,42,44):d.text((x*q_,y*q_),s,font=Fk(int(z*q_)),fill=r,anchor='mm')
    R(4,4,426,456,outline=(120,122,122),width=2);[d.ellipse([(x-3)*q_,(y-3)*q_,(x+3)*q_,(y+3)*q_],fill=(96,98,98)) for x in(12,418) for y in(12,448)]
    R(118,232,312,292,fill=(46,48,50));T('CAPE HALCYON RECORDS',215,250,9,(206,204,192));T('TWO TRACK   7 1/2 IPS',215,272,7,(170,170,162))
    for x,s in((153,'LEFT'),(221,'RIGHT')):                                    # iki ışıklı gösterge
        R(x-30,318,x+30,364,fill=(26,26,28));R(x-26,322,x+26,360,fill=(250,214,140));e.rectangle([(x-26)*q_,322*q_,(x+26)*q_,360*q_],fill=255)
        for i,v in enumerate((-20,-10,-5,0,3)): a=math.radians(-42+84*i/4);d.line([((x+30*math.sin(a))*q_,(362-30*math.cos(a))*q_),((x+35*math.sin(a))*q_,(362-35*math.cos(a))*q_)],fill=(170,40,30) if v>=0 else (40,34,24),width=2)
        d.text((x*q_,352*q_),'VU',font=Fk(11),fill=(50,40,28),anchor='mm');T(s,x,372,6)
    for i,s in enumerate(('REW','STOP','PLAY','FF')): R(272+34*i,330,300+34*i,356,fill=(214,208,192) if i!=2 else (120,150,120),outline=(60,60,60),width=2);T(s,286+34*i,343,7)
    T('VOLUME',60,424,7);T('TONE',120,424,7);T('LINE',330,424,7);T('REMOTE',390,424,7);T('REWIND AFTER USE.  REWIND BEFORE USE TOO.',215,444,7,(120,40,30))
cizim('on',0,0,688,736,(172,174,172),on,84);t=A[0:736,0:688,:3].astype('f');m=(A[0:736,0:688,3]>60)[...,None];A[0:736,0:688,:3]=np.clip(t*(1+kaz(736,688)[...,None]*.5*m),0,255)
yy,xx=np.mgrid[:328,:328].astype('f');r_=np.hypot(xx-164,yy-164);f_=np.arctan2(yy-164,xx-164);t=np.float32((178,180,180))[None,None]*(1+.05*np.sin(f_*2+1)+.03*np.sin(r_*1.9)+.02*n1(328,328,1.))[...,None];yuzey('makara',692,0,328,328,t,74)
t=np.float32((44,54,66))[None,None]*(1+.10*np.sin(r_*2.6)+.05*n1(328,328,1.2))[...,None];yuzey('bant',692,332,328,328,t,96)
for i,(ad,c,p,uz) in enumerate((('celik',(170,172,170),88,kaz),('koyu',(48,50,52),150,None),('siyah',(24,24,25),110,None),('krom',(190,192,192),66,kaz),('kirmizi',(170,34,26),110,None),('yan',(150,153,152),110,kaz))): koy(ad,c,(i%4)*254,740+(i//4)*142,250,138,p,.05,.05,uz)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<62),62,A[:,:,3]);cv2.imwrite(K+'T_MD_Teyp.png',A)
def yaz(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('M_MD_Teyp'))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.005)
    for e_ in b.edges: e_.smooth=len(e_.link_faces)==2 and e_.calc_face_angle(0)<math.radians(35)
    for f in b.faces: f.smooth=True
    b.to_mesh(me);b.free();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/%s.blend'%ad);print(ad,sum(len(f)-2 for f in F));V.clear();F.clear();U.clear()
W,Dp,H=.215,.10,.46;res=lambda ad,p:q(p,[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
ku((-.002,0,H/2+.012),(2*Dp-.004,2*W,H),'yan');res('on',[(Dp-.003,-W,.012),(Dp-.003,W,.012),(Dp-.003,W,H+.012),(Dp-.003,-W,H+.012)]);[ku((sx*.07,sy*.17,.006),(.03,.03,.012),'siyah') for sx in(1,-1) for sy in(1,-1)]
P=lambda mx,my:(Dp,(mx-215)/1000,(460-my)/1000+.012)                         # yüz üstü mm -> dünya
def dugme(mx,my,r,h=.016): x,y,z=P(mx,my);tor((x-.003,y,z),(1,0,0),[(0,r*1.25,'koyu'),(.004,r*1.2,'koyu'),(.004,r,'krom'),(h,r*.92,'krom')],'krom',20);ku((x+h-.0015,y,z+r*.45),(.003,.0022,r*.8),'siyah')
dugme(60,396,.020);dugme(120,396,.014);dugme(330,396,.014);dugme(390,396,.014);x,y,z=P(215,262)
ku((x+.012,y,z-.004),(.030,.190,.056),'celik');ku((x+.028,y,z+.004),(.004,.150,.022),'koyu');[tor((x-.002,P(m_,250)[1],P(0,250)[2]),(1,0,0),[(0,.013),(.030,.013),(.032,.009)],'krom',18) for m_ in(96,334)]
for i in range(4): x,y,z=P(286+34*i,343);ku((x+.003,y,z),(.010,.027,.025),'celik' if i!=2 else 'kirmizi')
for s in(1,-1): tor((Dp-.003,s*.108,.352),(1,0,0),[(0,.020),(.014,.020),(.014,.006),(.030,.006),(.032,.003)],'krom',16)
yaz('SM_MD_Teyp')
def disk(x0,x1,ri,ro,ad,k_=48,delik=0,hw=0.):                                # makaranın yanağı: üç büyük pencere
    c=lambda r,a,x:(x,r*math.sin(a),r*math.cos(a));T=lambda r,a:bol(ad,.5+.5*r/ro*math.sin(a),.5-.5*r/ro*math.cos(a))
    R=[ri,ro] if not delik else [ri,.036,.074,ro]
    for i in range(k_):
        a,b=2*math.pi*i/k_,2*math.pi*(i+1)/k_
        for j,(r0,r1) in enumerate(zip(R,R[1:])):
            if delik and j==1 and (i%(k_//delik))<(k_//delik)*hw: continue
            for x,s in((x1,1),(x0,-1)): p=[c(r0,a,x),c(r1,a,x),c(r1,b,x),c(r0,b,x)];t=[T(r0,a),T(r1,a),T(r1,b),T(r0,b)];q(p[::-1] if s>0 else p,t[::-1] if s>0 else t)
        for r,s in((ro,1),(ri,-1)): p=[c(r,a,x0),c(r,b,x0),c(r,b,x1),c(r,a,x1)];q(p[::s],[bol('krom',.5,.5)]*4)
disk(.0115,.0130,.012,.0889,'makara',54,3,.62);disk(-.0005,.0010,.012,.0889,'makara',54,3,.62);tor((0,0,0),(1,0,0),[(.0010,.030),(.0115,.030)],'celik',24);yaz('SM_MD_Makara')
tor((.0012,0,0),(1,0,0),[(0,.078),(.0100,.078)],'siyah',40,False)
for x,s in((.0112,1),(.0012,-1)):
    for i in range(40): a,b=2*math.pi*i/40,2*math.pi*(i+1)/40;c=lambda r,a_:(x,r*math.sin(a_),r*math.cos(a_));T=lambda r,a_:bol('bant',.5+.5*r/.078*math.sin(a_),.5-.5*r/.078*math.cos(a_));p=[c(.030,a),c(.078,a),c(.078,b),c(.030,b)];t=[T(.030,a),T(.078,a),T(.078,b),T(.030,b)];q(p[::-1] if s>0 else p,t[::-1] if s>0 else t)
yaz('SM_MD_Bant');ku((0,0,.017),(.0006,.0010,.034),'siyah');yaz('SM_MD_TeypIbre')
