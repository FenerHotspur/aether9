# OYUNCUNUN EVİ, iç mekân (4. aşama): a9_fi_future_ic.py'nin salon, mutfak ve yatak odası + banyo + ısıtıcı ve giysi odası -> Paket/OyuncuEvi/T_YE_Esya.png, /tmp/t/ye.blend, ayrı hareketli parçalar SM_YE_*.fbx
#   python3 Tools/a9_ye_ev.py;  python3 Tools/a9_oda_pisir.py ye pisir        Eksen a9_fc_ev.py'nindir. Satılık örnek evin yazıları ve satıcının eşyası burada yoktur: bu evde biri yaşıyor.
import os,re
R0='/home/claude/aether9/';os.makedirs(R0+'Kaynak_Varliklar/Paket/OyuncuEvi',exist_ok=True);S_=open(R0+'Tools/a9_fi_future_ic.py',encoding='utf-8').read()
def dg(a,b,n=1):
    global S_
    if a not in S_: raise SystemExit('YOK: '+a[:80])
    S_=S_.replace(a,b) if n==0 else S_.replace(a,b,n)
def sil(bas,son='\n'):
    global S_
    i=S_.find(bas)
    if i<0: raise SystemExit('YOK: '+bas[:80])
    S_=S_[:i]+S_[S_.index(son,i):]
[dg(a,b,0) for a,b in (('Paket/FutureIc/','Paket/OyuncuEvi/'),('T_FI_Esya','T_YE_Esya'),('SM_FI_Oda','SM_YE_Oda'),('M_FI_Esya','M_YE_Esya'),('/tmp/t/fi.blend','/tmp/t/ye.blend'),('/tmp/t/fi_isik.json','/tmp/t/ye_isik.json'))]
dg("'FUTURE CITY',font=Fk(40)","'PORT HALCYON',font=Fk(36)");dg("'SOLD THIS MONTH:  0'","'SUNRISE 6:35   LOW TIDE 7:10'");dg("font=Fk(24),fill=(180,50,40),anchor='mm')\ncizim('takvim'","font=Fk(17),fill=(180,50,40),anchor='mm')\ncizim('takvim'")
sil("yer(lambda:(ku((0,0,.04),(.50,.36,.055),'perde')");sil("yer(lambda:dik('kart0'");sil("for i in range(6): yat('brosur'");dg("yat('brosur',1.98,2.70,-.5,.15,.20,.446);","");dg(";yat('brosur',MX+.30,MY-.16,.6,.15,.20,.748)","");dg("yer(lambda:dik('kart1',.18,.12),-5.35,1.95,.61,0.)","0");dg("ku((-5.65,1.36,.17),(.66,.30,.22),'deri');ku((-5.65,1.205,.20),(.12,.02,.03),'pirinc');","")
# kapılar ayrı parçadır; duvarlara gerçek açıklık
dg('s.index("# ön duvar (x=X0")];exec(g)','s.index("# ön duvar (x=X0")].replace("z0<lh<z1 for","z0<max(lh,.07)<z1 for");exec(g)')      # süpürgelik kapı boşluğundan geçmesin
dg("yer(kanat,-2.68,4.03,0,math.radians(186));ku((-2.53,6.65,1.02),(.04,.80,2.03),'mese');[ku((-2.53,6.65+k_*.43,1.04),(.06,.06,2.08),'beyaz') for k_ in(-1,1)];ku((-2.53,6.65,2.10),(.06,.94,.06),'beyaz');tor((-2.50,6.95,1.0),(1,0,0),[(0,.012),(.03,.012),(.035,.028),(.06,.022)],'pirinc',12)","[ku((-2.60,6.65+k_*.43,1.04),(.16,.06,2.08),'beyaz') for k_ in(-1,1)];ku((-2.60,6.65,2.10),(.16,.94,.06),'beyaz')")
dg("duvar((XL,4.6,0),(0,1,0),3.26,ZT,(),**SI)","duvar((XL,4.6,0),(0,1,0),3.26,ZT,[(1.65,2.45,0,2.05)],**SI)")
dg("duvar((-6.86,4.2,0),(1,0,0),4.21,ZT,(),**SI)","duvar((-6.86,4.2,0),(1,0,0),4.21,ZT,[(.50,1.30,0,2.05)],**SI)")
i=S_.index("# --- yatak odası: başı sol duvarda");EK='''
# ================================ BANYO: x -5,10..-2,65, y 4,30..7,86 (1961: nane yeşili fayans, küçük mozaik döşeme)
BX0,BX1,BY0,BY1=-5.10,-2.65,4.30,7.86;FA=dict(alt='siva',lh=0.,ust='siva')
for (u_,a_,b_) in(((1,0,0),(BX0,BY0,0),BX1-BX0),): pass
dose_('mozaik',(BX0,BY0,0),(1,0,0),(0,1,0),BX1-BX0,BY1-BY0,.61,.61);izgara('siva',(BX0,BY1,ZT),(1,0,0),(0,-1,0),BX1-BX0,BY1-BY0,1.4)
duvar((BX1,BY1,0),(0,-1,0),BY1-BY0,ZT,[(BY1-7.05,BY1-6.25,0,2.05)],**FA);duvar((BX1,BY0,0),(-1,0,0),BX1-BX0,ZT,(),**FA);duvar((BX0,BY0,0),(0,1,0),BY1-BY0,ZT,(),**FA);duvar((BX0,BY1,0),(1,0,0),BX1-BX0,ZT,(),**FA)
def fayans(o,u,L,n):      # 11 cm'lik karo, 1,32 m; üstünde yuvarlak bitiş çıtası
    o,u,n=np.array(o,float),np.array(u,float),np.array(n,float);o=o+n*.009;izgara('fayans',tuple(o+np.array((0,0,1.32))),tuple(u),(0,0,-1),L,1.32,.44);a=o+np.array((0,0,1.325));boru([tuple(a),tuple(a+u*L)],.010,'seramik',6)
fayans((BX1,BY1,0),(0,-1,0),BY1-7.09,(-1,0,0));fayans((BX1,6.21,0),(0,-1,0),6.21-BY0,(-1,0,0));fayans((BX1,BY0,0),(-1,0,0),BX1-BX0,(0,1,0));fayans((BX0,BY0,0),(0,1,0),BY1-BY0,(1,0,0));fayans((BX0,BY1,0),(1,0,0),BX1-BX0,(0,-1,0))
ku((-2.60,6.65,.004),(.17,.80,.014),'mese');ku((-5.96,4.25,.004),(.80,.17,.014),'mese')
def bor(z,a,b,p=5.,n=36): return [(a*math.copysign(abs(math.cos(t))**(2/p),math.cos(t)),b*math.copysign(abs(math.sin(t))**(2/p),math.sin(t)),z) for t in(2*math.pi*(i+.5)/n for i in range(n))]      # yuvarlak köşeli kesit
def kase(L,ad,kapak=True):
    for A_,B_ in zip(L,L[1:]):
        n=len(A_)
        for i in range(n): j=(i+1)%n;q([A_[i],A_[j],B_[j],B_[i]],[bol(ad,.5,.5)]*4)
    if kapak: E=L[-1];c=tuple(np.mean(E,0));[q([E[i],E[(i+1)%len(E)],c],[bol(ad,.5,.5)]*3) for i in range(len(E))]
def kay(P,x,y): return [(a+x,b+y,c) for a,b,c in P]
# küvet: batı duvarı boyunca, duş başlığı güney duvarda; perde halkada
kx,ky=BX0+.39,BY0+.775
kase([bor(0,.385,.77,14),bor(.36,.385,.77,14),bor(.385,.388,.773,12),bor(.395,.375,.76,12),bor(.392,.315,.70,6),bor(.37,.300,.68,5),bor(.16,.265,.60,4),bor(.075,.21,.52,3.4),bor(.062,.10,.40,3)] if 0 else [kay(p,kx,ky) for p in(bor(0,.385,.77,14),bor(.36,.385,.77,14),bor(.385,.388,.773,12),bor(.395,.375,.76,12),bor(.392,.315,.70,6),bor(.37,.300,.68,5),bor(.16,.265,.60,4),bor(.075,.21,.52,3.4),bor(.062,.10,.40,3))],'seramik')
tor((kx,ky-.30,.066),(0,0,1),[(0,.032),(.004,.030),(.005,.004,'koyu')],'krom',16)
boru([(kx,BY0,1.96),(kx,BY0+.12,1.99),(kx,BY0+.17,1.95)],.010,'krom',8);tor((kx,BY0+.16,1.965),(0,.45,-1),[(0,.012),(.03,.016),(.06,.036),(.07,.038),(.072,.030,'koyu')],'krom',18);tor((kx,BY0,1.96),(0,1,0),[(0,.032),(.008,.028)],'krom',16)
boru([(kx,BY0,.56),(kx,BY0+.11,.56),(kx,BY0+.135,.52)],.020,'krom',10)
boru([(BX0+.78,BY0,1.98),(BX0+.78,BY0+1.60,1.98),(BX0,BY0+1.60,1.98)],.011,'krom',8)
def perdeb(y0,y1,x):
    n=26
    for i in range(n):
        a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n;f=lambda t:x+.030*math.sin(t*1.85);P=[(f(i),a,.22),(f(i+1),b,.22),(f(i+1)*.6+x*.4,b,1.95),(f(i)*.6+x*.4,a,1.95)];uv=[bol('dusperde',*t) for t in((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0))];q(P,uv);q([(p[0]-.004,p[1],p[2]) for p in P[::-1]],uv[::-1])
    for i in range(0,n+1,3): tor((x,y0+(y1-y0)*i/n,1.965),(0,1,0),[(-.004,.018),(.004,.018)],'krom',10)
perdeb(BY0+1.02,BY0+1.56,BX0+.78)
ku((BX0+.05,BY0+1.20,1.02),(.10,.16,.03),'seramik');ku((BX0+.06,BY0+1.20,1.05),(.055,.09,.028),'sabun')
# klozet (kapağı ayrı parça): batı duvarında, +X'e bakar
tx,ty=BX0+.10,6.62
ku((tx+.0,ty,.62),(.19,.50,.36),'seramik');ku((tx+.0,ty,.812),(.215,.53,.03),'seramik');kase([kay(p,tx+.40,ty) for p in(bor(0,.20,.115,3),bor(.06,.175,.10,3),bor(.18,.17,.10,2.6),bor(.30,.225,.165,2.4),bor(.385,.245,.185,2.3),bor(.40,.24,.18,2.3),bor(.398,.185,.13,2.2),bor(.30,.15,.105,2.1),bor(.235,.10,.07,2.))],'seramik',False);W_=bor(.262,.128,.088,2.05);kase([kay(W_,tx+.40,ty)],'su');ku((tx+.14,ty,.33),(.20,.22,.12),'seramik')
boru([(tx+.10,ty+.19,.735),(tx+.125,ty+.19,.735),(tx+.125,ty+.12,.725)],.007,'krom',6);boru([(BX0,ty-.17,.18),(BX0+.05,ty-.17,.18),(BX0+.07,ty-.17,.42)],.006,'krom',6);tor((BX0+.05,ty-.17,.18),(0,0,1),[(-.012,.014),(.012,.014)],'krom',8)
for i_ in range(1): tor((BX0+.075,ty+.40,.70),(0,1,0),[(0,.012),(.001,.054),(.11,.054),(.111,.012)],'seramik',20);boru([(BX0,ty+.395,.76),(BX0+.075,ty+.395,.70),(BX0+.075,ty+.515,.70)],.005,'krom',6)
# lavabo: kuzey duvar, krom ayaklı; musluklar ayrı döner
lx,ly=-3.92,BY1-.25
kase([kay(p,lx,ly) for p in(bor(.70,.15,.12,3),bor(.76,.27,.22,5),bor(.83,.29,.245,8),bor(.855,.288,.243,8),bor(.858,.275,.23,7))],'seramik',False);kase([kay(p,lx,ly-(.025 if i else 0)) for i,p in enumerate((bor(.858,.275,.23,7),bor(.856,.225,.15,3.4),bor(.80,.20,.13,2.8),bor(.735,.13,.085,2.3),bor(.722,.03,.03,2)))],'seramik');tor((lx,ly-.025,.724),(0,0,1),[(0,.022),(.003,.020),(.004,.004,'koyu')],'krom',14)
ku((lx,BY1-.012,.94),(.58,.024,.17),'seramik');boru([(lx,BY1-.055,.858),(lx,BY1-.055,.95),(lx,BY1-.15,.955),(lx,BY1-.165,.915)],.011,'krom',8)
[boru([(lx+s_*.25,ly-.20,.80),(lx+s_*.25,ly-.20,.02)],.013,'krom',8) for s_ in(1,-1)];boru([(lx+.25,ly-.20,.62),(lx-.25,ly-.20,.62)],.009,'krom',8);boru([(lx,ly-.02,.72),(lx,ly-.02,.50),(lx+.0,ly+.05,.45),(lx,ly+.10,.50),(lx,BY1,.52)],.017,'krom',10);[boru([(lx+s_*.10,BY1,.50),(lx+s_*.10,BY1-.05,.50),(lx+s_*.10,BY1-.06,.84)],.007,'krom',6) for s_ in(1,-1)]
def havluluk(x0,x1,y,z,ad,s_):
    boru([(x0,y,z),(x0,y+s_*.07,z),(x1,y+s_*.07,z),(x1,y,z)],.008,'krom',8);n=8;a,b=x0+.05,x1-.05
    for yy,d in((y+s_*.082,.52),(y+s_*.058,.34)):
        for i in range(n): x_a,x_b=a+(b-a)*i/n,a+(b-a)*(i+1)/n;w=lambda i:.006*math.sin(i*2.1);P=[(x_a,yy+s_*w(i),z-d),(x_b,yy+s_*w(i+1),z-d),(x_b,yy,z+.008),(x_a,yy,z+.008)];uv=[bol(ad,*t) for t in((i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0))];q(P,uv);q(P[::-1],uv[::-1])
havluluk(-3.50,-2.95,BY0,1.22,'havlu',1);havluluk(lx-.92,lx-.40,BY1,1.18,'havlu2',-1)
ku((lx+.0,BY1-.055,1.52),(.44,.11,.60),'seramik');[tor((lx+s_*.33,BY1,1.68),(0,-1,0),[(0,.045,'krom'),(.02,.045,'krom'),(.05,.055),(.13,.050),(.16,.012)],'isik',16) for s_ in(1,-1)];[ISK.append((lx+s_*.33,BY1-.24,1.68,.16)) for s_ in(1,-1)]      # ecza dolabı (kapağı aynalı, ayrı parça)
tor((lx-.20,BY1-.12,.862),(0,0,1),[(0,.032),(.09,.034),(.088,.030),(.01,.028)],'yesilcam',16);[boru([(lx-.20+.01*s_,BY1-.12,.87),(lx-.20+.034*s_,BY1-.11,1.035)],.0035,c_,5) for s_,c_ in((1,'kirmizi'),(-1,'su_yesili'))];ku((lx+.20,BY1-.12,.868),(.075,.05,.022),'sabun')
tor((-2.95,4.62,0),(0,0,1),[(0,.17),(.02,.18),(.52,.21),(.53,.215),(.56,.215),(.585,.17),(.59,.02)],'hasir',20);ku((-3.55,7.30,.035),(.28,.27,.05),'krem');tor((-3.55,7.36,.061),(0,0,1),[(0,.055,'krom'),(.004,.055,'krom'),(.0045,.048)],'beyaz',18)
n=30
for i in range(n): a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n;o_=lambda a:(-4.02+.36*math.cos(a),5.12+.52*math.sin(a),.014);q([(-4.02,5.12,.016),o_(a0),o_(a1)],[bol('su_yesili',.5,.5)]*3)
tor((-3.85,6.0,ZT),(0,0,-1),[(0,.12,'krom'),(.02,.12),(.05,.14),(.10,.12),(.13,.05),(.131,.001)],'isik',18);ISK.append((-3.85,6.0,ZT-.20,.42))
ku((BX1-.004,7.22,1.22),(.008,.075,.115),'krem')
# ================================ ISITICI VE GİYSİ ODASI: x -6,86..-5,20, y 4,30..7,86 (yatak odasından girilir)
CX0,CX1=-6.86,-5.20;dose_('parke',(CX0,BY0,0),(1,0,0),(0,1,0),CX1-CX0,BY1-BY0,3.4,1.7);izgara('siva',(CX0,BY1,ZT),(1,0,0),(0,-1,0),CX1-CX0,BY1-BY0,1.4)
duvar((CX1,BY0,0),(-1,0,0),CX1-CX0,ZT,[(CX1+5.56,CX1+6.36,0,2.05)],**SI);duvar((CX0,BY0,0),(0,1,0),BY1-BY0,ZT,(),**SI);duvar((CX0,BY1,0),(1,0,0),CX1-CX0,ZT,(),**SI);duvar((CX1,BY1,0),(0,-1,0),BY1-BY0,ZT,(),**SI)
[ku((x_,4.25,1.03),(.05,.16,2.06),'mese') for x_ in(-6.385,-5.535)];ku((-5.96,4.25,2.075),(.90,.17,.06),'mese')
boru([(CX1-.32,BY0,1.70),(CX1-.32,6.45,1.70)],.016,'krom',10);ku((CX1-.24,5.38,1.86),(.46,2.14,.03),'mese')
def giysi(y,ad,boy,g=.40):      # askıdaki gömlek: omuzdan dökülen kumaş, kıvrımlı etek, iki kol
    x=CX1-.32;boru([(x,y,1.72),(x,y,1.66),(x-g/2,y,1.56),(x+g/2,y,1.56),(x,y,1.66)],.004,'krom',5);n,m=32,13;zt,zb=1.635,1.54-boy;fz=y*37.
    def nk(i,j):
        t=j/(m-1);z=zt+(zb-zt)*t**1.35;a=2*math.pi*i/n;om=math.sin(min(1.,(zt-z)/.105)*math.pi/2)**.75;w=(.075+(g/2-.055)*om)*(1-.05*math.sin(math.pi*t));d=.020+.020*om+.012*t;k=t*(.015*math.sin(6*a+fz)+.008*math.sin(11*a+2*fz+3*t));return (x+(w+k*.6)*math.cos(a),y+(d+k)*math.sin(a),z+(.012*math.sin(3*a+fz)*t if j==m-1 else 0.))
    P=[[nk(i,j) for i in range(n)] for j in range(m)];uk=lambda p:bol(ad,min(max(.5+(p[0]-x)/.62,.01),.99),min(max((1.66-p[2])/1.25,.01),.99))
    for j in range(m-1):
        for i in range(n): c=[P[j][i],P[j+1][i],P[j+1][(i+1)%n],P[j][(i+1)%n]];q(c,[uk(p) for p in c])
    for s_ in(1,-1):
        KL=[];h=[(g/2-.045,1.565,.050,.026),(g/2+.012,1.52,.046,.030),(g/2+.030,1.38,.040,.030),(g/2+.030,1.20,.036,.027),(g/2+.022,1.06,.032,.022)]
        for l_,(dx,z,rx,ry) in enumerate(h): KL.append([(x+s_*dx+rx*math.cos(a),y+.012*math.sin(l_*2+fz)+(ry+.004*math.sin(3*a+l_))*math.sin(a),z) for a in(2*math.pi*k/10 for k in range(10))])
        for A_,B_ in zip(KL,KL[1:]):
            for i in range(10): c=[A_[i],B_[i],B_[(i+1)%10],A_[(i+1)%10]];q(c,[uk(p) for p in c])
for i,(ad_,b_) in enumerate((('kbeyaz',.76),('gomlek',.76),('kbeyaz',.74),('khaki',.78),('kmavi',.76),('koyu',1.02),('kkahve',.80),('kmavi',.76),('khaki',.98))): giysi(4.52+.145*i,ad_,b_)
for i,(w_,d_,h_,ad_) in enumerate(((.34,.42,.22,'hasir'),(.30,.36,.16,'krem'),(.38,.44,.26,'bej'))): ku((CX1-.24,4.66+.62*i,1.875+h_/2),(w_,d_,h_),ad_)
[ku((CX1-.30+.02*(i%2),4.55+.27*i,.05),(.28,.09,.09),('koyu','deri','deri','beyaz')[i//2]) or 0 for i in range(6)]
hx,hy=CX0+.36,BY1-.38;tor((hx,hy,.10),(0,0,1),[(0,.24),(.01,.255),(1.42,.255),(1.45,.235),(1.47,.02)],'beyaz',28);[ku((hx+.17*math.cos(a),hy+.17*math.sin(a),.05),(.04,.04,.10),'koyu') for a in(.6,2.7,4.7)];ku((hx+.02,hy-.262,.36),(.17,.03,.24),'krem');tor((hx+.02,hy-.278,.30),(0,-1,0),[(0,.030),(.018,.027)],'koyu',14)
boru([(hx-.10,hy,1.56),(hx-.10,hy,2.10),(CX0,hy,2.10)],.011,'bakir' if 'bakir' in Y else 'pirinc',8);boru([(hx+.10,hy,1.56),(hx+.10,hy,2.20),(hx+.10,BY1,2.20)],.011,'bakir' if 'bakir' in Y else 'pirinc',8);boru([(hx+.02,hy-.25,.16),(hx+.02,hy-.31,.16)],.012,'pirinc',8)
ku((-5.72,BY1-.36,.46),(.70,.66,.90),'beyaz');ku((-5.72,BY1-.05,1.0),(.70,.10,.18),'krem');[tor((-5.72+.20*s_,BY1-.10,1.0),(0,-1,0),[(0,.034),(.025,.030),(.027,.002)],'krom',16) for s_ in(1,-1)];ku((-5.72,BY1-.40,.914),(.46,.42,.012),'krem')
ku((CX0+.05,5.10,.98),(.06,.34,1.45),'perde');[boru([(CX0+.09,5.0,.05),(CX0+.09,5.22,1.0)],.010,'krom',6)]
tor((-6.0,5.9,ZT),(0,0,-1),[(0,.05,'beyaz'),(.03,.045,'beyaz'),(.045,.03),(.10,.034),(.14,.018),(.15,.001)],'isik',14);ISK.append((-6.0,5.9,ZT-.22,.45));boru([(-5.95,5.9,ZT-.02),(-5.95,5.9,1.75)],.0025,'beyaz',4)
# ışık düğmeleri (her odanın kendi lambası): gövdeleri duvarda, dili ayrı parça
for (x_,y_,z_),e_ in(((-.90,1.274,1.18),1),((.62,4.614,1.18),1),((-2.664,2.85,1.18),0)): ku((x_,y_,z_),(.075,.008,.115) if e_ else (.008,.075,.115),'krem')
''';S_=S_[:i]+EK+S_[i:]
# banyonun yüzeyleri atlasın boş köşesine çizilir
FAY='''
def fay(w,h,n,renk,oy,der):
    t=np.full((h,w,3),np.float32((186,192,190)));s=w//n;g_=max(2,s//22);r9=np.random.default_rng(61)
    for i in range(h//s+1):
        for j in range(n): c=np.float32(renk[r9.integers(len(renk))])*(1+oy*(r9.random()-.5));t[i*s+g_:(i+1)*s-0,j*s+g_:(j+1)*s]=c
    b=cv2.GaussianBlur(t,(0,0),.8);return b*(1+der*ncd(h,w,18.))[...,None]
yuzey('fayans',3560,1600,252,252,fay(252,252,4,[(178,208,176)],.05,.02),62);yuzey('mozaik',3820,1600,252,252,fay(252,252,12,[(206,212,208),(188,204,172),(150,170,176),(214,214,206)],.10,.04),70)
_g=lambda w,h:np.mgrid[0:h,0:w].astype('f4');yy,xx=_g(252,180);t=np.zeros((180,252,3),'f4');t[:]=(226,232,232)
for i in range(9): cx,cy=28+(i*83)%230,22+(i*59)%150;m=np.hypot(xx.T[:180,:252] if 0 else np.mgrid[0:180,0:252][1]-cx,np.mgrid[0:180,0:252][0]-cy)<15;t[m]=[(120,176,150),(118,130,206),(96,190,226)][i%3]
yuzey('dusperde',3560,1856,252,180,cv2.GaussianBlur(t,(0,0),.7),90)
def hav(c,serit): t=np.zeros((88,120,3),'f4');t[:]=c;t[58:64]=serit;t[68:71]=serit;return t*(1+.10*ncd(88,120,1.))[...,None]
yuzey('havlu',3820,1856,120,88,hav((150,196,150),(222,232,232)),240);yuzey('havlu2',3944,1856,120,88,hav((112,128,206),(214,226,232)),240)
yuzey('seramik',4074,1600,20,60,np.float32((226,234,236))*np.ones((60,20,1),'f4'),58);yuzey('sabun',3820,1948,60,60,np.float32((176,196,232))*np.ones((60,60,1),'f4'),90);yuzey('su',3884,1948,60,60,np.float32((190,186,160))*np.ones((60,60,1),'f4'),56)
yy,xx=np.mgrid[0:88,0:120];t=np.zeros((88,120,3),'f4');t[:]=(206,214,220);t[(xx//6)%3==0]=(150,120,70);t[(yy//6)%4==0]*=.86;yuzey('gomlek',3948,1948,120,88,t,235)
# sahibin kendi fotogerçek resimleri (Paketler_2512/kumas, Paketler_2612/ic_esya, Paketler_2712/florida)
_P='/home/claude/aether9/Kaynak_Varliklar/'
def _kare(f,n,b=1.): t=cv2.imread(_P+f).astype('f4');m=min(t.shape[:2]);t=cv2.resize(t[:m,:m],(n,n),interpolation=cv2.INTER_AREA);return np.clip(t*b,0,255)
for ad_,f_,x_,b_,r_ in (('kmavi','K02_cotton_twill_blue',2292,1.15,236),('khaki','K03_khaki_drill',2536,1.0,236),('kot','K05_denim_worn',2780,1.15,236),('kbeyaz','K01_cotton_twill_white',3024,.95,236),('kkahve','K07_leather_glove',3268,.85,130)): yuzey(ad_,x_,1222,240,240,_kare('Paketler_2512/kumas/asil/%s.jpg'%f_,240,b_),r_)
_I=cv2.imread(_P+'Paketler_2612/ic_esya/asil/04.jpg');_p=lambda P,w,h:cv2.warpPerspective(_I,cv2.getPerspectiveTransform(np.float32([(a*.84,b*.84) for a,b in P]),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC).astype('f4')
_c=duzle(_p([(268,238),(552,210),(712,300),(372,382)],420,350),90,.8);_c+=(_c-cv2.GaussianBlur(_c,(0,0),2.))*.8;_m=_c.mean((0,1));yuzey('cicek',3514,1222,420,350,np.clip(_m*.84+(_c-_m)*1.35,0,255),240)
yuzey('klima',1540,1388,400,190,np.clip(_p([(668,612),(985,558),(1013,735),(705,803)],400,190)*1.05,0,255),120)
for _ad in('beyaz','krem','su_yesili','bej','kirmizi','sari','yesil'):
    if _ad in Y: x_,y_,w_,h_=Y[_ad];_t=A[y_:y_+h_,x_:x_+w_,:3].astype('f4');_m=_t.mean((0,1));A[y_:y_+h_,x_:x_+w_,:3]=np.clip(_m+(cv2.GaussianBlur(_t,(0,0),1.2)-_m)*.24,0,255)      # fırın boyası: pürüzlü sıva gibi görünmesin
import glob as _gl
_a=cv2.imread(_gl.glob(_P+'Paketler_2712/florida/027_*')[0]).astype('f4');_h=_a.shape[0];yuzey('aile',1946,1388,160,160,cv2.resize(_a[int(.215*_h):int(.795*_h),int(.215*_h):int(.795*_h)],(160,160),interpolation=cv2.INTER_AREA),110)
''';i=S_.index("exec(son)\n");S_=S_[:i]+FAY+S_[i:]
# HAREKETLI PARCALAR: her biri kendi menteşesi ya da rayı olan ayrı nesne; liste parca.json'a yazılır (A9House okur)
PAR=r"""
PR=[]
def dunya(p,X,Y,Z,a): r=don(a)@np.array(p,float);return [float(r[0]+X),float(r[1]+Y),float(r[2]+Z)]
def par(ad,tur,X,Y,Z,a,m,e,mik,fn,**k):      # yerel m: menteşe noktası, e: eksen (dönme) ya da yol yönü (kayma), mik: derece ya da metre
    f0=len(F);yer(fn,X,Y,Z,a);PR.append(dict(ad=ad,tur=tur,yuz=[f0,len(F)],m=dunya(m,X,Y,Z,a),e=dunya(e,0,0,0,a),mik=mik,**k))
kapi=lambda w=.785:(ku((w/2+.004,0,1.02),(w,.04,2.02),'mese'),[tor((w-.07,s_*.02,1.0),(0,s_,0),[(0,.026),(.004,.026),(.005,.012),(.03,.012),(.035,.028),(.06,.022),(.062,.002)],'pirinc',14) for s_ in(1,-1)],[ku((w/2+.004,s_*.0215,z),(w-.24,.006,h_),'ceviz') for s_ in(1,-1) for z,h_ in((1.52,.72),(.55,.72))])
par('KapiYatak','Kapi',-2.60,4.02,0,-math.pi/2,(0,0,0),(0,0,1),-92,kapi)
par('KapiBanyo','Kapi',-2.60,6.255,0,math.pi/2,(0,0,0),(0,0,1),90,kapi)
par('KapiGiysi','Kapi',-5.565,4.25,0,math.pi,(0,0,0),(0,0,1),90,lambda:kapi(.79))
# sürgülü bahçe kapısı: sağ yarı sabit cam, sol yarı kayar
cam=lambda x0,x1,y:([ku((x,y,1.05),(.045,.03,2.02),'celik') for x in(x0+.05,x1-.02)],[ku(((x0+x1)/2,y,z),(x1-x0-.04,.03,.05),'celik') for z in(.05,2.03)])
cam(-.72,.60,7.92);par('KapiBahce','Kayan',0,0,0,0,(-1.34,7.88,0),(1,0,0),1.27,lambda:(cam(-2.0,-.68,7.88),ku((-1.95,7.855,1.0),(.03,.03,.22),'pirinc')))
def kutu(x0,x1,y0,y1,z0,z1,ad,ic,t=.02,on=False):      # önü (y1) açık dolap gövdesi, içi ayrı renk
    cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2;w,d,h=x1-x0,y1-y0,z1-z0
    ku((x0+t/2,cy,cz),(t,d,h),ad);ku((x1-t/2,cy,cz),(t,d,h),ad);ku((cx,y0+t/2,cz),(w-2*t,t,h),ad);ku((cx,cy+t/2,z0+t/2),(w-2*t,d-t,t),ad);ku((cx,cy+t/2,z1-t/2),(w-2*t,d-t,t),ad)
    e=.002;ku((x0+t+e,cy+t/2,cz),(e,d-t-.004,h-2*t),ic);ku((x1-t-e,cy+t/2,cz),(e,d-t-.004,h-2*t),ic);ku((cx,y0+t+e,cz),(w-2*t-.004,e,h-2*t),ic);ku((cx,cy+t/2,z0+t+e),(w-2*t-.004,d-t-.004,e),ic);ku((cx,cy+t/2,z1-t-e),(w-2*t-.004,d-t-.004,e),ic)
sise=lambda x,y,z,h,r,ad,kp='beyaz':tor((x,y,z),(0,0,1),[(0,r),(h*.62,r),(h*.80,r*.45),(h*.96,r*.42),(h*.961,r*.5,kp),(h,r*.5,kp),(h+.001,.001,kp)],ad,12)
teneke=lambda x,y,z,ad:tor((x,y,z),(0,0,1),[(0,.034,'krom'),(.004,.036,'krom'),(.006,.034),(.100,.034),(.102,.036,'krom'),(.106,.034,'krom'),(.107,.001,'krom')],ad,14)
# buzdolabı
BZ=(XR,5.04,0,math.pi/2)
def bgov():
    kutu(-.36,.36,0,.655,.06,1.045,'su_yesili','seramik',.03);kutu(-.36,.36,0,.655,1.045,1.56,'su_yesili','seramik',.03);ku((0,.33,.03),(.68,.58,.06),'koyu')
    for z in(.36,.62,.84): [boru([(-.325,y,z),(.325,y,z)],.0035,'krom',5) for y in np.arange(.08,.60,.052)];boru([(-.325,.60,z),(.325,.60,z)],.006,'krom',5)
    ku((0,.33,.19),(.62,.50,.17),'yesilcam');ku((0,.585,.19),(.64,.012,.18),'krom')
    sise(-.22,.42,.364,.235,.045,'beyaz','kirmizi');sise(-.11,.44,.364,.235,.045,'beyaz','kirmizi');sise(.03,.40,.364,.22,.032,'yesilcam','krom');sise(.11,.42,.364,.22,.032,'yesilcam','krom')
    ku((-.14,.36,.66),(.26,.16,.07),'bej');ku((.16,.38,.645),(.14,.08,.035),'krem');teneke(.02,.30,.844,'kirmizi');teneke(-.08,.42,.844,'su_yesili');tor((.20,.38,.844),(0,0,1),[(0,.05),(.05,.10),(.055,.095),(.02,.05)],'camkase',18);[tor((.20+.045*math.cos(a),.38+.045*math.sin(a),.885),(0,0,1),[(0,.012),(.018,.030),(.045,.032),(.062,.014),(.064,.002)],'kirmizi',10) for a in(0,2.1,4.2)]
    ku((-.16,.36,1.105),(.26,.12,.045),'krom');ku((.12,.34,1.125),(.20,.24,.08),'su_yesili');ku((.12,.34,1.19),(.18,.22,.05),'kirmizi');tor((.0,.10,1.012),(0,0,-1),[(0,.035,'krom'),(.03,.035),(.045,.02),(.05,.001)],'isik',12)
yer(bgov,*BZ)
par('Buzdolabi','Kapi',*BZ,(-.355,.665,.55),(0,0,1),105,lambda:(ku((0,.69,.545),(.71,.05,.985),'su_yesili'),ku((0,.660,.545),(.64,.012,.90),'seramik'),boru([(.29,.71,.62),(.29,.75,.62),(.29,.75,.90),(.29,.71,.90)],.013,'krom',8),res('not',[(.02,.7165,.62),(-.13,.7165,.62),(-.13,.7165,.82),(.02,.7165,.82)]),[ku((0,.615,z),(.60,.085,.012),'seramik') for z in(.20,.52)],[boru([(-.30,.575,z),(.30,.575,z)],.005,'krom',6) for z in(.27,.59)],[sise(x,.615,.207,.20,.028,ad,'krom') for x,ad in((-.20,'kehribar'),(-.12,'yesilcam'),(.05,'kehribar'),(.14,'kirmizi'))],[teneke(x,.615,.527,ad) for x,ad in((-.16,'su_yesili'),(.04,'kirmizi'))]),isik=[0,.42,.95])
par('Buzluk','Kapi',*BZ,(-.355,.665,1.30),(0,0,1),100,lambda:(ku((0,.69,1.305),(.71,.05,.50),'su_yesili'),ku((0,.660,1.305),(.64,.012,.44),'seramik'),boru([(.29,.71,1.13),(.29,.75,1.13),(.29,.75,1.32),(.29,.71,1.32)],.013,'krom',8),ku((-.18,.7165,1.47),(.12,.004,.03),'krom')))
# mutfak dolabı: üç çekmece, üç alt kapak, üç üst kapak
DL=(XR,5.42,0,math.pi/2);L_,N_=1.55,3
def dgov():
    ku((L_/2,.27,.045),(L_,.50,.09),'koyu');[ku((a+b_)/2 if 0 else ((a+b_)/2,.30,.885),(b_-a,.62,.04),'formika') if 0 else ku(((a+b_)/2,.30,.885),(b_-a,.62,.04),'formika') for a,b_ in((-.005,.50),(1.06,L_+.005))];[ku((.78,(a+b_)/2,.885),(.56,b_-a,.04),'formika') for a,b_ in((-.01,.12),(.52,.61))];kase([kay(p,.78,.32) for p in(bor(.909,.29,.21,12),bor(.911,.285,.205,12),bor(.906,.236,.180,9),bor(.80,.228,.172,8),bor(.735,.212,.155,7),bor(.728,.18,.12,5))],'krom');tor((.78,.32,.729),(0,0,1),[(0,.038),(.002,.036),(.003,.024,'koyu')],'krom',18);ku((.78,.578,.78),(L_/N_-.03,.02,.12),'emaye');ku((L_/2,.612,.885),(L_+.01,.012,.045),'krom');ku((L_/2,.012,1.0),(L_,.02,.20),'formika')
    for i in range(N_): kutu(L_*i/N_,L_*(i+1)/N_,0,.565,.09,.70,'emaye','bej');kutu(L_*i/N_,L_*(i+1)/N_,0,.565,.70,.865,'emaye','bej',.012) if i!=1 else None;kutu(L_*i/N_,L_*(i+1)/N_,.01,.328,1.48,2.24,'emaye','bej');ku((L_*(i+.5)/N_,.17,1.86),(L_/N_-.05,.28,.016),'bej');ku((L_*(i+.5)/N_,.24,.39),(L_/N_-.05,.42,.016),'bej') if i!=1 else None
    kase([kay(p,.26,.30) for p in(bor(.112,.10,.10,2),bor(.20,.115,.115,2),bor(.245,.118,.118,2),bor(.246,.108,.108,2),bor(.12,.095,.095,2))],'krom');boru([(.375,.30,.215),(.47,.36,.215)],.009,'koyu',6);kase([kay(p,.26,.28) for p in(bor(.40,.10,.10,2),bor(.45,.13,.13,2),bor(.452,.122,.122,2),bor(.41,.09,.09,2))],'koyu')
    sise(.70,.34,.112,.26,.045,'beyaz','su_yesili');sise(.82,.30,.112,.22,.04,'kehribar','beyaz');ku((.92,.34,.20),(.09,.06,.18),'kirmizi');boru([(.775,.30,.69),(.775,.30,.50),(.775,.20,.42),(.775,.10,.50),(.775,.03,.50)],.02,'krom',10)
    [teneke(1.12+.085*(i%4),.34-.10*(i//4),.40,('kirmizi','su_yesili','krem','bej','kirmizi','su_yesili')[i]) for i in range(6)];ku((1.20,.28,.17),(.20,.14,.12),'bej');sise(1.40,.32,.112,.24,.036,'yesilcam','krom')
    for j in range(6): tor((.18,.16,1.505+.011*j),(0,0,1),[(0,.05),(.012,.115),(.014,.113),(.004,.05)],'beyaz',20)
    for j in range(4): tor((.38,.16,1.505+.022*j),(0,0,1),[(0,.035),(.035,.070),(.037,.066),(.008,.032)],'su_yesili',16)
    [bardak(.12+.10*i,.17,1.872) for i in range(4)];[tor((.60+.085*(i%4),.12+.10*(i//4),1.505),(0,0,1),[(0,.028),(.11,.034),(.108,.031),(.008,.026)],'camkase',12) for i in range(8)]
    ku((.64,.17,1.955),(.17,.06,.17),'kirmizi');ku((.76,.17,1.945),(.05,.14,.15),'krem');ku((.90,.17,1.965),(.18,.07,.19),'su_yesili');[teneke(1.13+.085*i,.18,1.502,('krem','kirmizi','bej','su_yesili')[i]) for i in range(4)];tor((1.18,.17,1.870),(0,0,1),[(0,.05),(.13,.05),(.135,.052,'krom'),(.15,.052,'krom'),(.151,.001,'krom')],'camkase',14);tor((1.36,.17,1.870),(0,0,1),[(0,.06),(.10,.075),(.17,.06),(.172,.065,'pirinc'),(.19,.02,'pirinc'),(.21,.001,'pirinc')],'emaye',16)
yer(dgov,*DL)
def cekm(x,w,y,z,h,d,on,ad,tut,ic):      # ön yüz + üstü açık kutu + içindekiler
    ku((x,y,z),(w,.02,h),on);t=.008;zb=z-h/2+.020;ku((x,y-.01-d/2,zb),(w-.05,d,t),ad);[ku((x+s_*(w/2-.029),y-.01-d/2,zb+.035),(t,d,.07),ad) for s_ in(1,-1)];ku((x,y-.006-d,zb+.035),(w-.05,t,.07),ad);tut(x,y,z);ic(x,y-.01-d/2,zb+t/2)
tutm=lambda x,y,z:boru([(x-.04,y+.012,z),(x-.03,y+.032,z),(x+.03,y+.032,z),(x+.04,y+.012,z)],.006,'krom',6)
tutt=lambda x,y,z:tor((x,y+.008,z),(0,1,0),[(0,.010),(.02,.018),(.03,.014),(.031,.001)],'pirinc',12)
def catal(x,y,z):
    for i in range(3): ku((x-.12+.12*i,y,z+.012),(.004,.34,.024),'bej')
    for i in range(4):
        for j,(l_,w_) in enumerate(((.16,.020),(.17,.024),(.18,.016))): ku((x-.175+.12*j+.022*i,y+.03,z+.004+.003*(i%2)),(.009,l_,.003),'krom');tor((x-.175+.12*j+.022*i,y+.03-l_/2-.015,z+.003),(0,0,1),[(0,w_*.45),(.004,w_*.45),(.0041,.001)],'krom',8)
havl=lambda x,y,z:[ku((x-.10+.21*i,y,z+.022+.0),(.18,.30,.044),('havlu','havlu2')[i]) for i in(0,1)]
def ufak(x,y,z): ku((x-.14,y+.06,z+.018),(.055,.10,.034),'kirmizi');ku((x-.05,y+.02,z+.012),(.07,.12,.022),'bej');tor((x+.08,y,z+.0),(0,0,1),[(0,.035),(.045,.035),(.046,.012,'koyu')],'krem',16);[tor((x+.02+.05*i,y-.13,z+.012),(1,0,0),[(0,.011),(.04,.011),(.041,.003,'pirinc'),(.044,.003,'pirinc')],('kirmizi','koyu','kirmizi')[i],10) for i in range(3)]
for i,ic_ in((0,catal),(2,lambda x,y,z:(havl(x,y+.06,z),ufak(x,y-.09,z)))): x_=L_*(i+.5)/N_;w_=L_/N_-.03;par('Cekmece%d'%i,'Cekmece',*DL,(x_,.578,.78),(0,1,0),.32,(lambda x_=x_,w_=w_,ic_=ic_:cekm(x_,w_,.578,.78,.12,.46,'emaye','bej',tutm,ic_)))
def kpk(x,w,y,z,h,tz): ku((x,y,z),(w,.02,h),'emaye');boru([(x+w/2-.05,y+.012,tz),(x+w/2-.05,y+.032,tz-.01),(x+w/2-.05,y+.032,tz-.08),(x+w/2-.05,y+.012,tz-.09)],.006,'krom',6)
for i in range(N_):
    x_=L_*(i+.5)/N_;w_=L_/N_-.03;par('Alt%d'%i,'Kapak',*DL,(x_-w_/2,.568,.40),(0,0,1),105,(lambda x_=x_,w_=w_:kpk(x_,w_,.578,.40,.56,.62)));par('Ust%d'%i,'Kapak',*DL,(x_-w_/2,.328,1.86),(0,0,1),105,(lambda x_=x_,w_=w_:kpk(x_,w_,.338,1.86,.70,1.66)))
# ocak ve fırın
OC=(XR,7.38,0,math.pi/2)
def ogov():
    kutu(-.38,.38,0,.625,.14,.73,'beyaz','siyah',.05);ku((0,.32,.055),(.70,.56,.11),'koyu');ku((0,.632,.125),(.74,.012,.03),'beyaz');ku((0,.32,.81),(.76,.62,.16),'beyaz');ku((0,.05,1.05),(.76,.08,.30),'beyaz');[boru([(-.32,y,z),(.32,y,z)],.004,'krom',5) for z in(.32,.50) for y in np.arange(.10,.60,.06)];[tor((-.28+.14*i,.10,1.08),(0,1,0),[(0,.022,'beyaz'),(.004,.022,'beyaz'),(.005,.020),(.03,.018),(.031,.001)],'siyah',12) for i in range(5)];ku((0,.17,1.9),(.76,.32,.68),'emaye');ku((0,.332,1.9),(.70,.012,.60),'emaye');ku((0,.092,1.15),(.70,.004,.03),'krom')
yer(ogov,*OC);par('Firin','Firin',*OC,(0,.628,.165),(-1,0,0),84,lambda:(ku((0,.640,.42),(.66,.028,.52),'beyaz'),ku((0,.6555,.46),(.40,.004,.22),'siyah'),boru([(-.27,.655,.63),(-.27,.69,.63),(.27,.69,.63),(.27,.655,.63)],.012,'krom',8)),isik=[0,.34,.66])
for i,(x_,y_) in enumerate(((-.19,.48),(.19,.48),(-.19,.18),(.19,.18))): par('Goz%d'%i,'Goz',*OC,(x_,y_,.89),(0,0,1),0,(lambda x_=x_,y_=y_:(tor((x_,y_,.888),(0,0,1),[(0,.108,'krom'),(.004,.108,'krom'),(.0045,.098)],'koyu',24),[tor((x_,y_,.893),(0,0,1),[(0,r_-.007),(.006,r_-.005),(.006,r_+.005),(0,r_+.007)],'siyah',22) for r_ in(.032,.052,.072,.090)])))
# ekmek kutusu: tezgâhta düz gri bir kutu duruyordu (ye6, 29 Aralık). Yuvarlak kapağı yukarı ve arkaya döner, içinde yarısı kesilmiş somun
def yay_(r,a0,a1,w,ad,n=14,t=.0022):
    N_=lambda x,a,r_:(x,-math.cos(a)*r_,.082+math.sin(a)*r_);A_=np.radians(np.linspace(a0,a1,n+1))
    for i in range(n):
        for r_,yon in((r,1),(r-t,-1)): Q=[N_(-w/2,A_[i],r_),N_(w/2,A_[i],r_),N_(w/2,A_[i+1],r_),N_(-w/2,A_[i+1],r_)];uv=[bol(ad,*c) for c in((0,1-i/n),(1,1-i/n),(1,1-(i+1)/n),(0,1-(i+1)/n))];q(Q[::yon],uv[::yon])
EK=(XR-.22,6.72,.905,-math.pi/2)
def ekgov():
    ku((0,.004,.041),(.412,.262,.066),'beyaz');[ku((sx*.17,sy*.10,.004),(.03,.03,.008),'siyah') for sx in(-1,1) for sy in(-1,1)];[tor((sx*.200,0,.082),(sx,0,0),[(0,.001),(0,.134),(.005,.134),(.007,.130),(.0071,.001)],'beyaz',36) for sx in(-1,1)];[tor((sx*.1985,0,.082),(-sx,0,0),[(0,.001),(0,.129),(.0005,.129),(.0006,.001)],'krem',28) for sx in(-1,1)]
    yay_(.1235,98,186,.396,'krom');ku((0,0,.0765),(.392,.244,.005),'krem')
    kase([[(x-.045+z*1.,y,.112+w) for y,w,_ in bor(0,.056*k_,.040*k_,2.6)] for z,k_ in((-.105,.05),(-.103,.60),(-.092,.86),(-.06,1.),(.05,1.),(.088,.99),(.0885,.96),(.089,.02))],'pirinc')
    [kase([[(x_+z,y,.112+w) for y,w,_ in bor(0,.054*k_,.038*k_,2.6)] for z,k_ in((0,.02),(.0005,1.),(.010,1.),(.0105,.02))],'krem') for x_ in(.052,.068)]
yer(ekgov,*EK);par('EkmekKutusu','Kapak',*EK,(0,0,.082),(-1,0,0),84,lambda:(yay_(.1285,-9,97,.396,'krom',20),boru([(-.198,-.127,.064),(.198,-.127,.064)],.0045,'krom',8),tor((0,-.128,.092),(0,-1,0),[(0,.008),(.012,.008),(.014,.017),(.022,.018),(.027,.012),(.0275,.001)],'siyah',16)))
# musluklar: kolu döner, suyu ayrı parça
su_=lambda P,r:boru(P,r,'su',8);kol=lambda x,y,z,n=(0,0,1):(tor((x,y,z),n,[(0,.014),(.03,.014),(.032,.026),(.045,.028),(.055,.020),(.056,.001)],'krom',12))
par('MusMutfak','Musluk',XR-.07,ey+.10,.92,0,(0,0,0),(0,0,1),110,lambda:(kol(0,0,0),boru([(0,0,.044),(-.05,0,.052)],.007,'krom',6)),su='SuMutfak');par('SuMutfak','Su',0,0,0,0,(XR-.26,ey,1.07),(0,0,1),0,lambda:su_([(XR-.26,ey,1.075),(XR-.262,ey,.98),(XR-.262,ey,.916)],.0055))
par('MusLavabo','Musluk',lx+.13,BY1-.06,.858,0,(0,0,0),(0,0,1),110,lambda:(kol(0,0,0),boru([(0,0,.044),(0,-.045,.052)],.006,'krom',6)),su='SuLavabo');kol(lx-.13,BY1-.06,.858);par('SuLavabo','Su',0,0,0,0,(lx,BY1-.165,.915),(0,0,1),0,lambda:su_([(lx,BY1-.165,.918),(lx,BY1-.168,.84),(lx,BY1-.168,.742)],.005))
kol(kx-.10,BY0,.78,(0,1,0));par('MusDus','Musluk',kx+.10,BY0,.78,0,(0,.03,0),(0,1,0),140,lambda:(kol(0,0,0,(0,1,0)),boru([(0,.044,0),(0,.052,.045)],.006,'krom',6)),su='SuDus')
def dus():
    r9=np.random.default_rng(4)
    for i in range(26): a=i*2.39996;r_=.034*math.sqrt((i+.5)/26);x0,y0=kx+r_*math.cos(a),BY0+.19+r_*math.sin(a);boru([(x0,y0,1.90),(x0+(x0-kx)*1.6,y0+.14+(y0-BY0-.19)*1.6,1.10),(x0+(x0-kx)*3.4,y0+.36+(y0-BY0-.19)*3.4,.09)],.0011,'su',4)
par('SuDus','Su',0,0,0,0,(kx,BY0+.19,1.90),(0,0,1),0,dus)
# klozet: kapak ve sifon kolu
par('Kapak','Kapak',tx+.165,ty,.404,0,(0,0,0),(0,-1,0),97,lambda:(kase([kay(p,.235,0) for p in(bor(0,.235,.178,2.3),bor(.018,.24,.183,2.3),bor(.030,.225,.170,2.3))],'seramik'),kase([kay(p,.235,0) for p in(bor(0,.235,.178,2.3),bor(-.001,.001,.001,2))],'seramik',False),[ku((-.0,s_*.09,.008),(.035,.04,.022),'krom') for s_ in(1,-1)]))
par('Sifon','Sifon',tx+.10,ty+.19,.735,0,(0,0,0),(-1,0,0),28,lambda:boru([(0,0,0),(.025,0,0),(.027,-.07,-.010)],.007,'krom',8))
# ecza dolabı
EC=(lx,BY1,0,math.pi);yer(lambda:(kutu(-.22,.22,0,.108,1.22,1.82,'seramik','seramik',.012),[ku((0,.055,z),(.41,.085,.005),'camkase') for z in(1.41,1.61)],sise(-.14,.05,1.234,.13,.026,'kehribar','beyaz'),sise(-.06,.05,1.234,.10,.022,'yesilcam','krom'),ku((.08,.05,1.26),(.10,.03,.05),'bej'),sise(-.15,.05,1.414,.09,.018,'kehribar','beyaz'),sise(-.09,.05,1.414,.09,.018,'kehribar','beyaz'),tor((.08,.05,1.414),(0,0,1),[(0,.024),(.12,.024),(.121,.018,'kirmizi'),(.14,.018,'kirmizi'),(.141,.001,'kirmizi')],'beyaz',14),ku((-.05,.05,1.635),(.12,.04,.04),'beyaz'),ku((.12,.05,1.63),(.07,.05,.03),'kirmizi')),*EC)
par('Ecza','Kapak',*EC,(-.218,.110,1.52),(0,0,1),108,lambda:(ku((0,.118,1.52),(.44,.012,.60),'krom'),ku((0,.1245,1.52),(.415,.003,.575),'camkase')),ayna=[0,.1262,1.52,.415,.575])
# konsol çekmeceleri: katlı giysiler
KN=(-4.6,4.2,0,math.pi);yer(lambda:([kutu(sx*.325-.325,sx*.325+.325,.01,.468,z-.125,z+.125,'ceviz','bej',.015) for sx in(1,-1) for z in(.17,.42,.67)],ku((0,.24,.825),(1.36,.50,.03),'ceviz'),ku((0,.24,.03),(1.24,.42,.03),'koyuahsap')),*KN)
def giy(a,b): return lambda x,y,z:[ku((x-.14+.28*i,y+.02,z+.022+.013*j),(.24,.30,.012),(a,b)[(i+j)%2]) for i in(0,1) for j in range(4)]
for i,(sx,z,a_,b_) in enumerate(((1,.67,'kbeyaz','gomlek'),(-1,.67,'kmavi','khaki'),(1,.42,'kot','kmavi'),(-1,.42,'kbeyaz','kbeyaz'),(1,.17,'kot','koyu'),(-1,.17,'cicek','kbeyaz'))): par('Konsol%d'%i,'Cekmece',*KN,(sx*.32,.475,z),(0,1,0),.30,(lambda sx=sx,z=z,a_=a_,b_=b_:cekm(sx*.32,.60,.477,z,.21,.42,'koyuahsap','bej',tutt,giy(a_,b_))))
# klima (sahibin resmi), radyo, aile resmi
par('Klima','Klima',-5.05,.14,0,0.,(0,.12,.45),(0,1,0),0,lambda:(ku((0,.11,.45),(1.06,.22,.50),'krem'),res('klima',[(.53,.2215,.20),(-.53,.2215,.20),(-.53,.2215,.70),(.53,.2215,.70)])))
par('Radyo','Radyo',-5.02,3.96,.84,math.pi,(0,0,.08),(0,1,0),0,lambda:ku((0,0,.09),(.30,.14,.18),'krem'))
yer(lambda:(res('aile',[(-.07,.0,.004),(.07,.0,.004),(.07,-.035,.142),(-.07,-.035,.142)][::-1] if 0 else [(.07,.02,.004),(-.07,.02,.004),(-.07,-.015,.142),(.07,-.015,.142)]),ku((0,-.02,.004),(.10,.08,.006),'mese')),-4.18,3.98,.841,math.pi)
# televizyonun camı, telefonun ahizesi
TV=(2.86,1.02,0,-math.pi*.30);par('TV','TV',*TV,(-.05,-.234,.512),(0,-1,0),0,lambda:res('siyah',[(-.372,-.2345,.327),(.272,-.2345,.327),(.272,-.2345,.697),(-.372,-.2345,.697)]))
_t=open('/home/claude/aether9/Tools/a9_telefon.py',encoding='utf-8').read();exec(_t[_t.index('def _yk('):_t.index('def TEL_KARE(')])      # ortak telefon: sahibin 'her alet Evi'nin aletleri gibi' kararı (29 Aralık 01:29)
_k0=ku;ku=lambda c,s,ad,D=None,**k:_k0(c,s,ad,*(() if D is None else (D,)));_b0=boru;boru=lambda P,r,ad,m=8,kap=True:_b0(P,r,ad,m)
def disk(o,n,r,ad,m=32,yuk=(0,0,1)):
    n=np.array(n,float);n/=np.linalg.norm(n);y_=np.array(yuk,float);y_-=n*(y_@n);y_/=np.linalg.norm(y_);x_=np.cross(y_,n);o=np.array(o,float);A_=[2*math.pi*j/m for j in range(m)];q([o+r*(x_*math.cos(a)+y_*math.sin(a)) for a in A_],[bol(ad,.5+.5*math.cos(a),.5-.5*math.sin(a)) for a in A_])
T4=((0,1),(1,1),(1,0),(0,0))
yer(lambda:(tel9(),kordon9()),-2.25,4.24,.597,math.pi*1.5);par('Telefon','Telefon',-2.25,4.24,.597,math.pi*1.5,(0,.046,.150),(1,0,0),14,lambda:(ahz9(),sark9()))
# lamba düğmeleri: her oda kendi lambası
dil=lambda:(ku((0,.004,0),(.010,.012,.026),'beyaz'))
for ad,X9,Y9,Z9,a9,od in(('LmbSalon',-.90,1.278,1.18,0.,0),('LmbMutfak',.62,4.618,1.18,0.,1),('LmbYatak',-2.668,2.85,1.18,math.pi/2,2),('LmbBanyo',BX1-.008,7.22,1.22,math.pi/2,3)): par(ad,'Lamba',X9,Y9,Z9,a9,(0,0,0),(1,0,0),34,dil,oda=od)
ku((-.90,1.274,1.31),(.075,.008,.115),'krem');par('LmbVeranda','Lamba',-.90,1.278,1.31,0.,(0,0,0),(1,0,0),34,dil,oda=5)
par('LmbGiysi','Lamba',-5.95,5.9,1.75,0.,(0,0,0),(0,0,-1),0,lambda:(tor((0,0,-.03),(0,0,1),[(0,.004),(.012,.009),(.026,.006),(.03,.002)],'beyaz',10)),oda=4)
# oturma ve uyuma: yastık yerini gösterir (eksen: yüzün döneceği yön)
def minder(w,d,h,ad): kase([[(x,y,z) for x,y,_ in bor(0,w/2*k_,d/2*k_,3.4)] for z,k_ in((-h*.505,.02),(-h/2,.50),(-h*.36,.84),(-h*.12,1.),(h*.10,1.),(h*.34,.86),(h*.46,.58),(h*.5,.26))],ad)
def yan(w,h,d,ad): S=np.array(don(0));kase([[(x,-z*.94+y*.30,y) for x,y,_ in bor(0,w/2*k_,h/2*k_,3.4)] for z,k_ in((-d*.505,.02),(-d/2,.50),(-d*.36,.84),(-d*.12,1.),(d*.10,1.),(d*.34,.86),(d*.46,.58),(d*.5,.26))],ad)
par('Uyku','Yatak',-6.30,1.92,.735,0,(0,0,0),(1,0,0),0,lambda:minder(.36,.44,.13,'kmavi'))
par('Kanepe','Koltuk',1.02,3.90,.70,math.pi,(0,0,0),(0,1,0),0,lambda:yan(.42,.38,.14,'kkahve'))
par('Berjer','Koltuk',-.12,1.10,.66,-.55,(0,0,0),(0,1,0),0,lambda:yan(.40,.36,.13,'khaki'))
json.dump([{k:v for k,v in p.items()} for p in PR],open('/home/claude/aether9/Kaynak_Varliklar/Paket/OyuncuEvi/parca.json','w'),indent=0)
"""
dg("yer(lambda:(ku((0,0,.10),(.40,.26,.20),'krom'),tor((0,-.13,.10),(0,-1,0),[(0,.02),(.02,.012)],'siyah',8)),XR-.22,6.72,.905,-math.pi/2)","0")
dg("yatak(2.0,1.40,'yorgan',False)","yatak(2.0,1.40,'cicek',False)")
dg("for s_ in(-1,1): ku((-6.80+.30,2.25+s_*.34,.64),(.36,.58,.13),'beyaz')","for s_ in(-1,1): kase([[(x*(1-.10*(z/.075)**2)-6.80+.31,y*(1-.06*(z/.075)**2)+2.25+s_*.335,z+.645+.10*(-.12+x*-.35)) for x,y,_ in bor(0,.19*k_,.30*k_,3.6)] for z,k_ in((-.070,.55),(-.055,.86),(-.02,1.),(.015,1.),(.05,.88),(.072,.60),(.080,.28))],'kbeyaz')")
dg("ku((ex,ey,.912),(.40,.56,.002),'koyu');[ku((ex+s_*.21,ey,.915),(.03,.60,.02),'krom') for s_ in(1,-1)];[ku((ex,ey+s_*.29,.915),(.44,.03,.02),'krom') for s_ in(1,-1)];","")
# durağan eşya çıkar, parçalı olanı girer
dg("yer(buz,XR,5.04,0,math.pi/2);yer(lambda:dolap(1.55,3),XR,5.42,0,math.pi/2);yer(ocak,XR,7.38,0,math.pi/2)","0")
dg(";[tor((XR-.07,ey+s_*.10,.92),(0,0,1),[(0,.014),(.05,.014),(.055,.028),(.07,.022)],'krom',10) for s_ in(1,-1)]",";tor((XR-.07,ey-.10,.92),(0,0,1),[(0,.014),(.05,.014),(.055,.028),(.07,.022)],'krom',10)")
dg('exec(s[s.index("def kanepe("):s.index("yer(kanepe,")])','exec(s[s.index("def kanepe("):s.index("yer(kanepe,")].replace("ku((0,0,.24),(L,.86,.30),\'ekose\')","[ku((L*(i_-1.5)/4,0,.24),(L/4-.004,.86,.30),\'ekose\') for i_ in range(4)]").replace("ku((0,-.34,.62),(L-.1,.24,.56),\'ekose\',","[ku(((L-.1)*(i_-1.5)/4,-.34,.62),((L-.1)/4-.004,.24,.56),\'ekose\',",1).replace("(0,-.174,.985))))","(0,-.174,.985)))) for i_ in range(4)]",1).replace("ku((0,.425,.09),(L-.02,.02,.16),\'ekose\')","[ku(((L-.02)*(i_-1.5)/4,.425,.09),((L-.02)/4-.003,.02,.16),\'ekose\') for i_ in range(4)]"))')
dg("yer(telefon,-2.25,4.24,.597,math.pi*1.5)","0")
dg("for x0,x1,y in((-2.0,-.68,7.88),): [ku((x,y,1.05),(.045,.03,2.02),'celik') for x in(x0+.05,x1-.02)];[ku(((x0+x1)/2,y,z),(x1-x0-.04,.03,.05),'celik') for z in(.05,2.03)]","0")
i=S_.index("yer(lambda:(ku((0,.24,.42),(1.30,.46,.78),'ceviz')");j=S_.index(";cerc('manzara1'",i);S_=S_[:i]+"0"+S_[j:]
dg("boru([(tx+.10,ty+.19,.735),(tx+.125,ty+.19,.735),(tx+.125,ty+.12,.725)],.007,'krom',6);","");dg("ku((lx+.0,BY1-.055,1.52),(.44,.11,.60),'seramik');","")
PAR+="\n_y=Y['cicek'];json.dump([-7.0,-4.6,(_y[0]-2)/A.shape[1],(_y[0]+_y[2]+2)/A.shape[1],1-(_y[1]+_y[3]+2)/2048,1-(_y[1]-2)/2048],open('/tmp/t/ye_ortu.json','w'))\n"
i=S_.index("print('köşe'");S_=S_[:i]+PAR+S_[i:]
dg("exec(k1[:k1.index(\"json.dump\")]","exec(k1[:k1.index(\"json.dump\")].replace(\"l=me.uv_layers.new(name='UV0')\",\"at=me.attributes.new('parca','INT','FACE');pn=np.zeros(len(F),np.int32);[pn.__setitem__(slice(*p['yuz']),i+1) for i,p in enumerate(PR)];at.data.foreach_set('value',pn);l=me.uv_layers.new(name='UV0')\")")
# telefonun kareleri: satılık evin iki levhası bu evde yok, yeri boş
dg("exec(son)","_t=open('/home/claude/aether9/Tools/a9_telefon.py',encoding='utf-8').read();_g={};exec(_t.split('\\ndef TEL_DOKU')[0].split('\"\"\"')[2]+'\\n'+_t[_t.index('def TEL_KARE('):],_g)\nfor _k,(_x,_y,_w) in dict(kad=(2212,1604,440),bak=(2656,1604,152),krt=(2656,1760,152)).items():\n    _r=_g['TEL_KARE']('14')['tb_'+_k];A[_y:_y+_w,_x:_x+_w]=cv2.resize(_r,(_w,_w),interpolation=cv2.INTER_AREA);Y['tb_'+_k]=(_x,_y,_w,_w)\nexec(son)")
exec(compile(S_,'ye','exec'))
