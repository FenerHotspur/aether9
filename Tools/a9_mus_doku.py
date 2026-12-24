# Mars yerleşimi: sahibin resimlerinden yüz dokuları (2048 atlas). python3 Tools/a9_mus_doku.py ; NASA işaretleri dışarıda bırakılır ya da silinir.
import cv2,numpy as np,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/';R=P+'Paketler_2412/'
D={}
for k,f in dict(HAB='mars/11_Habitats/mars_modular_habitat_unit',TUN='mars3/mars_pressurized_tunnel_kit',GRN='mars3/mars_greenhouse_dome_unit',ISR='mars3/mars_isru_oxygen_plant',KIL='mars3/mars_kilopower_nuclear_unit',KUL='mars3/mars_comms_tower_dish',PAD='mars3/mars_landing_pad_sintered',LAN='mars/09_Spacecraft/mars_crew_lander_ascent',ROV='mars/10_Rovers/mars_crewed_pressurized_rover',SON='mars/12_Science/mars_science_drill_sensor_station').items():
    i=cv2.imread(R+f+'.png',-1);a=i[...,3:]/255.;m=(i[...,3]<250).astype(np.uint8);D[k]=cv2.inpaint(i[...,:3],cv2.dilate(m,np.ones((3,3)))*(cv2.dilate((i[...,3]>5).astype(np.uint8),np.ones((41,41)))),3,cv2.INPAINT_TELEA) if k in('ISR',) else (i[...,:3]*a+np.array([120,122,125])*(1-a)).astype(np.uint8)
T=np.full((2048,2048,3),(150,156,160),np.uint8);AD={}
def koy(ad,k,q,s,x,y,w,h,ton=1.):                       # q: s ölçekli gösterimdeki dörtgen
    o=cv2.warpPerspective(D[k],cv2.getPerspectiveTransform(np.float32(q)*s,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);T[y:y+h,x:x+w]=np.clip(o*ton,0,255);AD[ad]=(x,y,w,h)
A=1.459;o=lambda q,x,y:[(a-x,b-y) for a,b in q]
dk=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
koy('PISTA','PAD',dk(168,58,793,420),1.4,0,0,768,768)
koy('DERI1','TUN',o([(1200,152),(1375,122),(1385,325),(1208,372)],921,0),A,772,0,512,512)
koy('DERI2','TUN',o([(1522,100),(1680,80),(1688,280),(1530,322)],921,0),A,1288,0,400,512)
koy('KORUK','TUN',o([(1398,112),(1502,95),(1508,322),(1408,350)],921,0),A,1692,0,256,512)
koy('KAPAK','HAB',[(202,172),(316,158),(320,360),(206,366)],A,772,516,384,384)
koy('GUNES','HAB',[(562,142),(700,107),(866,168),(780,204)],A,1160,516,384,256)
koy('CANTA','HAB',[(380,170),(538,128),(546,232),(418,268)],A,1548,516,384,256)
koy('IZGARA','HAB',[(436,288),(526,260),(530,312),(440,338)],A,1160,776,256,160)
koy('ALTIN','HAB',[(570,234),(636,214),(638,266),(574,282)],A,1420,776,256,200)
koy('BITKI','GRN',o([(540,965),(640,948),(648,1040),(545,1062)],0,672),A,0,772,384,320)
koy('BEYAZ','GRN',o([(392,772),(455,764),(458,806),(375,808)],0,672),A,388,772,380,300)
koy('KUYE','ISR',o([(1240,898),(1326,886),(1328,985),(1234,985)],921,672),A,772,904,300,300)
koy('LEVHA','ISR',o([(1299,1021),(1424,1001),(1427,1036),(1301,1058)],921,672),A,0,1096,384,110)
koy('KULE','ISR',o([(1396,800),(1472,800),(1473,918),(1397,914)],921,672),A,1076,904,220,340)
koy('REAKTOR','KIL',o([(384,1612),(540,1612),(536,1700),(386,1700)],0,1344),A,1300,980,512,280)
koy('MOTOR','KIL',o([(400,1512),(530,1512),(532,1592),(396,1592)],0,1344),A,1680,776,300,200)
koy('KANAT','KIL',o([(560,1402),(668,1402),(650,1458),(525,1462)],0,1344),A,388,1076,380,200)
koy('KUTU','KUL',o([(1403,1671),(1445,1666),(1446,1718),(1405,1723)],921,1344),A,0,1210,200,260)
koy('BETON','PAD',[(505,438),(690,418),(712,468),(505,492)],1.4,204,1280,512,220)
koy('GOVDE','LAN',o([(1312,212),(1520,212),(1520,300),(1312,300)],960,0),1.4,720,1250,560,256)
koy('KONI','LAN',o([(1396,42),(1462,42),(1526,200),(1314,200)],960,0),1.4,1284,1264,400,400)
koy('YANIK','LAN',o([(1336,318),(1552,318),(1548,398),(1338,398)],960,0),1.4,1688,1264,356,200)
koy('YAN','ROV',o([(224,852),(516,884),(516,1004),(228,946)],0,700),1.4,0,1510,640,280)
koy('CAM','ROV',o([(562,872),(712,858),(728,985),(608,1035)],0,700),1.4,644,1510,384,320)
koy('JANT','ROV',o(dk(422,1082,540,1206),0,700),1.4,1032,1668,256,256)
koy('LASTIK','ROV',o([(512,1070),(546,1084),(548,1178),(520,1196)],0,700),1.4,1292,1668,160,256)
koy('TUP','SON',o([(1396,960),(1460,955),(1462,1062),(1398,1070)],960,700),1.4,1456,1668,256,256)
koy('PANEL2','SON',o([(1538,986),(1576,967),(1634,1029),(1601,1052)],960,700),1.4,1716,1668,300,220)
h=cv2.imread(R+'mars_genisleme2/Drone_Environments/Drone_Landing_Pad_Decal_512.png',-1);h=cv2.resize(h,(148,148),interpolation=cv2.INTER_AREA);a=h[...,3:]/255. if h.shape[2]==4 else (h.max(2,keepdims=True)>40).astype(float);T[1512:1660,1034:1182]=(h[...,:3]*a+np.array([60,62,66])*(1-a));AD['HEDEF']=(1034,1512,148,148)
rg=np.random.default_rng(6);PL=((206,212,214),(150,154,156),(58,60,62),(40,130,190),(46,92,150),(30,30,32),(60,165,225),(66,104,158))      # beyaz, çelik, koyu, altın, bakır, siyah, sarı, pas
for i,c in enumerate(PL):
    n=cv2.GaussianBlur(rg.normal(0,1,(96,256)).astype(np.float32),(0,0),5);n/=n.std();q=np.float32(c)*(1+.05*n[...,None]);T[1950:2046,i*256:(i+1)*256]=np.clip(q,0,255)
cv2.imwrite(P+'Mars/Doku/T_MU_Us.png',T);cv2.imwrite('/tmp/mu.jpg',cv2.resize(T,(1400,1400),interpolation=cv2.INTER_AREA));open(os.path.dirname(os.path.abspath(__file__))+'/a9_mus_yer.py','w').write('# Tools/a9_mus_doku.py üretir: atlas yerleri\nYER='+repr(AD)+'\n')
