"""MEŞE YOLU, 1. adım: iki şehrin arasındaki yol (sahip, 28 Aralık 2026 03:36: "yol geniş ve dolambaçlı olsun, Vista geniş olsun"). KURGU bağlantı: gerçek bir yerin ölçüsü değildir; arazi Florida'nın lagün kıyısı gibi düzdür, tepe uydurulmaz (en yüksek ~2 m).
Çıktı Kaynak_Varliklar/Florida/MeseYolu: arazi_my.r16 (2017², 1 m), cevre_my.r16 (1009², 10,08 m), T_MY_Zemin1/2.png (a9_es_kur.py'nin zemin malzemesiyle aynı kanallar), SM_MY_Yol_*.fbx, bitki.bin, yol.json.   python3 Tools/a9_my_hazir.py"""
import numpy as np,cv2,json,os,glob,struct
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
P=os.path.dirname(os.path.abspath(__file__))+'/../';C=P+'Kaynak_Varliklar/Florida/MeseYolu/';os.makedirs(C,exist_ok=True)
X0,Y0,N=-700.,-1316.,2017;HW=5.25;BAN=2.6;SU=-1.2;r=np.random.default_rng(1969);ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
# yolun ekseni: yeni şehirden (kuzeybatı ucu) eski şehre. İlk ve son noktalar haritanın içinde kalır, yol kapının 90 m ötesine sürer
K=np.array([(-452,-1262),(-392,-1174),(-262,-1040),(10,-930),(330,-900),(560,-760),(604,-545),(440,-385),(150,-330),(-90,-225),(-120,-20),(90,110),(400,90),(600,190),(596,390),(440,490),(300,560),(247,650),(247,694)],float)
u=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T)**.5)];cs=CubicSpline(u,K);t=np.linspace(0,u[-1],20000);p=cs(t);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];L=s[-1];S=np.arange(0,L,1.);A=np.c_[np.interp(S,s,p[:,0]),np.interp(S,s,p[:,1])];A=np.c_[gaussian_filter(A[:,0],14,mode='nearest'),gaussian_filter(A[:,1],14,mode='nearest')]
s=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))];L=s[-1];S=np.arange(0,L,1.);A=np.c_[np.interp(S,s,A[:,0]),np.interp(S,s,A[:,1])]
T=np.gradient(A,axis=0);T/=np.hypot(*T.T)[:,None];NR=np.c_[-T[:,1],T[:,0]];kap=np.gradient(np.unwrap(np.arctan2(T[:,1],T[:,0])));kap=gaussian_filter(kap,6);R=1/np.maximum(np.abs(kap),1e-9);print('uzunluk %.0f m, en dar dönüş %.0f m, dönüş sayısı %d'%(L,R[20:-20].min(),(np.diff(np.sign(np.where(np.abs(kap)>1/900,kap,0)[np.abs(kap)>1/900]))!=0).sum()+1))
# lagünün kıyısı: iki büyük dönüşte yola yaklaşır
gx,gy=np.meshgrid(X0+np.arange(N),Y0+np.arange(N));dolgu=lambda y,m,w:np.exp(-((y-m)/w)**2)
kiyi=lambda y:812.-118*dolgu(y,-600,190)-126*dolgu(y,290,190)+16*np.sin(y/61.)+9*np.sin(y/23.+1.)
karsi=lambda y:1760.+90*np.sin(y/420.)+40*np.sin(y/130.+2.)
AD=[(985.,-470.,46.),(1060.,-60.,60.),(930.,150.,34.)]      # tarama toprağından adacıklar (Florida kıyı kanalında 1950'lerden beri vardır; buradaki yerleri kurgu)
g=lambda sg,sd,sh=(N,N):(lambda a:a/a.std())(gaussian_filter(np.random.default_rng(sd).normal(0,1,sh).astype('f4'),sg))
def kara(x,y): 
    d=kiyi(y)-x;h=np.where(d>0,SU+.12+1.95*ss(0,34,d)+.35*ss(30,260,d),SU+.12+np.maximum(d*.045,-3.2));k=x-karsi(y);h=np.maximum(h,np.where(k>0,SU+.1+1.5*ss(0,60,k),SU+.1+np.maximum(k*.03,-3.4)))
    for ax,ay,ar in AD: h=np.maximum(h,SU+1.5*(1-(np.hypot(x-ax,(y-ay)*.55)/ar)**2))
    return h
H=kara(gx,gy);H+=np.where(H>SU+.5,1,0)*0+(.16*g(38,1)+.05*g(9,2))*ss(SU+.2,SU+1.2,H)*ss(0,120,np.minimum.reduce([gx-X0,-X0+1316+0*gx-gx+0,gy-Y0,Y0+2016-gy]).clip(0))
d_,i_=cKDTree(A).query(np.c_[gx.ravel(),gy.ravel()],distance_upper_bound=80);d_=np.where(np.isinf(d_),80,d_).reshape(N,N);i_=np.minimum(i_,len(A)-1).reshape(N,N)
zy=cv2.remap(H.astype('f4'),np.float32([A[:,0]-X0]),np.float32([A[:,1]-Y0]),cv2.INTER_LINEAR)[0];zy=gaussian_filter(np.maximum(zy,SU+1.7),45,mode='nearest')+.32      # yolun üstü: arazinin yumuşatılmış hâli, küçük dolgu; su basmaz
hed=zy[i_];yam=ss(15,HW+BAN,d_);H=H*(1-yam)+(hed-.10)*yam;H=np.where(d_<HW-.6,hed-.16,H)
CEP=int(np.argmin(np.hypot(A[:,0]-597,A[:,1]-400)));CEP=int(np.argmin(np.abs(S-(S[CEP]-70))));cy=A[CEP]-NR[CEP]*0;yan=1. if (NR[CEP]@np.array([1.,0.]))>0 else -1.;cepm=A[CEP]+NR[CEP]*yan*(HW+7.);dc=np.hypot((gx-cepm[0])*NR[CEP][0]+(gy-cepm[1])*NR[CEP][1],((gx-cepm[0])*T[CEP][0]+(gy-cepm[1])*T[CEP][1])/2.6);cep=ss(9.5,7.,dc);H=H*(1-cep)+(zy[CEP]-.12)*cep      # lagün cebi: mola yeri
yaz=lambda a,f:np.clip(np.round(a*100/15.*128+32768),0,65535).astype('<u2').tofile(C+f)
# çevre: 10 km, kare kenarında dikişsiz; ortası -38 m'de boş
M=1009;ex,ey=np.meshgrid(X0+(np.arange(M)-404)*10.08,Y0+(np.arange(M)-404)*10.08);yc=np.clip(ey,Y0,Y0+2016);B=kara(ex,yc);ic=slice(404,605);kx=np.clip(np.round(ex[ic,ic]-X0).astype(int),0,2016);ky=np.clip(np.round(ey[ic,ic]-Y0).astype(int),0,2016);B[ic,ic]=H[ky,kx];B[405:604,405:604]=-38.;yaz(H,'arazi_my.r16');yaz(B,'cevre_my.r16')
# zemin maskeleri.  1: R aşınma G nem B kum A biçilmiş   2: R uzun ot G yaprak B çakıl A yağ
kc=kiyi(gy)-gx;kd=ss(0,200,np.minimum.reduce([gx-X0,X0+2016-gx,gy-Y0,Y0+2016-gy])-14)
acik=np.maximum(dolgu(A[:,1],-600,175)*(A[:,0]>430),dolgu(A[:,1],290,175)*(A[:,0]>430));acik=gaussian_filter(np.where(acik>.42,1.,0.),14,mode='nearest');tun=1-acik      # manzara: su yanında ağaç yok
yn=((gx-A[i_,0])*NR[i_,0]+(gy-A[i_,1])*NR[i_,1]);su=np.where((NR[i_,0]>0)==(yn>0),1.,0.)      # 1: noktanın lagüne bakan yanı
golg=tun[i_]*ss(16,8,d_);ban=ss(HW-.4,HW+.3,d_)*ss(HW+2.1,HW+.9,d_);kisa=ss(HW+.8,HW+1.8,d_)*ss(HW+6.2,HW+4.2,d_)
sahil=ss(18,5,kc)*(kc>-30);nem=ss(5.,0.,kc)*(kc>-30);n1=g(5,5)*.5+g(16,6)*.5
m1=np.dstack([np.clip(ban*(.42+.12*n1)+cep*.55,0,1),np.clip(nem,0,1),np.clip(sahil*.95+ban*.38+.12*ss(1.,2.,n1),0,1),kisa*(1-cep)])
m2=np.dstack([np.clip((1-kisa)*(1-ban)*(1-sahil),0,1),np.clip(golg*(.62+.12*n1)*(1-ban*.5),0,1),np.clip(ban*.30+cep*.55*ss(8,6,dc),0,1),np.zeros_like(ban)])
for a,ad in((m1,'T_MY_Zemin1'),(m2,'T_MY_Zemin2')):
    a=a*kd[...,None]+np.array([0,0,0,0.])*(1-kd[...,None]);cv2.imwrite(C+ad+'.png',cv2.resize(np.uint8(np.clip(a[:2016,:2016],0,1)*255)[...,[2,1,0,3]],(4096,4096),interpolation=cv2.INTER_CUBIC))
# bitki: her birinin yeri burada hesaplanır; oyuna hazır konum olarak gider
hz=lambda x,y:map_coordinates(H,[np.atleast_1d(y)-Y0,np.atleast_1d(x)-X0],order=1,mode='nearest');BT={}
def ekle(ad,x,y,b,z=-.1,yaw=None): x=np.atleast_1d(x).astype(float);n=len(x);BT.setdefault(ad,[]).append(np.c_[x,y,hz(x,y)+z,np.random.default_rng(len(BT)+n).uniform(0,360,n) if yaw is None else yaw,np.broadcast_to(b,n)])
KAPI=90;mz=[]
for yn_ in(1,-1):
    q=6.+(2.5 if yn_<0 else 0)
    while q<L-6:
        k=int(q);denize=(NR[k,0]*yn_)>0;op=acik[k]*(1. if denize else .0)
        if op<.35 and not(np.hypot(*(A[k]+NR[k]*yn_*9-cepm))<26): of=HW+r.uniform(2.9,4.4);mz.append((*(A[k]+NR[k]*yn_*of),r.uniform(1.22,1.50)))
        q+=r.uniform(8.5,11.5)
mz=np.array(mz)
# arkadaki koruluk: yolun iki yanında, seyrekleşerek; lagüne bakan açıklık boş kalır
c=r.uniform((X0+10,Y0+10),(X0+2006,Y0+2006),(26000,2));ix,iy=(c[:,0]-X0).astype(int),(c[:,1]-Y0).astype(int);dy=d_[iy,ix];kk=kc[iy,ix];o=(dy>17)&(dy<79)&(kk>22)&(r.random(len(c))<.55*ss(80,20,dy)+.10)&~((su[iy,ix]>0)&(acik[i_[iy,ix]]>.2));c=c[o];tut=[];tr=[tuple(v[:2]) for v in mz]
for q in c:
    if min((q[0]-a)**2+(q[1]-b)**2 for a,b in tr[-900:]+tut[-900:])>110 and (not tr or np.min((mz[:,0]-q[0])**2+(mz[:,1]-q[1])**2)>95): tut.append(tuple(q))
tut=np.array(tut);print('kemer meşesi',len(mz),'koruluk',len(tut))
for i in(0,1): ekle('Mese%d'%i,mz[i::2,0],mz[i::2,1],mz[i::2,2],-.14)
ku=r.uniform(.85,1.25,len(tut));tr_=np.arange(len(tut))%7
for j,ad in((0,'Mese0'),(1,'Mese1'),(2,'Mese0'),(3,'Elm10'),(4,'Mese1'),(5,'Maple10'),(6,'Mese0')): w=tr_==j;ekle(ad,tut[w,0],tut[w,1],ku[w]*(.8 if ad in('Elm10','Maple10') else 1.),-.14)
# palmiye: kıyıda ve adacıklarda
py=np.arange(-1290,690,17.)+r.uniform(-6,6,117)[:len(np.arange(-1290,690,17.))];px=kiyi(py)-r.uniform(9,24,len(py));w=(d_[(py-Y0).astype(int),(px-X0).astype(int)]>13)&(r.random(len(py))<.62);ekle('Palm',px[w],py[w],r.uniform(.30,.52,w.sum()),-.15)
for ax,ay,ar in AD: n=int(ar*.28);a_=r.uniform(0,6.28,n);q=ar*.62*np.sqrt(r.random(n));ekle('Palm',ax+q*np.cos(a_),ay+q*np.sin(a_)*1.5,r.uniform(.28,.46,n),-.15);n=int(ar*.12);a_=r.uniform(0,6.28,n);q=ar*.45*np.sqrt(r.random(n));ekle('Mese0',ax+q*np.cos(a_),ay+q*np.sin(a_)*1.5,r.uniform(.5,.75,n),-.14)
# ot ve çalı: yoldan uzaklaştıkça seyrelir (yalnız görülebileceği yerde)
def serp(ad,yog,alan,boy,z,sart):
    n=int(L*2*alan[1]*yog);k=r.integers(8,len(A)-8,n);q=r.uniform(*alan,n)*r.choice((-1,1),n);x=A[k,0]+NR[k,0]*q+r.uniform(-.5,.5,n);y=A[k,1]+NR[k,1]*q+r.uniform(-.5,.5,n);ix,iy=np.clip((x-X0).astype(int),0,N-1),np.clip((y-Y0).astype(int),0,N-1);w=(d_[iy,ix]>alan[0]-.3)&(kc[iy,ix]>5)&(cep[iy,ix]<.1)&(r.random(n)<sart(d_[iy,ix],i_[iy,ix],kc[iy,ix]));ekle(ad,x[w],y[w],r.uniform(*boy,w.sum()),z)
serp('EsCim',2.2,(HW+1.1,HW+6.),(.8,1.25),-.01,lambda d,i,k:.75-.45*tun[i])
serp('EsUzun',.75,(HW+4.6,46.),(.7,1.3),-.04,lambda d,i,k:ss(50,9,d)*(.95-.5*tun[i]*(d<17)))
serp('KumOt3',.10,(HW+5.,60.),(.6,1.1),-.05,lambda d,i,k:.25+.75*ss(40,8,k))
serp('Egrelti',.10,(HW+5.,34.),(.7,1.4),-.03,lambda d,i,k:tun[i])
serp('Palmetto1',.028,(HW+7.,60.),(.65,1.25),-.08,lambda d,i,k:.6*tun[i]+.2);serp('Palmetto2',.022,(HW+7.,60.),(.65,1.25),-.08,lambda d,i,k:.6*tun[i]+.2)
serp('Cali2',.014,(HW+8.,60.),(.6,1.1),-.06,lambda d,i,k:.5+.0*d);serp('Cicek1',.05,(HW+3.,22.),(.7,1.2),-.02,lambda d,i,k:.8-.6*tun[i])
# karşı kıyının ağaç çizgisi: ufuk boş kalmasın (gerçek modeller, gölgesiz)
ky_=np.arange(-2300,1700,13.);kx_=karsi(np.clip(ky_,Y0,Y0+2016))+r.uniform(18,95,len(ky_));BT['Ufuk']=[np.c_[kx_,ky_,np.full(len(ky_),SU+1.25),r.uniform(0,360,len(ky_)),r.uniform(1.,1.9,len(ky_))]]
f=open(C+'bitki.bin','wb');say={}
for ad,l in BT.items(): a=np.concatenate(l).astype('<f4');say[ad]=len(a);f.write(struct.pack('<16sI',ad.encode(),len(a))+a.tobytes())
f.close();print(say,'toplam',sum(say.values()))
e0,e1=A[KAPI],A[len(A)-KAPI];json.dump(dict(uzunluk=round(L),uc=dict(yeni=dict(yer=[round(v,2) for v in e0],dis=[round(-v,4) for v in T[KAPI]]),eski=dict(yer=[round(v,2) for v in e1],dis=[round(v,4) for v in T[len(A)-KAPI]])),omeriye=[round(v,2) for v in cepm]+[round(float(zy[CEP]-.12),2)],eksen=[[round(float(v),2) for v in (*A[k],zy[k])] for k in range(0,len(A),10)]),open(C+'yol.json','w'))
np.savez('/tmp/my.npz',A=A,NR=NR,zy=zy,L=L)
# önizleme
o=np.uint8(np.clip(np.where((H<SU)[...,None],np.array([120,95,45.]),np.array([70,120,95.])+(H[...,None]-SU)*18),0,255));o=cv2.addWeighted(o,1,np.uint8(m2[...,1:2]*np.array([20,40,60.])*1.),1,0);o[(m1[...,2]>.5)]=(150,190,205);o[d_<HW]=(60,60,64);o[cep>.5]=(120,150,170)
for ad,l in BT.items():
    if ad[:4] in('Mese','Elm1','Mapl','Palm') and 'etto' not in ad:
        for q in np.concatenate(l): cv2.circle(o,(int(q[0]-X0),int(q[1]-Y0)),int((9 if ad!='Palm' else 5)*min(q[4],1.5)),(38,72,40) if ad!='Palm' else (60,110,70),1 if ad!='Palm' else -1)
cv2.imwrite('/tmp/my.jpg',cv2.resize(o,(1100,1100),interpolation=cv2.INTER_AREA))
