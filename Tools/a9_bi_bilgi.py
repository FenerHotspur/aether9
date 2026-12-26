# BİLGİSAYAR ODASI: kontrol binası. Sahibin 26 Aralık akşam paftaları (Paketler_2612/mimari_kiti 01-03, 06, 10-14) -> Paket/Bilgisayar/T_BI_Esya.png + /tmp/t/bi.blend
#   python3 Tools/a9_bi_bilgi.py;  python3 Tools/a9_oda_pisir.py bi pisir     Oda 8,0 x 5,2 x 3,05 m; sıfır ortası. Yangın kapısı -X duvarında, y = +1,45.
# Araçlar elektrik atölyesinden (a9_el_atolye.py) alınır; duvar, zemin, kapı, lamba, bant dolabı, evrak dolabı, saat, şalter ve sinyal üreteci paftanın kendisidir. Dönen makaralar ayrı parçadır (SM_BI_Makara*).
import re as re_
R0='/home/claude/aether9/';MK=R0+'Kaynak_Varliklar/Paketler_2612/mimari_kiti/asil/'
ATLA={'osilo','osilo_yan','osilo_arka','olcu','olcu_arka','dolap','dolap_yan','su_yesil','paspas','fildisi','beton2_','vinil','delikli','role','interkom','kol_','tahta','aletler','tup','tup_ad','hortum','etiket','sema'}
S0=open(R0+'Tools/a9_el_atolye.py',encoding='utf-8').read()
S0=S0.replace("'Paket/Elektrik/'","'Paket/Bilgisayar/'").replace('"Paket/Elektrik/"','"Paket/Bilgisayar/"').replace('T_EL_Esya','T_BI_Esya').replace("HX,HY,ZT=4.2,2.8,3.0","HX,HY,ZT=4.0,2.6,3.05").replace("def ek(ad,t,p=120): ","def ek(ad,t,p=120):\n    if ad in ATLA: return\n    ").replace("'su_yesil'","'kursuni'").replace('ELECTRICAL MAINTENANCE   RACK E-2','DATA PROCESSING   TAPES, FULL')
BOL_=dict(a=S0.index('# ---- dizme'),b=S0.index('# ================================================ kabuk'),c=S0.index('# ================================================ parçalar'),d=S0.index('# ================================================ yerleşim'))
exec(S0[:BOL_['a']])
oku=lambda n:cv2.imread(MK+n+'.jpg')
def duz(I,k,w,h): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
D=oku('01_cmu_duvar');cm=duz(D,[(126,241),(853,284),(853,868),(126,921)],1100,825).astype('f');dus=cv2.GaussianBlur(cm.mean(2),(0,0),90)[...,None];cm=cm/dus*dus.mean()*1.02;ek('cmu',cm,205);ek('supur',duz(D,[(129,926),(857,871),(857,897),(129,958)],900,40),120)
Z=oku('06_vct_zemin');z_=cv2.resize(Z[125:1325,96:1286],(880,880),interpolation=cv2.INTER_AREA).astype('f');dz=cv2.GaussianBlur(z_.mean(2),(0,0),120)[...,None];z_=z_/dz*dz.mean();ek('vct',z_*.92,112)
P_=oku('02_yangin_kapisi');kp=cv2.resize(P_[180:1326,1176:1678],(502,1146)).copy();kp[:]=P_[180:1326,176:678];ar=P_[180:1326,1184:1664];ar=cv2.resize(ar,(502,1146));kp[812:,:290]=ar[812:,:290];ek('kapi_a',np.hstack([ar[:,:290],np.vstack([ar[:812,290:],cv2.resize(ar[700:812,290:],(212,334))])]),140);ek('sove',P_[182:1320,146:172],140)
B=oku('10_bant_dolabi');ek('bant',cv2.resize(B[147:1001,188:602],(600,1238),interpolation=cv2.INTER_CUBIC),120);ek('bant_y',B[147:1001,790:1142],130)
E_=oku('11_evrak_dolabi');ek('evrak',cv2.resize(E_[194:1101,178:470],(360,1118),interpolation=cv2.INTER_CUBIC),135);ek('evrak_y',cv2.resize(E_[194:1101,679:1141],(400,785)),135)
Sa=oku('13_salter');ek('salter',Sa[230:990,162:550],140);ek('salter_y',Sa[238:982,834:1036],140);ek('kol_k',Sa[352:452,716:800],110)
G_s=oku('14_sinyal_ureteci');ek('sinyal',cv2.resize(G_s[354:748,114:710],(760,502),interpolation=cv2.INTER_CUBIC),150);ek('sinyal_y',G_s[354:748,848:1208],150)
La=oku('03_floresan');ek('lamba_y',La[822:890,1752:2456],120);ek('lamba_b',np.float32(La[1100:1250,1160:1200].mean((0,1)))[None,None]*np.ones((60,60,1),'f'),130)
def saat_(I):
    d=I.d;d.ellipse([4,4,395,395],fill=(146,148,148));d.ellipse([16,16,383,383],fill=(96,98,98));d.ellipse([30,30,369,369],fill=(226,218,192))
    for i in range(60): t=i*math.pi/30;r1=126 if i%5==0 else 150;d.line([(200+r1*math.sin(t),200-r1*math.cos(t)),(200+160*math.sin(t),200-160*math.cos(t))],fill=(34,34,34),width=9 if i%5==0 else 3)
yazili('saatb',400,400,(214,216,214),saat_,70)
yazili('levha',620,150,(34,36,36),lambda I:(I(310,46,'COMPUTER ROOM',60,(226,224,212)),I(310,108,'NO COFFEE.  THE TAPES CAN SMELL IT.',28,(206,170,90))),120)
yazili('kural',300,400,(232,228,210),lambda I:([I(150,40+38*i,t,z_k,(34,36,38)) for i,(t,z_k) in enumerate((('TAPE LIBRARY',34),('ONE TAPE OUT',24),('ONE TAPE IN',24),('SIGN THE BOOK',24),('',20),('IF A REEL STOPS',24),('CALL MARGARET',24),('IF MARGARET STOPS',22),('CALL EVERYONE',24)))]),205)
# tavan: 60 cm'lik delikli ses levhası (1960'ların bilgisayar odası); masa kiti: sahibin Batch23 paftaları
tv=np.full((400,400,3),(206,212,214),'f');rt=np.random.default_rng(4);tv+=cv2.GaussianBlur(rt.normal(0,9,(400,400,1)).astype('f'),(0,0),30)[...,None]*3
for y in range(14,400,13):
    for x in range(14,400,13): cv2.circle(tv,(x,y),2,(150,154,156),-1,cv2.LINE_AA)
for k in(0,200,398): tv[max(k-2,0):k+2]*=.72;tv[:,max(k-2,0):k+2]*=.72
ek('tavan_',tv,215)
MS=R0+'Kaynak_Varliklar/Paketler_2612/masa_kiti/asil/';M1=cv2.imread(MS+'01_kupa_termos_kulluk.jpg');M2=cv2.imread(MS+'02_defter_pano_kronometre.jpg')
ek('termos',M1[560:840,775:835],120);ek('kapak',np.repeat(M1[350:440,800:801],100,1),80);ek('kupa',M1[380:560,220:370],70);ek('kupa_ic',cv2.resize(M1[700:930,186:416],(150,150)),70);ek('bakalit',M1[850:890,2110:2370],90);ek('kulluk_t',cv2.resize(M1[338:640,2094:2396],(220,220)),90)
ek('pano',cv2.resize(M2[280:884,750:1164],(300,438),interpolation=cv2.INTER_AREA),110);ek('defter',cv2.resize(M2[678:1008,114:598],(340,232),interpolation=cv2.INTER_AREA),200);ek('krono',cv2.resize(M2[492:694,1282:1484],(180,180)),70)
exec(S0[BOL_['a']:BOL_['b']]);cv2.imwrite(K+'T_BI_Esya.png',A)
exec(S0[S0.index('exec(h0[h0.index('):S0.index('# ================================================ kabuk')])
# ================================================ kabuk
KY=1.45;YER={}
def yzc(o,u,v,ad,U=((0,1),(1,1),(1,0),(0,0))): o,u,v=(np.array(k_,float) for k_ in(o,u,v));q([tuple(o),tuple(o+u),tuple(o+u+v),tuple(o+v)],[bol(ad,*t) for t in U])
def duvar(o,u,L,z0=0.,z1=ZT,ofs=0.):                                             # 4 m'lik gerçek duvar; her ikinci parça ters döner
    o=np.array(o,float);u=np.array(u,float);x=0.
    while x<L-1e-6:
        g=ofs+x;m=int(g//4);d=min(4-(g-4*m),L-x);a=(g-4*m)/4;b=a+d/4;a,b=(a,b) if m%2==0 else (1-a,1-b);v0,v1=1-(z0/3.05),1-(z1/3.05);yzc(o+u*x+(0,0,z0),u*d,(0,0,z1-z0),'cmu',((a,v0),(b,v0),(b,v1),(a,v1)));x+=d
duvar((-HX,-HY,0),(1,0,0),2*HX);duvar((HX,HY,0),(-1,0,0),2*HX,ofs=1.);duvar((HX,-HY,0),(0,1,0),2*HY,ofs=2.);duvar((-HX,HY,0),(0,-1,0),HY-KY-.5,ofs=3.);duvar((-HX,KY-.5,0),(0,-1,0),HY+KY-.5,ofs=1.);duvar((-HX,KY+.5,0),(0,-1,0),1.,2.12,ZT,ofs=2.)
for i in range(5):                                                                    # zemin: 1,83 m'lik parça, her biri başka yöne dönük
    for j in range(3):
        x0,y0=-HX+1.83*i,-HY+1.83*j;w,h=min(1.83,HX-x0),min(1.83,HY-y0);R4=[((0,h/1.83),(w/1.83,h/1.83),(w/1.83,0),(0,0)),((1,1-h/1.83),(1-w/1.83,1-h/1.83),(1-w/1.83,1),(1,1))][(i+j)%2];yzc((x0,y0,0),(w,0,0),(0,h,0),'vct',R4)
izgara('tavan_',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,1.4)
for o,u,L in(((-HX,-HY+.012,0),(1,0,0),2*HX),((HX,HY-.012,0),(-1,0,0),2*HX),((HX-.012,-HY,0),(0,1,0),2*HY),((-HX+.012,KY-.56,0),(0,-1,0),HY+KY-.56),((-HX+.012,HY,0),(0,-1,0),HY-KY-.56)):
    x=0.
    while x<L-1e-6: d=min(4.,L-x);yzc(np.array(o,float)+np.array(u,float)*x,np.array(u,float)*d,(0,0,.10),'supur',((0,1),(d/4,1),(d/4,0),(0,0)));x+=d
# yangın kapısı: arka yüzü içeride (itme çubuğu, yukarıda kapatma kolu)
yzc((-HX+.012,KY-.44,0),(0,.88,0),(0,0,2.06),'kapi_a');[ku((-HX+.02,KY+s*.47,1.05),(.12,.06,2.12),'kursuni') for s in(-1,1)];ku((-HX+.02,KY,2.09),(.12,1.0,.06),'kursuni');ku((-HX+.055,KY+.02,.96),(.045,.74,.055),'alu');[ku((-HX+.03,KY+s*.36,.96),(.07,.06,.13),'alu') for s in(-1,)];ku((-HX+.05,KY-.22,1.88),(.05,.20,.055),'gri');boru([(-HX+.08,KY-.22,1.92),(-HX+.10,KY+.10,1.95),(-HX+.04,KY-.12,2.04)],.009,'alu',5)
ku((-HX+.012,KY,2.36),(.02,.80,.20),'siyah');yzc((-HX+.024,KY-.38,2.27),(0,.76,0),(0,0,.18),'levha')
exec(S0[BOL_['c']:BOL_['d']])
# ================================================ paftadan parçalar; yüzleri -Y
def bant():
    W,D,H,f=.76,.66,1.568,.095;yuz('bant',W,H,0,f);[q([(s*W/2,a,f),(s*W/2,b,f),(s*W/2,b,f+H),(s*W/2,a,f+H)],[bol('bant_y',*t) for t in((0,1),(1,1),(1,0),(0,0))]) for s,a,b in((1,0,D),(-1,D,0))];ku((0,D/2,f+H/2),(W-.004,D-.004,H-.002),'fildisi_')
    sc_=W/414.;fx=lambda x:(x-395)*sc_;fz=lambda y:f+(1001-y)*sc_
    ku((fx(562),-.030,fz(353)),(.016,.012,.12),'alu');[ku((fx(562),-.015,fz(y)),(.012,.03,.014),'alu') for y in(322,384)];[ku((fx(214),-.008,fz(y)),(.045,.016,.062),'alu') for y in(232,476)]
    [ku((s*(W/2-.02),-.006,f+H/2),(.040,.012,H),'fildisi_') for s in()];[tor((s*.30-.014,y,.045),(1,0,0),[(0,.012),(0,.045),(.028,.045),(.028,.012)],'siyah',14) for s in(-1,1) for y in(.08,D-.08)];[ku((s*.30,y,.088),(.05,.06,.016),'celik') for s in(-1,1) for y in(.08,D-.08)]
def evrak(acik=-1):
    W,D,H=.38,.64,1.19;yuz('evrak',W,H,0,0);[q([(s*W/2,a,0),(s*W/2,b,0),(s*W/2,b,H),(s*W/2,a,H)],[bol('evrak_y',*t) for t in U]) for s,a,b,U in((1,0,D,((0,1),(1,1),(1,0),(0,0))),(-1,D,0,((1,1),(0,1),(0,0),(1,0))))];yzc((-W/2,0,H),(W,0,0),(0,D,0),'evrak_y',((.1,.6),(.6,.6),(.6,.3),(.1,.3)));ku((0,D/2,H/2),(W-.004,D-.004,H-.004),'kursuni')
    sc_=W/292.;fz=lambda y:(1101-y)*sc_
    for y in(351,558,763,970): boru([(-.062,0,fz(y)),(-.058,-.030,fz(y)),(.058,-.030,fz(y)),(.062,0,fz(y))],.007,'alu',7)
def sinyal():
    W,H,D,f=.42,.278,.26,.014;yuz('sinyal',W,H,0,f);[q([(s*W/2,a,f),(s*W/2,b,f),(s*W/2,b,f+H),(s*W/2,a,f+H)],[bol('sinyal_y',*t) for t in((0,1),(1,1),(1,0),(0,0))]) for s,a,b in((1,0,D),(-1,D,0))];ku((0,D/2,f+H/2),(W-.004,D-.004,H-.002),'siyah');sc_=W/596.;fx=lambda x:(x-412)*sc_;fz=lambda y:f+(748-y)*sc_
    dugme(fx(299),fz(511),.030,0,.026);[dugme(fx(x),fz(y),.019,0,.020) for x,y in((203,691),(392,691),(487,600),(619,600))];[boru([(fx(x),0,fz(420)),(fx(x),-.035,fz(424)),(fx(x),-.035,fz(680)),(fx(x),0,fz(684))],.0055,'alu',7) for x in(138,683)];[tor((fx(x),0,fz(694)),(0,-1,0),[(0,.009),(.012,.009),(.014,.004)],'pirinc',10) for x in(504,557)];[tor((s*.17,y,0),(0,0,1),[(0,.014),(f,.016)],'siyah',9) for s in(-1,1) for y in(.04,D-.04)]
def salter():
    W,H,D=.32,.627,.17;yuz('salter',W,H,-D/2,-H/2);[q([(s*W/2,a,-H/2),(s*W/2,b,-H/2),(s*W/2,b,H/2),(s*W/2,a,H/2)],[bol('salter_y',*t) for t in U]) for s,a,b,U in((1,-D/2,D/2,((0,1),(1,1),(1,0),(0,0))),(-1,D/2,-D/2,((1,1),(0,1),(0,0),(1,0))))];ku((0,0,0),(W-.004,D-.004,H-.002),'kursuni')
    tor((W/2,0,-.02),(1,0,0),[(0,.036),(.018,.034),(.030,.018),(.034,.001)],'celik',14);ku((W/2+.026,-.055,.075),(.012,.030,.22),'celik',np.array(((1,0,0),(0,.83,-.56),(0,.56,.83))));ku((W/2+.026,-.128,.185),(.022,.040,.12),'kirmizi',np.array(((1,0,0),(0,.83,-.56),(0,.56,.83))));[tor((0,.02,s*H/2),(0,0,s),[(0,.034),(.02,.034),(.022,.028),(.09,.028)],'alu',12) for s in(-1,1)];[boru([(0,.02,H/2+.08),(0,.02,ZT-1.46)],.024,'alu',8)]
def lambam():                                                                          # masa lambası: kelepçeli, yaylı kol
    ku((0,0,-.03),(.05,.07,.10),'gri');P=[(0,0,.02),(-.10,0,.36),(.24,0,.58)];[boru([(a[0],o,a[2]),(b[0],o,b[2])],.006,'gri',5) for a,b in zip(P,P[1:]) for o in(-.012,.012)];[tor((p[0],-.02,p[2]),(0,1,0),[(0,.018),(.04,.018)],'gri',10) for p in P];[boru([(a[0]*.8+b[0]*.2+.01,0,a[2]*.8+b[2]*.2),(a[0]*.35+b[0]*.65+.01,0,a[2]*.35+b[2]*.65)],.009,'celik',6) for a,b in zip(P,P[1:])]
    n_=np.array((.25,0,-.97));tor((.25,0,.60),tuple(n_),[(0,.012),(.005,.036),(.08,.042),(.10,.070),(.15,.092),(.151,.088,'beyaz'),(.11,.070,'beyaz'),(.10,.034,'isik'),(.13,.030,'isik'),(.145,.001,'isik')],'gri',18)
Y['fildisi_']=(Y['bant_y'][0]+60,Y['bant_y'][1]+60,120,200)
exec(S0[S0.index('def acikdefter()'):S0.index('\n',S0.index('def acikdefter()'))])
YB=HY-.70
for i in range(4): yer(bant,-1.62+.80*i,YB,0,0)
YER['bant']=(-1.62,YB,.80,0)
for i in range(4): yer(evrak,2.02+.395*i,HY-.66,0,0)
PX=math.pi;ZM=.92
for i,x in enumerate((-1.75,.70)): yer(lambda:tezgah(1),x,-HY+.035+.85,0,PX)
yer(sinyal,1.35,-2.22,ZM,PX-.12);yer(acikdefter,.55,-1.98,ZM,PX+.06);yer(lambam,-.35,-2.38,ZM+.03,PX+.5);yer(masatel,-1.15,-2.16,ZM,PX-.2);yer(tabure,.55,-1.40,0,.5);yer(tabure,-1.7,-1.35,0,1.2)
for i in range(3): yer(lambda i=i:raf((('m_guc','m_kayit','m_yama','m_dugme','m_sigorta','m_kayit','m_yama','m_guc','m_bos','m_bos'),('m_dugme','m_yama','m_yama','m_guc','m_kayit','m_bos','m_sigorta','m_dugme','m_kayit','m_bos'),('m_kayit','m_guc','m_dugme','m_sigorta','m_yama','m_dugme','m_guc','m_bos','m_yama','m_bos'))[i]),HX-.66,-1.75+.575*i,0,-PX/2)
# makara kutuları (bant arşivi): evrak dolaplarının ve masanın üstünde
r=np.random.default_rng(9)
for x0,y0,z0,n_ in((2.02,HY-.34,1.19,4),(2.42,HY-.34,1.19,2),(3.20,HY-.34,1.19,5),(-2.25,-2.30,ZM,6)):
    for k in range(n_): tor((x0+r.uniform(-.012,.012),y0+r.uniform(-.012,.012),z0+.026*k),(0,0,1),[(0,.136),(.024,.136),(.0245,.131),(.0246,.05,'beyaz'),(.0247,.001,'beyaz')],('gri','siyah','mantar' if 'mantar' in Y else 'gri')[int(r.integers(3))],24)
def daire(x,y,z,r_,ad,a0=0.,n=24): q([(x+r_*math.cos(a),y+r_*math.sin(a),z) for a in np.linspace(0,2*math.pi,n+1)[:-1]],[bol(ad,.5+.49*math.cos(a+a0),.5-.49*math.sin(a+a0)) for a in np.linspace(0,2*math.pi,n+1)[:-1]])
def yat(x,y,z,w,h,ad,a=0.): c,s_=math.cos(a),math.sin(a);q([(x+u*c-v*s_,y+u*s_+v*c,z) for u,v in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
def kupa(x,y,z,a=0.):
    tor((x,y,z),(0,0,1),[(0,.036),(.004,.040),(.088,.042),(.092,.040),(.092,.036),(.012,.034)],'kupa',20);daire(x,y,z+.013,.034,'kupa_ic',a);c,s_=math.cos(a),math.sin(a);boru([(x+c*(.040+.030*math.sin(t)),y+s_*(.040+.030*math.sin(t)),z+.048+.027*math.cos(t)) for t in np.linspace(.15,math.pi-.15,9)],.0055,'kupa',7)
def termos(x,y,z,a=0.):
    tor((x,y,z),(0,0,1),[(0,.043,'siyah'),(.020,.044,'siyah'),(.021,.042),(.185,.042),(.188,.044),(.193,.042),(.207,.036),(.222,.034),(.224,.031,'kapak'),(.280,.028,'kapak'),(.287,.022,'kapak'),(.288,.0005,'kapak')],'termos',24);c,s_=math.cos(a),math.sin(a);boru([(x+c*d,y+s_*d,z+h) for d,h in((.042,.176),(.058,.166),(.060,.115),(.058,.064),(.042,.054))],.005,'siyah',7)
def kulluk(x,y,z,a=0.):
    c,s_=math.cos(a),math.sin(a);D=np.array(((c,-s_,0),(s_,c,0),(0,0,1)));ku((x,y,z+.014),(.13,.13,.028),'bakalit',D);yat(x,y,z+.0285,.128,.128,'kulluk_t',a)
def panoc(x,y,z,a=0.): c,s_=math.cos(a),math.sin(a);D=np.array(((c,-s_,0),(s_,c,0),(0,0,1)));ku((x,y,z+.003),(.226,.30,.005),'celik',D);yat(x,y+.0,z+.0058,.23,.335,'pano',a)
def kalem(x,y,z,a): c,s_=math.cos(a),math.sin(a);boru([(x-.07*c,y-.07*s_,z+.005),(x+.058*c,y+.058*s_,z+.005)],.0045,'alu',7);boru([(x+.058*c,y+.058*s_,z+.005),(x+.072*c,y+.072*s_,z+.005)],.0016,'celik',5)
def krono(x,y,z,a=0.): tor((x,y,z),(0,0,1),[(0,.022),(.004,.0272),(.010,.0275),(.013,.025)],'celik',24);daire(x,y,z+.0132,.0252,'krono',a);boru([(x-.027*math.sin(a),y-.027*math.cos(a),z+.007),(x-.038*math.sin(a),y-.038*math.cos(a),z+.007)],.004,'celik',7)
kupa(-.72,-1.98,ZM,2.4);termos(-2.52,-2.33,ZM,.6);kulluk(-1.55,-2.10,ZM,.2);panoc(.05,-1.92,ZM,PX+.12);kalem(.215,-1.95,ZM,1.2);krono(.22,-2.12,ZM,.3);ku((-1.95,-1.95,ZM+.006),(.26,.18,.010),'kupa');yat(-1.95,-1.95,ZM+.0115,.262,.18,'defter',PX);kupa(3.55,HY-.22,1.19,1.) if 0 else None
# duvarlar
yer(salter,-HX+.10,.42,1.46,PX/2);YER['salter']=(-HX+.10,.42,1.46,PX/2);tor((HX,.95,2.34),(-1,0,0),[(0,.175),(.045,.175),(.050,.160)],'alu',30);o_=np.linspace(0,2*math.pi,41)[:-1];q([(HX-.0505,.95-.172*math.cos(a),2.34+.172*math.sin(a)) for a in o_[::-1]][::-1],[bol('saatb',.5+.48*math.cos(a),.5-.48*math.sin(a)) for a in o_[::-1]][::-1]);YER['saat']=(HX-.055,.95,2.34)
ku((-HX+.012,-.55,1.52),(.012,.34,.46),'meseu');yzc((-HX+.020,-.70,1.32),(0,.30,0),(0,0,.40),'kural')
tor((-HX+.40,-2.2,0),(0,0,1),[(0,.15),(.02,.155),(.34,.175),(.345,.170),(.02,.15,'siyah')],'gri',22)
for y in(-.35,-.10,.15): boru([(-HX+.02,y,2.86),(HX-.02,y,2.86)],.022,'alu',8)
for y in(1.55,2.05): ku((.1,y,2.62),(2*HX-1.2,.02,.09),'gri')
[ku((-3.3+.35*i,1.80,2.59),(.03,.50,.02),'gri') for i in range(20)];[boru([(-3.4,1.62+.07*k,2.62),(-1.5+.8*k,1.62+.07*k,2.62),(-1.42+.8*k,1.80,2.45),(-1.40+.8*k,2.20,1.72)],.017,('siyah','gri','siyah','kirmizi')[k],7) for k in range(4)]
# ---- ışık: sahibin kafesli çift tüp lambası (130 x 22 x 16 cm), iki askı borusu
ISK=[]
for i,(x,y) in enumerate(((-2.2,.75),(.1,.75),(2.4,.75),(-1.75,-1.35),(.85,-1.35))):
    z=ZT-.34;w,h=.65,.115
    for s in(-1,1): q([(x-s*w,y-s*.14,z),(x+s*w,y-s*.14,z),(x+s*w*.97,y-s*.06,z+h),(x-s*w*.97,y-s*.06,z+h)],[bol('lamba_y',*t) for t in((0,1),(1,1),(1,0),(0,0))]);q([(x+s*w,y-s*.14,z),(x+s*w,y+s*.14,z),(x+s*w*.97,y+s*.06,z+h),(x+s*w*.97,y-s*.06,z+h)],[bol('lamba_b',*t) for t in((0,1),(1,1),(1,0),(0,0))]);tor((x+s*.40,y,z+h),(0,0,1),[(0,.022),(.20,.022),(.205,.048),(.212,.048)],'alu',10);tor((x+s*w,y,z+.06),(s,0,0),[(0,.040),(.025,.040),(.028,.001)],'alu',12)
    ku((x,y,z+h),(1.25,.13,.012),'beyaz');q([(x-w,y-.14,z+.001),(x-w,y+.14,z+.001),(x+w,y+.14,z+.001),(x+w,y-.14,z+.001)],[bol('beyaz',*t) for t in((0,1),(1,1),(1,0),(0,0))]);[boru([(x-.60,y+o,z-.030),(x+.60,y+o,z-.030)],.019,'isik',9) for o in(-.055,.055)]
    for k in range(14): xx=x-.62+1.24*k/13;boru([(xx,y-.135,z),(xx,y-.13,z-.055),(xx,y-.11,z-.075),(xx,y+.11,z-.075),(xx,y+.13,z-.055),(xx,y+.135,z)],.0022,'alu',4)
    [boru([(x-.62,y+o,z-.075),(x+.62,y+o,z-.075)],.0022,'alu',4) for o in(-.11,-.037,.037,.11)];ISK+=[(x-.3,y,z-.09,.55),(x+.3,y,z-.09,.55)]
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F),YER);json.dump(YER,open('/tmp/t/bi_yer.json','w'))
k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_BI_Oda").replace("M_AO_Esya","M_BI_Esya").replace("/tmp/t/ao.blend","/tmp/t/bi.blend"));json.dump(ISK,open('/tmp/t/bi_isik.json','w'))
