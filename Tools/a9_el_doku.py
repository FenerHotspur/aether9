# ELEKTRİK ATÖLYESİ cihaz yüzleri: sahibin dört yön paftalarından (Paketler_2612/atolye_elektrik) kesilir; bozuk yazılar ve NASA/Simpson adları silinir, yerine okunur ve doğru etiketler yazılır.
# a9_el_atolye.py içeri alır.  python3 Tools/a9_el_doku.py -> /tmp/x/el_doku.jpg
import cv2,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
AS='/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/atolye_elektrik/asil/';F6='/root/.fonts/barlow-condensed-latin-600-normal.ttf';GR='/home/claude/aether9/Content/Slate/Fonts/EBGaramond-Regular.ttf'
def kes(f,x0,y0,x1,y1,W): a=cv2.imread(AS+f+'.jpg')[y0:y1,x0:x1];H=int(W*(y1-y0)/(x1-x0));a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4);return cv2.addWeighted(a,1.35,cv2.GaussianBlur(a,(0,0),1.6),-.35,0)
def duzle(f,P,W,H): a=cv2.imread(AS+f+'.jpg');return cv2.warpPerspective(a,cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_CUBIC)
def sil(a,K,es=12,koyu=None):                                                         # kutudaki yazı: çevresinden ayrılan piksel; koyu=None iki yön
    m=np.zeros(a.shape[:2],'uint8');b=cv2.medianBlur(a,41).astype('f');d=np.abs(a.astype('f')-b).max(2)
    for x0,y0,x1,y1 in K: m[y0:y1,x0:x1]=((d[y0:y1,x0:x1]>es)*255).astype('uint8')
    return cv2.inpaint(a,cv2.dilate(m,np.ones((7,7),'uint8')),5,cv2.INPAINT_TELEA)
class Yz:
    def __init__(s,a): s.I=Image.fromarray(a[:,:,::-1]);s.d=ImageDraw.Draw(s.I)
    def __call__(s,x,y,t,z=18,c=(34,36,36),a='mm',f=F6): s.d.text((x,y),t,font=ImageFont.truetype(f,z),fill=c,anchor=a)
    def al(s): return np.asarray(s.I)[:,:,::-1].copy()
KR=(168,44,36)
def osilo():                                                                          # 1100 x 940; ekran (138,155)-(565,485)
    a=kes('03_osiloskop',100,470,547,852,1100)
    a=sil(a,[(664,58,792,82),(700,84,756,104),(770,100,794,126),(815,90,872,112),(914,86,988,106),(668,238,784,262),(648,268,700,316),(718,266,738,288),(750,272,822,344),(904,218,1000,244),(650,434,1034,532),(770,550,912,580),(684,580,768,602),(898,584,1006,640),(880,640,900,664),(1008,640,1028,664),(818,660,854,684),(100,574,220,604),(376,574,484,604),(278,640,318,662),(278,722,318,744),(552,632,596,656),(552,720,596,742),(376,606,410,640),(422,606,442,626),(456,610,484,640),(488,640,520,734),(462,742,502,766),(346,640,370,734),(368,742,404,766),(70,606,126,766),(130,604,190,632),(196,612,250,770),(128,776,196,800),(280,776,314,800),(392,776,472,800),(690,776,762,800),(798,776,878,800),(916,776,990,800)])
    a=sil(a,[(120,34,560,104)],46);cv2.rectangle(a,(504,808),(658,866),(196,204,206),-1);cv2.rectangle(a,(504,782),(658,803),(44,40,36),-1)
    y=Yz(a);y(340,52,'DUAL-TRACE OSCILLOSCOPE',33);y(340,85,'TYPE 69-D',30);y(727,70,'INTENSITY',19);y(843,101,'PULL ON',15);y(951,96,'POWER',17);y(727,250,'TRIGGER',19);y(952,231,'POSITION',19)
    for t,x,yy in(('AUTO',672,292),('NORM',727,277),('SGL',782,292),('EXT',800,330)): y(x,yy,t,14,KR)
    y(842,456,'HALCYON INSTRUMENT WORKS',24);y(842,482,'CAPE HALCYON SPACE CENTER',20);y(842,506,'ELECTRICAL SHOP   No. 68-0411',19)
    y(160,589,'VOLTS / DIV',21);y(431,589,'TIME / DIV',21);y(842,565,'CHANNEL 2',23);y(727,590,'VOLTS / DIV',17,KR);y(953,598,'VARIABLE',19)
    for i,t in enumerate(('.05','.1','.2','.5','1','2','5','10','20')): q=math.radians(215-i*31.25);y(160+80*math.cos(q),690-76*math.sin(q),t,16)
    for i,t in enumerate(('.1','.5','1','5','10','20','50','.1s','1s')): q=math.radians(215-i*31.25);y(431+80*math.cos(q),690-76*math.sin(q),t,16,KR)
    for x,t,yy in((298,'AC',651),(298,'DC',733),(574,'CH 1',645),(574,'BOTH',731),(162,'CH 1 INPUT',788),(297,'GND',788),(432,'EXT TRIG',788),(726,'CH 2 INPUT',788),(838,'CAL',788),(953,'PROBE',788)): y(x,yy,t,16)
    y(581,793,'CAPE HALCYON',17,(230,226,210));[y(510,819+15*i,t,13,(40,42,44),'lm') for i,t in enumerate(('LAST CAL.   14 JUN 1969','NEXT CAL.   14 SEP 1969','BY   D. ORTIZ','IF IT HUMS, TELL IT TO STOP'))]
    b=y.al();E=b[165:478,146:556];g=cv2.GaussianBlur(E,(0,0),9).astype('f')*.62;b[165:478,146:556]=g.astype('uint8');I=Image.fromarray(b[:,:,::-1]);d=ImageDraw.Draw(I)      # ekran koyu cam: izgara ve ışın oyunda ayrı parçadır
    return np.asarray(I)[:,:,::-1].copy()
def olcu(ibre=False):                                                                 # 900 x 1356; ibre ayrı parçadır, döndüğü yer (447, 566)
    a=kes('02_multimetre',144,403,647,1161,900);O=(447,566);K=(236,238,236)
    g=np.float32([228,232,230])*np.ones((430,694,3),'f');r=np.random.default_rng(3);g*=1+cv2.resize(r.normal(0,.012,(8,12,1)).astype('f'),(694,430),interpolation=cv2.INTER_CUBIC)[...,None];g[:18]*=np.linspace(.82,1,18)[:,None,None];sr=np.float32([200,220,226])
    lv=(118,518);a[104:526,106:792]=g[4:426,4:690].astype('uint8')
    s=3;I=Image.fromarray(a[:,:,::-1]).resize((2700,4068),Image.LANCZOS);d=ImageDraw.Draw(I);c=(34,36,38);kz=(176,44,36);P=lambda R,q:((O[0]+R*math.sin(q))*s,(O[1]-R*math.cos(q))*s);B=math.radians(46)
    def yay(R,n,alt,c,kal=2,u=10): d.arc([(O[0]-R)*s,(O[1]-R)*s,(O[0]+R)*s,(O[1]+R)*s],-90-46,-90+46,fill=c,width=kal*s);[d.line([P(R,-B+2*B*i/n),P(R+u*(1.7 if i%alt==0 else 1),-B+2*B*i/n)],fill=c,width=2*s if i%alt==0 else s) for i in range(n+1)]
    fo=lambda z:ImageFont.truetype(F6,z*s)
    d.arc([(O[0]-372)*s,(O[1]-372)*s,(O[0]+372)*s,(O[1]+372)*s],-136,-44,fill=(172,178,180),width=16*s)
    yay(384,1,1,c);yay(338,50,5,c,2,9);yay(282,50,5,kz,2,9);yay(214,20,5,c,2,8)
    for t,f_ in(('INF',0),('200',.09),('100',.165),('50',.28),('30',.385),('20',.49),('10',.655),('5',.79),('2',.905),('1',.95),('0',1.)): q=-B+2*B*f_;d.line([P(384,q),P(398,q)],fill=c,width=2*s);t!='1' and d.text(P(414,q),t,font=fo(21),fill=c,anchor='mm')
    for i in range(6): q=-B+2*B*i/5;d.text(P(320,q),str(50*i),font=fo(19),fill=c,anchor='mm');d.text(P(264,q),str(2*i),font=fo(18),fill=kz,anchor='mm')
    for i,t in enumerate(('-20','-4','+2','+7','+10')): d.text(P(196,-B+2*B*i/4),t,font=fo(16),fill=c,anchor='mm')
    [d.text((x*s,y*s),t,font=fo(z),fill=k,anchor='mm') for x,y,t,z,k in((150,150,'OHMS',24,c),(744,150,'OHMS',24,c),(146,404,'D.C.',22,c),(748,404,'D.C.',22,c),(184,446,'A.C.',22,kz),(710,446,'A.C.',22,kz))];d.text((447*s,448*s),'Halcyon',font=ImageFont.truetype(GR,44*s),fill=c,anchor='mm');d.text((190*s,498*s),'20,000 OHMS PER VOLT  D.C.',font=fo(15),fill=c,anchor='mm');d.text((706*s,498*s),'MADE AT THE CAPE',font=fo(15),fill=c,anchor='mm')
    a=np.asarray(I.resize((900,1356),Image.LANCZOS))[:,:,::-1].copy();u=kes('02_multimetre',144,403,647,1161,900);a[508:560,384:510]=u[508:560,384:510];a[518:560,384:392]=u[540:541,384:392]
    m=np.zeros(a.shape[:2],'uint8');
    a=sil(a,[(360,780,536,834),(416,854,478,886),(262,864,326,896),(266,908,326,942),(270,958,316,992),(262,1012,314,1044),(256,1062,316,1096),(266,1110,326,1144),(270,1156,328,1188),(564,864,632,896),(568,908,630,942),(576,958,624,992),(594,1012,636,1044),(576,1062,640,1096),(570,1110,640,1144),(564,1156,626,1188),(78,880,238,912),(52,930,112,962),(146,926,168,956),(204,930,254,962),(672,880,806,912),(648,930,712,962),(774,930,838,962),(70,1176,144,1206),(212,1176,256,1206),(636,1144,810,1206),(752,1176,826,1206),(364,1224,528,1304)],14)
    a[582:680,548:800]=cv2.GaussianBlur(a[582:680,548:800],(0,0),9);a[584:678,572:776]=np.uint8([176,184,186]);y=Yz(a);k=(214,208,190)
    y(674,604,'CAPE HALCYON',25);y(674,632,'ELECTRICAL SHOP',21);y(674,658,'1967   No. 2104',20);y(447,806,'Halcyon',58,k,'mm',GR);y(447,869,'OFF',27,k)
    for i,(l,r_) in enumerate((('1000 DC','2.5 AC'),('250 DC','10 AC'),('50 DC','50 AC'),('10 DC','250 AC'),('2.5 DC','1000 AC'),('500 mA','R x 1'),('10 mA','R x 100'))): yy=(880,925,975,1028,1079,1127,1172)[i];xl=(322,322,312,310,314,320,324)[i];xr=(568,572,580,598,580,574,568)[i];y(xl,yy,l,24,k,'rm');y(xr,yy,r_,24,k,'lm')
    y(158,896,'ZERO OHMS',23,k);y(738,896,'POLARITY',23,k);y(80,946,'- DC',22,k);y(157,940,'AC',22,k);y(230,946,'+ DC',22,k);y(680,946,'OUT',22,k);y(806,946,'REV',22,k);y(107,1191,'COMMON -',22,k);y(234,1191,'+',34,k);y(663,1191,'10 A',22,k);y(789,1191,'1000 V',22,k);y(447,1262,'MODEL 20-K',32,k)
    return y.al()
def dolap():                                                                          # 800 x 1792
    a=kes('05_dolap',152,250,592,1236,800)
    a=sil(a,[(96,1098,364,1148),(96,1158,398,1198),(402,1158,700,1198),(96,1208,392,1248),(402,1208,430,1248),(96,1258,344,1296)],10)
    a=sil(a,[(100,400,344,416),(470,396,540,416),(616,396,686,416)],10)
    for x0,y0,x1,y1 in((122,271,154,285),(203,271,238,285),(287,271,322,285),(482,271,524,285),(634,271,672,285),(180,503,262,518),(540,503,622,518),(180,636,262,651),(540,636,622,651)): a[y0:y1,x0:x1]=np.median(a[y0:y1,x0:x1].reshape(-1,3),0)*.8
    cv2.rectangle(a,(498,1396),(658,1476),(44,42,40),-1);cv2.rectangle(a,(520,864),(648,884),(214,218,216),-1);y=Yz(a);w=(222,222,212);k=(214,210,196)
    [y(100,yy,t,z,w,'lm') for yy,t,z in((1122,'CAPE HALCYON',52),(1178,'ELECTRICAL DISTRIBUTION',37),(1228,'120/208 V   3-PHASE',37),(1277,'CABINET 04-B',37))]
    for x,yy,t in((138,278,'PH A'),(220,278,'PH B'),(304,278,'PH C'),(503,278,'METER SEL'),(653,278,'SHOP BUS'),(221,510,'LIGHTS'),(581,510,'BENCHES'),(221,643,'RACKS'),(581,643,'SPARE')): y(x,yy,t,16 if yy>400 else 13,k)
    for x,t in((134,'OFF  ON'),(217,'OFF  ON'),(301,'OFF  ON'),(500,'GROUND'),(651,'NEUTRAL')): y(x,407,t,13,w)
    y(584,874,'ASK DOLORES FIRST',15);y(578,1408,'CAPE HALCYON SPACE CENTER',14,w);[y(504,1428+17*i,t,13,w,'lm') for i,t in enumerate(('DRAWING   68-E-04','SERIAL      7401-B','INSPECTED   2 JUL 1969'))]
    return y.al()
if __name__=='__main__':
    a,b,c=osilo(),olcu(),dolap();H=1356;f=lambda i:cv2.resize(i,(int(i.shape[1]*H/i.shape[0]),H),interpolation=cv2.INTER_AREA);cv2.imwrite('/tmp/x/el_doku.jpg',np.hstack([f(a),f(b),f(c)]))
