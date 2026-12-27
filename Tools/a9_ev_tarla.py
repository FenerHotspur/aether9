# EVE GİDEN YOL VE MISIR TARLALARI (sahibin ev paketi, 26 Aralık 11:40): 24 m'lik yol parçası, mısır kümeleri, direk, çit, posta kutusu, levha, uzak tarla ve ufuk ağaçları -> Paket/Ev/SM_EV_*.fbx + T_EV_*.png.  python3 Tools/a9_ev_tarla.py
# Yol dümdüzdür. Parça ekseni, metre: +X eve doğru, +Y sol, yolun ortası y=0. Oyun parçaları yolcunun çevresinde dizer (A9ExpeditionHome.cpp).
import os,sys,math,json,numpy as np,cv2
s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("im=lambda n")].replace('Paket/Orman/','Paket/Ev/'))
g_=open('/home/claude/aether9/Tools/a9_dv_gol.py',encoding='utf-8').read();exec(g_[g_.index("def dose("):g_.index("cv2.imwrite(K+'T_DV_GolKum")]) if "cv2.imwrite(K+'T_DV_GolKum" in g_ else None
R_='/home/claude/aether9/';GE=R_+'Kaynak_Varliklar/Paketler_2612/ev/asil/';GY=R_+'Kaynak_Varliklar/Paketler_2612/yuzey/asil/';im=lambda n:cv2.imread(GE+n+'.jpg');rg=np.random.default_rng(1969)
def duz(t,s=60,k=.85): t=t.astype('f');b=cv2.GaussianBlur(t,(0,0),s);return t*(1-k)+k*t/np.maximum(b,4)*b.mean((0,1))
def yama(P,W,H,n=None):                                                         # yamalardan dikişsiz (iki yönde sarılan) yüzey: rastgele yer ve ayna, yumuşak kenar
    T=np.zeros((H,W,3),'f');S=np.zeros((H,W,1),'f')
    for _ in range(n or int(7*W*H/(P[0].shape[0]*P[0].shape[1]))+8):
        p=P[int(rg.integers(len(P)))][::int(rg.choice([1,-1])),::int(rg.choice([1,-1]))];h,w=p.shape[:2];m=(np.clip(np.minimum(np.arange(h),np.arange(h)[::-1])/(h*.3),0,1)[:,None]*np.clip(np.minimum(np.arange(w),np.arange(w)[::-1])/(w*.3),0,1)[None]+1e-4)[...,None]**2
        ys=(np.arange(h)+int(rg.integers(H)))%H;xs=(np.arange(w)+int(rg.integers(W)))%W;ix=np.ix_(ys,xs);T[ix]+=p*m;S[ix]+=m
    q=T/np.maximum(S,1e-6);z=S[...,0]<1e-5;q[z]=np.mean([p.mean((0,1)) for p in P],0) if z.any() else 0;return q
def don(n,s,m=None): t=rg.normal(0,1,(m or n,n)).astype('f');k=int(s*4);t=np.pad(t,k,'wrap');t=cv2.GaussianBlur(t,(0,0),s)[k:-k,k:-k];return (t-t.mean())/t.std()
# --- yol: sahibin çatlak asfalt resminin (15) çizgisiz yerleri; boya düzeni sahibin yol resminden (01): ortada kesik çift sarı, kenarda aşınmış beyaz. Doku 9 x 9 m
as_=duz(cv2.imread(GE+'23_asfalt.jpg'),160,.6);N=1024;px=N/9.                 # sahibin döşenebilir asfaltı (1,8 m)
q=[cv2.resize(np.roll(as_,(a,b),(0,1)),(210,210),interpolation=cv2.INTER_AREA) for a,b in((0,0),(300,500),(700,200),(500,800))];q=[t+(t-cv2.GaussianBlur(t,(0,0),2))*.8 for t in q]
yol=yama(q,N,N,420);yol=yol/yol.mean((0,1))*np.float32((122,130,136));yol=yol*(1+.05*don(N,60)[...,None]+.03*don(N,14)[...,None]);xm=(np.arange(N)-N/2)/px
yol*=(1-.075*sum(np.exp(-((np.abs(xm)-c)/.36)**2) for c in(.95,2.35)))[None,:,None]
def catla(t,n,k,boy):                                                          # zift dolgulu ve açık çatlaklar, sarılır
    for _ in range(n):
        x,y,a=rg.uniform(0,N),rg.uniform(0,N),rg.choice([0,math.pi/2,math.pi])+rg.normal(0,.5);P=[(x,y)]
        for _ in range(int(boy)): a+=rg.normal(0,.17);x+=math.cos(a)*13;y+=math.sin(a)*13;P.append((x,y))
        for ox in(-N,0,N):
            for oy in(-N,0,N): cv2.polylines(t,[np.int32([(p[0]+ox,p[1]+oy) for p in P])],False,k,int(rg.integers(1,3)),cv2.LINE_AA)
yol=yol.clip(0,255).astype('uint8').copy();catla(yol,9,(66,70,72),26);catla(yol,16,(92,98,102),18);yol=yol.astype('f')
def boya(x0,w,renk,y0,y1,az): x=int(N/2+x0*px);w=int(w*px);m=np.clip((don(N,1.6)+.55*don(N,18))[y0:y1,x-w//2:x-w//2+w]*-.55+az,0,.86)[...,None];yol[y0:y1,x-w//2:x-w//2+w]=yol[y0:y1,x-w//2:x-w//2+w]*(1-m)+np.float32(renk)*m
for y0 in(0,N//2): boya(-.12,.11,(70,150,190),y0,y0+int(N*.36),.60)
boya(.12,.11,(70,150,190),0,N,.58);boya(-3.05,.11,(200,206,206),0,N,.62);boya(3.05,.11,(200,206,206),0,N,.62)
zm=im('06_zeminler');S_a=duz(zm[2:374,676:1342]);C_i=duz(zm[384:754,2:668]);kum=cv2.resize(cv2.imread(GY+'16_cakil_toprak.jpg')[400:1000,100:1500],None,fx=.34,fy=.34,interpolation=cv2.INTER_AREA);kum=duz(kum)
kumt=yama([kum[:,:220],kum[:,230:460]],N,N);kumt=kumt/kumt.mean((0,1))*np.float32((132,156,172));cimt=yama([cv2.resize(C_i[y:y+250,x:x+300],None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA) for x,y in((0,0),(180,60),(360,110),(330,0))],N,N)
def sinir(xk,g,gen,s): return np.clip((np.abs(xm)[None]-(xk+gen*don(N,s)))/g+.5,0,1)[...,None]
m1=sinir(3.24,.05,.028,7);m2=sinir(3.92,.34,.10,11);yol=yol*(1-m1)+kumt*m1;yol=yol*(1-m2)+cimt*m2;cv2.imwrite(K+'T_EV_Yol.png',yol.clip(0,255).astype('uint8'))
# --- çim (yol kenarı, avlu), çakıl avlu, tarla toprağı; uzak tarlanın üstü
def kucuk(t,n=512): return cv2.resize(t,(n,n),interpolation=cv2.INTER_AREA).clip(0,255).astype('uint8')
cv2.imwrite(K+'T_EV_Cim.png',kucuk(yama([C_i[y:y+300,x:x+340] for x,y in((0,0),(160,60),(310,40))],1024,1024),1024));cv2.imwrite(K+'T_EV_Saman.png',kucuk(yama([S_a[y:y+280,x:x+320] for x,y in((0,0),(170,60),(340,80))],1024,1024),1024))
ck=duz(cv2.imread(GY+'16_cakil_toprak.jpg')[120:1400,200:2400]);cv2.imwrite(K+'T_EV_Cakil.png',kucuk(yama([cv2.resize(ck[y:y+640,x:x+700],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA) for x,y in((0,0),(700,600),(1400,200),(300,560))],1024,1024)*1.10,1024))
# üstten mısır: 0,76 m sıralar +X boyunca; püskül açık sarı, yaprak yeşil, ara koyu. Yalnız yatay bakışta görülür. 12,16 x 12,16 m = 16 sıra
T=np.zeros((N,N,3),'f');rw=np.abs(((np.arange(N)/N*16)%1)-.5)*2;kr=rw[:,None]+.16*don(N,3)+.10*don(N,9);yp=np.clip(1.15-kr,0,1)[...,None];T[:]=np.float32((22,40,44));T=T*(1-yp)+np.float32((52,118,112))*(1+.20*don(N,1.4)[...,None])*yp
pu=np.clip((don(N,1.3)*.6+.5-kr*1.1)*1.6,0,1)[...,None];T=T*(1-pu)+np.float32((92,164,186))*(1+.12*don(N,2.)[...,None])*pu;T*=(1+.07*don(N,70)[...,None]);cv2.imwrite(K+'T_EV_Tarla.png',T.clip(0,255).astype('uint8'))
# --- bitki atlası: sahibin mısır resminden (08) kesilen sap ve sıralar, yaban otu, ufuktaki ağaç çizgisi (01)
def kes(I):
    f=I.astype('f');bg=np.median(np.concatenate([f[:,:12],f[:,-12:]],1),1)[:,None];d=f-bg;ch=np.abs((f-f.mean(2,keepdims=True))-(bg-bg.mean(2,keepdims=True))).max(2);m=np.maximum(np.clip((ch-7)/14,0,1),np.clip((-d.mean(2)-70)/40,0,1));m=np.clip(cv2.GaussianBlur(m,(0,0),.6)*1.25-.10,0,1);a=np.maximum(m,.02)[...,None];fg=np.clip((f-bg*(1-a))/a,0,255)
    ic=m>.75;b=cv2.GaussianBlur(fg*ic[...,None],(0,0),3);w=cv2.GaussianBlur(ic.astype('f'),(0,0),3)[...,None];ko=b/np.maximum(w,1e-3);u=np.clip((m-.55)/.4,0,1)[...,None];fg=np.where(w>.004,fg*u+ko*(1-u),fg.mean((0,1)));return np.dstack([fg,m*255]).clip(0,255)      # kenar rengi içeriden: açık hale kalmaz
B8=kes(im('08_misir_bitki'));M1=B8[30:684,36:328];M2=B8[70:690,334:536];M3=B8[366:690,534:820];OT=B8[470:712,1000:1288];M1[...,:3]*=.98
AB=np.zeros((2048,2048,4),'f');AB[...,:3]=(40,84,74);YB={}
def yer(ad,t,x,y,m): h,w=t.shape[:2];AB[y:y+h,x:x+w]=t;YB[ad]=(x,y,w,h,m)
def ust(T,t,x,y,k):
    h,w=t.shape[:2];x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,T.shape[1]),min(y+h,T.shape[0])
    if x1<=x0 or y1<=y0: return
    c=t[y0-y:y1-y,x0-x:x1-x];a=c[...,3:]/255;d=T[y0:y1,x0:x1];d[...,:3]=d[...,:3]*(1-a)+c[...,:3]*k*a;d[...,3:]=np.maximum(d[...,3:],c[...,3:])
def sira(W,H,adim,kuru):                                                        # sık bir sıra: üç derinlik, arkadakiler koyu
    T=np.zeros((H,W,4),'f');T[...,:3]=(30,58,52)
    for z,k in((0,.42),(1,.66),(2,1.)):
        for x in np.arange(-adim,W+adim,adim):
            t=(M2 if rg.random()<kuru else M1);s=rg.uniform(.80,.99);t=cv2.resize(t,None,fx=s*rg.uniform(.92,1.1),fy=s,interpolation=cv2.INTER_AREA);t=t[:,::-1] if rg.random()<.5 else t
            ust(T,t,int(x+rg.normal(0,adim*.2)-t.shape[1]/2),H-t.shape[0]+int(rg.integers(-8,14)),k*rg.uniform(.88,1.1))
    T[-150:,:,:3]*=np.linspace(1,.62,150)[:,None,None];return T
yer('Sira1',sira(1000,664,62,.16),4,4,2.62);yer('Sira2',sira(1000,664,66,.30),1040,4,2.62);yer('Sap1',M1,4,680,2.62);yer('Sap2',M2,310,680,2.45);yer('Fide',M3,530,680,1.3);yer('Ot',OT,830,680,.85)
c01=im('01_yol').astype('f');u=c01[368:414,2:244];lu=u.mean(2);al=np.clip((118-lu)/26,0,1);u=np.dstack([np.minimum(u,110)*np.float32((.98,1.02,.80)),al*255]);u=cv2.resize(np.hstack([u,u[:,::-1]]),(1960,190),interpolation=cv2.INTER_CUBIC);yer('Ufuk',u.clip(0,255),4,1360,1.)
cv2.imwrite(K+'T_EV_Bitki.png',AB.clip(0,255).astype('uint8'))
# --- eşya atlası (05): eskimiş ahşap, pas, sac, posta kutusu, cam yalıtkan
E5=im('05_cit_direk');A=np.zeros((1024,1024,4),'uint8');A[:]=(90,100,108,220);Y={}
def kp(ad,P,w,h,x,y,a=225): t=cv2.warpPerspective(E5,cv2.getPerspectiveTransform(np.float32(P),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC);A[y:y+h,x:x+w,:3]=t;A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
D4=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
kp('direk',D4(750,140,774,655),110,1000,2,2);kp('dikme',D4(343,452,360,640),90,500,116,2);kp('ray',[(94,486),(338,477),(338,493),(94,502)],620,60,210,2);kp('ray2',[(94,552),(338,541),(338,557),(94,568)],620,60,210,66);kp('kol',[(676,110),(868,122),(868,134),(676,123)],620,56,210,130);kp('levha',D4(960,308,1052,434),300,400,210,190,150);kp('levdik',D4(998,442,1012,655),60,440,116,510);kp('kutu',[(850,424),(912,428),(908,478),(852,474)],220,170,520,190,150);kp('kutuon',[(822,424),(850,420),(850,478),(820,474)],110,170,744,190,150);kp('kova',D4(1066,600,1108,655),160,200,860,190,150);kp('kasa',[(1180,612),(1256,614),(1256,638),(1180,636)],300,100,520,366)
for i,(ad,cc,a_) in enumerate((('pas',(120,72,52),210),('yalitkan',(110,176,160),60),('kirmizi',(170,54,46),160),('tel',(46,48,50),190),('sac',(150,156,158),150),('koyu',(40,42,44),200))): A[600:700,210+104*i:310+104*i,:3]=(np.float32(cc[::-1])*(1+.05*don(100,4)[...,None])).clip(0,255);A[600:700,210+104*i:310+104*i,3]=a_;Y[ad]=(210+104*i,600,100,100)
cv2.imwrite(K+'T_EV_Esya.png',A)
# --- modeller
MT=['EV_Esya'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])").replace('2048','1024');exec(kod);bol_=lambda ad,a,b,k=2:(lambda x,y,w,h:((x+k+min(max(a,0),1)*(w-2*k))/1024,(y+k+min(max(b,0),1)*(h-2*k))/1024))(*Y[ad]);bol=bol_
exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")]);r=rg;U1=[]
exec(s0[s0.index("def dik(ad,x,y,z,b,yaw"):s0.index("def kelebek(")].replace("if ad in('Cam1','Cam2','Cam') and 8<y<15 and n==2: GOV[-1:]and GOV[-1].append((float(x),float(y)))","pass").replace("'OY_Bitki'","'EV_Bitki'"))
L=24.;Pf=[(-4.5,.02),(-3.2,.07),(0,.12),(3.2,.07),(4.5,.02)]
for i in range(8):                                                              # yol + ot yamacı + ilk sıraların toprağı; doku boyu 9 m, 24 m'de tekrar 8/3: parça başına 1/3 kayar, dikiş olmasın diye boy 8 m
    x0,x1=3.*i-(.05 if i==0 else 0),3.*(i+1)+(.05 if i==7 else 0)
    for (y0,z0),(y1,z1) in zip(Pf,Pf[1:]): MT[0]='EV_Yol';q([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],[(.5-y0/9,-x0/8),(.5-y0/9,-x1/8),(.5-y1/9,-x1/8),(.5-y1/9,-x0/8)])
for s in(1,-1):
    for a,(ya,za,yb,zb,mt) in enumerate(((4.3,.02,5.6,-.05,'EV_Cim'),(5.6,-.05,6.9,-.14,'EV_Cim'),(6.9,-.14,8.0,.0,'EV_Cim'),(8.0,.0,14.,.0,'EV_Saman'))):
        for i in range(4):
            x0,x1=6.*i,6.*(i+1);MT[0]=mt;P=[(x0,s*ya,za),(x1,s*ya,za),(x1,s*yb,zb),(x0,s*yb,zb)];uv=[(p[0]/3.,p[1]/3.) for p in P];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
yaz_('SM_EV_Yol')
# mısır kümeleri (24 m, +Y yanı içidir): ot, iki sıra tek tek sap, arkasında dolu sıralar
for v_ in range(4):
    r=rg=np.random.default_rng(300+v_)
    for x in np.arange(.4,24,.95): dik('Ot',x+r.uniform(-.4,.4),r.uniform(4.9,7.3),-.05,r.uniform(.45,1.0),r.random()*3)
    for k,y0 in enumerate((8.1,8.86)):
        for x in np.arange(.15+.2*k,24,.42 if k==0 else .5): dik(r.choice(['Sap1','Sap2','Fide'],p=[.70,.25,.05]),x+r.uniform(-.08,.08),y0+r.uniform(-.09,.09),0,r.uniform(.82,1.02),r.random()*3)
    for k,y0 in enumerate((9.3,10.2,11.4)):
        for i in range(6): dik(r.choice(['Sira1','Sira2']),2+4*i,y0+r.uniform(-.05,.05),0,r.uniform(.94,1.0),0. if r.random()<.5 else math.pi,1)
    for x in np.arange(1,24,2.): dik('Sira1',x+r.uniform(-.5,.5),11.2,0,.97,math.pi/2+r.uniform(-.2,.2),1)      # enine: yandan bakınca sıraların arası dolu
    yaz_('SM_EV_Misir%d'%v_,U1);U1.clear()
# seyrek kenar: uzak tarlanın içinde duran sıra (avlunun çevresi), 24 m
r=rg=np.random.default_rng(77)
for k,y0 in enumerate((0.,.8)):
    for x in np.arange(.1,24,.45): dik(r.choice(['Sap1','Sap2'],p=[.72,.28]),x+r.uniform(-.1,.1),y0+r.uniform(-.1,.1),0,r.uniform(.8,1.02),r.random()*3)
for k,y0 in enumerate((1.2,2.2)): [dik(r.choice(['Sira1','Sira2']),2+4*i,y0,0,.97,0,1) for i in range(6)]
[dik('Sira2',x,1.9,0,.96,math.pi/2+r.uniform(-.2,.2),1) for x in np.arange(1,24,2.)];yaz_('SM_EV_MisirKenar',U1);U1.clear()
rg=np.random.default_rng(5)
# uzak tarla: 2,1 m yükseklikte tek yüz; yol yarığı ve evin açıklığı boştur. x evden geriye: yolun başı -1700, evin arkası +900. Sıfır = evin ortası
AC=(-46.,46.,-44.,44.);MT[0]='EV_Tarla'
def yuz(x0,x1,y0,y1,z=2.12):
    nx,ny=max(1,int((x1-x0)/60)),max(1,int(abs(y1-y0)/60));X=np.linspace(x0,x1,nx+1);Y_=np.linspace(y0,y1,ny+1)
    for a,b in zip(X,X[1:]):
        for c,d in zip(Y_,Y_[1:]): q([(a,c,z),(b,c,z),(b,d,z),(a,d,z)],[(p[0]/12.16,p[1]/12.16) for p in((a,c),(b,c),(b,d),(a,d))])
MH=(-934.,-838.,152.)      # FUTURE CITY (sahibin kararı, 27 Aralık 2026 03:14): kır yolunun solunda, şehirle ev arasında açıklık; aynı sayılar A9ExpeditionHome.cpp'de
MY=(-1282.,-562.);MYx=12.     # MAY yakıt şirketinin garajları: iki açıklık, 24 x 29 m (Tools/a9_my_depo.py, A9MaySim.h DepotY)
def yan_(x0,x1):
    a=x0
    for m_ in MY:
        if x0<m_<x1: yuz(a,m_-MYx-1.6,11.6,900);yuz(m_-MYx-1.6,m_+MYx+1.6,30.6,900);a=m_+MYx+1.6
    yuz(a,x1,11.6,900)
yan_(-1690,MH[0]-1.6);yuz(MH[0]-1.6,MH[1]+1.6,MH[2]+1.6,900);yan_(MH[1]+1.6,AC[0]-1.6);yuz(-1690,AC[0]-1.6,-900,-11.6);yuz(AC[0]-1.6,AC[1]+1.6,AC[3]+1.6,900);yuz(AC[0]-1.6,AC[1]+1.6,-900,AC[2]-1.6);yuz(AC[1]+1.6,1100,-900,900);
MT[0]='EV_Saman'                                                                  # mısırın altındaki toprak ve kuru yaprak: tarlada yürünür (27 Aralık 2026)
for s in(1,-1):
    for a in np.arange(-1690,1100,155.):
        b=min(a+155.,1100.)
        for c,d in((12.3,120.),(120.,320.),(320.,600.),(600.,900.)):
            for a1,b1,c1 in(((a,b,c),) if b<=AC[0]-1 or a>=AC[1]+1 else ((a,b,max(c,45.4)),)):
                if c1<d: P=[(a1,s*c1,-.07),(b1,s*c1,-.07),(b1,s*d,-.07),(a1,s*d,-.07)];P=P if s>0 else P[::-1];q(P,[(p[0]/3.,p[1]/3.) for p in P])
for i in range(23):                                                              # yolun uzaktan görünen hâli: parçaların 4 cm altında, bütün boyunca
    x0,x1=-1702+72*i,-1702+72*(i+1);MT[0]='EV_Yol';q([(x0,4.5,-.03),(x0,-4.5,-.03),(x1,-4.5,-.03),(x1,4.5,-.03)],[(0,-x0/8),(1,-x0/8),(1,-x1/8),(0,-x1/8)]);MT[0]='EV_Cim'
    for s in(1,-1): P=[(x0,s*4.4,-.04),(x1,s*4.4,-.04),(x1,s*12.4,-.06),(x0,s*12.4,-.06)];P=P if s>0 else P[::-1];q(P,[(p[0]/3.,p[1]/3.) for p in P])
yaz_('SM_EV_Tarla')
# mahallenin çimi ve sokağın kır yoluna bağlandığı ağız. Eksen: evin ekseni
def yer_(mt,x0,x1,Y_,nx,uv=lambda x,y:(x/3.,y/3.)):      # Y_: (y, z) kesiti
    MT[0]=mt;X_=np.linspace(x0,x1,nx+1)
    for a,b in zip(X_,X_[1:]):
        for (c,z0),(d,z1) in zip(Y_,Y_[1:]): q([(a,c,z0),(b,c,z0),(b,d,z1),(a,d,z1)],[uv(a,c),uv(b,c),uv(b,d),uv(a,d)])
OR=-886.;KS=[(8.,.02),(14.,.13)]+[(14.+11.64*i,.13) for i in range(1,13)]
yer_('EV_FcCim',MH[0]-1.6,OR-3.78,KS,4);yer_('EV_FcCim',OR+3.78,MH[1]+1.6,KS,4)
for x0,x1 in((-3.35,-1.12),(-1.12,1.12),(1.12,3.35)): yer_('EV_Yol',OR+x0,OR+x1,[(3.1,.075),(5.6,.05),(8.,.035),(11.,.045),(14.06,.058)],1,lambda x,y,x0=x0:(.5+(.62+(x-OR-x0))/9.,y/8.))
for s_ in(-1,1): a_,b_=sorted((OR+s_*3.35,OR+s_*3.78));yer_('EV_Cakil',a_,b_,[(4.4,.03),(8.,.022),(14.06,.03)],1)
yer_('EV_Cakil',OR-3.78,OR+3.78,[(133.9,.02),(140.,.05),(153.68,.10)],2)
yaz_('SM_EV_Mahalle')
for s in(1,-1):
    for i in range(207):
        if s==1 and (MH[0]-9<-1698+8*i<MH[1]+9 or any(abs(-1698+8*i-m_)<17 for m_ in MY)): continue
        dik('Sira1' if (i*7+s)%3 else 'Sira2',-1698+8*i,s*9.75,0,.97,0,1);V[-4:]=[(-1698+8*i+(v[0]-(-1698+8*i))*2.0,v[1],v[2]) for v in V[-4:]]      # uzak duvar: 8 m'de bir kart
yaz_('SM_EV_Duvar',U1);U1.clear()
# avlu: çim, ortasında çakıl halka ve eve giden iz (a9_ev_ev.py ile aynı eksen)
def disk(mt,f,z,n=40,uv=3.):
    MT[0]=mt;P=[(f(2*math.pi*i/n)) for i in range(n)]
    for i in range(n): a,b=P[i],P[(i+1)%n];q([(f.o[0],f.o[1],z),(a[0],a[1],z),(b[0],b[1],z)],[(p[0]/uv,p[1]/uv) for p in(f.o,a,b)])
# çakıl ayrı yüzey değildir: M_EV_Avlu çimle çakılı metre olarak UV'den, düzensiz kenarla karıştırır (Tools/a9_ev_kur.py)
MT[0]='EV_Avlu';[q([(a,c,0),(a+11.5,c,0),(a+11.5,c+11,0),(a,c+11,0)],[(p[0]/3.,p[1]/3.) for p in((a,c),(a+11.5,c),(a+11.5,c+11),(a,c+11))]) for a in np.arange(-46,46,11.5) for c in np.arange(-44,44,11)]
yaz_('SM_EV_Avlu')
# ufuk: ağaç çizgisi, 880 m yarıçapta kırık halka
r=np.random.default_rng(8)
for i in range(44):
    a=2*math.pi*i/44;x,y=-400+1430*math.cos(a),880*math.sin(a);b_=r.uniform(13,20)
    if not(x<-1450 and abs(y)<700): dik('Ufuk',x,y,.0,b_,a+math.pi/2,1)      # yolun başında artık kasaba var
yaz_('SM_EV_Ufuk',U1);U1.clear()
# avlunun meşesi, palmetto ve çalılar: orman atlasından (OY_Bitki)
import re as _re
_o=s0[s0.index("SB=cv2.imread(KD+'T_DV_Bitki.png'"):s0.index("# yaban çiçekleri")];_YB=YB;exec(_o);YO=YB;YB=_YB
def govde(x,y,b,yaw):                                                          # meşenin yakından bakılan gövdesi: kök yayvanlı, yuvarlak; kabuk atlasın kendi gövde şeridinden
    X_,Y_,W1,H1,m=YO['Mese'];g=m*b*W1/H1;fa=rg.random();ks=16;HK=((-.02,.088),(.022,.078),(.045,.066),(.08,.058),(.13,.052),(.18,.049),(.222,.040));n0=len(V)
    for v,r0 in HK:
        for k in range(ks+1):
            f=yaw+2*math.pi*k/ks;lob=1+(.22*max(0,.06-v)/.06+.05)*math.sin(f*5+fa*6)+.05*math.sin(f*3+v*40);V.append((x+g*r0*lob*math.cos(f),y+g*r0*lob*math.sin(f),v*m*b));U1.append((0.,fa))
    for i in range(len(HK)-1):
        for k in range(ks):
            uv=[]
            for a_,c_ in((k,i),(k+1,i),(k+1,i+1),(k,i+1)): t=min(max(abs((a_/ks*2)%2-1)+.16*math.sin(c_*1.7+fa*9),0),1);w=max(HK[c_][0],.035);uv.append(((X_+W1*(.497+.052*t))/2048,(Y_+H1*(1-w))/2048))
            F.append(tuple(n0+j*(ks+1)+k_ for k_,j in((k,i),(k+1,i),(k+1,i+1),(k,i+1))));U.append(uv);M.append('OY_Bitki')
KSB=False
def dik2(ad,x,y,b,yaw,n=2):
    global YB
    if KSB and -144.5<x<-119.5 and 3.<y<29.: return      # MAY'ın Halcyon garajı: ağaçlar söküldü
    if ad=='Mese' and abs(y)<48: govde(x,y,b,yaw)
    t=YB;YB=YO;k0_=len(M);dik(ad,x,y,0,b,yaw,n);M[k0_:]=['OY_Bitki']*(len(M)-k0_);YB=t
for ad,x,y,b in(('Mese',-9,19,1.55),('Mese',-6,22,1.3),('Mese',31,17,1.35),('Cam1',38,30,1.1),('Cam2',41,-6,1.15),('Cam1',40,-39,1.2),('Palm2',-3,-9.2,.95),('Palm3',12.5,9.5,.9),('Palm2',-38,34,1.),('Mese',36,-12,1.1),('Cam1',15.5,4,1.25),('Cam2',19,9.5,1.35),('Cam1',14.5,13,1.15),('Cam2',24,3.5,1.3),('Cam1',27,11,1.4),('Mese',13,19,1.45),('Palm3',12.8,-.5,.85),('Palm2',17,16,1.05),('Cam2',30,-4,1.35),('Cam1',35,-19,1.25),('Mese',12,-19.5,1.2),('Palm2',9.5,-10.5,.8)): dik2(ad,x,y,b,rg.random()*3,3 if ad=='Mese' else 2)
for ad,x,y,b in(('Cali1',-.6,7.2,.8),('Cali2',-.9,-6.9,.7),('Pal1',4,6.6,.8),('Cali4',7,6.8,.8),('Pal2',9,8,.9),('Sabal1',-33,-37,1.),('Pal1',-36,30,1.),('Cali1',36,24,1.2),('Cali2',20,34,1.2),('Pal2',34,-34,1.1),('Pal1',-.8,3.4,.55),('Cali4',-1.2,-3.1,.55),('Pal2',11.5,7.2,1.1),('Pal1',12.6,3,1.2),('Sabal1',14,9,1.1),('Cali1',16,1.5,1.2),('Cali2',18,12,1.3),('Pal2',22,7,1.2),('Pal1',-8,16.6,.8),('Pal2',-11,20.5,.9),('Cali4',-4,20,1.),('Pal1',14.5,-17.5,.9),('Cali1',36,-23,1.3)): dik2(ad,x,y,b,rg.random()*3)
# avlunun otları: çakılın kenarında, direk diplerinde ve kenarda sık; ortada seyrek ve alçak
r_=np.random.default_rng(44);say=0
while say<190:
    x,y=r_.uniform(-44,44),r_.uniform(-42,42);d=(math.hypot((x+24)/15.5,y/13.)-1)*13.;ev_=-4.2<x<11 and abs(y)<6.4 or 21<x<34 and -36<y<-21.6;iz=any(np.linalg.norm(np.array((x,y))-np.array(a)-(np.array(b)-np.array(a))*np.clip(np.dot(np.array((x,y))-np.array(a),np.array(b)-np.array(a))/np.dot(np.array(b)-np.array(a),np.array(b)-np.array(a)),0,1))<2.2 for a,b in zip(((-24,-9),(-10,-15),(4,-21)),((-10,-15),(4,-21),(17,-27))))
    if d<.4 or ev_ or iz or (x<-40 and abs(y)<5): continue
    kn=d<3 or max(abs(x)/44,abs(y)/42)>.86
    if not kn and r_.random()>.30: continue
    dik('Ot',x,y,-.03,r_.uniform(.30,.62) if kn else r_.uniform(.16,.30),r_.random()*3);say+=1
yaz_('SM_EV_Agac',U1);U1.clear()
# Port Halcyon'un ağaçları (kasabanın ekseninde, Tools/a9_kb_sokak.py): kaldırım palmiyeleri, arka bahçeler, kasabayı saran çam ve meşe
KSB=True
r_=np.random.default_rng(1966);YOK_=lambda x,y:-108<x<-8 and abs(y)<34 or 104<x<160 and -2<y<53      # evlerin bahçesi ve park: ağaçlar elle yerleştirilir
KAMU_=lambda x,y:128<x<252 and abs(y)<35;tek=lambda x,y,*g:KAMU_(x,y) or dik2(g[0],x,y,*g[1:])      # kilise, okul, sağlık ocağı, itfaiye (Tools/a9_kb_kamu.py)
for ad,x,y,b in(('Mese',-35.5,25,1.15),('Palm2',-14.6,12,.95),('Cam1',-59,29,1.3),('Mese',-83,27,1.2),('Palm3',-60.5,11.5,.9),('Palm2',-106,13,1.),('Mese',-33,-27,1.2),('Palm3',-56.6,-11.6,.95),('Cam2',-57,-30,1.25),('Mese',-80,-27,1.1),('Palm2',-81,-11,.9),('Cam1',-104,-24,1.3),('Cali1',-29.5,14.2,.8),('Cali2',-18.4,14.2,.8),('Pal2',-40,24,.9),('Cali1',-76.4,14.3,.8),('Cali4',-65.6,14.2,.8),('Pal1',-88,13.8,.8),('Cali1',-39.8,-14.2,.8),('Cali2',-50.2,-14.2,.8),('Cali4',-87,-14.2,.8),('Pal1',-97,-14.3,.8),('Pal2',-75,-13.6,.8)): dik2(ad,x,y,b,rg.random()*3)
for ad,x,y,b in(('Mese',162.5,27,1.25),('Mese',185.5,31.5,1.15),('Palm2',164.4,12.5,.95),('Palm3',179.4,-10.,.0),('Mese',226.8,32.5,1.2),('Cam1',200,33,1.3),('Cam2',212.5,34,1.25),('Mese',250.5,17,1.2),('Palm2',130.6,-13.,.95),('Palm3',158.4,-17.5,.9),('Mese',151,-30,1.2),('Cam1',186.5,-21,1.3),('Cam2',193,-16,1.2),('Mese',205,-18,1.35),('Palm2',216,-11.5,1.),('Mese',228,-20,1.25),('Cam1',240,-14,1.3),('Cam2',164,-30,1.25),('Cali1',166.6,16.8,.8),('Cali2',177.4,16.8,.8),('Cali1',167.2,24,.8),('Cali4',138.4,-15.,.8),('Cali2',154.2,-15.4,.8),('Pal1',183.4,-14.,.8),('Pal2',188.6,18.4,.9),('Pal1',227.6,18.6,.9),('Cali4',227.8,27,.8)): b and dik2(ad,x,y,b,rg.random()*3)
for x,y in((8,8.1),(30.5,8.1),(53,8.95),(77.5,8.95),(108,8.95),(10,-8.1),(37.5,-8.95),(63.8,-8.95),(90.5,-8.95),(120,-8.95)): dik2('Palm2' if r_.random()<.6 else 'Palm3',x,y,r_.uniform(.85,1.1),r_.random()*3)
for i in range(150):
    s=1 if i%2 else -1;x=r_.uniform(-190,300);ic_=-12<x<132;y=s*r_.uniform(38 if ic_ else 15,95);t=r_.choice(['Cam1','Cam2','Mese','Palm2','Palm3'],p=[.34,.26,.20,.12,.08]);YOK_(x,y) or tek(x,y,str(t),r_.uniform(.9,1.5),r_.random()*3,3 if t=='Mese' else 2)
for i in range(120): s=1 if i%2 else -1;x=r_.uniform(-190,300);y=s*r_.uniform(33 if -12<x<132 else 11.5,60);(lambda c_,a_,b_:YOK_(x,y) or tek(x,y,c_,a_,b_))(str(r_.choice(['Pal1','Pal2','Cali1','Cali2','Cali4','Sabal1'])),r_.uniform(.7,1.3),r_.random()*3)
for i in range(130): s=1 if i%2 else -1;x=r_.uniform(-150,260);y=s*(r_.uniform(5.2,9.5) if not -7<x<127 else r_.uniform(31,36));(lambda b_,w_:None if -137<x<-127 and y>0 else dik('Ot',x,y,-.04,b_,w_))(r_.uniform(.3,.8),r_.random()*3)
KSB=False
for i in range(52):                                                        # tek parça Dünya: ufuk ağaçları yalnız yanlarda; iki uç artık üssün ve ev yolunun içidir (27 Aralık 2026)
    a=2*math.pi*i/52;b_=r_.uniform(15,22)
    if abs(470*math.cos(a))<190: dik('Ufuk',54+470*math.cos(a),330*math.sin(a),-1.,b_,a+math.pi/2,1)
yaz_('SM_EV_Kasaba',U1);U1.clear()
# direk ve teller (48 m), kırık tahta çit 12 m, çiftlik kapısı, posta kutusu, boş levha, kovalar, kasalar
MT[0]='EV_Esya';bo((0,0,-.3),(0,0,9.6),.155,'direk',12,.12)
for s in(-.10,.10): ku((s,0,8.95),(.09,2.5,.12),'kol')
for y in(-1.12,-.62,.62,1.12): bo((0,y,9.01),(0,y,9.10),.014,'pas',6);bo((0,y,9.10),(0,y,9.23),.055,'yalitkan',10,.034)
for s in(1,-1): bo((.06,s*.72,8.90),(.06,0,8.30),.016,'pas',5)
for i in range(5): bo((.10,(-1)**i*.10,2.6+.8*i),(.10,(-1)**i*.26,2.6+.8*i),.010,'pas',5)
yaz_('SM_EV_Direk')
for y in(-1.12,-.62,.62,1.12): boru([(48*t,y,9.23-1.15*4*t*(1-t)) for t in np.linspace(0,1,17)],.012,'tel',4)
yaz_('SM_EV_Tel')
r=np.random.default_rng(6)
for i in range(5): bo((3*i+r.normal(0,.02),0,-.2),(3*i+r.normal(0,.03),r.normal(0,.03),1.32+r.uniform(-.05,.08)),.085,'dikme',7)
for i in range(4):
    for j,z in enumerate((.32,.72,1.12)): a=np.array((3*i-.12,.07,z+r.normal(0,.02)));b=np.array((3*i+3.12,.07,z+r.normal(0,.03)));bo(tuple(a),tuple(b),.050,'ray' if (i+j)%2 else 'ray2',6)
    for z in(.52,.92): boru([(3*i+3*t,-.05,z-.03*math.sin(math.pi*t)) for t in(0,.5,1)],.004,'tel',3)
yaz_('SM_EV_Cit')
bo((0,0,-.2),(0,0,1.45),.09,'dikme',8);bo((3.4,0,-.2),(3.4,0,1.45),.09,'dikme',8);[ku((1.7,0,.22+.235*i),(3.1,.045,.115),'ray') for i in range(5)];ku((.20,0,.72),(.10,.06,1.12),'dikme');ku((3.2,0,.72),(.10,.06,1.12),'dikme')
for a,b in(((.25,.2),(3.15,1.18)),((3.15,.2),(.25,1.18))): bo((a[0],-.035,a[1]),(b[0],-.035,b[1]),.045,'ray2',5)
[bo((-.05,0,z),(.45,-.03,z),.02,'pas',5) for z in(.26,1.14)];yaz_('SM_EV_Kapi')
bo((0,0,-.2),(.10,0,1.28),.065,'dikme',8);ku((.03,.22,.98),(.12,.60,.05),'ray');bo((.04,.02,.62),(.03,.40,.95),.035,'dikme',5)      # posta kutusu: yarım silindir gövde +Y'ye uzanır, ağzı yola (-Y) bakar
n=12;Pk=[(-.105,1.01),(.105,1.01)]+[(.105*math.cos(math.pi*i/n),1.12+.105*math.sin(math.pi*i/n)) for i in range(n+1)]
for i in range(len(Pk)): a,b=Pk[i],Pk[(i+1)%len(Pk)];q([(.03+a[0],.0,a[1]),(.03+a[0],.50,a[1]),(.03+b[0],.50,b[1]),(.03+b[0],.0,b[1])],[bol('kutu',t,u_) for t,u_ in((0,i/len(Pk)),(1,i/len(Pk)),(1,(i+1)/len(Pk)),(0,(i+1)/len(Pk)))])
for y,ad in((-.002,'kutuon'),(.502,'kutuon')): c=(.03,y,1.10);[q([c,(.03+a[0],y,a[1]),(.03+b[0],y,b[1])],[bol(ad,.5+(p[0]-.03)/.22,.5-(p[2]-1.10)/.24) for p in(c,(.03+a[0],y,a[1]),(.03+b[0],y,b[1]))]) for a,b in zip(Pk,Pk[1:]+Pk[:1])]
ku((.142,.16,1.20),(.008,.03,.20),'kirmizi');ku((.142,.19,1.285),(.008,.09,.055),'kirmizi');yaz_('SM_EV_Posta')
bo((0,0,-.2),(0,0,2.0),.05,'levdik',7);ku((-.045,0,1.52),(.012,.60,.80),'sac');q([(-.053,.30,1.12),(-.053,-.30,1.12),(-.053,-.30,1.92),(-.053,.30,1.92)],[bol('levha',*t) for t in((0,1),(1,1),(1,0),(0,0))]);yaz_('SM_EV_Levha')
def kova(x,y,ya): bo((x,y,.005),(x,y,.30),.115,'kova',14,.15);boru([(x+.15*math.cos(t),y,.30+.17*math.sin(t)) for t in np.linspace(0,math.pi,9)],.005,'pas',4)
kova(0,0,0);kova(.36,-.12,0)
for x,y,z in((.95,.05,0),(.98,.03,.30)):
    for s in(1,-1): [ku((x,y+s*.19,z+.05+.095*i),(.58,.018,.075),'kasa') for i in range(3)];[ku((x+s*.28,y,z+.05+.095*i),(.018,.38,.075),'kasa') for i in range(3)]
    ku((x,y,z+.012),(.56,.36,.015),'kasa')
yaz_('SM_EV_Kova')
print('tamam')
