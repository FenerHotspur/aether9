# KUMDAKİ İZLERİN DAMGALARI: ayak tabanı, lastik dişi, bisiklet lastiği -> Florida/Izler/T_FL_Iz_{Ayak,Lastik,Bisiklet}.png   python3 Tools/a9_iz_resim.py
# RGB = yükseklik (128 düz, koyu çökük, açık kenara yığılan kum), alfa = örtme. Resmin yukarısı gidilen yön. Taban: 1960'ların iş botu, kauçuk ökçe (kurgu desen, marka yok).
import numpy as np,cv2
K='/home/claude/aether9/Kaynak_Varliklar/Florida/Izler/';bl=lambda a,s:cv2.GaussianBlur(a.astype('f'),(0,0),s);r=np.random.default_rng(7)
def yaz(ad,cok,kap): h=np.clip(128-cok*118,6,226);cv2.imwrite(K+'T_FL_Iz_%s.png'%ad,np.dstack([h,h,h,np.clip(kap,0,1)*255]).astype('uint8'))
W,H=128,320;m=np.zeros((H,W),'uint8')      # 11,5 x 30 cm
T=[(64,20),(88,30),(103,60),(106,100),(98,145),(88,180),(84,205)];S=[(46,205),(44,180),(30,145),(24,100),(28,60),(42,32)];cv2.fillPoly(m,[np.int32(T+S)],255);cv2.ellipse(m,(65,258),(30,42),0,0,360,255,-1);cv2.rectangle(m,(50,196),(82,224),255,-1);m=(bl(m,3)>127).astype('f')
d=np.zeros((H,W),'f')
for y in range(34,190,17): d[y:y+6]=1
d[228:292]=0
for y in range(236,290,14): d[y:y+5]=1
bas=bl(m,2.2);kem=np.ones((H,W),'f');kem[186:232]=.45;kem=bl(kem,8);cok=bas*(.62+.30*bl(d,1.2))*kem;cok+=.16*bl(m,1.)*np.clip((np.mgrid[0:H,0:W][0]-245)/60,0,1);kenar=np.clip(bl(m,9)*(1-bas)*2.1,0,1)*.42;yaz('Ayak',cok-kenar+.03*r.normal(0,1,(H,W)),np.clip(bl(m,7)*2.2,0,1))
W=H=128;yy,xx=np.mgrid[0:H,0:W].astype('f');u=np.abs(xx-64)/64      # lastik: bir diş boyu, uçları birbirine geçer
tr=((yy+18*np.sign(xx-64)*(u>.2)+20*u)%32)<19;kn=((u%.42)>.05)&(u<.86);cok=np.where(tr&kn,.42,.82)*(u<.90);cok=bl(cok,1.3);om=np.clip((u-.86)/.05,0,1)*np.clip((1.02-u)/.12,0,1);uc=np.clip(np.minimum(yy,H-1-yy)/26,0,1);yaz('Lastik',cok*(u<.90)-.55*om+.03*r.normal(0,1,(H,W)),uc*np.clip((1.-u)/.05,0,1))
W=32;xx=np.mgrid[0:H,0:W][1];u=np.abs(xx-15.5)/16;yy=np.mgrid[0:H,0:W][0];cok=bl(np.where((u<.6),.7+.2*((yy%16)<7),0),1.);yaz('Bisiklet',cok-.35*np.clip((u-.62)/.1,0,1),uc[:,:32]*np.clip((1.-u)/.12,0,1))
print('bitti')
