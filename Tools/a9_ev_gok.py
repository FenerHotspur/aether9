# Evin ve kasabanın gökleri: sahibin dört havası (Paketler_2612/dort_yon/asil/4k/09) çepeçevre 360 derecelik kuşağa sarılır; şimşek dalı (10) ve gök gürültüsü.
# -> Paket/Gok/T_EV_Gok{Altin,Firtina,Alaca,Gece}.png (4096x1024: yatay 360 derece, dikey ufuktan 60 dereceye), T_EV_Simsek.png, 08_Ses/Expedition/SW_EV_Gok{0,1,2}.wav.   python3 Tools/a9_ev_gok.py
# Resim 90 derecelik görüş sayılır, dört kez aynalanarak döner; yüksekliği yönle yavaşça değişir ki tekrar göze batmasın. Güneş yalnız bir yöndedir.
import cv2,numpy as np,os,wave
R='/home/claude/aether9/Kaynak_Varliklar/';S=R+'Paketler_2612/dort_yon/asil/4k/';K=R+'Paket/Gok/';os.makedirs(K,exist_ok=True)
a=cv2.imread(S+'09_skydome_florida_moods_4k.png').astype('f');Hh,Wh=a.shape[0]//2,a.shape[1]//2
Q=dict(Altin=a[8:Hh-8,8:Wh-10],Firtina=a[8:Hh-8,Wh+10:-8],Alaca=a[Hh+8:-8,8:Wh-10],Gece=a[Hh+8:-8,Wh+10:-8]);W,H=4096,1024
az=(np.arange(W)+.5)/W*2*np.pi;el=(1-(np.arange(H)+.5)/H)*np.radians(60);AZ,EL=np.meshgrid(az,el)
# beş dilim, 72 derece arayla; her biri 90 derece kaplar, 18 derecelik payda birbirine karışır. Aynalı ve boyu değişik dilimler: dikiş ve bakışım göze çarpmaz.
DL=((0,1,1.),(1,-1,1.22),(2,1,.86),(3,1,1.12),(4,-1,.94))
def dilim(k,ay,sc,I,y0):
    h,w=I.shape[:2];u=(AZ-k*2*np.pi/5+np.pi)%(2*np.pi)-np.pi;ag=np.clip((np.pi/4-np.abs(u))/np.radians(18),0,1);ag=ag*ag*(3-2*ag);uu=np.clip(u,-np.pi/4,np.pi/4);X=(.5+.5*ay*np.tan(uu))*(w-1);Yp=y0-np.tan(EL)/np.cos(uu)*sc*w/2;Yp=np.where(Yp<0,np.minimum(-Yp*.6,h*.30),Yp);return cv2.remap(I,X.astype('f'),np.clip(Yp,0,y0).astype('f'),cv2.INTER_LINEAR),ag[...,None]
O=[]
for ad,I in Q.items():
    h,w=I.shape[:2];g=I.mean((1,2));y0=int(h*.94)+int(np.argmax(np.abs(np.diff(cv2.GaussianBlur(g[int(h*.94):,None],(1,5),0)[:,0]))))-3      # ufuk satırı
    J=I
    if ad=='Altin':
        yy,xx=np.mgrid[:h,:w];sx,sy=np.unravel_index(np.argmax(cv2.GaussianBlur(I.mean(2),(0,0),9)[:int(h*.92)]),(int(h*.92),w))[::-1];print('gunes',sx/w,(y0-sy)/w)
        m=np.exp(-((xx-sx)**2+((yy-sy)*1.5)**2)/(2*(w*.085)**2))[...,None];J=I*(1-m)+np.roll(I,int(w*.24),1)*m
    p=0;ag=0
    for k,ay,sc in DL: r_,g_=dilim(k,ay,sc,I if k==0 else J,y0);p=p+r_*g_;ag=ag+g_
    p=(p/ag).astype('f')
    if ad=='Altin': d=(np.cos(AZ)*.5+.5)[...,None];p=p*(np.float32((.98,.80,.72))*(1-d)+d)
    f=np.clip((EL-np.radians(34))/np.radians(20),0,1)[...,None];bl=cv2.GaussianBlur(np.hstack([p,p,p]),(0,0),46)[:,W:2*W];p=(p*(1-f)+bl*f).astype('f')
    p+=np.random.default_rng(3).normal(0,.8,p.shape[:2])[...,None];p=np.clip(p,0,255).astype('uint8');cv2.imwrite(K+'T_EV_Gok%s.png'%ad,p);O.append(cv2.resize(p,(1400,350),interpolation=cv2.INTER_AREA));print(ad,'ufuk',y0/h)
cv2.imwrite('/tmp/x/gok.jpg',np.vstack(O))
v=cv2.imread(S+'10_vfx_cloud_lightning_fog_rain_4k.png');b=v[60:Hh-20,int(Wh+Wh*.26):int(Wh+Wh*.72)];cv2.imwrite(K+'T_EV_Simsek.png',cv2.resize(b,(1024,1024),interpolation=cv2.INTER_AREA))
# gök gürültüsü: şimşek kanalı uzundur, sesi parça parça gelir; uzaklaştıkça tizi havada kaybolur (1 km'de çatırtı, 4 km'de yalnız gümbürtü)
sr=48000
for n,(km,sn) in enumerate(((1.1,8.),(2.4,10.),(4.5,12.))):
    r=np.random.default_rng(71+n);N=int(sr*sn);y=np.zeros(N)
    for i in range(int(110/km**.5)):
        t0=r.gamma(1.6,.9*(1+.25*km));L=int(sr*r.uniform(.05,.35));j=int(t0*sr)
        if j+L>=N: continue
        e=np.exp(-np.arange(L)/(L*.25))*r.uniform(.2,1)**2/(1+t0*.35);y[j:j+L]+=r.normal(size=L)*e
    F=np.fft.rfft(y);fr=np.fft.rfftfreq(N,1/sr);fc=2600/km**1.55;F*=(1/(1+(fr/fc)**2))*(fr/(fr+22))/np.sqrt(1+(fr/90)**1.2);y=np.fft.irfft(F,N);d=np.exp(-np.arange(int(sr*2.6))/(sr*.8))*r.normal(size=int(sr*2.6));y2=np.fft.irfft(np.fft.rfft(y,2*N)*np.fft.rfft(d,2*N))[:N];y=y/np.abs(y).max()*.75+y2/np.abs(y2).max()*.45
    y*=np.minimum(1,np.arange(N)[::-1]/(sr*2.));y=np.tanh(y*1.3);y*=.8/np.abs(y).max();w=wave.open(R+'08_Ses/Expedition/SW_EV_Gok%d.wav'%n,'wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((y*32767).astype('<i2').tobytes());w.close()
