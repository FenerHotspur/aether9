# FLORIDA'NIN GÖĞÜ, dokular: T_FL_Bulut.png (döşenir gürültü: R büyük kümeler, G kabarcıklar, B tül), T_FL_Yildiz.png (gök küresi, sağ açıklık x dik açıklık).   python3 Tools/a9_fl_gokdoku.py
# Parlak yıldızlar gerçek yerinde ve parlaklığındadır (PyEphem listesi). Sönükler ve Samanyolu'nun dokusu dolgudur: dağılımı gerçek gökada düzlemine göre, tek tek yerleri uydurma.
import numpy as np,cv2,math,os
K='/home/claude/aether9/Kaynak_Varliklar/Florida/Gok/';os.makedirs(K,exist_ok=True);r=np.random.default_rng(1969);N=512
def fft(us,al,ust=1e9):
    f=np.fft.fftfreq(N)*N;q=np.hypot(*np.meshgrid(f,f));q[0,0]=1;a=np.where((q>=al)&(q<ust),q**-us,0);x=np.fft.ifft2(a*np.exp(2j*np.pi*r.random((N,N)))).real;return x/x.std()
def worley(n):
    p=(np.indices((n,n)).reshape(2,-1).T+r.random((n*n,2)))/n;p=np.concatenate([p+(i,j) for i in(-1,0,1) for j in(-1,0,1)]);from scipy.spatial import cKDTree;g=(np.indices((N,N)).reshape(2,-1).T+.5)/N;return np.clip(1-cKDTree(p).query(g)[0].reshape(N,N)*n*1.05,0,1)
esit=lambda x:(np.argsort(np.argsort(x.ravel())).reshape(N,N)/(N*N-1.))
B=esit(fft(1.75,2,60)+.9*(worley(9)-.5)*2+.5*(worley(21)-.5)*2);D=esit(.6*worley(17)+.3*worley(37)+.15*worley(73)+.05*fft(1.2,20));T=esit(cv2.GaussianBlur(np.tile(fft(1.6,3),(1,3)),(0,0),1.)[:,N:2*N])
cv2.imwrite(K+'T_FL_Bulut.png',(np.dstack([T,D,B])*255+.5).astype('uint8'))
# üç boyutlu kabarcık gürültüsü: 60x60x64, her yönde döşenir; 8x8 dilim, kenarı ikişer dokucuk sarılı (T_FL_Bulut3.png)
from scipy.spatial import cKDTree
g3=np.stack(np.meshgrid((np.arange(60)+.5)/60,(np.arange(60)+.5)/60,(np.arange(64)+.5)/64,indexing='ij'),-1).reshape(-1,3);V=np.zeros(len(g3))
for n_,a_ in((4,.55),(8,.28),(16,.17)): p=(np.indices((n_,)*3).reshape(3,-1).T+r.random((n_**3,3)))/n_;p=np.concatenate([p+(i,j,k) for i in(-1,0,1) for j in(-1,0,1) for k in(-1,0,1)]);p=p[((p>-.35)&(p<1.35)).all(1)];V+=a_*np.clip(1-cKDTree(p).query(g3)[0]*n_*1.05,0,1)
V=(np.argsort(np.argsort(V))/(len(V)-1.)).reshape(60,60,64);S3=np.zeros((512,512))
for k in range(64): S3[(k//8)*64:(k//8)*64+64,(k%8)*64:(k%8)*64+64]=np.pad(V[...,k].T,2,mode='wrap')
cv2.imwrite(K+'T_FL_Bulut3.png',(S3*255+.5).astype('uint8'))
import ephem,ephem.stars
W,H=4096,2048;A=np.zeros((H,W,3),'f');REN=dict(Aldebaran=(1.,.72,.48),Betelgeuse=(1.,.68,.45),Antares=(1.,.62,.42),Arcturus=(1.,.78,.55),Capella=(1.,.92,.72),Vega=(.80,.88,1.),Rigel=(.76,.86,1.),Spica=(.76,.86,1.),Sirius=(.86,.92,1.),Pollux=(1.,.84,.64),Kochab=(1.,.78,.56),Deneb=(.84,.90,1.))
def koy(ra,de,mag,c):
    x=ra/360*W;y=(.5-de/180)*H;g=1/max(math.cos(math.radians(de)),.05);t=10**(-.4*(mag-1.4));s=.60 if mag>1.5 else .80;ge=min(int(3*g)+1,60)
    for j in range(-3,4):
        for i in range(-ge,ge+1):
            X,Y=int(x)+i,int(y)+j
            if 0<=Y<H: A[Y,X%W]+=np.float32(c)*t*1.5*math.exp(-(((X+.5-x)/g)**2+(Y+.5-y)**2)/(2*s*s))
say=set()
for ad in ephem.stars.stars:
    s=ephem.star(ad);s.compute('1969/7/16',epoch='1969/7/16');k=(round(float(s.ra),3),round(float(s.dec),3))
    if k not in say: say.add(k);koy(math.degrees(s.ra),math.degrees(s.dec),float(s.mag),REN.get(ad,(.92,.95,1.)))
gp=lambda ra,de:math.asin(math.sin(math.radians(de))*math.sin(math.radians(27.13))+math.cos(math.radians(de))*math.cos(math.radians(27.13))*math.cos(math.radians(ra-192.86)))      # gökada enlemi
n=0
while n<5200:
    ra=r.random()*360;de=math.degrees(math.asin(2*r.random()-1));b=abs(math.degrees(gp(ra,de)))
    if r.random()<.35+.65*math.exp(-b/14): m=5.6+math.log10(max(r.random(),1e-3))/.51;n+=1;koy(ra,de,m,(1.,.90,.80) if r.random()<.35 else (.88,.93,1.)) if m>2.8 else None
yy,xx=np.mgrid[0:H//8,0:W//8];ra=(xx+.5)/(W//8)*2*np.pi;de=(.5-(yy+.5)/(H//8))*np.pi;d1=math.radians(27.13);b=np.arcsin(np.sin(de)*math.sin(d1)+np.cos(de)*math.cos(d1)*np.cos(ra-math.radians(192.86)));l=np.arctan2(np.cos(de)*np.sin(math.radians(192.86)-ra),np.sin(de)*math.cos(d1)-np.cos(de)*math.sin(d1)*np.cos(ra-math.radians(192.86)))+math.radians(122.93)
h=cv2.resize(cv2.GaussianBlur(r.normal(size=(H//8,W//8)).astype('f'),(0,0),5),(W//8,H//8));h/=h.std();mw=np.exp(-np.abs(b)/.13)*(.55+.45*np.cos(l))*(1+.35*h)*(1-.55*np.exp(-(b/.035)**2)*(np.cos(l)>.2));A+=cv2.resize(np.clip(mw,0,None).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*np.float32((.030,.029,.028))
A=np.clip(A,0,1)**(1/2.2);cv2.imwrite(K+'T_FL_Yildiz.png',(A[...,::-1]*255+.5).astype('uint8'));print('gerçek yıldız',len(say),'dolgu',n)
