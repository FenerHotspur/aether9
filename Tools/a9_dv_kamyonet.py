# Motor havuzunun kamyoneti (sahibin medya paketi, resim 34: çizgisi, boyası ve yazısı ondan ölçüldü; gerçek marka arması yoktur) -> Paket/Dis/SM_DV_{Kamyonet,Kabin4}.fbx + T_DV_Kamyonet.png.   python3 Tools/a9_dv_kamyonet.py [bak]
# +X ön, +Y sol, metre, ön dingil x=0, yer z=0. Dingil arası 2,92; boy 4,95; en 1,96; yükseklik 1,80; lastik yarıçapı ,365. Gövde kesitlerden örülür, çamurluk ve kasa oyulur, kenarlar yuvarlanır.
import bpy,bmesh,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(1966);F_=lambda z:ImageFont.truetype(R+'Content/Slate/Fonts/BarlowCondensed-Medium.ttf',z)
DB,NO,TA,HW,RT=2.92,.86,1.17,.98,.365
g=lambda h,w,s:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s))
# ------------------------------------------------ doku: yan (x,z), üst (x,y), ufak renkler. Alfa: parlaklık (küçük: parlak)
A=np.zeros((2048,2048,4),'uint8');A[:]=(120,132,128,150);Y={};BOY=(80,94,90)              # mat gri yeşil: resimdeki kapı ve kaputtan
def koy(ad,t,x,y,a): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=np.clip(a,0,255);Y[ad]=(x,y,w,h)
X0,X1,Z0,Z1=NO,-DB-TA,.25,1.35;PX=400.;W=int((X0-X1)*PX);H=int((Z1-Z0)*PX);px=lambda x:(X0-x)*PX;pz=lambda z:(Z1-z)*PX
def boya(h,w,yer=None):
    t=np.float32(BOY)[None,None]*(1+.035*g(h,w,60)+.018*g(h,w,9)+.012*g(h,w,1.2))[...,None];a=112+8*g(h,w,20)
    if yer is not None:                                                        # alttan yukarı toz ve çamur sıçraması
        k=np.clip((yer-(.62+.06*g(h,w,30)))/.38,0,1)**1.4;k=np.clip(k*(.85+.35*g(h,w,5)),0,1)[...,None];t=t*(1-.62*k)+np.float32((104,128,146))*.62*k;a=a+90*k[...,0]
    c=(g(h,w,1.1)+.6*g(h,w,5))>3.0;t[c]=np.float32((58,74,104));a=np.where(c,220,a);return t,a
def yan(sol):
    y=np.linspace(0,1,H)[:,None]*np.ones((1,W));t,a=boya(H,W,y);L=lambda p,c,k:cv2.polylines(t,[np.int32([(px(x)*8,pz(z)*8) for x,z in p])],False,c,k,cv2.LINE_AA,3)
    for p in([(-.60,1.10),(-.60,.62),(-.64,.47)],[(-1.70,1.10),(-1.70,.47)],[(-.64,.465),(-1.70,.465)],[(-.33,.90),(-.33,1.08)]): L(p,(20,24,24),4);L([(x-.006,z) for x,z in p],(140,156,150),1)
    for r in((-.655,.62),(-.655,.90),(-1.80,.44),(-3.9,.52),(.55,.55)):                                                             # pas akıntısı
        x,z=px(r[0]),pz(r[1]);u=np.arange(W)[None]-x;v=np.arange(H)[:,None]-z;m=np.exp(-(u/5.)**2)*np.exp(-np.maximum(v,0)/34.)*(v>-2)*np.clip(.7+.5*g(H,W,2),0,1)*.75;t=t*(1-m[...,None])+np.float32((38,66,112))*m[...,None]
    im=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(im);s=1 if sol else -1
    for q,(xt,zt,b) in {'SPACEFLIGHT':(-1.13,.822,37),'OPERATIONS':(-1.13,.752,37),'MOTOR POOL':(-1.13,.690,27),'08':(-1.13,.632,30)}.items(): d.text((px(xt)*2,pz(zt)*2),q,font=F_(b*2),fill=255,anchor='mm')
    m=np.asarray(im.resize((W,H),Image.LANCZOS)).astype('f')/255
    if not sol: c=int(px(-1.13));m2=np.zeros_like(m);m2[:,c-200:c+200]=m[:,c-200:c+200][:,::-1];m=m2
    m=(m*np.clip(1.0-.45*(g(H,W,1.4)>1.0),0,1)*.88)[...,None];return t*(1-m)+np.float32((206,220,222))*m,a
t,a=yan(True);koy('yanL',t,0,0,a);t,a=yan(False);koy('yanR',t,0,H+4,a)
h=int(2*PX*.5);t,a=boya(400,1980);
for y_ in(-.385,.385):                                                         # kaputun iki kırığı: gölge ve parıltı
    v_=int((.5-y_/2.0)*400);u0,u1=int(px(.70)),int(px(-.52));k_=np.clip((np.arange(t.shape[1])-u0)/60.,0,1)*np.clip((u1-np.arange(t.shape[1]))/30.,0,1);d_=1 if y_>0 else -1
    for o_,c_ in((-2,.80),(-1,.62),(0,.66),(1,.84),(3,1.22),(4,1.26),(5,1.14)): t[v_-d_*o_]*=(1+(c_-1)*k_)[:,None]
koy('ust',t,0,2*H+8,a)
YU=2*H+8+404;i=0
for ad,c,al in(('krom',(128,132,132),58),('siyah',(26,26,27),190),('cam',(44,40,34),30),('lastik',(34,35,37),225),('jant',(150,184,204),130),('beyaz',(214,222,224),60),('sari',(18,72,176),70),('kirmizi',(36,30,130),70),('pasli',(34,42,58),180),('kasa',(70,82,78),200),('kromk',(84,88,88),66)):
    t=np.float32(c)[None,None]*(1+.05*g(90,180,8)+.03*g(90,180,1.5))[...,None]
    if ad in('krom','jant'): p=np.clip((g(90,180,2.2)+.5*g(90,180,7)-(1.5 if ad=='jant' else 2.4))*1.6,0,.85)[...,None];t=t*(1-p)+np.float32((46,70,106))*p
    if ad=='kasa': p=(g(90,180,1.4)>.9)[...,None];t=np.where(p,np.float32((66,84,110)),t);[cv2.line(t,(0,y),(180,y),(50,60,58),2) for y in range(9,90,18)]
    koy(ad,t,(i%10)*200,YU+(i//10)*94,np.full((90,180),al));i+=1
# resimden alınan yüzeyler: far camı ve yıpranmış krom tampon (eğri bakış düzeltilir)
RS=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/medya/asil/34_garaj_kamyonet.jpg')
if RS is not None:
    q_=lambda x,y:(x/2.6+1080,y/2.6+960)
    M=cv2.getAffineTransform(np.float32([q_(257,238),q_(312,232),q_(259,310)]),np.float32([(90,90),(176,90),(90,176)]));cv2.imwrite(K+'T_DV_Kamyonet_Far.png',cv2.warpAffine(RS,M,(180,180),flags=cv2.INTER_CUBIC))
    T_=[(48,392),(330,362),(620,312),(900,258),(1148,196)];B_=[(60,512),(330,486),(620,440),(900,376),(1160,296)];L_=[]
    for i in range(4): L_.append(cv2.warpPerspective(RS,cv2.getPerspectiveTransform(np.float32([q_(*T_[i]),q_(*T_[i+1]),q_(*B_[i+1]),q_(*B_[i])]),np.float32([(0,0),(260,0),(260,150),(0,150)])),(260,150),flags=cv2.INTER_CUBIC))
    cv2.imwrite(K+'T_DV_Kamyonet_Tampon.png',np.hstack(L_))
fr=cv2.imread(K+'T_DV_Kamyonet_Far.png').astype('f');koy('far',np.clip(fr*1.5+6,0,255),400,YU+196,np.full((180,180),40));tm=cv2.imread(K+'T_DV_Kamyonet_Tampon.png').astype('f');koy('tampon',np.clip(tm*1.25+8,0,255),600,YU+196,np.full((150,1040),66))
t=np.full((120,340,3),(214,220,222),'f');im=Image.new('L',(340,120),0);d=ImageDraw.Draw(im);d.text((170,38),'CAPE HALCYON',font=F_(36),fill=255,anchor='mm');d.text((170,86),'MP 08',font=F_(54),fill=255,anchor='mm');m=np.asarray(im).astype('f')[...,None]/255;koy('plaka',t*(1-m)+np.float32((70,44,30))*m,0,YU+196,120)
print('doku satır sonu',YU+380);assert YU+380<=2048
bol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/2048,1-(y+2+min(max(b_,0),1)*(h-4))/2048))(*Y[ad])
# ------------------------------------------------ gövde
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;PAR=[]
def nes(ad,V,F,m):
    me=bpy.data.meshes.new(ad);me.from_pydata(V,[],F);o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);o['renk']=m;b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();PAR.append(o);return o
def uyg(o):
    bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def pah(o,w=.012,s=2,a=.6): m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=s;m.limit_method='ANGLE';m.angle_limit=a;m.harden_normals=False;uyg(o);return o
def oy(o,k,tur='DIFFERENCE'): m=o.modifiers.new('x','BOOLEAN');m.operation=tur;m.object=k;m.solver='EXACT';uyg(o);assert len(o.data.vertices)>8,('boolean boşalttı',o.name,k.name);PAR.remove(k);bpy.data.objects.remove(k)
def kutu(c,s,ad='siyah',p=.006,rot=None):
    x,y,z=[v/2 for v in s];V=[(c[0]+i*x,c[1]+j*y,c[2]+k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    if rot is not None: n=rot;V=[tuple(np.array(c)+n@(np.array(v)-np.array(c))) for v in V]
    o=nes('k',V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],ad);return pah(o,p,2) if p else o
def don(c,eks,P,ad,n=32,halka_=False):                                                      # P: (r, eksende yer)
    V=[];F=[];e={'x':0,'y':1,'z':2}[eks];u,v=[(1,2),(2,0),(0,1)][e]
    for r_,t_ in P:
        for j in range(n): q=[0,0,0];q[e]=t_;q[u]=r_*math.cos(2*math.pi*j/n);q[v]=r_*math.sin(2*math.pi*j/n);V.append(tuple(c[i]+q[i] for i in range(3)))
    for i in range(len(P)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    m=(len(P)-1)*n;F+=[(m+j,m+(j+1)%n,(j+1)%n,j) for j in range(n)] if halka_ else [tuple(range(n)),tuple(range(m,m+n))];return nes('d',V,F,ad)
def kesit(ST,ad,kapak=True):                                                   # ST: [(x, [(y,z)...yarım kesit, alttan üst ortaya])]
    V=[];F=[];n=len(ST[0][1]);m=2*n
    for x,P in ST: L=[(x+(p[2] if len(p)>2 else 0),p[0],p[1]) for p in P];V+=L+[(a_,-b_,c_) for a_,b_,c_ in L[::-1]]
    for i in range(len(ST)-1):
        for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    if kapak: F+=[tuple(range(m)),tuple(range((len(ST)-1)*m,len(ST)*m))]
    return nes('g',V,F,ad)
exec(open(R+'Tools/a9_dv_kamyonet_ic.py',encoding='utf-8').read())
# yan kesit: resimdeki iki katlı gövde. Alt sac dolgun; bel hizasında boydan boya içe kıvrılan oluk; üstte yuvarlak omuz. Kaputun iki uzun kırığı vardır
def yk(w,ust,sirt,alt=.44,ic=.058): return [(w*.90,alt),(w*.970,alt+.07),(w*.997,alt+.16),(w,.74),(w-.004,.845),(w-.012,.868),(w-ic,.874),(w-ic,.886),(w-.010,.890+.36*(ust-.890)),(w-.001,.890+.45*(ust-.890)),(w-.006,.890+.73*(ust-.890)),(w-.026,.890+.90*(ust-.890)),(w-.070,ust-.002),(w*.80,ust+.004),(w*.45,ust+.008),(w*.405,ust+.010),(w*.375,sirt+.004),(w*.33,sirt+.006),(0.,sirt+.006)]
ON=[(.835,HW*.930,.945,.945,.56),(.828,HW*.945,.968,.970,.54),(.800,HW*.962,.995,1.000,.50),(.74,HW*.976,1.018,1.026,.47),(.64,HW*.988,1.036,1.052,.45),(.46,HW*.996,1.050,1.074,.44),(.20,HW,1.060,1.090,.44),(-.10,HW,1.068,1.100,.44),(-.36,HW,1.076,1.108,.44),(-.56,HW,1.088,1.092,.44),(-.70,HW,1.092,1.092,.44),(-1.2,HW,1.092,1.092,.44),(-1.785,HW,1.092,1.092,.44)]
go=kesit([(x,yk(w,u,s,a_)) for x,w,u,s,a_ in ON],'boya')
for s in(-1,1): oy(go,don((0,s*(HW-.10),RT+.03),'y',[(.450,-.24),(.450,.24)],'siyah',44))
oy(go,kutu((.86,0,.715),(.16,1.76,.265),'siyah',0))                              # ızgara yuvası: farlar ve ızgara gövdeye gömülüdür
oy(go,kutu((.86,0,.876),(.090,2.2,.020),'siyah',0))                              # kaput ağzının altındaki gölge
for s in(-1,1): oy(go,kutu((.845,s*.725,.918),(.06,.215,.050),'siyah',0));oy(go,kutu((.845,s*.215,.912),(.06,.30,.017),'siyah',0))      # sinyal yuvası, hava yarığı
pah(go,.006,2,.75)
ks=kesit([(x,yk(w,1.085,1.085,a_)) for x,w,a_ in((-1.822,HW,.44),(-2.9,HW,.44),(-3.9,HW,.46),(-4.06,HW*.988,.50))],'boya')
for s in(-1,1): oy(ks,don((-DB,s*(HW-.10),RT+.03),'y',[(.450,-.24),(.450,.24)],'siyah',44))
oy(ks,kutu((-2.945,0,.95),(2.12,1.70,.62),'kasa',0));pah(ks,.006,2,.75)
def yol(P,r_,ad,kapali=True,n=6):                                              # yol boyunca ince boru: cam lastiği, çamurluk dudağı, ayna kolu
    P=[np.array(p,float) for p in P];m=len(P);V=[];F=[]
    for i,p in enumerate(P):
        t=(P[(i+1)%m]-P[i-1]) if kapali or 0<i<m-1 else (P[1]-P[0] if i==0 else P[-1]-P[-2]);t/=np.linalg.norm(t);u=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));u/=np.linalg.norm(u);w=np.cross(t,u);V+=[tuple(p+r_*(math.cos(2*math.pi*k/n)*u+math.sin(2*math.pi*k/n)*w)) for k in range(n)]
    for i in range(m if kapali else m-1):
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,((i+1)%m)*n+(k+1)%n,((i+1)%m)*n+k))
    if not kapali: F+=[tuple(range(n)),tuple(range((m-1)*n,m*n))]
    return nes('y',V,F,ad)
for s in(-1,1):
    for x in(0,-DB): yol([(x+.456*math.cos(a_),s*(HW-.004),RT+.03+.456*math.sin(a_)) for a_ in np.linspace(math.radians(8),math.radians(172),25)],.013,'boya',False)
# kabin: ince direkli, geniş camlı; tavan ağzı saçak gibi dışarı taşar
def kab(z): u=(z-1.06)/.72;w=.925-.115*u;return(-.62-.30*u,-1.785+.115*u,w)
def halka(z,b=0.,r_=.10):
    x1,x0,w=kab(z);x1-=b;x0+=b;w-=b;P=[]
    for cx,cy,a0 in((x1-r_,w-r_,0),(x0+r_,w-r_,90),(x0+r_,-w+r_,180),(x1-r_,-w+r_,270)):
        for i in range(5): f=math.radians(a0+22.5*i);P.append((cx+r_*math.cos(f),cy+r_*math.sin(f),z))
    return P
def kule(Z,ad):
    V=[];F=[];n=20
    for z,b,r_ in Z: V+=halka(z,b,r_)
    for i in range(len(Z)-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(range(n))[::-1],tuple(range((len(Z)-1)*n,len(Z)*n))];return nes('kab',V,F,ad)
kb=kule([(1.06,-.012,.09),(1.085,-.004,.09),(1.11,0,.09),(1.40,0,.09),(1.672,0,.09),(1.680,-.030,.11),(1.700,-.040,.12),(1.722,-.030,.13),(1.752,.020,.15),(1.775,.11,.17),(1.788,.24,.17)],'boya');ic=kule([(1.12,.014,.08),(1.40,.014,.08),(1.66,.014,.08)],'cam')
Rx=lambda d:np.array([[math.cos(d),0,math.sin(d)],[0,1,0],[-math.sin(d),0,math.cos(d)]])
def yuv(P,k):                                                                  # köşeleri yuvarlatılmış yol
    Q=[];n=len(P)
    for i in range(n):
        a_,b_,c_=np.array(P[i-1],float),np.array(P[i],float),np.array(P[(i+1)%n],float);p0=b_+(a_-b_)/np.linalg.norm(a_-b_)*k;p1=b_+(c_-b_)/np.linalg.norm(c_-b_)*k
        for t in(0,.25,.5,.75,1): Q.append((1-t)**2*p0+2*t*(1-t)*b_+t*t*p1)
    return Q
def pencere(P,eks,k=.07):
    Q=yuv(P,k);V=[];L=(-1.2,1.2) if eks=='y' else (0,.9) if eks=='x' else (-.9,0);m=len(Q)
    for d in L: V+=[(q_[0],d,q_[1]) if eks=='y' else (-1.2+d,q_[0],q_[1]) for q_ in Q]
    return nes('p',V,[tuple(range(m)),tuple(range(m,2*m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],'siyah')
YC=[(-.765,1.140),(-.955,1.640),(-1.600,1.640),(-1.665,1.140)];OC=[(-.815,1.130),(.815,1.130),(.735,1.650),(-.735,1.650)];AC=[(-.70,1.18),(.70,1.18),(.66,1.60),(-.66,1.60)]
oyuk();oy(kb,pencere(YC,'y'));oy(kb,pencere(OC,'x',.09));oy(kb,pencere(AC,'a'));pah(kb,.006,2,.6)
yol([(kab(z)[0]+.002-(max(abs(y)-(kab(z)[2]-.09),0)**2)*4.,y,z) for y,z in yuv(OC,.09)],.013,'siyah')            # ön cam lastiği
yol([(kab(z)[1]-.002,y,z) for y,z in yuv(AC,.07)],.011,'siyah')
for s in(-1,1):
    yol([(x,s*(kab(z)[2]+.001),z) for x,z in yuv(YC,.07)],.010,'siyah')
    yol([(-.985,s*(kab(1.15)[2]-.004),1.15),(-1.055,s*(kab(1.63)[2]-.004),1.63)],.011,'siyah',False)                                   # kelebek camın direği
_b=bmesh.new();_b.from_mesh(ic.data);bmesh.ops.delete(_b,geom=[f for f in _b.faces if abs(f.normal.z)>.8],context='FACES');_b.to_mesh(ic.data);_b.free()
# ızgara, farlar, sinyaller: köşeli krom yuvada yuvarlak far; arada krom çerçeveli tel ızgara
GX=.806
kutu((GX-.010,0,.715),(.012,1.72,.25),'siyah',0)
for z,h in((.800,.044),(.632,.040)): kutu((GX+.022,0,z),(.050,1.20,h),'krom',.013)
for z in np.linspace(.668,.768,5): kutu((GX+.010,0,z),(.018,1.18,.007),'kromk',0)
for y in np.linspace(-.575,.575,42): kutu((GX+.006,y,.717),(.014,.006,.125),'kromk',0)
for s in(-1,1):
    c=(GX,s*.715,.716);kutu((GX+.016,c[1],c[2]),(.075,.250,.232),'kromk',.040)
    don(c,'x',[(.100,.040),(.100,.060),(.094,.070),(.088,.066)],'krom',40);don(c,'x',[(.088,.050),(.088,.064),(.078,.080),(.050,.092),(.014,.097)],'far',40)
    kutu((.838,s*.725,.918),(.018,.205,.044),'krom',.006);kutu((.846,s*.725,.918),(.016,.178,.028),'sari',.005)
    kutu((-4.075,s*.905,.80),(.03,.075,.27),'kirmizi',.012);kutu((-4.075,s*.905,.645),(.03,.075,.06),'beyaz',.010)
    kutu((-.470,s*(HW+.002),.800),(.095,.010,.034),'krom',.003);kutu((-.470,s*(HW+.003),.768),(.080,.010,.022),'kirmizi',.003)               # çamurluk plakası: yazısız
def tampon(x,z,y,ters): 
    V=[];F=[];n=25;c=[(-.05,-.094),(.030,-.092),(.052,-.074),(.060,-.040),(.050,.010),(.058,.050),(.050,.078),(.030,.092),(-.05,.094)]
    for i in range(n): t=math.copysign(abs(i/(n-1)*2-1)**.72,i-(n-1)/2) if i!=(n-1)//2 else 0.;b=-.045*t*t-(.070 if abs(t)>.97 else 0)-.55*max(abs(t)-.86,0);e_=1-.42*max(abs(t)-.90,0)/.10;V+=[(x+(b+a_)*(1 if not ters else -1),t*y,z+h_*e_) for a_,h_ in c]
    m=len(c);[F.append((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j)) for i in range(n-1) for j in range(m-1)];[F.append((i*m,(i+1)*m,(i+1)*m+m-1,i*m+m-1)) for i in range(n-1)];F+=[tuple(range(m)),tuple(range((n-1)*m,n*m))];return nes('t',V,F,'tampon')
tampon(.905,.492,1.02,False);tampon(-4.10,.50,.95,True);[don((.945-.045*(y/1.02)**2,y,.502),'x',[(.013,0),(.013,.012),(.006,.018)],'krom',12) for y in(-.76,-.34,.34,.76)];[kutu((.80,s*.42,.49),(.20,.06,.10),'siyah',0) for s in(1,-1)];kutu((.74,0,.55),(.10,1.72,.10),'siyah',0);kutu((-4.166,0,.51),(.012,.32,.115),'plaka',0)
kutu((-4.066,0,.80),(.018,1.56,.46),'boya',.012);kutu((-4.085,0,.975),(.03,.22,.03),'krom',.008)                                                                # arka kapak
# teker, davlumbaz, alt takım
for x in(0,-DB):
    for s in(-1,1):
        c=(x,s*.80,RT);don(c,'y',[(.205,-.095*s),(.315,-.100*s),(.354,-.088*s),(.365,-.074*s),(.366,-.046*s),(.357,-.044*s),(.357,-.036*s),(.366,-.034*s),(.366,-.006*s),(.357,-.004*s),(.357,.004*s),(.366,.006*s),(.366,.034*s),(.357,.036*s),(.357,.044*s),(.366,.046*s),(.365,.074*s),(.354,.088*s),(.315,.100*s),(.205,.088*s)],'lastik',44,True);don(c,'y',[(.206,-.06*s),(.212,.090*s),(.204,.098*s),(.196,.090*s),(.186,.050*s),(.172,.030*s),(.150,.022*s),(.134,.040*s),(.122,.064*s),(.110,.066*s),(.100,.050*s),(.094,.020*s)],'jant',40);don(c,'y',[(.096,.0*s),(.094,.024*s),(.060,.030*s),(.058,.034*s)],'pasli',28);don(c,'y',[(.058,.02*s),(.056,.070*s),(.044,.078*s),(.040,.104*s),(.034,.110*s),(.006,.112*s)],'siyah',24);[don((x+.076*math.cos(f),s*.80,RT+.076*math.sin(f)),'y',[(.011,.028*s),(.011,.052*s)],'pasli',6) for f in np.linspace(0,2*math.pi,7)[:-1]]
        don((x,s*.66,RT+.01),'y',[(.437,-.16),(.437,.29 if s>0 else -.29)][::1],'siyah',32) if 0 else None
    don((x,0,RT),'y',[(.045,-.75),(.045,.75)],'siyah',12);don((x,0,RT),'y',[(.05,-.12),(.13,-.05),(.13,.05),(.05,.12)],'siyah',16) if x else None
kutu((-1.6,.36,.44),(4.6,.07,.13),'siyah',.01);kutu((-1.6,-.36,.44),(4.6,.07,.13),'siyah',.01);kutu((.0,0,.50),(1.2,.6,.2),'siyah',.02);kutu((-1.30,0,.47),(.95,1.5,.05),'siyah',.01);don((-2.6,.52,.36),'x',[(.03,-1.5),(.03,.9)],'krom',10);don((-2.2,.52,.36),'x',[(.08,-.3),(.09,-.26),(.09,.26),(.08,.3)],'krom',16)
for s in(-1,1): kutu((-DB,s*.735,.80),(1.02,.03,.44),'siyah',0);kutu((-DB,s*.715,.79),(1.06,.05,.36),'boya',.02);kutu((-DB,s*.80,1.005),(1.02,.19,.012),'boya',.005);kutu((0,s*.60,.70),(1.05,.03,.56),'siyah',0);kutu((0,s*.73,.90),(.94,.26,.02),'siyah',0);0
# kol, ayna, silecek, anten, kasada iş izi: ip, takoz, su bidonu
for s in(-1,1): kutu((-1.575,s*(HW+.016),1.005),(.145,.020,.022),'krom',.008);don((-1.500,s*(HW-.002),1.005),'y',[(.017,-.02),(.017,.014*s)],'krom',14);don((-1.515,s*(HW-.002),.955),'y',[(.010,-.01),(.010,.006*s)],'krom',12);yol([(-.70,s*.955,1.075),(-.735,s*1.06,1.125),(-.765,s*1.125,1.190)],.0085,'krom',False);kutu((-.70,s*.950,1.080),(.05,.05,.014),'krom',.004);don((-.765,s*1.125,1.20),'x',[(.006,.030),(.040,.026),(.072,.008),(.080,-.012),(.080,-.020)],'krom',28);don((-.765,s*1.125,1.20),'x',[(.074,-.0205),(.074,-.0225)],'beyaz',28)
for y0,y1 in((-.30,-.74),(.34,-.10)): yol([(-.585,y0,1.118),(kab(1.165)[0]+.030,(y0*.72+y1*.28),1.165)],.006,'krom',False);yol([(kab(1.150)[0]+.026,y0-.06,1.150),(kab(1.185)[0]+.024,y1,1.185)],.007,'siyah',False)
don((-.47,-.86,1.075),'z',[(.020,0),(.017,.012),(.008,.03),(.0030,.04),(.0020,.86)],'krom',10)
kutu((-2.15,-.50,.72),(.40,.36,.20),'kasa',.014);kutu((-3.5,-.60,.66),(.26,.12,.09),'kasa',.01)
# ------------------------------------------------ birleştir, UV
bpy.ops.object.select_all(action='DESELECT');D=[]
taban();gogus();pedal();korukler();koltuk();kapi()
DR=direksiyon();VT=vites()
MT=bpy.data.materials.new('DV_Kamyonet');CM=bpy.data.materials.new('DV_Cam')
for o in PAR:
    me=o.data;l=me.uv_layers.new(name='UV0');r_=o['renk'];bb=[min(v.co[i] for v in me.vertices) for i in range(3)],[max(v.co[i] for v in me.vertices) for i in range(3)]
    for f in me.polygons:
        n=f.normal
        for i in f.loop_indices:
            c=me.vertices[me.loops[i].vertex_index].co
            if r_[:2]=='i_':
                h=HR.get(o.name);d=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];a_=[(c[k]-bb[0][k])/d[k] for k in range(3)]
                l.data[i].uv=ibol(*h(c,n)) if h else ibol(r_,a_[0] if abs(n.x)<.7 else a_[1],a_[2] if abs(n.z)<.7 else a_[1]);continue
            if r_=='boya':
                u=(X0-c.x)/(X0-X1)
                if abs(n.y)>.5 and c.z<1.30 and f.center.z<1.30: w=bol('yanL' if n.y>0 else 'yanR',u,(Z1-c.z)/(Z1-Z0))
                elif abs(n.z)>.5: w=bol('ust',u,.5-c.y/2.0)
                else: w=bol('ust',.35+c.y*.18,.5+(c.z-1.)*.5)
            elif r_=='tampon': w=bol('tampon',.5-c.y/2.06,.5-(c.z-.498)/.19)
            elif r_=='far': w=bol('far',.5-(c.y-math.copysign(.715,c.y))/.185,.5-(c.z-.716)/.185)
            elif r_=='plaka': w=bol('plaka',.5-c.y/.32 if n.x<0 else 0,.5-(c.z-.51)/.115)
            else: d=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];a_=[(c[k]-bb[0][k])/d[k] for k in range(3)];w=bol(r_,a_[0] if abs(n.x)<.7 else a_[1],a_[2] if abs(n.z)<.7 else a_[1])
            l.data[i].uv=w
    me.materials.clear();me.materials.append(CM if o is ic else IC if r_[:2]=='i_' else MT);o.select_set(True)

MX=__import__('mathutils').Matrix;SM=lambda o:[setattr(f,'use_smooth',True) for f in o.data.polygons]
def keskin(o,a=.62): SM(o);b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',e.calc_face_angle(0)<a) for e in b.edges];b.to_mesh(o.data);b.free()
def birlik(L,ad):                                                              # kendi başına giden parça: direksiyon, vites (cm, sıfırda)
    C=[]
    for o in L: k=o.copy();k.data=o.data.copy();sc.collection.objects.link(k);C.append(k)
    bpy.ops.object.select_all(action='DESELECT');[k.select_set(True) for k in C];bpy.context.view_layer.objects.active=C[0];bpy.ops.object.join();k=bpy.context.object;k.name=k.data.name=ad;keskin(k);k.data.transform(MX.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');k.select_set(True)
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in k.data.polygons));bpy.data.objects.remove(k)
birlik(DR,'SM_DV_Direksiyon4');birlik(VT,'SM_DV_Vites4')
for o in DR: o.data.transform(MX.Translation((-1.035,.42,.955))@MX.Rotation(math.radians(24),4,'Y'))
for o in VT: o.data.transform(MX.Translation((-1.10,0,.47)))
for o in DR+VT: o['tek']=1
bpy.ops.object.select_all(action='DESELECT')
# sürücünün gördüğü: aynı araç, camsız, alt takımsız; direksiyon ve vites ayrı döner (SM_DV_Kabin4)
IK=[]
for o in PAR:
    if o is ic or 'tek' in o: continue
    k=o.copy();k.data=o.data.copy();sc.collection.objects.link(k);b=bmesh.new();b.from_mesh(k.data);bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_center_median().z<(.47 if o['renk'][:2]!='i_' else 0) or (o['renk'] in('lastik','jant','pasli'))],context='FACES');b.to_mesh(k.data);b.free()
    if len(k.data.polygons): IK.append(k)
    else: bpy.data.objects.remove(k)
[k.select_set(True) for k in IK];bpy.context.view_layer.objects.active=IK[0];bpy.ops.object.join();K4=bpy.context.object;K4.name=K4.data.name='SM_DV_Kabin4';keskin(K4);print('Kabin4 üçgen',sum(len(p.vertices)-2 for p in K4.data.polygons),[m.name for m in K4.data.materials])
if 'bak' not in sys.argv: pass
K4.hide_render=True;bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in PAR];bpy.context.view_layer.objects.active=PAR[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name='SM_DV_Kamyonet'
for f in o.data.polygons: f.use_smooth=True
b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',e.calc_face_angle(0)<.62) for e in b.edges];b.to_mesh(o.data);b.free()
gp=bpy.data.meshes.new('gp');gp.from_pydata([(-4.45,-1.35,.012),(1.15,-1.35,.012),(1.15,1.35,.012),(-4.45,1.35,.012)],[],[(0,1,2,3)]);l=gp.uv_layers.new(name='UV0');[setattr(l.data[i],'uv',t) for i,t in enumerate(((0,0),(1,0),(1,1),(0,1)))];gp.materials.append(bpy.data.materials.new('TN_Golge'));go_=bpy.data.objects.new('gp',gp);sc.collection.objects.link(go_)      # yerdeki temas gölgesi
bpy.ops.object.select_all(action='DESELECT');go_.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();o=bpy.context.object
cv2.imwrite(K+'T_DV_Kamyonet.png',A);print('üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),[tuple(round(c,2) for c in o.bound_box[i]) for i in(0,6)])
if 'bak' in sys.argv:
    im=bpy.data.images.load(K+'T_DV_Kamyonet.png');im.alpha_mode='CHANNEL_PACKED';MT.use_nodes=True;t=MT.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);t.links.new(x.outputs[1],p.inputs['Roughness']);p.inputs['Metallic'].default_value=.15;im2=bpy.data.images.load(K+'T_DV_KamyonetIc.png');im2.alpha_mode='CHANNEL_PACKED';IC.use_nodes=True;t=IC.node_tree;p2=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im2;t.links.new(x.outputs[0],p2.inputs[0]);t.links.new(x.outputs[1],p2.inputs['Roughness']);CM.use_nodes=True;_p=CM.node_tree.nodes['Principled BSDF'];_p.inputs['Alpha'].default_value=.22;_p.inputs['Roughness'].default_value=.05;_p.inputs[0].default_value=(.3,.4,.45,1)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];sk=w.node_tree.nodes.new('ShaderNodeTexSky');w.node_tree.links.new(sk.outputs[0],bg.inputs[0]);sk.sun_elevation=.6;sk.sun_rotation=2.4;bg.inputs[1].default_value=.055
    bpy.ops.mesh.primitive_plane_add(size=60);z=bpy.context.object;zm=bpy.data.materials.new('z');zm.use_nodes=True;zm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.16,.16,.155,1);z.data.materials.append(zm)
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;c.lens=38;from mathutils import Vector
    sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.render.resolution_x=1100;sc.render.resolution_y=620;sc.view_settings.view_transform='AgX';S=[]
    for i,e in enumerate(((3.05,-3.55,1.72),(-7.6,-4.4,2.2),(-1.42,.42,1.41),(-1.60,.80,1.52))): q.location=e;q.rotation_euler=(Vector(((-1.25,0,.72),(-1.55,0,.72),(-.4,.30,1.02),(-1.05,-.30,.86))[i])-Vector(e)).to_track_quat('-Z','Y').to_euler();c.lens=(38,38,19,16)[i];c.clip_start=.02;sc.render.filepath='/tmp/x/_k%d.png'%i;bpy.ops.render.render(write_still=True);S.append(cv2.imread(sc.render.filepath))
    cv2.imwrite('/tmp/x/kamyonet.jpg',np.vstack(S));bpy.data.objects.remove(z);bpy.context.view_layer.objects.active=o
o.data.transform(__import__('mathutils').Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_Kamyonet.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')

K4.hide_render=False;K4.data.transform(MX.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');K4.select_set(True);bpy.context.view_layer.objects.active=K4
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_Kabin4.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
