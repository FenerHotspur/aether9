# Görev kontrol merkezinin dış kapısı (SM_GM_Kapi + Paket/Dis/T_DV_Mrk.png) ve projeksiyonun haritası (T_GM_Harita.png: gerçek kara maskesinden kıyı çizgisi).   python3 Tools/a9_gm_parca.py
_s=open('/home/claude/aether9/Tools/a9_la_parca.py',encoding='utf-8').read();_i=_s.index("# doku: sütun 0");_j=_s.index("MK='/home")
exec((_s[:_i]+_s[_j:]).replace('Paket/Laboratuvar/','Paket/Merkez/').replace("'LABORATORY'","'MISSION CONTROL'").replace('PLEASE LEAVE THE LAKE OUTSIDE.','QUIET.  SOMEBODY IS VERY FAR AWAY.').replace('T_DV_Lab','T_DV_Mrk').replace('SM_LA_Kapi','SM_GM_Kapi').replace("'DV_Lab'","'DV_Mrk'"))
import cv2,numpy as np
R='/home/claude/aether9/Kaynak_Varliklar/';I=cv2.imread(R+'Dunya/T_A9_Dunya_Yuzey.jpg');h,w=I.shape[:2];B=cv2.resize(I,(4096,2048),interpolation=cv2.INTER_AREA).astype('f');b,g,r=B[...,0],B[...,1],B[...,2]
kara=((r+g)*.5>b*1.02)|(B.min(2)>150);kara=cv2.medianBlur(kara.astype('uint8')*255,9);lb,st=cv2.connectedComponentsWithStats(kara)[1:3];kara=np.where(np.isin(lb,np.where(st[:,4]>160)[0])&(lb>0),255,0).astype('uint8')
f=kara.astype('f')/255;yu=cv2.GaussianBlur(f,(0,0),1.6);ky=np.clip(cv2.morphologyEx(yu,cv2.MORPH_GRADIENT,np.ones((3,3)))*2.2,0,1);ic=cv2.GaussianBlur(f,(0,0),14)*f
yy,xx=np.mgrid[0:2048,0:4096].astype('f');iz=np.zeros_like(f)
for k in range(0,4096,4096//12): iz[:,max(k-1,0):k+1]=.5
for k in range(0,2048,2048//6): iz[max(k-1,0):k+1]=.5
v=np.clip(.10+.20*f+.12*(f-ic)*f+.62*ky+.10*iz,0,1);o=np.dstack([v*.80+.030,v*.98+.030,v*.70+.012]);cv2.imwrite(R+'Paket/Merkez/T_GM_Harita.png',cv2.resize((o*255).clip(0,255).astype('uint8'),(2048,1024),interpolation=cv2.INTER_AREA));print('harita kara %.2f'%f.mean())
