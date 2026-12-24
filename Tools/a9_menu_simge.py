# Sahibinin arayüz levhasındaki 16 simge (Referans/c0981e89) -> beyaz çizgi, saydam zemin atlası. 8 x 2, hücre 128. Renk oyunda verilir.
import cv2,numpy as np
g=cv2.imread('Kaynak_Varliklar/Arayuz/Referans/c0981e89-image.jpg',0);H,W=g.shape;k=W/2576.
A=np.zeros((256,1024),np.uint8)
for r,y0 in enumerate((220,519)):
    for c in range(8):
        x=130+c*298.4;q=g[int((y0+22)*k):int((y0+206)*k),int((x+22)*k):int((x+206)*k)].astype(np.float32)
        a=np.clip((205-q)/150,0,1)
        h,w=a.shape;m=int(0.045*w)                             # köşelerdeki küçük artılar çizimin parçası değil
        for ys in(slice(0,m),slice(h-m,h)):
            for xs in(slice(0,m),slice(w-m,w)):
                if not(r==0 and c==7): a[ys,xs]=0
        s=min(116/w,116/h);a=cv2.resize(a,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA);h,w=a.shape
        A[r*128+(128-h)//2:r*128+(128-h)//2+h,c*128+(128-w)//2:c*128+(128-w)//2+w]=np.clip(a*1.25,0,1)*255
cv2.imwrite('Kaynak_Varliklar/Arayuz/T_A9_MenuSimge.png',np.dstack([np.full_like(A,255)]*3+[A]))
cv2.imwrite('/tmp/simge.png',255-A)
