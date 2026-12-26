# Ahırın yeşil traktörü (sahibin dört yönlü çizimi: Paketler_2612/dort_yon/asil/04_traktor.jpg) -> Paket/Ev/SM_EV_Traktor.fbx + Paket/Dis/T_DV_Traktor.png.   python3 Tools/a9_ev_traktor.py [bak]
# Ölçü çizimden: 1 piksel 8 mm (arka teker 1,42 m). +X ön, +Y sol, metre; arka dingil x=0, yer z=0. Yan, üst ve ön yüzler doğrudan çizimden. Üç görünüşün üçü dar ön takım gösterir; o yapıldı.
import bpy,bmesh,math,sys,numpy as np,cv2
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Ev/';KD=R+'Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(1962);S_=.0080
I=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/dort_yon/asil/4k/04_turnaround_vintage_tractor_4k.png').astype('f');k4=I.shape[1]/1344
def zemin_sil(I):
    u=I.astype('uint8');bg=((u.min(2)>188)&((u.max(2).astype(int)-u.min(2))<12)).astype('uint8');k,lb,st,_=cv2.connectedComponentsWithStats(bg);bg=np.isin(lb,[j for j in range(1,k) if st[j,4]>300]).astype('uint8');bg=cv2.dilate(bg,np.ones((3,3),'uint8'),iterations=5)
    _,lb=cv2.distanceTransformWithLabels(bg,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(bg==0);m=np.zeros(lb.max()+1,int);m[lb[yy,xx]]=np.arange(len(yy));i_=m[lb];return I[yy[i_],xx[i_]]
A=np.zeros((2048,2048,4),'uint8');A[:]=(60,96,60,150);Y={};P4={}
def al(ad,x0,y0,x1,y1,X,Yy,w,h,a=110,don_=False):
    t=zemin_sil(I[int(y0*k4):int(y1*k4),int(x0*k4):int(x1*k4)]);t=cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA);A[Yy:Yy+h,X:X+w,:3]=np.clip(t+(t-cv2.GaussianBlur(t,(0,0),1.4))*.6,0,255);pas=np.clip((t[...,2]-t[...,1])/40,0,1);A[Yy:Yy+h,X:X+w,3]=np.clip(a+100*pas,0,255);Y[ad]=(X,Yy,w,h);P4[ad]=(x0,y0,x1,y1)
al('yan',360,232,734,480,0,0,1340,888);al('ust',1120,186,1236,600,1344,0,380,1356);al('on',100,322,238,450,1344,1360,500,464);al('arka',834,322,936,520,0,892,400,776);al('jarka',362,397,488,521,404,892,440,434,120);al('jon',641,474,729,533,404,1330,300,200,120)
al('oturak',1138,458,1216,520,848,892,300,238,60)
c0=(424,459);t=cv2.warpAffine(I,np.float32([[1,0,0],[0,1,0]]),(I.shape[1],I.shape[0]))
def disk(ad,cx,cy,r,X,Yy,w,a): al(ad,cx-r,cy-r,cx+r,cy+r,X,Yy,w,w,a)
disk('jarka',424,459,61,404,892,440,120);disk('jon',685,502,28,404,1336,260,120)
g=lambda h,w,s:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s))
for i,(ad,c,al_) in enumerate((('lastik',(38,40,42),232),('yesil',(64,104,58),110),('koyuyesil',(40,64,38),170),('dokum',(48,54,56),200),('pas',(46,60,92),215),('sari',(40,160,196),120),('siyah',(24,25,26),190),('krom',(150,154,156),70),('far',(196,204,206),30))):
    t=np.float32(c)[None,None]*(1+.08*g(90,180,9)+.05*g(90,180,1.4))[...,None];p=np.clip((g(90,180,2.5)-(2.2 if ad not in('dokum','pas') else 1.1))*1.4,0,.75)[...,None];t=t*(1-p)+np.float32((50,72,104))*p;X,Yy=404+(i%5)*186,1610+(i//5)*96;A[Yy:Yy+90,X:X+180,:3]=np.clip(t,0,255);A[Yy:Yy+90,X:X+180,3]=al_;Y[ad]=(X,Yy,180,90)
cv2.imwrite(KD+'T_DV_Traktor.png',A)
bol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/2048,1-(y+2+min(max(b_,0),1)*(h-4))/2048))(*Y[ad])
s=open(R+'Tools/a9_dv_kamyonet.py',encoding='utf-8').read();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;PAR=[]
exec(s[s.index("def nes(ad,V,F,m):"):s.index("def kesit(ST,ad")]);exec(s[s.index("def yol(P,r_,ad"):s.index("for s in(-1,1):\n    for x in(0,-DB): yol([")])
X=lambda p:(p-424)*S_;Z=lambda p:(546-p)*S_
def govde(p0,p1,hw,us,al_,ad='boya',p=.02): return kutu(((X(p0)+X(p1))/2,0,(Z(us)+Z(al_))/2),(X(p1)-X(p0),2*hw,Z(us)-Z(al_)),ad,p)
# kaput: burnu yuvarlak, arkaya hafif alçalır; altında ızgara kutusu, motor, şasi rayı, şanzıman
def kap(st,ad):
    V=[];F=[];m=10
    for px_,hw,us,al_,r in st:
        x=X(px_);zu,za=Z(us),Z(al_);L=[(hw,za),(hw,zu-r),(hw-r*.3,zu-r*.3),(hw-r,zu),(hw*.35,zu+.006)];V+=[(x,y,z) for y,z in L]+[(x,-y,z) for y,z in L[::-1]]
    for i in range(len(st)-1): F+=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for j in range(m)]
    F+=[tuple(range(m)),tuple(range((len(st)-1)*m,len(st)*m))];return nes('g',V,F,ad)
kap([(494,.20,334,376,.07),(508,.225,331,376,.08),(524,.25,340,376,.08),(560,.27,340.5,376,.08),(640,.285,341,377,.085),(690,.29,342,377,.09),(708,.28,344,377,.10),(717,.25,350,377,.10)],'boya')
kap([(646,.27,372,432,.02),(706,.275,372,433,.02),(714,.25,374,431,.02)],'boya');kutu((X(713),0,Z(388)),(.05,.10,.70),'yesil',.02) if 0 else None
govde(514,648,.185,374,470);govde(566,708,.245,433,449,'boya',.012);govde(482,566,.21,428,476,p=.03);govde(436,512,.16,372,470,p=.03);kutu((X(690),0,Z(452)),(.20,.22,.10),'dokum',.03);don((X(685),0,0),'z',[(.05,.36),(.05,.82)],'dokum',14)
for s_ in(1,-1):      # motorun yanları: egzoz kolektörü, yağ süzgeci, borular
    yol([(X(572),s_*.20,Z(398)),(X(590),s_*.235,Z(385)),(X(625),s_*.235,Z(384)),(X(636),s_*.22,Z(396))],.030,'pas',False,8);don((X(582),s_*.225,Z(430)),'z',[(.035,0),(.035,.17),(.02,.185)],'krom',14);don((X(527),s_*.10,Z(438)),'y',[(.13,.10*s_),(.13,.16*s_),(.09,.18*s_)],'dokum',20)
    yol([(X(548),s_*.20,Z(392)),(X(560),s_*.215,Z(415)),(X(556),s_*.21,Z(440))],.010,'siyah',False)
# arka dingil kovanı, çamurluk, basamak
don((0,0,.71),'y',[(.11,-.70),(.11,-.42),(.17,-.24),(.17,.24),(.11,.42),(.11,.70)],'yesil',18)
for s_ in(1,-1):
    ys=[s_*.52,s_*.545,s_*.735,s_*.76];V=[];n=13;R0=.80
    for i in range(n):
        a=math.radians(158-i*(158-38)/(n-1));e=1 if 0<i<n-1 else .97
        for y,dr in zip(ys,(-.05,0,0,-.05)): V.append(((R0+dr)*e*math.cos(a),y,.71+(R0+dr)*e*math.sin(a)))
    F=[(i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j) for i in range(n-1) for j in range(3)];o=nes('c',V,F,'yesil');m=o.modifiers.new('s','SOLIDIFY');m.thickness=.012;uyg(o)
    kutu((.22,s_*.50,1.02),(.05,.03,.70),'koyuyesil',.006);kutu((X(498),s_*.30,Z(470)),(.42,.26,.022),'dokum',.005)
    yol([(X(455),s_*.36,Z(355)),(X(463),s_*.42,Z(340))],.012,'koyuyesil',False);don((X(476),s_*.62,Z(343)),'x',[(.03,-.05),(.075,-.02),(.08,.03),(.07,.045)],'krom',20);don((X(476),s_*.62,Z(343)),'x',[(.068,.044),(.04,.056),(.005,.060)],'far',20);don((X(470),s_*.62,Z(358)),'z',[(.012,-.02),(.012,.05)],'koyuyesil',10)
# direksiyon, kolon, gösterge, kollar, oturak, egzoz, çeki
bx=__import__('mathutils');q0=np.array((X(470),0,Z(322)));e1=np.array((.55,0,.83));e2=np.array((0,1.,0))
yol([tuple(q0+.215*(math.cos(t)*e1+math.sin(t)*e2)) for t in np.linspace(0,2*math.pi,28)[:-1]],.013,'siyah',True,8)
for t in(.5,2.6,4.7): yol([tuple(q0),tuple(q0+.21*(math.cos(t)*e1+math.sin(t)*e2))],.007,'dokum',False)
yol([tuple(q0),(X(497),0,Z(342))],.020,'dokum',False,8);yol([(X(500),.16,Z(352)),(X(486),.17,Z(322))],.008,'dokum',False);yol([(X(452),-.14,Z(400)),(X(446),-.16,Z(352))],.010,'dokum',False);don((X(446),-.16,Z(352)),'z',[(.012,-.01),(.022,.01),(.012,.032)],'siyah',10)
V=[];F=[];n=20;ST_=((0,.0),(.10,.004),(.17,.022),(.215,.065),(.225,.085))
for r_,z_ in ST_: V+=[(X(398)+r_*math.cos(2*math.pi*i/n)*1.0,r_*1.08*math.sin(2*math.pi*i/n),Z(352)+z_+(.05*max(-math.cos(2*math.pi*i/n),0) if r_>.16 else 0)) for i in range(n)]
F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(ST_)-1) for j in range(n)];o=nes('o',V,F,'oturak');m=o.modifiers.new('s','SOLIDIFY');m.thickness=.008;uyg(o)
yol([(X(398),0,Z(353)),(X(410),0,Z(375)),(X(440),0,Z(385))],.022,'dokum',False,8);don((X(400),0,Z(376)),'z',[(.035,-.06),(.045,-.04),(.035,-.02),(.045,0),(.035,.02),(.045,.04),(.035,.06)],'siyah',12)
don((X(617),0,0),'z',[(.034,Z(345)),(.034,Z(334)),(.074,Z(332)),(.076,Z(284)),(.040,Z(280)),(.034,Z(278)),(.034,Z(248)),(.026,Z(248))],'pas',20);kutu((X(612),0,Z(245)),(.10,.07,.008),'pas',.003,np.array([[.96,0,-.28],[0,1,0],[.28,0,.96]]));don((X(655),0,Z(341)),'z',[(.05,0),(.05,.03),(.03,.04)],'pas',18)
kutu((X(345),0,Z(497)),(.70,.07,.035),'dokum',.006);kutu((X(322),0,Z(490)),(.10,.09,.10),'dokum',.01);[yol([(X(405),s_*.22,Z(470)),(X(368),s_*.40,Z(500)),(X(340),s_*.42,Z(516))],.020,'yesil',False,6) for s_ in(1,-1)]
# tekerler: arka lastikte ok biçimli dişler; jant yüzü çizimden
def teker(x,y,s_,r,w,rj,jad,dis):
    z=r;h=w/2;don((x,y,z),'y',[(rj,-h*.86),(r*.83,-h),(r*.93,-h*.94),(r*.955,-h*.6),(r*.96,0),(r*.955,h*.6),(r*.93,h*.94),(r*.83,h),(rj,h*.86)],'lastik',48,True);b=y+s_*h*.42
    n=40;V=[(x,b+s_*.03,z)]+[(x+rj*1.01*math.cos(2*math.pi*i/n),b+s_*(0 if 1 else 0),z+rj*1.01*math.sin(2*math.pi*i/n)) for i in range(n)]+[(x+rj*.80*math.cos(2*math.pi*i/n),b-s_*.03,z+rj*.80*math.sin(2*math.pi*i/n)) for i in range(n)];nes('j',V,[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]+[(0,1+n+i,1+n+(i+1)%n) for i in range(n)],jad+('|%.4f|%.4f|%.4f'%(x,z,rj)))
    don((x,b,z),'y',[(rj*1.02,-.02*s_),(rj*1.03,.05*s_),(rj*.97,.055*s_),(rj*.95,0)],'sari',40);don((x,b,z),'y',[(rj*.24,.0),(rj*.24,.05*s_),(rj*.16,.075*s_),(rj*.02,.08*s_)],'sari',18)
    if dis:
        for i in range(dis):
            for q_ in(1,-1):
                a0=2*math.pi*(i+(.5 if q_<0 else 0))/dis;V=[];
                for u in(0,.5,1.):
                    a=a0+u*.24;yy=q_*(h*.04+u*h*.92);rr=r*(1.0-.045*u*u);c_=np.array((math.cos(a),0,math.sin(a)));tn=np.array((-math.sin(a),0,math.cos(a)))
                    for dr,dt in((-.05,-.034),(0,-.022),(0,.022),(-.05,.034)): V.append(tuple(np.array((x,y+yy,z))+c_*(rr+dr)+tn*dt))
                nes('d',V,[(i_*4+j,i_*4+j+1,(i_+1)*4+j+1,(i_+1)*4+j) for i_ in(0,1) for j in range(3)]+[(0,1,2,3),(8,9,10,11)],'lastik')
    else: [don((x,y+d_,z),'y',[(r*.95,-.012),(r,-.009),(r,.009),(r*.95,.012)],'lastik',40,True) for d_ in(-h*.55,0,h*.55)]
for s_ in(1,-1): teker(0,s_*.84,s_,.71,.36,.475,'jarka',20);teker(X(685),s_*.145,s_,.356,.14,.215,'jon',0)
don((X(685),0,.356),'y',[(.045,-.15),(.045,.15)],'dokum',12)
# ---- UV
MT=bpy.data.materials.new('DV_Traktor')
def iz(ad,a_,b_): x0,y0,x1,y1=P4[ad];return bol(ad,(a_-x0)/(x1-x0),(b_-y0)/(y1-y0))
for o in PAR:
    me=o.data;l=me.uv_layers.new(name='UV0');r_=o['renk'];jt=r_.split('|');bb=[min(v.co[i] for v in me.vertices) for i in range(3)],[max(v.co[i] for v in me.vertices) for i in range(3)]
    for f in me.polygons:
        n=f.normal
        for i in f.loop_indices:
            c=me.vertices[me.loops[i].vertex_index].co
            if r_=='boya': w=iz('yan',424+c.x/S_,546-c.z/S_) if abs(n.y)>.45 else iz('ust',1178-c.y/S_,(204+(718-(424+c.x/S_))*(400-204)/(718-494))) if n.z>.45 else iz('on',166+c.y/S_*(1 if 1 else -1),546-c.z/S_) if n.x>.4 else bol('koyuyesil',.5+c.y,.5+c.z*.3)
            elif len(jt)>1: q_=[float(t) for t in jt[1:]];w=bol(jt[0],.5+(c.x-q_[0])/q_[2]/2*.99,.5-(c.z-q_[1])/q_[2]/2*.99)
            elif r_=='oturak': w=bol('oturak',.5-c.y/.50,.5-(c.x-X(398))/.50)
            else: d_=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];a_=[(c[k]-bb[0][k])/d_[k] for k in range(3)];w=bol(r_,a_[0] if abs(n.x)<.7 else a_[1],a_[2] if abs(n.z)<.7 else a_[1])
            l.data[i].uv=w
    me.materials.clear();me.materials.append(MT)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in PAR];bpy.context.view_layer.objects.active=PAR[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name='SM_EV_Traktor'
for f in o.data.polygons: f.use_smooth=True
b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',e.calc_face_angle(0)<.62) for e in b.edges];b.to_mesh(o.data);b.free()
gp=bpy.data.meshes.new('gp');gp.from_pydata([(-1.0,-1.2,.012),(2.8,-1.2,.012),(2.8,1.2,.012),(-1.0,1.2,.012)],[],[(0,1,2,3)]);l=gp.uv_layers.new(name='UV0');[setattr(l.data[i],'uv',t) for i,t in enumerate(((0,0),(1,0),(1,1),(0,1)))];gp.materials.append(bpy.data.materials.new('TN_Golge'));go_=bpy.data.objects.new('gp',gp);sc.collection.objects.link(go_)
o.select_set(True);go_.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();print('üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),flush=True)
if 'bak' in sys.argv:
    im=bpy.data.images.load(KD+'T_DV_Traktor.png');im.alpha_mode='CHANNEL_PACKED';MT.use_nodes=True;t=MT.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);t.links.new(x.outputs[1],p.inputs['Roughness'])
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7;l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3.2;l.rotation_euler=(.8,.35,.6);sc.collection.objects.link(l)
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;c.lens=42;from mathutils import Vector
    sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.resolution_x=760;sc.render.resolution_y=560;sc.render.image_settings.file_format='JPEG'
    for i,e in enumerate(((4.6,3.6,1.8),(-2.8,-3.6,2.2))): q.location=e;q.rotation_euler=(Vector((.95,0,.78))-Vector(e)).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/_t%d.jpg'%i;bpy.ops.render.render(write_still=True)
    cv2.imwrite('/tmp/x/traktor.jpg',np.hstack([cv2.imread('/tmp/x/_t%d.jpg'%i) for i in(0,1)]))
o.data.transform(bx.Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_EV_Traktor.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
