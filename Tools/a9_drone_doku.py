# Drone'lar: sahibin üç görünüş resminden yüz dokuları. python3 Tools/a9_drone_doku.py
import cv2,numpy as np,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/';R=P+'Paketler_2412/drone/';O=P+'Mars/Doku/'
A,B=cv2.imread(R+'ay_iticili.jpg'),cv2.imread(R+'mars_pervaneli.jpg')
def duz(i,q,w,h,ay=False):
    o=cv2.warpPerspective(i,cv2.getPerspectiveTransform(np.float32(q),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA);return cv2.flip(o,1) if ay else o
def ton(o,k): return np.clip(o.astype(np.float32)*k,0,255).astype(np.uint8)
T=np.full((1024,1024,3),(120,122,124),np.uint8)
def koy(o,x,y): T[y:y+o.shape[0],x:x+o.shape[1]]=o
# Ay: yan yüz (önden görünüş), üst yüz, kamera; Mars: yan levha, burun üstü, ön yüz, güneş paneli, kanat, kamera, altın kapak
koy(ton(duz(A,[(1925,668),(2132,668),(2132,850),(1925,850)],400,352),1.12),0,0)
koy(ton(duz(A,[(1930,176),(2184,176),(2184,436),(1930,436)],400,400),1.08),0,356)
koy(ton(duz(B,[(498,775),(668,832),(676,992),(500,932)],340,320),1.05),404,0)
koy(ton(duz(B,[(1868,832),(1992,832),(1998,944),(1860,944)],260,220),1.0),748,0)
koy(ton(duz(B,[(1752,948),(2102,948),(2102,1096),(1752,1096)],512,216),1.15),404,324)
b=duz(B,[(2106,960),(2400,978),(2400,1006),(2106,1040)],512,64);koy(b,404,544)
koy(ton(duz(A,[(960,950),(1112,950),(1112,1085),(960,1085)],200,180),1.3),748,224)
koy(ton(duz(B,[(812,938),(920,922),(920,1026),(828,1040)],200,180),1.25),404,612)
koy(ton(duz(A,[(905,480),(1080,520),(1010,625),(935,590)],240,240),1.0),608,612)
rg=np.random.default_rng(4)
for i,c in enumerate(((204,208,210),(150,152,154),(52,53,54),(40,140,205),(38,96,168),(30,30,32),(60,170,230),(40,42,190))):      # palet
    q=np.full((60,128,3),c,np.float32);n=cv2.GaussianBlur(rg.normal(0,1,(60,128)).astype(np.float32),(0,0),6);q*=(1+.035*n/n.std())[...,None];T[964:,i*128:(i+1)*128]=np.clip(q,0,255)
cv2.imwrite(O+'T_DR_Govde.png',T);cv2.imwrite('/tmp/dr.jpg',T)
