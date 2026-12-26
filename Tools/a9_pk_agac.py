# HALCYON PARK ağaçları: canlı meşe (dalları gerçek, yaprak demetleri ve kabuğu sahibin resminden, üstünde İspanyol yosunu), çınar, ortanca, eğrelti. -> Paket/Kasaba/SM_PK_{Mese0,Mese1,Cinar,Ortanca,Egrelti}.fbx + T_PK_Bitki.png.  python3 Tools/a9_pk_agac.py [bak]
# Resim: Paketler_2612/park/asil/4k/03. UV1.x = rüzgârda sallanma (0 gövde, 1 uç), UV1.y = evre.
import bpy,math,sys,numpy as np,cv2
from mathutils import Vector
R='/home/claude/aether9/Kaynak_Varliklar/';K=R+'Paket/Kasaba/';I=cv2.imread(R+'Paketler_2612/park/asil/4k/03_deep_city_park_trees_foliage_kit_4k.png').astype('f');N=2048;A=np.zeros((N,N,4),'f');Y={};rg=np.random.default_rng(19)
def mask(t,ic=0.):                                                               # gri zemin ve yaprak arası boşluk saydam
    s=t.max(2)-t.min(2);l=t.mean(2);gr=(t[...,1]-np.maximum(t[...,0],t[...,2]*.94));m=np.clip((gr-3)/9,0,1);m=np.maximum(m,np.clip((92-l)/14,0,1)*(ic<=0));m*=np.clip((l-(20+ic))/12,0,1) if ic>0 else 1.;return cv2.GaussianBlur(m,(0,0),.7)
def tas(t,m):                                                                    # kenardaki gri bulaşmasın: renk içten dışa taşınır
    b=(m<.75).astype('uint8');_,lb=cv2.distanceTransformWithLabels(b,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(b==0);k=np.zeros(lb.max()+1,int);k[lb[yy,xx]]=np.arange(len(yy));i=k[lb];return t[yy[i],xx[i]]
def koy(ad,u0,v0,u1,v1,x,y,w,h,ic=0.,oval=0.,par=1.):
    t=I[v0:v1,u0:u1].copy();m=mask(t,ic);t=tas(t,m)
    if oval:
        yy,xx=np.mgrid[0:t.shape[0],0:t.shape[1]].astype('f');r=np.hypot((xx/t.shape[1]-.5)*2,(yy/t.shape[0]-.5)*2);n=cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(40,40)).astype('f'),(0,0),1.3),(t.shape[1],t.shape[0]),interpolation=cv2.INTER_CUBIC);m=m*np.clip((oval+.42*n/n.std()*.35-r)*9,0,1)
    A[y:y+h,x:x+w,:3]=cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA)*par;A[y:y+h,x:x+w,3]=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)*255;Y[ad]=(x,y,w,h)
# meşe demetleri: tepenin kenarından (biçimi hazır) ve içinden (oval kesim)
for i,(u,v) in enumerate(((150,640),(270,480),(430,430),(700,420),(960,500),(1090,640),(1080,860),(330,760),(560,640),(800,700),(700,900),(420,960))): koy('m%d'%i,u,v,u+330,v+330,(i%6)*338,(i//6)*338,330,330,ic=14,oval=.92,par=1.02)
for i,(u,v) in enumerate(((1300,500),(1500,230),(1740,420),(1400,820),(1760,800),(1540,960))): koy('c%d'%i,u,v,u+330,v+330,i*338,676,330,330,ic=10,oval=.92)
koy('ortanca',1160,1585,1690,2010,0,1014,520,510);koy('egrelti',2090,1790,2650,2035,524,1014,440,300);koy('ot',2720,1790,3245,2015,968,1014,430,310);koy('kutucali',735,1630,1165,2000,1402,1014,430,370)
def kabuk(ad,u0,v0,u1,v1,x,y,w,h):
    t=I[v0:v1,u0:u1].copy();t=t/np.maximum(cv2.GaussianBlur(t,(0,0),28),1)*t.mean((0,1));t=np.hstack([t,t[:,::-1]]);t=np.vstack([t,t[::-1]]);t=np.vstack([t]*2);A[y:y+h,x:x+w,:3]=cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA);A[y:y+h,x:x+w,3]=255;Y[ad]=(x,y,w,h)
kabuk('kabuk',655,1360,770,1500,0,1532,512,512);kabuk('kabukc',1648,1215,1702,1500,516,1532,128,512)
# İspanyol yosunu: gri yeşil, saç gibi sarkan teller (çizim)
for i in range(3):
    im=np.zeros((500,150),'uint8')
    for _ in range(150):
        x=75+rg.normal(0,26);P=[];L=rg.uniform(.35,1.)*(1-abs(x-75)/110)
        for k in range(14): x+=rg.normal(0,3.2);P.append((x*8,k/13*L*490*8))
        cv2.polylines(im,[np.int32(P)],False,int(rg.uniform(120,255)),1,cv2.LINE_AA,3)
    x0=776+i*154;l=cv2.GaussianBlur(im.astype('f'),(0,0),.8);A[1532:2032,x0:x0+150,:3]=np.float32((112,128,122))*(.62+.5*np.clip(l/200,0,1))[...,None];A[1532:2032,x0:x0+150,3]=np.clip(l*2.6,0,255);Y['y%d'%i]=(x0,1532,150,500)
A[1532:1692,1250:1410]=(60,84,70,255);Y['duz']=(1250,1532,160,160)
cv2.imwrite(K+'T_PK_Bitki.png',A.clip(0,255).astype('uint8'))
def bol(ad,a,b): x,y,w,h=Y[ad];return((x+2+a*(w-4))/N,1-(y+2+b*(h-4))/N)
V=[];F=[];U0=[];U1=[];NR=[]
def yuz(P,uv,sal,ev,nr): b=len(V);V.extend([tuple(p) for p in P]);F.append(tuple(range(b,b+len(P))));U0.append(uv);U1.append([(s,ev) for s in sal]);NR.extend([tuple(q) for q in nr])
def dal(P,RR,ad,n,sal,vb=0.):                                                     # P noktalar, RR yarıçaplar
    P=[np.array(p,float) for p in P];H=[];u=None;L=vb
    for i,p in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,(0,1.,.13)) if u is None else u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);L+=0 if i==0 else np.linalg.norm(p-P[i-1]);H.append([(p+RR[i]*(math.cos(a)*u+math.sin(a)*w),math.cos(a)*u+math.sin(a)*w) for a in np.linspace(0,2*math.pi,n,endpoint=False)]+[L])
    for i in range(len(P)-1):
        for j in range(n):
            k=(j+1)%n;q=[H[i][j],H[i][k],H[i+1][k],H[i+1][j]];c=max(1,round(RR[0]*2*math.pi/1.1));va,vb_=H[i][n]/2.2,H[i+1][n]/2.2;o=math.floor(va);yuz([x[0] for x in q],[bol(ad,(j/n*c)%1 if c==1 else (j%(n//c))/(n//c),min(va-o,1)),bol(ad,(j+1)/n if c==1 else ((j%(n//c))+1)/(n//c),min(va-o,1)),bol(ad,(j+1)/n if c==1 else ((j%(n//c))+1)/(n//c),min(vb_-o,1)),bol(ad,j/n if c==1 else (j%(n//c))/(n//c),min(vb_-o,1))],[sal[i],sal[i],sal[i+1],sal[i+1]],.3,[x[1] for x in q])
def kart(c,s,ad,ev,sal,mer,r,yat=None):                                          # yaprak demeti: normali tacın dışına bakar, ışık yumuşak döner
    d=np.array(yat if yat is not None else r.normal(0,1,3));d/=np.linalg.norm(d);u=np.cross(d,r.normal(0,1,3));u/=np.linalg.norm(u);w=np.cross(d,u);c=np.array(c);q=[c+s*(a*u+b*w) for a,b in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))];n=c-mer;n=n/np.linalg.norm(n);yuz(q,[bol(ad,0,1),bol(ad,1,1),bol(ad,1,0),bol(ad,0,0)],[sal]*4,ev,[n]*4)
def yosun(p,b,r):
    a=r.random()*3.1;w=.17*b+.10;u=np.array((math.cos(a),math.sin(a),0))
    for k in range(2): u2=u if k==0 else np.array((-u[1],u[0],0));q=[np.array(p)-u2*w-(0,0,b),np.array(p)+u2*w-(0,0,b),np.array(p)+u2*w,np.array(p)-u2*w];yuz(q,[bol('y%d'%(int(r.integers(3))),*z) for z in((0,1),(1,1),(1,0),(0,0))],[.9,.9,.1,.1],r.random(),[(u2[1],-u2[0],.3)]*4)
def mese(toh,boy,en):
    r=np.random.default_rng(toh);UC=[];mer=np.array((0,0,boy*.52));tp=boy*.21;eg=r.normal(0,.25,2)
    g=[(0,0,-.15),(0,0,.12),(eg[0]*.1,eg[1]*.1,.5),(eg[0]*.3,eg[1]*.3,1.2),(eg[0]*.7,eg[1]*.7,tp)];rk=boy*.052;dal(g,[rk*1.9,rk*1.55,rk*1.18,rk*1.0,rk*1.02],'kabuk',14,[0]*5)
    def buyu(p,y,L,ra,kat,s0):
        p=np.array(p,float);y=np.array(y,float);y/=np.linalg.norm(y);n=5;P=[p];RR=[ra];q=p.copy();yy=y.copy()
        for i in range(n):
            yy=yy+r.normal(0,.16,3)+(0,0,-.03 if kat<2 else .05);h=np.hypot(q[0],q[1]);yy[2]+= .22 if q[2]<boy*.24 else (-.12 if q[2]>boy*.86 else 0);yy/=np.linalg.norm(yy);q=q+yy*L/n;P.append(q.copy());RR.append(ra*(1-.60*(i+1)/n))
        dal(P,RR,'kabuk',max(4,[10,7,5,4][kat]),[s0+.12*kat*i/n for i in range(n+1)])
        if kat>=1 and r.random()<.62: yosun(P[int(r.integers(2,5))]-(0,0,RR[3]),r.uniform(.5,1.7),r)
        if kat>=2: UC.extend([(P[k],kat) for k in(3,5)])
        if kat<3:
            m=[4,3,3][kat]
            for j in range(m):
                k=[5,3,4,2][j%4];ks=np.cross(yy,r.normal(0,1,3));ks/=np.linalg.norm(ks);buyu(P[k],yy*.75+ks*r.uniform(.55,.95)+(0,0,.10),L*r.uniform(.56,.74),RR[k]*.80,kat+1,s0+.1*(kat+1))
    m=6;a0=r.random()*6
    for i in range(m): a=a0+2*math.pi*i/m+r.normal(0,.2);e=r.uniform(.30,.62) if i%3 else 1.5;buyu(np.array(g[-1])-(0,0,.25*(i%2)),(math.cos(a),math.sin(a),e),en*.27*r.uniform(.85,1.12)*(1 if i%3 else .8),rk*(.60 if i%3 else .66),0,.03)
    for c,kat in UC:
        for _ in range(2): kart(c+r.normal(0,.30,3),r.uniform(1.25,1.9),'m%d'%int(r.integers(12)),r.random(),.75,mer,r)
    return len(UC)
def cinar(toh,boy):
    r=np.random.default_rng(toh);mer=np.array((0,0,boy*.55));g=[(0,0,-.1),(0,0,.3)]+[(r.normal(0,.05)*k,r.normal(0,.05)*k,boy*.12*k) for k in range(1,8)];rk=boy*.020;dal(g,[rk*1.6,rk*1.15]+[rk*(1-.115*k) for k in range(1,8)],'kabukc',9,[.02*k for k in range(9)])
    for i in range(46):
        z=boy*(.26+.68*i/45);R_=boy*.27*math.sin(math.pi*min(1,.18+.86*(1-(z/boy-.26)/.72)))**.8;a=i*2.4;p=np.array((0,0,z));d=np.array((math.cos(a),math.sin(a),.45));L=max(R_,.5);P=[p+d*L*k/3+(0,0,-.05*L*k*k/9) for k in range(4)];dal(P,[rk*.34,rk*.24,rk*.15,.012],'kabukc',4,[.1,.2,.35,.5])
        for k in(1.5,2.3,3.): kart(p+d*L*k/3+r.normal(0,.22,3),r.uniform(1.2,1.7),'c%d'%int(r.integers(6)),r.random(),.7,mer,r)
def cali(ad,b,n,yk): 
    r=np.random.default_rng(5);x,y,w,h=Y[ad]
    for i in range(n): a=math.pi*i/n+.2;u=np.array((math.cos(a),math.sin(a),0))*b*w/h/2;q=[-u,u,u+(0,0,b),-u+(0,0,b)];q=[np.array(v)-(0,0,yk) for v in q];yuz(q,[bol(ad,*z) for z in((0,1),(1,1),(1,0),(0,0))],[0,0,.35,.35],i*.31,[(0,0,1)]*4)
def yaz(ad):
    me=bpy.data.meshes.new(ad);me.from_pydata([tuple(float(c)*100 for c in v) for v in V],[],F);l0,l1=me.uv_layers.new(name='UV0'),me.uv_layers.new(name='UV1')
    for p,a,b in zip(me.polygons,U0,U1):
        for i,q,z in zip(p.loop_indices,a,b): l0.data[i].uv=q;l1.data[i].uv=z
        p.use_smooth=True
    me.materials.append(bpy.data.materials.new('PK_Bitki'));me.normals_split_custom_set_from_vertices([Vector(n).normalized() for n in NR]);o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(f)-2 for f in F),flush=True);[q.clear() for q in(V,F,U0,U1,NR)];return o
bpy.ops.wm.read_factory_settings(use_empty=True);O=[]
print(mese(7,11.5,17));O.append(yaz('SM_PK_Mese0'));print(mese(23,9.5,14));O.append(yaz('SM_PK_Mese1'));cinar(3,13.);O.append(yaz('SM_PK_Cinar'))
for ad,n,b in(('ortanca','Ortanca',1.15),('egrelti','Egrelti',.62),('kutucali','Kutucali',1.0),('ot','Ot',.55)): cali(ad,b,3,.03);O.append(yaz('SM_PK_'+n))
if 'bak' in sys.argv:
    sc=bpy.context.scene;im=bpy.data.images.load(K+'T_PK_Bitki.png');m=bpy.data.materials.new('b');m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.35;t.links.new(x.outputs[1],g.inputs[0]);t.links.new(g.outputs[0],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.9;p.inputs['Specular IOR Level'].default_value=.1
    for o,q in zip(O,((0,0),(20,6),(-13,8),(4,-9),(6,-9),(8,-9),(10,-9))): o.scale=(.01,)*3;o.location=(*q,0);o.data.materials.clear();o.data.materials.append(m)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.76,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9;l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=4.;l.rotation_euler=(.7,.3,-.4);sc.collection.objects.link(l);gz=bpy.data.meshes.new('z');gz.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.07,.13,.03,1);gz.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',gz))
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.cycles.transparent_max_bounces=24;sc.render.resolution_x=1100;sc.render.resolution_y=620;sc.render.image_settings.file_format='JPEG'
    c.angle=math.radians(72);q.location=(5,-21,1.7);q.rotation_euler=(Vector((3,0,5.2))-q.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/pk0.jpg';bpy.ops.render.render(write_still=True)
