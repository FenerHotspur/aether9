# BAKIM HANGARI (HANGAR B): sahibin silo ve hangar paketi, resim 03 -> Paket/Hangar/SM_BH_{Kabuk,Demir,Dis,Huzme}.fbx + T_BH_{Sac,Sac_N,Esya}.png.  python3 Tools/a9_bh_hangar.py
# Kendi ekseni, metre: sıfır zeminin ortası; +X büyük sürgülü kapı (güneş oradan girer), -X yük asansörü. 40 x 28 m, saçak 11, mahya 14,5. Üste +X = tünel +Y (yaw 90).
s0=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(s0[s0.index("import bpy"):s0.index("SIL={}")].replace("S_=1024","S_=2048").replace("Paket/Silo/","Paket/Hangar/"))
Y.clear();A=np.zeros((S_,S_,4),'uint8');A[:]=(90,92,92,150);HW,HL,HE,HR=14.,20.,11.,14.5;KY_,KZ=7.,8.
R3=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/silo_hangar/asil/03_vehicle_maintenance_hangar_bay.jpg')
# ---------------- oluklu sac: 4 m döşenir, dikişsiz
N=1024;yy,xx=np.mgrid[:N,:N].astype('f')
def don(sg,sy=None): f=np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None];sy=sy or sg;b=np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*np.exp(-2*math.pi**2*((f[0]*sy)**2+(f[1]*sg)**2))).real;return (b/b.std()).astype('f')
fz=(xx/N*16)%1;pro=np.clip((np.abs(fz-.5)-.18)*9,0,1);dy_=np.minimum(yy%512,512-yy%512);ek=np.exp(-(dy_/2.2)**2);viz=np.zeros((N,N),'f')
for i in range(16):
    for y in(14,270,526,782): cv2.circle(viz,(int(i*64+32),y),4,1.,-1)
ak=np.clip(don(3,150)-1.1,0,2)*(.4+.6*np.clip(don(40),0,1));pas=np.clip(don(5,60)-1.9,0,2);sac=np.float32((150,160,164))[None,None]*(1+.05*don(70)+.03*don(1.2)-.10*(1-pro)*(np.abs(fz-.5)>.1)-.30*ek)[...,None]
sac=sac*(1-np.clip(ak*.30,0,.5))[...,None]+np.float32((74,96,122))*np.clip(ak*.30,0,.5)[...,None];sac=sac*(1-np.clip(pas*.55,0,.8))[...,None]+np.float32((40,70,112))*np.clip(pas*.55,0,.8)[...,None];sac*=(1-.35*viz)[...,None]
oy=pro*9+ek*-3+viz*2+.25*don(1.5);dx=(np.roll(oy,-1,1)-np.roll(oy,1,1))*.55;dy=(np.roll(oy,-1,0)-np.roll(oy,1,0))*.55;n=np.dstack([-dx,dy,np.full_like(dx,3.2)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
cv2.imwrite(K+'T_BH_Sac.png',np.dstack([sac.clip(0,255),np.clip(150+40*pas,0,255)]).astype('uint8'));cv2.imwrite(K+'T_BH_Sac_N.png',((n*.5+.5)[:,:,::-1]*255).astype('uint8'))
# ---------------- eşya atlası
ciz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.5
koy('celik',(150,152,146),0,0,500,250,160,.35,.10);koy('koyu',(66,72,74),504,0,250,250,150,.5);koy('sari',(214,160,28),758,0,250,250,130,.75);koy('kirmizi',(152,34,26),1012,0,250,250,110,.7);koy('krom',(180,182,182),1266,0,250,120,70,0,.05,ciz);koy('siyah',(32,32,33),1266,124,250,126,200,0,.10)
koy('ahsap',(156,118,76),1520,0,500,250,200,0,.12,lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=60,sigmaY=1.6)*1.1);koy('lastik',(38,38,39),0,254,500,120,210,0,.10,lambda h,w:np.where((np.mgrid[:h,:w][1]//14+np.mgrid[:h,:w][0]//24)%2==0,.0,-.35).astype('f'))
koy('yesil',(38,84,58),504,254,250,120,100,.4);koy('mavi',(74,98,120),758,254,250,120,140,.4);koy('beyaz',(212,210,198),1012,254,250,120,120,.35);koy('karton',(168,128,84),1266,254,250,120,215);koy('pas',(120,72,42),1520,254,250,120,215,0,.2);koy('isik',(255,250,236),1774,254,60,60,30);koy('gok',(206,224,240),1838,254,60,60,30)
koy('cizgi',(212,166,40),0,378,500,60,190,.95,.12);koy('kutuk',(108,86,60),0,442,250,250,215,0,.2);koy('hali',(92,96,74),254,442,250,250,230,0,.16,lambda h,w:rg.normal(0,.05,(h,w)).astype('f'));koy('bej',(178,174,158),508,442,500,250,170,.25,.10)
ser=np.zeros((250,500,3),'f');ser[:]=(28,160,214);g_=(np.mgrid[:250,:500].sum(0)//50)%2==0;ser[g_]=(34,34,36);ser*=(1+gur(250,500,8,.07));A[442:692,1012:1512,:3]=ser.clip(0,255);A[442:692,1012:1512,3]=140;Y['serit']=(1012,442,500,250)
def tab(ad,L,x,y,w,h,z,r=(34,34,36)):
    I=Image.new('RGB',(w*2,h*2),z);d=ImageDraw.Draw(I);[d.text((w,py*h*2),s,font=Ftn(k*2),fill=r,anchor='mm') for s,py,k in L];t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(h,w,1.5,.02)+gur(h,w,14,.04));A[y:y+h,x:x+w,:3]=t.clip(0,255);A[y:y+h,x:x+w,3]=150;Y[ad]=(x,y,w,h)
Ftn=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',z)
tab('t_sig',(('NO',.30,74),('SMOKING',.70,56)),1516,442,250,190,(206,202,188),(168,30,24));tab('t_cik',(('EXIT',.5,96),),1770,442,250,120,(30,92,58),(232,232,220));tab('t_yuk',(('FREIGHT LIFT',.28,60),('SILO-4',.66,82)),1516,636,500,190,(214,170,40));tab('t_hiz',(('5 MPH',.36,82),('SOUND HORN',.76,38)),1770,566,250,66*1,(206,202,188)) if 0 else None
tab('t_isim',(('HANGAR B',.36,150),('VEHICLE MAINTENANCE',.78,64)),0,696,1000,240,(58,72,84),(226,224,212))
def yerya(ad,s,x,y,w,h):                                                 # zemine şablonla yazı: beton rengi yok, alfa yerine çizgi renginin kendisi
    I=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(I).text((w,h),s,font=Ftn(int(h*1.5)),fill=255,anchor='mm');return np.asarray(I.resize((w,h),Image.LANCZOS)).astype('f')/255
cv2.imwrite(K+'T_BH_Esya.png',A)
# ---------------- model araçları: her yüzün malzemesi M'de
M=[];MT=['BH_Esya'];q0=q
def q(p,uv): q0(p,uv);M.append(MT[0])
T4=lambda *p:[(a/4.,-b/4.) for a,b in p];T8=lambda *p:[(a/8.,b/8.) for a,b in p]
def yaz(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for(a,b) in k for c in(a,1-b)]))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.02)
    for e in b.edges: e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<math.radians(34)
    for f in b.faces: f.smooth=True
    b.to_mesh(me);b.free();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
    print(ad,'üçgen',sum(len(f)-2 for f in F),ml);V.clear();F.clear();U.clear();M.clear()
def kir(a,b,w,h,ad='celik'):                                              # iki nokta arası kiriş (kutu kesit)
    a,b=np.array(a,float),np.array(b,float);t=b-a;L=np.linalg.norm(t);t/=L;y=np.cross((0,0,1.),t) if abs(t[2])<.95 else np.array((0,1.,0));y/=np.linalg.norm(y);z=np.cross(t,y);D=np.array((t,y,z)).T;P=lambda x,s,r:a+D@np.array((x,s*w/2,r*h/2));k=min(1,L/3)
    for s0_,r0,s1,r1 in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)): q([P(0,s1,r1),P(L,s1,r1),P(L,s0_,r0),P(0,s0_,r0)],[bol(ad,*u) for u in((0,.4),(k,.4),(k,0),(0,0))])
def yuz(P,ters=False,mal='BH_Sac',T=None): MT[0]=mal;q(P[::-1] if ters else P,(T[::-1] if ters else T));MT[0]='BH_Esya'
def cati(y): return HR-(HR-HE)*abs(y)/HW
# ================ KABUK: zemin, sac duvarlar, çatının altı (yüzler içeri bakar)
for x in np.arange(-HL,HL,2.5):
    for y in np.arange(-HW,HW,2.): yuz([(x,y,0),(x+2.5,y,0),(x+2.5,y+2,0),(x,y+2,0)],mal='BH_Zemin',T=T8((x,y),(x+2.5,y),(x+2.5,y+2),(x,y+2)))
PZ=(6.9,8.7)                                                              # yan pencere kuşağı
for s in(1,-1):
    for x in np.arange(-HL,HL,2.5):
        for z0,z1 in((0,2.4),(2.4,4.6),(4.6,PZ[0]),(PZ[1],HE)): P=[(x,s*HW,z0),(x+2.5,s*HW,z0),(x+2.5,s*HW,z1),(x,s*HW,z1)];yuz(P,s<0,'BH_Blok' if z1<2.5 else 'BH_Sac',T8((x,z0),(x+2.5,z0),(x+2.5,z1),(x,z1)) if z1<2.5 else T4((x,z0),(x+2.5,z0),(x+2.5,z1),(x,z1)))
def ucduvar(x0,ac_,ters):                                                 # uç duvar, kapı boşluklarıyla
    ys=sorted(set(list(np.arange(-HW,HW+.1,2.))+[v for a in ac_ for v in a[:2]]))
    for a,b in zip(ys,ys[1:]):
        m=(a+b)/2;z0=max([h for u,v,h in ac_ if u<m<v] or [0]);zs=[z0]+[z for z in(2.4,5.,8.) if z>z0+.05]
        for i,z in enumerate(zs):
            t0,t1=(zs[i+1],)*2 if i+1<len(zs) else (cati(a),cati(b));mal='BH_Blok' if t1<2.5 else 'BH_Sac';yuz([(x0,a,z),(x0,b,z),(x0,b,t1),(x0,a,t0)],ters,mal,(T8 if t1<2.5 else T4)((a,z),(b,z),(b,t1),(a,t0)))
LF=(6.6,10.2,3.6);ucduvar(-HL,[LF],False);ucduvar(HL,[(-KY_,KY_,KZ)],True)
GP=((3.0,5.6),)                                                           # çatı ışıklığı (|y| aralığı)
for s in(1,-1):
    for x in np.arange(-HL,HL,2.5):
        for a,b in((0,3.0),(5.6,8.4),(8.4,HW)): P=[(x,s*a,cati(a)),(x+2.5,s*a,cati(a)),(x+2.5,s*b,cati(b)),(x,s*b,cati(b))];yuz(P,s>0,'BH_Sac',T4((x,a),(x+2.5,a),(x+2.5,b),(x,b)))
# asansör kuyusu: üç duvar, tavan; platform sac
a,b,h=LF;d=3.2;xk=-HL
for P in([(xk,a,0),(xk-d,a,0),(xk-d,a,h),(xk,a,h)],[(xk-d,a,0),(xk-d,b,0),(xk-d,b,h),(xk-d,a,h)],[(xk-d,b,0),(xk,b,0),(xk,b,h),(xk-d,b,h)]): w_=np.linalg.norm(np.subtract(P[1],P[0]));yuz(P,False,'BH_Blok',T8((0,0),(w_,0),(w_,h),(0,h)))
yuz([(xk,a,h),(xk-d,a,h),(xk-d,b,h),(xk,b,h)],False,'BH_Sac',T4((0,0),(d,0),(d,b-a),(0,b-a)));yuz([(xk,a,.0),(xk,b,.0),(xk-d,b,.0),(xk-d,a,.0)],False,'BH_Zemin',T8((0,a),(0,b),(-d,b),(-d,a)))
yaz('SM_BH_Kabuk')
# ================ DEMİR: çerçeveler, vinç, borular, lambalar, eşya
XS=np.arange(-HL+.3,HL+.1,(2*HL-.6)/8)
for i,x in enumerate(XS):
    uc=i in(0,8)
    for s in(1,-1):
        kir((x,s*(HW-.28),0),(x,s*(HW-.28),HE-.1),.30,.46);ku((x,s*(HW-.28),.02),(.60,.62,.04),'koyu');ku((x,s*(HW-.28),1.0),(.34,.50,1.1),'sari' if i%2 else 'serit')
        kir((x,s*(HW-.2),HE-.12),(x,0,HR-.16),.16,.22);kir((x,s*(HW-.95),8.05),(x,s*(HW-.3),7.0),.12,.18)
        ps=[HW-.4,10.4,7.6,4.8,2.2,0.];al=HE-.55
        for k,(p0,p1) in enumerate(zip(ps,ps[1:])): kir((x,s*p0,al),(x,s*p1,cati(p1)-.25),.07,.09);kir((x,s*p1,cati(p1)-.25),(x,s*p1,al),.06,.08) if p1>0 else None
    kir((x,-HW+.4,HE-.55),(x,HW-.4,HE-.55),.15,.20)
    if i==4 or 1: kir((x,0,HE-.55),(x,0,HR-.3),.07,.09)
for s in(1,-1):
    for p in(1.4,3.0,5.6,7.4,9.2,11.0,12.8): kir((-HL,s*p,cati(p)-.09),(HL,s*p,cati(p)-.09),.07,.16)
    kir((-HL,s*(HW-.95),8.25),(HL,s*(HW-.95),8.25),.22,.42);kir((-HL,s*(HW-.95),8.49),(HL,s*(HW-.95),8.49),.07,.07,'krom')
    for i in(0,3,7): kir((XS[i],s*(HW-.12),.4),(XS[i+1],s*(HW-.12),6.6),.05,.12);kir((XS[i+1],s*(HW-.12),.4),(XS[i],s*(HW-.12),6.6),.05,.12)
    for z,r_ in((5.7,.09),(5.42,.05),(5.25,.05)): boru([(-HL,s*(HW-.16),z),(HL,s*(HW-.16),z)],r_,'bej' if r_>.06 else 'krom',10)
    for x in np.arange(-HL,HL,2.5):                                       # pencere kuşağı: aydınlık cam ve kayıtlar
        q([(x+.05,s*(HW-.02),PZ[0]),(x+2.45,s*(HW-.02),PZ[0]),(x+2.45,s*(HW-.02),PZ[1]),(x+.05,s*(HW-.02),PZ[1])][::1 if s>0 else -1],[bol('gok',*u) for u in((.2,.8),(.8,.8),(.8,.2),(.2,.2))])
        for a_ in np.linspace(0,2.5,5): kir((x+a_,s*(HW-.06),PZ[0]),(x+a_,s*(HW-.06),PZ[1]),.05,.05,'koyu')
        for z in np.linspace(*PZ,4): kir((x,s*(HW-.06),z),(x+2.5,s*(HW-.06),z),.05,.05,'koyu')
        a_,b_=GP[0];q([(x,s*a_,cati(a_)+.02),(x+2.5,s*a_,cati(a_)+.02),(x+2.5,s*b_,cati(b_)+.02),(x,s*b_,cati(b_)+.02)][::-1 if s>0 else 1],[bol('gok',*u) for u in((.2,.8),(.8,.8),(.8,.2),(.2,.2))])
        for a__ in np.linspace(0,2.5,4)[:-1]: kir((x+a__,s*a_,cati(a_)-.03),(x+a__,s*b_,cati(b_)-.03),.05,.07,'koyu')
    kir((-HL,s*4.3,cati(4.3)-.03),(HL,s*4.3,cati(4.3)-.03),.05,.07,'koyu')
# köprülü vinç
vx=-7.2
for o in(-.75,.75): kir((vx+o,-HW+.95,8.95),(vx+o,HW-.95,8.95),.30,.74,'sari')
for s in(1,-1): ku((vx,s*(HW-.95),8.68),(2.6,.30,.30),'sari')
ku((vx,3.4,9.45),(1.5,1.3,.34),'koyu');tor((vx-.5,3.4,9.75),(1,0,0),[(0,.24),(1.,.24)],'celik',18);ku((vx+.1,4.2,9.72),(.7,.5,.5),'sari');boru([(vx-.12,3.4,9.3),(vx-.12,3.4,5.4)],.014,'siyah',5);boru([(vx+.12,3.4,9.3),(vx+.12,3.4,5.4)],.014,'siyah',5);ku((vx,3.4,5.25),(.42,.26,.40),'sari');tor((vx,3.33,4.98),(0,1,0),[(0,.055),(.14,.055)],'koyu',12);boru([(vx,3.4,5.05),(vx,3.4,4.86),(vx+.10,3.4,4.76),(vx+.16,3.4,4.64),(vx+.09,3.4,4.52),(vx-.05,3.4,4.50),(vx-.13,3.4,4.58)],.034,'koyu',8);boru([(vx+1.0,1.2,8.6),(vx+1.0,1.2,1.5)],.012,'siyah',5);ku((vx+1.0,1.2,1.32),(.09,.07,.34),'sari')
# asılı lambalar
LAMBA=[(x,y,8.35) for x in(-15.,-5.,5.,15.) for y in(-8.2,0.,8.2)]
for x,y,z in LAMBA: boru([(x,y,z+.42),(x,y,HE-.6)],.012,'siyah',5);tor((x,y,z),(0,0,1),[(0,.30),(.05,.27),(.20,.12),(.42,.07)],'yesil',18,False);tor((x,y,z+.02),(0,0,1),[(0,.26),(.001,.0005)],'beyaz',18,False);tor((x,y,z-.05),(0,0,1),[(0,.02),(.04,.075),(.10,.075),(.13,.03)],'isik',12)
# sürgülü kapı kanatları, ray
for s in(1,-1):
    for k in range(3): y0=s*(KY_+.15+k*2.28);yc=y0+s*1.12;ku((HL-.42-.09*(k%2),yc,KZ/2+.05),(.05,2.24,KZ-.05),'bej');[kir((HL-.48-.09*(k%2),yc-1.1,z),(HL-.48-.09*(k%2),yc+1.1,z),.07,.10,'celik') for z in(.15,2.7,5.3,7.9)];[kir((HL-.48-.09*(k%2),yc+o,.1),(HL-.48-.09*(k%2),yc+o,KZ),.07,.10,'celik') for o in(-1.08,1.08)];kir((HL-.48-.09*(k%2),yc-1.05,.2),(HL-.48-.09*(k%2),yc+1.05,2.65),.05,.06,'celik')
kir((HL-.5,-HW+.2,KZ+.18),(HL-.5,HW-.2,KZ+.18),.30,.22,'koyu');[kir((HL-.05,s*KY_,0),(HL-.05,s*KY_,KZ),.30,.30,'serit') for s in(1,-1)]
# yük asansörü: kapı çerçevesi, kafes, levha, düğme kutusu
a,b,h=LF;[kir((xk+.05,y,0),(xk+.05,y,h+.1),.25,.22,'serit') for y in(a,b)];kir((xk+.05,a-.1,h+.1),(xk+.05,b+.1,h+.1),.25,.26,'serit');q([(xk+.10,a+.4,h+.42),(xk+.10,b-.4,h+.42),(xk+.10,b-.4,h+1.55),(xk+.10,a+.4,h+1.55)],[bol('t_yuk',*u,1) for u in((0,1),(1,1),(1,0),(0,0))])
for y in np.linspace(a+.12,b-.12,14): kir((xk-.02,y,h-.62),(xk-.02,y,h),.02,.02,'sari')
ku((xk+.10,b+.55,1.35),(.12,.24,.38),'koyu');tor((xk+.16,b+.55,1.43),(1,0,0),[(0,.035),(.03,.03)],'yesil',12);tor((xk+.16,b+.55,1.27),(1,0,0),[(0,.035),(.03,.03)],'kirmizi',12);tor((xk+.14,(a+b)/2,h+.30),(1,0,0),[(0,.09),(.05,.08),(.09,.03)],'isik',14)
ku((xk+.06,-9.2,1.05),(.08,1.0,2.1),'mavi');ku((xk+.09,-9.2,2.42),(.05,.62,.26),'t_cik');q([(xk+.125,-9.51,2.29),(xk+.125,-8.89,2.29),(xk+.125,-8.89,2.55),(xk+.125,-9.51,2.55)],[bol('t_cik',*u,1) for u in((0,1),(1,1),(1,0),(0,0))])
for x,s in((XS[2],1),(XS[5],-1),(XS[6],1),(XS[3],-1)): y=s*(HW-.60);q([(x-.35,y,2.0),(x+.35,y,2.0),(x+.35,y,2.55),(x-.35,y,2.55)][::1 if s>0 else -1],[bol('t_sig',u[0] if s>0 else 1-u[0],u[1],1) for u in((0,1),(1,1),(1,0),(0,0))][::1 if s>0 else -1])
# ---- yer çizgileri
def ciz_(x0,y0,x1,y1,w=.11):
    t=np.array((x1-x0,y1-y0));L=np.linalg.norm(t);t=t/L;n_=np.array((-t[1],t[0]))*w/2;k=max(1,int(L/4))
    for i in range(k): p0=np.array((x0,y0))+t*L*i/k;p1=np.array((x0,y0))+t*L*(i+1)/k;q([(*(p0-n_),.006),(*(p1-n_),.006),(*(p1+n_),.006),(*(p0+n_),.006)],[bol('cizgi',*u) for u in((0,1),(1,1),(1,0),(0,0))])
for s in(1,-1): ciz_(-17,s*4.6,19,s*4.6);[ciz_(x,s*4.6,x,s*12.6) for x in(-17,-9.6,-2.2,5.2,12.6)]
# ---- eşya (resimden): x, y yerleri C++'taki BayRounds ile aynıdır
def donus(a): c,s=math.cos(a),math.sin(a);return np.array(((c,-s,0),(s,c,0),(0,0,1.)))
def yerel(fn,x,y,a=0.):                                                   # parça kendi ekseninde kurulur, yerine döndürülür
    n0=len(V);fn();D=donus(a)
    for i in range(n0,len(V)): p=D@np.array(V[i]);V[i]=(p[0]+x,p[1]+y,p[2])
def lastik(r=.62,g=.34): tor((-g/2,0,0),(1,0,0),[(0,r*.52),(.02,r*.90),(.07,r),(g-.07,r),(g-.02,r*.90),(g,r*.52)],'lastik',28,False);tor((-g/2+.05,0,0),(1,0,0),[(0,.02),(.0,r*.54,'sari'),(g-.10,r*.54,'siyah'),(g-.10,.02,'sari')],'sari',22,False)
def p_lastik():
    for i in range(5):
        n0=len(V);lastik()
        for k in range(n0,len(V)): x,y,z=V[k];V[k]=(x+.40*i-.8+.0*z,y+.04*math.sin(i*2),z+.62)
def p_varil(ad): return lambda:(tor((0,0,0),(0,0,1),[(0,.285),(.02,.292),(.28,.285),(.295,.300),(.31,.285),(.57,.285),(.585,.300),(.60,.285),(.86,.292),(.88,.285),(.872,.262)],ad,24))
def p_merdiven():                                                         # tekerlekli platform merdiven
    for s in(-1,1): boru([(-1.0,s*.38,.12),(.95,s*.38,2.5),(.95,s*.38,3.5)],.022,'mavi',6);boru([(.95,s*.38,2.5),(.95,s*.45,.10)],.022,'mavi',6);boru([(-1.0,s*.40,.12),(.95,s*.45,.12)],.022,'mavi',6);boru([(-.86,s*.38,1.1),(.95,s*.38,3.45)],.018,'mavi',6);[tor((x,s*.42-.03,.08),(0,1,0),[(0,.08),(.05,.08)],'siyah',12) for x in(-.95,.95)]
    for i in range(10): t=(i+.6)/10;ku((-1.0+1.95*t,0,.12+2.38*t),(.20,.74,.025),'celik')
    ku((1.25,0,2.5),(.62,.78,.03),'celik');boru([(1.5,-.38,2.5),(1.5,-.38,3.5),(1.5,.38,3.5),(1.5,.38,2.5)],.018,'mavi',6)
def p_dolap():                                                            # kırmızı takım dolabı
    ku((0,0,.55),(.46,.70,.80),'kirmizi');ku((0,0,1.14),(.42,.66,.36),'kirmizi');[(ku((.235,0,z),(.012,.64,.095),'kirmizi'),ku((.246,0,z+.03),(.014,.56,.012),'krom')) for z in(.24,.36,.48,.60,.72,.84)];[(ku((.215,0,z),(.012,.60,.075),'kirmizi'),ku((.226,0,z+.024),(.014,.52,.010),'krom')) for z in(1.02,1.11,1.20,1.28)];ku((-.20,0,1.46),(.03,.66,.30),'kirmizi');[tor((a_,b_-.02,.07),(0,1,0),[(0,.07),(.04,.07)],'siyah',12) for a_ in(-.16,.16) for b_ in(-.28,.28)]
    for i in range(7): ku((rg.uniform(-.12,.14),rg.uniform(-.26,.26),1.345),(rg.uniform(.06,.2),.03,.03),['krom','koyu','siyah'][i%3],donus(rg.uniform(0,3)))
def p_tezgah():
    ku((0,0,.90),(.80,2.4,.05),'koyu');[ku((a_,b_,.44),(.06,.06,.88),'koyu') for a_ in(-.34,.34) for b_ in(-1.12,1.12)];ku((0,0,.28),(.72,2.3,.03),'koyu')
    for i in range(11): h_=rg.uniform(.04,.20);b_=rg.uniform(.42,1.05);ku((rg.uniform(-.28,.28),b_,.925+h_/2),(rg.uniform(.06,.24),rg.uniform(.06,.26),h_),['karton','kirmizi','krom','siyah','pas','koyu','ahsap'][rg.integers(7)],donus(rg.uniform(0,3)))
    for i in range(6): h_=rg.uniform(.16,.36);ku((rg.uniform(-.18,.18),-1.0+.4*i,.295+h_/2),(rg.uniform(.3,.5),rg.uniform(.24,.36),h_),['karton','siyah','ahsap','koyu'][i%4])
    tor((.1,.7,.925),(0,0,1),[(0,.04),(.14,.04),(.17,.015),(.20,.015)],'kirmizi',12);ku((.0,-.98,1.02),(.16,.20,.20),'yesil');boru([(.0,-.98,1.12),(.0,-.98,1.2),(.2,-.98,1.2)],.02,'krom',8)   # mengene
def p_tup():                                                              # kaynak tüpleri arabada
    for y_,h_,c in((-.15,1.35,'yesil'),(.15,1.05,'koyu')): tor((0,y_,.10),(0,0,1),[(0,.11),(.02,.125),(h_-.14,.125),(h_-.05,.07),(h_,.03),(h_+.10,.03)],c,18)
    ku((0,0,.08),(.34,.60,.03),'kirmizi');[tor((-.17,s*.33-.03,.15),(0,1,0),[(0,.15),(.06,.15)],'siyah',16) for s in(-1,1)];[boru([(-.15,s*.22,.08),(-.18,s*.22,1.25),(-.34,s*.22,1.35)],.016,'kirmizi',6) for s in(-1,1)];boru([(-.34,-.22,1.35),(-.34,.22,1.35)],.016,'kirmizi',6);boru([(.1,-.15,1.5),(.22,-.1,1.2),(.24,.1,.8),(.18,.24,.5),(.02,.30,.9),(.0,.15,1.2)],.012,'siyah',6)
def palet(w=1.1,l=1.2): [ku((x,0,.13),(.13,w,.022),'ahsap') for x in np.linspace(-l/2+.07,l/2-.07,7)];[ku((0,y,.065),(l,.09,.10),'ahsap') for y in(-w/2+.05,0,w/2-.05)]
def p_makara(): palet();tor((.02,0,.145),(0,0,1),[(0,.40),(.035,.40)],'ahsap',26);tor((.02,0,.18),(0,0,1),[(0,.24),(.34,.24)],'siyah',24);tor((.02,0,.52),(0,0,1),[(0,.40),(.035,.40)],'ahsap',26);[tor((.02,0,.20+.045*i),(0,0,1),[(0,.262),(.02,.272),(.04,.262)],'siyah',24,False) for i in range(7)]
def p_motor():                                                            # paletteki motor bloğu
    palet();ku((0,0,.45),(.78,.46,.44),'koyu');[ku((x,s*.20,.74),(.70,.22,.16),'koyu',np.array(((1,0,0),(0,math.cos(s*.6),-math.sin(s*.6)),(0,math.sin(s*.6),math.cos(s*.6))))) for s in(-1,1) for x in(0,)];tor((.38,0,.42),(1,0,0),[(0,.20),(.05,.22),(.10,.22),(.14,.10)],'koyu',20);tor((-.55,0,.40),(1,0,0),[(0,.14),(.10,.18),(.18,.20)],'pas',18);[tor((x,s*.30,.62),(0,s*1.,-.4),[(0,.05),(.12,.045)],'pas',10) for s in(-1,1) for x in(-.24,-.08,.08,.24)];tor((0,0,.80),(0,0,1),[(0,.16),(.10,.18),(.13,.05)],'mavi',18)
def p_ortu():                                                             # brandalı yük
    palet(1.3,1.6);n_=16;hs=lambda u,v:.15+.86*max(0,1-abs(u)**3.2)*max(0,1-abs(v)**3.2)*(1+.12*math.sin(u*5+v*3)+.08*math.sin(v*9-u*4)) if max(abs(u),abs(v))<.999 else .13
    g=[[(1.0*(-1+2*i/n_)*(1+.05*math.sin(j*1.9)),.86*(-1+2*j/n_)*(1+.05*math.sin(i*2.3)),hs(-1+2*i/n_,-1+2*j/n_)+.02*math.sin(i*3.1+j*2.3)) for j in range(n_+1)] for i in range(n_+1)]
    for i in range(n_):
        for j in range(n_): q([g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]],[bol('hali',(i+a_)/n_,(j+b_)/n_) for a_,b_ in((0,0),(1,0),(1,1),(0,1))])
def p_roket():                                                            # üst kademe motoru, sarı taşıma ehpasında: lüle yarıçapı 1,02 m, boyu 3,3 m (J-2 sınıfı oranlar, kurgusal parça adları)
    LU=[(0,1.02),(.10,1.005),(.35,.945),(.65,.845),(.95,.720),(1.20,.590),(1.42,.450),(1.58,.335),(1.70,.255),(1.78,.225),(1.88,.245),(2.00,.285),(2.36,.285)];Z0=.62;R_=lambda z:float(np.interp(z,[c[0] for c in LU],[c[1] for c in LU]))
    tor((0,0,Z0),(0,0,1),LU,'krom',48,False);tor((0,0,Z0+.02),(0,0,1),[(0,.985),(.33,.915),(.93,.690),(1.40,.430),(1.75,.205)],'koyu',40,False);tor((0,0,Z0-.01),(0,0,1),[(0,.975),(0,1.045),(.05,1.045),(.05,1.01)],'celik',48,False)
    for k in range(56):                                                   # lüle, yan yana lehimlenmiş soğutma borularından yapılır
        an=2*math.pi*k/56;c,s_=math.cos(an),math.sin(an);zz=(.06,.45,.85,1.20,1.50,1.72);boru([(c*(R_(z)+.004),s_*(R_(z)+.004),Z0+z) for z in zz],.012,('krom','celik')[k%2],3)
    def halka(z,r,t,ad,n=30): boru([(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),Z0+z) for j in range(n+1)],t,ad,8)
    halka(.42,.985,.032,'koyu');halka(.86,.815,.030,'koyu');halka(1.30,.60,.072,'pas');halka(1.98,.335,.050,'celik',22);halka(2.34,.325,.038,'koyu',22)
    tor((0,0,Z0+2.36),(0,0,1),[(0,.33),(.10,.33),(.17,.22),(.22,.14)],'celik',28);ku((0,0,Z0+2.66),(.30,.12,.16),'koyu');ku((0,0,Z0+2.74),(.12,.30,.12),'koyu');tor((0,0,Z0+2.80),(0,0,1),[(0,.20),(.05,.20)],'celik',24)
    for sx,ad,l_,r_ in((1,'celik',.82,.155),(-1,'krom',.56,.185)):        # iki turbopompa: yakıt ve oksitleyici
        x=sx*.56;tor((x,.06,Z0+1.52),(0,0,1),[(0,.05),(.05,r_*.8),(.16,r_),(l_*.55,r_),(l_*.62,r_*.72),(l_*.90,r_*.72),(l_,.06)],ad,24);tor((x,.06,Z0+1.74),(0,0,1),[(0,r_+.03),(.035,r_+.03)],'koyu',24);[tor((x+(r_+.012)*math.cos(q_),.06+(r_+.012)*math.sin(q_),Z0+1.72),(0,0,1),[(0,.012),(.075,.012)],'krom',6) for q_ in np.arange(0,6.28,.52)]
        boru([(x,.06,Z0+1.52+l_),(x*.92,.02,Z0+2.44),(x*.60,0,Z0+2.58),(sx*.30,0,Z0+2.46)],.062,ad,12);boru([(x,.06+r_,Z0+1.70),(x*.95,.46,Z0+1.62),(x*.55,.62,Z0+1.42),(x*.30,.60,Z0+1.31)],.046,'pas',10);boru([(x,.06-r_,Z0+1.82),(x*.90,-.34,Z0+1.96),(x*.55,-.36,Z0+1.99)],.030,'krom',8)
    tor((.30,-.40,Z0+1.72),(0,0,1),[(0,.05),(.05,.15),(.12,.185),(.24,.185),(.31,.15),(.36,.05)],'beyaz',22);boru([(.30,-.40,Z0+2.08),(.26,-.36,Z0+2.24),(.10,-.30,Z0+2.36)],.018,'krom',6);ku((-.30,-.42,Z0+1.80),(.30,.17,.36),'koyu');ku((-.30,-.515,Z0+1.84),(.22,.02,.16),'beyaz')
    for k in range(9): t=rg.uniform(0,6.28);r0=.34;boru([(r0*math.cos(t),r0*math.sin(t),Z0+2.30),((r0+.10)*math.cos(t+.2),(r0+.10)*math.sin(t+.2),Z0+2.05),((r0+.12)*math.cos(t+.5),(r0+.12)*math.sin(t+.5),Z0+1.70),(.62*math.cos(t+.6),.62*math.sin(t+.6),Z0+1.30)],.009,('siyah','krom','kirmizi')[k%3],5)
    for t in(.5,2.6,4.4): boru([(R_(.3)*math.cos(t)*1.03,R_(.3)*math.sin(t)*1.03,Z0+.42),(R_(.3)*math.cos(t)*1.05,R_(.3)*math.sin(t)*1.05,Z0+.14)],.006,'siyah',4);ku((1.0*math.cos(t),1.0*math.sin(t),Z0+.02),(.09,.006,.30),'kirmizi',donus(t+math.pi/2))      # kırmızı şeritler: uçuştan önce çıkar
    for s_ in(1,-1):                                                      # ehpa: iki ray, dört ayak, tekerler
        ku((0,s_*1.18,.30),(2.9,.14,.16),'sari');[ku((x,s_*1.18,.95),(.11,.11,1.20),'sari') for x in(-1.18,1.18)];[kir((x,s_*1.18,.42),(x*.35,s_*1.18,1.48),.07,.07,'sari') for x in(-1.18,1.18)];ku((0,s_*1.18,1.56),(2.5,.12,.12),'sari')
        for x in(-1.25,1.25): tor((x,s_*1.18-.05,.13),(0,1,0),[(0,.05),(.005,.125),(.095,.125),(.10,.05)],'lastik',18)
    for x in(-1.18,1.18): ku((x,0,.30),(.14,2.4,.14),'sari');kir((x,-1.14,1.56),(x,1.14,1.56),.10,.10,'sari')
    for t in(math.pi/4,3*math.pi/4,5*math.pi/4,7*math.pi/4): c,s_=math.cos(t),math.sin(t);kir((c*1.55,s_*1.55,1.56),(c*.70,s_*.70,Z0+1.02),.07,.07,'celik')
    ku((1.255,0,.95),(.02,.70,.34),'beyaz')
def p_raf():                                                              # duvar rafı: kutular, yağ tenekeleri
    [ku((x,y,1.1),(.05,.05,2.2),'kirmizi') for x in(-.22,.22) for y in(-1.4,0,1.4)];[ku((0,0,z),(.50,2.86,.035),'koyu') for z in(.18,.80,1.42,2.04)]
    for z in(.20,.82,1.44,2.06):
        y_=-1.32
        while y_<1.2: w_=rg.uniform(.18,.46);h_=rg.uniform(.16,.44);(ku((rg.uniform(-.04,.06),y_+w_/2,z+h_/2),(rg.uniform(.24,.42),w_*.92,h_),['karton','koyu','ahsap','siyah','mavi','pas'][rg.integers(6)],donus(rg.uniform(-.08,.08))) if rg.random()<.75 else tor((0,y_+w_/2,z),(0,0,1),[(0,.10),(.24,.10),(.26,.04)],['kirmizi','yesil','sari'][rg.integers(3)],14));y_+=w_+rg.uniform(.02,.12)
def p_sandik(): ku((0,0,.42),(1.3,.9,.84),'ahsap');[ku((x,0,.42),(.08,.94,.86),'ahsap') for x in(-.45,.45)];ku((.05,.03,1.10),(.9,.7,.50),'ahsap',donus(.14))
def p_kompresor(): tor((-.65,0,.52),(1,0,0),[(0,.10),(.05,.24),(.12,.28),(1.18,.28),(1.25,.24),(1.30,.10)],'mavi',22);ku((-.2,0,.93),(.42,.34,.26),'koyu');tor((.22,.12,.95),(0,1,0),[(0,.20),(.05,.20)],'siyah',20);ku((.25,-.08,.90),(.3,.24,.24),'koyu');[tor((x,s*.26-.03,.14),(0,1,0),[(0,.14),(.06,.14)],'siyah',14) for x in(-.4,.45) for s in(-1,1)];boru([(.6,0,.6),(.9,.2,.3),(1.2,.0,.03),(1.6,.5,.03),(1.1,.9,.03),(.6,.7,.03)],.016,'kirmizi',6)
ES=[(p_lastik,-13.4,-11.9,math.pi/2),(p_merdiven,-9.0,-10.6,2.2),(p_makara,-10.9,-6.1,.3),(p_varil('beyaz'),-12.6,-6.8,0),(p_varil('celik'),-12.0,-7.3,0),(p_raf,-17.0,-13.1,math.pi/2),(p_raf,-2.0,-13.1,math.pi/2),(p_raf,9.0,-13.1,math.pi/2),
 (p_roket,-1.2,1.3,.35),(p_dolap,3.0,11.6,-math.pi/2),(p_tezgah,.6,12.4,math.pi/2),(p_tup,4.6,11.2,-.6),(p_varil('kirmizi'),-2.0,11.7,0),(p_varil('siyah'),-2.7,12.2,0),(p_motor,-4.6,8.2,.35),(p_ortu,-7.4,11.0,.1),(p_sandik,-10.4,12.2,.05),(p_sandik,-12.2,12.0,-.12),(p_kompresor,8.3,12.2,.2),(p_raf,14.0,13.1,-math.pi/2),(p_varil('mavi'),17.0,-11.6,0),(p_varil('kirmizi'),17.6,-12.1,0),(p_motor,16.0,-9.2,-.4)]
for f_,x,y,a_ in ES: yerel(f_,x,y,a_)
yaz('SM_BH_Demir')
# ================ DIŞ KABUK: sac duvar ve çatı, levha, söve; önünde beton sahanlık
for s in(1,-1):
    y=s*(HW+.12)
    for x in np.arange(-HL,HL,5.):
        for z0,z1 in((-.4,PZ[0]),(PZ[1],HE)): P=[(x,y,z0),(x+5,y,z0),(x+5,y,z1),(x,y,z1)];yuz(P,s<0 and False or s>0 and False,'BH_SacD',T4((x,z0),(x+5,z0),(x+5,z1),(x,z1)));F[-1]=F[-1] if s<0 else F[-1][::-1];U[-1]=U[-1] if s<0 else U[-1][::-1]
        MT[0]='BH_EsyaD';q([(x,y,PZ[0]),(x+5,y,PZ[0]),(x+5,y,PZ[1]),(x,y,PZ[1])][::1 if s<0 else -1],[bol('mavi',*u) for u in((.2,.8),(.8,.8),(.8,.2),(.2,.2))]);[kir((x+o,y+s*.03,PZ[0]),(x+o,y+s*.03,PZ[1]),.06,.06,'koyu') for o in np.linspace(0,5,5)[:-1]];kir((x,y+s*.03,(PZ[0]+PZ[1])/2),(x+5,y+s*.03,(PZ[0]+PZ[1])/2),.06,.06,'koyu');MT[0]='BH_Esya'
        for a,b in((0,HW+.6),): P=[(x,s*a,HR+.14),(x+5,s*a,HR+.14),(x+5,s*b,cati(b)+.14),(x,s*b,cati(b)+.14)];yuz(P,s>0,'BH_SacD',T4((x,a),(x+5,a),(x+5,b),(x,b)))
F0=len(F)
for x0,ac_,ters in((-HL-.12,[],True),(HL+.12,[(-KY_,KY_,KZ)],False)):
    ys=[-HW-.12,-KY_,KY_,HW+.12]
    for a,b in zip(ys,ys[1:]):
        z0=KZ if ac_ and a==-KY_ else -.4;MT[0]='BH_SacD'
        P=[(x0,a,z0),(x0,b,z0),(x0,b,cati(b)+.1)]+([(x0,0,HR+.1)] if a<0<b else [])+[(x0,a,cati(a)+.1)];uv=T4(*[(p[1],p[2]) for p in P]);q(P[::-1] if ters else P,uv[::-1] if ters else uv)
MT[0]='BH_EsyaD'
q([(HL+.20,-3.6,KZ+.7),(HL+.20,3.6,KZ+.7),(HL+.20,3.6,KZ+2.43),(HL+.20,-3.6,KZ+2.43)],[bol('t_isim',*u,1) for u in((0,1),(1,1),(1,0),(0,0))]);[kir((HL+.16,s*(KY_+.02),0),(HL+.16,s*(KY_+.02),KZ),.34,.24,'serit') for s in(1,-1)];kir((HL+.2,-KY_-.1,KZ+.12),(HL+.2,KY_+.1,KZ+.12),.4,.28,'koyu')
for s in(1,-1): tor((HL+.3,s*5.2,KZ+1.2),(1,0,-.9),[(0,.05),(.5,.06),(.6,.20),(.66,.22)],'yesil',16);kir((HL,s*(HW+.55),HE-.05),(-HL,s*(HW+.55),HE-.05),.16,.16,'celik');[boru([(x,s*(HW+.24),-.3),(x,s*(HW+.24),HE-.1)],.06,'celik',8) for x in(-HL+.4,0,HL-.4)]
MT[0]='BH_SacD';a,b,h=LF;xa,xb,ya,yb,zt=-HL-3.5,-HL-.1,a-.35,b+.35,h+1.35                      # asansör kulübesi, arka duvarın dışında
for P in([(xa,ya,-.6),(xb,ya,-.6),(xb,ya,zt),(xa,ya,zt)],[(xb,yb,-.6),(xa,yb,-.6),(xa,yb,zt),(xb,yb,zt)],[(xa,yb,-.6),(xa,ya,-.6),(xa,ya,zt),(xa,yb,zt)],[(xa,ya,zt),(xb,ya,zt),(xb,yb,zt),(xa,yb,zt)]): q(P,T4(*[((p[0]+p[1]),p[2] if P[0][2]<0 else p[0]) for p in P]))
MT[0]='BH_ZeminD'
for x in np.arange(HL,HL+6,2.): [q([(x,y,-.004-.02*(x-HL)),(x+2,y,-.004-.02*(x+2-HL)),(x+2,y+2,-.004-.02*(x+2-HL)),(x,y+2,-.004-.02*(x-HL))],T8((x,y),(x+2,y),(x+2,y+2),(x,y+2))) for y in np.arange(-10,10,2.)]
yaz('SM_BH_Dis')
# ================ güneş huzmesi: kapıdan giren tozlu ışık; dikey perdeler güneşin yönünde
S3=np.array((-.69,.69,-.21));MT[0]='BH_Huzme'
for i,y in enumerate(np.linspace(-KY_+.4,KY_-.4,13)):
    L=min(30.,(HW-.6-y)/.69);n_=8
    for k in range(n_):
        t0,t1=L*k/n_,L*(k+1)/n_;zt=lambda t:KZ-.21*t;p0,p1=np.array((HL-.5,y,0))+S3*t0*(1,1,0),np.array((HL-.5,y,0))+S3*t1*(1,1,0)
        q([(p0[0],p0[1],.02),(p1[0],p1[1],.02),(p1[0],p1[1],max(zt(t1),.03)),(p0[0],p0[1],zt(t0))],[(t0/30,1),(t1/30,1),(t1/30,0),(t0/30,0)])
yaz('SM_BH_Huzme');print('LAMBA',LAMBA,'EŞYA',[(round(x,1),round(y,1)) for _,x,y,_ in ES])
