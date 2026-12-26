# beden dokusu: taban bedenin cildi Connie'nin boyun rengine çekilir; atlet ve külot boyası çıkar (giysi altında kalır), kollarda ve omuzda çil
import cv2,numpy as np,sys;sys.path.insert(0,'/tmp/cn');from ciz import ras
K=dict(np.load('hd_k.npz'));N=np.load('hd_n.npz')['N'];B=cv2.resize(cv2.imread('/tmp/disao/A9_03/T_Body_BC.png'),(4096,4096),interpolation=cv2.INTER_AREA).astype(np.float32);Y=cv2.imread('T_BC.png').astype(np.float32);R=B.shape[0];sm=lambda x,s:cv2.GaussianBlur(x,(0,0),s);print(B.shape)
hs=cv2.cvtColor(B.astype(np.uint8),cv2.COLOR_BGR2HSV);gri=cv2.dilate((hs[...,1]<75).astype(np.uint8),np.ones((9,9)));cil=(gri==0).astype(np.float32)
dol=np.zeros_like(B);k=np.zeros((R,R),np.float32)
for s in(8,30,90,250):
    q=max(1,s//6);a=cv2.resize(sm(cv2.resize(B*cil[...,None],(R//q,R//q),interpolation=3),s/q),(R,R));b=cv2.resize(sm(cv2.resize(cil,(R//q,R//q),interpolation=3),s/q),(R,R));w=np.clip(b*5,0,1)*(1-k);dol+=a/np.maximum(b,1e-4)[...,None]*w[...,None];k+=w
dol/=np.maximum(k,1e-3)[...,None];m=sm(cil,2.5)[...,None];Bk=B*m+dol*(1-m)
# dikişte iki dokunun rengi
T=K['T'];U=K['UV'];mi=K['mi'];W=K['W'];h=np.unique(W[T[mi==0]]);b=np.unique(W[T[mi==10]]);ort=np.intersect1d(h,b);print('dikis kosesi',len(ort))
def renk(im,g,off):
    s=mi==g;t=T[s];u=U[s];q=np.isin(W[t],ort);uv=u[q];r=im.shape[0];x=np.clip(((uv[:,0]-off)*r).astype(int),0,r-1);y=np.clip(((1-uv[:,1])*r).astype(int),0,r-1);return sm(im,6)[y,x],W[t][q]
a,ia=renk(Y,0,0);c,ic=renk(Bk,10,1);print('yuz',np.median(a,0),'beden',np.median(c,0))
hed=np.median(a,0);kay=np.median(c,0);L=np.log(np.maximum(Bk,2)/kay);O=hed*np.exp(L*np.array([.78,.82,.85]))
rg=np.random.default_rng(11);f=np.zeros((R,R),np.float32)
for _ in range(5200):
    x,y=rg.integers(8,R-8,2);r=np.clip(rg.lognormal(.3,.35),.8,3.);yy,xx=np.mgrid[-7:8,-7:8];p=np.clip((r-np.hypot(yy,xx))/r+.4,0,1)*rg.uniform(.15,.6);z=f[y-7:y+8,x-7:x+8]
    if z.shape==(15,15): z[:]=np.maximum(z,p)
f=sm(f,.8);O*=1-f[...,None]*np.array([.34,.24,.12]);cv2.imwrite('T_Beden.png',np.clip(O,0,255).astype(np.uint8))
