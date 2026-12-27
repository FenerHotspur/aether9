# GERÇEK ARAZİ (2. aşama): USGS 1 m yükseklik + 1951 ve 1976 paftaları -> arazi.r16 (2017², 1 m), cevre.r16 (1009², 10,08 m), T_FL_Zemin.png, T_FL_Kaynak.png (R ölçülmüş, G yeniden kurulmuş, B yaklaşık)
# Önce 1_orman.py ve 2_sirtlar.py. Eksen: X = doğu-538650, Y = 3141200-kuzey (metre); Unreal'de +X doğu, -Y kuzey. z = NAVD88 - 0,29 (deniz -1,20).
import cv2,numpy as np,rasterio,glob
from rasterio.merge import merge
G='/tmp/gt/';C='/home/claude/aether9/Kaynak_Varliklar/Florida/';N=2017;Z0=-.29;ZO=15.
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));bl=lambda a,s:cv2.GaussianBlur(a.astype('f4'),(0,0),s)
H=np.nan_to_num(np.load('/tmp/dem.npy'))[200:200+N,450:450+N].astype('f4');R=np.load(G+'R.npy').astype('f4');m=np.load(G+'m.npy').astype('f4');orm=np.load(G+'orman.npy');p=np.load(G+'p76.npy')
Y,X=np.mgrid[0:N,0:N].astype('f4');su0=H<-.6;yi=np.arange(N)
# --- 1. bugünün ev temelleri, park yerleri, yığınları: ölçümün kendi geniş biçimi kalır, küçük yapay izler silinir
gen=bl(np.where(su0,0,H),25)/np.maximum(bl(~su0,25),.02);iyi=((~su0)&(np.abs(H-gen)<1.1)).astype('f4');du=bl(np.where(iyi>0,H,0),11)/np.maximum(bl(iyi,11),.02);du2=bl(np.where(iyi>0,H,0),40)/np.maximum(bl(iyi,40),.02);k=ss(.05,.3,bl(iyi,11));du=du*k+du2*(1-k)
hen=(np.abs(X-(418-.008*(Y-560)))<9)&(Y>850)&(Y<1960)                                   # 1976 paftasında da görülen hendek: ölçüm kalır
kal=np.clip(bl(hen,2),0,1);mg=np.maximum(np.minimum(m,bl(m,9)*1.0)*(X>760),kal);R=np.where(R<-.6,R,R*mg+du*(1-mg))
# --- 2. kumsal: 1976 bitki ve kıyı çizgisi (paftadan okundu); kumul bugünkü ölçülmüş kesittir, o yılki yerine kaydırılır
r_,g_,b_=[bl(p[...,i],3) for i in range(3)];V=np.full(N,np.nan,'f4')
for y in range(980,N,4):
    b=(r_[y]>225)&(g_[y]>225)&(b_[y]>150);x=N-1
    while x>1450 and not b[x]: x-=1
    n=0
    while x>1450 and n<14: n=0 if b[x] else n+1;x-=1
    if x>1450: V[y]=x+14
o=np.isfinite(V);c=np.polyfit(yi[o],V[o],2)
for _ in range(4): f=np.abs(V-np.polyval(c,yi))<18;c=np.polyfit(yi[o&f],V[o&f],2)
V=np.polyval(c,yi);KI=np.interp(yi,[1000,1250,1500,1760,2016],[1997,1893,1815,1747,1681]).astype('f4');KI[:1000]=1997+(1000-yi[:1000])*.42;KI=cv2.GaussianBlur(KI[:,None],(1,0),1,sigmaY=60)[:,0] if False else np.convolve(np.pad(KI,60,'edge'),np.ones(121)/121,'valid')
V[:1000]=V[1000]+(1000-yi[:1000])*.40
yuk=np.where(X>1450,bl(H,2.5),0);T=np.array([next((x for x in range(N-1,1450,-1) if yuk[y,x]>2.55),np.nan) for y in yi],'f4');o=np.isfinite(T)&(yi>560);c=np.polyfit(yi[o],T[o],3)
for _ in range(3): f=np.abs(T-np.polyval(c,yi))<22;c=np.polyfit(yi[o&f],T[o&f],3)
T=np.polyval(c,yi);T[:560]=T[560]+(560-yi[:560])*.4;kay=(T-V)
s=(X-V[:,None]);mx=X+kay[:,None]*ss(-190,-40,s);kd=cv2.remap(np.where(su0,0,H),mx.astype('f4'),Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);kd=bl(kd,1.2)
gn=np.maximum(KI-V,45)[:,None];t=np.clip(s/gn,0,1);et=bl(np.where(s<0,kd,0),8)/np.maximum(bl(s<0,8),.05)
kum=(2.05*(1-t)**1.25-.10*np.sin(t*np.pi)*0-.35*t)+.05*bl(np.random.default_rng(76).normal(0,1,(N,N)),6)*30*.12                      # kuru kum 2 m, su çizgisi -0,35 (NAVD88 ortalama deniz -0,28)
w=ss(-62,-34,s)*ss(820,930,Y);kb=np.where(s<=0,kd,kum);kb=np.where(np.abs(s)<14,bl(kb,3.),kb);yeni=R*(1-w)+kb*w
D=(X-KI[:,None])*.93;dip=np.interp(D,[0,12,60,200,345,700],[-.35,-.75,-1.15,-1.83-.44,-3.66-.44,-6.]);yeni=np.where((D>0)&(Y>800),dip,yeni);yeni=np.where((np.abs(D)<9)&(Y>800),bl(yeni,2.5),yeni)
ku=(D<=0)&(s>-40)&(R<-.6)&(Y>260);yeni=np.where(ku,kum,yeni);R=yeni.astype('f4')
# --- 3. liman kanalı: kıyısı 1976'daki gibi
mv=(b_>r_*1.12)&(Y<330);mv=cv2.morphologyEx(mv.astype('u1'),cv2.MORPH_CLOSE,np.ones((41,41),'u1'));nn,lb,st,_=cv2.connectedComponentsWithStats(mv);kan=lb==1+np.argmax(st[1:,4]);ks=np.array([np.max(np.where(kan[:,x])[0],initial=130) for x in range(N)],'f4');ks=np.clip(np.convolve(np.pad(cv2.medianBlur(ks[None].astype('f4'),5)[0],12,'edge'),np.ones(25)/25,'valid'),110,300);kn=Y<ks[None]
kara=(~kn)&(Y<330)&((R<-.6)|(cv2.dilate(((X>1655)&(X<1775)&(Y<262)&(H<.6)).astype('u1'),np.ones((19,19),'u1'))>0));kh=bl(kara,3);dolgu=bl(np.where((R>-.6),R,0),18)/np.maximum(bl(R>-.6,18),.02);dolgu=bl(np.where((R>.9)&~kara,R,0),18)/np.maximum(bl((R>.9)&~kara,18),.02);R=np.where((Y<330)&~kn,R*(1-kh)+np.clip(dolgu,1.6,3)*kh,R);dk=ks[None]-Y;sag=(R>.9)&(~kara)&(Y>ks[None]+4)&(Y<420);dz=bl(np.where(sag,R,0),20)/np.maximum(bl(sag,20),.02);q=ss(85,45,-dk)*(~kn);R=np.where(~kn,R*(1-q)+np.clip(dz,1.5,3.2)*q,R);u=bl(R,6);t=np.clip((X-1640)/150,0,1);gir=u[:,1640:1641]*(1-t)+u[:,1790:1791]*t;q=ss(0,.12,t)*ss(1,.88,t)*ss(300,265,Y);R=np.where(~kn,R*(1-q)+gir*q,R);R=np.where(kn,np.interp(dk,[0,1.5,4,16,34,400],[1.1,-.2,-1.4,-6.,-9.4,-9.9]),R);b2=np.abs(dk)<3;R=np.where(b2,bl(R,1.),R).astype('f4')
# --- 4. çevre (USGS 10 m) ve dikişsiz birleşme
S=2016/200.;M=1009;kol=404;ust=404                                                       # kare, 404. bölmeden başlar: her yanda 4,07 km
src,tr=merge([rasterio.open(f) for f in sorted(glob.glob('/home/claude/kaynak_cografya/c10_*.tif'))]);A=np.nan_to_num(src[0].astype('f4'),nan=-1.);A[A<-50]=-1.
ex=537950+(np.arange(M)-kol)*S;ny=3142700-(np.arange(M)-ust)*S;EX,NY=np.meshgrid(ex,ny);cx=(EX-tr.c)/tr.a-.5;cy=(NY-tr.f)/tr.e-.5;B=cv2.remap(bl(A,.6),cx.astype('f4'),cy.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=-1.)
lp=np.abs(cv2.Laplacian(B,cv2.CV_32F,ksize=3))<1e-3;den=cv2.morphologyEx(((B<-.55)|(lp&(B<.35))).astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1'));den=cv2.morphologyEx(den,cv2.MORPH_CLOSE,np.ones((5,5),'u1'))>0;B=np.where((~den)&(B<.05),.05,B);kx_,ky_=np.meshgrid(np.arange(M),np.arange(M));hal=np.zeros((M,M),bool)
for a_,b_,c_,d_ in((835,1009,140,172),(818,845,150,475),(668,845,440,475),(668,696,450,775),(531,696,745,785),(521,562,762,1009),(640,662,415,436)): hal|=(kx_>=a_)&(kx_<b_)&(ky_>=c_)&(ky_<d_)
den|=hal&(B<1.2)&((kx_-ky_*0)>0)
dn=cv2.distanceTransform(den.astype('u1'),cv2.DIST_L2,5)*S;B=np.where(den,np.interp(dn,[0,30,200,700,3000],[-.7,-1.4,-2.3,-5.,-10.]),B).astype('f4')
kx=(np.arange(201)*S);kk=cv2.remap(R,np.tile(kx.astype('f4'),(201,1)),np.tile(kx.astype('f4')[:,None],(1,201)),cv2.INTER_LINEAR)
iX,iY=np.meshgrid(np.arange(M)-kol,np.arange(M)-ust);dis=np.maximum(np.maximum(-iX,iX-200),np.maximum(-iY,iY-200));kn_=kk[np.clip(iY,0,200),np.clip(iX,0,200)];q=ss(0,14,dis);B=np.where(dis<=0,kk[np.clip(iY,0,200),np.clip(iX,0,200)],kn_*(1-q)+B*q)      # kenardan 140 m içinde ölçülmüş iki kaynak birbirine geçer
kf=cv2.remap(kk.astype('f4'),(X/S).astype('f4'),(Y/S).astype('f4'),cv2.INTER_LINEAR);dk=np.minimum(np.minimum(X,N-1-X),np.minimum(Y,N-1-Y));w=ss(12,1,dk);R=R*(1-w)+kf*w
B=np.where(dis<0,B-np.interp(-dis,[0,1,2,3,4],[0.,.5,1.6,5.,40.]),B)      # iki kare içeride yavaşça iner: kenarda ışık kırılması yoktu
#                                                                 # karenin altı: gömülü, görünmez
yaz=lambda a,f:np.clip(np.round((a+Z0*(a>-39))*100/ZO*128+32768),0,65535).astype('<u2').tofile(C+f);yaz(R,'arazi.r16');yaz(B,'cevre.r16')
# --- 5. zemin maskesi: R kum, G orman altı, B ıslak çukur, A biçilmiş/açık çim   (1976 ortofotosundan)
r_,g_,b_=[bl(p[...,i],2.5) for i in range(3)];z=R+Z0
el=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k));of=cv2.morphologyEx(cv2.morphologyEx((orm>.45).astype('u1'),cv2.MORPH_CLOSE,el(9)),cv2.MORPH_OPEN,el(21));of=ss(.2,.75,bl(of,3.5));ac=ss(190,245,np.minimum(r_,g_))*ss(140,190,b_)*(~kn);ac=bl(cv2.morphologyEx(ac.astype('f4'),cv2.MORPH_OPEN,el(13)),2.)
kum_=np.maximum.reduce([ss(-26,2,s)*ss(560,700,Y),ac*.9,ss(-.5,-1.0,z),ss(6,0,-dk*0+np.abs(ks[None]-Y))*.8]);cuk=bl(R,38)-bl(R,3);isl=ss(.18,.5,cuk)*ss(1.6,.7,z)*(1-kum_);cim=(1-of)*(1-kum_)*(1-isl)
mask=np.dstack([isl,of*(1-kum_),kum_,cim]);cv2.imwrite(C+'T_FL_Zemin.png',cv2.resize((np.clip(mask,0,1)*255).astype('u1'),(2048,2048),interpolation=cv2.INTER_AREA))
yk=np.clip(np.dstack([np.where((D>0)&(Y>260)|kn,1.,w*0),np.maximum(m,ss(-62,-34,s)*(Y>980)*(D<=0)),0*m]),0,1);yk[...,2]=np.clip(1-yk[...,0]-yk[...,1],0,1);cv2.imwrite(C+'T_FL_Kaynak.png',cv2.resize((yk*255).astype('u1'),(1009,1009),interpolation=cv2.INTER_AREA))
np.save(G+'son.npy',R);np.save(G+'cevre.npy',B);np.save(G+'mask.npy',mask.astype('f4'));gy,gx=np.gradient(R);print('yukseklik',R.min(),R.max(),'en dik (kara)',np.hypot(gx,gy)[(z>-1.2)&~(np.abs(dk)<6)].max(),'V',V[[1000,1500,2000]],'T',T[[1000,1500,2000]]);print('paylar: olculmus %.2f kurulan %.2f yaklasik %.2f'%tuple((yk[...,i]>.5).mean() for i in(2,1,0)))
def g(A,e=1.):
    gy,gx=np.gradient(bl(A,.8));l=np.clip(.62+(-gx*.7-gy*.7)*4/e,.1,1.5);t=np.clip((A+.9)/6,0,1);h=(np.clip(l*(.45+.55*t),0,1)*255).astype('u1');h=cv2.cvtColor(h,cv2.COLOR_GRAY2BGR);h[A<-.91]=(150,110,50);return h
c=np.float32([(70,95,60),(45,72,50),(215,226,232),(75,125,105)]);mm=mask[...,[0,1,2,3]];renk=(mm@c)/np.maximum(mm.sum(2,keepdims=True),.2);gy,gx=np.gradient(bl(R,.8));renk*=np.clip(.95+(-gx*.7-gy*.7)*2.2,.4,1.4)[...,None];renk[z<-1.2]=(150,110,50)
cv2.imwrite(G+'son.jpg',np.hstack([cv2.resize(g(R),(1000,1000),interpolation=3),cv2.resize(np.clip(renk,0,255).astype('u1'),(1000,1000),interpolation=3)]));cv2.imwrite(G+'cevre.jpg',g(np.where(dis<0,2,B),4.))
