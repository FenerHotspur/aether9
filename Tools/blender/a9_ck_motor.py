# Ağır çekicinin motor bölmesinin ince parçaları (sahibin resimleri: AgirKurtarma/motor_sahip 01-03). a9_ck.py'nin ad alanında, motorun eski parçaları çizildikten sonra çalışır:
# yerleri ve büyük kütleleri korur; basit kalanları sökün yenisini koyar. X0,X1: blok uçları.
def eg_(P,n=6):      # noktalardan geçen yumuşak eğri
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];return [tuple(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*s+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*s*s+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*s**3)) for i in range(1,len(Q)-2) for s in np.linspace(0,1,n,endpoint=False)]+[tuple(P[-1])]
def sok(*A):      # eski parçayı kaldır
    for k in A:
        o=PAR.pop(k,None)
        if o: bpy.data.objects.remove(o,do_unlink=True)
def cvt(ad,L,r=.0095,e='z',mt='MP_Pas'):      # altı köşe başlı cıvata, pullu
    Q=[]
    for i,(p,s) in enumerate(L): Q+=[don('%sa%d'%(ad,i),[(0,r*1.35),(s*.0022,r*1.35),(s*.0022,0)],mt,12,e,p),don('%sb%d'%(ad,i),[(s*.002,r),(s*(.002+r*.72),r),(s*(.002+r*.9),r*.8),(s*(.002+r*.9),0)],mt,6,e,p,duz=True)]
    return Q
def kelp(ad,p,t,r):      # delikli bant kelepçe; vidalı kutusu üstte. p yer, t hortumun yönü
    t=np.array(t,float);t/=np.linalg.norm(t);u=np.array((0,0,1.))-t*t[2];u/=np.linalg.norm(u);v=np.cross(t,u);p=np.array(p,float);P=[];F=[];n=28
    for k in range(n):
        a=2*math.pi*k/n;d=u*math.cos(a)+v*math.sin(a);P+=[tuple(p+d*(r+.0006)-t*.0065),tuple(p+d*(r+.0022)-t*.0060),tuple(p+d*(r+.0022)+t*.0060),tuple(p+d*(r+.0006)+t*.0065)]
    for k in range(n): F+=[(k*4+j,k*4+j+1,((k+1)%n)*4+j+1,((k+1)%n)*4+j) for j in range(3)]
    Q=[bit(ad,P,F,'MP_Celik',aci=50)];c=p+u*(r+.0085);Q.append(boru(ad+'v',[tuple(c-v*.013),tuple(c+v*.013)],.0062,'MP_Celik',10));Q.append(boru(ad+'w',[tuple(c-v*.022),tuple(c-v*.013)],.0052,'MP_Celik',6))
    for i in range(9): a=.55+i*.11;d=u*math.cos(a)+v*math.sin(a);g=-u*math.sin(a)+v*math.cos(a);b0=p+d*(r+.0026);Q.append(bit(ad+'d%d'%i,[tuple(b0+g*x*.0011+t*y*.0040) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'MP_Kara',duz=True))
    return Q
# ---- külbütör kapakları: dudaklı, enine nervürlü; tepede havalandırma ve yağ doldurma kapağı
L=[]
for k in range(3):
    a=X0+.015+.307*k;L+=[kutu('n0%d'%k,(a-.008,-.126,1.470),(a+.290,.126,1.484),'CK_Motor',.004)]+[kutu('n1%d%d'%(k,j),(a+.045+.075*j,-.118,1.488),(a+.063+.075*j,.118,1.5655),'CK_Motor',.009,3) for j in range(3)]
    L+=cvt('n2%d'%k,[((a+x,y,1.484),1) for x in(.012,.141,.270) for y in(-.120,.120)],.0075)
L+=[don('n3',[(1.555,.024),(1.590,.024),(1.594,.038),(1.612,.040),(1.624,.036),(1.628,0)],'CK_Motor',26,'z',(X0+.10,-.045,0)),don('n4',[(1.555,.030),(1.572,.030),(1.576,.036),(1.588,.036),(1.592,.030),(1.593,0)],'MP_Pas',26,'z',(X0+.71,-.045,0)),boru('n5',eg_([(X0+.10,-.08,1.605),(X0+.10,-.14,1.60),(X0+.08,-.19,1.48),(X0+.06,-.20,1.20)]),.0105,'MP_Kaucuk',10)]
# ---- blok: kafa ve karter birleşim yerlerinde cıvata dizileri, döküm kaburgalar, marş motoru
L+=cvt('n6',[((X0+.045+.0925*i,-.150,1.352),-1) for i in range(10)],.0085,'y')+cvt('n7',[((X0+.045+.0925*i,.150,1.345),1) for i in range(10)],.0085,'y')+cvt('n8',[((X0+.03+.074*i,s*.172,.862),s) for i in range(12) for s in(-1,1)],.0065,'y')
L+=[kutu('n9%d'%i,(X0+.028+.150*i,-.160,.90),(X0+.042+.150*i,-.146,1.30),'CK_Motor',.005) for i in range(7)]+[kutu('na',(X0,-.1585,1.085),(X1,-.147,1.100),'CK_Motor',.004)]
L+=[don('nb',[(-.50,0),(-.50,.052),(-.49,.058),(-.30,.058),(-.295,.050),(-.255,.047),(-.250,0)],'MP_Kara',28,'x',(0,-.235,.935)),don('nc',[(-.47,0),(-.47,.026),(-.35,.026),(-.345,.018),(-.325,.016),(-.324,0)],'MP_Dokum',20,'x',(0,-.215,1.015)),don('nd',[(-.302,.0595),(-.290,.0595)],'MP_Pas',28,'x',(0,-.235,.935)),boru('ne',eg_([(-.327,-.215,1.015),(-.30,-.21,1.03),(-.26,-.19,1.10),(-.30,-.18,1.24),(-.52,-.17,1.30)]),.0085,'MP_Kaucuk',9)]
for k,x in enumerate((-.27,.02)):      # hava filtreleri: kapak kelepçesi, boğum halkaları, kelebek somun
    L+=[don('nf%d%d'%(k,i),[(z-.004,.1118),(z-.002,.1150),(z+.002,.1150),(z+.004,.1118)],'CK_Celik',36,'z',(x,.20,0)) for i,z in enumerate((1.605,1.640,1.675))]+[kutu('ng%d'%k,(x-.030,.1965,1.768),(x+.030,.2035,1.786),'MP_Pas',.003)]+[don('nh%d'%k,[(1.706,.1185),(1.708,.1215),(1.720,.1215),(1.722,.1185)],'MP_Pas',36,'z',(x,.20,0)),kutu('ni%d'%k,(x+.105,.190,1.700),(x+.140,.210,1.728),'MP_Pas',.004)]
birles('Motor_Ince',L)
# ---- yakıt pompası: gövdesi, regülatörü, gaz kolu ve yayı; altı boru yumuşak kıvrımlı, iki ucu rakorlu, ortada tutucu
sok('Yakit_Pompasi')
L=[kutu('p0',(-.395,.172,1.115),(-.045,.252,1.205),'MP_Dokum',.010,3),kutu('p1',(-.380,.250,1.135),(-.060,.262,1.188),'MP_Dokum',.005),kutu('p2',(-.455,.160,1.095),(-.392,.264,1.222),'MP_Dokum',.018,3),don('p3',[(-.047,.060),(-.035,.074),(.022,.078),(.050,.070),(.056,.050),(.057,0)],'CK_Motor',28,'x',(0,.212,1.150))]
L+=cvt('p4',[((-.368+.098*i,.262,z),1) for i in range(4) for z in(1.143,1.181)],.0045,'y')+cvt('p5',[((.056,.212+.058*math.cos(a),1.150+.058*math.sin(a)),1) for a in np.linspace(0,2*math.pi,6,endpoint=False)],.0055,'x')
for k in range(6):
    x=-.352+.056*k;xs=X0+.085+.150*k;L+=[don('p6%d'%k,[(1.203,.0140),(1.226,.0140),(1.228,.0115),(1.250,.0115)],'MP_Dokum',10,'z',(x,.212,0)),don('p7%d'%k,[(1.248,.0098),(1.263,.0098),(1.266,.0060),(1.272,.0045)],'MP_Pirinc',6,'z',(x,.212,0),duz=True)]
    L+=[boru('p8%d'%k,eg_([(x,.212,1.268),(x,.216,1.300),(x+.02,.246,1.328+.004*k),((x+xs)/2,.264,1.338+.0075*k),(xs-.02*np.sign(xs-x),.240,1.352+.006*k),(xs,.196,1.372),(xs,.166,1.398)],7),.0048,'MP_Celik',8),boru('p9%d'%k,[(xs,.182,1.386),(xs,.160,1.402)],.0088,'MP_Pirinc',6)]
L+=[kutu('pa',(-.215,.258,1.328),(-.195,.272,1.392),'MP_Pas',.003),kutu('pb',(-.436,.262,1.196),(-.420,.272,1.262),'MP_Celik',.003),boru('pc',[(-.428,.268,1.255),(-.300,.276,1.262),(-.10,.270,1.300)],.0040,'MP_Celik',6),boru('pd',[(-.428+.0062*math.cos(t),.278+.0062*math.sin(t),1.150+.0060*t/2.2) for t in np.linspace(0,33,110)],.0011,'MP_Celik',5)]
birles('Yakit_Pompasi',L)
# ---- hava kompresörü: iki silindir, soğutma kanatları, dilimli kafa, bakır basma borusu
sok('Kompresor');CX,CY=.120,-.262
L=[kutu('c0',(CX-.098,CY-.070,.880),(CX+.098,CY+.080,.985),'MP_Dokum',.018,4),kutu('c1',(CX-.104,CY-.076,.976),(CX+.104,CY+.080,.992),'MP_Dokum',.005),kutu('c2',(CX-.030,CY-.0745,.905),(CX+.030,CY-.069,.950),'MP_Pas',.003),don('c3',[(CX+.098,.050),(CX+.112,.050),(CX+.116,.044),(CX+.117,0)],'MP_Dokum',22,'x',(0,CY,.930))]
for s in(-1,1): L.append(don('c4%d'%s,[(.990,.035)]+[(.996+.0125*i+d,r) for i in range(7) for d,r in((0,.034),(.0016,.047),(.0046,.047),(.0062,.034))]+[(1.082,.036)],'MP_Dokum',26,'z',(CX+s*.049,CY,0)))
L+=[kutu('c5',(CX-.102,CY-.052,1.080),(CX+.102,CY+.052,1.114),'MP_Dokum',.010,3)]+[kutu('c6%d'%i,(CX-.086+.0185*i,CY-.040,1.112),(CX-.081+.0185*i,CY+.040,1.124),'MP_Dokum',.0018) for i in range(10)]+cvt('c7',[((CX+x,CY+y,1.113),1) for x in(-.092,0,.092) for y in(-.043,.043)],.0062)+cvt('c8',[((CX+x,CY-.070,z),-1) for x in(-.082,.082) for z in(.900,.962)],.0060,'y')
L+=[don('c9',[(CX+.100,.0125),(CX+.120,.0125),(CX+.122,.0095),(CX+.130,.0095)],'MP_Pirinc',6,'x',(0,CY-.012,1.097),duz=True),boru('ca',eg_([(CX+.128,CY-.012,1.097),(CX+.150,CY-.016,1.092),(CX+.158,CY-.030,1.050),(CX+.140,CY-.055,.985),(CX+.110,CY-.092,.930),(CX-.05,CY-.100,.890),(CX-.42,CY-.090,.872)],7),.0072,'MP_Bakir',10)];birles('Kompresor',L)
# ---- pervane: göbek, altı kollu yıldız, perçinli kanatlar (kendi parçası: motorun devriyle döner)
sok('Pervane');zP=1.36;L=[don('v0',[(.535,.030),(.548,.052),(.560,.052),(.561,.020),(.574,.018),(.575,0)],'MP_Pas',28,'x',(0,0,zP))]+cvt('v1',[((.560,.040*math.cos(a),zP+.040*math.sin(a)),1) for a in np.linspace(0,2*math.pi,6,endpoint=False)],.0060,'x')
for k in range(6):
    a=k*math.pi/3+.12;er=np.array((0,math.cos(a),math.sin(a)));et=np.array((0,-math.sin(a),math.cos(a)));ex=np.array((1.,0,0));c0=np.array((.556,0,zP));P=[];F=[]
    def dz(r,u,w,tw,e): return tuple(c0+er*r+(et*math.cos(tw)+ex*math.sin(tw))*u*w+(ex*math.cos(tw)-et*math.sin(tw))*e)
    R9=[(.040,.030),(.070,.022),(.100,.020),(.150,.021),(.172,.018)]
    for r,w in R9:
        tw=math.radians(30)*min(1,(r-.04)/.06)
        for u,e in((-1,-.0018),(1,-.0018),(1,.0018),(-1,.0018)): P.append(dz(r,u,w,tw,e))
    for i in range(len(R9)-1): F+=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for j in range(4)]
    F+=[(0,1,2,3),(16,17,18,19)];L.append(bit('v2%d'%k,P,F,'MP_Pas',aci=30));P=[];F=[];R9=[(.112,.046),(.122,.056),(.180,.066),(.250,.070),(.292,.068),(.302,.058)]
    for r,w in R9:
        for e in(.0022,.0042):
            for u in(-1,-.35,.35,1): P.append(dz(r,u,w,math.radians(30-7*(r-.11)/.19),e+.010*(u*u-.5)))
    for i in range(len(R9)-1):
        for h in(0,1): F+=[(i*8+h*4+j,i*8+h*4+j+1,(i+1)*8+h*4+j+1,(i+1)*8+h*4+j) for j in range(3)]
        F+=[(i*8,i*8+4,(i+1)*8+4,(i+1)*8),(i*8+3,i*8+7,(i+1)*8+7,(i+1)*8+3)]
    F+=[(0,1,2,3,7,6,5,4),(40,41,42,43,47,46,45,44)];L.append(bit('v3%d'%k,P,F,'CK_Celik',aci=40))
    for r,u in((.125,-.5),(.125,.5),(.160,0.)): p=np.array(dz(r,u,.02,math.radians(28),-.0015));n_=ex*math.cos(math.radians(28))-et*math.sin(math.radians(28));L.append(boru('v4%d%d%d'%(k,int(r*1000),int(u*2)),[tuple(p-n_*.0042),tuple(p-n_*.0012)],[.0040,.0062],'MP_Pas',8))
birles('Pervane',L)
# ---- radyatör: dövme pirinç depo (nervürlü), petek, yan saclar, taşma borusu
sok('Radyator');q=kavis([(.588,1.762),(.664,1.762),(.664,1.850),(.640,1.886),(.612,1.886),(.588,1.850)],[.004,.004,.022,.016,.016,.022],4);L=[kutu('ra0',(.602,-.415,1.00),(.654,.415,1.762),'MP_Kara',.002),kesit('ra1',q,-.425,.425,'MP_RadPirinc','y'),kutu('ra2',(.584,-.438,1.752),(.668,.438,1.766),'MP_RadPirinc',.004),kutu('ra3',(.588,-.425,.955),(.664,.425,1.008),'MP_RadPirinc',.012,3),kutu('ra4',(.584,-.438,1.000),(.668,.438,1.014),'MP_RadPirinc',.004)]
q2=[((x-.626)*1.055+.626,(z-1.80)*1.045+1.803) for x,z in q]
for i in range(8): y=-.350+.100*i;L.append(kesit('rb%d'%i,q2,y-.017,y+.017,'MP_RadPirinc','y'))
L+=[kutu('rp%d'%k,(.5985,-.412,1.022+.0148*k),(.6025,.412,1.0256+.0148*k),'MP_RadPirinc',0) for k in range(49)]+[kutu('rt%d'%k,(.5975,-.405+.0312*k,1.014),(.6015,-.4015+.0312*k,1.752),'MP_Kara',0) for k in range(27)]
for s in(-1,1): L+=[kutu('rs%d'%s,(.580,min(s*.414,s*.446),.975),(.672,max(s*.414,s*.446),1.800),'MP_Kara',.005)]+cvt('rc%d'%s,[((.580,s*.430,z),-1) for z in(1.03,1.24,1.48,1.72)],.0072,'x')
L+=[don('rn',[(1.880,.030),(1.900,.028),(1.956,.028)],'MP_RadPirinc',28,'z',(.587,0,0)),boru('ro',eg_([(.600,-.03,1.900),(.590,-.12,1.918),(.588,-.30,1.905),(.590,-.425,1.850),(.592,-.462,1.70),(.592,-.462,1.02)],7),.0062,'MP_RadPirinc',8)];birles('Radyator',L)
# ---- üst hortum: termostat çıkışından depoya; delikli bant kelepçeler. Yarık ayrı parçadır, yalnız arızada görünür
sok('Hortum_Ust','Hortum_Alt','Kelepce0')
HU=eg_([(X1-.030,.030,1.500),(X1-.005,.045,1.585),(X1+.045,.075,1.690),(X1+.105,.115,1.775),(X1+.155,.138,1.812),(.592,.142,1.820)],8);boru('Hortum_Ust',HU,.0305,'MP_Kaucuk',20)
L=[don('h0',[(1.440,.052),(1.462,.052),(1.466,.040),(1.500,.034),(1.535,.0290)],'MP_Dokum',24,'z',(X1-.030,.030,0))]+cvt('h1',[((X1-.030+.044*math.cos(a),.030+.044*math.sin(a),1.462),1) for a in(.6,2.7,4.7)],.0065)
L+=kelp('h2',HU[3],np.array(HU[4])-HU[2],.0305)+kelp('h3',HU[-4],np.array(HU[-3])-HU[-5],.0305)+[boru('h4',[(.575,.142,1.820),(.600,.142,1.822)],.0285,'MP_RadPirinc',20)];birles('Kelepce_Ust',L)
HA=eg_([(X1+.030,-.060,1.310),(X1+.055,-.100,1.245),(X1+.065,-.190,1.120),(X1+.110,-.250,1.030),(.592,-.262,1.000)],8);boru('Hortum_Alt',HA,.0305,'MP_Kaucuk',20);L=kelp('i0',HA[3],np.array(HA[4])-HA[2],.0305)+kelp('i1',HA[-4],np.array(HA[-3])-HA[-5],.0305);birles('Kelepce_Alt',L)
i_=len(HU)//2;c_=np.array(HU[i_]);t_=np.array(HU[i_+1])-HU[i_-1];t_/=np.linalg.norm(t_);n_=np.array((0,1.,.35));n_-=t_*(n_@t_);n_/=np.linalg.norm(n_);v_=np.cross(t_,n_);yz=lambda u,a,r:tuple(c_+t_*u+(n_*math.cos(a)+v_*math.sin(a))*r)
KS=[(.052,.05),(.022,.20),(.012,.62),(-.004,.24),(-.030,.14),(-.050,-.04),(-.024,-.18),(-.008,-.52),(.010,-.22),(.028,-.12)];L=[bit('y0',[yz(0,0,.0309)]+[yz(u,a,.0309) for u,a in KS],[(0,i+1,(i+1)%10+1) for i in range(10)],'MP_Kara',duz=True)]
rn=np.random.default_rng(4)
for i in range(10):      # kalkık kauçuk dudak ve kopmuş bez ipleri
    (u0,a0),(u1,a1)=KS[i],KS[(i+1)%10];L.append(bit('y1%d'%i,[yz(u0,a0,.0300),yz(u1,a1,.0300),yz(u1*1.05,a1*1.10,.0335),yz(u0*1.05,a0*1.10,.0335),yz(u1*1.22,a1*1.35,.0308),yz(u0*1.22,a0*1.35,.0308)],[(0,1,2,3),(3,2,4,5)],'MP_Kaucuk',aci=20))
    for k in range(5): w=(k+.5)/5;u,a=u0+(u1-u0)*w,a0+(a1-a0)*w;m=rn.uniform(.45,.75);L.append(boru('y2%d%d'%(i,k),[yz(u,a,.0312),yz(u*(1+m)/2,a*(1+m)/2,.0318+rn.uniform(0,.002)),yz(u*m,a*m+rn.uniform(-.03,.03),.0316+rn.uniform(-.001,.006))],[.0010,.0009,.0004],'CK_Halat',5))
birles('Yarik',L)
# ---- yağ çubuğu: borusu motorda, çubuğu ayrı parça (çekilir); ucunda iki çizgi
CB=eg_([(.095,.155,.830),(.100,.185,.900),(.108,.262,1.010),(.112,.292,1.110),(.114,.300,1.180)],6);L=[boru('q0',CB,.0085,'CK_Motor',10),don('q1',[(1.172,.0085),(1.176,.0125),(1.192,.0125),(1.193,.0060)],'MP_Pas',16,'z',(.114,.300,0)),kutu('q2',(.100,.158,1.020),(.120,.262,1.030),'MP_Pas',.002)];birles('Ic_Cubuk_Boru',L)
L=[don('r0',[(1.188,.0060),(1.194,.0112),(1.204,.0112),(1.207,.0035)],'MP_Pas',16,'z',(.114,.300,0)),boru('r1',eg_([(.114,.300,1.200),(.114,.300,1.232),(.114,.313,1.252),(.114,.318,1.275),(.114,.300,1.292),(.114,.282,1.277),(.114,.284,1.256)],6),.0030,'CK_Boya',7),kutu('r2',(.1115,.2990,.795),(.1165,.3010,1.190),'MP_Celik',.0004)]+[kutu('r3%d'%i,(.1112,.2986,.832+.030*i),(.1168,.3014,.8332+.030*i),'MP_Kara',0) for i in range(2)]+[kutu('r4',(.1113,.2988,.794),(.1167,.3012,.851),'MP_FiltreKara',.0004)];birles('Yag_Cubugu',L)
