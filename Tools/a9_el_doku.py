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
def role():                                                                           # 800 x 2148: röle test dolabının yüzü (pafta 09)
    a=kes('09_role_dolabi',195,235,583,1277,800)
    a=sil(a,[(322,424,476,450),(322,640,476,662),(322,1036,476,1058),(352,1548,446,1582),(356,1602,442,1636),(182,876,284,926),(512,876,622,924),(170,976,298,994),(504,976,640,994),(170,1068,212,1106),(236,1068,320,1106),(168,1156,212,1172),(476,1068,560,1106),(572,1068,650,1106),(576,1156,646,1176),(574,1112,588,1140),(634,1112,650,1140),(166,1246,214,1286),(232,1246,330,1290),(170,1338,210,1354),(474,1246,566,1290),(572,1246,648,1290),(572,1330,644,1354),(166,1466,216,1482),(248,1466,310,1482),(494,1466,546,1482),(580,1466,636,1482),(594,1414,626,1430),(252,1494,308,1510),(494,1494,548,1510),(580,1494,640,1510),(256,1550,304,1564),(498,1550,542,1564),(576,1550,640,1564),(186,1494,200,1506)],10)
    y=Yz(a);b=lambda x,yy,t,z=13:y(x,yy,t,z)
    b(400,436,'RELAY BANK  A',19);b(400,651,'RELAY BANK  B',19);b(400,1046,'SEQUENCE  1',19);b(400,1564,'CAPE HALCYON',27);b(400,1618,'LOGIC RACK  L-1',24)
    for x,t,u in((188,'MAIN','OFF'),(278,'BATTERY','OFF'),(522,'LAMPS','OFF'),(612,'METER','BUS')): b(x,912,t);b(x,985,u)
    for x,t,u in((190,'ARM','SAFE'),(278,'STEP',''),(518,'HOLD',''),(611,'RATE','')): b(x,1086,t);u and b(x,1165,u);b(x,1270,('RUN','BANK','DELAY','CLOCK')[(190,278,518,611).index(x)]);u and b(x,1346,'STOP')
    for x,r_ in((278,34),(518,34),(611,30)):
        for yy in(1131,1311): [y(x+(r_+8)*math.cos(q),yy-(r_+8)*math.sin(q),str(k),12) for k,q in enumerate(np.radians((205,165,125,55,15,-25)))]
    for x,t,u in((190,'READY','START'),(280,'FAULT','RESET'),(520,'STEP','TEST'),(608,'SYNC','GAIN')): b(x,1474,t);b(x,1556,u)
    return y.al()
def interkom():                                                                       # 800 x 1264; bas-konuş kolu ayrı parçadır
    a=kes('10_interkom',175,415,635,1142,800);a=sil(a,[(180,122,616,154),(280,642,520,672),(512,994,562,1024),(568,960,696,996),(706,1002,730,1030),(712,1048,744,1078)],16)
    m=np.zeros(a.shape[:2],'uint8');[cv2.line(m,p_,q_,255,20) for p_,q_ in(((800,566),(478,834)),((800,718),(698,786)),((684,1084),(800,1146)),((800,226),(664,304)))];a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
    a[1020:1144,184:438]=cv2.GaussianBlur(a[1020:1144,184:438],(0,0),14);y=Yz(a);y(400,138,'CAPE HALCYON SPACE CENTER',31);y(400,657,'SHOP INTERCOM',30);y(312,1043,'HANGAR B',36);y(312,1083,'CALLBOX  B-9',30);y(312,1121,'DOLORES ANSWERS',26)
    for t,x,yy in(('OFF',540,1010),('1',588,978),('2',636,968),('3',684,978),('4',718,1016),('5',730,1063)): y(x,yy,t,26)
    return y.al()
def telkadran(n=420):                                                                 # döner kadran: 1965 harf düzeni; ortasında dahili numara
    s=3;N=n*s;I=Image.new('RGB',(N,N),(26,26,27));d=ImageDraw.Draw(I);c=N/2;P=lambda r,q:(c+r*N*math.cos(q),c-r*N*math.sin(q));w=(226,222,206);da=lambda x,y,r,**k:d.ellipse([x-r*N,y-r*N,x+r*N,y+r*N],**k)
    da(c,c,.485,fill=(40,40,42),outline=(12,12,12),width=4*s);H=('','ABC','DEF','GHI','JKL','MNO','PRS','TUV','WXY','OPERATOR')
    da(c,c,.345,fill=(92,94,94),outline=(150,152,150),width=2*s)
    for i in range(10):
        q=math.radians(62+30*i);x,y=P(.262,q);da(x,y,.056,fill=(20,20,21),outline=(168,170,166),width=2*s);x,y=P(.402,q);d.text((x,y),str((i+1)%10),font=ImageFont.truetype(F6,30*s),fill=w,anchor='mm');x,y=P(.455,q);t=Image.new('L',(150*s,30*s),0);ImageDraw.Draw(t).text((75*s,15*s),H[i],font=ImageFont.truetype(F6,(16 if i<9 else 13)*s),fill=255,anchor='mm');r_=math.degrees(q)-90;r_=r_-180 if 90<(r_%360)<270 else r_;t=t.rotate(r_,expand=True,resample=Image.BICUBIC);I.paste(w,(int(x-t.width/2),int(y-t.height/2)),t)
    da(c,c,.172,fill=(228,218,192),outline=(150,150,146),width=2*s);[d.text((c,c+o*s),t,font=ImageFont.truetype(F6,z*s),fill=(44,42,40),anchor='mm') for o,t,z in((-32,'CAPE HALCYON',20),(-8,'ELECTRICAL SHOP',17),(24,'EXT. 4182',26))];d.line([P(.18,-.28),P(.40,-.42)],fill=(206,208,206),width=11*s)
    return np.asarray(I.resize((n,n),Image.LANCZOS))[:,:,::-1].copy()
ANAHTAR=((135,137,294,26),(173,130,308,28),(218,114,318,34),(270,104,331,38),(323,95,340,42),(383,86,350,46),(443,76,360,50),(507,67,370,56),(574,53,384,60),(645,45,395,66),(722,32,408,76))      # y, sol uç, sağ uç, baş
CIZ=[[(388,108),(430,108),(455,104),(490,104),(515,118),(545,118),(552,135),(545,150),(515,152),(494,164),(496,300),(499,560),(490,571),(455,570),(448,558),(452,380),(455,164),(430,158),(390,160)],
 [(628,180),(648,205),(658,245),(655,290),(668,330),(681,400),(683,460),(676,515),(662,527),(656,515),(660,470),(655,410),(640,350),(628,318),(614,350),(600,410),(597,470),(600,515),(590,527),(577,515),(573,460),(576,400),(592,330),(608,290),(602,245),(612,205)],
 [(1036,262),(1045,247),(1060,241),(1076,247),(1085,262),(1083,300),(1080,500),(1090,530),(1112,550),(1110,590),(1086,612),(1080,640),(1066,600),(1042,600),(1052,652),(1030,640),(1008,600),(1010,575),(1030,540),(1040,510),(1040,300)],
 [(1155,125),(1175,125),(1180,140),(1250,140),(1285,150),(1305,185),(1313,240),(1313,680),(1270,672),(1230,690),(1195,705),(1165,715),(1152,690),(1158,600),(1155,575),(1160,550),(1162,200),(1155,185)]]
DELIK=[[(1180,170),(1250,170),(1272,185),(1282,230),(1284,545),(1270,556),(1180,556)],[(1174,602),(1200,593),(1270,590),(1262,620),(1240,640),(1200,645),(1174,660)]]
def alet():                                                                           # alet panosu (07): tahta, resim, her aletin çevre çizgisi. Kare: 1370 x 844 = 1,694 x 1,044 m
    b=cv2.imread(AS+'07_alet_panosu.jpg')[500:922,153:838];b=cv2.resize(b,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);b=cv2.addWeighted(b,1.3,cv2.GaussianBlur(b,(0,0),1.6),-.3,0);H,W=b.shape[:2]
    L=cv2.GaussianBlur(cv2.cvtColor(b,cv2.COLOR_BGR2LAB).astype('f'),(0,0),1.);M=np.zeros((H,W),'uint8');C=[];gri=(np.hypot(L[...,1]-128,L[...,2]-128)<10).astype('uint8');gri=cv2.morphologyEx(cv2.morphologyEx(gri,cv2.MORPH_OPEN,np.ones((3,3),'uint8')),cv2.MORPH_CLOSE,np.ones((5,5),'uint8'))
    for y,x0,x1,h in ANAHTAR:
        m=np.zeros((H,W),'uint8');r_=int(h*.56);[cv2.circle(m,(x,y),r_,1,-1) for x in(x0+r_-1,x1-r_+1)];m&=gri;cv2.rectangle(m,(x0+r_+int(h*.25),y-int(h*.20)),(x1-r_-int(h*.25),y+int(h*.20)),1,-1);M|=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),'uint8'))
    for P in CIZ: cv2.fillPoly(M,[np.int32(P)],1)
    for P in DELIK: cv2.fillPoly(M,[np.int32(P)],0)
    cv2.circle(M,(1060,264),14,0,-1)
    for x0,y0,x1,a0,a1,y1 in((740,104,782,756,767,372),(803,125,838,819,829,368),(863,90,908,881,892,408),(929,90,974,946,956,432)): cv2.fillPoly(M,[np.int32([(x0,y0+10),(x0+8,y0),(x1-8,y0),(x1,y0+10),(x1,196),(x1-5,214),(x1-2,240),(a1,242),(a1,y1),(a0,y1),(a0,242),(x0+2,240),(x0+5,214),(x0,196)])],1)
    cv2.ellipse(M,(846,592),(87,108),0,0,360,1,20);[cv2.line(M,p_,q_,1,w_) for p_,q_,w_ in(((757,620),(750,785),16),((768,640),(787,786),17),((925,640),(897,786),17),((936,620),(937,790),19))]
    ks,hy=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for i,c in enumerate(ks):
        if hy[0][i][3]>=0 or cv2.contourArea(c)<300: continue
        L_=[cv2.approxPolyDP(c,1.3,True)[:,0]];j=hy[0][i][2]
        while j>=0:
            if cv2.contourArea(ks[j])>160: L_.append(cv2.approxPolyDP(ks[j],1.6,True)[:,0])
            j=hy[0][j][0]
        C.append(L_)
    t=sil(b,[(1020,20,1340,94)],14);y=Yz(t);y(1180,40,'CAPE HALCYON - SHOP B-9',26,(232,226,214));y(1180,74,'1966.  PUT IT BACK.',24,(232,226,214));t=y.al()
    dl=cv2.dilate(M,np.ones((9,9),'uint8'));gol=cv2.GaussianBlur(cv2.inpaint(cv2.resize(t,(W//2,H//2)),cv2.resize(dl,(W//2,H//2),interpolation=cv2.INTER_NEAREST),3,cv2.INPAINT_TELEA),(0,0),2);tah=np.where(dl[...,None]>0,(cv2.resize(gol,(W,H))*.62).astype('uint8'),t)
    s_=cv2.inpaint(b,cv2.dilate(1-M,np.ones((3,3),'uint8'))&cv2.dilate(M,np.ones((9,9),'uint8')),4,cv2.INPAINT_TELEA);res=np.where(cv2.dilate(M,np.ones((5,5),'uint8'))[...,None]>0,s_,b);return tah,res,C
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:
        t,r,C=alet();q=t.copy();[cv2.polylines(q,[c],True,(0,255,0) if j==0 else (0,0,255),1) for L in C for j,c in enumerate(L)];print(len(C),sum(len(c) for L in C for c in L));f=lambda i,H=1000:cv2.resize(i,(int(i.shape[1]*H/i.shape[0]),H),interpolation=cv2.INTER_AREA)
        cv2.imwrite('/tmp/x/el_doku2.jpg',np.vstack([np.hstack([f(role()),f(interkom()),f(telkadran())]),]));cv2.imwrite('/tmp/x/el_alet.jpg',q);sys.exit()
    a,b,c=osilo(),olcu(),dolap();H=1356;f=lambda i:cv2.resize(i,(int(i.shape[1]*H/i.shape[0]),H),interpolation=cv2.INTER_AREA);cv2.imwrite('/tmp/x/el_doku.jpg',np.hstack([f(a),f(b),f(c)]))
