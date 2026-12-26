# PORT HALCYON İSTASYONU (sahibin 26 Aralık paftası 05) -> Paket/Hava/SM_HV_MkDmGar.fbx + T_HV_MkDmGar.png    python3 Tools/a9_dm_gar.py
# Metre; x hat boyunca (kasabadan üsse +x), -y hat tarafı, z = 0 peronun üstü, sıfır binanın ortası (y = 0 hat tarafındaki iç duvar). Yazı kurgusal: PORT HALCYON.
import sys;sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_dm_e8.py',encoding='utf-8').read();exec(kit_[:kit_.index("S=cv2.resize(")])
G=cv2.imread(D_+'05_istasyon.jpg');K1=48.6;X=lambda p:(p-671)/K1;Z=lambda p:(660-p)/K1;BX=X(1174);BY=8.0;AY=-2.77;SY=9.7
s=bas('MkDmGar',4096)
def bk(x0,y0,x1,y1,w,h): return cv2.resize(G[y0:y1,x0:x1],(w,h),interpolation=cv2.INTER_CUBIC)
def ince(a,g=5):                                                              # büyütülen resme sıva ve taş dokusu
    n=rg.normal(0,1,a.shape[:2]).astype('f');n2=cv2.GaussianBlur(n,(0,0),1.1)*1.6+cv2.GaussianBlur(n,(0,0),3)*4;return np.clip(a.astype('f')+n2[...,None]*g*.55,0,255).astype(np.uint8)
siva=ince(bk(638,1035,690,1130,300,540),4);siva=np.vstack([siva,siva[::-1]]);siva=np.hstack([siva,siva[:,::-1]])      # düz sıva: sokak duvarından
# hat tarafındaki iç duvar: pafta, önündeki ayak ve kemer köşeleri sıvayla doldurulur
A=G[430:662,160:1182].copy();sv=cv2.resize(siva,(A.shape[1]//3,A.shape[0]));sv=np.hstack([sv,sv[:,::-1],sv,sv])[:,:A.shape[1]]
ay=[(174,310),(310,453),(453,596),(596,741),(741,885),(885,1029),(1029,1168)];m=np.ones(A.shape[:2],np.uint8)
for a,b in ay:
    c=(a+b)/2;w=(b-a)/2-15;cv2.ellipse(m,(int(c-160),555-430),(int(w),52),0,180,360,0,-1);cv2.rectangle(m,(int(c-w-160),125),(int(c+w-160),232),0,-1)
m=cv2.dilate(m,np.ones((5,5)))
for x0,y0,x1,y1 in((190,590,300,662),(462,610,580,662),(766,610,882,662),(1040,610,1150,662)): m[y0-430:y1-430,x0-160:x1-160]=1      # tablodaki sıra ve el arabası ayrı eşya olur
def don(im,x0,y0,x1,y1,xk): h=y1-y0;q=G[y0:y1,xk:xk+(x1-x0)];im[y0-430:y1-430,x0-160:x1-160]=q
gl=cv2.GaussianBlur(m.astype('f'),(0,0),1.2)[...,None];ort=A[m==0].reshape(-1,3).mean(0);svk=sv.astype('f')*(np.array([112,142,158.])/sv.reshape(-1,3).mean(0));A=A*(1-gl)+svk*gl
# pencereler kemerin arkasında yukarıda kesik: üstleri sokak cephesinin penceresinden
s.koy('ic',ince(cv2.resize(A.astype(np.uint8),(3400,772),interpolation=cv2.INTER_CUBIC),4),0,0,215)
On=G[474:664,160:1182].copy()
def sivala(im,x0,y0,x1,y1,ox,oy):                                               # yazı, lamba: çevresindeki sıva rengiyle kapanır
    a,b,c_,d_=x0-ox,y0-oy,x1-ox,y1-oy;m_=np.zeros(im.shape[:2],np.uint8);m_[max(0,b):d_,a:c_]=255;im[:]=cv2.inpaint(im,m_,5,cv2.INPAINT_TELEA);n_=rg.normal(0,1,(im.shape[0],im.shape[1])).astype('f');n_=cv2.GaussianBlur(n_,(0,0),1.5)*9+cv2.GaussianBlur(n_,(0,0),6)*30;w_=cv2.GaussianBlur((m_/255.).astype('f'),(0,0),2)[...,None];im[:]=np.clip(im+n_[...,None]*w_,0,255)
sivala(On,594,474,748,524,160,474);sivala(On,436,484,470,532,160,474);sivala(On,874,484,906,532,160,474);s.koy('onk',ince(cv2.resize(On,(3400,632),interpolation=cv2.INTER_CUBIC),4),0,776,215)
s.koy('sokak',ince(bk(1410,405,2414,664,3400,878),4),0,1412,215)
s.koy('yan',ince(bk(494,860,944,1290,1500,1433),4),0,2294,215)
Al_=G[286:664,1758:2062].copy();sivala(Al_,1794,500,1822,560,1758,286);sivala(Al_,2004,500,2034,560,1758,286);s.koy('alin',ince(cv2.resize(Al_,(1130,1405),interpolation=cv2.INTER_CUBIC),4),1504,2294,215)
kir=G[318:396,420:900];kol=cv2.cvtColor(kir,cv2.COLOR_BGR2GRAY).astype('f')[-26:].mean(0);kol=cv2.GaussianBlur(kol[None],(5,1),0)[0];vad=[i for i in range(4,len(kol)-4) if kol[i]==kol[i-4:i+5].min()];print('kiremit vadisi',len(vad),np.diff(vad)[:12])
s.koy('kiremit',ince(cv2.resize(kir,(1440,702),interpolation=cv2.INTER_CUBIC),5),2638,2294,185);s.koy('siva',siva,2638,3000,220)
s.koy('baca',ince(bk(434,262,470,326,240,426),4),3242,3000,220);s.koy('bakir',np.clip(np.float32((58,78,118))*(1+.16*cv2.resize(rg.normal(0,1,(60,6)).astype('f'),(60,500)))[...,None],0,255).astype(np.uint8),3486,3000,110);s.koy('yesil',bk(1890,565,1900,640,100,500) if 0 else np.full((120,120,3),(66,82,40),np.uint8),3550,3000,150)
lv=bk(597,488,745,521,900,200);lv[34:166,40:860]=cv2.GaussianBlur(np.float32(np.tile(np.median(lv[30:60,60:840].reshape(-1,3),0),(132,820,1))),(0,0),1).astype(np.uint8);yaz_(lv,'PORT HALCYON',70,58,830,142,(38,40,44),.05);s.koy('levha',lv,1504,3704,150);s.koy('fener',bk(1800,508,1816,556,200,600),3680,3000,120);s.renk('kap',(104,64,42),110)
u1=lambda n,x0,y0,x1,y1:(lambda px,py:s.u(n,min(1,max(0,(px-x0)/(x1-x0))),min(1,max(0,(py-y0)/(y1-y0)))))
uic,uon=u1('ic',160,430,1182,662),u1('onk',160,474,1182,664)
def duz(n,P,U): s.q(P,U)
XP=lambda x:x*K1+671;ZP=lambda z:660-z*K1
# iç duvar (hat tarafı): kapı ve pencereler paftanın kendi resmi; 7 bölme, üst parça sıva
for i in range(14):
    a,b=-BX+2*BX*i/14,-BX+2*BX*(i+1)/14
    s.q([(a,0,0),(b,0,0),(b,0,4.72),(a,0,4.72)],[uic(XP(a),660),uic(XP(b),660),uic(XP(b),431),uic(XP(a),431)])
    f=lambda x,z:s.u('siva',(x*.7)%1*.98+.01 if 0 else (x-a)/(b-a),1-(z-4.7)/.8);s.q([(a,0,4.7),(b,0,4.7),(b,0,5.3),(a,0,5.3)],[f(a,4.7),f(b,4.7),f(b,5.3),f(a,5.3)])
# kemerli sundurma: ön yüz, kalınlık, iç yüz
T=.44;TZ=3.86;AZ=Z(556);yo,yi=AY,AY+T
def kemer(P0,yon,bays,en,ust,uf):
    """P0(x,d,z): düzlemdeki x, derinlik d (0 ön, T arka), z; bays: (x0,x1) açıklıklar"""
    ks=[-en]+[v for b in bays for v in b]+[en]
    for i in range(0,len(ks),2):
        a,b=ks[i],ks[i+1]
        for d,t in((0,1),(T,-1)): Q=[(a,0),(b,0),(b,ust),(a,ust)];Q=Q[::t];s.q([P0(x,d,z) for x,z in Q],[uf(x,z) for x,z in Q])
        for x,t in((a,-1),(b,1)):
            if abs(abs(x)-en)<1e-6 and 0: continue
            Q=[(x,0,0),(x,T,0),(x,T,AZ if abs(abs(x)-en)>1e-6 else ust),(x,0,AZ if abs(abs(x)-en)>1e-6 else ust)][::t];s.q([P0(*q) for q in Q],[s.u('siva',.1+q[1]*1.2,1-q[2]*.24) for q in Q])
        # ayak tabanı ve impost
        for z0,z1,e in((0,.34,.05),(AZ-.10,AZ+.06,.06)):
            for (xa,da),(xb,db) in(((a-e,-e),(b+e,-e)),((b+e,-e),(b+e,T+e)),((b+e,T+e),(a-e,T+e)),((a-e,T+e),(a-e,-e))): s.q([P0(xa,da,z0),P0(xb,db,z0),P0(xb,db,z1),P0(xa,da,z1)],[s.u('siva',*q) for q in((.55,.9),(.9,.9),(.9,.82),(.55,.82))])
            s.q([P0(a-e,-e,z1),P0(b+e,-e,z1),P0(b+e,T+e,z1),P0(a-e,T+e,z1)],[s.u('siva',*q) for q in((.55,.7),(.9,.7),(.9,.6),(.55,.6))])
    n=14
    for x0,x1 in bays:
        c,r=(x0+x1)/2,(x1-x0)/2;h=min(r,Z(500)-AZ);pr=[(c-r*math.cos(math.pi*k/n),AZ+h*math.sin(math.pi*k/n)) for k in range(n+1)]
        for (xa,za),(xb,zb) in zip(pr,pr[1:]):
            for d,t in((0,1),(T,-1)): Q=[(xa,za),(xb,zb),(xb,ust),(xa,ust)][::t];s.q([P0(x,d,z) for x,z in Q],[uf(x,z) for x,z in Q])
            s.q([P0(xa,T,za),P0(xb,T,zb),P0(xb,0,zb),P0(xa,0,za)],[s.u('siva',*q) for q in((.1,.1),(.2,.1),(.2,.6),(.1,.6))])
kemer(lambda x,d,z:(x,AY+d,z),1,[(X(a+15 if a>180 else 188),X(b-15 if b<1160 else 1152)) for a,b in ay],BX,TZ,lambda x,z:uon(XP(x),max(477,ZP(z))))
for sg in(-1,1): kemer(lambda x,d,z,sg=sg:(sg*(BX-d),AY+ (x+1.385) if sg<0 else AY+(1.385-x),z),1,[(-.92,.92)],1.385,TZ,lambda x,z:s.u('siva',(x+1.4)/2.8,1-z/3.9))
# sokak cephesi ve yanlar
us=u1('sokak',1410,405,2414,664);Xs=lambda x:1912-x*K1                        # sokaktan bakınca x ters
for i in range(12):
    a,b=BX-2*BX*i/12,BX-2*BX*(i+1)/12;s.q([(a,BY,0),(b,BY,0),(b,BY,5.25),(a,BY,5.25)],[us(Xs(a),661),us(Xs(b),661),us(Xs(b),406),us(Xs(a),406)])
uy=u1('yan',494,860,944,1290);YK=442/BY;RZ=7.62;EZ=5.18
for sg in(-1,1):
    y_=lambda y:498+y*YK if sg>0 else 498+y*YK
    P=[(0,0),(BY,0),(BY,EZ),(BY/2,RZ),(0,EZ)];zp=lambda z:1285-z*55.3
    for q in(((0,0),(BY/2,0),(BY/2,RZ),(0,EZ)),((BY/2,0),(BY,0),(BY,EZ),(BY/2,RZ))): Q=list(q)[::1 if sg>0 else -1];s.q([(sg*BX,y,z) for y,z in Q],[uy(y_(y),zp(z)) for y,z in Q])
# çatılar: her kiremit sırası yarım silindir, dokusu kendi sırasından
def cati(x0,x1,ya,za,yb,zb,sac=.0):
    """(ya,za) saçak, (yb,zb) üst; x boyunca .29 m'lik oluklar"""
    n=round((x1-x0)/.29);w=(x1-x0)/n;nx=np.array([0,-(zb-za),(yb-ya)]);nx=nx/np.linalg.norm(nx);nx=nx if nx[2]>0 else -nx;L=math.dist((ya,za),(yb,zb));ns=2
    for i in range(n):
        k=int(rg.integers(0,len(vad)-1));ua,ub=vad[k]/480.,vad[k+1]/480.;pr=[(0,0),(.22,.055),(.5,.085),(.78,.055),(1,0)];vf=rg.uniform(0,.06)
        for (a,ha),(b,hb) in zip(pr,pr[1:]):
            for j in range(ns):
                t0,t1=j/ns,(j+1)/ns;pt=lambda a,h,t:tuple(np.array([x0+(i+a)*w,ya+(yb-ya)*t,za+(zb-za)*t])+nx*h);vv=lambda t:1-vf-t*min(.94-vf,L/4.75);Q=[(a,ha,t0),(b,hb,t0),(b,hb,t1),(a,ha,t1)];Q=Q if ya<yb else Q[::-1];s.q([pt(*q) for q in Q],[s.u('kiremit',ua+(ub-ua)*q[0],vv(q[2])) for q in Q])
        # saçaktaki kiremit ağzı
        Q=[(0,0),(.5,.085),(1,0),(.5,-.03)];Q=Q if ya<yb else Q[::-1];s.q([tuple(np.array([x0+(i+a)*w,ya,za])+nx*h) for a,h in Q],[s.u('kiremit',ua,.97)]*4)
OV=.55;sl=(RZ-EZ)/(BY/2);cati(-BX-OV,BX+OV,-OV,EZ-OV*sl+.16,BY/2,RZ+.16);cati(-BX-OV,BX+OV,BY+OV,EZ-OV*sl+.16,BY/2,RZ+.16);cati(-BX-.65,BX+.65,AY-.62,3.80,0,4.78)
kutu(s,(-BX-OV,BY/2-.10,RZ+.17),(BX+OV,BY/2+.10,RZ+.31),{k:('kiremit',.1,.3,.9,.36) for k in('y-','y+','z+')},'kiremit')
# saçak altı: koyu yeşil ahşap, konsollar, bakır oluk
def egik(x0,x1,ya,za,yb,zb,h,ad='yesil'): s.q([(x0,yb,zb-h),(x1,yb,zb-h),(x1,ya,za-h),(x0,ya,za-h)] if ya<yb else [(x0,ya,za-h),(x1,ya,za-h),(x1,yb,zb-h),(x0,yb,zb-h)],[s.u(ad,*q) for q in((0,0),(1,0),(1,1),(0,1))])
egik(-BX-OV,BX+OV,-OV,EZ-OV*sl+.16,.3,EZ+.3*sl+.16,.05);egik(-BX-OV,BX+OV,BY+OV,EZ-OV*sl+.16,BY-.3,EZ+.3*sl+.16,.05);egik(-BX-.65,BX+.65,AY-.62,3.80,0,4.78,.06)
for y,z in((-OV-.06,EZ-OV*sl+.02),(BY+OV-.08,EZ-OV*sl+.02),(AY-.70,3.68)): kutu(s,(-BX-.6,y,z),(BX+.6,y+.14,z+.13),{k:'bakir' for k in('x-','x+','y-','y+','z+','z-')},'bakir')
for i in range(28):
    x=-BX+.2+i*(2*BX-.4)/27
    for y0,y1,z in((-OV+.08,.02,4.86),(BY-.02,BY+OV-.08,4.86),(AY-.5,AY+.02,3.66)): kutu(s,(x-.045,y0,z),(x+.045,y1,z+.13),{},'yesil')
for x in(-BX+.13,BX-.13): 
    for y,z1 in((AY-.12,3.7),(BY+.10,4.9)): kutu(s,(x-.045,y-.045,.05),(x+.045,y+.045,z1),{k:'bakir' for k in('x-','x+','y-','y+')},'bakir')
# yan saçak bandı
for sg in(-1,1):
    x=sg*(BX+OV)
    for ya,za,yb,zb in((-OV,EZ-OV*sl,BY/2,RZ),(BY+OV,EZ-OV*sl,BY/2,RZ)): Q=[(x,ya,za-.10),(x,yb,zb-.10),(x,yb,zb+.17),(x,ya,za+.17)];Q=Q if (sg>0)==(ya<yb) else Q[::-1];s.q(Q,[s.u('yesil',*q) for q in((0,1),(1,1),(1,0),(0,0))])
    for ya,za,yb,zb in((-OV,EZ-OV*sl,BY/2,RZ),(BY+OV,EZ-OV*sl,BY/2,RZ)): Q=[(sg*BX,ya,za-.02),(x,ya,za-.02),(x,yb,zb-.02),(sg*BX,yb,zb-.02)];Q=Q if (sg>0)!=(ya<yb) else Q[::-1];s.q(Q,[s.u('yesil',*q) for q in((0,1),(1,1),(1,0),(0,0))])
    Q=[(sg*(BX+.6),AY-.6,3.62),(sg*(BX+.6),0,4.6),(sg*(BX+.6),0,4.80),(sg*(BX+.6),AY-.6,3.84)][::sg];s.q(Q,[s.u('yesil',*q) for q in((0,1),(1,1),(1,0),(0,0))])
    Q=[(sg*BX,AY,TZ-.02),(sg*BX,0,TZ-.02),(sg*BX,0,4.62),(sg*BX,AY,3.66)][::sg];s.q(Q,[s.u('yesil',*q) for q in((0,1),(1,1),(1,0),(0,0))])
# baca
cx=X(452);kutu(s,(cx-.37,BY/2-1.3,6.2),(cx+.37,BY/2-.56,8.0),{k:'baca' for k in('x-','x+','y-','y+')},'siva');kutu(s,(cx-.45,BY/2-1.38,7.98),(cx+.45,BY/2-.48,8.16),{},'siva')
# sokak girişi: alınlık (kıvrımlı), küçük çatı, kemerli kapı
ua=u1('alin',1758,286,2062,664);AL=[(-152,366),(-115,366),(-88,343),(-52,343),(-40,322),(-37,320),(-30,302),(-16,291),(0,288)];AL=AL+[(-a,b) for a,b in AL[::-1][1:]];yp=BY+.35
for (a,za),(b,zb) in zip(AL,AL[1:]):
    if a==b: continue
    xa,xb=-a/K1,-b/K1;P=[(xa,yp,3.6),(xb,yp,3.6),(xb,yp,Z(zb)),(xa,yp,Z(za))];s.q(P,[ua(1912+a,660-3.6*K1),ua(1912+b,660-3.6*K1),ua(1912+b,zb+1),ua(1912+a,za+1)]);s.q([(xb,yp-.35,3.6),(xa,yp-.35,3.6),(xa,yp-.35,Z(za)),(xb,yp-.35,Z(zb))],[s.u('siva',*q) for q in((.1,.9),(.2,.9),(.2,.3),(.1,.3))])
    s.q([(xa,yp+.05,Z(za)),(xb,yp+.05,Z(zb)),(xb,yp-.40,Z(zb)),(xa,yp-.40,Z(za))],[s.u('siva',*q) for q in((.5,.5),(.7,.5),(.7,.3),(.5,.3))]);s.q([(xa,yp+.05,Z(za)-.12),(xb,yp+.05,Z(zb)-.12),(xb,yp+.05,Z(zb)),(xa,yp+.05,Z(za))],[s.u('siva',*q) for q in((.5,.5),(.7,.5),(.7,.45),(.5,.45))])
for sg in(-1,1): Q=[(sg*152/K1,BY-.0,0),(sg*152/K1,yp,0),(sg*152/K1,yp,Z(366)),(sg*152/K1,BY-.0,Z(366))][::sg];s.q(Q,[s.u('siva',*q) for q in((.1,.9),(.2,.9),(.2,.1),(.1,.1))])
PW=130/K1;kb=[(-68/K1,68/K1)];AZ0=AZ;AZ=Z(553);kemer(lambda x,d,z:(-x,SY-d,z),1,kb,PW,Z(462),lambda x,z:ua(1912+x*K1,660-z*K1));AZ=AZ0
for sg in(-1,1): Q=[(sg*PW,yp,0),(sg*PW,SY,0),(sg*PW,SY,Z(462)),(sg*PW,yp,Z(462))][::sg];s.q(Q,[s.u('siva',*q) for q in((0,1),(.6,1),(.6,0),(0,0))])
s.q([(1.5,yp+.02,0),(-1.5,yp+.02,0),(-1.5,yp+.02,3.7),(1.5,yp+.02,3.7)],[ua(1912-1.5*K1,660),ua(1912+1.5*K1,660),ua(1912+1.5*K1,660-3.7*K1),ua(1912-1.5*K1,660-3.7*K1)])
cati(-PW-.35,PW+.35,SY+.42,Z(457),yp,Z(418));kutu(s,(-PW-.33,yp,Z(466)),(PW+.33,SY+.38,Z(459)),{},'yesil')
# levha, lambalar, fenerler
kutu(s,(-1.62,AY-.16,3.10),(1.62,AY-.09,3.80),{'y-':'levha'},'yesil')
for x in(X(453),X(888)):
    kutu(s,(x-.02,AY-.42,3.42),(x+.02,AY,3.46),{},'kap')
    for k in range(10):
        a,b=2*math.pi*k/10,2*math.pi*(k+1)/10;r0,r1=.05,.21;c=(x,AY-.42);s.q([(c[0]+r1*math.cos(a),c[1]+r1*math.sin(a),3.14),(c[0]+r1*math.cos(b),c[1]+r1*math.sin(b),3.14),(c[0]+r0*math.cos(b),c[1]+r0*math.sin(b),3.40),(c[0]+r0*math.cos(a),c[1]+r0*math.sin(a),3.40)],[s.u('kap',.2,.8),s.u('kap',.8,.8),s.u('kap',.8,.2),s.u('kap',.2,.2)])
for sg in(-1,1): x=sg*105/K1;kutu(s,(x-.13,SY,Z(556)),(x+.13,SY+.26,Z(508)),{k:'fener' for k in('x-','x+','y-','y+')},'kap')
s.yaz('SM_HV_MkDmGar')
