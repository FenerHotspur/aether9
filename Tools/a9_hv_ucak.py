# HAVAALANI UÇAKLARI (sahibin dört yön paftaları, Paketler_2612/havaussu): ölçü doğrudan pafta pikselinden. Her uçak: gövde kesitleri, ince kanatlar, iniş takımı ayrı parça.
# -> Paket/Hava/SM_HV_{Avci,AvciTakim,...}.fbx + T_HV_*.png     python3 Tools/a9_hv_ucak.py avci     Metre; burun +X, sol kanat +Y, z = 0 yer (takım inikken)
import bpy,bmesh,math,sys,os,numpy as np,cv2
R_='/home/claude/aether9/Kaynak_Varliklar/';P_=R_+'Paketler_2612/havaussu/asil/';K=R_+'Paket/Hava/';os.makedirs(K,exist_ok=True);rg=np.random.default_rng(1969)
class Is:
    def __init__(s,ad,nx,ny): s.ad=ad;s.V=[];s.F=[];s.U=[];s.NX,s.NY=nx,ny;s.A=np.zeros((ny,nx,4),'uint8');s.A[:]=(150,152,150,150);s.Y={};s.im=[0,ny-120]
    def koy(s,ad,t,x,y,a=120): h,w=t.shape[:2];s.A[y:y+h,x:x+w,:3]=np.clip(t,0,255);s.A[y:y+h,x:x+w,3]=a;s.Y[ad]=(x,y,w,h)
    def renk(s,ad,c,a=150,g=.03):
        t=np.float32(c[::-1])*(1+g*8*cv2.GaussianBlur(rg.normal(0,1,(96,96)).astype('f'),(0,0),5)[...,None]);s.koy(ad,t,s.im[0]+6,s.im[1]+6,a);x,y=s.im;s.A[y:y+108,x:x+6]=s.A[y+6:y+114,x+6:x+7][:108];s.im[0]+=110
    def u(s,ad,a,b): x,y,w,h=s.Y[ad];return((x+1.5+min(max(a,0),1)*(w-3))/s.NX,(y+1.5+min(max(b,0),1)*(h-3))/s.NY)
    def q(s,P,U): b=len(s.V);s.V.extend([tuple(map(float,p)) for p in P]);s.F.append(tuple(range(b,b+len(P))));s.U.append(U)
    def d(s,P,ad,U=((0,1),(1,1),(1,0),(0,0))): s.q(P,[s.u(ad,*z) for z in U])
    def boru(s,P,r,ad,n=10,r2=None):
        P=[np.array(p,float) for p in P];u=None;H=[]
        for i,p in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0)) if u is None else u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);rr=r[i] if hasattr(r,'__len__') else r;H.append([p+rr*(math.cos(a)*u+math.sin(a)*w) for a in np.linspace(0,2*math.pi,n,endpoint=False)])
        for i in range(len(P)-1):
            for j in range(n): e=(j+1)%n;s.q([H[i][j],H[i][e],H[i+1][e],H[i+1][j]],[s.u(ad,a,b) for a,b in((i/(len(P)-1),j/n),(i/(len(P)-1),(j+1)/n),((i+1)/(len(P)-1),(j+1)/n),((i+1)/(len(P)-1),j/n))])
        s.q(H[0][::-1],[s.u(ad,.5,.5)]*n);s.q(H[-1],[s.u(ad,.5,.5)]*n)
    def teker(s,c,r,g,jant='jant'):                                          # y ekseninde teker
        c=np.array(c,float);n=20;C=lambda y,q,j:c+(q*math.cos(2*math.pi*j/n),y,q*math.sin(2*math.pi*j/n));P=[(-g/2,0,jant),(-g/2,r*.52,jant),(-g/2,r*.84,'lastik'),(-g*.36,r*.97,'lastik'),(0,r,'lastik'),(g*.36,r*.97,'lastik'),(g/2,r*.84,'lastik'),(g/2,r*.52,'lastik'),(g/2,0,jant)]
        for (y0,r0,_),(y1,r1,a) in zip(P,P[1:]):
            for j in range(n): s.q([C(y0,r0,j+1),C(y0,r0,j),C(y1,r1,j),C(y1,r1,j+1)],[s.u(a,(j%5)/5,.1),s.u(a,(j%5+1)/5,.1),s.u(a,(j%5+1)/5,.9),s.u(a,(j%5)/5,.9)])
    def govde(s,KS,uv,cy=0.,n=24,us=2.3,uc=(1,1),kapak='koyu'):              # KS: (x, üst z, alt z, yarı en[, üs]); uv(P,N) -> köşe uv'leri
        H=[]
        for k in KS:
            x,zt,zb,hw=k[:4];e=k[4] if len(k)>4 else us;zc=(zt+zb)/2;hz=max((zt-zb)/2,.002);hw=max(hw,.002)
            H.append([(x,cy+math.copysign(abs(math.cos(a))**(2/e),math.cos(a))*hw,zc+math.copysign(abs(math.sin(a))**(2/e),math.sin(a))*hz) for a in np.linspace(0,2*math.pi,n,endpoint=False)])
        for i in range(len(H)-1):
            for j in range(n):
                e=(j+1)%n;P=[H[i][j],H[i+1][j],H[i+1][e],H[i][e]];N=np.cross(np.subtract(P[2],P[0]),np.subtract(P[3],P[1]));N=N/(np.linalg.norm(N)+1e-12);s.q(P,uv(P,N))
        if uc[0]: s.q(H[0],[s.u(kapak,.5,.5)]*n)
        if uc[1]: s.q(H[-1][::-1],[s.u(kapak,.5,.5)]*n)
    def kanat(s,KE,uv,eks='z',nc=6):                                          # KE: kesitler (hücum noktası, firar noktası, kalınlık m); eks: kalınlık yönü
        T=[0,.06,.22,.48,.76,1.];TH=[0,.52,.92,1.,.55,.02];H=[]
        for a,b,t in KE:
            a,b=np.array(a,float),np.array(b,float);H.append([a+(b-a)*c for c in T])
        ax=np.array((0,0,1.) if eks=='z' else (0,1.,0))
        for i in range(len(KE)-1):
            for j in range(len(T)-1):
                for g in(1,-1):
                    P=[H[i+e][j+f]+ax*g*KE[i+e][2]/2*TH[j+f] for e,f in((0,0),(1,0),(1,1),(0,1))];s.q(P if g>0 else P[::-1],uv(P if g>0 else P[::-1],ax*g))
        for i,g in((0,1),(len(KE)-1,-1)):
            P=[H[i][j]+ax*KE[i][2]/2*TH[j] for j in range(len(T))]+[H[i][j]-ax*KE[i][2]/2*TH[j] for j in range(len(T)-2,0,-1)];s.q(P[::g],uv(P[::g],ax))
    def yaz(s,ad,doku=True,yer=False):
        from mathutils import Vector as Vc;from mathutils.bvhtree import BVHTree
        if doku: cv2.imwrite(K+'T_HV_%s.png'%s.ad,s.A)
        bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in v) for v in s.V],[],s.F);me.materials.append(bpy.data.materials.new('HV_'+s.ad));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for u in s.U for (a,b) in u for c in(a,1-b)]))
        b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.05);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=.01);[setattr(x,'smooth',True) for x in b.faces];[setattr(x,'smooth',x.calc_face_angle(0)<.62) for x in b.edges];b.to_mesh(me);b.free()
        co=[v.co.copy() for v in me.vertices];T=BVHTree.FromPolygons(co,[tuple(p.vertices) for p in me.polygons]);N=64;ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER')      # pişmiş ışık: R gök payı, G yerden seken, B yakın köşe
        for p in me.polygons:
            n=p.normal;u=n.orthogonal().normalized();w=n.cross(u)
            for li in p.loop_indices:
                q_=co[me.loops[li].vertex_index].lerp(p.center,.10)+n*2.;g=y=yk=0
                for i in range(N):
                    h=(i+.5)/N;a=2.399963*i;r=math.sqrt(h);d=u*(r*math.cos(a))+w*(r*math.sin(a))+n*math.sqrt(1-h);t=T.ray_cast(q_,d,4000)[3]
                    if t is None: g+=d.z>0;y+=d.z<=0
                    yk+=t is None or t>90
                ca.data[li].color_srgb=(math.sqrt(g/N),math.sqrt(y/N),yk/N,1)
        o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons),[round(v/100,2) for v in o.dimensions]);s.V.clear();s.F.clear();s.U.clear()
def sil(I,x0,y0,x1,y1,dx,dy):                                                # işareti komşu yüzeyle ört
    s=I[y0+dy:y1+dy,x0+dx:x1+dx].copy();m=np.full(s.shape[:2],255,'uint8');I[:]=cv2.seamlessClone(s,I,m,((x0+x1)//2,(y0+y1)//2),cv2.NORMAL_CLONE)
def zemin(I,x0,y0,x1,y1,koyu=None):                                          # stüdyo zeminini en yakın uçak rengiyle doldur
    t=I[y0:y1,x0:x1];h=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);bg=((h[...,1]<14)&(h[...,2]>(koyu or 196))).astype('uint8');n,lb,st,_=cv2.connectedComponentsWithStats(bg);k=[i for i in range(1,n) if st[i,4]>1500 and (st[i,0]==0 or st[i,1]==0 or st[i,0]+st[i,2]>=t.shape[1] or st[i,1]+st[i,3]>=t.shape[0])];m=np.isin(lb,k).astype('uint8');m=cv2.dilate(m,np.ones((5,5),'uint8'));return m
def yazi(t,w,h,kal=9,renk=(48,40,36),ol=2.):
    a=np.zeros((h,w),'uint8');(tw,th),_=cv2.getTextSize(t,cv2.FONT_HERSHEY_DUPLEX,ol,kal);cv2.putText(a,t,((w-tw)//2,(h+th)//2),cv2.FONT_HERSHEY_DUPLEX,ol,255,kal,cv2.LINE_AA);return a
def ortak(s): [s.renk(*z) for z in(('koyu',(14,14,15),230),('lastik',(26,26,27),225),('jant',(150,152,150),110),('celik',(120,124,126),90),('beyaz',(206,208,204),120),('is',(58,52,48),170),('cam',(26,34,38),14))]

def avci():
    I=cv2.imread(P_+'dort_yon_avci.jpg');s=Is('Avci',4096,2048);ortak(s)
    for b in((390,357,470,408,82,0),(664,354,745,402,-90,4),(700,404,742,424,-60,0),(868,335,900,349,-40,0),
             (808,672,905,806,-0,100),(815,1180,912,1306,-98,-70),(820,905,910,924,-110,0),(820,1053,910,1072,-110,0),(480,1034,540,1048,60,0),(508,1068,560,1080,60,-6)): sil(I,*b)
    def duz(x0,y0,x1,y1):                                                 # yazıların yerine kenardan kenara geçen boya
        t=I[y0:y1,x0:x1].astype('f');a=np.linspace(0,1,x1-x0)[None,:,None];r=cv2.GaussianBlur(t[:,:3].mean(1,keepdims=True),(1,31),0)*(1-a)+cv2.GaussianBlur(t[:,-3:].mean(1,keepdims=True),(1,31),0)*a;r+=cv2.GaussianBlur(rg.normal(0,1,t.shape[:2]).astype('f'),(0,0),2.5)[...,None]*7;I[y0:y1,x0:x1]=r.clip(0,255)
    duz(934,240,1000,288);duz(884,290,1000,306)
    Sx0,Sy0,Sx1,Sy1=65,205,1050,470;Px0,Py0,Px1,Py1=80,630,1286,1346
    for x0,y0,x1,y1 in((Sx0,Sy0,Sx1,Sy1),(Px0,Py0,Px1,Py1)): 
        t=I[y0:y1,x0:x1]
    a=cv2.resize(I[Sy0:Sy1,Sx0:Sx1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);b=cv2.resize(I[Py0:Py1,Px0:Px1],None,fx=1.75,fy=1.75,interpolation=cv2.INTER_CUBIC);s.koy('yan',a,0,0,125);s.koy('plan',b,0,540,125)
    M=52.9;MP=64.7;X=lambda sx:(560-sx)/M;Z=lambda sy:(510-sy)/M;px=lambda x:120+(560-x*M-100)*1.2225
    yu=lambda p:s.u('yan',(560-p[0]*M-Sx0)/(Sx1-Sx0),(510-p[2]*M-Sy0)/(Sy1-Sy0));pu=lambda p:s.u('plan',(px(p[0])-Px0)/(Px1-Px0),(986-p[1]*MP-Py0)/(Py1-Py0))
    uv=lambda P,N:[pu(p) for p in P] if abs(N[2])>.70 else [yu(p) for p in P]
    ka=lambda P,N:[pu(p) for p in P];fi=lambda P,N:[yu(p) for p in P]
    G=[(101,410,413,0),(112,404,417,11),(130,395,422,18),(150,386,425,25),(172,378,427,32),(205,369,428,37),(240,361,428,40),(275,351,428,42),(320,340,428,44),(360,335,428,45),(420,322,428,46),(470,315,427,46),(560,312,426,46),(700,312,424,46),(790,312,420,45),(840,314,408,42),(890,317,392,37),(940,321,376,31),(985,323,358,24),(1015,326,350,17),(1030,336,344,6)]
    s.govde([(X(a),Z(b),Z(c),d/MP) for a,b,c,d in G][::1],uv,uc=(0,1),n=26,us=2.25)
    C=[(252,352,356,6),(270,341,358,17),(292,328,358,25),(318,318,358,30),(350,310,358,33),(395,309,356,33),(430,312,352,31),(462,315,348,25),(500,316,340,14)]
    s.govde([(X(a),Z(b),Z(c),d/MP) for a,b,c,d in C],uv,uc=(0,0),n=20,us=2.0)
    for g in(1,-1):
        B=[(386,342,424,58,36),(400,338,426,59,36),(460,333,428,59,36),(560,331,429,58,35),(700,334,430,57,34),(780,346,431,54,32),(818,362,431,50,27)]
        s.govde([(X(a),Z(b),Z(c),e/MP) for a,b,c,d,e in B],uv,cy=g*51/MP,uc=(1,1),n=24,us=2.7)                      # hava alığı ve motor yatağı
        s.govde([(X(a),Z(b),Z(c),e/MP) for a,b,c,d,e in((812,372,430,0,25),(849,374,430,0,24))],lambda P,N:[yu((p[0],0,p[2])) for p in P],cy=g*44/MP,uc=(0,1),n=18,us=2.0)
        P=[(X(341),g*48/MP,Z(352)),(X(384),g*50/MP,Z(350)),(X(384),g*50/MP,Z(424)),(X(341),g*48/MP,Z(422))]
        for e in(1,-1): Q=[(x,y+e*.02,z) for x,y,z in P];Q=Q if e*g<0 else Q[::-1];s.q(Q,[yu(p) for p in Q])
        yp=lambda py:(986-py)/MP;xp=lambda qx:(560-((qx-120)/1.2225+100))/M;zi=Z(416);W=[(545,945,912,945,.36,0),(575,903,910,903,.34,0),(752,748,949,748,.17,0),(738,746,949,746,.15,0),(885,642,972,642,.06,.48)]
        s.kanat([((xp(a),g*yp(b),zi+f),(xp(c),g*yp(d_),zi+f),t) for a,b,c,d_,t,f in W],ka)
        W=[(1096,968,1245,968,.16,0),(1110,953,1249,953,.15,-.05),(1228,834,1266,834,.05,-1.12)];s.kanat([((xp(a),g*yp(b),Z(343)+f),(xp(c),g*yp(d_),Z(343)+f),t) for a,b,c,d_,t,f in W],ka)
    s.kanat([((X(770),0,Z(322)),(X(1024),0,Z(322)),.17),((X(785),0,Z(311)),(X(1023),0,Z(311)),.16),((X(938),0,Z(236)),(X(1029),0,Z(236)),.07),((X(968),0,Z(218)),(X(1031),0,Z(217)),.04)],fi,eks='y')
    s.boru([(X(66),0,Z(416)),(X(103),0,Z(412))],[.012,.03],'celik',7);s.boru([(X(144),0,Z(436)),(X(230),0,Z(434)),(X(270),0,Z(430))],[.13,.15,.10],'is',10)
    s.koy('ad',np.dstack([np.float32(yazi('CAPE HALCYON',900,120,8))]*3)*0+I[330:331,560:561].astype('f')*(1-.80*np.float32(yazi('CAPE HALCYON',900,120,8))[...,None]/255.),2150,20,125)
    s.koy('no',I[270:271,955:956].astype('f')*(1-.82*np.float32(yazi('CH 65',420,130,11,ol=3.))[...,None]/255.),3080,20,125)
    for g in(1,-1):                                                           # kendi işaretimiz: iki yanda da düz okunur
        y=g*.062;P=[(X(945),y,Z(286)),(X(1001),y,Z(286)),(X(1001),y,Z(262)),(X(945),y,Z(262))]
        if g<0: P=[P[1],P[0],P[3],P[2]]
        P=[(a,b*(.95 if c>4.5 else 1.08),c) for a,b,c in P];s.d(P if g<0 else P,'no')
    s.yaz('SM_HV_Avci')
    for g in(1,-1):                                                           # iniş takımı
        x=X(652);y=g*2.52;s.teker((x,y,.39),.39,.24);s.boru([(x,y-g*.17,.39),(x,y-g*.17,1.1),(x+.05,y-g*.10,1.85)],[.05,.075,.085],'beyaz',9);s.boru([(x,y-g*.18,.39),(x,y+g*.1,.39)],.045,'celik',8);s.boru([(x-.1,y-g*.2,.9),(x+.55,y-g*.9,1.75)],.035,'celik',7)
        P=[(x+.33,y+g*.17,.55),(x-.30,y+g*.17,.55),(x-.36,y+g*.12,1.75),(x+.42,y+g*.12,1.75)];[s.d([(a,b+e*.012,c) for a,b,c in P][::(1 if e*g>0 else -1)],'beyaz') for e in(1,-1)];s.teker((X(286),g*.17,.25),.25,.15)
    s.boru([(X(286),0,.25),(X(284),0,.75),(X(278),0,1.55)],[.05,.07,.08],'beyaz',9);s.boru([(X(286),-.2,.25),(X(286),.2,.25)],.035,'celik',7);s.boru([(X(284),0,.7),(X(300),0,1.1),(X(322),0,1.5)],.028,'celik',6)
    s.yaz('SM_HV_AvciTakim',False)
def panel(s,ad,w,h,x,y,c,a=110,ns=7):                                         # boyalı kanat yüzü: ek yerleri, perçin, isli firar kenarı (u açıklık, v veter)
    t=np.float32(c[::-1])*(1+.10*cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),18)[...,None]*8)*np.ones((h,w,1),'f')
    for i in range(1,ns): X=int(w*i/ns);t[:,X:X+2]*=.62;t[8:-8:9,X-5:X-4]*=.8;t[8:-8:9,X+6:X+7]*=.8
    for f,k in((.10,.70),(.30,.8),(.66,.66)): Y=int(h*f);t[Y:Y+2]*=k;t[Y-5:Y-4,6::9]*=.82
    t[:int(h*.09)]*=1.10;is_=np.clip(cv2.GaussianBlur(rg.normal(0,1,(1,w)).astype('f'),(0,0),6)*12,0,1)[...,None]*np.linspace(0,1,h)[:,None,None]**2;s.koy(ad,t*(1-.28*is_),x,y,a)
def yolcu():                                                                 # üç motorlu kısa menzilli yolcu uçağı; kapısı 2,1 m olacak ölçekte (22,5 piksel = 1 m)
    I=cv2.imread(P_+'dort_yon_uc_motorlu_yolcu.jpg');s=Is('Yolcu',4096,1536);ortak(s);x0,y0,x1,y1=36,614,738,836
    s.koy('yan',cv2.resize(I[y0:y1,x0:x1],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),0,0,70);s.koy('on',cv2.resize(I[725:852,944:1052],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),2820,0,70);panel(s,'kanat',1200,380,2820,520,(188,192,194));panel(s,'beyazp',560,300,2820,920,(214,214,208),90,4)
    M=22.5;X=lambda a:(330-a)/M;Z=lambda b:(860-b)/M;G=[(38,792,794,0),(44,781,802,8),(56,772,810,17),(72,763,817,26),(92,751,821,33),(115,741,825,37.5),(145,733,827,40),(180,730,828,40.5),(260,729,830,40.5),(330,728,832,40.5),(420,728,831,40.5),(470,731,826,40),(520,739,814,37),(560,747,803,32),(600,752,791,25),(622,754,785,18)]
    us=lambda x:float(np.interp(330-x*M,[g[0] for g in G],[g[1] for g in G]));al=lambda x:float(np.interp(330-x*M,[g[0] for g in G],[g[2] for g in G]))
    def uv(P,N):
        if N[0]>.42 and P[0][0]>X(120): return [s.u('on',(997-p[1]*M*1.107-944)/108,(737+(860-p[2]*M-727)*1.107-725)/127) for p in P]
        r=[]
        for p in P: a=330-p[0]*M;u_,l_=us(p[0]),al(p[0]);b=min(max(860-p[2]*M,u_+min(3.5,(l_-u_)*.2)),l_-min(3.5,(l_-u_)*.2));r.append(s.u('yan',(a-x0)/(x1-x0),(b-y0)/(y1-y0)))
        return r
    df=lambda P,N:[s.u('yan',(330-p[0]*M-x0)/(x1-x0),(860-p[2]*M-y0)/(y1-y0)) for p in P];s.govde([(X(a),Z(b),Z(c),d/M) for a,b,c,d in G],uv,uc=(0,1),n=32,us=2.05)
    for a0,a1,z,r,cy,ad in((456,538,769,18.5,2.66,'yan'),(456,538,769,18.5,-2.66,'yan'),(454,500,706,16,0,'yan')):          # motor yatakları: ağzı açık
        ff=(lambda c_:lambda P,N:[s.u('yan',(330-p[0]*M-x0)/(x1-x0),(z-(z-(860-p[2]*M))*.9-y0)/(y1-y0)) for p in P])(cy);K_=[(a0,.86),(a0+3,.97),(a0+14,1.),(a0+50,1.),(a1,.90)]+([(a1+27,.62)] if cy else [(540,.62),(575,.20)])
        s.govde([(X(a),Z(z-r*k),Z(z+r*k),r*k/M) for a,k in K_],ff,cy=cy,uc=(0,1),n=22,us=2.);s.govde([(X(a0),Z(z-r*.86),Z(z+r*.86),r*.86/M),(X(a0+16),Z(z-r*.72),Z(z+r*.72),r*.72/M)],lambda P,N:[s.u('koyu',.5,.5)]*4,cy=cy,uc=(0,1),n=22,us=2.)
    s.govde([(X(620),Z(754),Z(785),16/M),(X(650),Z(758),Z(780),11.5/M)],lambda P,N:[s.u('celik',.5,.5)]*4,uc=(0,1),n=20,us=2.);s.govde([(X(608),Z(628),Z(633),.05),(X(622),Z(622),Z(646),.30),(X(690),Z(622),Z(650),.30),(X(735),Z(634),Z(636),.03)],df,uc=(0,0),n=14,us=2.)
    s.kanat([((X(470),0,Z(728)),(X(618),0,Z(756)),.62),((X(540),0,Z(698)),(X(646),0,Z(705)),.55),((X(592),0,Z(650)),(X(682),0,Z(655)),.42),((X(612),0,Z(624)),(X(700),0,Z(624)),.36)],df,eks='y')
    for g in(1,-1):
        kn=lambda ad,y0_,y1_,LE,TE:(lambda P,N:[s.u(ad,(abs(p[1])-y0_)/(y1_-y0_),(LE(abs(p[1]))-p[0])/max(LE(abs(p[1]))-TE(abs(p[1])),.05)) for p in P]);lin=lambda *q:(lambda y:float(np.interp(y,q[0::2],q[1::2])))
        W=[(1.2,283,470,.75,814),(1.9,289,468,.70,812),(4.6,340,478,.42,807),(11.4,478,524,.14,799)];LE=lin(*[v for w in W for v in(w[0],X(w[1]))]);TE=lin(*[v for w in W for v in(w[0],X(w[2]))]);s.kanat([((X(a),g*y,Z(z)),(X(b),g*y,Z(z)),t) for y,a,b,t,z in W],kn('kanat',1.2,11.4,LE,TE))
        W=[(.1,618,702,.26,633),(4.1,688,733,.10,637)];LE=lin(*[v for w in W for v in(w[0],X(w[1]))]);TE=lin(*[v for w in W for v in(w[0],X(w[2]))]);s.kanat([((X(a),g*y,Z(z)),(X(b),g*y,Z(z)),t) for y,a,b,t,z in W],kn('beyazp',.1,4.1,LE,TE))
        s.kanat([((X(470),g*1.45,Z(769)),(X(530),g*1.35,Z(769)),.22),((X(472),g*2.0,Z(769)),(X(528),g*2.0,Z(769)),.20)],lambda P,N:[s.u('beyaz',.5,.5)]*len(P))
    s.yaz('SM_HV_Yolcu')
    for g in(1,-1):
        for o in(-.24,.24): s.teker((X(398),g*2.5+o,.55),.55,.34);s.teker((X(130),g*.22,.42),.42,.24) if o>0 else 0
        s.boru([(X(398),g*2.5,.55),(X(398),g*2.45,2.0)],[.10,.14],'celik',10);s.boru([(X(398),g*2.75,.55),(X(398),g*2.25,.55)],.07,'celik',8);s.boru([(X(396),g*2.4,1.1),(X(392),g*1.5,1.9)],.05,'celik',7)
    s.boru([(X(130),0,.42),(X(130),0,1.8)],[.07,.10],'celik',10);s.boru([(X(130),-.25,.42),(X(130),.25,.42)],.05,'celik',8)
    for e in(1,-1): P=[(X(112),e*.40,.95),(X(146),e*.40,.95),(X(146),e*.36,1.55),(X(112),e*.36,1.55)];s.d(P,'beyaz');s.d(P[::-1],'beyaz')
    s.yaz('SM_HV_YolcuTakim',False)
{k:v for k,v in globals().items() if callable(v)}[sys.argv[1]]()
