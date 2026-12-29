import sys;sys.path.insert(0,'/tmp/cn')
import numpy as np,cv2
from ciz import ras
z=np.load('/tmp/ek2/m.npz');P=z['P1'];T=z['T'];mi=z['mi'];uv=z['uv'];SC=690.
def ciz(yon,BC,W=620,H=1360,cx=310,taban=1330):      # yon 0 on, 1 yan (adam resmin sagina bakar)
    X=P[:,0] if yon==0 else -P[:,1];Y=P[:,1] if yon==0 else (P[:,0] if yon==1 else 0)      # derinlik: kucuk yakin
    S=np.stack([cx+X*SC,taban-P[:,2]*SC,Y*100],1)[T].astype('f');i,d,b=ras(S,W,H);o=np.full((H,W,3),170,'f');m=i>=0;t=i[m];q=np.einsum('nk,nkc->nc',b[m],uv[t]);c=BC[np.clip(((1-q[:,1])*2048).astype(int),0,2047),np.clip((q[:,0]*2048).astype(int),0,2047)].astype('f');c[mi[t]!=6]=(120,150,190);n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    o[m]=c;return o,i,b,d
if __name__=='__main__':
    BC=cv2.imread('/tmp/ced/zip4/Kaynak_Varliklar/Ekip/Beden/Dokular/T_A9_64_Tulum_BC.png');a,_,_,_=ciz(0,BC);b,_,_,_=ciz(1,BC);p=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Florida/Insanlar/sahip/11_tamirci_eddie.jpg')
    h=1360;f=p[60:60+h,40:660];s=p[60:60+h,760:1300];o=np.hstack([a,f,b,s]).astype('uint8')
    for y in range(0,h,100): cv2.line(o,(0,y),(o.shape[1],y),(0,0,255),1);cv2.putText(o,str(y),(3,y-2),0,.5,(0,0,255),1)
    cv2.imwrite('/tmp/ek2/g.jpg',o)
