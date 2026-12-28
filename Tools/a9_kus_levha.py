# Sahibin kuş levhalarından (28 Aralık 14:32) konan kuşun gövdesi: yan görünüşün dış çizgisi şişirilir (u: laplas u=-4, yarı kalınlık = kök u; silindirde tam daire verir), resmin kendisi giydirilir. Bacak ayrı.
#   python3 Tools/a9_kus_levha.py      -> Kuslar/T_KS_<ad>.png (1024 x 1024, alfa yok) ve /tmp/t/ks_<ad>.npz (z alanı, maske, ölçü)
import cv2,numpy as np,os
K='/home/claude/aether9/Kaynak_Varliklar/Florida/Kuslar/';os.makedirs('/tmp/t',exist_ok=True)
# ad: (dosya, yan görünüş kutusu, boy m (ayaktan tepeye), ayak y'si, bacak üstü y'si, en kalın yarı en m, bacak kökleri x)
B=dict(Pelikan=('pelikan',(440,280,1115,1275),1.02,1240,1085,.150,None),Marti=('marti',(820,60,1800,810),.30,775,592,.076,[(840,211),(858,192),(890,170),(930,156),(958,122),(1000,93),(1050,86),(1096,103),(1126,140),(1140,172),(1152,236),(1205,250),(1290,285),(1370,330),(1440,374),(1520,410),(1590,438),(1700,457),(1782,476),(1700,487),(1772,506),(1690,514),(1622,524),(1684,545),(1640,551),(1540,546),(1440,562),(1340,587),(1250,592),(1180,572),(1110,532),(1040,470),(985,390),(966,310),(971,262),(985,241),(980,216),(958,196),(900,206)]))
for ad,(f,(x0,y0,x1,y1),boy,ay,by,en,CZ) in B.items():
    im=cv2.imread(K+'sahip/%s.jpg'%f)[y0:y1,x0:x1];h,w=im.shape[:2];m=np.full((h,w),cv2.GC_PR_BGD,'uint8');lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype('f')
    bg=cv2.GaussianBlur(np.repeat(np.concatenate([lab[:,:12],lab[:,-12:]],1).mean(1,keepdims=True),w,1),(0,0),9);d=np.linalg.norm(lab-bg,axis=2);m[d>26]=cv2.GC_PR_FGD;m[d>60]=cv2.GC_FGD;m[:8]=m[:,:8]=m[:,-8:]=cv2.GC_BGD;m[d<5]=cv2.GC_BGD
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);M=((m==1)|(m==3)).astype('uint8');M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((7,7)));M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3)))
    if CZ:      # sırtı arka planla aynı gri: dış çizgi elle okundu
        M[:]=0;cv2.fillPoly(M,[(np.array(CZ)-(x0,y0)).astype('int32')],1);M=(cv2.GaussianBlur(M.astype('f'),(0,0),4)>.5).astype('uint8')
    M[by-y0:]=0;cnt,_h=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cnt,key=cv2.contourArea);M[:]=0;cv2.drawContours(M,[c],-1,1,-1)
    # bacağın kökünde kalan çıkıntı: geniş açma ile gider
    alt=M.copy();k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61));ac=cv2.morphologyEx(M,cv2.MORPH_OPEN,k);bant=max(0,by-y0-60);M[bant:]=np.minimum(M[bant:],np.maximum(ac[bant:],0));
    s=.25;S=cv2.resize(M.astype('f'),None,fx=s,fy=s,interpolation=cv2.INTER_AREA)>.5;S=np.pad(S,2);u=np.zeros(S.shape,'f')
    for i in range(6000):
        u=np.where(S,.25*(np.roll(u,1,0)+np.roll(u,-1,0)+np.roll(u,1,1)+np.roll(u,-1,1))+1.*.5,0)      # laplas u = -2: yarıçapı r olan silindirde u=(r²-d²)
    px=boy/(ay-y0-np.nonzero(M.any(1))[0][0]);t=np.sqrt(np.maximum(u,0))/s*px;print(ad,'px/m',1/px,'yarı en',t.max(),'hedef',en);t*=en/t.max()
    # doku: gövdenin rengi dışına taşırılır, kenarda zemin rengi kalmaz
    e=cv2.erode(M,np.ones((5,5)));o=cv2.inpaint(cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),255*(1-cv2.resize(e,None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST)),4,cv2.INPAINT_TELEA);o=cv2.resize(o,(w,h));o=np.where(e[...,None]>0,im,o);cv2.imwrite(K+'T_KS_%s.png'%ad,cv2.resize(o,(1024,1024),interpolation=cv2.INTER_AREA))
    ys=np.nonzero(M.any(1))[0];np.savez('/tmp/t/ks_%s.npz'%ad,t=t[2:-2,2:-2],S=S[2:-2,2:-2],s=s,px=px,w=w,h=h,ayak=ay-y0);cv2.imwrite('/tmp/ks_%s.jpg'%ad,np.hstack([im*M[...,None],cv2.applyColorMap((cv2.resize(t[2:-2,2:-2],(w,h))/t.max()*255).astype('uint8'),cv2.COLORMAP_JET),cv2.resize(cv2.imread(K+'T_KS_%s.png'%ad),(w,h))]))
