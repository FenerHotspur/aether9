# Sahibin Ay paketi: dikişsiz, gölgesi alınmış regolit ve bazalt dokuları. python3 Tools/a9_aydoku.py
import cv2,numpy as np,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Alet/'
def dikissiz(a):
    """yarım kaydırılmış kopya ortadaki dikişi örter; geçiş, iki dokunun koyuluğuna göre kırık bir çizgidir"""
    h,w=a.shape[:2];b=np.roll(a,(h//2,w//2),(0,1));Y,X=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(X,w-1-X)/w,np.minimum(Y,h-1-Y)/h);n=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(h,w)).astype(np.float32),(0,0),9);n=n/n.std()*.018+(a.mean(2)-b.mean(2))*.0006
    m=np.clip((d-.13+n)/.03+.5,0,1)[...,None];return a*m+b*(1-m)
def duzle(a,s,h): f=np.pad(a,((s*2,)*2,(s*2,)*2,(0,0)),'wrap');b=cv2.GaussianBlur(f,(0,0),s)[s*2:-s*2,s*2:-s*2];return a/np.maximum(b,1)*(b.mean((0,1))*h+b*(1-h))
for n,o in(('moon_regolith_tileable','Regolit'),('moon_dust_tracks_tileable','Iz')):
    a=cv2.imread(D+'Ay/%s.jpg'%n).astype(np.float32);a=duzle(dikissiz(a),70,.75);cv2.imwrite(D+'Doku/T_AY_%s.png'%o,np.clip(a,0,255).astype(np.uint8))
# bazalt: kayanın geniş kırık yüzlerinden kareler, tek dokuda örülür
i=cv2.imread(D+'Ay/moon_boulder_large.png')[...,:3].astype(np.float32);P=[(420,330,150),(190,520,150),(330,480,150),(480,760,140),(660,380,150),(250,300,140),(640,560,140),(330,620,140)];r=np.random.default_rng(9);T=np.zeros((1024,1024,3),np.float32);A=np.zeros((1024,1024,1),np.float32)
for k in range(420):
    x,y,s=P[r.integers(len(P))];q=i[y:y+s,x:x+s];z=int(r.integers(190,300));q=cv2.resize(q,(z,z),interpolation=cv2.INTER_CUBIC);q=np.rot90(q,r.integers(4));q=q[:,::-1] if r.random()<.5 else q
    q=q/np.maximum(cv2.GaussianBlur(q,(0,0),60),1)*np.array([104,106,106])*r.uniform(.86,1.14);Y,X=np.mgrid[0:z,0:z]/z*2-1;m=np.clip((1-np.maximum(abs(X),abs(Y)))*3,0,1)[...,None]**1.5
    xs=(np.arange(z)+r.integers(1024))%1024;ys=(np.arange(z)+r.integers(1024))%1024;I=np.ix_(ys,xs);T[I]=T[I]*(1-m)+q*m;A[I]=np.maximum(A[I],m)
cv2.imwrite(D+'Doku/T_AY_Bazalt.png',np.clip(T,0,255).astype(np.uint8))
for o in('Regolit','Bazalt','Iz'): t=cv2.imread(D+'Doku/T_AY_%s.png'%o);cv2.imwrite('/tmp/ay_%s.jpg'%o,cv2.resize(np.tile(t,(2,2,1)),(700,700),interpolation=cv2.INTER_AREA));print(o,t.mean((0,1)))
