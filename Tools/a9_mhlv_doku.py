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
J=cv2.imread(K+'Paketler_2412/mhlv/ConceptRenders/A9_MHLV_Inis.jpg');J=cv2.warpAffine(J,cv2.getRotationMatrix2D((1320,400),6.3,1),(J.shape[1],J.shape[0]))   # iniş resmi: araç 6 derece yatık
def kapat(a,L):
    m=np.zeros(a.shape[:2],np.uint8)
    for x0,y0,x1,y1 in L: m[y0:y1,x0:x1]=255
    q=cv2.inpaint(a,m,7,cv2.INPAINT_TELEA);g=cv2.GaussianBlur(rg.normal(0,1,m.shape).astype(np.float32),(0,0),1.2);return np.where(m[...,None]>0,np.clip(q+g[...,None]/g.std()*3,0,255),q).astype(np.uint8)
KES=np.array([[165,147,-10],[350,264,-3],[372,272,-2],[575,269,14],[598,262,17]],np.float32)     # resim satırı, yarıçap, sarkma
def sar(a,W,H,t0,t1):
    th=np.linspace(t0,t1,W)[None,:]*np.pi/180;y=np.linspace(165,598,H);R=np.interp(y,KES[:,0],KES[:,1])[:,None];sg=np.interp(y,KES[:,0],KES[:,2])[:,None]
    return cv2.remap(a,(1319+R*np.sin(th)).astype(np.float32),(y[:,None]+sg*np.cos(th)).astype(np.float32),cv2.INTER_CUBIC)
W,H=2048,700
def esitle(a):
    f=a.astype(np.float32);k=np.percentile(f.max(2),70,axis=0);w=len(k);k=cv2.GaussianBlur(np.pad(k,60,mode='edge')[None].astype(np.float32),(0,0),40)[0][60:60+w];return np.clip(f*(208./k)[None,:,None],0,255).astype(np.uint8)
ON0,ON1,AR0,AR1=-62.,72.,-58.,-1.5
TW=round(W*160/360);TAM=sar(J,TW,H,-80,80);k=TW/1200.;X=lambda L:[(int(a*k),b,int(c*k),d) for a,b,c,d in L]                 # bütün görünen yüz; armalar ve bayraklar burada silinir
TAM=kapat(TAM,X([(86,158,228,248),(98,370,202,438),(794,246,906,304)]));TB=kapat(TAM,X([(404,322,562,462)]));dk=lambda a:int(round((a+80)/160*TW))
on=esitle(TAM[:,dk(ON0):dk(ON1)]);yan=esitle(TB[:,dk(AR0):dk(AR1)]);sol=on.shape[1]
ark=cv2.resize(np.hstack([yan[:,::-1],yan,yan[:,::-1],yan]),(W-sol,H));bas=int(W*(180+ON0)/360)
hal=np.hstack([ark[:,ark.shape[1]-bas:],on,ark[:,:W-sol-bas]])
b=14;q=bas+sol;seg=hal[:,q-b:q+b].astype(np.float32);l,r=seg[:,:1],seg[:,-1:];t=np.linspace(0,1,2*b)[None,:,None];hal[:,q-b:q+b]=np.clip(seg*.35+(l*(1-t)+r*t)*.65,0,255).astype(np.uint8)
koy('GOVDE',renk(hal,(190,199,204)),0,0)
def duz(p,w,h): return cv2.warpPerspective(P,cv2.getPerspectiveTransform(np.array(p,np.float32),np.array([[0,0],[w,0],[w,h],[0,h]],np.float32)),(w,h),flags=cv2.INTER_CUBIC)
M=cv2.imread(K+'Paketler_2412/mhlv/ConceptRenders/A9_MHLV_Motor.jpg')      # motor bölmesinin yakın çekimi: gerçek folyo ve çan
Kq=cv2.imread(K+'Paketler_2412/mhlv/ConceptRenders/A9_MHLV_Kol.jpg');f=Kq[482:742,398:622];f=np.hstack([f,f[:,::-1]]);f=np.vstack([f,f[::-1]]);f=cv2.resize(f,(420,500),interpolation=cv2.INTER_AREA);koy('FOLYO',f,0,706)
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
