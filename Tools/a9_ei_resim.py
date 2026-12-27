# Çiftlik evinin iki duvar tablosu: çizim yerine sahibin kendi Florida resimlerinden, solmuş baskı gibi. Yalnız T_EI_Esya.png'nin iki karesi değişir (ışık pişirmesi aynı kalır).   python3 Tools/a9_ei_resim.py
import cv2,numpy as np
R='/home/claude/aether9/Kaynak_Varliklar/';f=R+'Paket/EvIci/T_EI_Esya.png';A=cv2.imread(f,-1);r=np.random.default_rng(3)
for i,(yol,x0,y0,x1) in enumerate((('florida70/asil/13_bataklik.jpg',.30,.10,.92),('renkli_dunya/asil/06_turquoise_lagoon_vivid_skybox.jpg',.02,.38,.42))):
    I=cv2.imread(R+'Paketler_2612/'+yol).astype('f');W=I.shape[1];w=(x1-x0)*W;q=I[int(y0*I.shape[0]):int(y0*I.shape[0]+w*280/360),int(x0*W):int(x1*W)];q=cv2.resize(q,(360,280),interpolation=cv2.INTER_AREA);m=q.mean(2,keepdims=True);q=m+(q-m)*.64;q=(q/255*.93+.06)*np.float32((205,232,250))*(1+.02*r.normal(0,1,(280,360)))[...,None]
    A[0:280,1212+364*i:1572+364*i,:3]=np.clip(q,0,255)
cv2.imwrite(f,A)
