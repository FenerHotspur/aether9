# Tünel ve koridor resimlerinden yüzey kabartması + pürüz: T_*_N (RG normal, B pürüz).  python3 Tools/a9_tn_yuzey.py
import cv2,numpy as np
P='/home/claude/aether9/Kaynak_Varliklar/Paket/'
for d,n,guc,r0,rk,sar in(('Tunel','TN_Sol',2.2,.78,.25,1),('Tunel','TN_Sag',2.6,.80,.25,1),('Tunel','TN_Yol',3.0,.62,.45,1),('Tunel','TN_Tavan',2.6,.82,.2,1),('Tunel','TN_Kapi',1.6,.48,.4,0),('Koridor','KR_Duvar',2.0,.50,.45,1),('Koridor','KR_Yol',2.4,.42,.55,1),('Koridor','KR_Kapi',1.5,.42,.4,0),('Koridor','KR_Esya',1.2,.40,.35,0)):
    a=cv2.imread(P+d+'/T_%s.png'%n).astype('f')/255;L=a@np.float32((.15,.55,.30));m=cv2.BORDER_WRAP if sar else cv2.BORDER_REPLICATE
    def bl(x,s): p=int(s*3)+2;y=cv2.copyMakeBorder(x,p,p,p,p,m);return cv2.GaussianBlur(y,(0,0),s)[p:-p,p:-p]
    h=.55*(bl(L,.8)-bl(L,3))+.75*(bl(L,2.5)-bl(L,12))+.5*(bl(L,8)-bl(L,30));h=np.tanh(h*7)/7;q=cv2.copyMakeBorder(h,2,2,2,2,m)
    gx=cv2.Scharr(q,cv2.CV_32F,1,0)[2:-2,2:-2]/16;gy=cv2.Scharr(q,cv2.CV_32F,0,1)[2:-2,2:-2]/16;k=guc*L.shape[1]/1024*6;N=np.dstack([-gx*k,-gy*k,np.ones_like(gx)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    M=bl(L,40);yer=np.clip((L-M)/(M+.05),-1,1);sat=a.max(2)-a.min(2);r=np.clip(r0-rk*.45*yer+.35*np.clip(sat-.18,0,.3)*(n!='KR_Esya')+.10*np.abs(bl(L,1)-L)*8,.12,.95)
    o=np.dstack([r,N[:,:,1]*.5+.5,N[:,:,0]*.5+.5]);cv2.imwrite(P+d+'/T_%s_N.png'%n,(o*255+.5).astype('uint8'));print(n,'egim %.3f'%np.abs(N[:,:,0]).mean(),'puruz %.2f'%r.mean())
