# Motor havuzunun kamyoneti (sahibin medya paketi 34'ten esin; çizgisi bizimdir, gerçek bir marka değildir) -> Paket/Dis/SM_DV_{Kamyonet,Kabin4}.fbx + T_DV_Kamyonet.png.   python3 Tools/a9_dv_kamyonet.py [bak]
# +X ön, +Y sol, metre, ön dingil x=0, yer z=0. Dingil arası 2,92; boy 4,95; en 1,96; yükseklik 1,80; lastik yarıçapı ,365. Gövde kesitlerden örülür, çamurluk ve kasa oyulur, kenarlar yuvarlanır.
import bpy,bmesh,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(1966);F_=lambda z:ImageFont.truetype(R+'Content/Slate/Fonts/BarlowCondensed-Medium.ttf',z)
DB,NO,TA,HW,RT=2.92,.86,1.17,.98,.365
g=lambda h,w,s:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s))
# ------------------------------------------------ doku: yan (x,z), üst (x,y), ufak renkler. Alfa: parlaklık (küçük: parlak)
A=np.zeros((2048,2048,4),'uint8');A[:]=(120,132,128,150);Y={};BOY=(104,122,112)             # gri yeşil boya
def koy(ad,t,x,y,a): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=np.clip(a,0,255);Y[ad]=(x,y,w,h)
X0,X1,Z0,Z1=NO,-DB-TA,.25,1.35;PX=400.;W=int((X0-X1)*PX);H=int((Z1-Z0)*PX);px=lambda x:(X0-x)*PX;pz=lambda z:(Z1-z)*PX
def boya(h,w,yer=None):
    t=np.float32(BOY)[None,None]*(1+.035*g(h,w,60)+.018*g(h,w,9)+.012*g(h,w,1.2))[...,None];a=112+8*g(h,w,20)
    if yer is not None:                                                        # alttan yukarı toz ve çamur sıçraması
        k=np.clip((yer-(.62+.06*g(h,w,30)))/.38,0,1)**1.4;k=np.clip(k*(.85+.35*g(h,w,5)),0,1)[...,None];t=t*(1-.62*k)+np.float32((104,128,146))*.62*k;a=a+90*k[...,0]
    c=(g(h,w,1.1)+.6*g(h,w,5))>3.0;t[c]=np.float32((58,74,104));a=np.where(c,220,a);return t,a
def yan(sol):
    y=np.linspace(0,1,H)[:,None]*np.ones((1,W));t,a=boya(H,W,y);L=lambda p,c,k:cv2.polylines(t,[np.int32([(px(x)*8,pz(z)*8) for x,z in p])],False,c,k,cv2.LINE_AA,3)
    for p in([(-.66,1.02),(-.655,.60),(-.70,.46)],[(-1.66,1.02),(-1.665,.46)],[(-.70,.455),(-1.665,.455)],[(-1.80,1.05),(-1.80,.42)],[(-.52,1.03),(-.52,.80),(-.44,.70)]): L(p,(20,24,24),4);L([(x-.006,z) for x,z in p],(140,156,150),1)
    L([(.70,.925),(-1.80,.905),(-4.05,.905)],(62,74,70),3);L([(.70,.935),(-1.80,.915),(-4.05,.915)],(150,168,160),2)               # omuz çizgisi
    for r in((-.655,.62),(-.655,.90),(-1.80,.44),(-3.9,.52),(.55,.55)):                                                             # pas akıntısı
        x,z=px(r[0]),pz(r[1]);u=np.arange(W)[None]-x;v=np.arange(H)[:,None]-z;m=np.exp(-(u/5.)**2)*np.exp(-np.maximum(v,0)/34.)*(v>-2)*np.clip(.7+.5*g(H,W,2),0,1)*.75;t=t*(1-m[...,None])+np.float32((38,66,112))*m[...,None]
    im=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(im);s=1 if sol else -1
    for q,(xt,zt,b) in {'CAPE HALCYON':(-1.16,.795,46),'MOTOR POOL':(-1.16,.70,34),'08':(-1.16,.60,50)}.items(): d.text((px(xt)*2,pz(zt)*2),q,font=F_(b*2),fill=255,anchor='mm')
    m=np.asarray(im.resize((W,H),Image.LANCZOS)).astype('f')/255
    if not sol: c=int(px(-1.16));m2=np.zeros_like(m);m2[:,c-200:c+200]=m[:,c-200:c+200][:,::-1];m=m2
    m=(m*np.clip(1.0-.45*(g(H,W,1.4)>1.0),0,1)*.88)[...,None];return t*(1-m)+np.float32((206,220,222))*m,a
t,a=yan(True);koy('yanL',t,0,0,a);t,a=yan(False);koy('yanR',t,0,H+4,a)
h=int(2*PX*.5);t,a=boya(400,1980);t=t*1.03+np.float32((8,10,10));cv2.line(t,(int(px(.62)*1.0),200),(int(px(-.45)),200),(80,94,86),3,cv2.LINE_AA);koy('ust',t,0,2*H+8,a)
YU=2*H+8+404;i=0
for ad,c,al in(('krom',(150,154,154),58),('siyah',(26,26,27),190),('cam',(44,40,34),30),('lastik',(34,35,37),225),('jant',(176,200,208),130),('beyaz',(214,222,224),60),('sari',(40,130,232),70),('kirmizi',(36,30,150),70),('kasa',(84,98,92),200),('izgara',(120,126,124),110)):
    t=np.float32(c)[None,None]*(1+.05*g(90,180,8)+.03*g(90,180,1.5))[...,None]
    if ad in('krom','jant'): p=(g(90,180,2.2)>2.5)[...,None];t=np.where(p,np.float32((60,84,120)),t)
    if ad=='kasa': p=(g(90,180,1.4)>.9)[...,None];t=np.where(p,np.float32((66,84,110)),t);[cv2.line(t,(0,y),(180,y),(50,60,58),2) for y in range(9,90,18)]
    koy(ad,t,(i%10)*200,YU+(i//10)*94,np.full((90,180),al));i+=1
t=np.full((120,340,3),(214,220,222),'f');im=Image.new('L',(340,120),0);d=ImageDraw.Draw(im);d.text((170,38),'CAPE HALCYON',font=F_(36),fill=255,anchor='mm');d.text((170,86),'MP 08',font=F_(54),fill=255,anchor='mm');m=np.asarray(im).astype('f')[...,None]/255;koy('plaka',t*(1-m)+np.float32((70,44,30))*m,0,YU+100,120)
print('doku satır sonu',YU+220);assert YU+220<=2048
bol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/2048,1-(y+2+min(max(b_,0),1)*(h-4))/2048))(*Y[ad])
# ------------------------------------------------ gövde
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;PAR=[]
def nes(ad,V,F,m):
    me=bpy.data.meshes.new(ad);me.from_pydata(V,[],F);o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);o['renk']=m;b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();PAR.append(o);return o
def uyg(o):
    bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def pah(o,w=.012,s=2,a=.6): m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=s;m.limit_method='ANGLE';m.angle_limit=a;m.harden_normals=False;uyg(o);return o
def oy(o,k,tur='DIFFERENCE'): m=o.modifiers.new('x','BOOLEAN');m.operation=tur;m.object=k;m.solver='EXACT';uyg(o);PAR.remove(k);bpy.data.objects.remove(k)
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
# yan kesit: eşik, bombe, omuz çizgisi, üst. Kaput ortada hafif sırtlı; burun öne yatık ve içe döner
def yk(w,ust,sirt,alt=.44): return [(w*.90,alt),(w*.965,alt+.08),(w*.998,.68),(w,.82),(w*.990,.905),(w*.955,.945),(w*.925,ust-.030),(w*.86,ust-.004),(w*.72,ust-.012),(w*.66,sirt-.010),(w*.30,sirt),(0.,sirt+.004)]
ON=[(.80,HW*.955,.965,.965,.52),(.77,HW*.975,.995,.995,.47),(.66,HW*.992,1.018,1.022,.45),(.40,HW,1.030,1.045,.44),(0.,HW,1.040,1.066,.44),(-.30,HW,1.046,1.080,.44),(-.56,HW,1.050,1.088,.44),(-.70,HW,1.050,1.050,.44),(-1.2,HW,1.050,1.05,.44),(-1.785,HW,1.050,1.05,.44)]
go=kesit([(x,yk(w,u,s,a_)) for x,w,u,s,a_ in ON],'boya')
for s in(-1,1): oy(go,don((0,s*(HW-.10),RT+.01),'y',[(.445,-.24),(.445,.24)],'siyah',40))
oy(go,kutu((.80,0,.76),(.16,1.62,.27),'siyah',0))                                # ızgara yuvası
pah(go,.014,3,.7)
ks=kesit([(x,yk(w,1.05,1.05,a_)) for x,w,a_ in((-1.815,HW,.44),(-2.9,HW,.44),(-3.9,HW,.46),(-4.06,HW*.985,.50))],'boya')
for s in(-1,1): oy(ks,don((-DB,s*(HW-.10),RT+.01),'y',[(.445,-.24),(.445,.24)],'siyah',40))
oy(ks,kutu((-2.945,0,.92),(2.12,1.66,.60),'kasa',0));pah(ks,.012,3,.7)
# kabin: bel çizgisinden tavana daralır; cam dikmeleri gövde renginde, camlar 6 mm içeride
def kab(z): u=(z-1.04)/.74;w=.90-.115*u;return(-.62-.36*u,-1.77+.13*u,w)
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
kb=kule([(1.03,0,.10),(1.10,0,.10),(1.62,0,.10),(1.70,.004,.10),(1.745,.03,.11),(1.775,.10,.12),(1.788,.22,.13)],'boya');ic=kule([(1.12,.018,.09),(1.40,.018,.09),(1.655,.018,.09)],'cam')
Rx=lambda d:np.array([[math.cos(d),0,math.sin(d)],[0,1,0],[-math.sin(d),0,math.cos(d)]])
def pencere(P,eks):                                                            # köşeleri yuvarlak delik
    Q=[];n=len(P)
    for i in range(n):
        a_,b_,c_=np.array(P[i-1],float),np.array(P[i],float),np.array(P[(i+1)%n],float);k=.055;p0=b_+(a_-b_)/np.linalg.norm(a_-b_)*k;p1=b_+(c_-b_)/np.linalg.norm(c_-b_)*k
        for t in(0,.33,.67,1): Q.append((1-t)**2*p0+2*t*(1-t)*b_+t*t*p1)
    V=[];L=(-1.2,1.2) if eks=='y' else (0,.9) if eks=='x' else (-.9,0);m=len(Q)
    for d in L: V+=[(q_[0],d,q_[1]) if eks=='y' else (-1.2+d,q_[0],q_[1]) for q_ in Q]
    return nes('p',V,[tuple(range(m)),tuple(range(m,2*m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],'siyah')
oy(kb,pencere([(-.79,1.115),(-.985,1.625),(-1.54,1.625),(-1.625,1.115)],'y'));oy(kb,pencere([(-.76,1.12),(.76,1.12),(.69,1.635),(-.69,1.635)],'x'));oy(kb,pencere([(-.66,1.17),(.66,1.17),(.62,1.60),(-.62,1.60)],'a'));pah(kb,.007,2,.6)
# içerisi camdan görünür: tek sıra kanepe, direksiyon, dikiz aynası (yakıttan sonra araca bakınca kara kutu durmasın)
pah(kutu((-1.55,0,1.21),(.16,1.36,.36),'kasa',0),.05,3,.7);kutu((-.80,0,1.125),(.16,1.40,.05),'siyah',.01);kutu((-1.06,0,1.60),(.02,.22,.055),'krom',.006)
_V=[];_F=[];_e=math.radians(58)
for i in range(28):
    for j in range(6): a_=2*math.pi*i/28;b_=2*math.pi*j/6;_r=.195+.013*math.cos(b_);_h=.013*math.sin(b_);_x,_y=_r*math.cos(a_),_r*math.sin(a_);_V.append((-1.06+_x*math.cos(_e)-_h*math.sin(_e),.42+_y,1.16+_x*math.sin(_e)+_h*math.cos(_e)))
for i in range(28):
    for j in range(6): _F.append((i*6+j,((i+1)%28)*6+j,((i+1)%28)*6+(j+1)%6,i*6+(j+1)%6))
nes('dir',_V,_F,'siyah')
_b=bmesh.new();_b.from_mesh(ic.data);bmesh.ops.delete(_b,geom=[f for f in _b.faces if abs(f.normal.z)>.8],context='FACES');_b.to_mesh(ic.data);_b.free()
# ızgara, farlar, tampon: yatay tek çubuk ve ortada yalıçapkını kanadı gibi kırık; gerçek bir modele ait değil
kutu((.735,0,.76),(.02,1.60,.26),'siyah',0);[kutu((.755,0,z),(.022,1.10,.016),'izgara',.004) for z in(.675,.718,.804,.847)];kutu((.768,0,.761),(.03,1.60,.034),'krom',.008)
for s in(-1,1):
    don((.70,s*.655,.76),'x',[(.118,0),(.118,.075),(.104,.092)],'krom',36);don((.70,s*.655,.76),'x',[(.098,.05),(.098,.084),(.085,.098),(.050,.108),(.012,.112)],'beyaz',36)
    kutu((.79,s*.80,.60),(.03,.17,.052),'sari',.010);kutu((-4.075,s*.90,.80),(.03,.085,.26),'kirmizi',.012);kutu((-4.075,s*.90,.655),(.03,.085,.06),'beyaz',.010)
def tampon(x,z,y,ters): 
    V=[];F=[];n=17;c=[(0,-.085),(.035,-.075),(.052,-.03),(.056,.0),(.052,.03),(.035,.075),(0,.085)]
    for i in range(n): t=i/(n-1)*2-1;b=-.10*abs(t)**4;V+=[(x+(b+a_)*(1 if not ters else -1),t*y,z+h_) for a_,h_ in c]
    m=len(c);[F.append((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j)) for i in range(n-1) for j in range(m-1)];[F.append((i*m,(i+1)*m,(i+1)*m+m-1,i*m+m-1)) for i in range(n-1)];F+=[tuple(range(m)),tuple(range((n-1)*m,n*m))];return nes('t',V,F,'krom')
tampon(.815,.505,.99,False);tampon(-4.10,.50,.95,True);kutu((-4.166,0,.51),(.012,.32,.115),'plaka',0)
kutu((-4.066,0,.80),(.018,1.56,.42),'boya',.012);kutu((-4.085,0,.955),(.03,.22,.03),'krom',.008)                                                                # arka kapak
# teker, davlumbaz, alt takım
for x in(0,-DB):
    for s in(-1,1):
        c=(x,s*.80,RT);don(c,'y',[(.205,-.095*s),(.315,-.100*s),(.352,-.088*s),(.365,-.060*s),(.366,0),(.365,.060*s),(.352,.088*s),(.315,.100*s),(.205,.088*s)],'lastik',44,True);don(c,'y',[(.206,-.06*s),(.210,.090*s),(.196,.096*s),(.184,.056*s),(.150,.050*s),(.120,.066*s),(.108,.072*s)],'jant',36);[don((x+.151*math.cos(f),s*.80,RT+.151*math.sin(f)),'y',[(.017,.040*s),(.017,.0605*s)],'siyah',12) for f in np.linspace(0,2*math.pi,9)[:-1]];don(c,'y',[(.105,.04*s),(.104,.078*s),(.085,.096*s),(.04,.104*s),(.008,.106*s)],'krom',28)
        for k in range(24): f=2*math.pi*k/24;o=kutu((x+.3655*math.cos(f),s*.80,RT+.3655*math.sin(f)),(.010,.15,.030),'lastik',0,Rx(-f))
        don((x,s*.66,RT+.01),'y',[(.437,-.16),(.437,.29 if s>0 else -.29)][::1],'siyah',32) if 0 else None
    don((x,0,RT),'y',[(.045,-.75),(.045,.75)],'siyah',12);don((x,0,RT),'y',[(.05,-.12),(.13,-.05),(.13,.05),(.05,.12)],'siyah',16) if x else None
kutu((-1.6,.36,.44),(4.6,.07,.13),'siyah',.01);kutu((-1.6,-.36,.44),(4.6,.07,.13),'siyah',.01);kutu((.0,0,.50),(1.2,.6,.2),'siyah',.02);kutu((-1.30,0,.47),(.95,1.5,.05),'siyah',.01);don((-2.6,.52,.36),'x',[(.03,-1.5),(.03,.9)],'krom',10);don((-2.2,.52,.36),'x',[(.08,-.3),(.09,-.26),(.09,.26),(.08,.3)],'krom',16)
for s in(-1,1): kutu((-DB,s*.735,.80),(1.02,.03,.44),'siyah',0);kutu((-DB,s*.715,.79),(1.06,.05,.36),'boya',.02);kutu((-DB,s*.80,1.005),(1.02,.19,.012),'boya',.005);kutu((0,s*.60,.70),(1.05,.03,.56),'siyah',0);kutu((0,s*.73,.90),(.94,.26,.02),'siyah',0);kutu((-.985,s*.872,1.36),(.022,.012,.50),'krom',.004)
# kol, ayna, silecek, anten, kasada iş izi: ip, takoz, su bidonu
for s in(-1,1): kutu((-1.56,s*.988,.875),(.135,.022,.022),'krom',.008);don((-1.485,s*.988,.875),'y',[(.016,-.02),(.016,.014)],'krom',14);kutu((-.80,s*.985,1.10),(.02,.18,.012),'krom',.004);kutu((-.785,s*1.085,1.18),(.030,.135,.185),'krom',.022);kutu((-.802,s*1.085,1.18),(.006,.112,.160),'cam',0)
for y in(-.34,.22): kutu((-.655,y+.12,1.118),(.012,.44,.012),'siyah',0,Rx(.0))
don((-.60,-.86,1.05),'z',[(.012,0),(.010,.03),(.0032,.04),(.0022,.82)],'krom',8)
kutu((-2.15,-.50,.72),(.40,.36,.20),'kasa',.014);don((-3.55,.52,.62),'z',[(.15,0),(.155,.02),(.155,.40),(.14,.43),(.05,.445),(.05,.475)],'sari',24);kutu((-3.5,-.60,.66),(.26,.12,.09),'kasa',.01)
# ------------------------------------------------ birleştir, UV
bpy.ops.object.select_all(action='DESELECT');D=[]
MT=bpy.data.materials.new('DV_Kamyonet');CM=bpy.data.materials.new('DV_Cam')
for o in PAR:
    me=o.data;l=me.uv_layers.new(name='UV0');r_=o['renk'];bb=[min(v.co[i] for v in me.vertices) for i in range(3)],[max(v.co[i] for v in me.vertices) for i in range(3)]
    for f in me.polygons:
        n=f.normal
        for i in f.loop_indices:
            c=me.vertices[me.loops[i].vertex_index].co
            if r_=='boya':
                u=(X0-c.x)/(X0-X1)
                if abs(n.y)>.5 and c.z<1.30 and f.center.z<1.30: w=bol('yanL' if n.y>0 else 'yanR',u,(Z1-c.z)/(Z1-Z0))
                elif abs(n.z)>.5: w=bol('ust',u,.5-c.y/2.0)
                else: w=bol('ust',.35+c.y*.18,.5+(c.z-1.)*.5)
            elif r_=='plaka': w=bol('plaka',.5-c.y/.32 if n.x<0 else 0,.5-(c.z-.51)/.115)
            else: d=[max(bb[1][k]-bb[0][k],1e-4) for k in range(3)];a_=[(c[k]-bb[0][k])/d[k] for k in range(3)];w=bol(r_,a_[0] if abs(n.x)<.7 else a_[1],a_[2] if abs(n.z)<.7 else a_[1])
            l.data[i].uv=w
    me.materials.clear();me.materials.append(CM if o is ic else MT);o.select_set(True)
bpy.context.view_layer.objects.active=PAR[0];bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name='SM_DV_Kamyonet'
for f in o.data.polygons: f.use_smooth=True
b=bmesh.new();b.from_mesh(o.data);[e.__setattr__('smooth',e.calc_face_angle(0)<.62) for e in b.edges];b.to_mesh(o.data);b.free()
gp=bpy.data.meshes.new('gp');gp.from_pydata([(-4.45,-1.35,.012),(1.15,-1.35,.012),(1.15,1.35,.012),(-4.45,1.35,.012)],[],[(0,1,2,3)]);l=gp.uv_layers.new(name='UV0');[setattr(l.data[i],'uv',t) for i,t in enumerate(((0,0),(1,0),(1,1),(0,1)))];gp.materials.append(bpy.data.materials.new('TN_Golge'));go_=bpy.data.objects.new('gp',gp);sc.collection.objects.link(go_)      # yerdeki temas gölgesi
bpy.ops.object.select_all(action='DESELECT');go_.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();o=bpy.context.object
cv2.imwrite(K+'T_DV_Kamyonet.png',A);print('üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),[tuple(round(c,2) for c in o.bound_box[i]) for i in(0,6)])
if 'bak' in sys.argv:
    im=bpy.data.images.load(K+'T_DV_Kamyonet.png');im.alpha_mode='CHANNEL_PACKED';MT.use_nodes=True;t=MT.node_tree;p=t.nodes['Principled BSDF'];x=t.nodes.new('ShaderNodeTexImage');x.image=im;t.links.new(x.outputs[0],p.inputs[0]);t.links.new(x.outputs[1],p.inputs['Roughness']);p.inputs['Metallic'].default_value=.15;CM.use_nodes=True;_p=CM.node_tree.nodes['Principled BSDF'];_p.inputs['Alpha'].default_value=.22;_p.inputs['Roughness'].default_value=.05;_p.inputs[0].default_value=(.3,.4,.45,1)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];sk=w.node_tree.nodes.new('ShaderNodeTexSky');w.node_tree.links.new(sk.outputs[0],bg.inputs[0]);sk.sun_elevation=.6;sk.sun_rotation=2.4;bg.inputs[1].default_value=.12
    bpy.ops.mesh.primitive_plane_add(size=60);z=bpy.context.object;zm=bpy.data.materials.new('z');zm.use_nodes=True;zm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.16,.16,.155,1);z.data.materials.append(zm)
    c=bpy.data.cameras.new('c');q=bpy.data.objects.new('c',c);sc.collection.objects.link(q);sc.camera=q;c.lens=50;from mathutils import Vector
    sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.resolution_x=1100;sc.render.resolution_y=620;sc.view_settings.view_transform='AgX';S=[]
    for i,e in enumerate(((4.6,4.6,1.75),(-8.6,-4.2,2.3))): q.location=e;q.rotation_euler=(Vector((-1.55,0,.80))-Vector(e)).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/_k%d.png'%i;bpy.ops.render.render(write_still=True);S.append(cv2.imread(sc.render.filepath))
    cv2.imwrite('/tmp/x/kamyonet.jpg',np.vstack(S));bpy.data.objects.remove(z);bpy.context.view_layer.objects.active=o
o.data.transform(__import__('mathutils').Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_Kamyonet.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')

# ------------------------------------------------ sürücü yeri (SM_DV_Kabin4): minibüsün göğsü, direksiyon yeri ve koltukları -0,82 m geri, -0,25 m aşağı; önde bu aracın kaputu, arkada camdan kasası görünür
OTE=(-.82,0,-.25);me=o.data;b=bmesh.new();b.from_mesh(me);bmesh.ops.delete(b,geom=[f for f in b.faces if me.materials[f.material_index].name.startswith(('TN_Golge','DV_Cam')) or -185<f.calc_center_median().x<-59 or (f.calc_center_median().x>-59 and f.calc_center_median().z<70)],context='FACES');b.to_mesh(me);b.free();o.name=me.name='SM_DV_Kabin4'
bpy.ops.import_scene.fbx(filepath=K+'SM_DV_Kabin.fbx');v=[x for x in bpy.context.selected_objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=v;bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);k_=max(abs(c.co.x) for c in v.data.vertices);Q=100. if k_<20 else 1.;v.data.transform(__import__('mathutils').Matrix.Scale(Q,4))
b=bmesh.new();b.from_mesh(v.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_center_median().x<-96 or abs(f.calc_center_median().y)>93],context='FACES')
for q in b.verts: q.co.x+=OTE[0]*100;q.co.z+=OTE[2]*100
b.to_mesh(v.data);b.free();v.data.uv_layers[0].name='UV0';[setattr(m,'name','DV_Kabin') for m in v.data.materials]
V=[];F=[];U=[]                                                                  # arka duvar: camın çevresi dolu; tavan uzatması
def lev(p,ad='kasa'): n=len(V);V.extend([tuple(100*c for c in x) for x in p]);F.append((n,n+1,n+2,n+3));U.extend([bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
xr=-1.76
for y0,y1,z0,z1 in((.88,-.88,.35,1.17),(.84,-.84,1.60,1.72),(.88,.66,1.17,1.60),(-.66,-.88,1.17,1.60)): lev([(xr,y0,z0),(xr,y1,z0),(xr,y1,z1),(xr,y0,z1)])
lev([(-.94,.76,1.675),(-.94,-.76,1.675),(xr,-.76,1.69),(xr,.76,1.69)],'boya' if 'boya' in Y else 'beyaz')
for s_ in(-1,1): lev([(xr+.02,s_*.87,1.14),(-1.60,s_*.87,1.14),(-1.60,s_*.77,1.69),(xr+.02,s_*.77,1.69)][::s_])
for s_ in(-1,1):                                                                  # kapının üst kenarı: kol dayanan boyalı sac
    y0,y1=s_*.80,s_*.88;lev([(-.62,y0,1.155),(xr,y0,1.155),(xr,y1,1.155),(-.62,y1,1.155)][::s_],'ust');lev([(-.62,y0,1.155),(xr,y0,1.155),(xr,y0,1.10),(-.62,y0,1.10)],'ust')
w=bpy.data.meshes.new('w');w.from_pydata(V,[],F);l=w.uv_layers.new(name='UV0');[setattr(l.data[i],'uv',t) for i,t in enumerate(U)];w.materials.append(MT);wo=bpy.data.objects.new('w',w);sc.collection.objects.link(wo)
MT.name='DV_Kamyonet';bpy.ops.object.select_all(action='DESELECT');[x.select_set(True) for x in(o,v,wo)];bpy.context.view_layer.objects.active=o;bpy.ops.object.join();print('Kabin4 üçgen',sum(len(p.vertices)-2 for p in o.data.polygons),[m.name for m in o.data.materials],[u.name for u in o.data.uv_layers])
bpy.ops.export_scene.fbx(filepath=K+'SM_DV_Kabin4.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
