# RIHTIMIN İŞBAŞI KULÜBESİ, içi (LH): sahibin resmi Ciftlik/sahip/09 (kulübe, işbaşı saati, kart rafı, dolap, bank, askı, baretler, eldiven, pano) -> Florida/RihtimKulubesi/{T_LH_Esya,T_LH_Kabart}.png, parca.json, /tmp/t/lh.blend
#   python3 Tools/a9_lh_oda.py;  python3 Tools/a9_oda_pisir.py lh bak cikti.jpg gun "x,y,z,yaw,egim,mm|...";  python3 Tools/a9_oda_pisir.py lh pisir 40
# Eksen: metre, ön yüz -Y (sundurma, vince bakar). İç ölçü 4,2 x 3,0 x 2,45 m. Yer ve ölçü KURGUDUR; ölçek 09'daki kapıdan (2,03 m).
z_=open('/home/claude/aether9/Tools/a9_cv_oda.py',encoding='utf-8').read();i=z_.index('# ================ kabuk')
h_=z_[:i].replace("replace(\"'Florida/Benzinci/').replace(\",\"'Florida/Ciftlik/').replace(\",1)","replace(\"'Florida/Benzinci/').replace(\",\"'Florida/RihtimKulubesi/').replace(\",1)").replace("'T_CV_'","'T_LH_'").replace("T_CV_Esya","T_LH_Esya").replace("DOKU_();cv2","DOKU_();DOKU2_();cv2")
def DOKU2_():
    w=1020;yy,xx=np.mgrid[0:w,0:w].astype('f');s=w//10;S9=cv2.imread(CS2+'09_isbasi_kulubesi.jpg').astype('f')
    # duvar: 10 cm'lik yatay tahta, limanın yeşil boyası; altı el ve omuzla koyulaşmış
    dz=np.minimum(yy%s,s-1-yy%s);lk=sm(.6,2.2,gr(w,w,46));koy('kanal',2050,2,duz((150,166,140),w,w)*(1+.022*gr(w,w,60)+.012*gr(w,w,1.6)-.34*(dz<2.)-.08*lk)[...,None],140,-2.4*(1-sm(0,5,dz))+.12*gr(w,w,2),1.)
    yy,xx=np.mgrid[0:510,0:1020].astype('f');s=51;dz=np.minimum(yy%s,s-1-yy%s);lk=sm(1.,2.4,gr(510,1020,50));koy('siva',3074,606,duz((206,208,190),510,1020)*(1+.018*gr(510,1020,60)+.010*gr(510,1020,1.4)-.30*(dz<1.4)-.06*lk)[...,None],150,-2.2*(1-sm(0,3,dz)),1.)
    # zemin: kaba tahta, kum taşınmış
    t=isiksiz(cv2.resize(RM['mese'],(w,w),interpolation=cv2.INTER_AREA),70);yy,xx=np.mgrid[0:w,0:w].astype('f');s=w//13;dz=np.minimum(xx%s,s-1-xx%s);ton=np.repeat(rg.normal(0,1,14),s+1)[:w];kum=sm(.4,2.,gr(w,w,40)+.4*gr(w,w,6))[...,None]
    t=t*np.float32((.98,.86,.76))*(1+.07*ton[None,:,None])*(1-.62*(dz<2.2))[...,None];koy('cam_',1026,2,t*(1-.35*kum)+duz((186,172,142),w,w)*.35*kum,150+50*kum[...,0],-2.4*(dz<3.)+ayr(t,.7,5)*2.4,1.8)
    def yk(d):      # yük kâğıdı: bugünün işi
        d.text((250,30),'PORT HALCYON  -  QUAY 2',font=fo(26),fill=(40,40,44),anchor='mm');d.line([16,50,484,50],fill=(40,40,44),width=2)
        [(d.text((20,72+34*i9),a,font=fo(20),fill=(70,70,74),anchor='lm'),d.text((190,72+34*i9),b,font=fo(28,FC),fill=(40,54,120),anchor='lm')) for i9,(a,b) in enumerate((('DATE','14 July 69'),('CARGO','1 engine, on cradle'),('WEIGHT','24,000 lb. Yes, really.'),('FROM / TO','barge  >  lowboy'),('WIND LIMIT','20 knots'),('OPERATOR','Earl')))]
        d.text((250,292),'Slow is smooth. Smooth is lunch.',font=fo(26,FC),fill=(150,40,34),anchor='mm')
    koy('defter',1744,2540,ciz(500,330,(238,230,204),yk),200)
    def il(d):
        d.rectangle([10,10,690,507],outline=(40,40,44),width=5);d.text((350,70),'QUAY RULES',font=fo(56),fill=(150,34,28),anchor='mm')
        [d.text((40,140+58*i9),t9,font=fo(32),fill=(40,40,44),anchor='lm') for i9,t9 in enumerate(('1. HARD HAT ON. HEAD INSIDE IT.','2. NOBODY STANDS UNDER THE LOAD.','3. ONE PERSON GIVES THE SIGNALS.','4. TAG LINE BEFORE EVERY LIFT.','5. IF THE GULLS LEAVE, SO DO YOU.'))];d.text((350,462),'G. Halloran, foreman',font=fo(38,FC),fill=(40,54,120),anchor='mm')
    koy('aile',3074,1120,ciz(700,517,(228,222,200),il),150)
CS2='/home/claude/aether9/Kaynak_Varliklar/Florida/Ciftlik/sahip/'
exec(h_)
# ================ kabuk
X0,X1,Y0,Y1,H=-2.1,2.1,-1.5,1.5,2.45;KO=(-1.35,-.45);KH=2.03;PO=(.35,1.45);PY=(-.45,.45);W0,W1=.95,1.95
dos('cam_',X0,X1,Y0,Y1,0.,False,1.8);dos('siva',X0,X1,Y0,Y1,H,True,1.)
OD=dict(o=[(*KO,0.,KH),(*PO,W0,W1)],d=[(*PY,1.25,1.95)])
for z0,z1_,ad in((0.,1.05,'kanal'),(1.05,H,'siva')):
    duv((X0,Y1),(1,0),X1-X0,z0,z1_,ad,1.);duv((X1,Y1),(0,-1),Y1-Y0,z0,z1_,ad,1.,[(Y1-p[1],Y1-p[0],*p[2:]) for p in OD['d']]);duv((X1,Y0),(-1,0),X1-X0,z0,z1_,ad,1.,[(X1-p[1],X1-p[0],*p[2:]) for p in OD['o']]);duv((X0,Y0),(0,1),Y1-Y0,z0,z1_,ad,1.)
def cita(z,t,h9,ad):
    for yan,s,E9 in((0,Y1-t/2,[]),(1,X1-t/2,OD['d']),(0,Y0+t/2,OD['o']),(1,X0+t/2,[])):
        a,c=(Y0,Y1) if yan else (X0,X1)
        for e,g in sorted((p[0]-.09,p[1]+.09) for p in E9 if p[2]-.05<z<p[3]+.05)+[(c,c)]:
            if e-a>.02: ku((s,(a+e)/2,z) if yan else ((a+e)/2,s,z),(t,e-a,h9) if yan else (e-a,t,h9),ad,pah=.004,olc=1.)
            a=max(a,g)
cita(.055,.018,.11,'dograma');cita(1.055,.024,.05,'dograma');cita(H-.03,.03,.06,'dograma')
# açık kiriş: çatının iki mertek arası
[ku((x,0,H-.055),(.055,Y1-Y0-.02,.11),'mese',olc=1.) for x in(-1.05,0.,1.05)]
def cer9(a,c,z0,z1_,yan,o,ic,kn=2):
    f=lambda u,w:(o-ic*w,u) if yan else (u,o-ic*w);bx=lambda u,z,du,dz,w,dw,ad='dograma':ku((*f(u,w),z),((dw,du,dz) if yan else (du,dw,dz)),ad,olc=1.);zm=(z0+z1_)/2
    for u in(a-.045,c+.045): bx(u,zm,.09,z1_-z0+.18,-.012,.022)
    bx((a+c)/2,z1_+.05,c-a+.20,.10,-.013,.024);bx((a+c)/2,z0-.012,c-a+.24,.030,-.045,.13);bx((a+c)/2,z0-.065,c-a+.16,.07,-.010,.018)
    for u in(a+.012,c-.012): bx(u,zm,.024,z1_-z0,.05,.10)
    for z in(z0+.012,z1_-.012): bx((a+c)/2,z,c-a-.05,.024,.05,.10)
    for u in(a+.045,c-.045): bx(u,zm,.042,z1_-z0-.05,.06,.032)
    for z in(z0+.045,z1_-.045): bx((a+c)/2,z,c-a-.13,.042,.06,.032)
    [bx(a+(c-a)*k/kn,zm,.018,z1_-z0-.13,.06,.026) for k in range(1,kn)];bx((a+c)/2,zm+.004,c-a-.14,.018,.0605,.022);cam([(*f(a,.06),z0),(*f(c,.06),z0),(*f(c,.06),z1_),(*f(a,.06),z1_)])
cer9(*PO,W0,W1,False,Y0,1,2);cer9(*PY,1.25,1.95,True,X1,-1,2)
o=Y0-.05;[ku((u,o,KH/2),(.05,.10,KH+.02),'dograma',olc=1.) for u in KO];ku((sum(KO)/2,o,KH+.02),(1.0,.10,.06),'dograma',olc=1.);[ku((u+s*.055,Y0+.012,KH/2+.03),(.09,.022,KH+.06),'dograma',olc=1.) for u,s in zip(KO,(-1,1))];ku((sum(KO)/2,Y0+.013,KH+.06),(1.10,.024,.10),'dograma',olc=1.)
exec(HGK[HGK.index("def sal(ad"):HGK.index("sal('LmbSalon'")]);sal('LmbKulube',-.20,Y0,1.25,(0,1,0),0)
tor((.2,-.1,H-.0),(0,0,-1),[(0,.05),(.02,.05),(.03,.012),(.16,.012)],'siyah',14);tor((.2,-.1,H-.16),(0,0,-1),[(0,.02),(.01,.05),(.05,.15),(.055,.155),(.0551,.145),(.02,.05),(.0201,0)],'sac1' if 'sac1' in Y else 'galvaniz',24);tor((.2,-.1,H-.19),(0,0,-1),[(0,.02),(.03,.032),(.06,.028),(.075,0)],'isik',16);ISIK.append((.2,-.1,H-.30,1.))
# ================ eşya (09). Kapının solunda işbaşı saati ve kart rafı: içeri girince ilk iş
def saatk():      # işbaşı saati: dökme sac gövde, kubbe, kadran, yanında kol
    ku((0,0,.20),(.27,.21,.40),'yesil9' if 'yesil9' in Y else 'kursun',pah=.02,olc=.6);n=len(V);ku((0,0,.43),(.25,.19,.09),'kursun',pah=.035,olc=.6);ku((0,0,.495),(.13,.05,.028),'kursun',pah=.01);tor((0,-.106,.27),(0,-1,0),[(0,.098),(.012,.098),(.016,.088)],'celik',30);disk((0,-.1225,.27),(0,-1,0),.088,'kadran',30)
    tor((0,-.105,.08),(0,-1,0),[(0,.018),(.012,.016),(.02,.022),(.03,0)],'celik',14);ku((.075,-.107,.10),(.028,.008,.06),'celik',pah=.002);ku((.075,-.112,.10),(.010,.004,.045),'siyah',pah=0.)
SX_,SY_=X0+.20,-.55
yer(lambda:ku((0,0,-.02),(.44,.34,.035),'mese',olc=1.),SX_+.02,SY_,1.08,math.pi/2);[boru([(X0+.02,SY_+s*.12,.86),(X0+.32,SY_+s*.12,1.04)],.012,'siyah',7) for s in(-1,1)];yer(saatk,SX_,SY_,1.085,math.pi/2)
par('SaatKol','Basla',(SX_+.02,SY_+.145,1.33),(0,1,0),34,lambda:(boru([(SX_+.02,SY_+.135,1.33),(SX_+.02,SY_+.165,1.33)],.012,'celik',10),boru([(SX_+.02,SY_+.165,1.33),(SX_+.05,SY_+.168,1.46)],.008,'celik',8),tor((SX_+.045,SY_+.168,1.455),(.2,0,1),[(0,.0),(.002,.014),(.018,.018),(.034,.012),(.038,0)],'siyah',12)))
# kart rafı: iki sıra on iki göz; kartlar içinde, biri Earl'ün
RX_,RY_=X0+.05,.02;ku((RX_-.02,RY_,1.50),(.05,.30,.86),'kursun',pah=.006,olc=.6)
for c9 in(-1,1):
    for k in range(12):
        z=1.12+.066*k;y=RY_+c9*.072;ku((RX_+.012,y,z),(.018,.124,.022),'kursun',don(-.35),.002);
        if not(c9==1 and k==7): ku((RX_+.012,y,z+.030),(.003,.088,.060),('kagit','krem','bez')[(k*3+c9)%3] if (k*7+c9)%5 else 'kagit',pah=0.)
par('Kart','Kart',(RX_+.012,RY_+.072,1.61),(1,0,0),0,lambda:ku((RX_+.013,RY_+.072,1.612),(.003,.088,.062),'kagit',pah=0.))
# dolaplar: arka duvarda üç gözlü çelik dolap; ortadaki Earl'ün, kapağı açılır
DX_,DY_=1.42,Y1-.24
ku((DX_,DY_+.21,.95),(1.02,.02,1.80),'kursun',olc=1.);ku((DX_,DY_,.055),(1.02,.44,.03),'kursun',olc=1.);ku((DX_,DY_,1.845),(1.02,.44,.03),'kursun',olc=1.);[ku((DX_+x,DY_,.95),(.018,.43,1.79),'kursun',olc=1.) for x in(-.502,-.167,.167,.502)];[ku((DX_+x,DY_-.19,.02),(.04,.04,.05),'siyah') for x in(-.47,.47)]
ku((DX_,DY_,1.52),(.316,.40,.015),'kursun',olc=.6);tor((DX_,DY_+.05,1.528),(0,0,1),[(0,0),(.001,.06),(.10,.062),(.12,.03),(.15,.03),(.151,0)],'mavi',16);ku((DX_-.09,DY_+.02,1.56),(.10,.16,.06),'kutu',pah=.004)      # termos ve sandviç kutusu
boru([(DX_+.05,DY_+.18,1.42),(DX_+.05,DY_+.13,1.41),(DX_+.05,DY_+.12,1.44)],.004,'celik',6);[q([(DX_+.05+dx,DY_+.10,1.43),(DX_+.05+dx+.07,DY_+.08,1.43),(DX_+.05+dx+.08,DY_+.08,.80),(DX_+.05+dx-.01,DY_+.10,.80)],[bol('bez',.1,0),bol('bez',.9,0),bol('bez',.9,1),bol('bez',.1,1)]) for dx in(-.09,-.02)]
def dkp(x):
    ku((x,DY_-.222,.95),(.316,.018,1.765),'kursun',pah=.003,olc=1.);[ku((x,DY_-.233,z+.035*k),(.18,.006,.010),'siyah',pah=0.) for z in(.30,1.50) for k in range(5)];ku((x+.125,DY_-.236,1.0),(.022,.014,.11),'celik',pah=.003);ku((x,DY_-.2325,1.72),(.11,.003,.035),'kagit',pah=0.)
dkp(DX_-.335);dkp(DX_+.335);par('DolapEarl','Kapak',(DX_-.158,DY_-.222,.95),(0,0,1),-108,lambda:dkp(DX_))
# bank: arka duvar önünde; üstünde eldiven (alınır). Altında çizme ve kasa
def bank():
    [ku((0,-.13+.087*k,.45),(1.50,.076,.032),'mese',pah=.006,olc=1.) for k in range(4)]
    for s in(-1,1): boru([(s*.60,-.15,0),(s*.58,-.10,.22),(s*.58,-.14,.432)],.016,'siyah',8);boru([(s*.60,.15,0),(s*.58,.10,.22),(s*.58,.14,.432)],.016,'siyah',8);boru([(s*.58,-.10,.22),(s*.58,.10,.22)],.012,'siyah',7)
BXK,BYK=-.62,Y1-.27;yer(bank,BXK,BYK,0.)
def eld(s):      # deri iş eldiveni: avuç, dört parmak, baş parmak, manşet
    ku((0,0,.016),(.095,.115,.028),'deri9' if 'deri9' in Y else 'kutu',pah=.012,olc=.3);[boru([(-.034+.0225*k,.050,.016),(-.036+.024*k,.095+(.012 if k in(1,2) else 0),.020),(-.037+.025*k,.130+(.014 if k in(1,2) else -.004),.014)],.0115,'kutu',8) for k in range(4)];boru([(s*.045,-.02,.016),(s*.068,.022,.022),(s*.070,.055,.016)],.013,'kutu',8);ku((0,-.085,.018),(.115,.075,.032),'kutu',pah=.012,olc=.3)
par('Eldiven','Giysi',(BXK+.25,BYK,.49),(0,0,1),0,lambda:(yer(lambda:eld(1),BXK+.20,BYK-.02,.467,.35),yer(lambda:eld(-1),BXK+.33,BYK+.02,.467,-.15)))
tor((BXK-.42,BYK,.467),(0,0,1),[(0,0),(.001,.040),(.09,.042),(.092,.044),(.093,.038),(.03,.036),(.0301,0,'kir')],'beyaz',18);boru([(BXK-.38,BYK,.545),(BXK-.35,BYK,.53),(BXK-.35,BYK,.495),(BXK-.38,BYK,.485)],.006,'beyaz',7)
[yer(lambda:(ku((0,0,.012),(.10,.28,.022),'siyah',pah=.008),ku((0,.055,.12),(.095,.13,.22),'siyah',pah=.03),ku((0,-.06,.05),(.09,.16,.065),'siyah',pah=.025)),BXK+x9,BYK-.02,0.,a9) for x9,a9 in((-.30,.1),(-.17,-.05))]
# askı ve baretler (09): sarı, beyaz, turuncu; bir kanca boş (Gus sahada)
AX_,AZ_=-.62,1.62;ku((AX_,Y1-.012,AZ_),(1.30,.022,.13),'mese',pah=.004,olc=1.)
KN=[AX_-.48+.32*k for k in range(4)]
for x in KN: tor((x,Y1-.024,AZ_),(0,-1,0),[(0,.022),(.004,.020),(.006,0)],'siyah',12);boru([(x,Y1-.03,AZ_+.01),(x,Y1-.09,AZ_+.03),(x,Y1-.115,AZ_+.075)],.006,'siyah',7);boru([(x,Y1-.03,AZ_-.02),(x,Y1-.055,AZ_-.05),(x,Y1-.085,AZ_-.03)],.005,'siyah',7)
def baret(ad): tor((0,0,0),(0,0,1),[(0,.128),(.004,.150),(.010,.150),(.014,.128),(.05,.122),(.09,.098),(.118,.055),(.126,0)],ad,28);[boru([(.128*math.cos(a)*(1-t)+0,.0+(-.10+.2*t9)*1.,.0) for t in(0,)],.001,ad,3) if 0 else None for a,t9 in((0,0),)];[boru([(s*.028,-.112,.055),(s*.026,-.05,.115),(s*.026,.05,.115),(s*.028,.112,.055)],.006,ad,6) for s in(-1,0,1)]
for x,ad in((KN[0],'krem'),(KN[1],'beyaz')): yer(lambda ad=ad:baret(ad),x,Y1-.155,AZ_-.03,0.,don(.95,0))
par('Baret','Giysi',(KN[2],Y1-.155,AZ_),(0,0,1),0,lambda:yer(lambda:baret('kirmizi'),KN[2],Y1-.155,AZ_-.03,0.,don(.95,0)))
# yük kâğıdı: penceredeki tezgâhta, sıkacaklı panoda (okunur)
ku((.90,Y0+.21,.86),(1.30,.40,.035),'mese',pah=.005,olc=1.);[boru([(.90+s*.55,Y0+.03,.62),(.90+s*.55,Y0+.34,.84)],.014,'siyah',7) for s in(-1,1)]
YX_,YY_=.80,Y0+.22
def pano9(): yer(lambda:(ku((0,0,.004),(.24,.33,.006),'mantar' if 'mantar' in Y else 'kutu',pah=.002,olc=.4),res('defter',(0,-.012,.0085),(1,0,0),(0,1,0),.215,.142*1.0),ku((0,-.005,.0078),(.215,.29,.0008),'kagit',pah=0.),ku((0,.145,.012),(.11,.035,.012),'celik',pah=.004)),YX_,YY_,.878,.12)
par('YukKagidi','Kagit',(YX_,YY_,.885),(1,0,0),0,pano9)
tor((1.30,Y0+.22,.878),(0,0,1),[(0,0),(.001,.045),(.012,.05),(.016,.044),(.0161,0,'kir')],'galvaniz',18);boru([(1.14,Y0+.14,.884),(1.22,Y0+.27,.884)],.004,'kirmizi',6)
exec(z1[z1.index('def tel():'):z1.index('def raf_()')] if 0 else '')
res('aile',(X1-.012,-.98,1.62),(0,-1,0),(0,0,1),.70,.517);ku((X1-.006,-.98,1.62),(.010,.72,.54),'mese',pah=.002,olc=1.)
# takvim, fener, yangın kovası (kum), halat
res('takvim',(X0+.012,.62,1.60),(0,1,0),(0,0,1),.30,.43);tor((X0+.26,1.22,0),(0,0,1),[(0,0),(.001,.12),(.27,.16),(.28,.165),(.281,.152),(.20,.145),(.2001,0,'kum9' if 'kum9' in Y else 'kutu')],'kirmizi',22)
[tor((X0+.10,.62,.86+.0*k),(1,0,0),[(-.02+.022*k,.13-.004*(k%2)),(-.009+.022*k,.145),(.002+.022*k,.13)],'kutu',26) for k in range(3)];boru([(X0+.02,.62,1.02),(X0+.12,.62,1.03)],.010,'siyah',7)
ku((-.9,Y0+.32,.006),(.80,.46,.014),'kutu',don(.02),.003,olc=.3)
print('renkler',sorted(k for k in Y)[:80])
exec(s_[s_.index('# ================ çıktı'):].replace('SM_SO_','SM_LH_').replace('M_SO_','M_LH_').replace('/tmp/t/so_','/tmp/t/lh_').replace('/tmp/t/so.','/tmp/t/lh.'))
