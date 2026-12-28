# BAY 3: yük kabul ve muayene atölyesi, içi (BA) -> Florida/Bay3/{T_BA_Esya,T_BA_Kabart}.png, parca.json, /tmp/t/ba.blend, ba_isik.json
#   python3 Tools/a9_ba_oda.py;  python3 Tools/a9_oda_pisir.py ba bak cikti.jpg gun "x,y,z,yaw,egim,mm|...";  python3 Tools/a9_oda_pisir.py ba pisir 24
# Ağır Kurtarma 7. sahne. Resimler: AgirKurtarma/sahip/02 ve 03, montaj_sahip/03, 06 (çelik iskelet, sarı köprü vinç, iskele kulesi, takım panosu, sigorta duvarı, sarı-siyah kenar). Kurum yazısı ve amblemi alınmaz.
# Eksen: metre, +Z yukarı, büyük kapı ön yüzde (-Y, teslim betonuna bakar). İç ölçü 24 x 26 m, saçakta 12 m; köprü vinç rayı 9,2 m. Yer ve ölçü KURGUDUR.
z_=open('/home/claude/aether9/Tools/a9_bz_oda.py',encoding='utf-8').read();h_=open('/home/claude/aether9/Tools/a9_hg_oda.py',encoding='utf-8').read();i=z_.index('# ================ yazıhane');T_='/home/claude/aether9/Kaynak_Varliklar/Florida/Tamirhane/sahip/'
z1=z_[:i].replace("'Florida/Benzinci/').replace(","'Florida/Bay3/').replace(",1).replace('T_BZ_','T_BA_').replace("cv2.imread(KS+'05_beton_yagli.jpg')","cv2.imread('%s06_beton_yagli.jpg')"%T_)
z1=z1.replace("'STAND CLEAR OF LIFT'","'LOOK UP BEFORE YOU LIFT'").replace("'CASH IS BEST. GOATS CONSIDERED'","'CAPACITY 15 TONS. NOT 16.'").replace("'REST ROOM. ASK FOR KEY'","'RECEIVING INSPECTION'").replace("'Where is it, Ray?'","'It was here Tuesday'").replace("(11,8,'YOU ARE HERE')","(745,-845,'YOU ARE HERE')").replace("'CREDIT'","'RECEIVED'")
z1=z1.replace("""(('J. Reed, 10 gal.','3.39'),('Pad crew bus','on the Pad'),('Lady with goat','goat paid'),('Preacher, tires','has faith'),('Ray (me)','no'))""","""(('Pump, 1','dent. ours'),('Pump, 1 again','no dent'),('Crate, empty','why'),('Engine, 1',''),('Cone, 1',''))""")
exec(h_[h_.index('z1=z1.replace("cv2.imwrite(K+'):h_.index('exec(z1)\n')].replace('T_HG_','T_BA_'))
exec(z1)
BX0,BX1,BY0,BY1,BZ=-12.,12.,-13.,13.,12.;KW=8.4;KHB=8.2;KP=(-10.6,-9.6);RZ=9.2;YC=[-13.+5.2*i for i in range(6)];CL=(9.9,11.5)
dos('beton',BX0,BX1,BY0,BY1,0.,False,3.)
# duvarlar: altta 2,4 m boyalı blok (1,2 m turkuaz), üstte dik oluklu sac; iki yanda ince uzun tepe pencereleri
def dvr(o,u,L,D_=()):
    for a,b,t,bb in((0.,1.2,'blokt',2.),(1.2,2.4,'blok',2.)): duv(o,u,L,a,b,t,bb,D_)
    duv(o,u,L,2.4,BZ,'sac',1.6,D_)
YP=[(y+.5,y+4.7) for y in YC[:-1]]
dvr((BX0,BY1),(1,0),BX1-BX0);dvr((BX1,BY1),(0,-1),BY1-BY0,[(BY1-b,BY1-a,*CL) for a,b in YP]);dvr((BX1,BY0),(-1,0),BX1-BX0,[(BX1-KW/2,BX1+KW/2,0.,KHB),(BX1-KP[1],BX1-KP[0],0.,2.12)]);dvr((BX0,BY0),(0,1),BY1-BY0,[(a-BY0,b-BY0,*CL) for a,b in YP])
for s in(-1,1):
    for a,b in YP: x=s*12.05;[ku((x,u,sum(CL)/2),(.07,.05,1.65),'kursun',olc=1.) for u in np.linspace(a,b,6)];[ku((x,(a+b)/2,z),(.07,b-a+.05,.05),'kursun',olc=1.) for z in(CL[0],sum(CL)/2,CL[1])];P=[(x,a,CL[0]),(x,b,CL[0]),(x,b,CL[1]),(x,a,CL[1])];cam(P if s>0 else P[::-1])
# çelik: I kesitli kolon, vinç kirişi ve rayı, çapraz bağ, makas, aşık
def ib(p,q_,h=.34,b=.26,t=.022,ad='kursun',up=(0,0,1)):      # p'den q'ya I profil
    p,q_=np.array(p,float),np.array(q_,float);d=q_-p;L=np.linalg.norm(d);d/=L;up=np.array(up,float)
    if abs(d@up)>.9: up=np.array((1.,0,0))
    s=np.cross(d,up);s/=np.linalg.norm(s);v=np.cross(s,d);n=len(V);ku((0,0,0),(L,t,h),ad,olc=1.6);[ku((0,0,k*(h/2-t/2)),(L,b,t),ad,olc=1.6) for k in(-1,1)];M_=np.stack([d,s,v],1);V[n:]=[tuple(M_@np.array(w)+(p+q_)/2) for w in V[n:]]
for s in(-1,1):
    x=s*11.72
    for y in YC:
        yy_=min(max(y,-12.8),12.8);ib((x,yy_,0),(x,yy_,BZ),.42,.30,up=(1,0,0));ku((x,yy_,.02),(.62,.52,.04),'kursun',olc=1.);ku((s*11.30,yy_,RZ-.42),(.50,.30,.24),'kursun',olc=1.)
        if s*1: ku((s*11.44,yy_,.75),(.10,.34,1.5),'sari',olc=1.)      # çarpma koruması
    ib((s*11.05,BY0+.1,RZ-.24),(s*11.05,BY1-.1,RZ-.24),.52,.30,.026,'sari');ku((s*11.05,0,RZ+.05),(.07,BY1-BY0-.3,.09),'ray',olc=2.)
    for k in(1,3): a,b=YC[k],YC[k+1];[boru([(s*11.80,a+.2,z0),(s*11.80,b-.2,z1_)],.045,'kursun',8) for z0,z1_ in((2.6,8.6),(8.6,2.6))]
    for z in(3.4,6.4): ib((s*11.86,BY0+.1,z),(s*11.86,BY1-.1,z),.18,.12,.014)
TP=lambda x:13.6-abs(x)/12.*1.6      # çatı eğimi
for y in YC:
    y=min(max(y,-12.8),12.8);X=np.linspace(-11.7,11.7,13);[ib((a,y,11.95),(b,y,11.95),.20,.20,.018) for a,b in((-11.7,0),(0,11.7))];[ib((a,y,TP(a)-.12),(0,y,TP(0)-.12),.20,.20,.018) for a in(-11.7,11.7)]
    for a,b in zip(X,X[1:]): boru([(a,y,11.95),(b,y,TP(b)-.15)] if a<0 else [(a,y,TP(a)-.15),(b,y,11.95)],.040,'kursun',7);boru([(b,y,11.95),(b,y,TP(b)-.15)],.034,'kursun',7) if abs(b)<11 else None
SK=1.5
for s in(-1,1):
    for k in range(5):
        a,b=YC[k],YC[k+1]
        for x0,x1 in((SK,6.7),(6.7,12.)): P=[(s*x0,a,TP(x0)),(s*x1,a,TP(x1)),(s*x1,b,TP(x1)),(s*x0,b,TP(x0))];uv=[bol('sac',*t) for t in((0,0),(0,1),(1,1),(1,0))];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
        cam([(s*0,a,TP(0)),(s*SK,a,TP(SK)),(s*SK,b,TP(SK)),(s*0,b,TP(0))][::s])
    for x in(1.5,3.6,5.7,7.8,9.9): ib((s*x,-12.9,TP(x)-.06),(s*x,12.9,TP(x)-.06),.12,.08,.010)
for u in np.arange(-12.4,12.6,1.3): [boru([(s*0,u,TP(0)-.02),(s*SK,u,TP(SK)-.02)],.018,'kursun',5) for s in(-1,1)]
q([(-12.,-13.,12.),(12.,-13.,12.),(0,-13.,13.6)][::-1],[bol('sac',0,1),bol('sac',1,1),bol('sac',.5,0)][::-1]);q([(-12.,13.,12.),(12.,13.,12.),(0,13.,13.6)],[bol('sac',0,1),bol('sac',1,1),bol('sac',.5,0)])
for x in(-7.2,0.,7.2):
    for y in(-7.8,0.,7.8): boru([(x,y,TP(x)-.2),(x,y,11.35)],.010,'siyah',5);tor((x,y,11.35),(0,0,-1),[(0,.05),(.12,.09),(.30,.30),(.305,.295),(.14,.10,'isik'),(.26,.08,'isik'),(.29,0,'isik')],'galvaniz',24);ISIK.append((x,y,10.95,3.2))
# büyük kapı: iki sürgülü çelik kanat; dışarı kayar. Sağdaki küçük kapı dış cephenin kapısıdır
for s in(-1,1):
    def kn(s=s):
        xm=s*KW/4;ku((xm,BY0-.12,KHB/2),(KW/2-.02,.05,KHB-.04),'sac',olc=1.6);[ku((xm,BY0-.075,z),(KW/2-.02,.06,.14),'kursun',olc=1.6) for z in(.12,2.1,4.1,6.1,KHB-.12)];[ku((xm+t*(KW/4-.07),BY0-.075,KHB/2),(.14,.06,KHB-.06),'kursun',olc=1.6) for t in(-1,1)];boru([(xm-s*(KW/4-.4),BY0-.03,1.35),(xm-s*(KW/4-.4),BY0+.03,1.30),(xm-s*(KW/4-.4),BY0+.03,.95),(xm-s*(KW/4-.4),BY0-.03,.90)],.016,'sari',8)
        [ku((xm,BY0-.092,.62+.0*k),(KW/2-.3,.012,.30),'sari',olc=1.) for k in range(1)]
    par('Kanat%d'%(0 if s<0 else 1),'Kayan',(s*KW/4,BY0-.12,KHB/2),(s,0,0),KW/2-.25,kn)
ku((0,BY0-.10,KHB+.14),(KW*2,.24,.24),'kursun',olc=1.6);ku((0,BY0-.12,.012),(KW+.2,.10,.024),'ray',olc=2.);[ku((s*(KW/2+.10),BY0+.02,KHB/2),(.20,.24,KHB),'kursun',olc=1.6) for s in(-1,1)]
for x in KP: ku((x,BY0-.05,1.08),(.08,.18,2.16),'dograma',olc=1.)
ku((sum(KP)/2,BY0-.05,2.16),(1.12,.18,.08),'dograma',olc=1.)
# yer: sarı çizgiler, BAY 3 yazısı, iki ray oluğu, ızgaralı kanal
def yzd(d): d.text((400,110),'BAY 3   KEEP CLEAR',font=fo(120),fill=(0,0,0),anchor='mm')
for x in(-3.1,3.1): ku((x,-1.5,.003),(.12,18.,.004),'sari',pah=0.)
for y in(-10.5,7.5): ku((0,y,.003),(6.3,.12,.004),'sari',pah=0.)
for x in(-5.2,5.2): [ku((x+t,0,.004),(.035,25.8,.010),'ray',olc=2.) for t in(-.10,.10)];ku((x,0,.002),(.14,25.8,.004),'siyah',olc=2.)
for k in range(43): ku((8.2,-12.7+.6*k,.006),(.52,.045,.014),'kursun',pah=0.) if k%1==0 else None
[ku((8.2+t,0,.006),(.04,25.6,.014),'kursun',pah=0.) for t in(-.28,.28)]
# iskele kulesi (arka sağ): üç kat, sarı korkuluk, merdiven
def kul(x0,x1,y0,y1,K_):
    for x in(x0,x1):
        for y in(y0,y1): ib((x,y,0),(x,y,K_[-1]+1.1),.16,.16,.014)
    for z in K_:
        [ib((x,y0,z-.10),(x,y1,z-.10),.18,.10,.012) for x in(x0,x1)];[ib((x0,y,z-.10),(x1,y,z-.10),.18,.10,.012) for y in(y0,y1)];ku(((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.03),'delikli' if 'delikli' in Y else 'galvaniz',olc=1.)
        for h9 in(.55,1.1): [boru([(x,y0,z+h9),(x,y1,z+h9)],.022,'sari',7) for x in(x0,x1)];boru([(x0,y1,z+h9),(x1,y1,z+h9)],.022,'sari',7)
        [boru([(x,y,z),(x,y,z+1.1)],.022,'sari',7) for x in(x0,x1) for y in np.linspace(y0,y1,4)]
    for a,b in zip([0]+K_[:-1],K_): [boru([(x,y0,a+.1),(x,y1,b-.2)],.022,'kursun',6) for x in(x0,x1)]
kul(4.9,7.6,9.0,12.2,[2.6,5.2,7.8])
def mrd(x0,x1,y0,y1,z0,z1_):      # y boyunca merdiven
    n=int(round((z1_-z0)/.2));[ku(((x0+x1)/2,y0+(y1-y0)*(k+.5)/n,z0+(z1_-z0)*(k+1)/n-.02),(x1-x0,abs(y1-y0)/n*1.05,.03),'galvaniz',pah=0.,olc=1.) for k in range(n)]
    for x in(x0,x1): ib((x,y0,z0+.02),(x,y1,z1_-.02),.20,.07,.012,'kursun',(1,0,0));boru([(x,y0,z0+1.),(x,y1,z1_+1.)],.022,'sari',7);[boru([(x,y0+(y1-y0)*t,z0+(z1_-z0)*t),(x,y0+(y1-y0)*t,z0+(z1_-z0)*t+1.)],.018,'sari',6) for t in np.linspace(0.02,.98,5)]
mrd(3.9,4.8,5.6,9.4,0.,2.6)
# köprü vinç: iki sarı kiriş, araba, tambur; kumanda kutusu sarkar. Oyunda A9Bay sürer: Kopru y, Araba x
CYK=-4.
def kopru():
    for t in(-.75,.75): ib((-11.05,CYK+t,RZ+.62),(11.05,CYK+t,RZ+.62),.72,.30,.028,'sari');ku((0,CYK+t,RZ+1.01),(21.4,.06,.05),'ray',olc=2.)
    for s in(-1,1): ku((s*11.05,CYK,RZ+.30),(.34,2.3,.34),'sari',olc=1.6);[tor((s*11.05,CYK+t*.85,RZ+.16),(s,0,0),[(-.06,0),(-.0599,.15),(.06,.15),(.0601,0)],'siyah',18) for t in(-1,1)]
    res('y_kredi',(0,CYK-.905,RZ+.62),(1,0,0),(0,0,1),3.4,.62)
par('Kopru','Vinc',(0,CYK,RZ+.62),(0,1,0),0,kopru)
def araba():
    ku((0,CYK,RZ+1.12),(1.5,1.9,.12),'kursun',olc=1.6);tor((-.45,CYK,RZ+1.44),(1,0,0),[(0,.24),(.02,.27),(.05,.20),(.85,.20),(.88,.27),(.90,.24)],'celik',26);ku((.62,CYK+.45,RZ+1.38),(.40,.62,.42),'gri',pah=.02,olc=1.);tor((.62,CYK+.12,RZ+1.40),(0,-1,0),[(0,.17),(.42,.17),(.46,.12),(.47,0)],'mavi',20);[tor((sx*.55,CYK+t*.75,RZ+1.12),(0,1,0),[(-.04,0),(-.0399,.11),(.04,.11),(.0401,0)],'siyah',14) for sx in(-1,1) for t in(-1,1)]
par('Araba','Vinc',(0,CYK,RZ+1.12),(1,0,0),0,araba)
# çalışma yerleri: arka duvarda tezgâh, pano, dolap, mengene (garajınkiler); sol duvarda sigorta panoları, borular
i0=z_.index('BY=GY1-.36');exec(z_[i0:z_.index('# lastikler: sağ duvarda')].replace('GY1','BY1').replace('TX_,TY_=3.15,3.4','TX_,TY_=1.9,10.2').replace('BY=','BY_=').replace('BY-','BY_-').replace('BY,','BY_,').replace('BY+','BY_+'))
for k,(y,w9,h9) in enumerate(((-9.2,.5,.8),(-8.5,.5,.8),(-7.6,.9,1.9),(-6.5,.9,1.9),(-5.6,.4,.6),(-4.9,.6,1.0))): ku((-11.42,y,1.55),(.26,w9,h9),'gri',pah=.012,olc=1.);ku((-11.285,y,1.55),(.012,w9-.08,h9-.08),'gri',pah=.004,olc=1.);boru([(-11.45,y,1.55+h9/2),(-11.45,y,3.3)],.026,'galvaniz',8);ku((-11.27,y+w9*.32,1.55),(.03,.03,.14),'siyah')
for z in(3.3,3.42,3.54): boru([(-11.45,-9.8,z),(-11.45,11.8,z)],.030,'galvaniz',8)
res('y_wc',(BX0+.30+.0,-2.2,2.0),(0,1,0),(0,0,1),1.6,.32) if 0 else None
# kabul masası: defter, iki fiş kutusu, damga, telefon, lamba; duvarda saat ve harita yok, takvim var
MX,MY,MH=-9.6,-10.6,.78;ku((MX,MY,MH-.02),(1.7,.80,.05),'mese',olc=1.5);[ku((MX+s*.62,MY,.36),(.40,.70,.72),'gri',pah=.008,olc=1.) for s in(-1,1)]
res('defter',(MX-.05,MY+.04,MH+.012),(1,0,0),(0,1,0),.40,.264);ku((MX-.05,MY+.04,MH+.008),(.44,.30,.012),'supurge')
for k,(dx,c) in enumerate(((.42,'kagit'),(.62,'beyaz'))): ku((MX+dx,MY+.05,MH+.03),(.15,.21,.05),c,pah=.002);ku((MX+dx,MY+.05,MH+.057),(.145,.205,.002),c,pah=0.)
par('Damga','Damga',(MX+.52,MY-.24,MH+.05),(0,0,1),0,lambda:(tor((MX+.52,MY-.24,MH+.006),(0,0,1),[(0,0),(.001,.026),(.018,.026),(.022,.010),(.050,.010),(.060,.018),(.080,.020),(.092,.012),(.094,0)],'mese',16)));ku((MX+.36,MY-.25,MH+.012),(.12,.08,.018),'kirmizi')
tor((MX-.62,MY+.22,MH),(0,0,1),[(0,.085),(.015,.085),(.02,.014),(.03,.012)],'siyah',18);boru([(MX-.62,MY+.22,MH+.02),(MX-.62,MY+.22,MH+.36),(MX-.36,MY+.10,MH+.44)],.009,'siyah',7);tor((MX-.33,MY+.09,MH+.45),(.3,-.1,-1),[(0,.02),(.02,.05),(.10,.10),(.1001,.092),(.03,.04,'isik'),(.06,0,'isik')],'turkuaz',18)
ku((MX+.02,MY+.95,.46),(.42,.42,.05),'bez',pah=.02,olc=1.);[boru([(MX+.02+a*.17,MY+.95+b*.17,.44),(MX+.02+a*.20,MY+.95+b*.20,0)],.012,'krom',7) for a in(-1,1) for b in(-1,1)]
# yeşil haç dolabı, yangın tüpleri, gaz tüpleri, variller, telefon, sepet, el arabası, takoz, yağ lekesinin sebebi: hidrolik ünite
ku((BX1-.35+.0,-9.0,1.7),(.16,.42,.52),'beyaz',pah=.012);[ku((BX1-.435,-9.0,1.7),(.006,*d_),'kir' if 0 else 'yesilh' if 'yesilh' in Y else 'turkuaz',pah=0.) for d_ in((.26,.08),(.08,.26))]
GX0=BX0+.25;i0=z_.index("def varil(x,y,ad)");exec(z_[i0:z_.index("yer(kmp,6.4,4.6,0.,.0)")]);varil(10.6,-11.6,'mavi');varil(9.9,-11.7,'kursun');varil(10.7,-10.9,'kirmizi');yer(kmp,10.4,2.2,0.,-math.pi/2)
for k in range(5): tor((-10.9+.30*k,12.55,0),(0,0,1),[(0,0),(.001,.115),(1.22,.115),(1.32,.07),(1.38,.035),(1.46,.034),(1.47,0)],('kursun','turuncu' if 'turuncu' in Y else 'mercan','gri','turkuaz','kursun')[k],20)
boru([(-11.1,12.36,.85),(-9.5,12.36,.85)],.008,'galvaniz',5)
for x,y in((-11.35,4.2),(11.3,-4.4)): tor((x,y,.70),(0,0,1),[(0,0),(.001,.075),(.46,.075),(.50,.04),(.54,.02),(.541,0)],'kirmizi',16)
def hid():      # sarı hidrolik ünite (montaj_sahip/03, panel 3)
    ku((0,0,.62),(1.35,.72,.70),'sari',pah=.03,olc=1.);ku((0,-.02,1.12),(1.2,.60,.06),'sari',pah=.01,olc=1.);ku((-.25,-.10,1.32),(.62,.10,.34),'sari',pah=.01,olc=1.);[tor((-.42+.34*k,-.155,1.34),(0,-1,0),[(0,.10),(.02,.10),(.021,.085)],'krom',22) for k in range(2)];[disk(np.array((-.42+.34*k,-.180,1.34)),np.array((0,-1.,0)),.084,'kagit',22,(0,0,1)) for k in range(2)];[tor((sx*.52,sy*.30,.13),(0,1,0),[(-.03,0),(-.0299,.13),(.03,.13),(.0301,0)],'lastik',16) for sx in(-1,1) for sy in(-1,1)]
    boru([(.60,.1,.95),(1.0,.1,.95),(1.02,.1,1.05)],.016,'siyah',7);[boru([(.35+.17*math.cos(a+j*.0),-.42,.62+.17*math.sin(a)) for a in np.linspace(0,2*math.pi,21)],.014,'siyah',6,False) for j in range(1)]
yer(hid,-6.9,3.4,0.,.4)
res('y_wc',(-9.0,BY0+.006,2.62),(-1,0,0),(0,0,1),2.0,.40);res('y_lift',(6.4,BY0+.006,2.1),(-1,0,0),(0,0,1),1.5,.30);res('y_sigara',(7.4,BY0+.006,1.6),(-1,0,0),(0,0,1),1.0,.20);res('takvim',(-7.6,BY0+.006,1.8),(-1,0,0),(0,0,1),.36,.516)
[ku((x,y,.05),(.12,.30,.12),'mese',don(a)) for x,y,a in((2.6,-9.6,.1),(-2.5,-9.8,1.2),(3.6,8.2,.4))]
def sal(ad,x,y,z,n,oda): n=np.array(n,float);t=np.array((-n[1],n[0],0));o=np.array((x,y,z));s_x=lambda a,b_2,c_2:tuple(np.abs(t)*a+np.abs(n)*b_2+np.array((0,0,c_2)));ku(o+n*.004,s_x(.11,.008,.16),'celik');par(ad,'Lamba',o+n*.010,-t,30,lambda:ku(o+n*.016,s_x(.014,.024,.030),'beyaz'),oda=oda)
sal('LmbSalon',-9.1,BY0,1.35,(0,1,0),0)
exec(s_[s_.index('# ================ çıktı'):].replace('SM_SO_','SM_BA_').replace('M_SO_','M_BA_').replace('/tmp/t/so_','/tmp/t/ba_').replace('/tmp/t/so.','/tmp/t/ba.'))
