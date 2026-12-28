# VİNÇÇİNİN EVİ, içi (CV): küçük çiftliğin ahşap evi -> Florida/Ciftlik/{T_CV_Esya,T_CV_Kabart}.png, parca.json, /tmp/t/cv.blend, cv_isik.json
#   python3 Tools/a9_cv_oda.py;  python3 Tools/a9_oda_pisir.py cv bak cikti.jpg gun "x,y,z,yaw,egim,mm|...";  python3 Tools/a9_oda_pisir.py cv pisir 32
# Sahip, 28 Aralık 2026 18:48 (görev) ve 18:53 (on resim: Florida/Ciftlik/sahip). Biçim ve boşluklar 01'in dört görünüşünden, mobilya 02 ve 03'ten.
# Eksen: metre, +Z yukarı, ön yüz -Y (veranda). İç ölçü 10,2 x 7,1 x 2,60 m. Oturma x -5,1..1,9 y -3,55..-,25; mutfak x -1,75..2,45 y -,15..3,55; yatak x -5,1..-1,85 y -,15..3,55; banyo x 2,55..5,1 y ,95..3,55.
# Ön sağdaki oda Earl'ün oğlunundur: kapısı kapalı, perdeleri çekili, sebebi söylenmez. Yer ve ölçü KURGUDUR.
z_=open('/home/claude/aether9/Tools/a9_bz_oda.py',encoding='utf-8').read();HGK=open('/home/claude/aether9/Tools/a9_hg_oda.py',encoding='utf-8').read();i=z_.index('# ================ yazıhane')
z1=z_[:i].replace("'Florida/Benzinci/').replace(","'Florida/Ciftlik/').replace(",1).replace('T_BZ_','T_CV_').replace("cv2.imread(KS+'0","cv2.imread(R0+'Kaynak_Varliklar/Florida/Benzinci/sahip/0")
z1=z1.replace("cv2.imwrite(K+'T_CV_Esya.png'","DOKU_();cv2.imwrite(K+'T_CV_Esya.png'")
def DOKU_():
    CS=R0+'Kaynak_Varliklar/Florida/Ciftlik/sahip/';w=1020;yy,xx=np.mgrid[0:w,0:w].astype('f')
    # zemin: 9 cm'lik çam tahtası, basılan yerde matlaşmış. Kaynak: bakkalın meşesinin damarı (sahibin resmi), rengi bal
    t=isiksiz(cv2.resize(RM['mese'],(w,w),interpolation=cv2.INTER_AREA),70);s=w//20;ton=np.repeat(rg.normal(0,1,20),s+1)[:w];dz=np.minimum(xx%s,s-1-xx%s);bo=np.zeros((w,w),'f')
    for k in range(20): y0=int(rg.integers(80,w-80));bo[y0-1:y0+2,k*s:k*s+s]=1
    t=t*np.float32((.84,.92,.98))*(1+.055*ton[None,:,None])*(1-.55*(dz<1.6))[...,None]*(1-.5*bo)[...,None];as_=sm(.3,1.6,gr(w,w,70));koy('cam_',1026,2,t*(1-.06*as_)[...,None],112+46*as_,-1.6*(dz<2.)-1.*bo+ayr(t,.7,5)*2.,1.8)
    # duvar altı: 6 cm'lik kanallı tahta, krem yağlıboya; üstü: küçük mavi çiçekli eski duvar kâğıdı
    s=w//24;dz=np.minimum(xx%s,s-1-xx%s);lk=sm(.8,2.4,gr(w,w,50));koy('kanal',2050,2,duz((222,216,198),w,w)*(1+.016*gr(w,w,60)-.30*(dz<1.5)-.05*lk)[...,None],128,-1.8*(1-sm(0,4,dz))+.12*gr(w,w,2),1.5)
    c=duz((226,214,186),510,1020)*(1+.016*gr(510,1020,90)+.010*gr(510,1020,1.3))[...,None];m=Image.fromarray(np.clip(c[:,:,::-1],0,255).astype('uint8'));d=ImageDraw.Draw(m)
    for j in range(10):
        for i9 in range(20):
            x,y=i9*51+(25 if j%2 else 0)+12,j*51+14;[d.ellipse([x+7*math.cos(a)-4,y+7*math.sin(a)-4,x+7*math.cos(a)+4,y+7*math.sin(a)+4],fill=(150,164,176)) for a in np.linspace(0,5.03,5)];d.ellipse([x-3,y-3,x+3,y+3],fill=(196,160,90));d.line([x,y+10,x+5,y+24],fill=(160,168,140),width=2);d.ellipse([x+3,y+15,x+11,y+20],fill=(160,168,140))
    t=np.asarray(m)[:,:,::-1].astype('f');lk=sm(1.2,2.6,gr(510,1020,60));koy('siva',3074,606,t*(1-.09*lk[...,None]*np.float32((1.5,1.1,.8))),196,.25*gr(510,1020,2.2),2.)
    # tavan: 8 cm'lik boyalı tahta; yorgan: yama işi (02); perde ve örtü: pötikare (03)
    yy,xx=np.mgrid[0:510,0:510].astype('f');dz=np.minimum(xx%51,50-xx%51);koy('tavan',2,1026,duz((226,222,208),510,510)*(1+.015*gr(510,510,50)-.22*(dz<1.2))[...,None],150,-1.5*(1-sm(0,3,dz)),.8)
    P=[(172,60,64),(70,104,148),(214,200,174),(126,92,66),(44,66,104),(206,150,146),(150,166,182),(232,222,200)];y9=np.zeros((510,510,3),'f');hy=np.zeros((510,510),'f');s=51
    for j in range(10):
        for i9 in range(10):
            a,b=P[int(rg.integers(8))],P[int(rg.integers(8))];f=np.mgrid[0:s,0:s];q9=int(rg.integers(4));mk=[np.zeros((s,s)),((f[1]//6)%2+(f[0]//6)%2)/2.,(f[1]//5)%2*1.,((f[0]%10-5)**2+(f[1]%10-5)**2<5)*1.][q9][...,None];y9[j*s:j*s+s,i9*s:i9*s+s]=duz(a,s,s)*(1-mk*.7)+duz(b,s,s)*mk*.7
            e=np.minimum(np.minimum(f[0],f[1]),s-1-np.maximum(f[0],f[1]));hy[j*s:j*s+s,i9*s:i9*s+s]=-7*(1-sm(0,9,e))-3*(1-sm(0,4,np.abs(f[0]-f[1])))
    koy('sac',516,1026,y9*(1+.05*gr(510,510,1.1)+.012*hy)[...,None],228,hy,1.10);Y['yorgan']=Y['sac']
    t=duz((232,226,212),250,1000);k9=(((np.mgrid[0:250,0:1000][1]//12)%2)+((np.mgrid[0:250,0:1000][0]//12)%2))/2.;kv=np.sin(np.mgrid[0:250,0:1000][1]/1000*math.pi*2*18);koy('panel',1030,1026,(t*(1-k9[...,None]*.5)+duz((150,132,112),250,1000)*k9[...,None]*.5)*(1+.10*kv)[...,None],226,kv*9.,.9);Y['perde']=Y['panel']
    # aile fotoğrafı (10): baba Earl'dür, on beş yıl önce; çocuk oğlu, kapalı oda onun. Oyunda açıklanmaz
    f=cv2.imread(CS+'10b_aile_fotografi_ayni_ev.jpg')[36:832,38:1116];koy('aile',3074,1120,cv2.resize(f,(700,517),interpolation=cv2.INTER_AREA).astype('f')*np.float32((.90,.97,1.)),110)
    # ikinci resim: kuş kitabından kesilmiş baskı, kahverengi pelikan (sahibin resmi, Kuslar/sahip). Eskiden aile fotoğrafı iki kez asılıydı ve altında başka karenin şeridi görünüyordu
    pl=cv2.imread(R0+'Kaynak_Varliklar/Florida/Kuslar/sahip/pelikan_ucan.jpg')[300:1130,40:1280];pl=cv2.resize(pl,(452,302),interpolation=cv2.INTER_AREA).astype('f')/225.;kg=duz((226,216,190),404,512)*(1+.02*gr(404,512,40))[...,None];kg[46:348,30:482]*=np.clip(pl,0,1.02);kg[[24,25,378,379],20:492]*=.45;kg[24:380,[20,21,490,491]]*=.45;koy('pelikan',2044,1032,kg,170)
    m=cv2.imread(CS+'03_mutfak.jpg').astype('f');y9=m[612:716,766:808];koy('ekose',1100,2540,cv2.resize(y9,(200,400),interpolation=cv2.INTER_CUBIC),96)
    def saat9(d):
        d.ellipse([0,0,255,255],fill=(238,232,212));[d.line([(128+(100 if i%5 else 92)*math.sin(i*math.pi/30),128-(100 if i%5 else 92)*math.cos(i*math.pi/30)),(128+116*math.sin(i*math.pi/30),128-116*math.cos(i*math.pi/30))],fill=(34,34,36),width=2 if i%5 else 5) for i in range(60)];[d.text((128+76*math.sin(k*math.pi/6),128-76*math.cos(k*math.pi/6)),str(k),font=fo(34),fill=(34,34,36),anchor='mm') for k in range(1,13)]
    koy('kadran',2656,2540,ciz(256,256,(30,30,30),saat9),110)
    def not9(d): d.text((150,46),'Rent the tide, not the',font=fo(30,FC),fill=(40,54,120),anchor='mm')
    def lst9(d): [d.text((20,34+44*i),s,font=fo(34,FC),fill=(40,54,120),anchor='lm') for i,s in enumerate(('feed the ladies','fix the pump (again)','tomatoes: ask them nicely','oil the bike chain','Gus wants me at eight'))]
    koy('defter',1744,2540,ciz(500,330,(240,234,212),lambda d:([d.line([0,56+44*i,500,56+44*i],fill=(190,200,206),width=1) for i in range(6)],lst9(d))),200)
    def tkv9(d):      # duvar takvimi: 14 Temmuz halkalı, dünkü günler çizili
        [d.line([0,y,300,y],fill=(int(226-.3*y),int(176+.1*y),int(120+.4*y))) for y in range(170)];d.ellipse([120,90,180,150],fill=(250,232,176));[d.line([0,150+y,300,150+y],fill=(60+y//2,104+y//2,110+y//2)) for y in range(90)];d.polygon([(40,240),(60,150),(66,150),(84,240)],fill=(60,64,70));d.line([(63,150),(150,128)],fill=(60,64,70),width=5);d.line([(146,130),(146,206)],fill=(60,64,70),width=2);d.text((150,262),'JULY  1969',font=fo(38),fill=(170,40,34),anchor='mm')
        for i in range(31):
            x,y=30+40*((i+2)%7),296+25*((i+2)//7);d.text((x,y),str(i+1),font=fo(22),fill=(30,30,34),anchor='mm')
            if i+1<14: d.line([x-9,y+8,x+9,y-8],fill=(40,60,150),width=2)
            if i+1==14: d.ellipse([x-13,y-13,x+13,y+13],outline=(170,40,34),width=3)
    koy('takvim',3780,1120,ciz(300,430,(240,236,222),tkv9),190)
exec(z1)
# ================ kabuk
X0,X1,Y0,Y1,H=-5.1,5.1,-3.55,3.55,2.60;OY,MY_=-.25,-.15;OX=1.9;MX0,MX1=-1.75,2.45;YX=-1.85;BX,BY_=2.55,.95;AK=(-.95,.45);KH=2.05;W0,W1=.78,2.10
KO=(-.45,.45);KA=(.95,1.85);KY=(-2.85,-2.02);KB_=(1.15,1.93);PO=((-4.40,-3.60),(-2.70,-1.90));PB=(-2.17,-1.37);PY=((.86,1.60),(1.70,2.44));PM=(-.47,.33);PK=(-3.9,-3.1);PBA=(3.12,3.82);PBY=(1.45,2.15);KP=(-1.55,-.72)
dos('cam_',X0,OX,Y0,OY,0.,False,1.8);dos('dama',MX0,MX1,MY_,Y1,0.,False,2.4);dos('cam_',X0,YX,MY_,Y1,0.,False,1.8);dos('dama',BX,X1,BY_,Y1,0.,False,1.2)
for a,b,c,d in((X0,OX,Y0,OY),(MX0,MX1,MY_,Y1),(X0,YX,MY_,Y1),(BX,X1,BY_,Y1)): dos('tavan',a,b,c,d,H,True,.8)
def oda(x0,x1,y0,y1,k=(),d=(),o=(),b=(),ust='siva'):      # k: +y duvarı, d: +x, o: -y, b: -x; boşluklar dünya ekseninde (a,c,z0,z1)
    for z0,z1_,ad,bo in((0.,.92,'kanal',1.5),(.92,H,ust,1.1)):
        kw=dict(bz=.92 if ad=='kanal' else .55);duv((x0,y1),(1,0),x1-x0,z0,z1_,ad,bo,[(p[0]-x0,p[1]-x0,*p[2:]) for p in k],**kw);duv((x1,y1),(0,-1),y1-y0,z0,z1_,ad,bo,[(y1-p[1],y1-p[0],*p[2:]) for p in d],**kw)
        duv((x1,y0),(-1,0),x1-x0,z0,z1_,ad,bo,[(x1-p[1],x1-p[0],*p[2:]) for p in o],**kw);duv((x0,y0),(0,1),y1-y0,z0,z1_,ad,bo,[(p[0]-y0,p[1]-y0,*p[2:]) for p in b],**kw)
def cit(x0,x1,y0,y1,k=(),d=(),o=(),b=()):      # süpürgelik, tahta üstü çıtası, tavan çıtası
    for z,t,h9 in((.06,.018,.12),(.925,.026,.05),(H-.03,.03,.06)):
        for yan,s,S in((0,y1-t/2,k),(1,x1-t/2,d),(0,y0+t/2,o),(1,x0+t/2,b)):
            a,c=(y0,y1) if yan else (x0,x1);E_=[(p[0]-.09,p[1]+.09) for p in S if p[2]-.05<z<p[3]+.05]
            for e,g in sorted(E_)+[(c,c)]:
                if e-a>.02: ku((s,(a+e)/2,z) if yan else ((a+e)/2,s,z),(t,e-a,h9) if yan else (e-a,t,h9),'krem' if z>.1 else 'dograma',pah=.005,olc=1.)
                a=max(a,g)
W=lambda p:(*p,W0,W1);D=lambda p,h9=KH:(*p,0.,h9);WK=lambda p:(*p,1.08,W1);WB=lambda p:(*p,1.35,2.10)
OD=((X0,OX,Y0,OY,dict(k=(D(KY),D(AK,2.20)),o=(D(KO),W(PO[0]),W(PO[1])),b=(W(PB),))),(MX0,MX1,MY_,Y1,dict(k=(D(KA),WK(PM)),d=(D(KB_),),o=(D(AK,2.20),))),(X0,YX,MY_,Y1,dict(k=(W(PK),),o=(D(KY),),b=(W(PY[0]),W(PY[1])))),(BX,X1,BY_,Y1,dict(k=(WB(PBA),),d=(WB(PBY),),b=(D(KB_),))))
for a,b,c,d,s in OD: oda(a,b,c,d,**s);cit(a,b,c,d,**s)
# pencereler: iki kanatlı sürme doğrama (01), içte perdelik ve pötikare perde
def pn(a,c,z0,z1_,yan,o,ic,perde=1.,kisa=False,tk=(.13,.13),ek=0.):      # o: duvarın iç yüzü, ic: içeri yön (+1/-1)
    f=lambda u,w:(o-ic*w,u) if yan else (u,o-ic*w);bx=lambda u,z,du,dz,w,dw,ad='dograma':ku((*f(u,w),z),((dw,du,dz) if yan else (du,dw,dz)),ad,olc=1.);zm=(z0+z1_)/2
    for u in(a-.045,c+.045): bx(u,zm,.09,z1_-z0+.18,-.010-ek,.022)
    bx((a+c)/2,z1_+.05+ek,c-a+.20,.10,-.011-ek,.024);bx((a+c)/2,z0-.012+ek,c-a+.22,.028,-.016-ek,.072);bx((a+c)/2,z0-.06+ek,c-a+.16,.07,-.008-ek,.018)
    for u in(a+.012,c-.012): bx(u,zm,.024,z1_-z0,.06,.12)
    for z in(z0+.012,z1_-.012): bx((a+c)/2,z,c-a,.024,.06,.12)
    for za,zb,w in((zm-.01,z1_-.03,.085),(z0+.03,zm+.02,.050)):
        for u in(a+.045,c-.045): bx(u,(za+zb)/2,.042,zb-za,w,.032)
        for z in(za+.018,zb-.018): bx((a+c)/2,z,c-a-.05,.040,w,.032)
        if w>.06: [bx(a+(c-a)*k/3,(za+zb)/2,.016,zb-za,w,.026) for k in(1,2)]
    bx((a+c)/2,zm+.03,.05,.02,.022,.02,'pirinc');P=[(*f(a,.07),z0),(*f(c,.07),z0),(*f(c,.07),z1_),(*f(a,.07),z1_)];cam(P)
    zr=z1_+.02;p0,p1=[np.array((*f(u,-.075),zr)) for u in(a-tk[0],c+tk[1])];boru([p0,p1],.008,'pirinc',7)
    for u0,u1 in((a-.11,a-.11+(c-a+.22)*.5*perde*.62),(c+.11-(c-a+.22)*.5*perde*.62,c+.11)) if perde<1.5 else ((a-.11,(a+c)/2),((a+c)/2,c+.11)):
        n=32;zb=(z0+z1_)/2-.02 if kisa else z0-.10;L=[(u0+(u1-u0)*k/n,-.075+.020*math.sin(k*math.pi/n*7)) for k in range(n+1)]
        for (u,w),(v,x) in zip(L,L[1:]):
            q9=[(*f(u,w),zb),(*f(v,x),zb),(*f(v,x),zr+.015),(*f(u,w),zr+.015)];k0,k1=(u-u0)/(u1-u0)*.42,(v-u0)/(u1-u0)*.42;uv=[bol('perde',k0,1),bol('perde',k1,1),bol('perde',k1,0),bol('perde',k0,0)];q(q9,uv);q([tuple(np.array(p)+np.array((*(np.array(f(0,.002))-np.array(f(0,0))),0))) for p in q9][::-1],uv[::-1])
for p in PO: pn(*p,W0,W1,False,Y0,1)
pn(*PB,W0,W1,True,X0,1);[pn(*p,W0,W1,True,X0,1,1.,False,t9,e9) for p,t9,e9 in zip(PY,((.13,.045),(.045,.13)),(0.,.0022))];pn(*PK,W0,W1,False,Y1,-1);pn(*PM,1.08,W1,False,Y1,-1,1.35,True);pn(*PBA,1.35,2.10,False,Y1,-1,1.5);pn(*PBY,1.35,2.10,True,X1,-1,1.5)
# kapı kasaları ve kapılar
def kasa9(a,c,yan,o,t,h9=KH):      # o: duvarın ortası, t: kalınlık
    f=(lambda u,w:(o+w,u)) if yan else (lambda u,w:(u,o+w));bx=lambda u,z,du,dz,w,dw:ku((*f(u,w),z),((dw,du,dz) if yan else (du,dw,dz)),'dograma',olc=1.)
    for u,s in((a+.010,-1),(c-.010,1)): bx(u,h9/2,.020,h9,0,t);[bx(u+s*.045,h9/2+.03,.09,h9+.06,w*(t/2+.009),.020) for w in(-1,1)]
    bx((a+c)/2,h9-.010,c-a,.020,0,t);[bx((a+c)/2,h9+.05,c-a+.20,.10,w*(t/2+.010),.022) for w in(-1,1)]
def kap9(ad,a,c,yan,o,ac,mente,h9=KH,ad_='dograma'):      # beş aynalı ahşap kapı; mente: menteşenin yeri (a ya da c)
    f=(lambda u,w:(o+w,u)) if yan else (lambda u,w:(u,o+w));w9=c-a-.05;m=(a+c)/2
    def cz():
        bx=lambda u,z,du,dz,w,dw,d9=ad_:ku((*f(u,w),z),((dw,du,dz) if yan else (du,dw,dz)),d9,pah=.004,olc=1.);bx(m,h9/2,w9-.02,h9-.05,0,.018)
        for s in(-1,1): bx(m+s*(w9/2-.05),h9/2,.10,h9-.03,0,.036)
        for k in range(6): bx(m,.06+(h9-.12)*k/5+(.03 if k==0 else 0),w9-.18,.10 if k else .16,0,.034)
        u=c-.085 if mente==a else a+.085;[tor((*f(u,s*.018),.98),((s,0,0) if yan else (0,s,0)),[(0,.026),(.004,.024),(.022,.010),(.036,.026),(.052,.024),(.060,0)],'beyaz',16) for s in(-1,1)]
    par(ad,'Kapi',(*f(mente,0.),h9/2),(0,0,1),ac,cz)
kasa9(*KY,False,-.20,.10);kap9('KapiYatak',*KY,False,-.20,88,KY[0]);kasa9(*KB_,True,2.50,.10);kap9('KapiBanyo',*KB_,True,2.50,-86,KB_[1]);kasa9(*AK,False,-.20,.10,2.20)
for p,o in((KO,Y0-.06),(KA,Y1+.06)): [ku((u,o,KH/2),(.05,.12,KH+.02),'dograma',olc=1.) for u in p];ku((sum(p)/2,o,KH+.02),(1.0,.12,.06),'dograma',olc=1.);t=-1 if o>0 else 1;[ku((u+s*.055,o+t*.072,KH/2+.03),(.09,.022,KH+.06),'dograma',olc=1.) for u,s in zip(p,(-1,1))];ku((sum(p)/2,o+t*.072,KH+.05),(1.10,.024,.10),'dograma',olc=1.)
kasa9(*KP,True,1.95,.10) if 0 else None
# kapalı oda: oturma odasının sağ duvarındaki kapı, açılmaz (tokmağı döner, kilitlidir)
def kpl(): ku((OX-.020,-1.55,KH/2),(.036,.80,KH-.02),'dograma',pah=.004,olc=1.);[ku((OX-.040,-1.55,z),(.010,.56,h9),'krem',pah=.004,olc=1.) for z,h9 in((.42,.56),(1.16,.60),(1.76,.38))];tor((OX-.04,-1.87,.98),(-1,0,0),[(0,.026),(.004,.024),(.022,.010),(.036,.026),(.052,.024),(.060,0)],'beyaz',16)
par('KapiKapali','Kilitli',(OX-.02,-1.55,1.),(0,0,1),0,kpl);[ku((OX-.012,-1.55+s*.455,KH/2+.03),(.024,.10,KH+.06),'dograma',olc=1.) for s in(-1,1)];ku((OX-.013,-1.55,KH+.06),(.026,1.02,.11),'dograma',olc=1.)
exec(HGK[HGK.index("def sal(ad"):HGK.index("sal('LmbSalon'")])
sal('LmbSalon',.62,Y0,1.25,(0,1,0),0);sal('LmbMutfak',.72,Y1,1.25,(0,-1,0),1);sal('LmbYatak',YX,.25,1.25,(-1,0,0),2) if 0 else sal('LmbYatak',-1.95+.0,MY_,1.25,(0,1,0),2);sal('LmbBanyo',BX,2.06,1.25,(1,0,0),3)
def tvn(x,y,oda9,g=1.): tor((x,y,H),(0,0,-1),[(0,.07),(.02,.065),(.03,.035),(.06,.032)],'beyaz',20);tor((x,y,H-.055),(0,0,-1),[(0,.075),(.03,.125),(.08,.135),(.12,.10),(.14,0)],'isik',22);ISIK.append((x,y,H-.24,g))
tvn(-2.2,-1.9,0,1.2);tvn(.35,1.6,1,1.);tvn(-3.5,1.6,2,.8);tvn(3.8,2.2,3,.6)
# ================ yatak odası (02): demir karyola, yama yorgan, komodin, çalar saat, lamba, şifonyer, sandalyede iş giysisi, botlar
BX_,BB=-3.45,Y1-.10;YW,YL=1.32,1.98      # başucu arka duvarda
def karyola():
    for y,h9,zu in((0.,1.16,.62),(-YL,.80,.40)):
        L=[(-YW/2,y,0),(-YW/2,y,h9-.16)]+yay((-YW/2,y,h9-.16),(-YW/2,y,h9),(-YW/2+.18,y,h9),6)[1:]+[(YW/2-.18,y,h9)]+yay((YW/2-.18,y,h9),(YW/2,y,h9),(YW/2,y,h9-.16),6)[1:]+[(YW/2,y,0)];boru(L,.017,'siyah',9);boru([(-YW/2,y,zu),(YW/2,y,zu)],.011,'siyah',7) if y==0 else boru([(-YW/2,y,.30),(YW/2,y,.30)],.011,'siyah',7);boru([(-YW/2,y,h9-.20),(YW/2,y,h9-.20)],.011,'siyah',7)
        for k in range(1,7): x=-YW/2+YW*k/7;boru([(x,y,zu if y==0 else .30),(x,y,h9-.20)],.0075,'siyah',6);tor((x,y,h9-.225),(0,0,1),[(0,.007),(.012,.016),(.036,.016),(.048,.007)],'siyah',10)
        [tor((s*YW/2,y,.0),(0,0,1),[(0,.0),(.001,.020),(.03,.026),(.05,.017)],'siyah',12) for s in(-1,1)]
    [ku((s*(YW/2-.02),-YL/2,.30),(.03,YL,.05),'siyah',olc=1.) for s in(-1,1)];ku((0,-YL/2,.42),(YW-.05,YL-.08,.20),'kagit',pah=.05,olc=1.)
    NX,NY=34,40;zf=lambda u,v:.545+.012*math.sin(u*9+v*5)+.010*math.sin(v*11)-.03*abs(u)**6;G=[[None]*(NY+1) for _ in range(NX+1)]      # yorgan: sırtı, iki yanı ve ayakucu
    for a in range(NX+1):
        u=-1+2*a/NX;s9=abs(u);
        for b in range(NY+1):
            v=b/NY;x=u*(YW/2+.10);y=-.55-v*(YL-.60);z=zf(u,v)
            if s9>.80: k9=(s9-.80)/.20;x=math.copysign(YW/2-.03+.055*math.sin(k9*1.57)+.012*math.sin(b*1.7),u);z=zf(.8,v)-.34*k9**1.3
            G[a][b]=(x,y,z)
    uv=lambda a,b:bol('yorgan',a/NX,.02+.96*b/NY)
    for a in range(NX):
        for b in range(NY): q([G[a][b+1],G[a+1][b+1],G[a+1][b],G[a][b]],[uv(a,b+1),uv(a+1,b+1),uv(a+1,b),uv(a,b)])
    # çarşafın yorganın üstüne dönmüş payı: kalınlığı iki parmak, önü yuvarlak, üstü dalgalı
    n9,m9=40,9;Pf=lambda i9,j9:(lambda x,t:(x,-.50-.27*min(t*1.25,1.)+(.018*math.sin(x*9)),.555+(.024*math.sin(math.pi*min(max((t-.72)/.28,0),1)*.5+math.pi/2) if t>.72 else .024*min(t/.12,1.))+.006*math.sin(x*21+t*3)+.004*math.sin(x*47)-.10*abs(2*x/YW)**9))(-YW/2+YW*i9/n9,j9/m9)
    for i9 in range(n9):
        for j9 in range(m9): q([Pf(i9,j9+1),Pf(i9+1,j9+1),Pf(i9+1,j9),Pf(i9,j9)],[bol('kagit',(i9+a9)/n9,(j9+b9)/m9*.3) for a9,b9 in((0,1),(1,1),(1,0),(0,0))])
    for s in(-1,1):      # yastık: iki yüzü şişkin torba, dikişte birleşir, köşeleri sivri; solda başın çukuru
        n9,m9=26,18;w9,d9=.62,.42
        def yk(u,v,yu):      # u,v -1..1
            au,av=abs(u),abs(v);sis=((1-au**2.6)*(1-av**2.6))**.42;kose=(au*av)**4;h9=.098*sis;x=s*.325+u*w9/2*(1-.055*(1-av**2)*0-.045*(1-kose)*au**6);y=-.27+v*d9/2*(1-.07*(1-kose)*av**6)
            cu=.046*math.exp(-((u+.05)/.42)**2-((v+.05)/.50)**2)*(1 if s<0 else .22);kr=.0035*math.sin(u*17+v*6)*sis+.0025*math.sin(v*23-u*9)*sis
            return (x,y,.652+yu*h9*(1. if yu>0 else .72)-(cu if yu>0 else 0.)+kr+.018*(v+.2))
        for yu in(1,-1):
            for i9 in range(n9):
                for j9 in range(m9):
                    K9=[(i9,j9),(i9+1,j9),(i9+1,j9+1),(i9,j9+1)];K9=K9 if yu>0 else K9[::-1];q([yk(-1+2*a9/n9,-1+2*b9/m9,yu) for a9,b9 in K9],[bol('kagit',a9/n9*.6,b9/m9*.4) for a9,b9 in K9])
        U9=np.linspace(-1,1,27);boru([yk(u,-1,1) for u in U9]+[yk(1,v,1) for v in U9[1:]]+[yk(u,1,1) for u in U9[::-1][1:]]+[yk(-1,v,1) for v in U9[::-1][1:]],.0035,'kagit',5)      # dikiş
yer(karyola,BX_,BB,0.)
KX_,KY_=-2.16,3.28
def komodin(x,y):
    ku((x,y,.655),(.46,.40,.024),'mese',pah=.006,olc=1.);ku((x,y,.575),(.40,.34,.14),'mese',olc=1.);ku((x,y,.20),(.40,.34,.018),'mese',olc=1.);[ku((x+a*.18,y+b*.15,.33),(.036,.036,.64),'mese',olc=1.) for a in(-1,1) for b in(-1,1)]
komodin(KX_,KY_);par('Komodin','Cekmece',(KX_,KY_-.175,.575),(0,-1,0),.20,lambda:(ku((KX_,KY_-.176,.575),(.35,.014,.11),'mese',pah=.004,olc=1.),tor((KX_,KY_-.183,.575),(0,-1,0),[(0,.007),(.010,.007),(.016,.015),(.026,.013),(.030,0)],'mese',14),ku((KX_,KY_-.02,.54),(.32,.28,.006),'mese',olc=1.),ku((KX_-.06,KY_-.06,.552),(.13,.18,.018),'supurge'),boru([(KX_+.05,KY_-.10,.548),(KX_+.13,KY_-.02,.548)],.004,'kalem',6)))
TC=.667
def saat_(x,y,z):      # iki zilli kurmalı çalar saat
    n=np.array((.15,-1,0));n/=np.linalg.norm(n);o=np.array((x,y,z+.068));r9=np.array((-n[1],n[0],0));tor(o-n*.028,n,[(0,0),(.001,.048),(.006,.055),(.050,.055),(.056,.052),(.056,.047),(.050,.045)],'celik',28);disk(o+n*.024,n,.046,'kadran',28);[boru([o+r9*s*.032-np.array((0,0,.040)),o+r9*s*.046-np.array((0,0,.068))],.0045,'celik',6) for s in(-1,1)]
    [tor(o+r9*s*.034+np.array((0,0,.058)),r9*s*.45+np.array((0,0,1.)),[(0,.004),(.004,.026),(.012,.024),(.021,.013),(.025,.004),(.032,.004),(.033,0)],'pirinc',18) for s in(-1,1)];boru(yay(o+r9*-.044+np.array((0,0,.080)),o+np.array((0,0,.128)),o+r9*.044+np.array((0,0,.080)),9),.0028,'celik',6)
SXY=(KX_-.08,KY_-.08);saat_(*SXY,TC);par('Tokmak','Calar',(SXY[0],SXY[1],TC+.12),(0,1,0),0,lambda:(boru([(SXY[0],SXY[1],TC+.118),(SXY[0],SXY[1],TC+.142)],.0022,'celik',5),tor((SXY[0],SXY[1],TC+.142),(1,0,0),[(-.006,0),(-.005,.006),(.005,.006),(.006,0)],'celik',10)))
def ibre9(o,n,r,w9,uz): n=np.array(n,float);y_=np.array((0,0,1.));x_=np.cross(y_,n);o=np.array(o);q([o-x_*w9-y_*.1*uz,o+x_*w9-y_*.1*uz,o+x_*w9*.5+y_*uz,o-x_*w9*.5+y_*uz],[bol('siyah',*t) for t in T4])
nS=np.array((.15,-1,0))/math.hypot(.15,1);oS=np.array((SXY[0],SXY[1],TC+.068))+nS*.0255;par('CalarSaat','Saat',oS,-nS,0,lambda:ibre9(oS,nS,0,.0026,.024));par('CalarDakika','Saat',oS+nS*.001,-nS,0,lambda:ibre9(oS+nS*.001,nS,0,.0018,.036))
lx,ly=KX_+.13,KY_+.06;tor((lx,ly,TC),(0,0,1),[(0,.055),(.012,.056),(.020,.030),(.05,.045),(.10,.055),(.14,.045),(.17,.018),(.21,.016)],'mermer',22);tor((lx,ly,TC+.20),(0,0,1),[(0,.115),(.15,.062)],'kagit',36);tor((lx,ly,TC+.20),(0,0,1),[(.15,.0605),(0,.1135)],'isik',36);[tor((lx,ly,TC+.20+z9),(0,0,1),[(0,r9),(.003,r9+.002),(.006,r9)],'krem',36) for z9,r9 in((-.002,.115),(.146,.062))];ISIK.append((lx,ly,TC+.42,.25))
def sifon(x,y,a):      # şifonyer: aynası içe eğik
    def f():
        ku((0,0,.44),(1.02,.44,.72),'mese',pah=.006,olc=1.2);ku((0,-.006,.815),(1.08,.48,.028),'mese',pah=.006,olc=1.2);[ku((s*.47,t*.18,.05),(.06,.06,.10),'mese',olc=1.) for s in(-1,1) for t in(-1,1)]
        for x9,z,w9 in((-.25,.69,.47),(.25,.69,.47),(0,.46,.97),(0,.22,.97)): ku((x9,-.224,z),(w9,.016,.19 if z<.6 else .15),'mese',pah=.005,olc=1.2);[ (tor((x9+t,-.232,z),(0,-1,0),[(0,.030),(.003,.028),(.0031,0)],'pirinc',14),boru(yay((x9+t-.025,-.238,z),(x9+t,-.262,z-.028),(x9+t+.025,-.238,z),6),.003,'pirinc',5)) for t in((0,) if w9<.6 else (-.28,.28))]
        [ku((s*.36,.13,1.12),(.034,.034,.60),'mese',pah=.008,olc=1.) for s in(-1,1)]
        n=len(V);ku((0,0,.42),(.62,.026,.04),'mese',olc=1.);ku((0,0,-.42),(.62,.026,.04),'mese',olc=1.);[ku((s*.30,0,0),(.04,.026,.86),'mese',olc=1.) for s in(-1,1)];ku((0,.004,0),(.57,.010,.82),'krom',pah=0.)
        M=don(-.09,0);V[n:]=[tuple(M@np.array(p)+np.array((0,.10,1.31))) for p in V[n:]]
    yer(f,x,y,0.,a)
sifon(-5.1+.25,.32,math.pi/2) if 0 else sifon(-4.45,MY_+.26,math.pi)
ku((-4.45,MY_+.33,.836),(.52,.20,.006),'kagit',pah=0.,olc=1.)
def cer9(ad,x,y,z,w9,h9,a,eg=.20):      # ayaklı çerçeve
    def f():
        n=len(V);ku((0,0,h9/2),(w9+.03,.014,h9+.03),'mese',olc=1.);res(ad,(0,-.0078,h9/2),(1,0,0),(0,0,1),w9,h9);ku((0,.045,h9*.35),(.03,.006,h9*.72),'mese',don(-.42,0),0.);M=don(-eg,0);V[n:]=[tuple(M@np.array(p)) for p in V[n:]]
    yer(f,x,y,z,a)
cer9('aile',-4.18,MY_+.24,.832,.20,.148,math.pi+.25)
def sandalye9(x,y,a):
    def f():
        ku((0,0,.455),(.42,.40,.028),'mese',pah=.010,olc=1.)
        for s in(-1,1): boru([(s*.17,-.16,.45),(s*.185,-.18,0)],.016,'mese',8);boru([(s*.17,.17,0),(s*.165,.165,.46),(s*.170,.235,.95)],.016,'mese',8);[boru([(s*.178,-.17,z),(s*.168,.17,z)],.008,'mese',6) for z in(.16,.28)]
        [boru([(-.178,-.172,z),(.178,-.172,z)],.008,'mese',6) for z in(.20,.31)];[ku((0,.178+.075*(z-.46)/.5,z),(.33,.016,h9),'mese',don(-.14,0),.004,olc=1.) for z,h9 in((.62,.045),(.76,.045),(.90,.075))]
    yer(f,x,y,0.,a)
SN=(-4.80,1.02);sandalye9(*SN,math.pi/2)      # sol duvarda: kapının önünde yolu kesiyordu (sahip, 28 Aralık 21:02)
def giysi(): [ku((0,-.01,.475+.034*k),(.30-.012*k,.26,.034),ad,don(.06*(k-1)),.012,olc=.6) for k,ad in enumerate(('mavi','mavi','bez'))];ku((0,-.10,.585),(.12,.05,.014),'bez',pah=.005)
par('Giysi','Giysi',(SN[0],SN[1],.52),(0,0,1),0,lambda:yer(giysi,*SN,0.,math.pi/2))
def bot():
    for s in(-1,1):
        n=len(V);ku((0,0,.012),(.095,.29,.024),'siyah',pah=.006);boru([(0,-.115,.045),(0,-.06,.055),(0,.0,.075),(0,.075,.105),(0,.085,.19)],.046,'kutu',12);tor((0,.085,.13),(0,0,1),[(0,.052),(.06,.052),(.08,.056),(.0801,.046),(.03,.040),(.0301,0,'siyah')],'kutu',16);[boru([(-.03,.03-.022*k,.112-.008*k),(.03,.03-.022*k,.112-.008*k)],.003,'kagit',5) for k in range(4)]
        M=don(s*.10);V[n:]=[tuple(M@np.array(p)+np.array((s*.075,0,0))) for p in V[n:]]
par('Botlar','Giysi',(-4.42,.80,.1),(0,0,1),0,lambda:yer(bot,-4.42,.80,0.,-math.pi/2+.2))
def kilim(x,y,w9,d9,a): 
    def f(): [ku((0,-d9/2+d9*(k+.5)/9,.006),(w9,d9/9-.002,.010),('mavi','kagit','bez','kagit','mavi','kutu','bez','kagit','mavi')[k],pah=.003,olc=.8) for k in range(9)]
    yer(f,x,y,0.,a)
kilim(-4.50,1.95,.62,1.3,.02);kilim(-2.9,-1.95,2.4,1.5,0.);kilim(0.,Y0+.50,.86,.55,0.)
# ================ mutfak (03)
KZ_=.90
def ocak9(x,y):      # gazlı ocak: dört göz, fırın camı, saatli arkalık
    ku((x,y,.47),(.76,.62,.82),'beyaz',pah=.012,olc=1.2);ku((x,y+.02,.045),(.72,.56,.07),'siyah',olc=1.);ku((x,y+.0,.895),(.78,.66,.03),'beyaz',pah=.010,olc=1.2);ku((x,y+.285,1.03),(.76,.08,.26),'beyaz',pah=.03,olc=1.2);disk((x,y+.243,1.05),(0,-1,0),.045,'kadran',24);tor((x,y+.246,1.05),(0,-1,0),[(0,.052),(.006,.050),(.0062,.045)],'krom',24)
    ku((x,y-.312,.24),(.72,.018,.20),'beyaz',pah=.006,olc=1.);boru([(x-.22,y-.32,.30),(x-.21,y-.352,.30),(x+.21,y-.352,.30),(x+.22,y-.32,.30)],.009,'krom',8)
    for sx in(-1,1):
        for sy in(-1,1):
            c=(x+sx*.21,y-.03+sy*.15);tor((*c,.910),(0,0,1),[(0,.095),(.002,.095),(.0021,.085),(.001,.03),(.012,.034),(.018,.030),(.019,0)],'siyah',20);[ku((c[0]+.055*math.cos(t),c[1]+.055*math.sin(t),.934),(.09,.010,.012),'siyah',don(t),0.) for t in np.arange(4)*math.pi/2+.785]
OCX,OCY=-1.32,Y1-.34;ocak9(OCX,OCY)
par('FirinKapak','Firin',(OCX,OCY-.312,.37),(1,0,0),80,lambda:(ku((OCX,OCY-.315,.575),(.72,.024,.42),'beyaz',pah=.008,olc=1.),ku((OCX,OCY-.328,.58),(.40,.006,.18),'camkoyu',pah=0.),boru([(OCX-.22,OCY-.328,.735),(OCX-.21,OCY-.362,.735),(OCX+.21,OCY-.362,.735),(OCX+.22,OCY-.328,.735)],.009,'krom',8)))
for k in range(4): x=OCX-.27+.18*k;par('Gaz%d'%k,'Ocak',(x,OCY-.33,.845),(0,-1,0),90,lambda x=x:(tor((x,OCY-.330,.845),(0,-1,0),[(0,.024),(.004,.024),(.006,.020),(.026,.018),(.027,0)],'beyaz',16),ku((x,OCY-.358,.853),(.004,.003,.016),'siyah',pah=0.)))
DMX,DMY=OCX+.21,OCY-.18      # demlik ön sağ gözde; oyunda kaynar
def demlik(x,y,z): tor((x,y,z),(0,0,1),[(0,0),(.001,.072),(.012,.076),(.15,.060),(.165,.063),(.170,.060)],'krom',24);boru([(x-.066,y,z+.09),(x-.105,y,z+.135),(x-.112,y,z+.155)],.012,'krom',9);boru([(x+.058,y,z+.150),(x+.110,y,z+.150),(x+.125,y,z+.11),(x+.112,y,z+.045)],.010,'siyah',8);tor((x,y,z+.170),(0,0,1),[(0,.060),(.010,.056),(.022,.024),(.026,.018)],'krom',20);tor((x,y,z+.194),(0,0,1),[(0,.017),(.018,.018),(.026,.010),(.027,0)],'sise',12)
par('Demlik','Demlik',(DMX,DMY,1.02),(0,0,1),0,lambda:demlik(DMX,DMY,.941))
EVX,EVY=-.07,Y1-.30      # evye dolabı pencerenin altında: x -,87..,73
ku((EVX,EVY+.01,.45),(1.56,.56,.78),'krem',pah=.006,olc=1.2);ku((EVX,EVY+.04,.05),(1.50,.50,.10),'siyah',olc=1.)
def evye9():
    zt=.885;x0,x1,y0,y1=EVX-.80,EVX+.80,EVY-.30,Y1-.004;b=((-.40,-.02),(.02,.40));yb,ys=EVY-.20,EVY+.13
    P=lambda a,c,d,e:ku(((a+c)/2,(d+e)/2,zt),(c-a,e-d,.032),'beyaz',pah=.004,olc=1.2);P(x0,EVX+b[0][0],y0,y1);P(EVX+b[1][1],x1,y0,y1);P(EVX+b[0][0],EVX+b[1][1],y0,yb);P(EVX+b[0][0],EVX+b[1][1],ys,y1);P(EVX+b[0][1],EVX+b[1][0],yb,ys)
    for a,c in b:
        a+=EVX;c+=EVX;zb=.72;zt=.8695;t=lambda P_:q(P_,[bol('beyaz',*u) for u in T4]);t([(a,yb,zb),(c,yb,zb),(c,ys,zb),(a,ys,zb)]);t([(c,ys,zb),(c,ys,zt),(a,ys,zt),(a,ys,zb)][::-1][::-1]);t([(a,yb,zb),(a,yb,zt),(c,yb,zt),(c,yb,zb)]);t([(a,ys,zb),(a,ys,zt),(a,yb,zt),(a,yb,zb)]);t([(c,yb,zb),(c,yb,zt),(c,ys,zt),(c,ys,zb)]);tor(((a+c)/2,(yb+ys)/2,zb+.001),(0,0,1),[(0,.030),(.003,.028),(.0031,0)],'krom',16)
    ku((EVX,Y1-.020,.975),(1.60,.040,.15),'beyaz',pah=.006,olc=1.2);yf=ys+.055;zt=.885;ku((EVX,yf,.915),(.22,.05,.03),'krom',pah=.012);boru([(EVX,yf,.92),(EVX,yf,1.06),*yay((EVX,yf,1.06),(EVX,yf-.02,1.13),(EVX,yf-.10,1.12),6)[1:],(EVX,yf-.16,1.08)],.010,'krom',9);return yf
YF=evye9();par('MuslukMutfak','Musluk',(EVX+.085,YF,.95),(0,0,1),70,lambda:(tor((EVX+.085,YF,.928),(0,0,1),[(0,.014),(.02,.012),(.03,.016),(.034,0)],'krom',12),boru([(EVX+.085,YF,.955),(EVX+.135,YF-.012,.965)],.006,'krom',7)),su='SuMutfak');par('SuMutfak','Su',(EVX,YF-.16,1.08),(0,0,1),0,lambda:tor((EVX,YF-.16,1.075),(0,0,-1),[(0,.0055),(.10,.0045),(.34,.0040),(.352,.020),(.353,0)],'krom',10));tor((EVX-.085,YF,.928),(0,0,1),[(0,.014),(.02,.012),(.03,.016),(.034,0)],'krom',12);boru([(EVX-.085,YF,.955),(EVX-.135,YF-.012,.965)],.006,'krom',7)
for k,s in enumerate((-1,1)):
    x=EVX+s*.385;ku((x,EVY-.276,.775),(.74,.016,.13),'krem',pah=.005,olc=1.)
    par('DolapEv%d'%k,'Kapak',(EVX+s*.755,EVY-.276,.40),(0,0,s),95,lambda x=x,s=s:(ku((x,EVY-.278,.40),(.74,.018,.56),'krem',pah=.005,olc=1.),ku((x,EVY-.290,.40),(.56,.006,.40),'dograma',pah=.002,olc=1.),boru([(x-s*.32,EVY-.290,.50),(x-s*.32,EVY-.310,.49),(x-s*.32,EVY-.310,.42),(x-s*.32,EVY-.290,.41)],.005,'krom',7)))
# tezgâhta: sefer tası, termos, emaye kupa; duvarda liste
YMX,YMY,YMZ=EVX+.60,EVY-.06,.901
def seferTasi():
    ku((0,0,.055),(.26,.115,.11),'galvaniz',pah=.010);n=9;P=[(.0575*math.cos(a),.11+.055*math.sin(a)) for a in np.linspace(0,math.pi,n)]
    for (y0,z0),(y1,z1) in zip(P,P[1:]): q([(-.13,y0,z0),(.13,y0,z0),(.13,y1,z1),(-.13,y1,z1)],[bol('galvaniz',*t) for t in T4])
    [q([(s*.13,y,z) for y,z in(P if s>0 else P[::-1])],[bol('galvaniz',.5+y*4,.5+(z-.11)*4) for y,z in(P if s>0 else P[::-1])]) for s in(-1,1)];boru([(-.05,0,.163),(-.045,0,.195),(.045,0,.195),(.05,0,.163)],.006,'siyah',8);[ku((s*.075,-.060,.112),(.026,.008,.040),'pirinc') for s in(-1,1)]
par('SeferTasi','Yemek',(YMX,YMY,YMZ+.1),(0,0,1),0,lambda:yer(seferTasi,YMX,YMY,YMZ,.12));resim_tor(YMX-.24,YMY+.06,YMZ,'ekose',[(0.,.0),(.0,.17),(.80,.17),(.84,.13)],.26,.4,18);tor((YMX-.24,YMY+.06,YMZ+.215),(0,0,1),[(0,.040),(.062,.038),(.064,0)],'kirmizi',18)
# buzdolabı: yuvarlak köşeli, tek kapak
BZX,BZY=2.45-.42,Y1-1.10+.0      # sağ duvarda, -x'e bakar; arka kapının yolunu kapatmaz
BZX,BZY=2.08,.50
def bz_g():
    ku((0,.03,.80),(.72,.52,1.46),'krem',pah=.045,olc=1.5);ku((0,.03,.035),(.66,.50,.07),'krem',pah=.01,olc=1.);[ku((0,.02,z),(.62,.44,.008),'krom',pah=0.) for z in()]
yer(bz_g,BZX,BZY,0.,-math.pi/2)
def bz_k(): ku((0,-.255,.80),(.72,.060,1.44),'krem',pah=.028,olc=1.5);ku((-.26,-.292,.98),(.030,.016,.10),'krom',pah=.004);boru([(-.26,-.300,.98),(-.24,-.318,.98),(-.13,-.318,.98)],.009,'krom',8)
par('Buzdolabi','Kapak',(BZX-.23,BZY-.36,.80),(0,0,1),-100,lambda:yer(bz_k,BZX,BZY,0.,-math.pi/2))
# masa ve iki sandalye: krom ayak, formika
MSX,MSY=.10,1.00
def masa9():
    ku((0,0,.745),(1.15,.75,.028),'mermer',pah=.010,olc=1.2);ku((0,0,.735),(1.16,.76,.040),'krom',pah=.012,olc=1.2);ku((0,0,.752),(1.12,.72,.020),'mermer',pah=0.,olc=1.2)
    for sx in(-1,1):
        for sy in(-1,1): boru([(sx*.44,sy*.26,.72),(sx*.47,sy*.29,.40),(sx*.52,sy*.32,.0)],.016,'krom',9)
def sndl9(x,y,a):
    def f():
        ku((0,0,.46),(.42,.40,.055),'krem',pah=.022,olc=1.);ku((0,.215,.80),(.38,.040,.26),'krem',don(-.13,0),.018,olc=1.)
        for s in(-1,1): boru([(s*.15,.225,.90),(s*.17,.20,.50),(s*.17,.17,.44),(s*.17,-.15,.43),(s*.20,-.20,0)],.011,'krom',8);boru([(s*.17,.10,.43),(s*.19,.235,0)],.011,'krom',8)
    yer(f,x,y,0.,a)
yer(masa9,MSX,MSY,0.);sndl9(MSX-.80,MSY,math.pi/2+.1);sndl9(MSX+.10,MSY-.62,math.pi-.25) if 0 else sndl9(MSX+.82,MSY+.05,-math.pi/2-.2)
par('Kupa','Kupa',(MSX-.28,MSY-.10,.80),(0,0,1),0,lambda:(tor((MSX-.28,MSY-.10,.762),(0,0,1),[(0,0),(.001,.040),(.004,.043),(.084,.043),(.086,.045,'mavi'),(.090,.045,'mavi'),(.0901,.040,'mavi'),(.02,.038),(.0201,0)],'beyaz',22),boru([(MSX-.237,MSY-.10,.832),(MSX-.205,MSY-.10,.828),(MSX-.203,MSY-.10,.795),(MSX-.238,MSY-.10,.784)],.0055,'beyaz',7)))
res('defter',(MSX-.05,MSY-.22,.7635),(1,.10,0),(-.10,1,0),.17,.112);boru([(MSX+.05,MSY-.24,.766),(MSX+.12,MSY-.13,.766)],.0035,'kalem',6);tor((MSX+.18,MSY+.08,.762),(0,0,1),[(0,0),(.001,.05),(.05,.085),(.052,.082),(.012,.045),(.0121,0)],'turkuaz',22);[tor((MSX+.18+.035*math.cos(k*2.1),MSY+.08+.035*math.sin(k*2.1),.782),(0,0,1),[(0,0),(.006,.022),(.024,.031),(.044,.022),(.050,0)],'mercan' if k else 'kirmizi',14) for k in range(3)]      # kâsede bostanın domatesleri
SV=(-1.75,.62+.7,1.95);disk((SV[0]+.046,SV[1],SV[2]),(1,0,0),.135,'kadran',32);tor(SV,(1,0,0),[(0,.165),(.03,.170),(.055,.155),(.056,.137),(.044,.135)],'turkuaz',32);nD=np.array((1.,0,0));oD=np.array((SV[0]+.049,SV[1],SV[2]));par('SaatAkrep','Saat',oD,-nD,0,lambda:ibre9(oD,nD,0,.0065,.070));par('SaatYelkovan','Saat',oD+nD*.002,-nD,0,lambda:ibre9(oD+nD*.002,nD,0,.0045,.105))
res('takvim',(2.446,2.55,1.62),(0,-1,0),(0,0,1),.30,.43)
# üst raf: tabaklar ve kavanozlar, evyenin sağında arka kapının yanı değil; ocağın solunda yan duvar
ku((-1.75+.10,2.30,1.52),(.20,.90,.022),'dograma',olc=1.);[ku((-1.75+.05,2.30+s*.36,1.45),(.08,.02,.13),'dograma') for s in(-1,1)]
for k in range(5): tor((-1.64,1.98+.13*k,1.531),(0,0,1),[(0,0),(.001,.040),(.10,.040),(.115,.030),(.116,.034,'galvaniz'),(.130,.034,'galvaniz'),(.131,0,'galvaniz')],('sise','krem','kutu','sise','mercan')[k],16)
tor((-1.64,2.68,1.531),(0,0,1),[(0,0),(.001,.055),(.02,.085),(.022,.080)],'beyaz',18)
# ================ oturma odası: koltuk, radyo, soba, dolap, askı, aile çerçeveleri
def kanepe():
    ku((0,0,.24),(1.80,.80,.26),'turkuaz',pah=.05,olc=1.);[ku((s*.42,-.05,.43),(.82,.68,.15),'turkuaz',pah=.05,olc=1.) for s in(-1,1)];ku((0,.31,.62),(1.76,.20,.48),'turkuaz',don(-.12,0),.07,olc=1.);[ku((s*.90,.0,.40),(.17,.80,.42),'turkuaz',pah=.06,olc=1.) for s in(-1,1)];[boru([(sx*.82,sy*.32,.12),(sx*.84,sy*.34,0)],.02,'mese',8) for sx in(-1,1) for sy in(-1,1)]
    n=len(V);ku((0,0,0),(1.0,.05,.42),'yorgan',don(-.12,0),.012,olc=1.);V[n:]=[(x*.62+.42,y+.205,z+.72) for x,y,z in V[n:]]
yer(kanepe,-3.15,OY-.42,0.) if 0 else yer(kanepe,-3.95,OY-.44,0.)
def radyo9():      # masa radyosu: ceviz kasa, bez hoparlör, tek kadran
    ku((0,0,.13),(.42,.19,.25),'mese',pah=.03,olc=.8);ku((-.075,-.092,.135),(.21,.012,.17),'kutu',pah=.004,olc=.3);[ku((-.075+.030*k,-.100,.135),(.005,.006,.17),'mese',pah=0.) for k in range(-3,4)];disk((.115,-.0965,.155),(0,-1,0),.046,'kadran',24);tor((.115,-.095,.155),(0,-1,0),[(0,.052),(.008,.050),(.0082,.046)],'pirinc',24);[tor((.085+.06*k,-.095,.065),(0,-1,0),[(0,.014),(.016,.012),(.017,0)],'krem',12) for k in(0,1)]
RX,RY=-4.72,-2.62;ku((RX,RY,.60),(.56,.50,.025),'mese',pah=.006,olc=1.);ku((RX,RY,.18),(.50,.44,.02),'mese',olc=1.);[ku((RX+a*.24,RY+b*.21,.30),(.036,.036,.60),'mese',olc=1.) for a in(-1,1) for b in(-1,1)];par('Radyo','Radyo',(RX,RY,.74),(0,0,1),0,lambda:yer(radyo9,RX,RY,.613,math.pi/2+.15));[ku((RX,RY+.02*k,.20+.018*k),(.22,.28,.016),('kagit','krem','kutu')[k],don(.12*k)) for k in range(3)]
def berjer(): ku((0,0,.27),(.70,.72,.26),'bez',pah=.05,olc=1.);ku((0,-.04,.43),(.52,.60,.13),'bez',pah=.05,olc=1.);ku((0,.29,.70),(.66,.18,.66),'bez',don(-.16,0),.07,olc=1.);[ku((s*.33,-.02,.45),(.14,.68,.34),'bez',pah=.05,olc=1.) for s in(-1,1)];[boru([(a*.28,b*.28,.15),(a*.30,b*.30,0)],.02,'mese',8) for a in(-1,1) for b in(-1,1)]
yer(berjer,-1.42,-2.95,0.,math.pi*.80) if 0 else yer(berjer,-3.1,-2.95,0.,math.pi*.93)
# gaz sobası değil, odun sobası: baca bacanın geldiği yerde (01, sağ yan)
SBX,SBY=1.35,-.72;tor((SBX,SBY,.0),(0,0,1),[(0,.0),(.001,.36),(.015,.36),(.016,0)],'galvaniz',24);[boru([(SBX+.19*math.cos(a),SBY+.19*math.sin(a),.02),(SBX+.15*math.cos(a),SBY+.15*math.sin(a),.20)],.018,'siyah',8) for a in np.arange(4)*1.57+.78];tor((SBX,SBY,.19),(0,0,1),[(0,.0),(.001,.17),(.03,.215),(.30,.225),(.55,.20),(.58,.225),(.60,.21),(.62,.08),(.63,0)],'siyah',28);boru([(SBX,SBY+.0,.80),(SBX,SBY,H)],.070,'siyah',14);tor((SBX,SBY,H),(0,0,-1),[(0,.14),(.01,.13),(.012,.07)],'galvaniz',20)
par('SobaKapak','Kapak',(SBX-.10,SBY-.215,.42),(0,0,1),-95,lambda:(ku((SBX,SBY-.222,.42),(.20,.022,.17),'siyah',pah=.006),[ku((SBX-.05+.05*k,SBY-.235,.42),(.012,.006,.09),'kir',pah=0.) for k in range(3)],tor((SBX+.075,SBY-.232,.42),(0,-1,0),[(0,.006),(.02,.006),(.03,.012),(.035,0)],'galvaniz',10)));ku((SBX-.02,-1.02+.0,.10),(.0,.0,.0),'siyah') if 0 else None
[boru([(SBX+.36+.07*(k%2),SBY-.24+.0,.06+.075*(k//2)),(SBX+.36+.07*(k%2),SBY+.16,.06+.075*(k//2))],.036,'kutu',9) for k in range(6)]
# askı: kasket, yağmurluk; altında alet kutusu
ku((1.10,Y0+.012,1.66),(.80,.024,.10),'mese',olc=1.);[boru([(1.10+.24*k,Y0+.02,1.67),(1.10+.24*k,Y0+.07,1.655),(1.10+.24*k,Y0+.09,1.70)],.006,'siyah',6) for k in(-1,0,1)]
yer(lambda:(ku((0,0,-.38),(.44,.10,.76),'sari' if 'sari' in Y else 'kutu',pah=.045,olc=1.),[ku((s*.25,.01,-.34),(.11,.09,.62),'sari' if 'sari' in Y else 'kutu',don(s*.07,1),.04,olc=1.) for s in(-1,1)]),1.34,Y0+.10,1.66)
def kasket(): tor((0,0,0),(0,0,1),[(0,.088),(.03,.098),(.07,.085),(.095,.045),(.10,0)],'mavi',20);n=len(V);ku((0,0,0),(.17,.11,.008),'mavi',pah=.003);V[n:]=[(x,y-.13,z+.012-.35*(y+.0)**2) for x,y,z in V[n:]]
par('Kasket','Giysi',(.86,Y0+.13,1.70),(0,0,1),0,lambda:yer(kasket,.86,Y0+.135,1.655,math.pi))
# duvarda çerçeveler: büyük aile fotoğrafı, iki küçük manzara
def asili9(ad,o,sag,w9,h9,ic): o=np.array(o,float);s=np.array(sag,float);n=np.array(ic,float);yx=abs(n[0])>.5;ku(o+n*.012,((.024,w9+.06,h9+.06) if yx else (w9+.06,.024,h9+.06)),'mese',olc=1.);res(ad,o+n*.0245,s,(0,0,1),w9,h9)
asili9('aile',(-4.0+.05,OY,1.62),(1,0,0),.46,.34,(0,-1,0));asili9('harita',(1.9,-2.72,1.62),(0,-1,0),.52,.41,(-1,0,0)) if 0 else asili9('pelikan',(-1.35,OY,1.58),(1,0,0),.52,.41,(0,-1,0))
ku((-1.35,OY-.17,.44),(.86,.30,.86),'mese',pah=.006,olc=1.2);ku((-1.35,OY-.17,.88),(.90,.33,.022),'mese',pah=.005,olc=1.2);[ku((-1.35+s*.21,OY-.325,.44),(.40,.014,.76),'mese',pah=.005,olc=1.) for s in(-1,1)];[tor((-1.35+s*.04,OY-.332,.50),(0,-1,0),[(0,.006),(.012,.012),(.020,0)],'pirinc',10) for s in(-1,1)]
cer9('aile',-1.62,OY-.15,.892,.15,.111,.2);tor((-1.12,OY-.15,.891),(0,0,1),[(0,0),(.001,.05),(.03,.065),(.10,.045),(.16,.022),(.19,.028),(.191,.02),(.02,.03),(.0201,0)],'mavi',18);[ (boru([(-1.12,OY-.15,1.05),(-1.12+.05*math.cos(a),OY-.15+.05*math.sin(a),1.20+.03*k)],.0028,'sise',5),tor((-1.12+.05*math.cos(a),OY-.15+.05*math.sin(a),1.20+.03*k),(math.cos(a)*.4,math.sin(a)*.4,1),[(0,.0),(.004,.022),(.012,.030),(.014,0)],('sari' if 'sari' in Y else 'kalem'),10)) for k,a in enumerate(np.linspace(0,5,5))]

# ---- yaşanmışlık: Earl'ün tarafı kullanılır, öteki taraf olduğu gibi durur; karısının fırçası ve şişesi şifonyerde, yerinden oynamamış. Oyunda açıklanmaz
tor((KX_+.02,KY_-.13,TC),(0,0,1),[(0,0),(.001,.030),(.095,.036),(.0951,.033),(.010,.028),(.0101,0)],'sise',24);ku((KX_-.03,KY_+.12,TC+.014),(.13,.19,.026),'turkuaz',don(.2),.003);ku((KX_-.03,KY_+.12,TC+.014),(.126,.186,.020),'kagit',don(.2),0.) ;boru([(KX_-.10,KY_+.05,TC+.031),(KX_-.02,KY_+.055,TC+.031)],.0025,'pirinc',6)
SY9=MY_+.30
def firca(): ku((0,.06,.012),(.055,.11,.014),'krem',pah=.006);ku((0,-.05,.012),(.020,.12,.012),'krem',pah=.005);ku((0,.06,.026),(.045,.10,.016),'supurge',pah=.003)
yer(firca,-4.72,SY9-.02,.839,.5);tor((-4.86,SY9+.03,.839),(0,0,1),[(0,0),(.001,.024),(.045,.026),(.055,.010),(.066,.010),(.0661,.016),(.085,.013),(.086,0)],'sise',18);tor((-4.60,SY9+.06,.839),(0,0,1),[(0,0),(.001,.03),(.012,.05),(.0121,.047),(.004,.03),(.0041,0)],'beyaz',22);tor((-4.60,SY9+.06,.845),(0,0,1),[(0,.010),(.002,.012),(.004,.010)],'pirinc',18)
boru([(-1.86,2.55,1.72),(-1.92,2.55,1.70),(-1.94,2.55,1.74)],.006,'siyah',6)      # kapı yanındaki çivide onun hasır şapkası
def hasir(): tor((0,0,0),(0,0,1),[(0,.0),(.0005,.20),(.006,.205),(.012,.17),(.016,.095),(.05,.092),(.095,.080),(.115,.045),(.120,0)],'kutu',36);tor((0,0,.018),(0,0,1),[(0,.0965),(.022,.0955)],'mavi',36)
yer(hasir,-1.875,2.55,1.60,0.,don(-math.pi/2+.06,1))
[ku((-2.62+.115*k,2.05+.02*k,.022),(.095,.26,.040),'bez',don(.12*k),.016,olc=.5) for k in(0,1)] if 0 else [yer(lambda:(ku((0,0,.010),(.095,.27,.018),'kutu',pah=.008),ku((0,.05,.040),(.10,.15,.045),'bez',pah=.02)),x9,y9,0.,a9) for x9,y9,a9 in((-2.14,2.35,1.9),(-2.02,2.52,1.6))]
boru([(BX_+YW/2,BB-YL-.01,.79),(BX_+YW/2+.02,BB-YL-.03,.55),(BX_+YW/2+.03,BB-YL-.02,.36)],.012,'mavi',7);boru([(BX_+YW/2,BB-YL+.01,.79),(BX_+YW/2+.03,BB-YL+.03,.50),(BX_+YW/2+.04,BB-YL+.03,.30)],.012,'mavi',7)      # pantolon askısı karyolanın topuzunda
asili9_=lambda *a:None
# mutfak: dökme demir tava, fırın kolunda bez, kibrit, ekmek kutusu, süzgeçte tek tabak, pencerede konserve kutusunda domates fideleri
tor((OCX-.21,OCY+.12,.941),(0,0,1),[(0,0),(.001,.105),(.045,.130),(.046,.124),(.008,.10),(.0081,0)],'siyah',30);boru([(OCX-.33,OCY+.10,.978),(OCX-.46,OCY+.05,.985)],.010,'siyah',7)
n9=9
for a9 in range(n9): x0,x1=OCX+.02+.16*a9/n9,OCX+.02+.16*(a9+1)/n9;w0,w1=[.006*math.sin(t9*2.1) for t9 in(a9,a9+1)];P9=[(x0,OCY-.374+w0,.46),(x1,OCY-.374+w1,.46),(x1,OCY-.370+w1*.4,.742),(x0,OCY-.370+w0*.4,.742)];q(P9,[bol('perde',.02+.03*a9,1),bol('perde',.05+.03*a9,1),bol('perde',.05+.03*a9,0),bol('perde',.02+.03*a9,0)]);q([(x,y+.002,z) for x,y,z in P9][::-1],[bol('perde',.02,.5)]*4)
ku((OCX+.33,OCY+.23,.922),(.055,.036,.016),'kirmizi',don(.3));ku((EVX-.60,Y1-.17,1.00),(.30,.20,.20),'krem',pah=.03,olc=.6);tor((EVX-.60,Y1-.272,1.03),(0,-1,0),[(0,.010),(.012,.008),(.018,.016),(.026,0)],'mese',14)
[boru([(EVX+.42+.035*k,EVY-.10,.905),(EVX+.42+.035*k,EVY-.10,.985)],.003,'krom',5) for k in range(6)];[boru([(EVX+.40,EVY-.10+d9,.906),(EVX+.62,EVY-.10+d9,.906)],.003,'krom',5) for d9 in(-.06,.06)] if 0 else None
for k,x9 in enumerate((-.38,-.20)):
    tor((x9,Y1-.02,1.083),(0,0,1),[(0,0),(.001,.036),(.10,.036),(.102,.038),(.103,.034),(.088,.033),(.0881,0,'kir')],('kirmizi','galvaniz')[k],20)
    for j in range(5): a9=j*1.26+k;h9=.10+.03*(j%3);boru([(x9,Y1-.02,1.17),(x9+.03*math.cos(a9),Y1-.02+.012*math.sin(a9),1.17+h9*.6),(x9+.055*math.cos(a9),Y1-.02+.02*math.sin(a9),1.17+h9)],.0022,'sise',4);c9=np.array((x9+.055*math.cos(a9),Y1-.02+.02*math.sin(a9),1.17+h9));u9=np.array((math.cos(a9),.3*math.sin(a9),.2))*.045;v9=np.array((-.3*math.sin(a9),math.cos(a9)*.3,.9))*.018;q([c9-v9,c9+u9*.5-v9*1.4,c9+u9,c9+u9*.5+v9*1.4],[bol('sise',.4,.4),bol('sise',.6,.4),bol('sise',.6,.6),bol('sise',.4,.6)]);q([c9-v9,c9+u9*.5+v9*1.4,c9+u9,c9+u9*.5-v9*1.4],[bol('sise',.4,.4),bol('sise',.6,.4),bol('sise',.6,.6),bol('sise',.4,.6)])
# oturma odası: berjerin kolunda gazete, sepette yün (yarım kalmış örgü), ikinci sandalyenin üstünde katlı battaniye, duvarda balık oltası, kapının yanında hava ölçer
ku((-3.36,-2.93,.632),(.16,.30,.012),'kagit',don(.1),.002);tor((-4.92,-1.55,0),(0,0,1),[(0,0),(.001,.14),(.20,.18),(.21,.19),(.211,.175),(.03,.13),(.0301,0)],'kutu',26);[tor((-4.92+dx,-1.55+dy,.17),(.3,.5,1),[(-.06,0),(-.045,.04),(0,.06),(.045,.04),(.06,0)],c9,18) for dx,dy,c9 in((-.05,.04,'mavi'),(.06,-.01,'kagit'),(-.01,-.08,'bez'))];[boru([(-4.96,-1.50,.18),(-4.80+.05*k,-1.42,.43)],.003,'galvaniz',5) for k in(0,1)]
[boru([(X0+.05,-3.42+.0,z0),(X0+.05,-2.9,z1)],.009,'mese',6) for z0,z1 in((1.98,2.02),)];tor((X0+.02,-3.15,1.62),(1,0,0),[(0,.085),(.02,.085),(.03,.075),(.031,.068)],'pirinc',28);disk((X0+.045,-3.15,1.62),(1,0,0),.068,'kadran',28)
# ================ banyo: ayaklı küvet, klozet, lavabo, ayna
def kuvet():      # oval gövde: iki kabuk arası dudak
    n=30;Hk=[(.10,.20,.52,.0),(.16,.26,.62,0),(.34,.33,.74,0),(.52,.36,.79,0),(.56,.385,.815,0),(.575,.375,.805,0),(.56,.345,.775,0),(.40,.31,.72,0),(.24,.25,.62,0),(.20,.16,.50,0)];R9=[[(b*math.cos(a)*(1.),c*math.sin(a),z) for a in np.linspace(0,2*math.pi,n+1)[:-1]] for z,b,c,_ in Hk]
    for A9,B9 in zip(R9,R9[1:]):
        for j in range(n): k=(j+1)%n;q([A9[j],A9[k],B9[k],B9[j]],[bol('beyaz',.1+.8*j/n,.4),bol('beyaz',.1+.8*(j+1)/n,.4),bol('beyaz',.1+.8*(j+1)/n,.6),bol('beyaz',.1+.8*j/n,.6)])
    q(R9[-1],[bol('beyaz',.5,.5)]*n);q(R9[0][::-1],[bol('beyaz',.5,.5)]*n);[boru([(a*.20,b*.46,.14),(a*.26,b*.52,.09),(a*.25,b*.53,.0)],.022,'krom',9) for a in(-1,1) for b in(-1,1)];boru([(0,.80,.0),(0,.80,.62),*yay((0,.80,.62),(0,.80,.70),(0,.70,.69),5)[1:]],.012,'krom',8);[tor((s*.07,.80,.58),(0,-1,0),[(0,.010),(.02,.010),(.03,.018),(.036,0)],'beyaz',12) for s in(-1,1)]
yer(kuvet,X1-.45,2.55,0.)
def kloz():
    tor((0,-.02,0),(0,0,1),[(0,.12),(.02,.125),(.10,.095),(.22,.10),(.34,.165),(.385,.175),(.387,.12),(.30,.09),(.28,0)],'beyaz',24);n=len(V);tor((0,0,.392),(0,0,1),[(0,.185),(.014,.183),(.016,0)],'mese',26);V[n:]=[(x,y*1.18-.04,z) for x,y,z in V[n:]];ku((0,.27,.58),(.44,.17,.34),'beyaz',pah=.025);ku((0,.27,.765),(.46,.19,.03),'beyaz',pah=.010)
yer(kloz,3.95,Y1-.36,0.);par('SifonKol','Sifon',(3.78,Y1-.182,.70),(0,1,0),-28,lambda:(tor((3.78,Y1-.180,.70),(0,-1,0),[(0,.012),(.010,.012),(.012,0)],'krom',10),boru([(3.78,Y1-.192,.70),(3.84,Y1-.194,.694)],.005,'krom',6)))
LX,LY=2.55+.24,3.02
def lav(): tor((0,0,0),(0,0,1),[(0,.11),(.03,.10),(.10,.065),(.55,.060),(.66,.09)],'beyaz',18);ku((0,0,.76),(.50,.42,.14),'beyaz',pah=.05);ku((0,.18,.88),(.50,.06,.10),'beyaz',pah=.02);n=len(V);tor((0,-.03,.8315),(0,0,1),[(0,.15),(.0005,.145),(.0006,0)],'krem',24);V[n:]=[(x*1.25,(y+.03)*.85-.03,z) for x,y,z in V[n:]];[tor((s*.10,.12,.832),(0,0,1),[(0,.012),(.025,.010),(.03,.020),(.036,0)],'krom',12) for s in(-1,1)];boru([(0,.13,.83),(0,.13,.89),(0,.09,.905),(0,.03,.88)],.009,'krom',8)
yer(lav,LX,LY,0.,math.pi/2);par('MuslukBanyo','Musluk',(LX-.12,LY+.10,.87),(0,0,1),70,lambda:ku((LX-.12,LY+.10,.872),(.05,.014,.012),'krom'),su='SuBanyo');par('SuBanyo','Su',(LX-.03,LY,.88),(0,0,1),0,lambda:tor((LX+.03,LY,.875),(0,0,-1),[(0,.005),(.045,.004),(.046,.012),(.047,0)],'krom',10))
AV_=json.load(open(K+'avlu.json'))['tulumba'];par('SuTulumba','Su',(AV_[0],AV_[1]-.27,AV_[2]+.74),(0,0,1),0,lambda:tor((AV_[0],AV_[1]-.27,AV_[2]+.735),(0,0,-1),[(0,.017),(.15,.014),(.46,.017),(.50,.05),(.501,0)],'krom',12))
ku((BX+.045,LY,1.50),(.09,.44,.60),'beyaz',pah=.008,olc=1.);par('Ayna','Kapak',(BX+.092,LY+.21,1.50),(0,0,1),-95,lambda:(ku((BX+.098,LY,1.50),(.014,.43,.59),'krom',pah=.003,olc=1.)));ku((X1-.03,1.25,1.35),(.02,.02,.02),'krom');boru([(X1-.02,1.02,1.18),(X1-.07,1.02,1.18),(X1-.07,1.36,1.18),(X1-.02,1.36,1.18)],.007,'krom',7);ku((X1-.075,1.19,.98),(.018,.28,.44),'bez',pah=.006,olc=.6);kilim(3.55,2.35,.5,.8,0.)
exec(s_[s_.index('# ================ çıktı'):].replace('SM_SO_','SM_CV_').replace('M_SO_','M_CV_').replace('/tmp/t/so_','/tmp/t/cv_').replace('/tmp/t/so.','/tmp/t/cv.'))
