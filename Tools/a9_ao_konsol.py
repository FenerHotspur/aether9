# ATEŞLEME ODASI konsol yüzü: sahibin yakın çekim resminden (florida70/21) düzleştirilir; bozuk yazılar silinir, yerine okunur etiketler yazılır. İki çeşit: istasyon(0|1) -> (h,w,3) BGR ve (h,w) kendi ışığı 0..1.
# a9_ao_oda.py içeri alır.  python3 Tools/a9_ao_konsol.py -> /tmp/x/kon2.jpg
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
FF='/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-Medium.ttf';F6='/root/.fonts/barlow-condensed-latin-600-normal.ttf';MO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def yuz_():
    b=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/florida70/asil/21_atesleme_konsol.jpg');k=2576/1500.;P=np.float32([(100,185),(1228,134),(1277,357),(153,544)])*k;W,H=1900,760
    return cv2.warpPerspective(b,cv2.getPerspectiveTransform(P,np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_CUBIC)[:,:1820]
SIL=[(185,10,270,34),(185,64,275,106),(70,218,148,264),(188,218,260,264),(345,60,380,150),(462,0,492,20),(585,5,612,140),(985,30,1172,52),(990,66,1170,118),(560,208,735,234),(368,238,392,260),(365,325,392,342),(442,258,475,277),(432,300,482,345),(432,388,472,470),(825,242,862,262),(815,316,866,334),(355,455,398,472),(352,556,392,576),(350,632,392,658),(446,520,522,540),(612,500,665,520),(686,503,726,518),(452,550,516,586),(548,550,612,586),(795,555,856,592),(775,702,856,736),(82,594,190,610),(212,594,256,610),(66,612,100,650),(52,640,66,680),(66,708,102,724),(120,620,190,650),(222,618,240,636),(196,712,262,732),(1406,204,1432,222),(1380,422,1424,436),(1370,524,1416,540),(1370,625,1410,640),(1485,10,1512,36),(1586,220,1668,264),(1712,218,1792,262),(1732,0,1820,14)]
def istasyon(tip):
    t=yuz_();r=np.random.default_rng(7+tip);H,W=t.shape[:2];m=np.zeros((H,W),'uint8')
    for a in SIL: cv2.rectangle(m,a[:2],a[2:],255,-1)
    lum=t.astype('f').mean(2);ko=((lum<cv2.medianBlur(t,31).mean(2)-14)|(lum>cv2.medianBlur(t,31).mean(2)+20)).astype('uint8')*255;m1=cv2.dilate(cv2.bitwise_and(m,ko),np.ones((5,5),'uint8'));t=cv2.inpaint(t,m1,4,cv2.INPAINT_TELEA);e=np.zeros((H,W),'f')
    I=Image.fromarray(t[:,:,::-1]);d=ImageDraw.Draw(I);E=Image.new('L',(W,H),0);ed=ImageDraw.Draw(E);yz=lambda x,y,s,z=15,c=(38,40,38),f=F6,a='mm':d.text((x,y),s,font=ImageFont.truetype(f,z),fill=c,anchor=a)
    # ---- düğmeler: yüz rengi korunur, yazısı yenilenir
    def dug(X0,Y0,X1,Y1,X2,Y2,X3,Y3,nx,ny,L,z,yanan):                              # dört köşe: sol üst, sağ üst, sağ alt, sol alt
        nonlocal I,d
        M=cv2.getPerspectiveTransform(np.float32([(0,0),(nx,0),(nx,ny),(0,ny)]),np.float32([(X0,Y0),(X1,Y1),(X2,Y2),(X3,Y3)]));f=lambda u,v:tuple(cv2.perspectiveTransform(np.float32([[(u,v)]]),M)[0,0]);a=np.asarray(I).copy()
        for j in range(ny):
            for i in range(nx):
                q=np.int32([f(i+.12,j+.13),f(i+.88,j+.13),f(i+.88,j+.87),f(i+.12,j+.87)]);mk=np.zeros((H,W),'uint8');cv2.fillPoly(mk,[q],255);px=a[mk>0];s=(i+j*nx) in yanan if yanan is not None else None
                if s is None: c=np.percentile(px,72,0)
                else: c=np.array(((255,196,138),(150,214,150),(255,214,170))[int(r.choice(3,p=(.62,.16,.22)))] if s else (132,128,116),'f')
                mm=cv2.GaussianBlur(mk,(0,0),1.2)[...,None]/255.;yy=np.linspace(1.06,.92,H)[:,None,None]*0+1;a=(a*(1-mm)+c*mm).astype('uint8')
                if s: cv2.fillPoly(e,[q],.62)
        I=Image.fromarray(a);d=ImageDraw.Draw(I)
        for j in range(ny):
            for i in range(nx):
                x,y=f(i+.5,j+.5);s=L[(i+j*nx)%len(L)].split('/');ko=(34,30,26)
                for n,w in enumerate(s): yz(x,y+(n-(len(s)-1)/2)*z*.92,w,z,ko);
    LG=[['CMD','TLM','RCS/A','RCS/B','SYS','SPS','S-IC','S-II','S-IVB','IU','LES','CSM','ARM','PWR/A','PWR/B','INV 1','INV 2','INV 3','GMBL','EDS','RSO','SAFE','VENT','PURGE','LOX','LH2','RP-1','GN2','GHE','TEST'],
        ['ARM 1','ARM 2','ARM 3','ARM 4','ARM 5','ARM 6','ARM 7','ARM 8','ARM 9','DAMP','HOIST','ELEV','HOLD/N','HOLD/E','HOLD/S','HOLD/W','TSM 1','TSM 2','TSM 3','FLAME','DELUGE','FOG','LIGHTS','P/A','VALVE','PUMP 1','PUMP 2','TANK','DRAIN','TEST']][tip]
    y0=set(r.choice(30,11,False).tolist());dug(42,291,276,291,276,571,42,571,6,5,LG,13,y0)
    LR=['F-1/1','F-1/2','F-1/3','F-1/4','F-1/5','CTOFF','J-2/1','J-2/2','J-2/3','J-2/4','J-2/5','S-IVB','PRE/VLV','FILL','DRAIN','VENT','RELF','TOP','BUS/A','BUS/B','BATT','UMB','XFER','GND','GYRO','ACC','ALIGN','LVDC','LVDA','CLK','CABIN','SUIT','O2','N2','H2O','GLY','VHF/A','VHF/B','S-BD','C-BD','TAPE','SPARE']
    y1=set(r.choice(41,13,False).tolist());dug(1555,304,1806,309,1758,722,1515,714,6,7,LR,11,y1)
    U=['FIRE','CUTOFF','ABORT','LEAK','OVHT','HOLD','GMBL','PRESS','TEMP','VOLTS','LEVEL','FLOW','WIND','CAUT','RANGE'];dug(384,23,585,23,581,175,380,175,5,3,U,13,None)
    LS=['PROP/LOAD','PROP/PRES','PROP/VENT','GUID/ALGN','GUID/TEST','GUID/GO','PAD/CLR','PAD/ARM','PAD/WTR','CREW/ACC','CREW/SUIT','CREW/COMM','RNG/CLR','RNG/TRK','RNG/WX','TLM/LOCK','TLM/REC','ALL/GO'];dug(656,18,908,16,897,175,652,175,6,3,LS,11,None)
    # ---- başlıklar
    for x,y,s,z in((228,22,'GN2 MANIFOLD',15),(228,72,'MAIN',12),(196,100,'AUTO',12),(260,100,'MAN',12),(480,9,'CAUTION & WARNING',15),(647,220,('LOX TANK PRESSURE','ARM HYDRAULICS')[tip],18),(380,249,'LAMP TEST',11),(380,333,'ACK',13),(458,267,'NET SELECT',12),(456,310,'FLIGHT',12),(456,332,'DIR',12),(452,398,'PAD',12),(843,252,'PWR ON',11),(840,325,'METER SEL',13),(377,463,'HEADSET',13),(372,565,'TALK',12),(371,645,'LISTEN',12),(484,530,'HEATERS',14),(640,510,('FUEL TANK','DELUGE')[tip],15),(706,510,'PSI',12),(484,560,'GUIDANCE',12),(484,577,'CABINET',12),(580,560,'INSTR',12),(580,577,'UNIT',12),(826,565,'RANGE',13),(826,582,'X 10',12),(816,715,'CAL DUE 08-69',11),(136,602,'INTERCOM',14),(234,602,'VOLUME',13),(84,622,'PTT',12),(84,716,'VOX',12),(155,630,'NET',12),(234,625,'5',12),(208,722,'0',12),(256,722,'10',12),(1419,212,'CHAN',12),(1402,429,'CURSOR',11),(1393,532,'FOCUS',12),(1390,633,'BRIGHT',12),(1498,20,'K-14',12),(1776,7,'BACKUP CLOCK',14)): yz(x,y,s,z)
    for x,y,s in((109,242,('LOX SYSTEM','ARM SYSTEM')[tip]),(224,242,('PANEL 14-A','PANEL 22-C')[tip]),(1627,243,'GROUND TIME'),(1752,241,'CAPE HALCYON')): d.rectangle([x-37,y-19,x+37,y+19],fill=(30,31,30));yz(x,y,s,14,(214,210,196))
    for x,y,s in((577,332,'PSIA'),(717,326,'PSIA'),(704,610,'IN H2O')): d.rectangle([x-36,y-15,x+36,y+17],fill=(222,218,206));yz(x,y,s,14)
    # ---- yeşil rakam pencereleri
    for i,(b_,s) in enumerate((('LOX',99.8),('RP-1',100.),('LH2 2',99.6),('LH2 3',99.7),('GHE',98.9)) if tip==0 else (('HYD 1',30.1),('HYD 2',30.),('HYD 5',29.9),('HYD 8',30.),('HYD 9',30.2))): x=1003+i*36.5;d.rectangle([x-16,33,x+16,140],fill=(14,16,15));yz(x,44,b_,12,(206,206,196));d.rectangle([x-15,64,x+15,118],fill=(10,26,14));yz(x,91,'%.1f'%s if s<100 else '100',15,(126,255,120),MO if 0 else F6);ed.text((x,91),'%.1f'%s if s<100 else '100',font=ImageFont.truetype(F6,15),fill=255,anchor='mm')
    d.rectangle([1392,234,1440,302],fill=(22,12,12));yz(1416,268,('4','7')[tip],46,(255,64,44));ed.text((1416,268),('4','7')[tip],font=ImageFont.truetype(F6,46),fill=250,anchor='mm')
    # ---- ekran
    a=np.asarray(I).copy();q=np.int32([(1006,262),(1282,262),(1268,672),(988,692),(976,480)]);mk=np.zeros((H,W),'uint8');cv2.fillPoly(mk,[q],255);mk=cv2.GaussianBlur(mk,(0,0),5)[...,None]/255.;yy,xx=np.mgrid[0:H,0:W];ic=np.float32((16,46,40))*(1+.35*np.exp(-(((xx-1130)/150.)**2+((yy-460)/190.)**2)))[...,None];a=(a*(1-mk)+ic*mk).astype('uint8');I=Image.fromarray(a);d=ImageDraw.Draw(I);C=(124,246,206)
    S=(('PROPELLANT LOADING','VEH A9   PAD A',[('LOX S-IC','99.8','%'),('RP-1 S-IC','100.','%'),('LH2 S-II','99.6','%'),('LOX S-II','99.7','%'),('LH2 S-IVB','99.7','%'),('LOX S-IVB','99.8','%'),('GHE BOTTLES','3010','PSI'),('LOX TEMP','-297','F'),('LH2 TEMP','-423','F'),('REPLENISH','AUTO','')],'ALL TANKS STABLE'),('SWING ARMS / PAD','VEH A9   PAD A',[('ARM 1','CONN',''),('ARM 2','CONN',''),('ARM 5','CONN',''),('ARM 8','CONN',''),('ARM 9 CREW','EXT',''),('HOLD-DOWN','4/4',''),('DELUGE','READY',''),('FLAME TRENCH','CLEAR',''),('ELEVATOR 1','320','FT'),('WHITE ROOM','MANNED','')],'PAD CONFIG  GO'))[tip]
    def ek(x,y,s,z,an='lm'): f_=ImageFont.truetype(MO,z);d.text((x,y),s,font=f_,fill=C,anchor=an);ed.text((x,y),s,font=f_,fill=235,anchor=an)
    ek(1012,300,S[0],16);ek(1010,324,S[1],13);[(z_.line([1002,340,1274,340],fill=c_,width=2),z_.line([994,622,1268,622],fill=c_,width=2)) for z_,c_ in((d,C),(ed,220))]
    for i,(p,v,u) in enumerate(S[2]): yv=362+i*25.5;ek(1006-i*.8,yv,p,13);ek(1224-i*.6,yv,v,13,'rm');ek(1230-i*.6,yv,u,11)
    ek(998,646,S[3],15);a=np.asarray(I)[:,:,::-1].astype('f');e=np.maximum(e,np.asarray(E).astype('f')/255);gl=cv2.GaussianBlur(np.where(((xx>970)&(xx<1290))[...],e,0).astype('f'),(0,0),3.5);a+=gl[...,None]*np.float32((60,84,34));return np.clip(a,0,255),e
if __name__=='__main__': cv2.imwrite('/tmp/x/kon2.jpg',np.vstack([istasyon(0)[0],istasyon(1)[0]]))
