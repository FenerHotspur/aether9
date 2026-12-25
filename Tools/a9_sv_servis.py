# Komuta gemisinin servis modülü: panelli alüminyum gövde, beyaz radyatörler, dört itici takımı, koyu ana meme, dört çanaklı anten.
# Sahibin resmi (uzay_araclari/05, "Apollo CSM") ve NASA'nın yayımlanmış ölçüleri: çap 3,91 m. Bayrak ve kurum amblemi yoktur.
#   python3 Tools/a9_sv_servis.py doku | mesh      -> Kaynak_Varliklar/Servis/T_SV_{Renk,Normal,Maske}.png, SM_SV_Servis.fbx
# Eksen: +Z komuta modülü. Üst kenar z=-0,04 (kapsülün altı), gövde altı -4,44, meme ağzı -7,28. Doku: 4096 x 2048; üst 1536 satır gövdenin açılımı (333 piksel/m).
import sys,os,math,numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Servis/';W,H,HB=4096,2048,1536;R=1.955;ZU,ZA=-.04,-4.44;PM=W/(2*math.pi*R)
ITICI=[45+90*i for i in range(4)];SEK=[0,50,120,180,230,300]                              # itici takımlarının ve altı bölmenin açıları
def doku():
    import cv2;r=np.random.default_rng(11)
    def n(sx,sy,a,h=H): 
        g=r.standard_normal((max(3,h//sy),max(3,W//sx))).astype('f4');g[:,-1]=g[:,0];return cv2.resize(g,(W,h),interpolation=cv2.INTER_CUBIC)*a
    renk=np.zeros((H,W,3),'f4');yuk=np.zeros((H,W),'f4');puruz=np.zeros((H,W),'f4');met=np.zeros((H,W),'f4');ao=np.ones((H,W),'f4')
    X=lambda d:int(round((d%360)/360*W));Y=lambda m:int(round(m*PM))                       # derece; üstten metre
    renk[:]=(.60,.612,.625);puruz[:]=.40;met[:]=.62
    ton=n(700,500,.030)+n(160,120,.022)+n(5,240,.020);renk+=ton[...,None];puruz+=n(300,300,.05)+n(4,160,.05)
    def dik(x0,y0,x1,y1,f):                                                              # sarmalayan dikdörtgen
        for a,b in ((x0,x1),(x0-W,x1-W),(x0+W,x1+W)):
            a_,b_=max(a,0),min(b,W)
            if b_>a_: f(slice(max(y0,0),y1),slice(a_,b_))
    def panel(x0,y0,x1,y1,c=None,m=None,p=None,h=1.2,ton_=0):
        def f(s,t):
            if c is not None: renk[s,t]=np.array(c)+(renk[s,t]-.61)*.5
            else: renk[s,t]+=ton_
            if m is not None: met[s,t]=m
            if p is not None: puruz[s,t]=p+(puruz[s,t]-.40)*.6
            yuk[s,t]+=h
        dik(x0,y0,x1,y1,f)
        for a,b,c_,d in((x0-2,y0-2,x1+2,y0+1),(x0-2,y1-1,x1+2,y1+2),(x0-2,y0,x0+1,y1),(x1-1,y0,x1+2,y1)):
            def g(s,t): renk[s,t]*=.42;yuk[s,t]-=2.2;ao[s,t]*=.55
            dik(a,b,c_,d,g)
    def percin(xs,ys,rr=2.6):
        for x in xs:
            for y in ys:
                x_=int(x)%W;y=int(y)
                if 4<x_<W-5 and 4<y<HB-5: cv2.circle(yuk,(x_,y),3,float(yuk[y,x_]+1.5),-1,cv2.LINE_AA);cv2.circle(renk,(x_,y),4,tuple(float(v)*.80 for v in renk[y,x_]),1,cv2.LINE_AA)
    # altı bölme: her levhanın kendi tonu, ekleri ve perçinleri
    for i,a in enumerate(SEK): b=SEK[(i+1)%6]+(360 if i==5 else 0);panel(X(a) if a else 0,Y(.47),X(a)+int((b-a)/360*W) if a else int((b-a)/360*W),Y(4.36),h=.4,ton_=r.uniform(-.045,.045))
    for a in SEK:
        for s in(-13,13): percin([X(a)+s],range(Y(.50),Y(4.34),22))
    for y in(Y(.47),Y(1.62),Y(2.72),Y(4.36)):
        def g(s,t): renk[s,t]*=.55;yuk[s,t]-=1.8
        dik(0,y-1,W,y+2,g);percin(range(6,W,24),[y-12,y+12])
    # üst kuşak: sekiz beyaz elektrik radyatörü
    beyaz=(.80,.79,.76)
    def kaburga(x0,y0,x1,y1,ad):
        yy=np.arange(H)[:,None]
        def f(s,t): k=(np.arange(s.start,s.stop)-y0)%ad;z=np.where(k<ad*.62,1.,0.)[:,None];yuk[s,t]+=z*2.4;renk[s,t]*=(.84+.16*z)[...,None];ao[s,t]*=.80+.20*z
        dik(x0+8,y0+8,x1-8,y1-8,f)
    for i in range(8): c=X(i*45+22.5);w=int(.108*W/1.25);panel(c-w//2,Y(.05),c+w//2,Y(.41),beyaz,.0,.62);kaburga(c-w//2,Y(.05),c+w//2,Y(.41),17)
    # iki büyük çevre radyatörü
    for a,b in((62,176),(242,356)): x0,x1=X(a),X(b);panel(x0,Y(2.92),x1,Y(4.16),beyaz,.0,.60);kaburga(x0,Y(2.92),x1,Y(4.16),31);percin(range(x0+14,x1-8,40),[Y(2.92)+5,Y(4.16)-5])
    # itici takımlarının kapıları, kurumları
    XX,YY=np.meshgrid(np.arange(W),np.arange(HB))
    for a in ITICI:
        c=X(a);panel(c-150,Y(.72),c+150,Y(1.52),h=1.6,ton_=.035);percin(range(c-138,c+139,23),[Y(.72)+11,Y(1.52)-11]);percin([c-139,c+139],range(Y(.72)+20,Y(1.52)-10,23))
        for dx,dy in((0,-190),(0,190),(-190,0),(190,0)):                                # egzozun değdiği yer: esmer iz
            d=np.minimum(np.abs(XX-c-dx),W-np.abs(XX-c-dx)).astype('f4');q=np.exp(-((d/(74 if dy else 105))**2+((YY-Y(1.12)-dy)/(105. if dy else 74.))**2))*.38
            renk[:HB]*=(1-q[...,None]*np.array([.75,.88,1.]));puruz[:HB]+=q*.5;met[:HB]*=1-q*.7
    # kapaklar, bağlantı ağızları, yakıt dolum kapakları
    for a,y,w,h in((20,.78,.42,.55),(88,1.80,.60,.62),(150,1.84,.34,.40),(205,.80,.50,.62),(205,1.86,.62,.55),(270,1.86,.44,.62),(332,1.90,.36,.36),(20,3.30,.50,.70),(208,3.20,.40,.86),(95,.84,.28,.34)):
        x=X(a);w_,h_=int(w*PM/2),int(h*PM);panel(x-w_,Y(y),x+w_,Y(y)+h_,h=1.4,ton_=r.uniform(-.05,.06));percin(range(x-w_+10,x+w_-6,19),[Y(y)+9,Y(y)+h_-9]);percin([x-w_+9,x+w_-9],range(Y(y)+26,Y(y)+h_-16,19))
    for a,y in((122,2.05),(124,2.30),(302,2.10),(180,1.98),(52,2.2),(52,2.42),(236,2.3)): p=(X(a),Y(y));cv2.circle(renk,p,20,(.36,.365,.37),-1,cv2.LINE_AA);cv2.circle(renk,p,13,(.70,.70,.70),-1,cv2.LINE_AA);cv2.circle(yuk,p,20,-1.5,-1,cv2.LINE_AA);cv2.circle(yuk,p,13,2.,-1,cv2.LINE_AA)
    def yazi(t,a,y,b,kal=2): 
        w=cv2.getTextSize(t,cv2.FONT_HERSHEY_SIMPLEX,b,kal)[0][0];z=np.zeros((H,W),np.uint8);cv2.putText(z,t,(X(a)-w//2,Y(y)),cv2.FONT_HERSHEY_SIMPLEX,b,255,kal,cv2.LINE_AA);z=(z/255.*.88).astype('f4')[...,None];renk[:]=renk*(1-z)+.10*z
    for a in ITICI: yazi('QUAD '+'ABCD'[ITICI.index(a)],a,1.47,.62)
    yazi('OXIDIZER FILL',122,1.92,.45,1);yazi('FUEL FILL',302,1.96,.45,1);yazi('NO STEP',205,2.86,.6);yazi('NO STEP',20,2.86,.6);yazi('S/M 09',88,1.74,.8)
    # yaşlanma: dikişlerden aşağı akan ince izler, ince çizikler
    iz=np.maximum(n(9,700,1.,HB)-1.05,0);renk[:HB]*=(1-np.clip(iz,0,1)*.24)[...,None];puruz[:HB]+=np.clip(iz,0,1)*.16
    for _ in range(420):
        x,y,l,e=r.integers(0,W),r.integers(Y(.5),HB-90),r.integers(12,90),r.normal(0,.35);v=float(r.uniform(.03,.10));m=np.zeros((HB,1),'f4');p2=(int(x+l*math.sin(e)),int(y+l*math.cos(e)));c=renk[min(y,HB-1),x];cv2.line(renk,(int(x),int(y)),p2,tuple(float(q)+v for q in c),1,cv2.LINE_AA)
    # alt şerit (1536-2048): 0-1400 meme, 1400-2200 arka plaka folyosu, 2200-2700 itici gri, 2700-3200 çanak beyazı, 3200-3700 koyu, 3700-4096 altın folyo
    s=slice(HB,H);yy=np.arange(H-HB)[:,None]/(H-HB)
    def bol(a,b,c,m,p): renk[s,a:b]=c;met[s,a:b]=m;puruz[s,a:b]=p;yuk[s,a:b]=0
    bol(0,1400,(.150,.142,.138),.55,.46);t=n(260,90,.030)[s,0:1400]+n(3,400,.012)[s,0:1400];renk[s,0:1400]+=t[...,None];renk[s,0:1400]*=(1+.55*np.exp(-((yy-.30)/.12)**2))[...,None]*np.array([1.06,1.,.95]);yuk[s,0:1400]+=1.5*(np.sin(np.arange(1400)/1400*2*math.pi*90)>0)*(yy<.55)
    def buruk(a,b,kat,olc=26):
        w=b-a;h=H-HB;P=r.uniform(0,1,(int(w*h/olc**2),2))*(w,h);from scipy.spatial import cKDTree;g=np.stack(np.meshgrid(np.arange(w),np.arange(h)),-1).reshape(-1,2);d,i=cKDTree(P).query(g,k=2);e=r.uniform(-1,1,(len(P),3));q=g-P[i[:,0]];y=(e[i[:,0],0]*q[:,0]+e[i[:,0],1]*q[:,1]).reshape(h,w).astype('f4');yuk[s,a:b]+=cv2.GaussianBlur(y,(0,0),1.4)*.34;renk[s,a:b]*=(1+.16*cv2.GaussianBlur(e[i[:,0],2].reshape(h,w).astype('f4'),(0,0),2))[...,None]
    bol(1400,2200,(.52,.50,.46),.75,.34);buruk(1400,2200,1);bol(2200,2700,(.46,.465,.47),.45,.50);renk[s,2200:2700]+=n(60,60,.02)[s,2200:2700][...,None]
    bol(2700,3200,(.76,.755,.74),.0,.58);renk[s,2700:3200]+=n(90,90,.018)[s,2700:3200][...,None];bol(3200,3700,(.060,.058,.058),.30,.60);bol(3700,4096,(.66,.44,.17),.80,.30);buruk(3700,4096,1,20)
    gx=(np.roll(yuk,-1,1)-np.roll(yuk,1,1))*.5;gy=(np.roll(yuk,-1,0)-np.roll(yuk,1,0))*.5;k=.42;N=np.stack([-gx*k,-gy*k,np.ones_like(gx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)       # Unreal: Y aşağı artı
    b8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
    srgb=np.clip(renk,.0,1)                                                               # değerler görünen (sRGB) tondadır
    cv2.imwrite(K+'T_SV_Renk.png',b8(srgb[...,::-1]));cv2.imwrite(K+'T_SV_Normal.png',b8((N*.5+.5)[...,::-1]))
    M=np.stack([ao,puruz,met],-1);cv2.imwrite(K+'T_SV_Maske.png',cv2.resize(b8(M[...,::-1]),(2048,1024),interpolation=cv2.INTER_AREA));print('doku tamam')
def mesh():
    import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
    V=[];F=[];U=[]
    def yz(p,u): b=len(V);V.extend(p);F.append(tuple(range(b,b+len(p))));U.append(u)
    BOL=dict(meme=(0,1400),plaka=(1400,2200),gri=(2200,2700),beyaz=(2700,3200),koyu=(3200,3700),altin=(3700,4096))
    def uv(b,u,v): a,c=BOL[b];return ((a+10+(c-a-20)*(u%1.0000001))/W,1-(HB+10+(H-HB-20)*min(max(v,0),1))/H)
    def torna(pr,seg,b,M=None,ter=False,tek=False):                                       # pr: (yarıçap,z); b: bölge adı ya da 'govde'
        M=M or (lambda p:p);L=[0]
        for p,q in zip(pr,pr[1:]): L.append(L[-1]+math.dist(p,q))
        for j in range(len(pr)-1):
            for i in range(seg):
                a0,a1=2*math.pi*i/seg,2*math.pi*(i+1)/seg;P=[M((pr[k][0]*math.cos(a),pr[k][0]*math.sin(a),pr[k][1])) for k,a in((j,a0),(j+1,a0),(j+1,a1),(j,a1))]
                if b=='govde': T=[(1-t if False else t,1-min(max((ZU-pr[k][1])*PM,2),HB-2)/H) for k,t in((j,i/seg),(j+1,i/seg),(j+1,(i+1)/seg),(j,(i+1)/seg))]
                else: T=[uv(b,(t*.999),L[k]/L[-1]) for k,t in((j,i/seg),(j+1,i/seg),(j+1,(i+1)/seg),(j,(i+1)/seg))]
                if ter: P=P[::-1];T=T[::-1]
                if pr[j][0]<1e-4: P=P[1:];T=T[1:]
                elif pr[j+1][0]<1e-4: P=[P[0],P[1],P[3]];T=[T[0],T[1],T[3]]
                yz(P,T)
    def kutu(c,s,b,M=None,pah=0):
        M=M or (lambda p:p);x,y,z=[v/2 for v in s];k=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)];P=[M((c[0]+a*x*(1-pah*(d>0)),c[1]+e*y*(1-pah*(d>0)),c[2]+d*z)) for a,e,d in k]
        for f in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): yz([P[i] for i in f],[uv(b,*q) for q in((.1,.1),(.9,.1),(.9,.9),(.1,.9))])
    def cubuk(a,b,r,bl,seg=10):
        a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;h=np.cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0));h/=np.linalg.norm(h);g=np.cross(d,h);torna([(r,0),(r,L)],seg,bl,lambda p:tuple(a+h*p[0]+g*p[1]+d*p[2]),ter=True)
    # gövde: kapsülün altındaki kuşak, silindir, kenar pahları
    torna([(1.90,ZU),(R,ZU-.02),(R,-.5),(R,-1.7),(R,-3.0),(R,ZA+.05),(1.915,ZA)],96,'govde')
    torna([(1.60,ZU-.10),(1.90,ZU)],96,'gri');torna([(1.60,-.62),(1.60,ZU-.10)],64,'koyu',ter=False);torna([(.00001,-.62),(1.60,-.62)],64,'plaka',ter=False)
    # arka: içeri çekik folyo tabla, çevre kirişi, tesisat
    torna([(1.915,ZA),(1.80,ZA-.01),(1.78,ZA+.10),(1.0,ZA+.06),(.72,ZA-.06)],72,'plaka')
    for i in range(12): a=2*math.pi*(i+.5)/12;ca,sa=math.cos(a),math.sin(a);cubuk((.74*ca,.74*sa,ZA-.02),(1.76*ca,1.76*sa,ZA+.06),.030,'gri',6)
    for a in(.6,2.4,3.9,5.4): ca,sa=math.cos(a),math.sin(a);torna([(.00001,-.17),(.17,-.13),(.25,0),(.17,.13),(.00001,.17)],18,'altin',lambda p,ca=ca,sa=sa:(1.28*ca+p[0],1.28*sa+p[1],ZA-.09+p[2]),ter=False)
    torna([(1.05,ZA+.02),(1.05,ZA-.10),(.62,ZA-.20),(.52,ZA-.20)],48,'altin')
    # ana motor memesi: boğazdan ağza çan, takviye halkaları, iç yüz
    Z0,Z1=ZA-.18,-7.28;can=[(.40+.80*(t**.62),Z0+(Z1-Z0)*t) for t in np.linspace(0,1,15)]
    torna(can,64,'meme');torna([(r_-.022,z) for r_,z in can][::-1]+[(.00001,Z0+.01)],64,'koyu');torna([(can[-1][0]-.022,Z1),(can[-1][0],Z1)],64,'meme')
    for t in(.18,.36,.60,.985): r_=.40+.80*(t**.62);z=Z0+(Z1-Z0)*t;torna([(r_,z+.030),(r_+.030,z+.018),(r_+.030,z-.018),(r_+.006,z-.030)],64,'meme')
    for i in range(3): a=2*math.pi*i/3+.3;cubuk((.95*math.cos(a),.95*math.sin(a),ZA-.05),(.72*math.cos(a+.3),.72*math.sin(a+.3),Z0-.55),.026,'gri',8)
    # dört itici takımı
    for a in ITICI:
        t=math.radians(a);c,s=math.cos(t),math.sin(t);M=lambda p,c=c,s=s:((R+p[2])*c-p[0]*s,(R+p[2])*s+p[0]*c,ZU-1.12+p[1])       # yerel: x teğet, y yukarı, z dışarı
        kutu((0,0,.055),(.40,.62,.11),'gri',M,.18);kutu((0,0,.14),(.20,.34,.12),'gri',M,.25)
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
            e=.10 if dx else 0
            def N(p,dx=dx,dy=dy,M=M): l=p[2]*.985;o=.17+p[2]*.17;q=(dx*(.13+l)+(p[0] if dy else 0),dy*(.20+l)+(p[0] if dx else 0),o+p[1]);return M(q)
            sg=(dx>0 or dy<0)
            torna([(.034,0),(.040,.06),(.068,.16),(.076,.25)],16,'meme',N,ter=sg);torna([(.070,.25),(.060,.16),(.030,.05),(.00001,.05)],16,'koyu',N,ter=sg);torna([(.076,.25),(.070,.25)],16,'meme',N,ter=sg)
    # yüksek kazançlı anten: bom, ortada kare, dört çanak
    t=math.radians(205);c,s=math.cos(t),math.sin(t);A=np.array([1.80*c,1.80*s,ZA+.10]);B=np.array([2.72*c,2.72*s,ZA-.62]);cubuk(A,B,.045,'gri',12);cubuk(A+np.array([-.35*s,.35*c,0]),B*.6+A*.4,.022,'gri',8)
    d=np.array([c*.55,s*.55,-.83]);d/=np.linalg.norm(d);h=np.array([-s,c,0.]);g=np.cross(d,h);kutu((0,0,0),(.30,.30,.12),'beyaz',lambda p:tuple(B+h*p[0]+g*p[1]+d*p[2]))
    for x,y in((1,1),(1,-1),(-1,1),(-1,-1)):
        o=B+(h*x+g*y)*.42+d*.10;q=lambda p,o=o:tuple(o+h*p[0]+g*p[1]+d*p[2]);cn=[(.00001,0),(.14,.022),(.27,.082),(.385,.165)];torna(cn,28,'beyaz',q,ter=False);torna([(.385,.165),(.378,.175),(.27,.094),(.14,.034),(.00001,.012)],28,'beyaz',q,ter=False);cubuk(B+d*.03,o,.018,'gri',6);cubuk(o,o+d*.20,.010,'gri',6);kutu((0,0,.21),(.05,.05,.04),'koyu',q)
    # kapsüle giden göbek bağı kutusu, bıçak antenler, ışıklar
    t=math.radians(180);c,s=math.cos(t),math.sin(t);M=lambda p,c=c,s=s:((R+p[2])*c-p[0]*s,(R+p[2])*s+p[0]*c,ZU-.34+p[1]);kutu((0,-.02,.09),(.34,.86,.18),'gri',M,.28);kutu((0,.46,.02),(.26,.22,.16),'gri',M,.30)
    for a in(75,255): t=math.radians(a);c,s=math.cos(t),math.sin(t);M=lambda p,c=c,s=s:((R+p[2])*c-p[0]*s,(R+p[2])*s+p[0]*c,ZU-2.30+p[1]);kutu((0,0,.10),(.018,.34,.20),'beyaz',M,.35)
    for a in(110,290): t=math.radians(a);c,s=math.cos(t),math.sin(t);M=lambda p,c=c,s=s:((R+p[2])*c-p[0]*s,(R+p[2])*s+p[0]*c,ZU-.62+p[1]);kutu((0,0,.04),(.12,.12,.08),'koyu',M,.2)
    me=bpy.data.meshes.new('SM_SV_Servis');me.from_pydata([tuple(float(q)*100 for q in v) for v in V],[],F);l=me.uv_layers.new(name='UV0');k=0
    for f in U:
        for u in f: l.data[k].uv=u;k+=1
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.02);bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    me.materials.append(bpy.data.materials.new('SV_Servis'));o=bpy.data.objects.new('SM_SV_Servis',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(38));bpy.ops.wm.save_as_mainfile(filepath='/tmp/sv.blend')
    bpy.ops.export_scene.fbx(filepath=K+'SM_SV_Servis.fbx',use_selection=True,global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_tspace=True);print('üçgen',len(me.polygons))
if __name__=='__main__': {'doku':doku,'mesh':mesh}[sys.argv[1]]()
