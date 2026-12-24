# Mars iniş aracı MHLV: sahibin resminden (Paketler_2412/mhlv/ConceptRenders) doku atlası. Kurum armaları ve bayraklar silinir. python3 Tools/a9_mhlv_doku.py
import cv2,numpy as np,os
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/';I=cv2.imread(K+'Paketler_2412/mhlv/ConceptRenders/Aether9_Hero_Exterior_Render.jpg')
m=np.zeros(I.shape[:2],np.uint8)
for x0,y0,x1,y1 in((558,196,594,227),(513,252,530,290),(742,185,789,220),(754,244,796,283)): m[y0:y1,x0:x1]=255
P=cv2.inpaint(I,m,5,cv2.INPAINT_TELEA);rg=np.random.default_rng(3)
g=cv2.GaussianBlur(rg.normal(0,1,I.shape[:2]).astype(np.float32),(0,0),1.1);P=np.where(m[...,None]>0,np.clip(P+g[...,None]/g.std()*3,0,255),P).astype(np.uint8)
def renk(a,h): f=a.astype(np.float32);return np.clip(f*(np.array(h,np.float32)/np.median(f.reshape(-1,3),0)),0,255).astype(np.uint8)
T=np.zeros((2048,2048,3),np.uint8);T[:]=(200,206,210);YER={}
def koy(ad,a,x,y): T[y:y+a.shape[0],x:x+a.shape[1]]=a;YER[ad]=(x,y,a.shape[1],a.shape[0])
def sar(kesit,W,H,t0,t1):
    """kesit: v -> (yarıçap px, kenar y, sarkma); cx=672. Silindirin görünen yüzünü açar."""
    th=np.linspace(t0,t1,W)[None,:]*np.pi/180;v=np.linspace(0,1,H);R=np.array([kesit(q) for q in v],np.float32)
    return cv2.remap(P,(672+R[:,:1]*np.sin(th)).astype(np.float32),(R[:,1:2]+R[:,2:3]*np.cos(th)).astype(np.float32),cv2.INTER_CUBIC)
def kesit(v):                                           # v 0 üst halka, 1 alt kenar
    y=118+v*(366-118);a=np.interp(y,[118,250,346,366],[72,158,158,156]);return a,np.interp(y,[118,250,366],[119,250,352]),np.interp(y,[118,250,366],[-5,-22,20])
W,H=2048,700
def esitle(a):                                          # güneşin yönünü boyadan çıkar: sütun ve kuşak başına aydınlık
    f=a.astype(np.float32);w=a.shape[1]
    for y0,y1 in((0,370),(330,H)):
        k=np.percentile(f[y0:y1].max(2),72,axis=0);k=cv2.GaussianBlur(np.pad(k,60,mode='edge')[None].astype(np.float32),(0,0),34)[0][60:60+w];g=(205./k)[None,:,None]
        t=np.clip((np.arange(y0,y1)-330)/40.,0,1)[:,None,None] if y0 else np.ones((y1-y0,1,1));e=np.arange(y0,y1);t=(1-np.clip((e-330)/40.,0,1))[:,None,None] if not y0 else t
        f[y0:y1]*=1+(g-1)*t
    return np.clip(f,0,255).astype(np.uint8)
on=esitle(sar(kesit,int(W*120/360),H,-70,50));yan=esitle(sar(kesit,int(W*48/360),H,4,48));sol=on.shape[1]
S=[yan[:,::-1],yan,yan[:,::-1],yan,yan[:,::-1]];ark=cv2.resize(np.hstack(S),(W-sol,H));bas=int(W*110/360)          # u: (açı+180)/360
hal=np.hstack([ark[:,ark.shape[1]-bas:],on,ark[:,:W-sol-bas]])
for q in(bas,):
    b=14;seg=hal[:,q-b:q+b].astype(np.float32);l,r=seg[:,:1],seg[:,-1:];t=np.linspace(0,1,2*b)[None,:,None];hal[:,q-b:q+b]=np.clip(seg*.35+(l*(1-t)+r*t)*.65,0,255).astype(np.uint8)
koy('GOVDE',renk(hal,(188,198,204)),0,0)
def duz(p,w,h): return cv2.warpPerspective(P,cv2.getPerspectiveTransform(np.array(p,np.float32),np.array([[0,0],[w,0],[w,h],[0,h]],np.float32)),(w,h),flags=cv2.INTER_CUBIC)
M=cv2.imread(K+'Paketler_2412/mhlv/ConceptRenders/A9_MHLV_Motor.jpg')      # motor bölmesinin yakın çekimi: gerçek folyo ve çan
f=np.hstack([M[6:150,1655:1890],M[6:150,1655:1890][:,::-1]]);f=np.vstack([f,f[::-1]]);f=cv2.resize(f,(420,500),interpolation=cv2.INTER_CUBIC);koy('FOLYO',f,0,706)
koy('FOLYO2',duz([(680,371),(797,374),(797,540),(680,536)],420,500),426,706)
tk=[]
for q in np.linspace(0,1,260): y=402+q*118;r=27*np.sqrt(max(0.,1-max(0,(22-(y-402))/22,(22-(520-y))/22)**2));x=804+r*np.sin(np.linspace(-1.2,1.2,300));tk.append(cv2.remap(P,x.astype(np.float32)[None],np.full((1,300),y,np.float32),cv2.INTER_CUBIC))
koy('TANK',renk(np.vstack(tk),(150,156,160)),852,706)
th=np.linspace(-.42,.42,400)[None,:];v=np.linspace(650,1112,300);cx=np.interp(v,[650,885,1112],[1500,1498,1510])[:,None];R=np.interp(v,[650,720,885,1112],[108,150,226,279])[:,None];sg=np.interp(v,[650,885,1112],[-25,-62,-64])[:,None]
c=cv2.remap(M,(cx+R*np.sin(th)).astype(np.float32),(v[:,None]+sg*np.cos(th)).astype(np.float32),cv2.INTER_CUBIC);k=cv2.GaussianBlur(c.astype(np.float32),(0,0),60);c=np.clip(c*(.45+.55*105./k.mean(2,keepdims=True)),0,255).astype(np.uint8);koy('CAN',c,1158,706)
koy('CANIC',cv2.resize(M[1095:1185,1330:1700],(300,120)),1158,1012);koy('PANO',cv2.resize(M[60:330,560:1120],(420,240),interpolation=cv2.INTER_AREA),0,1212)
koy('KUTU',duz([(706,385),(741,385),(741,427),(706,428)],200,190),1564,706);koy('CANAK',duz([(745,55),(790,75),(785,105),(748,85)],160,160),1770,706)
u=cv2.imread(K+'Mars/Doku/T_MU_Us.png')[...,:3];T[1948:2048]=u[1948:2048]
cv2.imwrite(K+'Mars/Doku/T_MU_Mhlv.png',T);cv2.imwrite('/tmp/mhlv.jpg',T[:1460])
open(os.path.dirname(os.path.abspath(__file__))+'/a9_mhlv_yer.py','w').write('YER='+repr(YER)+'\n')
