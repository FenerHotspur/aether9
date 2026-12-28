# BAKKAL'IN İÇİ ("ORTEGA'S", yeni harita, kasabanın 2. binası): sahibin on resminden (Florida/Bakkal/sahip) -> Florida/Bakkal/{T_BK_Esya,T_BK_Kabart}.png, parca.json, /tmp/t/bk.blend, bk_isik.json
#   python3 Tools/a9_bk_oda.py;  python3 Tools/a9_oda_pisir.py bk bak cikti.jpg gun "x,y,z,yaw,egim,mm|...";  python3 Tools/a9_oda_pisir.py bk pisir 40
# Eksen: metre, +Z yukarı, kapı ön yüzde (-Y), x = 0. Dükkân 11,2 x 12,0 x 3,4 m; arkası depo, kapısı kapalı. Yer gerçek bina izidir (USGS 1976), bakkal olduğu ve adı kurgudur.
import os
s_=open('/home/claude/aether9/Tools/a9_so_oda.py',encoding='utf-8').read();i=s_.index('RM={k:cv2');j=s_.index("FB='/root");k=s_.index('# ---- duvar: 40 x 20')
exec(s_[:i].replace('Florida/SirenOda/','Florida/Bakkal/').replace('Florida/Siren/sahip/','Florida/Bakkal/sahip/').replace('HX,HY,ZT=1.9,1.6,2.55','HX,HY,ZT=5.6,6.0,3.4'));os.makedirs(K,exist_ok=True)
RM={n:cv2.imread(KS+f+'.jpg').astype('f') for n,f in dict(zemin='01_zemin_mese',lambri='02_duvar_lambri',tavan='03_tavan_teneke',kons='05_konserve',paket='06_paketler',sise='07_siseler',demir='08_demirbas',kasa='09_kasalar',esya='10_esya').items()}
exec(s_[j:k]);O_=2048/800.      # önizlemede ölçtüğüm noktalar 800 x 450'lik karedendir: x O_, y 2048/450
def kx(r,x0,y0,x1,y1,w,h,b=(800,450)): f,g=2048/b[0],2048/b[1];return kes(r,int(x0*f),int(y0*g),int(x1*f),int(y1*g),w,h)
def sil(r,x0,y0,x1,y1,b=(800,450)):      # gri zemindeki nesnenin dış çizgisi: maske ve gerçek kutusu
    f,g=2048/b[0],2048/b[1];X0_,Y0_,X1_,Y1_=int(x0*f),int(y0*g),int(x1*f),int(y1*g);t=RM[r][Y0_:Y1_,X0_:X1_];zm=np.median(np.concatenate([t[:6].reshape(-1,3),t[-6:].reshape(-1,3)]),0);m=(np.abs(t-zm).max(2)>17).astype('uint8');m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));n,l,st,_=cv2.connectedComponentsWithStats(m);q_=1+int(np.argmax(st[1:,4]));m=(l==q_);ys,xs=np.nonzero(m);a,c,d_,e=xs.min(),ys.min(),xs.max()+1,ys.max()+1;return t[c:e,a:d_].copy(),m[c:e,a:d_]
def dol(t,m):      # maskenin dışını en yakın renkle doldur: kenarda gri kalmaz
    m2=cv2.erode(m.astype('uint8'),np.ones((5,5)));d,l=cv2.distanceTransformWithLabels(1-m2,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m2);L=np.zeros((l.max()+1,2),int);L[l[ys,xs]]=np.stack([ys,xs],1);p=L[l];return t[p[...,0],p[...,1]]
# ---- büyük yüzeyler
t=isiksiz(cv2.resize(RM['zemin'],(1020,1020),interpolation=cv2.INTER_AREA),160);w=1020;koy('zemin',2,2,t*.80*(1-.10*np.clip(gr(w,w,90),0,2))[...,None],96,ayr(t,.7,6)*5.,2.,1+.25*gr(w,w,70))
t=isiksiz(cv2.resize(RM['lambri'],(1020,1020),interpolation=cv2.INTER_AREA),200);koy('lambri',1026,2,t*(1+.015*gr(w,w,110))[...,None]*np.float32((.90,.95,.97)),112,ayr(t,.7,7)*8.,1.6)
t=isiksiz(cv2.resize(RM['tavan'],(1020,1020),interpolation=cv2.INTER_AREA),200);koy('tavan',2050,2,t*np.float32((.86,.92,.95)),128,ayr(t,.7,8)*22.,2.)
# eşya: demirbaş (08), ekmek ve kavanoz (10), kasalar (09)
def foto(ad,x,y,w,h,r,x0,y0,x1,y1,b,p=110,k=6.): t,m=sil(r,x0,y0,x1,y1,b);t=cv2.resize(dol(t,m),(w,h),interpolation=cv2.INTER_AREA if w<t.shape[1] else cv2.INTER_CUBIC);koy(ad,x,y,t,p,ayr(t,.8,6)*k,.4);return m
B2=(1200,675)
foto('buzluk',3074,2,620,330,'demir',85,50,515,302,B2,74);foto('terazi',3074,336,440,300,'demir',710,50,1090,302,B2,96);foto('yazarkasa',3074,640,640,400,'demir',85,385,520,642,B2,66)
SM={};X9=2
for i in range(8): x0,y0=(16+191*(i%4),(520-450-22 if i<4 else 695-450-22)+0);t,m=sil('kons',4+189*(i%4),(62 if i<4 else 236),4+189*(i%4)+190,(222 if i<4 else 396));koy('kons%d'%i,2+206*i,1026,cv2.resize(t,(204,204),interpolation=cv2.INTER_AREA),120)
for i,(a,b,c,d,p) in enumerate(((30,72,190,212,140),(222,72,382,212,140),(414,70,576,212,170),(608,70,770,212,150),(32,250,190,382,70),(224,250,382,382,70),(416,250,576,382,150),(606,276,770,356,150))): t,m=sil('paket',a,b,c,d);koy('paket%d'%i,2+206*i,1234,cv2.resize(dol(t,m),(204,204),interpolation=cv2.INTER_AREA),p)
SP=[]
for i,(a,b,c,d) in enumerate(((100,20,300,322),(480,20,720,322),(915,20,1085,322),(118,355,285,650),(518,355,685,650),(915,355,1085,650))):
    t,m=sil('sise',a,b,c,d,B2);koy('sise%d'%i,1652+206*i,1026,cv2.resize(dol(t,m),(204,412),interpolation=cv2.INTER_AREA),56);h=m.shape[0];SP.append([(1-v/h,max(3,m[min(h-1,int(v))].sum())/2/h) for v in np.linspace(0,h-1,22)])
for i,(a,b,c,d) in enumerate(((52,66,565,300),(638,66,1150,300),(52,374,565,610),(638,374,1150,610))): t,m=sil('kasa',a,b,c,d,B2);h_,w_=t.shape[:2];koy('meyve%d'%i,2+410*i,1442,cv2.resize(t[int(h_*.085):int(h_*.915),int(w_*.065):int(w_*.935)],(406,300),interpolation=cv2.INTER_AREA),120)
foto('ekmek',1652,1442,220,230,'esya',75,55,302,296,B2,170)
for i,(a,b) in enumerate(((652,817),(818,982),(983,1148))): t,m=sil('esya',a,100,b,270,B2);koy('kav%d'%i,1876+212*i,1442,cv2.resize(dol(t,m),(210,230),interpolation=cv2.INTER_AREA),70)
t=kx('kasa',70,279,545,290,600,60,B2);koy('kasatahta',2514,1442,isiksiz(t,40),190)
# ---- küçük yüzeyler ve yazılar
def k_(ad,i,c,p,yon=False,g=.03):
    w_=252;x,y=2+256*(i%16),1750+256*(i//16);n=gr(w_,w_,30)*g+gr(w_,w_,1.4)*.014
    if yon: f=cv2.GaussianBlur(rg.normal(0,1,(w_,w_)).astype('f'),(0,0),sigmaX=26,sigmaY=.8);n=n*.5+.05*f/f.std()
    koy(ad,x,y,duz(c,w_,w_)*(1+n)[...,None],p,None,.3,1+.12*gr(w_,w_,30))
for i,(ad,c,p,yn) in enumerate((('celik',(176,178,176),62,1),('krom',(214,214,212),59,0),('pirinc',(176,138,72),64,1),('siyah',(22,22,23),90,0),('beyaz',(228,226,216),84,0),('emaye',(236,234,226),74,0),('yesil',(86,120,96),110,0),('ceviz',(104,64,38),104,1),('mese',(168,116,66),104,1),('raf',(206,196,172),120,0),('kirmizi',(170,28,26),74,0),('dokum',(134,34,28),96,0),('isik',(255,238,206),20,0),('kagit',(236,230,212),205,0),('kahve',(58,36,22),190,0),('camkoyu',(30,34,34),52,0),
    ('mavi',(70,110,150),110,0),('galvaniz',(150,156,158),66,0),('hasir',(196,158,92),215,1),('sap',(178,128,76),130,1),('lastik',(28,28,29),190,0),('bez',(214,208,190),225,0),('sari',(226,184,70),120,0),('supurge',(70,44,28),120,0),('kutu',(172,134,92),205,0),('paspas',(74,66,56),230,0),('buz',(206,220,224),60,0),('gri',(120,124,122),120,0))): k_(ad,i,c,p,yn)
def yazi(ad,x,y,w,h,zem,fn,p=160): koy(ad,x,y,ciz(w,h,zem,fn)*(1+.02*gr(h,w,30))[...,None],p)
def tah(d):      # kara tahta: günün fiyatları
    d.text((300,44),"ORTEGA'S",font=fo(66,FC),fill=(240,236,220),anchor='mm');d.line([60,82,540,82],fill=(200,196,180),width=2)
    for i,(a,b) in enumerate((('Eggs, doz.','.53'),('Milk, qt.','.28'),('Oranges, lb.','.12'),('Corn, ear','.05'),('Bread','.23'),('Coffee, ground now','.79'),('Advice','free'))): y=116+38*i;d.text((60,y),a,font=fo(38,FC),fill=(236,232,214),anchor='lm');d.text((540,y),b,font=fo(38,FC),fill=(246,214,120),anchor='rm')
yazi('tahta',3726,2,366,250,(40,52,46),lambda d:None,200);t=cv2.resize(ciz(600,400,(38,50,44),tah),(366,250),interpolation=cv2.INTER_AREA);koy('tahta',3726,2,t*(1+.05*gr(250,366,20))[...,None],200)
def defter(d):
    d.text((256,34),'ON THE BOOK',font=fo(40),fill=(150,40,34),anchor='mm')
    for i,(a,b) in enumerate((('Hale, R.','1.12'),('Pad 9, night shift','14.60'),('J. (no last name)','.35'),('Fisherman, one glove','.80'),('Crew. When they are back.','---'),('Crew. When they are back.','---'),('Somebody\'s boy','paid with a shell'))): y=78+34*i;d.line([20,y+17,492,y+17],fill=(178,190,200),width=1);d.text((24,y),a,font=fo(30,FC),fill=(34,50,112),anchor='lm');d.text((488,y),b,font=fo(30,FC),fill=(34,50,112),anchor='rm')
yazi('defter',3518,336,512,330//1,(238,232,212),defter,200) if False else koy('defter',3726,256,cv2.resize(ciz(512,330,(238,232,212),defter),(366,236),interpolation=cv2.INTER_AREA),200)
yazi('saat',3726,640,300,300,(234,230,214),lambda d:([d.line([(150+r0*math.sin(a),150-r0*math.cos(a)),(150+136*math.sin(a),150-136*math.cos(a))],fill=(30,30,32),width=w_) for i in range(60) for a in(math.pi*i/30,) for r0,w_ in(((112,8),) if i%5==0 else ((128,2),))],d.text((150,206),"ORTEGA'S",font=fo(24),fill=(150,40,34),anchor='mm')),120)
yazi('l_depo',3126,1442,300,60,(236,230,212),lambda d:d.text((150,31),'STOCK. PLEASE KNOCK',font=fo(34),fill=(60,58,54),anchor='mm'));yazi('l_sut',3430,1442,300,60,(66,104,140),lambda d:d.text((150,31),'COLD MILK',font=fo(44),fill=(240,238,226),anchor='mm'));yazi('l_soda',3734,1442,300,60,(168,40,34),lambda d:d.text((150,31),'COLD SODA 10c',font=fo(42),fill=(240,238,226),anchor='mm'))
yazi('l_kahve',3126,1506,300,60,(60,40,26),lambda d:d.text((150,31),'TURN IT YOURSELF',font=fo(38),fill=(240,226,190),anchor='mm'));yazi('l_acik',3430,1506,300,60,(236,230,212),lambda d:d.text((150,31),'CLOSED DURING LAUNCHES',font=fo(30),fill=(150,40,34),anchor='mm'));yazi('l_gazete',3734,1506,300,60,(236,230,212),lambda d:d.text((150,31),'NEWS. READ IT, PUT IT BACK',font=fo(27),fill=(60,58,54),anchor='mm'))
def goz(d):      # terazinin kadranı
    d.rectangle([0,0,255,255],fill=(240,238,228))
    for i in range(33): a=math.radians(-120+240*i/32);r=100 if i%4 else 84;d.line([(128+r*math.sin(a),128-r*math.cos(a)),(128+114*math.sin(a),128-114*math.cos(a))],fill=(30,30,32),width=2 if i%4 else 4)
    [d.text((128+66*math.sin(math.radians(-120+60*i)),128-66*math.cos(math.radians(-120+60*i))),str(2*i),font=fo(28),fill=(30,30,32),anchor='mm') for i in range(5)];d.text((128,170),'LBS.',font=fo(24),fill=(150,40,34),anchor='mm')
yazi('kadran',3126,1570//1,170,170,(240,238,228),lambda d:None,110);koy('kadran',3126,1570,cv2.resize(ciz(256,256,(240,238,228),goz),(170,170),interpolation=cv2.INTER_AREA),110)
cv2.imwrite(K+'T_BK_Esya.png',A[:2304],[cv2.IMWRITE_PNG_COMPRESSION,4]) if False else (cv2.imwrite(K+'T_BK_Esya.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]),cv2.imwrite(K+'T_BK_Kabart.png',KB[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,4]))
j=s_.index('# ================ biçimler');k=s_.index('# ---- kabuk');exec(s_[j:k])
# ---- resimli dönel cisim: ön yüzü resmin kendisi (dik izdüşüm), arkası ayna
def resim_tor(x,y,z,ad,P,h,a0,m=14,kapak=None):      # P: [(yükseklik oranı 0-1, yarıçap / boy)] aşağıdan yukarı
    P=sorted(P);R_=max(r for _,r in P)
    for (u0,r0),(u1,r1) in zip(P,P[1:]):
        for j in range(m):
            f0,f1=2*math.pi*j/m,2*math.pi*(j+1)/m;Q=[];W=[]
            for f,u,r in((f0,u0,r0),(f1,u0,r0),(f1,u1,r1),(f0,u1,r1)): Q.append((x+h*r*math.sin(f+a0),y-h*r*math.cos(f+a0),z+h*u));W.append(bol(ad,.5+.5*r/R_*math.sin(f)*.96,1-u))
            q(Q,W)
    if kapak: r=P[-1][1]*h;q([(x+r*math.cos(2*math.pi*j/m),y+r*math.sin(2*math.pi*j/m),z+h*P[-1][0]) for j in range(m)],[bol(kapak,.5+.4*math.cos(2*math.pi*j/m),.5+.4*math.sin(2*math.pi*j/m)) for j in range(m)])
def konserve(x,y,z,i,a=0.,h=.105,m=8): resim_tor(x,y,z,'kons%d'%i,[(0.,.55),(1.,.55)],h,a,m,'celik')
def sise(x,y,z,i,h,a=0.,m=8): resim_tor(x,y,z,'sise%d'%i,[(1.,SP[i][2][1]),(SP[i][3][0],SP[i][3][1])]+[SP[i][k] for k in(6,8,10,14,19)]+[(0.,SP[i][19][1]*.96)],h,a,min(m,8),'celik')
def kutu(x,y,z,i,w,d,h,a=0.):      # paket: önü ve arkası resim
    if i in(4,5): resim_tor(x,y,z,'paket%d'%i,[(0.,.56),(1.,.56)],h,a,8,'krom');return
    n=len(V);c={0:'sari',1:'yesil',2:'bez',3:'mavi',6:'mavi',7:'yesil'}[i];ku((0,0,h/2),(w,d,h),c,yuz={'-y':'paket%d'%i,'+y':'paket%d'%i},pah=0.)
    for k in range(n,len(V)): v=don(a)@np.array(V[k]);V[k]=(v[0]+x,v[1]+y,v[2]+z)
r5=np.random.default_rng(85)
def dizi(x0,x1,y,z,yon,n0=0,sira=2,tur=None):      # rafın bir gözü: aynı mal yan yana, sıra sıra; yon: malın baktığı yön (radyan), raf x boyunca
    x=x0+.06;i=n0
    while x<x1-.10:
        t_=(tur or 'kpkkpk')[i%len(tur or 'kpkkpk')];k=int(r5.integers(0,8));n=int(r5.integers(2,5))
        for _ in range(n):
            if x>x1-.08: break
            if t_=='k':
                for s in range(sira):
                    if r5.random()<.94: konserve(x,y-.115*s,z,k,r5.normal(0,.12));
                    if r5.random()<.55: konserve(x,y-.115*s,z+.106,k,r5.normal(0,.12))
                x+=.122
            else:
                w,h={0:(.15,.22),1:(.15,.22),2:(.15,.19),3:(.14,.17),4:(.13,.14),5:(.13,.14),6:(.16,.20),7:(.10,.045)}[k];kutu(x+w/2-.05,y-.05,z,k,w-.008,.07 if k<7 else .06,h,r5.normal(0,.05))
                if k==7: [kutu(x+w/2-.05,y-.05,z+.046*s,k,w-.008,.06,h,r5.normal(0,.08)) for s in range(1,4)]
                x+=w
        x+=.03;i+=1
def cevir(fn,X,Y_,a): n=len(V);fn();c,s=math.cos(a),math.sin(a);V[n:]=[(X+c*p[0]-s*p[1],Y_+s*p[0]+c*p[1],p[2]) for p in V[n:]]
# ---- kabuk: lambri 1,6 m'lik karolar; vitrin ve kapı boşlukları
KZ=2.20;WZ0,WZ1=.62,2.70;VT=((-4.95,-.95),(.95,4.95))
def duvar(o,u,L,D_=(),ad='lambri'):
    o=np.array((*o,0.));u=np.array((*u,0.));XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(1.6,L,1.6)});ZK=sorted({0.,1.6,3.2,ZT,*[v for d in D_ for v in d[2:]]})
    for a,b in zip(XK,XK[1:]):
        for z0,z1 in zip(ZK,ZK[1:]):
            if any(d[0]<(a+b)/2<d[1] and d[2]<(z0+z1)/2<d[3] for d in D_): continue
            k=int((a+b)/2/1.6);m=int((z0+z1)/2/1.6);f=lambda x,z:bol(ad,(x-k*1.6)/1.6,1-(z-m*1.6)/1.6);q([o+u*x+np.array((0,0,z)) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))],[f(x,z) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))])
def dose(ad,z,ters,b):
    for i in range(int(math.ceil(2*HX/b))):
        for j in range(int(math.ceil(2*HY/b))):
            x0,y0=-HX+i*b,-HY+j*b;x1,y1=min(HX,x0+b),min(HY,y0+b);P=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];uv=[bol(ad,(p[0]-x0)/b,1-(p[1]-y0)/b) for p in P];q(P[::-1] if ters else P,uv[::-1] if ters else uv)
dose('zemin',0.,False,2.);dose('tavan',ZT,True,2.4)
duvar((-HX,HY),(1,0),2*HX);duvar((HX,HY),(0,-1),2*HY);duvar((HX,-HY),(-1,0),2*HX,[(HX-b,HX-a,WZ0,WZ1) for a,b in VT]+[(HX-.55,HX+.55,0.,KZ)]);duvar((-HX,-HY),(0,1),2*HY)
for x,y,sx,sy in((0,HY-.01,2*HX,.02),(HX-.01,0,.02,2*HY),(-HX+.01,0,.02,2*HY),(-3.10,-HY+.01,4.9,.02),(3.10,-HY+.01,4.9,.02)): ku((x,y,.08),(sx,sy,.16),'supurge',pah=.004,olc=1.);ku((x,y,ZT-.05),(sx*1.8 if sx<.1 else sx,sy*1.8 if sy<.1 else sy,.10),'raf',pah=.006,olc=1.) if abs(x)<.1 or abs(x)>HX-.1 else None
ku((0,-HY+.02,ZT-.05),(2*HX,.04,.10),'raf',pah=.006,olc=1.)
for a,b in VT:      # vitrin: kalın ahşap çerçeve, önü alçak sergi basamağı
    for x in(a,b): ku((x,-HY+.01,(WZ0+WZ1)/2),(.09,.10,WZ1-WZ0+.10),'yesil')
    for z in(WZ0,WZ1): ku(((a+b)/2,-HY+.01,z),(b-a+.09,.10,.09),'yesil',olc=1.)
    ku(((a+b)/2,-HY+.01,WZ1-.45),(b-a,.05,.05),'yesil',olc=1.);ku(((a+b)/2,-HY+.33,WZ0-.06),(b-a,.62,.05),'mese',olc=.8);ku(((a+b)/2,-HY+.62,(WZ0-.06)/2),(b-a,.03,WZ0-.08),'raf',olc=.8)
    cam([(a,-HY-.03,WZ0),(b,-HY-.03,WZ0),(b,-HY-.03,WZ1),(a,-HY-.03,WZ1)])
for x in(-.60,.60): ku((x,-HY-.05,KZ/2),(.10,.24,KZ+.05),'yesil',olc=1.)
ku((0,-HY-.05,KZ+.03),(1.30,.24,.08),'yesil',olc=1.);ku((0,-HY+.62,.008),(1.10,.80,.016),'paspas',pah=.004)
tor((.36,-HY+.10,KZ+.02),(0,0,-1),[(0,.006),(.03,.012),(.05,.034),(.085,.046),(.086,.040),(.05,.02)],'pirinc',16);boru([(.36,-HY+.02,KZ+.06),(.36,-HY+.08,KZ+.10),(.36,-HY+.10,KZ+.03)],.004,'celik',6)      # kapı çanı
# lambalar: dört okul küresi; tavan vantilatörü
ISIK=[]
for x,y in((-3.0,-2.9),(2.4,-2.9),(-3.0,2.6),(2.4,2.6)): tor((x,y,ZT),(0,0,-1),[(0,.07),(.03,.07),(.04,.012),(.34,.012),(.36,.05),(.40,.06)],'pirinc',14);tor((x,y,ZT-.39),(0,0,-1),[(0,.055),(.02,.10),(.09,.155),(.16,.150),(.22,.10),(.245,0)],'isik',20);ISIK.append((x,y,ZT-.72,1.))
tor((-.3,-.2,ZT),(0,0,-1),[(0,.08),(.04,.08),(.05,.016),(.28,.016),(.29,.10),(.42,.11),(.45,.05),(.46,0)],'pirinc',18)
def pervane():
    for i in range(4): a=math.pi/2*i+.3;D=don(a)@don(.20,0);ku(np.array((-.3,-.2,ZT-.36))+don(a)@np.array((.40,0,0)),(.52,.13,.010),'mese',D);boru([(-.3+.08*math.cos(a),-.2+.08*math.sin(a),ZT-.36),(-.3+.18*math.cos(a),-.2+.18*math.sin(a),ZT-.355)],.010,'pirinc',6)
par('Pervane','Pervane',(-.3,-.2,ZT-.36),(0,0,1),0,pervane)
# ---- sağ: tezgâh ve arkasında duvar rafı
CX0,CX1,CY0,CY1=2.55,3.20,-4.0,1.2;cy=(CY0+CY1)/2;ku(((CX0+CX1)/2,cy,.46),(CX1-CX0-.06,CY1-CY0-.06,.92),'raf',olc=1.);ku(((CX0+CX1)/2,cy,.945),(CX1-CX0+.06,CY1-CY0+.06,.05),'mese',pah=.010,olc=1.2);ku((CX0-.0,cy,.10),(.03,CY1-CY0,.16),'supurge',olc=1.)
n=int((CY1-CY0)/.65)
for i in range(n): y=CY0+.05+(i+.5)*(CY1-CY0-.1)/n;ku((CX0+.018,y,.55),(.02,(CY1-CY0-.1)/n-.09,.60),'raf',pah=.008,olc=.7);ku((CX0+.010,y,.55),(.012,(CY1-CY0-.1)/n-.24,.44),'lambri',pah=.004,olc=.6)
CZ=.972
def rafli(uz,goz,der,hz,nn0,tur=None):      # yerel: x boyunca uzanan raf, sırtı +y'de, malları -y'ye bakar
    ku((0,-.012,(hz[-1]+.35)/2),(uz,.024,hz[-1]+.35),'raf',olc=1.);[ku((x,-der/2,(hz[-1]+.35)/2),(.035,der,hz[-1]+.35),'raf',olc=.8) for x in np.linspace(-uz/2,uz/2,goz+1)]
    for k,z in enumerate(hz):
        ku((0,-der/2,z-.014),(uz,der,.028),'raf',olc=1.);ku((0,-der-.006,z-.012),(uz,.012,.045),'mese',olc=1.,pah=.003)
        for g_ in range(goz): a=-uz/2+uz*g_/goz+.03;b=-uz/2+uz*(g_+1)/goz-.03;dizi(a,b,-.07 if der<.30 else -.12,z+.001,0,nn0+3*k+g_,2 if der>.27 else 1,tur)
    ku((0,-der/2,hz[-1]+.36),(uz+.08,der+.05,.04),'mese',olc=1.)
cevir(lambda:rafli(5.6,5,.30,(.92,1.27,1.62,1.97,2.32),0),HX,-1.2,-math.pi/2);cevir(lambda:(ku((0,-.24,.45),(5.6,.46,.86),'raf',olc=1.),[ku((x,-.478,.45),(1.02,.02,.72),'raf',pah=.006,olc=.8) for x in np.linspace(-2.24,2.24,5)],[ku((x+.42,-.495,.55),(.016,.02,.10),'pirinc') for x in np.linspace(-2.24,2.24,5)]),HX,-1.2,-math.pi/2)
# sol duvar: boydan boya raf; ortada iki basamaklı ürün masası
cevir(lambda:rafli(8.2,7,.42,(.14,.58,.98,1.36,1.72,2.06),1),-HX,.6,math.pi/2)
def masa(x,y,w,d):
    [ku((x+sx*(w/2-.06),y+sy*(d/2-.06),.36),(.07,.07,.72),'mese') for sx in(-1,1) for sy in(-1,1)];ku((x,y,.74),(w,d,.05),'mese',olc=1.);ku((x,y,.22),(w-.1,d-.1,.03),'mese',olc=1.);[ku((x,y+s*(d/2-.02),.66),(w-.1,.03,.12),'mese',olc=1.) for s in(-1,1)]
def kasa(x,y,z,i,a,eg):      # tahta kasa: dört tahta, içi resimden kabarık
    W_,D_,H_=.62,.40,.17;n=len(V)
    for s in(-1,1): [ku((0,s*(D_/2-.008),hz),(W_,.016,.075),'kasatahta',pah=.002,olc=W_) for hz in(.045,.130)];[ku((s*(W_/2-.008),0,hz),(.016,D_-.03,.075),'kasatahta',pah=.002,olc=W_) for hz in(.045,.130)];[ku((s*(W_/2-.028),t*(D_/2-.028),.085),(.030,.030,.165),'kasatahta',pah=.002) for t in(-1,1)]
    x9,y9,w9,h9=Y['meyve%d'%i];g=cv2.GaussianBlur(cv2.cvtColor(A[y9:y9+h9,x9:x9+w9,:3],cv2.COLOR_BGR2GRAY).astype('f'),(0,0),9);g=(g-g.min())/(g.max()-g.min());N1,N2=12,8;f=lambda a_,b_:(-W_/2+.02+(W_-.04)*a_/N1,D_/2-.02-(D_-.04)*b_/N2,.105+.055*float(g[min(h9-1,int(b_/N2*(h9-1))),min(w9-1,int(a_/N1*(w9-1)))])*(0. if a_ in(0,N1) or b_ in(0,N2) else 1.)+.02*math.sin(math.pi*a_/N1)*math.sin(math.pi*b_/N2))
    for a_ in range(N1):
        for b_ in range(N2): q([f(a_,b_+1),f(a_+1,b_+1),f(a_+1,b_),f(a_,b_)],[bol('meyve%d'%i,u/N1,v/N2) for u,v in((a_,b_+1),(a_+1,b_+1),(a_+1,b_),(a_,b_))])
    M_=don(a)@don(eg,0);V[n:]=[tuple(M_@np.array(p)+np.array((x,y,z))) for p in V[n:]]
MXY=(-1.75,-1.7);masa(*MXY,1.5,1.25)
for i,(dx,s) in enumerate(((-.36,-1),(.36,-1),(-.36,1),(.36,1))): kasa(MXY[0]+dx,MXY[1]+s*.30,.79+.045,i,0. if s<0 else math.pi,.20)
kasa(MXY[0]-.3,MXY[1],.24,3,.1,0.);kasa(MXY[0]+.36,MXY[1]+.05,.24,0,-.06,0.)
G2=(-1.75,2.2);n=len(V);[cevir(lambda:rafli(2.6,3,.34,(.14,.55,.94,1.26),4+k),G2[0],G2[1],a) for k,a in enumerate((0.,math.pi))]      # orta raf, iki yüzlü
# ---- tezgâhın üstü (müşteri -X yanında): eşya -X'e bakar
MA=-math.pi/2
def ta(fn,y,x=2.88,z=None):
    n=len(V);cevir(fn,x,y,MA);V[n:]=[(p[0],p[1],p[2]+(CZ if z is None else z)) for p in V[n:]]
def yk():      # yazarkasa: pirinç gövde, önü resim; çekmecesi ayrı
    ku((0,.02,.045),(.44,.40,.09),'ceviz',yuz=None);n=9;P=[(-.17,.09),(-.17,.135),(-.12,.19),(-.055,.255),(.02,.30),(.06,.34),(.075,.42),(.11,.42),(.14,.09)]
    for i in range(6):
        (y0,z0),(y1,z1)=P[i],P[i+1];f=lambda x,z:bol('yazarkasa',.5+x/.47,1-z/.44);q([(-.19,y0,z0),(.19,y0,z0),(.19,y1,z1),(-.19,y1,z1)],[f(-.19,z0),f(.19,z0),f(.19,z1),f(-.19,z1)])
    q([(-.19,P[6][0],.42),(.19,P[6][0],.42),(.19,.11,.42),(-.19,.11,.42)],[bol('pirinc',*t) for t in T4]);q([(.19,.11,.09),(-.19,.11,.09),(-.19,.11,.42),(.19,.11,.42)],[bol('pirinc',*t) for t in T4])
    for s in(-1,1): L=[(s*.19,y_,z_) for y_,z_ in P[:7]]+[(s*.19,.11,.42),(s*.19,.11,.09)];q(L[::s],[bol('pirinc',.5+2*p[1],1-2*p[2]) for p in L][::s])
ta(yk,-.75)
def cek_():
    ku((0,-.186,.045),(.40,.016,.075),'pirinc');t=.006;ku((0,-.02,.018),(.38,.33,t),'mese',pah=0.);[ku((s*.187,-.02,.045),(t,.33,.055),'mese',pah=0.) for s in(-1,1)];[ku((x,-.02,.042),(t,.33,.045),'mese',pah=0.) for x in(-.09,0,.09)];[tor((-.14+.09*i,-.10+.05*j,.022),(0,0,1),[(0,0),(.0005,.012),(.010,.012),(.011,0)],('bakir_' if i==0 else 'celik'),10) for i in range(4) for j in range(2)];[ku((-.14+.09*i,.06,.026),(.066,.14,.006),'yesil',pah=0.) for i in range(4)];tor((0,-.194,.045),(0,-1,0),[(0,.008),(.012,.012),(.018,.010),(.019,0)],'celik',12)
Y['bakir_']=Y['pirinc'];par('Kasa','Cekmece',(2.70,-.75,CZ+.045),(-1,0,0),.22,lambda:ta(cek_,-.75))
# terazi: emaye gövde, tablası ve ibresi ayrı
def tz_():
    P=[(-.15,0),(-.15,.02),(-.125,.035),(-.11,.17),(.11,.17),(.125,.035),(.15,.02),(.15,0)];d=.11
    q([(x,-d,z) for x,z in P],[bol('emaye',.5+2*x,1-3*z) for x,z in P]);q([(x,d,z) for x,z in P][::-1],[bol('emaye',.5+2*x,1-3*z) for x,z in P][::-1])
    for (x0,z0),(x1,z1) in zip(P,P[1:]+P[:1]): q([(x0,-d,z0),(x0,d,z0),(x1,d,z1),(x1,-d,z1)],[bol('emaye',*t) for t in T4])
    tor((0,-d,.095),(0,-1,0),[(0,.068),(.006,.068),(.008,.062),(.003,.060)],'krom',30);disk((0,-d-.0035,.095),(0,-1,0),.060,'kadran',30);[boru([(s*.07,0,.17),(s*.07,0,.20)],.006,'celik',7) for s in(-1,1)]
ta(tz_,-2.0);par('Ibre','TeraziIbre',(2.88-.1145,-2.0,CZ+.095),(-1,0,0),240,lambda:ta(lambda:ku((0,-.1145,.095+.022),(.0025,.0015,.056),'siyah',pah=0.),-2.0))
par('Tabla','Terazi',(2.88,-2.0,CZ+.20),(0,0,-1),.012,lambda:ta(lambda:(ku((0,0,.202),(.30,.22,.006),'celik'),[ku((s*.150,0,.212),(.006,.22,.022),'celik',don(s*.35,1)) for s in(-1,1)],[ku((0,s*.110,.212),(.30,.006,.022),'celik',don(-s*.35,0)) for s in(-1,1)]),-2.0))
# kahve değirmeni: döküm gövde, pirinç hazne, çarkı ayrı
def dg_():
    ku((0,0,.025),(.26,.20,.05),'dokum',pah=.008);ku((0,0,.075),(.17,.14,.055),'dokum',pah=.01);ku((0,-.075,.075),(.09,.014,.035),'dokum');tor((0,-.083,.075),(0,-1,0),[(0,.008),(.010,.011),(.014,0)],'siyah',10);tor((-.10,0,.155),(1,0,0),[(0,0),(.001,.026),(.03,.030),(.05,.058),(.12,.062),(.17,.040),(.19,.026),(.215,.024),(.216,0)],'dokum',18);tor((0,0,.20),(0,0,1),[(0,.030),(.02,.040),(.04,.074),(.085,.092),(.090,.096),(.094,.092),(.118,.055),(.130,.014),(.138,.012),(.150,.017),(.160,0)],'pirinc',24)
ta(dg_,.55);res('l_kahve',(CX0-.012,.55,.80),(0,-1,0),(0,0,1),.26,.052)
def cark_():
    X_=.135;tor((X_-.011,0,.155),(1,0,0),[(0,.108),(.0005,.118),(.022,.118),(.0225,.108),(0,.108)],'dokum',26);[boru([(X_,.014*math.sin(a),.155+.014*math.cos(a)),(X_,.110*math.sin(a),.155+.110*math.cos(a))],.007,'dokum',6) for a in np.linspace(0,2*math.pi,7)[:-1]];tor((X_-.016,0,.155),(1,0,0),[(0,0),(.001,.022),(.032,.022),(.033,0)],'dokum',12);tor((X_+.010,0,.265),(1,0,0),[(0,.006),(.01,.008),(.03,.013),(.07,.011),(.085,.006),(.086,0)],'sap',12)
def dun_(x,y): c,s=math.cos(MA),math.sin(MA);return (c*x-s*y,s*x+c*y)
cw=dun_(.135,0);par('Degirmen','Krank',(2.88+cw[0],.55+cw[1],CZ+.155),(*dun_(1,0),0),0,lambda:ta(cark_,.55))
# kavanozlar ve kapakları, ekmekler, veresiye defteri
for i in range(3):
    y=-2.62-.24*i;ta(lambda i=i:resim_tor(0,0,0,'kav%d'%i,[(0.,.40),(.04,.46),(.60,.47),(.74,.40),(.80,.36)],.205,0,16,'buz'),y,2.80);par('Kavanoz%d'%i,'Kavanoz',(2.80,y,CZ+.165),(0,0,1),.10,lambda y=y:ta(lambda:tor((0,0,.163),(0,0,1),[(0,.0),(.0005,.080),(.022,.080),(.026,.070),(.030,.020),(.040,.010),(.046,.016),(.054,.012),(.056,0)],'krom',20),y,2.80))
def ekmek_(x,y,z,a):
    n1,n2=12,7;f=lambda i,j:(.115*max(0,math.cos(math.pi*j/(2*n2)))**.7*math.cos(2*math.pi*i/n1),.135*max(0,math.cos(math.pi*j/(2*n2)))**.7*math.sin(2*math.pi*i/n1),.095*math.sin(math.pi*j/(2*n2)));c,s=math.cos(a),math.sin(a)
    for i in range(n1):
        for j in range(n2): P=[f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)][:3 if j==n2-1 else 4];q([(x+c*p[0]-s*p[1],y+s*p[0]+c*p[1],z+p[2]) for p in P],[bol('ekmek',.5+p[0]/.25,.5-p[1]/.29) for p in P])
ku((2.86,-1.42,CZ+.012),(.46,.44,.022),'hasir',olc=.5);[ekmek_(2.86+dx,-1.42+dy,CZ+.024+dz,a) for dx,dy,dz,a in((-.11,-.10,0,.2),(-.10,.12,0,-.3),(.12,-.10,0,.1),(.12,.12,0,.5),(0,0,.075,.9))]
ku((2.86,.02,CZ+.008),(.26,.40,.014),'ceviz');res('defter',(2.86,.02,CZ+.0165),(0,-1,0),(1,0,0),.37,.24);boru([(2.76,-.06,CZ+.022),(2.90,-.10,CZ+.022)],.004,'siyah',7)
# ---- buzdolabı (cam kapılı), buzluk sandığı, gazetelik, süpürge ve kova, boş kutular
FX,FY=-3.6,HY-.36;ku((FX,HY-.02,1.05),(2.40,.04,2.02),'emaye',olc=1.);[ku((FX+s*1.18,FY,1.05),(.05,.68,2.02),'emaye',olc=1.) for s in(-1,1)];ku((FX,FY,.07),(2.40,.68,.10),'siyah',olc=1.);ku((FX,FY,2.02),(2.40,.68,.10),'emaye',olc=1.);ku((FX,FY,2.20),(2.40,.60,.26),'emaye',olc=1.);res('l_sut',(FX-.60,FY-.302,2.20),(1,0,0),(0,0,1),.80,.16);res('l_soda',(FX+.60,FY-.302,2.20),(1,0,0),(0,0,1),.80,.16);ku((FX,FY,1.05),(.04,.62,1.94),'emaye')
[ku((FX,FY+.02,z),(2.32,.56,.014),'celik',olc=1.) for z in(.14,.60,1.02,1.44)]
for k,z in enumerate((.150,.610,1.030,1.450)):
    for g_,X0_ in((0,FX-1.10),(1,FX+.08)):
        for i in range(9):
            for s in range(2):
                if r5.random()<.10: continue
                h,t_=((.24,0),(.27,1))[int(k==0)] if g_==0 else (.23,2+(k+i//5)%4);sise(X0_+.06+.112*i,FY-.18+.17*s,z,t_,h,r5.normal(0,.15),9)
ku((FX,FY-.10,1.965),(2.2,.10,.02),'isik',pah=0.)
for g_,(x0,x1,s) in enumerate(((FX-1.155,FX-.022,1),(FX+.022,FX+1.155,-1))):
    hx=x0 if s>0 else x1;yk_=FY-.355
    def kp(x0=x0,x1=x1,yk_=yk_): xm=(x0+x1)/2;[ku((x,yk_,1.03),(.07,.035,1.80),'emaye',olc=1.) for x in(x0+.035,x1-.035)];[ku((xm,yk_,z),(x1-x0-.13,.035,.08),'emaye',olc=1.) for z in(.17,1.89)];hx_=x1-.05 if x0<FX-.5 else x0+.05;boru([(hx_,yk_-.018,.92),(hx_,yk_-.05,.94),(hx_,yk_-.05,1.18),(hx_,yk_-.018,1.20)],.009,'krom',8)
    par('Dolap%d'%g_,'Kapak',(hx,yk_,1.0),(0,0,1),-100*s,kp)
IX,IY=-4.2,-4.35      # kırmızı buzluk (08): kapağı kalkar, içi buz ve şişe
def bz_():
    for x,y,sx,sy in((0,-.225,.86,.03),(0,.225,.86,.03),(-.415,0,.03,.42),(.415,0,.03,.42)): ku((x,y,.28),(sx,sy,.46),'kirmizi',olc=.9)
    ku((0,0,.06),(.84,.44,.03),'kirmizi');f=lambda x,z:bol('buzluk',.5+x/.92,1-z/.62);q([(-.43,-.2412,.05),(.43,-.2412,.05),(.43,-.2412,.51),(-.43,-.2412,.51)],[f(-.43,.02),f(.43,.02),f(.43,.49),f(-.43,.49)])
    q([(-.40,-.21,.40),(.40,-.21,.40),(.40,.21,.40),(-.40,.21,.40)],[bol('buz',*t) for t in T4]);[ku((r5.uniform(-.36,.36),r5.uniform(-.18,.18),.405+r5.uniform(0,.02)),(.05,.045,.04),'buz',don(r5.uniform(0,3))@don(r5.uniform(-.5,.5),0)) for _ in range(34)];[sise(-.30+.12*i,-.08+.16*(i%2),.30,2+i%4,.23,.4*i,9) for i in range(6)]
cevir(bz_,IX,IY,.35);bh=don(.35)@np.array((0,.24,0));par('Buzluk','Kapak',(IX+bh[0],IY+bh[1],.515),don(.35)@np.array((1,0,0)),-78,lambda:cevir(lambda:(ku((0,0,.545),(.88,.50,.06),'kirmizi',pah=.018),boru([(-.10,0,.575),(-.09,0,.61),(.09,0,.61),(.10,0,.575)],.008,'krom',8),ku((0,-.255,.53),(.07,.012,.08),'krom')),IX,IY,.35))
def gz_():
    for s in(-1,1): boru([(s*.24,-.16,0),(s*.24,-.16,.42),(s*.21,.10,.78),(s*.21,.16,0)],.007,'siyah',7)
    for z in(.10,.24,.40): boru([(-.24,-.16,z),(.24,-.16,z)],.005,'siyah',6)
    for x in np.linspace(-.16,.16,5): boru([(x,-.16,.08),(x,-.16,.40)],.004,'siyah',6)
    [ku((0,-.10+.075*i,.33+.12*i),(.42,.030,.44),'kagit',don(-.32,0),pah=.003) for i in range(3)];res('l_gazete',(0,-.172,.47),(1,0,0),(0,0,1),.36,.072)
cevir(gz_,1.55,-4.75,-.5)
BX_,BY_=4.75,5.35;tor((BX_,BY_,0),(0,0,1),[(0,0),(.001,.115),(.012,.118),(.27,.155),(.278,.163),(.284,.158),(.02,.11),(.0201,0)],'galvaniz',22);boru([(BX_-.16,BY_,.27),*yay((BX_-.15,BY_,.26),(BX_,BY_-.20,.12),(BX_+.15,BY_,.26),9),(BX_+.16,BY_,.27)],.004,'celik',6)
p0,p1=np.array((4.30,HY-.22,.30)),np.array((4.42,HY-.03,1.42));boru([p0,p1],.012,'sap',9);n_=p0-p1;n_/=np.linalg.norm(n_);tor(p0-n_*.02,n_,[(0,.016),(.02,.030),(.10,.060),(.30,.105),(.31,0)],'hasir',14)
[ku((3.72+.03*i,HY-.34+.03*i,.18+.355*i),(.50-.06*i,.42,.35),'kutu',don(.12*(-1)**i),pah=.004) for i in range(3)]
# arka duvar: depo kapısı, kara tahta, saat; ön: vitrinde konserve kulesi
ku((.95,HY-.02,1.05),(.98,.04,2.10),'yesil',olc=1.);[ku((.95+s*.50,HY-.025,1.06),(.09,.05,2.16),'raf',olc=1.) for s in(-1,1)];ku((.95,HY-.025,2.16),(1.09,.05,.09),'raf',olc=1.);[ku((.95,HY-.045,z),(.70,.012,h),'yesil',pah=.004,olc=1.) for z,h in((.55,.70),(1.50,.90))];res('l_depo',(.95,HY-.054,1.62),(1,0,0),(0,0,1),.42,.084);tor((1.34,HY-.04,1.02),(0,-1,0),[(0,.028),(.006,.028),(.01,.012),(.04,.012),(.045,.026),(.066,.028),(.078,0)],'pirinc',16)
ku((2.65,HY-.02,1.85),(1.36,.03,.94),'mese',olc=1.);res('tahta',(2.65,HY-.037,1.85),(1,0,0),(0,0,1),1.28,.86);tor((-1.65,HY,2.62),(0,-1,0),[(0,.20),(.04,.20),(.052,.188),(.052,.176),(.03,.174),(.0301,.001,'beyaz')],'ceviz',36);disk((-1.65,HY-.031,2.62),(0,-1,0),.173,'saat',40)
for ad,L_,w,o in(('Akrep',.09,.012,.034),('Yelkovan',.145,.008,.038),('Saniye',.150,.003,.042)): par(ad,'Saat',(-1.65,HY-o,2.62),(0,-1,0),0,lambda L_=L_,w=w,o=o,ad=ad:ku((-1.65,HY-o,2.62+(L_-.03)/2),(w,.002,L_+.03),'kirmizi' if ad=='Saniye' else 'siyah',pah=0.))
for k in range(5):
    for i in range(5-k): konserve(-2.2+.13*(i-(4-k)/2),-HY+.34,WZ0-.034+.106*k,3 if k%2 else 0,math.pi*0)
[kutu(-3.6+.20*i,-HY+.34,WZ0-.034,i%2,.17,.08,.24) for i in range(5)];[sise(3.0+.15*i,-HY+.30+.05*(i%2),WZ0-.034,(3,2,5,0)[i%4],.26,0.,10) for i in range(8)];[kutu(1.4+.22*i,-HY+.34,WZ0-.034,(2,3,6)[i%3],.18,.09,.21) for i in range(5)]
ku((.80,-HY+.012,1.30),(.075,.012,.12),'celik');par('LmbSalon','Lamba',(.80,-HY+.020,1.30),(1,0,0),30,lambda:ku((.80,-HY+.026,1.30),(.011,.014,.024),'beyaz'),oda=0)
# ================ çıktı
import os
if os.environ.get('ACIK'):      # yalnız bakmak için: kapaklar ve çekmeceler açık, bıçak kapalı durumda
    for p in PR:
        if p['tur'] not in('Kapak','Cekmece'): continue
        ix=sorted({i for f in F[p['yuz'][0]:p['yuz'][1]] for i in f});e=np.array(p['e']);e/=np.linalg.norm(e);m=np.array(p['m']);a=math.radians(p['mik']);c_,s_=math.cos(a),math.sin(a);X_=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]);R_=np.eye(3)+s_*X_+(1-c_)*X_@X_
        for i in ix: V[i]=tuple(np.array(V[i])+e*p['mik'] if p['tur']=='Cekmece' else m+R_@(np.array(V[i])-m))
print('parça',len(PR),'yüz',len(F),'üçgen',sum(len(f)-2 for f in F));json.dump(PR,open(K+'parca.json','w'),indent=0);json.dump([l for l in ISIK if l[3]>0],open('/tmp/t/bk_isik.json','w'))
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_BK_Oda');me.from_pydata(V,[],F);at=me.attributes.new('parca','INT','FACE');pn=np.zeros(len(F),np.int32)
for i,p in enumerate(PR): pn[p['yuz'][0]:p['yuz'][1]]=i+1
at.data.foreach_set('value',pn);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('M_BK_Esya'));o=bpy.data.objects.new('SM_BK_Oda',me);bpy.context.scene.collection.objects.link(o);bpy.ops.wm.save_as_mainfile(filepath='/tmp/t/bk.blend')
me=bpy.data.meshes.new('SM_BK_Cam');me.from_pydata([v for f in CAM for v in f],[],[tuple(range(4*i,4*i+4)) for i in range(len(CAM))]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(0,0),(1,0),(1,1),(0,1)]*len(CAM)).ravel());me.materials.append(bpy.data.materials.new('M_BK_Cam'));c=bpy.data.objects.new('SM_BK_Cam',me);bpy.context.scene.collection.objects.link(c);me.transform(__import__('mathutils').Matrix.Scale(100,4));bpy.ops.object.select_all(action='DESELECT');c.select_set(True);bpy.context.view_layer.objects.active=c
bpy.ops.export_scene.fbx(filepath=K+'SM_BK_Cam.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('bitti')
