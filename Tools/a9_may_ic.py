# MAY'ın içi (sahibin iç kiti A9_VEH_039_INT_01..03; Documentation/MAY.md). a9_may.py içinden çalışır: aynı eksen, ayrı doku (T_DV_MayIc.png, 2048).
# Dönem düzeltmesi: telsizin dijital ekranı yerine ibreli kadran; kemer tokası düz metal. Göstergeler oyundaki gerçek değeri gösterir: yazı yalnız kısa adlar.
U_='/mnt/user-data/uploads/';J1=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/yakit_kiti/asil/ic_1.jpg');J2=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/yakit_kiti/asil/ic_2.jpg');J3=cv2.imread(R+'Kaynak_Varliklar/Paketler_2612/yakit_kiti/asil/ic_3.jpg')
NI=2048;AI=np.zeros((NI,NI,4),'uint8');AI[:]=(120,126,126,150);YI={}
def ik(ad,t,x,y,a): h,w=t.shape[:2];assert x+w<=NI and y+h<=NI,(ad,x+w,y+h);AI[y:y+h,x:x+w,:3]=np.clip(t,0,255);AI[y:y+h,x:x+w,3]=np.clip(a,0,255);YI[ad]=(x,y,w,h)
def egri(I,Q,w,h): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(Q),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC)
DY=lambda p:(416.-p)/378.;DZ=lambda p:2.055-(p-370.)/378.                     # panelin düz görünüşü -> metre
KD=dict(hiz=(264,437,.093),yakit=(200,424,.049),isi=(327,424,.049),yag=(163,463,.049),amper=(365,463,.049))
# gösterge tablası: yakın çekimden düzeltildi (beş kadranın merkezi eşlendi); çizili ibreler kendi kadranlarımızın altında kalır
P0=(146,386,395,500);o_=4.2;HG,_=cv2.findHomography(np.float32([(485,1162),(317,1130),(632,1094),(225,1255),(717,1184)]),np.float32([((KD[k][0]-P0[0])*o_,(KD[k][1]-P0[1])*o_) for k in('hiz','yakit','isi','yag','amper')]))
ik('i_tabla',cv2.warpPerspective(J1,HG,(int((P0[2]-P0[0])*o_),int((P0[3]-P0[1])*o_)),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,0,120)
ik('i_torpido',egri(J1,[(1884,1080),(2408,1036),(2406,1254),(1892,1338)],720,320),1060,0,118)
ik('i_kapi',egri(J2,[(1140,176),(1594,176),(1594,540),(1140,540)],900,722),0,490,130)
ik('i_arkalik',egri(J2,[(96,192),(562,192),(562,384),(96,384)],900,372),1060,330,112);ik('i_oturak',egri(J2,[(196,1130),(640,1072),(752,1190),(196,1240)],520,300),1500,710,108);ik('i_onu',egri(J2,[(78,408),(574,408),(570,470),(84,470)],590,120),904,706,112)
ik('i_paspas',egri(J3,[(2112,300),(2532,300),(2532,466),(2112,466)],590,360),904,830,225)
def dz(c,m,h=180,w=280,pas=0.):
    t=np.float32(c)[None,None]*(1+m*g(h,w,14)+m*.6*g(h,w,1.6))[...,None]
    if pas: p=np.clip((g(h,w,2.2)+.6*g(h,w,7)-2.0)*1.4,0,.85)[...,None]*pas;t=t*(1-p)+np.float32((52,76,112))*p
    return t
i=0
for ad,c,al_,m,ps in(('i_gri',(132,138,136),112,.025,1.),('i_acik',(186,198,200),108,.022,.6),('i_siyah',(33,34,36),120,.05,0),('i_krom',(158,160,160),46,.05,.4),('i_celik',(98,104,106),96,.06,1.),('i_koyu',(50,54,54),200,.05,.5),('i_vinil',(92,116,136),150,.045,0),('i_deri',(94,102,112),120,.05,0),('i_lamba',(196,220,232),90,.02,0),('i_yesil',(92,116,112),130,.03,.6)): ik(ad,dz(c,m,pas=ps),(i%7)*288,1216+(i//7)*186,np.full((180,280),al_));i+=1
def yaz_(d,x,y,s,b,c=30): d.text((x,y),s,font=ImageFont.truetype(EL,b),fill=c,anchor='mm')
def kadran(ad,x,y,n,kisa,alt=None):                                           # kendi kadranlarımız: fildişi zemin, koyu çizgi
    Q=2;im=Image.new('RGB',(n*Q,n*Q),(222,216,200));d=ImageDraw.Draw(im);c=n*Q/2;r=c*.90;b=ad=='i_hiz';K_=8 if b else 4
    for q in range(K_*5+1):
        t_=math.radians(225-270*q/(K_*5)) if b else math.radians(150-120*q/(K_*5));u=q%5==0;d.line([(c+math.cos(t_)*r*(.80 if u else .89),c-math.sin(t_)*r*(.80 if u else .89)),(c+math.cos(t_)*r,c-math.sin(t_)*r)],fill=(34,32,28),width=int(c*.030 if u else c*.013))
        if b and u: yaz_(d,c+math.cos(t_)*r*.62,c-math.sin(t_)*r*.62,str(q*2),int(c*.19),(34,32,28))
    yaz_(d,c,c+r*(.50 if b else .46),kisa,int(c*(.15 if b else .25)),(34,32,28))
    if alt: yaz_(d,c-r*.62,c+r*.02,alt[0],int(c*.24),(34,32,28));yaz_(d,c+r*.62,c+r*.02,alt[1],int(c*.24),(34,32,28))
    t=np.asarray(im.resize((n,n),Image.LANCZOS))[...,::-1].astype('f');ik(ad,t*(1+.03*g(n,n,n/6))[...,None],x,y,64)
kadran('i_hiz',0,1600,420,'MPH');kadran('i_yakit',424,1600,220,'FUEL','EF');kadran('i_isi',648,1600,220,'TEMP','CH');kadran('i_yag',872,1600,220,'OIL','LH');kadran('i_amper',1096,1600,220,'AMPS','-+')
# telsiz: resimdeki gri yeşil kutu; dijital pencere yerine ışıklı ibreli kadran
t=dz((96,118,116),.03,240,420,.7);im=Image.fromarray(np.clip(t,0,255).astype('uint8')[...,::-1]);d=ImageDraw.Draw(im);d.rounded_rectangle([140,34,300,110],8,fill=(222,212,176),outline=(28,28,26),width=5)
for q in range(11): t_=math.radians(150-12*q);d.line([(220+math.cos(t_)*70,140-math.sin(t_)*88),(220+math.cos(t_)*(60 if q%5 else 54),140-math.sin(t_)*(78 if q%5 else 70))],fill=(30,28,24),width=3)
d.line([(220,108),(186,58)],fill=(150,30,20),width=3)
for x_,y_,r_ in((62,70,26),(362,66,17),(110,176,20),(188,176,24),(268,176,24),(352,176,28),(48,190,17)): d.ellipse([x_-r_,y_-r_,x_+r_,y_+r_],fill=(26,26,26),outline=(120,122,118),width=4);d.line([(x_,y_),(x_+r_*.6,y_-r_*.6)],fill=(210,210,200),width=3)
ik('i_telsiz',np.asarray(im)[...,::-1].astype('f'),1320,1600,130)
ik('i_gobek',egri(J1,[(1262,1072),(1392,1072),(1392,1200),(1262,1200)],220,220),1744,1600,80);ik('i_tavan',egri(J3,[(560,190),(960,170),(960,290),(620,300)],300,214),1744,1830,170)
cv2.imwrite(K+'T_DV_MayIc.png',AI)
ibol=lambda ad,a_,b_:(lambda x,y,w,h:((x+2+min(max(a_,0),1)*(w-4))/NI,1-(y+2+min(max(b_,0),1)*(h-4))/NI))(*YI[ad])
HI={}
def uvl(o,f): HI[o.name]=f;return o
IW=.905;ZB=1.035                                                               # iç yarım en, taban
def ic_kur():
    # döşeme, tünel, ön duvar
    uvl(kutu((-1.13,0,ZB-.012),(1.14,2*IW,.024),'i_paspas',0),lambda c,n:('i_paspas',.5-c.y/1.81,(c.x+1.7)/1.14));o=nes('fr',[(-.60,-IW,ZB),(-.60,IW,ZB),(-.40,IW,1.30),(-.40,-IW,1.30),(-.40,-IW,1.72),(-.40,IW,1.72)],[(0,1,2,3),(3,2,5,4)],'i_koyu');uvl(o,lambda c,n:('i_paspas',.5-c.y/1.81,(c.z-1.0)/.75))
    kesit([(-.40,[(.20,1.0),(.17,1.22),(.11,1.27),(0,1.28)]),(-.85,[(.19,1.0),(.16,1.16),(.10,1.20),(0,1.21)]),(-1.20,[(.17,1.0),(.15,1.07),(.09,1.10),(0,1.10)])],'i_koyu')
    # gösterge paneli: resimdeki kesit; üstü yuvarlak siper, altı içeri kaçar
    PR=[(-.395,2.045),(-.50,2.062),(-.60,2.060),(-.665,2.045),(-.690,2.020),(-.682,1.992),(-.655,1.978),(-.650,1.745),(-.665,1.715),(-.662,1.640),(-.640,1.612),(-.44,1.60)];n=len(PR);V=[];F=[];Y_=[-IW,-.80,-.30,.0,.30,.80,IW]
    for y in Y_: V+=[(x+(.03 if abs(y)>.85 else 0),y,z-(.045 if abs(y)>.85 and z>1.98 else 0)) for x,z in PR]
    for k in range(len(Y_)-1):
        for i in range(n-1): F.append((k*n+i,k*n+i+1,(k+1)*n+i+1,(k+1)*n+i))
    uvl(nes('gogus',V,F,'i_gri'),lambda c,n:('i_gri',(c.y*.62+.56),(c.z-1.6)*.9+(-.40-c.x)*1.3))
    y0,y1,z0,z1=DY(P0[2]),DY(P0[0]),DZ(P0[3]),DZ(P0[1]);uvl(kutu((-.660,(y0+y1)/2,(z0+z1)/2),(.020,y1-y0,z1-z0),'i_tabla',.004),lambda c,n,y0=y0,y1=y1,z0=z0,z1=z1:('i_tabla',(y1-c.y)/(y1-y0),(z1-c.z)/(z1-z0)))
    ty0,ty1,tz0,tz1=DY(697),DY(498),DZ(487),DZ(405);uvl(kutu((-.658,(ty0+ty1)/2,(tz0+tz1)/2),(.018,ty1-ty0,tz1-tz0),'i_torpido',.004),lambda c,n:('i_torpido',(ty1-c.y)/(ty1-ty0),(tz1-c.z)/(tz1-tz0)));don((-.668,DY(598),DZ(424)),'x',[(.004,-.022),(.013,-.020),(.013,0)],'i_krom',18)
    for k,(p,q,r_) in KD.items():
        y,z=DY(p),DZ(q);uvl(don((-.672,y,z),'x',[(r_*.94,-.001),(r_*.94,0)],'i_'+k,36),lambda c,n,y=y,z=z,r_=r_,k=k:('i_'+k,.5-(c.y-y)/(2*r_*.94),.5-(c.z-z)/(2*r_*.94)));don((-.672,y,z),'x',[(r_*.90,-.004),(r_*.95,-.012),(r_*1.05,-.012),(r_*1.10,-.002),(r_*1.10,.004)],'i_krom',36,True)
    for p,q in((109,512),(151,512),(181,512),(209,512),(238,512),(316,512),(345,512),(371,512),(416,512),(445,512),(474,512)): y,z=DY(p),DZ(q);don((-.668,y,z),'x',[(.013,-.004),(.013,.004)],'i_krom',14);don((-.668,y,z),'x',[(.004,-.040),(.011,-.038),(.012,-.026),(.005,-.022),(.005,0)],'i_siyah' if p not in(109,345,445) else 'i_krom',14)
    # direksiyon mili, sinyal kolu, telsiz, telsizin kablosu
    m0=np.array((-.42,.405,1.24));m1=np.array((-.90,.405,1.777));yol([tuple(m0+(m1-m0)*t_) for t_ in np.linspace(0,.93,6)],.026,'i_celik',False,14);yol([tuple(m0+(m1-m0)*t_) for t_ in(.70,.80,.93)],.042,'i_gri',False,16);yol([(-.835,.44,1.735),(-.85,.55,1.765),(-.86,.62,1.785)],.006,'i_krom',False);don((-.86,.63,1.787),'y',[(.004,-.012),(.011,-.004),(.011,.012),(.004,.018)],'i_siyah',12)
    uvl(kutu((-.60,-.10,1.525),(.19,.285,.135),'i_yesil',.010),lambda c,n:('i_telsiz',.5-(c.y+.10)/.285,.5-(c.z-1.525)/.135) if n.x<-.7 else ('i_yesil',c.y+.5,c.z-1.));yol([(-.60,.055,1.525),(-.60,.055,1.605),(-.60,-.255,1.605),(-.60,-.255,1.525)],.008,'i_celik',False)
    yol([(-.70+.016*math.cos(t_),.015+.016*math.sin(t_)+.03*math.sin(u*math.pi),1.485-.22*math.sin(u*math.pi)) for u,t_ in zip(np.linspace(0,1,90),np.linspace(0,2*math.pi*14,90))],.0042,'i_siyah',False,5);kutu((-.715,.045,1.50),(.035,.055,.075),'i_siyah',.010)
    # pedallar
    for y,x,z,w,h_ in((.545,-.62,1.215,.075,.062),(.330,-.62,1.215,.075,.062)):
        q=np.array([[math.cos(.75),0,math.sin(.75)],[0,1,0],[-math.sin(.75),0,math.cos(.75)]]);kutu((x,y,z),(.016,w,h_),'i_celik',.005,q);[kutu((x-.010,y,z+k_*.012),(.006,w*.85,.005),'i_siyah',.001,q) for k_ in(-1.5,-.5,.5,1.5)];yol([(x+.01,y,z),(x+.09,y,z+.10),(x+.12,y,z+.30)],.008,'i_celik',False)
    q=np.array([[math.cos(.62),0,math.sin(.62)],[0,1,0],[-math.sin(.62),0,math.cos(.62)]]);kutu((-.60,.235,1.16),(.014,.055,.23),'i_celik',.006,q)
    # koltuk: tek parça sıra; oturak öne hafif kalkık, arkalık geriye yatık
    def yastik(P,w,r_,ad,f):                                                    # P: yan kesit (x,z)
        V=[];F=[];n=len(P);Y2=[(-w,.72),(-w+r_*.35,.90),(-w+r_,1.),(0,1.),(w-r_,1.),(w-r_*.35,.90),(w,.72)];cx=sum(p[0] for p in P)/n;cz=sum(p[1] for p in P)/n
        for y,k in Y2: V+=[(cx+(x-cx)*k,y,cz+(z-cz)*k) for x,z in P]
        for i in range(len(Y2)-1):
            for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        F+=[tuple(range(n)),tuple(range((len(Y2)-1)*n,len(Y2)*n))];return uvl(nes('yas',V,F,ad),f)
    ot=yuv([(-.955,1.33),(-.965,1.50),(-1.02,1.545),(-1.25,1.530),(-1.47,1.500),(-1.47,1.33)],.045,4);yastik(ot,.81,.06,'i_deri',lambda c,n:('i_oturak',.5-c.y/1.62,(c.x+.95)/-.54) if n.z>.5 else ('i_onu',.5-c.y/1.62,(1.55-c.z)/.22) if n.x>.5 else ('i_deri',c.x*.6+1.,c.z*.4))
    ar=yuv([(-1.42,1.47),(-1.535,1.80),(-1.575,2.02),(-1.655,2.03),(-1.655,1.80),(-1.56,1.47)],.045,4);yastik(ar,.80,.06,'i_deri',lambda c,n:('i_arkalik',.5-c.y/1.60,(2.04-c.z)/.57) if n.x>.35 else ('i_deri',.5+c.y*.5,c.z*.4))
    for s in(1,-1): kutu((-1.22,s*.62,1.19),(.44,.03,.27),'i_koyu',.01);yol([(-1.38,s*.815,1.40),(-1.46,s*.82,1.44),(-1.52,s*.815,1.60)],.014,'i_koyu',False)
    for y in(.12,-.16): kutu((-1.455,y,1.545),(.055,.050,.012),'i_krom',.004);yol([(-1.46,y,1.545),(-1.40,y+.05,1.548),(-1.34,y+.10,1.546)],.010,'i_koyu',False,4)
    # kapı içleri: resmin kendisi; kol ve kolçak kabartma
    for s in(1,-1):
        x0,x1,z0,z1=-.60,-1.47,1.06,2.035;u_=lambda c:(-.60-c.x)/.87
        uvl(nes('kapi',[(x0,s*IW,z0),(x1,s*IW,z0),(x1,s*IW,1.70),(x1,s*(IW-.012),z1),(x0,s*(IW-.012),z1),(x0,s*IW,1.70)],[(0,1,2,5),(5,2,3,4)],'i_kapi'),lambda c,n,u_=u_:('i_kapi',u_(c),(2.035-c.z)/.975))
        for x in(-.772,-1.006): don((x,s*(IW-.012),1.72),'y',[(.030,s*.012),(.030,-s*.006),(.020,-s*.014)],'i_krom',18);yol([(x,s*(IW-.034),1.72),(x-(.07 if x>-.9 else -.03),s*(IW-.040),1.72+(.05 if x>-.9 else -.10))],.009,'i_krom',False);x>-.9 and don((x-.07,s*(IW-.062),1.77),'y',[(.004,-.014),(.013,-.010),(.013,.010),(.004,.014)],'i_siyah',12)
        kutu((-1.24,s*(IW-.045),1.72),(.28,.055,.055),'i_siyah',.018)
        nes('dir',[(-1.47,s*IW,1.0),(-1.69,s*(IW-.02),1.0),(-1.69,s*(IW-.02),2.05),(-1.47,s*IW,2.05)],[(0,1,2,3)],'i_gri')
    uvl(nes('arka',[(-1.675,-IW,1.0),(-1.675,IW,1.0),(-1.670,IW,2.085),(-1.670,-IW,2.085)],[(0,1,2,3)],'i_gri'),lambda c,n:('i_gri',.5+c.y*.5,(c.z-1.)*.8))
    # tavan döşemesi, güneşlikler, ayna, lamba
    V=[];F=[];X_=[-.80,-1.0,-1.25,-1.50];Y3=[-.72,-.5,-.25,0,.25,.5,.72]
    for x in X_: V+=[(x,y,2.640-.16*(y/.80)**2-.10*max(0,(-.98-x)*-1)**1.2-(.04 if x<-1.4 else 0)) for y in Y3]
    for i in range(3):
        for j in range(6): F.append((i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j))
    uvl(nes('tavan',V,F,'i_tavan'),lambda c,n:('i_tavan',.5+c.y*.65,(c.x+1.5)/.7));don((-1.22,0,2.632),'z',[(.075,.004),(.078,-.008),(.066,-.014)],'i_krom',26);don((-1.22,0,2.622),'z',[(.066,0),(.055,-.022),(.020,-.032),(.004,-.033)],'i_lamba',26)
    q=np.array([[math.cos(-.55),0,math.sin(-.55)],[0,1,0],[-math.sin(-.55),0,math.cos(-.55)]])
    for s in(1,-1): kutu((-.775,s*.36,2.535),(.018,.52,.135),'i_vinil',.008,q);yol([(-.735,s*.09,2.575),(-.735,s*.64,2.560)],.006,'i_krom',False);kutu((-.735,s*.66,2.565),(.05,.05,.012),'i_celik',.004)
    yol([(-.70,0,2.570),(-.755,0,2.520),(-.765,0,2.475)],.008,'i_krom',False);kutu((-.775,0,2.450),(.022,.235,.066),'i_siyah',.012);uvl(kutu((-.788,0,2.450),(.004,.215,.050),'i_krom',0),lambda c,n:('i_lamba',.5,.5))
    # körük ve el freni
    don((-.90,0,0),'z',[(.105,1.19),(.100,1.215),(.075,1.222),(.082,1.240),(.060,1.248),(.066,1.264),(.044,1.274),(.047,1.288),(.022,1.300)],'i_siyah',24);kutu((-1.02,-.15,1.16),(.09,.05,.08),'i_celik',.008);yol([(-1.02,-.15,1.17),(-.98,-.15,1.36),(-.955,-.15,1.46)],.011,'i_celik',False);yol([(-.957,-.15,1.45),(-.935,-.15,1.56)],.017,'i_siyah',False,10)
    yol([(-.98,.10,1.16),(-.955,.10,1.32),(-.945,.10,1.40)],.008,'i_celik',False);don((-.945,.10,1.415),'z',[(.004,-.02),(.020,-.008),(.021,.006),(.012,.018),(.003,.021)],'i_siyah',16)
def direksiyon():                                                             # sıfırda; tekerlek y-z düzleminde, sürücü -X'te: resimdeki üç kollu ince çember
    n0=len(PAR);don((0,0,0),'x',[(.262+.0150*math.cos(t_),.0150*math.sin(t_)) for t_ in np.linspace(0,2*math.pi,10,endpoint=False)],'i_siyah',56,True)
    for t_ in(math.radians(-78),math.radians(66),math.radians(174)): u=np.array((0,math.sin(t_),math.cos(t_)));yol([tuple(u*r_+np.array((x_,0,0))) for r_,x_ in((.045,.012),(.11,.018),(.19,.010),(.250,0))],.0155,'i_siyah',False,8)
    don((0,0,0),'x',[(.030,.090),(.058,.060),(.062,.010),(.058,-.012),(.050,-.020)],'i_siyah',30);uvl(don((0,0,0),'x',[(.050,-.018),(.046,-.026),(.030,-.032),(.004,-.034)],'i_gobek',30),lambda c,n:('i_gobek',.5-c.y/.112,.5-c.z/.112));return PAR[n0:]
def vites():
    n0=len(PAR);yol([(0,0,.09),(-.004,0,.18),(-.022,0,.27),(-.070,0,.37),(-.098,0,.45),(-.106,0,.51)],.0095,'i_celik',False,10);don((-.108,0,.530),'z',[(.010,-.026),(.024,-.018),(.031,0),(.028,.016),(.016,.028),(.003,.031)],'i_siyah',22);return PAR[n0:]
