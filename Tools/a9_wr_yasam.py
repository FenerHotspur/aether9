# WORKS-11'de yaşayanların izleri: kâğıtlar, kablolar, sandıklar, oturma köşesi, yarım kalmış tavan onarımı. a9_wr_mesh.py içinden; hepsi kabuğun parçasıdır, ışığı pişer.
# Her parçanın nedeni var: vardiya burada geceliyor (minder, battaniye, termos), 13 mm anahtar kayıp (liste), ek yama 9. günden beri duruyor.
_r=random.Random(11);Z=(0,0,1);DZ=lambda d:M.Rotation(math.radians(d),3,'Z')
def sark(a,b,s,r,u,n=9):                                  # sarkan kablo
    a,b=V(a),V(b);kab.boru([a.lerp(b,t/(n-1))-V((0,0,s*4*(t/(n-1))*(1-t/(n-1)))) for t in range(n)],r,u,7)
def kagit(ad,c,yon,w,h,ust=Z,egri=0,bant=True):
    y=V(yon).normalized();u=M.Rotation(math.radians(egri),3,y)@V(ust);kab.res(ad,c,yon,u,w,h,.35)
    if bant: kab.res('BANT',V(c)+u*(h/2),yon,u,7,2.6,.5)
def halka(c,R_,r,u,tur=4,ek=Z):                            # sarılı hortum / kablo
    ek=V(ek).normalized();a=ek.orthogonal().normalized();b=ek.cross(a);kab.boru([V(c)+(a*math.cos(t)+b*math.sin(t))*(R_+_r.uniform(-.8,.8))+ek*(t/(2*pi)*r*1.5) for t in[i*2*pi/18 for i in range(18*tur)]],r,u,6)
def kupa(c,u='BEYAZ'): kab.don(c,Z,[(0,0),(0,3.4),(.3,3.9),(8.6,4.1),(8.6,3.7),(6.2,3.6)],u,16);kab.don(V(c)+V((0,0,6.2)),Z,[(0,3.6),(.01,0)],'TOPRAK',16);kab.boru([V(c)+V((0,4+math.sin(t)*2.6,4.6+math.cos(t)*2.6)) for t in[pi*i/7 for i in range(8)]],.5,u,6)
def sandik(c,b,yaw,ad='SANDIK',u='GRI'):                  # taşıma sandığı: kuşak, köşe, kulp
    m=DZ(yaw);c=V(c);kab.kutu(c+V((0,0,b[2]/2)),b,u,m,1.2)
    for x in(-1,1): kab.kutu(c+m@V((x*b[0]*.30,0,b[2]/2)),(4,b[1]+1.2,b[2]+1.2),'KOYU',m,.5)
    for y in(-1,1): kab.res(ad,c+m@V((0,y*(b[1]/2),b[2]*.52)),m@V((0,y,0)),Z,b[0]*.52,b[0]*.52*.4,.4)
    for x in(-1,1): kab.res(ad,c+m@V((x*b[0]/2,0,b[2]*.55)),m@V((x,0,0)),Z,b[1]*.7,b[1]*.28,.4)
D0=353.7                                                    # atölye bölmesinin yüzü
# --- oturma köşesi: sandık, minder, battaniye, termos, kupa; duvarda takvim, çocuk resmi, fotoğraf, afiş
sandik((322,-178,0),(52,84,44),0,u='GRI');kab.yastik((320,-190,48),(46,44,9),'BEZ');kab.yastik((322,-146,50),(40,17,15),'MAVI');kab.don((306,-140,44),Z,[(0,0),(0,4.4),(.4,4.8),(20,4.8),(21,3.6),(21,4.),(27,3.8),(27.6,0)],'YESIL',16);kupa((338,-141,44))
kagit('TAKVIM',(D0,-122,160),(-1,0,0),25,30,egri=1);
kab.kutu((349,-172,199),(8,5,5),'KOYU');kab.boru([(346,-172,199),(338,-172,204),(330,-172,202)],.8,'CELIK',6);kab.don((330,-172,203),(-.25,0,-1),[(0,0),(0,2.4),(3,3),(9,7.4),(9,7)],'YESIL',14);sark((350,-170,198),(352,-104,232),6,.5,'SIYAH')      # okuma lambası
# --- ilk yardım, yangın tüpü, elektrik kutusu
kab.kutu((349,168,154),(9,34,26),'BEYAZ',None,1.4);kab.res('ILKYARDIM',(344.4,168,154),(-1,0,0),Z,15,15,.3);kab.sil((343,212,20),(343,212,62),7,'KIRMIZI',16,2.5);kab.sil((343,212,62),(343,212,69),2.2,'PIRINC',8);kab.boru([(343,212,67),(336,214,60),(335,215,42)],.9,'SIYAH',6);kab.kutu((350,212,44),(5,18,4),'KOYU')
for x,s in((-34,1),(-70,-1),(560,1),(1010,-1),(1116,1),(1590,1)):
    kab.kutu((x,s*(W-6),196),(24,12,32),'GRI',None,1.);kab.viz((x+8,s*(W-12),206),(0,-s,0),.7);kab.viz((x-8,s*(W-12),186),(0,-s,0),.7);[kab.sil((x+q,s*(W-8),212),(x+q,s*(W-8),244),1.1,'CELIK',8) for q in(-7,0,7)]

# --- tezgâh üstü (z 90): kupa, vardiya listesi, bez, bant, vidalar
kupa((-128,-226,90),'KIRMIZI');kab.yastik((-186,-229,91),(19,15,3.2),'BEZ',DZ(24));kab.don((-143,-240,90),Z,[(0,3.1),(0,5.2),(3.8,5.2),(3.8,3.1),(0,3.1)],'GRI',18);[kab.sil((-150+_r.uniform(-14,14),-214+_r.uniform(-6,6),90),(-150+_r.uniform(-14,14),-214+_r.uniform(-6,6),90.9),.6,'CELIK',6) for _ in range(0)]
for _ in range(9): x,y=-140+_r.uniform(-11,16),-212+_r.uniform(-5,5);kab.sil((x,y,90),(x,y,90.8),.62,'CELIK',6)
# --- sökük tavan paneli: kablolar aşağıda, not asılı
for q in range(7): x=-72+q*12;sark((x-30,-22+q*5,HH+3),(x+44+q*4,14-q*6,HH+4),14+_r.uniform(0,16),_r.uniform(.6,1.2),('SIYAH','TURUNCU','SIYAH','MAVI','SIYAH','KIRMIZI','SIYAH')[q])
sark((-10,-20,HH),(26,18,HH),34,.9,'SIYAH');kab.yn.append((V((8,0,262)),V((-1,0,0))));kab.res('NOT1',(8.4,0,262),(1,0,0),(0,-.1,1),13,13,.1)
# --- yerde: bantlanmış kablo yolu, hortum, kova, alet çantası, karton kutular
kab.boru([(-160,262,2),(-160,170,1),(-166,120,.9),(-163,40,.9),(-165,-60,.9),(-160,-130,1),(-164,-200,1.2),(-164,-262,30)],.95,'TURUNCU',7);[kab.res('BANT',(-164,y,1.9),Z,(0,1,0) if 0 else (1,.04*q,0),7,30,.1) for q,y in enumerate((104,-104))]
sandik((-28,158,0),(44,24,21),8,u='KIRMIZI');kab.boru([V((-28,158,21))+DZ(8)@V(q) for q in((-14,0,0),(-14,0,7),(14,0,7),(14,0,0))],1.1,'CELIK',7)
sandik((398,-196,0),(48,36,34),-6,'KARTON','AHSAP');sandik((396,-198,34),(44,34,30),9,'KARTON','AHSAP');sandik((1052,-150,0),(38,40,30),4,'KARTON','AHSAP')
halka((404,196,1.4),24,1.5,'MAVI',4);sark((428,200,2),(462,258,34),-2,1.5,'MAVI')
kab.don((1046,176,0),Z,[(0,0),(0,12),(.5,12.6),(27,15.5),(27,14.7),(9,13)],'GRI',18);kab.don((1046,176,9),Z,[(0,13),(.01,0)],'SIYAH',18);kab.sil((1040,190,14),(1058,262,150),1.1,'AHSAP',8);kab.boru([(1046+math.cos(t)*15.4,176,27+math.sin(t)*13) for t in[pi*i/9 for i in range(10)]],.45,'CELIK',5)
kagit('YAMA',(1000,W-.2,150),(0,-1,0),46,34,bant=False);kagit('NOT1',(812,-W+.2,166),(0,1,0),15,15,egri=-3)
D1=1086.3;kagit('NOT3',(D1,-128,156),(1,0,0),17,17,egri=3);sandik((1112,-186,0),(36,48,30),3,'KARTON','AHSAP')
kab.kutu((1120,196,34),(40,44,3),'AHSAP',None,.6);[kab.sil((1120+a*15,196+b*17,0),(1120+a*15,196+b*17,33),1.3,'CELIK',8) for a in(-1,1) for b in(-1,1)];kab.don((1118,190,35.5),Z,[(0,0),(0,8),(12,10),(12,9.2),(10,9)],'BAKIR',16);kab.don((1118,190,45.5),Z,[(0,9),(.01,0)],'TOPRAK',16);[kab.boru([(1118,190,45),(1118+math.cos(a)*5,190+math.sin(a)*5,56),(1118+math.cos(a)*13,190+math.sin(a)*13,60+_r.uniform(-4,6))],.7,'YESIL',5) for a in[2*pi*i/7 for i in range(7)]]
# --- duvar boyunca sarkan kablolar ve havalandırma ızgaraları
for k in range(3):
    for i in range(5):
        for s in(-1,1): x=720*k-340+i*132+_r.uniform(-10,10);sark((x,s*(W-10),246),(x+118,s*(W-10),246),_r.uniform(5,15),_r.uniform(.6,1.),_r.choice(('SIYAH','SIYAH','GRI','TURUNCU')));kab.kutu((x,s*(W-7),246),(3,9,5),'KOYU',None,.4)
for x,s in((-290,1),(300,-1),(690,-1),(870,-1),(1230,1)): kab.kutu((x,s*(W-1),26),(44,3,22),'KOYU',None,.6);kab.res('KANAT',(x,s*(W-2.6),26),(0,-s,0),Z,39,17,.2)
