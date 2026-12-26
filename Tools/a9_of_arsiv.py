# ARŞİV OFİSİ: görev kontrol binasının batı kanadı, zemin kat (sahibin medya paketi, resim 15, 17-20, 25-27 ve 32'den esin) -> Paket/Arsiv/T_OF_Esya.png + /tmp/t/of.blend
#   python3 Tools/a9_of_arsiv.py;  python3 Tools/a9_oda_pisir.py of pisir      Eksen: +X batıya, caddeye bakan pencere; sıfır odanın ortası. 5,8 x 7,2 x 2,9 m. Sokak kapısı +X duvarında, y=-2,7. Dünyada 180 derece döner.
# Duvarda fotoğraf yoktur: elimizde hakkı açık tarihî fotoğraf yok, uydurulmaz. Yerine bizim çizdiğimiz teknik resimler asılıdır.
k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("Paket/Atesleme/","Paket/Arsiv/"))
exec(k0[k0.index("def saat(ad,sa,dk):"):k0.index("for i,(n_,sa,dk)")]);exec(k0[k0.index("def yuzey(ad"):k0.index("n1=lambda")]);ELI=lambda z:ImageFont.truetype(next(f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f)),z)
exec(k0[k0.index("def kagit(n_):"):k0.index("for i,(x_,y_) in enumerate(((3128,1600)")]);n1=lambda h,w,s:gur(h,w,s,1.)[...,0];HX,HY,ZT=2.9,3.6,2.9
def ncd(h,w,s): f_=np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(h)[:,None]**2+np.fft.rfftfreq(w)[None]**2));z=np.fft.irfft2(np.fft.rfft2(rg.normal(0,1,(h,w)))*f_,(h,w));return np.float32((z-z.mean())/z.std())
# ---- raflar: önden görünen klasörler ve dosyalar (dört ayrı raf), kutu önü
SIRT=(('TELEMETRY','1957'),('TELEMETRY','1958'),('LOSSES','1959'),('TELEMETRY','1960'),('CREW','1961'),('CREW','1962'),('WEATHER','1963'),('GROUND','1964'),('SUITS','1965'),('GROUND','1966'),('LESSONS','1967'),('CREW','1968'),('OPEN','1969'),('MISC',''),('PIE','VOTES'),('KEYS','LOST'))
def raf(no):
    def f(d,e,k):
        rk=np.random.default_rng(40+no);x=8;i=int(rk.integers(16))
        while x<960:
            if rk.random()<.66:                                             # klasör sırtı
                w=int(rk.integers(58,72));h=int(rk.integers(300,318));c=(104+int(rk.integers(-8,8)),)*2+(108,);d.rectangle([x,330-h,x+w-3,330],fill=c);d.rectangle([x,330-h,x+4,330],fill=(136,136,138));d.rectangle([x+9,330-h+26,x+w-12,330-h+150],fill=(224,218,198));a_,b_=SIRT[i%16];i+=1
                I=Image.new('L',(124,w-22),0);D_=ImageDraw.Draw(I);D_.text((62,(w-22)*.34),a_,font=Fk(17),fill=255,anchor='mm');D_.text((62,(w-22)*.74),b_,font=Fk(17),fill=255,anchor='mm');I=I.rotate(90,expand=True);d.bitmap((x+10,330-h+26),I,fill=(40,40,46));d.ellipse([x+w/2-13,330-58,x+w/2+11,330-34],fill=(36,38,40));d.ellipse([x+w/2-7,330-52,x+w/2+5,330-40],fill=(14,14,15));x+=w
            else:                                                            # yatık dosya yığını ya da dik zarflar
                w=int(rk.integers(110,170));n_=int(rk.integers(8,18))
                for j in range(n_): c=[(186,152,104),(206,190,150),(168,136,92),(196,176,136)][int(rk.integers(4))];o=int(rk.integers(0,12));d.rectangle([x+o,330-13*(j+1),x+w-12+int(rk.integers(-10,8)),330-13*j-2],fill=c)
                d.rectangle([x-2,330-13*n_-2,x+w+4,330-13*n_],fill=(20,22,24));x+=w
    return f
for i in range(4): cizim('raf%d'%i,(i%4)*1004,0,960,330,(22,25,27),raf(i),200)
def kutu(a_,b_): 
    def f(d,e,k): d.rectangle([0,0,300,46],fill=(164,122,76));d.line([0,48,300,48],fill=(96,66,38),width=5);d.rounded_rectangle([112,70,188,98],14,fill=(26,18,12));d.rectangle([78,124,222,196],fill=(228,220,196),outline=(150,120,60),width=5);d.text((150,146),a_,font=Fk(20),fill=(40,40,46),anchor='mm');d.text((150,174),b_,font=Fk(18),fill=(40,40,46),anchor='mm')
    return f
for i,(a_,b_) in enumerate((('SPUTNIK','OCT 1957'),('VOICES','1961-65'),('APOLLO 8','DEC 1968'),('NINE','NOT YET'),('DUPLICATES','OF COPIES'),('J. HALE','PRIVATE'))): cizim('kutu%d'%i,i*304,334,300,220,(176,134,86),kutu(a_,b_),225)
for i in range(3): cizim('kagit%d'%i,1828+i*304,334,300,400,(238,235,222),kagit(i),220)
# ---- çizimler: bizim elimizden çıkma teknik resimler (mavi kopya), uydurma fotoğraf yok
MV=(34,62,104);CZ=(206,220,232)
def cc(d,x,y,r,w=3): d.ellipse([x-r,y-r,x+r,y+r],outline=CZ,width=w)
def cizit(no):
    def f(d,e,k):
        d.rectangle([14,14,586,426],outline=CZ,width=3);d.rectangle([360,372,586,426],outline=CZ,width=2);T=lambda s,x,y,z=17,a='mm':d.text((x,y),s,font=Fk(z),fill=CZ,anchor=a)
        if no==0:
            cc(d,190,200,92);cc(d,190,200,86,1);[d.line([190+90*math.cos(a),200+90*math.sin(a),190+90*math.cos(a)+300*math.cos(b),200+90*math.sin(a)+300*math.sin(b)],fill=CZ,width=2) for a,b in((-.55,-.18),(-.25,-.02),(.25,.16),(.55,.34))];d.line([98,320,282,320],fill=CZ,width=2);T('58 cm',190,336);T('FIRST SATELLITE, 1957',473,390,15);T('DRAWN FROM PUBLISHED FIGURES',473,411,10)
        if no==1:
            cc(d,220,214,110);[cc(d,220,214,r,1) for r in(118,150)];d.arc([40,34,400,394],200,520,fill=CZ,width=3);[d.text((220+185*math.cos(a),214+185*math.sin(a)),str(i+1),font=Fk(15),fill=CZ,anchor='mm') for i,a in enumerate(np.arange(0,6.28,.7854))];T('EARTH',220,214,22);T('ONE ORBIT, 108 MINUTES',473,390,15);T('12 APRIL 1961, LAUNCH TO LANDING',473,411,9)
        if no==2:
            d.rounded_rectangle([70,120,230,330],46,outline=CZ,width=3);d.rounded_rectangle([230,180,330,270],20,outline=CZ,width=3);[d.line([238+i*12,180,238+i*12,270],fill=CZ,width=1) for i in range(8)];d.line([(330,225),(380,170),(430,214),(478,130)],fill=CZ,width=2);cc(d,494,112,17);d.rounded_rectangle([478,130,512,186],12,outline=CZ,width=3);T('LINE 5.35 m',430,250);T('FIRST WALK IN SPACE, 1965',473,390,14);T('AIRLOCK, NOT TO SCALE',473,411,10)
        if no==3:
            cc(d,470,120,46);cc(d,110,310,72);d.arc([30,40,560,420],200,330,fill=CZ,width=3);d.arc([60,60,540,400],30,160,fill=CZ,width=2);T('EARTH',110,310);T('MOON',470,120,13);T('10 ORBITS',470,186,13);T('THERE AND BACK, 1968',473,390,16);T('DISTANCE NOT TO SCALE',473,411,10)
    return f
for i in range(4): cizim('cizim%d'%i,i*604,738,600,440,MV,cizit(i),190,g=.03)
def harita(d,e,k):
    d.rectangle([0,0,900,560],fill=(222,212,184));d.polygon([(0,0),(330,0),(360,120),(420,230),(400,330),(470,420),(520,560),(0,560)],fill=(196,196,150));d.polygon([(520,60),(600,20),(660,130),(640,260),(700,350),(690,420),(600,350),(560,220)],fill=(196,196,150))
    for i in range(6): d.line([(520+i*70,0),(560+i*70,560)],fill=(196,204,200),width=2)
    d.text((660,190),'CAPE\nHALCYON',font=Fk(26),fill=(40,60,80),anchor='mm',align='center');[d.arc([640-r,190-r,640+r,190+r],300,70,fill=(166,50,40),width=3) for r in(60,130,210,300)];d.ellipse([632,182,648,198],fill=(166,50,40));d.text((450,30),'RANGE SAFETY CHART',font=Fk(30),fill=(40,44,50),anchor='mm');d.text((780,520),'DO NOT FOLD.  (IT WAS FOLDED.)',font=ELI(15),fill=(60,60,70),anchor='mm');[d.line([x,0,x,560],fill=(196,186,158),width=3) for x in(300,600)]
cizim('harita',2416,738,900,560,(222,212,184),harita,215)
def mantar(d,e,k):
    rk=np.random.default_rng(9);[d.ellipse([x,y,x+3,y+2],fill=tuple(int(v) for v in np.array((158,118,76))*rk.uniform(.75,1.2))) for x,y in zip(rk.uniform(0,760,7000),rk.uniform(0,440,7000))]
    def kg(x,y,w,h,z,b,L,r=(40,40,44)): d.rectangle([x+4,y+5,x+w+4,y+h+5],fill=(96,70,44));d.rectangle([x,y,x+w,y+h],fill=z);d.text((x+w/2,y+22),b,font=Fk(18),fill=r,anchor='mm');[d.text((x+12,y+50+21*i),t,font=ELI(14),fill=r,anchor='lm') for i,t in enumerate(L)];d.ellipse([x+w/2-6,y-4,x+w/2+6,y+8],fill=(176,40,30))
    kg(20,24,220,180,(238,234,218),'LOANS',('Guidance: 1957 folder','  out since 1964','Marlow: letter paper, 40','  he says it is research','Hangar B: a hammer (?)'));kg(262,30,220,150,(222,234,226),'TAPES',('Rewind after use.','Rewind BEFORE use too.','','Not everybody rewinds.'));kg(504,20,236,190,(246,218,104),'IF THERE IS A FIRE',('Take the tapes.','Then the lessons folder.','Then yourself.','','(Safety office says I must','change the order. J.H.)'))
    kg(40,232,250,180,(232,208,196),'QUESTIONS WE GET',('Is it all in here?      No.','Was it worth it?','     Third shelf, 1967.','     Read it first.'));kg(320,222,190,190,(238,234,218),'THIS WEEK',('Mon   file','Tue   file','Wed   launch','Thu   file that'));kg(540,240,190,150,(222,226,240),'POSTCARD',('Dear Joan, the Moon','is still there.','          T.'))
cizim('mantar',0,1182,760,440,(158,118,76),mantar,225)
def notk(d,e,k): d.rectangle([0,0,300,200],fill=(246,226,130));[d.text((150,36+30*i),t,font=ELI(20),fill=(40,48,110),anchor='mm') for i,t in enumerate(('Back at ten.','The tape machine works.','Second button. Twice.','Please rewind.','                    Joan'))]
cizim('not',764,1182,300,200,(246,226,130),notk,230)
def etk(L,z,r,w,h,b):
    return lambda d,e,k:(d.rectangle([4,4,w-5,h-5],outline=r,width=3),[d.text((w/2,h*(.5 if len(L)==1 else .32+.38*i)),t,font=Fk(b),fill=r,anchor='mm') for i,t in enumerate(L)])
cizim('t_ars',1068,1182,420,120,(222,218,200),etk(('RECORDS','PLEASE WIPE YOUR FEET'),0,(44,52,60),420,120,30),150);cizim('t_cik',1068,1306,300,100,(30,88,60),etk(('STREET',),0,(232,232,220),300,100,50),140)
for i,s in enumerate(('A - F','G - L','M - R','S - Z')): cizim('ck%d'%i,1492+i*124,1182,120,60,(228,222,202),lambda d,e,k,s=s:d.text((60,30),s,font=Fk(26),fill=(40,40,46),anchor='mm'),180)
cizim('saat',1992,1182,300,300,KREM,saat('CAPE',7,20),70)
# ---- yüzeyler
Y2=lambda n,W,H,k=1.:cv2.resize(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Yuzey2/'+n+'.png'),(W,H),interpolation=cv2.INTER_AREA).astype('f')*k     # sahibin resminden (a9_yz_parca.py)
blk=np.float32((146,164,160))[None,None]*(1+.03*ncd(508,508,1.3)+.022*ncd(508,508,40))[...,None]*np.ones((508,508,1),'f')
for j in range(8):
    y=round(j*63.5);blk[y:y+2]*=.70;blk[y+2:y+4]*=1.12
    for i in range(4): x=int(i*127+(j%2)*63.5)%508;blk[y:y+63,x:x+2]*=.74
yuzey('briket',3320,738,508,508,Y2('briket_ust0',508,508),180);yuzey('briket_a',1068,1408,432,216,Y2('briket_alt0',432,432)[:216],160);yuzey('briket_b',1504,1408,432,216,Y2('briket_alt2',432,432)[216:],160);kar=np.zeros((508,508,3),'f')
for i in range(4):
    for j in range(4): c=np.float32((112,122,124))*(1+.05*rr.normal());t=c*(1+.05*n1(127,127,18)+.05*n1(127,127,1.2))[...,None];m_=n1(127,127,2.2)>1.5;t[m_]*=.78;t[:1]*=.6;t[:,:1]*=.6;kar[i*127:(i+1)*127,j*127:(j+1)*127]=t
yuzey('karo',3320,1250,508,508,Y2('karo1',508,508,.96),118);A[1250:1758,3320:3828,3]=np.clip(112+26*n1(508,508,16),68,190)
yuzey('tavan',2296,1302,600,600,np.vstack([np.hstack([Y2('tavan%d'%(2*j+i),300,300) for i in range(2)]) for j in range(2)]),220)
agac=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=60,sigmaY=1.6)*1.3;kaz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.4
RN=(('ahsap',(112,70,42),104,.1,agac),('koyu',(50,54,54),150,.3,None),('siyah',(24,24,25),84,0,None),('celik',(156,158,154),70,0,kaz),('dolapy',(74,96,80),135,.45,None),('dolapg',(118,126,122),140,.45,None),('beyaz',(224,220,206),130,0,None),('deri',(104,58,36),95,.0,None),('kahve',(52,32,20),70,0,None),('kirmizi',(158,36,28),110,.2,None),('raf',(62,70,74),130,.4,None),('pirinc',(168,136,72),80,.1,kaz),('gri',(120,124,122),120,.3,None),('kumas',(104,110,104),225,0,None),('karton',(178,136,88),225,0,None),('palto',(170,150,112),240,0,None),('cam',(150,196,150),62,0,None),('bej',(178,170,148),160,.1,None))
for i,(ad,c,p,as_,uz) in enumerate(RN): koy(ad,c,(i%9)*254,1626+0*(i//9) if i<9 else 1626+212,250,208,p,as_,.05,uz)
cizim('isik',2296,1906,300,100,(255,248,228),lambda d,e,k:e.rectangle([0,0,300,100],fill=255),30);cizim('abajur',2600,1906,120,100,(150,214,130),lambda d,e,k:e.rectangle([0,0,120,100],fill=255),34)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<62),62,A[:,:,3]);cv2.imwrite(K+'T_OF_Esya.png',A[:2048])
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/2048)
# ================================================ geometri
exec(k0[k0.index("def don(a)"):k0.index("HX,HY,ZT,KT")])
izgara('karo',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,1.2,False);izgara('tavan',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,1.2)
W0,W1,Z0,Z1=-1.55,2.75,.98,2.45;KY,KW=-2.7,.95                              # pencere şeridi, sokak kapısı
def dos(ad,o,u,L,b0,b1,du,dv):                                                # doku ölçüsü bozulmadan döşer; taşanı keser
    o,u=np.array(o,float),np.array(u,float);z=b0
    while z<b1-1e-5:
        h=min(dv,b1-z);x=0.
        while x<L-1e-5: w=min(du,L-x);q([o+u*x+(0,0,z),o+u*(x+w)+(0,0,z),o+u*(x+w)+(0,0,z+h),o+u*x+(0,0,z+h)],[bol(ad,*t) for t in((0,1),(w/du,1),(w/du,1-h/dv),(0,1-h/dv))]);x+=w
        z+=h
def br(o,u,L,H):                                                             # resimdeki iki tonlu briket: 1,2 m'ye kadar zeytin, üstü krem
    z0=o[2];z1=z0+H;o=(o[0],o[1],0)
    for ad,a,b in(('briket_a',0,.4),('briket_b',.4,.8),('briket_a',.8,1.2),('briket',1.2,9.)):
        if min(b,z1)-max(a,z0)>1e-4: dos(ad,o,u,L,max(a,z0),min(b,z1),.8,.8 if ad=='briket' else .4)
br((HX,HY,0),(-1,0,0),2*HX,ZT);br((-HX,-HY,0),(1,0,0),2*HX,ZT);br((-HX,HY,0),(0,-1,0),2*HY,ZT)
br((HX,-HY,0),(0,1,0),HY+KY-KW/2,ZT);br((HX,KY-KW/2,2.12),(0,1,0),KW,ZT-2.12);br((HX,KY+KW/2,0),(0,1,0),HY-KY-KW/2,Z0);br((HX,KY+KW/2,Z1),(0,1,0),HY-KY-KW/2,ZT-Z1);br((HX,KY+KW/2,Z0),(0,1,0),W0-KY-KW/2,Z1-Z0);br((HX,W1,Z0),(0,1,0),HY-W1,Z1-Z0)
[ku(c,s,'koyu') for c,s in(((0,HY-.01,.05),(2*HX,.02,.10)),((0,-HY+.01,.05),(2*HX,.02,.10)),((-HX+.01,0,.05),(.02,2*HY,.10)),((HX-.01,.70,.05),(.02,5.8,.10)))]
ku((HX+.02,(W0+W1)/2,Z0-.02),(.26,W1-W0+.12,.045),'beyaz')
for i in range(4): y=W0+(W1-W0)*i/3;ku((HX+.09,y,(Z0+Z1)/2),(.07,.10,Z1-Z0),'gri')
for i in range(3):                                                         # demir doğramalı üç kanat, her biri 3 x 4 cam
    a=W0+(W1-W0)*i/3;b=a+(W1-W0)/3;[ku((HX+.09,a+(b-a)*k/3,(Z0+Z1)/2),(.03,.025,Z1-Z0),'gri') for k in(1,2)];[ku((HX+.09,(a+b)/2,Z0+(Z1-Z0)*k/4),(.03,b-a,.025),'gri') for k in(0,1,2,3,4)]
    h_=(.62,.34,.62)[i];n=int(h_/.040)                                      # jaluzi: ortadaki daha yukarıda
    ku((HX-.02,(a+b)/2,Z1+.01),(.06,b-a-.04,.05),'beyaz')
    for j in range(n): z=Z1-.04-.040*j;D=np.array(((.80,0,-.60),(0,1,0),(.60,0,.80)));ku((HX-.02,(a+b)/2,z),(.040,b-a-.06,.0022),'beyaz',D)
    ku((HX-.02,(a+b)/2,Z1-.04-.040*n),(.045,b-a-.06,.018),'beyaz');[boru([(HX-.02,y,Z1),(HX-.02,y,Z1-.04-.04*n)],.002,'beyaz',4) for y in(a+.25,b-.25)];boru([(HX-.06,b-.08,Z1),(HX-.06,b-.08,1.35)],.003,'beyaz',4)
# sokak kapısı: üstü camlı ahşap
[ku((HX+.02,KY+s*(KW/2-.02),1.06),(.14,.06,2.14),'gri') for s in(1,-1)];ku((HX+.02,KY,2.10),(.14,KW,.06),'gri');ku((HX+.05,KY,.48),(.045,KW-.10,.94),'ahsap');[ku((HX+.05,KY+s*.37,1.50),(.045,.10,1.12),'ahsap') for s in(1,-1)];ku((HX+.05,KY,2.02),(.045,KW-.10,.10),'ahsap');ku((HX+.05,KY,1.5),(.02,.02,1.1),'ahsap')
tor((HX+.02,KY+.36,.98),(-1,0,0),[(0,.03),(.03,.012),(.05,.028),(.07,.02)],'pirinc',14)
def dx(ad,y,w,z,h,s=1,c='ahsap'): X=s*(HX-.012);ku((X,y,z+h/2),(.022,w+.05,h+.05),c);X-=s*.0125;P=[(X,y+s*w/2,z),(X,y-s*w/2,z),(X,y-s*w/2,z+h),(X,y+s*w/2,z+h)];res(ad,P)
def dy(ad,x,w,z,h,s=1,c='ahsap'): Y_=s*(HY-.012);ku((x,Y_,z+h/2),(w+.05,.022,h+.05),c);Y_-=s*.0125;P=[(x-s*w/2,Y_,z),(x+s*w/2,Y_,z),(x+s*w/2,Y_,z+h),(x-s*w/2,Y_,z+h)];res(ad,P)
dx('t_cik',KY,.36,2.22,.12);dx('t_ars',-1.88,.42,1.5,.12,1,'koyu')
# ---- arka duvar (-X): üç çelik raf
RF=(-1.55,-.20,1.15)
def rafl(no):
    [ku((sx*.19,sy*.63,1.12),(.045,.045,2.24),'raf') for sx in(1,-1) for sy in(1,-1)]
    for i,z in enumerate((.10,.62,1.14,1.66,2.20)):
        ku((0,0,z),(.42,1.30,.035),'raf');ku((.205,0,z-.012),(.012,1.30,.055),'raf')
        if i==4: break
        if (i+no)%2==0: res('raf%d'%((i+2*no)%4),[(.12,-.60,z+.018),(.12,.60,z+.018),(.12,.60,z+.018+.40),(.12,-.60,z+.018+.40)]);ku((-.03,0,z+.21),(.28,1.18,.38),'koyu')
        else:
            for j in range(3):
                y=-.41+.41*j+rr.normal(0,.008);a=rr.normal(0,.03);kn=(i*3+j+no*2)%6;yer(lambda:(ku((0,0,.135),(.32,.36,.27),'karton'),ku((0,0,.262),(.335,.375,.045),'karton'),res('kutu%d'%kn,[(.1685,-.18,.0),(.1685,.18,.0),(.1685,.18,.285),(.1685,-.18,.285)])),.015,y,z+.018,a)
        ku((.214,0,z-.012),(.004,.16,.034),'beyaz')
    if no==1: [ku((0,-.38+.40*i,2.33),(.30,.34,.22),'karton',don(rr.normal(0,.08))) for i in range(3)]
[yer(lambda n=n:rafl(n),-HX+.25,y) for n,y in enumerate(RF)]
# ---- dosya dolapları: +Y duvarı, köşede
def dolap(c,acik=-1):
    ku((0,0,.67),(.46,.62,1.32),c);ku((0,0,.02),(.44,.60,.04),'koyu')
    for i in range(4):
        z=.20+.32*i;o=.30 if i==acik else 0.;ku((0,-.318-o,z),(.42,.018,.295),c);ku((0,-.335-o,z+.04),(.12,.016,.022),'celik');res('ck%d'%(3-i),[(-.045,-.3285-o,z+.075),(.045,-.3285-o,z+.075),(.045,-.3285-o,z+.120),(-.045,-.3285-o,z+.120)])
        if o: [ku((s*.20,-.16,z-.02),(.012,.32,.20),c) for s in(1,-1)];ku((0,-.16,z-.11),(.40,.32,.01),c);[ku((0,-.05-.034*j,z+.0),(.36,.006,.21+.02*(j%3)),('karton','bej')[j%2]) for j in range(8)]
for i,(c,ac_) in enumerate((('dolapy',-1),('dolapg',2),('dolapy',-1),('dolapg',-1))): yer(lambda:dolap(c,ac_),-2.55+.48*i+.02,HY-.34)
ku((-2.3,HY-.33,1.40),(.36,.30,.13),'karton',don(.1));ku((-1.62,HY-.35,1.36),(.30,.40,.05),'bej',don(-.12));ku((-1.60,HY-.35,1.40),(.28,.36,.03),'karton',don(.05));[tor((-1.10,HY-.30,1.335),(0,0,1),[(0,.09),(.14,.11),(.15,.10,'siyah')],'kirmizi',18)]
[boru([(-1.10,HY-.30,1.46),(-1.10+.10*math.cos(a),HY-.30+.08*math.sin(a),1.46+.20+.04*(i%2)),(-1.10+.24*math.cos(a),HY-.30+.18*math.sin(a),1.46+.12)],.010,'dolapy',4) for i,a in enumerate(np.arange(0,6.28,.7))]        # saksıda eğreltiotu
# askılık ve palto
def aski():
    tor((0,0,0),(0,0,1),[(0,.20),(.03,.19),(.05,.03),(1.72,.022),(1.76,.03),(1.80,.01)],'ahsap',14);[boru([(0,0,1.66),(.16*math.cos(a),.16*math.sin(a),1.70),(.20*math.cos(a),.20*math.sin(a),1.78)],.010,'ahsap',6) for a in np.arange(.4,6.4,1.571)]
    for i in range(8): z=1.62-.12*i;w=.11+.012*i;ku((.15,.06,z-.06),(.08+.01*i,2*w,.122),'palto',don(.3))
    tor((-.17,-.08,1.72),(0,0,1),[(0,.15),(.012,.15),(.014,.095),(.11,.085),(.12,.06)],'koyu',18)
yer(aski,-.42,HY-.38,0,-1.2)
# ---- masa ortada, yüzü kapıya
MX,MY=.55,.55
def masa():
    ku((0,0,.755),(.92,1.85,.045),'ahsap');[ku((0,s*.66,.37),(.80,.46,.72),'ahsap') for s in(1,-1)];ku((.36,0,.45),(.03,.90,.56),'ahsap')
    for s in(1,-1): [(ku((-.408,s*.66,.17+.215*i),(.014,.40,.19),'ahsap'),ku((-.424,s*.66,.20+.215*i),(.018,.13,.016),'pirinc')) for i in range(3)]
yer(masa,MX,MY);ZM=.7785;ku((MX-.05,MY,ZM+.003),(.56,.86,.006),'koyu')
exec(k0[k0.index("def telefon():"):k0.index("def sandalye(")]);yer(telefon,MX+.12,MY-.68,ZM,math.pi*.92)
def lamba():                                                               # yeşil camlı masa lambası, zincirli
    tor((0,0,0),(0,0,1),[(0,.095),(.012,.092),(.025,.05),(.035,.012),(.30,.010)],'pirinc',20);boru([(0,0,.30),(-.04,0,.335),(-.10,0,.335)],.008,'pirinc',6);n=12
    for i in range(n):
        a,b=math.pi*i/n,math.pi*(i+1)/n;f=lambda t,y,r:(-.10+r*math.cos(t),y,.305+r*.85*math.sin(t));q([f(a,-.13,.075),f(a,.13,.075),f(b,.13,.075),f(b,-.13,.075)],[bol('abajur',*t) for t in((0,0),(1,0),(1,1),(0,1))]);q([f(b,-.13,.072),f(b,.13,.072),f(a,.13,.072),f(a,-.13,.072)],[bol('isik',*t) for t in((0,0),(1,0),(1,1),(0,1))])
    boru([(-.06,.06,.31),(-.06,.06,.20)],.0018,'pirinc',4)
yer(lamba,MX+.28,MY+.52,ZM)
def kd(ad,x,y,a,w=.21,h=.28,z=0.): yer(lambda:(res(ad,[(-h/2,w/2,.002),(-h/2,-w/2,.002),(h/2,-w/2,.002),(h/2,w/2,.002)]),ku((0,0,.0008),(h,w,.0014),'beyaz')),x,y,ZM+z,a)
kd('kagit0',MX-.08,MY-.10,.12,z=.007);kd('kagit2',MX-.06,MY+.16,-.10,z=.007);kd('not',MX+.10,MY-.22,-.35,.19,.127,.010);[ku((MX+.02,MY+.72,ZM+.012+.021*i),(.31,.24,.018),('karton','bej','karton')[i%3],don(rr.normal(0,.12))) for i in range(7)]
exec(k0[k0.index("def bardak("):k0.index("def kulaklik(")].replace("'cop'","'gri'"));bardak(MX-.26,MY-.36,ZM);kul(MX+.24,MY-.30,ZM);tor((MX+.30,MY+.18,ZM),(0,0,1),[(0,.036),(.10,.038),(.10,.034,'siyah')],'deri',14);[boru([(MX+.30,MY+.18,ZM+.02),(MX+.30+.03*math.cos(a),MY+.18+.03*math.sin(a),ZM+.17)],.0035,('kirmizi','siyah','pirinc')[i%3],6) for i,a in enumerate((0,1.3,2.6,3.9,5.2))];cop(MX-.62,MY+1.05,0)
exec(k0[k0.index("def sandalye("):k0.index("def kgt(")]);yer(lambda:sandalye('deri'),MX-.86,MY-.04,0,.14);yer(lambda:sandalye('kumas'),1.95,-1.05,0,math.pi-.5)
# ---- teyp sehpası, -Y duvarı: üstü boş, makine ayrı modeldir (a9_md_teyp.py); altında bant kutuları
TX=-.55
ku((TX,-HY+.36,.74),(1.50,.62,.04),'ahsap');[ku((TX+sx*.70,-HY+.36+sy*.26,.36),(.05,.05,.72),'koyu') for sx in(1,-1) for sy in(1,-1)];ku((TX,-HY+.36,.26),(1.42,.54,.03),'ahsap');[ku((TX-.55+.23*i,-HY+.34,.275+.125),(.035,.25,.25),('bej','karton','kirmizi','bej','dolapy')[i%5],don(rr.normal(0,.06))) for i in range(5)];ku((TX+.55,-HY+.36,.33),(.30,.36,.11),'karton')
# ---- duvarlar
for i,(x,z) in enumerate(((-1.95,1.48),(-1.18,1.62),(.52,1.50),(1.32,1.62))): dy('cizim%d'%i,x,.62,z,.455,-1,'koyu')
dy('harita',.95,1.45,1.18,.902,1);dy('saat',-.42+.62,.34,2.28,.34,1,'koyu') if 0 else None;dx('saat',3.18,.34,2.12,.34,1,'koyu');dy('mantar',2.30,.90,1.28,.521,1)
# floresan, boru, priz
ISK=[(-1.55,-.20),(.95,.55)]
for x,y in ISK: ku((x,y,ZT-.05),(.30,1.30,.10),'beyaz');[tor((x+s*.075,y-.61,ZT-.115),(0,1,0),[(0,.019,'beyaz'),(.03,.019,'isik'),(1.19,.019,'isik'),(1.22,.019,'beyaz')],'isik',8) for s in(1,-1)]
[boru([(-HX+.05,3.0,ZT-.14),(-HX+.05,-3.4,ZT-.14)],.014,'gri',6)];boru([(2.45,-HY+.03,ZT-.1),(2.45,-HY+.03,1.25)],.012,'gri',6);ku((2.45,-HY+.03,1.18),(.09,.05,.14),'gri')
tor((2.2,HY-.28,0),(0,0,1),[(0,.16),(.52,.19),(.52,.17,'siyah')],'gri',18)
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_OF_Oda").replace("M_AO_Esya","M_OF_Esya").replace("/tmp/t/ao.blend","/tmp/t/of.blend"))
json.dump(ISK+[(MX+.18,MY+.52,ZM+.29,.16)],open('/tmp/t/of_isik.json','w'))
