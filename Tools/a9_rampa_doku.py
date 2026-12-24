# Rampa çeliği ve roket gövdesi dokuları (tamamı üretilmiş, döşenebilir). python3 Tools/a9_rampa_doku.py
# T_YZ_rampa_celigi_C/N: 8 m'lik boyalı çelik levha düzeni; kaynak dikişi, solma, dikişten akan pas, tamir boyası. C.a = pürüz.
# T_AV_Govde: gövdenin tamamını bir kez sarar, tekrar etmez. R akıntı, G boya kalkması ve sürtme, B levha tonu, A kırağı erimesi.
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/';N=2048;R=np.random.default_rng(1969)
Y,X=np.mgrid[0:N,0:N].astype(np.float32)
def g(a,s): return gaussian_filter(a,s,mode='wrap')
def norm(a): a=a-a.mean();return a/(a.std()+1e-9)
def fbm(b,ax=1.,ay=1.):                                   # b: en büyük leke, piksel; ay > 1: düşey uzar
    F=np.fft.fft2(R.standard_normal((N,N)));kx=np.fft.fftfreq(N)[None]*ax;ky=np.fft.fftfreq(N)[:,None]*ay;k=np.sqrt(kx*kx+ky*ky)
    return norm(np.real(np.fft.ifft2(F/np.maximum(k,1./b)**1.75)))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def cek(src,L,yay=2.):                                    # src'den aşağı süzülme (y aşağı): üstel kuyruk, sarmalı, FFT
    y=np.arange(N,dtype=np.float32);k=np.exp(-y/L);k/=k.max();a=np.real(np.fft.ifft(np.fft.fft(src,axis=0)*np.fft.fft(k)[:,None],axis=0));return np.maximum(g(a,(0,yay)),0)
def levha(nx,ny,kay=0.):                                  # ızgara: dikişe uzaklık (px), levha numarası; her sırada kaydırma
    gy=N/ny;j=np.floor(Y/gy).astype(int);dy=np.minimum(Y-j*gy,(j+1)*gy-Y);gx=N/nx;x=(X+(j%2)*kay*gx)%N;i=np.floor(x/gx).astype(int);dx=np.minimum(x-i*gx,(i+1)*gx-x);return dx,dy,(i%nx)+nx*(j%ny)
def yaz(ad,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(ad)
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
def celik():
    dx,dy,no=levha(4,4,.5);ton=R.uniform(-1,1,16)[no];buyuk=fbm(700);orta=fbm(160);ince=fbm(24);dik=fbm(900,1.,9.)      # dik: yağmurun yaptığı düşey izler
    d=np.minimum(dx,dy)+1.6*ince
    kaynak=np.exp(-(np.minimum(dx,dy)/2.2)**2)*(1+.25*np.sin((X+Y)*.9))
    # pas: dikişte ve köşede başlar, aşağı akar; düz yüzeyde küçük noktalar
    kose=np.exp(-dx/26.)*np.exp(-dy/26.);dkp=ss(-.2,1.3,orta+.5*ince)*np.exp(-np.maximum(d,0)/8.)+ss(.2,1.2,orta)*kose*.9
    nokta=(R.random((N,N))<.000090).astype(np.float32);nokta=np.clip(g(nokta,2.4)*30,0,1)*ss(-.4,.6,buyuk)
    kaynakp=np.clip(dkp*.9+nokta,0,1);akma=cek(kaynakp*ss(.1,1.4,fbm(20,1.,25.)),150.)*.26+cek(nokta,80.)*.20;akma=np.clip(akma,0,1)
    kop=ss(2.05,2.16,orta*.72+ince*.62+.30*buyuk+.55*np.exp(-np.maximum(d,0)/9.));kenar=np.clip(ss(1.88,2.08,orta*.72+ince*.62+.30*buyuk+.55*np.exp(-np.maximum(d,0)/9.))-kop,0,1)
    pas=np.clip(kaynakp*.9+akma,0,1)
    solma=ss(-1.1,1.6,buyuk*.7+dik*.75+ton*.35)            # güneş ve tuz: boya tebeşirleşir
    taze=np.zeros((N,N),np.float32)                         # tamir boyası: fırçayla çekilmiş, kenarı düzgün değil
    for _ in range(5):
        cx,cy,w,h=R.uniform(0,N),R.uniform(0,N),R.uniform(60,150),R.uniform(40,190);ax=np.abs((X-cx+N/2)%N-N/2)-w;ay=np.abs((Y-cy+N/2)%N-N/2)-h;taze=np.maximum(taze,ss(3,-3,np.maximum(ax,ay)+4.*fbm(30,.3,1.)))
    L=lambda *c:np.array(c,np.float32)
    c=L(.255,.050,.026)*(1-solma[...,None])+L(.330,.112,.076)*solma[...,None]
    c=c*(1-taze[...,None]*.75)+L(.300,.052,.024)*taze[...,None]*.75
    c*=(1+.10*ton+.07*ince+.07*orta)[...,None]
    kir=ss(.2,2.,dik*.8-buyuk*.3);c*=(1-.40*kir)[...,None]
    c=c*(1-kenar[...,None]*.55)+L(.36,.27,.22)*kenar[...,None]*.55                    # kalkan boyanın açık kıyısı (astar)
    r=L(.150,.052,.016)*(1+.35*ince[...,None])+L(.13,.045,.008)*np.clip(orta,0,2)[...,None]*.5;c=c*(1-pas[...,None]*.85)+r*pas[...,None]*.85
    m=L(.060,.034,.024)*(1+.4*ince[...,None]);c=c*(1-kop[...,None])+m*kop[...,None]
    c*=(1-.35*np.exp(-(np.minimum(dx,dy)/5.)**2)*(1-kaynak*.8))[...,None]
    ruf=np.clip(.62+.16*solma-.16*taze+.14*pas+.05*ince,.2,1)
    h=kaynak*2.2-kop*1.3+kenar*.5+pas*.35*ince+.10*fbm(9)+.9*g(R.standard_normal((N,N)),40)*40.
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5;n=np.stack([-gx*.8,-gy*.8,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    ao=np.clip(1-kop*.25-.3*np.exp(-(np.minimum(dx,dy)/6.)**2),0,1);D=P+'Yuzey/Doku/T_YZ_rampa_celigi_'
    yaz(D+'C.png',np.dstack([srgb(np.clip(c,0,1)),ruf]));yaz(D+'N.png',np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,ao]))
def govde():
    # 2048 px = çevre (birinci kademede 33,7 m) x 42 m
    dx,dy,no=levha(12,14,.5);ton=R.uniform(0,1,168)[no];buyuk=fbm(600);orta=fbm(120);ince=fbm(18);ip=fbm(900,1.,26.);ip2=fbm(60,1.,22.)
    halka=np.exp(-dy/3.)*ss(-.3,1.6,orta+.6*ince)
    ak=cek(halka*ss(.3,1.8,ip2),150.,.8)*.05+cek(g((R.random((N,N))<.00007).astype(np.float32),(22,1.3))*150,120.,1.1)*.075
    akinti=np.clip(ak*.8+ss(.4,2.4,ip*.8+ip2*.5+buyuk*.35)*.55,0,1)
    kop=ss(2.55,2.65,orta*.55+ince*.80+.25*buyuk+1.0*np.exp(-np.minimum(dx,dy)/3.))
    surt=np.zeros((N,N),np.float32)
    for _ in range(170):                                      # hizmet kollarının ve halatların sürtme izleri
        x0,y0=R.integers(0,N),R.integers(0,N);u=R.integers(12,70);a=R.normal(0,.25)+(np.pi/2 if R.random()<.35 else 0);t=np.arange(u*2)/2.;surt[(y0+np.sin(a)*t).astype(int)%N,(x0+np.cos(a)*t).astype(int)%N]=R.uniform(.3,1)
    surt=np.clip(g(surt,.7)*1.8,0,1)*.6
    # servis kapakları: çevresinde aşınmış çizgi ve kazınma; şablon yazılar ayrı dokuda (T_AV_Izler)
    from PIL import ImageDraw,ImageFont
    F=[f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(f)][0];S2=2
    izler=Image.new('L',(N*S2,N*S2),0);cz=ImageDraw.Draw(izler);kap=np.zeros((N,N),np.float32);dolu=[];RR=np.random.default_rng(204)
    YZ=['A9-204','STA 117','LOX 3','VENT','NO STEP','PURGE 6','HOIST','RP-1','31','07','12','UMB 2','LH2','DRAIN','19','44','GSE','STA 860','TANK P','24']
    say=0
    while say<84:
        x,y=int(RR.uniform(40,N-150)),int(RR.uniform(30,N-90));w,h=int(RR.integers(26,58)),int(RR.integers(24,50))
        if any(abs(x-a)<104 and abs(y-b)<66 for a,b in dolu): continue
        dolu.append((x,y));say+=1;ax=np.abs(X-x)-w/2;ay=np.abs(Y-y)-h/2;r=6.;ux=np.maximum(ax+r,0);uy=np.maximum(ay+r,0);d=np.hypot(ux,uy)+np.minimum(np.maximum(ax,ay)+r,0)-r
        if say%5: kap=np.maximum(kap,np.exp(-(d/1.15)**2)*ss(-.9,.5,orta+.7*ince+.2)+np.exp(-np.maximum(np.abs(d)-1.,0)/3.2)*ss(.75,1.0,ince*.8+orta*.35))      # çerçeve + çevresindeki kalkma
        t=YZ[int(RR.integers(0,len(YZ)))];b=int(RR.integers(15,27))*S2;f=ImageFont.truetype(F,b);cz.text(((x-w/2)*S2,(y+h/2+5)*S2),t,font=f,fill=255)
        if say%4==0: cz.line([((x+w/2+6)*S2,(y-h/2)*S2),((x+w/2+6)*S2,(y+h/2)*S2)],fill=255,width=5);cz.polygon([((x+w/2+2)*S2,(y-h/2+8)*S2),((x+w/2+10)*S2,(y-h/2+8)*S2),((x+w/2+6)*S2,(y-h/2-2)*S2)],fill=255)
    iz=np.asarray(izler.resize((N,N),Image.LANCZOS)).astype(np.float32)/255.;iz*=ss(1.75,1.2,ince*.8+orta*.35)*np.clip(.86+.10*orta,.55,1)
    yaz(P+'Vehicles/Dokular/T_AV_Izler.png',iz[:,::-1])      # gövde açılımında u saat yönündedir: resim aynalanır
    # levha dikişi boyunca kalkan boya: kümeler hâlinde, her yerde değil
    dik2=np.minimum(dx,dy);kum=ss(.2,1.2,orta*.75+.45*buyuk);dkk=np.exp(-dik2/4.5)*ss(.40,.68,ince*.75+orta*.4)*kum
    kop=np.maximum(kop,np.maximum(np.clip(kap,0,1),dkk))
    tonu=np.clip(.5+.30*(ton-.5)+.13*buyuk+.05*orta-.30*np.exp(-(np.minimum(dx,dy)/1.1)**2),0,1)
    erime=np.clip(.5+.22*ip2+.20*ip+.10*orta,0,1)
    yaz(P+'Vehicles/Dokular/T_AV_Govde.png',(np.dstack([akinti,np.clip(np.maximum(kop,surt),0,1),tonu,erime]))[:,::-1])
if __name__=='__main__': celik();govde()
