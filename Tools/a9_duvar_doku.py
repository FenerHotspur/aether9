# Mars toz duvarı dokusu: sahibin resmindeki duvar kesilir, gökten ayrılır, uçları incelecek biçimde aynalanır. Çıktı RGBA 2048x256.
import cv2,numpy as np,os
K=os.path.dirname(os.path.abspath(__file__))+'/../Kaynak_Varliklar/'
r=cv2.imread(K+'Paketler_2412/hava/MARS/Dust_Storms/REF_Mars_RegionalDustWall_Rover.jpg').astype(np.float32)
x0,x1,y0,y1=250,1344,120,274
c=r[y0:y1,x0:x1];W=c.shape[1]
sky=r[y0-60:y0-20,x0:x1].mean(0)[None]                   # üstteki gök, sütun sütun
ab=lambda v:(v[...,2]-v[...,0])/(v.sum(-1)/3+1)
d=ab(c)-cv2.GaussianBlur(ab(np.repeat(sky,3,0)),(0,0),40)[1][None]
g=cv2.GaussianBlur(d,(0,0),1.6)
a=np.clip((g-.06)/.22,0,1)
# Duvarın içi doludur: aşağı doğru birikir
a=np.maximum(a,np.clip(np.maximum.accumulate(cv2.GaussianBlur(a,(0,0),3),0)*1.6-.55,0,1))
a=cv2.GaussianBlur(a,(0,0),sigmaX=5,sigmaY=.8)
a[:, :110]*=np.linspace(0,1,110)**1.2
yk=np.linspace(0,1,a.shape[0])[:,None];a*=np.clip(yk/.12,0,1)
o=np.dstack([c,a*255]);L=cv2.resize(o,(1024,256),interpolation=cv2.INTER_CUBIC)
R=L[:,::-1];ov=np.hstack([L,R])
cv2.imwrite(K+'Mars/Doku/T_MR_Duvar.png',np.clip(ov,0,255).astype(np.uint8))
