# MAY'ın garajı (Documentation/MAY.md; sahibin garaj paketi: Paketler_2612/may_garaj): içi ve dışı tek parça, ışığı birlikte pişer -> Paket/MayGaraj/T_MG_Esya.png + /tmp/t/mg.blend
#   python3 Tools/a9_mg_may_garaj.py;  python3 Tools/a9_oda_pisir.py mg pisir
# Eksen: ön duvar y=0 (kapı -Y'ye bakar), derinlik +Y 0..11, x sağa -3,25..3,25, döşeme z=0. Dünyada: X = 128 - x, Y = 115,5 - y (A9ExpeditionScene.cpp).
# Resimden bilerek farklı: raftaki jantlar MAY'ın kendi çelik jantları; masada defter yok (defter kamyondadır). Duvar bloğu resimden ölçülüp yeniden örüldü: 40 x 20 cm.
s=open('/home/claude/aether9/Tools/a9_ei_ev_ici.py',encoding='utf-8').read();b=s[:s.index("# ================================================ geometri.")].replace("Paket/EvIci/","Paket/MayGaraj/").replace("T_EI_Esya","T_MG_Esya");i=b.index("A[:,:,3]=np.where(");son=b[i:];exec(b[:i])
print('atlas',A.shape);A=np.vstack([A[:2048],np.zeros((4096-min(2048,A.shape[0]),4096,4),A.dtype)+np.array((120,128,124,150),A.dtype)]) if A.shape[0]<4096 else A      # bu odanın atlası iki kat yüksek
BB='/home/claude/buyut/';J=cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paketler_2612/may_garaj/asil/garaj.jpg');gon,gyan,gark=[cv2.imread(BB+'g_%s.png'%k) for k in('on','yan','arka')]
R0=np.random.default_rng(1960)
def gg(h,w,s_,k=1.): n=R0.normal(0,1,(max(int(h/k),2),max(int(w/k),2))).astype('f');p_=int(min(4*s_/k+2,min(n.shape)));n=np.pad(n,p_,mode='wrap');n=cv2.GaussianBlur(n,(0,0),s_/k)[p_:-p_,p_:-p_];n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC) if k>1 else n;return n/(n.std()+1e-6)
# blok duvar: 4,06 m x 4,4 m; resmin rengi, sarı kuşağı, dipte küf, saçak altında pas
W0,H0=812,880;m2=200.;bey=gark[int((180-100)*4):int((250-100)*4),int((1390-1325)*4):int((1425-1325)*4)].reshape(-1,3).astype('f');sar=gark[int((312-100)*4):int((342-100)*4),int((1520-1325)*4):int((1600-1325)*4)].reshape(-1,3).astype('f')
def blok(ic):
    t=np.zeros((H0,W0,3),'f');cb,cs=np.percentile(J[220:300,1515:1610].reshape(-1,3),62,axis=0).astype('f')*1.03,np.float32((146,198,220));bw,bh=81.2,40.;yy,xx=np.mgrid[0:H0,0:W0].astype('f');sr=np.floor((H0-1-yy)/bh).astype(int);xo=(xx+np.where(sr%2,bw/2,0))%W0;sx=np.floor(xo/bw).astype(int);ton=R0.normal(0,1,(40,12)).astype('f')
    z=(H0-1-yy)/m2;kus=((z>1.60)&(z<2.40)).astype('f');kus=cv2.GaussianBlur(kus+0*z,(0,0),1.2);t=cb*(1-kus[...,None])+cs*kus[...,None];t=t*(1+.030*ton[sr%40,sx%12]+.035*gg(H0,W0,46,8)+.020*gg(H0,W0,7,2)+.016*gg(H0,W0,.9))[...,None]
    dx=np.minimum(xo%bw,bw-xo%bw);dz_=np.minimum((H0-1-yy)%bh,bh-(H0-1-yy)%bh);d_=np.minimum(dx,dz_)+.7*gg(H0,W0,3);der=np.exp(-(d_/1.5)**2);t*=(1-.30*der)[...,None];t[1:]*=(1+.10*(np.exp(-(((H0-1-yy[1:])%bh-bh+3.)/1.4)**2)))[...,None]      # derz ve bloğun üst kenarındaki ışık
    dok=np.clip(gg(H0,W0,2.0)*.6+gg(H0,W0,18,4)*.8-1.35,0,1)*(1.0 if not ic else .6);t=t*(1-dok[...,None]*.8)+np.float32((148,156,160))*dok[...,None]*.8                                                       # boya kalkmış, blok görünür
    kuf=np.clip(1-z/(.62 if not ic else .34)+.35*gg(H0,W0,20,4)*.5,0,1)**1.5*(.62 if not ic else .4);t=t*(1-kuf[...,None])+np.float32((74,92,92))*kuf[...,None]
    ak=np.repeat(np.clip(gg(4,W0,3)[:1]-1.5,0,2),H0,0);ak=ak*np.clip((z-1.4)/2.6,0,1)**1.4*.42;t=t*(1-ak[...,None])+np.float32((78,120,158))*ak[...,None];return np.clip(t,0,255)
yuzey('blok',0,1604,W0,H0,blok(False),215);yuzey('blokic',816,1604,W0,H0,blok(True)*1.02,205)
def kr(I,x0,y0,P): x,y,X,Yy=P;return I[int((y-y0)*4):int((Yy-y0)*4),int((x-x0)*4):int((X-x0)*4)].astype('f')
c_=kr(gyan,655,105,(712,119,1226,211));yuzey('cati',0,2490,2048,366,cv2.resize(c_,(2048,366),interpolation=cv2.INTER_AREA),120)
f_=cv2.resize(J[700:985,1790:2375].astype('f'),(1400,800),interpolation=cv2.INTER_CUBIC);lo=cv2.GaussianBlur(f_,(0,0),38);f_=f_*(lo.mean((0,1))/np.maximum(lo,30))**.86;f_*=(1+.045*gg(800,1400,1.3)+.02*gg(800,1400,4))[...,None];yuzey('beton',1632,1604,1400,800,np.clip(f_*.92,0,255),150)
for k,(x0,x1) in enumerate(((177,230),(232,284))): yuzey('kanat%d'%k,3036+k*216,1604,212,724,cv2.resize(kr(gon,90,95,(x0,251,x1,432)),(212,724)),190)
ta=cv2.resize(kr(gon,90,95,(229,190,440,225)),(1040,172));lo=cv2.GaussianBlur(ta,(0,0),50);ta=np.clip(ta*(lo.mean((0,1))/np.maximum(lo,40))**.8,0,255);im=Image.new('L',(2080,344),0);d_=ImageDraw.Draw(im);rf=np.random.default_rng(5)
for ox,P in((-265,[(0,105),(18,-100),(78,42),(140,-104),(158,102)]),(-45,[(0,106),(74,-102),(150,104)]),(-45,[(34,38),(120,30)]),(160,[(0,-102),(66,4)]),(160,[(138,-108),(66,4),(52,108)])):
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        for t_ in np.linspace(0,1,90): r_=12+4*math.sin(math.pi*t_)+rf.normal(0,.5);x=1040+(ox+x0+(x1-x0)*t_)*1.05;y=172+(y0+(y1-y0)*t_)*1.05;d_.ellipse([x-r_,y-r_,x+r_,y+r_],fill=255)
m=np.asarray(im.resize((1040,172),Image.LANCZOS)).astype('f')/255;m=(m*np.clip(1-.7*(gg(172,1040,1.6)>1.35),0,1)*.86)[...,None];yuzey('tabela',2052,2490,1040,172,ta*(1-m)+np.float32((92,52,34))*m,200)
# kalaslar, kalkmış boyalı tahta, hortum, boya renkleri, çelik dolap, varil
kl=cv2.resize(J[1200:1330,1280:1660].astype('f'),(760,260),interpolation=cv2.INTER_CUBIC);yuzey('tahta',2052,2666,760,190,kl[:190],205)
def dm(ad,x,y,w,h,c,k=.05,al_=170,dam=0.):
    t=np.float32(c)*(1+k*gg(h,w,max(w,h)/9.)+k*.5*gg(h,w,1.3))[...,None]
    if dam: v=cv2.GaussianBlur(R0.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=w/14.,sigmaY=.9);t*=(1+dam*v/v.std())[...,None]
    yuzey(ad,x,y,w,h,np.clip(t,0,255),al_)
for q_,(ad,c,k,a_,da) in enumerate((('kalas',(86,116,146),.06,205,.10),('tezgah',(74,104,136),.08,190,.12),('hor',(40,42,44),.05,120,0),('krem',(206,222,228),.02,60,0),('sarib',(140,206,232),.02,60,0),('grib',(140,138,134),.02,60,0),('teneke',(176,178,176),.05,80,0),('dolapc',(98,100,102),.05,110,0),('galv',(158,158,152),.06,110,0),('varil',(104,92,82),.10,190,.10),('paslic',(58,84,124),.14,205,0),('kasagri',(120,122,120),.06,150,0),('yapr',(62,132,96),.16,190,0),('dalk',(60,84,104),.10,200,0),('toprak_',(44,62,82),.18,220,0),('kot',(116,92,70),.08,220,0),('hasr',(98,124,140),.08,215,.05),('jantc',(112,122,126),.10,140,0),('lastikc',(48,50,51),.08,225,0),('komp',(74,86,72),.06,120,0))): dm(ad,(q_%10)*200,2866+(q_//10)*134,196,130,c,k,a_,da)
x_,y_,w_,h_=Y.get('kapiust',(0,0,0,0))
exec(son)
cv2.imwrite('/home/claude/aether9/Kaynak_Varliklar/Paket/MayGaraj/T_MG_Esya.png',A)
bol=lambda ad,a,b,k=2:(lambda x,y,w,h:((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/4096))(*(Y.get(ad) or Y['koyu']))
KATI=[]                                                                       # yürüyen giremez: x0,x1,y0,y1 (A9ExpeditionScene.cpp MayBlocks)
HW_,LN_,ZD,ZE,ZR=3.25,11.0,3.55,4.20,6.10;TH=.20;EG=(ZR-ZE)/HW_
def duv(o,u,L,H,delik=(),ad='blok',ucgen=False):                              # o sol alt (bakana göre), u sağa; normal = u x z'nin tersi: bakana dönük
    u=np.array(u,float);o=np.array(o,float);X_=sorted(set([0,L]+[k*4.06 for k in range(1,int(L/4.06)+1)]+[a for d in delik for a in d[:2]]));Z_=sorted(set([0,H]+[a for d in delik for a in d[2:]]))
    for a0,a1 in zip(X_,X_[1:]):
        for z0,z1 in zip(Z_,Z_[1:]):
            if any(d[0]-1e-6<=a0 and a1<=d[1]+1e-6 and d[2]-1e-6<=z0 and z1<=d[3]+1e-6 for d in delik): continue
            uo=(a0%4.06)/4.06 if a0%4.06>1e-6 else 0.;uv=lambda a,z:bol(ad,uo+(a-a0)/4.06,1-z/4.4,0);q([tuple(o+u*a0+(0,0,z0)),tuple(o+u*a1+(0,0,z0)),tuple(o+u*a1+(0,0,z1)),tuple(o+u*a0+(0,0,z1))],[uv(a0,z0),uv(a1,z0),uv(a1,z1),uv(a0,z1)])
    if ucgen:                                                                 # kalkan duvarı: bloklar kuşaksız üst kısımdan
        n=10;U=[L*k/n for k in range(n+1)];hz=lambda a:H+(min(a,L-a))*EG*(L/2/HW_*0+1.)
        for a0,a1 in zip(U,U[1:]):
            vv=lambda a,z:bol(ad,(a/4.06)%1 if a<L-1e-6 or 1 else 1,1-(2.6+(z-H)%1.75)/4.4 if z-H<1.75 else 1-(2.6+(z-H-1.0))/4.4,0);b0,b1=a0/4.06%1,a0/4.06%1+(a1-a0)/4.06;zz=lambda z:1-(2.5+(z-H)*.95)/4.4;q([tuple(o+u*a0+(0,0,H)),tuple(o+u*a1+(0,0,H)),tuple(o+u*a1+(0,0,hz(a1))),tuple(o+u*a0+(0,0,hz(a0)))],[bol(ad,min(b0,1),zz(H),0),bol(ad,min(b1,1),zz(H),0),bol(ad,min(b1,1),zz(hz(a1)),0),bol(ad,min(b0,1),zz(hz(a0)),0)])
KA=2.60;PY=((1.68,4.00),(6.90,9.22));PZ=(1.75,3.38);PA=((-2.13,-.94),(.94,2.13));PAZ=(2.70,3.37)
WI,LI=HW_-TH,LN_-TH
# dış duvarlar: ön (bakan -Y'de, sağı +X), sağ (bakan +X'te, sağı +Y), arka, sol
duv((-HW_,0,0),(1,0,0),2*HW_,ZE,[(HW_-KA,HW_+KA,0,ZD)],ucgen=True);duv((HW_,0,0),(0,1,0),LN_,ZE,[(a,b_,*PZ) for a,b_ in PY]);duv((HW_,LN_,0),(-1,0,0),2*HW_,ZE,[(HW_-b_,HW_-a,*PAZ) for a,b_ in PA],ucgen=True);duv((-HW_,LN_,0),(0,-1,0),LN_,ZE,[(LN_-b_,LN_-a,*PZ) for a,b_ in PY])
# iç duvarlar
duv((WI,TH,0),(-1,0,0),2*WI,ZE,[(WI-KA,WI+KA,0,ZD)],'blokic',True);duv((WI,LI,0),(0,-1,0),LI-TH,ZE,[(LI-b_,LI-a,*PZ) for a,b_ in PY],'blokic');duv((-WI,LI,0),(1,0,0),2*WI,ZE,[(WI+a,WI+b_,*PAZ) for a,b_ in PA],'blokic',True);duv((-WI,TH,0),(0,1,0),LI-TH,ZE,[(a-TH,b_-TH,*PZ) for a,b_ in PY],'blokic')
# söveler, denizlikler, kapı kasası
bx=lambda c,d_,ad:ku(c,d_,ad)
for sx in(1,-1): bx((sx*(KA+.0),TH/2,ZD/2),(.10,TH+.06,ZD),'tahta')
bx((0,TH/2,ZD+.09),(2*KA+.56,TH+.08,.20),'kasagri')
for a,b_ in PY:
    for sx in(1,-1):
        xm=sx*(HW_-TH/2);yo=(a+b_)/2;bx((xm+sx*.04,yo,PZ[0]-.04),(TH+.14,b_-a+.20,.08),'kasagri');bx((xm,yo,PZ[1]+.012),(TH,b_-a,.024),'kasagri');[bx((xm,y_,(PZ[0]+PZ[1])/2),(TH,.024,PZ[1]-PZ[0]),'kasagri') for y_ in(a,b_)]
        xc=sx*(HW_-.10);[bx((xc,a+(b_-a)*k/5.,(PZ[0]+PZ[1])/2),(.03,.030 if k in(0,5) else .020,PZ[1]-PZ[0]),'celik') for k in range(6)];[bx((xc,yo,PZ[0]+(PZ[1]-PZ[0])*k/4.),(.03,b_-a,.030 if k in(0,4) else .020),'celik') for k in range(5)]
for a,b_ in PA:
    ym=LN_-TH/2;xo=(a+b_)/2;bx((xo,ym+.04,PAZ[0]-.04),(b_-a+.16,TH+.12,.08),'kasagri');bx((xo,ym,PAZ[1]+.012),(b_-a,TH,.024),'kasagri');[bx((x_,ym,(PAZ[0]+PAZ[1])/2),(.024,TH,PAZ[1]-PAZ[0]),'kasagri') for x_ in(a,b_)];[bx((a+(b_-a)*k/4.,ym+.02,(PAZ[0]+PAZ[1])/2),(.022,.03,PAZ[1]-PAZ[0]),'celik') for k in range(5)];[bx((xo,ym+.02,PAZ[0]+(PAZ[1]-PAZ[0])*k/2.),(b_-a,.03,.022),'celik') for k in range(3)]
# döşeme, giriş betonu
q([(-WI,0,0),(WI,0,0),(WI,LI,0),(-WI,LI,0)],[bol('beton',0,1),bol('beton',0,0),bol('beton',1,0),bol('beton',1,1)])
q([(-3.6,-2.2,-.045),(3.6,-2.2,-.045),(3.3,0,0),(-3.3,0,0)],[bol('beton',.30,1),bol('beton',.30,0),bol('beton',0,0),bol('beton',0,1)]);bx((0,LN_/2,-.10),(2*HW_+.04,LN_+.04,.19),'beton')
# çatı: oluklu galvaniz, dışı resimden; altı ve üstü ayrı yüz
OH=.48;ON=.42;SL=HW_+OH
def cat(sx):
    n=112;zf=lambda x_:ZR+.16-x_*EG;V_=[];y0,y1=-ON,LN_+ON
    for k in range(n):
        a,b_=y0+(y1-y0)*k/n,y0+(y1-y0)*(k+1)/n;da,db=(.012 if k%2 else -.012),(.012 if (k+1)%2 else -.012)
        P=[(sx*SL,a,zf(SL)+da),(sx*SL,b_,zf(SL)+db),(0,b_,zf(0)+db),(0,a,zf(0)+da)];U=[(k/n,1),((k+1)/n,1),((k+1)/n,0),(k/n,0)]
        if sx<0: P=P[::-1];U=U[::-1]
        q(P,[bol('cati',*t) for t in U]);q([(p[0],p[1],p[2]-.012) for p in P[::-1]],[bol('galv',.1+.8*t[0],.1+.8*t[1]) for t in U[::-1]])
for sx in(1,-1): cat(sx)
bx((0,LN_/2,ZR+.185),(.30,LN_+2*ON,.03),'galv')
def kir(P0,P1,w,h,ad='kalas'):                                                # iki nokta arası kiriş
    P0,P1=np.array(P0,float),np.array(P1,float);d=P1-P0;L=np.linalg.norm(d);d/=L;yan_=np.cross(d,(0,0,1) if abs(d[2])<.95 else (0,1,0));yan_/=np.linalg.norm(yan_);us=np.cross(yan_,d);c=[P0+a*yan_*w/2+e_*us*h/2 for a,e_ in((-1,-1),(1,-1),(1,1),(-1,1))];e=[p+d*L for p in c]
    for i_ in range(4): j_=(i_+1)%4;Q=[c[j_],c[i_],e[i_],e[j_]];uv=[bol(ad,*t) for t in((0,1),(0,0),(1,0),(1,1))];q([tuple(p) for p in Q],uv)
    q([tuple(p) for p in c],[bol(ad,.5,.5)]*4);q([tuple(p) for p in e[::-1]],[bol(ad,.5,.5)]*4)
zi=lambda x_:ZR+.06-abs(x_)*EG
for y_ in(1.55,3.55,5.50,7.45,9.45):
    kir((-WI,y_,ZE+.02),(WI,y_,ZE+.02),.07,.17);[kir((sx*(SL-.12),y_,zi(SL-.12)-.02),(0,y_,zi(0)-.02),.07,.15) for sx in(1,-1)];kir((0,y_,ZE+.08),(0,y_,zi(0)-.08),.07,.12)
    for sx in(1,-1): kir((0,y_,ZE+.12),(sx*1.55,y_,zi(1.55)-.10),.06,.11);kir((sx*1.55,y_,ZE+.10),(sx*1.55,y_,zi(1.55)-.10),.06,.10)
for x_ in(.9,1.9,2.9):
    for sx in(1,-1): kir((sx*x_,.02,zi(x_)+.075),(sx*x_,LN_-.02,zi(x_)+.075),.05,.07)
# alın tahtaları, oluk, iniş borusu
for y_ in(-ON,LN_+ON):
    for sx in(1,-1): kir((sx*SL,y_,ZR+.10-SL*EG),(0,y_,ZR+.10),.04,.20,'tahta')
for sx in(1,-1): boru([(sx*(SL+.05),-ON,ZR+.05-SL*EG),(sx*(SL+.05),LN_+ON,ZR+.05-SL*EG)],.062,'galv',10);boru([(sx*(SL+.05),.30,ZR+.02-SL*EG),(sx*(SL+.02),.30,ZE-.30),(sx*(HW_+.08),.30,ZE-.62),(sx*(HW_+.08),.30,1.25 if sx>0 else .25),(sx*(HW_+(.30 if sx>0 else .22)),.30,1.08 if sx>0 else .10)],.045,'galv',10);[bx((sx*(HW_+.05),.30,z_),(.10,.13,.03),'celik') for z_ in(1.6,3.0)]
# kapı kanatları: iki yanda ikişer, dışa katlanmış; resmin kendi kanatları
def kan(o,a,k,ayna_):                                                         # menteşe o, açı a
    w,h=1.28,ZD-.05;c,s_=math.cos(a),math.sin(a);P=lambda x_,y_,z_:(o[0]+x_*c-y_*s_,o[1]+x_*s_+y_*c,z_);U=(0,1) if not ayna_ else (1,0);ad='kanat%d'%k
    q([P(0,-.028,.03),P(w,-.028,.03),P(w,-.028,h),P(0,-.028,h)],[bol(ad,U[0],1),bol(ad,U[1],1),bol(ad,U[1],0),bol(ad,U[0],0)]);q([P(w,.028,.03),P(0,.028,.03),P(0,.028,h),P(w,.028,h)],[bol(ad,U[1],1),bol(ad,U[0],1),bol(ad,U[0],0),bol(ad,U[1],0)])
    for Q in([P(0,.028,.03),P(0,-.028,.03),P(0,-.028,h),P(0,.028,h)],[P(w,-.028,.03),P(w,.028,.03),P(w,.028,h),P(w,-.028,h)],[P(0,-.028,h),P(w,-.028,h),P(w,.028,h),P(0,.028,h)]): q(Q,[bol('tahta',*t) for t in((0,.1),(.05,.1),(.05,.9),(0,.9))])
    for z_ in(.55,1.75,2.95): 
        for yy_ in(-.036,): q([P(.0,yy_,z_-.055),P(.46,yy_,z_-.018),P(.46,yy_,z_+.018),P(.0,yy_,z_+.055)],[bol('paslic',*t) for t in((0,1),(1,1),(1,0),(0,0))])
        boru([P(0,-.02,z_-.09),P(0,-.02,z_+.09)],.018,'paslic',8)
    return P(w,0,0)
for sx in(1,-1):
    a1=math.radians(-90+14) if sx<0 else math.radians(-90-14);p=kan((sx*(KA-.03),-.02),a1,0 if sx<0 else 1,sx>0);a2=math.radians(180+58) if sx<0 else math.radians(-58);kan((p[0]+(-.05 if sx<0 else .05),p[1]),math.radians(180-(-62)) if sx<0 else math.radians(62),1 if sx<0 else 0,sx>0) if 0 else None
    k2=(p[0]-sx*(-.07),p[1]+.02);kan((k2[0],k2[1]),math.radians(90-10) if sx>0 else math.radians(90+10),1 if sx<0 else 0,sx>0)
KATI+=[(KA-.12,KA+.75,-1.35,.25),(-KA-.75,-KA+.12,-1.35,.25)]
# tabela ve lamba
bx((0,-.035,4.40),(3.50,.05,.62),'tahta');res('tabela',[(-1.72,-.064,4.12),(1.72,-.064,4.12),(1.72,-.064,4.68),(-1.72,-.064,4.68)])
boru([(0,0,5.42),(0,-.30,5.56),(0,-.52,5.50),(0,-.58,5.30)],.018,'dolapc',8);tor((0,0,5.42),(0,-1,0),[(0,.06),(.02,.055)],'dolapc',14);tor((0,-.58,5.32),(0,0,-1),[(0,.03),(.05,.05),(.10,.12),(.16,.21),(.19,.24),(.185,.225,'beyaz'),(.12,.13,'beyaz'),(.08,.05,'beyaz')],'dolapc',24);tor((0,-.58,5.22),(0,0,-1),[(0,.02),(.03,.05),(.07,.045),(.095,.02),(.10,.001)],'isik',14);ISK=[(0,-.58,5.05,.55)]
bx((0,LN_+.03,5.05),(.62,.06,.62),'kasagri');[ku((0,LN_+.07,4.80+.062*k),(.52,.03,.045),'kasagri',np.array(((1,0,0),(0,.8,.6),(0,-.6,.8)))) for k in range(9)]
# yağmur fıçısı
def fici(): tor((0,0,0),(0,0,1),[(0,.24),(.02,.25),(.28,.29),(.55,.30),(.82,.28),(1.02,.25),(1.03,.225,'koyu'),(.93,.225,'koyu'),(.93,.001,'koyu')],'varil',26);[tor((0,0,z_),(0,0,1),[(0,r_),(.045,r_+.003)],'paslic',26) for z_,r_ in((.10,.268),(.36,.300),(.66,.302),(.92,.272))]
yer(fici,HW_+.42,.42);KATI.append((HW_+.05,HW_+.75,.05,.78))
# fidanlar: sağ duvar boyunca toprak yatak
bx((HW_+.62,6.3,-.01),(1.05,9.3,.10),'toprak_')
def fidan(h,sd):
    r_=np.random.default_rng(sd);boru([(0,0,0),(.012*r_.normal(),.012*r_.normal(),h*.5),(.02*r_.normal(),.02*r_.normal(),h)],.010,'dalk',6);bx((.05,0,h*.32),(.022,.022,h*.66),'kalas')
    for j in range(int(9+h*8)):
        t_=.28+.72*j/(8+h*8);a=j*2.4+r_.normal(0,.3);l_=h*.30*(1.08-t_*.75);c=np.array((math.cos(a),math.sin(a),0));p0=np.array((0,0,h*t_*.97));p1=p0+c*l_+(0,0,l_*.75);boru([tuple(p0),tuple(p1)],.0045,'dalk',4)
        for k in range(7):
            m_=p0+(p1-p0)*(.30+.72*k/6.);b_=a+(1 if k%2 else -1)*1.0+r_.normal(0,.3);w=np.array((math.cos(b_),math.sin(b_),.35+r_.normal(0,.2)));w/=np.linalg.norm(w);n_=np.cross(w,(0,0,1));n_/=np.linalg.norm(n_);L_=.075+.03*r_.random();Q=[tuple(m_),tuple(m_+w*L_*.5+n_*L_*.27),tuple(m_+w*L_),tuple(m_+w*L_*.5-n_*L_*.27)];uv=[bol('yapr',*t) for t in((0,.5),(.5,1),(1,.5),(.5,0))];q(Q,uv);q(Q[::-1],uv[::-1])
for k,(y_,h_) in enumerate(((2.3,1.05),(4.6,1.55),(6.45,1.10),(8.05,.95),(9.95,1.60))): yer(lambda:fidan(h_,k),HW_+.62,y_,.04)
KATI.append((HW_,HW_+.95,1.7,10.9))
# ================================================= İÇERİSİ
def avize(x_,y_,z_=3.45): boru([(x_,y_,ZE+.05),(x_,y_,z_+.16)],.008,'siyah',5);tor((x_,y_,z_+.17),(0,0,-1),[(0,.03),(.05,.05),(.09,.13),(.15,.22),(.17,.235),(.165,.22,'beyaz'),(.10,.12,'beyaz'),(.07,.045,'beyaz')],'yesilcam',24);tor((x_,y_,z_+.09),(0,0,-1),[(0,.02),(.03,.048),(.07,.045),(.10,.02),(.105,.001)],'isik',14);ISK.append((x_,y_,z_-.06,1.))
for x_ in(1.85,-1.85): avize(x_,3.0);avize(x_,7.6)
def tez():                                                                    # tezgâh: yerel arkası x=0, öne +X, boyu Y
    bx((.38,0,.90),(.78,2.7,.075),'tezgah');bx((.38,0,.26),(.70,2.5,.045),'tezgah');[bx((sx,sy,.43),(.10,.10,.87),'kalas') for sx in(.08,.68) for sy in(-1.24,0,1.24)];[bx((.68,sy*.62,.80),(.05,1.15,.12),'kalas') for sy in(1,-1)]
    for y_,c in((-.95,'krem'),(-.70,'sarib'),(-.45,'grib')): kova(.40,y_,.9375,c)
    bx((.34,-.02,.99),(.26,.44,.10),'kirmizi');bx((.34,-.02,1.05),(.27,.45,.02),'kirmizi');boru([(.34,-.12,1.06),(.34,-.12,1.10),(.34,.08,1.10),(.34,.08,1.06)],.008,'krom',5)
    bx((.60,.95,.98),(.16,.24,.085),'dolapc');bx((.60,.95,1.05),(.10,.30,.06),'dolapc');bx((.70,.95,1.045),(.05,.24,.075),'celik');boru([(.66,.95,1.0),(.86,.95,.99)],.014,'krom',8);boru([(.86,.85,.99),(.86,1.05,.99)],.008,'krom',6)
    firca_(.52,.32,.945,.5);firca_(.60,.46,.945,.9);tabanca(.30,.62,.945)
    [kova(.36,y_,.283,c,False) for y_,c in((-1.0,'krem'),(-.72,'grib'))];bx((.36,.10,.40),(.42,.60,.22),'kalas');bx((.36,.85,.36),(.40,.46,.15),'dolapc')
def kova(x_,y_,z_,c,acik=True):
    tor((x_,y_,z_),(0,0,1),[(0,.082),(.004,.085),(.185,.085),(.19,.090),(.196,.088),(.196,.078)]+([(.165,.077,c),(.165,.001,c)] if acik else [(.194,.001)]),'teneke',22);boru([(x_-.088,y_,z_+.15),(x_-.07,y_+.05,z_+.09),(x_,y_+.092,z_+.055),(x_+.07,y_+.05,z_+.09),(x_+.088,y_,z_+.15)],.0028,'celik',4)
    if acik: [bx((x_+.0862*math.cos(a),y_+.0862*math.sin(a),z_+.185-l_/2),(.004+.010*abs(math.sin(a)),.004+.010*abs(math.cos(a)),l_),c) for a,l_ in((.3,.09),(.8,.05),(1.7,.12),(2.6,.06),(4.0,.10),(5.2,.07))]
def firca_(x_,y_,z_,a): yer(lambda:(bx((0,0,.012),(.13,.026,.016),'kalas'),bx((.09,0,.012),(.055,.062,.020),'krom'),bx((.145,0,.012),(.060,.058,.014),'hasr')),x_,y_,z_,a)
def tabanca(x_,y_,z_): yer(lambda:(boru([(0,0,.05),(.17,0,.05)],.019,'krom',12),tor((.17,0,.05),(1,0,0),[(0,.024),(.02,.026),(.035,.016),(.04,.006)],'krom',14),boru([(.03,0,.045),(-.03,.11,.018)],.015,'krom',10),boru([(.10,0,.05),(.11,.05,.035),(.06,.085,.025)],.005,'celik',6),tor((.10,0,.045),(0,-1,0),[(0,.012),(.03,.014),(.035,.045),(.13,.045),(.135,.02)],'galv',16),boru([(-.03,.11,.018),(-.10,.20,.010),(-.06,.34,.010),(-.20,.46,.010)],.008,'kirmizi',6)),x_,y_,z_,.3)
yer(tez,-WI,2.95);KATI.append((-WI,-WI+.80,1.55,4.35))
# takım dolabı, lastik rafı, el aletleri
def tkd(): bx((.28,0,.50),(.50,.72,.88),'dolapc');[bx((.535,0,.16+.145*k),(.02,.66,.128),'dolapc') for k in range(6)];[boru([(.555,-.20,.18+.145*k),(.565,0,.18+.145*k),(.555,.20,.18+.145*k)],.007,'krom',5) for k in range(6)];bx((.25,0,1.17),(.42,.66,.42),'dolapc');[bx((.465,0,1.03+.10*k),(.015,.60,.085),'dolapc') for k in range(3)];[boru([(.48,-.16,1.04+.10*k),(.48,.16,1.04+.10*k)],.006,'krom',5) for k in range(3)];[tor((sx,sy,0),(0,0,1),[(0,.03),(.06,.03)],'siyah',10) for sx in(.10,.46) for sy in(-.28,.28)]
yer(tkd,-WI,4.95);KATI.append((-WI,-WI+.60,4.55,5.35))
def lastik(x_,y_,z_,eks=(0,1,0)): tor((x_,y_,z_),eks,[(0,.29),(.02,.33),(.02,.40),(.0,.46),(.04,.50),(.20,.50),(.24,.46),(.22,.40),(.22,.33),(.24,.29)],'lastikc',30);tor((x_,y_,z_),eks,[(.03,.292),(.05,.27),(.09,.25),(.10,.17),(.07,.12),(.07,.055),(.02,.05),(.015,.002)],'jantc',26)
bx((-WI+.28,6.05,2.55),(.56,1.35,.05),'dolapc');[kir((-WI,y_,2.18),(-WI+.50,y_,2.53),.04,.04,'dolapc') for y_ in(5.5,6.6)];[lastik(-WI+.36,5.50+.29*k,3.09) for k in range(4)] if 0 else [lastik(-WI+.52,5.72+.29*k,3.07,(0,-1,0)) for k in range(4)]
bx((-WI+.02,4.55,1.62),(.03,.80,.10),'kalas') if 0 else None
# hortum askısı: karşı duvar (x=+WI) pencerelerin arasında; altında kriko
bx((WI-.02,5.45,2.30),(.04,1.90,.14),'kalas')
def halka(y_,r_,n,ad,z0_=2.24):
    for k in range(n): a=.012*k;boru([(WI-.07-.018*k,y_+(r_-a*.4)*.62*math.sin(t_)+.01*math.sin(k*2.1),z0_-r_+(r_-a*.4)*math.cos(t_)) for t_ in np.linspace(0,2*math.pi,25)],.014,ad,7)
halka(4.75,.26,3,'kirmizi');halka(5.45,.40,5,'hor');halka(6.13,.38,5,'hor');[boru([(WI-.02,y_,2.30),(WI-.16,y_,2.28),(WI-.18,y_,2.34)],.010,'celik',6) for y_ in(4.75,5.45,6.13)]
def kriko(): bx((0,0,.10),(.30,.90,.09),'dolapc');[tor((sx*.17,sy*.34,.075),(1 if sx>0 else -1,0,0),[(0,.07),(.04,.07),(.042,.02)],'siyah',14) for sx in(1,-1) for sy in(1,-1)];kir((0,.30,.14),(0,-.30,.26),.08,.06,'dolapc');tor((0,-.33,.27),(0,0,1),[(0,.05),(.03,.06),(.035,.02)],'celik',14);boru([(0,.36,.16),(0,.62,.75),(0,.70,1.10)],.014,'celik',8);boru([(-.10,.70,1.10),(.10,.70,1.10)],.014,'siyah',8)
yer(kriko,WI-.45,5.25,0,.12);KATI.append((WI-.70,WI,4.70,6.20))
# kompresör, raf ve saksılar
def kompr(): tor((0,-.52,.36),(0,1,0),[(0,.03),(.02,.14),(.06,.19),(.98,.19),(1.02,.14),(1.04,.03)],'komp',26);bx((0,0,.57),(.30,.86,.03),'dolapc');tor((0,-.26,.585),(0,0,1),[(0,.10),(.07,.10),(.08,.075)]+[(.09+.022*k+(.010 if k%2 else 0),.095 if k%2 else .070) for k in range(9)]+[(.30,.05),(.305,.001)],'dolapc',18);tor((0,.10,.72),(0,1,0),[(0,.04),(.01,.11),(.26,.11),(.28,.05),(.281,.001)],'grib',20);tor((-.13,-.26,.72),(-1,0,0),[(0,.17),(.03,.17),(.031,.12),(.032,.02)],'siyah',24);[tor((sx,.36,.09),(1 if sx>0 else -1,0,0),[(0,.09),(.05,.09),(.052,.03)],'siyah',16) for sx in(.17,-.17)];[boru([(sx*.13,-.40,.22),(sx*.15,-.42,.0)],.014,'dolapc',6) for sx in(1,-1)];tor((.12,.52,.62),(1,0,0),[(0,.035),(.02,.037),(.022,.032,'beyaz'),(.0225,.001,'beyaz')],'pirinc',14)
yer(kompr,WI-.42,7.75);KATI.append((WI-.80,WI,7.10,8.40))
def saksi(x_,y_,z_,h_,sd,ad='teneke'): tor((x_,y_,z_),(0,0,1),[(0,.055),(.13,.068),(.135,.060),(.12,.058,'toprak_'),(.12,.001,'toprak_')],ad,16);yer(lambda:fidan(h_,sd),x_,y_,z_+.11)
def raf():
    [bx((sx,sy,.85),(.035,.035,1.70),'dolapc') for sx in(.03,.42) for sy in(-.62,.62)];[bx((.225,0,z_),(.44,1.28,.03),'dolapc') for z_ in(.18,.62,1.10,1.62)]
    [kova(.22,y_,.195,'grib',False) for y_ in(-.42,-.18)];[tor((.22,y_,.635),(0,0,1),[(0,.10),(.17,.12),(.18,.125),(.175,.11,'koyu'),(.03,.095,'koyu'),(.03,.001,'koyu')],a_,18) for y_,a_ in((-.40,'paslic'),(.38,'galv'))];bx((.22,0,.72),(.26,.30,.18),'kalas');bx((.22,.34,.26),(.28,.34,.14),'kalas')
    [saksi(.22,y_,1.115,h_,sd,a_) for y_,h_,sd,a_ in((-.45,.26,11,'teneke'),(-.18,.32,12,'paslic'),(.10,.22,13,'teneke'),(.40,.30,14,'galv'))];[kova(.22,y_,1.635,'krem',False) for y_ in(-.35,-.10)];saksi(.22,.36,1.635,.36,15,'paslic')
yer(raf,WI,9.85,0,math.pi);KATI.append((WI-.48,WI,9.15,10.55))
# sahibinin köşesi: arka sağ (x<0 yanında, arka duvar)
def masa(): bx((0,0,.74),(1.05,.62,.035),'tezgah');bx((0,-.02,.67),(.95,.52,.10),'kalas');[bx((sx*.45,sy*.25,.36),(.055,.055,.72),'kalas') for sx in(1,-1) for sy in(1,-1)]
def isk():
    ku((0,0,.45),(.42,.40,.035),'mese');[boru([(sx*.17,sy*.16,.44),(sx*.20,sy*.19,0)],.016,'mese',8) for sx in(1,-1) for sy in(1,-1)];[boru([(sx*.18,.18,.45),(sx*.19,.25,.98)],.015,'mese',8) for sx in(1,-1)];ku((0,.245,.93),(.42,.025,.10),'mese');[boru([(k*.075,.19,.46),(k*.075,.243,.90)],.008,'mese',6) for k in(-1.6,-.55,.55,1.6)];[boru([(-.19,s_*.17,.20),(.19,s_*.17,.20)],.010,'mese',6) for s_ in(1,-1)]
MXx,MYy=-2.25,LI-.36;yer(masa,MXx,MYy);yer(isk,MXx+.10,MYy-.68,0,math.pi-.35)
tor((MXx-.36,MYy+.08,.758),(0,0,1),[(0,.085),(.02,.08),(.03,.02)],'yesilcam',20);boru([(MXx-.36,MYy+.08,.78),(MXx-.38,MYy+.10,1.02),(MXx-.30,MYy+.02,1.20),(MXx-.20,MYy-.06,1.17)],.009,'pirinc',8);tor((MXx-.19,MYy-.07,1.19),(.25,-.25,-.93),[(0,.03),(.04,.05),(.10,.10),(.105,.09,'beyaz'),(.05,.04,'beyaz')],'yesilcam',20);tor((MXx-.175,MYy-.085,1.14),(.25,-.25,-.93),[(0,.02),(.03,.03),(.045,.001)],'isik',10);ISK.append((MXx-.10,MYy-.14,1.04,.30))
tor((MXx+.32,MYy+.10,.758),(0,0,1),[(0,.075),(.03,.078),(.17,.060),(.18,.063),(.20,.045),(.215,.012),(.23,.014),(.235,.001)],'galv',20);boru([(MXx+.38,MYy+.10,.92),(MXx+.46,MYy+.10,.90),(MXx+.46,MYy+.10,.80),(MXx+.39,MYy+.10,.79)],.008,'siyah',6);boru([(MXx+.26,MYy+.10,.84),(MXx+.20,MYy+.10,.90),(MXx+.18,MYy+.10,.94)],.010,'galv',7)
tor((MXx+.08,MYy-.10,.758),(0,0,1),[(0,.034),(.075,.040),(.076,.036),(.055,.035,'koyu'),(.055,.001,'koyu')],'beyaz',16);boru([(MXx-.08,MYy-.16,.762),(MXx+.0,MYy-.20,.762)],.0035,'siyah',6)      # fincan; tek başına bir kalem
bx((MXx+.10,LI-.02,1.86),(1.0,.035,.11),'kalas')
[boru([(MXx+x_,LI-.03,1.86),(MXx+x_,LI-.10,1.85),(MXx+x_,LI-.11,1.90)],.008,'celik',6) for x_ in(-.28,.10,.48)]
i0=s.index("def ceket(x,y,z,ad)");i1=s.index("\ndef ",i0+5);
def ceketim(x_,y_):                                                           # askıda solmuş iş ceketi: omuzdan aşağı katlı kumaş
    n=16
    for i_ in range(n):
        for k in range(9):
            f=lambda a,z:(x_+(.13+.10*min(1,z*3.2)+.02*z)*math.sin(a),y_-.04-(.05+.05*min(1,z*2.5))*(1+math.cos(a))*.5-.014*math.sin(a*7+z*3)*min(1,z*2),1.86-.05-z)
            a0,a1=[math.pi*2*(i_+t)/n for t in(0,1)];z0,z1=[.78*(k+t)/9 for t in(0,1)];q([f(a0,z1),f(a1,z1),f(a1,z0),f(a0,z0)][::-1],[bol('kot',*t) for t in((i_/n,1-(k)/9),((i_+1)/n,1-k/9),((i_+1)/n,1-(k+1)/9),(i_/n,1-(k+1)/9))])
    for sx in(1,-1): boru([(x_+sx*.17,y_-.06,1.76),(x_+sx*.25,y_-.09,1.50),(x_+sx*.255,y_-.10,1.18)],.050,'kot',10)
ceketim(MXx+.48,LI-.03);tor((MXx-.28,LI-.13,1.86),(0,-.55,.83),[(-.02,.145),(-.012,.150),(0,.095),(.07,.088),(.10,.06),(.105,.001)],'hasr',22)
# sulama kabı, çöp kovası, yerde fidanlar
def sula(): tor((0,0,0),(0,0,1),[(0,.12),(.02,.125),(.25,.115),(.26,.118),(.255,.10,'koyu'),(.10,.10,'koyu'),(.10,.001,'koyu')],'galv',20);boru([(.11,0,.08),(.24,0,.20),(.36,0,.33)],.016,'galv',8);tor((.36,0,.33),(.7,0,.7),[(0,.018),(.04,.05),(.045,.001)],'galv',14);boru([(-.10,0,.24),(-.16,0,.32),(-.06,0,.40),(.08,0,.30)],.010,'galv',7)
yer(sula,-1.35,LI-.30,0,.6);[saksi(-1.0+.24*k,LI-.22,0,.30+.05*(k%2),20+k,'paslic' if k%2 else 'teneke') for k in range(4)]
KATI.append((-WI,-1.0,LI-1.0,LI));KATI.append((-1.1,.05,LI-.40,LI))
tor((2.55,1.0,0),(0,0,1),[(0,.15),(.02,.155),(.34,.19),(.345,.18),(.05,.15,'koyu'),(.05,.001,'koyu')],'galv',20);boru([(2.62,1.0,.06),(2.40,.92,.95)],.015,'mese',7);KATI.append((2.3,WI,.75,1.25))
# elektrik borusu, anahtar, priz
boru([(-WI+.02,1.0,ZE),(-WI+.02,1.0,1.45)],.012,'dolapc',6);bx((-WI+.04,1.0,1.38),(.07,.11,.16),'dolapc');bx((-WI+.085,1.0,1.38),(.025,.03,.05),'siyah');boru([(WI-.02,8.75,ZE),(WI-.02,8.75,1.15)],.012,'dolapc',6);bx((WI-.04,8.75,1.10),(.07,.10,.14),'dolapc')
print('köşe',len(V),'üçgen',sum(len(f)-2 for f in F));json.dump([[round(v,3) for v in k] for k in KATI],open('/home/claude/aether9/Kaynak_Varliklar/Paket/MayGaraj/kati.json','w'));k1=k0[k0.index("me=bpy.data.meshes.new('AO')"):];exec(k1[:k1.index("json.dump")].replace("SM_AO_Oda","SM_MG_Oda").replace("M_AO_Esya","M_MG_Esya").replace("/tmp/t/ao.blend","/tmp/t/mg.blend"))
json.dump(ISK,open('/tmp/t/mg_isik.json','w'))
