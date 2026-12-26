# KURTARMA HELİKOPTERİ (sahibin dört yön paftası, Paketler_2612/arac_kiti/02): gövde, iki palli rotor ve dengeleme çubuğu, kuyruk rotoru -> Paket/Hava/SM_HV_Huey{,Rotor,Kuyruk}.fbx + T_HV_Huey.png
# Gerçek ölçü: gövde 12,77 m, rotor 14,63 m, kuyruk rotoru 2,59 m, gövde eni 2,6 m. Pafta gövde boyuna göre ölçeklendi (69,2 piksel = 1 m); paftadaki direk fazla uzun, gerçek yüksekliğe indirildi. x=0 rotor ekseni, z=0 yer.
import sys;sys.argv=['x','hic']
s_=open('/home/claude/aether9/Tools/a9_hv_ucak.py',encoding='utf-8').read();exec(s_[:s_.index("def avci()")])
I=cv2.imread(R_+'Paketler_2612/arac_kiti/asil/02_huey.jpg');s=Is('Huey',4096,2048);ortak(s);s.renk('turuncu',(196,74,40),120);s.renk('sari',(206,168,58),120);s.renk('kirmizi',(170,44,32),120);s.renk('pal',(62,63,62),190);s.renk('alum',(158,160,160),90)
def ort(x0,y0,x1,y1,k=3):                                                    # yazıyı kenarların boyasıyla doldur
    t=I[y0:y1,x0:x1].astype('f');a=np.linspace(0,1,x1-x0)[None,:,None];r=cv2.GaussianBlur(t[:,:k].mean(1,keepdims=True),(1,5),0)*(1-a)+cv2.GaussianBlur(t[:,-k:].mean(1,keepdims=True),(1,5),0)*a;I[y0:y1,x0:x1]=(r+cv2.GaussianBlur(rg.normal(0,1,t.shape[:2]).astype('f'),(0,0),1.6)[...,None]*8).clip(0,255)
ort(1054,630,1137,672);ort(1350,546,1404,584,4);ort(1257,608,1302,634);ort(925,608,972,632);ort(946,650,966,680)
def cam(P,k=.30):
    m=np.zeros(I.shape[:2],'uint8');cv2.fillPoly(m,[np.int32(P)],255);m=cv2.GaussianBlur(m,(0,0),.8)[...,None]/255.*np.clip((I.astype('f').mean(2,keepdims=True)-95)/60,0,1);I[:]=(I*(1-m)+(I*np.float32((.34,.30,.27))*k/.30)*m).clip(0,255)
cam([(622,655),(650,600),(679,597),(680,656)]);cam([(721,606),(745,606),(745,652),(721,652)]);cam([(774,609),(824,609),(824,655),(774,655)]);cam([(590,632),(632,585),(638,590),(602,650)])
t=I[496:660,1290:1428];h=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);m=cv2.dilate(((h[...,1]<46)&(h[...,2]>140)).astype('uint8'),np.ones((5,5),'uint8'));m[60:,:75]=0;I[496:660,1290:1428]=cv2.inpaint(t,m,5,cv2.INPAINT_TELEA)      # kuyruğun ardındaki stüdyo zemini
x0,y0,x1,y1=528,496,1428,760;s.koy('yan',cv2.resize(I[y0:y1,x0:x1],None,fx=3.2,fy=3.2,interpolation=cv2.INTER_CUBIC),0,0,95);fx0,fy0,fx1,fy1=160,555,408,745;s.koy('on',cv2.resize(I[fy0:fy1,fx0:fx1],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),2900,0,60)
M=69.2;X=lambda a:(843-a)/M;Z=lambda b:(785-b)/M
G=[(534,668,670,.004,2),(536,664,674,.05,2),(542,652,698,.42,2.1),(556,640,711,.74,2.2),(576,630,719,.98,2.4),(600,607,723,1.12,2.7),(620,585,726,1.21,3),(640,567,729,1.26,3.2),(670,566,734,1.29,3.6),(720,568,738,1.30,3.8),(800,571,739,1.30,3.8),(870,577,738,1.30,3.8),(910,583,735,1.28,3.6),(950,590,729,1.18,3.2),(990,598,720,.98,2.8),(1020,602,708,.76,2.5),(1042,604,698,.60,2.3),(1100,603,687,.50,2.2),(1180,601,671,.40,2.2),(1240,599,655,.32,2.2),(1300,598,641,.25,2.2),(1345,600,633,.17,2.2),(1378,606,622,.08,2),(1384,612,616,.01,2)]
gx=[g[0] for g in G];us_=lambda a:float(np.interp(a,gx,[g[1] for g in G]));al=lambda a:float(np.interp(a,gx,[g[2] for g in G]))
def yu(p,t=None,b=None):
    a=843-p[0]*M;u_,l_=(t if t else us_(a)),(b if b else al(a));return s.u('yan',(a-x0)/(x1-x0),(min(max(785-p[2]*M,u_+min(4,(l_-u_)*.2)),l_-min(4,(l_-u_)*.2))-y0)/(y1-y0))
def uv(P,N):
    if N[0]>.50 and P[0][0]>X(650): return [s.u('on',(283-p[1]*88.5-fx0)/(fx1-fx0),(min(max(785-p[2]*M,566),733)-fy0)/(fy1-fy0)) for p in P]
    return [yu(p) for p in P]
R=lambda ad:(lambda P,N:[s.u(ad,.5,.5)]*len(P))
s.govde([(X(a),Z(b),Z(c),d,e) for a,b,c,d,e in G],uv,uc=(0,0),n=32)
C=[(774,566,572,.06),(784,558,590,.26),(805,548,600,.44),(835,543.5,605,.52),(880,543,608,.55),(950,545,612,.55),(1000,550,616,.50),(1022,556,614,.42)];cx=[c[0] for c in C]
s.govde([(X(a),Z(b),Z(c),d,2.6) for a,b,c,d in C],lambda P,N:[yu(p,float(np.interp(843-p[0]*M,cx,[c[1] for c in C])),598) for p in P],uc=(0,0),n=24)      # motor kaportası
s.govde([(X(1016),Z(552),Z(596),.31),(X(1036),Z(556),Z(594),.27)],R('is'),uc=(0,0),n=20,us=2);s.govde([(X(1036),Z(556),Z(594),.27),(X(1008),Z(560),Z(590),.21)],R('koyu'),uc=(0,1),n=20,us=2)      # türbin çıkışı
fi=lambda P,N:[s.u('yan',(843-p[0]*M-x0)/(x1-x0),(785-p[2]*M-y0)/(y1-y0)) for p in P]
s.kanat([((X(1306),0,Z(600)),(X(1394),0,Z(607)),.20),((X(1340),0,Z(562)),(X(1405),0,Z(585)),.17),((X(1384),0,Z(516)),(X(1412),0,Z(542)),.13),((X(1393),0,Z(510)),(X(1408),0,Z(528)),.08)],fi,eks='y')
for g in(1,-1):
    s.kanat([((X(1196),g*.30,Z(637)),(X(1256),g*.30,Z(637)),.09),((X(1200),g*1.42,Z(637)),(X(1254),g*1.42,Z(637)),.06)],R('turuncu'))
    y=g*1.27;s.boru([(X(616),y,Z(754)),(X(632),y,Z(764)),(X(655),y,Z(776)),(X(690),y,.05),(X(936),y,.05)],.052,'alum',10)
    for a in(706,897): s.boru([(X(a),g*.35,Z(737)),(X(a),g*.75,Z(742)),(X(a),g*1.08,Z(757)),(X(a),y,Z(779))],[.055,.055,.05,.045],'alum',9)
    s.boru([(X(690),g*1.02,.62),(X(800),g*1.30,.60)],.018,'celik',6)
    for a in(608,): s.boru([(X(a),g*.10,Z(727)),(X(578),g*.10,Z(748))],[.035,.012],'koyu',6)
s.boru([(X(1360),0,Z(630)),(X(1412),0,Z(640)),(X(1418),0,Z(636))],.02,'turuncu',7);s.boru([(X(712),0,Z(566)),(X(700),0,Z(528)),(X(775),0,Z(519))],[.03,.022,.008],'koyu',6);s.boru([(X(1004),0,Z(551)),(X(1004),0,Z(541))],.05,'kirmizi',9)
s.kanat([((X(655),0,Z(566)),(X(682),0,Z(566)),.05),((X(660),0,Z(537)),(X(675),0,Z(537)),.02)],R('koyu'),eks='y');s.boru([(0,0,Z(548)),(0,0,Z(520)),(0,0,4.10)],[.17,.09,.075],'celik',12);s.boru([(X(1404),0,Z(508)),(X(1404),.32,Z(508))],.06,'celik',9);s.boru([(X(1402),0,Z(512)),(X(1420),0,Z(420))],[.012,.004],'celik',5)
for g in(1,-1): s.boru([(.12,g*.16,Z(540)),(.12,g*.20,4.02)],.017,'celik',6)
t=cv2.resize(I[634:663,1062:1168],(860,120),interpolation=cv2.INTER_CUBIC).astype('f');A=np.float32(yazi('CAPE HALCYON',860,120,9,ol=2.4))[...,None]/255.;s.koy('ad',t*(1-.80*A)+0*A,2900,900,95);t=I[600:601,1375:1376].astype('f')*0+np.float32((206,210,212));A=np.float32(yazi('204',300,150,13,ol=3.6))[...,None]/255.;s.koy('no',t*(1-.85*A),3780,900,95)
yan=lambda x:float(np.interp(843-x*M,gx,[g[3] for g in G]))
for g in(1,-1):
    P=[(X(1062),g*(yan(X(1062))+.012),Z(663)),(X(1168),g*(yan(X(1168))+.012),Z(663)),(X(1168),g*(yan(X(1168))+.012),Z(634)),(X(1062),g*(yan(X(1062))+.012),Z(634))];P=[P[1],P[0],P[3],P[2]] if g<0 else P;s.d(P if g<0 else P,'ad')
    P=[(X(1354),g*.105,Z(580)),(X(1396),g*.105,Z(580)),(X(1396),g*.105,Z(552)),(X(1354),g*.105,Z(552))];P=[P[1],P[0],P[3],P[2]] if g<0 else P;s.d(P,'no')
s.yaz('SM_HV_Huey')
# ana rotor: iki pal, göbek, dik dengeleme çubuğu (z=0 göbek)
for g in(1,-1):
    W=[(.95,.0,.12),(2.6,.02,.085),(4.8,.09,.07),(7.05,.20,.06)];s.kanat([((g*.17*1.0,g*y,z),(-g*.36,g*y,z),t) for y,z,t in W],R('pal'));s.kanat([((g*.17,g*7.05,.20),(-g*.36,g*7.05,.20),.062),((g*.17,g*7.315,.215),(-g*.36,g*7.315,.215),.05)],R('sari'))
    s.boru([(0,0,0),(0,g*.55,0),(0,g*1.15,0)],[.13,.10,.07],'celik',10);s.boru([(0,0,.22),(g*1.38,0,.22)],.022,'celik',7);s.boru([(g*1.32,0,.22),(g*1.42,0,.22)],.055,'celik',9)
s.boru([(0,0,-.35),(0,0,.32)],[.11,.09],'celik',12);s.yaz('SM_HV_HueyRotor',False)
for g in(1,-1):
    for a,b,c in((.10,.62,'pal'),(.62,.92,'pal'),(.92,1.05,'kirmizi'),(1.05,1.17,'beyaz'),(1.17,1.295,'kirmizi')): s.kanat([((g*.07,0,g*a),(-g*.14,0,g*a),.03),((g*.07,0,g*b),(-g*.14,0,g*b),.026)],R(c),eks='y')
s.boru([(0,-.12,0),(0,.10,0)],.07,'celik',10);s.yaz('SM_HV_HueyKuyruk',False)
