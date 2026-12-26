# YEMEKHANE: postane ve kantin binasının içi (sahibin iç mekân paketi 1, resim 05) -> Paket/Yemekhane/T_YM_Esya.png + /tmp/t/ym.blend; ışık ve model: Tools/a9_oda_pisir.py ym.   python3 Tools/a9_ym_yemek.py
# Kendi ekseni, metre, sağ elli: +X caddeye bakan camlar, z=0 zemin, sıfır odanın ortası. 12,6 x 17,6 m. Kapı ön duvarda y=5,1. İşaretler Cape Halcyon; gerçek marka yok.
k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("Paket/Atesleme/","Paket/Yemekhane/"))
ELI=lambda z:ImageFont.truetype(next(f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f)),z)
exec(k0[k0.index("def saat(ad,sa,dk):"):k0.index("for i,(n_,sa,dk)")]);exec(k0[k0.index("def yuzey(ad"):k0.index("hal=np.float32")]);exec(k0[k0.index("tk=np.float32"):k0.index("dv=np.float32")].replace("604,1580","0,0"));exec(k0[k0.index("isk=np.zeros"):k0.index("for i,(ad,c,p,as_)")].replace("1812,1980","2424,608"))
# ------------------------------------------------ resimli yüzeyler
def menu(d,e,k):                                                            # takılan plastik harfli tahta; harfler eksik kaldıkça benzeri takılmış
    d.rectangle([0,0,1200,800],fill=(52,34,24));[d.line([0,y,1200,y],fill=(40,25,17),width=2) for y in range(0,800,12)];d.rectangle([6,6,1194,794],outline=(168,166,158),width=12);T=(236,232,216)
    d.text((300,60),'BREAKFAST',font=Fk(50),fill=T,anchor='mm');d.text((900,60),'LUNCH',font=Fk(50),fill=T,anchor='mm')
    for x,L in((50,(('EGGS, TWO','.35'),('EGGS, THREE','.35'),('PANCAKES','.40'),('GRITS','.15'),('TOAST','.10'),('GRAPEFRUIT','.20'),('OATMEAL','.15'),('COFFEE','.10'),('MORE COFFEE','FREE'))),(650,(('CHILI','.55'),('MEAT LOAF','.60'),('FISH, FRIDAY','.60'),('FISH, OTHER DAYS','ASK'),('PIE, LIME','.25'),('PIE, YESTERDAY','.10'),('ICED TEA','.10'),('SOUP OF THE DAY','.30'),('WHAT IS IN IT','ASK')))):
        for i,(a_,b_) in enumerate(L): y=134+i*62;j=rr.integers(-3,4);d.text((x,y+j),a_,font=Fk(36),fill=T,anchor='lm');d.text((x+500,y+int(rr.integers(-3,4))),b_,font=Fk(36),fill=T,anchor='rm')
    d.text((600,722),'FLIGHT CREWS EAT FIRST.  THEY HAVE A LONG DRIVE.',font=Fk(36),fill=(244,206,110),anchor='mm')
cizim('menu',604,0,1200,800,(52,34,24),menu,200)
cizim('saat',1812,0,300,300,KREM,saat('CAPE',7,14),70)
def gazete(d,e,k):
    rk=np.random.default_rng(3);d.rectangle([0,0,600,800],fill=(214,206,186));d.text((300,44),'The Halcyon Beacon',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',46),fill=(40,38,36),anchor='mm');d.line([20,78,580,78],fill=(40,38,36),width=3);d.text((300,94),'CAPE HALCYON, JULY 1969                    TEN CENTS',font=Fk(16),fill=(60,58,54),anchor='mm');d.text((300,150),'NINE GOES TODAY',font=Fk(64),fill=(28,26,26),anchor='mm');d.text((300,200),'Weather "fine", says man looking up',font=Fk(28),fill=(50,48,46),anchor='mm')
    d.rectangle([30,232,330,470],fill=(150,146,136));d.polygon([(176,440),(190,440),(188,270),(183,250),(178,270)],fill=(232,228,214));d.rectangle([196,280,210,440],fill=(90,86,80));d.rectangle([30,440,330,470],fill=(92,88,80))
    for x0,y0,h in((350,232,540),(30,490,280),(190,490,280)):
        w=220 if x0==350 else 145
        for y in range(y0,y0+h,11): d.line([x0,y,x0+w-int(rk.integers(0,30)),y],fill=(112,106,98),width=4)
    d.text((460,560),'PIE CONTEST ENDS IN TIE',font=Fk(18),fill=(28,26,26),anchor='mm')
cizim('gazete',1812,304,600,800,(214,206,186),gazete,230)
def pano(d,e,k):
    rk=np.random.default_rng(6);[d.ellipse([x,y,x+3,y+2],fill=tuple(int(v) for v in np.array((158,118,76))*rk.uniform(.75,1.2))) for x,y in zip(rk.uniform(0,900,9000),rk.uniform(0,600,9000))]
    def kg(x,y,w,h,z,b,L,r=(40,40,44)): d.rectangle([x+5,y+6,x+w+5,y+h+6],fill=(96,70,44));d.rectangle([x,y,x+w,y+h],fill=z);d.text((x+w/2,y+26),b,font=Fk(22),fill=r,anchor='mm');[d.text((x+14,y+60+26*i),t,font=ELI(17),fill=r,anchor='lm') for i,t in enumerate(L)];d.ellipse([x+w/2-7,y-5,x+w/2+7,y+9],fill=(176,40,30))
    kg(30,30,250,260,(238,234,218),'SOFTBALL',('Propellant  14','Guidance      2','','Guidance says the','field is not level.'));kg(310,40,270,200,(246,218,104),'LOST',('One lunch box, blue.','Contains drawing by','my daughter. The lunch','you may keep.'));kg(610,30,260,250,(222,234,240),'CAR POOL',('Leaves 05:10.','Not 05:11.','','Ask Rosa, Hangar B'));kg(40,320,290,240,(240,224,214),'TO THE PIE THIEF',('We know it is you.','We have put a scale','under the shelf.','','- Guidance'));kg(360,280,220,290,(238,234,218),'BLOOD DRIVE',('Thursday.','Cookies after.','','No, not before.'));kg(610,320,260,230,(230,240,222),'CHOIR',('Needs one bass.','Has nine tenors.','Please.'))
cizim('mantar',2424,0,900,600,(158,118,76),pano,225)
def afis(d,e,k):
    for j in range(800): t=j/800;d.line([(0,j),(560,j)],fill=(int(22+226*t**1.7),int(66+120*t**1.3),int(112+10*t)))
    d.ellipse([150,150,410,410],fill=(244,232,200));d.ellipse([190,180,250,230],fill=(226,212,178));d.ellipse([300,260,370,330],fill=(226,212,178));d.polygon([(0,800),(0,640),(160,600),(300,650),(430,590),(560,640),(560,800)],fill=(24,44,58));d.text((280,700),'SOMEBODY',font=Fk(64),fill=(246,236,208),anchor='mm');d.text((280,758),'MADE THEIR LUNCH.',font=Fk(44),fill=(246,206,110),anchor='mm')
cizim('afis',3328,0,560,800,(22,66,112),afis,150)
def tb2(b_,z,r):
    def f(d,e,k): d.rectangle([6,6,594,144],outline=r,width=5);d.text((300,75),b_,font=Fk(62),fill=r,anchor='mm')
    return f
for i,(ad,t,z,r) in enumerate((('t_tepsi','TRAYS HERE',(222,216,198),(150,40,28)),('t_mutfak','KITCHEN',(60,74,84),(230,226,210)),('t_cik','STREET',(30,88,60),(232,232,220)))): cizim(ad,3328,804+154*i,600,150,z,tb2(t,z,r),140)
# yemekler: tepsilerin içi, üstten
def yemek(d,e,k):                                                              # çırpılmış yumurta, fasulye, patates püresi, taze fasulye, sosis, mısır: her tane gölgesi, gövdesi ve parlaklığıyla
    rk=np.random.default_rng(12);T=lambda c,m:tuple(int(np.clip(v*m,0,255)) for v in c)
    def kap(x,y,L,q,f,c,par=1.):                                               # yuvarlak uçlu tane
        dx,dy=math.cos(f)*L/2,math.sin(f)*L/2
        for ox,oy,w_,m in((2.5,3.5,1.10,.42),(0,0,1.,.80),(-.10*q,-.16*q,.78,1.),(-.18*q,-.30*q,.46,1.16)):
            r_=q*w_;d.line([x-dx+ox,y-dy+oy,x+dx+ox,y+dy+oy],fill=T(c,m),width=max(int(2*r_),1));[d.ellipse([x+s_*dx+ox-r_,y+s_*dy+oy-r_,x+s_*dx+ox+r_,y+s_*dy+oy+r_],fill=T(c,m)) for s_ in(-1,1)]
        r_=q*.16*par;x-=.30*q;y-=.48*q;d.ellipse([x-r_*2.2,y-r_,x+r_*2.2,y+r_],fill=T(c,1.9))
    TA=(((222,176,72),130,(6,20),(13,24),((246,212,104),(250,224,130),(238,196,84))),((86,34,18),330,(8,13),(6.5,8.5),((150,70,36),(168,84,44),(136,58,30))),((236,224,190),70,(60,130),(16,26),((248,238,208),(244,232,198),(250,243,220))),((52,80,28),150,(70,120),(5.5,7.5),((92,132,50),(108,148,60),(80,116,42))),((92,44,22),26,(90,130),(17,21),((172,92,48),(158,78,40),(184,104,58))),((186,132,28),560,(2,6),(6.5,8.5),((248,204,64),(252,216,88),(240,190,50))))
    for i,(ze,say,Lb,qb,R_) in enumerate(TA):
        x0=(i%3)*300;y0=(i//3)*300;im=Image.new('RGB',(300,300),ze);es=d;d=ImageDraw.Draw(im);yon=rk.uniform(0,3.14)
        for _ in range(say): kap(rk.uniform(-8,308),rk.uniform(-8,308),rk.uniform(*Lb),rk.uniform(*qb),(yon+rk.normal(0,.35)) if i in(3,4) else rk.uniform(0,3.14),R_[rk.integers(0,3)],.7 if i in(0,2) else 1.)
        z=np.asarray(im).astype('f');z=cv2.GaussianBlur(z,(0,0),(3.2,1.3,1,1.2,2.6,1.2)[i])
        if i==2: h_=sum(cv2.GaussianBlur(rk.normal(0,1,(300,300)).astype('f'),(0,0),q_)*q_*w_ for q_,w_ in((26,1.),(9,.55),(3,.22)));gy,gx=np.gradient(h_);z=np.float32(R_[1])*np.clip(.90-.55*gx-.75*gy,.55,1.12)[...,None]      # püre: kaşık izli yumuşak yüzey
        z=z*(1+.035*rk.normal(0,1,(300,300,1)));im=Image.fromarray(z.clip(0,255).astype('uint8'));d=es;d._image.paste(im.crop((0,0,297,297)),(x0,y0))
cizim('yemek',2424,812,900,600,(206,150,60),yemek,110)
# ------------------------------------------------ zemin ve duvar
N=1200;dm=np.zeros((N,N,3),'f');h_=N//4
for i in range(4):
    for j in range(4):
        c=np.float32((34,33,31)) if (i+j)%2 else np.float32((172,196,204));t=c*(1+.05*n1(h_,h_,1.3)+.05*n1(h_,h_,26)+rr.normal(0,.03))[...,None]
        if (i+j)%2==0: t*=(1-.10*np.clip(n1(h_,h_,(3))-.9,0,1))[...,None]
        else: t+=np.float32((26,27,28))*np.clip(n1(h_,h_,4)-.8,0,1)[...,None]
        t[:2]*=.55;t[:,:2]*=.55;t[-1:]*=.7;dm[i*h_:(i+1)*h_,j*h_:(j+1)*h_]=t
for _ in range(60): x,y=rr.integers(0,N,2);a_=rr.uniform(0,3.14);L=rr.uniform(20,150);cv2.line(dm,(int(x),int(y)),(int(x+L*math.cos(a_)),int(y+L*math.sin(a_))),tuple(float(v) for v in rr.uniform(60,130)*np.ones(3)),1,cv2.LINE_AA)
yuzey('dama',0,808,N,N,dm,92);pr=np.clip(88+34*n1(N,N,22)+18*n1(N,N,5),58,215);A[808:808+N,0:N,3]=pr
def ncd(h,w,s):                                                              # uçları birleşen gürültü: duvarda ek yeri görünmez
    f_=np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(h)[:,None]**2+np.fft.rfftfreq(w)[None]**2));z=np.fft.irfft2(np.fft.rfft2(rg.normal(0,1,(h,w)))*f_,(h,w));return np.float32((z-z.mean())/z.std())
r_=ncd(600,600,1.5)+.6*ncd(600,600,3.2);r_=(np.roll(r_,1,0)-r_)+.5*(np.roll(r_,1,1)-r_)      # rulo izi: ışık yukarıdan gelir
dv=np.float32((186,212,218))[None,None]*(1+.040*r_/r_.std()+.010*ncd(600,600,.7)+.012*ncd(600,600,34))[...,None];yuzey('siva',1204,1108,600,600,dv,205)
fy=np.zeros((400,400,3),'f')+np.float32((150,176,120));[fy.__setitem__((slice(i*100,i*100+4),slice(None)),np.float32((196,204,204))) for i in range(4)];[fy.__setitem__((slice(None),slice(i*100,i*100+4)),np.float32((196,204,204))) for i in range(4)];fy*=(1+.03*n1(400,400,1.2)+.03*ncd(400,400,30))[...,None];yuzey('fayans',1812,1108,400,400,fy,70)
fm=np.zeros((500,500,3),'f')+np.float32((196,214,220));m_=n1(500,500,1.4);fm[m_>1.7]=(150,170,180);fm[m_<-2.]=(232,238,240);yuzey('formika',1812,1512,500,500,fm*(1+.03*n1(500,500,40))[...,None],80)
ciz2=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=60,sigmaY=.8)*.20
for i,(ad,c,p,as_,uz) in enumerate((('paslanmaz',(196,199,198),64,0,ciz2),('krom',(196,198,198),62,0,None),('turuncu',(206,84,34),120,0,None),('kahver',(112,62,38),125,0,None),('koyu',(46,46,46),150,0,None),('beyaz',(228,224,210),90,0,None),('ahsap',(146,96,54),150,0,None),('siyah',(24,24,25),120,0,None),('kirmizi',(178,30,22),74,0,None),('sari',(232,176,30),74,0,None),('tepsik',(120,72,44),130,0,None),('tepsiy',(108,124,84),130,0,None),('kahve',(48,28,17),72,0,None),('cam',(150,170,166),72,0,None),('portakal',(236,146,30),70,0,None),('tost',(196,132,66),190,0,None),('yesil',(60,112,52),160,0,None),('celikm',(110,112,112),130,.2,None),('deri',(156,120,96),150,0,None),('mavi',(52,92,140),130,0,None))):
    koy(ad,c,2424+(i%6)*254,1420+(i//6)*254,250,250,p,as_,.05,uz)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<60),60,A[:,:,3]);cv2.imwrite(K+'T_YM_Esya.png',A)
# ================================================ geometri
exec(k0[k0.index("def don(a)"):k0.index("HX,HY,ZT,KT")])
HX,HY,ZT=6.3,8.8,3.3
for i in range(10):                                                         # dama zemin: 1,26 m kareler, dokuda 4x4 karo
    for j in range(14): x0,y0=-HX+1.26*i,-HY+2*HY/14*j;k=int(rr.integers(2))*2;t=[(0,1),(1,1),(1,0),(0,0)];q([(x0,y0,0),(x0+1.26,y0,0),(x0+1.26,y0+2*HY/14,0),(x0,y0+2*HY/14,0)],[bol('dama',*v) for v in t[k:]+t[:k]])
izgara('tavan',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,.60)
izgara('siva',(-HX,HY,0),(0,-1,0),(0,0,1),2*HY,ZT,1.6,False);izgara('siva',(HX,HY,0),(-1,0,0),(0,0,1),2*HX,ZT,1.6,False);izgara('siva',(-HX,-HY,0),(1,0,0),(0,0,1),2*HX,ZT,1.6,False)
izgara('fayans',(-HX+.012,3.4,.0),(0,-1,0),(0,0,1),3.4+HY-.02,1.6,.4,False);ku((-HX+.02,-2.7,1.615),(.03,12.2,.035),'paslanmaz')
SB,SU=.62,2.95;CY=(-8.4,3.3)                                                                 # cam duvarı
izgara('siva',(HX,-HY,0),(0,1,0),(0,0,1),3.75+HY,SB,1.2,False);izgara('siva',(HX,-HY,SU),(0,1,0),(0,0,1),2*HY,ZT-SU,1.2,False);izgara('siva',(HX,-HY,SB),(0,1,0),(0,0,1),CY[0]+HY,SU-SB,1.,False);izgara('siva',(HX,CY[1],SB),(0,1,0),(0,0,1),3.75-CY[1],SU-SB,1.,False);izgara('siva',(HX,6.45,0),(0,1,0),(0,0,1),HY-6.45,SU,1.2,False)
ku((HX-.03,(CY[0]+CY[1])/2,SB+.02),(.30,CY[1]-CY[0]+.1,.05),'beyaz');n=7
for i in range(n+1): y=CY[0]+(CY[1]-CY[0])*i/n;ku((HX+.05,y,(SB+SU)/2),(.13,.07 if 0<i<n else .12,SU-SB),'celikm')
[ku((HX+.05,(CY[0]+CY[1])/2,z),(.13,CY[1]-CY[0],.06),'celikm') for z in(SB+.06,1.95,SU-.03)]
for y in(3.79,5.1,6.41): ku((HX+.05,y,SU/2),(.13,.08,SU),'celikm')                            # sokak kapısı: iki camlı kanat
ku((HX+.05,5.1,2.2),(.13,2.6,.07),'celikm');ku((HX+.05,5.1,SU-.03),(.13,2.6,.06),'celikm');[(ku((HX+.05,y+s*.60,1.09),(.045,.07,2.18),'celikm'),ku((HX+.05,y,z),(.045,1.2,.10),'celikm')) for y in(4.45,5.75) for s in(1,-1) for z in(.06,2.12)];[boru([(HX-.02,y,.95),(HX-.07,y,.95),(HX-.07,y,1.25),(HX-.02,y,1.25)],.012,'krom',8) for y in(4.98,5.22)];ku((HX-.55,5.1,.008),(1.0,2.0,.016),'koyu')
[ku(c,s,'koyu') for c,s in(((0,HY-.01,.06),(2*HX,.03,.12)),((0,-HY+.01,.06),(2*HX,.03,.12)),((-HX+.02,6.1,.06),(.03,5.4,.12)))]
ISK=[(x,y) for y in(-7.0,-3.6,-.2,3.2,6.6) for x in(-3.9,.3,4.2)]
for x,y in ISK: ku((x,y,ZT-.01),(.66,1.32,.04),'beyaz');res('isik',[(x-.29,y+.62,ZT-.032),(x+.29,y+.62,ZT-.032),(x+.29,y-.62,ZT-.032),(x-.29,y-.62,ZT-.032)])
for x,y in((-1.8,-5.4),(2.2,1.6)): ku((x,y,ZT-.012),(.6,.6,.03),'beyaz');[ku((x,y-.24+.08*i,ZT-.03),(.5,.018,.02),'koyu') for i in range(7)]
def resd(ad,x,y,w,z,h,yuz=1): ku((x-yuz*.012,y,z+h/2),(.02,w+.06,h+.06),'krom');P=[(x+yuz*.003,y-w/2,z),(x+yuz*.003,y+w/2,z),(x+yuz*.003,y+w/2,z+h),(x+yuz*.003,y-w/2,z+h)];res(ad,P if yuz>0 else [P[1],P[0],P[3],P[2]])
def resy(ad,x,y,w,z,h,s): ku((x,y+s*.012,z+h/2),(w+.06,.02,h+.06),'ahsap');P=[(x-w/2,y-s*.003,z),(x+w/2,y-s*.003,z),(x+w/2,y-s*.003,z+h),(x-w/2,y-s*.003,z+h)];res(ad,P if s>0 else [P[1],P[0],P[3],P[2]])
resd('menu',-HX+.05,-1.9,2.4,1.72,1.45);resd('saat',-HX+.05,1.3,.46,2.2,.46);resy('mantar',2.4,HY-.03,1.8,1.0,1.2,1);resy('afis',-.6,HY-.03,.84,1.0,1.2,1);resy('afis',.2,-HY+.03,.84,1.05,1.2,-1);resd('t_mutfak',-HX+.05,4.55,.8,2.28,.2);resd('t_tepsi',-HX+.05,3.35-.55,.7,1.75,.175)
ku((-HX+.04,4.55,1.06),(.06,.94,2.12),'ahsap');[ku((-HX+.05,4.55+s*.53,1.09),(.10,.10,2.22),'koyu') for s in(1,-1)];ku((-HX+.05,4.55,2.2),(.10,1.16,.08),'koyu');ku((-HX+.075,4.20,1.1),(.012,.12,.42),'krom');ku((-HX+.075,4.55,.16),(.012,.86,.26),'paslanmaz')
# ------------------------------------------------ servis hattı: müşteri +x tarafında, aşçı arkada
X0,Y0,Y1=-3.55,-7.6,2.5;LY=Y1-Y0;MY=(Y0+Y1)/2
izgara('paslanmaz',(X0+.36,Y0,.10),(0,1,0),(0,0,1),LY,.78,.9,False);izgara('paslanmaz',(X0-.36,Y1,.10),(0,-1,0),(0,0,1),LY,.78,.9,False);ku((X0,MY,.05),(.62,LY-.06,.10),'siyah');[izgara('paslanmaz',(X0-.36*s,y,.10),(s,0,0),(0,0,1),.72,.78,.7,False) for y,s in((Y1,-1),(Y0,1))]
HZ=.90;WL=[(-7.35+i*.80) for i in range(8)]                                                   # sekiz sıcak kap
def tezgahust():
    kn=sorted([Y0,Y1]+[v for y in WL for v in(y-.34,y+.34)])
    for a,b in zip(kn,kn[1:]):
        if any(abs((a+b)/2-y)<.05 for y in WL): [ku((X0+s*.315,(a+b)/2,HZ-.012),(.13,b-a,.024),'paslanmaz') for s in(1,-1)]
        else: ku((X0,(a+b)/2,HZ-.012),(.76,b-a,.024),'paslanmaz')
tezgahust()
for i,y in enumerate(WL):
    u,v=(i%3)/3,((i//3)%2)/2;[izgara('paslanmaz',o,a_,(0,0,1),L,.12,.8,False) for o,a_,L in(((X0+.25,y+.34,HZ-.12),(0,-1,0),.68),((X0-.25,y-.34,HZ-.12),(0,1,0),.68),((X0+.25,y-.34,HZ-.12),(-1,0,0),.5),((X0-.25,y+.34,HZ-.12),(1,0,0),.5))]
    nx,ny=6,8;Z=lambda a,b:HZ-.055+.022*math.sin(a*7+i)*math.cos(b*6+i*2)-.03*(max(abs(a-.5),abs(b-.5))*2)**4
    for a in range(nx):
        for b in range(ny): c=[(a/nx,b/ny),((a+1)/nx,b/ny),((a+1)/nx,(b+1)/ny),(a/nx,(b+1)/ny)];q([(X0-.25+.5*p,y-.34+.68*r,Z(p,r)) for p,r in c],[bol('yemek',u+.32*p,v+.48*(1-r)) for p,r in c])
    boru([(X0-.10,y+.05,HZ-.03),(X0-.34,y+.16,HZ+.10)],.009,'krom',6);tor((X0-.10,y+.05,HZ-.045),(0,0,1),[(0,.03),(.02,.05),(.035,.052)],'krom',10)
for s,(zz,xx) in enumerate(((1.32,-.02),)):                                                   # hapşırma camı: çerçevesi ve üst rafı
    ku((X0+xx-.10,MY-.35,1.34),(.36,6.9,.02),'paslanmaz');[(boru([(X0+.30,y,HZ),(X0+.30,y,1.06),(X0+.08,y,1.33)],.012,'krom',8),boru([(X0-.24,y,HZ),(X0-.24,y,1.33)],.012,'krom',8)) for y in np.linspace(MY-3.75,MY+3.05,5)];boru([(X0+.30,MY-3.75,1.06),(X0+.30,MY+3.05,1.06)],.008,'krom',6);boru([(X0+.08,MY-3.75,1.33),(X0+.08,MY+3.05,1.33)],.008,'krom',6)
[boru([(X0+.40+.085*i,Y0+.1,.80),(X0+.40+.085*i,Y1-.1,.80)],.012,'krom',8) for i in range(4)];[boru([(X0+.36,y,.74),(X0+.68,y,.77)],.012,'krom',6) for y in np.arange(Y0+.4,Y1,1.6)]        # tepsi yolu
def yigin(x,y,z,n,ad): [ku((x+rr.normal(0,.004),y+rr.normal(0,.004),z+.011*i+.006),(.34,.45,.008),ad) for i in range(n)]
yigin(X0,2.14,HZ,20,'tepsik');yigin(X0,1.62,HZ,13,'tepsiy');[tor((X0-.02+.0*i,1.16,HZ+.022*i),(0,0,1),[(0,.06),(.018,.125),(.022,.125)],'beyaz',18) for i in range(9)]
def semaver(x,y,z): tor((x,y,z),(0,0,1),[(0,.17),(.03,.17),(.03,.155),(.50,.155),(.53,.12),(.56,.045),(.60,.02,'siyah')],'paslanmaz',24);tor((x+.15,y,z+.09),(1,0,0),[(0,.016),(.06,.016)],'krom',8);boru([(x+.21,y,z+.11),(x+.21,y,z+.05)],.012,'krom',8);ku((x+.21,y,z+.14),(.02,.07,.02),'siyah');boru([(x+.158,y+.05,z+.14),(x+.158,y+.05,z+.44)],.008,'cam',6)
ku((-HX+.42,1.9,.45),(.72,2.2,.90),'paslanmaz');semaver(-HX+.42,1.25,.90);semaver(-HX+.42,1.72,.90);[tor((-HX+.34+.10*(i%3),2.25+.10*(i//3),.90),(0,0,1),[(0,.034),(.075,.040),(.075,.036),(.01,.03)],'beyaz',12) for i in range(12)]
ku((-HX+.42,-6.6,1.0),(.80,1.5,2.0),'paslanmaz');[(ku((-HX+.83,y,1.0),(.02,.72,1.9),'paslanmaz'),boru([(-HX+.88,y+s*.28,.9),(-HX+.88,y+s*.28,1.3)],.012,'krom',6)) for y,s in((-6.97,1),(-6.23,-1))]     # buzdolabı
ku((-HX+.40,-3.4,.45),(.76,4.4,.90),'paslanmaz');ku((-HX+.40,-3.4,.912),(.80,4.44,.024),'paslanmaz');[tor((-HX+.38,y,.925),(0,0,1),[(0,r),(h,r),(h,r-.012),(.02,r-.014)],'celikm',20) for y,r,h in((-5.0,.17,.24),(-4.45,.13,.16),(-2.0,.20,.32))];ku((-HX+.36,-3.2,.93),(.46,.30,.02),'ahsap');[tor((-HX+.30+.09*i,-3.2,.94),(0,1,0),[(-.10,.03),(-.05,.05),(.05,.05),(.10,.03)],'tost',10) for i in range(3)]
for i in range(2):                                                                            # meyve suyu makinesi: iki cam hazne
    y=-.1+.34*i;ku((X0-.02,y,HZ+.12),(.34,.30,.24),'paslanmaz');ku((X0-.02,y,HZ+.38),(.28,.26,.26),('portakal','sari')[i]);ku((X0-.02,y,HZ+.52),(.30,.28,.02),'siyah');boru([(X0+.17,y,HZ+.16),(X0+.20,y,HZ+.10)],.012,'siyah',6)
# ------------------------------------------------ masalar, sandalyeler, üstündekiler
def masa(L=1.5,W=.78):
    ku((0,0,.735),(W,L,.022),'formika');[ku(c,s,'krom') for c,s in(((W/2,0,.732),(.012,L+.02,.036)),((-W/2,0,.732),(.012,L+.02,.036)),((0,L/2,.732),(W,.012,.036)),((0,-L/2,.732),(W,.012,.036)))]
    for y in(-.42,.42): tor((0,y,0),(0,0,1),[(.05,.035),(.72,.035)],'krom',12);[ku((.0+.19*s*(k==0),y+.19*s*(k==1),.03),(.40 if k==0 else .05,.05 if k==0 else .40,.035),'krom') for k in(0,1) for s in(0,)]
def sand(ad):
    ku((0,0,.455),(.40,.41,.05),ad);ku((0,0,.485),(.34,.35,.02),ad);D=np.array(((.978,0,.208),(0,1,0),(-.208,0,.978)));ku((-.215,0,.72),(.035,.40,.27),ad,D)
    for s in(1,-1): boru([(.20,s*.19,0),(.15,s*.19,.43),(-.17,s*.19,.44),(-.255,s*.19,.86)],.011,'krom',6);boru([(-.24,s*.19,0),(-.10,s*.19,.43)],.011,'krom',6)
def pecete(x,y,z): ku((x,y,z+.07),(.09,.11,.14),'krom');ku((x+.047,y,z+.07),(.004,.07,.10),'beyaz')
def sise(x,y,z,ad): tor((x,y,z),(0,0,1),[(0,.028),(.10,.028),(.13,.016),(.15,.012,'beyaz'),(.175,.004,'beyaz')],ad,12)
def tuz(x,y,z): tor((x,y,z),(0,0,1),[(0,.017,'cam'),(.055,.015,'cam'),(.06,.016,'krom'),(.072,.012,'krom')],'cam',8)
def fincan(x,y,z,dolu=True): tor((x,y,z),(0,0,1),[(0,.075),(.008,.08),(.012,.05)],'beyaz',16);tor((x,y,z+.012),(0,0,1),[(0,.026),(.05,.040),(.05,.036),(.036,.034,'kahve' if dolu else 'beyaz')],'beyaz',14);boru([(x+.038,y,z+.05),(x+.06,y,z+.045),(x+.055,y,z+.022),(x+.032,y,z+.02)],.004,'beyaz',5)
def tepsi(x,y,z,a,tip):
    def f():
        ku((0,0,.005),(.34,.45,.008),'tepsik');[ku(c,s,'tepsik') for c,s in(((.17,0,.012),(.008,.45,.018)),((-.17,0,.012),(.008,.45,.018)),((0,.225,.012),(.34,.008,.018)),((0,-.225,.012),(.34,.008,.018)))]
        tor((.0,-.06,.010),(0,0,1),[(0,.07),(.012,.115),(.016,.115),(.008,.08)],'beyaz',20)
        if tip!=1: [tor((-.03+.05*i,-.06+.02*i,.020),(0,0,1),[(0,.045,'beyaz'),(.004,.040,'beyaz'),(.010,.016,'sari'),(.014,.004,'sari')],'beyaz',12) for i in range(2)];ku((.03,-.13,.028),(.09,.035,.012),'tost',don(.4))
        else: ku((.01,-.05,.022),(.10,.05,.010),'tost',don(.9));ku((-.04,-.09,.020),(.03,.02,.006),'yesil',don(.3))
        fincan(.06,.14,.010,tip!=1);[ku((-.13+.0*i,.02+.03*i,.013),(.16,.010,.003),'krom') for i in range(2)]
    yer(f,x,y,z,a)
def gzt(x,y,z,a): yer(lambda:(res('gazete',[(-.19,.145,.007),(-.19,-.145,.007),(.19,-.145,.007),(.19,.145,.007)]),ku((0,0,.003),(.38,.29,.006),'beyaz')),x,y,z,a)
MASA=[(-.9,-6.6),(-.9,-3.6),(-.9,-.6),(1.9,-6.6),(1.9,-3.6),(1.9,-.6),(4.6,-6.6),(4.6,-3.6),(4.6,-.6),(-.9,6.6),(2.0,6.9)];TZ=.7465
for i,(x,y) in enumerate(MASA):
    yer(masa,x,y);pecete(x+.02,y+.02,TZ);sise(x-.10,y+.10,TZ,'kirmizi');sise(x-.13,y-.02,TZ,'sari');tuz(x+.10,y+.13,TZ);tuz(x+.12,y+.07,TZ)
    for s in(1,-1):
        for o in(-.38,.38):
            d_=rr.uniform(0,1);dx=.62 if d_<.72 else .86;yer(lambda:sand(('turuncu','kahver')[int(rr.random()<.34)]),x+s*dx+rr.normal(0,.03),y+o+rr.normal(0,.03),0,(math.pi if s>0 else 0)+rr.normal(0,.10)+(0 if d_<.72 else rr.uniform(-.7,.7)))
for i,(m_,s,o,tip) in enumerate(((0,1,.38,0),(1,-1,-.38,1),(3,-1,.38,0),(4,1,-.38,0),(5,1,.38,1),(6,-1,-.38,0),(7,-1,.38,1),(8,1,.38,0),(9,1,-.38,1))): x,y=MASA[m_];tepsi(x+s*.20,y+o,TZ,rr.normal(0,.07),tip)
gzt(MASA[4][0]-.18,MASA[4][1]+.36,TZ,.25);gzt(MASA[7][0]+.17,MASA[7][1]-.30,TZ,-.4+math.pi);gzt(MASA[10][0]-.1,MASA[10][1]-.3,TZ,1.2);fincan(MASA[4][0]+.22,MASA[4][1]+.42,TZ,False);fincan(MASA[10][0]+.2,MASA[10][1]+.3,TZ);[ku((MASA[1][0]+.2,MASA[1][1]+.33,TZ+.012+.0*i),(.05,.06,.02),'beyaz',don(.8)) for i in range(1)]
# girişin yanı: askılık, çöp kovası, saksıda palmiye, müzik kutusu yerine radyo rafı
[boru([(5.7,HY-.08,1.7),(3.9,HY-.08,1.7)],.012,'krom',6)];[(boru([(x,HY-.08,1.70),(x,HY-.16,1.66),(x,HY-.18,1.72)],.007,'krom',5)) for x in np.linspace(4.0,5.6,6)];tor((4.32,HY-.20,1.60),(0,-.3,1),[(0,.15),(.012,.15),(.03,.10),(.10,.085),(.12,.03)],'kahver',18)
tor((-2.6,HY-.40,0),(0,0,1),[(0,.18),(.62,.21),(.62,.19,'siyah'),(.1,.15,'siyah')],'celikm',18);ku((-4.6,HY-.32,.80),(1.1,.46,.04),'ahsap');[ku((-4.6+s*.5,HY-.32,.39),(.05,.42,.78),'ahsap') for s in(1,-1)]
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));AD_='YM'
k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_YM_Oda").replace("M_AO_Esya","M_YM_Esya").replace("/tmp/t/ao.blend","/tmp/t/ym.blend"))
json.dump(ISK,open('/tmp/t/ym_isik.json','w'))
