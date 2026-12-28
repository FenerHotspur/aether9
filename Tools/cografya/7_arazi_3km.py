"""3 x 3 KM (sahip, 28 Aralık 2026 04:00: "3x3 km yapalım"). 2 x 2 km kare olduğu yerde ve olduğu gibi kalır; çevresine aynı USGS 1 m ölçümünden halka eklenir. Yeni dosyalar: arazi_3km.r16 (3025²), cevre_3km.r16, T_FL3_Zemin.png, T_FL3_Kaynak.png. Eskilerin üstüne yazılmaz.
Köşe: doğu 537500, kuzey 3142900 -> oyunda (-1150, -1700) m. Bugünün evleri, yolları, havuzları silinir; kıyı, bitki ve kum 1976 paftasından okunur.   python3 Tools/cografya/7_arazi_3km.py"""
import cv2,numpy as np,rasterio,glob
from rasterio.merge import merge
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
K='/home/claude/kaynak_cografya/';C='/home/claude/aether9/Kaynak_Varliklar/Florida/';N=3025;N0=2017;OX,OY=450,200;Z0=-.29;ZO=15.
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));bl=lambda a,s:cv2.GaussianBlur(np.asarray(a,'f4'),(0,0),s)
def oku(f,n): return (np.fromfile(C+f,'<u2').reshape(n,n).astype('f4')-32768)/128*ZO/100
p=np.zeros((3,N,N),'u1')
with rasterio.open(K+'FL_Cape_Canaveral_345395_1976_24000_geo.tif') as d:
    for i in range(3): reproject(rasterio.band(d,i+1),p[i],dst_transform=from_origin(537500,3142900,1,1),dst_crs='EPSG:26917',resampling=Resampling.bilinear)
r_,g_,b_=[bl(p[i],3) for i in range(3)];Y,X=np.mgrid[0:N,0:N].astype('f4')
H=np.pad(np.nan_to_num(np.load('/tmp/dem.npy')).astype('f4'),((0,N-3000),(0,N-3000)),'edge')
# 1. su: ölçümde dümdüz olan alçak yer (lagün ve okyanus), ayrıca 1976 paftasının mavisi; küçük göletler bugünündür, silinir
duz=(np.abs(cv2.Laplacian(H,cv2.CV_32F,ksize=3))<2e-3)&(H<.35);su0=(H<-.55)|(cv2.morphologyEx(duz.astype('u1'),cv2.MORPH_OPEN,np.ones((9,9),'u1'))>0)
mavi=((b_>r_*1.12)&(b_>105)).astype('u1');mavi=cv2.morphologyEx(cv2.morphologyEx(mavi,cv2.MORPH_CLOSE,np.ones((45,45),'u1')),cv2.MORPH_OPEN,np.ones((25,25),'u1'));nn,lb,st,_=cv2.connectedComponentsWithStats(mavi);su76=np.isin(lb,[i for i in range(1,nn) if st[i,4]>90000])
# 2. okyanus kıyısı 1976: her satırda beyaz kumun iki kenarı (sağdan sola)
be=(r_>222)&(g_>222)&(b_>165);V=np.full(N,np.nan);KI=np.full(N,np.nan)
for y in range(430,N,4):
    q=np.where(be[y,1700:])[0]+1700
    if len(q)<20: continue
    x=q[-1];KI[y]=x;n=0
    while x>1500 and n<18: n=0 if be[y,x] else n+1;x-=1
    V[y]=x+18
yi=np.arange(N)
def egri(a,d,e):
    o=np.isfinite(a);c=np.polyfit(yi[o],a[o],d)
    for _ in range(6): f=np.abs(a-np.polyval(c,yi))<e;c=np.polyfit(yi[o&f],a[o&f],d)
    return np.polyval(c,yi)
V=egri(V,4,40);KI=np.interp(yi,[1200,1450,1700,1960,2216],[2447,2343,2265,2197,2131]);KI[:1200]=2447+(1200-yi[:1200])*.42;KI[2216:]=V[2216:]+2131-V[2216];KI=np.convolve(np.pad(KI,60,'reflect',reflect_type='odd'),np.ones(121)/121,'valid')      # su çizgisi 2 km'lik karede paftadan okunan çizginin devamı (paftanın beyazı köpüğü de içeriyor, 200 m çıkıyordu);print('kıyı',KI[[500,1000,1700,2217,3000]].round(),'bitki',V[[500,1000,1700,2217,3000]].round())
s=X-V[:,None].astype('f4');D=(X-KI[:,None].astype('f4'))*.94;okyanus=D>0
# 3. karanın ölçülmüş geniş biçimi: ev temelleri, yollar, yığınlar ve bugünün kazıları süzülür
gen=bl(np.where(su0,0,H),25)/np.maximum(bl(~su0,25),.02);iyi=((~su0)&(np.abs(H-gen)<1.1)&(H>.25)).astype('f4');k11=bl(iyi,11)
du=bl(np.where(iyi>0,H,0),11)/np.maximum(k11,.02);du2=bl(np.where(iyi>0,H,0),45)/np.maximum(bl(iyi,45),.004);k=ss(.05,.3,k11);R=np.clip(du*k+du2*(1-k),.35,4.2)
kanal=(su76&(Y<430)&(X<KI[:,None]+60));lagun=su76&(Y>1500)&(X<1300);icsu=kanal|lagun;di=cv2.distanceTransform(icsu.astype('u1'),cv2.DIST_L2,5);dk_=cv2.distanceTransform((~icsu).astype('u1'),cv2.DIST_L2,5)
der=np.where(kanal,np.interp(di,[0,4,14,60],[-.5,-2.4,-6.,-9.]),np.interp(di,[0,20,120,600],[-.55,-1.1,-1.75,-2.3]));kiyi_=np.where(Y<700,ss(0,5,dk_),ss(0,42,dk_));R=np.where(icsu,der,-.45+(R+.45)*kiyi_)
# kumul ve kumsal: bugünkü kesit 1976'nın yerine, sonra okyanus dibi
T=np.full(N,np.nan);yuk=np.where((X>1700)&~su0,bl(H,2.5),0)
for y in range(620,3000,3):
    q=np.where(yuk[y]>2.55)[0]
    if len(q): T[y]=q[-1]
T=egri(T,3,26);mx=X+((T-V).astype('f4')[:,None])*ss(-190,-40,s);kd=bl(cv2.remap(np.where(su0,0,H),mx,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),1.2);gn=np.maximum(KI-V,45)[:,None];t=np.clip(s/gn,0,1);kum=2.05*(1-t)**1.25-.35*t
w=ss(-62,-34,s)*ss(560,700,Y);kb=np.where(s<=0,np.minimum(kd,5.),kum);kb=np.where(np.abs(s)<14,bl(kb,3),kb);kuz=ss(-20,10,s)*(1-ss(560,700,Y));w=np.maximum(w,kuz)*(~kanal);kb=np.where(Y<700,np.where(s<=0,R,kum),kb);R=R*(1-w)+kb*w
dip=np.interp(D,[0,12,60,200,345,700,1200],[-.35,-.75,-1.15,-2.27,-4.1,-6.,-8.]);R=np.where(okyanus&~kanal,dip,R);R=np.where((Y<460)&(X>2380),bl(R,9),R);R=np.where(np.abs(D)<9,bl(R,2.5),R).astype('f4')
# 4. eski kare: aynen (oyundaki son hâli); dışarıda fark 90 m içinde söner
E=oku('arazi_kasaba.r16',N0)-Z0;ic=np.s_[OY:OY+N0,OX:OX+N0];fark=E-R[ic];kx=np.clip(np.arange(N)-OX,0,N0-1);ky=np.clip(np.arange(N)-OY,0,N0-1);ud=np.hypot(np.maximum(np.maximum(OX-X,X-OX-N0+1),0),np.maximum(np.maximum(OY-Y,Y-OY-N0+1),0))
fk=fark[np.ix_(ky,kx)];fk=np.where(ud>0,cv2.blur(fk,(1,1)),fk);print('dikişte fark, m: ort %.2f en çok %.2f'%(np.abs(fark[[0,-1]]).mean(),max(np.abs(fark[[0,-1]]).max(),np.abs(fark[:,[0,-1]]).max())))
kar=1+np.minimum(ud/9,8);yum=np.where(ud<20,fk,np.where(ud<60,bl(fk,6),bl(fk,16)));R=np.where(ud<=0,0,R+yum*ss(110,0,ud)).astype('f4');R[ic]=E
# 5. 12 x 12 km çevre, 10,08 m; kenarda dikişsiz
S=3024/300.;M=1009;kol=354
src,tr=merge([rasterio.open(f) for f in sorted(glob.glob(K+'c10_*.tif'))]);A=np.nan_to_num(src[0].astype('f4'),nan=-1.);A[A<-50]=-1.
EX,NY=np.meshgrid(537500+(np.arange(M)-kol)*S,3142900-(np.arange(M)-kol)*S);B=cv2.remap(bl(A,.6),((EX-tr.c)/tr.a-.5).astype('f4'),((NY-tr.f)/tr.e-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=-1.)
lp=np.abs(cv2.Laplacian(B,cv2.CV_32F,ksize=3))<1e-3;den=cv2.morphologyEx(((B<-.55)|(lp&(B<.35))).astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'));den=cv2.morphologyEx(den,cv2.MORPH_CLOSE,np.ones((5,5),'u1'))>0;B=np.where((~den)&(B<.05),.05,B);dn=cv2.distanceTransform(den.astype('u1'),cv2.DIST_L2,5)*S;B=np.where(den,np.interp(dn,[0,30,200,700,3000],[-.7,-1.4,-2.3,-5.,-10.]),B).astype('f4')
q=(np.arange(301)*S).astype('f4');kk=cv2.remap(R,np.tile(q,(301,1)),np.tile(q[:,None],(1,301)),cv2.INTER_LINEAR);iX,iY=np.meshgrid(np.arange(M)-kol,np.arange(M)-kol);dis=np.maximum(np.maximum(-iX,iX-300),np.maximum(-iY,iY-300));kn_=kk[np.clip(iY,0,300),np.clip(iX,0,300)];w=ss(0,14,dis);B=np.where(dis<=0,kn_,kn_*(1-w)+B*w)
kf=cv2.remap(kk,(X/S).astype('f4'),(Y/S).astype('f4'),cv2.INTER_LINEAR);dk=np.minimum(np.minimum(X,N-1-X),np.minimum(Y,N-1-Y));w=ss(12,1,dk);R=R*(1-w)+kf*w;B=np.where(dis<0,B-np.interp(-dis,[0,1,2,3,4],[0.,.5,1.6,5.,40.]),B)
yaz=lambda a,f:np.clip(np.round((a+Z0*(a>-39))*100/ZO*128+32768),0,65535).astype('<u2').tofile(C+f);yaz(R,'arazi_3km.r16');yaz(B,'cevre_3km.r16')
# 6. zemin maskesi (B kum, G orman altı, R ıslak çukur, A açık çim): içerisi eski dosya, halka 1976 paftasından
m=bl(cv2.medianBlur(np.dstack([p[0],p[1],p[2]]),9)[...,0],3),bl(cv2.medianBlur(p[1],9),3),bl(cv2.medianBlur(p[2],9),3);orm=bl((m[1]<118)&(m[1]>m[0]*.98)&(m[1]>m[2]*1.12),2);el=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k));of=ss(.2,.75,bl(cv2.morphologyEx(cv2.morphologyEx((orm>.45).astype('u1'),cv2.MORPH_CLOSE,el(9)),cv2.MORPH_OPEN,el(21)),3.5))
z=R+Z0;ac=ss(190,245,np.minimum(r_,g_))*ss(140,190,b_)*(~icsu);ac=bl(cv2.morphologyEx(ac.astype('f4'),cv2.MORPH_OPEN,el(13)),2);ku_=np.maximum.reduce([ss(-26,2,s)*(~kanal),ac*.8*(X>300),ss(-.5,-1.,z),ss(9,0,dk_)*.8]);cuk=bl(R,38)-bl(R,3);isl=np.maximum(ss(.18,.5,cuk)*ss(1.6,.7,z),ss(60,8,dk_)*(Y>1500)*.8)*(1-ku_);cim=(1-of)*(1-ku_)*(1-isl);mk=np.dstack([isl,of*(1-ku_),ku_,cim])
em=cv2.resize(cv2.imread(C+'T_FL_Zemin_Yollu.png',-1),(N0,N0),interpolation=cv2.INTER_CUBIC).astype('f4')/255;ek=em[np.ix_(ky,kx)];w=ss(70,0,ud)[...,None];mk=mk*(1-w)+ek*w;mk[ic]=em
cv2.imwrite(C+'T_FL3_Zemin.png',cv2.resize((np.clip(mk,0,1)*255).astype('u1'),(3072,3072),interpolation=cv2.INTER_AREA));ka=np.zeros((N,N,3),'f4');ka[...,2]=(k>.5)&~icsu&(s<-62);ka[...,1]=(s>=-62)&(D<=0);ka[...,0]=1-ka[...,2]-ka[...,1];ek=cv2.resize(cv2.imread(C+'T_FL_Kaynak.png'),(N0,N0)).astype('f4')/255;ka[ic]=ek;cv2.imwrite(C+'T_FL3_Kaynak.png',cv2.resize((ka*255).astype('u1'),(1513,1513),interpolation=cv2.INTER_AREA));np.savez_compressed('/tmp/g3/son.npz',R=R,of=of,V=V,KI=KI)
print('yükseklik %.2f .. %.2f'%(R.min(),R.max()),'paylar: ölçülmüş %.2f kurulan %.2f yaklaşık/su %.2f'%tuple((ka[...,i]>.5).mean() for i in(2,1,0)))
gy,gx=np.gradient(bl(R,.8));c=np.float32([(70,95,60),(45,72,50),(215,226,232),(75,125,105)]);o=(mk@c)/np.maximum(mk.sum(2,keepdims=True),.2)*np.clip(.95+(-gx*.7-gy*.7)*2.2,.4,1.4)[...,None];o[z<-1.2]=np.float32((150,110,50))*(1+np.clip(z[z<-1.2]+1.2,-6,0)[:,None]*.07);o=np.clip(o,0,255).astype('u1');cv2.rectangle(o,(OX,OY),(OX+N0-1,OY+N0-1),(0,0,255),6);cv2.imwrite('/tmp/g3/uc.jpg',cv2.resize(o,(1100,1100),interpolation=cv2.INTER_AREA))
