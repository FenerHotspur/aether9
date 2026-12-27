# FUTURE CITY, "THE ORBIT" örnek evinin içi: salon, mutfak ve yemek köşesi, yatak odası (sahibin florida70 paketi, resim 17: ceviz kaplama, çiçekli kanepe, altın halı, ahşap televizyon, deniz resmi) -> Paket/FutureIc/T_FI_Esya.png + /tmp/t/fi.blend
#   python3 Tools/a9_fi_future_ic.py;  python3 Tools/a9_oda_pisir.py fi pisir       Eksen a9_fc_ev.py'nindir: ön duvar y=0, sokak -Y, z=0 döşeme. Pencereler ve sürgülü kapı gerçekten açıktır.
# Hikâye: ev satılık örnek evdir, satıcı geceleri burada kalır. Kanepede "lütfen oturmayın" kartı, yanında katlanmış battaniye ve yastık; mutfakta tek fincan; takvimde satılan ev sayısı: 0.
s=open('/home/claude/aether9/Tools/a9_ei_ev_ici.py',encoding='utf-8').read();b=s[:s.index("# ================================================ geometri.")].replace("Paket/EvIci/","Paket/FutureIc/").replace("T_EI_Esya","T_FI_Esya");i=b.index("A[:,:,3]=np.where(");son=b[i:];exec(b[:i])
P17=cv2.imwrite and cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/florida70/asil/17_ev_salon.jpg')
def duzle(t,r,k=.75): g=cv2.GaussianBlur(t,(0,0),r);return t*(g.mean((0,1))/np.maximum(g,4))**k
def kes(P,w,h,ox=0,oy=0,s=1.): return pers(P17,[(ox+x*s,oy+y*s) for x,y in P],w,h)
t=duzle(kes([(30,560),(500,545),(505,686),(30,686)],508,254,0,760),70);t=np.vstack([t,t[:,::-1]]);t+=(t-cv2.GaussianBlur(t,(0,0),3))*.25;t=np.clip(t,1,255)**.72;t*=np.float32((104,140,164))/t.mean((0,1));t=t.mean((0,1))+(t-t.mean((0,1)))*.62;A[446:954,2954:3462,:3]=np.clip(t*(1+.05*ncd(508,508,1.1))[...,None],0,255)      # kanepe kumaşı
pr=kes([(428,125),(575,70),(575,530),(428,530)],147,430,1750,0,1/.9).mean((0,1));x_,y_,w_,h_=Y['lambri'];l=A[y_:y_+h_,x_:x_+w_,:3].astype('f');A[y_:y_+h_,x_:x_+w_,:3]=np.clip(l/l.mean((0,1))*pr*1.32,0,255)      # kaplama: kendi damarı, resmin bal rengi
l=A[y_:y_+h_,x_:x_+w_].astype('f');n_=h_//5;w0=(np.arange(n_)/n_)[:,None,None];l=np.vstack([l[:n_]*w0+l[h_-n_:]*(1-w0),l[n_:h_-n_]]);A[y_:y_+h_,x_:x_+w_]=np.clip(cv2.resize(l,(w_,h_),interpolation=cv2.INTER_CUBIC),0,255)      # üst üste gelen parçaların ek yeri görünmez
# duvardaki resimler: sahibin kendi resimlerinden, 1960'ların solmuş baskısı gibi (beyaz kenar, sarı ton)
def baski(ad,yol,x0,y0,x1,kenar=.05,sol=.35):
    x_,y_,w_,h_=Y[ad];I=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/'+yol).astype('f');W_=I.shape[1];a=x0*W_;g_=(x1-x0)*W_;q=I[int(y0*I.shape[0]):int(y0*I.shape[0]+g_*h_/w_),int(a):int(a+g_)];k=int(w_*kenar);q=cv2.resize(q,(w_-2*k,h_-2*k),interpolation=cv2.INTER_AREA)
    m=q.mean(2,keepdims=True);q=m+(q-m)*(1-sol*.6);q=(q/255*(1-.12*sol)+.10*sol)*np.float32((205,232,250))*(1+.02*ncd(q.shape[0],q.shape[1],1.1))[...,None];B=np.full((h_,w_,3),(214,234,240),np.float32);B[k:h_-k,k:w_-k]=q;A[y_:y_+h_,x_:x_+w_,:3]=np.clip(B,0,255)
baski('foto0','renkli_dunya/asil/02_colorful_ranch_houses_street.jpg',.02,.30,.40);baski('foto1','renkli_dunya/asil/06_turquoise_lagoon_vivid_skybox.jpg',.60,.25,.98);baski('foto2','renkli_dunya/asil/01_bright_green_tropical_vegetation.jpg',.50,.18,.90)
baski('manzara0','florida70/asil/13_bataklik.jpg',.30,.10,.92,.0,.6);baski('manzara1','renkli_dunya/asil/06_turquoise_lagoon_vivid_skybox.jpg',.02,.38,.42,.0,.6)
h=duzle(P17[1090:1430,1330:1840].astype('f'),60,.9);h=cv2.resize(h,(508,508),interpolation=cv2.INTER_CUBIC);h+=(h-cv2.GaussianBlur(h,(0,0),4))*.7;h=np.hstack([h[:,:254],h[:,:254][:,::-1]]);yuzey('hali',2,1600,508,446,(h*1.15*(1+.10*ncd(508,508,1.6))[...,None])[:446],245)
yuzey('terrazzo',514,1600,760,446,Y2('terrazzo',760,446,1.08),84)
yuzey('deniz',1278,1600,360,300,kes([(282,392),(400,377),(402,512),(282,523)],360,300,1750,0,1/.9),110)
yuzey('tvon',1642,1600,560,420,kes([(787,335),(903,349),(903,500),(785,452)],560,420,0,0,2576/1100)*1.05,90)
def kart(L,z=(246,240,222)):
    def f(d,e,k): d.rectangle([0,0,300,200],fill=z);d.rectangle([8,8,292,192],outline=(24,92,104),width=3);[d.text((150,y),t,font=Fk(b),fill=c,anchor='mm') for t,y,b,c in L]
    return f
TQ,KZ_=(24,92,104),(190,70,50)
cizim('kart0',2210,1600,300,200,(246,240,222),kart((('PLEASE',62,46,TQ),('DO NOT SIT',118,42,KZ_),('model home',162,26,(90,90,90)))),220)
cizim('kart1',2514,1600,300,200,(246,240,222),kart((('THE ORBIT',52,46,TQ),('FROM $11,900',104,34,KZ_),('ASK AT THE DESK',152,28,(90,90,90)))),220)
def tak(d,e,k):
    d.rectangle([0,0,300,400],fill=(244,240,226));d.rectangle([0,0,300,130],fill=(24,92,104));d.text((150,44),'FUTURE CITY',font=Fk(40),fill=(246,240,222),anchor='mm');d.text((150,92),'JULY 1969',font=Fk(34),fill=(236,190,90),anchor='mm')
    for i in range(31): x,y=36+(i+2)%7*38,160+(i+2)//7*38;d.text((x,y),str(i+1),font=Fk(20),fill=(40,40,44),anchor='mm');(d.line([x-13,y-11,x+13,y+11],fill=(180,50,40),width=2) if i<14 else None)
    d.ellipse([36+17%7*38-18,160+17//7*38-18,36+17%7*38+18,160+17//7*38+18],outline=(180,50,40),width=3);d.text((150,378),'SOLD THIS MONTH:  0',font=Fk(24),fill=(180,50,40),anchor='mm')
cizim('takvim',2818,1600,300,400,(244,240,226),tak,220)
def bro(d,e,k): d.rectangle([0,0,300,400],fill=(238,232,212));d.rectangle([0,0,300,96],fill=(214,96,72));d.text((150,48),'LIVE TOMORROW',font=Fk(32),fill=(246,240,222),anchor='mm');d.polygon([(30,230),(150,170),(270,230)],fill=(24,92,104));d.rectangle([48,230,252,290],fill=(150,196,186));d.rectangle([140,236,176,290],fill=(214,96,72));d.text((150,330),'FUTURE CITY, FLORIDA',font=Fk(23),fill=(40,40,44),anchor='mm');d.text((150,366),'a new town for the space age',font=Fk(17),fill=(90,90,94),anchor='mm')
cizim('brosur',3122,1600,300,400,(238,232,212),bro,150)
yuzey('yaprak',3426,1600,120,120,np.float32((58,118,84))*(1+.18*ncd(120,120,2.)+.10*ncd(120,120,14.))[...,None],190)
x_,y_,w_,h_=Y['emaye'];A[y_:y_+h_,x_:x_+w_,:3]=np.clip(np.float32((158,206,220))*(1+.012*ncd(h_,w_,1.2)+.018*ncd(h_,w_,40))[...,None],0,255)      # fabrika boyası: düz ve temiz
exec(son)
# ================================================ geometri
g=s[s.index("def duvar(o,u,L,H"):s.index("# ön duvar (x=X0")];exec(g)
exec(s[s.index("def cerc(ad,c,u"):s.index("cerc('cizim0'")]);exec(s[s.index("def kanepe("):s.index("yer(kanepe,")]);exec(s[s.index("def sehpa("):s.index("yer(lambda:sehpa(1.25")]);exec(s[s.index("def telmasa("):s.index("yer(telmasa,.62")]);exec(s[s.index("def ayakli("):s.index("yer(ayakli,")]);exec(s[s.index("def berjer("):s.index("yer(berjer,")])
exec(s[s.index("def dolap(L,n"):s.index("yer(lambda:dolap(1.55,3,False),9.50")]);exec(s[s.index("def ocak("):s.index("yer(ocak,")]);exec(s[s.index("def buz("):s.index("yer(buz,")]);exec(s[s.index("def sand("):s.index("yer(sand,")])
eu=open('/home/claude/aether9/Tools/a9_eu_ev_ust.py',encoding='utf-8').read();exec(eu[eu.index("def yatak(L,W,yor,iki):"):eu.index("yastik(",eu.index("def yastik(")+12)].rsplit('\n',1)[0]+'\n') if 1 else None
exec(eu[eu.index("def komodin():"):eu.index("def iskemle()")].split("\nyer(")[0]+'\n')
[Y.__setitem__(a,Y[b_]) for a,b_ in(('carsaf','beyaz'),('yorgan','su_yesili')) if a not in Y]
XR,XL,ZT=3.36,-2.55,2.50
dose_('hali',(-.79,.14,0),(1,0,0),(0,1,0),XR+.79,4.36,1.7,1.7);dose_('terrazzo',(XL,1.26,0),(1,0,0),(0,1,0),-.79-XL,3.24,1.8,1.2);dose_('terrazzo',(XL,4.5,0),(1,0,0),(0,1,0),XR-XL,3.36,1.8,1.2);dose_('parke',(-6.86,.14,0),(1,0,0),(0,1,0),4.31,4.06,3.4,1.7)
ku((-.79,2.88,.004),(.04,3.24,.012),'pirinc')
izgara('siva',(-.79,4.5,ZT),(1,0,0),(0,-1,0),XR+.79,4.36,1.4);izgara('siva',(XL,4.5,ZT),(1,0,0),(0,-1,0),-.79-XL,3.24,1.4);izgara('siva',(XL,7.86,ZT),(1,0,0),(0,-1,0),XR-XL,3.26,1.4);izgara('siva',(-6.86,4.2,ZT),(1,0,0),(0,-1,0),4.21,4.06,1.4)
LA=dict(alt='lambri',lh=ZT,ust='lambri');SI=dict(alt='siva',lh=0.,ust='siva')
duvar((XL,4.5,0),(1,0,0),XR-XL,ZT,[(1.85,2.90,0,2.10)],**LA);duvar((XR,4.5,0),(0,-1,0),4.36,ZT,(),**LA);duvar((XR,.14,0),(-1,0,0),4.15,ZT,[(.41,3.61,.42,2.26)],**LA);duvar((-.79,.14,0),(0,1,0),1.12,ZT,(),**LA)
duvar((-.79,1.26,0),(-1,0,0),1.76,ZT,[(.16,1.10,0,2.08),(1.23,1.63,.35,2.08)],**LA);duvar((XL,1.26,0),(0,1,0),3.24,ZT,[(1.94,2.79,0,2.05)],**LA)
duvar((XR,4.6,0),(-1,0,0),XR-XL,ZT,[(3.01,4.06,0,2.10)],**SI);duvar((XR,7.86,0),(0,-1,0),3.26,ZT,(),**SI);duvar((XL,7.86,0),(1,0,0),XR-XL,ZT,[(.55,3.15,0,2.10)],**SI);duvar((XL,4.6,0),(0,1,0),3.26,ZT,(),**SI)
duvar((-2.65,.14,0),(-1,0,0),4.21,ZT,[(1.30,3.50,.95,2.12)],**SI);duvar((-2.65,4.2,0),(0,-1,0),4.06,ZT,[(.15,1.0,0,2.05)],**SI);duvar((-6.86,4.2,0),(1,0,0),4.21,ZT,(),**SI);duvar((-6.86,.14,0),(0,1,0),4.06,ZT,(),**SI)
# söveler ve geçitler
for x in(-.70,.35): ku((x,4.55,1.05),(.05,.16,2.10),'mese')
ku((-.175,4.55,2.125),(1.12,.17,.06),'mese');ku((-.175,4.55,(2.15+ZT)/2),(1.0,.06,ZT-2.15),'tavan')
for y in(3.20,4.05): ku((-2.60,y,1.03),(.16,.05,2.06),'mese')
ku((-2.60,3.625,2.075),(.17,.92,.06),'mese');ku((-2.60,3.625,(2.1+ZT)/2),(.06,.80,ZT-2.1),'tavan')
def kanat(): ku((.40,0,1.02),(.80,.04,2.03),'mese');tor((.72,-.02,1.0),(0,-1,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',12);tor((.72,.02,1.0),(0,1,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',12)
yer(kanat,-2.68,4.03,0,math.radians(186));ku((-2.53,6.65,1.02),(.04,.80,2.03),'mese');[ku((-2.53,6.65+k_*.43,1.04),(.06,.06,2.08),'beyaz') for k_ in(-1,1)];ku((-2.53,6.65,2.10),(.06,.94,.06),'beyaz');tor((-2.50,6.95,1.0),(1,0,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',12)
for (a,b_,y) in((-1.90,-.94,1.23),): [ku((x,y+.03,1.04),(.06,.05,2.08),'beyaz') for x in(a,b_)];ku(((a+b_)/2,y+.03,2.11),(b_-a+.06,.05,.06),'beyaz')
# resim penceresinin iç pervazı, perde kornişi; sürgülü cam kapı (alüminyum)
ku((1.35,.17,.40),(3.36,.14,.04),'mese');ku((1.35,.155,2.29),(3.36,.04,.07),'mese');boru([(-.42,.26,2.36),(3.12,.26,2.36)],.012,'pirinc',6)
for x in(-2.0,.6): ku((x,7.90,1.05),(.05,.10,2.10),'celik')
ku((-.7,7.90,2.08),(2.6,.10,.05),'celik');ku((-.7,7.90,.012),(2.6,.12,.024),'celik')
for x0,x1,y in((-2.0,-.68,7.88),): [ku((x,y,1.05),(.045,.03,2.02),'celik') for x in(x0+.05,x1-.02)];[ku(((x0+x1)/2,y,z),(x1-x0-.04,.03,.05),'celik') for z in(.05,2.03)]      # sağ kanat açık bırakılmış
ku((-1.95,7.84,1.0),(.03,.03,.22),'pirinc') if 0 else None
def stor(x0,x1,y,s):                                                               # kenara toplanmış keten perde
    n=22
    for i in range(n): a,b_=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;f=lambda t:y+.032*math.sin(t*1.9)*s;P=[(a,f(i),.03),(b_,f(i+1),.03),(b_,f(i+1)*.5+y*.5,2.36),(a,f(i)*.5+y*.5,2.36)];uv=[bol('perde',*t) for t in((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0))];q(P,uv);q([(p[0],p[1]-.006,p[2]) for p in P[::-1]],uv[::-1])
stor(-.40,-.02,.27,1);stor(2.72,3.10,.27,1);stor(-2.40,-2.02,7.78,1);stor(.62,1.0,7.78,1)
# --- salon
yer(kanepe,1.62,4.02,0,math.pi);yer(lambda:sehpa(1.30,.58,.42),1.55,2.62,0,-.03);yer(ayakli,3.02,4.12);ISK.append((3.02,4.12,1.42,1.0))
yer(lambda:(ku((0,0,.04),(.50,.36,.055),'perde'),ku((0,.02,.095),(.46,.33,.05),'perde')),.92,4.02,.545,.12);yer(lambda:(ku((0,0,.045),(.44,.30,.09),'beyaz')),.92,4.02,.665,.05)      # satıcının battaniyesi ve yastığı
def dik(ad,w,h): res(ad,[(-w/2,0,0),(w/2,0,0),(w/2,.05,h),(-w/2,.05,h)]);q([(w/2,.002,0),(-w/2,.002,0),(-w/2,.052,h),(w/2,.052,h)],[bol('beyaz',.5,.5)]*4);q([(-w/2,.10,0),(w/2,.10,0),(w/2,.05,h),(-w/2,.05,h)][::-1],[bol('beyaz',.5,.5)]*4)
yer(lambda:dik('kart0',.21,.14),1.95,3.78,.545,0.);yer(lambda:dik('kart1',.18,.12),1.10,2.58,.446,.2)
def yat(ad,x,y,a,w,h,z): yer(lambda:res(ad,[(-w/2,-h/2,.0022),(w/2,-h/2,.0022),(w/2,h/2,.0022),(-w/2,h/2,.0022)]),x,y,z,a)
for i in range(6): yat('brosur',1.72+.004*i,2.60-.003*i,.10+.05*i,.15,.20,.446+.003*i)
yat('brosur',1.98,2.70,-.5,.15,.20,.446);tor((1.45,2.72,.446),(0,0,1),[(0,.085),(.03,.095),(.03,.075),(.012,.07,'koyu')],'yesilcam',18)
def tvkon():                                                                     # yerel: önü -Y
    ku((0,0,.44),(.98,.46,.64),'ceviz');ku((0,-.005,.775),(1.03,.50,.03),'ceviz');ku((0,0,.09),(.94,.42,.06),'koyuahsap');[tor((sx*.42,sy*.17,0),(0,0,1),[(0,.018),(.09,.026)],'koyuahsap',8) for sx in(1,-1) for sy in(1,-1)];res('tvon',[(-.475,-.233,.13),(.475,-.233,.13),(.475,-.233,.755),(-.475,-.233,.755)])
yer(tvkon,2.86,1.02,0,-math.pi*.30);boru([(2.86,1.05,.79),(2.70,1.12,1.18)],.004,'krom',5);boru([(2.86,1.05,.79),(3.05,1.12,1.16)],.004,'krom',5)
yer(berjer,-.12,1.10,0,-.55);yer(telmasa,-2.25,4.24);yer(telefon,-2.25,4.24,.597,math.pi*1.5)
cerc('deniz',(1.62,4.5,1.62),(1,0,0),.74,.56);cerc('manzara0',(XR,2.35,1.60),(0,-1,0),.44,.34)
for n in range(3): cerc('foto%d'%n,(XL,1.95+.36*n,1.55+.10*(n%2)),(0,1,0),.24,.20,'ceviz',.02) if n<3 else None
# asılı eğrelti: makrome ip, hasır saksı (resim 17)
sx_,sy_=2.98,.62
[boru([(sx_,sy_,ZT),(sx_+.02*math.cos(a),sy_+.02*math.sin(a),1.95),(sx_+.13*math.cos(a),sy_+.13*math.sin(a),1.62),(sx_+.03*math.cos(a),sy_+.03*math.sin(a),1.44)],.006,'hasir',5) for a in(0,1.57,3.14,4.71)];tor((sx_,sy_,1.46),(0,0,1),[(0,.07),(.10,.125),(.18,.13),(.18,.10,'kahve')],'hasir',18)
r_=np.random.default_rng(3)
for j in range(46):
    a=j*2.4;l_=.24+.16*r_.random();P=[np.array((sx_+math.cos(a)*l_*t,sy_+math.sin(a)*l_*t,1.63+.20*t-.42*t*t*(1+.4*r_.random()))) for t in(0,.35,.7,1.)];w_=np.array((-math.sin(a),math.cos(a),0))*.028
    for k_ in range(3): p0,p1=P[k_],P[k_+1];ww=(1.,.95,.7,.1);Q=[tuple(p0-w_*ww[k_]),tuple(p1-w_*ww[k_+1]),tuple(p1+w_*ww[k_+1]),tuple(p0+w_*ww[k_])];uv=[bol('yaprak',*t) for t in((k_/3,1),((k_+1)/3,1),((k_+1)/3,0),(k_/3,0))];q(Q,uv);q([tuple(np.array(p)-(0,0,.001)) for p in Q[::-1]],uv[::-1])
# --- mutfak
yer(buz,XR,5.04,0,math.pi/2);yer(lambda:dolap(1.55,3),XR,5.42,0,math.pi/2);yer(ocak,XR,7.38,0,math.pi/2)
ey,ex=6.20,XR-.32;ku((ex,ey,.912),(.40,.56,.002),'koyu');[ku((ex+s_*.21,ey,.915),(.03,.60,.02),'krom') for s_ in(1,-1)];[ku((ex,ey+s_*.29,.915),(.44,.03,.02),'krom') for s_ in(1,-1)];boru([(XR-.06,ey,.92),(XR-.06,ey,1.12),(XR-.24,ey,1.14),(XR-.26,ey,1.07)],.012,'krom',8);[tor((XR-.07,ey+s_*.10,.92),(0,0,1),[(0,.014),(.05,.014),(.055,.028),(.07,.022)],'krom',10) for s_ in(1,-1)]
bardak(ex+.05,5.72,.906);tor((XR-.16,5.60,.905),(0,0,1),[(0,.075),(.13,.055),(.16,.05),(.17,.02),(.19,.018)],'krom',16);yer(lambda:(ku((0,0,.10),(.40,.26,.20),'krom'),tor((0,-.13,.10),(0,-1,0),[(0,.02),(.02,.012)],'siyah',8)),XR-.22,6.72,.905,-math.pi/2)
MX,MY=-1.10,6.42;tor((MX,MY,0),(0,0,1),[(0,.26),(.015,.25),(.03,.04),(.70,.035),(.71,.10)],'krom',20);tor((MX,MY,.715),(0,0,1),[(0,.52,'krom'),(.03,.52,'krom'),(.031,.50),(.032,.001)],'formika',36)
for a in(.4,2.5,4.6): yer(sand,MX+.70*math.cos(a),MY+.70*math.sin(a),0,a+math.pi)
tor((MX,MY,.748),(0,0,1),[(0,.05),(.05,.12),(.055,.115),(.012,.04)],'camkase',18);[tor((MX+.05*math.cos(a),MY+.05*math.sin(a),.78),(0,0,1),[(0,.012),(.018,.034),(.045,.036),(.066,.018),(.068,.002)],'kirmizi',10) for a in(0,2.1,4.2)];yat('brosur',MX+.30,MY-.16,.6,.15,.20,.748)
boru([(MX,MY,ZT),(MX,MY,1.72)],.006,'koyu',5);tor((MX,MY,1.72),(0,0,-1),[(0,.03,'pirinc'),(.03,.05,'pirinc'),(.05,.14),(.12,.21),(.16,.22),(.165,.20)],'kirmizi',24);tor((MX,MY,1.60),(0,0,-1),[(0,.03),(.03,.045),(.07,.03),(.08,.001)],'isik',12);ISK.append((MX,MY,1.50,.8))
def dtak(ad,c,u,w,h): c,u=np.array(c,float),np.array(u,float);v=np.array((0,0,1.));n=np.cross(u,v);p=c+n*.006;res(ad,[p-u*w/2-v*h/2,p+u*w/2-v*h/2,p+u*w/2+v*h/2,p-u*w/2+v*h/2])
dtak('takvim',(1.35,4.6,1.55),(-1,0,0),.30,.40);yer(telefon,0,0) if 0 else None
tor((1.6,6.3,ZT),(0,0,-1),[(0,.15,'krom'),(.02,.15),(.05,.17),(.10,.15),(.13,.06),(.131,.001)],'isik',18);ISK.append((1.6,6.3,ZT-.20,1.0));tor((-1.7,2.9,ZT),(0,0,-1),[(0,.13,'pirinc'),(.02,.13),(.05,.15),(.10,.13),(.13,.05),(.131,.001)],'isik',18);ISK.append((-1.7,2.9,ZT-.20,.8))
yer(lambda:(tor((0,0,0),(0,0,1),[(0,.13),(.36,.17),(.37,.15,'kahve')],'kirmizi',18)),-2.22,7.48);q0=[]
for j in range(14): a=j*2.39;l_=.55+.25*math.sin(j*1.7);p0=np.array((-2.22,7.48,.36));p1=p0+np.array((math.cos(a)*l_*.3,-abs(math.sin(a))*l_*.3,l_*.8));p2=p0+np.array((math.cos(a)*l_*.6,-abs(math.sin(a))*l_*.6,l_*.72));w_=np.array((-math.sin(a),math.cos(a),0))*.05;Q=[tuple(p0),tuple(p1-w_),tuple(p2),tuple(p1+w_)];uv=[bol('yaprak',*t) for t in((0,.5),(.5,0),(1,.5),(.5,1))];q(Q,uv);q(Q[::-1],uv[::-1])
# --- yatak odası: başı sol duvarda, kimsenin yatmadığı yatak; altında satıcının bavulu
yer(lambda:yatak(2.0,1.40,'yorgan',False),-6.80,2.25);[yastik(-6.80+.24,2.25+s_*.34,.60) for s_ in(1,-1)] if 0 else None
for s_ in(-1,1): ku((-6.80+.30,2.25+s_*.34,.64),(.36,.58,.13),'beyaz')
yer(komodin,-6.62,3.35,0,math.pi);yer(malamba,-6.62,3.35,.615);ISK.append((-6.62,3.35,1.02,.6));yer(csaat,-6.50,3.22,.615,math.pi) if 'csaat' in globals() else None
ku((-5.65,1.36,.17),(.66,.30,.22),'deri');ku((-5.65,1.205,.20),(.12,.02,.03),'pirinc');yer(lambda:dik('kart1',.18,.12),-5.35,1.95,.61,0.)
yer(lambda:(ku((0,.24,.42),(1.30,.46,.78),'ceviz'),ku((0,.24,.825),(1.36,.50,.03),'ceviz'),[ku((sx*.32,.475,z),(.60,.015,.21),'koyuahsap') for sx in(1,-1) for z in(.17,.42,.67)],[tor((sx*.32,.485,z),(0,1,0),[(0,.010),(.02,.018),(.03,.004)],'pirinc',8) for sx in(1,-1) for z in(.17,.42,.67)]),-4.6,4.2,0,math.pi);cerc('manzara1',(-4.6,4.2,1.62),(1,0,0),.50,.39)
ku((-5.05,.17,.93),(2.36,.12,.04),'beyaz');stor(-6.45,-6.18,.24,1);stor(-3.92,-3.65,.24,1);boru([(-6.5,.24,2.36),(-3.6,.24,2.36)],.012,'pirinc',6);tor((-4.8,2.2,ZT),(0,0,-1),[(0,.13,'pirinc'),(.02,.13),(.05,.15),(.10,.13),(.13,.05),(.131,.001)],'isik',18);ISK.append((-4.8,2.2,ZT-.20,.8))
n=36
for i in range(n): a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n;q([(-4.3,2.2,.011),(-4.3+.62*math.cos(a0),2.2+.95*math.sin(a0),.011),(-4.3+.62*math.cos(a1),2.2+.95*math.sin(a1),.011)],[bol('kilim',.5,.5),bol('kilim',.5+.49*math.cos(a0),.5+.49*math.sin(a0)),bol('kilim',.5+.49*math.cos(a1),.5+.49*math.sin(a1))])
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_FI_Oda").replace("M_AO_Esya","M_FI_Esya").replace("/tmp/t/ao.blend","/tmp/t/fi.blend"))
json.dump(ISK,open('/tmp/t/fi_isik.json','w'))
