# SILO-4 UYANIYOR: hava vanası, şalter kutusu ve yükselteç, hoparlör direği, mikrofon kürsüsü -> Paket/Silo/isikli/SM_SL_Uy*.fbx + Paket/Silo/T_SL_Uyan.png   python3 Tools/a9_sl_uyan.py
# Parçalar sahibin 26 Aralık paftalarından (mimari_kiti 05, 13, 19). Her parçanın yüzü -Y'ye, duvarı +Y'dedir; z=0 bastığı yer. Oynayanlar (çark, ibre, kol) kendi milinin ortasındadır.
import sys,os;sys.argv=['x','Hic']
_k=open('/home/claude/aether9/Tools/a9_mk_kit.py',encoding='utf-8').read();_k=_k.replace("exec(s_[:","s_=s_.replace(\"new('HV_'+s.ad)\",\"new('SL_Uyan')\");exec(s_[:",1);exec(_k[:_k.index("if 'Dis' in AR:")])
_c=_k[_k.index("    def torna(c,ax"):_k.index("    zs=lambda b:(1408-b)/302.")];exec('\n'.join(l[4:] for l in _c.split('\n')))
_d=_k[_k.index("    zs=lambda b:(1408-b)/302."):_k.index("    s.yaz('SM_HV_MkSiren',False)")]
s=bas('SlUyan',2048);D_=cv2.imread(M_+'19_siren_diregi.jpg');V_=cv2.imread(M_+'05_boru_vana.jpg');K_=cv2.imread(M_+'13_salter.jpg')
s.koy('boru',kes(D_,272,860,306,1240,150,1500),0,0,120);s.koy('kaide',kes(D_,160,1346,394,1400,600,140),160,0,235);s.koy('kutuF',kes(D_,1162,856,1262,984,300,384),160,150,130);s.koy('kutuY',kes(D_,660,856,712,984,156,384),470,150,130);s.koy('govde',kes(D_,244,140,334,200,330,220),640,150,120);s.koy('dis',kes(D_,572,232,690,350,360,360),980,0,150)
s.koy('ic',kes(D_,1444,1112,1670,1346,400,414),1350,0,190);s.koy('cam',kes(D_,260,70,318,128,200,200),1760,0,60)
s.koy('vana',kes(V_,2210,600,2330,740,360,420),160,550,150);s.koy('vboru',kes(V_,1100,1060,1660,1360,560,300) if 0 else kes(V_,330,610,430,680,400,280),540,550,130);s.koy('pas_b',kes(V_,1000,1040,1220,1200,360,262),960,550,190);s.koy('salF',kes(K_,162,230,550,990,460,900),1340,550,140);s.koy('salY',kes(K_,834,238,1036,982,244,900),1802,550,140)
def kadran(I):
    d=I.d;d.ellipse([4,4,395,395],fill=(40,42,42));d.ellipse([20,20,379,379],fill=(228,224,206))
    for i in range(33):
        t=math.radians(-135+270*i/32);r0=132 if i%4==0 else 150;d.line([(200+r0*math.sin(t),200-r0*math.cos(t)),(200+168*math.sin(t),200-168*math.cos(t))],fill=(30,30,30) if i<24 else (170,30,24),width=6 if i%4==0 else 3)
    for i in range(9): t=math.radians(-135+270*i/8);I(200+106*math.sin(t),200-106*math.cos(t),str(20*i),30,(30,30,30))
    I(200,262,'PSI',34,(30,30,30));I(200,150,'SHOP AIR',22,(30,30,30))
sys.path.insert(0,R_[:R_.index('Kaynak')]+'Tools');import a9_el_doku as eld
def yz(ad,w,h,z,f,x,y,p): I=eld.Yz(np.full((h,w,3),z[::-1],'uint8'));f(I);s.koy(ad,I.al(),x,y,p)
yz('kadran_',400,400,(60,62,62),kadran,160,1010,70)
yz('l_vana',620,150,(34,36,36),lambda I:(I(310,46,'AIR.  LEVELS 1 TO 3',52,(226,224,212)),I(310,108,'TURN IT LIKE YOU MEAN IT',34,(206,170,90))),0,1520,120)
yz('l_kutu',620,150,(34,36,36),lambda I:(I(310,46,'PUBLIC ADDRESS',56,(226,224,212)),I(310,108,'WARM THE TUBES.  THEN TALK.',34,(206,170,90))),640,1520,120)
yz('l_mik',460,120,(34,36,36),lambda I:(I(230,38,'PRESS TO TALK',46,(226,224,212)),I(230,88,'EVERYONE WILL HEAR YOU',28,(206,170,90))),1280,1520,120)
yz('mesh',200,200,(30,31,31),lambda I:[I.d.ellipse([x-4,y-4,x+4,y+4],fill=(92,94,94)) for y in range(8,200,13) for x in range(8+(y//13%2)*6,200,13)],580,1010,130)
s.renk('siyah_',(30,30,31),170) if 0 else None
exec('\n'.join(l[4:] for l in _d.split('\n')))
KSL=R_[:R_.index('Kaynak')]+'Kaynak_Varliklar/Paket/Silo/';K=KSL+'isikli/'
def cik(ad): s.yaz('SM_SL_'+ad,False);s.V,s.F,s.U=[],[],[]
TT=lambda ad:(lambda a,i:(ad,.5+.45*math.cos(a),.5+.45*math.sin(a)*.9))
def don(c,ax,pr,ad,n=18): torna(c,ax,pr,TT(ad),n)
cik('UyDirek')
# ---- hava vanası: duvardan inen boru, flanşlar, vana gövdesi; mil oyuncuya (-Y) bakar. Mil ekseni z = 1,12
Z=1.12;R=.055;don((0,.17,0),(0,0,1),[(0,R),(Z-.24,R)],'vboru');don((0,.17,Z+.24),(0,0,1),[(0,R),(2.75,R)],'vboru')
for z in(Z-.24,Z+.20): don((0,.17,z),(0,0,1),[(0,.001),(0,.105),(.04,.105),(.04,.001)],'pas_b',20);[s.boru([(.085*math.cos(t),.17+.085*math.sin(t),z-.02),(.085*math.cos(t),.17+.085*math.sin(t),z+.06)],.010,'pas',6) for t in np.linspace(0,2*math.pi,9)[:-1]]
don((0,.17,Z-.20),(0,0,1),[(0,.075),(.05,.082),(.12,.108),(.28,.108),(.35,.082),(.40,.075)],'vana',18);don((0,.17,Z),(0,-1,0),[(0,.09),(.13,.09),(.13,.105),(.165,.105),(.165,.072),(.20,.045),(.235,.040),(.235,.058),(.255,.058),(.255,.001)],'vana',18)
for t in np.linspace(0,2*math.pi,7)[:-1]: s.boru([(.088*math.cos(t),.05,Z+.088*math.sin(t)),(.088*math.cos(t),-.012,Z+.088*math.sin(t))],.009,'pas',6)
s.boru([(0,-.08,Z),(0,-.20,Z)],.016,'galv',8)
for z in(.55,2.1,3.2): kutu(s,(-.09,.10,z-.02),(.09,.25,z+.02),{},'pas')
s.boru([(0,.12,1.60),(0,.06,1.60),(0,.045,1.62)],.013,'galv',7);don((0,.05,1.70),(0,-1,0),[(0,.001),(0,.085),(.035,.085),(.040,.078)],'galv',22);s.q([(-.078,.012,1.622),(.078,.012,1.622),(.078,.012,1.778),(-.078,.012,1.778)],[s.u('kadran_',*z) for z in((0.02,.98),(.98,.98),(.98,.02),(.02,.02))])
s.q([(.16,.235,1.55),(.54,.235,1.55),(.54,.235,1.642),(.16,.235,1.642)],[s.u('l_vana',*z) for z in((0,1),(1,1),(1,0),(0,0))]);kutu(s,(.15,.237,1.54),(.55,.25,1.652),{},'pas')
cik('UyVana')
# çark: mili Y; elin değdiği yer parlamış
N=24;s.boru([(.19*math.cos(t),0,.19*math.sin(t)) for t in np.linspace(0,2*math.pi,N+1)],.0165,'kirmizi',9);[s.boru([(.03*math.cos(t),.006,.03*math.sin(t)),(.182*math.cos(t),0,.182*math.sin(t))],.0115,'kirmizi',7) for t in np.linspace(0,2*math.pi,7)[:-1]]
don((0,.024,0),(0,-1,0),[(0,.034),(.044,.030),(.044,.017),(.060,.016),(.060,.001)],'pas_b',12);[s.boru([(.19*math.cos(t),-.0012,.19*math.sin(t)) for t in np.linspace(a,a+.55,6)],.0162,'galv',9) for a in(.35,3.6)];cik('UyCark')
s.q([(-.004,0,-.016),(.004,0,-.016),(.0012,0,.060),(-.0012,0,.060)],[s.u('lastik',.5,.5)]*4);don((0,.001,0),(0,-1,0),[(0,.008),(.003,.007),(.003,.001)],'galv',10);cik('UyIbre')
# ---- şalter kutusu ve yükselteç: kutunun ortası z 1,35; kolun mili sağında, z 1,33
W,H,D=.32,.627,.17;z0=1.35-H/2;kutu(s,(-W/2,.25-D,z0),(W/2,.25,z0+H),{'y-':'salF','x+':'salY','x-':('salY',1,0,0,1)},'galv');don((W/2,.165,1.33),(1,0,0),[(0,.036),(.018,.034),(.030,.018),(.034,.001)],'pas_b',14)
for z,d in((z0+H,1),(z0,-1)): s.boru([(0,.19,z),(0,.19,z+d*(2.4 if d>0 else 1.03))],.024,'galv',8);s.boru([(0,.19,z),(0,.19,z+d*.03)],.034,'galv',10)
# yükselteç: sac kasa, dört lamba, iki trafo; raf duvara bağlı
x0=-1.12;kutu(s,(x0,-.10,1.12),(x0+.62,.25,1.14),{},'galv')
for x in(x0+.06,x0+.56): s.boru([(x,-.08,1.12),(x,.25,.86)],.012,'galv',6)
kutu(s,(x0+.03,-.07,1.14),(x0+.59,.17,1.24),{'y-':('govde',.02,.25,.98,.75)},'koyu');[kutu(s,(x0+a,.03,1.24),(x0+a+.10,.14,1.36),{},'koyu') for a in(.05,.46)]
for i in range(4): x=x0+.205+.068*i;don((x,.05,1.24),(0,0,1),[(0,.020),(.018,.020),(.018,.017)],'lastik',12);torna((x,.05,1.258),(0,0,1),[(0,.0165),(.01,.0215),(.062,.0215),(.080,.013),(.088,.002)],lambda a,i:('cam',.5+.35*math.cos(a),(.9,.75,.35,.15,.05)[i]),12);s.boru([(x-.008,.05,1.26),(x-.008,.05,1.31),(x+.008,.05,1.31),(x+.008,.05,1.26)],.003,'pas',4)
for a in(.12,.24,.36,.48): don((x0+a,-.07,1.19),(0,-1,0),[(0,.020),(.018,.018),(.019,.001)],'lastik',12)
s.boru([(x0+.59,.12,1.18),(x0+.72,.18,1.10),(-W/2-.02,.20,1.12)],.010,'koyu',6);s.q([(x0+.10,.235,1.52),(x0+.50,.235,1.52),(x0+.50,.235,1.617),(x0+.10,.235,1.617)],[s.u('l_kutu',*z) for z in((0,1),(1,1),(1,0),(0,0))]);kutu(s,(x0+.09,.237,1.51),(x0+.51,.25,1.627),{},'pas');cik('UyKutu')
i0=0;kutu(s,(0,-.018,0),(.012,.018,.23),{},'galv');kutu(s,(-.006,-.020,.14),(.018,.020,.27),{},'kirmizi');cik('UyKol')
# ---- mikrofon kürsüsü: eğik sac masa, kaz boynu, bas-konuş düğmesi
kutu(s,(-.16,-.13,0),(.16,.15,.03),{},'pas');kutu(s,(-.10,-.05,.03),(.10,.11,.98),{'y-':('kutuF',.05,.02,.95,.98),'y+':'kutuF','x-':'kutuY','x+':'kutuY'},'galv')
A_=[(-.20,-.17,.96),(.20,-.17,.96),(.20,.17,1.10),(-.20,.17,1.10)];B_2=[(x,y,z-.05) for x,y,z in A_];s.q(A_,[s.u('govde',*z) for z in((.05,.75),(.95,.75),(.95,.25),(.05,.25))]);s.q(B_2[::-1],[s.u('koyu',.5,.5)]*4);[s.q([B_2[i],B_2[(i+1)%4],A_[(i+1)%4],A_[i]],[s.u('galv',*z) for z in((0,1),(1,1),(1,.8),(0,.8))]) for i in range(4)]
nm=np.array((0,-.14,.34));nm/=np.linalg.norm(nm);P=lambda x,y,h=0.:tuple(np.array((x,y,1.03+(y)*.14/.34))+nm*h)
s.q([P(-.13,-.155,.002),P(.13,-.155,.002),P(.13,-.09,.002),P(-.13,-.09,.002)],[s.u('l_mik',*z) for z in((0,1),(1,1),(1,0),(0,0))])
don(P(.09,-.02),nm,[(0,.032),(.012,.032),(.014,.026)],'galv',16);don(P(.09,-.02,.010),nm,[(0,.024),(.016,.023),(.020,.018),(.021,.001)],'kirmizi',16)
g_=[P(-.05,.08),P(-.05,.08,.03),(-.05,.09,1.20),(-.05,.07,1.30),(-.05,.01,1.37),(-.05,-.05,1.385)];don(g_[0],nm,[(0,.036),(.018,.030),(.020,.012)],'galv',16);s.boru(g_,.009,'galv',8)
don((-.05,-.03,1.385),(0,-1,-.12),[(0,.012),(.015,.026),(.06,.028),(.075,.030)],'siyah' if 0 else 'koyu',16);torna((-.05,-.105,1.376),(0,-1,-.12),[(0,.030),(.022,.030),(.036,.022),(.041,.001)],lambda a,i:('mesh',.5+.45*math.cos(a)*(1,1,.7,0)[i],.5+.45*math.sin(a)*(1,1,.7,0)[i]),18)
s.yaz('SM_SL_UyMik')
os.replace(K+'T_HV_SlUyan.png',KSL+'T_SL_Uyan.png');print('kamera camı uv',s.Y['cam'])
