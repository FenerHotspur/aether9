# Arşiv ofisinde duran, elle okunan dosyalar: Content/Data/Media/dosya.txt sırasıyla -> SM_MD_Dosya_<n>.fbx + T_MD_Dosya.png.   python3 Tools/a9_md_dosya.py
# Karton kapak 32 x 24 cm, kenarında etiket, içinden taşan kâğıtlar. Eksen: +X üst kenar, z=0 masa.
k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("S_=4096","S_=1024").replace("Paket/Atesleme/","Paket/Medya/"))
S_=1024;Y.clear();A=np.zeros((S_,S_,4),'uint8');A[:]=(150,190,206,190);ELI=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf') else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',z);TY=lambda z:ImageFont.truetype('/home/claude/aether9/Content/Slate/Fonts/CourierPrime-Regular.ttf',z)
D=[l.rstrip('\n').split('|') for l in open('/home/claude/aether9/Content/Data/Media/dosya.txt',encoding='utf-8') if l[0]=='@'];RN=((206,166,108),(196,176,130),(210,150,110),(178,182,160),(150,176,190),(120,70,56),(238,226,170),(92,104,96))
for n,p in enumerate(D):
    def on(d,e,k,p=p,n=n):
        d.rectangle([330,70,690,190],fill=(232,226,206),outline=(120,100,70),width=2);z=34
        while d.textlength(p[2],font=TY(z))>336: z-=1
        d.text((510,112),p[2],font=TY(z),fill=(36,34,32),anchor='mm');d.text((510,160),p[1],font=TY(22),fill=(120,40,30),anchor='mm');d.line([20,20,20,380],fill=tuple(int(c*.8) for c in RN[n]),width=3)
        if n==1: d.ellipse([90,230,190,330],outline=tuple(int(c*.78) for c in RN[n]),width=7)      # kahve halkası
        if n==2: d.ellipse([560,260,590,286],fill=(120,30,40));d.ellipse([594,280,604,288],fill=(120,30,40))      # vişne
        if n==6: d.rectangle([0,0,760,400],fill=(240,228,172));[d.line([40,60+44*i,720,60+44*i],fill=(170,180,190),width=2) for i in range(8)];d.text((380,200),'DAD',font=ELI(150),fill=(50,60,120),anchor='mm')
        if n==5: [d.line([40,40+56*i,300,40+56*i],fill=(150,100,82),width=2) for i in range(6)]
        if n==3: d.text((180,130),'DRAWER',font=TY(30),fill=(150,40,30),anchor='mm')
    cizim('on%d'%n,(n%1)*0,n*204,760,200,RN[n],on,200) if 0 else None
    I=Image.new('RGB',(760,400),RN[n]);on(ImageDraw.Draw(I),None,1);a=np.asarray(I)[...,::-1].astype('f');hh=190 if n==7 else 254;a=cv2.resize(a,(510,hh),interpolation=cv2.INTER_AREA)*(1+.025*gur(hh,510,40.,1.)[...,:1]+.03*gur(hh,510,1.,1.)[...,:1]);x,y=(n%2)*512,(n//2)*256;A[y:y+hh,x:x+510,:3]=np.clip(a,0,255);A[y:y+hh,x:x+510,3]=195;Y['on%d'%n]=(x,y,510,hh)
for i,(ad,c) in enumerate((('kagit',(228,222,204)),('kenar',(176,142,92)),('sut',(244,240,228)),('camdip',(168,180,176)))): koy(ad,c,514+i*127,962,124,58,200,.05,.05,None)
cv2.imwrite(K+'T_MD_Dosya.png',A)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/S_,(y+k+min(max(b,0),1)*(h-2*k))/S_)
def yaz(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('MD_Dosya'))
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,sum(len(f)-2 for f in F));V.clear();F.clear();U.clear()
r_=np.random.default_rng(65);W,H=.32,.235
for n in range(len(D)):
    ku((0,0,.0015),(H,W,.003),'kenar');[ku((r_.normal(0,.002)+.004,r_.normal(0,.003),.0045+.002*i),(H-.018,W-.026,.0017),'kagit',(lambda a:np.array(((math.cos(a),-math.sin(a),0),(math.sin(a),math.cos(a),0),(0,0,1))))(r_.normal(0,.012))) for i in range(4)]
    z=.0132;ku((0,0,z),(H,W,.002),'kenar');q([(-H/2,-W/2,z+.0013),(-H/2,W/2,z+.0013),(H/2,W/2,z+.0013),(H/2,-W/2,z+.0013)][::1],[bol('on%d'%n,*t) for t in((1,1),(0,1),(0,0),(1,0))]);yaz('SM_MD_Dosya_%d'%n)
# bir bardak süt (bar): kalın dipli su bardağı; süt ağzın 1,5 cm altında durur
def hal(P,ad,a,b,n=20): [q([(r0*math.cos(t0),r0*math.sin(t0),z0),(r0*math.cos(t1),r0*math.sin(t1),z0),(r1*math.cos(t1),r1*math.sin(t1),z1),(r1*math.cos(t0),r1*math.sin(t0),z1)],[bol(ad,a+.1*i/n,b)]*4) for (r0,z0),(r1,z1) in zip(P[:-1],P[1:]) for i in range(n) for t0,t1 in((2*math.pi*i/n,2*math.pi*(i+1)/n),)]
hal([(.001,0),(.030,0),(.031,.012)],'camdip',.4,.5);hal([(.031,.012),(.0355,.115)],'sut',.4,.5);hal([(.0355,.115),(.036,.130),(.034,.130),(.0335,.115)],'camdip',.4,.3);hal([(.0335,.115),(.001,.115)],'sut',.6,.6);yaz('SM_BA_Sut');os.replace(K+'SM_BA_Sut.fbx',K+'../Bar/SM_BA_Sut.fbx')
