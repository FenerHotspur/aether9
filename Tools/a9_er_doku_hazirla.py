import os,shutil,cv2,numpy as np,glob
S='/tmp/er/';O='/mnt/user-data/outputs/a9/er/kaynak/'
for d,_,fs in os.walk(S):
    for f in fs:
        if f[-3:] in('jpg','png'):
            p=os.path.join(d,f)
            if '_Alpha_' in f or f=='A9_REENTRY_Capsule_01.png':
                im=cv2.imread(p,-1);a=im[...,3];rgb=im[...,:3].copy()
                # kenar sizmasi: saydam piksellerin rengi en yakin dolu pikselden doldurulur (alfa DEGISMEZ)
                esik=24 if 'Plume' in f else 200
                _,lab=cv2.distanceTransformWithLabels((a<esik).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
                ys,xs=np.where(a>=esik);lut=np.zeros((lab.max()+1,3),np.uint8);lut[lab[ys,xs]]=rgb[ys,xs]
                m=a<esik;rgb[m]=lut[lab[m]];cv2.imwrite(O+f,np.dstack([rgb,a]))
                yy,xx=np.where(a>128);print(f,'kutu',xx.min(),yy.min(),xx.max(),yy.max())
            else: shutil.copy(p,O+f)
# firtina plakasi: ufuksuz kare kesit (bulut katmani icin); kaynak ayni gorsel
im=cv2.imread(O+'A9_REENTRY_StormClouds_01.jpg');h,w=im.shape[:2]
src=np.float32([[330,190],[1010,190],[1344,756],[0,756]]);D=1024
M=cv2.getPerspectiveTransform(src,np.float32([[0,0],[D,0],[D,D],[0,D]]))
cv2.imwrite(O+'T_ER_StormDeck_Turetilmis.jpg',cv2.warpPerspective(im,M,(D,D),flags=cv2.INTER_CUBIC),[1,93])
c=cv2.imread(O+'A9_REENTRY_Capsule_01.png',-1);a=c[...,3]
for y in range(100,1000,75):
    x=np.where(a[y]>128)[0]
    if len(x): print(y,x.min(),x.max(),end=' | ')
