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
def giysi(y,ad,boy,g=.40):
    x=CX1-.32;boru([(x,y,1.72),(x,y,1.66),(x-g/2,y,1.56),(x+g/2,y,1.56),(x,y,1.66)],.004,'krom',5);K_=[(x-.09,1.63),(x-g/2-.02,1.545),(x-g/2-.05,1.30),(x-g/2-.01,1.54-boy),(x+g/2+.01,1.54-boy),(x+g/2+.05,1.30),(x+g/2+.02,1.545),(x+.09,1.63)]
    for s_ in(1,-1):
        P=[(a,y+s_*(.035 if 0<i<7 else .02),b) for i,(a,b) in enumerate(K_)];c=(x,y+s_*.05,1.25)
        for i in range(8): T_=[c,P[i],P[(i+1)%8]];u_=[bol(ad,.5+(p[0]-x)/.62,min(max((1.66-p[2])/1.15,0),1)) for p in T_];q(T_[::s_],u_[::s_])
    for i in range(8): j=(i+1)%8;q([(K_[i][0],y-.03,K_[i][1]),(K_[j][0],y-.03,K_[j][1]),(K_[j][0],y+.03,K_[j][1]),(K_[i][0],y+.03,K_[i][1])],[bol(ad,.5,.5)]*4)
for i,(ad_,b_) in enumerate((('beyaz',.76),('gomlek',.76),('su_yesili',.74),('krem',.78),('havlu2',.74),('koyu',1.02),('deri',.80),('gomlek',.76),('krem',.98))): giysi(4.52+.145*i,ad_,b_)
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
''';i=S_.index("exec(son)\n");S_=S_[:i]+FAY+S_[i:]
exec(compile(S_,'ye','exec'))
