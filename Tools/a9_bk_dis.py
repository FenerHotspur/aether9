# BAKKALIN DIŞI: 12 x 28 m ahşap yapı (gerçek iz), yalancı cephe, çizgili tente, vitrinler, arkada depo; önünde ahşap döşeme -> Florida/Bakkal/{SM_FL_BkEv,SM_FL_BkYol,SM_FL_BkKapi,SM_FL_BkCam}.fbx + T_FL_Bk.png, lamba.json
#   python3 Tools/a9_bk_dis.py;  python3 Tools/a9_fl_isik.py Bakkal BkEv 2048  (BkYol 1024, BkKapi 512).  Eksen a9_bk_oda.py ile aynıdır: ön yüz y = -6,2; arka y = 21,8.
s_=open('/home/claude/aether9/Tools/a9_so_oda.py',encoding='utf-8').read();i=s_.index('RM={k:cv2');j=s_.index("FB='/root");k=s_.index('# ---- duvar: 40 x 20')
exec(s_[:i].replace('Florida/SirenOda/','Florida/Bakkal/').replace('Florida/Siren/sahip/','Florida/Bakkal/sahip/').replace('N=4096;','N=2048;'));RM={'cephe':cv2.imread(KS+'04_cephe_yalibaskisi.jpg').astype('f'),'zemin':cv2.imread(KS+'01_zemin_mese.jpg').astype('f')};exec(s_[j:k])
t=isiksiz(cv2.resize(RM['cephe'],(1016,1016),interpolation=cv2.INTER_AREA),200);koy('tahta0',2,2,t*np.float32((.93,.96,.97)),205)
t=cv2.resize(isiksiz(RM['zemin'],300),(508,508),interpolation=cv2.INTER_AREA);g_=t.mean(2,keepdims=True);koy('doseme',1022,2,(t*.25+g_*.75)*np.float32((.95,1.05,1.12))*1.15,220)
def tab(d):
    d.rectangle([10,10,1005,245],outline=(170,40,34),width=8);d.text((508,100),"ORTEGA'S",font=fo(150),fill=(170,40,34),anchor='mm');d.text((508,200),'GROCERY    COLD MILK    FRESH ORANGES',font=fo(46),fill=(44,72,58),anchor='mm')
koy('tabela',2,1022,ciz(1016,256,(238,232,212),tab)*(1+.03*gr(256,1016,40))[...,None],150)
yy,xx=np.mgrid[0:252,0:508].astype('f');c=np.where((((xx//63.5)%2)<1)[...,None],duz((236,230,212),252,508),duz((52,104,82),252,508))*(1+.03*gr(252,508,30)+.05*np.sin(xx/9)*(yy/252))[...,None];koy('tente',1022,514,c,215)
def af(d):
    d.text((126,40),'TODAY',font=fo(44),fill=(170,40,34),anchor='mm')
    for i,s in enumerate(('Oranges','Corn','Bread, warm','Good company')): d.text((126,92+42*i),s,font=fo(40,FC),fill=(40,52,104),anchor='mm')
def ac(d): d.text((126,78),'OPEN',font=fo(96),fill=(44,72,58),anchor='mm');d.text((126,160),'unless there is',font=fo(36,FC),fill=(40,52,104),anchor='mm');d.text((126,200),'a launch',font=fo(36,FC),fill=(40,52,104),anchor='mm')
koy('afis',1534,2,ciz(252,252,(238,232,214),af),200);koy('acik',1790,2,ciz(252,252,(238,232,214),ac),200);koy('ice',1534,258,ciz(252,252,(224,230,230),lambda d:(d.text((126,126),'ICE',font=fo(150),fill=(60,100,140),anchor='mm'),d.rectangle([10,10,241,241],outline=(60,100,140),width=6))),130)
for n_,(ad,c,p) in enumerate((('yesil',(60,100,80),140),('krem',(226,220,200),190),('cati',(104,100,94),230),('beton',(166,162,150),225),('koyu',(36,36,36),160),('celik',(168,170,168),110),('ampul',(255,232,180),12),('kirmizi',(170,40,32),130),('mese',(150,104,62),170),('cam_',(60,70,72),70),('tel',(120,122,120),130),('toprak',(110,84,56),230))): w_=250;x,y=2+254*(n_%8),1284+254*(n_//8);koy(ad,x,y,duz(c,w_,w_)*(1+.05*gr(w_,w_,30)+.02*gr(w_,w_,1.4))[...,None],p)
cv2.imwrite(K+'T_FL_Bk.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]);j=s_.index('# ================ biçimler');k=s_.index('# ---- kabuk');exec(s_[j:k]);d_=open('/home/claude/aether9/Tools/a9_so_dis.py',encoding='utf-8').read();exec(d_[d_.index('def yaz(ad)'):d_.index('X0,X1,Y0,Y1,H=')])
X0,X1,Y0,Y1,H=-6.0,6.0,-6.2,21.8,3.8;KZ=2.20;VT=((-4.95,-.95),(.95,4.95));WZ0,WZ1=.62,2.70
def dis(o,u,L,H_,D_=()):
    o=np.array((*o,0.));u=np.array((*u,0.));XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(3.2,L,3.2)});ZK=sorted({0.,H_,*[v for v in(3.2,) if v<H_],*[v for d in D_ for v in d[2:]]})
    for a,b in zip(XK,XK[1:]):
        for z0,z1 in zip(ZK,ZK[1:]):
            if any(d[0]<(a+b)/2<d[1] and d[2]<(z0+z1)/2<d[3] for d in D_): continue
            k=int((a+b)/2/3.2);m=int((z0+z1)/2/3.2);f=lambda x,z:bol('tahta0',((x-k*3.2)/3.2) if k%2==0 else 1-(x-k*3.2)/3.2,1-(z-m*3.2)/3.2);q([o+u*x+np.array((0,0,z)) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))],[f(x,z) for x,z in((a,z0),(b,z0),(b,z1),(a,z1))])
dis((X0,Y0),(1,0),X1-X0,5.3,[(a-X0,b-X0,WZ0,WZ1) for a,b in VT]+[(-.55-X0,.55-X0,0.,KZ)]);dis((X1,Y0),(0,1),Y1-Y0,H,[(20.,21.2,0.,2.2),(13.,14.,1.4,2.3)]);dis((X1,Y1),(-1,0),X1-X0,H);dis((X0,Y1),(0,-1),Y1-Y0,H,[(6.,7.,1.4,2.3)])
# yalancı cephenin arkası, kalınlığı ve kornişi; beşik çatı
ku((0,Y0+.14,4.5),(X1-X0,.26,1.62),'krem',olc=2.);ku((0,Y0-.03,5.32),(X1-X0+.30,.40,.12),'yesil',olc=2.);ku((0,Y0-.02,5.18),(X1-X0+.12,.22,.14),'yesil',olc=2.);[ku((s*(X1+.01),Y0+.02,2.6),(.16,.16,5.2),'yesil',olc=2.) for s in(-1,1)]
ku((0,Y0-.05,4.42),(6.6,.05,1.62),'yesil',olc=2.);ku((0,Y0-.085,4.42),(6.4,.03,1.50),'krem',yuz={'-y':'tabela'},pah=0.)
RZ=5.05
for s in(-1,1):
    for a in range(7):
        y0,y1=Y0+.28+(Y1-Y0+.02)*a/7,Y0+.28+(Y1-Y0+.02)*(a+1)/7;q([(s*6.35,y0,H-.12),(s*6.35,y1,H-.12),(0,y1,RZ),(0,y0,RZ)][::s],[bol('cati',*t) for t in T4][::s]);q([(s*6.35,y0,H-.20),(s*6.35,y1,H-.20),(s*5.9,y1,H-.02),(s*5.9,y0,H-.02)][::-s],[bol('krem',*t) for t in T4][::-s])
    ku((s*6.36,(Y0+Y1)/2+.2,H-.15),(.05,Y1-Y0,.16),'krem',olc=2.)
q([(X1,Y1,H),(X0,Y1,H),(0,Y1,RZ-.05)],[bol('tahta0',1,1),bol('tahta0',0,1),bol('tahta0',.5,.6)]);tor((0,Y1-6,RZ-.1),(0,0,1),[(0,.14),(.7,.14),(.72,.22),(.82,.22),(.84,0)],'celik',14)
ku((0,(Y0+Y1)/2,-.265),(X1-X0-.04,Y1-Y0-.04,.47),'beton',olc=2.)      # üstü odanın zemininden 3 cm aşağıda: aynı yükseklikte iki yüzey titrer
# vitrin ve kapı çerçeveleri, tente (beş göz) ve kolları
for a,b in VT:
    for x in(a,b): ku((x,Y0+.05,(WZ0+WZ1)/2),(.12,.20,WZ1-WZ0+.12),'yesil')
    for z in(WZ0,WZ1): ku(((a+b)/2,Y0+.05,z),(b-a+.12,.20,.12),'yesil',olc=2.)
    ku(((a+b)/2,Y0+.02,WZ1-.45),(b-a,.06,.05),'yesil',olc=2.);ku(((a+b)/2,Y0-.02,.32),(b-a,.03,.46),'yesil',pah=.008,olc=2.)
for x in(-.60,.60): ku((x,Y0+.06,KZ/2),(.11,.22,KZ+.05),'yesil',olc=1.)
ku((0,Y0+.06,KZ+.05),(1.32,.22,.10),'yesil',olc=1.)
for i in range(10):
    a,b=-5.4+1.08*i,-5.4+1.08*(i+1);f=lambda u,v:bol('tente',(i%2)*.5+.5*u,v);P=[(a,Y0-1.45,2.72),(b,Y0-1.45,2.72),(b,Y0-.02,3.42),(a,Y0-.02,3.42)];q(P,[f(0,.8),f(1,.8),f(1,0),f(0,0)]);q([(p[0],p[1],p[2]-.012) for p in P][::-1],[f(0,.8),f(1,.8),f(1,0),f(0,0)][::-1])
    for k in range(3): x0,x1=a+(b-a)*k/3,a+(b-a)*(k+1)/3;xm=(x0+x1)/2;q([(x0,Y0-1.45,2.72),(x0+.03,Y0-1.45,2.56),(xm,Y0-1.45,2.52),(x1-.03,Y0-1.45,2.56),(x1,Y0-1.45,2.72)],[f(k/3+.02,.82),f(k/3+.04,.97),f(k/3+.166,1),f(k/3+.30,.97),f(k/3+.31,.82)]);q([(x1,Y0-1.447,2.72),(x1-.03,Y0-1.447,2.56),(xm,Y0-1.447,2.52),(x0+.03,Y0-1.447,2.56),(x0,Y0-1.447,2.72)],[f(k/3+.31,.82),f(k/3+.30,.97),f(k/3+.166,1),f(k/3+.04,.97),f(k/3+.02,.82)])
[boru([(x,Y0,2.30),(x,Y0-1.42,2.71)],.014,'celik',6) for x in(-5.35,0,5.35)];boru([(-5.4,Y0-1.44,2.71),(5.4,Y0-1.44,2.71)],.016,'celik',7)
for x in(-3.0,3.0): boru([(x,Y0,5.05),(x,Y0-.50,5.22),(x,Y0-.72,5.05)],.014,'koyu',6);tor((x,Y0-.72,5.08),(0,.35,-1),[(0,.03),(.03,.07),(.10,.16),(.105,.155),(.07,.08,'ampul'),(.12,.05,'ampul'),(.13,0,'ampul')],'yesil',16)
res('acik',(-1.62,Y0-.001+.10,1.95),(1,0,0),(0,0,1),.34,.34);res('afis',(1.75,Y0+.10,1.90),(1,0,0),(0,0,1),.40,.40)
# yanlar: yan kapı, depo penceresi, elektrik saati, tüp
ku((X1+.0,14.4,1.10),(.06,1.16,2.18),'yesil',olc=1.);ku((X1-.02,7.3,1.85),(.06,1.0,.9),'cam_');ku((X0+.02,15.3,1.85),(.06,1.0,.9),'cam_')
for x,y in((X1+.02,7.3),(X0-.02,15.3)): [ku((x,y+s*.50,1.85),(.06,.07,1.0),'yesil') for s in(-1,1)];[ku((x,y,1.85+s*.47),(.06,1.06,.07),'yesil') for s in(-1,0,1)]
ku((X1+.09,10.,1.5),(.16,.34,.46),'tel');boru([(X1+.06,10.,1.7),(X1+.06,10.,H-.1)],.02,'tel',7);[tor((X1+.30,17.2+.5*i,-.1),(0,0,1),[(0,.18),(1.15,.18),(1.27,.09),(1.30,.05),(1.38,.05),(1.39,0)],'celik',14) for i in range(2)]
yaz('BkEv')
# önündeki ahşap döşeme, basamak, bank, buz dolabı, varil saksı, portakal kasası rafı
for i in range(6):
    a,b=-6.2+12.4*i/6,-6.2+12.4*(i+1)/6;ku(((a+b)/2,Y0-1.02,-.07),(b-a-.006,1.96,.10),'mese',yuz={'+z':'doseme'})
ku((0,Y0-2.0,-.13),(12.4,.06,.16),'mese',olc=2.);[ku((x,Y0-1.02,-.35),(.20,1.8,.45),'beton') for x in np.linspace(-5.9,5.9,7)];ku((0,Y0-2.28,-.16),(2.2,.46,.14),'beton',olc=2.)
def bank(x):
    [ku((x,Y0-.42-.13*i,.42),(1.7,.11,.035),'mese',olc=1.7) for i in range(3)];[ku((x,Y0-.26,.62+.15*i),(1.7,.03,.10),'mese',olc=1.7) for i in range(2)];[(ku((x+s*.72,Y0-.55,.20),(.06,.42,.40),'yesil'),ku((x+s*.72,Y0-.27,.45),(.06,.05,.70),'yesil')) for s in(-1,1)]
bank(-3.4)
ku((5.15,Y0-.55,.72),(1.05,.72,1.46),'krem',yuz={'-y':'ice'},pah=.02);ku((5.15,Y0-.92,.72),(.08,.03,.30),'celik')
for x in(-1.25,1.25): tor((x,Y0-.45,-.02),(0,0,1),[(0,.20),(.02,.21),(.22,.25),(.42,.22),(.44,.20),(.40,.19,'toprak'),(.4001,0,'toprak')],'mese',16);[tor((x,Y0-.45,z),(0,0,1),[(0,r),(.03,r)],'celik',16) for z,r in((.05,.235),(.33,.243))];[boru([(x+.05*math.cos(a),Y0-.45+.05*math.sin(a),.36),(x+.16*math.cos(a),Y0-.45+.16*math.sin(a),.62+.04*(n%3)),(x+.24*math.cos(a),Y0-.45+.24*math.sin(a),.66)],.006,'yesil',5) for n,a in enumerate(np.linspace(0,6.0,11))]
kar=lambda ad,x0,x1,y0,y1,z:[q([(a,c,z),(min(a+3,x1),c,z),(min(a+3,x1),min(c+3,y1),z),(a,min(c+3,y1),z)],[bol(ad,*t) for t in T4]) for a in np.arange(x0,x1,3.) for c in np.arange(y0,y1,3.)]
kar('beton',X1+.05,X1+3.05,11.,17.,-.17);yaz('BkYol')
# kapı: camlı ahşap kanat, itme demiri; menteşe x -0,55, y -6,08
for x in(.05,1.01): ku((x,0,1.08),(.10,.05,2.12),'yesil')
for z,h_ in((.16,.28),(.98,.12),(2.08,.12)): ku((.53,0,z),(.88,.05,h_),'yesil')
ku((.53,0,.55),(.80,.022,.54),'yesil',pah=.006);[boru([(.12,s*.05,1.04),(.94,s*.05,1.04)],.013,'celik',8) for s in(-1,1)];[ku((x,s*.035,1.04),(.03,.04,.05),'celik') for x in(.12,.94) for s in(-1,1)];yaz('BkKapi')
for a,b in VT: q([(a,Y0+.07,WZ0),(b,Y0+.07,WZ0),(b,Y0+.07,WZ1),(a,Y0+.07,WZ1)],[bol('celik',*t) for t in T4])
yaz('BkCam')
json.dump([[x,Y0-.72,4.95,34.,'nokta'] for x in(-3.0,3.0)]+[[x,Y0-.8,2.55,16.,'nokta'] for x in(-2.6,2.6)],open(K+'lamba.json','w'));json.dump(dict(BkEv=['BkYol'],BkYol=['BkEv']),open(K+'komsu.json','w'))
