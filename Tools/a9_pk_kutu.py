# POSTA KUTUSU (sahibin resmi Posta/sahip/05_posta_kutulari.jpg): çalışan yol kutusu -> Florida/Posta/SM_PK_{Govde,Kapak,Bayrak,Zarf0-6}.fbx, T_PK_Kutu.png, T_PK_Zarf.png, T_PK_M<0-5>.png (okunan mektuplar).   python3 Tools/a9_pk_kutu.py [bak]
# Ölçü: ABD yol kutusunun olağan boyu 48 x 17 x 22 cm (KABUL, ölçülmüş bir örnekten değil). Eksen: +X ağız (yola bakar), kapak menteşesi sıfırda, bayrağın mili kendi sıfırında. cm.
# Mektuplar kurgudur. Her biri yalnız doğru kalacak şeyi söyler: oyuncunun o gün ne yaptığına bağlı söz yazılmaz.
import numpy as np,cv2,math,sys
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Florida/Posta/';S=cv2.imread(K+'sahip/05_posta_kutulari.jpg').astype('f');rg=np.random.default_rng(15)
def gr(h,w,s): n=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s);return n/n.std()
def isiksiz(t,s): o=cv2.GaussianBlur(t.mean(2),(0,0),s);return t*(o.mean()/np.maximum(o,6))[...,None]
A=np.zeros((1024,1024,3),'f');A[:]=(150,146,138)
# sac: resmin kendi galvanizinden yamalar, geçişleri yumuşak
kay=isiksiz(S[320:462,1190:1405],30);kay=cv2.resize(kay,None,fx=1.75,fy=1.75,interpolation=cv2.INTER_CUBIC);H,W=720,640;o=np.zeros((H,W,3),'f');w_=np.zeros((H,W),'f');p=170;pen=np.outer(np.hanning(p+2)[1:-1],np.hanning(p+2)[1:-1]).astype('f')+1e-3
for y in range(-60,H,62):
    for x in range(-60,W,62):
        a=int(rg.integers(0,kay.shape[0]-p));b=int(rg.integers(0,kay.shape[1]-p));t=kay[a:a+p,b:b+p];t=t[::-1] if rg.random()<.5 else t;t=t[:,::-1] if rg.random()<.5 else t;y0,x0=max(y,0),max(x,0);y1,x1=min(y+p,H),min(x+p,W);t=t[y0-y:y1-y,x0-x:x1-x];q=pen[y0-y:y1-y,x0-x:x1-x]**2;o[y0:y1,x0:x1]+=t*q[...,None];w_[y0:y1,x0:x1]+=q
sac=o/w_[...,None];m=sac.mean((0,1));sac=m+(sac-m)*1.9;yy=np.mgrid[0:H,0:W][0];u=np.minimum(yy,H-yy)/H;pas=1/(1+np.exp(-5*(.7*gr(H,W,16)+.5*gr(H,W,4)+2.6*np.exp(-u*34)-2.25)));sac=sac*(1-pas[...,None])+np.float32((52,82,128))*(1+.2*gr(H,W,1.3))[...,None]*pas[...,None];A[2:H-2,2:W-2]=sac[2:H-2,2:W-2]
A[2:414,644:856]=cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32([(177,202),(351,207),(351,532),(177,508)]),np.float32([(0,0),(212,0),(212,412),(0,412)])),(212,412),flags=cv2.INTER_CUBIC)
bx=(1668,158,1836,650);b=S[bx[1]:bx[3],bx[0]:bx[2]].copy();kr=((b[...,2]-b[...,1])>70).astype('uint8');kr=cv2.erode(kr,np.ones((5,5)));f=b*kr[...,None];ww=kr.astype('f')
for s in(3,9,30): bo=cv2.GaussianBlur(f,(0,0),s);bw=cv2.GaussianBlur(ww,(0,0),s);e=(ww<.5)&(bw>.004);f[e]=(bo/np.maximum(bw,1e-6)[...,None])[e];ww[e]=1
f[ww<.5]=(40,36,176);A[2:2+f.shape[0],860:860+min(f.shape[1],162)]=f[:,:162]
A[722:1022,2:302]=np.float32((62,60,56))*(1+.10*gr(300,300,20)+.05*gr(300,300,2))[...,None]      # iç yüz: loş, matlaşmış sac
A[722:1022,322:622]=np.float32((118,116,110))*(1+.07*gr(300,300,9)+.05*gr(300,300,1.5))[...,None]      # mandal, perçin, bayrak ayağı
A[722:1022,642:842]=np.vstack([cv2.resize(S[545:715,398:528],(200,300),interpolation=cv2.INTER_CUBIC)])*.92      # direğin tahtası
cv2.imwrite(K+'T_PK_Kutu.png',A.clip(0,255))
uv=lambda x,y:(x/1024,1-y/1024)
# ---- zarflar ve mektuplar
G=lambda z:ImageFont.truetype(R+'Content/Slate/Fonts/EBGaramond-Regular.ttf',z);D_=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',z)
EL='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
KA,KY=(44,42,50),(38,52,104)
ZARF=[('Halcyon Feed & Seed\nCauseway Road','Earl\nThe farm past the bridge\nPort Halcyon, Florida',0),('Harbor Office\nThe Quay','Earl, crane\nPort Halcyon, Florida',0),('','Earl\nPort Halcyon, Florida',1),('Cape Halcyon Power & Light','Occupant\nOak Street 7\nCape Halcyon, Florida',0),('Dr. Whitlow, Dentist','The pilot\nOak Street 7\nCape Halcyon, Florida',0),('','The Astronut\nthe blue house',1),('Earl, Port Halcyon, Fla.','Daniel\n214 Linden Street\nMillbrook, Ohio',1)]
im=Image.new('RGB',(1024,1152),(232,224,204))
for i,(g,a,el) in enumerate(ZARF):
    x0,y0=(i%2)*512,(i//2)*288;d=ImageDraw.Draw(im);d.rectangle([x0,y0,x0+511,y0+287],fill=((236,229,210),(226,216,190),(240,236,226))[i%3]);r=KY if el else KA;f=G(30) if el else D_(20);d.multiline_text((x0+18,y0+14),g,font=G(20) if el else D_(14),fill=r,spacing=4);d.multiline_text((x0+190,y0+128),a,font=f,fill=r,spacing=8)
    d.rectangle([x0+420,y0+18,x0+490,y0+104],fill=(250,248,240));d.rectangle([x0+427,y0+25,x0+483,y0+97],fill=((92,120,150),(150,86,70),(96,128,92))[i%3]);d.ellipse([x0+441,y0+40,x0+469,y0+68],fill=(236,226,190));d.text((x0+455,y0+84),'6c',font=G(18),fill=(250,248,240),anchor='mm')
    if i!=6: [d.arc([x0+338-6*k,y0+22-6*k,x0+400+6*k,y0+84+6*k],0,360,fill=(80,78,84),width=2) for k in(0,)];[d.line([x0+400,y0+36+k*12,x0+478,y0+34+k*12],fill=(80,78,84),width=2) for k in range(4)];d.text((x0+369,y0+53),'JUL\n%d'%(12+i%3),font=G(15),fill=(80,78,84),anchor='mm',align='center')
cv2.imwrite(K+'T_PK_Zarf.png',cv2.cvtColor((np.asarray(im).astype('f')+gr(1152,1024,1.)[...,None]*2.2).clip(0,255).astype('uint8'),cv2.COLOR_RGB2BGR))
YAZI=[
 ('HALCYON FEED & SEED','14 July 1969',"Laying mash, 50 lb.\nCracked corn, 25 lb.\nOne rooster, on trial.\n\nPayment is due for the mash and the corn.\n\nThe trial of the rooster ended in March. We take it that you are satisfied, or that he is. We do not want him back.",'The management',0),
 ('HARBOR OFFICE','15 July 1969',"To all crane men.\n\nThere will be no lifting on Wednesday morning. Nobody on this quay will be looking at the hook, and I will not have a load in the air over men who are looking at something else.\n\nBring a chair.",'Gus',0),
 ('','',"Got your letter.\n\nI read it twice, and then I walked around the block and read it again.\n\nI still have the glove.",'D.',1),
 ('CAPE HALCYON POWER & LIGHT','14 July 1969',"Our meter reader reports that the lamp in your bedroom has burned all night for five nights.\n\nThis is not a complaint. We sell the stuff.\n\nHe asks us to say that he hopes you get some sleep.",'Accounts',0),
 ('DR. WHITLOW, DENTIST','15 July 1969',"You are due for your half-yearly visit.\n\nWe understand from the newspaper that you may be away. Please note that the teeth go with you.\n\nTelephone when you are back.",'R. Whitlow',0),
 ('','',"Dear Astronut\n\nMy mother says you live on our street. I lost a red balloon on Monday. It went straight up.\n\nIf you pass it can you say hello. You do not have to bring it back.",'Tom, 7',1)]
def sar(d,t,f,w):
    o=[]
    for par in t.split('\n'):
        s=''
        for k in par.split():
            if d.textlength((s+' '+k).strip(),font=f)>w: o.append(s);s=k
            else: s=(s+' '+k).strip()
        o.append(s)
    return o
for i,(b,g,t,im_,el) in enumerate(YAZI):
    W2,H2=900,1260;q=Image.new('RGB',(W2,H2),((238,231,212),(240,237,228))[el]);d=ImageDraw.Draw(q);y=90
    if el: [d.line([0,y9,W2,y9],fill=(176,196,214),width=2) for y9 in range(150,H2,62)];d.line([92,0,92,H2],fill=(214,140,136),width=2)
    if b: d.text((W2/2,y),b,font=ImageFont.truetype(EL,38),fill=KA,anchor='mm');d.line([90,y+40,W2-90,y+40],fill=KA,width=3);d.text((W2-90,y+84),g,font=G(34),fill=KA,anchor='rm');y=270
    else: y=160
    f=G(52 if el else 44);l=62 if el else 56
    for k in sar(d,t,f,W2-(200 if el else 180)): assert y<H2-150,(i,'sigmadi');d.text((112 if el else 90,y),k,font=f,fill=KY if el else KA);y+=l
    d.text((W2-110,y+46),im_,font=G(60 if el else 48),fill=KY if el else KA,anchor='rm');d.text((W2/2,H2-30),'Fiction. A letter of the Aether9 story.',font=G(22),fill=(150,144,132),anchor='mm')
    a=np.asarray(q).astype('f')+gr(H2,W2,1.)[...,None]*2.+gr(H2,W2,60)[...,None]*1.6;yy=np.arange(H2)[:,None]
    for kt in(H2/3,2*H2/3): a+=(np.exp(-((yy-kt)/4.)**2)*10-np.exp(-((yy-kt-8)/7.)**2)*12)[...,None]
    cv2.imwrite(K+'T_PK_M%d.png'%i,cv2.cvtColor(a.clip(0,255).astype('uint8'),cv2.COLOR_RGB2BGR))
# ---- biçimler
L,Y2,ZD,N=48.,8.5,13.5,18
def kesit(r=0.): return [(-Y2+r,r)]+[(-(Y2-r)*math.cos(a),ZD+(Y2-r)*math.sin(a)) for a in np.linspace(0,math.pi,N+1)]+[(Y2-r,r)]
class B:
    def __init__(s): s.V,s.F,s.U=[],[],[]
    def q(s,P,T): k=len(s.V);s.V+=[tuple(map(float,p)) for p in P];s.F.append(tuple(range(k,k+len(P))));s.U.append(T)
    def ku(s,c,b,T=(330,730,40,40)):
        x,y,z=c;a,e,h=[v/2 for v in b];t=[uv(T[0],T[1]),uv(T[0]+T[2],T[1]),uv(T[0]+T[2],T[1]+T[3]),uv(T[0],T[1]+T[3])];n=np.array
        for n_,u in(((1,0,0),(0,1,0)),((-1,0,0),(0,-1,0)),((0,1,0),(-1,0,0)),((0,-1,0),(1,0,0)),((0,0,1),(1,0,0)),((0,0,-1),(-1,0,0))): n1=n(n_)*(a,e,h);u1=n(u);v1=np.cross(n_,u);u2=u1*(a,e,h);v2=v1*(a,e,h);s.q([n(c)+n1-u2-v2,n(c)+n1+u2-v2,n(c)+n1+u2+v2,n(c)+n1-u2+v2],t)
    def silin(s,p,ek,r,h,T=(470,860,60,60),m=12):
        p=np.array(p,float);ek=np.array(ek,float);a=np.cross(ek,(0,0,1) if abs(ek[2])<.9 else (1,0,0));a/=np.linalg.norm(a);b=np.cross(ek,a);H=[(math.cos(t),math.sin(t)) for t in np.linspace(0,2*math.pi,m,endpoint=False)];t=uv(T[0]+T[2]/2,T[1]+T[3]/2)
        for i in range(m): (c0,s0),(c1,s1)=H[i],H[(i+1)%m];s.q([p+r*(a*c0+b*s0),p+r*(a*c1+b*s1),p+r*(a*c1+b*s1)+ek*h,p+r*(a*c0+b*s0)+ek*h],[t]*4)
        s.q([p+ek*h+r*(a*c+b*s_) for c,s_ in H],[t]*m)
def govde():
    g=B();P=kesit();top=sum(math.dist(a,b) for a,b in zip(P,P[1:]));s=0
    for (y0,z0),(y1,z1) in zip(P,P[1:]):
        d=math.dist((y0,z0),(y1,z1));v0,v1=4+712*s/top,4+712*(s+d)/top;s+=d
        for xa,xb,e in((0.,-1.2,.35),(-1.2,-L+1.2,0.),(-L+1.2,-L,.35)):      # iki ucunda kıvrılmış kenar
            k=lambda y,z,e:(y*(1+e/Y2),z+(e if z>ZD else (0 if z<.1 else e*.5)));(ya,za),(yb,zb)=k(y0,z0,e),k(y1,z1,e);ua,ub=4+632*-xa/L,4+632*-xb/L;g.q([(xa,ya,za),(xb,ya,za),(xb,yb,zb),(xa,yb,zb)],[uv(ua,v0),uv(ub,v0),uv(ub,v1),uv(ua,v1)])
            if e:
                xi=xb if xa==0. else xa;g.q([(xi,ya,za),(xi,y0,z0),(xi,y1,z1),(xi,yb,zb)],[uv(340,740)]*4)
    I=kesit(.35)
    for (y0,z0),(y1,z1) in zip(I,I[1:]): g.q([(0,y1,z1),(-L+.4,y1,z1),(-L+.4,y0,z0),(0,y0,z0)],[uv(10,730),uv(290,730),uv(290,800),uv(10,800)]);
    for (y0,z0),(y1,z1),(Y0,Z0),(Y1,Z1) in zip(I,I[1:],P,P[1:]): e=.35;k=lambda y,z:(y*(1+e/Y2),z+(e if z>ZD else (0 if z<.1 else e*.5)));(A0,B0),(A1,B1)=k(Y0,Z0),k(Y1,Z1);g.q([(0,A0,B0),(0,A1,B1),(0,y1,z1),(0,y0,z0)],[uv(340,740),uv(360,740),uv(360,760),uv(340,760)])
    g.q([(0,-Y2+.35,.35),(-L+.4,-Y2+.35,.35),(-L+.4,Y2-.35,.35),(0,Y2-.35,.35)],[uv(10,810),uv(290,810),uv(290,1010),uv(10,1010)]);g.q([(-L+.4,y,z) for y,z in I],[uv(150+y*14,1000-z*10) for y,z in I])
    g.q([(-L,y*(1+.35/Y2),z+(.35 if z>ZD else 0)) for y,z in P][::-1],[uv(748+y*11.5,412-z*17.6 if 0 else 640-z*20) if 0 else uv(320+y*24,560-z*18) for y,z in P][::-1]);g.q([(0,-Y2,0),(0,Y2,0),(-L,Y2,0),(-L,-Y2,0)],[uv(10,810),uv(290,810),uv(290,1010),uv(10,1010)])
    # sacın yönü: dış yüz dışarı, iç yüz içeri bakar. Bütün kabuk terstti: oyunda kutunun loş içi dışarıdan görünüyor, kutu kapkara duruyordu (cv8, 29 Aralık)
    C_=np.array((-L/2,0,ZD*.6))
    for i,f in enumerate(g.F):
        Q=np.array([g.V[k] for k in f]);n_=sum((np.cross(Q[j]-Q[0],Q[j+1]-Q[0]) for j in range(1,len(Q)-1)),np.zeros(3));T_=np.mean(g.U[i],0);ic=T_[0]<.30 and T_[1]<.30;dis=n_@(Q.mean(0)-C_)>0
        if dis==ic: g.F[i]=f[::-1];g.U[i]=g.U[i][::-1]
    for x in np.linspace(-4,-L+4,6): [g.silin((x,t*Y2,1.6),(0,t,0),.32,.18,m=8) for t in(-1,1)]
    g.ku((-6.5,-Y2-.55,9.2),(3.4,1.1,3.6));g.silin((-6.5,-Y2-1.1,9.2),(0,-1,0),.42,.75,m=10)      # bayrağın ayağı ve mili
    g.ku((-1.6,0,ZD+Y2+.55),(4.2,2.0,.22));g.ku((.35,0,ZD+Y2+1.35),(.22,2.0,1.8));return g
def kapak():      # kapalı duruşta x=0..0,9; alt menteşe eksende
    g=B();P=[(y*1.06,z*1.03+(-.2 if z<.1 else 0)) for y,z in kesit()];t=lambda y,z:uv(750+y*11.4,412-(z+.3)*17.8)
    g.q([(.95,y,z) for y,z in P][::-1],[t(y,z) for y,z in P][::-1]);g.q([(.80,y,z) for y,z in P],[uv(150+y*14,1000-z*10) for y,z in P])
    for (y0,z0),(y1,z1) in zip(P+[P[0]],(P+[P[0]])[1:]): g.q([(.95,y0,z0),(.95,y1,z1),(-.9,y1,z1),(-.9,y0,z0)],[uv(340,740),uv(360,740),uv(360,760),uv(340,760)]);g.q([(.80,y0*.985,z0*.99+.1),(-.9,y0*.985,z0*.99+.1),(-.9,y1*.985,z1*.99+.1),(.80,y1*.985,z1*.99+.1)],[uv(20,900)]*4)
    g.ku((1.15,0,ZD+Y2-1.6),(.3,1.9,5.2));g.ku((1.7,0,ZD+Y2+.9),(1.3,1.7,.25));[g.silin((1.3,0,z),(1,0,0),.35,.2,m=8) for z in(18.4,20.2)];[g.silin((0,s*(Y2+.5),.6),(0,s,0),.8,.35,m=12) for s in(-1,1)];return g
def bayrak():      # resmin kendi biçimi; mil sıfırda, kol +Z, levha geriye (-X)
    x0,y0,x1,y1=bx;ol=19.5/((y1-y0)-22);mx,my=1700-x0,612-y0;C=[(1677,628),(1690,644),(1708,644),(1725,628),(1722,316),(1732,306),(1815,297),(1828,285),(1829,196),(1818,183),(1692,163),(1680,172)];g=B();Q=[((x-x0-mx)*ol,(my-(y-y0))*ol) for x,y in C];T=[uv(860+min(x-x0,160),2+y-y0) for x,y in C]
    g.q([(-a,-.14,b) for a,b in Q],T);g.q([(-a,.14,b) for a,b in Q][::-1],T[::-1])
    for i in range(len(Q)): (a0,b0),(a1,b1)=Q[i],Q[(i+1)%len(Q)];g.q([(-a0,-.14,b0),(-a0,.14,b0),(-a1,.14,b1),(-a1,-.14,b1)],[T[i]]*2+[T[(i+1)%len(Q)]]*2)
    g.silin((0,-.14,0),(0,-1,0),.6,.35,m=12);return g
def direk():      # 9 x 9 cm tahta direk, üstünde tabla; yer sıfırda, tablanın üstü 104 cm (kapak arabanın penceresinden açılır)
    g=B();b=4.5
    for (p,q_) in(((-b,-b),(b,-b)),((b,-b),(b,b)),((b,b),(-b,b)),((-b,b),(-b,-b))): [g.q([(*p,z0),(*q_,z0),(*q_,z1),(*p,z1)],[uv(646,1018),uv(740,1018),uv(740,726),uv(646,726)]) for z0,z1 in((-45.,25.),(25.,102.))]
    g.ku((0,0,103.),(44.,15.,2.),(646,730,190,60));return g
def zarf(i):
    g=B();x0,y0=(i%2)*512+3,(i//2)*288+3;t=lambda x,y:(x/1024,1-y/1152);a,b,h=8.25,4.65,.16;g.q([(-b,-a,h),(b,-a,h),(b,a,h),(-b,a,h)],[t(x0,y0+282),t(x0,y0),t(x0+506,y0),t(x0+506,y0+282)]);w=t(x0+60,y0+200)
    g.q([(-b,a,-h),(b,a,-h),(b,-a,-h),(-b,-a,-h)],[w]*4)
    for (p,q_) in(((-b,-a),(b,-a)),((b,-a),(b,a)),((b,a),(-b,a)),((-b,a),(-b,-a))): g.q([(*p,-h),(*q_,-h),(*q_,h),(*p,h)],[w]*4)
    return g
M=dict(Govde=govde(),Kapak=kapak(),Bayrak=bayrak(),Direk=direk(),**{'Zarf%d'%i:zarf(i) for i in range(7)})
import bpy,bmesh
def orgu(ad,g,kay=(0,0,0)):      # Unreal'in y'si Blender'ın -y'sidir
    me=bpy.data.meshes.new(ad);me.from_pydata([((x+kay[0])*.01,-(y+kay[1])*.01,(z+kay[2])*.01) for x,y,z in g.V],[],[f[::-1] for f in g.F]);u=me.uv_layers.new(name='UV0');u.data.foreach_set('uv',np.float32([c for T in g.U for c in T[::-1]]).ravel());b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.00004);b.to_mesh(me);b.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(32));return me
for ad,g in M.items():
    bpy.ops.wm.read_factory_settings(use_empty=True);me=orgu(ad,g);me.materials.append(bpy.data.materials.new('PK'));o=bpy.data.objects.new('SM_PK_'+ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+'SM_PK_%s.fbx'%ad,use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',use_tspace=False,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,bake_anim=False);print(ad,len(me.polygons))
if 'bak' in sys.argv:
    from mathutils import Vector,Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;MT={}
    for d in('Kutu','Zarf'): mt=bpy.data.materials.new(d);mt.use_nodes=True;nt=mt.node_tree;i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(K+'T_PK_%s.png'%d);nt.links.new(i.outputs[0],nt.nodes['Principled BSDF'].inputs[0]);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.5;MT[d]=mt
    for kx,ac in((0,0),(75,1)):
        for ad in('Govde','Kapak','Bayrak','Zarf0'):
            if ad=='Zarf0' and not ac: continue
            me=orgu(ad,M[ad]);me.materials.append(MT['Zarf' if ad[0]=='Z' else 'Kutu']);o=bpy.data.objects.new(ad,me);sc.collection.objects.link(o);p=dict(Bayrak=(-6.5,-9.9,9.2),Zarf0=(-6,0,.7)).get(ad,(0,0,0));r=Matrix()
            if ad=='Kapak' and ac: r=Matrix.Rotation(math.radians(112),4,'Y')
            if ad=='Bayrak' and not ac: r=Matrix.Rotation(math.radians(-90),4,'Y')
            o.matrix_world=Matrix.Translation(((p[0])*.01,-(p[1]-kx)*.01,p[2]*.01))@r
    cd=bpy.data.cameras.new('c');cd.lens=60;c=bpy.data.objects.new('c',cd);c.location=(1.5,1.25,.62);c.rotation_euler=(Vector((-.12,.36,.08))-c.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(c);sc.camera=c
    for v,e in(((.6,.8,.9),3.2),((1,-.3,.4),1.)): l=bpy.data.lights.new('s','SUN');l.energy=e;lo=bpy.data.objects.new('s',l);lo.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(lo)
    sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=1300,760;sc.view_settings.view_transform='Standard';sc.render.filepath='/tmp/pk.png';bpy.ops.render.render(write_still=True)
    Image.fromarray(np.hstack([cv2.cvtColor(cv2.imread(K+'T_PK_M%d.png'%i),cv2.COLOR_BGR2RGB) for i in range(6)])).resize((2160,504)).save('/tmp/pk_m.png')
