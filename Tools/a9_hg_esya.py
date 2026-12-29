# WALT'IN GARAJININ EŞYALARI, sahibin resimlerinden (Florida/Tamirhane/sahip 03, 04, 05): takım dolabı, alet panosu, tezgâh ve üstündekiler, mengene, V8 bloku, variller ve pompaları, kompresör.
# a9_hg_oda.py içinden çalışır (onun koy, ku, tor, boru, res, par işlevlerini kullanır). Eskisi düz renkli kutulardı (od1, 29 Aralık 07:27; sahip 28-29 Aralık: "sürükle bırak asset").
TK3,TK4,TK5=[cv2.imread(T_+f).astype('f') for f in('03_alet_arabasi_pano.jpg','04_tezgah_mengene_v8.jpg','05_varil_kompresor.jpg')];r9=np.random.default_rng(31)
def dz9(i,P,w,h): return np.clip(cv2.warpPerspective(i,cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC),0,255)
def gu9(h,w,s): n=cv2.GaussianBlur(r9.normal(0,1,(h,w)).astype('f'),(0,0),s);return n/n.std()
def ort9(k,w,h,b=3.,duz=5.):      # küçük örnekten büyük yüzey: yamalar yumuşak kenarla; iri gölge alınır
    k=cv2.resize(k,None,fx=b,fy=b,interpolation=cv2.INTER_CUBIC);o_=cv2.GaussianBlur(k,(0,0),min(k.shape[:2])/3.);k=k*(k.mean((0,1))/np.maximum(o_,8));kh,kw=k.shape[:2];pe=np.outer(np.hanning(kh+2)[1:-1],np.hanning(kw+2)[1:-1]).astype('f')[...,None]**1.3+1e-4;o_=np.zeros((h,w,3),'f');W9=np.zeros((h,w,1),'f')
    for _ in range(int(9*w*h/(kw*kh))+12): z=k[::r9.choice((-1,1)),::r9.choice((-1,1))];Y9=(int(r9.integers(0,h))+np.arange(kh))%h;X9=(int(r9.integers(0,w))+np.arange(kw))%w;o_[np.ix_(Y9,X9)]+=z*pe;W9[np.ix_(Y9,X9)]+=pe
    o_/=W9+1e-6;m=o_.mean((0,1));return (m+(o_-m)*1.25)*(1+.05*gu9(h,w,1.2)+.04*gu9(h,w,4))[...,None]
def sil9(i,cx,R,y0,y1,mn,a0,a1,w,h):      # resimdeki silindirin görünen yüzünü açar: köşe açısı a0..a1 (derece), mn: ağız elipsinin yarı yüksekliği
    a=np.radians(np.linspace(a0,a1,w,dtype='f'))[None].repeat(h,0);v=np.linspace(0,1,h,dtype='f')[:,None].repeat(w,1);t=cv2.remap(i,(cx+R*np.sin(a)).astype('f'),(y0+(y1-y0)*v-mn*(1-np.cos(a))).astype('f'),cv2.INTER_CUBIC);o_=cv2.GaussianBlur(t.mean(2),(0,0),sigmaX=w*.30,sigmaY=.1);return np.clip(t*(o_.mean()/np.maximum(o_,14))[...,None],0,255)
def ESYA_DOKU():
    y=3160
    koy('dolon',2,y,dz9(TK3,((455,301),(836,268),(828,690),(447,757)),520,560),118);t=dz9(TK3,((327,266),(455,301),(447,757),(333,682)),330,560)[312:528,14:322];t=cv2.resize(np.vstack([t[::-1],t]),(330,560),interpolation=cv2.INTER_CUBIC);koy('dolyan',526,y,t,130)      # resimdeki bez ve kol yüzden çıkarıldı: ikisi de gerçek gövde
    p=sil9(TK5,261,84,322,560,17,-66,66,400,560);m=((p.max(2)-p.min(2)<95)&(p.mean(2)>105)).astype('uint8')*255;m[:180]=0;m[390:]=0;m=cv2.dilate(m,np.ones((9,9),'uint8'));p2=cv2.inpaint(p.astype('uint8'),m,7,cv2.INPAINT_TELEA).astype('f');p2+=cv2.GaussianBlur(m,(0,0),3)[...,None]/255.*np.roll(p-cv2.GaussianBlur(p,(0,0),6),-150,0)*.8;koy('varkir',1384,y,np.hstack([p,p2[:,::-1]]),120)
    p=sil9(TK5,547,74,287,512,15,-62,62,400,560);koy('varpas',2188,y,np.hstack([p,p[:,::-1]]),150)
    p=sil9(TK5,386,74,285,508,15,-24,58,300,560);koy('varyes',2992,y,np.hstack([p,p[:,::-1],p]),130)
    # raftaki yedek parça kutuları: karton, koli bandı, dönemin iki renkli baskısı; adlar genel, marka yok
    for k,(a9,b9,c9,rk) in enumerate((('FAN BELTS','4L 380','2 EA.',(150,38,28)),('OIL FILTER','HEAVY TRUCK','NO. 1432',(28,60,110)),('BRAKE LINING','REAR AXLE','16 1/2 X 7',(36,36,34)),('SPARK PLUGS','14 MM','10 TO A BOX',(168,96,20)),('GASKET SET','V-8 HEAD','HANDLE FLAT',(30,86,58)),('SEALED BEAM','12 VOLT','GLASS',(120,30,40)))):
        w9,h9=256,184;yy,xx=np.mgrid[0:h9,0:w9].astype('f');zk=((178,146,104),(196,170,128),(170,136,94),(214,196,156),(184,154,112),(202,190,166))[k];im=Image.new('RGB',(w9,h9),zk);d=ImageDraw.Draw(im);d.rectangle([0,22,w9,66],fill=rk);d.text((w9/2,44),a9,font=fo(38),fill=zk,anchor='mm');d.text((w9/2,96),b9,font=fo(30),fill=rk,anchor='mm');d.text((w9/2,128),c9,font=fo(20),fill=rk,anchor='mm');d.rectangle([14,146,w9-14,149],fill=rk);z=np.asarray(im).astype('f')[:,:,::-1].copy()
        olk=1+.05*np.sin(xx*.9)*(gu9(h9,w9,20)>.2)+.05*gu9(h9,w9,1.)+.09*gu9(h9,w9,26);kn=np.minimum(np.minimum(xx,w9-1-xx),np.minimum(yy,h9-1-yy));z*=(olk*(1-.35*np.exp(-kn/5)))[...,None];ls=(gu9(h9,w9,34)>1.5)[...,None];z=z*(1-.30*ls);koy('koli%d'%k,862+260*(k%2),y+187*(k//2),z,205)
    y=3724
    koy('tank',2,y,ort9(TK5[388:462,668:778],760,360,3.2),120);koy('dokum9',766,y,ort9(TK4[338:392,968:1086],360,360,3.),190)
    koy('blokdek',1130,y,dz9(TK4,((1040,255),(1227,238),(1266,300),(1068,333)),620,180),150);koy('blokon',1130,y+184,dz9(TK4,((934,232),(1034,258),(1050,392),(938,352)),210,176),170);koy('meng9',1344,y+184,ort9(TK4[336:398,352:436],406,176,2.6),140)
    # tezgâhın üstü: resimdeki kalın kirişin damarlı yüzü; her tahta ayrı parça, aralarında karanlık derz, yağ lekeleri
    ka=dz9(TK4,((74,486),(408,585),(408,640),(76,548)),700,116)[4:108,255:690];ka=cv2.resize(ka,(700,116),interpolation=cv2.INTER_CUBIC);ka=ka*(ka.mean()/np.maximum(cv2.GaussianBlur(ka.mean(2),(0,0),50),12))[...,None];t=np.zeros((360,1100,3),'f')
    for k in range(6):
        for x9 in range(-700,1100,620): z=ka[::r9.choice((-1,1)),::r9.choice((-1,1))]*r9.uniform(.85,1.2);x8=x9+170*(k%4);a9,b9=max(x8,0),min(x8+700,1100);y8=60*k;t[y8:y8+60,a9:b9]=cv2.resize(z,(700,60),interpolation=cv2.INTER_AREA)[:,a9-x8:b9-x8] if b9>a9 else 0
        t[60*k:60*k+2]*=.25
    t*=(1-.45*np.clip(gu9(360,1100,30)-.9,0,1))[...,None];t*=(1+.05*gu9(360,1100,1.1))[...,None];koy('tezust',1754,y,t*.95,175)
    # pano: resimdeki gerçek delikli levha ve üstündeki takım; boş yerin çevresi çizili, altında Walt'ın yazısı
    s=cv2.resize(TK3[14:252,44:1124],(1100,242),interpolation=cv2.INTER_AREA);b=cv2.resize(TK3[246:474,44:312],(273,232),interpolation=cv2.INTER_AREA);bg=cv2.resize(TK3[470:640,846:1146],(306,173),interpolation=cv2.INTER_AREA);z=np.zeros((474,1100,3),'f');bg2=np.vstack([bg,bg[::-1]])[:232];z[242:]=np.hstack([bg2,bg2[:,::-1],bg2,bg2[:,::-1]])[:,:1100]*(b[:60].mean()/bg.mean())*1.04;z[:242]=s
    al=np.ones((232,273,1),'f');al[:,-40:]=np.linspace(1,0,40)[None,:,None];z[242:,:273]=b*al+z[242:,:273]*(1-al);im=Image.fromarray(np.clip(z[:,:,::-1],0,255).astype('uint8'));d=ImageDraw.Draw(im);kr=(150,44,34)
    d.rounded_rectangle([560,292,584,430],9,outline=kr,width=3);d.ellipse([550,270,594,306],outline=kr,width=3);d.ellipse([550,416,594,452],outline=kr,width=3);d.text((820,390),'Eddie. Bring it back.',font=fo(40,FC),fill=(34,40,70),anchor='mm');z=np.asarray(im).astype('f')[:,:,::-1]
    koy('pano9',2858,y-0,z[:368] if 0 else cv2.resize(z,(836,360),interpolation=cv2.INTER_AREA),190)
# ---- takım dolabı (03): gövde resmin kendi yüzleri; kulplar, itme kolu, tekerlek, bez ve yağdanlık gerçek. Üçüncü sıra çekmece açılır
DW,DD,DZ0,DZ1=.78,.48,.135,.955;fz=lambda v:DZ1-(DZ1-DZ0)*v;fx=lambda u:-DW/2+DW*u
def kulp9(u,v,L,y=None): x,z=fx(u),fz(v);y0=-DD/2-.004 if y is None else y;boru([(x-L/2,y0,z),(x-L/2+.012,y0-.022,z+.002),(x+L/2-.012,y0-.022,z+.002),(x+L/2,y0,z)],.0062,'krom',8);[ku((x+s*L/2,y0-.001,z),(.018,.004,.018),'krom',pah=.001) for s in(-1,1)]
def dolap9():
    ku((0,0,(DZ0+DZ1)/2),(DW,DD,DZ1-DZ0),'kirmizi',pah=.010,yuz={'-y':'dolon','+x':'dolyan','-x':'dolyan'},olc=1.);res('lastik',(0,0,DZ1+.0012),(1,0,0),(0,1,0),DW-.03,DD-.03);[ku((0,s*(DD/2-.006),DZ1+.010),(DW,.012,.026),'kirmizi',pah=.003,olc=1.) for s in(-1,1)];[ku((s*(DW/2-.006),0,DZ1+.010),(.012,DD,.026),'kirmizi',pah=.003,olc=1.) for s in(-1,1)]
    [kulp9(u,v,.14) for u,v in((.195,.124),(.195,.214),(.487,.171),(.80,.124),(.80,.214))];[kulp9(.495,v,.18) for v in(.438,.590,.800)]
    boru([(DW/2,-.17,.86),(DW/2+.06,-.17,.875),(DW/2+.06,.17,.875),(DW/2,.17,.86)],.012,'kirmizi',10)      # itme kolu
    for sx in(-1,1):
        for sy in(-1,1): x,y=sx*.31,sy*.17;ku((x,y,.128),(.085,.075,.008),'celik',pah=.002);[ku((x+t*.022,y+.012,.088),(.005,.034,.080),'celik',pah=.002) for t in(-1,1)];tor((x-.016,y+.016,.052),(1,0,0),[(0,.012),(.001,.044),(.006,.052),(.026,.052),(.031,.044),(.032,.012)],'lastik',18);tor((x-.018,y+.016,.052),(1,0,0),[(0,0),(.0004,.026),(.0355,.026),(.036,0)],'kursun',12)
    bez9(DW/2+.06,-.02,.885,.17,.34,'bez');yagdan(.12,.07,DZ1+.002,1.2)
def bez9(x,y,z,w,h,ad):      # kolun üstünden iki yana sarkan bez: kıvrımlı iki yaprak
    G=[];n9,m9=13,9
    for i in range(m9):
        t=i/(m9-1)*2-1;r=[]
        for j in range(n9): u=j/(n9-1);k=abs(t);dz=-h*(k**1.15)*(.80+.20*math.sin(u*5+1.)) ;r.append((x+t*.018+(1 if t>0 else -1)*k*(.010+.014*math.sin(u*17+.8)),y-w/2+w*u*(1-.10*k)+.012*k*math.sin(u*9),z+.004*(1-k)+dz))
        G.append(r)
    for a,b in zip(G,G[1:]):
        for j in range(n9-1): P=[a[j],a[j+1],b[j+1],b[j]];uv=[bol(ad,.1+.8*j/n9,.2),bol(ad,.1+.8*(j+1)/n9,.2),bol(ad,.1+.8*(j+1)/n9,.7),bol(ad,.1+.8*j/n9,.7)];q(P,uv);q(P[::-1],uv[::-1])
def bezy(x,y,z,s,ad,a0=0.):      # tezgâha bırakılmış buruşuk bez
    n9=12;H=[[(0. if min(i,j,n9-i,n9-j)==0 else .010+.024*abs(math.sin(i*1.35+a0)*math.cos(j*1.05+a0*2)))+.006*math.sin(i*2.3+j*1.7) for j in range(n9+1)] for i in range(n9+1)];c,s_=math.cos(a0),math.sin(a0)
    P9=lambda i,j:(x+s*((i/n9-.5)*c-(j/n9-.5)*s_)*(1+.10*math.sin(j*1.9)),y+s*((i/n9-.5)*s_+(j/n9-.5)*c)*(1+.12*math.sin(i*1.6)),z+max(.002,H[i][j]))
    for i in range(n9):
        for j in range(n9): q([P9(i,j),P9(i+1,j),P9(i+1,j+1),P9(i,j+1)],[bol(ad,.1+.8*(i+a)/n9,.1+.8*(j+b)/n9) for a,b in((0,0),(1,0),(1,1),(0,1))])
def yagdan(x,y,z,k=1.,yat=False):      # yağdanlık: huni, ince uzun ağız
    def f(): tor((0,0,0),(0,0,1),[(0,0),(.001,.034*k),(.004,.036*k),(.040*k,.036*k),(.046*k,.032*k),(.066*k,.012*k),(.074*k,.010*k),(.078*k,.007*k),(.0785*k,0)],'pirinc',20);boru(yay((0,0,.074*k),(.004,0,.13*k),(.070*k,0,.165*k),7),.0030*k,'pirinc',7)
    yer(f,x,y,z+(.034*k if yat else 0),.4,don(.5)@don(math.pi/2-.12,1) if yat else None)
def anah(x,y,z,L,a):      # açık ve yıldız ağızlı anahtar: sap ortada ince, uçta halka ve çene
    def f():
        r=L*.062;ku((0,0,.004),(L*.80,L*.055,.0055),'krom',pah=.0018);ku((0,0,.0045),(L*.62,L*.024,.0068),'celik',pah=.001);tor((-L/2+r,0,.001),(0,0,1),[(0,r*.62),(0,r),(.0085,r),(.0085,r*.62),(0,r*.62)],'krom',18)
        for s in(-1,1): boru([(L/2-r*1.9,s*r*.30,.0045),(L/2-r*1.2,s*r*.95,.0045),(L/2-r*.3,s*r*1.02,.0045),(L/2+r*.35,s*r*.62,.0045)],r*.36,'krom',8)
    yer(f,x,y,z,a)
def cekic9(x,y,z,a):
    def f(): boru([(-.17,0,.016),(-.05,0,.017),(.08,0,.017),(.135,0,.018)],.0115,'mese',10);tor((.140,-.045,.020),(0,1,0),[(0,0),(.0005,.013),(.020,.0145),(.024,.010),(.040,.011),(.055,.012),(.066,.015),(.090,.007),(.0905,0)],'celik',14)
    yer(f,x,y,z,a)
def lokma(x,y,z,r,h): tor((x,y,z),(0,0,1),[(0,0),(.0005,r),(h*.55,r),(h*.60,r*.88),(h,r*.88),(h,r*.62),(h*.5,r*.60),(h*.501,0)],'krom',16)
def buji9(x,y,z,a): yer(lambda:tor((-.030,0,.010),(1,0,0),[(0,0),(.0003,.004),(.006,.004),(.007,.009),(.017,.0095),(.018,.0062),(.034,.006,'beyaz'),(.036,.0045,'beyaz'),(.050,.004),(.052,.0025),(.058,.0025),(.0582,0)],'celik',12),x,y,z,a)
def tene(x,y,z,k): tor((x,y,z),(0,0,1),[(0,0),(.0005,.052*k),(.006,.055*k),(.009,.052*k),(.150*k,.052*k),(.153*k,.055*k),(.160*k,.050*k),(.176*k,.018*k),(.196*k,.018*k),(.1962*k,0)],'galvaniz',22)
def tezgah9():      # 04: kalın tahtalı üst, köşe demirleri, kiriş ayaklar
    global BY;BY=GY1-.40;L9,G9=5.2,.76;ku((5.0,BY,.885),(L9,G9,.075),'tezust',olc=1.3);n9=2
    for k in range(n9): res('tezust',(5.0-L9/2+L9*(k+.5)/n9,BY,.9232),(1,0,0),(0,1,0),L9/n9,G9)
    ku((5.0,BY-G9/2-.012,.862),(L9,.028,.125),'tezust',olc=1.3)
    for x in(2.52,5.0,7.48):
        for s in(-1,1): ku((x,BY+s*.29,.42),(.085,.085,.84),'siyah',pah=.006,olc=1.);ku((x,BY+s*.29,.010),(.15,.15,.018),'siyah',pah=.003)
        ku((x,BY,.20),(.06,.52,.06),'siyah',pah=.004)
        if x!=5.0: ku((x,BY-G9/2-.028,.862),(.17,.008,.125),'siyah',pah=.002);[tor((x+a*.055,BY-G9/2-.032,.862+b*.038),(0,-1,0),[(0,.011),(.004,.010),(.007,.005),(.0072,0)],'celik',10) for a in(-1,1) for b in(-1,1)]
    ku((5.0,BY+.29,.20),(4.9,.05,.05),'siyah',pah=.004,olc=1.);z=.924
    # üstündekiler: yarım kalmış iş. Sahibi mengenede bir şey sıkmış, parçaları sıraya dizmiş
    anah(3.55,BY-.12,z,.24,.5);anah(3.72,BY-.20,z,.20,.9);anah(3.86,BY-.05,z,.17,-.3);cekic9(4.25,BY-.08,z,.35);[lokma(4.62+.055*i,BY+.10-.02*(i%2),z,.013+.0022*i,.030+.004*i) for i in range(6)];[buji9(4.55+.075*i,BY-.16+.012*math.sin(i*2.),z,.4+.25*math.sin(i*3.)) for i in range(8)]
    bezy(5.55,BY-.08,z,.30,'kirmizi',.4);yagdan(5.32,BY+.16,z,1.25);tene(5.95,BY+.17,z,1.);tene(6.10,BY+.20,z,1.25);tene(6.30,BY+.16,z,.9);bezy(6.62,BY-.10,z,.26,'mavi',1.7);tor((6.95,BY-.02,z),(0,0,1),[(0,0),(.0005,.12),(.030,.145),(.0305,.140),(.006,.115),(.0061,0,'yag')],'galvaniz',26);[tor((6.92+.045*math.cos(i*1.3)*(.6+.1*i),BY-.02+.045*math.sin(i*1.3)*(.6+.1*i),z+.0065),(0,0,1),[(0,0),(.0004,.010),(.007,.010),(.0072,.004),(.007,0)],('celik','pirinc')[i%2],6) for i in range(9)]
    boru([(7.30,BY+.10,z+.02),(7.34,BY+.02,z+.02),(7.30,BY-.08,z+.02),(7.20,BY-.10,z+.02)],.017,'siyah',9)      # eski hortum parçası
    ku((5.0,GY1-.02,1.70),(2.94,.032,1.31),'mese',olc=1.);res('pano9',(5.0,GY1-.0375,1.70),(1,0,0),(0,0,1),2.86,1.232)
def mg_():      # mengene (04): döner taban, gövde, oynar çene, vidası
    M9='meng9';tor((0,0,0),(0,0,1),[(0,0),(.0005,.118),(.016,.118),(.020,.105),(.034,.100),(.036,.088),(.052,.086),(.058,.070),(.0585,0)],M9,28);[tor((.098*math.cos(a),.098*math.sin(a),.016),(0,0,1),[(0,.013),(.009,.012),(.0092,0)],'celik',6) for a in(.5,2.6,4.7)]
    ku((0,.040,.105),(.105,.150,.095),M9,pah=.018);ku((0,.030,.178),(.150,.060,.070),M9,pah=.014);ku((0,.045,.150),(.10,.10,.05),M9,pah=.014)      # sabit çene
    ku((0,-.080,.118),(.062,.17,.050),M9,pah=.006);ku((0,-.135,.150),(.100,.060,.105),M9,pah=.020);ku((0,-.092,.186),(.150,.060,.060),M9,pah=.014)      # oynar çene
    [ku((0,y,.206),(.146,.012,.026),'celik',pah=.002) for y in(-.0585,-.0035)];boru([(0,-.05,.118),(0,-.27,.118)],.013,'krom',12);ku((0,-.031,.208),(.09,.040,.010),'pirinc',pah=.002)      # çenede sıkılı pirinç parça
def govdeV(z0):      # V8: 60 cm boyunca uzanan kesit; iki silindir yüzü 45 derece yatık
    K9=[(-.10,0.),(.10,0.),(.145,.035),(.155,.12),(.205,.17),(.300,.290),(.262,.345),(.175,.400),(.075,.300),(0.,.285)];K9=K9+[(-a,b) for a,b in K9[8:1:-1] if a>0];L9=.58;m=len(K9)
    for i in range(m):
        (a,b),(c,d)=K9[i],K9[(i+1)%m];dk=(i in(5,6)) or False;ln=math.hypot(c-a,d-b);q([(-L9/2,a,z0+b),(L9/2,a,z0+b),(L9/2,c,z0+d),(-L9/2,c,z0+d)][::-1],[bol('dokum9',0,.1),bol('dokum9',1,.1),bol('dokum9',1,.1+ln*1.6),bol('dokum9',0,.1+ln*1.6)][::-1])
    for s in(-1,1): P=[(s*L9/2,a,z0+b) for a,b in K9];uv=[bol('blokon',.5+a/.62,1-b/.41) for a,b in K9];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
    for s in(-1,1):      # silindir yüzü: resmin kendisi, delikleri gerçek
        c=np.array((0,s*.2375,z0+.345));n_=np.array((0,s*.70,.714));n_/=np.linalg.norm(n_);yk=np.array((0,-s*n_[2],s*n_[1]*s));res('blokdek',c+n_*.0012,(-s,0,0) if s<0 else (1,0,0),yk*(1 if yk[2]>0 else -1),L9,.150)
        for i in range(4): p=c+np.array((-.205+.137*i,0,0))+n_*.0014;tor(p,n_,[(.0008,.053),(.0008,.049),(-.004,.049)],'celik',24);tor(p,n_,[(-.004,.049),(-.05,.048),(-.0501,0)],'yag',24)
    [tor((-.18+.12*i,s*.150,z0+.085),(0,s,0),[(0,.024),(.004,.024),(.004,.020),(.0015,.018),(.0015,0)],'celik',16) for i in range(4) for s in(-1,1)];[ku((-.24+.12*i,s*.176,z0+.150),(.014,.035,.10),'dokum9',pah=.004) for i in range(5) for s in(-1,1)];[ku((0,s*.112,z0+.006),(.58,.030,.014),'dokum9',pah=.003) for s in(-1,1)];[tor((-.26+.13*i,s*.120,z0-.001),(0,0,-1),[(0,.008),(.006,.008),(.0062,0)],'celik',6) for i in range(5) for s in(-1,1)];tor((-L9/2,0,z0+.075),(-1,0,0),[(0,.045),(.012,.045),(.014,.024),(.055,.024),(.056,0)],'celik',18)
def blok():
    govdeV(.66);R9='kirmizi';ku((.36,0,.80),(.05,.16,.16),R9,pah=.004);boru([(.36,0,.80),(.47,0,.80)],.030,'celik',12);ku((.47,0,.44),(.070,.070,.80),R9,pah=.004,olc=1.);ku((.47,0,.075),(.075,.80,.070),R9,pah=.004,olc=1.);ku((.05,0,.075),(.85,.075,.070),R9,pah=.004,olc=1.);boru([(.47,-.10,.80),(.60,-.10,.86)],.009,'krom',8)
    for x,y in((.47,-.36),(.47,.36),(-.34,0.)): ku((x,y,.040),(.05,.05,.012),'celik',pah=.002);tor((x-.014,y,.030),(1,0,0),[(0,0),(.0005,.030),(.0275,.030),(.028,0)],'lastik',14)
VR9=dict(mavi='varyes',kirmizi='varkir',kursun='varpas')
def varil(x,y,ad,pompa=False,a0=0.):      # 208 litrelik varil: üç çemberi, içe çökük kapağı, tapaları (05)
    t=VR9.get(ad,'varpas');m=36;R=.288;P=[(0.,R*.97),(.006,R+.006),(.016,R+.006),(.024,R),(.285,R),(.297,R+.010),(.309,R),(.580,R),(.592,R+.010),(.604,R),(.856,R),(.864,R+.006),(.876,R+.006),(.882,R-.002),(.878,R-.012),(.862,R-.016)]
    for (z0,r0),(z1,r1) in zip(P,P[1:]):
        for j in range(m):
            f0,f1=2*math.pi*j/m+a0,2*math.pi*(j+1)/m+a0;q([(x+r0*math.cos(f0),y+r0*math.sin(f0),z0),(x+r0*math.cos(f1),y+r0*math.sin(f1),z0),(x+r1*math.cos(f1),y+r1*math.sin(f1),z1),(x+r1*math.cos(f0),y+r1*math.sin(f0),z1)],[bol(t,u,1-z) for u,z in((j/m,z0/.88),((j+1)/m,z0/.88),((j+1)/m,z1/.88),(j/m,z1/.88))])
    ds=[(x+(R-.016)*math.cos(2*math.pi*j/m),y+(R-.016)*math.sin(2*math.pi*j/m),.862) for j in range(m)];q(ds,[bol(t,.74+.10*math.cos(2*math.pi*j/m),.80+.13*math.sin(2*math.pi*j/m)) for j in range(m)]);tor((x+.17*math.cos(a0+.6),y+.17*math.sin(a0+.6),.862),(0,0,1),[(0,.034),(.012,.034),(.013,.026),(.0131,0)],'celik',14)
    if pompa:      # döner kollu el pompası
        px,py=x-.13*math.cos(a0),y-.13*math.sin(a0);tor((px,py,.862),(0,0,1),[(0,.040),(.016,.040),(.020,.027),(.20,.027),(.205,.034),(.235,.034),(.240,.016),(.262,.013),(.263,0)],'celik',18);boru([(px,py,1.085),(px-.055,py,1.10),(px-.085,py,1.07),(px-.092,py,1.00)],.013,'celik',10);boru([(px,py,1.118),(px+.03,py-.02,1.20),(px+.06,py-.05,1.205)],.009,'celik',8);boru([(px,py,1.205),(px+.10,py-.05,1.17),(px+.17,py-.09,1.02)],.0085,'celik',8);boru([(px+.17,py-.09,1.02),(px+.18,py-.10,.965)],.015,'siyah',10)
def kmp():      # kompresör (05): yatık tank, V iki silindirli başlık, motor, kayış muhafazası, sarılı hortum
    T9='tank';H9=[(0,0.),(.004,.05),(.014,.10),(.034,.155),(.066,.195),(.105,.212),(.115,.216),(.125,.212),(.55,.212),(.975,.212),(.985,.216),(.995,.212),(1.034,.195),(1.066,.155),(1.086,.10),(1.096,.05),(1.1,0.)];m=32
    for (h0,r0),(h1,r1) in zip(H9,H9[1:]):
        for j in range(m): f0,f1=2*math.pi*j/m,2*math.pi*(j+1)/m;P=[(-.55+h,r*math.cos(f),.46+r*math.sin(f)) for h,r,f in((h0,r0,f0),(h0,r0,f1),(h1,r1,f1),(h1,r1,f0))];uv=[bol(T9,h/1.1,(j+b)/m) for h,b in((h0,0),(h0,1),(h1,1),(h1,0))];(q(P,uv) if min(r0,r1)>1e-4 else q([p for p,r in zip(P,(r0,r0,r1,r1)) if r>1e-4]+[P[0] if r0<1e-4 else P[3]],[bol(T9,h0/1.1,j/m),bol(T9,h0/1.1,(j+1)/m),bol(T9,h1/1.1,(j+.5)/m)]))
    for s in(-1,1): ku((.34,s*.13,.17),(.07,.05,.24),T9,pah=.008);ku((-.36,s*.14,.20),(.05,.04,.20),T9,pah=.006);tor((-.36,s*.17,.095),(0,s,0),[(0,.02),(.001,.070),(.010,.092),(.034,.092),(.043,.070),(.044,.02),(.05,.018),(.0502,0)],'lastik',22);tor((-.36,s*.205,.095),(0,s,0),[(0,.066),(.0095,.062),(.0096,.02)],'dokum9',16)
    ku((.02,0,.695),(.70,.30,.022),T9,pah=.004,olc=1.);[ku((x,s*.12,.672),(.05,.03,.035),T9,pah=.004) for x in(-.28,.32) for s in(-1,1)]
    tor((-.17,-.115,.80),(0,1,0),[(0,0),(.001,.055),(.012,.080),(.200,.084),(.212,.060),(.2121,0)],'dokum9',24);ku((-.17,-.01,.728),(.20,.19,.05),'dokum9',pah=.010);tor((-.17,-.117,.80),(0,-1,0),[(0,.045),(.008,.043),(.0082,0)],T9,20)
    for s in(-1,1):      # kanatlı iki silindir
        n_=np.array((s*.64,0,.77));o_=np.array((-.17,-.01,.80))+n_*.075;tor(o_,n_,[(v,(.062 if i%2 else .046)) for i,v in enumerate(np.linspace(0,.115,20))]+[(.118,.066),(.145,.066),(.150,.058),(.1502,0)],'dokum9',22)
        if s<0: tor(o_+n_*.13+np.array((-.050,0,.0)),(-1,0,0),[(0,.012),(.030,.012),(.031,.042),(.075,.044),(.080,.036),(.0802,0)],'siyah',20)      # hava süzgeci
    boru(yay((-.06,-.01,.955),(-.02,.03,1.06),(.03,.06,.86),9)+[(.02,.07,.72)],.011,'pirinc',9);boru([(-.255,-.01,.945),(-.17,-.01,1.015),(-.075,-.01,.945)],.010,'pirinc',9)
    tor((.09,-.10,.795),(0,1,0),[(0,0),(.0005,.030),(.003,.066),(.012,.078)]+[(.02+.0105*i,.082 if i%2 else .074) for i in range(15)]+[(.185,.076),(.195,.05),(.1952,0)],'dokum9',28);ku((.09,0,.722),(.14,.16,.035),'dokum9',pah=.004);ku((.155,-.02,.86),(.06,.09,.05),'siyah',pah=.006)
    tor((-.17,.105,.80),(0,1,0),[(0,.150),(.010,.156),(.030,.156),(.040,.150),(.040,.128),(.020,.120),(.020,.034),(.045,.030),(.0452,0)],'siyah',30);tor((.09,.112,.795),(0,1,0),[(0,.034),(.004,.040),(.026,.040),(.030,.034),(.0302,0)],'celik',18)
    G9=[(-.345,.80),(-.33,.90),(-.27,.965),(-.18,.985),(.09,.905),(.155,.86),(.17,.795),(.15,.735),(.09,.705),(-.17,.625+.02),(-.28,.68),(-.33,.735)]      # kayış muhafazası: kenarlık ve delikli sac
    for (a,b),(c,d) in zip(G9,G9[1:]+G9[:1]): q([(a,.100,b),(c,.100,d),(c,.165,d),(a,.165,b)],[bol(T9,.1,.1),bol(T9,.3,.1),bol(T9,.3,.2),bol(T9,.1,.2)]);q([(a,.165,b),(c,.165,d),(c,.100,d),(a,.100,b)],[bol(T9,.1,.1),bol(T9,.3,.1),bol(T9,.3,.2),bol(T9,.1,.2)])
    boru([(a,.165,b) for a,b in G9+G9[:1]],.006,T9,7);[boru([(-.32+.024*i,.165,lo),(-.32+.024*i,.165,hi)],.0016,'siyah',4) for i in range(20) for hi,lo in((min(.98-.0,.985-.30*max(0,-.18-(-.32+.024*i))*2 if -.32+.024*i<-.18 else .985-.296*((-.32+.024*i)+.18)),max(.645,.645+.27*max(0,-.17-(-.32+.024*i)) if -.32+.024*i<-.17 else .645+.23*((-.32+.024*i)+.17))),)];[boru([(-.325,.165,z),(.150,.165,z)],.0016,'siyah',4) for z in np.arange(.74,.86,.024)]
    boru([(-.47,-.05,.64),(-.47,-.05,.735)],.009,'pirinc',8);tor((-.47,-.050,.775),(0,-1,0),[(-.02,0),(-.0199,.040),(.012,.040),(.013,.036)],'pirinc',22);disk((-.47,-.0635,.775),(0,-1,0),.036,'kadran' if 'kadran' in Y else 'beyaz',22);boru([(.42,0,.66),(.42,0,.74),(.49,0,.745)],.010,'pirinc',8);tor((.42,0,.74),(0,0,1),[(0,.007),(.012,.007),(.013,.024),(.021,.024),(.022,0)],'kirmizi',14)
    for sx in(-1,1): boru([(sx*.50,-.05,.60),(sx*.56,-.05,.645),(sx*.56,.05,.645),(sx*.50,.05,.60)],.008,T9,8)
    for k in range(7):      # hortum: tankın yanına asılı halkalar
        c=np.array((.20,-.225-.010*(k%3),.46-.006*k));rx,rz=.150+.009*k,.175+.010*k;boru([tuple(c+np.array((rx*math.cos(t),-.004*k*math.sin(t)**2,rz*math.sin(t)))) for t in np.linspace(0,2*math.pi,27)],.0095,'lastik' if 0 else 'hortum9' if 'hortum9' in Y else 'kirmizi',7,False)
    boru([(.05,-.24,.40),(.03,-.26,.12),(.10,-.32,.012),(.30,-.36,.011),(.48,-.28,.011),(.50,-.12,.011)],.0095,'kirmizi',7);ku((.20,-.215,.655),(.05,.05,.02),T9,pah=.004)
def raf9():      # çelik raf: katları yukarı kıvrık, ayakları L, arkasında çapraz; kutular, teneke kutular, asılı kayışlar
    r8=np.random.default_rng(12);W9,D9=2.7,.42
    for x in(-1.34,0,1.34):
        for s in(-1,1): ku((x,s*.20,1.05),(.036,.004,2.10),'kursun',pah=.001,olc=1.);ku((x-.016*(1 if x>0 else -1),s*.184,1.05),(.004,.036,2.10),'kursun',pah=.001,olc=1.)
    for z in(.15,.65,1.15,1.65,2.08):
        ku((0,0,z),(W9,D9,.004),'kursun',pah=0.,olc=1.);[ku((0,s*(D9/2-.002),z-.014),(W9,.004,.034),'kursun',pah=.001,olc=1.) for s in(-1,1)];[tor((x+.0,-D9/2-.001,z-.012),(0,-1,0),[(0,.007),(.004,.006),(.0042,0)],'celik',6) for x in(-1.335,0,1.335)]
    for a,b in((-1.3,0),(0,1.3)): boru([(a,.205,.20),(b,.205,1.60)],.006,'celik',5)
    for kt,z in enumerate((.153,.653,1.153,1.653)):
        x=-1.27
        while x<1.05:
            t=int(r8.integers(6));w=float(r8.uniform(.20,.34));h=w*.72;d=float(r8.uniform(.24,.34))
            if x+w>1.27: break
            z7=r8.random()
            if z7<.72:
                n=1+(h<.19 and r8.random()<.6);zz=z
                for i in range(n): ku((x+w/2+r8.normal(0,.006),-.02+r8.uniform(-.02,.02),zz+h/2),(w-.012,d,h),'kutu',don(float(r8.normal(0,.045))),pah=.003,yuz={'-y':'koli%d'%t},olc=.6);zz+=h
                ku((x+w/2,-.02,zz+.0008),(.045,d*.98,.0010),'krem',pah=0.) if n==1 else None
            elif z7<.88:
                for i in range(3): q9=x+.055+.095*i;tor((q9,-.10+.03*(i%2),z),(0,0,1),[(0,0),(.0005,.040),(.003,.042),(.118,.042),(.121,.040),(.1212,0)],('galvaniz','kirmizi','pirinc')[(i+kt)%3],18)
                w=.31
            else: tor((x+w/2,-.02,z),(0,0,1),[(0,.06),(.002,.105),(.030,.110),(.058,.105),(.060,.06),(0,.06)],'siyah',24)      # sarılı hortum
            x+=w+float(r8.uniform(.0,.05))
    for i in range(4): x=-1.05+.30*i;P=[(x+.030*math.cos(t),-.245-.004*(i%2),1.985+.10+.155*math.sin(t)-.155) for t in np.linspace(math.pi/2,math.pi/2+2*math.pi,25)];boru(P,.0065,'lastik',6,False);boru([(x,-.21,2.07),(x,-.262,2.072)],.004,'celik',6)
# ---- a9_bz_oda.py'nin aynı bölümünün yerine: aynı oynar parçalar (Mengene, Takim), yeni gövdeler
def ESYA_YERI():
    global TX_,TY_;tezgah9();yer(mg_,3.05,BY-.16,.924);z=1.042;y0=BY-.16-.27
    par('Mengene','Krank',(3.05,y0,z),(0,-1,0),0,lambda:(tor((3.05,y0+.012,z),(0,-1,0),[(0,.020),(.004,.025),(.034,.025),(.040,.018),(.0402,0)],'celik',18),boru([(3.05-.02,y0-.012,z+.10),(3.05+.02,y0-.012,z-.14)],.0068,'krom',9),[tor((3.05+a,y0-.012,z+b),(-.14 if b>0 else .14,0,1. if b>0 else -1.),[(-.012,0),(-.010,.009),(0,.012),(.010,.009),(.012,0)],'krom',12) for a,b in((-.02,.10),(.02,-.14))]))
    TX_,TY_=2.2,5.6;yer(dolap9,TX_,TY_,0.);v0,v1=.268,.357;zc=fz((v0+v1)/2);hc=(DZ1-DZ0)*(v1-v0);wc=DW*.865;yf=-DD/2;y_u,y_v=Y['dolon'],None
    q([(TX_-wc/2+.0,TY_+yf-.0006,zc-hc/2),(TX_+wc/2,TY_+yf-.0006,zc-hc/2),(TX_+wc/2,TY_+yf-.0006,zc+hc/2),(TX_-wc/2,TY_+yf-.0006,zc+hc/2)],[bol('siyah',*t) for t in T4])
    def cek9():
        n=len(V);ku((0,yf-.004,zc),(wc,.007,hc-.004),'kirmizi',pah=.001,olc=1.);P=[(-wc/2,yf-.0078,zc-hc/2+.002),(wc/2,yf-.0078,zc-hc/2+.002),(wc/2,yf-.0078,zc+hc/2-.002),(-wc/2,yf-.0078,zc+hc/2-.002)];q(P,[bol('dolon',.0675 if a==0 else .9325,v0 if b==0 else v1) for a,b in T4]);kulp9(.495,.314,.18,yf-.009)
        zt=zc-hc/2+.010;ku((0,-.02,zt),(wc-.04,DD-.06,.004),'celik',pah=0.,olc=1.);[ku((s*(wc/2-.022),-.02,zt+.028),(.004,DD-.06,.056),'celik',pah=0.) for s in(-1,1)];ku((0,DD/2-.052,zt+.028),(wc-.04,.004,.056),'celik',pah=0.);[anah(-.26+.062*i,-.05+.006*i,zt+.003,.24-.013*i,math.pi/2) for i in range(6)];[lokma(.14+.036*(i%4),-.13+.045*(i//4),zt+.003,.011+.0011*i,.030) for i in range(12)]
    par('Takim','Cekmece',(TX_,TY_+yf,zc),(0,-1,0),.34,lambda:yer(cek9,TX_,TY_,0.))
