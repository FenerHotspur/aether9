# SILO-4'ün dış kapısı: yamaçtaki kalıp betonu ağız, iki kanatlı patlama kapısı (sahibin paftaları: havaussu sığınağı, mimari_kiti/08, yuzey/09 kalıp betonu). -> Paket/Kasaba/SM_KB_SiloKapi.fbx + T_KB_SiloKapi.png   python3 Tools/a9_kb_silokapi.py
# Metre; ön yüz -Y'ye bakar, y=0 beton yüz, z=0 eşik. Açıklık 3,5 x 3,5; kapı 0,75 m içeride. Işığı: python3 Tools/a9_ev_isik.py SiloKapi kb
import bpy,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
z_=open('/home/claude/aether9/Tools/a9_kb_kose.py',encoding='utf-8').read()
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Kasaba/';W2=R_+'Paket/Yuzey2/';rg=np.random.default_rng(1961);NX,NY=2048,2048;A=np.zeros((NY,NX,4),'uint8');A[:]=(90,96,100,200);Y={}
def kp(ad,t,x,y,a=225): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
def g(sx,sy,h,w): a=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=sx,sigmaY=sy);return a/a.std()
im=lambda n:cv2.imread(W2+n+'.png')[:,:,:3].astype('f')
kal=cv2.resize(im('kalip'),(1080,600),interpolation=cv2.INTER_AREA);kp('kalip',kal*.94,0,0)
kp('beton',cv2.resize(im('beton1')[80:,60:],(400,480),interpolation=cv2.INTER_AREA)*1.02,1084,0);kp('zemin',cv2.resize(im('beton3'),(400,480),interpolation=cv2.INTER_AREA)*.92,1488,0)
def celik(h,w,c,pas=.5,iz=1.):                                                    # boyalı kalın sac: fırça izi, kenarda dökülen boya, altta pas, damarlı akıntı
    yy,xx=np.mgrid[0:h,0:w].astype('f');t=np.float32(c[::-1])*(1+.045*g(2,14,h,w)+.05*g(60,60,h,w)+.018*g(.8,.8,h,w))[...,None]
    ken=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy));m=np.clip(1.15-ken/(16+10*np.abs(g(22,22,h,w)))+.35*g(5,5,h,w)-.25,0,1)*pas+np.clip(.5*g(4,60,h,w)*iz-.75,0,1)*np.clip(yy/h*1.2,0,1)*.8;m=np.clip(m,0,1)
    p=np.float32((34,56,104))*(.72+.30*g(3,3,h,w)*.35)[...,None]+np.float32((18,22,30));a=np.clip(yy/h-.80+.10*g(12,12,h,w),0,.2)*4;return (t*(1-m[...,None])+p*m[...,None])*(1-.45*a[...,None])
kp('zeytin',celik(700,700,(98,106,78)),0,604);kp('cerceve',celik(300,700,(74,78,76),.6),704,604,205);kp('nervur',celik(200,700,(86,94,70),.35,.6),704,908);kp('koyu',celik(110,300,(46,48,48),.5),704,1112,190)
kp('parlak',np.float32((158,160,158))*(1+.05*g(30,.8,110,300)[...,None]),1008,1112,110)                                      # kolun elle aşınmış metali
def ikaz(h,w):
    yy,xx=np.mgrid[0:h,0:w].astype('f');s=((xx+yy)//46%2)[...,None];t=np.float32((36,160,214))*s+np.float32((30,30,32))*(1-s);t*=(1+.05*g(3,3,h,w))[...,None];m=np.clip(g(7,7,h,w)-1.05,0,1)[...,None];return t*(1-m)+np.float32((60,74,92))*m
kp('ikaz',ikaz(92,700),704,1226);kp('sari',celik(110,300,(196,150,38),.7),1312,1112);kp('kirmizi',celik(110,200,(150,36,28),.6),1616,1112)
F1='/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-SemiBold.ttf';import os
if not os.path.exists(F1): F1='/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-Medium.ttf'
def sablon(w,h,L,zem,yazi,as_=.55):                                                 # şablonla püskürtülmüş yazı; zemini kapının kendi boyası
    m=Image.new('L',(w,h));d=ImageDraw.Draw(m);[d.text((w/2,y),s,font=ImageFont.truetype(F1,b),fill=255,anchor='mm') for s,y,b in L];m=np.asarray(m).astype('f')/255
    m=cv2.GaussianBlur(m,(0,0),.9)*np.clip(1.05-.5*np.clip(g(3,3,h,w)-as_,0,1),0,1);return zem*(1-m[...,None])+np.float32(yazi[::-1])*m[...,None]*(1+.05*g(4,4,h,w))[...,None]
z0=A[604+200:604+500,20:20+640,:3].astype('f');kp('yazi4',sablon(640,300,(('SILO',88,130),('4',212,170)),z0.copy(),(214,210,188)),0,1340)
kp('levha',sablon(420,220,(('BLAST DOOR',46,58),('KEEP SWING AREA CLEAR',104,38),('INNER LOCK MUST BE SHUT',150,34),('CAPE HALCYON  1961',194,26)),np.float32((206,214,216))*(1+.02*g(4,4,220,420))[...,None],(120,30,24)),648,1340)
kp('cam',np.full((60,60,3),(150,214,255.)),1080,1340,30);kp('izgara',np.float32((44,46,46))*(.55+.75*((np.mgrid[0:120,0:400][1]//12%2)[...,None])),1150,1340,150)
kp('ot',np.float32((52,96,84))*(1+.3*g(2,2,60,200))[...,None],1560,1340)
cv2.imwrite(K+'T_KB_SiloKapi.png',A)
MT=['KB_SiloKapi'];a=z_.index("MT=['KB_Kose'];")+len("MT=['KB_Kose'];");b=z_.index("# ================ KAFE");exec(z_[a:b])
_b=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(_b[_b.index("def tor("):_b.index("def ",_b.index("def tor(")+9)])
OY,OZ,KY=1.75,3.5,.75
# ---- beton ağız: payandalı, kalın lento, damlalık
def kbeton(x0,x1,z0,z1,y0,y1):                                                      # dolu kalıp betonu gövde; ön ve yanlar döşenir
    dose('kalip',(x0,y0,z0),(1,0,0),(0,0,1),x1-x0,z1-z0,3.6,2.);dose('kalip',(x1,y0,z0),(0,1,0),(0,0,1),y1-y0,z1-z0,3.6,2.);dose('kalip',(x0,y1,z0),(0,-1,0),(0,0,1),y1-y0,z1-z0,3.6,2.)
    dose('beton',(x0,y0,z1),(1,0,0),(0,1,0),x1-x0,y1-y0,2.6,3.)
for s in(1,-1):
    x0,x1=(OY,7.5) if s>0 else (-7.5,-OY);kbeton(x0,x1,-.6,4.75,0.,9.)
kbeton(-OY,OY,OZ,4.75,0.,9.);dose('beton',(-OY,KY+.35,OZ),(1,0,0),(0,-1,0),2*OY,KY+.35,2.6,3.)
kbeton(-7.75,7.75,4.75,5.15,-.30,9.);dose('beton',(-7.75,0.,4.75),(1,0,0),(0,-1,0),15.5,.30,2.6,3.)      # taç: öne taşar, altı damlalık
def payanda(x,w,t,h):                                                              # sahibin sığınağındaki eğik payanda
    a,b=x-w/2,x+w/2;q([(a,-t,-.6),(b,-t,-.6),(b,-.28,h),(a,-.28,h)],[bol('kalip',*z) for z in((.1,1),(.1+w/3.6,1),(.1+w/3.6,0),(.1,0))])
    for X,e in((a,-1),(b,1)): P=[(X,-t,-.6),(X,0,-.6),(X,0,h),(X,-.28,h)];u=[bol('kalip',*z) for z in((0,1),(t/3.6,1),(t/3.6,0),((t-.28)/3.6,0))];q(P if e>0 else P[::-1],u if e>0 else u[::-1])
    q([(a,-.28,h),(b,-.28,h),(b,0,h),(a,0,h)],[bol('beton',*z) for z in((0,1),(.3,1),(.3,.8),(0,.8))])
for x in(-7.1,-4.55,-2.55,2.55,4.55,7.1): payanda(x,.62,1.25 if abs(x)<3 else 1.05,4.35)
for s in(1,-1):                                                                     # kanat duvarı: yamaca iner
    P=[(s*7.75,0.,-.6),(s*9.6,-4.4,-.6),(s*9.6,-4.4,1.1),(s*7.75,0.,5.15)];n=[bol('kalip',*z) for z in((0,1),(1,1),(1,.35),(0,0))]
    q(P[::-1] if s>0 else P,n[::-1] if s>0 else n);O_=[(p[0]+s*.40,p[1]+.08,p[2]) for p in P];q(O_ if s>0 else O_[::-1],n if s>0 else n[::-1]);C=[P[3],P[2],O_[2],O_[3]];q(C if s>0 else C[::-1],[bol('beton',*z) for z in((0,0),(0,1),(.15,1),(.15,0))]);C=[P[2],P[1],O_[1],O_[2]];q(C if s>0 else C[::-1],[bol('beton',*z) for z in((0,0),(0,.6),(.15,.6),(.15,0))])
# ---- eşik, döşeme, yağmur oluğu
dose('zemin',(-3.2,-5.2,-.30),(1,0,0),(0,1,0),6.4,4.4,3.2,3.6)
q([(-3.2,-.8,-.30),(3.2,-.8,-.30),(3.2,.0,.0),(-3.2,.0,.0)],[bol('zemin',*z) for z in((0,1),(1,1),(1,.8),(0,.8))]);dose('zemin',(-OY,0.,0.),(1,0,0),(0,1,0),2*OY,KY+.4,3.2,3.6)
for x in np.arange(-1.7,1.7,.85): q([(x,.12,.006),(x+.83,.12,.006),(x+.83,.42,.006),(x,.42,.006)],[bol('izgara',*z) for z in((0,1),(1,1),(1,0),(0,0))])
for x in(-1.72,1.72): ku((x,.27,.01),(.05,.36,.03),'cerceve')
# ---- çelik kasa: köşebent, ankraj cıvataları, conta
for s in(1,-1): ku((s*(OY-.09),KY-.12,OZ/2),(.18,.30,OZ),'cerceve');ku((s*(OY-.02),-.02,OZ/2),(.30,.05,OZ+.30),'cerceve');[tor((s*(OY+.06),-.045,z),(0,-1,0),((0,.034),(.022,.034),(.022,.020),(.045,.020)),'koyu',6) for z in np.arange(.2,3.6,.42)]
ku((0,KY-.12,OZ-.09),(2*OY-.36,.30,.18),'cerceve');ku((0,-.02,OZ+.02),(2*OY-.26,.05,.30),'cerceve');[tor((x,-.045,OZ+.07),(0,-1,0),((0,.034),(.022,.034),(.022,.020),(.045,.020)),'koyu',6) for x in np.arange(-1.47,1.5,.42)]
ku((0,KY,.03),(2*OY-.36,.22,.06),'parlak')
# ---- iki kanat: 22 cm kalın; kenar çerçevesi, üç yatay iki dikey nervür, çapraz gergi, perçin
LX,LZ=1.555,3.24;H0=.07
def perc(x,y,z): tor((x,y,z),(0,-1,0),((0,.019),(.007,.017),(.012,.009),(.0135,0.)),'nervur',6,False)
for s in(1,-1):
    X=lambda u:s*(.012+u);f=KY-.02;cx=X(LX/2)
    pan=[(X(0) if s>0 else X(LX),f,H0),(X(LX) if s>0 else X(0),f,H0)];x0,x1=pan[0][0],pan[1][0]
    q([(x0,f,H0),(x1,f,H0),(x1,f,H0+LZ),(x0,f,H0+LZ)],[bol('zeytin',*z) for z in((0,1),(1,1),(1,0),(0,0))])
    for z,h in((H0+.10,.20),(H0+LZ-.09,.18),(H0+LZ*.36,.15),(H0+LZ*.70,.15)): ku((cx,f-.045,z),(LX,.09,h),'nervur')
    for u in(.08,LX-.08): ku((X(u),f-.0425,H0+LZ/2),(.16,.085,LZ-.36),'nervur')
    for (ua,za),(ub,zb) in(((.18,.22),(LX-.18,LZ*.36-.09)),((LX-.18,LZ*.70+.09),(.18,LZ-.20))):                    # çapraz gergi
        a_=np.array((X(ua),f-.03,H0+za));b_=np.array((X(ub),f-.03,H0+zb));t=(b_-a_);L=np.linalg.norm(t);t/=L;n=np.cross(t,(0,1,0));n=n/np.linalg.norm(n)*.055
        P=[a_-n,b_-n,b_+n,a_+n];nn=np.cross(P[1]-P[0],P[2]-P[0]);P=P if nn[1]<0 else P[::-1];dq=[tuple(p) for p in P];q(dq,[bol('nervur',*z) for z in((0,1),(1,1),(1,0),(0,0))])
        for e in(1,-1): c1,c2=(a_+n*e,b_+n*e);P=[c1,c2,c2+np.array((0,.03,0)),c1+np.array((0,.03,0))];nn=np.cross(P[1]-P[0],P[2]-P[0]);P=P if np.dot(nn,n*e)>0 else P[::-1];q([tuple(p) for p in P],[bol('nervur',*z) for z in((0,1),(1,1),(1,.9),(0,.9))])
    for z in(H0+.10,H0+LZ-.09,H0+LZ*.36,H0+LZ*.70): [perc(X(u),f-.09,z) for u in np.arange(.10,LX,.145)]
    for u in(.08,LX-.08): [perc(X(u),f-.09,z) for z in np.arange(H0+.34,H0+LZ-.25,.155)]
    # alt ikaz bandı
    x_=(cx-LX/2+.17,cx+LX/2-.17);q([(x_[0],f-.004,H0+.21),(x_[1],f-.004,H0+.21),(x_[1],f-.004,H0+.37),(x_[0],f-.004,H0+.37)],[bol('ikaz',*z) for z in((0,1),(1,1),(1,0),(0,0))])
    # ağır menteşe: kanada yatan şerit, dış mil, gövdeye bağlı mil yatağı
    for z in(H0+.55,H0+LZ*.53,H0+LZ-.45):
        ku((X(LX-.34),f-.105,z),(.72,.035,.15),'cerceve');[tor((X(LX-u),f-.122,z+dz),(0,-1,0),((0,.026),(.018,.026),(.018,.015),(.03,.015)),'koyu',6) for u in(.10,.30,.52,.64) for dz in(-.042,.042)]
        bo((X(LX+.035),f-.10,z-.17),(X(LX+.035),f-.10,z+.17),.062,'cerceve',12);[bo((X(LX+.035),f-.10,z+dz-.012),(X(LX+.035),f-.10,z+dz+.012),.074,'koyu',12) for dz in(-.17,-.055,.055,.17)]
    # sürgü milleri: ortadaki çarktan yukarı ve aşağı
    xb=X(.30);bo((xb,f-.115,H0+.02),(xb,f-.115,H0+LZ-.02),.024,'parlak',10);[ku((xb,f-.10,z),(.13,.075,.10),'cerceve') for z in(H0+.16,H0+.95,H0+2.42,H0+LZ-.12)]
# kilit çarkı (sağ kanat), göbek, dört kol; karşı kanatta tutamak
c=np.array((.012+.30,KY-.30,1.42));tor(c+np.array((0,.16,0)),(0,-1,0),((0,.105),(.05,.105),(.06,.055),(.155,.050),(.175,.064),(.20,.060),(.215,.0)),'cerceve',16,False)
for j in range(20):
    a_,b_=2*math.pi*j/20,2*math.pi*(j+1)/20;P=lambda t:tuple(c+np.array((.27*math.cos(t),0,.27*math.sin(t))));bo(P(a_),P(b_),.019,'parlak',8)
for j in range(4): t=math.pi/4+j*math.pi/2;bo(tuple(c),tuple(c+np.array((.262*math.cos(t),0,.262*math.sin(t)))),.014,'kirmizi',8)
xh=-.30;boru([(xh-.0,KY-.115,1.15),(xh,KY-.21,1.18),(xh,KY-.21,1.62),(xh,KY-.115,1.65)],.017,'parlak',8)
ku((0,KY-.055,H0+LZ/2),(.09,.05,LZ),'cerceve')                                        # iki kanadın üstüne binen lama
def yafta(ad,x0,x1,z0,z1,y): q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[bol(ad,*z) for z in((0,1),(1,1),(1,0),(0,0))])
yafta('yazi4',.42,1.30,1.86,2.27,KY-.028);yafta('yazi4',-1.30,-.42,1.86,2.27,KY-.028)
# ---- duvardakiler: kafesli lamba, boru, buat, siren, levha, havalandırma, telefon kutusu
for x in(-1.1,1.1):
    ku((x,-.05,3.98),(.26,.10,.20),'koyu');tor((x,-.10,3.98),(0,-1,0),((0,.078),(.10,.078),(.135,.055),(.15,0.)),'cam',12,False);[tor((x,-.10-d,3.98),(0,-1,0),((0,.092),(.014,.092)),'koyu',12,False) for d in(.03,.085)];[bo((x+.092*math.cos(t),-.10,3.98+.092*math.sin(t)),(x+.03*math.cos(t),-.27,3.98+.03*math.sin(t)),.006,'koyu',5) for t in np.arange(0,2*math.pi,math.pi/3)]
boru([(-1.24,-.045,3.98),(-2.02,-.045,3.98),(-2.02,-.045,1.55)],.021,'cerceve',8);boru([(-.96,-.045,3.98),(.96,-.045,3.98)],.021,'cerceve',8);[ku((-2.02,-.03,z),(.075,.05,.03),'koyu') for z in(2.1,2.8,3.5)]
ku((-2.02,-.09,1.36),(.30,.18,.40),'cerceve');ku((-2.02,-.185,1.36),(.26,.012,.36),'sari');tor((-1.95,-.19,1.36),(0,-1,0),((0,.03),(.03,.026),(.034,0.)),'kirmizi',10,False)
yafta('levha',1.98-.26,1.98+.40,1.52,1.86,-.012) if 0 else ku((3.55,-.015,1.75),(.84,.03,.44),'cerceve',{3:'levha'})
ku((3.55,-.14,3.35),(.46,.28,.34),'cerceve',{3:'izgara'});q([(3.28,-.40,3.44),(3.82,-.40,3.44),(3.82,-.0,3.62),(3.28,-.0,3.62)],[bol('cerceve',*z) for z in((0,1),(1,1),(1,0),(0,0))])      # hava girişi ve yağmur sacı
tor((-3.55,-.06,3.45),(0,-1,0),((0,.06),(.10,.06),(.14,.11),(.30,.21),(.31,.215)),'kirmizi',18,False);tor((-3.55,-.33,3.45),(0,1,0),((0,.195),(.12,.05),(.13,.0)),'koyu',18,False);ku((-3.55,-.04,3.45),(.20,.08,.26),'cerceve')
for s in(1,-1):                                                                     # baba: sarı, dibi çarpılmış
    x=s*2.35;tor((x,-3.1,-.32),(0,0,1),((0,.115),(.95,.115),(1.0,.09),(1.02,0.)),'sari',14,False);tor((x,-3.1,-.32+.62),(0,0,1),((0,.118),(.12,.118)),'koyu',14,False);tor((x,-3.1,-.33),(0,0,1),((0,.22),(.05,.20),(.06,.115)),'beton',14,False)
# taçtaki boru korkuluk
for x in np.arange(-7.5,7.6,1.875): bo((x,-.12,5.15),(x,-.12,6.2),.022,'sari',7)
for z in(5.68,6.2): bo((-7.5,-.12,z),(7.5,-.12,z),.022,'sari',7)
print('silo kapisi',say());yaz_('SM_KB_SiloKapi')
