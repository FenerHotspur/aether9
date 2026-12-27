# COUNTDOWN DINER'IN DIŞI (5. aşama, 1. bina): SM_LN_Oda'nın (içi, pişmiş) gerçek açıklıklarına oturan kabuk, öne çıkan yatık saçak, direkli tabela, otopark -> Kaynak_Varliklar/Florida/Lokanta/{SM_FL_LnEv,SM_FL_LnYol,SM_FL_LnKapi}.fbx + T_FL_Ln.png
#   python3 Tools/a9_fl_lokanta.py [bak cikti.jpg]      Eksen SM_LN_Oda'nınkidir (metre): ön yüz -Y, z=0 döşeme; dünyada (57,5 ; 89), 90 derece dönük: önü A1A'ya (batı) bakar.
# Yer gerçek bina izidir (USGS 1976, 20 x 18 m); lokanta olduğu, adı ve biçimi kurgudur. Uzay adlı işyerleri dönemin Cocoa Beach'inde belgelidir (SEHIR_PLANI.md).
import re,sys,math,numpy as np
R0='/home/claude/aether9/';S_=open(R0+'Tools/a9_fc_ev.py',encoding='utf-8').read();S_=S_[:S_.index('# ---- gövde')].replace("K=R_+'Paket/Gelecek/'","K=R_+'Florida/Lokanta/'").replace('T_FC_Ev','T_FL_Ln')
EK='''
# bu binanın kendi yüzeyleri
def neon_(w,h,L,zem):
    m=Image.new('RGB',(w,h),zem);d=ImageDraw.Draw(m);[d.text((w/2,y),t,font=ImageFont.truetype(F1,b),fill=c,anchor='mm') for t,y,b,c in L];return np.asarray(m)[:,:,::-1].astype('f')
kp('tab_ad',neon_(1000,360,(('COUNTDOWN',118,190,(196,44,30)),('DINER',270,150,(18,92,104))),(246,238,214)),0,2700,20)
kp('tab_alt',neon_(1000,240,(('BREAKFAST ALL DAY',62,84,(40,40,42)),('CREWS WELCOME, ANY HOUR',150,64,(40,40,42)),('AIR CONDITIONED',210,40,(196,44,30))),(240,234,216)),0,3064,20)
kp('acik',neon_(360,160,(('OPEN',84,130,(255,96,60)),),(22,18,18)),1010,2700,20)
kp('servis',neon_(360,90,(('DELIVERIES',46,64,(60,58,54)),),(206,200,184)),1010,2870,225)
kp('oluk',np.float32((196,202,204))*(.70+.34*np.abs(np.sin(np.linspace(0,math.pi*20,600)))[None,:,None])*(1+.02*g(30,2,300,600))[...,None],1400,2700,120)      # oluklu çelik kuşak
kp('turkuaz',boya((86,164,162),300,600,.05,.12),2010,2700,225);kp('cakil',im('beton0',600,400)*.92*(1+.16*g(1.6,1.6,400,600))[...,None],2620,2700,240)
'''
S_=S_.replace("cv2.imwrite(K+'T_FL_Ln.png',A)",EK+"cv2.imwrite(K+'T_FL_Ln.png',A)");exec(S_)
HX,HY=5.4,3.0;X0,X1=-5.56,5.56;Y0,Y1=-3.16,3.16;H=3.05;W0,W1=.92,2.22
def del_(P0,u,L,z1,D_,ad=lambda z:'krem',e=.14,ic=None):      # her yöne bakan delikli duvar: P0 sol alt köşe (dışarıdan bakınca), u sağa birim yön, ic içeri yön
    P0,u=np.array((*P0,0.)),np.array((*u,0.));n=np.array((-u[1],u[0],0.));ZK=sorted({0.,.92,z1,*[v for d in D_ for v in d[2:]]});XK=sorted({0.,L,*[v for d in D_ for v in d[:2]],*np.arange(2.6,L,2.6)})
    for za,zb in zip(ZK,ZK[1:]):
        for a,b in zip(XK,XK[1:]):
            m=((a+b)/2,(za+zb)/2)
            if any(d[0]<m[0]<d[1] and d[2]<m[1]<d[3] for d in D_): continue
            t=ad(m[1]);k=int(a/2.6+1e-6);ua=a/2.6-k;ub=ua+(b-a)/2.6;ua,ub=(1-ua,1-ub) if k%2 else (ua,ub);v=lambda z:(1-z/3.8) if t in('krem','siva') else ((.92-z)/.92 if z<=.92 else (z1-z)/(z1-.92))
            q([tuple(P0+u*x+(0,0,z)) for x,z in((a,za),(b,za),(b,zb),(a,zb))],[bol(t,min(max(U_,0.),1.),v(z)) for U_,z in((ua,za),(ub,za),(ub,zb),(ua,zb))])
    for a,b,c,d in D_:
        pa,pb=P0+u*a,P0+u*b;i=n*e;z=lambda p,h:tuple(p+(0,0,h))
        for P in([z(pa,c),z(pa+i,c),z(pa+i,d),z(pa,d)],[z(pb+i,c),z(pb,c),z(pb,d),z(pb+i,d)],[z(pa+i,d),z(pa,d),z(pb,d),z(pb+i,d)][::-1],[z(pa,c),z(pb,c),z(pb+i,c),z(pa+i,c)]): q(P,[bol('krem',*w) for w in((.2,.6),(.3,.6),(.3,.3),(.2,.3))])
AD=lambda z:'turkuaz' if z<.92 else 'krem'
SP=((-5.15,-.15),(2.25,5.15))
del_((X0,Y0),(1,0),X1-X0,H,[(a-X0,b-X0,W0,W1) for a,b in SP]+[(.60-X0,1.70-X0,0.,2.16)],AD)
del_((X0,Y1),(0,-1),Y1-Y0,H,[(Y1+.9,Y1+2.75,W0,W1)],AD);del_((X1,Y0),(0,1),Y1-Y0,H,(),AD);del_((X1,Y1),(-1,0),X1-X0,H,(),AD)
# iki kuşak oluklu çelik: pencere altı ve üstü, dört yüzde
for z,h_ in((.92,.07),(2.52,.16)):
    for (x,y),(sx,sy) in(((0,Y0-.012),(X1-X0+.05,.03)),((0,Y1+.012),(X1-X0+.05,.03)),((X0-.012,0),(.03,Y1-Y0+.05)),((X1+.012,0),(.03,Y1-Y0+.05))):
        if z<1 and y==Y0-.012:
            for a,b in((X0,.55),(1.75,X1)): ku(((a+b)/2,y,z),(b-a,.03,h_),'alu')
        else: ku((x,y,z),(sx,sy,h_),'alu')
ku((0,0,-.10),(X1-X0+.10,Y1-Y0+.10,.20),'gri')
# servis kapısı (kapalı, içi mutfak yoktur: düz çelik kanat), havalandırma, elektrik saati, gaz borusu
ku((-3.4,Y1+.02,1.03),(.92,.05,2.06),'gri');cerc(-3.92,-2.88,0,2.12,Y1+.03,'alu',1,.06,.05);tor((-3.06,Y1+.045,1.02),(0,1,0),((0,.03),(.01,.03),(.02,.012),(.05,.02),(.06,0.)),'pirinc',12,False);res_=lambda ad,x,y,z,w,h_:q([(x+w/2,y,z),(x-w/2,y,z),(x-w/2,y,z+h_),(x+w/2,y,z+h_)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
res_('servis',-3.4,Y1+.052,1.52,.52,.13);ku((1.9,Y1+.09,1.75),(.70,.18,.52),'alu');[ku((1.9,Y1+.185,1.56+.075*i),(.60,.012,.035),'koyu') for i in range(6)]
ku((-3.4,Y1+.07,2.36),(.16,.12,.10),'alu');tor((-3.4,Y1+.16,2.36),(0,0,-1),((0,.10),(.03,.10),(.05,.06)),'alu',14,False);tor((-3.4,Y1+.16,2.30),(0,0,-1),((0,.055),(.05,.05),(.08,0.)),'ampul',12,False);ku((4.6,Y1+.07,1.45),(.30,.12,.44),'gri');tor((4.6,Y1+.13,1.52),(0,1,0),((0,.10),(.07,.095),(.08,.06),(.085,0.)),'alu',18,False);bo((4.6,Y1+.05,1.67),(4.6,Y1+.05,3.0),.022,'gri',8);bo((5.1,Y1+.06,-.15),(5.1,Y1+.06,.75),.025,'gri',8)
# ---- çatı: öne doğru kalkan yatık saçak (1960'ların yol kenarı biçimi), mercan alın, altında beş gömme lamba
ZA,ZO=3.05,3.78;YA,YO=Y1+.45,-5.35;xa,xb=X0-.75,X1+.75;zz=lambda y:ZA+(ZO-ZA)*(YA-y)/(YA-YO)
n=6
for i in range(n):
    a,b=xa+(xb-xa)*i/n,xa+(xb-xa)*(i+1)/n
    q([(a,YO,zz(YO)+.22),(b,YO,zz(YO)+.22),(b,YA,zz(YA)+.22),(a,YA,zz(YA)+.22)],[bol('cakil',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    for y0,y1 in((YO,Y0),(Y1,YA)): q([(a,y1,zz(y1)),(b,y1,zz(y1)),(b,y0,zz(y0)),(a,y0,zz(y0))],[bol('sacak',*t) for t in((0,0),(1,0),(1,1),(0,1))])
for x,s in((xa,-1),(xb,1)):
    P=[(x,YA,zz(YA)),(x,YO,zz(YO)),(x,YO,zz(YO)+.24),(x,YA,zz(YA)+.24)];q(P if s<0 else [P[1],P[0],P[3],P[2]],[bol('mercan',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    k=X0 if s<0 else X1;P=[(k,Y1,zz(Y1)),(k,Y0,zz(Y0)),(x,Y0,zz(Y0)),(x,Y1,zz(Y1))];q(P if s<0 else P[::-1],[bol('sacak',*t) for t in((0,0),(1,0),(1,.4),(0,.4))])
def ustd(P0,u,L,h0,h1):      # duvarın saçağa kadar kalan parçası, alttaki sıvayla aynı yerden sürer
    XK=[*np.arange(0,L,2.6),L]
    for a,b in zip(XK,XK[1:]):
        k=int(round(a/2.6));ua,ub=0.,(b-a)/2.6;ua,ub=(1-ua,1-ub) if k%2 else (ua,ub);za,zb=h0+(h1-h0)*a/L,h0+(h1-h0)*b/L;p=lambda x,z:(P0[0]+u[0]*x,P0[1]+u[1]*x,z);w=lambda z:max(0.,1-z/3.8)
        q([p(a,H),p(b,H),p(b,zb),p(a,za)],[bol('krem',ua,w(H)),bol('krem',ub,w(H)),bol('krem',ub,w(zb)),bol('krem',ua,w(za))])
ustd((X0,Y0),(1,0),X1-X0,zz(Y0),zz(Y0));ustd((X1,Y1),(-1,0),X1-X0,zz(Y1),zz(Y1));ustd((X0,Y1),(0,-1),Y1-Y0,zz(Y1),zz(Y0));ustd((X1,Y0),(0,1),Y1-Y0,zz(Y0),zz(Y1))
ku((0,YO-.02,zz(YO)+.12),(xb-xa+.04,.05,.30),'mercan');ku((0,YO-.05,zz(YO)+.25),(xb-xa+.08,.05,.05),'alu');ku((0,YO-.05,zz(YO)-.02),(xb-xa+.08,.05,.05),'alu');ku((0,YA+.02,zz(YA)+.11),(xb-xa+.04,.05,.28),'beyaz')
for i in range(5):
    x=-4.6+2.3*i;y=-4.25;z=zz(y);tor((x,y,z+.004),(0,0,-1),((0,.15),(.02,.155),(.03,.12)),'alu',18,False);tor((x,y,z-.018),(0,0,-1),((0,.12),(.012,.10),(.018,0.)),'ampul',18,False)
for x in(-5.0,5.0): bo((x,-4.35,-.15),(x+(-.5 if x<0 else .5),-5.05,zz(-5.05)+.02),.055,'beyaz',10);ku((x,-4.35,-.12),(.26,.26,.05),'alu')
# çatı kutusu: soğutma makinesi ve mutfak bacası
ku((1.6,1.3,zz(1.3)+.62),(1.7,1.2,.85),'alu');[ku((1.6,1.3-.605,zz(1.3)+.34+.10*i),(1.5,.012,.04),'koyu') for i in range(6)];tor((-2.4,1.9,zz(1.9)+.18),(0,0,1),((0,.16),(.75,.16),(.77,.27),(.90,.27),(.98,.05),(.985,0.)),'alu',18,False)
# camda OPEN yazısı: iki yüzlü küçük kutu, ön pencerenin sağ alt köşesinde
ku((-.62,-3.09,1.98),(.56,.03,.26),'koyu');q([(-.88,-3.108,1.87),(-.36,-3.108,1.87),(-.36,-3.108,2.09),(-.88,-3.108,2.09)],[bol('acik',*t) for t in((0,1),(1,1),(1,0),(0,0))])
# ---- yol kenarı tabelası: iki eğik ayak, ışıklı iki yüz (tabela yola dik durur, iki yönden okunur: yüzleri +X ve -X)
TX,TY=-9.3,-14.7
for d in(-.95,.95): bo((TX,TY+d*.55,-.2),(TX,TY+d,6.35),.09,'turkuaz',12)
def lev(z0,z1,w,ad):
    ku((TX,TY,(z0+z1)/2),(.34,w+.10,z1-z0+.10),'alu')
    for s in(-1,1): y0,y1=(TY+w/2,TY-w/2) if s<0 else (TY-w/2,TY+w/2);q([(TX+s*.175,y0,z0),(TX+s*.175,y1,z0),(TX+s*.175,y1,z1),(TX+s*.175,y0,z1)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
lev(4.55,6.05,4.15,'tab_ad');lev(3.42,4.34,3.80,'tab_alt')
for i in range(8):      # tepede sekiz ışınlı yıldız
    a=math.pi*i/4;c=np.array((TX,TY,6.95));L_=.55 if i%2==0 else .34;tor(tuple(c),(0,math.cos(a),math.sin(a)),((0,.045),(L_*.9,.012),(L_,0.)),'sari',8,False)
bo((TX,TY,6.05),(TX,TY,6.95),.03,'alu',8);tor((TX,TY,6.95-.10),(0,0,1),((0,0.),(.03,.07),(.10,.10),(.17,.07),(.20,0.)),'ampul',14,False)
print('ev',say());yaz_('SM_FL_LnEv')
# ================ otopark: asfalt, betonlar, çizgiler, tekerlek takozları
V.clear();F.clear();U.clear();M.clear()
def kar(ad,x0,x1,y0,y1,z,b=4.):
    dose(ad,(x0,y0,z),(1,0,0),(0,1,0),x1-x0,y1-y0,b,b)
kar('kald0',X0-.75,X1+.75,-5.0,Y0+.02,-.02,1.65);ku(((X0+X1)/2,-5.02,-.10),(X1-X0+1.5,.10,.17),'beton')      # kapı önü: bir basamak
[ku((s*(X1+.70),(-5.0+Y0)/2,-.10),(.10,5.0+Y0,.17),'beton') for s in(-1,1)]
kar('asfalt',-10.5,9.5,-16.6,-5.06,-.135)
YK=lambda x:-20.62-.13*x      # A1A'nın kenarı bu eksende (yol modelinden okundu: X 36,9; 100 m'de 13 m kayar), yüzeyi z -0,06
for x0,x1 in((-7.6,-1.6),(2.9,8.9)):      # iki beton giriş, yola oturur
    n=4
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n
        for j in range(3):
            y=lambda x,t:(-16.6)*(1-t)+YK(x)*t;zt=lambda t:-.133+.079*t;P=[(a,y(a,(j+1)/3),zt((j+1)/3)),(b,y(b,(j+1)/3),zt((j+1)/3)),(b,y(b,j/3),zt(j/3)),(a,y(a,j/3),zt(j/3))];q(P,[bol('beton2',*t) for t in((.1+.2*(i%4),.9-.25*j),(.3+.2*(i%4),.9-.25*j),(.3+.2*(i%4),.65-.25*j),(.1+.2*(i%4),.65-.25*j))])
def bord(x0,y0,x1,y1):      # beton bordür, 2,4 m'lik parçalar
    L=math.hypot(x1-x0,y1-y0);n=max(1,round(L/2.4))
    for i in range(n):
        a,b=(i+.004)/n,(i+.996)/n;cx,cy=x0+(x1-x0)*(a+b)/2,y0+(y1-y0)*(a+b)/2;l=L*(b-a);ku((cx,cy,-.10),(l,.15,.26) if y0==y1 else (.15,l,.26),'beton')
bord(-10.55,-16.6,-10.55,-5.0);bord(9.55,-16.6,9.55,-5.0);bord(-10.6,-16.65,-7.6,-16.65);bord(-1.6,-16.65,2.9,-16.65);bord(8.9,-16.65,9.6,-16.65);bord(-10.5,-5.0,X0-.85,-5.0);bord(X1+.85,-5.0,9.5,-5.0)
# tabelanın dibi: tuğla çiçeklik, araba direğe çarpmasın
for a,b,c,d in((-9.3,-16.35,1.7,.12),(-9.3,-13.05,1.7,.12)): ku((a,b,.06),(c,d,.40),'tugla')
for a in(-10.15,-8.45): ku((a,-14.7,.06),(.12,3.42,.40),'tugla')
ku((-9.3,-14.7,.05),(1.6,3.2,.30),'toprak')
for i in range(7): x=-6.2+2.75*i-1.2;q([(x,-9.9,-.129),(x+.10,-9.9,-.129),(x+.10,-5.5,-.129),(x,-5.5,-.129)],[bol('beyaz',*t) for t in((0,1),(1,1),(1,0),(0,0))])
for i in range(6): x=-6.2+2.75*i+.22;ku((x,-5.75,-.075),(1.75,.15,.12),'beton2')
kar('beton2',X0-1.2,X1+1.2,Y1+.05,Y1+2.2,-.13,2.4)      # arkada servis betonu
for x in(-1.1,-.35):      # çöp varilleri, kapaklı
    tor((x,Y1+.75,-.13),(0,0,1),((0,.25),(.02,.27),(.25,.275),(.26,.285),(.28,.275),(.55,.28),(.56,.29),(.58,.28),(.80,.285),(.81,.30),(.84,.30),(.90,.18),(.92,0.)),'alu',20,False);boru([(x-.08,Y1+.75,.78),(x-.06,Y1+.75,.84),(x+.06,Y1+.75,.84),(x+.08,Y1+.75,.78)],.010,'alu',6)
print('yol',say());yaz_('SM_FL_LnYol')
# ================ kapı kanadı: çelik çerçeve, iki göz cam yerine boşluk (camı oyundaki cam malzemesi verir), itme çubuğu; menteşe x=.70, y=-3,05
V.clear();F.clear();U.clear();M.clear()
for x in(.735,1.565): ku((x,-3.05,1.05),(.07,.045,2.06),'alu')
for z,h_ in((.15,.26),(1.02,.07),(2.03,.10)): ku((1.15,-3.05,z),(.83,.045,h_),'alu')
for y in(-3.10,-3.0): bo((.78,y,1.02),(1.52,y,1.02),.016,'pirinc',8)
V[:]=[(x_-.70,y_+3.05,z_) for x_,y_,z_ in V];print('kapi',say());yaz_('SM_FL_LnKapi')
# ================ camlar (ayrı malzeme: göğü yansıtır): ön iki göz, yan göz
V.clear();F.clear();U.clear();M.clear();B4=[(0,1),(1,1),(1,0),(0,0)]
for a,b in SP: q([(a,-3.045,W0),(b,-3.045,W0),(b,-3.045,W1),(a,-3.045,W1)],B4)
q([(-5.445,-.9,W0),(-5.445,-2.75,W0),(-5.445,-2.75,W1),(-5.445,-.9,W1)],B4)
print('cam',say());yaz_('SM_FL_LnCam')
