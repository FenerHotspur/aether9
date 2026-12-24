# Monitörler (sahibin resimleri, Kaynak_Varliklar/Alet/Ekran). Ekran camı boş bırakılır; görüntüyü oyun çizer. python3 Tools/a9_alet11_doku.py
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_alet_doku.py'),encoding='utf-8').read().split('# --- osiloskop 42')[0])
def ac(n):
    i=cv2.imread(K+'Ekran/aether9_mon_%s.png'%n,-1);m=(i[...,3]>235).astype(np.uint8);q=i[...,:3]*m[...,None]
    for _ in range(60): g=cv2.dilate(q,np.ones((3,3)));q=np.where(q.sum(2,keepdims=True)==0,g,q)
    return q
def cam(o,x0,y0,x1,y1,k=.10):                            # tüp camı: bombeli kenar; içi siyaha yakın, alfa 0 (metal değil)
    h,w=o.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);u=(xx-(x0+x1)/2)/((x1-x0)/2);v=(yy-(y0+y1)/2)/((y1-y0)/2);d=np.maximum(abs(u)*(1+k*v*v),abs(v)*(1+k*u*u));m=np.clip((1.0-d)*28,0,1)[...,None];o[:]=(o*(1-m)+np.array((20,22,20))*m).astype(np.uint8)
i=ac('triple_crt_bank');o=duz(i,[(202,134),(1203,186),(1190,582),(200,640)],1000,440)
for b in((52,82,276,283),(348,76,592,284),(676,73,948,284)): cam(o,*b)
kaydet('Uclu',[(o,0,0),(ton(duz(i,[(136,142),(203,134),(203,640),(136,636)],110,440)),0,450)])
i=ac('ceiling_radar');o=duz(i,[(204,497),(612,440),(612,898),(198,935)],600,600);y=ton(duz(i,[(640,452),(806,528),(806,878),(640,900)],400,600))
c=np.zeros((600,600),np.float32);cv2.circle(c,(196,232),214,1,-1);s=cv2.GaussianBlur(c,(0,0),2)[...,None];o=(o*(1-s)+np.array((24,25,26))*s).astype(np.uint8);kaydet('Radar',[(o,0,0),(y,610,0)])
i=ac('compact_cctv');o=duz(i,[(364,374),(934,268),(918,806),(386,946)],620,640);y=ton(duz(i,[(82,196),(380,352),(398,930),(110,700)],390,640))
cam(o,48,64,556,470);kaydet('Kamera',[(o,0,0),(y,630,0)])
i=ac('systems_schematic');kaydet('Sema',[(cv2.resize(i[148:716,122:1030],(1000,626),interpolation=cv2.INTER_CUBIC),0,0)])
