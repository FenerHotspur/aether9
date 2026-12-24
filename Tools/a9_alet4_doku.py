# İstasyon paketi: güneş hücresi ve radyatör yüzeyi (dikişsiz). python3 Tools/a9_alet4_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
_o=oku;oku=lambda n:_o('orbit_'+n)
# Güneş hücresi: istasyon ve Mars gemisi kanatlarının ortak karesi (T_IS_Pano, sütun 0, satır 4). a9_is_doku.py yeniden çalışırsa bundan sonra bu da çalışmalı.
i=oku('solar_wing');g=duz(i,[(108,480),(330,376),(460,437),(247,550)],1600,800);a=cv2.resize(g[18:800,566:1236],(256,256),interpolation=cv2.INTER_AREA);b=cv2.resize(g[18:800,268:904],(256,256),interpolation=cv2.INTER_AREA)
T=np.vstack([np.hstack([a,b]),np.hstack([b[::-1,::-1],a[::-1,::-1]])]);T=np.clip(T.astype(np.float32)*.80,0,255).astype(np.uint8);p=D+'Kaynak_Varliklar/Station/Dokular/T_IS_Pano.png';P=cv2.imread(p,-1);P[2048:2560,0:512,:3]=T;cv2.imwrite(p,P);cv2.imwrite('/tmp/gt.png',T)
