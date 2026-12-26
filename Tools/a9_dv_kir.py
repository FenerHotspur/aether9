# Sahibinin kir ve iz resminden (Paketler_2612/isik_rampa/asil/4k/03_weathering_decals_pbr_4K.png) dört iz ve bunların yere, duvara serilişi:
# yağ birikintisi, lastik izi, pas ile yosun akıntısı, çam iğnesi ile meşe yaprağı -> Paket/Kir/T_DV_Kir.png + SM_DV_Kir.fbx (üs), SM_KB_Kir.fbx (kasaba).   python3 Tools/a9_dv_kir.py
# Yağ, lastik ve pas çarpan malzemedir (gölgede de doğru durur); yapraklar kesmeli, ışık alan malzeme.
import cv2,numpy as np
import os
R_='/home/claude/aether9/Kaynak_Varliklar/';KD=R_+'Paket/Kir/';os.makedirs(KD,exist_ok=True)
S=R_+'Paketler_2612/isik_rampa/asil/4k/03_weathering_decals_pbr_4K.png'
a=cv2.imread(S);T=[a[12:1066,10:1906],a[12:1066,1934:3830],a[1094:2148,10:1906],a[1094:2148,1934:3830]]
lab=lambda x:cv2.cvtColor(x,cv2.COLOR_BGR2LAB).astype(np.float32)
sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def keep(m,n=1,mn=0):
    k,lb,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8));o=np.argsort(-st[1:,4])+1
    r=np.zeros_like(m)
    for j in o[:n]:
        if st[j,4]>=mn: r[lb==j]=1
    return r
out=np.zeros((2048,2048,4),np.uint8)
H,W=T[0].shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);ex=np.minimum(X,W-1-X);ey=np.minimum(Y,H-1-Y)
kenar=lambda w,g=0:sm(np.minimum(ex,ey)+g,0,w)
rg=np.random.default_rng(3);nz=sum(cv2.resize(rg.random((H//k+2,W//k+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*w for k,w in((160,.5),(50,.3),(14,.2)))
def koy(i,rgb,al):
    # alfa dışına en yakın renk taşınır: küçülünce kenarda beton rengi kalmasın
    al=np.clip(al,0,1).astype(np.float32);w=al**2+1e-4;c=rgb.astype(np.float32);den=cv2.GaussianBlur(w,(0,0),25);f=np.dstack([cv2.GaussianBlur(c[...,k]*w,(0,0),25)/den for k in range(3)]);c=f+(c-f)*np.clip(al*2,0,1)[...,None]
    q=np.dstack([np.clip(c,0,255),al*255]);q=cv2.resize(q,(1024,1024),interpolation=cv2.INTER_AREA);out[(i//2)*1024:(i//2)*1024+1024,(i%2)*1024:(i%2)*1024+1024]=np.clip(q,0,255)
# 0 yağ
l=lab(T[0]);L=cv2.GaussianBlur(l[...,0],(0,0),7);C=np.hypot(cv2.GaussianBlur(l[...,1],(0,0),7)-129,cv2.GaussianBlur(l[...,2],(0,0),7)-134)
m=np.maximum(sm(108-L,0,14),sm(C,7,13));g=keep(cv2.morphologyEx((m>.5).astype(np.float32),cv2.MORPH_OPEN,np.ones((25,25))));cn,_=cv2.findContours(g.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);g=np.zeros_like(g);cv2.drawContours(g,cn,-1,1,-1);g=cv2.GaussianBlur(g.astype(np.float32),(0,0),5)
koy(0,T[0],g*kenar(60,(nz-.5)*60)*.97)
# 1 lastik izi
l=lab(T[1]);yer=cv2.GaussianBlur(cv2.morphologyEx(cv2.resize(l[...,0],(W//8,H//8),interpolation=cv2.INTER_AREA),cv2.MORPH_CLOSE,np.ones((31,31))),(0,0),12);yer=cv2.resize(yer,(W,H));d=yer-cv2.GaussianBlur(l[...,0],(0,0),2.2)
band=np.zeros((H,W),np.float32);b=sm(cv2.GaussianBlur(d,(0,0),18),17,30)
xs=X/W
for px,py in(((0,.2,.45,.7,1.),(.475,.335,.24,.193,.187)),((0,.2,.45,.68,.80,1.),(.93,.80,.70,.655,.648,.645))): yy=np.interp(cv2.GaussianBlur(xs,(0,0),1),px,py);band=np.maximum(band,1-sm(np.abs(Y/H-yy),.085,.115))
b=np.minimum(sm(cv2.GaussianBlur(d,(0,0),10),4,16),band);koy(1,np.full_like(T[1],(34,34,36)),sm(d,16,62)*b*.92*kenar(130))
# 2 pas ve yosun akıntısı
l=lab(T[2]);a_=cv2.GaussianBlur(l[...,1],(0,0),6)-127;b_=cv2.GaussianBlur(l[...,2],(0,0),6)-139;L=cv2.GaussianBlur(l[...,0],(0,0),6)
pas=sm(a_,2.5,9);yos=np.maximum(sm(b_,6,13)*sm(-a_,-1,2),sm(92-L,0,30)*sm(-a_,-2,1)*.8)
koy(2,T[2],np.maximum(pas*.92,yos*.8)*sm(H-1-Y,0,260)*sm(ex,0,60)*sm(Y,0,8))
# 3 yaprak ve iğne
l=lab(T[3]);c=np.hypot(l[...,1]-129,(l[...,2]-134));c=cv2.GaussianBlur(c,(0,0),1.6);m=sm(c,7.5,13);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5)))
koy(3,np.clip(T[3]*1.12,0,255),m*kenar(220,(nz-.5)*260))
cv2.imwrite(KD+'T_DV_Kir.png',out)
z=np.full((2048,2048,3),150,np.float32);al=out[...,3:]/255.;cv2.imwrite('/tmp/x/kir.jpg',cv2.resize((z*(1-al)+out[...,:3]*al).astype(np.uint8),(1000,1000)))
# ================ serme: her iz 5x5 noktalı bir örtüdür, yere ışınla oturur
import bpy,math,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector as Vv
s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();V=[];F=[];U=[];M=[];exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")])
def agac(*yer):      # (dosya, x, y, z, sola dönüş) -> tek arama ağacı, metre
    P_,G=[],[]
    for f,x,y,z,t in yer:
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R_+'Paket/'+f+'.fbx');c,s=math.cos(math.radians(t)),math.sin(math.radians(t))
        for o in [o for o in bpy.data.objects if o.type=='MESH']:
            n=len(P_)
            for v in o.data.vertices: p=o.matrix_world@v.co;P_.append(Vv((x+p.x*c-p.y*s,y+p.x*s+p.y*c,z+p.z)))
            G+=[[n+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(P_,G)
kay=0
def ort(b,k,mt,al,atis,N=4):
    global kay
    P=[]
    for j in range(N+1):
        for i in range(N+1):
            o,d=atis(i/N,j/N);h=b.ray_cast(o,d,14.)
            if h[0] is None: kay+=1;return False
            P.append((h[0]-d*al))
    d0=[(p-P[0]).dot(atis(0,0)[1]) for p in P]
    if max(d0)-min(d0)>.16: kay+=1;return False      # kenardan taşan örtü serilmez
    n=len(V);V.extend(P);u=lambda i,j:((k%2+.004+.992*i/N)/2,(k//2+.004+.992*j/N)/2)
    for j in range(N):
        for i in range(N): q=[(i,j+1),(i+1,j+1),(i+1,j),(i,j)];F.append([n+b_*(N+1)+a_ for a_,b_ in q]);U.append([u(*e) for e in q]);M.append(mt)
    return True
def yer(b,k,x,y,g,h,aci=0.,al=.012):
    c,s=math.cos(math.radians(aci)),math.sin(math.radians(aci))
    return ort(b,k,'DV_Yaprak' if k==3 else 'DV_Iz',al*(1.4 if k==3 else 1.),lambda i,j:(Vv((x+(i-.5)*g*c+(j-.5)*h*s,y+(i-.5)*g*s-(j-.5)*h*c,8.)),Vv((0,0,-1))))
def duvar(b,x,y,z,yon,g,h,al=.02):     # yon: bakılan yön (derece); (x,y) duvarın önündeki nokta, z üst kenar
    a=math.radians(yon);d=Vv((math.cos(a),math.sin(a),0));r=Vv((math.sin(a),-math.cos(a),0))
    return ort(b,2,'DV_Iz',al,lambda i,j:(Vv((x,y,z-j*h))+r*((i-.5)*g),d))
r=np.random.default_rng(1969)
# ---- kasaba (kendi ekseni)
b=agac(('Kasaba/SM_KB_Yol',0,0,0,0))
for x,y,g in((47.8,-13.4,1.9),(46.2,-17.6,1.3),(28,-12.6,2.3),(31.,-16.,1.2),(39.6,6.0,1.1),(75,-6.1,1.2),(57.4,6.2,.9),(92.2,-6.2,1.3),(62.6,9.4,.0),(85,12.6,1.1),(97,12.4,.9)):
    if g: yer(b,0,x,y,g*1.55,g,r.uniform(0,360))
for x,y,a in((-3,-1.9,4),(24,-3.4,-16),(33,-5.6,-28),(52,-6.4,24),(70,1.8,176),(88,4.6,196),(118,-1.7,-3),(-90,1.8,181),(190,-1.8,2)): yer(b,1,x,y,3.4,1.9,a)
for s in(1,-1):                                                       # bordür dibi, ağaç altı, yol kenarı
    for x in np.arange(-4,124,5.2):
        if r.random()<.62: yer(b,3,x+r.uniform(-1,1),s*(7.18+r.uniform(-.1,.05)),2.3,.80,180*(r.random()<.5)+r.uniform(-3,3))
    for x in np.arange(-150,258,9.):
        if (x<-8 or x>128) and r.random()<.75: yer(b,3,x+r.uniform(-3,3),s*r.uniform(4.3,5.6),2.6,1.5,r.uniform(0,360))
KB=(('Bakkal',20,13,0),('DukA',36,10.45,0),('DukB',48,10.45,0),('Lokanta',67,14,0),('Motel',93,19,0),('Tamir',28,-14,180),('Benzin',48,-21,180),('DukB',72,-10.45,180),('DukA',83.5,-10.45,180))
b=agac(*[('Kasaba/SM_KB_'+n,x,y,0,t) for n,x,y,t in KB])
for x,y,z,yon,g,h in((29.,15.2,3.6,0,1.9,2.2),(43.,15.,3.4,0,1.5,2.),(54.4,14.2,3.5,180,1.8,2.3),(18.,-19.6,4.2,0,2.4,2.9),(37.,-20.5,4.,180,2.0,2.6),(64.,-14.5,3.6,0,2.0,2.4),(91.,-15.4,3.4,180,1.8,2.2),(13.,18.,3.4,0,2.0,2.4),(42.,-24.,3.,0,1.4,1.9),(23.6,-11.,4.7,-90,1.5,1.8),(77.6,-8.4,3.9,-90,1.3,1.1)): print('duvar',x,y,duvar(b,x,y,z,yon,g,h))
print('kasaba örtü',len(F)//16,'atlanan',kay);K=KD;yaz_('SM_KB_Kir')
# ---- üs (tünel ekseni; SM_DV_Yollar gibi 0,12 yukarı konur)
kay=0;b=agac(('Dis/SM_DV_Yollar',0,0,0,0))
for x,y,g in((60,-17,1.7),(64.5,-11.5,1.2),(58.6,-24.,2.),(71.,-14.,1.),(61,57.5,1.3),(66.4,70.,1.),(72.2,57.,1.5),(78.,70.4,1.1),(83.6,45.6,1.2),(69.5,77.,1.6),(47.6,30,1.2),(98,-16.,1.6),(98.4,-31,1.2),(142.,-26.,2.),(140.,-38.,1.4)): yer(b,0,x,y,g*1.55,g,r.uniform(0,360))
for x,y,a in((47.6,44,95),(45.5,-3,60),(52,1.6,15),(64,-20,-75),(60.5,64.,3),(75,51.5,176),(97.6,-9,-84),(45.6,96,-88),(47.8,126,82),(140,-20,10),(110,4.6,2),(47.4,-46,84)): yer(b,1,x,y,3.4,1.9,a)
for x in(44.3,51.3):
    for y in np.arange(-66,158,6.5):
        if r.random()<.5: yer(b,3,x+(.55 if x<48 else -.55)+r.uniform(-.1,.1),y+r.uniform(-2,2),2.3,.9,90+180*(r.random()<.5))
for x,y in((57,83.),(63.,83.),(70,45.),(80,82.6),(56.,46.),(84,60.),(56.,-6.5),(66,-26.5)): yer(b,3,x,y,2.4,1.3,r.uniform(0,360))
print('üs örtü',len(F)//16,'atlanan',kay);yaz_('SM_DV_Kir')
