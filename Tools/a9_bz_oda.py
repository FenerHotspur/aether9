# BENZİNCİNİN İÇİ (SERVICE, yeni harita, kasabanın 3. binası): yazıhane ve iki gözlü tamirhane; sahibin altı resminden (Florida/Benzinci/sahip) -> Florida/Benzinci/{T_BZ_Esya,T_BZ_Kabart}.png, parca.json, /tmp/t/bz.blend, bz_isik.json
#   python3 Tools/a9_bz_oda.py;  python3 Tools/a9_oda_pisir.py bz bak cikti.jpg gun "x,y,z,yaw,egim,mm|...";  python3 Tools/a9_oda_pisir.py bz pisir 40
# Eksen: metre, +Z yukarı, ön yüz -Y. Dış ölçü 16 x 14 m (gerçek bina izi, USGS 1976; benzinci olduğu kurgudur). Yazıhane x -7,8..-1,8, y -6,8..-1,8; tamirhane x -1,6..7,8, y -6,8..6,8.
import os
s_=open('/home/claude/aether9/Tools/a9_so_oda.py',encoding='utf-8').read();b_=open('/home/claude/aether9/Tools/a9_bk_oda.py',encoding='utf-8').read();i=s_.index('RM={k:cv2');j=s_.index("FB='/root");k=s_.index('# ---- duvar: 40 x 20')
exec(s_[:i].replace('Florida/SirenOda/','Florida/Benzinci/').replace('Florida/Siren/sahip/','Florida/Benzinci/sahip/').replace('HX,HY,ZT=1.9,1.6,2.55','HX,HY,ZT=8.,7.,3.7'));KB_=R0+'Kaynak_Varliklar/Florida/Bakkal/sahip/'
RM=dict(pompa=cv2.imread(KS+'02_pompalar.jpg').astype('f'),yaz=cv2.imread(KS+'04_yazihane.jpg').astype('f'),beton=cv2.imread(KS+'05_beton_yagli.jpg').astype('f'),hava=cv2.imread(KS+'06_lastik_hava_kova.jpg').astype('f'),mese=cv2.imread(KB_+'01_zemin_mese.jpg').astype('f'),demir=cv2.imread(KB_+'08_demirbas.jpg').astype('f'))
exec(s_[j:k]);exec(b_[b_.index('def sil(r'):b_.index('# ---- büyük yüzeyler')]);exec(b_[b_.index('def foto('):b_.index("B2=(1200,675)")]);B2=(1200,675)
# ---- büyük yüzeyler
w=1020;yy,xx=np.mgrid[0:w,0:w];c=((xx*8//w+yy*8//w)%2)[...,None];m1,m2=gr(w,w,26),gr(w,w,5);dm=np.where(c>0,duz((206,190,156),w,w)*(1+.07*m1+.05*m2)[...,None],duz((40,40,42),w,w)*(1+.22*np.clip(m1,-1,3)*.6+.10*m2)[...,None]);kr=np.minimum((xx%(w/8)),(yy%(w/8)));iz_=sm(.6,1.6,gr(w,w,60))[...,None];dm=dm*(1-.25*(kr<1.6)[...,None])*(1-.16*iz_)+duz((120,104,84),w,w)*.10*iz_;koy('dama',2,2,dm,96+40*iz_[...,0],-.5*(kr<2),2.4)
t=isiksiz(cv2.resize(RM['beton'],(w,w),interpolation=cv2.INTER_AREA),200);koy('beton',1026,2,t*np.float32((.80,.83,.84)),170-40*sm(8,40,150-t.mean(2)),ayr(t,.7,6)*5.,2.4)
bh,bw=w//10,w//5;kay=((yy//bh)%2)*(bw//2);dx=np.minimum((xx+kay)%bw,bw-1-(xx+kay)%bw);dy=np.minimum(yy%bh,bh-1-yy%bh);dr=np.minimum(dx,dy).astype('f');h_=-3.*(1-sm(1,5,dr));koy('blok',2050,2,duz((214,214,204),w,w)*(1+.028*gr(w,w,90)+.02*gr(w,w,2.)-.14*(1-sm(0,4,dr)))[...,None],150,h_+.25*gr(w,w,1.6),2.)
t=cv2.rotate(cv2.resize(RM['mese'],(600,1020),interpolation=cv2.INTER_AREA),cv2.ROTATE_90_CLOCKWISE);t=isiksiz(t,90);xk=np.arange(1020)%(1020/14);t=t*np.float32((.42,.52,.66))*(1-.55*(xk<3)[None,:,None]);koy('ahsap',3074,2,t,104,-1.*(xk<4)[None,:]*np.ones((600,1),'f')*2.,1.9)
yy,xx=np.mgrid[0:510,0:1020];le=sm(.9,2.2,gr(510,1020,60));koy('siva',3074,606,duz((206,210,188),510,1020)*(1+.022*gr(510,1020,80)+.012*gr(510,1020,1.5))[...,None]*(1-.10*le[...,None]*np.float32((1.3,1.,.8))),185,.35*gr(510,1020,2.5),2.)
yy,xx=np.mgrid[0:510,0:510];d=np.minimum(xx%255,yy%255);nk=(gr(510,510,1.1)>1.75)*(d>8);koy('tavan',2,1026,duz((214,210,194),510,510)*(1+.02*gr(510,510,50)-.42*nk-.35*(d<2)+.05*((d>=2)&(d<6)))[...,None],215,-2.*(d<4)-nk*1.2,1.2)
o9=np.abs(((xx/510*8)%1)-.5)*2;pr=sm(.25,.55,o9);koy('sac',516,1026,duz((196,196,186),510,510)*(1-.10*(1-pr)+.03*gr(510,510,40))[...,None],140,pr*30.,1.6)
yy,xx=np.mgrid[0:250,0:1000];rb=(np.minimum((yy%50),49-(yy%50))/25.);pas=sm(1.5,2.6,gr(250,1000,8)+.8*sm(200,250,yy));pn=duz((128,190,184),250,1000)*(1+.03*gr(250,1000,50)-.10*(rb<.12)+.03*(rb>.7))[...,None];koy('panel',1030,1026,pn*(1-pas[...,None])+duz((110,70,44),250,1000)*pas[...,None],128+60*pas,sm(.05,.5,rb)*7.,3.7)
m1,m2=gr(260,1000,30),gr(260,1000,5);dm_=np.abs(cv2.GaussianBlur(rg.normal(0,1,(260,1000)).astype('f'),(0,0),14));dm_/=dm_.std();koy('mermer',1030,1290,duz((222,206,172),260,1000)*(1+.03*m1+.02*m2-.10*(dm_<.10))[...,None],72)
def hrt():      # kasabanın kendi haritası: arazinin ölçülmüş yüksekliğinden ve 1976 paftasının yollarından çizilir
    H=(np.fromfile(R0+'Kaynak_Varliklar/Florida/arazi_3km_rampa.r16','<u2').reshape(3025,3025).astype('f')-32768)*15/12800;h=cv2.resize(H[300:2700],(1000,794),interpolation=cv2.INTER_AREA);c=np.where((h<.15)[...,None],duz((168,204,214),794,1000),duz((238,230,204),794,1000));g=np.gradient(h)[1];c=c*(1+np.clip(g*.8,-.12,.12))[...,None];c=np.where(((h>.15)&(h<.7))[...,None],c*np.float32((.86,.98,.90)),c);c=np.ascontiguousarray(np.clip(c,0,255).astype('uint8'))
    Y9=json.load(open(R0+'Kaynak_Varliklar/Florida/yollar_3km.json'));Y9=Y9['yollar'] if isinstance(Y9,dict) else Y9
    for ad,s,p in Y9:
        p=np.array(p,float)-(700,1500);u=np.stack([(p[:,0]+1150)/3025*1000,(p[:,1]+1400)/2400*794],1);cv2.polylines(c,[np.int32(u*8)],False,(60,50,170) if s=='ana' else (90,90,90),5 if s=='ana' else 2,cv2.LINE_AA,3)
    m=Image.fromarray(c[:,:,::-1]);d=ImageDraw.Draw(m);f=lambda X,Y_:((X+1150)/3025*1000,(Y_+1400)/2400*794)
    for X,Y_,s in((57,89,'DINER'),(120,77,"ORTEGA'S"),(11,8,'YOU ARE HERE'),(600,440,'SCHOOL')): x,y=f(X,Y_);d.ellipse([x-5,y-5,x+5,y+5],fill=(170,40,34));d.text((x+9,y),s,font=fo(22),fill=(40,40,44),anchor='lm')
    x,y=f(1020,-900);d.text((x-10,y),'(they do not print this part)',font=fo(28,FC),fill=(40,60,130),anchor='rm');d.rectangle([20,730,380,780],fill=(240,234,214),outline=(60,60,60));d.text((200,755),'CAPE HALCYON  AND COAST ROADS',font=fo(28),fill=(150,40,34),anchor='mm');return np.asarray(m)[:,:,::-1].astype('f')
koy('harita',3074,1120,cv2.resize(hrt(),(700,556),interpolation=cv2.INTER_AREA),165)
def tkv(d):      # takvim: deniz ve gökle, resim kendi çizimimiz
    [d.line([0,y,300,y],fill=(int(120+.5*y),int(170+.25*y),int(214-.1*y))) for y in range(170)];[d.line([0,170+y,300,170+y],fill=(40+y//2,104+y//2,120+y//2)) for y in range(70)];d.ellipse([200,40,240,80],fill=(250,226,170));d.polygon([(60,186),(130,186),(120,200),(70,200)],fill=(236,232,220));d.polygon([(94,96),(94,182),(136,182)],fill=(244,240,228));d.text((150,262),'JULY',font=fo(38),fill=(170,40,34),anchor='mm')
    for i in range(31): x,y=30+40*((i+2)%7),296+25*((i+2)//7);d.text((x,y),str(i+1),font=fo(22),fill=(30,30,34),anchor='mm');d.ellipse([x-13,y-13,x+13,y+13],outline=(40,60,150),width=2) if i+1==16 else None
koy('takvim',3780,1120,ciz(300,430,(240,236,222),tkv),190)
# ---- yağ tenekeleri: altı kurgu marka; yazılar bizim
TN=(('PELICAN','MOTOR OIL',(34,66,120),(236,228,204)),('TIDE LINE','HEAVY DUTY',(170,40,34),(240,226,180)),('HALCYON','SAE 30',(230,170,50),(150,34,30)),('SAW PALM','MOTOR OIL',(40,96,66),(236,228,200)),('NIGHT SHIFT','SAE 40',(36,36,44),(236,196,90)),('OLD FAITHFUL','IT BURNS TOO',(224,220,206),(40,60,120)))
for i,(a,b,c1,c2) in enumerate(TN):
    def et(d,a=a,b=b,c1=c1,c2=c2): d.rectangle([0,0,400,34],fill=c2);d.rectangle([0,226,400,260],fill=c2);d.ellipse([90,40,310,220],fill=c2);d.text((200,112),a,font=fo(56 if len(a)<9 else 40),fill=c1,anchor='mm');d.text((200,160),b,font=fo(28),fill=c1,anchor='mm');d.text((200,243),'ONE U.S. QUART',font=fo(22),fill=c1,anchor='mm')
    koy('yag%d'%i,2+406*i,2262,ciz(400,260,c1,et)*(1+.03*gr(260,400,20))[...,None],96)
def alet(d):      # alet panosu: her aletin yeri boyayla çizili; bir yer boş ve notlu
    [d.ellipse([x-1,y-1,x+1,y+1],fill=(70,60,46)) for x in range(20,1000,25) for y in range(20,500,25)]
    for x in range(8): d.rounded_rectangle([60+58*x,70,76+58*x,70+120+12*x],6,outline=(170,40,34),width=3)
    d.arc([600,60,760,220],200,340,fill=(170,40,34),width=4);d.rectangle([820,60,900,260],outline=(170,40,34),width=4);d.text((860,300),'Where is it, Ray?',font=fo(38,FC),fill=(30,40,110),anchor='mm')
koy('delik',2,2540,ciz(1000,500,(178,146,100),alet)*(1+.03*gr(500,1000,40))[...,None],200)
def rk(d): [d.text((40,30+60*i),str(i),font=fo(62),fill=(240,238,228),anchor='mm') for i in range(10)]
koy('rakam',1010,2540,ciz(80,600,(24,24,26),rk),120);foto('yazarkasa',1100,2540,640,400,'demir',85,385,520,642,B2,66)
def df(d):
    d.text((250,34),'CREDIT',font=fo(44),fill=(150,40,34),anchor='mm')
    for i,(a,b) in enumerate((('J. Reed, 10 gal.','3.39'),('Pad crew bus','on the Pad'),('Lady with goat','goat paid'),('Preacher, tires','has faith'),('Ray (me)','no'))): y=88+44*i;d.line([20,y+20,480,y+20],fill=(178,190,200),width=1);d.text((24,y),a,font=fo(38,FC),fill=(34,50,112),anchor='lm');d.text((480,y),b,font=fo(38,FC),fill=(34,50,112),anchor='rm')
koy('defter',1744,2540,ciz(500,330,(240,236,216),df),200)
def yz(ad,x,y,w_,h_,zem,s,b,r,p=150,f=FB): koy(ad,x,y,ciz(w_,h_,zem,lambda d:d.text((w_/2,h_/2),s,font=fo(b,f),fill=r,anchor='mm'))*(1+.02*gr(h_,w_,30))[...,None],p)
yz('y_wc',2250,2540,400,80,(40,44,48),'REST ROOM. ASK FOR KEY',44,(232,228,214));yz('y_lift',2250,2624,400,80,(226,184,70),'STAND CLEAR OF LIFT',46,(30,30,32));yz('y_sigara',2250,2708,400,80,(236,230,214),'NO SMOKING. WE MEAN IT',42,(170,40,34));yz('y_kredi',2250,2792,400,80,(236,230,214),'CASH IS BEST. GOATS CONSIDERED',34,(40,44,48))
def kd(d):      # telefon kadranı
    d.ellipse([4,4,252,252],fill=(200,200,196));d.ellipse([70,70,186,186],fill=(236,232,216));d.text((128,128),'27',font=fo(50),fill=(30,30,32),anchor='mm')
    for i in range(10): a=math.radians(-60-30*i);x,y=128+92*math.cos(a),128+92*math.sin(a);d.ellipse([x-17,y-17,x+17,y+17],fill=(26,26,28))
koy('kadran',2656,2540,ciz(256,256,(24,24,26),kd),90)
tr=cv2.resize(np.kron(np.array([[1,0,1,1,0,1],[1,1,0,1,1,0]],'f'),np.ones((12,14),'f')),(252,252),interpolation=cv2.INTER_LINEAR);koy('dis',2916,2540,duz((34,34,35),252,252)*(1-.55*(1-tr))[...,None],200,tr*6.,.20)
exec(b_[b_.index('def k_(ad'):b_.index('for i,(ad,c,p,yn) in')])
for i,(ad,c,p,yn) in enumerate((('celik',(172,174,172),62,1),('krom',(214,214,212),59,0),('siyah',(22,22,23),90,0),('beyaz',(226,226,216),110,0),('krem',(222,208,172),104,0),('turkuaz',(112,178,172),110,0),('mercan',(204,82,66),92,0),('kirmizi',(158,34,28),100,0),('mavi',(66,106,146),120,0),('lastik',(28,28,29),200,0),('isik',(244,248,240),20,0),('kagit',(236,230,212),205,0),('mantar',(170,122,76),225,0),('pirinc',(170,134,74),64,1),('sari',(214,160,40),120,0),('supurge',(40,36,34),130,0),
    ('mese',(150,104,62),130,1),('kir',(60,56,50),190,0),('galvaniz',(150,156,158),66,0),('kutu',(172,134,92),205,0),('dograma',(206,204,190),140,0),('yag',(30,24,20),40,0),('sise',(60,90,70),60,0),('bez',(150,60,50),225,0),('kursun',(96,98,96),130,1),('camkoyu',(30,34,34),52,0),('ray',(120,124,122),64,1),('kalem',(210,150,50),130,0),('gri',(120,124,122),120,0))): k_(ad,i,c,p,yn)
cv2.imwrite(K+'T_BZ_Esya.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]);cv2.imwrite(K+'T_BZ_Kabart.png',KB[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,4])
j=s_.index('# ================ biçimler');k=s_.index('# ---- kabuk');exec(s_[j:k]);exec(b_[b_.index('def resim_tor('):b_.index('def konserve(')]);exec(b_[b_.index('def cevir('):b_.index('# ---- kabuk: lambri')])
r5=np.random.default_rng(76);ISIK=[]
def duv(o,u,L,z0,z1,ad,b,D_=(),bz=None):      # karolu duvar; u yönünde soldan sağa, yüzü sağ elin tersine (içeri) bakar
    o=np.array((*o,0.));u=np.array((*u,0.));bz=bz or b*Y[ad][3]/Y[ad][2];XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(b,L,b)});ZK=sorted({z0,z1,*[v for d in D_ for v in d[2:] if z0<v<z1],*[v for v in np.arange(0,z1,bz) if v>z0]})
    for a,c in zip(XK,XK[1:]):
        for e,g in zip(ZK,ZK[1:]):
            if c-a<1e-4 or any(d[0]<(a+c)/2<d[1] and d[2]<(e+g)/2<d[3] for d in D_): continue
            k=math.floor((a+c)/2/b);m=math.floor((e+g)/2/bz);f=lambda x,z:bol(ad,(x-k*b)/b,1-(z-m*bz)/bz);q([o+u*x+np.array((0,0,z)) for x,z in((a,e),(c,e),(c,g),(a,g))],[f(x,z) for x,z in((a,e),(c,e),(c,g),(a,g))])
def dos(ad,x0,x1,y0,y1,z,ters,b):
    for i in range(int(math.ceil((x1-x0)/b-1e-6))):
        for j in range(int(math.ceil((y1-y0)/b-1e-6))): a,c=x0+i*b,y0+j*b;a1,c1=min(x1,a+b),min(y1,c+b);P=[(a,c,z),(a1,c,z),(a1,c1,z),(a,c1,z)];uv=[bol(ad,(p[0]-a)/b,1-(p[1]-c)/b) for p in P];q(P[::-1] if ters else P,uv[::-1] if ters else uv)
# ================ yazıhane
OX0,OX1,OY0,OY1,OZ=-7.8,-1.8,-6.8,-1.8,2.80;WZ0,WZ1=.62,2.46;KA=(-3.15,-2.15);PV=(-7.25,-3.65);PS=(-6.25,-3.35);GK=(-3.95,-3.02);KH=2.12
dos('dama',OX0,OX1,OY0,OY1,0.,False,2.4);dos('tavan',OX0,OX1,OY0,OY1,OZ,True,1.2)
for z0,z1,ad,b in((0.,.95,'ahsap',1.9),(.95,OZ,'siva',2.)):
    kw=dict(bz=.95 if ad=='ahsap' else 1.);duv((OX0,OY1),(1,0),OX1-OX0,z0,z1,ad,b,**kw);duv((OX1,OY1),(0,-1),OY1-OY0,z0,z1,ad,b,[(OY1-GK[1],OY1-GK[0],0.,KH)],**kw)
    duv((OX1,OY0),(-1,0),OX1-OX0,z0,z1,ad,b,[(OX1-PV[1],OX1-PV[0],WZ0,WZ1),(OX1-KA[1],OX1-KA[0],0.,KH)],**kw);duv((OX0,OY0),(0,1),OY1-OY0,z0,z1,ad,b,[(PS[0]-OY0,PS[1]-OY0,WZ0,WZ1)],**kw)
for x,y,sx,sy in((-4.8,OY1-.01,6.,.02),(OX0+.01,-4.3,.02,5.),(-5.5,OY0+.01,4.6,.02),(OX1-.01,-2.4,.02,1.2),(OX1-.01,-5.4,.02,2.8)):
    ku((x,y,.06),(sx,sy,.12),'supurge',olc=1.);ku((x,y,OZ-.03),(sx+.01,sy+.02,.06),'dograma',olc=1.)
    if abs(y-OY0)>.1 and sx<.1 and x<-7: [ku((x,yy_,.96),(.035,l_,.04),'mese',olc=1.) for yy_,l_ in((-6.53,.54),(-2.57,1.54))]
    elif abs(y-OY0)>.1: ku((x,y,.96),(max(sx,.035),max(sy,.035),.04),'mese',olc=1.)
def pen(p0,p1,yan):      # alüminyum çerçeveli vitrin: iki dikme, cam ortada
    a,c=p0,p1;L=c-a;f=(lambda u,w:(OX0-.05+w,u)) if yan else (lambda u,w:(u,OY0-.05+w));bx=lambda u,z,du,dz,dw=.10,ad='celik':ku((*f(u,0),z),((dw,du,dz) if yan else (du,dw,dz)),ad,olc=1.)
    for u in(a,a+L*.44,a+L*.78 if not yan else c,c): bx(u,(WZ0+WZ1)/2,.055,WZ1-WZ0+.05)
    for z in(WZ0,WZ1): bx((a+c)/2,z,L+.05,.055)
    ku((*f((a+c)/2,.12),WZ0-.02),((.18,L+.16,.035) if yan else (L+.16,.18,.035)),'dograma',olc=1.);P=[(*f(a,-.01),WZ0),(*f(c,-.01),WZ0),(*f(c,-.01),WZ1),(*f(a,-.01),WZ1)];cam(P[::-1] if yan else P)
pen(*PV,False);pen(*PS,True)
for x in KA: ku((x,OY0-.05,KH/2),(.07,.16,KH+.04),'celik',olc=1.)
ku((sum(KA)/2,OY0-.05,KH+.02),(1.07,.16,.07),'celik',olc=1.);cam([(KA[0],OY0-.05,KH+.06),(KA[1],OY0-.05,KH+.06),(KA[1],OY0-.05,WZ1),(KA[0],OY0-.05,WZ1)]) if False else None
for y in GK: ku((OX1+.10,y,KH/2),(.26,.09,KH+.04),'dograma',olc=1.)
ku((OX1+.10,sum(GK)/2,KH+.03),(.26,1.02,.09),'dograma',olc=1.);yer(lambda:(ku((.44,0,1.04),(.88,.04,2.04),'gri',olc=1.),tor((.80,-.02,1.0),(0,-1,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'pirinc',12),tor((.80,.02,1.0),(0,1,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'pirinc',12)),OX1+.26,GK[1]+.02,0.,math.radians(62))
for x in(-6.2,-3.4): ku((x,-4.4,OZ-.035),(1.24,.30,.07),'beyaz',olc=1.);[ku((x,-4.4+s*.07,OZ-.085),(1.18,.032,.032),'isik',pah=.01,olc=1.) for s in(-1,1)];ISIK.append((x,-4.4,OZ-.16,1.))
# tezgâh: yuvarlak köşeli, emaye gövde, üç yivli çelik kenar; ortası diz boşluğu
CX0,CX1,CY0,CY1,CH=-6.35,-3.75,-4.15,-3.40,.98
def kose(x0,x1,y0,y1,r,n=6): return [(cx+r*math.cos(a),cy+r*math.sin(a)) for cx,cy,a0 in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)) for a in np.radians(np.linspace(a0,a0+90,n))]
def prizma(P,z0,z1,ad,ust=None,olc=1.): 
    s=0.
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]): l=math.hypot(x1-x0,y1-y0);u0=(s%olc)/olc;q([(x0,y0,z0),(x1,y1,z0),(x1,y1,z1),(x0,y0,z1)],[bol(ad,u0,1),bol(ad,min(1,u0+l/olc),1),bol(ad,min(1,u0+l/olc),0),bol(ad,u0,0)]);s+=l
    X=[p[0] for p in P];Y_=[p[1] for p in P];q([(*p,z1) for p in P],[bol(ust or ad,(p[0]-min(X))/(max(X)-min(X)),1-(p[1]-min(Y_))/(max(Y_)-min(Y_))) for p in P])
prizma(kose(CX0+.06,CX1-.06,CY0+.06,CY1-.06,.16),0.,CH-.06,'krem');prizma(kose(CX0,CX1,CY0,CY1,.20,8),CH-.055,CH,'krom','mermer');[prizma(kose(CX0-.006,CX1+.006,CY0-.006,CY1+.006,.206,8),CH-.050+.016*i,CH-.042+.016*i,'krom') for i in range(3)]
for i,x in enumerate((-5.75,-4.35)):      # arkada (satıcının yanı) çekmece ve dolap yüzleri
    ku((x,CY1-.055,.80),(.86,.02,.20),'krem',pah=.006,olc=1.);ku((x,CY1-.055,.38),(.86,.02,.54),'krem',pah=.006,olc=1.);boru([(x-.08,CY1-.04,.80),(x-.07,CY1-.015,.80),(x+.07,CY1-.015,.80),(x+.08,CY1-.04,.80)],.007,'krom',7);boru([(x+.34,CY1-.04,.52),(x+.34,CY1-.015,.51),(x+.34,CY1-.015,.40),(x+.34,CY1-.04,.39)],.007,'krom',7)
def tz(fn,x,y,a=0.): yer(fn,x,y,CH,a)
exec(b_[b_.index('def yk():'):b_.index('ta(yk,-.75)')].replace("'ceviz'","'krem'"));i=b_.index('def cek_():');exec(b_[i:b_.index("Y['bakir_']")]);Y['bakir_']=Y['pirinc'];Y['yesil']=Y['sise']
tz(yk,-4.55,-3.80,math.pi);par('Kasa','Cekmece',(-4.55,-3.80+.186,CH+.045),(0,1,0),.22,lambda:tz(cek_,-4.55,-3.80,math.pi))
def tel():      # masa telefonu
    P=[(-.11,0.),(-.11,.035),(-.03,.095),(.07,.105),(.11,.06),(.11,0.)]
    for s in(-1,1): q([(s*.10,y,z) for y,z in(P if s>0 else P[::-1])],[bol('siyah',.5+2*y,1-4*z) for y,z in(P if s>0 else P[::-1])])
    for (y0,z0),(y1,z1) in zip(P,P[1:]): q([(-.10,y0,z0),(.10,y0,z0),(.10,y1,z1),(-.10,y1,z1)],[bol('siyah',*t) for t in T4])
    n=np.array((0,-.06,.08));n=n/np.linalg.norm(n);disk(np.array((0,-.068,.066))+n*.004,n,.043,'kadran',28,(0,.08,.06));[boru([(s*.045,.045,.10),(s*.045,.045,.135)],.010,'siyah',7) for s in(-1,1)]
def ahz(): boru([(-.095,.045,.132),(-.085,.045,.150),(-.03,.045,.162),(.03,.045,.162),(.085,.045,.150),(.095,.045,.132)],.016,'siyah',9);[tor((s*.095,.045,.150),(s*.25,0,-1),[(0,.0),(.001,.024),(.028,.031),(.040,.030),(.041,0)],'siyah',14) for s in(-1,1)]
TX,TY=-6.02,-3.66;tz(tel,TX,TY,math.pi);par('Telefon','Telefon',(TX,TY,CH+.15),(0,0,1),0,lambda:tz(ahz,TX,TY,math.pi));boru([(TX+.10,TY-.03,CH+.03),(TX+.20,TY-.07,CH+.006),(TX+.26,TY+.02,CH+.006),(TX+.20,TY+.26,CH+.006)],.004,'siyah',5)
ku((-5.35,-3.98,CH+.006),(.30,.21,.011),'supurge');res('defter',(-5.35,-3.98,CH+.0125),(1,0,0),(0,1,0),.28,.185);tor((-5.05,-3.62,CH),(0,0,1),[(0,0),(.001,.036),(.095,.036),(.096,.032),(.01,.030),(.011,0)],'sise',14);[boru([(-5.05+.012*math.cos(i),-3.62+.012*math.sin(i),CH+.012),(-5.05+.034*math.cos(i*2.1),-3.62+.034*math.sin(i*2.1),CH+.185+.006*i)],.0036,'kalem',6) for i in range(6)]
# yağ rafı: dört göz, köşebent ayaklı; yan pencerenin önünde, +x'e bakar
def raf_():
    [ku((s*.46,t*.13,.72),(.030,.030,1.44),'kursun',olc=1.) for s in(-1,1) for t in(-1,1)]
    for k,z in enumerate((.20,.55,.90,1.25)):
        ku((0,0,z),(.94,.29,.018),'kursun',olc=1.);[ku((0,t*.145,z+.03),(.94,.006,.05),'kursun',olc=1.) for t in(-1,1)]
        for i in range(8):
            for s in range(2):
                if r5.random()<.93: resim_tor(-.40+.114*i,-.065+.122*s,z+.010,'yag%d'%((i//2+k*2+s)%6),[(0.,.355),(.02,.365),(.98,.365),(1.,.355)],.142,r5.normal(0,.12),12,'celik')
cevir(raf_,OX0+.30,-5.15,math.pi/2)
# arka duvar: harita panosu, anahtarlar, takvim, vantilatör rafı
W=OY1;ku((-6.75,W-.012,1.78),(1.52,.03,1.10),'mese',olc=1.);ku((-6.75,W-.020,1.78),(1.44,.03,1.02),'mantar',olc=.6);res('harita',(-6.72,W-.0365,1.79),(1,0,0),(0,0,1),1.16,.92);[tor((-6.72+sx*.56,W-.036,1.79+sz*.44),(0,-1,0),[(0,.006),(.006,.008),(.009,0)],'kirmizi',8) for sx in(-1,1) for sz in(-1,1)]
ku((-5.42,W-.012,1.72),(.56,.022,.72),'gri',olc=.8)
for i in range(5):
    for j in range(3):
        x,z=-5.62+.10*i,1.98-.22*j;ku((x,W-.026,z),(.055,.004,.022),'beyaz',pah=0.);boru([(x,W-.024,z-.02),(x,W-.040,z-.024),(x,W-.040,z-.014)],.002,'krom',5)
        if (i,j)!=(3,2): a_=r5.normal(0,.10);n=len(V);tor((0,0,-.022),(0,-1,0),[(0,.006),(.0005,.013),(.003,.013),(.0035,.006),(0,.006)],'pirinc',12);ku((0,-.0015,-.052),(.006,.002,.036),'pirinc',pah=0.);ku((.004,-.0015,-.062),(.008,.002,.010),'pirinc',pah=0.);M_=don(a_,1);V[n:]=[tuple(M_@np.array(p)+np.array((x,W-.038,z-.012))) for p in V[n:]]
res('takvim',(-4.72,W-.004,1.72),(1,0,0),(0,0,1),.36,.516);res('y_kredi',(-5.42,W-.004,2.24),(1,0,0),(0,0,1),.62,.124)
FX_,FZ_=-3.55,1.62;ku((FX_,W-.13,FZ_),(.36,.26,.02),'mese');[boru([(FX_+s*.12,W,FZ_-.16),(FX_+s*.12,W-.20,FZ_-.012)],.007,'siyah',6) for s in(-1,1)];tor((FX_,W-.13,FZ_+.01),(0,0,1),[(0,.085),(.012,.085),(.03,.05),(.06,.018),(.16,.016),(.161,0)],'turkuaz',18);tor((FX_,W-.09,FZ_+.24),(0,-1,0),[(0,0),(.001,.045),(.06,.055),(.10,.045),(.115,.012),(.13,.012)],'turkuaz',16)
for r_ in(.055,.10,.145,.172): boru([(FX_+r_*math.cos(a),W-.24-.02*(1-(r_/.172)**2),FZ_+.24+r_*math.sin(a)) for a in np.linspace(0,2*math.pi,25)],.0022,'krom',5,False)
[boru([(FX_+.02*math.cos(a),W-.262,FZ_+.24+.02*math.sin(a)),(FX_+.172*math.cos(a),W-.24,FZ_+.24+.172*math.sin(a)),(FX_+.160*math.cos(a),W-.13,FZ_+.24+.160*math.sin(a))],.0018,'krom',4,False) for a in np.linspace(0,2*math.pi,17)[:-1]]
par('Pervane','Pervane',(FX_,W-.215,FZ_+.24),(0,-1,0),0,lambda:([ku(np.array((FX_,W-.215,FZ_+.24))+don(a,1)@np.array((.082,0,0)),(.135,.004,.085),'celik',don(a,1)@don(.42,0)) for a in np.linspace(0,2*math.pi,5)[:-1]],tor((FX_,W-.205,FZ_+.24),(0,-1,0),[(0,.018),(.02,.018),(.03,0)],'krom',10)))
# arka sol: tuvaletin kapısı; ön sağda küçük masa ve sandalye yok, yer paspası
ku((-2.55,W-.012,1.05),(.88,.03,2.10),'gri',olc=1.);[ku((-2.55+s*.48,W-.02,1.07),(.09,.05,2.16),'dograma',olc=1.) for s in(-1,1)];ku((-2.55,W-.02,2.17),(1.05,.05,.09),'dograma',olc=1.);res('y_wc',(-2.55,W-.0285,1.62),(1,0,0),(0,0,1),.42,.084);tor((-2.20,W-.027,1.0),(0,-1,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'pirinc',12)
ku((-2.65,OY0+.55,.007),(1.0,.70,.014),'lastik',pah=.004,olc=1.)
def sal(ad,x,y,z,n,oda):      # duvar anahtarı: çelik plaka, beyaz kol
    n=np.array(n,float);t=np.array((-n[1],n[0],0));o=np.array((x,y,z));s_x=lambda a,b_,c_:tuple(np.abs(t)*a+np.abs(n)*b_+np.array((0,0,c_)));ku(o+n*.004,s_x(.075,.008,.12),'celik');par(ad,'Lamba',o+n*.010,-t,30,lambda:ku(o+n*.016,s_x(.011,.022,.024),'beyaz'),oda=oda)
sal('LmbSalon',OX1-.0,-4.25,1.28,(-1,0,0),0)
# ================ tamirhane
GX0,GX1,GY0,GY1,GZ=-1.6,7.8,-6.8,6.8,3.7;GD=((-.80,2.90),(3.50,7.20));DZ=3.05;AP=((-.2,1.6),(3.4,5.2));YP=((-3.8,-2.0),(2.6,4.4));PZ=(2.0,2.9)
dos('beton',GX0,GX1,GY0,GY1,0.,False,2.4);dos('sac',GX0,GX1,GY0,GY1,GZ,True,1.6)
duv((GX0,GY1),(1,0),GX1-GX0,0.,GZ,'blok',2.,[(a-GX0,b-GX0,*PZ) for a,b in AP]);duv((GX1,GY1),(0,-1),GY1-GY0,0.,GZ,'blok',2.,[(GY1-b,GY1-a,*PZ) for a,b in YP]);duv((GX1,GY0),(-1,0),GX1-GX0,0.,GZ,'blok',2.,[(GX1-b,GX1-a,0.,DZ) for a,b in GD]);duv((GX0,GY0),(0,1),GY1-GY0,0.,GZ,'blok',2.,[(GK[0]-GY0,GK[1]-GY0,0.,KH)])
for (a,b),yan in [(p,0) for p in AP]+[(p,1) for p in YP]:
    f=(lambda u,w:(GX1+.06-w,u)) if yan else (lambda u,w:(u,GY1+.06-w));bx=lambda u,z,du,dz,dw=.06:ku((*f(u,0),z),((dw,du,dz) if yan else (du,dw,dz)),'dograma',olc=1.);[bx(u,sum(PZ)/2,.05,.95) for u in np.linspace(a,b,4)];[bx((a+b)/2,z,b-a+.05,.05) for z in(PZ[0],sum(PZ)/2,PZ[1])];ku((*f((a+b)/2,.02),PZ[0]-.05),((.24,b-a+.1,.06) if yan else (b-a+.1,.24,.06)),'beton',olc=1.);P=[(*f(a,-.01),PZ[0]),(*f(b,-.01),PZ[0]),(*f(b,-.01),PZ[1]),(*f(a,-.01),PZ[1])];cam(P if yan else P[::-1])
for x,y in((1.05,-3.4),(5.35,-3.4),(1.05,2.6),(5.35,2.6)): ku((x,y,GZ-.12),(.34,2.46,.07),'beyaz',olc=1.);[ku((x+s*.08,y,GZ-.17),(.036,2.40,.036),'isik',pah=.01,olc=1.) for s in(-1,1)];[boru([(x,y+s*.9,GZ),(x,y+s*.9,GZ-.10)],.006,'siyah',5) for s in(-1,1)];ISIK.append((x,y,GZ-.26,1.6))
sal('LmbGaraj',GX0,-2.70,1.28,(1,0,0),1)
# kepenkler: beşer kanat, iki yandaki rayda yukarı kayıp tavana yatar (A9Station aynı rayı hesaplar)
KN=5;KY=GY0+.10;KH_=DZ/KN
for g_,(a,b) in enumerate(GD):
    xm=(a+b)/2;L_=b-a+.10
    for s,x in((-1,a-.09),(1,b+.09)): boru([(x,KY+.02,.02),(x,KY+.02,DZ-.02),*yay((x,KY+.02,DZ),(x,KY+.02,DZ+.30),(x,KY+.32,DZ+.30),6)[1:],(x,KY+3.2,DZ+.30)],.022,'ray',6);[boru([(x,KY+1.3*k,DZ+.30),(x,KY+1.3*k,GZ)],.008,'siyah',5) for k in(1,2)]
    boru([(a-.1,KY+.10,DZ+.42),(b+.1,KY+.10,DZ+.42)],.020,'ray',8);boru([(xm-.9,KY+.10,DZ+.42),(xm+.9,KY+.10,DZ+.42)],.052,'siyah',12)      # burulma yayı
    for k in range(KN):
        z0=k*KH_
        def kn(k=k,z0=z0,xm=xm,L_=L_):
            ku((xm,KY,z0+KH_/2),(L_,.045,KH_-.008),'panel',yuz={'-y':'panel','+y':'panel'},pah=.004,olc=L_);[ku((xm+s*(L_/2-.06),KY+.03,z0+KH_/2),(.05,.02,KH_-.02),'galvaniz',olc=1.) for s in(-1,0,1)];[tor((xm+s*(L_/2-.02),KY+.02,z0+KH_-.02),(s,0,0),[(0,.022),(.03,.022),(.031,0)],'siyah',10) for s in(-1,1)]
            if k==1: [ku((xm,KY+s*.04,z0+.10),(.16,.03,.03),'krom') for s in(-1,1)]
            if k==0: ku((xm,KY,.012),(L_,.05,.03),'lastik',olc=1.)
        par('Kp%d_%d'%(g_,k),'Panel',(xm,KY,z0+KH_/2),(1,0,0),k*KH_,kn)
# tek direkli hidrolik lift: kolu duvarda; dört kol, kaldırınca pim kilitlenir
LX,LY=1.05,.4;tor((LX,LY,0),(0,0,1),[(0,.30),(.012,.30),(.013,.17)],'celik',24)
def lf():
    tor((LX,LY,-1.62),(0,0,1),[(0,0),(.001,.135),(1.66,.135),(1.661,.0)],'krom',20);ku((LX,LY,.075),(.62,1.5,.09),'sari',pah=.012,olc=1.);[ku((LX+s*.52,LY+t*.62,.075),(1.02,.13,.075),'sari',don(s*t*.42),olc=1.) for s in(-1,1) for t in(-1,1)];[tor((LX+s*.92+0*t,LY+t*(.62+.18),.11),(0,0,1),[(0,.07),(.03,.07),(.031,0)],'lastik',12) for s in(-1,1) for t in(-1,1)]
par('Lift','Kayan',(LX,LY,.075),(0,0,1),1.62,lf)
ku((GX0+.03,.4,1.25),(.05,.22,.34),'gri');res('y_lift',(GX0+.006,.4,1.62),(0,-1,0),(0,0,1),.62,.124);par('LiftKol','LiftKol',(GX0+.06,.4,1.25),(0,1,0),-38,lambda:(boru([(GX0+.06,.4,1.25),(GX0+.20,.4,1.33)],.009,'krom',8),tor((GX0+.20,.4,1.33),(.14,0,.08),[(0,.012),(.01,.020),(.04,.020),(.05,0)],'kirmizi',10)));boru([(GX0+.03,.4,1.08),(GX0+.03,.4,.02)],.014,'galvaniz',7)
# arka duvar: tezgâh, mengene (kolu döner), alet panosu, çekmeceli dolap
BY=GY1-.36;ku((5.0,BY,.90),(5.2,.70,.06),'mese',olc=1.5);[ku((x,BY+s*.28,.43),(.09,.09,.86),'mese') for x in(2.55,5.0,7.45) for s in(-1,1)];ku((5.0,BY,.22),(5.0,.60,.04),'mese',olc=1.5);ku((5.0,GY1-.02,1.72),(3.0,.03,1.50),'mese',olc=1.);res('delik',(5.0,GY1-.0365,1.72),(1,0,0),(0,0,1),2.9,1.42)
for i in range(8): x=3.80+.168*i;L_=.32+.030*i;ku((x,GY1-.050,2.16-L_/2),(.018,.008,L_-.05),'krom',pah=.002);[tor((x,GY1-.056,2.16-L_*f_),(0,1,0),[(0,.010),(.0005,.020),(.010,.020),(.0105,.010),(0,.010)],'krom',12) for f_ in(.03,.97)]
boru([(5.55,GY1-.06,1.95),(5.62,GY1-.06,2.14),(5.78,GY1-.06,2.20),(5.94,GY1-.06,2.14),(6.0,GY1-.06,1.95)],.010,'mavi',7);boru([(5.55,GY1-.06,1.95),(6.0,GY1-.06,1.95)],.003,'celik',5)
def mg_(): ku((0,0,.04),(.16,.22,.08),'mavi',pah=.01);ku((0,.03,.14),(.13,.14,.12),'mavi',pah=.012);ku((0,-.13,.14),(.13,.05,.12),'mavi',pah=.01);[ku((0,y,.205),(.15,.018,.030),'celik') for y in(-.035,-.10)];boru([(0,-.15,.12),(0,-.26,.12)],.014,'krom',10)
yer(mg_,3.05,BY-.20,.93);par('Mengene','Krank',(3.05,BY-.46,1.05),(0,-1,0),0,lambda:(tor((3.05,BY-.44,1.05),(0,-1,0),[(0,.020),(.045,.020),(.046,0)],'krom',12),boru([(3.05-.13,BY-.462,1.05),(3.05+.13,BY-.462,1.05)],.006,'krom',7),[tor((3.05+s*.13,BY-.462,1.05),(s,0,0),[(0,.0),(.0005,.010),(.016,.010),(.017,0)],'krom',8) for s in(-1,1)]))
def dolap_():      # kırmızı takım dolabı: beş çekmece (biri açılır)
    ku((0,0,.52),(.70,.46,.84),'kirmizi',pah=.012,olc=1.);[ku((0,-.232,.86-.15*i),(.62,.008,.125),'kirmizi',pah=.003,olc=1.) for i in range(1,5)];[boru([(-.22,-.236,.90-.15*i),(-.21,-.255,.90-.15*i),(.21,-.255,.90-.15*i),(.22,-.236,.90-.15*i)],.006,'krom',6) for i in range(1,5)];[tor((sx*.28,sy*.16,.05),(1,0,0),[(-.015,0),(-.0149,.045),(.015,.045),(.0151,0)],'lastik',12) for sx in(-1,1) for sy in(-1,1)];ku((0,0,.95),(.66,.42,.02),'lastik',olc=1.)
TX_,TY_=3.15,3.4;yer(dolap_,TX_,TY_,0.);par('Takim','Cekmece',(TX_,TY_-.232,.86),(0,-1,0),.34,lambda:yer(lambda:(ku((0,-.232,.86),(.62,.008,.125),'kirmizi',pah=.003,olc=1.),boru([(-.22,-.236,.90),(-.21,-.255,.90),(.21,-.255,.90),(.22,-.236,.90)],.006,'krom',6),ku((0,-.03,.805),(.60,.39,.006),'celik',olc=1.),[ku((s*.30,-.03,.84),(.006,.39,.07),'celik') for s in(-1,1)],[(boru([(-.24+.075*i,-.18,.815),(-.24+.075*i,-.02+.02*i,.815)],.008,'krom',6),tor((-.24+.075*i,-.02+.02*i,.815),(0,0,1),[(-.006,0),(-.0059,.016),(.006,.016),(.0061,0)],'krom',10)) for i in range(7)]),TX_,TY_,0.))
yer(lambda:(boru([(-.16,0,0),(-.16,0,.10),(.16,0,.10),(.16,0,0)],.008,'krom',6),ku((0,0,.03),(.42,.20,.14),'kirmizi',pah=.01)),TX_-.05,TY_+.05,1.0,.3)
# lastikler: sağ duvarda iki katlı raf; bir lastik yerde
def lst(x,y,z,n,r=.34,g=.19,beyaz=True): tor(np.array((x,y,z))-np.array(n)*g/2,n,[(.02,.19),(0.,.23),(.0,r-.05),(.035,r-.008),(.05,r,'dis'),(g-.05,r,'dis'),(g-.035,r-.008),(g,r-.05),(g,r-.075,'beyaz' if beyaz else 'lastik'),(g,.23),(g-.02,.19),(.02,.19)],'lastik',26)
for z in(.45,1.30):
    for y in(-.6,2.1): [boru([(GX1-.08-s*.40,y,z-.12),(GX1-.02 if s==0 else GX1-.48,y,z-.12)],.018,'mavi',6) for s in(0,)];ku((GX1-.30,y,z-.13),(.56,.04,.04),'mavi',olc=1.)
    [boru([(GX1-.30+s*.17,-.65,z-.09),(GX1-.30+s*.17,2.15,z-.09)],.019,'mavi',7) for s in(-1,1)];[lst(GX1-.30,-.42+.235*i,z+.235,(0,1,0),.335,.19,i%3!=0) for i in range(11) if not(z>1 and i in(6,7))]
for y in(-.62,2.12): [boru([(GX1-.30+s*.26,y,0),(GX1-.30+s*.26,y,1.95)],.020,'mavi',7) for s in(-1,1)]
lst(6.6,-.9,.10,(0,0,1));lst(6.62,-.88,.29,(0,0,1))
# sol duvar: parça rafı (kutular), variller, kompresör, hortum makarası, yazılar
def pr_():
    [ku((x,s*.19,1.05),(.035,.035,2.1),'kursun',olc=1.) for x in(-1.35,0,1.35) for s in(-1,1)];[ku((0,0,z),(2.7,.42,.022),'kursun',olc=1.) for z in(.15,.65,1.15,1.65,2.08)]
    for z in(.16,.66,1.16,1.66):
        x=-1.28
        while x<1.15:
            w_,h9=r5.uniform(.16,.36),r5.uniform(.10,.34)
            if r5.random()<.88: ku((x+w_/2,r5.uniform(-.03,.03),z+h9/2+.002),(w_-.02,.30,h9),('kutu','kutu','mavi','kirmizi','krem','kagit')[int(r5.integers(6))],don(r5.normal(0,.05)),pah=.003)
            x+=w_
cevir(pr_,GX0+.26,4.4,math.pi/2)
def varil(x,y,ad): tor((x,y,0),(0,0,1),[(0,.0),(.001,.285),(.29,.285),(.30,.295),(.31,.285),(.58,.285),(.59,.295),(.60,.285),(.87,.285),(.88,.292),(.885,.27),(.87,.268),(.8701,0)],ad,22);tor((x+.16,y,.87),(0,0,1),[(0,.03),(.02,.03),(.021,0)],'celik',10)
varil(GX0+.42,1.65,'mavi');varil(GX0+.46,2.35,'kirmizi');tor((GX0+.42,1.65,.885),(0,0,1),[(0,.02),(.30,.02),(.31,.035),(.36,.035),(.37,0)],'celik',10);boru([(GX0+.42,1.65,1.20),(GX0+.62,1.65,1.24),(GX0+.72,1.65,1.12)],.014,'celik',7)
def kmp(): tor((-.55,0,.42),(1,0,0),[(0,0),(.03,.17),(.10,.21),(1.0,.21),(1.07,.17),(1.10,0)],'mavi',22);[ku((s*.38,t*.14,.12),(.06,.05,.24),'mavi') for s in(-1,1) for t in(-1,1)];ku((-.12,0,.72),(.24,.22,.20),'gri',pah=.02);ku((.24,0,.70),(.26,.18,.18),'siyah',pah=.03);tor((-.12,-.17,.74),(0,-1,0),[(-.02,0),(-.0199,.17),(.02,.17),(.0201,0)],'siyah',22);boru([(-.10,0,.82),(-.10,0,.90),(-.30,0,.90),(-.30,0,.62)],.012,'pirinc',7)
yer(kmp,6.4,4.6,0.,.0)
tor((GX0+.02,-4.9,2.35),(1,0,0),[(0,.05),(.05,.05),(.051,.21),(.06,.21),(.061,.08),(.17,.08),(.171,.21),(.18,.21),(.181,0)],'kirmizi',24);tor((GX0+.02,-4.9,2.35),(1,0,0),[(.063,.10),(.063,.17),(.168,.17),(.168,.10)],'siyah',24);boru([(GX0+.13,-5.07,2.35),(GX0+.13,-5.09,1.5),(GX0+.14,-5.05,.62),(GX0+.16,-5.0,.50)],.010,'siyah',7)
res('y_sigara',(GX0+.006,-5.9,1.75),(0,-1,0),(0,0,1),.62,.124);ku((GX0+.02,-5.9,1.05),(.03,.02,.02),'kursun');tor((GX0+.14,-5.9,.70),(0,0,1),[(0,0),(.001,.075),(.46,.075),(.50,.04),(.54,.02),(.541,0)],'kirmizi',16)
# sürünme tahtası, takoz, yağ tavası, çalışma lambası, bez kovası
yer(lambda:(ku((0,0,.075),(.46,1.05,.03),'mese',olc=1.),ku((0,.42,.10),(.34,.20,.05),'bez',pah=.02),[tor((sx*.18,sy*.42,.03),(1,0,0),[(-.012,0),(-.0119,.028),(.012,.028),(.0121,0)],'siyah',10) for sx in(-1,1) for sy in(-1,1)]),4.4,-1.6,0.,.35);tor((5.35,1.0,0),(0,0,1),[(0,0),(.001,.20),(.07,.23),(.071,.222),(.03,.20),(.0301,0,'yag')],'galvaniz',22)
[ku((x,y,.05),(.12,.24,.10),'mese',don(a)) for x,y,a in((3.9,-.2,.2),(6.0,-3.9,-.4))]
yer(lambda:(tor((0,0,0),(0,0,1),[(0,0),(.001,.13),(.012,.132),(.26,.16),(.268,.166),(.272,.160),(.03,.13),(.0301,0)],'galvaniz',20),[ku((.03*math.cos(i*1.9),.04*math.sin(i*2.3),.20+.012*i),(.18,.15,.05),'bez',don(i*.8)@don(.3*math.sin(i),0),pah=.018) for i in range(6)]),7.35,-4.9,0.)
# ================ dışarıdaki oynar parçalar: tabancalar, sayaç makaraları, hava kulesinin ibresi, cam sileceği
PMP=((-5.1,-11.6),(-2.1,-11.6))
def tkr(x,y,z,g): 
    n9=20
    for j in range(n9):
        a0,a1=2*math.pi*j/n9,2*math.pi*(j+1)/n9;f=lambda a,s:(x+s*g/2,y-.024*math.cos(a),z+.024*math.sin(a));v=lambda a:((.05-a/(2*math.pi))%1.);v0,v1=v(a0),v(a1)
        if abs(v0-v1)>.5: v1=v1-1 if v1>v0 else v1+1
        q([f(a0,-1),f(a0,1),f(a1,1),f(a1,-1)],[bol('rakam',0,min(1,max(0,v0)),1),bol('rakam',1,min(1,max(0,v0)),1),bol('rakam',1,min(1,max(0,v1)),1),bol('rakam',0,min(1,max(0,v1)),1)])
for p_,(X,Y_) in enumerate(PMP):
    s=-1 if p_==0 else 1
    for r_,(z,n9) in enumerate(((1.355,3),(1.225,3))):
        for k in range(n9): x=X+(k-1)*.034;par('S%d%d%d'%(p_,r_,k),'Sayac',(x,Y_-.236,z),(1,0,0),0,lambda x=x,z=z,Y_=Y_:tkr(x,Y_-.236,z,.030))
    def tb(X=X,Y_=Y_,s=s): x=X+s*.36;boru([(x,Y_,1.40),(x,Y_-.01,1.30),(x+s*.02,Y_-.02,1.18),(x+s*.02,Y_-.02,1.06)],.019,'kursun',9);boru([(x,Y_,1.40),(x-s*.03,Y_,1.46),(x-s*.08,Y_,1.49)],.012,'celik',8);boru([(x+s*.02,Y_+.02,1.30),(x+s*.03,Y_+.075,1.24),(x+s*.03,Y_+.07,1.12),(x+s*.02,Y_,1.06)],.006,'celik',6);tor((x+s*.02,Y_-.02,1.06),(0,0,-1),[(0,.024),(.05,.022),(.06,.018)],'siyah',10)
    par('Tabanca%d'%p_,'Tabanca',(X+s*.36,Y_,1.30),(0,1,0),0,tb)
HVX,HVY=8.75,-8.1;par('HavaIbre','Hava',(HVX,HVY-.262,1.36),(0,-1,0),0,lambda:ku((HVX,HVY-.262,1.36+.035),(.005,.003,.10),'siyah',pah=0.))
SLX,SLY=-3.6,-11.35;par('Silgi','Silgi',(SLX,SLY,.42),(0,0,1),0,lambda:(boru([(SLX,SLY,.24),(SLX+.10,SLY-.04,.62)],.010,'mese',7),boru([(SLX+.10,SLY-.04,.62),(SLX+.125,SLY-.05,.70)],.008,'celik',6),ku((SLX+.128,SLY-.05,.715),(.022,.30,.028),'celik',don(.32,1)),ku((SLX+.134,SLY-.05,.738),(.006,.30,.020),'lastik',don(.32,1))))
json.dump(dict(pompa=PMP,hava=(HVX,HVY),silgi=(SLX,SLY),kova=(SLX,SLY)),open(K+'dis_yer.json','w'))
exec(s_[s_.index('# ================ çıktı'):].replace('SM_SO_','SM_BZ_').replace('M_SO_','M_BZ_').replace('/tmp/t/so_','/tmp/t/bz_').replace('/tmp/t/so.','/tmp/t/bz.'))
