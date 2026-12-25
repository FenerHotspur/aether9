# T_DV_Bitki.png: palmiye ve çam gövdesinin dibinde kaynak resimden kalan soluk zemin parçalarını siler (a9_dv_bitki.py'den sonra). Gövdeden kopuk ve doygunluğu düşük pikseller gider.
import cv2,json,os,numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/Paket/Dis/';a=cv2.imread(K+'T_DV_Bitki.png',-1);Y=json.load(open(K+'bitki.json'))
for n,v in Y.items():
    if n[:4] not in('Palm','Cam1','Cam2','Cam3','Cam4'): continue
    x,y,w,h=[int(q) for q in v[:4]];r=46 if n!='Palm4' else 26;q=a[y+h-r:y+h,x:x+w];u=a[y+h-r-10:y+h-r,x:x+w,3]>128;s=u.sum(0)
    if not s.any(): continue
    # gövdenin üstteki eni; aşağı doğru en çok %35 açılır
    ix=np.where(s>4)[0];c=np.median(ix);g=[k for k in ix if abs(k-c)<w*.16];x0,x1=min(g),max(g);e=(x1-x0)
    for j in range(r):
        p=e*.32*(j/r)**2+2;q[j,:max(0,int(x0-p)),3]=0;q[j,min(w,int(x1+p)+1):,3]=0
    print(n,x0,x1)
cv2.imwrite(K+'T_DV_Bitki.png',a)
