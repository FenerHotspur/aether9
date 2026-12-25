# Sokak eşyası ve A-9 hangarı, sahibin 25 Aralık dış mekân resimlerinden -> Paket/Dis/SM_DV_Sokak.fbx, SM_DV_Hangar.fbx + T_DV_Esya.png, T_DV_Hangar.png (A: boya 1, cam 0).  python3 Tools/a9_dv_esya.py
# Sokak: tünel ekseni, metre (x çıkış, y sol). Hangar: kendi merkezi, ön yüzü +X. NASA işaretleri Cape Halcyon olur.
import bpy,bmesh,math,glob,json,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';G_=R+'Kaynak_Varliklar/Paketler_2412/dis_1969/asil/buyuk/';K=R+'Kaynak_Varliklar/Paket/Dis/';rg=np.random.default_rng(9);yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0];F_=lambda b:ImageFont.truetype(FN,int(b));O=2576/1600
S14=cv2.imread(G_+'14_sokak.jpg');S7=cv2.imread(G_+'07_hangar.jpg');S9=cv2.imread(G_+'09_kavsak.jpg')
def ac(im,ko,en,boy,o=O): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(ko)*o,np.float32([(0,0),(en,0),(en,boy),(0,boy)])),(en,boy),flags=cv2.INTER_AREA)
A=np.zeros((2048,2048,4),'uint8');A[:]=(70,72,72,255);Y={}
def koy(ad,t,x,y,a=255): t=np.clip(t,0,255).astype('uint8')[:,:,:3];A[y:y+t.shape[0],x:x+t.shape[1],:3]=t;A[y:y+t.shape[0],x:x+t.shape[1],3]=a;Y[ad]=(x,y,t.shape[1],t.shape[0])
koy('tel_on',ac(S14,[(347,344),(481,341),(481,373),(347,377)],520,130),0,0);koy('tel_yan',ac(S14,[(252,342),(322,348),(322,377),(252,370)],520,130),524,0)
koy('alu',ac(S14,[(328,400),(342,400),(342,820),(330,820)],60,900),1048,0);koy('alupan',ac(S14,[(262,745),(328,783),(328,822),(262,792)],300,180),1112,0);koy('kapi',ac(S14,[(426,384),(489,380),(490,806),(431,818)],260,960),1420,0)
t=ac(S14,[(368,431),(415,429),(415,563),(370,566)],200,520);cv2.rectangle(t,(8,20),(150,64),(110,70,30),-1);im=Image.fromarray(t[:,:,::-1].astype('uint8'));d=ImageDraw.Draw(im);d.text((79,42),'CAPE HALCYON',font=F_(24),fill=(214,220,224),anchor='mm');koy('ankesor',np.asarray(im)[:,:,::-1],1690,0)
koy('taban',ac(S14,[(350,800),(420,778),(428,808),(352,832)],240,240),1112,184)
for i,k in enumerate(([(541,588),(832,549),(832,570),(542,610)],[(545,619),(838,577),(838,598),(546,641)],[(549,652),(844,605),(844,628),(550,675)],[(606,713),(913,659),(915,672),(606,728)])): koy('tahta%d'%i,ac(S14,k,1030,76),0,134+i*80)
koy('ayak',ac(S14,[(628,735),(664,730),(660,806),(640,808)],220,300),1112,430);koy('varil',ac(S14,[(926,566),(1047,564),(1046,738),(926,740)],520,640),0,460);koy('kapak',ac(S14,[(945,525),(962,515),(958,545),(940,548)],120,120),524,460)
koy('sandikon',ac(S14,[(1187,593),(1320,578),(1318,712),(1189,734)],420,400),650,460);koy('sandikyan',ac(S14,[(1078,574),(1186,593),(1187,733),(1078,707)],340,400),524,870);koy('halat',ac(S14,[(1125,545),(1180,560),(1180,578),(1125,564)],260,120),868,870)
koy('koni',ac(S14,[(1420,662),(1444,662),(1456,796),(1408,796)],150,420),1340,430) if 0 else koy('koni',ac(S14,[(1423,662),(1441,662),(1447,795),(1415,795)],70,420),1340,430)
koy('konid',ac(S14,[(1376,634),(1390,634),(1395,754),(1366,754)],70,420),1700,530);koy('pasli',ac(S14,[(1180,770),(1290,750),(1296,790),(1180,808)],300,140),868,994);koy('direk',ac(S14,[(142,275),(158,275),(168,625),(151,630)],70,760),1776,530);koy('govde',ac(S14,[(139,664),(182,662),(188,795),(139,797)],190,420),1850,530)
koy('sapka',ac(S14,[(225,182),(290,180),(290,192),(225,193)],300,90),868,1138)
q0=[(2070,612),(2225,655),(2065,728),(1890,690)];t=ac(S9,q0,520,520,1.).astype('f');t=t*(1+.075*cv2.GaussianBlur(rg.normal(0,1,(520,520)).astype('f'),(0,0),.8)*1.8+.05*cv2.GaussianBlur(rg.normal(0,1,(520,520)).astype('f'),(0,0),3)*6)[...,None];koy('kaldirim',t,0,1270);koy('bordur',ac(S9,[(760,552),(890,522),(892,540),(764,568)],520,80,1.),0,1794)
for i,(ad,c) in enumerate(dict(koyu=(24,24,26),lastik=(38,37,36),yesil=(38,82,58),cam=(170,176,172),beton=(150,146,136),celik=(130,132,132),mil=(70,72,74)).items()): koy(ad,np.full((90,90,3),c[::-1],'f')*(1+.05*cv2.GaussianBlur(rg.normal(0,1,(90,90)).astype('f'),(0,0),4)[...,None]*4),540+i*94,1794)
cv2.imwrite(K+'T_DV_Esya.png',A)
V=[];F=[];U=[];M=[]
def q(p,uv,m='DV_Esya'): b=len(V);V.extend([tuple(map(float,v)) for v in p]);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return ((x+k+min(max(a,0),1)*(w-2*k))/2048,(y+k+min(max(b,0),1)*(h-2*k))/2048)
def ku(c,s,ad,yz={},D=None,m='DV_Esya',cev=False):
    c=np.array(c,float);s=np.array(s,float)/2;D=np.eye(3) if D is None else D
    for no,(ax,sg) in enumerate([(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]):
        if yz.get(no,1) is None: continue
        n=np.zeros(3);n[ax]=sg;up=np.array((0,0,1.)) if ax<2 else np.array((0,1.,0));r=np.cross(up,n);T=[(-1,-1),(1,-1),(1,1),(-1,1)];uv=[bol(yz.get(no,ad),(i+1)/2,(1-j)/2) for i,j in T];q([c+D@((n+i*r+j*up)*s) for i,j in T],uv[1:]+uv[:1] if cev and no in(4,5) and s[1]>s[0] else uv,m)
def bo(a,b,r,ad,k=8,r2=None):
    a,b=np.array(a,float),np.array(b,float);r2=r if r2 is None else r2;t=(b-a)/np.linalg.norm(b-a);w=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));w/=np.linalg.norm(w);v=np.cross(t,w);c=lambda e,r_,j:e+r_*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v)
    for j in range(k): q([c(a,r,j),c(a,r,j+1),c(b,r2,j+1),c(b,r2,j)],[bol(ad,j/k,1),bol(ad,(j+1)/k,1),bol(ad,(j+1)/k,0),bol(ad,j/k,0)])
    q([c(b,r2,j) for j in range(k)],[bol(ad,.5,.5)]*k);q([c(a,r,j) for j in range(k)][::-1],[bol(ad,.5,.5)]*k)
def boru(P,r,ad,k=8): [bo(a,b,r,ad,k) for a,b in zip(P,P[1:])]
def lat(c,P,ad,k=22,ayna=True):                                          # P: (r,z,v)
    u=lambda j:abs((2*j/k)%2-1)
    for (r0,z0,v0),(r1,z1,v1) in zip(P,P[1:]):
        for j in range(k):
            f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k;C=lambda f,r,z:(c[0]+math.cos(f)*r,c[1]+math.sin(f)*r,c[2]+z);q([C(f0,r0,z0),C(f1,r0,z0),C(f1,r1,z1),C(f0,r1,z1)],[bol(ad,u(j),v0),bol(ad,u(j+1),v0),bol(ad,u(j+1),v1),bol(ad,u(j),v1)])
rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
# kaldırım: yolun sağı, x 10,5..22,5, y -6,3..-3,75; 12 cm yüksek
KX0,KX1,KY0,KY1,KH=10.5,22.5,-6.3,-3.75,.12
for i in range(5): x0,x1=KX0+i*2.4,KX0+(i+1)*2.4;q([(x0+.006,KY0,KH),(x1-.006,KY0,KH),(x1-.006,KY1-.15,KH),(x0+.006,KY1-.15,KH)],[bol('kaldirim',*v) for v in((0,1),(1,1),(1,0),(0,0))]);q([(x0,KY1-.15,KH+.01),(x1,KY1-.15,KH+.01),(x1,KY1,KH+.01),(x0,KY1,KH+.01)],[bol('bordur',*v) for v in((0,1),(1,1),(1,.1),(0,.1))]);q([(x1,KY1,0),(x0,KY1,0),(x0,KY1,KH+.01),(x1,KY1,KH+.01)],[bol('bordur',*v) for v in((0,1),(1,1),(1,.4),(0,.4))])
q([(KX0,KY0,.004+KH-.012),(KX1,KY0,KH-.008),(KX1,KY1,KH-.008),(KX0,KY1,KH-.008)],[bol('koyu',.5,.5)]*4);q([(KX0,KY1,0),(KX0,KY0,0),(KX0,KY0,KH),(KX0,KY1,KH)],[bol('beton',*v) for v in((0,1),(1,1),(1,0),(0,0))]);q([(KX1,KY0,0),(KX1,KY1,0),(KX1,KY1,KH),(KX1,KY0,KH)],[bol('beton',*v) for v in((0,1),(1,1),(1,0),(0,0))])
# telefon kulübesi: kapısı yola (+y)
cx,cy,W,H=19.9,-5.45,.90,2.16;z=KH;ku((cx,cy,z+.03),(W+.04,W+.04,.06),'alu',yz={4:'taban'});h=W/2-.03
for a in(-1,1):
    for b in(-1,1): ku((cx+a*h,cy+b*h,z+H/2),(.06,.06,H-.1),'alu')
ku((cx,cy,z+H-.03),(W+.12,W+.12,.09),'alu',yz={4:'alupan',5:'alupan'});ku((cx,cy,z+H+.03),(W-.06,W-.06,.04),'alupan')
for a,ax in((1,'x'),(-1,'x'),(-1,'y'),(1,'y')):
    c=lambda zz:(cx+a*h,cy,z+zz) if ax=='x' else (cx,cy+a*h,z+zz);s=lambda t,hh:(t,W-.12,hh) if ax=='x' else (W-.12,t,hh);no={('x',1):0,('x',-1):1,('y',1):2,('y',-1):3}[(ax,a)]
    ku(c(H-.17),s(.045,.17),'alu',yz={no:'tel_on'})
    if ax=='y' and a>0: continue
    [ku(c(zz),s(.035,.045),'alu') for zz in(.42,1.02)];ku(c(.20),s(.02,.26),'alupan')
    if not(ax=='y'): x=cx+a*h;q([(x,cy-h,z+.34),(x,cy+h,z+.34),(x,cy+h,z+H-.27),(x,cy-h,z+H-.27)],[(0,0)]*4,'DV_Cam')
ku((cx,cy-h+.02,z+1.05),(.46,.03,1.7),'alu');ku((cx,cy-h+.12,z+1.30),(.21,.16,.54),'mil',yz={2:'ankesor'});ku((cx,cy-h+.16,z+.98),(.62,.26,.025),'alu')
bo((cx-.03,cy-h+.235,z+1.24),(cx-.03,cy-h+.235,z+1.44),.017,'koyu',8);[bo((cx-.03,cy-h+.215,z+q_),(cx-.03,cy-h+.255,z+q_),.028,'koyu',10) for q_ in(1.24,1.44)];boru([(cx-.03,cy-h+.235,z+1.22),(cx-.06,cy-h+.25,z+1.06),(cx-.13,cy-h+.24,z+1.02),(cx-.15,cy-h+.20,z+1.14)],.006,'celik',5)
ku((cx-h+.05,cy+h-.30,z+1.02),(.03,.60,1.92),'alu',yz={0:'kapi',1:'kapi'})                                          # katlanır kapı içeri açık
# bank
bx,by=16.6,-5.35;z=KH
for s in(-1,1):
    X=bx+s*.68;pr=[(-.26,0),(-.12,0),(-.06,.16),(.08,.16),(.14,0),(.28,0),(.26,.22),(.22,.36),(.24,.42),(-.16,.42),(-.24,.86),(-.33,.84),(-.27,.40),(-.24,.20)]
    for sg in(-1,1):
        for tri in([0,1,2,13],[2,3,6,13],[3,4,5,6],[13,6,7,12],[12,7,8,9],[12,9,10,11]): p=[(X+sg*.055,by+pr[i][0],z+pr[i][1]) for i in tri];uv=[bol('ayak',(pr[i][0]+.35)/.65,1-pr[i][1]/.88) for i in tri];q(p if sg>0 else p[::-1],uv if sg>0 else uv[::-1])
    for (a0,b0),(a1,b1) in zip(pr,pr[1:]+pr[:1]): q([(X+.055,by+a0,z+b0),(X-.055,by+a0,z+b0),(X-.055,by+a1,z+b1),(X+.055,by+a1,z+b1)],[bol('ayak',*v) for v in((.2,.6),(.6,.6),(.6,.4),(.2,.4))])
for i,(yy,zz) in enumerate(((-.05,.44),(.09,.44),(.23,.44))): ku((bx,by+yy,z+zz),(1.72,.125,.035),'tahta%d'%[3,1,2][i])
e=math.radians(12);D=np.array([[1,0,0],[0,math.cos(e),-math.sin(e)],[0,math.sin(e),math.cos(e)]]).T
for i,(yy,zz) in enumerate(((-.150,.56),(-.178,.69),(-.206,.82))): ku((bx,by+yy,z+zz),(1.72,.035,.105),'tahta%d'%i,D=D.T)
# çöp varili
c=(14.7,-5.35,KH);lat(c,[(.27,0,1),(.285,.01,.98),(.285,.27,.66),(.297,.285,.645),(.285,.30,.63),(.285,.56,.36),(.297,.575,.345),(.285,.59,.33),(.285,.84,.04),(.30,.85,.03),(.30,.88,.0)],'varil',28);lat(c,[(.29,.88,1),(.285,.95,.8),(.25,1.05,.5),(.17,1.12,.3),(.0001,1.14,.2)],'kapak',28);ku((c[0],c[1]+.20,c[2]+1.0),(.30,.16,.20),'koyu',D=np.array([[1,0,0],[0,.94,-.34],[0,.34,.94]]))
# sandık, halat, kriko; minibüsün önünde
D=rz(math.radians(-12));sx,sy=12.0,-5.0;ku((sx,sy,KH+.38),(.92,.72,.60),'sandikyan',yz={2:'sandikon',3:'sandikon',4:'sandikyan'},D=D);[ku(np.array((sx,sy,KH+.04))+D@np.array((a*.36,0,0)),(.10,.70,.08),'tahta1',D=D) for a in(-1,0,1)]
for i in range(9):
    r=.27+.012*math.sin(i*2.3);n=26;a=np.arange(n+1)*2*math.pi/n;oz=(sx+.02+.012*math.cos(i*1.7),sy+.012*math.sin(i*1.3));boru([(oz[0]+r*math.cos(t),oz[1]+r*math.sin(t),KH+.70+i*.020+.004*math.sin(t*3+i)) for t in a],.013,'halat',6)
jx,jy=8.6,-3.05;D=rz(math.radians(200));J=lambda x,y,z:np.array((jx,jy,0))+D@np.array((x,y,z))
ku(J(0,0,.13),(.52,.17,.09),'pasli',D=D);ku(J(.22,0,.17),(.18,.20,.12),'pasli',D=D);bo(J(-.27,0,.17),J(-.27,0,.215),.06,'pasli',14);bo(J(-.27,-.16,.05),J(-.27,.16,.05),.015,'pasli');[bo(J(-.27,s*.12,.05),J(-.27,s*.17,.05),.05,'pasli',14) for s in(-1,1)];[bo(J(.27,s*.10,.04),J(.27,s*.13,.04),.04,'pasli',12) for s in(-1,1)];bo(J(.27,0,.20),J(.62,0,1.02),.014,'pasli');bo(J(.56,0,.88),J(.62,0,1.02),.019,'koyu')
# koniler
for i,(x,y,ad) in enumerate(((9.5,-2.75,'koni'),(10.2,-3.15,'koni'),(7.6,-2.85,'konid'))): ku((x,y,.02),(.36,.36,.035),'lastik',D=rz(i*.6));lat((x,y,.035),[(.125,0,1),(.118,.02,.97),(.030,.60,.03),(.026,.62,0),(.0001,.62,0)],ad,20)
# sokak lambaları
for lx,ly,dy in((22.0,-5.9,1),(6.3,6.2,-1)):
    z=KH if lx>10 else 0;ku((lx,ly,z+.02),(.42,.42,.04),'direk');lat((lx,ly,z+.04),[(.125,0,1),(.12,.10,.93),(.105,.13,.90),(.105,.68,.05),(.125,.72,.02),(.09,.78,0),(.0001,.78,0)],'govde',18);bo((lx,ly,z+.8),(lx,ly,z+2.7),.055,'direk',12);bo((lx,ly,z+2.68),(lx,ly,z+2.80),.068,'direk',12);boru([(lx,ly,z+2.75),(lx,ly,z+3.75)]+[(lx,ly+dy*(.36-.36*math.cos(t)),z+3.75+.36*math.sin(t)) for t in np.linspace(.25,math.pi,10)]+[(lx,ly+dy*.72,z+3.55)],.033,'direk',10)
    lat((lx,ly+dy*.72,z+3.16),[(.075,-.02,1),(.27,-.0,.95),(.26,.03,.8),(.11,.09,.4),(.085,.16,.3),(.085,.26,.2),(.045,.36,.1),(.034,.42,0)],'sapka',22);lat((lx,ly+dy*.72,z+3.16),[(.0001,-.22,1),(.05,-.20,.8),(.075,-.12,.5),(.075,-.02,.2)],'cam',14);[boru([(lx+.08*math.cos(t),ly+dy*.72+.08*math.sin(t),z+3.14),(lx+.08*math.cos(t),ly+dy*.72+.08*math.sin(t),z+3.02),(lx,ly+dy*.72,z+2.93)],.005,'celik',4) for t in np.arange(6)*math.pi/3]
# elektrik direkleri ve sarkan teller: yolun sağında, tünelden sahaya doğru
DX=[-2+31*i for i in range(5)];DY_=-7.4;UC=[]
for x in DX:
    bo((x,DY_,-.2),(x,DY_,9.6),.15,'tahta1',10,.11);ku((x,DY_,8.9),(.10,2.5,.12),'tahta1',cev=True);[bo((x,DY_+s*.75,8.85),(x,DY_,8.1),.022,'celik',5) for s in(-1,1)];u_=[]
    for s in(-1.1,-.45,.45,1.1): bo((x,DY_+s,8.96),(x,DY_+s,9.13),.045,'cam',8);u_.append((x,DY_+s,9.14))
    UC.append(u_+[(x,DY_+.16,7.3)])
for a,b in zip(UC,UC[1:]):
    for i,(p0,p1) in enumerate(zip(a,b)): k_=9;boru([(p0[0]+(p1[0]-p0[0])*t/k_,p0[1],p0[2]-(.55 if i<4 else .8)*4*(t/k_)*(1-t/k_)) for t in range(k_+1)],.012 if i<4 else .022,'koyu',3)
for x,y,w,h_ in((16.6,-5.3,2.6,1.3),(14.7,-5.35,1.2,1.2),(12.0,-5.,1.7,1.5),(19.9,-5.45,1.8,1.8)): q([(x-w/2,y-h_/2,KH+.013),(x+w/2,y-h_/2,KH+.013),(x+w/2,y+h_/2,KH+.013),(x-w/2,y+h_/2,KH+.013)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge')
# x 31'den sonraki yol a9_dv_yol.py'de (fotoğraftan asfalt)
def zem(x,y): w=duz(x,y);return zem0(x,y)*(1-w)+.55*w
def zem0(x,y,G=__import__('json').load(open('/home/claude/aether9/Tools/a9_dv_zemin.json'))):   # arazinin yüksekliği (tünel ekseni)
    a=min(max((x-G['x0'])/G['d'],0),G['nx']-1.001);b=min(max((y-G['y0'])/G['d'],0),G['ny']-1.001);i,j=int(a),int(b);a-=i;b-=j;g=G['g'];return (g[j][i]*(1-a)+g[j][i+1]*a)*(1-b)+(g[j+1][i]*(1-a)+g[j+1][i+1]*a)*b
def duz(x,y):                                                             # Hangar B'nin düzlüğü (Tools/a9_bh_arazi.py, A9ExpeditionWalk.cpp PlainUp ile aynı)
    r=lambda t:(lambda k:k*k*(3-2*k))(min(1.,max(0.,t)));return r((x-100)/4.8)*r((140-x)/4.8)*r((y-10)/3.2)*r((60-y)/5.4)
def fbx(ad):
    if ad in('SM_DV_Sokak','SM_DV_Yollar','SM_DV_Basin'): V[:]=[(x,y,z+zem(x,y)) for x,y,z in V]   # üsse yayılan modeller araziye oturur
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*c for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.03);[x.__setattr__('smooth',True) for x in b.faces];[e.__setattr__('smooth',e.calc_face_angle(0)<.8) for e in b.edges];b.to_mesh(me);b.free();o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(p.vertices)-2 for p in me.polygons),ml)
fbx('SM_DV_Sokak')
# ---- hangar: 48 x 40 x 45 m (kapıdaki insan kapısı 2,1 m)
V.clear();F.clear();U.clear();M.clear();A=np.zeros((2048,2048,4),'uint8');A[:]=(140,146,146,255);Y.clear()
on=ac(S7,[(400,172),(916,90),(930,856),(392,830)],1100,1030).astype('f');yan=ac(S7,[(920,90),(1190,241),(1202,812),(932,856)],916,1030)
# amblem: NASA dairesi panel rengiyle kapanır, yerine yalıçapkını
M_=cv2.getPerspectiveTransform(np.float32([(400,172),(916,90),(930,856),(392,830)]),np.float32([(0,0),(1100,0),(1100,1030),(0,1030)]));P_=lambda x,y:cv2.perspectiveTransform(np.float32([[(x,y)]]),M_)[0,0]
c0=P_(642,234);rx=(P_(706,232)[0]-P_(580,236)[0])/2;x0,x1,y0,y1=int(P_(566,240)[0])-6,int(P_(727,180)[0])+8,int(P_(727,152)[1])-8,int(P_(590,308)[1])+8
src=on[y0:y1,x0-(x1-x0)-4:x0-4] if x0-(x1-x0)-4>=0 else on[y0:y1,:x1-x0];m=np.zeros(on.shape[:2],'f');m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),3)[...,None];r=on.copy();r[y0:y1,x0:x1]=on[y0:y1,x1+2:x1+2+1][:, :]*.0+np.linspace(0,1,x1-x0)[None,:,None]*on[y0:y1,x1:x1+6].mean(1,keepdims=True)+(1-np.linspace(0,1,x1-x0)[None,:,None])*on[y0:y1,x0-6:x0].mean(1,keepdims=True)
tek=on[y0:y1,x1:min(x1+60,1100)];tek=tek-cv2.GaussianBlur(tek,(0,0),6);n_=int(math.ceil((x1-x0)/tek.shape[1]));r[y0:y1,x0:x1]+=np.hstack([tek]*n_)[:,:x1-x0];on=on*(1-m)+r*m
Q=3;im=Image.new('RGBA',(1100*Q,1030*Q),(0,0,0,0));d=ImageDraw.Draw(im);cx_,cy_=c0[0]*Q,c0[1]*Q;rr=rx*Q*1.02;ry=rr*(1030/45)/(1100/48);E_=lambda k,c:d.ellipse([cx_-rr*k,cy_-ry*k,cx_+rr*k,cy_+ry*k],fill=c);E_(1,(34,52,78,255));E_(.93,(222,220,208,255));E_(.895,(34,52,78,255))
L=lambda pts,c:d.polygon([(cx_+x/.165*rr,cy_-y/.165*ry) for x,y in pts],fill=c);L([(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)],(226,224,212,255));L([(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)],(196,116,40,255))
a_=np.asarray(im.resize((1100,1030),Image.LANCZOS)).astype('f');dal=(on.mean(2)-cv2.GaussianBlur(on.mean(2),(0,0),5))[...,None];k_=a_[...,3:]/255*np.clip(.94-.10*np.abs(cv2.GaussianBlur(rg.normal(0,1,(1030,1100)).astype('f'),(0,0),1.5)[...,None]*4),.55,.95);on=on*(1-k_)+(a_[...,2::-1]+dal*1.2)*k_
koy('on',on,0,0);koy('yan',yan,1104,0);koy('cati',ac(S7,[(710,180),(830,160),(830,205),(710,222)],500,300),0,1040);koy('kule',ac(S7,[(842,60),(918,48),(918,86),(842,96)],400,200),504,1040);koy('ek',ac(S7,[(1203,672),(1238,672),(1240,795),(1205,808)],260,500),908,1040);koy('koyu',np.full((90,90,3),50,'f'),0,1400);koy('celik',np.full((90,90,3),(150,148,144),'f'),94,1400)
cv2.imwrite(K+'T_DV_Hangar.png',A)
W,De,H=48.,40.,45.
def yuz(p,ad,ters=False,m='DV_Hangar'): q(p,[bol(ad,*v) for v in(((1,1),(0,1),(0,0),(1,0)) if ters else ((0,1),(1,1),(1,0),(0,0)))],m)
yuz([(0,-W/2,0),(0,W/2,0),(0,W/2,H),(0,-W/2,H)],'on');yuz([(0,W/2,0),(-De,W/2,0),(-De,W/2,H),(0,W/2,H)],'yan');yuz([(-De,-W/2,0),(0,-W/2,0),(0,-W/2,H),(-De,-W/2,H)],'yan',True)
yuz([(-De,W/2,0),(-De,-W/2,0),(-De,-W/2,H),(-De,W/2,H)],'cati');yuz([(0,-W/2,H),(0,W/2,H),(-De,W/2,H),(-De,-W/2,H)],'cati')
kh=lambda c,s,ad:ku(c,s,ad,m='DV_Hangar');kh((-5,W/2-5,H+2),(8,9,4),'kule');kh((-6,-14,H+.8),(3,6,1.6),'kule');kh((-6,4,H+.8),(3,6,1.6),'kule');kh((-De+3,W/2+4,8),(10,8,16),'ek');kh((.8,0,H*.665),(1.7,W+1,.35),'celik');[kh((1.6,0,H*.665+z_),(.06,W+1,.06),'celik') for z_ in(.55,1.1)]
for y_ in(-W/2,-W/2+5.6,W/2-7.6,W/2): kh((.25,y_,H/2),(.6,.5,H),'celik')
for x_ in(-.0,-8,-16,-24,-32,-40):
    for s in(-1,1): kh((x_,s*(W/2+.25),H/2),(.5,.6,H),'celik')
for s in(-1,1): [kh((x_,s*(W/2+1),z_),(9,2,.25),'celik') for x_,z_ in((-6,H*.62),(-6,H*.33),(-30,H*.62),(-30,H*.33))]
for x_,y_ in((-3,-W/2+2),(-4,2),(-20,W/2-2),(-38,W/2-2)): bo((x_,y_,H),(x_,y_,H+6),.09,'celik',5) if 0 else kh((x_,y_,H+3),(.16,.16,6),'celik')
fbx('SM_DV_Hangar');json.dump(1,open('/tmp/x.json','w'))
