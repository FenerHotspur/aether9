# GİRİŞ HOLÜ: görev kontrol binasının cam kapılı ana girişi (sahibin medya paketi, resim 37'den esin; su sebili resim 30) -> Paket/Lobi/T_LB_Esya.png + /tmp/t/lb.blend
#   python3 Tools/a9_lb_lobi.py;  python3 Tools/a9_oda_pisir.py lb pisir      Eksen: +X güneye, otoparka bakan cam cephe; sıfır odanın ortası. 16 x 11,2 x 3,9 m. Dünyada -90 derece döner (yer: 81; 95).
# Sergi yoktur: duvarda üç teknik çizim, bir pirinç plaka, bir yön tablosu. Resimdeki fotoğrafların yerine bizim çizimlerimiz (hakkı açık fotoğrafımız yok).
k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("Paket/Atesleme/","Paket/Lobi/"))
exec(k0[k0.index("def saat(ad,sa,dk):"):k0.index("for i,(n_,sa,dk)")]);exec(k0[k0.index("def yuzey(ad"):k0.index("n1=lambda")]);n1=lambda h,w,s:gur(h,w,s,1.)[...,0];HX,HY,ZT=8.,5.6,3.9
kf=open('/home/claude/aether9/Tools/a9_of_arsiv.py',encoding='utf-8').read();exec(kf[kf.index("def ncd("):kf.index("# ---- raflar")]);exec(kf[kf.index("MV=(34,62,104)"):kf.index("for i in range(4): cizim('cizim%d'%i")] if "for i in range(4): cizim('cizim%d'%i" in kf else kf[kf.index("MV=(34,62,104)"):kf.index("cizim('cizim",kf.index("def cizit"))].rsplit('\n',1)[0]+'\n')
TY=lambda z:ImageFont.truetype('/home/claude/aether9/Content/Slate/Fonts/CourierPrime-Regular.ttf',z);GA=lambda z:ImageFont.truetype('/home/claude/aether9/Content/Slate/Fonts/EBGaramond-Regular.ttf',z)
for i in range(4): cizim('cizim%d'%i,i*604,0,600,440,MV,cizit(i),110)
cizim('saat',2420,0,300,300,KREM,saat('CAPE',7,20),70)
def pirinc(d,e,k):
    C=(74,54,24);[d.text((210,h),s,font=GA(b),fill=C,anchor='mm') for s,h,b in(('CAPE HALCYON',44,42),('SPACE CENTER',88,34),('OPENED 1957.  STILL OPEN.',142,24),('THIS HALL WAS BUILT FOR FORTY PEOPLE',188,17),('AND A LOT OF GOODBYES.',214,17))];d.rectangle([10,10,409,249],outline=C,width=2);[d.ellipse([x-5,y-5,x+5,y+5],fill=(120,94,48)) for x in(24,396) for y in(24,236)]
cizim('plaka',2724,0,420,260,(196,160,92),pirinc,80)
def reh(d,e,k):
    d.text((250,40),'DIRECTORY',font=Fk(40),fill=(236,232,216),anchor='mm');d.line([20,72,480,72],fill=(160,160,150),width=2)
    for i,(a,b_) in enumerate((('ROOF','WEATHER.  LOOK UP.'),('3','FIRING ROOM'),('2','FLIGHT SURGEON'),('2','PAYROLL.  FRIDAYS.'),('1','RECORDS, STREET SIDE'),('1','YOU ARE HERE'),('B','LOST PROPERTY.  ASK BILL.'))): y=104+42*i;d.text((60,y),a,font=Fk(27),fill=(236,196,96),anchor='mm');d.text((120,y),b_,font=Fk(27),fill=(236,232,216),anchor='lm')
cizim('rehber',3148,0,500,400,(26,28,30),reh,120)
cizim('defter',3652,0,400,260,(232,226,206),lambda d,e,k:([d.line([10,40+26*i,390,40+26*i],fill=(150,170,190),width=1) for i in range(8)],d.line([200,0,200,260],fill=(120,100,80),width=3),[d.text((18+200*(i%2),30+26*(i//2)),s,font=GA(17),fill=(40,50,110),anchor='lm') for i,s in enumerate(('N. Marlow, 18','to see my father','R. Ortiz, Hangar B','the usual','A family, Ohio','brought a table','nobody','checking the door'))]),200)
cizim('ziyaret',3652,264,400,110,(214,208,188),lambda d,e,k:(d.text((200,36),'VISITORS, PLEASE SIGN IN.',font=Fk(24),fill=(40,40,44),anchor='mm'),d.text((200,76),'CREW, PLEASE SIGN BACK IN.',font=Fk(24),fill=(150,40,30),anchor='mm')),160)
N=508
t=np.float32((176,188,194))[None,None]*(1+.02*ncd(N,N,30))[...,None]*np.ones((N,N,1),'f')                                 # terrazzo: açık zemin, taş kırıkları
for r_,n_ in((3.6,900),(2.4,2200),(1.5,3600)):
    for _ in range(n_): c_=[(120,132,142),(206,212,214),(92,98,104),(128,146,176),(196,204,210)][int(rg.integers(5))];cv2.ellipse(t,(int(rg.integers(N)),int(rg.integers(N))),(max(1,int(r_*rg.uniform(.6,1.4))),max(1,int(r_*rg.uniform(.4,1.)))),float(rg.uniform(0,180)),0,360,tuple(float(v) for v in np.float32(c_)*(1+.08*rg.normal())),-1,cv2.LINE_AA)
t=cv2.GaussianBlur(t,(0,0),.6);pr=np.float32((92,140,168));t[:3]=pr;t[:,:3]=pr;
Y2=lambda n,W,H,k=1.:cv2.resize(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Yuzey2/'+n+'.png'),(W,H),interpolation=cv2.INTER_AREA).astype('f')*k     # sahibin resminden (a9_yz_parca.py)
yuzey('terra',2,446,1016,N,Y2('terrazzo',1016,N,1.10),88);A[446:446+N,2:1018,3]=np.clip(96-(Y2('terrazzo',1016,N).mean(2)-150)*.35,66,150)
sv=np.float32((186,196,200))[None,None]*(1+.03*ncd(N,N,60)+.018*ncd(N,N,1.2)+.02*ncd(N,N,6))[...,None];yuzey('siva',2,1700-316,508,308,Y2('siva',508,308,1.12),205)
bt=np.float32((146,154,158))[None,None]*(1+.05*ncd(N,N,44)+.025*ncd(N,N,1.1)+.03*ncd(N,N,7))[...,None];[cv2.circle(bt,(int(rg.integers(N)),int(rg.integers(N))),int(rg.integers(1,4)),(104,110,114),-1,cv2.LINE_AA) for _ in range(90)];yuzey('beton',1026,446,N,N,bt,200)
xx=np.arange(N);dm=cv2.GaussianBlur(rg.normal(0,1,(N,N)).astype('f'),(0,0),sigmaX=1.4,sigmaY=70);dm/=dm.std();cv_=np.float32((58,88,134))[None,None]*(1+.15*dm+.05*ncd(N,N,30))[...,None]
for k_ in range(4): x_=k_*127;cv_[:,x_:x_+126]*=1+.07*rg.normal();cv_[:,x_:x_+2]*=.45
yuzey('ceviz',1538,446,N,N,Y2('lambri',1016,575,1.05)[:,:900][:, :, :] if 0 else cv2.resize(Y2('lambri',1016,575,1.05)[:,:1016],(N,N),interpolation=cv2.INTER_AREA),108)
def kapi(d,e,k): d.rectangle([0,0,300,508],fill=(150,152,150));d.line([150,0,150,508],fill=(60,62,62),width=4);[d.line([x,20,x,488],fill=(136,138,136),width=2) for x in(20,130,170,280)]
cizim('asansor',2050,446,300,508,(150,152,150),kapi,74)
def kat(d,e,k): d.pieslice([40,20,360,340],180,360,fill=(28,28,30),outline=(170,136,72),width=5);[d.text((200+118*math.cos(a),180-118*math.sin(a)),s,font=Fk(34),fill=(236,226,190),anchor='mm') for a,s in((2.75,'1'),(1.95,'2'),(1.2,'3'),(.42,'R'))];d.line([200,180,200-96*math.cos(.39),180-96*math.sin(.39)],fill=(230,190,96),width=5)
cizim('katlar',2354,446,400,200,(58,40,26),kat,110)
def har(s,w,h,z): return lambda d,e,k:d.text((w/2,h/2),s,font=GA(z),fill=(206,172,104),anchor='mm')
cizim('ad',2354,650,1000,110,(134,88,58),har('CAPE HALCYON SPACE CENTER',1000,110,60),110)
cizim('bilgi',2354,764,600,120,(134,88,58),har('FIRING ROOM    3',600,120,60),110);cizim('cikis',2960,764,300,120,(24,60,40),cikis if 0 else (lambda d,e,k:(d.text((150,60),'EXIT',font=Fk(84),fill=(170,255,190),anchor='mm'),e.text((150,60),'EXIT',font=Fk(84),fill=250,anchor='mm'))),120)
kaz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.4
RN=(('celik',(172,174,170),66,0,kaz),('gri',(118,124,122),120,.15,None),('koyu',(44,46,46),150,.1,None),('siyah',(24,24,25),90,0,None),('deri',(34,32,31),88,.05,None),('beyaz',(222,220,208),120,0,None),('pirinc',(172,138,74),76,.05,kaz),('sebil',(150,158,140),110,.3,None),('ahsap',(116,74,44),110,.05,None),('kirmizi',(166,36,28),100,.1,None),('yesil',(62,96,52),190,0,None),('toprak',(150,86,60),190,.1,None),('lastik',(38,38,38),215,.2,None),('abajur',(222,206,166),120,0,None),('mavi',(44,66,104),190,0,None),('kagit',(226,222,206),205,.05,None),('cam',(120,140,144),62,0,None),('kahve',(52,32,20),70,0,None))
for i,(ad,c,p,as_,uz) in enumerate(RN): koy(ad,c,(i%9)*254,960+212*(i//9),250,208,p,as_,.05,uz)
cizim('isik',2296,1400,300,100,(255,248,232),lambda d,e,k:e.rectangle([0,0,300,100],fill=255),30)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<62),62,A[:,:,3]);cv2.imwrite(K+'T_LB_Esya.png',A[:2048])
def bol(ad,a,b,k=2): x,y,w,h=Y.get(ad) or Y[dict(kehribar='pirinc').get(ad,'koyu')];return((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/2048)
# ================================================ geometri
exec(k0[k0.index("def don(a)"):k0.index("HX,HY,ZT,KT")]);exec(k0[k0.index("def telefon():"):k0.index("def kgt(")]);exec(k0[k0.index("def bardak("):k0.index("def cop(")])
def dose_(ad,o,u,v,L,H,du,dv,kay=0):                                           # dikdörtgen kareli yüzey; taşan kısım kesilir, doku ölçüsü bozulmaz
    o,u,v=(np.array(t,float) for t in(o,u,v))
    for j in range(int(math.ceil(H/dv-1e-6))):
        x=-(j%2)*kay*du
        while x<L-1e-6:
            a0,a1,b0,b1=max(x,0),min(x+du,L),j*dv,min((j+1)*dv,H)
            if a1-a0>1e-4: s0,s1,t1=(a0-x)/du,(a1-x)/du,(b1-b0)/dv;q([o+u*a0+v*b0,o+u*a1+v*b0,o+u*a1+v*b1,o+u*a0+v*b1],[bol(ad,*w) for w in((s0,1),(s1,1),(s1,1-t1),(s0,1-t1))])
            x+=du
dose_('terra',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,2.4,1.2,.5);izgara('beton',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,2.)
BX,BY=(-5.4,-2.6,.2,3.,5.8),(-1.95,1.95)                                   # kaset kirişler
for x in BX: ku((x,0,ZT-.21),(.26,2*HY,.42),'beton')
for y in BY: [ku(((a+b)/2,y,ZT-.20),(b-a-.26,.26,.40),'beton') for a,b in zip((-HX-.13,)+BX,BX+(HX+.13,))]
ISK=[]
for i,x in enumerate((-6.75,-4.,-1.2,1.6,4.4,6.95)):
    for y in(-3.75,0.,3.75):
        tor((x,y,ZT),(0,0,-1),[(0,.33,'gri'),(.09,.33,'gri'),(.10,.29,'beyaz')],'gri',22);n=22
        for k_ in range(n): a,b=2*math.pi*k_/n,2*math.pi*(k_+1)/n;q([(x,y,ZT-.101),(x+.29*math.cos(b),y+.29*math.sin(b),ZT-.101),(x+.29*math.cos(a),y+.29*math.sin(a),ZT-.101)],[bol('isik',.5,.5)]*3)
        ISK.append((x,y))
for x,y in((-2.6+1.4,-3.75+.95),(3.+1.4,3.75-.95)): ku((x,y,ZT-.012),(.50,.50,.025),'beyaz');[ku((x,y-.19+.076*i,ZT-.03),(.42,.018,.02),'koyu') for i in range(6)]
# yan duvarlar, süpürgelik
dose_('siva',(HX,HY,0),(-1,0,0),(0,0,1),2*HX,ZT,2.,1.3);dose_('siva',(-HX,-HY,0),(1,0,0),(0,0,1),2*HX,ZT,2.,1.3);[ku((0,s*(HY-.012),.06),(2*HX,.024,.12),'koyu') for s in(1,-1)]
# arka duvar: ceviz kaplama, iki asansör, merdiven kapısı
dose_('ceviz',(-HX,HY,0),(0,-1,0),(0,0,1),2*HY,ZT,1.35,1.3);[ku((-HX+.006,0,z),(.012,2*HY,.018),'pirinc') for z in(1.3,2.6)];ku((-HX+.012,0,.06),(.024,2*HY,.12),'koyu')
def duv(ad,y,w,z,h,o=.03,c='koyu'): ku((-HX+o/2,y,z+h/2),(o,w+.05,h+.05),c);res(ad,[(-HX+o+.002,y-w/2,z),(-HX+o+.002,y+w/2,z),(-HX+o+.002,y+w/2,z+h),(-HX+o+.002,y-w/2,z+h)])
for y in(1.15,-1.15): duv('asansor',y,1.15,.0,2.15,.04,'celik');duv('katlar',y,.70,2.30,.35,.02,'ahsap')
ku((-HX+.02,0,1.15),(.03,.13,.24),'pirinc');[tor((-HX+.035,0,z),(1,0,0),[(0,.022),(.012,.022),(.016,.016)],'siyah',12) for z in(1.11,1.19)]
duv('ad',0,4.6,2.92,.506,.012,'ahsap');duv('bilgi',2.55,.85,1.55,.17,.012,'ahsap')
ku((-HX+.03,-3.6,1.05),(.05,.95,2.10),'gri');ku((-HX+.05,-3.95,1.02),(.05,.05,.16),'celik');duv('cikis',-3.6,.40,2.25,.16,.05,'gri')
# sütunlar
for x in(-3.6,3.4):
    for y in(-3.75+.45,3.75-.45) if x<0 else (-3.3,): tor((x,y,0),(0,0,1),[(0,.31),(.12,.31,'koyu'),(.12,.30),(ZT-.1,.30)],'beton',26)
# cam cephe: ortada dört kanat kapı, yanlarda sabit cam, üstte vasistas
XC=HX-.05;Z1,Z2=2.35,3.35
izgara('beton',(XC,-HY,Z2),(0,1,0),(0,0,1),2*HY,ZT-Z2,1.4,False)
for s in(1,-1): izgara('beton',(XC,s*4.9 if s>0 else -HY,0),(0,1,0),(0,0,1),HY-4.9,Z2,1.4,False)
DK=(-4.9,-3.4,-1.95,-.975,0.,.975,1.95,3.4,4.9)
for i,y in enumerate(DK): ku((XC,y,Z2/2),(.09,.055 if 2<i<6 else .075,Z2),'gri')
[ku((XC,0,z),(.09,9.8,h),'gri') for z,h in((Z1,.10),(Z2-.03,.07))];[ku((XC,s*(4.9+1.95)/2,z),(.08,2.95,h),'gri') for s in(1,-1) for z,h in((.06,.12),(1.02,.05))]
for a,b in zip(DK[2:6],DK[3:7]): m=(a+b)/2;ku((XC,m,.13),(.05,b-a-.05,.24),'celik');ku((XC,m,Z1-.10),(.05,b-a-.05,.10),'celik');ku((XC-.055,b-.12 if a in(-1.95,0.) else a+.12,1.08),(.03,.035,.42),'pirinc');[ku((XC,y,Z1/2),(.05,.055,Z1-.1),'celik') for y in(a+.05,b-.05)]
ku((HX-1.05,0,.010),(1.5,3.7,.018),'lastik');[ku((HX-1.05,y,.021),(1.46,.012,.006),'koyu') for y in np.arange(-1.75,1.8,.10)]
# danışma: kavisli ceviz tezgâh
CX,CY,R0=.35,HY+.55,2.95;AA=[math.radians(-157+134*i/16) for i in range(17)]
def yay(r,z): return [(CX+r*math.cos(a),CY+r*math.sin(a),z) for a in AA]
for r,z0,z1,ad,s in((R0,.12,1.02,'ceviz',1),(R0-.05,0,.12,'celik',1),(R0-.12,0,.74,'gri',-1),(R0+.02,1.02,1.08,'celik',1),(R0-.42,1.02,1.08,'ahsap',-1),(R0-.62,.70,.74,'ahsap',-1)):
    P,Q_=yay(r,z0),yay(r,z1)
    for i in range(16): g=[P[i],P[i+1],Q_[i+1],Q_[i]];u=[(i%4)/4,(i%4+1)/4];w=[bol(ad,u[0],1),bol(ad,u[1],1),bol(ad,u[1],0),bol(ad,u[0],0)];q(g if s>0 else g[::-1],w if s>0 else w[::-1])
for r0,r1,z,ad,s in((R0-.42,R0+.02,1.08,'ahsap',1),(R0-.42,R0-.12,1.02,'gri',-1),(R0-.62,R0-.12,.74,'ahsap',1)):
    P,Q_=yay(r0,z),yay(r1,z)
    for i in range(16): g=[P[i],Q_[i],Q_[i+1],P[i+1]];w=[bol(ad,(i%4)/4,0),bol(ad,(i%4)/4,1),bol(ad,(i%4+1)/4,1),bol(ad,(i%4+1)/4,0)];q(g if s>0 else g[::-1],w if s>0 else w[::-1])
for a in(AA[0],AA[-1]): x,y=CX+(R0-.21)*math.cos(a),CY+(R0-.21)*math.sin(a);ku((x,y,.52),(.44,.05,1.0),'ceviz',don(a))
T_=lambda g,r=R0-.2:(CX+r*math.cos(math.radians(g)),CY+r*math.sin(math.radians(g)))
x,y=T_(-118);yer(telefon,x,y,1.08,math.radians(62+180));x,y=T_(-88);yer(lambda:(ku((0,0,.012),(.34,.52,.020),'koyu'),q([(-.16,-.25,.0235),(.16,-.25,.0235),(.16,.25,.0235),(-.16,.25,.0235)],[bol('defter',*t) for t in((0,1),(0,0),(1,0),(1,1))][::1]),boru([(.13,.05,.03),(.02,.12,.03)],.004,'siyah',5)),x,y,1.08,math.radians(180))
x,y=T_(-66);yer(lambda:(tor((0,0,0),(0,0,1),[(0,.045,'siyah'),(.012,.045,'siyah'),(.014,.036),(.034,.026),(.042,.008),(.050,.006)],'pirinc',16)),x,y,1.08)
x,y=T_(-78,R0-.12);yer(lambda:(ku((.0,0,.075),(.02,.44,.14),'koyu'),res('ziyaret',[(-.012,.21,.015),(-.012,-.21,.015),(-.012,-.21,.130),(-.012,.21,.130)][::-1][2:]+[(-.012,.21,.015),(-.012,-.21,.015),(-.012,-.21,.130),(-.012,.21,.130)][::-1][:2]) if 0 else res('ziyaret',[(.012,-.21,.015),(.012,.21,.015),(.012,.21,.130),(.012,-.21,.130)])),x,y,1.08,math.radians(-90))
def lamb():
    tor((0,0,0),(0,0,1),[(0,.075),(.02,.07),(.025,.012),(.30,.010)],'pirinc',14);boru([(0,0,.29),(.04,0,.36),(.12,0,.37)],.009,'pirinc',6);tor((.12,0,.385),(0,0,-1),[(0,.03),(.03,.07),(.10,.115),(.10,.108,'isik'),(.04,.06,'isik')],'yesil',18)
x,y=T_(-138);yer(lamb,x,y,1.08,math.radians(80))
yer(lambda:sandalye('deri'),.25,HY-1.0,0,math.radians(-90))
[ku((-.35+.42*i,HY-.42,.60),(.40,.42,1.2),'gri') for i in(-2,-1)];[ku((-.35+.42*i,HY-.64,.30+.36*j),(.36,.02,.32),'gri') or ku((-.35+.42*i,HY-.655,.38+.36*j),(.10,.012,.02),'celik') for i in(-2,-1) for j in range(3)];ku((-.98,HY-.42,1.24),(.36,.26,.08),'kagit')
def dy(ad,x,w,z,h,s=1,c='koyu'): Y_=s*(HY-.012);ku((x,Y_,z+h/2),(w+.05,.022,h+.05),c);Y_-=s*.0125;res(ad,[(x-s*w/2,Y_,z),(x+s*w/2,Y_,z),(x+s*w/2,Y_,z+h),(x-s*w/2,Y_,z+h)])
dy('saat',1.75,.52,2.38,.52);dy('plaka',.35,.84,1.62,.52,1,'pirinc');dy('cizim1',-1.05,.76,1.62,.557,1,'siyah');dy('cizim0',3.0,.76,1.62,.557,1,'siyah')
dy('rehber',-5.15,1.10,1.25,.88,-1,'pirinc');dy('cizim2',1.35,.90,1.45,.66,-1,'siyah')
# bekleme köşesi: siyah deri, krom ayak; sehpada kül tablası (gazeteler ayrı model)
def koltuk(w):
    ku((0,0,.36),(.74,w,.15),'deri');n=max(1,round(w/.62));[ku((.02,-w/2+w*(i+.5)/n,.455),(.66,w/n-.02,.07),'deri') for i in range(n)];ku((-.33,0,.66),(.13,w,.50),'deri',np.array(((.985,0,.174),(0,1,0),(-.174,0,.985))));[boru([(.32,s*(w/2+.035),.02),(.32,s*(w/2+.035),.56),(-.30,s*(w/2+.035),.56),(-.30,s*(w/2+.035),.02),(.32,s*(w/2+.035),.02)],.014,'celik',6) for s in(1,-1)];[ku((0,s*(w/2+.035),.575),(.50,.06,.03),'deri') for s in(1,-1)]
yer(lambda:koltuk(1.92),1.35,-HY+.55,0,math.radians(90));yer(lambda:koltuk(.72),-.55,-HY+1.75,0,math.radians(8));yer(lambda:koltuk(.72),3.05,-HY+1.95,0,math.radians(196))
ku((1.25,-HY+1.75,.40),(1.15,.62,.035),'ahsap');[boru([(1.25+sx*.50,-HY+1.75+sy*.24,.39),(1.25+sx*.52,-HY+1.75+sy*.26,0)],.012,'celik',6) for sx in(1,-1) for sy in(1,-1)];kul(1.62,-HY+1.90,.4175);bardak(.86,-HY+1.58,.4175)
def ayakli(): tor((0,0,0),(0,0,1),[(0,.15),(.025,.14),(.03,.014),(1.50,.012)],'pirinc',16);tor((0,0,1.36),(0,0,1),[(0,.21),(.26,.13),(.26,.12,'isik'),(0,.20,'isik')],'abajur',20)
yer(ayakli,2.75,-HY+.42)
def bitki(x,y,h=1.):
    tor((x,y,0),(0,0,1),[(0,.17),(.34,.22),(.36,.235),(.40,.235),(.40,.21),(.36,.20,'kahve')],'toprak',18);g=np.random.default_rng(int(abs(x)*10))
    for i in range(22): a=i*2.4;u=(.28+.22*g.random())*h;z=.36+.05;b_=.55+.5*g.random();P=[(x+math.cos(a)*u*s,y+math.sin(a)*u*s,z+hh*h*b_) for s,hh in((0,0),(.25,.55),(.65,.95),(1.1,.80))];boru(P,.012,'yesil',4)
bitki(HX-.75,-4.75);bitki(HX-.75,4.75);bitki(-HX+.55,4.9,1.1)
# su sebili: resim 30; suyu kod akıtır (A9ExpeditionIndoor.cpp), musluk (-6.55,-5.19,1.045)
SX,SY=-6.55,-HY+.24
ku((SX,SY,.50),(.40,.36,.86),'sebil');ku((SX,SY,.035),(.38,.34,.07),'siyah');[ku((SX-.10+.10*0,SY+.183,.16+.030*i),(.14,.006,.010),'koyu') for i in range(8)];ku((SX+.10,SY+.183,.26),(.15,.004,.24),'sebil');ku((SX,SY+.184,.76),(.09,.004,.025),'pirinc')
ku((SX,SY,.945),(.42,.38,.03),'celik');[ku(c,s,'celik') for c,s in(((SX+.20,SY,.975),(.02,.38,.05)),((SX-.20,SY,.975),(.02,.38,.05)),((SX,SY+.18,.975),(.42,.02,.05)),((SX,SY-.18,.995),(.42,.02,.09)))];tor((SX,SY,.9605),(0,0,1),[(0,.05),(.006,.048),(.0065,.001)],'koyu',14)
boru([(SX+.13,SY-.10,.96),(SX+.13,SY-.10,1.02),(SX+.115,SY-.085,1.045)],.012,'celik',8);ku((SX+.13,SY-.02,1.0),(.05,.035,.03),'celik')
# şemsiyelik, yangın söndürücü, çöp
tor((HX-.55,2.55,0),(0,0,1),[(0,.12),(.52,.14),(.52,.125,'siyah')],'pirinc',18);[boru([(HX-.55+dx_,2.55+dy_,.10),(HX-.55+dx_*2.1,2.55+dy_*2.1,.78),(HX-.55+dx_*2.1+.03,2.55+dy_*2.1,.86),(HX-.55+dx_*2.1+.07,2.55+dy_*2.1,.83)],.016,c,6) for dx_,dy_,c in((.04,.03,'siyah'),(-.05,.0,'mavi'),(.0,-.05,'siyah'))]
tor((-3.05,-HY+.16,.55),(0,0,1),[(0,.075),(.40,.075),(.46,.03),(.52,.03,'koyu')],'kirmizi',16);tor((4.35,HY-.30,0),(0,0,1),[(0,.15),(.60,.17),(.62,.12,'siyah')],'gri',18)
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_LB_Oda").replace("M_AO_Esya","M_LB_Esya").replace("/tmp/t/ao.blend","/tmp/t/lb.blend"))
lx,ly=T_(-138);json.dump(ISK+[(2.75,-HY+.42,1.42,.55),(lx+.02,ly+.10,1.30,.25)],open('/tmp/t/lb_isik.json','w'))
# sebilin suyu: musluktan yükselip sola (-X) düşen ince kavis; oyunda yalnız basılıyken görünür, z ölçeği basınçtır
V.clear();F.clear();U.clear();P=[(-.021*i,-.006*i,.095*math.sin(math.pi*i/11*.93)) for i in range(12)];boru(P,.0065,'cam',7);bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_LB_Su');me.from_pydata([tuple(100*c for c in p) for p in V],[],F);me.uv_layers.new(name='UV0');me.materials.append(bpy.data.materials.new('DV_Cam'));[setattr(f,'use_smooth',True) for f in me.polygons];o=bpy.data.objects.new('SM_LB_Su',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_LB_Su.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP')
