# Mars zemini: sahibin resimlerinden dikişsiz karolar ve kaya levhası. python3 Tools/a9_mars_doku.py
import cv2,numpy as np,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/';M=P+'Paketler_2412/mars/';O=P+'Mars/Doku/'
def karo(ad,cik,n=1024,ek=True):
    i=cv2.imread(M+'14_Materials/'+ad).astype(np.float32);h,w=i.shape[:2];i=i[:,(w-h)//2:(w+h)//2];b=cv2.GaussianBlur(i,(0,0),90,borderType=cv2.BORDER_REFLECT);i=np.clip(i-b+b.mean((0,1)),0,255)
    s=h//6;t=np.linspace(0,1,s,dtype=np.float32);k=h-s;t=t*t*(3-2*t)                      # kenarlar birbirine erir; çapraz geçişte kontrast korunur
    def eri(a): u=a[:, :k].copy();q=t[None,:,None];o=a.mean((0,1));u[:,:s]=(a[:,k:]-o)*np.sqrt(1-q)+(a[:,:s]-o)*np.sqrt(q)+o;return u
    i=eri(i);i=eri(i.transpose(1,0,2)).transpose(1,0,2);i=cv2.resize(np.clip(i,0,255),(n,n),interpolation=cv2.INTER_AREA if n<k else cv2.INTER_CUBIC);cv2.imwrite(O+cik+'.png',np.clip(i,0,255).astype(np.uint8));return i
z=karo('mars_regolith_albedo_tile.jpg','T_MR_Zemin');karo('mars_dark_basalt_pbr_tile.jpg','T_MR_Bazalt');karo('mars_layered_sandstone_pbr_tile.jpg','T_MR_Kum')
g=np.tile(cv2.cvtColor(np.clip(z,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(3,3));g=cv2.GaussianBlur(g,(0,0),1.6)+1.2*cv2.GaussianBlur(g,(0,0),9);dx,dy=cv2.Sobel(g,cv2.CV_32F,1,0)/8,cv2.Sobel(g,cv2.CV_32F,0,1)/8
n=np.dstack([np.ones_like(g)*10,-dy*0+dy*-1,-dx])[1024:2048,1024:2048];n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(O+'T_MR_ZeminN.png',((n*.5+.5)*255).astype(np.uint8))      # DirectX: +Y aşağı
r=cv2.imread(M+'03_Rocks/mars_geology_rocks_sheet_8x.png',-1);a=r[...,3];c=cv2.inpaint(cv2.resize(r[...,:3],(1024,512),interpolation=cv2.INTER_AREA),(cv2.erode(cv2.resize(a,(1024,512)),np.ones((5,5)))<250).astype(np.uint8),7,cv2.INPAINT_TELEA)
cv2.imwrite(O+'T_MR_Kaya.png',c);_,l,s,m=cv2.connectedComponentsWithStats((a>128).astype(np.uint8));K=[i for i in range(1,len(s)) if s[i][4]>4000];print(len(K),[tuple(s[i][:4]) for i in K])
np.savez(P+'Mars/kaya.npz',a=a,k=np.array([[*s[i][:4],*m[i]] for i in sorted(K,key=lambda i:(m[i][1]>r.shape[0]/2,m[i][0]))]))
