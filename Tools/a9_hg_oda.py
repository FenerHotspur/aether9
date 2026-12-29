# AĞIR KURTARMA GARAJI, içi (HG): Walt'ın ofisi ve iki gözlü ağır araç garajı -> Florida/AgirGaraj/{T_HG_Esya,T_HG_Kabart}.png, parca.json, /tmp/t/hg.blend, hg_isik.json
#   python3 Tools/a9_hg_oda.py;  python3 Tools/a9_oda_pisir.py hg bak cikti.jpg gun "x,y,z,yaw,egim,mm|...";  python3 Tools/a9_oda_pisir.py hg pisir 40
# Sahip, 28 Aralık 2026 16:45-16:46. Resimler: Florida/Tamirhane/sahip (01 yön, 03 dolap ve pano, 04 tezgâh, 05 variller ve kompresör, 06 zemin). Marka yazıları kopyalanmaz.
# Eksen: metre, +Z yukarı, ön yüz -Y (yola bakar). Dış ölçü 16,4 x 16,4 m. Ofis x -8..-3,8, y -8..-2,6; garaj x -3,6..8, y -8..8, tavan 5,4. Yer KURGUDUR.
z_=open('/home/claude/aether9/Tools/a9_bz_oda.py',encoding='utf-8').read();i=z_.index('# ================ yazıhane')
T_='/home/claude/aether9/Kaynak_Varliklar/Florida/Tamirhane/sahip/'
z1=z_[:i].replace("'Florida/Benzinci/').replace(","'Florida/AgirGaraj/').replace(",1).replace('T_BZ_','T_HG_').replace("cv2.imread(KS+'05_beton_yagli.jpg')","cv2.imread('%s06_beton_yagli.jpg')"%T_)
z1=z1.replace("yz('y_lift'","TK_=1;yz('y_lift'").replace("'STAND CLEAR OF LIFT'","'LOOK BEHIND YOU. THEN LOOK AGAIN'").replace("'CASH IS BEST. GOATS CONSIDERED'","'WE TOW ANYTHING. ONCE.'").replace("'Where is it, Ray?'","'Eddie. Bring it back.'").replace("(11,8,'YOU ARE HERE')","(-880,-1030,'YOU ARE HERE')")
z1=z1.replace("'CREDIT'","'TOWED'").replace("""(('J. Reed, 10 gal.','3.39'),('Pad crew bus','on the Pad'),('Lady with goat','goat paid'),('Preacher, tires','has faith'),('Ray (me)','no'))""","""(('Mon. school bus','no kids'),('Tue. boat. yes','a boat'),('Wed. Eddie','again'),('Thu. nobody','suspicious'),('Fri. Eddie','?'))""").replace("(('siva',","(('siva',")
z1=z1.replace("cv2.imwrite(K+'T_HG_Esya.png'","KUSAK_();TEL_DOKU('27');cv2.imwrite(K+'T_HG_Esya.png'")
exec(open('/home/claude/aether9/Tools/a9_telefon.py',encoding='utf-8').read())
def KUSAK_():      # turkuaz alt kuşak: aynı blok duvar, boyalı; dokuda boş duran ilk kare
    w=396;x,y=1100,2540      # yazarkasa resminin yeri: garajda kasa yok
    x0,y0,ww,hh=Y['blok'];t=cv2.resize(A[y0:y0+hh,x0:x0+ww,:3].astype('f'),(w,w),interpolation=cv2.INTER_AREA);m=(gr(w,w,14)+.5*gr(w,w,3)>2.2)[...,None];t=np.where(m,t*.94,t*np.float32((.78,.80,.54)));koy('blokt',x,y,t,140);KB[y:y+w,x:x+w]=cv2.resize(KB[y0:y0+hh,x0:x0+ww],(w,w),interpolation=cv2.INTER_AREA)
exec(z1)
OX0,OX1,OY0,OY1,OZ=-8.,-3.8,-8.,-2.6,2.9;GX0,GX1,GY0,GY1,GZ=-3.6,8.,-8.,8.,5.4;GD=((-2.9,1.5),(3.1,7.5));DZ=4.4
KA=(-5.0,-4.05);PV=(-7.55,-5.35);PS=(-6.9,-4.6);GK=(-3.72,-2.82);IP=(-7.1,-4.5);WZ0,WZ1,KH=.95,2.35,2.12
dos('dama',OX0,OX1,OY0,OY1,0.,False,2.4);dos('tavan',OX0,OX1,OY0,OY1,OZ,True,1.2)
for z0,z1_,ad,b in((0.,.95,'ahsap',1.9),(.95,OZ,'siva',2.)):
    kw=dict(bz=.95 if ad=='ahsap' else 1.);duv((OX0,OY1),(1,0),OX1-OX0,z0,z1_,ad,b,**kw);duv((OX1,OY1),(0,-1),OY1-OY0,z0,z1_,ad,b,[(OY1-GK[1],OY1-GK[0],0.,KH),(OY1-IP[1],OY1-IP[0],1.0,2.2)],**kw)
    duv((OX1,OY0),(-1,0),OX1-OX0,z0,z1_,ad,b,[(OX1-PV[1],OX1-PV[0],WZ0,WZ1),(OX1-KA[1],OX1-KA[0],0.,KH)],**kw);duv((OX0,OY0),(0,1),OY1-OY0,z0,z1_,ad,b,[(PS[0]-OY0,PS[1]-OY0,WZ0,WZ1)],**kw)
for x,y,sx,sy in((-5.9,OY1-.01,4.2,.02),(OX0+.01,-5.3,.02,5.4),(-6.5,OY0+.01,3.0,.02),(OX1-.01,-5.86,.02,4.28)): ku((x,y,.06),(sx,sy,.12),'supurge',olc=1.)
# pencereler: dışa bakanlar dört gözlü ahşap doğrama; iç pencere garaja bakar
def pnc(a,c,z0,z1_,yan,o,ka=.10,orta=True,d=.20):
    f=(lambda u,w:(o+w,u)) if yan else (lambda u,w:(u,o+w));bx=lambda u,z,du,dz,dw=ka,ad='dograma':ku((*f(u,0),z),((dw,du,dz) if yan else (du,dw,dz)),ad,olc=1.)
    for u in(a,c)+(((a+c)/2,) if orta else ()): bx(u,(z0+z1_)/2,.06,z1_-z0+.06)
    for z in(z0,z1_)+(((z0+z1_)/2,) if orta else ()): bx((a+c)/2,z,c-a+.06,.05)
    bx((a+c)/2,z0-.03,c-a+.16,.035,d);P=[(*f(a,0),z0),(*f(c,0),z0),(*f(c,0),z1_),(*f(a,0),z1_)];cam(P)
pnc(*PV,WZ0,WZ1,False,OY0-.08);pnc(*PS,WZ0,WZ1,True,OX0-.08);pnc(*IP,1.0,2.2,True,-3.7,.20,False,.34);[ku((-3.7+t*.115,(IP[0]+IP[1])/2,z),(.03,IP[1]-IP[0]+.24,.11),'dograma',olc=1.) for t in(-1,1) for z in(.965,2.235)];[ku((-3.7+t*.115,y,1.6),(.03,.11,1.28),'dograma',olc=1.) for t in(-1,1) for y in IP]
for x in KA: ku((x,OY0-.08,KH/2),(.08,.18,KH+.04),'dograma',olc=1.)
ku((sum(KA)/2,OY0-.08,KH+.02),(1.10,.18,.08),'dograma',olc=1.)
for y in GK: ku((-3.7,y,KH/2),(.24,.08,KH+.04),'dograma',olc=1.)
ku((-3.7,sum(GK)/2,KH+.03),(.24,.98,.09),'dograma',olc=1.);[ku((-3.7+t*.115,sum(GK)/2,KH+.05),(.03,1.12,.11),'dograma',olc=1.) for t in(-1,1)];[ku((-3.7+t*.115,y,KH/2),(.03,.11,KH),'dograma',olc=1.) for t in(-1,1) for y in GK]
def gkap(): ku((-3.7,GK[0]+.45,1.04),(.045,.86,2.04),'gri',olc=1.);ku((-3.7,GK[0]+.45,1.55),(.055,.50,.62),'dograma',olc=1.);ku((-3.7,GK[0]+.45,1.55),(.058,.42,.54),'camkoyu',pah=0.);[tor((-3.7+s*.023,GK[0]+.82,1.0),(s,0,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'pirinc',12) for s in(-1,1)]
par('KapiIc','Kapi',(-3.7,GK[0],1.0),(0,0,1),-96,gkap)
ku((-5.9,-5.2,OZ-.035),(1.24,.30,.07),'beyaz',olc=1.);[ku((-5.9,-5.2+s*.07,OZ-.085),(1.18,.032,.032),'isik',pah=.01,olc=1.) for s in(-1,1)];ISIK.append((-5.9,-5.2,OZ-.16,1.))
def sal(ad,x,y,z,n,oda): n=np.array(n,float);t=np.array((-n[1],n[0],0));o=np.array((x,y,z));s_x=lambda a,b_2,c_:tuple(np.abs(t)*a+np.abs(n)*b_2+np.array((0,0,c_)));ku(o+n*.004,s_x(.075,.008,.12),'celik');par(ad,'Lamba',o+n*.010,-t,30,lambda:ku(o+n*.016,s_x(.011,.022,.024),'beyaz'),oda=oda)
sal('LmbSalon',OX1,-2.70+.0,1.28,(-1,0,0),0)
# çelik büro masası: iç pencerenin önünde, oturan garaja bakar; üstünde telefon, telsiz, defter, kahve bardağı, küllük
MX,MY,MH=-4.55,-5.65,.76      # masa y boyunca 1,5 m; oturan -X yanında, yüzü +X
ku((MX,MY,MH-.02),(.74,1.56,.04),'lastik',pah=.008,olc=1.);ku((MX,MY,MH-.05),(.72,1.54,.03),'celik',olc=1.)
for s in(-1,1): ku((MX,MY+s*.55,.37),(.66,.40,.64),'gri',pah=.008,olc=1.);[ku((MX-.334,MY+s*.55,.60-.20*i),(.012,.36,.17),'gri',pah=.003,olc=1.) for i in range(3) if (s,i)!=(1,0)];[boru([(MX-.34,MY+s*.55-.06,.62-.20*i),(MX-.360,MY+s*.55-.055,.62-.20*i),(MX-.360,MY+s*.55+.055,.62-.20*i),(MX-.34,MY+s*.55+.06,.62-.20*i)],.005,'krom',6) for i in range(3) if (s,i)!=(1,0)]
ku((MX+.30,MY,.45),(.02,.72,.50),'gri',olc=1.)
par('Goz','Cekmece',(MX-.334,MY+.55,.60),(-1,0,0),.28,lambda:(ku((MX-.334,MY+.55,.60),(.012,.36,.17),'gri',pah=.003,olc=1.),boru([(MX-.34,MY+.49,.62),(MX-.360,MY+.495,.62),(MX-.360,MY+.605,.62),(MX-.34,MY+.61,.62)],.005,'krom',6),ku((MX-.03,MY+.55,.53),(.56,.34,.006),'celik',olc=1.),[ku((MX-.03,MY+.55+t*.17,.57),(.56,.005,.08),'celik',olc=1.) for t in(-1,1)],ku((MX-.12,MY+.52,.55),(.20,.13,.028),'kagit'),boru([(MX-.05,MY+.62,.545),(MX+.12,MY+.64,.545)],.006,'kirmizi',6)))
def masada(fn,dx,dy,a=0.): yer(fn,MX+dx,MY+dy,MH,a)
TA=-math.pi/2-.25;TX,TY=MX+.04,MY-.50;masada(lambda:(tel9(),kordon9()),.04,-.50,TA);par('Telefon','Telefon',(TX,TY,MH+.15),(0,0,1),0,lambda:yer(lambda:(ahz9(),sark9()),TX,TY,MH,TA));c9=lambda x,y,z:tuple(don(TA)@np.array((x,y,z))+np.array((TX,TY,MH)));duvar9([c9(.030,.10,.030),c9(.031,.118,.024),c9(.036,.135,.0035),c9(.060,.17,.003),c9(.050,.24,.003),c9(.052,.31,.003)])
def tls():      # masa telsizi: gri sac kutu, hoparlör ızgarası, iki düğme, kehribar göz; mikrofon önünde
    ku((0,0,.10),(.34,.24,.19),'gri',pah=.012,olc=1.);[ku((-.08+.0,-.122,.045+.017*k),(.14,.006,.008),'siyah',pah=0.) for k in range(8)];[tor((.06+.07*k,-.12,.06),(0,-1,0),[(0,.020),(.018,.017),(.019,0)],'siyah',14) for k in range(2)];tor((.095,-.12,.135),(0,-1,0),[(0,.013),(.006,.011),(.0061,0)],'pirinc',12);ku((.095,-.121,.105),(.10,.003,.012),'krem',pah=0.)
    tor((-.02,-.23,0),(0,0,1),[(0,.052),(.014,.050),(.020,.014),(.13,.010),(.131,0)],'siyah',18);tor((-.02,-.23,.15),(0,-.35,1),[(-.03,0),(-.0299,.020),(.02,.024),(.035,.016),(.036,0)],'krom',16);boru([(-.02,-.21,.01),(.05,-.17,.006),(.10,-.12,.02)],.004,'siyah',5)
par('Telsiz','Telsiz',(MX+.10,MY+.36,MH),(math.cos(math.pi+.30),math.sin(math.pi+.30),0),0,lambda:masada(lambda:ku((0,0,.10),(.42,.25,.18),'gri'),.10,.36,-math.pi/2+.30))      # telsiz ve mikrofonu artık kendi modelidir (Tools/a9_radyo_yap.py); burada yalnız dokunulan kutusu kalır, oyunda görünmez
ku((MX-.10,MY-.06,MH+.006),(.27,.40,.011),'supurge');res('defter',(MX-.10,MY-.06,MH+.0125),(0,-1,0),(1,0,0),.36,.24);boru([(MX-.12,MY-.30,MH+.012),(MX+.02,MY-.265,MH+.012)],.0036,'kalem',6)
def brd(ad): tor((0,0,0),(0,0,1),[(0,0),(.001,.036),(.09,.041),(.091,.037),(.012,.032),(.0121,0,'yag')],ad,18);boru([(.038,0,.075),(.066,0,.070),(.068,0,.030),(.036,0,.020)],.0055,ad,7)
masada(lambda:brd('beyaz'),-.20,.24,.6);masada(lambda:tor((0,0,0),(0,0,1),[(0,0),(.001,.055),(.026,.058),(.027,.050),(.008,.044),(.0081,0,'kir')],'camkoyu',18),.12,.02)
tor((MX+.22,MY+.02,MH),(0,0,1),[(0,.075),(.015,.075),(.02,.014),(.03,.012)],'siyah',18);boru([(MX+.22,MY+.02,MH+.02),(MX+.24,MY+.02,MH+.26),(MX+.08,MY+.02,MH+.42)],.008,'siyah',7);tor((MX+.06,MY+.02,MH+.43),(-.35,0,-1),[(0,.02),(.02,.045),(.09,.085),(.0901,.078),(.03,.035,'isik'),(.05,.0,'isik')],'turkuaz',18)
# döner sandalye: oturulan yer; minderi yamalı
SX,SY=-5.42,MY+.02
def sndl(): ku((0,0,.47),(.46,.46,.08),'bez',pah=.03,olc=1.);ku((-.20,0,.80),(.06,.40,.30),'bez',don(.10),pah=.025,olc=1.);ku((-.05,.10,.513),(.10,.13,.004),'siyah',don(.2),pah=0.)
par('Sandalye','Koltuk',(SX,SY,.47),(1,0,0),0,lambda:yer(sndl,SX,SY,0.));tor((SX,SY,.08),(0,0,1),[(0,.03),(.34,.022),(.35,.0)],'krom',12);boru([(SX-.17,SY,.43),(SX-.25,SY,.55),(SX-.21,SY,.80)],.014,'krom',7);[(boru([(SX,SY,.12),(SX+.28*math.cos(a),SY+.28*math.sin(a),.06)],.016,'siyah',7),tor((SX+.28*math.cos(a),SY+.28*math.sin(a),.028),(math.sin(a),-math.cos(a),0),[(-.012,0),(-.0119,.027),(.012,.027),(.0121,0)],'siyah',10)) for a in np.linspace(.3,.3+2*math.pi,6)[:-1]]
# yan dolap: elektrikli ocak ve kaynayan süzgeçli demlik (kesmenin sesi buradan), şeker, bardaklar
DX,DY=-7.68,-3.45;ku((DX,DY,.43),(.58,1.5,.84),'krem',pah=.01,olc=1.);ku((DX,DY,.865),(.62,1.54,.035),'mermer',olc=1.)
[ku((DX+.292,DY+t*.37,.42),(.012,.68,.72),'krem',pah=.004,olc=1.) for t in(-1,1)];[tor((DX+.298,DY+t*.08,.60),(1,0,0),[(0,.012),(.02,.018),(.024,0)],'krom',12) for t in(-1,1)]
OCX,OCY,OCZ=DX+.02,DY+.35,.883;ku((OCX,OCY,OCZ+.03),(.28,.30,.055),'beyaz',pah=.012);tor((OCX,OCY,OCZ+.058),(0,0,1),[(0,.095),(.012,.095),(.013,.0)],'siyah',22);[boru([(OCX+r_*math.cos(a),OCY+r_*math.sin(a),OCZ+.074) for a in np.linspace(0,2*math.pi,21)],.005,'mercan',5,False) for r_ in(.03,.055,.08)];tor((OCX+.142,OCY-.08,OCZ+.03),(1,0,0),[(0,.018),(.02,.015),(.021,0)],'siyah',12)
PZ_=OCZ+.080;tor((OCX,OCY,PZ_),(0,0,1),[(0,0),(.001,.080),(.02,.084),(.15,.066),(.165,.070),(.17,.066)],'celik',24);boru([(OCX+.075,OCY,PZ_+.08),(OCX+.115,OCY,PZ_+.12),(OCX+.135,OCY,PZ_+.155)],.013,'celik',9);boru([(OCX-.066,OCY,PZ_+.15),(OCX-.125,OCY,PZ_+.14),(OCX-.125,OCY,PZ_+.04),(OCX-.080,OCY,PZ_+.03)],.010,'siyah',8)
par('Demlik','Demlik',(OCX,OCY,PZ_+.17),(1,0,0),0,lambda:(tor((OCX,OCY,PZ_+.17),(0,0,1),[(0,.068),(.012,.060),(.024,.030),(.026,.0)],'celik',22),tor((OCX,OCY,PZ_+.194),(0,0,1),[(0,.016),(.018,.017),(.026,.010),(.027,0)],'camkoyu',12)))
[yer(lambda c=c:brd(c),DX+.10+dx,DY+dy,.883,a) for dx,dy,c,a in((.0,-.10,'krem',.3),(.02,-.24,'turkuaz',2.),(-.12,-.16,'beyaz',4.))];tor((DX-.05,DY-.45,.883),(0,0,1),[(0,0),(.001,.05),(.12,.05),(.13,.045),(.131,0)],'celik',18)
# duvarlar: harita, takvim, anahtarlar, yazılar, ceket askısı; dosya dolabı
W=OY1;ku((-5.95,W-.012,1.78),(1.52,.03,1.10),'mese',olc=1.);ku((-5.95,W-.020,1.78),(1.44,.03,1.02),'mantar',olc=.6);res('harita',(-5.92,W-.0365,1.79),(1,0,0),(0,0,1),1.16,.92);[tor((-5.92+sx*.56,W-.036,1.79+sz*.44),(0,-1,0),[(0,.006),(.006,.008),(.009,0)],'kirmizi',8) for sx in(-1,1) for sz in(-1,1)]
res('takvim',(-4.68,W-.004,1.72),(1,0,0),(0,0,1),.36,.516);res('y_kredi',(-5.95,W-.004,2.50),(1,0,0),(0,0,1),.80,.16);res('y_wc',(OX1-.004,-7.55,1.75),(0,-1,0),(0,0,1),.42,.084)
KX=-7.3;ku((KX,OY0+.012,2.60),(.0,.0,.0),'mese') if 0 else None
ku((OX1-.012,-4.06,1.72),(.022,.44,.60),'gri',olc=.8);[(ku((OX1-.026,-4.22+.16*i,1.94-.22*j),(.004,.055,.022),'beyaz',pah=0.),boru([(OX1-.024,-4.22+.16*i,1.92-.22*j),(OX1-.044,-4.22+.16*i,1.916-.22*j),(OX1-.044,-4.22+.16*i,1.926-.22*j)],.002,'krom',5),(tor((OX1-.042,-4.22+.16*i,1.896-.22*j),(1,0,0),[(0,.006),(.0005,.013),(.003,.013),(.0035,.006),(0,.006)],'pirinc',12),ku((OX1-.0405,-4.22+.16*i,1.866-.22*j),(.002,.006,.036),'pirinc',pah=0.)) if (i,j) not in((1,1),(2,2)) else None) for i in range(3) for j in range(3)]
DO=(-7.62,-7.55);ku((*DO,.66),(.62,.46,1.32),'gri',pah=.01,olc=1.);[(ku((DO[0],DO[1]+.234,.20+.32*i),(.56,.012,.29),'gri',pah=.004,olc=1.),boru([(DO[0]-.07,DO[1]+.24,.26+.32*i),(DO[0]-.06,DO[1]+.26,.26+.32*i),(DO[0]+.06,DO[1]+.26,.26+.32*i),(DO[0]+.07,DO[1]+.24,.26+.32*i)],.006,'krom',6)) for i in range(4)];[ku((DO[0]-.06+.03*k,DO[1]+.02*k,1.34+.035*k),(.31,.23,.03),'kagit',don(.2*k)) for k in range(4)]
for k,y in enumerate((-7.75,-7.55)): boru([(OX1,y,1.62),(OX1-.06,y,1.60),(OX1-.08,y,1.64)],.006,'pirinc',6)
yer(lambda:(ku((0,0,-.36),(.09,.40,.72),'mavi',pah=.04,olc=1.),ku((.0,-.22,-.33),(.08,.10,.58),'mavi',don(.0),pah=.035,olc=1.),ku((.0,.22,-.33),(.08,.10,.58),'mavi',pah=.035,olc=1.)),OX1-.07,-7.30,1.66)
ku((sum(KA)/2,OY0+.45,.007),(.95,.60,.014),'lastik',pah=.004,olc=1.)
# ================ garaj
dos('beton',GX0,GX1,GY0,GY1,0.,False,2.9);dos('sac',GX0,GX1,GY0,GY1,GZ,True,1.6);AP=((-2.4,.2),(4.2,6.8));YP=((-5.6,-3.0),(1.4,4.0));PZ=(2.5,4.1)
for _a,_b,_t in((0.,1.2,'blokt'),(1.2,GZ,'blok')):
    duv((GX0,GY1),(1,0),GX1-GX0,_a,_b,_t,2.,[(a-GX0,b-GX0,*PZ) for a,b in AP]);duv((GX1,GY1),(0,-1),GY1-GY0,_a,_b,_t,2.,[(GY1-b,GY1-a,*PZ) for a,b in YP]);duv((GX1,GY0),(-1,0),GX1-GX0,_a,_b,_t,2.,[(GX1-b,GX1-a,0.,DZ) for a,b in GD]);duv((GX0,GY0),(0,1),GY1-GY0,_a,_b,_t,2.,[(GK[0]-GY0,GK[1]-GY0,0.,KH),(IP[0]-GY0,IP[1]-GY0,1.0,2.2)])
# turkuaz alt kuşak (resim 01 ve 02): boya, 1,2 m
ku((2.2,GY1-.004,1.2),(11.6,.012,.035),'beyaz',olc=1.);[ku((x,0.,1.2),(.012,16.,.035),'beyaz',olc=1.) for x in(GX1-.004,)]
for (a,b),yan in [(p,0) for p in AP]+[(p,1) for p in YP]:
    f=(lambda u,w:(GX1+.06-w,u)) if yan else (lambda u,w:(u,GY1+.06-w));bx=lambda u,z,du,dz,dw=.06:ku((*f(u,0),z),((dw,du,dz) if yan else (du,dw,dz)),'kursun',olc=1.);[bx(u,sum(PZ)/2,.045,PZ[1]-PZ[0]) for u in np.linspace(a,b,5)];[bx((a+b)/2,z,b-a+.05,.045) for z in np.linspace(*PZ,4)];ku((*f((a+b)/2,.02),PZ[0]-.05),((.24,b-a+.1,.06) if yan else (b-a+.1,.24,.06)),'beton',olc=1.);P=[(*f(a,-.01),PZ[0]),(*f(b,-.01),PZ[0]),(*f(b,-.01),PZ[1]),(*f(a,-.01),PZ[1])];cam(P if yan else P[::-1])
for y in(-4.,0.,4.):      # çelik kirişler ve lambalar
    ku((2.2,y,GZ-.16),(11.6,.10,.30),'kursun',olc=1.);[ku((2.2,y,GZ-.31+.30*k),(11.6,.22,.02),'kursun',olc=1.) for k in(0,)]
for x,y in((-.7,-4.9),(5.3,-4.9),(-.7,2.2),(5.3,2.2)): boru([(x,y,GZ),(x,y,GZ-.62)],.008,'siyah',6);tor((x,y,GZ-.60),(0,0,-1),[(0,.03),(.05,.06),(.20,.24),(.205,.235),(.08,.07,'isik'),(.17,.055,'isik'),(.19,0,'isik')],'turkuaz',22);ISIK.append((x,y,GZ-.92,2.6))
sal('LmbGaraj',GX0,-2.55,1.28,(1,0,0),1)
# kepenkler: altışar kanat; oyunda A9Garage aynı rayı izler (raydaki yay: 30 cm)
KN=6;KY=GY0+.12;KH_=DZ/KN
for g_,(a,b) in enumerate(GD):
    xm=(a+b)/2;L_=b-a+.10
    for s,x in((-1,a-.09),(1,b+.09)): boru([(x,KY+.02,.02),(x,KY+.02,DZ-.02),*yay((x,KY+.02,DZ),(x,KY+.02,DZ+.30),(x,KY+.32,DZ+.30),6)[1:],(x,KY+4.7,DZ+.30)],.024,'ray',6);[boru([(x,KY+1.5*k,DZ+.30),(x,KY+1.5*k,GZ)],.008,'siyah',5) for k in(1,2,3)]
    boru([(a-.1,KY+.10,DZ+.42),(b+.1,KY+.10,DZ+.42)],.022,'ray',8);boru([(xm-1.1,KY+.10,DZ+.42),(xm+1.1,KY+.10,DZ+.42)],.060,'siyah',12)
    for k in range(KN):
        z0=k*KH_
        def kn(k=k,z0=z0,xm=xm,L_=L_,g_=g_):
            if k==2:      # pencereli kanat: dört küçük cam
                w4=L_/4;[ku((xm,KY,z0+KH_/2+s*(KH_/2-.075)),(L_,.045,.14),'panel',olc=L_) for s in(-1,1)];[ku((xm-L_/2+w4*i,KY,z0+KH_/2),(.16,.045,KH_-.02),'panel',olc=L_) for i in range(5)]
            else: ku((xm,KY,z0+KH_/2),(L_,.045,KH_-.008),'panel',yuz={'-y':'panel','+y':'panel'},pah=.004,olc=L_)
            [ku((xm+s*(L_/2-.06),KY+.03,z0+KH_/2),(.05,.02,KH_-.02),'galvaniz',olc=1.) for s in(-1,0,1)];[tor((xm+s*(L_/2-.02),KY+.02,z0+KH_-.02),(s,0,0),[(0,.022),(.03,.022),(.031,0)],'siyah',10) for s in(-1,1)]
            if k==1: [ku((xm,KY+s*.04,z0+.10),(.18,.03,.03),'krom') for s in(-1,1)]
            if k==0: ku((xm,KY,.012),(L_,.05,.03),'lastik',olc=1.)
        par('Kp%d_%d'%(g_,k),'Panel',(xm,KY,z0+KH_/2),(1,0,0),k*KH_,kn)
# kapının el zinciri ve makarası: sağ gözün solunda, iki kapının arasında
for g_,x in((0,1.86),(1,2.74)): tor((x,KY+.16,DZ+.42),(1,0,0),[(-.02,0),(-.0199,.13),(.02,.13),(.0201,0)],'kirmizi',20);[boru([(x,KY+.16+s*.13,DZ+.42),(x,KY+.16+s*.13,.75)],.007,'galvaniz',5,False) for s in(-1,1)];boru(yay((x,KY+.03,.75),(x,KY+.16,.55),(x,KY+.29,.75),6),.007,'galvaniz',5)
# çatı vinci: kiriş boyunca raylı zincir vinç; kancası Dört'ün boş gözünde asılı
ku((5.3,1.2,GZ-.42),(.12,9.2,.20),'sari',olc=1.);ku((5.3,2.6,GZ-.66),(.30,.46,.28),'kirmizi',pah=.03);boru([(5.3,2.6,GZ-.80),(5.3,2.6,2.55)],.012,'galvaniz',6);tor((5.3,2.6,2.55),(0,0,-1),[(0,.03),(.02,.055),(.13,.055),(.15,.02)],'sari',14);boru([(5.3,2.6,2.40),(5.3,2.6,2.32),(5.36,2.6,2.27),(5.37,2.6,2.20),(5.31,2.6,2.15),(5.24,2.6,2.18),(5.235,2.6,2.23)],.016,'siyah',8)
# arka duvar: uzun tezgâh, mengene, alet panosu, motor bloku ayaklıkta
i0=z_.index('BY=GY1-.36');exec(z_[i0:z_.index('# lastikler: sağ duvarda')].replace('TX_,TY_=3.15,3.4','TX_,TY_=2.2,5.6'))
def blok():      # resim 04: ayaklıkta V8 bloku
    for s in(-1,1): n=len(V);ku((0,s*.13,.86),(.56,.20,.26),'kursun',don(s*.0),pah=.012);[tor((-.21+.14*i,s*.20,.98),(0,s*.7,.7),[(0,.05),(.004,.05),(.0041,.042,'yag'),(-.06,.040,'yag'),(-.0601,0,'yag')],'celik',14) for i in range(4)]
    ku((0,0,.74),(.52,.24,.16),'kursun',pah=.01);boru([(.30,0,.84),(.42,0,.84),(.42,0,.10)],.035,'kirmizi',8);boru([(.42,-.34,.07),(.42,.34,.07)],.03,'kirmizi',8);boru([(.42,0,.07),(-.38,0,.07)],.03,'kirmizi',8);[tor((x,y,.035),(0,1,0),[(-.015,0),(-.0149,.035),(.015,.035),(.0151,0)],'siyah',12) for x,y in((.42,-.34),(.42,.34),(-.38,0))]
yer(blok,.6,6.3,0.,-.5)
# sağ duvar: büyük kamyon lastikleri; zincir askısı ve kızak
def lst(x,y,z,n,r=.52,g=.27): tor(np.array((x,y,z))-np.array(n)*g/2,n,[(.03,.26),(0.,.31),(.0,r-.07),(.05,r-.012),(.07,r,'dis'),(g-.07,r,'dis'),(g-.05,r-.012),(g,r-.07),(g,.31),(g-.03,.26),(.03,.26)],'lastik',30)
for k in range(4): lst(GX1-.62,-.6,.14+.275*k,(0,0,1))
for k in range(2): lst(GX1-.62,.62,.14+.275*k,(0,0,1))
lst(GX1-.36,-1.72,.52,(1,.0,.22))
ku((GX1-.03,4.9,2.05),(.05,2.6,.12),'mese',olc=1.)
for k in range(6):      # asılı zincirler ve kancalar
    y=3.8+.42*k;tor((GX1-.055,y,2.05),(-1,0,0),[(0,.012),(.12,.012),(.13,.022),(.14,0)],'siyah',8);H=.75+.12*(k%3)
    for s in(-1,1):
        for j in range(int(H/.055)): z=2.02-.055*j;n=len(V);tor((GX1-.13+.004*(j%2),y+s*(.03+.05*math.sin(j/(H/.055)*math.pi)),z),((1,0,0) if j%2 else (0,1,0)),[(-.007,.020),(.007,.020),(.007,.030),(-.007,.030),(-.007,.020)],'celik' if k%2 else 'kursun',8)
i0=z_.index("def varil(x,y,ad)");exec(z_[i0:z_.index("yer(kmp,6.4,4.6,0.,.0)")])
varil(GX0+.42,3.2,'mavi');varil(GX0+.46,3.95,'kirmizi');varil(GX0+1.10,3.55,'kursun');tor((GX0+.42,3.2,.885),(0,0,1),[(0,.02),(.30,.02),(.31,.035),(.36,.035),(.37,0)],'celik',10);boru([(GX0+.42,3.2,1.20),(GX0+.62,3.2,1.24),(GX0+.72,3.2,1.12)],.014,'celik',7);yer(kmp,GX0+.55,6.6,0.,math.pi/2)
i0=z_.index("def pr_():");exec(z_[i0:z_.index("def varil(x,y,ad)")].replace('cevir(pr_,GX0+.26,4.4,math.pi/2)','cevir(pr_,GX0+.26,.1,math.pi/2)'))
i0=z_.index("tor((GX0+.02,-4.9,2.35)");exec(z_[i0:z_.index("res('y_sigara'")].replace('-4.9','5.2').replace('-5.07','5.03').replace('-5.09','5.01').replace('-5.05','5.05').replace('-5.0,','5.1,'))
res('y_sigara',(GX0+.006,-7.45,1.75),(0,-1,0),(0,0,1),.62,.124);tor((GX0+.14,-7.45,.70),(0,0,1),[(0,0),(.001,.075),(.46,.075),(.50,.04),(.54,.02),(.541,0)],'kirmizi',16);res('y_lift',(2.3,GY0+.006,2.55),(-1,0,0),(0,0,1),1.0,.20)
# Dört'ün boş gözü: yağ tavası, takozlar, sürünme tahtası; söktüğü eski su hortumu ve boş antifriz tenekesi (arızanın sebebi burada başlar)
tor((5.3,-2.2,0),(0,0,1),[(0,0),(.001,.26),(.09,.30),(.091,.292),(.04,.26),(.0401,0,'yag')],'galvaniz',26);[ku((x,y,.06),(.14,.30,.12),'mese',don(a)) for x,y,a in((4.2,-.4,.2),(6.3,-.5,-.3))]
yer(lambda:(ku((0,0,.075),(.46,1.05,.03),'mese',olc=1.),ku((0,.42,.10),(.34,.20,.05),'bez',pah=.02),[tor((sx*.18,sy*.42,.03),(1,0,0),[(-.012,0),(-.0119,.028),(.012,.028),(.0121,0)],'siyah',10) for sx in(-1,1) for sy in(-1,1)]),3.7,-3.2,0.,.6)
boru([(4.75,-5.3,.045),(4.95,-5.1,.045),(5.2,-5.12,.045),(5.38,-5.3,.045),(5.42,-5.52,.05)],.036,'siyah',10);tor((5.05,-5.40,.012),(0,0,1),[(0,.045),(.012,.045),(.012,.052),(0,.052),(0,.045)],'celik',14);resim_tor(4.55,-5.55,.0,'yag3',[(0.,.355),(.02,.365),(.98,.365),(1.,.355)],.22,.4,16,'celik')
[ku((x,GY0+.75,.004),(.10,1.4,.004),'sari',pah=0.) for x in(-3.1,1.7,2.9,7.7)]
exec(s_[s_.index('# ================ çıktı'):].replace('SM_SO_','SM_HG_').replace('M_SO_','M_HG_').replace('/tmp/t/so_','/tmp/t/hg_').replace('/tmp/t/so.','/tmp/t/hg.'))
