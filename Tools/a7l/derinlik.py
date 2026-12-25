# Dolabın içi: sahibin resmi gerçek derinliğe oturur. Ön kat (giysi, kask, eldiven, çizme, çanta, raflar) ve arka kat (duvarlar) ayrı.
# Girdi /tmp/dolap/{a.png,m.npz}; çıktı /tmp/dolap/{kat.npz,on.png,arka.png}
import cv2,numpy as np
a=cv2.imread('/tmp/dolap/a.png');M=dict(np.load('/tmp/dolap/m.npz'));H,W=a.shape[:2];CM=.122
yy,xx=np.mgrid[0:H,0:W].astype('f')
D=np.full((H,W),np.nan,'f')                                # cm, ön yüzden içeri
LEV=[]
def yama(P):
    LEV.append(P)
    """[(x,y,derinlik)...] çokgeni: derinlik köşelerden doğrusal"""
    m=np.zeros((H,W),'uint8');cv2.fillPoly(m,[np.int32([p[:2] for p in P])],1);A=np.float64([[p[0],p[1],1] for p in P]);k=np.linalg.lstsq(A,np.float64([p[2] for p in P]),rcond=None)[0]
    D[m>0]=(xx*k[0]+yy*k[1]+k[2])[m>0]
G=58.
# --- arka kat
yama([(25,60,G),(600,60,G),(600,1760,G),(25,1760,G)])
yama([(598,250,G),(776,110,2),(776,1690,2),(598,1560,G)])                                  # sağ duvar
yama([(25,470,40),(170,455,40),(175,1130,40),(25,1130,40)])                                # sol donanım levhası
yama([(357,85,2),(775,130,2),(580,190,G),(360,175,G)])                                     # tavan
yama([(340,1755,2),(775,1700,2),(640,1640,G),(400,1600,G)])                                 # taban
B=np.nan_to_num(D,nan=G).copy()
# --- ön kat
D[:]=np.nan;LEV.clear()
yama([(343,88,1.5),(358,88,1.5),(358,428,1.5),(343,428,1.5)]);yama([(230,120,45),(345,88,1.5),(345,405,1.5),(230,385,45)])    # kask gözünün sağ duvarı
yama([(25,388,2),(345,405,1.5),(345,430,1.5),(25,414,2)]);yama([(25,414,2),(345,430,1.5),(300,452,26),(25,460,34)])          # rafın önü ve altı
yama([(360,205,2.5),(772,236,2.5),(772,256,2.5),(360,228,2.5)]);yama([(360,228,2.5),(772,256,2.5),(610,292,45),(400,262,45)]) # üst raf
yama([(25,1390,2),(312,1382,2),(318,1402,2),(25,1418,2)]);yama([(25,1360,34),(270,1352,34),(335,1378,2),(25,1392,2)])          # eldiven rafı
yama([(318,1380,2),(338,1380,2),(338,1738,2),(318,1735,2)]);yama([(245,1410,36),(320,1402,2),(320,1735,2),(245,1650,36)])       # çizme gözünün yanı
kutu=np.isfinite(D);LV=list(LEV);D[:]=np.nan          # raflar ızgara değil, gerçek levha olur
def sis(ad,on,kalin,us=.5):
    """yastık gibi kabarık parça: ortası 'on' derinlikte, kenarı 'on+kalin'de"""
    m=M[ad];d=cv2.distanceTransform(m,cv2.DIST_L2,5);R=cv2.GaussianBlur(cv2.dilate(d,np.ones((61,61))),(0,0),18);t=np.clip(d/np.maximum(R,1),0,1);z=on+kalin*(1-np.sqrt(np.clip(1-(1-t)**2,0,1))**(2*us))
    z=np.where(m>0,z,0);w=cv2.GaussianBlur(m.astype('f'),(0,0),3);z=cv2.GaussianBlur(z.astype('f'),(0,0),3)/np.maximum(w,1e-3)
    k=m>0;D[k]=np.where(np.isfinite(D[k]),np.minimum(D[k],z[k]),z[k])
sis('canta_alt',26,12,.35);sis('canta_ust',27,11,.35)
sis('govde',15,17);sis('kol_sol',14,11);sis('kol_sag',17,11);sis('ayak_sol',14,8);sis('ayak_sag',12,8)
sis('kask',8,20);sis('eldiven_a',14,6);sis('eldiven_b',13,6);sis('cizme_a',7,10);sis('cizme_b',7,10)
# boyun halkası: içi boş
m=np.zeros((H,W),'uint8');cv2.ellipse(m,(436,478),(92,34),7,0,360,1,-1);D[m>0]=np.maximum(D[m>0],24+(yy[m>0]<478)*4)
# kabartma: kumaşın kendi gölgesi (yüksek geçiren parlaklık) en çok 0,5 cm
g=cv2.cvtColor(a,6).astype('f')/255;h=cv2.GaussianBlur(g,(0,0),2.5)-cv2.GaussianBlur(g,(0,0),14);on=np.isfinite(D);D_=D;tum=np.any([M[k]>0 for k in M],0);D=np.where(on&tum,D-np.clip(h*4,-.6,.6),D)
# arka katın resmi: ön parçaların arkası doldurulur
mk=cv2.dilate((on|kutu).astype('uint8'),np.ones((29,29)));k=cv2.resize(a,None,fx=.25,fy=.25,interpolation=3);f=cv2.inpaint(k,cv2.resize(mk,(k.shape[1],k.shape[0]),interpolation=0),7,cv2.INPAINT_TELEA);f=cv2.resize(cv2.GaussianBlur(f,(0,0),4),(W,H),interpolation=2)
w=cv2.GaussianBlur(mk.astype('f'),(0,0),4)[...,None];arka=(a*(1-w)+f*.72*w).astype('uint8')
cv2.imwrite('/tmp/dolap/on.png',a);cv2.imwrite('/tmp/dolap/arka.png',arka);np.savez_compressed('/tmp/dolap/kat.npz',on=np.nan_to_num(D,nan=-1).astype('f'),arka=B,levha=np.float32(LV),kutu=kutu.astype('uint8'))
v=lambda d:cv2.applyColorMap(np.uint8(np.clip(255-np.nan_to_num(d,nan=60)*4.2,0,255)),cv2.COLORMAP_TURBO)
cv2.imwrite('/tmp/w.jpg',cv2.hconcat([cv2.resize(x,(400,888)) for x in(v(D),v(B),arka)]))
