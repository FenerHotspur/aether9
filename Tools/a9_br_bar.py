# MÜRETTEBAT BARI "THE LONG HOLD": lojmanın sokak yanında, 1. kapı (sahibin medya paketi, resim 38'den esin) -> Paket/Bar/T_BA_Esya.png + /tmp/t/br.blend
#   python3 Tools/a9_br_bar.py;  python3 Tools/a9_oda_pisir.py br pisir     Oda 9,4 x 6,2 x 2,9 m; dünyada (62; 154,3), yaw 0. Kapı -X duvarında, y=+2,19.  Tezgâh -Y yanında.
# Resimden bilerek farklı: gerçek içki markası, dijital kahve makinesi, kurumsal rozet ve "arşiv fotoğrafı" yoktur; duvardakiler bizim çizimlerimizdir. Radyo ve televizyon ayrı modeldir, çalışır (A9ExpeditionIndoor.cpp SetSpec).
h0=open('/home/claude/aether9/Tools/a9_lb_lobi.py',encoding='utf-8').read();exec(h0[:h0.index("cizim('saat'")].replace("Paket/Lobi/","Paket/Bar/").replace("HX,HY,ZT=8.,5.6,3.9","HX,HY,ZT=4.7,3.1,2.9"))
cizim('saat',2420,0,300,300,KREM,saat('CAPE',10,4),70)
Y2=lambda n,W,H,k=1.:cv2.resize(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Yuzey2/'+n+'.png'),(W,H),interpolation=cv2.INTER_AREA).astype('f')*k     # sahibin resminden (a9_yz_parca.py)
def harita(d,e,k):
    d.rectangle([8,8,611,331],outline=(120,104,70),width=3)
    for x in range(8,612,50): d.line([x,8,x,331],fill=(170,190,188),width=1)
    for y in range(8,332,54): d.line([8,y,611,y],fill=(170,190,188),width=1)
    K_=(148,142,96);[d.polygon(P,fill=K_,outline=(110,100,66)) for P in([(60,50),(150,40),(196,70),(160,110),(146,140),(120,130),(92,100)],[(150,160),(190,170),(204,200),(176,280),(162,270),(150,210)],[(286,70),(330,50),(350,84),(322,104),(290,100)],[(290,120),(350,118),(376,160),(346,250),(326,240),(312,176),(286,150)],[(350,50),(500,40),(560,70),(520,120),(470,160),(440,140),(400,130),(356,96)],[(500,210),(556,204),(566,244),(516,250)])]
    P=[(8+i*6,170-88*math.sin(2*math.pi*i/100*1.0)) for i in range(101)];d.line(P,fill=(180,40,30),width=3);[d.ellipse([x-5,y-5,x+5,y+5],fill=(180,40,30)) for x,y in((148,112),(430,120),(330,214),(530,226))]
    d.text((310,312),'WHERE WE LISTEN',font=Fk(24),fill=(60,50,36),anchor='mm')
cizim('harita',2724,0,620,340,(196,208,200),harita,150)
def pano(d,e,k):
    r=np.random.default_rng(5)
    for i,(s,a) in enumerate((('SOFTBALL','ROCKETS 4  PAYROLL 11'),('FOR SALE','one telescope. seen everything'),('SING-ALONG','Thursday. Bring your own key'),('LOST','a bet. Ask Ortiz'),('RIDE TO TOWN','8 pm. Back by launch'),('HOUSE RULES','No countdowns after ten'))):
        x,y=24+150*(i%3),20+140*(i//3);w=int(r.integers(118,136));d.rectangle([x,y,x+w,y+120],fill=((236,230,212),(244,232,170),(222,232,236))[i%3]);d.text((x+w/2,y+20),s,font=Fk(19),fill=(40,40,44),anchor='mm')
        L=a.split();l1=' '.join(L[:len(L)//2+1]);l2=' '.join(L[len(L)//2+1:]);[d.text((x+w/2,y+52+20*j),t,font=GA(16),fill=(60,60,70),anchor='mm') for j,t in enumerate((l1,l2))];d.ellipse([x+w/2-4,y+2,x+w/2+4,y+10],fill=(190,40,30))
cizim('pano',3348,0,470,300,(150,108,66),pano,210)
def tab_(d,e,k): d.rectangle([12,12,787,227],outline=(200,160,84),width=5);d.text((400,92),'THE LONG HOLD',font=GA(82),fill=(236,206,132),anchor='mm');d.text((400,186),'CREW, FAMILIES, AND ANYONE WHO SWEPT TODAY',font=Fk(24),fill=(214,196,150),anchor='mm')
cizim('tabela',1300,960,800,240,(58,28,20),tab_,110)
def fiyat(d,e,k):
    d.text((130,34),'TONIGHT',font=Fk(38),fill=(236,232,216),anchor='mm')
    for i,(a,b_) in enumerate((('COFFEE','5'),('GINGER ALE','10'),('MILK','10'),('BEER, COLD','25'),('BEER, BRAVE','20'),('PIE','ASK'))): d.text((20,84+42*i),a,font=Fk(27),fill=(226,222,206),anchor='lm');d.text((240,84+42*i),b_,font=Fk(27),fill=(236,196,96),anchor='rm')
cizim('fiyat',2104,960,260,340,(30,34,32),fiyat,190)
def etiket(i):
    N=('OLD ORBIT','PAD 9','QUIET SEA','NIGHT SHIFT','TWO MOONS','CAPE RYE');C=((214,200,160),(190,60,40),(60,90,120),(40,40,44),(220,180,90),(150,90,50))[i];kk=(30,26,20) if sum(C)>380 else (232,220,190)
    return lambda d,e,k:(d.rectangle([4,4,115,115],outline=kk,width=2),d.text((60,46),N[i].split()[0],font=Fk(28),fill=kk,anchor='mm'),d.text((60,80),N[i].split()[1],font=Fk(28),fill=kk,anchor='mm'))
for i,C in enumerate(((214,200,160),(190,60,40),(60,90,120),(40,40,44),(220,180,90),(150,90,50))): cizim('et%d'%i,2380+124*i,960,120,120,C,etiket(i),130)
def altlik(d,e,k): d.ellipse([4,4,195,195],fill=(222,208,176),outline=(150,60,40),width=8);d.text((100,86),'HOLD',font=Fk(56),fill=(150,60,40),anchor='mm');d.text((100,136),'AT T-9',font=Fk(30),fill=(150,60,40),anchor='mm')
cizim('altlik',3140,960,200,200,(150,92,56),altlik,190)
n1=lambda h,w,s:gur(h,w,s,1.)[...,0];N=508
bl=np.float32((124,142,138))[None,None]*(1+.06*ncd(N,N,60)+.03*ncd(N,N,1.2)+.03*ncd(N,N,8))[...,None]                       # boyalı briket: 20 x 40 cm
for j in range(4):
    y=j*127;bl[y:y+4]*=.70;bl[y+4:y+6]*=1.10
    for i in range(3): x=(i*254+(127 if j%2 else 0))%508;bl[y:y+127,x:x+4]*=.72
yuzey('briket',2,446,N,N,Y2('briket_ust0',N,N,.94),196);yuzey('briket_a',2,1700-318,508,508,Y2('briket_alt0',508,508,1.02),170);yuzey('briket_b',514,1382,508,508,Y2('briket_alt2',508,508,1.02),170)
xx=np.arange(N);dm=cv2.GaussianBlur(rg.normal(0,1,(N,N)).astype('f'),(0,0),sigmaX=1.6,sigmaY=80);dm/=dm.std();ah=np.float32((38,56,88))[None,None]*(1+.20*dm+.08*ncd(N,N,30))[...,None]
for k_ in range(5): x_=int(k_*101.6);ah[:,x_:x_+101]*=1+.10*rg.normal();ah[:,x_:x_+4]*=.35
yuzey('lambri',514,446,N,N,Y2('lambri',N,N,.86),104)
dy_=cv2.GaussianBlur(rg.normal(0,1,(N,N)).astype('f'),(0,0),sigmaX=80,sigmaY=1.8);dy_/=dy_.std();tz=np.float32((40,72,128))[None,None]*(1+.14*dy_+.06*ncd(N,N,40))[...,None]
for _ in range(16): cv2.ellipse(tz,(int(rg.integers(40,460)),int(rg.integers(40,460))),(24,24),0,0,360,tuple(float(v)*.72 for v in(40,72,128)),2,cv2.LINE_AA)
yuzey('tezgah',1026,446,N,N,tz,72)
kr=np.zeros((N,N,3),'f')
for j in range(4):
    for i in range(4): c_=np.float32((132,150,164) if (i+j)%2 else (62,70,82))*(1+.06*rg.normal());t_=c_[None,None]*(1+.07*ncd(127,127,14)+.05*ncd(127,127,1.6))[...,None];t_[:2]*=.7;t_[:,:2]*=.7;kr[j*127:j*127+127,i*127:i*127+127]=t_
yuzey('karo',1538,446,N,N,Y2('parke',1016,551,.80)[:,:],104) if 0 else yuzey('karo',2560,1536,1016,508,Y2('parke',1016,508,.80),100)
tv=np.float32((176,186,190))[None,None]*(1+.03*ncd(N,N,60))[...,None]*np.ones((N,N,1),'f')
for _ in range(1500): cv2.circle(tv,(int(rg.integers(N)),int(rg.integers(N))),int(rg.integers(1,3)),(134,144,150),-1,cv2.LINE_AA)
for k_ in(0,254): tv[k_:k_+5]*=.62;tv[:,k_:k_+5]*=.62
yuzey('tavan',2050,446,N,N,np.vstack([np.hstack([Y2('tavan%d'%(2*j+i),254,254) for i in range(2)]) for j in range(2)]),220);yuzey('menfez',1026,1382,254,254,Y2('menfez',254,254),170);yuzey('anahtar',1284,1382,152,146,Y2('anahtar',152,146,1.15),90);yuzey('ust_cita',1440,1382,1016,45,Y2('cita',1016,45,.95),96);yuzey('supurgelik',1440,1432,1016,82,Y2('supurge',1016,82,1.1),120)
kaz=lambda h,w:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=26,sigmaY=.7)*.4
ES={}
RN=(('celik',(176,178,174),66,0,kaz),('gri',(112,120,114),130,.15,None),('koyu',(40,38,36),150,.1,None),('siyah',(22,22,23),90,0,None),('deri',(122,38,24),84,.22,None),('beyaz',(222,220,208),110,0,None),('pirinc',(172,138,74),76,.05,kaz),('ceviz',(92,56,34),112,.08,None),('ahsap',(116,74,44),110,.05,None),('kirmizi',(166,36,28),100,.1,None),('sise0',(74,40,14),62,0,None),('sise1',(24,54,30),62,0,None),('sise2',(168,112,44),62,0,None),('sise3',(150,164,160),62,0,None),('cam',(150,166,166),62,0,None),('kahve',(44,26,16),70,0,None),('havlu',(214,212,200),220,.05,None),('kagit',(226,222,206),205,.05,None),('formika',(208,204,186),96,.12,None),('kapi',(86,104,100),130,.15,None),('mantar',(156,120,78),220,0,None))
for i,(ad,c,p,as_,uz) in enumerate(RN): koy(ad,c,2 if 0 else (i%5)*254,960+212*(i//5),250,208,p,as_,.05,uz)
cizim('isik',3500,620,300,100,(255,214,140),lambda d,e,k:e.rectangle([0,0,300,100],fill=255),30);cizim('amber',3500,730,300,100,(236,150,54),lambda d,e,k:e.rectangle([0,0,300,100],fill=120),62)
cizim('cikis',3500,840,300,110,(24,60,40),lambda d,e,k:(d.text((150,55),'EXIT',font=Fk(80),fill=(170,255,190),anchor='mm'),e.text((150,55),'EXIT',font=Fk(80),fill=250,anchor='mm')),120)
A[:,:,3]=np.where((A[:,:,3]>40)&(A[:,:,3]<62),62,A[:,:,3]);cv2.imwrite(K+'T_BA_Esya.png',A[:2048])
def bol(ad,a,b,k=2): x,y,w,h=Y.get(ad) or Y[dict(kehribar='pirinc').get(ad,'koyu')];return((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/2048)
exec(h0[h0.index('exec(k0[k0.index("def don(a)")'):h0.index("dose_('terra'")])
# ---- kabuk
dose_('karo',(-HX,-HY,0),(1,0,0),(0,1,0),2*HX,2*HY,3.4,1.84);izgara('tavan',(-HX,HY,ZT),(1,0,0),(0,-1,0),2*HX,2*HY,1.2)          # parke: sahibin son zemin listesi bara tahta yazar
dose_('lambri',(-HX,-HY,0),(1,0,0),(0,0,1),7.4,ZT,1.34,1.45)
def briket(o,u,L):                                                          # iki tonlu briket (resim): altı zeytin, üstü krem; süpürgelik lastik
    o=np.array(o,float);dose_('briket_a',o,u,(0,0,1),L,.8,.8,.8);dose_('briket_b',o+(0,0,.8),u,(0,0,1),L,.4,.8,.8);dose_('briket',o+(0,0,1.2),u,(0,0,1),L,ZT-1.2,.8,.8)
briket((-HX+7.4,-HY,0),(1,0,0),2*HX-7.4);briket((HX,HY,0),(-1,0,0),2*HX);briket((HX,-HY,0),(0,1,0),2*HY);briket((-HX,HY,0),(0,-1,0),2*HY)
for o,u,L in(((HX,HY-.012,0),(-1,0,0),2*HX),((HX-.012,-HY,0),(0,1,0),2*HY),((-HX+.012,1.6,0),(0,-1,0),4.7)): dose_('supurgelik',o,u,(0,0,1),L,.12,1.5,.12)
q([(3.1,.2,ZT-.004),(3.7,.2,ZT-.004),(3.7,-.4+.0,ZT-.004),(3.1,-.4,ZT-.004)],[bol('menfez',*t) for t in((0,0),(1,0),(1,1),(0,1))]);res('anahtar',[(-HX+.012,1.50,1.18),(-HX+.012,1.36,1.18),(-HX+.012,1.36,1.315),(-HX+.012,1.50,1.315)])
ku((HX-.14,-HY+.14,ZT/2),(.28,.28,ZT),'gri');ku((-HX+7.4,-HY+.03,ZT/2),(.08,.07,ZT),'ceviz')
# kapı (-X, y 2,19) ve çıkış tabelası
ku((-HX+.03,2.19,1.05),(.06,1.06,2.14),'koyu');ku((-HX+.05,2.19,1.04),(.05,.94,2.06),'kapi');ku((-HX+.09,1.80,1.02),(.05,.05,.14),'celik');ku((-HX+.078,2.19,.26),(.01,.80,.40),'celik')
def dx(ad,s,y,w,z,h,c='koyu',o=.025): ku((s*(HX-o/2),y,z+h/2),(o,w+.05,h+.05),c);X=s*(HX-o-.002);res(ad,[(X,y+s*w/2,z),(X,y-s*w/2,z),(X,y-s*w/2,z+h),(X,y+s*w/2,z+h)])
def dy(ad,x,w,z,h,s=1,c='koyu',o=.022): Y_=s*(HY-o/2);ku((x,Y_,z+h/2),(w+.05,o,h+.05),c);Y_=s*(HY-o-.002);res(ad,[(x-s*w/2,Y_,z),(x+s*w/2,Y_,z),(x+s*w/2,Y_,z+h),(x-s*w/2,Y_,z+h)])
dx('cikis',-1,2.19,.40,2.26,.147,'gri',.05);dx('cizim3',-1,.55,.76,1.45,.557,'siyah');dx('harita',1,.75,1.45,1.35,.795,'ceviz');dx('cizim0',1,2.32,.66,1.45,.484,'siyah');dx('saat',1,-.62,.34,2.02,.34,'siyah')
dy('pano',2.9,.94,1.30,.60,1,'ceviz');dy('cizim1',-1.6,.66,1.45,.484,1,'siyah');dy('cizim2',.55,.66,1.45,.484,1,'siyah')
# arka tezgâh ve içki rafı
BY=-HY
ku((-1.35,BY+.26,.42),(5.0,.52,.84),'ceviz');ku((-1.35,BY+.27,.875),(5.06,.56,.05),'tezgah');ku((-1.35,BY+.555,.875),(5.06,.012,.055),'celik')
for i in range(8): x=-3.55+.63*i;ku((x,BY+.527,.44),(.57,.014,.70),'ahsap');ku((x+.20,BY+.54,.62),(.018,.016,.12),'celik')
for x in(-3.86,-1.35,1.16): ku((x,BY+.12,1.62),(.07,.24,1.44),'ceviz')
ku((-1.35,BY+.13,2.36),(5.12,.30,.16),'ceviz');ku((-1.35,BY+.29,2.30),(5.12,.03,.10),'ahsap')
for x0 in(-2.605,-.095):
    for z in(1.34,1.76): ku((x0,BY+.12,z),(2.42,.21,.012),'cam')
    for dx_ in(-.7,0,.7): tor((x0+dx_,BY+.15,2.278),(0,0,-1),[(0,.04,'pirinc'),(.012,.038,'pirinc'),(.013,.032,'isik'),(.014,.002,'isik')],'isik',12)
g=np.random.default_rng(38)
def sise(x,y,z,i,h=.27): c='sise%d'%[0,1,2,3,0,2][i];r=.034;tor((x,y,z),(0,0,1),[(0,r-.004),(.006,r),(h*.60,r),(h*.72,.014),(h*.93,.013),(h*.94,.016,'siyah' if i%2 else 'pirinc'),(h,.016),(h+.001,.001)],c,12);R_=r+.0012;n=5;[q([(x+R_*math.sin(a),y+R_*math.cos(a),z+h*.16),(x+R_*math.sin(b_),y+R_*math.cos(b_),z+h*.16),(x+R_*math.sin(b_),y+R_*math.cos(b_),z+h*.50),(x+R_*math.sin(a),y+R_*math.cos(a),z+h*.50)][::-1],[bol('et%d'%i,*t) for t in((1-j/n,1),(1-(j+1)/n,1),(1-(j+1)/n,0),(1-j/n,0))][::-1]) for j in range(n) for a,b_ in[(-.95+1.9*j/n,-.95+1.9*(j+1)/n)]]
def kadeh(x,y,z,h=.12,r=.032): tor((x,y,z),(0,0,1),[(0,r*.86),(h,r),(h,r-.003),(.012,r*.8)],'cam',12)
for x0,z,tur in((-3.72,1.766,0),(-1.22,1.766,0),(-1.22,1.346,1),(-3.72,1.346,2)):
    x=x0+.10
    while x<x0+2.25:
        if tur==2: kadeh(x,BY+.09,z);kadeh(x+.03,BY+.17,z);x+=.105
        else: sise(x,BY+.10+.03*g.random(),z,int(g.integers(6)),.25+.05*g.random());x+=.095+(.14 if g.random()<.16 else 0)
for x in np.arange(-.35,.95,.10): sise(x,BY+.14,.90,int(g.integers(6)),.29)
yer(lambda:[ku((0,0,.012+.022*i),(.30,.22,.02),'havlu') for i in range(5)],-1.05,BY+.28,.90,.08);dy('fiyat',1.62,.52,1.40,.68,-1,'ceviz')
# asıl tezgâh: ön yüz ceviz, üstü cilalı, kenarı oluklu krom; uçta yuvarlak
ku((-.95,-1.45,.50),(5.5,.50,1.0),'ceviz');[ku((-3.55+.66*i,-1.195,.55),(.60,.012,.78),'ahsap') for i in range(9)]
P=[(-3.72,-1.02),(1.72,-1.02)]+[(1.72+.38*math.sin(a),-1.40+.38*math.cos(a)) for a in np.linspace(.25,math.pi-.25,7)]+[(1.72,-1.78),(-3.72,-1.78)]
CX_,CY_=-1.,-1.40;tb=lambda p:bol('tezgah',((p[0]+3.8)*.55)%1.,(p[1]+1.8)/.8)
xs=np.linspace(-3.72,1.72,8)
for a,b_ in zip(xs[:-1],xs[1:]): q([(a,-1.78,1.10),(b_,-1.78,1.10),(b_,-1.02,1.10),(a,-1.02,1.10)],[bol('tezgah',*t) for t in((0,1),(1,1),(1,0),(0,0))]);q([(a,-1.02,1.03),(b_,-1.02,1.03),(b_,-1.78,1.03),(a,-1.78,1.03)],[bol('ceviz',*t) for t in((0,1),(1,1),(1,0),(0,0))])
uc=P[1:10];[q([(1.72,-1.40,1.10),uc[i+1]+(1.10,),uc[i]+(1.10,)],[bol('tezgah',.5,.5),bol('tezgah',.5+.4*math.cos(i),.5),bol('tezgah',.5,.5+.4*math.sin(i))]) for i in range(len(uc)-1)]
for i in range(len(P)):
    a,b_=P[i],P[(i+1)%len(P)]
    for z0,z1,o in((1.03,1.052,.004),(1.052,1.056,-.002),(1.056,1.078,.004),(1.078,1.082,-.002),(1.082,1.102,.004)):
        n_=np.array((b_[1]-a[1],-(b_[0]-a[0])));n_=-n_/np.linalg.norm(n_)*o;q([(b_[0]+n_[0],b_[1]+n_[1],z0),(a[0]+n_[0],a[1]+n_[1],z0),(a[0]+n_[0],a[1]+n_[1],z1),(b_[0]+n_[0],b_[1]+n_[1],z1)],[bol('celik',*t) for t in((0,1),(1,1),(1,0),(0,0))])
boru([(-3.68,-1.06,.20),(1.75,-1.06,.20)],.022,'pirinc',8);[boru([(x,-1.06,.20),(x,-1.19,.20)],.014,'pirinc',6) for x in(-3.5,-1.7,.1,1.6)]
for x,y in((-3.2,-1.25),(-1.95,-1.2),(-.4,-1.28),(1.25,-1.22)): q([(x-.05,y-.05,1.1025),(x+.05,y-.05,1.1025),(x+.05,y+.05,1.1025),(x-.05,y+.05,1.1025)],[bol('altlik',*t) for t in((0,1),(1,1),(1,0),(0,0))])
kul(-2.6,-1.30,1.101);kul(.55,-1.26,1.101);bardak(-1.95,-1.2,1.104);kadeh(1.25,-1.22,1.104,.13)
def tabure():
    tor((0,0,0),(0,0,1),[(0,.21),(.012,.21),(.05,.06),(.06,.030),(.66,.030)],'celik',18);n=18;boru([(.19*math.cos(2*math.pi*i/n),.19*math.sin(2*math.pi*i/n),.30) for i in range(n+1)],.011,'celik',6);[boru([(.02*math.cos(a),.02*math.sin(a),.30),(.19*math.cos(a),.19*math.sin(a),.30)],.008,'celik',5) for a in(0,2.1,4.2)]
    tor((0,0,.66),(0,0,1),[(0,.19,'celik'),(.02,.20,'deri'),(.075,.205),(.10,.185),(.108,.10),(.110,.002)],'deri',20);[boru([(-.17,s*.13,.68),(-.235,s*.13,.74),(-.25,s*.13,.95)],.012,'celik',6) for s in(1,-1)];ku((-.255,0,1.0),(.05,.36,.26),'deri',np.array(((.985,0,.174),(0,1,0),(-.174,0,.985))))
for i,a in enumerate((-96,-82,-90,-104,-60)): yer(tabure,-3.15+1.08*i,-.62,0,math.radians(a))
# üç masa
def ust(L,W): ku((0,0,.735),(L,W,.035),'formika');ku((0,0,.735),(L+.014,W+.014,.024),'celik');tor((0,0,0),(0,0,1),[(0,.24),(.015,.24),(.05,.05),(.06,.035),(.70,.035),(.72,.12)],'siyah',14)
for x,y,L in((-1.55,1.62,1.1),(.65,1.62,1.1),(2.95,1.55,1.1)):
    yer(lambda:ust(L,.72),x,y);kul(x+.22,y+.14,.753)
    for s in(1,-1): yer(lambda:sandalye('deri'),x+s*.86,y+.02*s,0,math.radians(180 if s>0 else 0))
bardak(-1.85,1.50,.753);kadeh(2.72,1.42,.753,.13);q([(.45,1.50,.7535),(.55,1.50,.7535),(.55,1.60,.7535),(.45,1.60,.7535)],[bol('altlik',*t) for t in((0,1),(1,1),(1,0),(0,0))])
# kahve köşesi: cam demlik, sıcak tabla, kâğıt bardak yok; askılık; çöp
ku((HX-.30,-1.75,.42),(.56,1.30,.84),'ceviz');ku((HX-.31,-1.75,.86),(.60,1.34,.04),'formika');ku((HX-.28,-2.05,.92),(.26,.30,.08),'gri');tor((HX-.28,-2.05,.96),(0,0,1),[(0,.075,'kahve'),(.07,.085,'kahve'),(.071,.084,'cam'),(.12,.055,'cam'),(.15,.05,'siyah'),(.165,.05),(.166,.002)],'cam',16);boru([(HX-.36,-2.05,1.10),(HX-.44,-2.05,1.08),(HX-.43,-2.05,.99)],.011,'siyah',6);[bardak(HX-.24,-1.72+.11*i,.88) for i in range(4)];ku((HX-.26,-1.30,.91),(.16,.12,.06),'kagit')
tor((HX-.35,-.72,0),(0,0,1),[(0,.13),(.45,.15),(.46,.13,'siyah')],'gri',16)
tor((-HX+.40,1.10,0),(0,0,1),[(0,.18),(.03,.17),(.04,.022),(1.70,.018),(1.74,.03),(1.76,.004)],'ceviz',14);[boru([(-HX+.40,1.10,1.62),(-HX+.40+.10*math.cos(a),1.10+.10*math.sin(a),1.66),(-HX+.40+.15*math.cos(a),1.10+.15*math.sin(a),1.74)],.009,'pirinc',5) for a in(0,1.57,3.14,4.71)];tor((-HX+.53,1.10,1.70),(0,0,1),[(0,.15,'deri'),(.012,.15),(.02,.09),(.11,.08),(.12,.002)],'ahsap',16)
# dart tahtası
tor((-3.0,HY-.05,1.73),(0,-1,0),[(0,.25,'siyah'),(.03,.25,'siyah'),(.031,.225,'mantar'),(.032,.17,'kirmizi'),(.0325,.155,'mantar'),(.033,.10,'siyah'),(.0335,.092,'mantar'),(.034,.02,'kirmizi'),(.0345,.001,'kirmizi')],'siyah',24);[boru([(-3.0+a,HY-.08,1.73+b_),(-3.0+a*1.02,HY-.16,1.735+b_)],.004,'pirinc',5) for a,b_ in((.05,.09),(-.10,-.03),(.31,-.12))]
# asma lambalar: kehribar cam
ISK=[];LX=((-3.1,-1.35),(-1.3,-1.35),(.5,-1.35),(-.45,1.62),(2.0,1.6))
for x,y in LX:
    boru([(x,y,ZT),(x,y,2.13)],.006,'siyah',5);tor((x,y,2.14),(0,0,-1),[(0,.03,'pirinc'),(.04,.045,'pirinc'),(.05,.06,'amber'),(.09,.15,'amber'),(.15,.18,'amber'),(.20,.165,'amber'),(.20,.155,'isik'),(.12,.10,'isik'),(.10,.002,'isik')],'amber',20);ISK.append((x,y,1.90,1.))
ku((3.3,-1.1,ZT-.012),(1.2,.30,.02),'beyaz')
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_BA_Oda").replace("M_AO_Esya","M_BA_Esya").replace("/tmp/t/ao.blend","/tmp/t/br.blend"))
json.dump(ISK+[(-2.6,BY+.32,2.20,.45),(-.1,BY+.32,2.20,.45),(3.3,-1.1,2.80,.55)],open('/tmp/t/br_isik.json','w'))
# dışarıdaki tabela: kapının yanında duvara vidalı boyalı tahta, üstünde küçük lamba (Paket/Dis/SM_BA_Tabela + T_DV_Bar; yer: kapı ortası, yüz -X)
x,y,w,h=Y['tabela'];tb_=A[y:y+h,x:x+w].copy();V.clear();F.clear();U.clear();A=np.zeros((512,1024,4),'uint8');A[:]=(120,128,122,170);A[2:2+h,2:2+w]=tb_;A[2:2+h,2:2+w,3]=150;S_=1024;Y['tabela']=(2,2,w,h)
for i,(n_,c_,a_) in enumerate((('ceviz',(52,34,24),150),('siyah',(30,30,32),130),('isik',(226,214,180),120))): A[260:500,2+254*i:250+254*i,:3]=np.clip(np.float32(c_[::-1])*(1+.05*gur(240,248,6,1.)[...,:1]),0,255);A[260:500,2+254*i:250+254*i,3]=a_;Y[n_]=(2+254*i,260,248,240)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/1024,(y+k+min(max(b,0),1)*(h-2*k))/512)
cv2.imwrite('/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/T_DV_Bar.png',A)
ku((-.03,0,2.62),(.05,1.66,.52),'ceviz');q([(-.057,.80,2.38),(-.057,-.80,2.38),(-.057,-.80,2.86),(-.057,.80,2.86)],[bol('tabela',*t) for t in((0,1),(1,1),(1,0),(0,0))]);boru([(0,0,2.98),(-.22,0,3.02),(-.26,0,2.97)],.010,'siyah',6);tor((-.26,0,3.0),(0,0,-1),[(0,.03),(.03,.05),(.08,.10),(.078,.09,'isik'),(.05,.002,'isik')],'siyah',14)
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_BA_Tabela');me.from_pydata([tuple(100*c for c in p) for p in V],[],F);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([(u,1-v) for t in U for u,v in t]).ravel());me.materials.append(bpy.data.materials.new('DV_Bar'));o=bpy.data.objects.new('SM_BA_Tabela',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_BA_Tabela.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('tabela',sum(len(f)-2 for f in F))
