# AHŞAP KAPLAMALI STEYŞIN (sahibin üç yönlü resmi, florida70/02): önü, yanı ve arkası üç ayrı kameradan geri yansıtılır; marka yazıları silindi -> Paket/Dis/SM_DV_Ahsap.fbx + T_DV_Ahsap.png.  python3 Tools/a9_dv_ahsap.py [bak]
# +X ön, +Y aracın solu, metre, ön dingil x=0, z=0 yer. Ölçü yan resimden: 184,4 piksel/m. Görünmeyen sol yan sağın aynasıdır.
import bpy,bmesh,math,glob,sys,numpy as np,cv2
from scipy.optimize import least_squares
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
S=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/florida70/asil/02_vagon3.jpg');PM=184.4;YX=lambda px,pz:((966-px)/PM,(921-pz)/PM)
def pr(k,X):
    f,yaw,pit,rol,*c=k;cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);fw=np.array((cy*cp,sy*cp,sp));r=np.array((sy,-cy,0.));u=np.cross(r,fw);A=np.cos(rol)*r+np.sin(rol)*u;B=-np.sin(rol)*r+np.cos(rol)*u;d=np.asarray(X,float)-c;w=d@fw;return np.stack([1288+f*(d@A)/w,724.5-f*(d@B)/w],-1)
def coz(L,b0):
    P=np.array([a for a,_ in L],float);q=np.array([b for _,b in L],float);best=None
    for f0 in(2500,4500,7000):
        for t in(-.25,0,.25):
            b=np.array(b0,float);b[0]=f0;s=f0/4500;b[4:]=np.array((-1.7,0,.6))+(np.array(b0[4:])-(-1.7,0,.6))*s;b[1]+=t*.3
            try: r=least_squares(lambda k:(pr(k,P)-q).ravel(),b,loss='soft_l1',f_scale=5.,x_scale=(1000,.1,.1,.1,3,3,1),max_nfev=4000)
            except Exception: continue
            if best is None or r.cost<best.cost: best=r
    e=np.linalg.norm(pr(best.x,P)-q,axis=1);print('kamera sapma ort %.1f en çok %.1f'%(e.mean(),e.max()),np.round(best.x,3));return best.x
YA=.93
ARKA=coz([((-3.07,-YA,.36),(2299,855)),((0,-YA,.36),(2483,831)),((-4.36,-.95,1.05),(2196,733)),((-4.36,-.95,.64),(2196,815)),((-4.36,.95,1.05),(1850,733)),((-4.36,.95,.64),(1836,808)),((-4.45,-.99,.60),(2209,826)),((-4.45,.99,.60),(1829,820)),((-3.95,.60,1.58),(1948,628)),((-3.95,-.60,1.58),(2149,625)),((-4.22,.76,1.19),(1890,699)),((-4.22,-.76,1.19),(2161,699)),((-1.30,-.62,1.52),(2363,645)),((-.80,-.80,1.13),(2412,713)),((.85,-.90,.95),(2533,737)),((-3.07,-YA,0),(2275,928))],(4500,.35,-.02,0,-22,-7.,1.6))
ON=coz([((0,-YA,.36),(328,868)),((-3.07,-YA,.36),(184,848)),((.93,-.72,.72),(461,786)),((.93,-.50,.72),(500,786)),((.93,.72,.72),(707,775)),((.93,.50,.72),(673,777)),((.86,-1.0,.56),(404,830)),((.86,1.0,.56),(756,812)),((.95,-.84,.90),(433,758)),((.95,-.84,.58),(433,815)),((.95,.84,.90),(741,757)),((.95,.84,.58),(741,805)),((-1.25,-.60,1.52),(290,637)),((-1.25,.60,1.52),(503,640)),((-.72,-.74,1.14),(286,711)),((-.72,.74,1.14),(573,712)),((0,-YA,0),(340,934))],(4500,math.pi-.45,-.02,0,20,-9.,1.6))
# ---- marka yazıları silinir, camlar koyulur
def sil(P):
    global S
    m=np.zeros(S.shape[:2],'uint8')
    for x0,y0,x1,y1 in P: m[y0:y1,x0:x1]=255
    S=cv2.inpaint(S,m,3,cv2.INPAINT_TELEA)
sil([(1664,743,1746,758),(2064,776,2142,794),(2208,750,2254,764),(525,738,570,752),(60,740,72,750)])
CM=[[(1160,711),(1205,646),(1301,644),(1298,713)],[(1318,644),(1428,643),(1455,701),(1448,706),(1315,714)],[(1452,645),(1652,646),(1697,700),(1474,701)],                     # yan
 [(1902,698),(1952,633),(2144,629),(2150,695)],[(2196,642),(2282,639),(2299,703),(2202,702)],[(2290,645),(2330,650),(2357,715),(2316,707)],[(2336,650),(2360,655),(2404,714),(2370,716)],
 [(98,699),(130,656),(188,646),(150,700)],[(163,701),(198,648),(233,642),(204,712)],[(217,711),(240,645),(271,643),(271,712)],[(292,708),(292,640),(500,641),(556,708),(430,706)]]
T=S.astype('f');yy,xx=np.mgrid[0:S.shape[0],0:S.shape[1]].astype('f')
for P in CM:
    m=np.zeros(S.shape[:2],'uint8');cv2.fillPoly(m,[np.int32(P)],255);m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]/255.;y0,y1=min(p[1] for p in P),max(p[1] for p in P);t=np.clip((yy-y0)/(y1-y0),0,1)[...,None];l=T.mean(2,keepdims=True);g_=np.float32((66,62,52))*(1.55-1.05*t)*(.55+.45*np.clip(l/200,0,1))+np.float32((40,36,30))*np.clip(np.sin((xx+yy*.8)/26.),0,1)[...,None]*(1-t)*.5;T=T*(1-m)+g_*m
W_,H_=4096,2048;A=np.zeros((H_,W_,4),'uint8');A[:]=(120,170,186,215);Y={}
KR=dict(yan=(780,590,1800,940,0,0,2.),arka=(1812,580,2560,945,2060,0,2.),on=(30,580,780,945,2060,740,2.))
for ad,(x0,y0,x1,y1,X,Z,k) in KR.items():
    t=cv2.resize(T[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);b=cv2.GaussianBlur(t,(0,0),1.4);t=t+(t-b)*.55;A[Z:Z+t.shape[0],X:X+t.shape[1],:3]=t.clip(0,255)
def duz(ad,c,i,a,g=.03): x,y=8+(i%8)*250,760+(i//8)*250;A[y-4:y+244,x-4:x+244,:3]=(np.float32(c[::-1])*(1+g*cv2.GaussianBlur(rg.normal(0,1,(248,248)).astype('f'),(0,0),3)[...,None]*6)).clip(0,255);A[y-4:y+244,x-4:x+244,3]=a;Y[ad]=(x,y,240,240)
for i,z in enumerate((('krem',(200,186,152),95),('koyu',(26,27,28),235),('krom',(176,178,176),60),('lastik',(34,34,33),235),('cam',(52,60,64),50),('camu',(60,70,74),50),('dip',(20,20,20),240))): duz(z[0],z[1],i,z[2])
ta=S[628:700,2070:2130] if 0 else None;ah=cv2.resize(S[758:796,1120:1290].astype('f'),(240,240),interpolation=cv2.INTER_CUBIC);A[1010:1250,8:248,:3]=ah;Y['ahsap']=(8,1010,240,240)
im=Image.new('RGB',(480,240),(214,204,170));d=ImageDraw.Draw(im);d.rectangle([8,8,471,231],outline=(150,60,36),width=8);F0=lambda z:ImageFont.truetype('/root/.fonts/barlow-condensed-latin-600-normal.ttf',z);d.text((240,136),'4-H 1969',font=F0(140),fill=(150,60,36),anchor='mm');d.text((240,34),'FLORIDA',font=F0(44),fill=(40,90,60),anchor='mm');A[1010:1250,260:740,:3]=np.asarray(im)[:,:,::-1];A[1010:1250,260:740,3]=150;Y['plaka']=(260,1010,480,240)
cv2.imwrite(K+'T_DV_Ahsap.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Ahsap'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def bol(ad,a,b): x,y,w,h=Y[ad];return((x+2+a*(w-4))/W_,(y+2+b*(h-4))/H_)
def kare(ad,px): x0,y0,x1,y1,X,Z,k=KR[ad];return((X+np.clip((px[0]-x0)*k,2,(x1-x0)*k-3))/W_,(Z+np.clip((px[1]-y0)*k,2,(y1-y0)*k-3))/H_)
def yanU(p): return kare('yan',(966-p[0]*PM,921-p[2]*PM))
arU=lambda p:kare('arka',pr(ARKA,np.array(p)*(1,1,1))[...,:]);onU=lambda p:kare('on',pr(ON,np.array(p)))
# ---- gövde: x boyunca kesitler; her kesit etekten çatının ortasına 13 nokta (yarım genişlik, yükseklik). Yükseklikler yan resimden okunur
def ust(px,L): xs,zs=zip(*L);return float(np.interp(px,xs,zs))
KAPUT=[(797,752),(806,742),(830,735),(900,729),(1000,722),(1080,715),(1115,712)];BEL=[(797,757),(850,745),(1000,738),(1150,738),(1300,741),(1380,740),(1450,730),(1600,727),(1760,729),(1768,730)]
CATI=[(1118,712),(1160,672),(1195,640),(1215,632),(1300,627),(1450,626),(1600,627),(1680,630),(1694,640),(1735,705),(1748,712)];ALT=[(797,800),(842,802),(845,848),(885,858),(1050,870),(1110,869),(1450,868),(1490,858),(1620,858),(1660,852),(1768,848)]
GEN=[(797,.925),(812,.955),(850,.975),(966,.985),(1300,.995),(1532,.985),(1700,.965),(1768,.945)]
PX=[797,803,812,830,860,900,960,1030,1080,1115,1125,1150,1175,1196,1215,1260,1310,1380,1445,1500,1560,1620,1665,1684,1700,1722,1745,1756,1768];H=[]
for px in PX:
    x,za=YX(px,ust(px,ALT));_,zb=YX(px,ust(px,BEL));g=ust(px,GEN);kab=px>=1118 and px<=1748;_,zu=YX(px,ust(px,CATI if kab else KAPUT) if px<=1748 else 718);zo=zb+.045
    alt=[(g*.93,za),(g*.985,za+.06),(g,za+(zb-za)*.35),(g*1.0,za+(zb-za)*.68),(g*.985,zb-.02),(g*.965,zb+.012)]
    if kab:
        t=np.clip((zu-1.13)/.40,0,1);_,cz=YX(px,ust(px,[(1118,712),(1300,713),(1460,702),(1700,701),(1748,712)]));cz=min(cz,zu);yc=g*.90;yu=.86-.215*t;zk=max(zu-.055*t,cz);r=[(yc,cz),(yc+(yu-yc)*.5,cz+(zk-cz)*.5),(yu,zk),(yu-.035,zk+.038*t),(yu-.11,zu-.004*t),(yu*.5,zu+.018*t),(0,zu+.024*t)]
    else: zt=max(zu,zb+.02);r=[(g*.945,zb+(zt-zb)*.55),(g*.90,zt-.012),(g*.82,zt+.002),(g*.66,zt+.004),(g*.5,zt+.004),(g*.25,zt+.012),(0,zt+.016)]
    H.append([(x,a,b) for a,b in alt+r])
H=np.array(H);nx,m=H.shape[:2]
def yz(P,s,uv,ad='DV_Ahsap'): q(P if s<0 else [tuple(p) for p in P[::-1]],uv if s<0 else uv[::-1])
for i in range(nx-1):
    for j in range(m-1):
        P=[H[i,j],H[i+1,j],H[i+1,j+1],H[i,j+1]];px=(PX[i]+PX[i+1])/2;kab=1118<=px<=1748
        if j<8 or (kab and j<8): uv=[yanU(p) for p in P]
        elif 1118<px<1196: uv=None                                                  # ön cam: iki yarısı da kendi yerinden
        elif px>1694 and px<1745: uv='a'
        else: uv=[bol('krem',np.clip((p[0]+4.4)/5.4,0,1),np.clip(p[1]/1.,0,1)) for p in P]
        for s in(-1,1):
            Q=[tuple(p*(1,s,1)) for p in P]
            if uv is None: w=[onU(p) for p in Q]
            elif uv=='a': w=[arU(p) for p in Q]
            else: w=uv
            yz([Q[0],Q[1],Q[2],Q[3]][::-1] if 0 else Q,-s if 0 else s,w)
# ---- ön yüz: ızgara, farlar; arka yüz: bagaj kapağı, lambalar. Kendi resimlerinden
def yuzey(xf,ys,zs,uvf,on):
    B=np.array([[(xf(y,z),y,z) for y in ys] for z in zs])
    for i in range(len(zs)-1):
        for j in range(len(ys)-1): P=[tuple(B[i,j]),tuple(B[i,j+1]),tuple(B[i+1,j+1]),tuple(B[i+1,j])];w=[uvf(p) for p in P];q(P if on else P[::-1],w if on else w[::-1])
yuzey(lambda y,z:.918-.05*(abs(y)/.93)**4-.012*(z>.93),np.linspace(-.925,.925,17),(.44,.56,.60,.68,.76,.84,.90,.935,.965),onU,True)
yuzey(lambda y,z:-4.349+.012*(z>1.0)*((z-1.0)/.12),np.linspace(-.945,.945,17),(.40,.55,.64,.74,.84,.94,1.05,1.12),arU,False)
def tampon(x,uvf,on,z0,z1,cik):                                                      # sarmal krom tampon: üç kademeli, uçları yana döner
    ys=np.linspace(-1.,1.,19);pr_=[(z0,.55),(z0+.05,.92),((z0+z1)/2,1.),(z1-.04,.97),(z1,.62)];s=1 if on else -1;f=lambda y,k:x+s*cik*k*(1-.55*max(abs(y)-.82,0)/.18-.10*y*y);B=[[(f(y,k),y,z) for y in ys] for z,k in pr_]
    for i in range(4):
        for j in range(18): P=[B[i][j],B[i][j+1],B[i+1][j+1],B[i+1][j]];w=[uvf(p) for p in P];q(P if on else P[::-1],w if on else w[::-1])
    P=[(f(y,.62),y,z1) for y in ys];[q([P[j],P[j+1],(x-s*.06,ys[j+1]*.96,z1),(x-s*.06,ys[j]*.96,z1)] if on else [P[j+1],P[j],(x-s*.06,ys[j]*.96,z1),(x-s*.06,ys[j+1]*.96,z1)],[bol('krom',*t) for t in((0,1),(1,1),(1,0),(0,0))]) for j in range(18)]
    for t in(-1,1):
        for i in range(4): a,b=B[i][0 if t<0 else -1],B[i+1][0 if t<0 else -1];e_=x-s*(.17 if on else .10);P=[a,b,(e_,t*.985,b[2]),(e_,t*.985,a[2])];w=[yanU(p) for p in P];q(P if (t<0)==on else P[::-1],w if (t<0)==on else w[::-1])
tampon(.905,onU,True,.385,.615,.115);tampon(-4.36,arU,False,.375,.605,.13)
q([(1.022,-.17,.42),(1.022,.17,.42),(1.022,.17,.585),(1.022,-.17,.585)],[bol('plaka',*v) for v in((0,1),(1,1),(1,0),(0,0))]);q([(-4.492,.17,.41),(-4.492,-.17,.41),(-4.492,-.17,.575),(-4.492,.17,.575)],[bol('plaka',*v) for v in((0,1),(1,1),(1,0),(0,0))])
q([(.90,-.90,.40),(-4.34,-.90,.38),(-4.34,.90,.38),(.90,.90,.40)],[bol('dip',*v) for v in((0,0),(1,0),(1,1),(0,1))])
# ---- tekerlekler: yüzü yan resimden, sırtı lastik; çamurluk içi koyu
for x,cx in((0.,966),(-3.069,1532)):
    for s in(-1,1):
        n=28;C=[(x+.372*math.cos(2*math.pi*j/n),.372+.372*math.sin(2*math.pi*j/n)) for j in range(n)];y1=s*.952;y0=s*.72
        for j in range(n): a,b=C[j],C[(j+1)%n];P=[(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])];q(P if s>0 else P[::-1],[bol('lastik',*v) for v in((0,0),(1,0),(1,1),(0,1))])
        def tu(p): r=np.array((p[0]-x,p[1]-.372));return kare('yan',(cx-r[0]*PM*1.,853.5-r[1]*PM*.985))
        P=[(a,y1,b) for a,b in C];w=[tu(c) for c in C];q(P[::-1] if s>0 else P,w[::-1] if s>0 else w)
        boru([(x+.43*math.cos(t),s*.955,.40+.43*math.sin(t)) for t in ()],.01,'koyu',4) if 0 else None
# ---- krom ayrıntılar: port bagaj, anten, aynalar, kapı kolları, arka rüzgârlık
for s in(-1,1):
    boru([(-2.20,s*.50,1.605),(-2.32,s*.50,1.672),(-3.55,s*.50,1.665),(-3.70,s*.50,1.610)],.013,'krom',6);boru([(-.98,s*.90,1.14),(-1.02,s*1.0,1.20)],.012,'krom',5);tor((-.98,s*1.05,1.205),(-1,0,0),[(-.05,0),(-.045,.045),(0,.066),(.012,.066),(.013,.058,'cam'),(.014,0,'cam')],'krom',14) if 'tor' in globals() else ku((-1.0,s*1.045,1.200),(.055,.115,.078),'krom')
    for x in(-1.70,-2.62): ku((x,s*.978,1.045),(.17,.022,.024),'krom')
for x in(-2.32,-2.9,-3.5): bo((x,-.50,1.670),(x,.50,1.670),.010,'krom',5)
q([(-3.74,-.50,1.622),(-3.74,.50,1.622),(-3.93,.53,1.650),(-3.93,-.53,1.650)][::-1],[bol('ahsap',*v) for v in((0,0),(1,0),(1,1),(0,1))]);q([(-3.93,.53,1.650),(-3.93,-.53,1.650),(-3.90,-.53,1.612),(-3.90,.53,1.612)][::-1],[bol('ahsap',*v) for v in((0,0),(1,0),(1,1),(0,1))])
bo((-.62,-.80,1.12),(-.66,-.80,1.95),.004,'krom',4)
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F))
q([(-4.9,-1.3,.012),(1.45,-1.3,.012),(1.45,1.3,.012),(-4.9,1.3,.012)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge');fbx('SM_DV_Ahsap')
if 'bak' in sys.argv:
    sc=bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.fbx(filepath=K+'SM_DV_Ahsap.fbx');o=[o for o in bpy.context.selected_objects if o.type=='MESH'][0];m=bpy.data.materials.new('b');m.use_nodes=True;n=m.node_tree;x=n.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_DV_Ahsap.png');x.image.alpha_mode='CHANNEL_PACKED';b_=n.nodes['Principled BSDF'];n.links.new(x.outputs[0],b_.inputs[0]);n.links.new(x.outputs[1],b_.inputs['Roughness']);mt=bpy.data.materials.new('t');mt.use_nodes=True;mt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=0
    for s in o.material_slots: s.material=mt if 'Golge' in s.material.name else m
    pl=bpy.data.meshes.new('z');pl.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.33,.31,.28,1);pl.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',pl))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.76,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9;l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3.6;l.rotation_euler=(math.radians(-35),math.radians(20),0);sc.collection.objects.link(l)
    c=bpy.data.cameras.new('c');c.lens=45;Q=bpy.data.objects.new('c',c);sc.collection.objects.link(Q);sc.camera=Q;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=900,520;sc.view_settings.view_transform='Standard';J=[]
    from mathutils import Vector
    for i,P in enumerate(((6.5,-4.6,1.7),(-1.7,-9.5,1.6),(-10.,-4.2,1.7),(-9.5,3.2,2.4))): Q.location=P;Q.rotation_euler=(Vector((-1.7,0,.72))-Vector(P)).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/ah%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/x/ah%d.png'%i))
    cv2.imwrite('/tmp/x/ah.jpg',np.vstack([np.hstack(J[:2]),np.hstack(J[2:])]))
