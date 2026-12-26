# BALIK TUTMA (sahibin paketi, Paketler_2612/balik): tekne ve kürekler, iskeledeki takım (açık kutu, sepet, buzluk, yem kovası, tabure, fener, kepçe), eldeki olta ve makine, şamandıra, dört balık.
# -> Paket/Balik/SM_BL_{Tekne,Takim,Olta,Kol,Samandira,Balik0..3}.fbx + T_BL_{Takim,Balik}.png.   python3 Tools/a9_bl_takim.py [bak]     Metre. Balıklar +X'e bakar; olta sapından +X'e uzanır.
import bpy,bmesh,math,sys,os,numpy as np,cv2
R_='/home/claude/aether9/Kaynak_Varliklar/';P4=R_+'Paketler_2612/balik/asil/4k/';K=R_+'Paket/Balik/';os.makedirs(K,exist_ok=True);rg=np.random.default_rng(1964);k=3840/1344.
im=lambda n:cv2.imread(P4+n+'_4k.png').astype('f');T2,T3,T4,T5,T6=im('02_fishing_boat_turnaround'),im('03_fishing_rods_reels_lures_kit'),im('04_fishing_boat_gear_oars_motor_kit'),im('05_fishing_tackle_box_cooler_lantern_kit'),im('06_lake_fishing_species_bait_kit')
NX,NY=4096,2048;A=np.zeros((NY,NX,4),'uint8');A[:]=(90,96,100,200);Y={}
def kp(ad,t,x,y,a=200): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
dz=lambda I,P,w,h:cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ic(t,es=14,it=3):                                                                # stüdyo zemini: en yakın nesne rengi taşar
    m=((t.max(2)-t.min(2)<es)&(t.mean(2)>168)).astype('uint8');m=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),'uint8')),np.ones((2*it+1,2*it+1),'uint8'));_,lb=cv2.distanceTransformWithLabels(m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(m==0);q=np.zeros(lb.max()+1,int);q[lb[yy,xx]]=np.arange(len(yy));i=q[lb];return t[yy[i],xx[i]]
kr=lambda I,x0,y0,x1,y1:I[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].copy()
kp('yan',ic(kr(T2,266,324,670,436)),0,0,150);kp('ust',ic(kr(T2,926,298,1306,462)),1162,0,215);kp('kic',ic(kr(T2,700,326,898,436)),2256,0,150)
kp('kutu_on',dz(T5,[(532,1150),(1348,905),(1345,1085),(588,1312)],620,200),0,480,140);kp('kutu_yan',dz(T5,[(378,962),(532,1150),(588,1312),(400,1150)],300,200),624,480,140);kp('goz1',dz(T5,[(300,662),(1012,474),(1122,548),(362,752)],620,190),0,684,170);kp('goz2',dz(T5,[(388,828),(1100,640),(1212,704),(448,938)],620,190),624,684,170);kp('kapak',dz(T5,[(250,500),(1010,290),(1060,480),(300,650)],620,240),928,480-0,150)
kp('goz_on',dz(T5,[(365,752),(1122,550),(1126,610),(372,808)],620,60),0,878,140)
kp('orgu',cv2.resize(T5[660:900,1580:1930],(520,356),interpolation=cv2.INTER_CUBIC),1552,480,225);kp('orgu_ust',dz(T5,[(1560,370),(2140,310),(2250,470),(1580,580)],520,300),2076,480,225);kp('kayis',dz(T5,[(1838,330),(1882,330),(2040,960),(1980,980)],90,700),2600,480,190)
kp('buz_on',dz(T5,[(2540,400),(3350,590),(3290,1062),(2520,870)],640,400),2694,480,110);kp('buz_yan',dz(T5,[(3352,590),(3536,425),(3492,865),(3292,1062)],360,400),3338,480,110);kp('buz_ust',dz(T5,[(2790,180),(3530,320),(3350,555),(2545,350)],640,360),2694,884,110)
kp('bez',dz(T5,[(2112,1200),(2520,1000),(2912,1148),(2485,1412)],420,420),0,942,225);kp('kova',kr(T4,1096,500,1236,652),424,942,110);kp('mantar',kr(T3,110,184,212,216),830,942,215);kp('mantar2',kr(T3,372,184,600,216),1126,942,215);kp('kurek',cv2.rotate(ic(kr(T4,96,462,156,684)),cv2.ROTATE_90_CLOCKWISE),830,1040,190)
def duz(ad,c,i,a=190,s=.05,tah=0):
    t=np.float32(c[::-1])*(1+s*cv2.GaussianBlur(rg.normal(0,1,(110,110)).astype('f'),(0,0),6)[...,None]*8);t=t*(1+.12*cv2.GaussianBlur(rg.normal(0,1,(110,110)).astype('f'),(0,0),sigmaX=24,sigmaY=.8)[...,None]*8) if tah else t;x,y=0+(i%18)*114,1420+(i//18)*114;A[y:y+110,x:x+110,:3]=t.clip(0,255);A[y:y+110,x:x+110,3]=a;Y[ad]=(x,y,110,110)
for i,z in enumerate((('yesil',(92,104,68),150),('krem',(176,172,150),190),('tahta',(118,98,76),225,.06,1),('pas',(108,64,38),215),('celik',(156,160,162),80),('pirinc',(140,112,62),90),('koyu',(26,27,28),190),('bambu',(150,92,48),80,.05,1),('sargi',(60,34,26),160),('kirmizi',(176,34,28),70),('beyaz',(226,222,208),80),('ip',(150,126,92),230),('cam',(222,220,196),20),('deri',(92,52,32),190),('kursun',(74,78,82),110),('ic_pas',(74,66,48),190),('yosun',(66,72,44),200),('misina',(210,216,206),40))): duz(z[0],z[1],i,*z[2:])
cv2.imwrite(K+'T_BL_Takim.png',A);V=[];F=[];U=[]
def bol(ad,a,b,g=1.5): x,y,w,h=Y[ad];return((x+g+min(max(a,0),1)*(w-2*g))/NX,(y+g+min(max(b,0),1)*(h-2*g))/NY)
def q(P,u): b=len(V);V.extend([tuple(map(float,p)) for p in P]);F.append(tuple(range(b,b+len(P))));U.append(u)
D4=((0,1),(1,1),(1,0),(0,0));dq=lambda P,ad,u=D4:q(P,[bol(ad,*z) for z in u])
def kutu(c,s,ad,yuz={},yaw=0.,duzl=()):                                               # yüzler: 0 ön(-y) 1 sağ(+x) 2 arka 3 sol 4 üst 5 alt
    c=np.array(c,float);x,y,z=[v/2 for v in s];ca,sa=math.cos(yaw),math.sin(yaw);D=lambda a,b,e:(c[0]+a*ca-b*sa,c[1]+a*sa+b*ca,c[2]+e);C=[D(a,b,e) for e in(-z,z) for a,b in((-x,-y),(x,-y),(x,y),(-x,y))]
    for n_,f in enumerate(((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0))):
        if n_ not in duzl: dq([C[i] for i in f],yuz.get(n_,ad))
def boru(P,r,ad,n=8,r2=None):
    P=[np.array(p,float) for p in P];u=None;H=[]
    for i,p in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0)) if u is None else u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);rr=(r[i] if hasattr(r,'__len__') else r+(r2-r)*i/(len(P)-1) if r2 is not None else r);H.append([p+rr*(math.cos(a)*u+math.sin(a)*w) for a in np.linspace(0,2*math.pi,n,endpoint=False)])
    for i in range(len(P)-1):
        for j in range(n): e=(j+1)%n;q([H[i][j],H[i][e],H[i+1][e],H[i+1][j]],[bol(ad,a,b) for a,b in((i/(len(P)-1),j/n),(i/(len(P)-1),(j+1)/n),((i+1)/(len(P)-1),(j+1)/n),((i+1)/(len(P)-1),j/n))])
    q(H[0][::-1],[bol(ad,.5,.5)]*n);q(H[-1],[bol(ad,.5,.5)]*n)
def don(c,P,n=20,e=(0,0,1)):                                                          # döner cisim: (yükseklik, yarıçap, ad, v)
    e=np.array(e,float);u=np.cross(e,(1,0,0) if abs(e[0])<.9 else (0,1,0));u/=np.linalg.norm(u);w=np.cross(e,u);C=lambda h,r,j:np.array(c)+e*h+r*(math.cos(2*math.pi*j/n)*u+math.sin(2*math.pi*j/n)*w)
    for (h0,r0,a0,v0),(h1,r1,a1,v1) in zip(P,P[1:]):
        for j in range(n): x=lambda j:abs((2*j/n)%2-1);q([C(h0,r0,j),C(h0,r0,j+1),C(h1,r1,j+1),C(h1,r1,j)],[bol(a1,x(j),v0),bol(a1,x(j+1),v0),bol(a1,x(j+1),v1),bol(a1,x(j),v1)])
def isik(me,ad):                                                                       # pişmiş ışık köşe renginde: R gök payı, G yerden seken güneş, B yakın köşe
    from mathutils import Vector as Vc;from mathutils.bvhtree import BVHTree
    co=[v.co.copy() for v in me.vertices];fa=[tuple(p.vertices) for p in me.polygons]
    if ad=='SM_BL_Takim': b=len(co);co+=[Vc((x,y,0)) for x,y in((-900,-110),(150,-110),(150,110),(-900,110))];fa.append((b,b+1,b+2,b+3))
    T=BVHTree.FromPolygons(co,fa);N=96;gs=[(i+.5)/N for i in range(N)];ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER')
    for p in me.polygons:
        n=p.normal;u=n.orthogonal().normalized();w=n.cross(u)
        for li in p.loop_indices:
            q_=co[me.loops[li].vertex_index].lerp(p.center,.12)+n*.35;g=y=yk=0
            for i,h in enumerate(gs):
                a=2.399963*i;s_=math.sqrt(h);d=u*(s_*math.cos(a))+w*(s_*math.sin(a))+n*math.sqrt(1-h);t=T.ray_cast(q_,d,600)[3]
                if t is None: g+=d.z>0;y+=d.z<=0
                yk+=t is None or t>22
            ca.data[li].color_srgb=(math.sqrt(g/N),math.sqrt(y/N*(1 if ad=='SM_BL_Tekne' else .5)+ (0 if g else 0)),yk/N,1)
def yaz(ad,mat='BL_Takim',nor=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in v) for v in V],[],F);me.materials.append(bpy.data.materials.new(mat));l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for u in U for (a,b) in u for c in(a,1-b)]))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.02);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=.005);[setattr(x,'smooth',True) for x in b.faces];[setattr(x,'smooth',x.calc_face_angle(0)<.75) for x in b.edges];b.to_mesh(me);b.free()
    if ad in('SM_BL_Tekne','SM_BL_Takim'): isik(me,ad)
    o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons),[round(v/100,2) for v in o.dimensions]);V.clear();F.clear();U.clear()
# ================ tekne: 4,2 m; pafta 95 piksel = 1 m. +X burun, z = 0 su çizgisi (omurga -0,16)
M=95.;I=np.interp;SH=[(270,330),(300,333),(400,345),(520,354),(668,361)];OM=[(272,346),(280,372),(296,398),(325,419),(360,430),(420,433),(600,433),(652,429)];GE=[(930,2),(944,15),(960,28),(1000,49),(1040,63),(1080,72),(1150,78),(1200,78),(1302,71)]
sh=lambda p:float(I(p,*zip(*SH)));om=lambda p:float(I(p,*zip(*OM)));up=lambda p:930+(p-270)*(1302-930)/398.;ge=lambda p:float(I(up(p),*zip(*GE)))/M;Z=lambda y:(433-y)/M-.16;XX=lambda p:2.1-(p-268)/M
ps=[271,276,284,296,312,335,365,400,440,480,520,560,600,632,652];KS=[]
for p in ps:
    w=ge(p);zs,zk=Z(sh(p)),Z(om(p));wb=w*float(I(p,[271,300,360,652],[.25,.52,.76,.84]));zc=zk+.05+.10*float(I(p,[271,330,420],[1.,.5,.0]));KS.append([(0,zk),(wb*.5,zk+(zc-zk)*.45),(wb,zc),(wb+(w-wb)*.55,zc+(zs-zc)*.5),(w,zs)])
yu=lambda p,z:bol('yan',(p-266)/404,((433-(z+.16)*M)-324)/112);uu=lambda p,y:bol('ust',(up(p)-926)/380,(379+y*M-298)/164)
for i in range(len(ps)-1):
    for j in range(4):
        for s in(-1,1):
            a,b,c,d=[(XX(ps[i+e]),s*KS[i+e][j+f][0],KS[i+e][j+f][1]) for e,f in((0,0),(1,0),(1,1),(0,1))];uv=[yu(ps[i+e],KS[i+e][j+f][1]) for e,f in((0,0),(1,0),(1,1),(0,1))];q([a,b,c,d][::s],uv[::s])
            t=.012;A_,B_,C_,D_=[(XX(ps[i+e])-(.03 if ps[i+e]<290 else 0),s*max(KS[i+e][j+f][0]-t,0),KS[i+e][j+f][1]+t*(1 if j<2 else .4)) for e,f in((0,0),(1,0),(1,1),(0,1))];uv=[uu(ps[i+e],s*max(KS[i+e][j+f][0]-.02,0)) for e,f in((0,0),(1,0),(1,1),(0,1))];q([A_,B_,C_,D_][::-s],uv[::-s])
E_=KS[-1];xk=XX(652);P=[(xk-.06*(z-E_[0][1]),-y,z) for y,z in E_]+[(xk-.06*(z-E_[0][1]),y,z) for y,z in E_[1:][::-1]];P=[(xk,0,E_[0][1])]+[(xk-.10*(z-E_[0][1]),y,z) for y,z in E_[1:]]+[(xk-.10*(z-E_[0][1]),-y,z) for y,z in E_[1:][::-1]];ku_=lambda p:bol('kic',.5-p[1]*M/198,((433-(p[2]+.16)*M)-326)/110);q(P,[ku_(p) for p in P]);q([(x+.02,y*.98,z) for x,y,z in P][::-1],[bol('yesil',.5,.5)]*len(P))
for s in(-1,1): boru([(XX(p)+(.02 if p<275 else 0),s*KS[i][4][0],KS[i][4][1]+.006) for i,p in enumerate(ps)],.019,'krem',6);boru([(XX(p),s*(KS[i][3][0]+.012),KS[i][3][1]-.02) for i,p in enumerate(ps) if p>300],.014,'yesil',5);x=XX(522);boru([(x,s*(ge(522)+.01),Z(sh(522))),(x,s*(ge(522)+.01),Z(sh(522))+.07)],.012,'pas',6);boru([(x+.045*math.cos(a),s*(ge(522)+.01),Z(sh(522))+.115+.045*math.sin(a)) for a in np.linspace(-1.2-math.pi/2+.4,math.pi+1.0-.2,9)],.010,'pas',5)
boru([(XX(652)-.05,-E_[4][0],E_[4][1]+.004),(XX(652)-.05,E_[4][0],E_[4][1]+.004)],.019,'krem',6)
for u0,u1 in((995,1027),(1112,1144),(1227,1260)):                                       # üç oturak ve taban tahtaları resimden
    p0,p1=270+(u0-930)*398/372.,270+(u1-930)*398/372.;z=.17;ic_=lambda p:(lambda i:float(np.interp(z-.035,[q_[1] for q_ in KS[i]],[q_[0] for q_ in KS[i]])))(int(np.argmin([abs(p-v) for v in ps])));w=min(ic_(p0),ic_(p1),ic_(p0-20))-.03;P=[(XX(p0),-w,z),(XX(p1),-w,z),(XX(p1),w,z),(XX(p0),w,z)];q(P[::-1],[uu(p0,-w),uu(p1,-w),uu(p1,w),uu(p0,w)][::-1]);x0,x1=XX(p0),XX(p1)
    for a,b in(((x0,-w),(x0,w)),((x1,w),(x1,-w))): dq([(*b,z-.035),(*a,z-.035),(*a,z),(*b,z)],'tahta');dq([(*a,z-.035),(*b,z-.035),(*b,z),(*a,z)],'tahta')
pa,pb=430,640;w=.40;P=[(XX(pa),-w,-.085),(XX(pb),-w,-.085),(XX(pb),w,-.085),(XX(pa),w,-.085)];q(P[::-1],[uu(pa,-w),uu(pb,-w),uu(pb,w),uu(pa,w)][::-1])
boru([(2.10+.035*math.cos(a),.0,.80+.045*math.sin(a)-.10) for a in np.linspace(0,2*math.pi,13)],.007,'celik',5)
for s,yw in((-1,.10),(1,-.07)):                                                         # kürekler teknenin içinde
    a=np.array((-1.45,s*.34,.215));b=np.array((.95,s*(.34+yw),.225));d=(b-a)/np.linalg.norm(b-a);boru([a,a+d*.25,a+d*.27,b-d*.55],[.019,.019,.023,.021],'tahta',8);boru([a+d*.62,a+d*.76],.026,'deri',8);n_=np.array((-d[1],d[0],0));P=[b-d*.58-n_*.022,b-d*.40-n_*.062,b+d*.05-n_*.074,b+d*.05+n_*.074,b-d*.40+n_*.062,b-d*.58+n_*.022];uv=[bol('kurek',*z) for z in((0,.42),(.3,.05),(1,0),(1,1),(.3,.95),(0,.58))];q([tuple(p+(0,0,.012)) for p in P],uv);q([tuple(p-(0,0,.008)) for p in P][::-1],uv[::-1])
yaz('SM_BL_Tekne')
# ================ iskeledeki takım; sıfır: iskele üstü, sandalyenin göz hizasının altı. +X göle, +Y sola
def tk(c,yaw,f):                                                                         # parçayı yerinde kur, sonra çevir
    n0=len(V);f();ca,sa=math.cos(yaw),math.sin(yaw);V[n0:]=[(c[0]+x*ca-y*sa,c[1]+x*sa+y*ca,c[2]+z) for x,y,z in V[n0:]]
def takimkutusu():                                                                       # 42 x 20 x 19 cm; kapak arkaya açık, iki göz basamak basamak
    a,b,h=.21,.10,.11;kutu((0,0,h/2),(2*a,2*b,h),'kutu_on',{1:'kutu_yan',3:'kutu_yan',5:'pas'},duzl=(4,));t=.004;[dq(P,'ic_pas') for P in([(-a+t,-b+t,h),(-a+t,b-t,h),(-a+t,b-t,.004),(-a+t,-b+t,.004)],[(a-t,b-t,h),(a-t,-b+t,h),(a-t,-b+t,.004),(a-t,b-t,.004)],[(-a+t,b-t,h),(a-t,b-t,h),(a-t,b-t,.004),(-a+t,b-t,.004)],[(a-t,-b+t,h),(-a+t,-b+t,h),(-a+t,-b+t,.004),(a-t,-b+t,.004)],[(-a+t,-b+t,.004),(a-t,-b+t,.004),(a-t,b-t,.004),(-a+t,b-t,.004)])]
    for y,z,ad in((.035,.155,'goz2'),(.105,.205,'goz1')): kutu((0,y,z),(2*a-.01,.085,.032),'goz_on',{4:ad,1:'yesil',3:'yesil',2:'yesil',5:'yesil'})
    P=[(-a,b,.115),(a,b,.115),(a,b+.075,.325),(-a,b+.075,.325)];dq(P,'kapak');dq([(x,y+.05,z+.01) for x,y,z in P][::-1],'yesil');[dq(Q if s<0 else Q[::-1],'yesil') for s,Q in((s,[(s*a,b,.115),(s*a,b+.075,.325),(s*a,b+.125,.335),(s*a,b+.05,.125)]) for s in(-1,1))];dq([(-a,b+.075,.325),(a,b+.075,.325),(a,b+.125,.335),(-a,b+.125,.335)],'yesil')
    for s in(-1,1): boru([(s*(a-.004),-.03,.08),(s*(a-.004),.10,.20)],.004,'celik',4)
    kutu((0,-b-.006,.092),(.035,.012,.045),'celik')
def sepet():                                                                             # 34 x 21 x 22 cm; arkası düz, önü karınlı
    n=22;f=lambda t,s:(.17*s*math.cos(t),-.115*s*max(math.sin(t),-.55 if math.sin(t)<0 else 9e9) if 0 else (-.13*s*math.sin(t) if math.sin(t)>0 else -.06*s*math.sin(t)*1.0))
    H=[(0,.80),(.05,.98),(.12,1.0),(.19,.92)]
    for (z0,s0),(z1,s1) in zip(H,H[1:]):
        for j in range(n): t0,t1=2*math.pi*j/n,2*math.pi*(j+1)/n;P=[(*f(t0,s0),z0),(*f(t1,s0),z0),(*f(t1,s1),z1),(*f(t0,s1),z1)][::-1];u=lambda t:(t/(2*math.pi)*2)%1.0;a=(j%(n//2))/(n//2);b=a+2/n;q(P,[bol('orgu',b*0+a,1-z1/.2),bol('orgu',b,1-z1/.2),bol('orgu',b,1-z0/.2),bol('orgu',a,1-z0/.2)])
    P=[(*f(2*math.pi*j/n,.96),.195) for j in range(n)];q(P[::-1],[bol('orgu_ust',.5+p[0]/.34,.5-p[1]/.24) for p in P][::-1]);boru([(p[0],p[1],.192) for p in P+[P[0]]],.009,'ip',5)
    dq([(-.022,-.136,.02),(.022,-.136,.02),(.022,-.127,.20),(-.022,-.127,.20)],'kayis',((0,1),(1,1),(1,.35),(0,.35)));dq([(-.022,-.130,.203),(.022,-.130,.203),(.022,.06,.203),(-.022,.06,.203)],'kayis',((0,.35),(1,.35),(1,0),(0,0)));kutu((0,-.142,.10),(.05,.010,.04),'pirinc');boru([(-.09,.045,.20),(-.07,.05,.27),(0,.05,.295),(.07,.05,.27),(.09,.045,.20)],.007,'deri',5)
def buzluk(): kutu((0,0,.19),(.56,.33,.38),'buz_on',{1:'buz_yan',3:'buz_yan',2:'buz_on',4:'buz_ust',5:'koyu'});[boru([(s*.284,-.05,.27),(s*.305,-.05,.25),(s*.305,.05,.25),(s*.284,.05,.27)],.006,'celik',5) for s in(-1,1)]
def yemkovasi(): don((0,0,0),[(0,0,'celik',1),(0,.105,'kova',1),(.02,.112,'kova',.92),(.20,.122,'kova',.12),(.215,.130,'kova',.05),(.22,.10,'celik',.5),(.223,0,'celik',.5)],22);boru([(-.125,0,.205),(-.115,.07,.26),(-.05,.13,.28),(.05,.13,.28),(.115,.07,.26),(.125,0,.205)],.0035,'celik',5);boru([(-.045,.13,.281),(.045,.13,.281)],.010,'tahta',7)
def tabure():
    for i in range(5): f=lambda t:.42-.035*math.sin(math.pi*t);x0,x1=[-.17+.34*(i+e)/5 for e in(0,1)];dq([(x0,-.17,f(i/5)),(x1,-.17,f((i+1)/5)),(x1,.17,f((i+1)/5)),(x0,.17,f(i/5))],'bez',((i/5,1),((i+1)/5,1),((i+1)/5,0),(i/5,0)))
    for s in(-1,1): boru([(s*.17,-.19,.42),(s*.17,.19,.42)],.011,'celik',7);[boru([(s*.17,y,.42),(-s*.19,y,.012)],.0105,'celik',7) for y in(-.18-.012*s,.18+.012*s)];boru([(-s*.12,-.19,.09),(-s*.12,.19,.09)],.009,'celik',6);[boru([(-s*.186,y,.022),(-s*.194,y,.0)],.016,'koyu',7) for y in(-.18-.012*s,.18+.012*s)]
def fener():
    don((0,0,0),[(0,0,'pirinc',1),(0,.085,'yesil',.5),(.05,.085,'yesil',.5),(.085,.055,'pirinc',.5),(.10,.035,'pirinc',.5),(.125,.042,'pirinc',.5)],18);don((0,0,0),[(.125,.036,'cam',.5),(.16,.052,'cam',.5),(.20,.046,'cam',.5),(.225,.034,'cam',.5)],16);don((0,0,0),[(.225,.05,'pirinc',.5),(.27,.052,'pirinc',.5),(.275,.03,'pirinc',.5),(.29,.058,'pirinc',.5),(.315,.02,'pirinc',.5),(.32,0,'pirinc',.5)],18)
    for s in(-1,1): boru([(s*.05,0,.265),(s*.088,0,.25),(s*.092,0,.13),(s*.05,0,.09)],.010,'pirinc',6)
    boru([(-.09,0,.25),(-.11,0,.34),(-.05,0,.42),(.05,0,.42),(.11,0,.34),(.09,0,.25)],.0028,'celik',4)
def yaslanan():                                                                          # koç boynuzuna yaslanan ikinci olta
    boru([(0,0,0),(.10,.02,.32)],.014,'mantar',8);boru([(.10,.02,.32),(.62,.12,1.95)],.0062,'bambu',6,.0022);[boru([(.10+.52*t,.02+.10*t,.32+1.63*t),(.10+.52*t,.02+.10*t,.35+1.63*t)],.0078,'sargi',6) for t in(.02,.3,.6,.85)];don((.07,-.03,.20),[(-.022,0,'celik',.5),(-.022,.032,'celik',.5),(-.016,.034,'celik',.5),(-.014,.022,'misina',.5),(.014,.022,'misina',.5),(.016,.034,'celik',.5),(.022,.032,'celik',.5),(.022,0,'celik',.5)],14,(0,1,0))
def kepce():
    H=[(-.12*math.cos(a)+.0,.16*math.sin(a),.01) for a in np.linspace(0,2*math.pi,21)];boru(H,.009,'tahta',6);boru([(.12,0,.012),(.44,0,.014)],[.014,.017],'tahta',7)
    for i in range(1,8): t=-.12+.03*i;w=.16*math.sqrt(max(1-(t/.12)**2,0));boru([(t,-w,.01),(t*.7,0,-.0),(t,w,.01)],.0012,'ip',3);y=-.16+.04*i;v=.12*math.sqrt(max(1-(y/.16)**2,0));boru([(-v,y,.01),(0,y*.7,.002),(v,y,.01)],.0012,'ip',3)
tk((-.15,-.67,0),.35,takimkutusu);tk((-.78,.74,0),-.3,sepet);tk((-1.95,.70,0),-1.45,buzluk);tk((-1.38,.76,0),0,yemkovasi);tk((-3.05,.66,0),.5,tabure);tk((.03,.94,0),.4,fener);tk((-3.55,.80,.0),.2,yaslanan);tk((-2.50,.80,0),1.9,kepce)
boru([(-1.05-.02*t,-.87-1.38*t,.09-.10*t-.22*math.sin(math.pi*t)) for t in np.linspace(0,1,12)],.0085,'ip',6)      # teknenin halatı
yaz('SM_BL_Takim')
# ================ eldeki olta: sap ortası sıfır, +X uca doğru; bükülme malzemede (uv2 yok: x uzunluğu yerel konumdan)
don((0,0,0),[(-.20,0,'mantar',.5),(-.20,.0135,'mantar',.5),(-.10,.0145,'mantar',.5),(-.05,.0125,'mantar',.5)],12,(1,0,0));don((0,0,0),[(-.05,.0105,'pirinc',.5),(.05,.0105,'pirinc',.5),(.052,.013,'pirinc',.5),(.062,.013,'pirinc',.5)],12,(1,0,0));don((0,0,0),[(.062,.0135,'mantar2',.5),(.13,.0145,'mantar2',.5),(.23,.0115,'mantar2',.5),(.24,.006,'sargi',.5)],12,(1,0,0))
n=26;xs=[.24+(2.05-.24)*(i/n) for i in range(n+1)];boru([(x,0,0) for x in xs],[.0050-.0040*(i/n) for i in range(n+1)],'bambu',6)
for i,x in enumerate((.62,.98,1.30,1.58,1.82,2.045)):
    r=.0048-.0036*((x-.24)/1.81);boru([(x-.014,0,0),(x+.014,0,0)],r+.0009,'sargi',6);rh=.0085-.0009*i;boru([(x,0,-r-rh+rh*math.cos(a)) if 0 else (x,rh*math.sin(a),-r-rh+rh*math.cos(a)) for a in np.linspace(0,2*math.pi,9)],.0007,'celik',4)
kutu((0,0,-.035),(.012,.010,.05),'celik');kutu((0,0,-.0125),(.10,.012,.004),'celik');don((-.012,0,-.075),[(0,0,'celik',.5),(0,.020,'celik',.5),(.03,.024,'celik',.5),(.034,.030,'celik',.5),(.040,.030,'celik',.5),(.043,.021,'misina',.5),(.062,.021,'misina',.5),(.064,.029,'celik',.5),(.069,.028,'celik',.5),(.074,.010,'celik',.5),(.078,0,'celik',.5)],18,(1,0,0));kutu((-.022,.014,-.072),(.036,.030,.036),'celik');boru([(.03,-.036*math.cos(a),-.075+.036*math.sin(a)) for a in np.linspace(-.3,math.pi+.3,12)],.0012,'celik',4);yaz('SM_BL_Olta')
boru([(0,0,0),(0,.022,0),(0,.026,-.004),(0,.030,-.050)],.0032,'celik',6);boru([(0,.028,-.050),(0,.062,-.050)],[.0075,.0085],'koyu',9);yaz('SM_BL_Kol')
P=[(.022*math.sin(a),-.022*math.cos(a)) for a in np.linspace(0,math.pi,11)];don((0,0,0),[(z,r,'kirmizi' if z>.001 else 'beyaz',.5) for r,z in P],16);don((0,0,0),[(.020,.004,'pirinc',.5),(.031,.003,'pirinc',.5),(.031,0,'pirinc',.5)],8);don((0,0,0),[(-.031,0,'pirinc',.5),(-.031,.003,'pirinc',.5),(-.020,.004,'pirinc',.5)],8);yaz('SM_BL_Samandira')
# ================ balıklar: resmin siluetinden dolgun gövde; yüzgeçler incelir. Baş +X
NB=2048;AB=np.zeros((NB,NB,4),'f');KU=[(96,58,650,292,.46),(790,48,1202,296,.21),(86,312,664,528,.55),(718,312,1276,540,.72)]      # son sayı: boy, metre
for i,(x0,y0,x1,y1,L) in enumerate(KU):
    t=kr(T6,x0,y0,x1,y1);b=cv2.GaussianBlur(t,(0,0),1.);fo=((b.max(2)-b.min(2)<12)&(b.mean(2)>150)).astype('uint8');fo=cv2.morphologyEx(fo,cv2.MORPH_OPEN,np.ones((5,5),'uint8'));n_,lb,st,_=cv2.connectedComponentsWithStats(1-fo);m=(lb==1+int(np.argmax(st[1:,4]))).astype('uint8');m=np.pad(m,40);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))[40:-40,40:-40].copy();cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(m,cs,-1,1,-1);m0=m.copy();m=cv2.erode(m,np.ones((3,3),'uint8'))
    t2=t.copy();_,l2=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(m==1);z=np.zeros(l2.max()+1,int);z[l2[yy,xx]]=np.arange(len(yy));j=z[l2];t2=t[yy[j],xx[j]];w=1000;h=int(t.shape[0]*w/t.shape[1]);ox,oy=(i%2)*1010,(i//2)*700
    AB[oy:oy+h,ox:ox+w,:3]=cv2.resize(t2,(w,h),interpolation=cv2.INTER_AREA);AB[oy:oy+h,ox:ox+w,3]=cv2.resize(cv2.GaussianBlur(m.astype('f'),(0,0),1.2),(w,h),interpolation=cv2.INTER_AREA)*255;H,W=m.shape;sx=L/W
    # gövde: yüzgeçler açma işlemiyle ayrılır
    kn=int(H*.30)|1;go=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kn,kn)));nc=30;nr=12;bx=[int(W*(.004+.992*c/nc)) for c in range(nc+1)];S=[]
    for c in bx:
        c=min(c,W-1);o=np.where(m[:,max(c-2,0):c+3].any(1))[0];g=np.where(go[:,max(c-2,0):c+3].any(1))[0];a0,a1=(o.min(),o.max()) if len(o) else (H/2,H/2);g0,g1=(g.min(),g.max()) if len(g)>6 else ((a0+a1)/2-1,(a0+a1)/2+1);S.append((a0-3,a1+3,g0,g1))
    S=np.float32(S);S[:,2]=np.convolve(np.pad(S[:,2],2,'edge'),np.ones(5)/5,'valid');S[:,3]=np.convolve(np.pad(S[:,3],2,'edge'),np.ones(5)/5,'valid')
    def nk(c,r,s):
        a0,a1,g0,g1=S[c];y=a0+(a1-a0)*r/nr;mz=(g0+g1)/2;hh=max((g1-g0)/2,1);d=abs(y-mz)/hh;u_=c/nc;kal=hh*.52*(1-.55*max(u_-.55,0)/.45)*math.sqrt(max(1-min(d,1)**2,0));kal=max(kal,.9)*(0 if r in(0,nr) else 1);return((.5-bx[c]/W)*L,s*kal*sx,(H/2-y)*sx),((ox+2+bx[c]/W*(w-4))/NB,(oy+2+y/H*(h-4))/NB)
    for s in(-1,1):
        for c in range(nc):
            for r in range(nr): Q=[nk(c,r,s),nk(c,r+1,s),nk(c+1,r+1,s),nk(c+1,r,s)];Q=Q if s<0 else Q[::-1];q([p for p,_ in Q],[u for _,u in Q])
    yaz('SM_BL_Balik%d'%i,'BL_Balik')
cv2.imwrite(K+'T_BL_Balik.png',AB.clip(0,255).astype('uint8'))
