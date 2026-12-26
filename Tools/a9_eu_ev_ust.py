# THOMAS'IN EVİ, üst kat: sahanlık, yatak odası (sahibin resmi 10), Nora'nın odası -> Paket/EvUst/T_EU_Esya.png + /tmp/t/eu.blend      python3 Tools/a9_eu_ev_ust.py;  python3 Tools/a9_oda_pisir.py eu pisir
# Eksen evinki (a9_ev_ev.py); z=0 üst kat döşemesi (dışarıda 3,85 m). Pencereler dıştakilerle aynı yerdedir ve gerçekten açıktır. Yatak iki kişiliktir; bir yanı hiç bozulmamıştır.
e0=open('/home/claude/aether9/Tools/a9_ei_ev_ici.py',encoding='utf-8').read();i0=e0.index("kaz=lambda h,w:");i1=e0.index("ISK=[]\n");a0_=e0[:i0].replace("Paket/EvIci/","Paket/EvUst/")
exec(a0_);P10=W1('paket/10_farmhouse_bedroom')
# kırkyama yorgan: 12 cm kareler, soluk çiçekli kumaşlar, el dikişi
r=np.random.default_rng(1951);N=508;ky=np.zeros((N,N,3),'f');n_=12;e_=N/n_;TN=[(206,196,176),(188,150,140),(150,164,176),(196,176,132),(160,168,140),(214,204,190),(176,132,118),(136,146,160),(222,210,184)]
for i in range(n_):
    for j in range(n_):
        c=np.float32(TN[int(r.integers(len(TN)))][::-1]);y0,y1,x0,x1=int(i*e_),int((i+1)*e_),int(j*e_),int((j+1)*e_);p=np.ones((y1-y0,x1-x0,3),'f')*c*(1+.04*r.normal());d_=int(r.integers(4))
        if d_==0: p[::6]*=.86
        if d_==1: p[:,::7]*=.86
        if d_==2: [cv2.circle(p,(int(r.integers(x1-x0)),int(r.integers(y1-y0))),int(r.integers(1,4)),tuple(float(v) for v in c*r.choice([.70,1.12])),-1,cv2.LINE_AA) for _ in range(16)]
        p[:2]*=.80;p[:,:2]*=.80;ky[y0:y1,x0:x1]=p
ky*=(1+.04*ncd(N,N,24)+.03*ncd(N,N,1.1))[...,None];yuzey('yorgan',2,1500,N,N,ky,245);ca=np.float32((206,216,222))[None,None]*(1+.03*ncd(300,300,20)+.02*ncd(300,300,1.1))[...,None];yuzey('carsaf',514,1500,300,300,ca,240)
ck_=np.zeros((N,N,3),'f');ck_[:]=(214,226,232);[cv2.circle(ck_,(int(r.integers(N)),int(r.integers(N))),int(r.integers(3,8)),((150,150,214),(196,170,140),(150,190,206))[int(r.integers(3))],-1,cv2.LINE_AA) for _ in range(260)];yuzey('cicekli',818,1500,N,N,ck_*(1+.03*ncd(N,N,20))[...,None],240)
def ay(d,e,k):                                                                 # Nora'nın duvarı: elle çizilmiş Ay haritası, geri sayım, güzergâh
    d.rectangle([0,0,500,400],fill=(238,232,214));d.ellipse([60,40,360,340],fill=(206,204,194),outline=(90,90,90),width=3);q_=np.random.default_rng(3);[d.ellipse([x-s,y-s,x+s,y+s],outline=(120,118,112),width=2) for x,y,s in zip(q_.uniform(100,320,26),q_.uniform(80,300,26),q_.uniform(4,18,26))];[d.ellipse([x-a,y-b,x+a,y+b],fill=(150,150,146)) for x,y,a,b in((170,130,40,30),(240,150,34,26),(260,210,28,30))]
    d.line([(272,206),(420,120)],fill=(190,40,30),width=3);d.text((430,104),'DAD',font=EL(34),fill=(190,40,30),anchor='mm');d.text((210,368),'sea of tranquility (no sea)',font=EL(24),fill=MUR,anchor='mm')
cizim('ay',1330,1500,500,400,(238,232,214),ay,220)
def say(d,e,k): d.rectangle([0,0,300,400],fill=(240,236,222));d.text((150,36),'DAYS HE IS HOME',font=Fk(28),fill=(60,60,70),anchor='mm');[d.line([(30+(i%6)*42+6*j,80+52*(i//6)),(30+(i%6)*42+6*j,116+52*(i//6))],fill=MUR,width=3) for i in range(23) for j in range(4)];[d.line([(24+(i%6)*42,112+52*(i//6)),(56+(i%6)*42,84+52*(i//6))],fill=MUR,width=3) for i in range(23)];d.text((150,356),'it is not many',font=EL(26),fill=(170,50,40),anchor='mm')
cizim('gunler',1834,1500,300,400,(240,236,222),say,220)
def rkt(d,e,k): d.rectangle([0,0,300,400],fill=(52,74,104));d.polygon([(150,40),(176,96),(176,280),(124,280),(124,96)],fill=(232,226,206));d.polygon([(124,240),(96,300),(124,290)],fill=(190,60,44));d.polygon([(176,240),(204,300),(176,290)],fill=(190,60,44));[d.ellipse([x-s,y-s,x+s,y+s],fill=(236,232,214)) for x,y,s in((50,70,3),(240,60,2),(80,180,2),(256,170,3),(40,300,2),(230,340,2))];d.text((150,352),'SCIENCE FAIR 1968',font=Fk(24),fill=(236,226,190),anchor='mm');d.text((150,380),'second place',font=EL(20),fill=(236,226,190),anchor='mm')
cizim('afis',2138,1500,300,400,(52,74,104),rkt,150)
exec(e0[i0:i1].replace('T_EI_Esya','T_EU_Esya').replace("('tavan',","('lacivert',(48,64,96),200,.05,None),('tavan',"));ISK=[]
X0,X1,YS,YL,ZT=.10,7.50,-5.30,5.30,2.55
g=e0[e0.index("def duvar(o,u,L,H"):e0.index("# ön duvar (x=X0")];exec(g);exec(e0[e0.index("def cerc("):e0.index("cerc('cizim0'")]);exec(e0[e0.index("def telmasa():"):e0.index("yer(telmasa,.62")])
CA,CB=-1.05,1.20                                                               # sahanlık: y -1,05..1,20
# döşeme: merdiven boşluğu (x 3,45..7,1; y ,25..1,2) açık
for x0,x1,y0,y1 in((X0,3.45,YS,YL),(3.45,7.15,YS,.25),(3.45,7.15,1.2,YL),(7.15,X1,YS,YL)): dose_('parke',(x0,y0,0),(0,1,0),(1,0,0),y1-y0,x1-x0,3.4,1.7)
izgara('siva',(X0,YL,ZT),(1,0,0),(0,-1,0),X1-X0,YL-YS,2.6)
S='siva';dv=lambda *a,**k:duvar(*a,alt=S,lh=0.,ust=S,**k)
WZ=(.75,2.40)
dv((X0,YS,0),(0,1,0),YL-YS,ZT,[(-4.01-YS,-3.09-YS,*WZ),(-.46-YS,.46-YS,*WZ),(3.09-YS,4.01-YS,*WZ)])
for y in(-3.55,0,3.55): pencere((X0,y,WZ[0]),(0,1,0),(1,0,0),.92,1.65,True,'beyaz')
dv((X1,YS,0),(-1,0,0),X1-X0,ZT,[(X1-2.53,X1-1.67,*WZ)]);pencere((2.1,YS,WZ[0]),(-1,0,0),(0,1,0),.86,1.65,True,'beyaz');dv((X0,YL,0),(1,0,0),X1-X0,ZT,[(1.67-X0,2.53-X0,*WZ)]);pencere((2.1,YL,WZ[0]),(1,0,0),(0,-1,0),.86,1.65,True,'beyaz')
dv((X1,YL,0),(0,-1,0),YL-YS,ZT,[(YL-.43,YL+.43,*WZ)]);pencere((X1,0,WZ[0]),(0,-1,0),(-1,0,0),.86,1.65,True,'beyaz')
# sahanlık duvarları iki yanda; kapılar x 2,6..3,4 (yatak odası sağda, Nora solda), arkadakiler kapalı
KP=(2.60,3.40)
dv((X1,CA,0),(-1,0,0),X1-X0,ZT,[(X1-KP[1],X1-KP[0],0,2.05)]) if 0 else None
dv((X0,CB,0),(1,0,0),X1-X0,ZT,[(KP[0]-X0,KP[1]-X0,0,2.05)]);dv((X1,CB+.1,0),(-1,0,0),X1-X0,ZT,[(X1-KP[1],X1-KP[0],0,2.05)])
dv((X1,CA,0),(-1,0,0),X1-X0,ZT,[(X1-KP[1],X1-KP[0],0,2.05)]);dv((X0,CA-.1,0),(1,0,0),X1-X0,ZT,[(KP[0]-X0,KP[1]-X0,0,2.05)])
dv((4.45,YS,0),(0,1,0),CA-.1-YS,ZT);dv((4.45,CB+.1,0),(0,1,0),YL-CB-.1,ZT);[dv((4.45,y0,0),(0,-1,0),L,ZT) for y0,L in((CA-.1,CA-.1-YS),(YL,YL-CB-.1))]
for y in(CA-.05,CB+.05):
    for x in KP: ku((x,y,1.03),(.09,.17,2.06),'beyaz')
    ku((3.0,y,2.09),(.98,.17,.10),'beyaz')
def kanat(): ku((.40,0,1.02),(.80,.04,2.03),'beyaz');[ku((.40,s*.022,z),(.56,.008,h),'bej') for s in(1,-1) for z,h in((.55,.75),(1.50,.80))];tor((.74,-.02,.98),(0,-1,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',12);tor((.74,.02,.98),(0,1,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',12)
yer(kanat,2.62,CB+.12,0,math.radians(96));yer(kanat,2.62,CA-.12,0,-math.radians(96));yer(kanat,5.55,CA-.0,0,0);ku((5.95,CA+.01,2.09),(.98,.05,.10),'beyaz')
# merdiven boşluğu: korkuluk, inen basamaklar
for i in range(5): x=6.85-.25*i;z=-.197*(i+1);ku((x+.0,.72,z-.018),(.285,.92,.036),'mese');ku((x+.13,.72,z+.08),(.024,.92,.165),'beyaz')
for x0,x1,y in((3.45,6.95,.25),): boru([(x0,y,.92),(x1,y,.92)],.030,'ceviz',8);[ku((x,y,.46),(.028,.028,.90),'beyaz') for x in np.arange(x0+.12,x1,.13)];[ku((x,y,.52),(.09,.09,1.04),'ceviz') for x in(x0,x1)]
boru([(3.45,.25,.92),(3.45,1.18,.92)],.030,'ceviz',8);[ku((3.45,y,.46),(.028,.028,.90),'beyaz') for y in np.arange(.38,1.15,.13)]
dose_('siva',(3.45,.25,-.9),(1,0,0),(0,0,1),3.7,.9,2.,2.);dose_('siva',(7.15,1.2,-.9),(-1,0,0),(0,0,1),3.7,.9,2.,2.);dose_('siva',(3.45,1.2,-.9),(0,-1,0),(0,0,1),.95,.9,2.,2.)
q([(3.45,.25,-.9),(3.45,1.2,-.9),(7.15,1.2,-.9),(7.15,.25,-.9)][::-1],[bol('koyu',.5,.5)]*4)
for n,(x,z) in enumerate(((.75,1.55),(1.25,1.62),(1.75,1.52))): cerc('foto%d'%n,(x,CB,z),(1,0,0),.30,.25,'ceviz',.02)
# ---- yatak odası: y -5,3..-1,15; x ,1..4,45. Başlık arka duvarda (x=4,45), ayak ucu pencereye
def yatak(L,W,yor,iki):
    ku((L/2,0,.30),(L,W,.10),'ceviz');[ku((x,s*(W/2-.05),.15),(.07,.07,.30),'ceviz') for x in(.06,L-.06) for s in(1,-1)];ku((-.03,0,.62),(.06,W+.06,.80),'ceviz');ku((-.03,0,1.05),(.075,W-.20,.10),'ceviz');ku((L+.01,0,.42),(.05,W+.04,.36),'ceviz');ku((L/2,0,.44),(L-.06,W-.04,.20),'carsaf')
    nx,ny=14,12;H=lambda a,b:.575+.018*math.sin(a*7+b*3)+.012*math.sin(b*9-a*4)+(.045*math.exp(-((b-.72)/.16)**2)*(1-.5*a) if iki else .03*math.exp(-((b-.5)/.2)**2))      # yatılan taraf çukurdur, öteki düz
    f=lambda i,j:(.52+(L-.56)*i/nx,(-W/2-.05)+(W+.10)*j/ny,H(i/nx,j/ny))
    for i in range(nx):
        for j in range(ny): q([f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)],[bol(yor,*t) for t in((i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny))])
    for s,j in((-1,0),(1,ny)):
        for i in range(nx): a,b=f(i,j),f(i+1,j);d=lambda p,k:(p[0],p[1]+s*(.03+.02*math.sin(k*2.1)),.17+.02*math.sin(k*1.7));P=[d(a,i),d(b,i+1),b,a];q(P if s<0 else P[::-1],[bol(yor,*t) for t in((((i/nx,.30),((i+1)/nx,.30),((i+1)/nx,0),(i/nx,0)) if s<0 else ((i/nx,0),((i+1)/nx,0),((i+1)/nx,.30),(i/nx,.30))))])
    for j in range(ny): a,b=f(nx,j),f(nx,j+1);q([(a[0]+.02,a[1],.30),(b[0]+.02,b[1],.30),b,a],[bol(yor,*t) for t in((j/ny,.25),((j+1)/ny,.25),((j+1)/ny,0),(j/ny,0))])
    ku((.40,0,.555),(.36,W-.02,.05),'carsaf')
def yastik(x,y,z,a=0.):
    def f_():
        n=8;P=lambda i,j,s:((i/n-.5)*.42,(j/n-.5)*.66,s*.085*(max(0,1-abs(2*i/n-1)**3)*max(0,1-abs(2*j/n-1)**4))**.6)
        for s in(1,-1):
            for i in range(n):
                for j in range(n): c=[P(i,j,s),P(i+1,j,s),P(i+1,j+1,s),P(i,j+1,s)];q(c if s>0 else c[::-1],[bol('carsaf',*t) for t in((i/n,j/n),((i+1)/n,j/n),((i+1)/n,(j+1)/n),(i/n,(j+1)/n))])
    yer(f_,x,y,z,a)
yer(lambda:yatak(2.05,1.52,'yorgan',True),4.36,-3.45,0,math.pi);yastik(4.05,-3.80,.665,.06);yastik(4.05,-3.06,.68,-.12)
def komodin(): ku((0,0,.60),(.42,.44,.03),'ceviz');ku((0,0,.50),(.38,.40,.16),'ceviz');ku((-.195,0,.50),(.01,.34,.11),'koyuahsap');ku((-.21,0,.50),(.02,.03,.03),'pirinc');[ku((sx*.16,sy*.17,.22),(.04,.04,.44),'ceviz') for sx in(1,-1) for sy in(1,-1)];ku((0,0,.14),(.34,.36,.02),'ceviz')
def malamba(): tor((0,0,0),(0,0,1),[(0,.075),(.015,.07),(.03,.03),(.09,.055),(.18,.05),(.24,.018),(.31,.012)],'pirinc',18);tor((0,0,.30),(0,0,1),[(0,.155),(.20,.085)],'abajur',22,False);tor((0,0,.301),(0,0,1),[(0,.15),(.198,.08)],'isik',16,False)
def csaat(): tor((0,0,.055),(-1,0,0),[(-.02,.045),(.02,.05),(.021,.045,'beyaz'),(.022,.002,'beyaz')],'pirinc',18);[tor((0,s*.028,.108),(0,0,1),[(0,.022),(.018,.004)],'pirinc',12) for s in(1,-1)];boru([(-.024,0,.055),(-.024,.018,.075)],.002,'siyah',4);boru([(-.024,0,.055),(-.024,-.012,.025)],.002,'siyah',4)
yer(komodin,4.15,-2.42);yer(malamba,4.20,-2.42,.615);yer(csaat,4.10,-2.56,.615,.2);ISK.append((4.20,-2.42,1.00,.9));tor((4.05,-2.32,.615),(0,0,1),[(0,.026),(.10,.031),(.10,.028),(.008,.024)],'camkase',12)
def iskemle(): [boru([(sx*.18,sy*.19,0),(sx*.18,sy*.19,.45 if sx>0 else 1.02)],.017,'ceviz',7) for sx in(1,-1) for sy in(1,-1)];ku((0,0,.45),(.40,.42,.035),'hasir');[ku((-.18,0,z),(.02,.38,.06),'ceviz') for z in(.62,.78,.94)];[boru([(sx*.18,-.19,z),(sx*.18,.19,z)],.010,'ceviz',5) for sx in(1,-1) for z in(.16,.28)];[boru([(-.18,s*.19,z),(.18,s*.19,z)],.010,'ceviz',5) for s in(1,-1) for z in(.20,.32)]
yer(iskemle,3.55,-1.62,0,-math.pi/2);ku((3.55,-1.40,.90),(.42,.09,.34),'kot');ku((3.42,-1.46,.66),(.12,.05,.44),'kot')
def sifon():                                                                   # şifoniyer, eğilen ayna
    ku((0,0,.44),(.48,1.15,.78),'ceviz');ku((0,0,.845),(.52,1.20,.03),'ceviz');[(ku((-.245,y,z),(.02,w,.20),'koyuahsap'),[tor((-.255,y+t,z),(-1,0,0),[(0,.010),(.015,.016),(.02,.002)],'pirinc',8) for t in(-w*.28,w*.28)]) for y,w,z in((-.29,.52,.70),(.29,.52,.70),(0,1.08,.46),(0,1.08,.22))]
    [boru([(.16,s*.42,.86),(.18,s*.42,1.30)],.02,'ceviz',7) for s in(1,-1)];ku((.17,0,1.30),(.03,.80,.72),'ceviz');q([(.153,.35,.98),(.153,-.35,.98),(.153,-.35,1.62),(.153,.35,1.62)],[bol('camkase',*t) for t in((0,1),(1,1),(1,0),(0,0))]);ku((-.08,.30,.87),(.05,.20,.025),'mese');tor((-.05,-.28,.86),(0,0,1),[(0,.05),(.03,.075),(.03,.065),(.01,.05)],'bej',14)
yer(sifon,1.15,-4.98,0,-math.pi/2) if 0 else yer(sifon,.42+.0,-1.95,0,math.pi);cerc('foto1',(4.45,-1.55,1.55),(0,-1,0),.30,.25,'ceviz',.02) if 0 else None
def oval(x,y,a,b):
    n=36
    for i in range(n): t0,t1=2*math.pi*i/n,2*math.pi*(i+1)/n;q([(x,y,.011),(x+a*math.cos(t0),y+b*math.sin(t0),.011),(x+a*math.cos(t1),y+b*math.sin(t1),.011)],[bol('kilim',.5,.5),bol('kilim',.5+.49*math.cos(t0),.5+.49*math.sin(t0)),bol('kilim',.5+.49*math.cos(t1),.5+.49*math.sin(t1))])
oval(3.2,-2.15,.75,.46)
# ---- Nora'nın odası: y 1,3..5,3
yer(lambda:yatak(1.95,.98,'cicekli',False),4.36,4.62,0,math.pi);yastik(4.05,4.62,.665);oval(2.6,3.3,.80,.55)
ku((1.10,4.92,.735),(1.25,.62,.035),'beyaz');[ku((1.10+sx*.56,4.92+sy*.25,.36),(.05,.05,.72),'beyaz') for sx in(1,-1) for sy in(1,-1)];yer(iskemle,1.05,4.35,0,math.pi/2);yer(malamba,.66,5.05,.753);ISK.append((.66,5.05,1.14,.7));res('sirtlar',[(1.70,5.10,.753),(1.32,5.10,.753),(1.32,5.10,.95),(1.70,5.10,.95)]);ku((1.51,5.18,.85),(.38,.15,.19),'koyuahsap')
yer(lambda:res('yildiz',[(-.20,.14,.0022),(-.20,-.14,.0022),(.20,-.14,.0022),(.20,.14,.0022)]),1.12,4.86,.754,math.pi/2+.1)
def teleskop(): [boru([(0,0,1.05),(.34*math.cos(a),.34*math.sin(a),0)],.014,'mese',6) for a in(.3,2.4,4.5)];tor((-.42,0,.98),(1,0,.36),[(0,.022),(.06,.022),(.07,.034),(.80,.036),(.82,.042),(.92,.042),(.921,.036,'siyah'),(.90,.002,'siyah')],'pirinc',18)
yer(teleskop,.72,2.75,0,math.pi+.15);cerc('ay',(4.45,2.55,1.55),(0,-1,0),.85,.68,'mese',.015);cerc('gunler',(X0,1.95,1.50),(0,1,0),.36,.48,'mese',.012);cerc('afis',(3.55,YL,1.55),(1,0,0),.42,.56,'mese',.012)
def kr_(): ku((0,0,.42),(.30,.80,.84),'beyaz');[ku((-.155,0,z),(.012,.74,.36),'koyu') for z in(.22,.62)];[res('sirtlar',[(-.165,.34,z),(-.165,-.34,z),(-.165,-.34,z+.22),(-.165,.34,z+.22)]) for z in(.06,.46)]
yer(kr_,4.27,1.95);tor((4.27,1.80,.84),(0,0,1),[(0,.07),(.02,.07),(.03,.02),(.06,.02)],'mese',14);[tor((4.27,1.80,.90+.0),(0,0,1),[(0,.02),(.03,.085),(.10,.115),(.17,.085),(.20,.02),(.201,.001)],'su_yesili',20)]
for x,y,k_ in((2.1,-3.2,1.),(2.1,3.2,.8),(1.7,0.,.8)): tor((x,y,ZT),(0,0,-1),[(0,.06,'pirinc'),(.03,.05,'pirinc'),(.04,.14),(.09,.15),(.12,.09),(.13,.002)],'isik',18);ISK.append((x,y,ZT-.22,k_))
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_EU_Oda").replace("M_AO_Esya","M_EU_Esya").replace("/tmp/t/ao.blend","/tmp/t/eu.blend"))
json.dump(ISK,open('/tmp/t/eu_isik.json','w'))
