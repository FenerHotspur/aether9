# RIHTIMIN İŞBAŞI KULÜBESİ, dışı (sahibin resmi Ciftlik/sahip/09) -> Florida/RihtimKulubesi/{SM_FL_LhKulube,LhKapi,LhCam}.fbx + T_FL_Lh.png, lamba.json, yer.json
#   python3 Tools/a9_lh_dis.py;  python3 Tools/a9_fl_isik.py RihtimKulubesi LhKulube 1024;  … LhKapi 256
# Yer: dünya (-566,5, -1303), yön 90: ön yüz batıya, vince bakar; rıhtım betonunun doğu kenarında, kamyonun yolunun dışında. KURGUDUR.
c_=open('/home/claude/aether9/Tools/a9_cv_dis.py',encoding='utf-8').read();i=c_.index('YX,YY=-560.');j=c_.index("def tugla():");k=c_.index("TH=('tahta0'")
b_=c_[:k].replace("'Florida/SirenOda/','Florida/Ciftlik/'","'Florida/SirenOda/','Florida/RihtimKulubesi/'").replace('T_FL_Cv.png','T_FL_Lh.png').replace('YX,YY=-560.,-800.','YX,YY=-566.5,-1303.').replace('yuk(YX-x,YY+y)','yuk(YX+y,YY+x)').replace("bind(1020,1020,(226,223,212))","bind(1020,1020,(128,146,112))").replace("np.linspace(-5,5,6)","np.linspace(-2.6,2.6,6)").replace("np.linspace(-6,4,6)","np.linspace(-3,2,6)").replace('max(KV)+.62','max(KV)+.46')
exec(b_)
def parca9(bas,son): t=c_.index(bas);return c_[t:c_.index(son,t)]
exec(parca9('def cati9(','OV=.42'));exec(parca9('def ayak9(','for x in np.linspace(X0+.25'));exec(parca9('def pv9(','def kan9('));exec(parca9('def bas9(','zg=kot(0,PYD-.8)'))
TH=('tahta0','tahta1');X0,X1,Y0,Y1=-2.25,2.25,-1.65,1.65;KH=2.03;KO=(-1.35,-.45);PO=(.35,1.45);PY=(-.45,.45);HO,HA,RZ,YR=2.75,2.45,3.12,-1.05      # sundurma çatısı öne alçalır, mahya duvarın üstünde, arkaya uzun eğim (09 yan görünüş)
W=lambda p,a,b:(*p,a,b);ters=lambda D_,L:[(L-d[1],L-d[0],*d[2:]) for d in D_];kay=lambda D_,s:[(d[0]-s,d[1]-s,*d[2:]) for d in D_]
hy=lambda y:RZ+(y-YR)*(RZ-2.25)/(YR-(Y0-1.55)) if y<YR else RZ-(y-YR)*(RZ-HA)/(Y1+.35-YR)      # çatı kotu
ED=[(*KO,-.02,KH),(*PO,.95,1.95)];SD=[(*PY,1.25,1.95)]
duv9((X0,Y0),(1,0),X1-X0,-.20,lambda x:hy(Y0)-.05,TH,1.6,1.6,kay(ED,X0));duv9((X1,Y1),(-1,0),X1-X0,-.20,lambda x:hy(Y1)-.05,TH,1.6,1.6)
for s,(o,u) in((1,((X1,Y0),(0,1))),(-1,((X0,Y1),(0,-1)))):      # yanlar iki parça: mahyanın önü ve arkası
    L=Y1-Y0
    for a,b in(((0,YR-Y0),(YR-Y0,L)) if s>0 else ((0,Y1-YR),(Y1-YR,L))):
        yy9=(lambda x:Y0+x) if s>0 else (lambda x:Y1-x);duv9((o[0],o[1]+u[1]*a),u,b-a,-.20,(lambda a:lambda x:hy(yy9(a+x))-.05)(a),TH,1.6,1.6,[(d[0]-a,d[1]-a,*d[2:]) for d in (kay(SD,Y0) if s>0 else [])] if (s>0 and a<.3) or s<0 else [(d[0]-a,d[1]-a,*d[2:]) for d in kay(SD,Y0)])
cati9(X0-.32,X1+.32,Y0-1.55,2.25,YR,RZ,'oluk');cati9(X0-.32,X1+.32,Y1+.35,HA,YR,RZ,'oluk');boru([(X0-.32,YR,RZ+.02),(X1+.32,YR,RZ+.02)],.045,'pas',8)
for x in np.linspace(X0-.2,X1+.2,8):
    for (ya,za),(yb,zb) in(((Y0-1.5,2.25),(YR,RZ)),((Y1+.32,HA),(YR,RZ))): e9=math.atan2(zb-za,abs(yb-ya));ku((x,(ya+yb)/2,(za+zb)/2-.10),(.05,math.hypot(yb-ya,zb-za)-.04,.09),'eski',don(e9 if yb>ya else -e9,0),olc=1.)
for x in(X0,X1):
    for y in(Y0,Y1): ku((x-math.copysign(.03,x),y-math.copysign(.03,y),hy(y)/2-.14),(.13,.13,hy(y)+.10),'boz',olc=2.)
ku((0,0,-.11),(X1-X0-.04,Y1-Y0-.04,.14),'eski',olc=1.)
pv9(*PO,.95,1.95,False,Y0,-1);pv9(*PY,1.25,1.95,True,X1,1);[ku((u,Y0-.012,KH/2+.03),(.11,.03,KH+.08),'dograma',olc=2.) for u in(KO[0]-.055,KO[1]+.055)];ku((sum(KO)/2,Y0-.014,KH+.08),(1.16,.034,.13),'dograma',olc=1.);ku((sum(KO)/2,Y0-.06,-.012),(.88,.26,.03),'eski',olc=1.)
ku((sum(PO)/2,Y0-.16,.90),(1.34,.26,.035),'eski',olc=1.);[boru([(sum(PO)/2+s*.55,Y0-.02,.66),(sum(PO)/2+s*.55,Y0-.26,.88)],.018,'eski',6) for s in(-1,1)]      # pencere önü tezgâhı (09)
# sundurma: döşeme, dört direk, çaprazlar, basamak
PD=Y0-1.30;[ku((x,(Y0+PD)/2,-.045),(.128,Y0-PD,.032),'eski',olc=1.6) for x in np.arange(X0+.065,X1,.1335)];ku((0,PD+.02,-.15),(X1-X0,.05,.18),'eski',olc=2.)
for x in(X0+.05,X1-.05):
    z9=hy(PD+.08)-.16;ku((x,PD+.08,z9/2-.03),(.10,.10,z9+.06),'boz',olc=2.);[boru([(x+s*0,PD+.08,z9-.50),(x,PD+.55,hy(PD+.55)-.16)],.032,'boz',6) for s in(0,)];boru([(x,PD+.08,z9-.50),(x-math.copysign(.48,x),PD+.08,z9-.03)],.032,'boz',6);boru([(x,Y0-.05,z9-.42),(x,Y0-.45,hy(Y0-.45)-.18)],.030,'boz',6)
ku((0,PD+.08,hy(PD+.08)-.13),(X1-X0+.1,.10,.12),'boz',olc=2.)
for x in(X0+.25,0.,X1-.25):
    for y in(PD+.15,Y0+.10,0.,Y1-.15): z=kot(x,y)-.06;ku((x,y,(z-.18)/2),(.30,.30,max(-.18-z,.03)),'beton',olc=1.,pah=.006)
zg=kot(-.9,PD-.3);ku((-.9,PD-.16,(-.09+zg)/2),(1.1,.32,.05),'eski',olc=1.4);[ku((-.9+s*.5,PD-.16,(zg-.09)/2-.05),(.05,.30,abs(zg)/2),'eski',olc=1.) for s in(-1,1)]
# elektrik sayacı ve borusu (09 yan), kapı üstü lambası, menfez, bisiklet askılığı
ku((X1+.05,-1.15,1.45),(.09,.24,.32),'yesil' if 'yesil' in Y else 'celik',pah=.006);tor((X1+.095,-1.15,1.52),(1,0,0),[(0,.075),(.04,.075),(.07,.05),(.071,0)],'celik',16);ku((X1+.04,-.82,1.36),(.07,.15,.20),'celik',pah=.006);boru([(X1+.05,-1.15,1.6),(X1+.05,-1.15,2.72)],.016,'celik',7);boru([(X1+.05,-1.12,1.30),(X1+.05,-1.12,-.35)],.016,'celik',7)
for y,z in((.95,2.05),): ku((X1+.012,y,z),(.03,.40,.22),'dograma',olc=1.);[ku((X1+.028,y,z-.08+.04*k9),(.02,.34,.012),'koyu') for k9 in range(5)]
LM=[];tor((-.05,Y0-.02,2.12),(0,-1,0),[(0,.05),(.02,.05),(.03,.02),(.09,.02)],'koyu',12);tor((-.05,Y0-.12,2.13),(0,0,-1),[(-.02,.02),(.0,.05),(.05,.055),(.09,.03),(.10,0)],'ampul',14);LM.append([-.05,Y0-.35,2.05,.6])
def ask9():      # bisiklet askılığı: iki yan boru, altı dikme (09)
    for y in(-.34,.34): boru([(-.62,y,.0),(-.62,y,.02),(.62,y,.02)],.020,'pas',8)
    for x in(-.62,.62): boru([(x,-.34,.02),(x*.98,-.20,.60),(x*.98,0,.78),(x*.98,.20,.60),(x,.34,.02)],.020,'pas',8)
    boru([(-.61,0,.78),(.61,0,.78)],.018,'pas',8);[boru([(-.41+.205*k9,-.05,.10),(-.41+.205*k9,0,.78)],.010,'pas',6) for k9 in range(5)];boru([(-.61,-.05,.10),(.61,-.05,.10)],.012,'pas',6)
yer(ask9,3.35,-2.25,kot(3.35,-2.25),0.)
yaz('LhKulube')
w9=.90;ku((w9/2,0,1.01),(w9-.02,.022,2.00),'tahta0',olc=2.);[ku((x,0,1.01),(.11,.044,2.00),'yesil' if 'yesil' in Y else 'boz',olc=2.) for x in(.065,w9-.065)];[ku((w9/2,0,z),(w9-.2,.044,h9),'boz',olc=1.) for z,h9 in((.14,.24),(1.05,.14),(1.94,.13))];ku((w9/2,0,1.50),(w9-.24,.024,.72),'koyu',pah=0.);[tor((w9-.09,s*.022,.98),(0,s,0),[(0,.026),(.03,.012),(.05,.026),(.07,0)],'celik',12) for s in(-1,1)];yaz('LhKapi')
for P in([(PO[0],Y0+.066,.95),(PO[1],Y0+.066,.95),(PO[1],Y0+.066,1.95),(PO[0],Y0+.066,1.95)],[(X1-.066,PY[0],1.25),(X1-.066,PY[1],1.25),(X1-.066,PY[1],1.95),(X1-.066,PY[0],1.95)]): q(P,[(0,1),(1,1),(1,0),(0,0)])
yaz('LhCam');json.dump(LM,open(K+'lamba.json','w'))
json.dump({'RihtimKulubesi':dict(klasor='RihtimKulubesi',doku='T_FL_Lh',dis=['LhKulube','LhKapi'],ic='LH',sinif='A9DockHut',kapi=dict(model='LhKapi',m=[KO[0],Y0+.03,0.],aci=-96.),x=YX,y=YY,z=YZ,yaw=90.,cam='LhCam',yansi=dict(kutu=[-2.1,-1.5,0.,2.1,1.5,2.45],yer=[.1,-.1,1.4],kabart=.8,mat=.35))},open(K+'yer.json','w'),indent=1);json.dump(dict(aski=[3.35,-2.25,kot(3.35,-2.25)],kot=YZ),open(K+'avlu.json','w'))
