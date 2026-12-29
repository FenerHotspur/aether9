"""A9_SPACE_089 yüzdürme halkası, sahibin resminden (Kurtarma_sahip/089). Halka kapsülün çevresine takılır: iç çap, kapsülün 3,91 m'lik çapına (Smithsonian, BP kapsül ölçüsü) göre 3,95 m. Boru kalınlığı tahmindir; resimdeki oran bu çapta 1,5 m'lik boru ederdi."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from a9_ur import *
RI,A_=1.975,.36;RM=RI+A_;NS=8
def boy(t): d=min((t*NS/(2*pi))%1,1-(t*NS/(2*pi))%1)*2*pi*RM/NS;return 1-.040*math.exp(-(d/.028)**2)+.012*math.exp(-((d-.16)/.12)**2)
def yz(t,w,d=0.):      # t: halka açısı, w: boru açısı (0 dışarı, pi/2 yukarı)
    a=A_*boy(t);return V(((RM+(a+d)*C(w))*C(t),(RM+(a+d)*C(w))*S(t),A_*.93+(a*.93+d)*S(w)))
def kur():
    mal=dict(turuncu=malzeme('turuncu',(.62,.285,.035),.52,0.,('bez',.0024,2.6,.0016),.12,cizik=.3,olcek=.5,kirk=.40,kir=(.30,.22,.13),kab=2),kaucuk=malzeme('kaucuk',(.030,.031,.034),.62,0.,('bez',.0020,7.,.0007),.18,cizik=.35,olcek=1.5,kirk=.35,kir=(.13,.125,.115)),pirinc=malzeme('pirinc',(.36,.235,.095),.38,1.,('halka',600.,0.),.16,cizik=.4,olcek=5,kirk=.5,kir=(.075,.05,.03)),tirtil=malzeme('tirtil',(.36,.235,.095),.40,1.,('tirtil',.0042),.12,olcek=5,kirk=.4,kir=(.075,.05,.03)),
        celik=malzeme('celik',(.38,.37,.35),.34,1.,None,.10,cizik=.4,olcek=4,kirk=.3),halat=malzeme('halat',(.55,.47,.34),.9,0.,('halat',.011,.052),.14,olcek=2,kirk=.35),haki=malzeme('haki',(.115,.105,.055),.90,0.,('dokuma',.0034,.0062,0,None),.16,olcek=3,kirk=.3),koyu=malzeme('koyu',(.085,.055,.045),.55,1.,None,.2,olcek=4,kirk=.4))
    g=Parca('SM_A9_SPACE_089_Halka');g.sira=9e9;NT,NW=176,30
    for s in range(NS):      # sekiz bölme, her biri ayrı doku adası; iki yarıya da bölünür
        for y in range(2):
            t0=2*pi*s/NS;w0=-pi/2+y*pi;L=RM*2*pi/NS;F=lambda u,v:(yz(t0+u*2*pi/NS,w0+v*pi),((u+s)*L,(v+y)*pi*A_));g.yuzey(F,NT//NS,NW//2,'turuncu')
    def yama(t,w,en,boy_,k,m='kaucuk',nu=10,nv=10,yo=1.6,yuv=6.,burma=0.):      # yuvarlatılmış köşeli yama; yüzeye oturur, kenarı pahlı
        def F(u,v):
            x,y=2*u-1,2*v-1;e=max(abs(x),abs(y));q=(abs(x)**yuv+abs(y)**yuv)**(1/yuv) if e>1e-6 else 1;x,y=x*e/q,y*e/q;d=k*(1 if e<.93 else .05);X,Y=x*en/2,y*boy_/2;return yz(t+X/(RM+A_*C(w)),w+Y/A_,d),(X,Y)
        g.yuzey(F,nu,nv,m,yo)
    for s in range(NS):
        t=2*pi*(s+.5)/NS      # kauçuk bant: bölmenin ortasında, boruyu sarar
        def F(u,v): a=(u-.5)*.17;e=abs(u-.5)*2;return yz(t+a/RM,v*2*pi,.0045*(1 if e<.95 else .1)),(a,v*2*pi*A_)
        g.yuzey(F,6,40,'kaucuk',1.2)
        for q in(-1,1): g.boru([yz(t+q*.068/RM,w,.0052) for w in np.linspace(0,2*pi,49)[:-1]],.0010,'halat',4,True,yo=.4)
    TD=[2*pi*(s+.25+.5*k)/NS for s in range(NS) for k in(0,1)][::1]
    hd=[]
    for t in TD:      # D halkası: iki perçinli kauçuk dil, içinden halat geçer
        yama(t,.02,.17,.34,.0050);yama(t,.10,.080,.20,.0095,yo=1.8,nu=6,nv=8)
        for w in(.34,-.26): p=yz(t,w,.006 if w<0 else .010);n=(yz(t,w,1)-yz(t,w)).normalized();g.torna([(0,.007),(.006,.0063),(.0105,.004),(.0125,0),(.0125,-.003)],'celik',16,p,n,2.)
        p=yz(t,-.10,.018);tt=V((-S(t),C(t),0));z=V((0,0,1));n=V((C(t),S(t),0));DL=[p+tt*x+z*y+n*.006*(1 if y<0 else 0) for x,y in [(-.034,.018),(0,.018),(.034,.018)]+[(.040*C(q),-.004-.046*S(q)) for q in np.linspace(.15,pi-.15,13)]];g.boru(DL,.0060,'celik',10,True,yo=1.8);g.yuzey(lambda u,v:(p+tt*(u-.5)*.050+(z*(C(v*pi*1.4))+n*S(v*pi*1.4))*.0105+z*.018,((u-.5)*.05,v*.05)),2,8,'kaucuk',1.6,cift=1);hd.append(p-z*.028+n*.006)
    # can halatı: her halkadan geçer, arada sarkar ama boruya gömülmez
    L=[];N=14;M_=len(hd)
    for i in range(M_):
        a,b=hd[i],hd[(i+1)%M_];ta,tb=TD[i],TD[(i+1)%M_]+(2*pi if i==M_-1 else 0)
        for k in range(N): f=k/N;t=ta+(tb-ta)*f;z=a.z+(b.z-a.z)*f-.085*S(pi*f)**1.0;ww=math.asin(max(-.98,min(.98,(z-A_*.93)/(A_*.93))));L.append(yz(t,ww,.0135+.008*(1-S(pi*f))))
    g.sira=.7;g.boru(L,.0110,'halat',8,True,yo=1.0);g.sira=9e9
    # supaplar: iki dolum, bir tahliye. Büyük kapaklar ayrı parça, çevrilir
    nes=[g];ks=[]
    for i,(t,w) in enumerate(((2*pi*.08,1.18),(2*pi*.58,1.18))):
        p=yz(t,w);n=(yz(t,w,1)-p).normalized();
        def F(u,v,t=t,w=w): r=.105*u;a=v*2*pi;return yz(t+r*C(a)/(RM+A_*C(w)),w+r*S(a)/A_,.006*(1 if u<.93 else .1)+.012*math.exp(-((r-.058)/.016)**2)),(r*C(a),r*S(a))
        g.yuzey(F,10,36,'kaucuk',1.8);q=p+n*.010;g.torna([(.058,0),(.060,.002),(.060,.016),(.056,.019),(.040,.019)],'pirinc',6,q,n,2.6);g.torna([(.040,.019)]+[(.0405+(.0022 if j%2 else 0),.019+.0036*j) for j in range(1,7)]+[(.030,.044),(.030,.020),(0,.020)],'pirinc',36,q,n,2.6)
        k=Parca(f'SM_A9_SPACE_089_Kapak{i+1}',q+n*.034);k.torna([(.0495,0),(.0525,.002)],'pirinc',44,q+n*.030,n,2.6);k.torna([(.0525,.002),(.0525,.022)],'tirtil',44,q+n*.030,n,2.6);k.torna([(.0525,.022),(.0500,.0255),(0,.0265)],'pirinc',44,q+n*.030,n,2.6);k.torna([(.041,0),(.041,.018),(0,.018)],'pirinc',36,q+n*.031,n,1.);k.torna([(.013,0),(.013,.006),(.0165,.007)],'pirinc',24,q+n*.0560,n,2.6);k.torna([(.0165,.007),(.0165,.016)],'tirtil',24,q+n*.0560,n,2.6);k.torna([(.0165,.016),(.014,.0185),(0,.019)],'pirinc',24,q+n*.0560,n,2.6);nes.append(k)
        e=V((-S(t),C(t),0));A,B=q+n*.0605+e*.0175,q+n*.010+e*.066;u2=n.cross(e);N=9      # emniyet zinciri: kapakla gövde arasında
        cp=[A+(B-A)*f+e*.035*S(pi*f) for f in np.linspace(0,1,N+1)]
        for j in range(N): a,b=cp[j],cp[j+1];d=(b-a).normalized();c=(a+b)/2;x=u2 if j%2 else u2.cross(d).normalized();hb=(b-a).length*.72;g.boru([c+d*hb*C(h)*.95+x*.0052*S(h) for h in np.linspace(0,2*pi,11)[:-1]],.0016,'pirinc',5,True,yo=2.)
    t,w=2*pi*.115,1.0;p=yz(t,w);n=(yz(t,w,1)-p).normalized();yama(t,w,.13,.13,.005,yuv=2.2);g.torna([(.030,0),(.030,.010),(.024,.012),(.024,.022),(.028,.024),(.028,.034),(.020,.038),(.010,.039),(.010,.050),(.006,.053),(0,.053)],'pirinc',28,p+n*.004,n,2.6)
    # kapsüle bağlayan sekiz alt kolon, tokalı
    for s in range(NS):
        t=2*pi*(s+.5)/NS+.16;yama(t,-1.95,.15,.20,.0052,nu=8,nv=8);tt=V((-S(t),C(t),0));n=V((C(t),S(t),0));P0=yz(t,-1.85,.008);P=[P0,yz(t,-2.05,.010),yz(t,-2.25,.012)-V((0,0,.004)),yz(t,-2.35,.014)-V((0,0,.03)),yz(t,-2.35,.0)-n*.01-V((0,0,.10)),yz(t,-2.35,.0)-n*.012-V((0,0,.19))];s_=[0.];[s_.append(s_[-1]+(P[i+1]-P[i]).length) for i in range(5)]
        for q in(0,1): g.yuzey(lambda u,v,q=q:(P[min(int(v*5),4)].lerp(P[min(int(v*5),4)+1],v*5-min(int(v*5),4))+tt*(u-.5)*.048*(1 if q else -1)-n*(.0014*(1 if q else -1)),((u-.5)*.048,s_[-1]*v)),2,10,'haki',1.8)
        c=P[-1]-V((0,0,.010));z=V((0,0,1));g.boru([c+tt*x+z*y for x,y in((-.032,.016),(.032,.016),(.032,-.020),(-.032,-.020))],.0034,'koyu',7,True,yo=2.);g.boru([c+tt*-.032,c+tt*.032],.0030,'koyu',7,yo=2.);g.boru([c+z*.016,c-z*.024-n*.006],.0026,'koyu',6,yo=2.)
    ob=[q.nesne(mal) for q in nes];cx=[]
    for s in range(16):
        a,b=2*pi*s/16,2*pi*(s+1)/16;cx.append(ucx(ob[0],s,[((RM+A_*C(w)*1.02)*C(t),(RM+A_*C(w)*1.02)*S(t),A_*.93*(1+S(w))) for t in(a,b) for w in np.linspace(0,2*pi,9)[:-1]]))
    return ob,cx,mal
KART=dict(id='A9_SPACE_089',ad='Yüzdürme halkası',kaynak_resim='Kaynak_Varliklar/Uzay/Kurtarma_sahip/089_yuzdurme_halkasi.jpg',donem='1960-1969')
GORUS=[(24,24,(0,0,0),4.2,75),(112,30,(.56,.30,.14),.42,75)]
if __name__=='__main__': calis('A9_SPACE_089',kur,KOK+'/Kaynak_Varliklar/Uretim/A9_SPACE_089',KART,GORUS,int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 4096)
