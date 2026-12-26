# YATAKHANE 14-B, 6. ODA: Thomas Marlow'un kalkıştan önceki odası (sahibin iç mekân paketi 2, resim 01; hikâye: Documentation/USSUN_HIKAYESI.md) -> Paket/Yatakhane/T_YK_Esya.png + /tmp/t/yk.blend
#   python3 Tools/a9_yk_oda.py;  python3 Tools/a9_oda_pisir.py yk pisir      Eksen: +X doğuya, rampaya bakan pencere; sıfır odanın ortası. 4,8 x 5,4 x 2,7 m. Kapı -X duvarında, y=1,9.
k0=open('/home/claude/aether9/Tools/a9_ao_oda.py',encoding='utf-8').read();ky=open('/home/claude/aether9/Tools/a9_ym_yemek.py',encoding='utf-8').read()
exec(k0[:k0.index("# ------------------------------------------------ konsol yüzleri")].replace("Paket/Atesleme/","Paket/Yatakhane/"));exec(ky[ky.index("ELI=lambda z"):ky.index("exec(k0[k0.index(\"def saat")])
exec(k0[k0.index("def saat(ad,sa,dk):"):k0.index("for i,(n_,sa,dk)")]);exec(k0[k0.index("def yuzey(ad"):k0.index("hal=np.float32")]);exec(k0[k0.index("tk=np.float32"):k0.index("dv=np.float32")].replace("604,1580","0,0"));exec(k0[k0.index("isk=np.zeros"):k0.index("for i,(ad,c,p,as_)")].replace("1812,1980","0,608"))
EL=lambda z:ImageFont.truetype(next(f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(f)),z);MUR=(44,54,96)
def kagitz(d,w,h,c=(240,236,222)): d.rectangle([0,0,w,h],fill=c);[d.line([0,y,w,y],fill=(206,212,218),width=1) for y in range(60,h,34)]
def taslak(n):                                                               # mektup taslağı: ilk satır hep aynı, gerisi karalanmış
    L=[['Dear Nora,','','It went well.'],['Dear Nora,','','It is going to go well.','','The food is'],['Dear Nora,','','You asked what it was like','when it was quiet.','','It was'],['Dear Nora,','','By the time you read this','it will have gone well.']][n]
    def f(d,e,k):
        kagitz(d,420,560);rk=np.random.default_rng(50+n)
        for i,s in enumerate(L):
            y=54+34*i*1.0+8;d.text((34,y),s,font=EL(27),fill=MUR,anchor='lm')
            if i>=2 and n!=0 and i>=len(L)-(1 if n in(1,2) else 2) and s: x1=34+13*len(s);[d.line([(30,y+rk.integers(-7,8)),(x1/2,y+rk.integers(-7,8)),(x1,y+rk.integers(-7,8))],fill=MUR,width=3) for _ in range(4)]
        if n==0: d.line([34,170,230,166],fill=MUR,width=3)
    return f
for n in range(4): cizim('taslak%d'%n,604+424*n,0,420,560,(240,236,222),taslak(n),225)
def cizgi_resim(d,e,k):                                                      # Nora, 6 yaşında: roketli babası bip bip'ten yukarıda
    d.rectangle([0,0,560,420],fill=(236,226,196));m=lambda c:dict(fill=c,width=8);d.line([0,360,560,352],**m((70,140,60)));[d.line([x,360,x+8,340],fill=(70,140,60),width=5) for x in range(10,560,22)]
    d.ellipse([60,140,130,204],outline=(120,120,128),width=8);[d.line([95,172,95+int(70*math.cos(a)),172+int(60*math.sin(a))],fill=(120,120,128),width=5) for a in(.8,2.3,3.9,5.5)];d.text((95,232),'beep',font=EL(30),fill=(90,90,100),anchor='mm')
    d.polygon([(370,190),(430,190),(400,50)],outline=(200,50,40),width=8);d.rectangle([372,130,428,190],outline=(200,50,40),width=7);d.ellipse([384,142,416,174],outline=(40,60,140),width=6);[d.line([385+i*15,196,380+i*16,236],fill=(240,150,40),width=8) for i in range(3)];d.text((400,262),'DADDY',font=EL(36),fill=(40,60,140),anchor='mm');d.line([150,150,350,80],fill=(60,60,70),width=4);d.polygon([(350,80),(328,78),(338,98)],fill=(60,60,70));d.text((280,392),'HE WENT HIGHER THAN THE BEEP    NORA AGE 6',font=EL(22),fill=(60,60,70),anchor='mm')
cizim('resim',2300,0,560,420,(236,226,196),cizgi_resim,215)
def takvim(d,e,k):
    d.rectangle([0,0,400,560],fill=(240,238,230))
    for j in range(230): t=j/230;d.line([(14,14+j),(386,14+j)],fill=(int(120+90*t),int(160+50*t),int(200-10*t)))
    d.polygon([(14,244),(14,190),(130,176),(260,196),(386,180),(386,244)],fill=(70,104,74));d.text((200,274),'JULY 1969',font=Fk(34),fill=(150,40,30),anchor='mm')
    for i in range(31): x=40+((i+2)%7)*54;y=320+((i+2)//7)*46;d.text((x,y),str(i+1),font=Fk(24),fill=(40,40,44),anchor='mm');(d.line([x-16,y-14,x+16,y+14],fill=(60,80,150),width=3) if i<15 else None)
    x=40+((15+2)%7)*54;y=320+((15+2)//7)*46;d.ellipse([x-24,y-22,x+24,y+22],outline=(190,40,30),width=4);d.text((330,548),'phone N.!',font=EL(20),fill=MUR,anchor='mm')
cizim('takvim',2864,0,400,560,(240,238,230),takvim,190)
def foto(n):                                                                 # aile resimleri: yüz yok; uzaktan ya da arkadan, solmuş
    def f(d,e,k):
        d.rectangle([0,0,360,300],fill=(238,232,214));rk=np.random.default_rng(n);S=[((196,190,160),(150,140,104)),((178,190,190),(130,140,120)),((206,186,150),(120,104,80))][n];[d.line([(18,18+j),(342,18+j)],fill=tuple(int(a+(b-a)*(j/240)) for a,b in zip(*S))) for j in range(240)]
        if n==0: d.rectangle([60,120,300,200],fill=(92,110,120));d.polygon([(90,120),(120,84),(250,84),(284,120)],fill=(70,86,96));[d.ellipse([x,184,x+42,226],fill=(40,38,36)) for x in(84,236)];d.rectangle([18,206,342,258],fill=(140,132,112));[d.line([x,206,x-30,258],fill=(226,222,206),width=5) for x in(130,250)]
        if n==1: d.rectangle([18,190,342,258],fill=(122,130,96));d.polygon([(150,120),(230,120),(190,84)],fill=(120,70,56));d.rectangle([156,120,224,190],fill=(170,150,120));[(d.ellipse([x-9,h-18,x+9,h],fill=c),d.polygon([(x-14,h+56),(x+14,h+56),(x+8,h),(x-8,h)],fill=c)) for x,h,c in((258,140,(66,60,58)),(292,160,(150,60,50)))]
        if n==2: d.rectangle([18,176,342,258],fill=(150,170,172));d.rectangle([18,206,342,258],fill=(196,178,140));d.ellipse([168,120,188,140],fill=(60,52,48));d.polygon([(158,206),(198,206),(188,140),(168,140)],fill=(60,80,120));d.line([178,70,178,44],fill=(80,80,80),width=3);d.polygon([(140,90),(216,90),(178,62)],fill=(170,60,50))
        d.text((180,280),('that is parked','you two, Easter','umbrella: does not work')[n],font=EL(22),fill=(60,58,70),anchor='mm')
    return f
for n in range(3): cizim('foto%d'%n,3268+0,304*n,360,300,(238,232,214),foto(n),110)
def kutu(d,e,k): d.rectangle([0,0,300,200],fill=(150,116,72));d.rectangle([40,50,260,150],fill=(238,232,214));d.text((150,82),'ON LOAN.',font=EL(34),fill=(60,60,70),anchor='mm');d.text((150,124),'N.',font=EL(34),fill=(60,60,70),anchor='mm')
cizim('bilye',3632,0,300,200,(150,116,72),kutu,200)
def kayit(d,e,k): d.rectangle([0,0,380,520],fill=(244,240,226));d.text((190,40),'FIRST WORDS',font=Fk(34),fill=(40,40,46),anchor='mm');[(d.text((24,92+44*i),'%d.'%(i+1),font=EL(24),fill=MUR,anchor='lm'),d.text((64,92+44*i),s,font=EL(23),fill=MUR,anchor='lm'),d.line([60,92+44*i,60+12*len(s),90+44*i],fill=MUR,width=3) if i not in(0,) else None) for i,s in enumerate(('Hello.','On behalf of everyone,','It is smaller than','I had something ready.','One moment.','This is a good Moon.','Mr. President, I','It went well.','Nora,'))]
cizim('kart',3632,204,380,520,(244,240,226),kayit,215)
def kitap(d,e,k):
    rk=np.random.default_rng(21);x=0;AD=('CELESTIAL NAVIGATION','GUIDANCE  VOL 2','HOW TO TALK TO YOUR DAUGHTER','FLOWERS OF FLORIDA','LM SYSTEMS','CROSSWORDS, EASY','THE MOON','GUIDANCE  VOL 1','WORD ORIGINS')
    for i,s in enumerate(AD): w=int(rk.integers(48,74));c=[(40,56,84),(116,40,34),(62,84,62),(180,150,90),(44,46,50),(200,190,160)][i%6];d.rectangle([x,int(rk.integers(0,34)),x+w-3,340],fill=c);T=Image.new('RGB',(300,w-3),c);ImageDraw.Draw(T).text((150,(w-3)//2),s,font=Fk(17),fill=(232,226,206) if i%6!=5 else (40,40,40),anchor='mm');d._image.paste(T.rotate(90,expand=True),(x,38));x+=w
    d.rectangle([x,0,640,340],fill=(20,20,20))
cizim('kitap',604,564,640,340,(20,20,20),kitap,170)
N=700;yy,xx=np.mgrid[:N,:N].astype('f')/N;ek=np.zeros((N,N,3),'f')+np.float32((150,176,186))         # battaniye: yeşil kareli
def ser(t,f,g,c,a): global ek;m=((np.abs((t*f)%1-.5)<g/2)*a)[...,None];ek=ek*(1-m)+np.float32(c)*m
for t in(xx,yy): ser(t,4,.42,(52,92,72),.55);ser(t,4,.06,(40,60,190),.7);ser((t+.05)%1,8,.05,(30,44,38),.45)
ek*=(1+.10*np.sin(2*np.pi*(xx+yy)*110)+.07*n1(N,N,.8))[...,None];yuzey('ekose',1248,564,N,N,ek,238)
blk=np.float32((168,196,206))[None,None]*(1+.03*n1(640,640,1.4)+.04*n1(640,640,60))[...,None]*np.ones((640,640,1),'f')   # boyalı briket, 1,6 m
for j in range(8):
    y=j*80;blk[y:y+3]*=.72;blk[y+3:y+5]*=1.10
    for i in range(4): x=(i*160+(j%2)*80)%640;blk[y:y+80,x:x+3]*=.74
yuzey('briket',1952,564,640,640,blk,175)
lam=np.zeros((500,500,3),'f')+np.float32((40,66,104));lam*=(1+cv2.GaussianBlur(rg.normal(0,1,(500,500)).astype('f'),(0,0),sigmaX=1.4,sigmaY=60)*2.6+.05*n1(500,500,30))[...,None]
for x in(0,96,170,280,352,440): lam[:,x:x+4]*=.35
yuzey('lambri',2596,564,500,500,lam,120)
hal=np.float32((96,122,146))[None,None]*(1+.10*n1(500,500,.8)+.045*n1(500,500,2.)+.02*n1(500,500,40))[...,None];yuzey('hali',604,908,500,500,hal,240)
ceket=np.float32((52,66,58))[None,None]*(1+.10*n1(400,400,1.)+.12*np.sin(np.mgrid[:400,:400][1]/400*2*np.pi*5+n1(400,400,60)*1.6))[...,None];yuzey('kumasy',2596,1068,400,400,ceket,235)
cizim('saat',3004,920,300,300,KREM,saat('CAPE',4,31),70)
for i,(ad,c,p,as_) in enumerate((('ahsap',(104,66,38),130,.0),('dolapr',(158,154,128),140,.35),('celik',(164,166,162),64,.0),('koyu',(44,46,46),140,.0),('carsaf',(226,220,202),235,0),('battaniye',(172,156,126),238,0),('siyah',(26,26,27),110,0),('bakalit',(206,196,168),85,0),('deriy',(92,112,58),120,.1),('kahver',(84,48,30),90,0),('beyaz',(224,220,206),120,0),('camt',(54,62,60),62,0),('kirmizi',(168,40,30),100,0),('haki',(98,92,62),220,0),('abajur',(255,214,140),6,0),('karton',(172,138,94),220,0),('yesilb',(40,150,84),64,0),('gri',(120,122,118),150,.2))):
    koy(ad,c,(i%8)*254,1412+(i//8)*254,250,250,p,as_,.05)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<60),60,A[:,:,3]);cv2.imwrite(K+'T_YK_Esya.png',A[:2048,:4096]);S2_=(4096,2048)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/2048)
# ================================================ geometri
exec(k0[k0.index("def don(a)"):k0.index("HX,HY,ZT,KT")])
HX,HY,ZT=2.4,2.7,2.7
izgara('hali',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,.6);izgara('tavan',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,.6)
W0,W1,Z0,Z1=-1.35,1.05,.92,2.20                                                             # pencere
for o,u,L,H in(((HX,HY,0),(-1,0,0),2*HX,ZT),((-HX,-HY,0),(1,0,0),2*HX,ZT),((-HX,HY,0),(0,-1,0),.38,ZT),((-HX,1.45,0),(0,-1,0),1.45+HY,ZT),((-HX,2.32,2.08),(0,-1,0),.87,ZT-2.08),((HX,-HY,0),(0,1,0),2*HY,Z0),((HX,-HY,Z1),(0,1,0),2*HY,ZT-Z1),((HX,-HY,Z0),(0,1,0),W0+HY,Z1-Z0),((HX,W1,Z0),(0,1,0),HY-W1,Z1-Z0)): izgara('briket',o,u,(0,0,1),L,H,1.6 if min(L,H)>1.2 else .8,False)
[ku(c,s,'koyu') for c,s in(((0,HY-.01,.05),(2*HX,.02,.10)),((0,-HY+.01,.05),(2*HX,.02,.10)),((HX-.01,0,.05),(.02,2*HY,.10)),((-HX+.01,-.62,.05),(.02,4.1,.10)))]
ku((HX+.02,(W0+W1)/2,Z0-.02),(.22,W1-W0+.12,.04),'beyaz');[ku((HX+.09,y,(Z0+Z1)/2),(.05,.05,Z1-Z0),'celik') for y in(W0+.02,(W0+W1)/2,W1-.02)];[ku((HX+.09,(W0+W1)/2,z),(.05,W1-W0,.05),'celik') for z in(Z0+.02,Z1-.02,(Z0+Z1)/2)]
def jaluzi():                                                                # yarı inik, bir çıtası çarpık
    ku((HX-.03,(W0+W1)/2,Z1+.02),(.06,W1-W0+.1,.05),'beyaz')
    for i in range(19):
        z=Z1-.03-.040*i;D=np.array(((.80,0,-.60),(0,1,0),(.60,0,.80)));C=np.array(((1,0,0),(0,math.cos(.035),-math.sin(.035)),(0,math.sin(.035),math.cos(.035)))) if i==16 else np.eye(3);ku((HX-.03,(W0+W1)/2,z-(.012 if i==16 else 0)),(.040,W1-W0+.04,.0022),'beyaz',C@D)
    [boru([(HX-.03,y,Z1),(HX-.03,y,Z1-.80)],.002,'beyaz',4) for y in(W0+.3,W1-.3)];boru([(HX-.07,W1-.06,Z1),(HX-.07,W1-.06,1.15)],.003,'beyaz',4)
jaluzi()
ku((0,-.2,ZT-.03),(1.22,.32,.06),'beyaz');res('isik',[(-.56,-.08,ZT-.062),(.56,-.08,ZT-.062),(.56,-.32,ZT-.062),(-.56,-.32,ZT-.062)])
ku((-HX+.03,1.885,1.04),(.04,.84,2.06),'ahsap');[ku((-HX+.04,y,1.05),(.08,.07,2.12),'dolapr') for y in(1.44,2.33)];ku((-HX+.04,1.885,2.11),(.08,.96,.07),'dolapr');tor((-HX+.05,1.56,1.0),(1,0,0),[(0,.03),(.03,.012),(.05,.028),(.07,.02)],'celik',12);[boru([(-HX+.05,y,1.72),(-HX+.10,y,1.70)],.008,'celik',5) for y in(1.7,2.05)]
for i in range(9): z=1.70-.115*i;w=.20+.012*i;ku((-HX+.10,1.88,z-.05),(.09+.010*(i%2),2*w,.118),'kumasy')                      # kapıda asılı palto
[ku((-HX+.11,1.88+s*(.20+.05),1.38),(.08,.10,.58),'kumasy',np.array(((1,0,0),(0,math.cos(s*.10),-math.sin(s*.10)),(0,math.sin(s*.10),math.cos(s*.10))))) for s in(1,-1)]
# ranza, -y duvarında; alt yatak yapılmış, üstü boş
BX0,BX1,BY=-HX+.06,-HX+2.08,-HY+.50
for z in(.34,1.50): [ku(((BX0+BX1)/2,BY+s*.45,z),(BX1-BX0,.04,.20),'ahsap') for s in(1,-1)];[ku((x,BY,z),(.04,.94,.20),'ahsap') for x in(BX0+.02,BX1-.02)]
[ku((x,BY+s*.45,1.0),(.07,.06,2.0),'ahsap') for x in(BX0+.03,BX1-.03) for s in(1,-1)];ku(((BX0+BX1)/2,BY-.465,1.12),(BX1-BX0,.015,1.7),'lambri');[ku((BX1+.04,BY+.40-.0,.30+.30*i),(.03,.0+.36,.05),'ahsap') for i in range(0)]
[boru([(BX1-.28,BY+.50,0),(BX1-.28,BY+.50,1.95)],.018,'ahsap',6),boru([(BX1-.66,BY+.50,0),(BX1-.66,BY+.50,1.95)],.018,'ahsap',6)];[boru([(BX1-.28,BY+.50,.32+.29*i),(BX1-.66,BY+.50,.32+.29*i)],.014,'ahsap',6) for i in range(5)]
def yatak(z,ad,kir=1.):
    nx,ny=16,10;X=lambda a:BX0+.05+(BX1-BX0-.10)*a;Yb=lambda b:BY-.43+.86*b;Z=lambda a,b:z+.045*(1-(2*b-1)**6)*(1-(2*a-1)**12)+kir*(.010*math.sin(9*a+3*b)+.008*math.sin(17*b-6*a))
    for i in range(nx):
        for j in range(ny): c=[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)];q([(X(a),Yb(b),Z(a,b)) for a,b in c],[bol(ad if a_ok(i,nx) else 'carsaf',a*1.0,1-b*.5) for a,b in c])
    ku(((BX0+BX1)/2,BY,z-.07),(BX1-BX0-.10,.85,.14),'carsaf')
a_ok=lambda i,nx:i>=4
yatak(.56,'ekose')
for i in range(12):                                                          # battaniyenin sarkan yanı
    a,b=4/16+(12/16)*i/12,4/16+(12/16)*(i+1)/12;X=lambda t:BX0+.05+(BX1-BX0-.10)*t;f=lambda t:.47+.012*math.sin(t*31);g=lambda t:.30+.02*math.sin(t*23);q([(X(a),BY+f(a),g(a)),(X(b),BY+f(b),g(b)),(X(b),BY+.43,.565),(X(a),BY+.43,.565)],[bol('ekose',a,1.),bol('ekose',b,1.),bol('ekose',b,.62),bol('ekose',a,.62)])
def yastik(x,y,z,a=0.):
    def f():
        n=8;Zt=lambda u,v:.055*(max(0,1-abs(2*u-1)**3.2))**.6*(max(0,1-abs(2*v-1)**3.2))**.6
        for s in(1,-1):
            for i in range(n):
                for j in range(n): c=[(i/n,j/n),((i+1)/n,j/n),((i+1)/n,(j+1)/n),(i/n,(j+1)/n)];p=[(.42*(u-.5),.62*(v-.5),s*Zt(u,v)*(1+.12*math.sin(7*u+5*v))) for u,v in c];t=[bol('carsaf',.1+.8*u,.1+.8*v) for u,v in c];q(p if s>0 else p[::-1],t if s>0 else t[::-1])
    yer(f,x,y,z,a)
yastik(BX0+.30,BY,.66,.08);a_ok=lambda i,nx:False;yatak(1.70,'carsaf',.4);[ku((BX1-.35,BY+.05,1.76+.035*i),(.34,.42,.03),'battaniye') for i in range(3)]
boru([(BX0+.55,BY-.45,1.14),(BX0+.55,BY-.36,1.18)],.010,'celik',6);tor((BX0+.55,BY-.36,1.18),(0,.55,-.83),[(0,.03),(.05,.06),(.10,.075)],'dolapr',14,False);tor((BX0+.55,BY-.33,1.135),(0,.55,-.83),[(0,.02),(.03,.045)],'abajur',12)
# dolap: kapısı açık; içinde tulum, kapıda Nora'nın resimleri
LX=BX1+.34;[ku(c,s,'dolapr') for c,s in(((LX,-HY+.04,.95),(.62,.02,1.86)),((LX-.30,-HY+.30,.95),(.02,.54,1.86)),((LX+.30,-HY+.30,.95),(.02,.54,1.86)),((LX,-HY+.30,1.87),(.62,.54,.02)),((LX,-HY+.30,.03),(.62,.54,.06)),((LX,-HY+.30,.95),(.02,.52,1.84)),((LX+.15,-HY+.30,1.58),(.29,.52,.02)),((LX-.15,-HY+.575,.95),(.29,.02,1.82)))];[ku((LX-.15,-HY+.587,z),(.16,.004,.012),'koyu') for z in(.30,.34,.38,1.60,1.64,1.68)];ku((LX-.04,-HY+.59,1.0),(.02,.02,.10),'celik')
D_=don(1.25);n_=len(V);ku((.145,0,.95),(.29,.02,1.82),'dolapr');[res(ad,[(x-w/2,.0125,z),(x+w/2,.0125,z),(x+w/2,.0125,z+h),(x-w/2,.0125,z+h)][::1]) for ad,x,z,w,h in()]
def yap(ad,x,z,w,h,s): P=[(x+w/2,s*.0125,z),(x-w/2,s*.0125,z),(x-w/2,s*.0125,z+h),(x+w/2,s*.0125,z+h)];res(ad,P if s>0 else [P[1],P[0],P[3],P[2]])
yap('foto0',.14,1.42,.17,.142,-1);yap('foto1',.12,1.22,.17,.142,-1);yap('foto2',.17,1.02,.17,.142,-1)
for i in range(n_,len(V)): p=D_@np.array(V[i]);V[i]=(p[0]+LX+.01,p[1]-HY+.575,p[2])
for i in range(8): ku((LX+.15,-HY+.30,1.46-.14*i),(.17+.02*(i%2),.34-.01*i,.145),'haki')
ku((LX+.15,-HY+.30,1.62),(.24,.30,.06),'carsaf')
# masa, pencerenin altında
MX,MYk=HX-.40,-.15;ku((MX,MYk,.745),(.74,1.62,.035),'ahsap');ku((MX,MYk-.60,.38),(.66,.40,.70),'dolapr');ku((MX,MYk+.78,.38),(.66,.03,.70),'dolapr');ku((MX+.33,MYk,.42),(.02,1.55,.62),'dolapr');[(ku((MX-.335,MYk-.60,z),(.012,.36,h-.02),'dolapr'),ku((MX-.350,MYk-.60,z+.03),(.018,.12,.014),'celik')) for z,h in((.60,.22),(.33,.30))];ZM=.7635
def yat(ad,x,y,a,w,h,z=0.): yer(lambda:(res(ad,[(-h/2,w/2,.0022),(-h/2,-w/2,.0022),(h/2,-w/2,.0022),(h/2,w/2,.0022)]),ku((0,0,.001),(h,w,.0016),'beyaz')),x,y,ZM+z,a)
yat('taslak3',MX-.10,MYk+.02,.10,.17,.226,.0045);yat('taslak2',MX+.03,MYk+.20,-.24,.17,.226,.002);yat('taslak1',MX+.10,MYk-.10,.38,.17,.226,.0);yat('kart',MX-.20,MYk+.46,-.12,.12,.164,.0)
ku((MX-.12,MYk-.17,ZM+.006),(.150,.010,.010),'kirmizi',don(.5));ku((MX+.18,MYk-.36,ZM+.028),(.115,.085,.054),'karton');res('bilye',[(MX+.121,MYk-.325,ZM+.002),(MX+.121,MYk-.395,ZM+.002),(MX+.121,MYk-.395,ZM+.052),(MX+.121,MYk-.325,ZM+.052)]);ku((MX+.13,MYk-.255,ZM+.006),(.118,.088,.010),'karton',don(.35))
ku((MX+.26,MYk+.10,ZM+.13),(.16,.50,.26),'siyah');res('kitap',[(MX+.178,MYk+.35,ZM+.001),(MX+.178,MYk-.15,ZM+.001),(MX+.178,MYk-.15,ZM+.262),(MX+.178,MYk+.35,ZM+.262)])
def telefonb():
    k_=k0[k0.index("def telefon():")+14:k0.index("def sandalye(")];exec("def tf():"+k_.replace("'siyah'","'bakalit'"),globals());tf();tor((-.030,0,.092),(-.30,0,1),[(0,.058),(.010,.056),(.012,.026,'beyaz')],'koyu',20);[tor((-.030+.040*math.cos(t),.040*math.sin(t),.1045+.012*math.cos(t)),(-.30,0,1),[(0,.0085),(.001,.008)],'beyaz',8) for t in np.arange(.9,6.0,.5)]
yer(telefonb,MX-.02,MYk+.66,ZM-.001,math.pi*.9)
tor((MX+.20,MYk-.62,ZM),(0,0,1),[(0,.075),(.015,.07),(.02,.012),(.34,.010)],'koyu',16);tor((MX+.10,MYk-.62,ZM+.36),(-.45,0,-.89),[(-.05,.02),(0,.055),(.09,.085)],'deriy',16,False);tor((MX+.085,MYk-.62,ZM+.33),(-.45,0,-.89),[(0,.02),(.035,.045)],'abajur',12);boru([(MX+.20,MYk-.62,ZM+.33),(MX+.12,MYk-.62,ZM+.40)],.008,'koyu',6)
exec(k0[k0.index("def sandalye("):k0.index("def kgt(")].replace("'kumas'","'deriy'"));yer(lambda:sandalye('deriy'),MX-.72,MYk+.02,0,.22)
# ikinci sandalye: hiç kullanılmamış; üstünde katlı, ütülü gömlek
def tahta_s():
    ku((0,0,.45),(.40,.40,.03),'ahsap');[boru([(s*.17,t*.17,.44),(s*.19,t*.19,0)],.016,'ahsap',6) for s in(1,-1) for t in(1,-1)];[boru([(-.18,t*.17,.45),(-.24,t*.17,.90)],.015,'ahsap',6) for t in(1,-1)];[ku((-.205-.05*i,0,.60+.13*i),(.018,.34,.07),'ahsap') for i in range(3)];ku((0,0,.485),(.26,.32,.03),'beyaz');ku((.02,0,.506),(.20,.26,.012),'beyaz')
yer(tahta_s,-1.35,.45,0,-.15)
def cop_():
    tor((0,0,0),(0,0,1),[(0,.12),(.30,.15),(.30,.14,'siyah'),(.04,.11,'siyah')],'gri',16)
def burus(x,y,z,r): 
    P=[np.array((x,y,z))+r*rr.uniform(.72,1.12)*np.array((math.sin(f)*math.cos(t),math.sin(f)*math.sin(t),math.cos(f))) for f in(.01,.9,1.7,2.5,3.13) for t in np.arange(0,6.28,1.257)]
    for i in range(4):
        for j in range(5): a,b,c,d_=P[i*5+j],P[i*5+(j+1)%5],P[(i+1)*5+(j+1)%5],P[(i+1)*5+j];q([a,d_,c,b],[bol('taslak0',*rr.uniform(0,1,2)) for _ in range(4)])
yer(cop_,MX-.05,-1.42,0);[burus(MX-.05+dx,-1.42+dy,z,.038) for dx,dy,z in((0,0,.27),(.06,.05,.30),(-.06,.02,.31),(.02,-.07,.31),(.0,.03,.36),(.33,.25,.036),(-.36,.20,.036),(-.20,-.18,.036))]
# televizyon, saat, resimler
def tv(): [boru([(x,y,.05),(x,y,.62)],.010,'celik',6) for x in(-.18,.18) for y in(-.27,.27)];[ku((0,0,z),(.42,.60,.02),'ahsap') for z in(.62,.22)];[tor((x,y-.01,.03),(0,1,0),[(0,.028),(.02,.028)],'siyah',10) for x in(-.18,.18) for y in(-.27,.27)];ku((0,0,.84),(.36,.56,.40),'ahsap');ku((-.183,.06,.84),(.012,.40,.32),'koyu');ku((-.191,.06,.84),(.004,.34,.26),'camt');[tor((-.18,-.21,z),(-1,0,0),[(0,.030),(.02,.026)],'celik',14) for z in(.95,.86)];[boru([(.05,0,1.04),(.05,s*.26,1.46)],.003,'celik',4) for s in(1,-1)];[ku((0,.05,.24+.012*i),(.21,.28,.010),('kirmizi','beyaz','yesilb')[i%3],don(.1*i)) for i in range(5)]
yer(tv,HX-.32,1.78,0,.12)
def duv_y(ad,x,w,z,h,c='ahsap'): ku((x,HY-.012,z+h/2),(w+.05,.022,h+.05),c);res(ad,[(x+w/2,HY-.0245,z),(x-w/2,HY-.0245,z),(x-w/2,HY-.0245,z+h),(x+w/2,HY-.0245,z+h)][::-1][::-1]) if 0 else res(ad,[(x-w/2,HY-.0245,z),(x+w/2,HY-.0245,z),(x+w/2,HY-.0245,z+h),(x-w/2,HY-.0245,z+h)])
duv_y('resim',.35,.56,1.28,.42);duv_y('saat',-1.1,.30,1.72,.30,'koyu')
ku((HX-.006,1.42,1.62),(.006,.30,.42),'beyaz');res('takvim',[(HX-.010,1.565,1.41),(HX-.010,1.275,1.41),(HX-.010,1.275,1.82),(HX-.010,1.565,1.82)])
# ayakkabılar: boyanmış, hiç giyilmemiş; açık çanta; yerde kitap
def ayak(s): 
    for i in range(7): a=i/6;w=.085*(1-.35*(a-.45)**2*4);h=.045+.05*(1-a)**1.5 if a>.25 else .10;ku((-.13+.26*a,s*.055,.012+h/2),(.046,w,h),'kahver')
    ku((0,s*.055,.007),(.29,.095,.014),'siyah');ku((-.10,s*.055,.115),(.07,.055,.004),'siyah')
yer(lambda:(ayak(1),ayak(-1)),-.75,-1.78,0,1.52)
def canta():
    n=12
    for i in range(n):
        a,b=math.pi*i/n,math.pi*(i+1)/n;f=lambda t,x:(x,.17*math.cos(t),.02+.20*math.sin(t)**.7*(1-.25*(abs(x)/.28)**3));[q([f(a,x0),f(b,x0),f(b,x1),f(a,x1)][::-1],[bol('haki',*t) for t in((.1,.2),(.3,.2),(.3,.6),(.1,.6))]) for x0,x1 in((-.28,-.1),(-.1,.1),(.1,.28))]
    [q([(s*.28,.17,.02),(s*.28,.10,.13),(s*.28,-.10,.13),(s*.28,-.17,.02)][::s],[bol('haki',*t) for t in((0,1),(.3,.4),(.7,.4),(1,1))]) for s in(1,-1)];[boru([(-.14,s*.08,.20),(-.10,s*.10,.30),(.10,s*.10,.30),(.14,s*.08,.20)],.010,'kahver',6) for s in(1,-1)]
yer(canta,.55,-1.75,0,.5);ku((-.25,-1.2,.012),(.20,.28,.022),'kirmizi',don(.5))
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_YK_Oda").replace("M_AO_Esya","M_YK_Esya").replace("/tmp/t/ao.blend","/tmp/t/yk.blend"));json.dump([[0,-.2]],open('/tmp/t/yk_isik.json','w'))
