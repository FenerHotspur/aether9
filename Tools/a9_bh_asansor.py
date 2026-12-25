# Yük asansörü (HANGAR B <-> SILO-4): kabin, kuyu, iki parçalı kat kapısı, kat göstergesi -> Paket/Hangar/isikli/SM_BH_{Kabin,Kuyu,KapiUst,KapiAlt,Ibre}.fbx.  python3 Tools/a9_bh_asansor.py
# Eksen: sıfır kapı düzleminde yerin ortası, +X dışarı (kapıdan çıkış), kabin -X'te. Kabinin ışığı köşe rengine burada yazılır (alfa = lamba, hangarın malzemesi).
s0=open('/home/claude/aether9/Tools/a9_bh_hangar.py',encoding='utf-8').read();e_=s0.index("# ================ KABUK");exec(s0[:e_].replace("cv2.imwrite(K+'T_BH","None and cv2.imwrite(K+'T_BH"))
G2,D2_,H2=1.60,2.80,2.95                                                  # yarı en, derinlik, boy
ISIK=np.array((-1.35,0,2.78))
def yazk(ad,isik=None):
    if ad in('SM_BH_Kabin','SM_BH_Kuyu','SM_BH_KapiUst','SM_BH_KapiAlt'):
        ot=-.25                                                         # kapı ve kabin duvarın arkasındadır: kanatlar duvarın içine kayar
        for i,p in enumerate(V): V[i]=(p[0]+ot,p[1],p[2])
        if isik is not None: isik=np.array(isik)+(ot,0,0)
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for(a,b) in k for c in(a,1-b)]))
    if isik is not None:
        r=[]
        for f in F:
            P=np.array([V[i] for i in f]);n=np.cross(P[1]-P[0],P[2]-P[0]);n/=np.linalg.norm(n)+1e-9;c0=P.mean(0)
            for p in P: p=p+(c0-p)*.02;d=isik-p;L=np.linalg.norm(d);g=.30*max(0,n@d/L)/(L*L*.55+.25)+.045+.05*max(0,-n[2]);r+=[0,0,0,math.sqrt(min(g/4*3.2,1))]
        d=me.color_attributes.new('Isik','BYTE_COLOR','CORNER');d.data.foreach_set('color_srgb',np.float32(r))
    me.polygons.foreach_set('use_smooth',[False]*len(F));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+'isikli/'+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP',colors_type='SRGB');print(ad,'üçgen',sum(len(f)-2 for f in F),ml);V.clear();F.clear();U.clear();M.clear()
# ---- kabin: çelik taban, 1,15 m'ye kadar sac, üstü tel kafes (arkasından kuyu akar)
for i in range(5):
    for j in range(5): x0,x1=[-.06-(D2_-.06)*(i+e)/5 for e in(1,0)];y0,y1=[-G2+2*G2*(j+e)/5 for e in(0,1)];ku(((x0+x1)/2,(y0+y1)/2,.012),(x1-x0-.01,y1-y0-.01,.024),'koyu')
for s in(1,-1):
    for k in range(4): x=-.38-.70*k;[ku((x,s*(G2-.03),z),(.68,.04,.56),'bej') for z in(.31,.88)]
    [kir((-.05-D2_*t,s*(G2-.03),.03),(-.05-D2_*t,s*(G2-.03),H2),.06,.06,'sari' if t in(0,1) else 'celik') for t in(0,.25,.5,.75,.99)];kir((-.05,s*(G2-.06),1.18),(-D2_,s*(G2-.06),1.18),.05,.09,'ahsap');kir((-.05,s*(G2-.03),H2-.04),(-D2_,s*(G2-.03),H2-.04),.07,.09,'celik')
    for x in np.arange(-.12,-D2_,-.075): kir((x,s*(G2-.02),1.2),(x,s*(G2-.02),H2-.05),.006,.006,'celik')
    for z in np.arange(1.28,H2-.05,.075): kir((-.05,s*(G2-.02),z),(-D2_,s*(G2-.02),z),.006,.006,'celik')
for k in range(4): y=-G2+.42+.79*k;[ku((-D2_+.02,y,z),(.04,.76,.56),'bej') for z in(.31,.88)]
kir((-D2_+.05,-G2,1.18),(-D2_+.05,G2,1.18),.05,.09,'ahsap');kir((-D2_+.02,-G2,H2-.04),(-D2_+.02,G2,H2-.04),.07,.09,'celik')
for y in np.arange(-G2+.07,G2,.075): kir((-D2_+.02,y,1.2),(-D2_+.02,y,H2-.05),.006,.006,'celik')
for z in np.arange(1.28,H2-.05,.075): kir((-D2_+.02,-G2,z),(-D2_+.02,G2,z),.006,.006,'celik')
for x in(-.5,-1.35,-2.2): kir((x,-G2,H2-.03),(x,G2,H2-.03),.08,.08,'celik')
ku((-D2_/2,0,H2+.02),(D2_,2*G2,.03),'koyu');tor(tuple(ISIK+(0,0,-.02)),(0,0,1),[(0,.03),(.02,.085),(.08,.085),(.10,.05)],'isik',14);[boru([tuple(ISIK+(.10*math.cos(a),.10*math.sin(a),.10)),tuple(ISIK+(.10*math.cos(a),.10*math.sin(a),-.02)),tuple(ISIK+(0,0,-.07))],.004,'koyu',4) for a in np.arange(6)*math.pi/3]
ku((-.42,G2-.10,1.42),(.20,.08,.42),'koyu');[tor((-.42,G2-.14,z),(0,-1,0),[(0,.032),(.025,.028)],c,14) for z,c in((1.52,'yesil'),(1.42,'yesil'),(1.31,'kirmizi'))]
MT[0]='BH_Esya';q([(-D2_+.045,.55,1.32+.55),(-D2_+.045,-.55,1.32+.55),(-D2_+.045,-.55,1.32+.13),(-D2_+.045,.55,1.32+.13)][::-1],[bol('t_yuk',*u,1) for u in((0,0),(1,0),(1,1),(0,1))][::-1]) if 0 else None
yazk('SM_BH_Kabin',ISIK)
# ---- kuyu: üç duvar, 24 m boyunca döşenir; malzeme kaydırır (UV0: 4 m döşeme, V yükseklik)
MT[0]='BH_Kuyu';w=G2+.075;d_=D2_+.18
for P in([(0,w),(-d_,w)],[(-d_,w),(-d_,-w)],[(-d_,-w),(0,-w)]):
    (a0,b0),(a1,b1)=P;L=math.hypot(a1-a0,b1-b0)
    for z0,z1 in((-.3,1.5),(1.5,3.3)): q([(a0,b0,z0),(a1,b1,z0),(a1,b1,z1),(a0,b0,z1)],[(0,z0/4),(L/4,z0/4),(L/4,z1/4),(0,z1/4)])
yazk('SM_BH_Kuyu');MT[0]='BH_Esya'
# ---- kat kapısı: iki parça, dikey ayrılır (üst yarı yukarı, alt yarı aşağı)
for ad,z0,z1 in(('KapiUst',1.55,3.08),('KapiAlt',.01,1.55)):
    ku((.05,0,(z0+z1)/2),(.045,2*G2+.10,z1-z0-.01),'bej');[kir((.09,-G2-.02,z),(.09,G2+.02,z),.05,.09,'celik') for z in(z0+.06,(z0+z1)/2,z1-.06)];[kir((.09,y,z0+.03),(.09,y,z1-.03),.05,.07,'celik') for y in np.linspace(-G2,G2,5)];kir((.095,-G2-.02,1.55),(.095,G2+.02,1.55),.06,.12,'serit');[kir((.01,y,z0+.03),(.01,y,z1-.03),.05,.06,'celik') for y in np.linspace(-G2,G2,4)];ku((.13,0,z0+.35 if ad=='KapiAlt' else z0+.25),(.05,.34,.05),'krom');yazk('SM_BH_'+ad,np.array((2.4,.6,3.4)))
# ---- söve: kapının çevresini kapatır (iki katta da)
for s in(1,-1): ku((-.10,s*1.74,1.55),(.42,.24,3.1),'bej');kir((.12,s*1.64,.02),(.12,s*1.64,3.1),.05,.10,'serit')
ku((-.10,0,3.37),(.42,3.74,.62),'bej');kir((.12,-1.7,3.08),(.12,1.7,3.08),.05,.10,'serit');yazk('SM_BH_Sove',np.array((2.4,.6,3.4)))
# ---- kat göstergesi: yarım daire kadran ve ibre (kapının üstünde)
n_=16;[q([(.12,.42*math.cos(math.pi*(i+e)/n_)*r_,.42*math.sin(math.pi*(i+e)/n_)*r_) for r_,e in((0,0),(1,0),(1,1))],[bol('beyaz',.5,.5)]*3) for i in range(n_)];boru([(.125,.42*math.cos(t),.42*math.sin(t)) for t in np.linspace(0,math.pi,17)],.018,'sari',6);boru([(.125,-.43,0),(.125,.43,0)],.018,'sari',6);[boru([(.128,.34*math.cos(a),.34*math.sin(a)),(.128,.40*math.cos(a),.40*math.sin(a))],.007,'siyah',4) for a in np.linspace(.35,math.pi-.35,7)];yazk('SM_BH_Kadran',np.array((1.6,.2,1.)))
boru([(.135,0,-.03),(.135,0,.36)],.009,'kirmizi',5);tor((.12,0,0),(1,0,0),[(0,.035),(.03,.03)],'koyu',12);yazk('SM_BH_Ibre',np.array((1.6,.2,1.)))
