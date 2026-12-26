# Kasabanın öğle göğü: puslu mavi, uzakta kümülüs (sahibin resimleri florida70/11 ve 10) ve masmavi açık yaz günü -> Paket/Gok/T_EV_Gok{Ogle,Mavi}.png (düzen a9_ev_gok.py ile aynı).  python3 Tools/a9_ev_gok_ogle.py
import cv2,numpy as np
s=open('/home/claude/aether9/Tools/a9_ev_gok.py',encoding='utf-8').read();A='/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/florida70/asil/';K='/home/claude/aether9/Kaynak_Varliklar/Paket/Gok/'
W,H=4096,1024;az=(np.arange(W)+.5)/W*2*np.pi;el=(1-(np.arange(H)+.5)/H)*np.radians(60);AZ,EL=np.meshgrid(az,el)
b=cv2.imread(A+'11_uzay_merkezi.jpg')[0:552,740:2280].astype('f')[:,:830];a=cv2.imread(A+'10_mekik_1979.jpg')[0:700,0:920].astype('f')
ba=np.clip((40-(b[...,0]-b[...,2]))/26,0,1)*np.clip((cv2.GaussianBlur(b,(0,0),2).mean(2)-172)/30,0,1);yb=np.arange(552)/552;ba=cv2.GaussianBlur(ba,(0,0),1.2)*np.clip((1.02-yb)/.35,0,1)[:,None]**.8;kx=np.minimum(np.arange(830),829-np.arange(830))/829;ba*=np.clip(kx*7,0,1)[None];b=np.dstack([b,ba*255])
ah=cv2.GaussianBlur(a,(0,0),2)-cv2.GaussianBlur(a,(0,0),60);aa=np.clip(ah.mean(2)/7,0,1)*.55;kx=np.minimum(np.arange(920),919-np.arange(920))/919;aa*=np.clip(kx*7,0,1)[None];a=np.dstack([np.full_like(a,240),aa*255])
def dilim(k,ay,sc,I,y0,n=5,yar=np.pi/4):
    h,w=I.shape[:2];u=(AZ-k*2*np.pi/n+np.pi)%(2*np.pi)-np.pi;ag=np.clip((yar-np.abs(u))/np.radians(20),0,1);ag=ag*ag*(3-2*ag);uu=np.clip(u,-yar,yar);X=(.5+.5*ay*uu/yar)*(w-1);Yp=y0-np.tan(EL)*sc*w/2/np.tan(yar);Yp=np.where(Yp<0,np.minimum(-Yp*.6,h*.30),Yp);return cv2.remap(I,X.astype('f'),np.clip(Yp,0,y0).astype('f'),cv2.INTER_CUBIC),ag[...,None]
t=np.clip(EL/np.radians(60),0,1)[...,None]                                             # ufukta beyaz pus, tepede mavi: resmin kendi renkleri
p=np.where(t<.22,np.float32((222,221,214))*(1-t/.22)+np.float32((227,212,192))*(t/.22),np.float32((227,212,192))*(1-(t-.22)/.78)+np.float32((212,172,128))*((t-.22)/.78))
gu=np.exp(-(np.minimum(AZ,2*np.pi-AZ)/1.1)**2)[...,None];p=p+(np.float32((236,234,230))-p)*gu*.35                                                # güneşin yanı daha beyaz
n=cv2.resize(cv2.GaussianBlur(np.random.default_rng(6).normal(0,1,(64,512)).astype('f'),(0,0),sigmaX=9,sigmaY=1.3),(W,H),interpolation=cv2.INTER_CUBIC);n/=n.std();n[:,:300]=n[:,:300]*np.linspace(0,1,300)+n[:,-300:][:,::-1]*0;kx=np.minimum(np.arange(W),W-1-np.arange(W))/W;p=p+(np.float32((240,238,234))-p)*(np.clip(n*.5-.1,0,1)*np.clip(kx*12,0,1)[None]*np.clip(EL/.35,0,1))[...,None]*.42      # ince tüy bulut
no=cv2.resize(cv2.GaussianBlur(np.random.default_rng(8).normal(0,1,(24,96)).astype('f'),(0,0),1.6),(W,H),interpolation=cv2.INTER_CUBIC);no/=no.std()
for c,ay,yar,sc in((.35,1,.46,1.),(1.75,-1,.62,1.15),(2.75,1,.34,1.05),(4.0,-1,.50,.95),(5.35,1,.72,1.35)):                   # beş küme: yeri, yönü, genişliği ve boyu ayrı
    h,w=b.shape[:2];u=(AZ-c+np.pi)%(2*np.pi)-np.pi;X=(.5+.5*ay*np.clip(u/yar,-1,1))*(w-1);Yp=h-2-np.tan(EL)*sc*w/2/np.tan(yar);r_=cv2.remap(b,X.astype('f'),np.clip(Yp,0,h-2).astype('f'),cv2.INTER_CUBIC);e=np.clip((1-np.abs(u)/yar)*3.2+no*.45-.25,0,1)*np.clip((Yp-2)/40,0,1)*np.clip((h*.86-Yp)/(h*.30),0,1);g_=(np.clip(r_[...,3]/255,0,1)*e*e*(3-2*e))[...,None];p=p*(1-g_)+r_[...,:3]*g_
p=p.astype('f');p+=np.random.default_rng(4).normal(0,.8,p.shape[:2])[...,None];p=np.clip(p,0,255).astype('uint8');cv2.imwrite(K+'T_EV_GokOgle.png',p);cv2.imwrite('/tmp/x/gok.jpg',cv2.resize(p,(1600,400),interpolation=cv2.INTER_AREA))

# masmavi yaz günü: tepede koyu, ufka doğru açılan temiz mavi; ufka yakın, altı düz küçük kümülüsler (yumaklardan kurulur, güneş arkadan ve yukarıdan)
t=np.clip(EL/np.radians(60),0,1);D_=np.float32([(236,214,184),(230,190,140),(222,164,96),(208,138,66),(188,112,44)]);x_=np.float32([0,.10,.32,.65,1.]);p=np.dstack([np.interp(t,x_,D_[:,c]) for c in range(3)]).astype('f')
su=np.radians(56);cg=np.cos(EL)*np.cos(su)*np.cos(AZ)+np.sin(EL)*np.sin(su);an=np.arccos(np.clip(cg,-1,1))[...,None];p=p+(np.float32((250,240,226))-p)*(.50*np.exp(-(an/.30)**1.2)+.10*np.exp(-(an/1.1)**2));r=np.random.default_rng(12);S_=W/(2*np.pi)
def fbm(h,w,s0):
    n=np.zeros((h,w),'f')
    for o in range(5): g=r.normal(0,1,(max(int(h/s0*2**o),2)+3,max(int(w/s0*2**o),2)+3)).astype('f');n+=cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)*.55**o
    return n/n.std()
def kume(c,taban,en,boy):                                                       # radyan; panonun pikseline çizilir
    w,h=int(en*S_*1.5),int(boy*S_*1.7);al=np.zeros((h,w),'f');yk=np.zeros((h,w),'f');yy,xx=np.mgrid[0:h,0:w].astype('f');b0=h*.80
    for _ in range(int(60+en*420)):
        u=r.normal(0,.30);bo=np.exp(-(u/.34)**2)*(.6+.4*np.sin(u*13+c*5));px=w/2+u*w*.55;q=r.random()**.8;py=b0-q*bo*h*.66;R_=h*(.17-.08*q)*r.uniform(.7,1.25);d=1-((xx-px)**2+(yy-py)**2)/R_**2;m=np.clip(d*2.2,0,1);ny=(py-yy)/R_;nx=(xx-px)/R_;l=.66+.30*ny+.10*nx+.10*q;al=np.maximum(al,m);yk=yk*(1-m)+l*m
    n=fbm(h,w,h*.16);n2=fbm(h,w,h*.07);al=cv2.remap(al,xx+n*h*.022,yy+n2*h*.022,cv2.INTER_LINEAR);yk=cv2.remap(yk,xx+n*h*.03,yy+n2*h*.03,cv2.INTER_LINEAR);yk=cv2.GaussianBlur(yk,(0,0),h*.012)+.045*n2*al
    al=np.clip((al-.30+.10*n2)*1.9,0,1)*np.clip((b0+h*.05+n*h*.012-yy)/(h*.07),0,1);al=cv2.GaussianBlur(al,(0,0),1.6);al*=np.clip(np.minimum(np.arange(w),w-1-np.arange(w))/12,0,1)[None]*np.clip(np.arange(h)/12,0,1)[:,None]
    yk=np.clip(yk*.62+.40*np.clip((b0-yy)/(h*.62),0,1)+.12,0,1)[...,None];ren=np.float32((206,190,178))*(1-yk)+np.float32((250,250,249))*yk;x0=int(c*S_-w/2);y0=int(H-1-taban/np.radians(60)*H-b0);X=(np.arange(w)+x0)%W;Y0=max(y0,0);Y1=min(y0+h,H);Q=np.ix_(np.arange(Y0,Y1),X);a_=al[Y0-y0:Y1-y0,:,None]*.95;p[Q]=p[Q]*(1-a_)+ren[Y0-y0:Y1-y0]*a_
for c,ta,en,bo in((.35,.050,.16,.05),(.95,.065,.30,.11),(1.75,.045,.13,.04),(2.35,.075,.40,.15),(3.05,.050,.18,.06),(3.6,.060,.24,.09),(4.35,.045,.14,.045),(4.9,.070,.34,.12),(5.75,.055,.22,.08)): kume(c,ta,en,bo)
hz=np.clip(1-EL/.16,0,1)[...,None]**1.5;p=p*(1-.45*hz)+np.float32((238,222,200))*.45*hz
p=p.astype('f')+r.normal(0,.8,p.shape[:2])[...,None];p=np.clip(p,0,255).astype('uint8');cv2.imwrite(K+'T_EV_GokMavi.png',p);cv2.imwrite('/tmp/x/gok2.jpg',np.vstack([cv2.resize(p,(1600,400),interpolation=cv2.INTER_AREA),p[600:1024,1000:2600]]))
