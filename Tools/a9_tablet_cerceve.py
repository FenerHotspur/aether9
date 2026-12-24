# Oyun içi pano: kenarları kırılmış eski tablet çerçevesi ve üstündeki çatlak cam. Kendi üretimimiz. 24.12.2026
import numpy as np,cv2
rng=np.random.default_rng(1969);W,H=1840,1044;SX,SY,SW,SH=90,78,1660,888;S=2
def gurultu(w,h,s,seed):
    r=np.random.default_rng(seed);a=r.normal(size=(max(2,int(h/s)+3),max(2,int(w/s)+3))).astype(np.float32)
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC);return (a-a.mean())/a.std()
def fbm(w,h,s,seed): return sum(gurultu(w,h,max(1.5,s/2**i),seed+i)*0.55**i for i in range(5))
def yuvarlak(w,h,x,y,ww,hh,r):
    m=np.zeros((h,w),np.uint8);cv2.rectangle(m,(x+r,y),(x+ww-r,y+hh),255,-1);cv2.rectangle(m,(x,y+r),(x+ww,y+hh-r),255,-1)
    for cx,cy in((x+r,y+r),(x+ww-r,y+r),(x+r,y+hh-r),(x+ww-r,y+hh-r)): cv2.circle(m,(cx,cy),r,255,-1,cv2.LINE_AA)
    return m
w,h=W*S,H*S
dis=yuvarlak(w,h,10*S,10*S,(W-20)*S,(H-20)*S,44*S)
# kırılmış kenarlar: çokgen parçalar koparılır, büyükleri köşelerde
kop=np.zeros((h,w),np.uint8)
def kopar(cx,cy,r,n=9):
    a=np.sort(rng.uniform(0,6.283,n));q=r*rng.uniform(0.45,1.0,n);cv2.fillPoly(kop,[np.stack([cx+q*np.cos(a),cy+q*np.sin(a)],1).astype(np.int32)],255)
for cx,cy,r in((W-22,H-16,78),(W-92,H-8,42),(W-10,H-98,36),(14,20,46),(64,8,24),(W*0.36,6,26),(W*0.37+22,6,17),(W-8,H*0.63,24),(8,H*0.31,19)): kopar(cx*S,cy*S,r*S)
for _ in range(46):
    k=rng.integers(4);t=rng.uniform(0.04,0.96);r=rng.uniform(4,12)*S
    kopar(*[(t*w,10*S),(t*w,h-10*S),(10*S,t*h),(w-10*S,t*h)][k],r,7)
sekil=cv2.subtract(dis,kop)
ic=yuvarlak(w,h,(SX-3)*S,(SY-3)*S,(SW+6)*S,(SH+6)*S,10*S)
d=cv2.distanceTransform((sekil>127).astype(np.uint8),cv2.DIST_L2,5)/S         # kenardan içeri
dk=cv2.distanceTransform((kop<127).astype(np.uint8),cv2.DIST_L2,5)/S         # kopan yere uzaklık
di=cv2.distanceTransform((ic<127).astype(np.uint8),cv2.DIST_L2,5)/S          # ekrana uzaklık
n1=fbm(w,h,46*S,3);n2=fbm(w,h,9*S,20);n3=gurultu(w,h,1.6*S,40)
boya=np.array([0.742,0.715,0.638],np.float32)*(1+0.022*n1+0.012*n3)[...,None]
metal=np.array([0.215,0.205,0.190],np.float32)*(1+0.10*n2+0.10*n3)[...,None]
pas=np.array([0.36,0.215,0.125],np.float32)*(1+0.18*n2)[...,None]
# aşınma: kenarda, kopuk çevresinde ve ekran kenarında boya dökülür
as_=np.clip((3.4-d+3.2*n2+1.2*n1)/1.6,0,1);as_=np.maximum(as_,np.clip((6.5-dk+4.5*n2)/1.5,0,1));as_=np.maximum(as_,np.clip((1.8-di+2.0*n2)/1.2,0,1)*0.8)
as_=np.maximum(as_,np.clip((n1*0.9+n2*0.8-2.75)/0.25,0,1))
c=boya*(1-as_[...,None])+metal*as_[...,None]
hal=np.clip(cv2.GaussianBlur(as_.astype(np.float32),(0,0),2.4*S)*1.5-as_,0,1)*np.clip(0.55+0.5*n1,0,1);c=c*(1-0.42*hal[...,None])+pas*0.42*hal[...,None]
kir=np.clip(1-di/26,0,1)**2*0.30+np.clip(1-d/20,0,1)**2*0.16+0.05*np.clip(n1,0,2);c*=(1-kir)[...,None]
# pah ve ışık: yükseklikten normal
y=np.minimum(d,13)/13;y=1-(1-y)**2;y=y*13-as_*1.1+np.where(di<9,-(9-di)*0.55,0);y=cv2.GaussianBlur(y.astype(np.float32),(0,0),1.0*S)
gx=cv2.Sobel(y,cv2.CV_32F,1,0,ksize=3)*S/8;gy=cv2.Sobel(y,cv2.CV_32F,0,1,ksize=3)*S/8
isik=np.clip((-gx*(-0.45)-gy*(-0.75)+1.0)/np.sqrt(1+gx*gx+gy*gy),0.25,1.9);c*=isik[...,None]
# ince çizikler
for _ in range(120):
    x0,y0=rng.uniform(0,w),rng.uniform(0,h);a=rng.normal(0.4,0.8);l=rng.uniform(8,70)*S;o=c.copy()
    q=(int(x0+l*np.cos(a)),int(y0+l*np.sin(a)));x1,x2=sorted((int(x0),q[0]));y1,y2=sorted((int(y0),q[1]));p=4
    sl=np.s_[max(0,y1-p):y2+p,max(0,x1-p):x2+p];m=np.zeros(c.shape[:2],np.uint8)[sl]
    if m.size==0: continue
    cv2.line(m,(int(x0)-max(0,x1-p),int(y0)-max(0,y1-p)),(q[0]-max(0,x1-p),q[1]-max(0,y1-p)),255,1,cv2.LINE_AA)
    k=(m/255.*rng.uniform(0.15,0.5))[...,None];c[sl]=c[sl]*(1-k)+(0.88 if rng.random()<.5 else 0.25)*k
# vidalar
for vx,vy in((52,H-46),(W-46,46),(118,38),(W-168,H-40)):
    X,Y,R=vx*S,vy*S,12*S;yy,xx=np.mgrid[Y-R-8:Y+R+8,X-R-8:X+R+8];rr=np.hypot(xx-X,yy-Y);al=np.clip(R-rr,0,1)[...,None]
    t=0.40+0.16*((-(xx-X)*0.5-(yy-Y)*0.8)/R);t*=np.where(rr>R*0.86,0.62,1);u=(xx-X)*0.86+(yy-Y)*0.5;v=-(xx-X)*0.5+(yy-Y)*0.86
    t=np.where((np.abs(u)<1.6*S)&(rr<R*0.72),0.10,t);t=np.where((np.abs(v)<1.6*S)&(rr<R*0.72),0.10,t)
    sl=np.s_[Y-R-8:Y+R+8,X-R-8:X+R+8];c[sl]*=(1-0.5*np.clip(1-(rr-R)/6/S,0,1)*(rr>R))[...,None];c[sl]=c[sl]*(1-al)+t[...,None]*np.array([1,.97,.90])*al
a=np.clip(sekil/255.,0,1)*(1-ic/255.)
fr=np.dstack([np.clip(c,0,1),a]);fr=cv2.resize(fr.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
def yaz(ad,im): cv2.imwrite('Kaynak_Varliklar/Arayuz/%s.png'%ad,(np.clip(im[...,[2,1,0,3]],0,1)*255+0.5).astype(np.uint8))
yaz('T_A9_TabletCerceve',fr)
# ---- cam: köşeden yayılan çatlak, yansıma, çizik ve parmak izi. Renk ve saydamlık
gw,gh=1660,888;w2,h2=gw*2,gh*2;ck=np.zeros((h2,w2),np.uint8);kn=np.zeros((h2,w2),np.uint8)
O=np.array([w2-140,h2-104.]) # darbe noktası: kopan köşenin altı
isin=[]
for i,an in enumerate(-np.linspace(1.72,3.98,15)+rng.normal(0,0.05,15)):
    L=rng.uniform(180,560)*(2.1 if i in(4,8) else 1.0)*1.25;p=[O.copy()];t=an
    while np.linalg.norm(p[-1]-O)<L: t+=rng.normal(0,0.085)+0.05*(an-t);p.append(p[-1]+rng.uniform(16,44)*np.array([np.cos(t),np.sin(t)]))
    isin.append(p);P=np.array(p)
    for j in range(len(p)-1): cv2.line(ck,tuple(P[j].astype(int)),tuple(P[j+1].astype(int)),int(235*(1-0.75*j/len(p))),2 if j<len(p)*0.45 else 1,cv2.LINE_AA)
for an in(-0.2,-0.9,0.6,1.4,2.2):
    q=O+rng.uniform(80,170)*np.array([np.cos(an),np.sin(an)]);cv2.line(ck,tuple(O.astype(int)),tuple(q.astype(int)),200,2,cv2.LINE_AA)
for r in(34,72,128,205,330):                                                   # halkalar: komşu ışınları bağlar
    for a1,b1 in zip(isin[:-1],isin[1:]):
        if rng.random()<(0.92 if r<140 else 0.5):
            f=lambda p:min(p,key=lambda q:abs(np.linalg.norm(q-O)-r*rng.uniform(.88,1.12)))
            u,v=f(a1),f(b1)
            if np.linalg.norm(u-O)>r*0.6 and np.linalg.norm(v-O)>r*0.6:
                m=(u+v)/2+rng.normal(0,r*0.04,2);cv2.polylines(ck,[np.array([u,m,v]).astype(np.int32)],False,170,1,cv2.LINE_AA)
                if rng.random()<0.32 and r<140: cv2.fillPoly(kn,[np.array([O,u,m,v]).astype(np.int32)],int(rng.uniform(20,75)))
cv2.circle(ck,tuple(O.astype(int)),9,255,-1,cv2.LINE_AA)
go=cv2.GaussianBlur(np.roll(ck,(4,4),(0,1)),(0,0),1.6)                       # çatlağın kâğıda düşen gölgesi
yy,xx=np.mgrid[0:h2,0:w2].astype(np.float32);u=(xx/w2)*1.0+(yy/h2)*0.52
bant=lambda a,b,s:1/(1+np.exp(-(u-a)/s))*1/(1+np.exp((u-b)/s))
ya=0.15*bant(0.16,0.40,0.006)+0.08*bant(0.435,0.475,0.005);ya*=np.clip(1.2-yy/h2*0.95,0,1)
ya+=0.10*np.clip(1-np.minimum(np.minimum(xx,w2-xx),np.minimum(yy,h2-yy))/26,0,1)**2
iz=np.zeros((h2,w2),np.uint8)
for _ in range(70):
    x0,y0=rng.uniform(0,w2),rng.uniform(0,h2);an=rng.normal(0.5,0.7);l=rng.uniform(20,220);cv2.line(iz,(int(x0),int(y0)),(int(x0+l*np.cos(an)),int(y0+l*np.sin(an))),int(rng.uniform(25,80)),1,cv2.LINE_AA)
toz=np.clip(gurultu(w2,h2,120,77)-0.9,0,1)*0.030
be=np.clip(ck/255.*0.95+kn/255.*0.55+iz/255.*0.55+ya+toz,0,1);ke=np.minimum(np.minimum(xx,w2-xx),np.minimum(yy,h2-yy));ko=1-(1-go/255.*0.62)*(1-0.24*np.clip(1-ke/300,0,1)**2)   # camın kenar gölgesi
al=1-(1-be)*(1-ko);col=np.where(al>1e-4,be/np.maximum(al,1e-4),0)
cam=np.dstack([col*0.985,col,col*0.985,al]).astype(np.float32);cam=cv2.resize(cam,(gw,gh),interpolation=cv2.INTER_AREA);yaz('T_A9_TabletCam',cam)
