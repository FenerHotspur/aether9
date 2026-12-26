# THOMAS'IN EVİ, dışı (sahibin ev paketi, resim 02 ve 12; tahta, sac, beton yüzeyleri 20-22): iki katlı ev, ahır, su kulesi, veranda eşyası, mavi kamyonet yok (ayrı) -> Paket/Ev/SM_EV_Ev.fbx, SM_EV_Ahir.fbx, SM_EV_Kule.fbx + T_EV_Ev.png.  python3 Tools/a9_ev_ev.py [bak]
# Eksen avlununki (a9_ev_tarla.py): +X evden arkaya, yol -X'ten gelir; ön yüz x=0, kapı y=0. +Y sol. Zemin z=0, ev döşemesi 0,75 m.
import sys,math,numpy as np,cv2
s1=open('/home/claude/aether9/Tools/a9_ev_tarla.py',encoding='utf-8').read();exec(s1[:s1.index("# --- yol:")])
rg=np.random.default_rng(1902);A=np.zeros((2048,2048,4),'uint8');A[:]=(120,128,130,220);Y={};N=1024
def don(h,w,s): t=rg.normal(0,1,(h,w)).astype('f');t=cv2.GaussianBlur(t,(0,0),s);return ((t-t.mean())/t.std())[...,None]
def kp(ad,t,x,y,a=215): h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t,0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
R=lambda t,w,h:cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA if w<t.shape[1] else cv2.INTER_CUBIC).astype('f')
ta=im('22_tahta');sa=im('21_sac');be=im('20_beton');E2=im('02_ev_dis');E12=cv2.imread(GE+'paket/12_farmhouse_garage_and_porch.jpg')
kp('tahta',R(ta,900,900)*1.0,0,0,205);kp('sac',R(duz(sa,220,.5),900,900),904,0,120)
def pers(I,P,w,h): return cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC).astype('f')
def tahtalar(w,h,n,c0,c1,bosluk=3):                                            # boyasız, güneşte grileşmiş dikey tahtalar: uzun damar, budak, çivi, aralarında karanlık
    d1=cv2.resize(rg.normal(0,1,(max(h//26,4),w)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC);d2=cv2.resize(rg.normal(0,1,(max(h//90,3),w//2)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC);yy,xx=np.mgrid[:h,:w].astype('f');T=np.zeros((h,w,3),'f');e=w/n
    for k in range(n):
        a,b=int(k*e),int((k+1)*e);u=rg.random();c=np.float32(c0[::-1])*(1-u)+np.float32(c1[::-1])*u;g=1+.085*d1[:,a:b]+.10*d2[:,a:b]
        for _ in range(int(rg.integers(0,3))): bx,by=rg.uniform(a+6,b-6),rg.uniform(0,h);r_=np.hypot((xx[:,a:b]-bx)*1.6,(yy[:,a:b]-by)*.55);g*=1-.45*np.exp(-(r_/5)**2)-.10*np.sin(r_*.9)*np.exp(-(r_/16)**2)
        T[:,a:b]=c*g[...,None];T[:,b-bosluk:b]*=.28;T[:,a:a+2]*=1.12
        for y0 in(int(h*.06),int(h*.56)): cv2.circle(T,(a+int(e*.3),y0),2,(40,52,72),-1);cv2.circle(T,(a+int(e*.72),y0),2,(40,52,72),-1)
    su=np.clip(don(h,w,30.)*.5+.2,0,1);return T*(1-.22*su)
g2=tahtalar(480,440,11,(150,140,124),(112,100,86));kp('dikey',g2,0,904,225)          # ahırın dikey tahtası
yat=np.rot90(tahtalar(300,440,10,(156,144,128),(128,116,100))).astype('f');gri=tahtalar(160,300,1,(140,126,108),(140,126,108))
kp('doseme',yat[:300]*1.0,484,904,215);kp('direk',R(gri[:,30:130],70,300),930,904,215);kp('beton',R(be,300,300)*1.05,1004,904,215)
ky=pers(E2,[(489,120),(531,110),(531,148),(489,158)],160,150);kp('tugla',ky,1308,904,220)
def bo_(c,w,h,s=.05): return np.float32(c[::-1])[None,None]*(1+s*don(h,w,2.)+s*.8*don(h,w,14.))
def soy(t,n,c=(150,140,124)): m=np.clip((don(*t.shape[:2],3.)+.5*don(*t.shape[:2],12.)-n)*2.2,0,.8);return t*(1-m)+np.float32(c[::-1])*m
kp('beyaz',soy(bo_((214,212,202),150,150),1.5),1472,904,205);kp('siyah',bo_((38,36,34),70,70),1626,904,150);kp('ic',bo_((58,50,40),70,70),1700,904,220);kp('pirinc',bo_((150,120,64),70,70),1774,904,90);kp('ampul',bo_((250,236,200),70,70),1848,904,30)
# panjur: yeşil, çıtalı
pj=soy(bo_((62,92,70),150,440,.06),1.9,(176,178,164))
for y in range(16,424,11): pj[y:y+4,16:-16]*=.50;pj[y+4:y+6,16:-16]*=1.22
pj[214:226]=pj[4:16];pj[:,13:16]*=.6;pj[:,-16:-13]*=.7;kp('panjur',pj,0,1350)
def pencere(w,h,perde,ayna):                                                    # çift kanat, 2x2 cam: eski camda gök ve tarla, içeride tül perde; alfa 40: parlak cam (gece bu cam içeriden aydınlanır)
    t=np.zeros((h,w,3),'f');yy=np.linspace(0,1,h)[:,None,None];t[:]=np.float32((70,60,50))*(1-yy)+np.float32((42,40,38))*yy
    x=np.arange(w)
    for s in(0,1):
        kat=.80+.20*np.sin(x/w*math.pi*(17+4*s)+s)+.06*np.sin(x*.9);en=np.clip((perde*w*(1+.25*np.sin(np.linspace(0,2.4,h)))[:,None]-(x if s==0 else w-1-x)[None])/6+.5,0,1)[...,None];t=t*(1-en)+np.float32((172,190,200))[None,None]*kat[None,:,None]*(.80+.25*yy)*en
    y0=int(h*.16);r=np.clip(don(h,w,26.)*.5+.6-yy*1.1,0,1)*.42;t=t*(1-r)+np.float32((206,190,176))*r;hz=np.clip((yy-.62)*7,0,1)*np.clip((.86-yy)*8,0,1)*.22;t=t*(1-hz)+np.float32((70,120,116))*hz;return t
def cam_(ad,w,h,x,y,perde):
    t=pencere(w,h,perde,1);al=np.full((h,w),44,'f');bz=soy(bo_((206,204,194),w,h),1.6)
    for a,b in((0,9),(w-9,w),(w//2-3,w//2+3)): t[:,a:b]=bz[:,a:b];al[:,a:b]=205
    for a,b in((0,10),(h-12,h),(h//2-7,h//2+7),(h//4-3,h//4+3),(3*h//4-3,3*h//4+3)): t[a:b]=bz[a:b];al[a:b]=205
    t[h//2+7:h//2+11]*=.5;t[10:15]*=.55;kp(ad,t,x,y,215);A[y:y+h,x:x+w,3]=al
cam_('cam1',240,440,154,1350,.30);cam_('cam2',240,440,398,1350,.42);cam_('cam3',240,300,642,1350,.10)
# telli kapı: ahşap çerçeve, koyu tel, arkasında camlı iç kapı; resimdeki gibi eski ahşap
kd=soy(bo_((120,98,72),300,640,.08),2.2,(180,172,150));tl=np.float32((58,64,66))*(1+.10*don(640,300,30.));orgu=1+.14*((np.add.outer(np.arange(640),np.arange(300))%3)-1)[...,None]
for a,b,c,d in((40,318,34,266),(352,598,34,266)): kd[a:b,c:d]=(tl*orgu)[a:b,c:d];kd[a:a+5,c:d]*=.5
kp('kapi',kd,886,1350);kp('kasa',R(ta,300,300)[20:100],1190,1350)
g=pers(E12,[(674,264),(804,247),(806,556),(674,560)],260,600);kp('ahirkapi',duz(g,70,.6)*1.05,1190,1440)
# sahibin kapı ve panjur resmi (iç eşya paketi 08): telli kapı, yeşil panjur, ahır kapısı
I8=cv2.imread(R_+'Kaynak_Varliklar/Paketler_2612/ic_esya/asil/08.jpg');p8=lambda P,w,h:(lambda t:t+(t-cv2.GaussianBlur(t,(0,0),1.6))*.9)(pers(I8,[(a/1.4,b/1.4+60) for a,b in P],w,h))
kd=p8([(750,46),(956,47),(954,536),(750,546)],300,640);al=np.full((640,300),215,'f')
for x0,y0,x1,y1 in((36,34,262,332),(36,356,262,400),(36,426,142,592),(160,426,262,592)): kd[y0:y1,x0:x1]=kd[y0:y1,x0:x1]*.42;al[y0+4:y1-4,x0+4:x1-4]=44
kp('kapi',kd,886,1350);A[1350:1990,886:1186,3]=al;pj=p8([(1117,38),(1232,40),(1229,436),(1113,441)],150,440);kp('panjur',pj,0,1350);kp('ahirkapi',p8([(224,36),(488,40),(497,530),(240,548)],260,600),1190,1440)
# ahırın çatısı: sahibin ahır resmindeki (şehir paketi 06) pas ve galvaniz levhalar; dokunun boyu mahya yönünde
I6=cv2.imread(R_+'Kaynak_Varliklar/Paketler_2612/sehir/asil/06_ahir_misir.jpg');k_=1344/3840;g6=pers(I6,[((150+a)*k_,(150+b)*k_) for a,b in((660,40),(1235,68),(905,335),(400,262))],590,480);g6=g6+(g6-cv2.GaussianBlur(g6,(0,0),2.2))*.9;kp('sacp',g6*(1+.05*don(480,590,1.)),1456,1500,130)
if Y['sacp'][0]<1190+260: raise SystemExit('atlas cakisti')
cv2.imwrite(K+'T_EV_Ev.png',A)
MT=['EV_Ev'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")])
exec(open('/home/claude/aether9/Tools/a9_dv_kapla.py',encoding='utf-8').read().replace("m='DV_Mahalle'","m=None"));MY=Y;MOL=dict(sacp=(5.6,4.5),tahta=(1.56,1.56),sac=(2.0,2.0),dikey=(2.2,2.0),doseme=(2.2,1.5),beton=(1.6,1.6),tugla=(.9,.85));MAY=dict(dikey=(1,1),beton=(1,1),tugla=(1,1),tahta=(1,0),sac=(0,1),sacp=(1,1),doseme=(1,1))
W=5.4;D_=7.6;H0,H1,H2=.75,3.85,6.75;RH=2.5                                       # yarı en, derinlik, döşeme, kat arası, saçak, mahya payı
def duvar(P,ad='tahta'): kapla(P,ad)
# --- gövde: dört duvar, üçgen alınlık, köşe ve kuşak tahtaları
duvar([(0,W,H0),(0,-W,H0),(0,-W,H2),(0,W,H2)]);duvar([(D_,-W,H0),(D_,W,H0),(D_,W,H2),(D_,-W,H2)])
for s in(1,-1): P=[(0,s*W,H0),(0,s*W,H2),(D_/2,s*W,H2+RH),(D_,s*W,H2),(D_,s*W,H0)];duvar(P if s>0 else P[::-1])
for x in(0,D_):
    for s in(1,-1): ku((x,s*W,(H0+H2)/2),(.10,.10,H2-H0),'beyaz')
ku((D_/2,0,H0-.12),(D_+.06,2*W+.06,.24),'beyaz')
for x in(.25,D_/2,D_-.25):                                                       # beton ayaklar: ev yerden kalkık durur, altı karanlık
    for y in np.linspace(-W+.25,W-.25,5): ku((x,y,.28),(.42,.42,.60),'beton')
ku((D_/2,0,.30),(D_-1.2,2*W-1.2,.55),'ic')
# --- çatı: saçaklı sac, mahya, altı tahta
sc=.42;eg=RH/(D_/2);ze=H2-sc*eg;Wc=W+.38
for s in(1,-1):
    x0=-sc if s<0 else D_+sc;P=[(x0,-Wc*s*-1,ze+.06),(x0,-Wc*s,ze+.06),(D_/2,-Wc*s,H2+RH+.06),(D_/2,Wc*s,H2+RH+.06)];P=P if s<0 else P
    n=np.cross(np.subtract(P[1],P[0]),np.subtract(P[2],P[0]));P=P if n[2]>0 else P[::-1];kapla(P,'sac',eu=(0,1,0));kapla([(p[0],p[1],p[2]-.07) for p in P][::-1],'doseme')
    for t in(1,-1): a=np.array((x0,t*Wc,ze));b=np.array((D_/2,t*Wc,H2+RH));q([a+(0,0,-.10),b+(0,0,-.10),b+(0,0,.07),a+(0,0,.07)][::(1 if (t<0)==(s<0) else -1)],[bol('beyaz',*z) for z in((0,1),(1,1),(1,0),(0,0))]);
    ku((x0,0,ze-.02),(.05,2*Wc,.15),'beyaz')
ku((D_/2,0,H2+RH+.08),(.26,2*Wc,.05),'sac');ku((D_/2+1.0,1.3,H2+RH+.35),(.62,.62,1.9),'tugla');ku((D_/2+1.0,1.3,H2+RH+1.32),(.74,.74,.14),'tugla')
# --- pencereler: çerçeve, denizlik, panjur
def pen(yuz,u,z,w,h,ad,pj=True):                                                # yuz: 'o' ön, 'a' arka, 's' sol (+Y), 'g' sağ
    f={'o':lambda a,b,c:(-b,-a,c),'a':lambda a,b,c:(D_+b,a,c),'s':lambda a,b,c:(a,W+b,c),'g':lambda a,b,c:(D_-a,-W-b,c)}[yuz]
    if yuz=='s': f=lambda a,b,c:(D_-a,W+b,c)
    if yuz=='g': f=lambda a,b,c:(a,-W-b,c)
    def pl(a0,a1,z0,z1,b,ad): q([f(a0,b,z0),f(a1,b,z0),f(a1,b,z1),f(a0,b,z1)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
    def kt(a0,a1,z0,z1,b,ad): p,r=np.array(f(a0,-.01,z0)),np.array(f(a1,b,z1));ku((p+r)/2,np.abs(r-p),ad)
    pl(u-w/2,u+w/2,z,z+h,.012,ad);c=.10;kt(u-w/2-c,u-w/2,z-.02,z+h+.02,.05,'beyaz');kt(u+w/2,u+w/2+c,z-.02,z+h+.02,.05,'beyaz');kt(u-w/2-c-.03,u+w/2+c+.03,z+h,z+h+.13,.07,'beyaz');kt(u-w/2-c-.04,u+w/2+c+.04,z-.07,z,.10,'beyaz')
    if pj:
        for s in(-1,1): a=u+s*(w/2+c+.02+.22);kt(a-.21,a+.21,z-.02,z+h+.02,.045,'panjur')
for y in(-3.55,0,3.55): pen('o',y,H1+.75,.92,1.65,'cam1' if y else 'cam2')
for y in(-3.25,3.25): pen('o',y,H0+.70,1.0,1.80,'cam1' if y<0 else 'cam2')
for f_ in 'sg':
    for x in(2.1,5.5): pen(f_,x,H1+.75,.86,1.65,'cam2' if x<3 else 'cam1');pen(f_,x,H0+.85,.86,1.65,'cam1' if x<3 else 'cam2') if not(f_=='g' and x>5) else None
for y in(-3.4,0,3.4): pen('a',y,H1+.75,.86,1.65,'cam1',False)
for s in(1,-1): ku((D_/2,s*(W+.02),H2+1.25),(.42,.05,.62),'panjur')
# --- veranda: döşeme, direkler, korkuluk, sundurma çatı, basamak, telli kapı
VX=-2.75;ku((VX/2,0,H0-.05),(-VX,2*W+.3,.08),'doseme',{0:'beyaz',1:'beyaz',2:'beyaz',3:'beyaz'});kapla([(VX,-W-.15,H0-.008),(0,-W-.15,H0-.008),(0,W+.15,H0-.008),(VX,W+.15,H0-.008)],'doseme',eu=(1,0,0));ku((VX+.03,0,H0-.17),(.06,2*W+.3,.22),'beyaz')
for y in np.linspace(-W+.1,W-.1,5): ku((VX+.25,y,.28),(.42,.42,.56),'beton')
DY=[-5.3,-3.2,-1.12,1.12,3.2,5.3];ZV=3.35
for y in DY: ku((VX+.14,y,(H0+ZV)/2),(.13,.13,ZV-H0),'beyaz')
for s in(1,-1): ku((-.10,s*5.3,(H0+ZV)/2),(.10,.10,ZV-H0),'beyaz')
ku((VX+.14,0,ZV+.06),(.14,2*W+.25,.18),'beyaz')
def kork(a,b):
    a,b=np.array(a,float),np.array(b,float);L_=np.linalg.norm(b-a);n=int(L_/.135)
    for z in(.14,.88): m=(a+b)/2;ku((m[0],m[1],H0+z),(abs(b[0]-a[0])+.05,abs(b[1]-a[1])+.05,.06 if z<.5 else .07),'beyaz')
    for i in range(1,n): p=a+(b-a)*i/n;ku((p[0],p[1],H0+.51),(.034,.034,.70),'beyaz',{4:None,5:None})
for a,b in zip(DY,DY[1:]):
    if a!=-1.12: kork((VX+.14,a+.07),(VX+.14,b-.07))
for s in(1,-1): kork((VX+.2,s*5.3),(-.12,s*5.3))
P=[(VX-.45,-W-.45,ZV+.10),(-.0,-W-.45,ZV+1.02),(-.0,W+.45,ZV+1.02),(VX-.45,W+.45,ZV+.10)];kapla(P,'sac',eu=(0,1,0));kapla([(p[0],p[1],p[2]-.06) for p in P][::-1],'doseme',eu=(0,1,0))
ku((VX-.45,0,ZV+.06),(.05,2*W+.9,.12),'beyaz');[ku((VX-.22,y,ZV+.08),(.5,.06,.12),'beyaz') for y in np.arange(-5.4,5.5,.9)]
for s in(1,-1): q([(VX-.45,s*(W+.45),ZV+.0),(0,s*(W+.45),ZV+.92),(0,s*(W+.45),ZV+1.03),(VX-.45,s*(W+.45),ZV+.11)][::(-1 if s>0 else 1)],[bol('beyaz',*t) for t in((0,1),(1,1),(1,0),(0,0))])
for i in range(4): ku((VX-.16-.30*i,0,H0-.19*(i+1)+.05),(.32,2.1,.05),'doseme');ku((VX-.02-.30*i,0,H0-.19*(i+1)-.04),(.03,2.06,.17),'direk')
for s in(1,-1): bo((VX+.1,s*1.12,H0+.90),(VX-1.18,s*1.12,.95),.035,'beyaz',6);ku((VX-1.18,s*1.12,.48),(.09,.09,.98),'beyaz');[ku((VX-.12-.17*i,s*1.12,H0+.36-.105*i),(.03,.03,.86),'beyaz',{4:None,5:None}) for i in range(1,6)]
q([(-.014,.50,H0),(-.014,-.50,H0),(-.014,-.50,H0+2.12),(-.014,.50,H0+2.12)],[bol('kapi',*t) for t in((0,1),(1,1),(1,0),(0,0))]);[ku((-.03,s*.57,H0+1.08),(.07,.13,2.2),'beyaz') for s in(1,-1)];ku((-.035,0,H0+2.20),(.09,1.34,.15),'beyaz');bo((-.05,-.40,H0+1.0),(-.09,-.40,H0+1.0),.022,'pirinc',8)
for s in(1,-1): ku((-.06,s*1.05,H0+1.95),(.10,.09,.20),'siyah');ku((-.10,s*1.05,H0+1.93),(.07,.06,.12),'ampul')
# sallanan sandalye (iki) ve zincirli salıncak
def sal(x,y,a):
    D=rz(a);o=np.array((x,y,H0));T=lambda p:o+D@np.array(p,float)
    for s in(1,-1): boru([T((.42*math.sin(t),s*.25,.42-.40*math.cos(t))) for t in np.linspace(-1.0,1.0,8)],.017,'direk',5);bo(T((.22,s*.25,.06)),T((.22,s*.25,.62)),.018,'direk',5);bo(T((-.20,s*.25,.06)),T((-.34,s*.24,1.10)),.020,'direk',5);bo(T((-.26,s*.27,.62)),T((.26,s*.27,.62)),.022,'direk',5)
    ku(T((.0,0,.40)),(.46,.50,.03),'doseme',{},D);[bo(T((-.21-.02,y_,.42)),T((-.33,y_,1.06)),.011,'direk',4) for y_ in np.linspace(-.19,.19,6)];bo(T((-.34,-.27,1.08)),T((-.34,.27,1.08)),.030,'direk',5)
sal(-1.35,2.25,math.pi-.25);sal(-1.35,3.35,math.pi+.2)
o=np.array((-1.4,-3.3,H0));ku(o+(0,0,.44),(.50,1.5,.05),'doseme');ku(o+(.26,0,.78),(.04,1.5,.55),'doseme');[ku(o+(0,s*.74,.66),(.5,.05,.05),'direk') for s in(1,-1)];[bo(o+(x_,s*.74,.46),o+(x_*.4,s*.74,2.55),.008,'siyah',4) for s in(1,-1) for x_ in(-.24,.24)]
# --- arka mutfak çıkması: sağ arkada, tek eğimli
x0,x1,y0,y1=D_,D_+3.0,-W,-1.4;zz=lambda x:3.75-.32*(x-x0)
duvar([(x1,y0,H0),(x1,y1,H0),(x1,y1,zz(x1)),(x1,y0,zz(x1))]);duvar([(x0,y0,H0),(x1,y0,H0),(x1,y0,zz(x1)),(x0,y0,zz(x0))]);duvar([(x1,y1,H0),(x0,y1,H0),(x0,y1,zz(x0)),(x1,y1,zz(x1))]);P=[(x0,y0-.3,zz(x0)+.07),(x1+.35,y0-.3,zz(x1+.35)+.07),(x1+.35,y1+.3,zz(x1+.35)+.07),(x0,y1+.3,zz(x0)+.07)];kapla(P,'sac',eu=(0,1,0));kapla([(p[0],p[1],p[2]-.06) for p in P][::-1],'doseme',eu=(0,1,0));[ku((x1-.25,y,.28),(.42,.42,.56),'beton') for y in(y0+.3,y1-.3)];ku(((x0+x1)/2,(y0+y1)/2,H0-.1),(x1-x0,y1-y0,.2),'beyaz')
pen('g',D_+1.1,H0+1.0,.8,1.2,'cam3',False);q([(x0+2.0,y0-.014,H0),(x0+2.9,y0-.014,H0),(x0+2.9,y0-.014,H0+2.05),(x0+2.0,y0-.014,H0+2.05)],[bol('kapi',*t) for t in((0,1),(1,1),(1,0),(0,0))]);[ku((x0+2.45,y0-.55-.28*i,H0-.10-.19*i),(1.1,.30,.05),'doseme') for i in range(4)];ku((x0+2.45,y0-.25,H0-.05),(1.2,.5,.06),'doseme')
yaz_('SM_EV_Ev')
# --- ahır 9 x 12 m: dikey gri tahta, paslı sac çatı, açık çift kapı (içi a9'da ayrı kurulacak: şimdilik karanlık), yanında teneke sundurma. Sıfır = ahırın ön ortası, kapı -X
B,H,DB=4.6,3.6,11.
def dk(P): kapla(P,'dikey')
kw=1.75;kh=3.1
dk([(0,B,0),(0,kw,0),(0,kw,H),(0,B,H)]);dk([(0,-kw,0),(0,-B,0),(0,-B,H),(0,-kw,H)]);dk([(0,kw,kh),(0,-kw,kh),(0,-kw,H),(0,kw,H)]);dk([(0,B,H),(0,-B,H),(0,0,H+2.9)]);dk([(DB,-B,0),(DB,B,0),(DB,B,H),(DB,0,H+2.9),(DB,-B,H)])
dk([(DB,B,0),(0,B,0),(0,B,H),(DB,B,H)]);dk([(0,-B,0),(DB,-B,0),(DB,-B,H),(0,-B,H)])
for s in(1,-1): P=[(-.5,s*(B+.45),H-.28+.06),(DB+.5,s*(B+.45),H-.22),(DB+.5,0,H+2.96),(-.5,0,H+2.96)];P[0]=(-.5,s*(B+.45),H-.22);P=P if s<0 else P[::-1];kapla(P,'sacp',eu=(1,0,0));kapla([(p[0],p[1],p[2]-.07) for p in P][::-1],'doseme')
q([(.9,kw,0),(.9,-kw,0),(.9,-kw,kh),(.9,kw,kh)],[bol('ic',*t) for t in((0,1),(1,1),(1,0),(0,0))]);[q([(0,s*kw,0),(.9,s*kw,0),(.9,s*kw,kh),(0,s*kw,kh)][::(1 if s>0 else -1)],[bol('ic',.5,.5)]*4) for s in(1,-1)]
for s in(1,-1): c=np.array((-.07,s*(kw+1.05),kh/2));q([c+(-.03,1.05,-kh/2+.05),c+(-.03,-1.05,-kh/2+.05),c+(-.03,-1.05,kh/2),c+(-.03,1.05,kh/2)],[bol('ahirkapi',*(t if s>0 else (1-t[0],t[1]))) for t in((0,1),(1,1),(1,0),(0,0))]);ku(c+(.0,0,0),(.05,2.1,kh-.05),'direk',{1:None})
ku((-.12,0,kh+.12),(.06,8.2,.08),'siyah');ku((0,0,H+1.5),(.06,1.1,1.1),'direk')
s0_=[(1.5,-B-3.2,0),(9.,-B-3.2,0)];z0_,z1_=2.1,2.95;kapla([(1.5,-B-3.2,0),(9.,-B-3.2,0),(9.,-B-3.2,z0_),(1.5,-B-3.2,z0_)],'sac');kapla([(1.5,-B,0),(1.5,-B-3.2,0),(1.5,-B-3.2,z0_),(1.5,-B,z1_)],'sac');kapla([(9.,-B-3.2,0),(9.,-B,0),(9.,-B,z1_),(9.,-B-3.2,z0_)],'sac');kapla([(1.2,-B-3.5,z0_-.05),(9.3,-B-3.5,z0_-.05),(9.3,-B,z1_+.03),(1.2,-B,z1_+.03)],'sac',eu=(1,0,0))
yaz_('SM_EV_Ahir')
# --- su kulesi: dört ahşap ayak, çapraz, platform, sac depo, konik çatı
a_,b_,zp=1.75,1.15,6.6
K4=[(1,1),(1,-1),(-1,-1),(-1,1)]
for i,(sx,sy) in enumerate(K4):
    bo((sx*a_,sy*a_,-.1),(sx*b_,sy*b_,zp),.12,'direk',6);nx,ny=K4[(i+1)%4]
    for z0_,z1_ in((.4,3.2),(3.4,6.3)):
        k=lambda z:a_+(b_-a_)*z/zp;bo((sx*k(z0_),sy*k(z0_),z0_),(nx*k(z1_),ny*k(z1_),z1_),.05,'direk',5);bo((nx*k(z0_),ny*k(z0_),z0_),(sx*k(z1_),sy*k(z1_),z1_),.05,'direk',5);bo((sx*k(z1_),sy*k(z1_),z1_),(nx*k(z1_),ny*k(z1_),z1_),.06,'direk',5)
ku((0,0,zp+.06),(3.4,3.4,.12),'doseme');n=20;r_=1.35
for i in range(n):
    f0,f1=2*math.pi*i/n,2*math.pi*(i+1)/n;C=lambda f,r,z:(r*math.cos(f),r*math.sin(f),z);q([C(f0,r_,zp+.12),C(f1,r_,zp+.12),C(f1,r_,zp+2.6),C(f0,r_,zp+2.6)],[bol('sac',*t) for t in((i*3%n/n,1),(i*3%n/n+1/n,1),(i*3%n/n+1/n,0),(i*3%n/n,0))]);q([C(f0,r_+.16,zp+2.56),C(f1,r_+.16,zp+2.56),(0,0,zp+3.35)],[bol('sac',i/n,1),bol('sac',(i+1)/n,1),bol('sac',(i+.5)/n,.4)])
bo((0,0,0),(0,0,zp),.06,'siyah',8);[ku((b_+.45-.0*i,0,.5+.34*i),(.03,.42,.03),'direk') for i in range(19)];[bo((b_+.45,s*.21,0),(b_+.45,s*.21,zp+.4),.022,'direk',4) for s in(1,-1)]
yaz_('SM_EV_Kule');print('tamam')
