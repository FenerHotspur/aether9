# Yolun asfaltı: Florida güneşinde ağarmış, taşı ortaya çıkmış açık gri asfalt; ince çatlaklar, şeritte lastik koyuluğu ve yağ damlası, kesintisiz ince çift sarı çizgi (sahibin cadde resimleri, 26 Aralık 17:00).
# Omuzdaki kum ve ot olduğu gibi kalır. Paket/Ev/T_EV_Yol.png yerinde yenilenir; ilk hâli git'te.   python3 Tools/a9_ev_yol.py <eski.png>
import cv2,numpy as np,sys
K='/home/claude/aether9/Kaynak_Varliklar/Paket/Ev/T_EV_Yol.png';e=cv2.imread(sys.argv[1],-1).astype('f');N=1024;r=np.random.default_rng(70);yy,xx=np.mgrid[0:N,0:N].astype('f')
def g(sx,sy=None):
    sy=sy or sx;f=np.fft.rfft2(r.normal(0,1,(N,N)));a=np.fft.irfft2(f*np.exp(-2*np.pi**2*((np.fft.rfftfreq(N)[None]*sx)**2+(np.fft.fftfreq(N)[:,None]*sy)**2)),s=(N,N)).astype('f');return a/a.std()
c=np.float32((134,146,154))*np.ones((N,N,1),'f');c*=(1+.045*g(60)+.035*g(18)+.028*g(5))[...,None]
tas=g(.75);c*=(1+.050*np.clip(tas,-2,2.4))[...,None];ko=np.clip(g(1.0)-2.0,0,1)[...,None];c=c*(1-.24*ko);be=np.clip(g(.9)-2.1,0,1)[...,None];c=c*(1-.35*be)+np.float32((196,204,210))*.35*be                       # açık ve koyu taneler
m=N/9.;X=(xx-N/2)/m
iz=sum(np.exp(-((np.abs(X)-a)/.26)**2) for a in(.95,2.45));ya=np.exp(-((np.abs(X)-1.7)/.24)**2);c*=(1-.055*iz*(1+.3*g(3,70))-.13*ya*np.clip(1+.5*g(8,60),0,2))[...,None]      # tekerlek izi, ortada yağ koyuluğu
for _ in range(46):
    x,y=N/2+r.choice((-1,1))*(1.7+r.normal(0,.30))*m,r.uniform(0,N);R_=r.uniform(1.5,6);d=np.hypot(xx-x,(np.abs(yy-y)+0));c*=(1-r.uniform(.12,.34)*np.exp(-(d/R_)**2.4))[...,None]
cat=np.zeros((N,N),'f')
def catlak(x,y,t,n,k,dal=1):
    for i in range(n):
        t+=r.normal(0,.34);x2,y2=x+7*np.cos(t),y+7*np.sin(t)
        for o in(-N,0,N): cv2.line(cat,(int(x*8),int((y+o)*8)),(int(x2*8),int((y2+o)*8)),float(k*r.uniform(.45,1)),1,cv2.LINE_AA,3)
        x,y=x2,y2
        if dal and r.random()<.05: catlak(x,y,t+r.choice((-1,1))*r.uniform(.6,1.3),int(n*.4),k*.7,0)
for _ in range(13): catlak(r.uniform(N*.18,N*.82),r.uniform(0,N),r.choice((0,np.pi/2))+r.normal(0,.35),int(r.integers(18,60)),r.uniform(.5,1.))
ge=cv2.GaussianBlur(cat,(0,0),1.6);c*=(1-.62*np.clip(cat,0,1)-.16*np.clip(ge*2,0,1))[...,None]
as_=np.clip(1.35*g(1.0)*.18+.80+.16*g(9),0,1)                                          # boyanın aşınması
def cizgi(x0,w,ren,k=.9):
    global c
    a=np.clip((w/2-np.abs(X-x0-.006*g(3,30)))*m+.5,0,1)*np.clip(as_*1.25-.12*np.clip(tas,0,2),0,1)*(1-.7*np.clip(cat,0,1))*k;c=c*(1-a[...,None])+np.float32(ren)*(1+.03*g(4))[...,None]*a[...,None]
for s in(1,-1): cizgi(s*.115,.095,(66,156,196));cizgi(s*3.02,.10,(206,212,214),.88)
eg=e[...,:3];ot=np.clip((np.abs(X)-3.10-.06*g(10)-.04*g(3))/.10,0,1)[...,None]          # omuz: eski kum ve ot
o=e.copy();o[...,:3]=c*(1-ot)+eg*ot;cv2.imwrite(K,np.clip(o,0,255).astype('uint8'));cv2.imwrite('/tmp/x/yol.jpg',np.clip(np.hstack([eg,o[...,:3]]),0,255)[:900])
