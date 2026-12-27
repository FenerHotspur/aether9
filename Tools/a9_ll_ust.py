# COUNTDOWN DINER'IN İÇİ, ikinci sürüm (sahip, 27 Aralık 2026 20:12: "içi hiç next gen görünmüyor"). a9_fl_lokanta_ic.py çağırır. Hedef görüntü: sahibin resmi florida70/asil/05_lokanta_ic.jpg.
# Doku 4096 x 4096: üst yarı eski kareler, alt yarı yeni büyük yüzeyler. T_LL_Kabart.png: R,G yüzeyin eğimi (sağa, aşağı), B pürüz çarpanı (0,5 = 1).
KBN=np.full((4096,4096,3),128,'uint8');WS=1016
def eg(x,y,h_mm,mm,pz=None):      # yükseklik (mm) -> eğim; mm: bir dokucuğun boyu
    hh,ww=h_mm.shape;gx=np.gradient(h_mm,axis=1)/mm;gy=np.gradient(h_mm,axis=0)/mm;n=1/np.sqrt(1+gx*gx+gy*gy);KBN[y:y+hh,x:x+ww,0]=np.clip(128-127*gx*n,0,255);KBN[y:y+hh,x:x+ww,1]=np.clip(128-127*gy*n,0,255);KBN[y:y+hh,x:x+ww,2]=128 if pz is None else np.clip(128*pz,20,255)
def yeni(ad,i,j,t,p,h_mm,boy,pz=None): x,y=2+1024*i,2050+1024*j;yuzey(ad,x,y,WS,WS,t,p);eg(x,y,h_mm,boy*1000/WS,pz)
rgy=np.random.default_rng(12);nn=lambda s:ncd(WS,WS,s);duz=lambda c:np.float32(c[::-1])[None,None]*np.ones((WS,WS,1),'f');sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def cizik(n,boy,yon=None,kal=1):      # ince çizikler, 0-1
    m=np.zeros((WS,WS),'f')
    for _ in range(n): a=rgy.uniform(0,6.28) if yon is None else rgy.normal(yon,.25);l=rgy.uniform(.2,1)*boy;x,y=rgy.uniform(0,WS,2);cv2.line(m,(int(x),int(y)),(int(x+l*math.cos(a)),int(y+l*math.sin(a))),float(rgy.uniform(.3,1)),kal,cv2.LINE_AA)
    return m
# eski karelerin hafif kabartısı: renginin ince ayrıntısından
g_=cv2.cvtColor(A[:2048,:,:3],cv2.COLOR_BGR2GRAY).astype('f');g_=np.clip(g_-cv2.GaussianBlur(g_,(0,0),3.),-24,24)/255*.18;eg(0,0,cv2.GaussianBlur(g_,(0,0),.7),.5)
# Sahibin beş yüzey resmi (27 Aralık 20:16): Kaynak_Varliklar/Florida/Lokanta/sahip/. Resme işlenmiş ışık (geniş gölge) bölünerek çıkarılır; ışığı oyunun kendisi verir.
SH=lambda ad:cv2.imread(K+'sahip/'+ad+'.jpg').astype('f');kck=lambda r,w,h:cv2.resize(r,(w,h),interpolation=cv2.INTER_AREA)
def ayr(r,s1=.7,s2=7.): g=cv2.cvtColor(r.clip(0,255).astype('uint8'),cv2.COLOR_BGR2GRAY).astype('f')/255;return cv2.GaussianBlur(g,(0,0),s1)-cv2.GaussianBlur(g,(0,0),s2)
# 1. zemin (01): 4 x 4 karo; her karo kendi eğiminde durur, yansıma karodan karoya kırılır
z_=kck(SH('01_diner_floor_black_cream_4x4'),WS,WS);yk,xk=np.mgrid[0:254,0:254].astype('f');ke=np.minimum(np.minimum(xk,253-xk),np.minimum(yk,253-yk));h_=ayr(z_,.6,5.)*.35
for j in range(4):
    for i in range(4): h_[j*254:j*254+254,i*254:i*254+254]=h_[j*254:j*254+254,i*254:i*254+254]*sm(2,8,ke)+(xk-127)*1.18*rgy.normal()*.003+(yk-127)*1.18*rgy.normal()*.003-.8*(1-sm(1.5,5,ke));z_[j*254:j*254+254,i*254:i*254+254]*=1+.035*rgy.normal()
cz=cizik(320,150);ku_=np.clip(.5+.5*nn(110),0,1)[...,None];z_=z_*(.93+.02*nn(40)[...,None])*(1-.10*ku_)+np.float32((92,104,112))*.07*ku_
yeni('karo',0,0,z_+cz[...,None]*7,76,h_-.03*cz+.02*nn(26),1.2,1+.25*nn(60)+.5*cz)
# 2. kırmızı suni deri: ince tane, oturulan yerde kırışık
kv=np.zeros((WS,WS),'f')
for _ in range(46):
    x,y=rgy.uniform(0,WS,2);a=rgy.uniform(-.5,.5)+(1.57 if rgy.random()<.35 else 0);P=[]
    for _k in range(int(rgy.integers(8,26))): P.append((x,y));a+=rgy.normal(0,.16);x+=9*math.cos(a);y+=9*math.sin(a)
    cv2.polylines(kv,[np.int32(P)],False,float(rgy.uniform(.3,1)),2,cv2.LINE_AA)
kv=cv2.GaussianBlur(kv,(0,0),1.6);v_=kck(SH('02_red_diner_booth_vinyl'),WS,WS);yy_,xx_=np.mgrid[0:WS,0:WS].astype('f');P_=WS/12;k_=np.minimum(xx_%P_,P_-xx_%P_)/(P_/2)
gn=cv2.GaussianBlur(v_.mean(2),(0,0),sigmaX=9,sigmaY=40);dz=v_*(np.median(gn)/gn)[...,None]**.75;duzr=dz.mean((0,1));dz=duzr+(dz-duzr)*.9;dz*=(.55+.45*sm(0,.16,k_))[...,None]*np.float32((.62,.66,.95))      # beyazımsı parıltısı alınır, dikiş dibi koyulaşır
yeni('deri',1,0,dz,92,7.*np.sqrt(np.clip(1-(1-k_)**2,0,1))+ayr(v_,.7,6.)*1.1,1.0,1+.12*nn(40))
ta=np.clip(1-np.abs(ncd(508,508,3.2))/1.6,0,1)**2*.05;kv=kv[:508,:508];t_=duzr*np.float32((.62,.66,.95))*(1+.05*ncd(508,508,50)-.25*kv)[...,None];yuzey('deri_duz',514,446,508,508,t_,92);eg(514,446,-ta-.5*kv+.10*ncd(508,508,30),.5*1000/508,1+.14*ncd(508,508,30)+.5*kv)      # tabure: dikişsiz aynı deri
# 3. benekli gri formika (resimdeki tezgâh): düz ve cilalı, bardak izi, bıçak çiziği
r_=SH('03_laminate_countertop_pale_grey');n_=r_.shape[0];mv=(r_[...,0]-r_[...,2])>40;r_[mv]=r_.mean((0,1));r_*=(r_.mean()/cv2.GaussianBlur(r_.mean(2),(0,0),n_/14))[...,None]      # iki resim boyu 1 m; bardak izi yalnız bir çeyrekte, ötekiler resmin izsiz köşesinden
iz1=kck(r_,508,508);y0,x0=int(n_*.44),int(n_*.36);k9=r_[y0:y0+n_//2,x0:x0+n_//2];k9=kck(k9,254,254);du9=np.hstack([k9,k9[:,::-1]]);du9=np.vstack([du9,du9[::-1]]);fo=np.vstack([np.hstack([iz1,du9[::-1]]),np.hstack([du9,du9[:,::-1]])])
cz=cizik(240,120);yeni('tezgah',2,0,fo*.86*(1+.02*nn(80)+.03*cz)[...,None],72,.012*nn(5)+.05*nn(60)-.02*cz,1.0,1+.2*nn(50)+.5*cz)
# 4. kapitone çelik: 12 cm'lik baklava, kabarık; dikişinde kir
yy_,xx_=np.mgrid[0:WS,0:WS].astype('f');Q_=WS/6;u_=(xx_+yy_)%Q_;v_=(xx_-yy_)%Q_;d_=np.minimum(np.minimum(u_,Q_-u_),np.minimum(v_,Q_-v_))/(Q_/2);fr=cv2.GaussianBlur(rgy.normal(0,1,(WS,WS)).astype('f'),(0,0),sigmaX=60,sigmaY=.8);fr/=fr.std()
c_=kck(SH('05_brushed_stainless_steel_diamond'),WS,WS);c_*=(c_.mean()/cv2.GaussianBlur(c_.mean(2),(0,0),70))[...,None];Q_=WS/8;u_=(xx_+yy_)%Q_;v_=(xx_-yy_)%Q_;d_=np.minimum(np.minimum(u_,Q_-u_),np.minimum(v_,Q_-v_))/(Q_/2);or_=c_.mean((0,1));dk=sm(.30,.16,d_)[...,None];c_=(or_+(c_-or_)*(1-.72*dk))*(.70+.30*sm(0,.07,d_))[...,None]
yeni('lambri',3,0,c_*1.10,64,2.6*sm(0,.24,d_)+.5*d_+.08*nn(30)+.0016*fr,.86,1.05+.2*nn(60)+.5*(1-sm(0,.12,d_)))
# nane yeşili sırlı fayans (04): yarısı, 10 x 5 karo
c_=SH('04_mint_green_glazed_wall_tiles');n_=c_.shape[0];c_=kck(c_[:n_//2],1016,508);yf,xf=np.mgrid[0:508,0:1016].astype('f');T9=101.6;xg,yg=xf%T9,yf%T9;ke=np.minimum(np.minimum(xg,T9-xg),np.minimum(yg,T9-yg));hf=np.zeros((508,1016),'f')
for j in range(5):
    for i in range(10): m9=(xf//T9==i)&(yf//T9==j);hf[m9]=((xg-50)*rgy.normal()*.004+(yg-50)*rgy.normal()*.004)[m9]
yuzey('cini',2560,1536,1016,508,c_*np.float32((.84,.84,.82)),50);eg(2560,1536,hf+1.6*sm(2.2,9.,ke)+.05*ncd(508,1016,14),1.08*1000/1016,1+1.6*(1-sm(2,4,ke))+.2*ncd(508,1016,40))
# 5. duvar: adaçayı yağlıboya, rulo izi, birkaç akma, altta el ve süpürge izi
ru=.045*nn(2.6)+.05*nn(6.);ak=np.zeros((WS,WS),'f')
for _ in range(9): x,y=rgy.uniform(0,WS,2);cv2.line(ak,(int(x),int(y)),(int(x+2),int(y+rgy.uniform(10,40))),1.,3,cv2.LINE_AA)
al=sm(.62,1.,yy_/WS);sv_=duz((156,174,150))*(1+.022*nn(110)+.012*nn(9)-.05*al*np.clip(.7+.5*nn(24),0,1.6)-.03*sm(.10,0.,yy_/WS))[...,None];hs_=ru*3.+.5*cv2.GaussianBlur(ak,(0,0),1.4)+.8*nn(150);yuzey('siva',2,446,508,508,kck(sv_,508,508),112);eg(2,446,kck(hs_,508,508),2700/508,1+.14*ncd(508,508,35))
# 6. tavan: 30 cm'lik delikli karo, floresan ve sigara sarısı
r_=SH('06_acoustic_ceiling_tiles');r_=np.roll(r_,(-int(r_.shape[0]*.125),-int(r_.shape[1]*.125)),(0,1));r_=kck(r_,WS,WS);xg,yg=xx_%254,yy_%254;ke=np.minimum(np.minimum(xg,253-xg),np.minimum(yg,253-yg));yeni('tavan',1,1,r_*np.float32((.80,.86,.88)),225,ayr(r_,.6,5.)*7.-1.6*(1-sm(1,5,ke)),1.2)
# 7. fırçalı çelik: yatay fırça, parmak izi, küçük eziklik
par=np.zeros((WS,WS),'f')
for _ in range(26): cv2.ellipse(par,tuple(int(v) for v in rgy.integers(0,WS,2)),(int(rgy.integers(14,40)),int(rgy.integers(10,26))),float(rgy.uniform(0,180)),0,360,float(rgy.uniform(.2,.8)),-1,cv2.LINE_AA)
par=cv2.GaussianBlur(par,(0,0),6);cz=cizik(160,160,0.);yeni('celik',2,1,duz((188,187,182))*(1+.018*fr+.02*nn(90)-.07*par+.06*cz)[...,None],62,.0012*fr+.05*nn(70)+.02*nn(22)-.02*cz,.5,1+.10*fr+.5*par+.15*nn(50))
# 8. dört küçük yüzey: krom, emaye, ızgara demiri, turta kabuğu
def kucuk(ad,i,j,c,p,h_mm,boy,oy=None): x,y=3074+508*i,3074+508*j;s=506;t_=np.float32(c[::-1])[None,None]*np.ones((s,s,1),'f')*(1+(.02*ncd(s,s,40) if oy is None else oy))[...,None];yuzey(ad,x,y,s,s,t_,p);eg(x,y,h_mm,boy*1000/s,1+.12*ncd(s,s,30))
ns=lambda s:ncd(506,506,s);kucuk('krom',0,0,(212,212,210),59,.012*ns(40),.3);kucuk('emaye',1,0,(222,218,204),84,.02*ns(20),.5);kucuk('demir',0,1,(34,32,30),120,.12*ns(2)+.2*ns(9),.5,.18*ns(8));kucuk('hamur',1,1,(190,132,66),168,.7*ns(4)+1.2*ns(13),.25,.22*ns(14)+.10*ns(3))
# cam: metal değil, koyu ve parlak
for ad,c in(('cam',(96,110,108)),): x,y,w,h=Y[ad];A[y:y+h,x:x+w,:3]=c[::-1];A[y:y+h,x:x+w,3]=50
for ad in('beyaz',): x,y,w,h=Y[ad];A[y:y+h,x:x+w,3]=84
ES9=open('/home/claude/aether9/Tools/a9_ll_esya.py',encoding='utf-8').read();exec(ES9[ES9.index('#RESIM'):ES9.index('#BICIM')])
cv2.imwrite(K+'T_LL_Esya.png',A,[cv2.IMWRITE_PNG_COMPRESSION,4]);cv2.imwrite(K+'T_LL_Kabart.png',KBN[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,4])
def bol(ad,a,b,k=2): x,y,w,h=Y.get(ad) or Y['koyu'];return((x+k+min(max(a,0),1)*(w-2*k))/4096,(y+k+min(max(b,0),1)*(h-2*k))/4096)
# ================ biçimler
PAH=.006
def ku(c,s,ad,D=None):      # kutu; köşeleri pahlı, kenar ışığı tutar
    c=np.array(c,float);s=np.array(s,float)/2;D=np.eye(3) if D is None else D;p=min(PAH,.5*float(s.min()));ol=.5
    if s.min()<.007 or ad in('isik','amber'): p=0.
    pt=lambda v:c+D@np.array(v)
    for ax in range(3):
        i,j=(ax+1)%3,(ax+2)%3
        for sg in(1,-1):
            P=[]
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): v=np.zeros(3);v[ax]=sg*s[ax];v[i]=a*(s[i]-p);v[j]=b*(s[j]-p);P.append(pt(v))
            uv=[bol(ad,*t_) for t_ in((0,0),(min(2*s[i]/ol,1),0),(min(2*s[i]/ol,1),min(2*s[j]/ol,1)),(0,min(2*s[j]/ol,1)))];q(P if sg>0 else P[::-1],uv if sg>0 else uv[::-1])
    if not p: return
    for ax in range(3):      # ax boyunca uzanan 4 kenar
        i,j=(ax+1)%3,(ax+2)%3;uz=min(2*s[ax]/ol,1)
        for a in(1,-1):
            for b in(1,-1):
                P=[]
                for w_,k_ in((-1,0),(1,0),(1,1),(-1,1)): v=np.zeros(3);v[ax]=w_*(s[ax]-p);v[i]=a*(s[i]-(p if k_ else 0));v[j]=b*(s[j]-(0 if k_ else p));P.append(pt(v))
                uv=[bol(ad,*t_) for t_ in((0,.5),(uz,.5),(uz,.512),(0,.512))];n_=np.cross(np.subtract(P[1],P[0]),np.subtract(P[3],P[0]));o_=np.mean(P,0)-c;ok=n_@o_>0;q(P if ok else P[::-1],uv if ok else uv[::-1])
    for a in(1,-1):
        for b in(1,-1):
            for d in(1,-1): P=[pt((a*s[0],b*(s[1]-p),d*(s[2]-p))),pt((a*(s[0]-p),b*s[1],d*(s[2]-p))),pt((a*(s[0]-p),b*(s[1]-p),d*s[2]))];q(P if a*b*d>0 else P[::-1],[bol(ad,.5,.5)]*3)
def yas(c,s,r,ad,m=2,kab=(0,0,0),o=3,du=1.0,ot=0.):      # yastık: köşesi yuvarlak, yüzü kabarık (kab: her eksende kaç metre), doku gerçek ölçüsünde
    c=np.array(c,float);s=np.array(s,float)/2;ko=s-r;g=[-1+k_/m for k_ in range(m)]+[0.]
    G=[(a,-1.) for a in g]+[(0.,-1+2*(k_+1)/(o+1)) for k_ in range(o)]+[(-a,1.) for a in g[::-1]]
    for ax in range(3):
        i,j=(ax+1)%3,(ax+2)%3
        for sg in(1,-1):
            M_={}
            for a,(ga,ca) in enumerate(G):
                for b,(gb,cb) in enumerate(G):
                    d=np.zeros(3);d[ax]=sg;d[i]=math.tan(ga*math.pi/4);d[j]=math.tan(gb*math.pi/4);d/=np.linalg.norm(d);v=d*r;v[ax]+=sg*(ko[ax]+kab[ax]*(1-ca*ca)*(1-cb*cb));v[i]+=ca*ko[i];v[j]+=cb*ko[j];e0,e1=((1,2),(0,2),(1,0))[ax];M_[a,b]=(c+v,(ot+(v[e0]+s[e0])/du,1-ot-(v[e1]+s[e1])/du))
            for a in range(len(G)-1):
                for b in range(len(G)-1): L_=[M_[a,b],M_[a+1,b],M_[a+1,b+1],M_[a,b+1]];L_=L_ if sg>0 else L_[::-1];q([l[0] for l in L_],[bol(ad,*l[1]) for l in L_])
def tabla(cx,cy,z,w,d,h,r,ad,kenar='krom',du=1.0,n=6):      # yuvarlak köşeli masa üstü, yivli metal kenar
    P=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k_ in range(n+1): a=math.radians(a0+90*k_/n);P.append((sx*(w/2-r)+r*math.cos(a),sy*(d/2-r)+r*math.sin(a),math.cos(a),math.sin(a)))
    q([(cx+p[0],cy+p[1],z) for p in P],[bol(ad,(p[0]+w/2)/du,(p[1]+d/2)/du) for p in P]);q([(cx+p[0],cy+p[1],z-h) for p in P[::-1]],[bol('gri',.5,.5)]*len(P))
    Y_=[(0,0),(.001,.004),(-.004,.006),(-.006,.003),(-.010,.006),(-.015,.006),(-.017,.003),(-.021,.006),(-.026,.006),(-.028,.003),(-.032,.006),(-h+.002,.005),(-h,0)]
    for (z0,o0),(z1,o1) in zip(Y_,Y_[1:]):
        for a,b in zip(P,P[1:]+P[:1]): q([(cx+a[0]+a[2]*o1,cy+a[1]+a[3]*o1,z+z1),(cx+b[0]+b[2]*o1,cy+b[1]+b[3]*o1,z+z1),(cx+b[0]+b[2]*o0,cy+b[1]+b[3]*o0,z+z0),(cx+a[0]+a[2]*o0,cy+a[1]+a[3]*o0,z+z0)],[bol(kenar,*t_) for t_ in((.2,.6),(.4,.6),(.4,.5),(.2,.5))])
def duvar(o,u,L,z0=0,z1=ZT):      # tek boy sıva: yukarıdan aşağı aynı doku, yanda aynalanır
    o=np.array(o,float);u=np.array(u,float);x=0.
    while x<L-1e-6:
        x1=min((math.floor(x/2.7+1e-6)+1)*2.7,L);k_=int(x/2.7+1e-6);a,b=x/2.7-k_,x1/2.7-k_;a,b=(1-a,1-b) if k_%2 else (a,b);q([o+u*x+(0,0,z0),o+u*x1+(0,0,z0),o+u*x1+(0,0,z1),o+u*x+(0,0,z1)],[bol('siva',a,1-z0/2.7),bol('siva',b,1-z0/2.7),bol('siva',b,1-z1/2.7),bol('siva',a,1-z1/2.7)]);x=x1
duvar0=duvar
def duvar(o,u,L,z0=0,z1=ZT):      # 1,08 m'ye kadar nane fayans, üstü sıva, arada ince çıta
    o=np.array(o,float);u=np.array(u,float);n_=np.cross(u,(0,0,1));FY=1.08
    if z0<FY:
        zu=min(z1,FY);z=z0
        while z<zu-1e-6:
            zs=min((math.floor(z/.54+1e-6)+1)*.54,zu);x=0.
            while x<L-1e-6: x1=min((math.floor(x/1.08+1e-6)+1)*1.08,L);k_=int(x/1.08+1e-6);j_=int(z/.54+1e-6);a,b=x/1.08-k_,x1/1.08-k_;c0,c1=1-(z/.54-j_),1-(zs/.54-j_);q([o+u*x+(0,0,z),o+u*x1+(0,0,z),o+u*x1+(0,0,zs),o+u*x+(0,0,zs)],[bol('cini',a,c0,0),bol('cini',b,c0,0),bol('cini',b,c1,0),bol('cini',a,c1,0)]);x=x1
            z=zs
        if z1>FY: m_=o+u*L/2+n_*.008+np.array((0,0,FY+.012));ku(m_,np.abs(u)*L+np.abs(n_)*.022+np.array((0,0,.026)),'yesil_')
    if z1>FY: duvar0(o,u,L,max(z0,FY),z1)
exec(ES9[ES9.index('#BICIM'):])
