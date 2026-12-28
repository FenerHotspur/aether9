# Tulumbanın ve öteki dökme demirin yüzeyi: düz siyah (34,34,35) yerine sahibin 05 numaralı resminden ölçülen renk
# (gövde ortası RGB 68,64,57; kenarda pas). T_FL_Cv.png içindeki 'koyu' karesini yeniler; a9_cv_dis.py çalışırsa yeniden çalıştır.
import cv2,numpy as np
K='/home/claude/aether9/Kaynak_Varliklar/Florida/Ciftlik/';r=np.random.default_rng(69);X,Y,W=2050,900,252
def g(s):
    n=cv2.GaussianBlur(np.tile(r.normal(0,1,(W,W)).astype('f'),(3,3)),(0,0),s)[W:2*W,W:2*W];return (n-n.mean())/n.std()
A=cv2.imread(K+'T_FL_Cv.png',-1);d=np.array((57.,64.,66.));p=np.array((44.,66.,98.));m=1/(1+np.exp(-4*(.8*g(26)+.5*g(7)+.25*g(1.6)-1.15)))
c=d*(1+.10*g(1.1)+.09*g(5)+.07*g(30))[...,None];c=c*(1-m[...,None])+p*(1+.16*g(1.3))[...,None]*m[...,None]
A[Y:Y+W,X:X+W,:3]=np.clip(c,0,255);A[Y:Y+W,X:X+W,3]=np.clip(150+60*m+8*g(2),0,255);cv2.imwrite(K+'T_FL_Cv.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]);print(A[Y:Y+W,X:X+W].reshape(-1,4).mean(0));cv2.imwrite('/tmp/t3.png',A[Y:Y+W,X:X+W,:3])
