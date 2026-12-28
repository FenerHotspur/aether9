"""Eski şehrin zemininin sesi: göze görünen aşınma haritalarından (T_ES_Zemin1/2) kulağa giden küçük harita. 1 m aralık, 2016 x 2016 bayt; üst dört bit toprak, alt dört bit çakıl. python3 Tools/a9_es_ses_zemin.py"""
import cv2,numpy as np,os
P=os.path.dirname(os.path.abspath(__file__))+'/../';E=P+'Kaynak_Varliklar/Florida/EskiSehir/'
a,b=[cv2.resize(cv2.imread(E+'T_ES_Zemin%d.png'%i,-1),(2016,2016),interpolation=cv2.INTER_AREA).astype(float)/255 for i in(1,2)]
top=np.clip(a[...,2]+.5*a[...,0],0,1);cak=np.clip(b[...,0],0,1);(np.uint8(np.round(top*15))<<4|np.uint8(np.round(cak*15))).astype(np.uint8).tofile(P+'Content/Data/A9_ES_Zemin.bin');print('toprak %.1f%% cakil %.1f%%'%(100*(top>.4).mean(),100*(cak>.4).mean()))
