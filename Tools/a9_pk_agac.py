# HALCYON PARK ağaçları: canlı meşe (dalları gerçek, yaprak demetleri ve kabuğu sahibin resminden, üstünde İspanyol yosunu), çınar, ortanca, eğrelti. -> Paket/Kasaba/SM_KB_{Mese0,Mese1,Cinar,Ortanca,Egrelti}.fbx + T_KB_Bitki.png.  python3 Tools/a9_pk_agac.py [bak]
# Resim: Paketler_2612/park/asil/4k/03. UV1.x = rüzgârda sallanma (0 gövde, 1 uç), UV1.y = evre.
import bpy,math,sys,numpy as np,cv2
from mathutils import Vector
R='/home/claude/aether9/Kaynak_Varliklar/';K=R+'Paket/Kasaba/';I=cv2.imread(R+'Paketler_2612/park/asil/4k/03_deep_city_park_trees_foliage_kit_4k.png').astype('f');N=2048;A=np.zeros((N,N,4),'f');Y={};rg=np.random.default_rng(19)
def mask(t,ic=0.):                                                               # gri zemin ve yaprak arası boşluk saydam
    s=t.max(2)-t.min(2);l=t.mean(2);gr=(t[...,1]-np.maximum(t[...,0],t[...,2]*.94));m=np.clip((gr-(3 if ic>0 else 12))/9,0,1);m=np.maximum(m,np.clip((78-l)/14,0,1)*(gr>2)*(ic<=0));m*=np.clip((l-(20+ic))/12,0,1) if ic>0 else 1.;return cv2.GaussianBlur(m,(0,0),.7)
def tas(t,m):                                                                    # kenardaki gri bulaşmasın: renk içten dışa taşınır
    b=(m<.75).astype('uint8');_,lb=cv2.distanceTransformWithLabels(b,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yy,xx=np.where(b==0);k=np.zeros(lb.max()+1,int);k[lb[yy,xx]]=np.arange(len(yy));i=k[lb];return t[yy[i],xx[i]]
def koy(ad,u0,v0,u1,v1,x,y,w,h,ic=0.,oval=0.,par=1.):
    t=I[v0:v1,u0:u1].copy();m=mask(t,ic);t=tas(t,m)
    if oval:
        yy,xx=np.mgrid[0:t.shape[0],0:t.shape[1]].astype('f');r=np.hypot((xx/t.shape[1]-.5)*2,(yy/t.shape[0]-.5)*2);n=cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(40,40)).astype('f'),(0,0),1.3),(t.shape[1],t.shape[0]),interpolation=cv2.INTER_CUBIC);m=m*np.clip((oval+.42*n/n.std()*.35-r)*9,0,1)
    A[y:y+h,x:x+w,:3]=cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA)*par;A[y:y+h,x:x+w,3]=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)*255;Y[ad]=(x,y,w,h)
# yaprak demetleri tek tek çizilir (0,9 m = 500 piksel): canlı meşenin küçük, deri gibi, kenarı hafif kıvrık yaprağı; çınarın geniş ve dilimli yaprağı. Işık yukarı sağdan; alttaki yapraklar koyudur.
def demet(ad,x,y,S,toh,cins):
    r=np.random.default_rng(toh);Q=3;T=np.zeros((S*Q,S*Q,3),'f');B=np.zeros((S*Q,S*Q),'f');m=S/.95                      # piksel/metre
    def cizgi(p,q,k,c): cv2.line(T,tuple(int(v*Q*16) for v in p),tuple(int(v*Q*16) for v in q),c,max(1,int(k*Q)),cv2.LINE_AA,4);cv2.line(B,tuple(int(v*Q*16) for v in p),tuple(int(v*Q*16) for v in q),1.,max(1,int(k*Q)),cv2.LINE_AA,4)
    UC=[];n0=15 if cins=='m' else 9
    for a in range(n0):                                                          # ince dallar ortadan dışa
        t=2*math.pi*a/n0+r.normal(0,.22);p=np.array((S/2,S/2))+r.normal(0,S*.05,2);L=S*r.uniform(.24,.44)
        for k in range(7):
            q=p+L/7*np.array((math.cos(t),math.sin(t)));t+=r.normal(0,.22);cizgi(p,q,2.2*(1-k/9),(38,50,58));UC.append((q,t,k/6));p=q
            if k in(2,4): 
                t2=t+r.choice((-1,1))*r.uniform(.5,1.);w=q.copy()
                for z in range(3): e=w+L/9*np.array((math.cos(t2),math.sin(t2)));cizgi(w,e,1.2,(38,50,58));UC.append((e,t2,.8));w=e
    YP=[]
    for q,t,d_ in UC:
        for _ in range(int(r.integers(7,12)) if cins=='m' else int(r.integers(1,3))): YP.append((q+r.normal(0,S*.012,2),t+r.choice((-1,1))*r.uniform(.25,1.5),r.random()*.75+.25*d_))
    YP.sort(key=lambda z:z[2])
    for q,t,h in YP:                                                             # h: yükseklik, üstteki aydınlık
        L=(r.uniform(.036,.060) if cins=='m' else r.uniform(.10,.16))*m;en=L*(r.uniform(.30,.42) if cins=='m' else r.uniform(.42,.5))*abs(math.cos(r.uniform(0,1.1)));u=np.array((math.cos(t),math.sin(t)));v=np.array((-u[1],u[0]))
        w=np.linspace(0,1,15);pr=np.sin(math.pi*w**.82)**.8 if cins=='m' else np.sin(math.pi*w**.7)**.9*(1+.30*np.sin(w*math.pi*5));ort=[q+u*L*a+v*L*.10*math.sin(a*2.6) for a in w]
        kol=np.float32((58,104,92) if cins=='m' else (46,92,82))*(.40+.92*h)*r.uniform(.85,1.18)*np.float32((r.uniform(.8,1.1),1,r.uniform(.88,1.18)))
        if r.random()<.16: kol=kol*.75+np.float32((120,146,138))*.36*h             # deri gibi yaprağın göğü yansıtan yüzü
        if r.random()<.006: kol=np.float32((52,104,124))*(.5+.6*h)                # tek tük sararmış yaprak
        for sg in(-1,1):
            is_=1+.26*sg*float(v@np.array((.55,-.83)));P=[a+v*sg*en*b for a,b in zip(ort,pr)]+ort[::-1];P=np.int32(np.array(P)*Q*16);cv2.fillPoly(T,[P],tuple(float(c) for c in kol*is_),cv2.LINE_AA,4);cv2.fillPoly(B,[P],1.,cv2.LINE_AA,4)
        cv2.polylines(T,[np.int32(np.array(ort)*Q*16)],False,tuple(float(c) for c in kol*1.45),1,cv2.LINE_AA,4)
    t=cv2.resize(T,(S,S),interpolation=cv2.INTER_AREA);b=cv2.resize(B,(S,S),interpolation=cv2.INTER_AREA);t=t/np.maximum(b,.02)[...,None];b[:3]=b[-3:]=0;b[:,:3]=b[:,-3:]=0;A[y:y+S,x:x+S,:3]=tas(t,b);A[y:y+S,x:x+S,3]=b*255;Y[ad]=(x,y,S,S)
for i in range(6): demet('m%d'%i,(i%4)*506,(i//4)*506,502,40+i,'m')
for i in range(2): demet('c%d'%i,(2+i)*506,506,502,60+i,'c')
koy('ortanca',1160,1585,1690,2010,0,1014,520,510);koy('egrelti',2090,1790,2650,2035,524,1014,440,300);koy('ot',2720,1790,3245,2015,968,1014,430,310);koy('kutucali',735,1630,1165,2000,1402,1014,430,370)
def dosenir(w,h,sx,sy,r):                                                       # her yönde birleşen gürültü
    a=r.normal(0,1,(h,w)).astype('f');f=np.fft.rfft2(a);ky=np.fft.fftfreq(h)[:,None];kx=np.fft.rfftfreq(w)[None];a=np.fft.irfft2(f*np.exp(-2*(math.pi**2)*((kx*sx)**2+(ky*sy)**2)),s=(h,w)).astype('f');return (a-a.mean())/a.std()
def kabuk(ad,x,y,w,h,ren,oluk,boy_):                                             # meşe kabuğu: boyuna, birbirine karışan sırtlar ve derin oluklar; gri liken ve biraz yosun. 1,1 m x 2,2 m
    r=np.random.default_rng(len(ad)*7+w);yy,xx=np.mgrid[0:h,0:w].astype('f');wx=dosenir(w,h,w/16,h/9,r)*oluk*.62+dosenir(w,h,w/70,h/45,r)*oluk*.11;n=w/oluk;f=xx/w*round(n)+wx/oluk
    sirt=np.abs((f%1)-.5)*2;kes=np.clip(dosenir(w,h,oluk/4,h/130,r)*.9-.55,0,1);z=np.clip((sirt-.10)*1.5,0,1)**.7*(1-.55*kes);z=np.clip(z+.10*dosenir(w,h,1.2,3,r)*z,0,1.2)
    gx=cv2.Sobel(np.hstack([z,z]),cv2.CV_32F,1,0,ksize=3)[:,w//2:w//2+w];gx=np.roll(gx,w//2,1);gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3);is_=np.clip(1-.30*gx-.14*gy,.45,1.6)
    c=np.float32(ren)*(.20+.80*z)[...,None]*is_[...,None]*(1+.10*dosenir(w,h,w/9,h/9,r))[...,None];li=np.clip(dosenir(w,h,w/16,h/28,r)*.9-.75,0,1)*z;c=c*(1-.45*li[...,None])+np.float32((118,132,126))*(.5+.5*z)[...,None]*.45*li[...,None];yo=np.clip(dosenir(w,h,w/10,h/12,r)*.8-.9,0,1);c=c*(1-.5*yo[...,None])+np.float32((44,78,66))*(.4+.7*z)[...,None]*.5*yo[...,None]
    A[y:y+h,x:x+w,:3]=c.clip(0,255);A[y:y+h,x:x+w,3]=255;Y[ad]=(x,y,w,h)
kabuk('kabuk',0,1532,512,512,(98,112,122),46,2.2);kabuk('kabukc',516,1532,128,512,(128,146,152),30,2.2)
# İspanyol yosunu: gri yeşil, saç gibi sarkan teller (çizim)
for i in range(3):
    im=np.zeros((500,150),'uint8')
    for _ in range(46):
        x=75+rg.normal(0,21);P=[];L=rg.uniform(.35,1.)*(1-min(abs(x-75)/70,.75))
        for k in range(14): x+=rg.normal(0,4.2);P.append((x*8,k/13*L*490*8))
        cv2.polylines(im,[np.int32(P)],False,int(rg.uniform(120,255)),1,cv2.LINE_AA,3)
    x0=776+i*154;l=cv2.GaussianBlur(im.astype('f'),(0,0),.8);A[1532:2032,x0:x0+150,:3]=np.float32((120,136,132))*(.55+.6*np.clip(l/200,0,1))[...,None];A[1532:2032,x0:x0+150,3]=np.clip(l*1.7,0,255)*np.clip(1.25-np.abs(np.arange(150)-75)/62,0,1)[None]*np.linspace(1.,.62,500)[:,None];Y['y%d'%i]=(x0,1532,150,500)
t=I[1755:1841,1454:1540].copy();yy,xx=np.mgrid[0:86,0:86].astype('f');m=np.clip((.88+.10*np.sin(np.arctan2(yy-43,xx-43)*9)-np.hypot(xx-43,yy-43)/43)*9,0,1);A[1532:1732,1420:1620,:3]=cv2.resize(t,(200,200),interpolation=cv2.INTER_CUBIC);A[1532:1732,1420:1620,3]=cv2.resize(m,(200,200))*255;Y['cicek']=(1420,1532,200,200)
A[1532:1692,1250:1410]=(60,84,70,255);Y['duz']=(1250,1532,160,160)
cv2.imwrite(K+'T_KB_Bitki.png',A.clip(0,255).astype('uint8'))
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
    a=r.random()*3.1;w=.13*b+.09;u=np.array((math.cos(a),math.sin(a),0))
    for k in range(2): u2=u if k==0 else np.array((-u[1],u[0],0));q=[np.array(p)-u2*w-(0,0,b),np.array(p)+u2*w-(0,0,b),np.array(p)+u2*w,np.array(p)-u2*w];yuz(q,[bol('y%d'%(int(r.integers(3))),*z) for z in((0,1),(1,1),(1,0),(0,0))],[.9,.9,.1,.1],r.random(),[(u2[1],-u2[0],.3)]*4)
def mese(toh,boy,en):
    isik=lambda c:float(np.clip(.22+.95*max(0,min(1,(np.hypot(c[0],c[1])/(en*.5)*.55+(c[2]/boy)*.62-.32)*1.35)),.22,1.15))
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
        for _ in range(3):
            c2=c+r.normal(0,.34,3);kart(c2,r.uniform(.95,1.45),'m%d'%int(r.integers(6)),r.random(),isik(c2),mer,r)
    return len(UC)
def cinar(toh,boy):
    r=np.random.default_rng(toh);mer=np.array((0,0,boy*.55));g=[(0,0,-.1),(0,0,.3)]+[(r.normal(0,.05)*k,r.normal(0,.05)*k,boy*.12*k) for k in range(1,8)];rk=boy*.020;dal(g,[rk*1.6,rk*1.15]+[rk*(1-.115*k) for k in range(1,8)],'kabukc',9,[.02*k for k in range(9)])
    for i in range(46):
        z=boy*(.26+.68*i/45);R_=boy*.27*math.sin(math.pi*min(1,.18+.86*(1-(z/boy-.26)/.72)))**.8;a=i*2.4;p=np.array((0,0,z));d=np.array((math.cos(a),math.sin(a),.45));L=max(R_,.5);P=[p+d*L*k/3+(0,0,-.05*L*k*k/9) for k in range(4)];dal(P,[rk*.34,rk*.24,rk*.15,.012],'kabukc',4,[.1,.2,.35,.5])
        for k in(1.5,2.3,3.): kart(p+d*L*k/3+r.normal(0,.22,3),r.uniform(1.0,1.5),'c%d'%int(r.integers(2)),r.random(),float(np.clip(.25+.35*k-.25+.5*(z/boy-.3),.25,1.1)),mer,r)
def cali(ad,b,n,yk): 
    r=np.random.default_rng(5);x,y,w,h=Y[ad]
    for i in range(n): a=math.pi*i/n+.2;u=np.array((math.cos(a),math.sin(a),0))*b*w/h/2;q=[-u,u,u+(0,0,b),-u+(0,0,b)];q=[np.array(v)-(0,0,yk) for v in q];yuz(q,[bol(ad,*z) for z in((0,1),(1,1),(1,0),(0,0))],[0,0,.35,.35],i*.31,[(0,0,1)]*4)
def top_(rx,rz,n,ad,boy_,r,cic=0):                                                  # budanmış ya da çiçekli çalı: kabuğa dizilen demetler, içi koyu
    mer=np.array((0,0,rz*.92))
    for i in range(n):
        z=1-2*(i+.5)/n;a=i*2.39996;rr=math.sqrt(1-z*z);nn=np.array((rr*math.cos(a),rr*math.sin(a),z));c=mer+nn*(rx,rx,rz)*r.uniform(.80,.94)
        if c[2]<.06: continue
        kart(c,boy_*r.uniform(.85,1.2),ad+str(int(r.integers(6 if ad=='m' else 2))),r.random(),float(np.clip(.28+.85*c[2]/(2*rz),.25,1.0)),mer-(0,0,.4),r,nn+r.normal(0,.35,3))
    for i in range(cic):
        a=r.uniform(0,6.3);z=r.uniform(.05,.95);rr=math.sqrt(1-z*z);nn=np.array((rr*math.cos(a),rr*math.sin(a),z));kart(mer+nn*(rx,rx,rz)*1.03,r.uniform(.17,.23),'cicek',r.random(),.95,mer,r,nn+r.normal(0,.12,3))
def yaz(ad):
    me=bpy.data.meshes.new(ad);me.from_pydata([tuple(float(c)*100 for c in v) for v in V],[],F);l0,l1=me.uv_layers.new(name='UV0'),me.uv_layers.new(name='UV1')
    for p,a,b in zip(me.polygons,U0,U1):
        for i,q,z in zip(p.loop_indices,a,b): l0.data[i].uv=q;l1.data[i].uv=z
        p.use_smooth=True
    me.materials.append(bpy.data.materials.new('KB_Bitki'));me.normals_split_custom_set_from_vertices([Vector(n).normalized() for n in NR]);o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(f)-2 for f in F),flush=True);[q.clear() for q in(V,F,U0,U1,NR)];return o
bpy.ops.wm.read_factory_settings(use_empty=True);O=[]
print(mese(7,11.5,17));O.append(yaz('SM_KB_Mese0'));print(mese(23,9.5,14));O.append(yaz('SM_KB_Mese1'));cinar(3,13.);O.append(yaz('SM_KB_Cinar'))
for ad,n,b in(('ortanca','Ortanca',1.15),('egrelti','Egrelti',.62),('kutucali','Kutucali',1.0),('ot','Ot',.55)):
    r=np.random.default_rng(77)
    if n=='Ortanca': top_(.62,.55,70,'c',.44,r,34)
    elif n=='Kutucali': top_(.52,.50,95,'m',.40,r)
    else: cali(ad,b,4,.03)
    O.append(yaz('SM_KB_'+n))
if 'bak' in sys.argv:
    sc=bpy.context.scene;im=bpy.data.images.load(K+'T_KB_Bitki.png');m=bpy.data.materials.new('b');m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.35;t.links.new(x.outputs[1],g.inputs[0]);t.links.new(g.outputs[0],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.9;p.inputs['Specular IOR Level'].default_value=.1
    for o,q in zip(O,((0,0),(20,6),(-13,8),(4,-9),(6,-9),(8,-9),(10,-9))): o.scale=(.01,)*3;o.location=(*q,0);o.data.materials.clear();o.data.materials.append(m)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.76,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9;l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=4.;l.rotation_euler=(.7,.3,-.4);sc.collection.objects.link(l);gz=bpy.data.meshes.new('z');gz.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.07,.13,.03,1);gz.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',gz))
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.cycles.transparent_max_bounces=24;sc.render.resolution_x=1100;sc.render.resolution_y=620;sc.render.image_settings.file_format='JPEG'
    c.angle=math.radians(72);q.location=(5,-21,1.7);q.rotation_euler=(Vector((3,0,5.2))-q.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/pk0.jpg';bpy.ops.render.render(write_still=True)
