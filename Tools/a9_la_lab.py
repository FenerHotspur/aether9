# LABORATUVAR: kontrol binasının kuzeyindeki numune odası. Sahibin paftaları (laboratuvar_kiti 02-03, atolye_elektrik 14, mimari_kiti 01-03, 06, 11) -> Paket/Laboratuvar/T_LA_Esya.png + /tmp/t/la.blend
#   python3 Tools/a9_la_lab.py;  python3 Tools/a9_oda_pisir.py la pisir       Oda 8,0 x 5,2 x 3,05 m; kapı -X duvarında, y = +1,45. Kabuk, kapı ve lambalar bilgisayar odasındakilerle aynı takım (a9_bi_bilgi.py).
# Hassas terazinin kolu ve kefeleri ayrı parçadır (Tools/a9_la_parca.py): gerçekten tartar.
S1=open('/home/claude/aether9/Tools/a9_bi_bilgi.py',encoding='utf-8').read()
FAZLA="{'bant','bant_y','salter_y','sinyal','sinyal_y','kol_k','kural','levha','bakalit','kulluk_t','krono','aletler','mese','gunluk_','telefon_','kadran_t','amber_','termos','kapak'}"
S1=S1.replace("'su_yesil','paspas'","'paspas'").replace("'etiket','sema'}","'etiket','sema'}|"+FAZLA).replace("\"'kursuni'\")","\"'kursuni'\")" ).replace('Paket/Bilgisayar/','Paket/Laboratuvar/').replace('T_BI_Esya','T_LA_Esya').replace('SM_BI_Oda','SM_LA_Oda').replace('M_BI_Esya','M_LA_Esya').replace('/tmp/t/bi','/tmp/t/la').replace('DATA PROCESSING   TAPES, FULL','SAMPLE LAB   RETURNED GLASSWARE')
LAB_=dict(i=S1.index("exec(S0[BOL_['a']:BOL_['b']]);"),j=S1.index('# ================================================ paftadan parçalar'),l=S1.index('# ---- ışık: sahibin kafesli'))
exec(S1[:LAB_['i']])
import numpy as np,cv2,math
LK=R0+'Kaynak_Varliklar/Paketler_2612/laboratuvar_kiti/asil/';TZ=cv2.imread(LK+'03_tezgah.jpg');SF=cv2.imread(LK+'02_santrifuj_terazi.jpg');CO=cv2.imread(R0+'Kaynak_Varliklar/Paketler_2612/atolye_elektrik/asil/14_ceker_ocak.jpg')
kes_=lambda I,x0,y0,x1,y1,w,h:cv2.resize(I[int(y0):int(y1),int(x0):int(x1)],(w,h),interpolation=cv2.INTER_AREA if w<x1-x0 else cv2.INTER_CUBIC)
ek('tz_on',kes_(TZ,82,390,712,650,1000,413),120);ek('tz_yan',kes_(TZ,824,392,1070,626,400,380),125);ek('tz_sirt',kes_(TZ,112,298,352,340,600,105),70)
rl=np.random.default_rng(31);gl=lambda h,w,s:cv2.GaussianBlur(rl.normal(0,1,(h,w)).astype('f'),(0,0),s)*s*3.5
u_=np.float32((52,48,46))[None,None]*(1+.10*gl(420,900,40)+.05*gl(420,900,3))[...,None]                                                # fenolik reçine tabla: cam halkaları, çizikler
for _ in range(9): cv2.circle(u_,(int(rl.uniform(60,840)),int(rl.uniform(60,360))),int(rl.uniform(20,40)),(72,68,64),2,cv2.LINE_AA)
for _ in range(70): p=rl.uniform(0,(900,420));a_=rl.uniform(0,3.1);L_=rl.uniform(10,120);cv2.line(u_,tuple(int(v) for v in p),tuple(int(v) for v in p+L_*np.array((math.cos(a_),math.sin(a_)))),(74,72,70),1,cv2.LINE_AA)
ek('tz_ust',u_,95)
sg=SF[1080:1190,810:1120].astype('f');ek('sage',cv2.resize(sg/cv2.GaussianBlur(sg,(0,0),40)*sg.mean((0,1)),(300,160)),95);ek('sf_panel',kes_(SF,257,580,471,701,428,242),95);ek('sf_mandal',kes_(SF,336,391,398,534,124,286),60)
o4=lambda x0,y0,x1,y1,w,h:kes_(CO,x0*1.61,y0*1.61,x1*1.61,y1*1.61,w,h)
pl=o4(114,226,420,364,760,343).astype('f');pl[270:330,640:745]=pl[200:260,640:745]                                                        # etiketi silinen üst levha
ek('co_ust',pl,95);ek('co_sol',o4(92,226,113,572,60,900),95);ek('co_sag',o4(421,226,443,572,60,900),95);ab=o4(93,573,442,765,900,495);I=eld.Yz(ab.copy());I.d.rectangle([402,36,494,78],fill=(34,36,36));I(448,50,'CAPE HALCYON',13,(214,210,196));I(448,67,'LAB 2   HOOD 1',11,(214,210,196));I.d.rectangle([474,140,562,186],fill=(34,36,36));I(518,155,'WASH FIRST',14,(214,210,196));I(518,173,'THEN WORRY',12,(206,170,90));ek('co_alt',I.al(),95)
ek('co_arka',o4(186,457,383,541,600,256),130);ek('co_tel',o4(192,400,340,455,500,186),150);ek('co_yan',o4(548,320,726,558,420,560),95)
yazili('levha',620,150,(34,36,36),lambda I:(I(310,46,'SAMPLE LABORATORY',56,(226,224,212)),I(310,108,'IF IT SMOKES, WRITE IT DOWN FIRST',27,(206,170,90))),120)
yazili('kural',300,400,(232,228,210),lambda I:([I(150,40+38*i,t,z_k,(34,36,38)) for i,(t,z_k) in enumerate((('WATER SAMPLES',34),('LAKE        TUE',24),('TANK FARM   WED',24),('CAFETERIA   DAILY',22),('',20),('THE COFFEE IS',24),('NOT A SAMPLE',24),('',20),('STOP TESTING IT',24)))]),205)
ek('sise_e',I_.al() if 0 else np.vstack([np.full((60,120,3),(206,222,228),'f'),np.full((40,120,3),(60,70,150),'f')]),200)
for n_,c,p in(('kahve_c',(24,52,96),72),('su_cam',(168,180,170),72),('mor_c',(110,40,70),72),('sari_c',(50,150,190),72)): ek(n_,np.full((60,60,3),c,'f')*(1+.10*np.linspace(-1,1,60)[None,:,None]),p)
exec(S1[LAB_['i']:LAB_['j']].replace("'gri'","'gri'"))
exec(S1[S1.index("exec(S0[S0.index('def acikdefter()')"):S1.index("YB=HY-.70")])
exec(S1[S1.index('def daire('):S1.index('def termos(')]);exec(S1[S1.index('def panoc('):S1.index('def krono(')])
exec(S1[S1.index('def evrak('):S1.index('def sinyal(')]);exec(S1[S1.index('def lambam('):S1.index("Y['fildisi_']")]);exec(S1[S1.index('def kupa('):S1.index('def termos(')])
Dz=lambda a:np.array(((math.cos(a),-math.sin(a),0),(math.sin(a),math.cos(a),0),(0,0,1.)))
def tz(lav=0):                                                            # tezgâh: 1,80 x 0,75 x 0,92; yüzü -Y, y 0..0,75
    W,D,H=1.80,.75,.92;b=.06;[ku((s*(W/2-.05),y,.425),(.04,.04,.85),'celik') for s in(-1,1) for y in(.045,D-.045)];yuz('tz_on',W-.14,.72,.05,.13);ku((0,D/2+.02,.06),(W-.20,D-.12,.12),'siyah')
    for s,a,c in((1,.05,D-.04),(-1,D-.04,.05)): q([(s*(W/2-.07),a,.13),(s*(W/2-.07),c,.13),(s*(W/2-.07),c,.85),(s*(W/2-.07),a,.85)],[bol('tz_yan',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for x in(-.62,.60): boru([(x-.075,.05,.785),(x-.07,.022,.785),(x+.07,.022,.785),(x+.075,.05,.785)],.007,'alu',6)
    for x in(-.42,-.055,.055,.42): boru([(x,.05,.68),(x,.024,.67),(x,.024,.55),(x,.05,.54)],.007,'alu',6)
    def tabla(x0,x1,y0,y1):
        ku(((x0+x1)/2,(y0+y1)/2,H-.031),(x1-x0,y1-y0,.060),'siyah');n=max(1,round((x1-x0)/.6))
        for i in range(n): a,c=[x0+(x1-x0)*(i+e)/n for e in(0,1)];q([(a,y0,H),(c,y0,H),(c,y1,H),(a,y1,H)],[bol('tz_ust',(x+W/2)/W,1-y/D) for x,y in((a,y0),(c,y0),(c,y1),(a,y1))])
    if lav:
        X0,X1,Y0,Y1=-.27,.27,.14,.52;tabla(-W/2,X0,-.01,D);tabla(X1,W/2,-.01,D);tabla(X0,X1,-.01,Y0);tabla(X0,X1,Y1,D);Z=H-.20
        q([(X0,Y0,Z),(X1,Y0,Z),(X1,Y1,Z),(X0,Y1,Z)],[bol('alu',*t) for t in((0,1),(1,1),(1,0),(0,0))])
        for a,c in(((X0,Y0),(X0,Y1)),((X0,Y1),(X1,Y1)),((X1,Y1),(X1,Y0)),((X1,Y0),(X0,Y0))): q([(*a,Z),(*c,Z),(*c,H+.004),(*a,H+.004)],[bol('alu',*t) for t in((0,1),(1,1),(1,0),(0,0))])
        tor((0,.33,Z+.002),(0,0,1),[(0,.034),(.003,.030),(.001,.020,'siyah'),(.001,.001,'siyah')],'celik',16)
        [ku(((X0+X1)/2,y,H+.003),(X1-X0+.04,.02,.006),'celik') for y in(Y0-.01,Y1+.01)];[ku((x,(Y0+Y1)/2,H+.003),(.02,Y1-Y0,.006),'celik') for x in(X0-.01,X1+.01)]
        yf=.60;tor((0,yf,H),(0,0,1),[(0,.030),(.008,.028),(.012,.018),(.10,.016),(.11,.012)],'alu',16);boru([(0,yf,H+.10),(0,yf,H+.27)]+[(0,yf-.085+.085*math.cos(a),H+.27+.085*math.sin(a)) for a in np.linspace(0,math.pi,11)[1:]]+[(0,yf-.17,H+.22)],.0095,'alu',10)
        for s in(-1,1):
            boru([(0,yf,H+.055),(s*.085,yf,H+.055)],.011,'alu',8);[boru([(s*.10-.0*k,yf+.034*math.cos(k*math.pi/2+.4),H+.055+.034*math.sin(k*math.pi/2+.4)),(s*.10,yf,H+.055)],.0058,'alu',6) for k in range(4)];tor((s*.088,yf,H+.055),(s,0,0),[(0,.012),(.024,.012),(.026,.001)],'alu',10)
    else: tabla(-W/2,W/2,-.01,D)
    q([(-W/2+.02,D-.02,H),(W/2-.02,D-.02,H),(W/2-.02,D-.02,H+.135),(-W/2+.02,D-.02,H+.135)],[bol('tz_sirt',*t) for t in((0,1),(1,1),(1,0),(0,0))]);ku((0,D-.010,H+.0675),(W-.04,.018,.139),'celik')
    for x in((.48,.60) if lav else(-.55,)): tor((x,D-.02,H+.075),(0,-1,0),[(0,.020),(.006,.019),(.010,.010),(.040,.010)],'pirinc',12);boru([(x,D-.055,H+.075),(x,D-.085,H+.068),(x,D-.115,H+.060)],.006,'pirinc',7);tor((x,D-.052,H+.080),(0,0,1),[(0,.006),(.018,.006),(.019,.016),(.028,.016),(.029,.001)],'pirinc',14)
def ocak():                                                               # çeker ocak: 1,55 x 0,85 x 2,25; yüzü -Y
    W,D=1.55,.80;k=W/351.;fx=lambda x:(x-267.5)*k;fz=lambda y:(787-y)*2.25/562.
    def y4(ad,x0,x1,y0,y1,y=0.): q([(fx(x0),y,fz(y1)),(fx(x1),y,fz(y1)),(fx(x1),y,fz(y0)),(fx(x0),y,fz(y0))],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
    y4('co_sol',92,113,225,572);y4('co_sag',421,443,225,572);y4('co_ust',113,421,225,364);y4('co_alt',92,443,572,765);ku((0,D/2+.03,.045),(W-.06,D-.10,.09),'siyah')
    for s in(-1,1): X=s*W/2;q([(X,0,.09),(X,D,.09),(X,D,2.25),(X,0,2.25)][::s],[bol('co_yan',*t) for t in((0,1),(1,1),(1,0),(0,0))][::s])
    q([(-W/2,0,2.25),(W/2,0,2.25),(W/2,D,2.25),(-W/2,D,2.25)],[bol('co_ust',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    zt,zu=fz(570),fz(364);xa,xb=fx(118),fx(416);ya=.62;ku((0,ya/2-.01,zt-.018),(xb-xa+.08,ya+.05,.036),'siyah')                                    # iç: siyah tabla, krem arka, telli cam, lamba
    q([(xa,-.02,zt+.001),(xb,-.02,zt+.001),(xb,ya,zt+.001),(xa,ya,zt+.001)],[bol('tz_ust',*t) for t in((0,1),(1,1),(1,0),(0,0))]);zm=zt+.36
    q([(xa,ya,zt),(xb,ya,zt),(xb,ya,zm),(xa,ya,zm)],[bol('co_arka',*t) for t in((0,1),(1,1),(1,0),(0,0))]);q([(xa,ya,zm),(xb,ya,zm),(xb,ya-.10,zu+.10),(xa,ya-.10,zu+.10)],[bol('co_tel',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for X,s in((xa,1),(xb,-1)): q([(X,ya,zt),(X,0,zt),(X,0,zu+.10),(X,ya,zu+.10)][::s],[bol('co_tel',*t) for t in((0,1),(1,1),(1,0),(0,0))][::s])
    q([(xa,.0,zu+.10),(xa,ya,zu+.10),(xb,ya,zu+.10),(xb,.0,zu+.10)],[bol('fildisi_' if 0 else 'co_tel',.5,.5)]*4);boru([(-.42,.22,zu+.07),(.30,.22,zu+.07)],.016,'isik',8);ku((-.06,.22,zu+.092),(.80,.09,.014),'beyaz')
    ku((0,.012,fz(487)),(xb-xa,.030,.038),'alu');[ku((X,.014,(fz(487)+zu)/2),(.018,.020,zu-fz(487)),'celik') for X in(xa+.01,xb-.01)]                                     # sürgü camın alt kolu
    for x,y in((102,421),(102,448),(102,474),(102,501),(433,448),(433,474),(433,501)): tor((fx(x),0,fz(y)),(0,-1,0),[(0,.017),(.012,.014),(.014,.008),(.040,.008),(.042,.001)],'alu',10);[boru([(fx(x)-.024*math.cos(a),-.036,fz(y)-.024*math.sin(a)),(fx(x)+.024*math.cos(a),-.036,fz(y)+.024*math.sin(a))],.0055,'alu',6) for a in(.4,.4+math.pi/2)]
    for x in(133,162,191,220): tor((fx(x),0,fz(596)),(0,-1,0),[(0,.022),(.010,.020),(.012,.010),(.034,.010),(.036,.001)],'alu',10)
    for x in(253,281): boru([(fx(x),0,fz(680)),(fx(x),-.030,fz(680)),(fx(x),-.036,fz(708))],.0085,'alu',7)
    tor((0,.42,2.25),(0,0,1),[(0,.170),(.02,.170),(.021,.155),(ZT-2.25,.155)],'celik',26);[tor((0,.42,z_),(0,0,1),[(0,.162),(.020,.162)],'alu',26) for z_ in(2.42,2.72)]
    beher(-.35,.26,zt,.045,.11,'mor_c',.5);beher(.05,.30,zt,.035,.09,'su_cam',.6);erlen(.34,.24,zt,'sari_c')
def beher(x,y,z,r_,h,siv=None,dol=.5):
    tor((x,y,z),(0,0,1),[(0,r_*.92),(.004,r_),(h,r_),(h+.003,r_*1.06),(h+.004,r_*.98),(.006,r_*.95),(.007,.001)],'su_cam',20)
    if siv: tor((x,y,z),(0,0,1),[(.003,r_*1.004),(h*dol,r_*1.004),(h*dol+.001,.001)],siv,20)
def erlen(x,y,z,siv): tor((x,y,z),(0,0,1),[(0,.046),(.005,.050),(.050,.036,siv),(.052,.035),(.095,.016),(.125,.016),(.128,.020),(.130,.014),(.110,.013)],siv,20)
def sise(x,y,z,ic,h=.17,r_=.034):
    tor((x,y,z),(0,0,1),[(0,r_*.94),(.004,r_),(h*.70,r_),(h*.80,r_*.72),(h*.84,r_*.40),(h*.93,r_*.40),(h*.94,r_*.52,'siyah'),(h,r_*.52,'siyah'),(h+.001,.001,'siyah')],ic,16);n=5
    for i in range(n): a,b=[-math.pi/2-.8+1.6*(i+e)/n for e in(0,1)];R_=r_*1.012;q([(x+R_*math.cos(a),y+R_*math.sin(a),z+h*.22),(x+R_*math.cos(b),y+R_*math.sin(b),z+h*.22),(x+R_*math.cos(b),y+R_*math.sin(b),z+h*.56),(x+R_*math.cos(a),y+R_*math.sin(a),z+h*.56)],[bol('sise_e',*t) for t in((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0))])
def santrifuj():                                                          # 34 x 34 x 32 cm
    tor((0,0,0),(0,0,1),[(.026,.150),(.032,.166),(.045,.170),(.200,.170),(.206,.166),(.208,.160,'siyah'),(.213,.160,'siyah'),(.214,.170),(.222,.171),(.232,.166),(.262,.150),(.284,.120),(.288,.100),(.296,.092),(.300,.070),(.302,.001)],'sage',40);tor((0,0,.301),(0,0,1),[(0,.010),(.004,.009),(.006,.001)],'alu',10);[tor((.115*math.cos(a),.115*math.sin(a),0),(0,0,1),[(0,.022),(.010,.022),(.014,.012),(.028,.012)],'siyah',12) for a in np.arange(4)*math.pi/2+math.pi/4]
    n=6
    def egri_(ad,g0,g1,z0,z1,R_):
        for i in range(n): a,b=[-math.pi/2+g0+(g1-g0)*(i+e)/n for e in(0,1)];q([(R_*math.cos(a),R_*math.sin(a),z0),(R_*math.cos(b),R_*math.sin(b),z0),(R_*math.cos(b),R_*math.sin(b),z1),(R_*math.cos(a),R_*math.sin(a),z1)],[bol(ad,*t) for t in((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0))])
    egri_('sf_panel',-.62,.40,.050,.138,.1735);egri_('sf_mandal',-.14,.14,.160,.262,.176);tor((-.066,-.158,.092),(-.38,-.92,0),[(0,.022,'alu'),(.012,.020,'siyah'),(.022,.017,'siyah'),(.023,.010,'alu'),(.024,.001,'alu')],'alu',18);boru([(.046,-.166,.090),(.052,-.192,.098)],.004,'alu',6)
def terazi():                                                             # 30 x 28 x 42 cm; kol ve kefeler ayrı
    ku((0,0,.050),(.31,.27,.028),'meseu');[tor((sx*.135,sy*.115,0),(0,0,1),[(0,.004),(.010,.008),(.012,.016),(.020,.016),(.022,.008),(.036,.008)],'pirinc',12) for sx in(-1,1) for sy in(-1,1)]
    W,D,H=.286,.246,.345;z=.064;[ku((sx*W/2,sy*D/2,z+H/2),(.016,.016,H),'alu') for sx in(-1,1) for sy in(-1,1)]
    for zz in(z+.008,z+H): [ku((0,sy*D/2,zz),(W+.016,.016,.014),'alu') for sy in(-1,1)];[ku((sx*W/2,0,zz),(.016,D,.014),'alu') for sx in(-1,1)]
    ku((0,0,z+H+.008),(W+.02,D+.02,.004),'alu');[tor((sx*W/2,sy*D/2,z+H+.010),(0,0,1),[(0,.006),(.006,.005),(.007,.001)],'pirinc',8) for sx in(-1,1) for sy in(-1,1)]
    tor((0,0,z),(0,0,1),[(0,.030),(.006,.030),(.008,.018),(.016,.012),(.225,.0095),(.232,.014),(.240,.014),(.243,.006),(.256,.005)],'pirinc',18);tor((0,-D/2-.012,.050),(0,-1,0),[(0,.007),(.010,.007),(.011,.017),(.018,.017),(.019,.001)],'pirinc',18);ku((0,-.020,z+.038),(.036,.003,.026),'beyaz')
def mikroskop():
    ku((0,.03,.012),(.115,.17,.024),'siyah');boru([(0,.095,.02),(0,.105,.10),(0,.085,.18),(0,.045,.22)],.017,'siyah',10);ku((0,.02,.105),(.10,.095,.010),'siyah');tor((0,.015,.155),(0,-.32,.95),[(0,.012,'alu'),(.03,.014,'alu'),(.032,.018),(.115,.018),(.117,.013,'alu'),(.150,.013,'alu'),(.152,.015),(.165,.015),(.166,.009,'su_cam'),(.165,.001,'su_cam')],'siyah',16);tor((0,.018,.125),(0,0,1),[(0,.006),(.030,.010)],'alu',12);tor((0,.020,.058),(0,-.4,.9),[(0,.022),(.006,.022),(.007,.019,'su_cam'),(.007,.001,'su_cam')],'siyah',16);[tor((s*.020,.092,.12),(s,0,0),[(0,.007),(.010,.007),(.011,.019),(.024,.019),(.025,.001)],'alu',14) for s in(-1,1)]
def sehpa(n=6):                                                           # tüp standı
    for zz in(.012,.085): ku((0,0,zz),(.045*n,.055,.010),'meseu')
    [ku((s*.0225*n,0,.045),(.010,.055,.09),'meseu') for s in(-1,1)]
    for i in range(n): x=.040*(i-(n-1)/2);c=('sari_c','su_cam','kahve_c','su_cam','mor_c','su_cam')[i%6];tor((x,0,.018),(0,0,1),[(0,.001,c),(.003,.007,c),(.045+.012*(i%3),.008,c),(.046+.012*(i%3),.008),(.125,.008),(.126,.0095),(.127,.007)],'su_cam',10)
def raf_(L,z,y):                                                          # duvar rafı ve şişeleri; yüzü -Y
    ku((0,y-.10,z),(L,.20,.022),'meseu');[boru([(x,y-.005,z-.16),(x,y-.17,z-.012)],.007,'gri',6) for x in(-L/2+.12,L/2-.12)]
PX=math.pi;ZM=.92;YB=HY-.795
yer(ocak,2.55,HY-.86,0,0);yer(lambda:tz(1),.60,YB,0,0);yer(lambda:tz(0),-1.24,YB,0,0)
[yer(lambda s=s:tz(s),x,-HY+.795,0,PX) for x,s in((1.30,0),(-.52,0))]
for i in range(3): yer(evrak,-1.86-.395*i,-HY+.66,0,PX)
yer(mikroskop,-1.55,HY-.47,ZM,-.15);yer(acikdefter,-1.02,HY-.68,ZM,.06);yer(lambam,-1.98,HY-.14,ZM+.05,.35);yer(sehpa,-.55,HY-.30,ZM,.05);beher(.18,HY-.28,ZM,.040,.10,'su_cam',.4);beher(1.10,HY-.42,ZM,.050,.12);erlen(1.24,HY-.30,ZM,'su_cam')
YER['terazi']=(-.30,-HY+.42,ZM);yer(terazi,-.30,-HY+.42,ZM,PX);yer(santrifuj,1.62,-HY+.44,ZM,PX-.12);yer(sehpa,1.08,-HY+.36,ZM,PX+.1);YER['santrifuj']=(1.62,-HY+.44,ZM)
kupa(.52,-HY+.60,ZM,2.4);panoc(.30,-HY+.50,ZM,PX+.12);kalem(.10,-HY+.62,ZM,1.0);yer(tabure,-.30,-1.25,0,.5);yer(tabure,-1.30,1.15,0,1.2);yer(tabure,1.45,-1.20,0,.2)
for y_,a_,x_,L in((HY,0,-.40,3.2),(-HY,PX,.40,3.0)):
    for z_ in(1.62,2.02): yer(lambda z_=z_:raf_(L,z_,0),x_,y_-(.0 if a_==0 else 0),0,a_)
    for z_ in(1.631,2.031):
        x=x_-L/2+.14
        while x<x_+L/2-.10:
            if rl.uniform()<.80: k=int(rl.integers(5));(sise(x,y_-(.10 if a_==0 else -.10),z_,('kahve_c','su_cam','kahve_c','sari_c','mor_c')[k],rl.uniform(.14,.24),rl.uniform(.028,.042)) if k else erlen(x,y_-(.10 if a_==0 else -.10),z_,'su_cam'))
            x+=rl.uniform(.085,.15)
[yer(lambda i=i:raf((('m_guc','m_kayit','m_yama','m_dugme','m_sigorta','m_kayit','m_yama','m_guc','m_bos','m_bos'),)[0]),HX-.66,-1.0,0,-PX/2) for i in range(0)]
tor((HX,.95,2.34),(-1,0,0),[(0,.175),(.045,.175),(.050,.160)],'alu',30);o_=np.linspace(0,2*math.pi,41)[:-1];q([(HX-.0505,.95-.172*math.cos(a),2.34+.172*math.sin(a)) for a in o_[::-1]][::-1],[bol('saatb',.5+.48*math.cos(a),.5-.48*math.sin(a)) for a in o_[::-1]][::-1]);YER['saat']=(HX-.055,.95,2.34)
ku((-HX+.012,-.55,1.52),(.012,.34,.46),'meseu');yzc((-HX+.020,-.70,1.32),(0,.30,0),(0,0,.40),'kural');tor((-HX+.40,-1.45,0),(0,0,1),[(0,.15),(.02,.155),(.34,.175),(.345,.170),(.02,.15,'siyah')],'gri',22)
for y in(-.35,-.10,.15): boru([(-HX+.02,y,2.86),(HX-.02,y,2.86)],.022,'alu',8)
for i in range(3): yer(evrak,HX-.66,-1.10+.395*i,0,-PX/2)
exec(S1[LAB_['l']:])
