# Sahibin kamyonet resimlerinden doğrultulmuş yüzeyler: koltuk derisi, boya, zemin sacı, hasır, direksiyon göbeği -> Paket/Dis/kamyonet/*.png   (asıllar: Paketler_2612/kamyonet/asil, git dışında)
import cv2,numpy as np,os
R='/home/claude/aether9/Kaynak_Varliklar/';D=R+'Paketler_2612/kamyonet/asil/';O=R+'Paket/Dis/kamyonet/';os.makedirs(O,exist_ok=True)
I={k:cv2.imread(D+f) for k,f in dict(k='01_kabin.jpg',z='02_zemin_vites_pedal.jpg',s='03_koltuk.jpg',d='04_direksiyon.jpg',g='05_garaj.jpg').items()}
def w(ad,k,Q,W,H): p=cv2.warpPerspective(I[k],cv2.getPerspectiveTransform(np.float32(Q),np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_AREA);cv2.imwrite(O+ad+'.png',p);P[ad]=p
P={}
w('sirt','s',[(836,122),(2098,196),(2010,858),(742,640)],1000,460);w('oturak','s',[(600,652),(1990,850),(1660,922),(430,728)],1000,300);w('on','s',[(414,742),(1690,924),(1690,1044),(438,842)],1000,110)
w('deri','s',[(1236,300),(1420,310),(1400,640),(1215,620)],256,400);w('boya','k',[(20,960),(500,885),(545,1010),(20,1120)],400,200);w('zemin','z',[(1090,470),(1370,440),(1420,640),(1110,680)],300,300)
w('hasir','k',[(860,1290),(1130,1240),(1190,1400),(820,1449)],400,260);w('tavan','k',[(1560,60),(2180,30),(2150,200),(1740,200)],400,200);w('kapi','k',[(1612,636),(2196,690),(2130,900),(1598,940)],700,300)
w('gobek','d',[(915,500),(1060,500),(1060,680),(915,680)],256,256);w('kasa','z',[(300,650),(620,640),(700,980),(400,1030)],300,300)
if __name__=='__main__':
    C=np.zeros((2400,1420,3),'uint8');y=x=0;hh=0
    for n,p in P.items():
        if x+p.shape[1]>1420: x=0;y+=hh+6;hh=0
        C[y:y+p.shape[0],x:x+p.shape[1]]=p;cv2.putText(C,n,(x+6,y+26),0,.8,(0,255,255),2);x+=p.shape[1]+6;hh=max(hh,p.shape[0])
    cv2.imwrite('/tmp/x/parca.jpg',C[:y+hh])
