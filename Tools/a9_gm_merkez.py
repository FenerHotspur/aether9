# GÖREV KONTROL MERKEZİ: kontrol binası. Sahibin 26 Aralık paftaları (mimari_kiti 28, 29, 31-36; atolye_elektrik 15) -> Paket/Merkez/T_GM_Esya.png + /tmp/t/gm.blend
#   python3 Tools/a9_gm_merkez.py;  python3 Tools/a9_oda_pisir.py gm pisir     Oda 11,4 x 8,4 x 3,42 m; sıfır ortası; +X projeksiyon duvarı. Kapı -X duvarında, y = 0.
# Taban araçları bilgisayar odasından (a9_bi_bilgi.py) alınır. Projeksiyon camı ve oyuncunun koltuğu ayrı parçadır.
R0='/home/claude/aether9/';B0=open(R0+'Tools/a9_bi_bilgi.py',encoding='utf-8').read()
B0=B0.replace("'Paket/Bilgisayar/'","'Paket/Merkez/'").replace('"Paket/Bilgisayar/"','"Paket/Merkez/"').replace('T_BI_Esya','T_GM_Esya').replace('HX,HY,ZT=4.0,2.6,3.05")','HX,HY,ZT=5.7,4.2,3.42")')
i1=B0.index("Z=oku('06_vct_zemin')");i2=B0.index("B=oku('10_bant_dolabi')");i3=B0.index("La=oku('03_floresan')");i4=B0.index("yazili('levha'");i5=B0.index("# tavan: 60 cm'lik");i6=B0.index("MS=R0+");i7=B0.index("exec(S0[BOL_['a']:BOL_['b']])")
exec(B0[:i1]+B0[B0.index("P_=oku('02_yangin_kapisi')"):i2])
AT=R0+'Kaynak_Varliklar/Paketler_2612/atolye_elektrik/asil/'
def temizle(I,D):                                                                      # paftadaki kurum adları ve okunmayan etiketler
    m=np.zeros(I.shape[:2],'uint8');[cv2.rectangle(m,a[:2],a[2:],255,-1) for a in D if len(a)==4 and a[0]!='c'];[(cv2.line(m,a[1],a[2],255,11),cv2.circle(m,a[1],11,255,-1)) for a in D if a[0]=='c'];return cv2.inpaint(I,m,7,cv2.INPAINT_TELEA)
Cn=temizle(cv2.imread(AT+'15_mocr_konsol.jpg'),[(1360,766,1480,792),(1684,694,1800,732),(1700,908,1780,944),(1736,762,1808,794),(1376,970,1424,994),(1430,944,1466,964),(602,810,656,828),('c',(552,970),(620,1204)),('c',(877,1028),(816,1206)),('c',(504,505),(552,370))])
b_=lambda x0,y0,x1,y1,w,h,I=Cn:cv2.resize(I[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC)
ek('kon_ust',b_(164,490,660,694,1240,510),120);ek('kon_serit',b_(192,692,634,752,1105,150),110);ek('kon_yan',b_(776,490,1240,806,696,474),140);ek('kon_ark',b_(1330,488,1836,800,760,470),140);ek('kon_dudak',b_(136,800,686,832,900,52),140);ek('kon_alt',b_(200,840,622,1060,620,324),160);ek('kon_yalt',b_(784,806,1088,1080,400,360),160)
ek('yesil_e',np.float32(Cn[700:760,820:900].reshape(-1,3).mean(0))*(1+.05*ncd(200,200,40))[...,None],140);ek('gri_e',np.float32(Cn[900:960,820:880].reshape(-1,3).mean(0))*(1+.05*ncd(200,200,40))[...,None],160)
ms=np.float32((62,62,60))*(1+.06*ncd(200,620,30)+.05*ncd(200,620,3))[...,None];cv2.circle(ms,(470,90),34,(58,66,84),3,cv2.LINE_AA);ms=cv2.GaussianBlur(ms.astype('f'),(0,0),.8);ek('laminat',ms,120)
T3=oku('31_asma_tavan');ek('tv_a',cv2.resize(T3[73:361,73:361],(360,360),interpolation=cv2.INTER_CUBIC),215);ek('tv_b',cv2.resize(T3[73:361,361:649],(360,360),interpolation=cv2.INTER_CUBIC),215);ek('tv_l',cv2.resize(T3[649:937,937:1225],(360,360),interpolation=cv2.INTER_CUBIC),215);ek('menfez',cv2.resize(T3[361:649,361:649],(400,400),interpolation=cv2.INTER_CUBIC),150)
ar_=np.clip(T3[361:649,649:937].astype('f')*1.5,0,255);ek('armatur',cv2.resize(ar_,(300,300)),40)
Zk=oku('32_yukseltilmis_zemin')[414:1033,49:668].astype('f');dz=cv2.GaussianBlur(Zk.mean(2),(0,0),120)[...,None];Zk=Zk/dz*dz.mean();ek('karo',cv2.resize(Zk,(760,760),interpolation=cv2.INTER_CUBIC),118)
C9=oku('29_cam_bolme');ek('bol_alt',cv2.resize(C9[687:905,97:832],(980,290),interpolation=cv2.INTER_CUBIC),140);ek('bol_sup',C9[906:938,97:832],150);ek('bol_ust',C9[178:206,97:832],140);ek('alum',C9[326:338,110:820],95)
Pr=oku('34_projeksiyon_ekrani');ek('cer_y',Pr[323:341,100:820],110);ek('cer_ic',Pr[345:366,140:780],120);ek('cer_alt',Pr[704:738,130:790],130)
K9=oku('33_operator_koltugu');ek('kol_sirt',cv2.resize(K9[214:456,200:540],(480,342),interpolation=cv2.INTER_CUBIC),105);ek('kol_otur',cv2.resize(K9[1060:1200,560:980],(480,300),interpolation=cv2.INTER_CUBIC),100);ek('kol_on',cv2.resize(K9[548:622,170:570],(480,90),interpolation=cv2.INTER_CUBIC),105);ek('kol_ark',cv2.resize(K9[218:490,1400:1788],(480,336),interpolation=cv2.INTER_CUBIC),140);ek('dokme',K9[1070:1130,1640:1800],90)
H9=oku('35_kulaklik');ek('kulak',cv2.resize(H9[380:606,830:1022],(200,236)),110)
yazili('levha',760,150,(34,36,36),lambda I:(I(380,46,'MISSION CONTROL',62,(226,224,212)),I(380,108,'QUIET, PLEASE.  SOMEBODY IS VERY FAR AWAY.',26,(206,170,90))),120)
for i,(k_,a_) in enumerate((('FLIGHT','He says yes'),('CAPCOM','Does the talking'),('GUIDANCE','Where we are'),('RECOVERY','Where they land'),('SURGEON','How they feel'),('POWER','What is left'),('TRACKING','Who can hear'),('NETWORK','Who is awake'))): yazili('ist%d'%i,330,84,(36,38,40),lambda I,k_=k_,a_=a_:(I(165,30,k_,36,(230,228,214)),I(165,64,a_,18,(196,168,104))),110)
yazili('liste',300,400,(232,228,210),lambda I:([I(150,36+34*i,t,z_k,(34,36,38)) for i,(t,z_k) in enumerate((('BEFORE A PASS',30),('1  Headset on',22),('2  Loop open',22),('3  Look at the board',22),('4  Breathe',22),('',18),('AFTER A PASS',30),('1  Write it down',22),('2  Say thank you',22),('3  Breathe again',22)))]),205)
def saat_(I):
    d=I.d;d.ellipse([4,4,395,395],fill=(146,148,148));d.ellipse([16,16,383,383],fill=(40,42,44));d.ellipse([30,30,369,369],fill=(226,218,192))
    for i in range(60): t=i*math.pi/30;r1=126 if i%5==0 else 150;d.line([(200+r1*math.sin(t),200-r1*math.cos(t)),(200+160*math.sin(t),200-160*math.cos(t))],fill=(34,34,34),width=9 if i%5==0 else 3)
yazili('saatb',400,400,(214,216,214),saat_,70)
exec(B0[i6:B0.index("exec(S0[BOL_['a']:BOL_['b']])")]);exec(S0[BOL_['a']:BOL_['b']]);cv2.imwrite(K+'T_GM_Esya.png',A);exec(S0[S0.index('exec(h0[h0.index('):S0.index('# ================================================ kabuk')])
KY=0.;YER={}
j=B0.index("def yzc(");exec(B0[j:B0.index("duvar((-HX,-HY,0)")].replace('3.05','3.42'))
duvar((-HX,-HY,0),(1,0,0),2*HX);duvar((HX,HY,0),(-1,0,0),2*HX,ofs=1.);duvar((HX,-HY,0),(0,1,0),2*HY,ofs=2.);duvar((-HX,HY,0),(0,-1,0),HY-.5,ofs=3.);duvar((-HX,-.5,0),(0,-1,0),HY-.5,ofs=1.);duvar((-HX,.5,0),(0,-1,0),1.,2.12,ZT,ofs=2.)
for i in range(10):                                                                    # yükseltilmiş zemin: 120 cm'lik dörtlü, yönü değişerek
    for j_ in range(7):
        x0,y0=-HX+1.2*i,-HY+1.2*j_;w,h=min(1.2,HX-x0),min(1.2,HY-y0);R4=[((0,h/1.2),(w/1.2,h/1.2),(w/1.2,0),(0,0)),((1,1-h/1.2),(1-w/1.2,1-h/1.2),(1-w/1.2,1),(1,1))][(i+j_)%2];yzc((x0,y0,0),(w,0,0),(0,h,0),'karo',R4)
rt=np.random.default_rng(8);ISK=[];LAM={(3,3),(3,7),(3,11),(8,2),(8,5),(8,8),(8,11),(13,3),(13,7),(13,11)};MEN={(5,4),(5,9),(11,4),(11,9),(16,7)}
for i in range(19):
    for j_ in range(14):
        ad='armatur' if (i,j_) in LAM else 'menfez' if (i,j_) in MEN else 'tv_l' if (i,j_)==(10,12) else ('tv_a','tv_b')[int(rt.integers(2))];x0,y0=-HX+.6*i,-HY+.6*j_;k_=int(rt.integers(4)) if ad[:2]=='tv' else 0;Uu=[(0,0),(1,0),(1,1),(0,1)];Uu=Uu[k_:]+Uu[:k_]
        q([(x0,y0+.6,ZT),(x0+.6,y0+.6,ZT),(x0+.6,y0,ZT),(x0,y0,ZT)],[bol(ad,*t) for t in Uu])
        if ad=='armatur': ISK.append((x0+.3,y0+.3,ZT-.05,.5))
        if ad=='menfez':
            for r_,z_ in((.22,.018),(.15,.026),(.085,.034)): [ku((x0+.3+sx*r_,y0+.3+sy*r_,ZT-z_/2),((.010 if sx else 2*r_),(.010 if sy else 2*r_),z_),'beyaz') for sx,sy in((1,0),(-1,0),(0,1),(0,-1))]
for o,u,L in(((-HX,-HY+.012,0),(1,0,0),2*HX),((HX,HY-.012,0),(-1,0,0),2*HX),((HX-.012,-HY,0),(0,1,0),2*HY),((-HX+.012,-.56,0),(0,-1,0),HY-.56),((-HX+.012,HY,0),(0,-1,0),HY-.56)):
    x=0.
    while x<L-1e-6: d=min(4.,L-x);yzc(np.array(o,float)+np.array(u,float)*x,np.array(u,float)*d,(0,0,.10),'supur',((0,1),(d/4,1),(d/4,0),(0,0)));x+=d
j=B0.index("yzc((-HX+.012,KY-.44,0)");exec(B0[j:B0.index("exec(S0[BOL_['c']:BOL_['d']])")].replace("ku((-HX+.012,KY,2.36),(.02,.80,.20),'siyah');yzc((-HX+.024,KY-.38,2.27),(0,.76,0),(0,0,.18),'levha')","ku((-HX+.012,KY,2.40),(.02,1.08,.24),'siyah');yzc((-HX+.024,KY-.52,2.295),(0,1.04,0),(0,0,.205),'levha')"))
exec(S0[BOL_['c']:BOL_['d']]);exec(B0[B0.index("def daire("):B0.index("kupa(-.72")])
# ================================================ paftadan parçalar; yüzleri -Y
def konsol(n):                                                                        # 110 x 95 x 118 cm; ölçü yan görünüşten
    sy,sz=.95/286,1.18/395;Yk=lambda p:(769-p)*sy;Zk_=lambda p:(697-p)*sz;W=1.10
    ust=[(608,303),(511,318),(482,455),(482,498)];P=[(769,494),(769,447),(662,447),(632,405),(608,303),(511,318),(482,455),(482,498),(716,502)];p3=[(Yk(a),Zk_(b)) for a,b in P]
    for s in(-1,1):
        uv=lambda a,b:bol('kon_yan',(a-482)/288.,(b-304)/196.);Q=[((s*W/2,Yk(a),Zk_(b)),uv(a,b)) for a,b in P];Q=Q if s<0 else Q[::-1]
        # içbükey çokgen: iki dışbükey parça
        for ix in((0,1,2,7,8),(2,3,4,5,6,7)):
            T=[((s*W/2,Yk(P[i][0]),Zk_(P[i][1])),uv(*P[i])) for i in ix];T=T if s<0 else T[::-1];q([t[0] for t in T],[t[1] for t in T])
        uv2=lambda a,b:bol('kon_yalt',(a-486)/190.,(b-500)/170.);T=[((s*(W/2-.02),Yk(a),Zk_(b)),uv2(a,b)) for a,b in((676,500),(486,500),(486,672),(630,672))];T=T if s<0 else T[::-1];q([t[0] for t in T],[t[1] for t in T])
        ku((s*(W/2-.05),(Yk(716)+Yk(491))/2,Zk_(690)),(.09,Yk(491)-Yk(716),.045),'gri_e')
    def yz(a,b,ad,k0=0.,k1=1.,w=W): q([(-w/2,Yk(a[0]),Zk_(a[1])),(w/2,Yk(a[0]),Zk_(a[1])),(w/2,Yk(b[0]),Zk_(b[1])),(-w/2,Yk(b[0]),Zk_(b[1]))],[bol(ad,*t) for t in((0,k1),(1,k1),(1,k0),(0,k0))])
    yz((769,494),(769,447),'kon_dudak');yz((769,447),(662,447),'laminat');yz((662,447),(632,405),'kon_serit');yz((632,405),(608,303),'kon_ust');yz((608,303),(511,318),'yesil_e');yz((716,502),(769,494),'yesil_e');yz((630,672),(676,500),'kon_alt',w=W-.04)
    q([(-W/2,Yk(716),Zk_(502)),(-W/2,Yk(482),Zk_(498)),(W/2,Yk(482),Zk_(498)),(W/2,Yk(716),Zk_(502))],[bol('gri_e',*t) for t in((0,1),(0,0),(1,0),(1,1))])
    q([(W/2,Yk(482),Zk_(498)),(-W/2,Yk(482),Zk_(498)),(-W/2,Yk(482),Zk_(455)),(W/2,Yk(482),Zk_(455))],[bol('kon_ark',*t) for t in((0,1),(1,1),(1,.79),(0,.79))]);q([(W/2,Yk(482),Zk_(455)),(-W/2,Yk(482),Zk_(455)),(-W/2,Yk(511),Zk_(318)),(W/2,Yk(511),Zk_(318))],[bol('kon_ark',*t) for t in((0,.79),(1,.79),(1,0),(0,0))])
    q([(W/2-.02,Yk(486),0.02),(-W/2+.02,Yk(486),.02),(-W/2+.02,Yk(486),Zk_(498)),(W/2-.02,Yk(486),Zk_(498))],[bol('gri_e',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    # kabarık parçalar: ekran çerçevesi, kulplar, düğmeler, etiket
    e0=np.array((0,Yk(632),Zk_(405)));e1=np.array((0,Yk(608),Zk_(303)));vv=e1-e0;nn=np.cross((1,0,0),vv);nn/=np.linalg.norm(nn);F_=lambda u,v,d=0.:tuple(e0+vv*v+np.array((1,0,0))*(u-.5)*W+nn*d)
    up=lambda px:(px-164)/496.;vp=lambda py:1-(py-490)/204.
    for a,b in(((224,520),(416,520)),((416,520),(416,668)),((416,668),(224,668)),((224,668),(224,520))): boru([F_(up(a[0]),vp(a[1]),.004),F_(up(b[0]),vp(b[1]),.004)],.0085,'siyah',7)
    for x in(212,456): boru([F_(up(x),vp(568),0),F_(up(x),vp(570),.030),F_(up(x),vp(636),.030),F_(up(x),vp(638),0)],.006,'alu',7)
    for x in(498,545,590):
        for y in(620,664): tor(F_(up(x),vp(y)),tuple(nn),[(0,.018),(.004,.018),(.005,.013),(.020,.012),(.021,.001)],'siyah',14)
    ku((0,Yk(560),Zk_(303)+.028),(.36,.012,.092),'siyah');yuz('ist%d'%n,.35,.088,Yk(560)-.0075,Zk_(303)-.016)
def koltuk():                                                                         # 60 x 58 x 84; sıfır ayağın ortası, yüzü -Y (oturan -Y'ye bakar)
    zt=.46
    def yastik(c,w,d,h,ust,yan,r=.05,egim=0.,dik=False):
        n=6;L=[];ko=[]
        for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
            for j in range(n): a=math.radians(a0+90*j/(n-1));ko.append((sx*(w/2-r)+r*math.cos(a),sy*(d/2-r)+r*math.sin(a)))
        m=len(ko);T=(lambda x,y,z:(c[0]+x,c[1]-z*1.+math.sin(egim)*y,c[2]+y)) if dik else (lambda x,y,z:(c[0]+x,c[1]+y,c[2]+z))
        hl=[(1.,0.),(1.02,h*.35),(1.0,h*.75),(.93,h*.96)]
        P=[[T(x*k,y*k,z) for x,y in ko] for k,z in hl]
        for a,b in zip(P,P[1:]):
            for i in range(m): Q=[a[i],a[(i+1)%m],b[(i+1)%m],b[i]];q(Q,[bol(yan,*t) for t in((i/m,1),((i+1)/m,1),((i+1)/m,.0),(i/m,.0))])
        q(P[-1],[bol(ust,.5+x/w*.93,.5-y/d*.93) for x,y in ko]);q(P[0][::-1],[bol('gri_e',.5+x/w*.5,.5-y/d*.5) for x,y in ko][::-1])
    yastik((0,-.02,zt-.055),.50,.46,.105,'kol_otur','kol_on',.07);ku((0,-.02,zt-.068),(.48,.44,.03),'gri_e')
    yastik((0,.245,.735),.44,.32,.055,'kol_sirt','kol_on',.07,-.20,True);q([(.215,.262,.565),(-.215,.262,.565),(-.215,.300,.895),(.215,.300,.895)][::1],[bol('kol_ark',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for s in(-1,1):
        boru([(s*.205,.200,.40),(s*.205,.245,.58),(s*.205,.275,.74)],.014,'gri_e',6);boru([(s*.225,.262,.66),(s*.275,.20,.665),(s*.285,-.08,.672),(s*.283,-.155,.645),(s*.262,-.115,.40)],.011,'alu',7);boru([(s*.284,.12,.684),(s*.286,-.06,.690),(s*.285,-.145,.676),(s*.284,-.168,.640)],.021,'siyah',9)
    tor((0,.01,.225),(0,0,1),[(0,.018),(.17,.018)],'celik',14);ku((0,.0,.372),(.13,.20,.045),'siyah');boru([(0,-.10+.0,.345),(0,-.13,.30)],.014,'celik',8);tor((0,-.13,.302),(0,-.25,-1),[(0,.022),(.016,.022)],'siyah',12);tor((0,.01,.205),(0,0,1),[(0,.052),(.018,.050),(.034,.030)],'dokme',20)
    for a in(45,135,225,315):
        c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a));boru([(c_*.03,.01+s_*.03,.205),(c_*.14,.01+s_*.14,.180),(c_*.275,.01+s_*.275,.118)],[.030,.024,.017] if 0 else .021,'dokme',7);boru([(c_*.275,.01+s_*.275,.125),(c_*.275,.01+s_*.275,.075)],.011,'celik',7);tor((c_*.285-.012*s_,.01+s_*.285+.012*c_,.032),(s_,-c_,0),[(0,.010),(0,.032),(.024,.032),(.024,.010)],'siyah',16)
def kulaklik_(kutu_=True):                                                             # masada yatar: bant, tek kulak, mikrofon, bas-konuş kutusu ve kıvrımlı kordon
    boru([(-.085,0,.012),(-.080,.05,.018),(-.045,.095,.022),(0,.108,.022),(.045,.095,.022),(.080,.05,.018),(.085,0,.014)],.008,'siyah',7);tor((.088,-.01,.0),(0,0,1),[(0,.036,'siyah'),(.016,.040,'siyah'),(.020,.036),(.040,.026),(.046,.001)],'kulak',18);ku((-.088,-.005,.012),(.03,.04,.018),'siyah');boru([(.09,-.03,.035),(.07,-.09,.030),(.02,-.125,.024),(-.02,-.13,.022)],.0028,'alu',6);tor((-.018,-.13,.022),(-1,-.05,0),[(0,.006),(.004,.011),(.028,.011),(.034,.005)],'siyah',10)
    ku((.24,.02,.022),(.075,.12,.042),'gri_e');tor((.24,.0,.043),(0,0,1),[(0,.011,'celik'),(.004,.011,'celik'),(.004,.008),(.012,.008),(.0125,.001)],'kirmizi',14)
    n=150;boru([(.125+.10*t+.0,-.02-.05*math.sin(t*math.pi)+.0065*math.cos(t*2*math.pi*26),.0085+.0065*math.sin(t*2*math.pi*26)) for t in np.linspace(0,1,n)],.0019,'siyah',4)
def bolme(cam=True):                                                                   # 300 x 12 x 300; camı ayrı parça (SM_GM_Cam)
    W=3.;zf=lambda v:(938-v)/253.33;ku((0,0,.56),(W-.004,.10,.90),'gri_e')
    for s in(-1,1): o=.052*s;Q=[(-W/2*s*-1,o,.12),(W/2*s*-1,o,.12),(W/2*s*-1,o,1.0),(-W/2*s*-1,o,1.0)];q(Q if 1 else Q,[bol('bol_alt',*t) for t in((0,1),(1,1),(1,0),(0,0))]);Q=[(W/2*s,o*1.12,.0),(-W/2*s,o*1.12,.0),(-W/2*s,o*1.12,.125),(W/2*s,o*1.12,.125)];q(Q,[bol('bol_sup',*t) for t in((0,1),(1,1),(1,0),(0,0))]);Q=[(W/2*s,o*1.1,2.885),(-W/2*s,o*1.1,2.885),(-W/2*s,o*1.1,3.0),(W/2*s,o*1.1,3.0)];q(Q,[bol('bol_ust',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for x in(-1.47,-.487,.487,1.47): ku((x,0,1.945),(.055,.066,1.88),'alum')
    for z in(1.03,2.43,2.86): ku((0,0,z),(W-.01,.060,.050),'alum')
    ku((0,0,2.942),(W,.114,.112),'gri_e');ku((0,0,3.21),(W,.10,.42),'gri_e')
# ================================================ yerleşim (konsollar +X'e, ekrana bakar: yüzleri -X)
PX=math.pi;YONK=-PX/2                                                                  # yer(): yüzü -Y olan parça; konsolun yüzü operatöre, -X'e
KN=[]
for r,(x0,n0) in enumerate(((1.55,0),(-1.25,4))):
    for k in range(4): y0=-2.55+1.70*k;yer(lambda n=n0+k:konsol(n),x0,y0,0,YONK);KN.append((x0,y0))
YER['konsol']=KN;OY=[]
for i,(x0,y0) in enumerate(KN):
    a=YONK+PX+(.0,.35,-.2,.12,-.3,.15,.05,-.12)[i];xk,yk=x0-.42+(0,-.06,.03,0,-.10,.02,0,-.04)[i],y0+(.03,-.05,.0,.06,.04,0,-.06,.02)[i]
    if i==6: OY=[round(xk,3),round(yk,3)];continue                                    # oyuncunun koltuğu ayrı parça
    yer(koltuk,xk,yk,0,a)
YER['koltuk']=OY
for i in(0,2,3,5,7): x0,y0=KN[i];yer(kulaklik_,x0+.17,y0+(.12,-.20,.1,.2,-.1)[(0,2,3,5,7).index(i)],.7480,YONK+(.2,-.3,.1,.4,-.2)[(0,2,3,5,7).index(i)])
ZM=.748
for x_,y_,a_ in((1.70,-2.93,.4),(1.68,.42,2.),(-1.10,-1.18,1.2)): kupa(x_,y_,ZM,a_)
kulluk(-1.08,-2.95,ZM,.3);panoc(1.72,-.55,ZM,YONK);kalem(1.66,-.70,ZM,.9);panoc(-1.10,2.22,ZM,YONK+.15);krono(1.70,2.10,ZM,YONK);termos(-1.02,.45,ZM,.6)
# projeksiyon ekranı: +X duvarı, altı 0,95 m
SX=HX-.02;ZA=.86;Wc,Hc=4.8,2.4
for s in(-1,1): ku((SX-.20,s*(Wc/2-.075),ZA+Hc/2),(.40,.15,Hc),'cer_y');ku((SX-.20,0,ZA+Hc/2+s*(Hc/2-.075)),(.40,Wc,.15),'cer_y')
yi,zi,yd,zd=Wc/2-.34,Hc/2-.31,Wc/2-.15,Hc/2-.15;zc=ZA+Hc/2
for a,b in(((-1,-1),(-1,1)),((-1,1),(1,1)),((1,1),(1,-1)),((1,-1),(-1,-1))):
    ad='cer_alt' if a[1]<0 and b[1]<0 else 'cer_ic';Q=[(SX-.40,a[0]*yd,zc+a[1]*zd),(SX-.40,b[0]*yd,zc+b[1]*zd),(SX-.10,b[0]*yi,zc+b[1]*zi),(SX-.10,a[0]*yi,zc+a[1]*zi)];q(Q,[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))]);q(Q[::-1],[bol(ad,*t) for t in((0,0),(1,0),(1,1),(0,1))])
ku((SX-.47,0,ZA+.10),(.16,Wc-.2,.018),'cer_y');YER['ekran']=(SX-.105,0.,zc,2*yi,2*zi)
ku((SX-.012,0,zc),(.02,Wc-.4,Hc-.4),'gri_e')
# ekranın üstünde üç saat: yerel, görev, uçuş
for i,(y_,_) in enumerate(((-1.6,0),(0,0),(1.6,0))): tor((HX,y_,3.335-.0),(-1,0,0),[(0,.001)],'alu',4) if 0 else None
tor((HX,-3.35,2.45),(-1,0,0),[(0,.175),(.045,.175),(.050,.160)],'alu',30);o_=np.linspace(0,2*math.pi,41)[:-1];q([(HX-.0505,-3.35-.172*math.cos(a),2.45+.172*math.sin(a)) for a in o_[::-1]][::-1],[bol('saatb',.5+.48*math.cos(a),.5-.48*math.sin(a)) for a in o_[::-1]][::-1]);YER['saat']=(HX-.055,-3.35,2.45)
# cam bölme: arka galeri
for y0 in(-2.70,2.70): yer(bolme,-3.55,y0,0,PX/2)
YER['cam']=(-3.55,[-2.70,2.70])
for s in(-1,1): ku((-3.55,s*1.215,1.71),(.10,.03,3.42),'gri_e')
ku((-3.55,0,3.06),(.10,2.40,.72),'gri_e')
for y0 in(-3.3,-2.65,-2.0,2.0,2.65,3.3): yer(koltuk,-4.75,y0,0,PX/2+PX+(.1 if y0>0 else -.05)) if abs(y0)!=2.65 else yer(koltuk,-4.70,y0,0,PX/2+PX)
ku((-HX+.012,-2.3,1.55),(.012,.34,.46),'meseu');yzc((-HX+.020,-2.45,1.35),(0,.30,0),(0,0,.40),'liste')
tor((-HX+.40,-3.8,0),(0,0,1),[(0,.15),(.02,.155),(.34,.175),(.345,.170),(.02,.15,'siyah')],'gri',22)
YER['daktilo']=(3.55,3.45)
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F),YER);json.dump(YER,open('/tmp/t/gm_yer.json','w'))
k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_GM_Oda").replace("M_AO_Esya","M_GM_Esya").replace("/tmp/t/ao.blend","/tmp/t/gm.blend"));json.dump(ISK,open('/tmp/t/gm_isik.json','w'))
# ---- ayrı parçalar: oyuncunun koltuğu (T_GM_Esya), bölmenin camı, projeksiyon yüzü
def ver(ad,uvn=1):
    m_=bpy.data.meshes.new(ad);m_.from_pydata([tuple(100*np.array(p)) for p in V],[],F);l_=m_.uv_layers.new(name='UV0');l_.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());m_.materials.append(bpy.data.materials.new('M_'+ad));o_2=bpy.data.objects.new(ad,m_);bpy.context.scene.collection.objects.link(o_2)
    bm_=bmesh.new();bm_.from_mesh(m_);bmesh.ops.remove_doubles(bm_,verts=bm_.verts,dist=1e-4);bm_.to_mesh(m_);bm_.free();[setattr(p,'use_smooth',False) for p in m_.polygons];bpy.ops.object.select_all(action='DESELECT');o_2.select_set(True);bpy.context.view_layer.objects.active=o_2
    bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,len(F));V.clear();F.clear();U.clear()
V.clear();F.clear();U.clear();koltuk();ver('SM_GM_Koltuk')
for y0 in(-2.70,2.70):
    for x in(-.978,0,.978):
        for z0,z1 in((1.055,2.405),(2.455,2.835)): q([(-3.55,y0+x-.46,z0),(-3.55,y0+x+.46,z0),(-3.55,y0+x+.46,z1),(-3.55,y0+x-.46,z1)],[(0,1),(1,1),(1,0),(0,0)])
ver('SM_GM_Cam')
X_,Y_,Z_,W_,H_=YER['ekran'];q([(X_,W_/2,Z_-H_/2),(X_,-W_/2,Z_-H_/2),(X_,-W_/2,Z_+H_/2),(X_,W_/2,Z_+H_/2)],[(0,1),(1,1),(1,0),(0,0)]);ver('SM_GM_Ekran')
