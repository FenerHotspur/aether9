# YOLCU VAGONLARI (sahibin 26 Aralık paftası 11): yolcu, yemek, yataklı, gözlem -> Paket/Hava/SM_HV_MkDm{Yolcu,Yemek,Yatak,Gozlem}.fbx + T_HV_*.png   python3 Tools/a9_dm_vagon.py [ad]
# Metre; +X ön, z = 0 ray üstü, sıfır gövdenin ortası; tampondan tampona 25,9 m. Yazılar kurgusal (HALCYON EAST COAST, NIGHT HERON).
import sys;SEC=sys.argv[1:];sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_dm_e8.py',encoding='utf-8').read();exec(kit_[:kit_.index("S=cv2.resize(")])
P11=cv2.imread(D_+'11_yolcu_vagonlari.jpg');E8=I;k_=25.9/1480;HW=1.525;O=2.2
def vagon(ad,y0,yazilar,kuyruk=False):                                          # y0: damın üst satırı; ray üstü y0+237
    global s
    X=lambda p:(p-867)*k_;ray=y0+237;Z=lambda p:(ray-(p+y0))*k_                    # p: damdan aşağı piksel
    A=cv2.resize(P11[y0-4:y0+246,120:1615],None,fx=O,fy=O,interpolation=cv2.INTER_CUBIC);px=lambda p:round((p-120)*O);py=lambda p:round((p+4)*O)
    for t_,x0,r0,x1,r1,renk in yazilar:
        a=A[py(r0-3):py(r0-1),px(x0)-6:px(x1)+6].astype('f').mean(0,keepdims=True);h=py(r1+3)-py(r0-2);g=cv2.GaussianBlur(a,(61,1),0)+rg.normal(0,1.5,(h,a.shape[1],1));A[py(r0-2):py(r1+3),px(x0)-6:px(x1)+6]=np.clip(g,0,255);yaz_(A,t_,px(x0)+4,py(r0),px(x1)-4,py(r1),renk,.42)
    s=Is('MkDm'+ad,4096,1024);s.im=[0,1024-120];ortak(s);[s.renk(*z) for z in(('galv',(138,142,142),120),('altk',(38,36,34),225),('kop',(74,52,42),210),('koruk',(24,24,26),235))]
    s.koy('yan',A[:py(182)],0,0,75);B_=A[py(178):py(239)].copy();B_[cv2.dilate((B_.min(2)>150).astype('uint8'),np.ones((7,7)))>0]=(24,25,27);s.koy('alt',B_,0,py(182)+4,215);s.koy('arka',cv2.resize(E8[520:950,1405:1735],(480,626),interpolation=cv2.INTER_AREA),3400,0,130);s.koy('dam',cv2.resize(A[py(3):py(10),px(700):px(1100)],(1200,60)),0,py(182)+py(239)-py(178)+10,85)
    u_=lambda x,z:s.u('yan',(x/k_+867-120)/1495.,((237-z/k_)+4)/186.)
    # kesit: düz yan, dam yayı
    R=[(182,HW),(100,HW),(46,HW),(36,HW*.985),(26,HW*.93),(16,HW*.80),(8,HW*.60),(3,HW*.36),(0.5,0.)];kes_=[(-e,Z(r)) for r,e in R]+[(e,Z(r)) for r,e in R[::-1][1:]];m=len(kes_)
    xa,xb=X(150),X(1586) if not kuyruk else X(1452);xs=np.linspace(xa,xb,13);H=[[(x,y,z) for y,z in kes_] for x in xs]
    if kuyruk:
        n=10;L_=X(1597)-xb
        for i in range(1,n+1):
            t=i/n*math.pi/2;H.append([(xb+L_*math.sin(t)*(1-.10*max(0,(z-Z(46))/(Z(0)-Z(46)))),y*max(math.cos(t),.0)**.62,z-(.30*(1-math.cos(t)) if z>Z(46) else 0)*max(0,(z-Z(46))/(Z(0)-Z(46)))) for y,z in kes_])
    N0=len(xs)
    for i in range(len(H)-1):
        for j in range(m-1):
            Q=[H[i][j],H[i+1][j],H[i+1][j+1],H[i][j+1]];U=[]
            for a,(ii,jj) in zip(Q,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):
                x=a[0] if ii<N0 else xb+(X(1594)-xb)*(ii-N0+1)/10.;z=kes_[jj][1];U.append(u_(x,z) if z<Z(7) or 1 else 0)
            s.q(Q[::-1],U[::-1])
    ar=lambda y,z:s.u('arka',(1570-y/HW*152-1405)/330.,(float(np.interp((Z(0)-z)/(Z(0)-Z(182)),[0,1],[533,818]))-520)/430.)
    for g,x in((-1,xa),(1,xb)):
        if kuyruk and g>0: continue
        P=[(x,y,z) for y,z in kes_];P=P if g<0 else P[::-1];s.q(P,[ar(p[1],p[2]) for p in P])
        xe=X(127) if g<0 else X(1607)
        for i in range(3): e=[.62,.56,.62][i];a0=x+(xe-x)*i/3;a1=x+(xe-x)*(i+1)/3;kutu(s,(min(a0,a1),-e,.98),(max(a0,a1),e,3.35),{('x-' if g<0 else 'x+'):('arka',(1500-1405)/330.,(565-520)/430.,(1640-1405)/330.,(815-520)/430.)},'koruk')
        kutu(s,(min(xe,xe+g*.30),-.13,.72),(max(xe,xe+g*.30),.13,1.0),{},'kop')
    kutu(s,(xa,-1.36,Z(188)),(xb+(.9 if kuyruk else 0),1.36,Z(182)),{},'altk')
    w=lambda x0,r0,x1,r1:{'y-':('alt',(x0-120)/1495.,(r0-178)/61.,(x1-120)/1495.,(r1-178)/61.),'y+':('alt',(x1-120)/1495.,(r0-178)/61.,(x0-120)/1495.,(r1-178)/61.)}
    kutu(s,(X(505),-1.22,Z(220)),(X(1242),1.22,Z(182)),w(505,182,1242,220),'altk')
    for x0,x1,tk in((246,488,(286,446)),(1246,1488,(1286,1446))):
        kutu(s,(X(x0),-1.24,Z(231)),(X(x1),1.24,Z(182)),w(x0,182,x1,231),'altk')
        for tx in tk:
            for g in(-1,1): torna((X(tx),g*.70,.46),(0,g,0),[(0,.02),(0,.486),(.022,.486),(.024,.46),(.13,.455),(.131,.02)],lambda a,i:('kop' if i in(1,2) else 'celik',.5+.4*math.cos(a),.2+.12*i),20)
            s.boru([(X(tx),-.72,.46),(X(tx),.72,.46)],.08,'altk',8)
    if kuyruk:                                                                 # kuyruk feneri ve yuvarlak arma
        torna((X(1560),0,Z(12)),(1,0,0),[(0,.10),(.55,.13),(.60,.13),(.60,.105),(.56,.01)],lambda a,i:('galv' if i<3 else 'beyaz',.5+.3*math.cos(a),.5),14)
        ar_=np.full((200,200,3),(52,96,206),'uint8');cv2.circle(ar_,(100,100),78,(196,226,238),-1,cv2.LINE_AA);yaz_(ar_,'HEC',45,74,155,126,(44,54,150));s.koy('arma',ar_,3890,0,60);torna((X(1597)-.02,0,1.72),(1,0,0),[(0,.30),(.07,.30),(.071,.001)],lambda a,i:('arma',.5+(.49,.49,0)[i]*math.cos(a+math.pi/2)*-1,.5-(.49,.49,0)[i]*math.sin(a+math.pi/2)*1) if i else ('koyu',.5,.5),24)
    s.yaz('SM_HV_MkDm'+ad)
KY=(38,40,42)
for ad,y0,yz,ky in(('Yolcu',123,[('HALCYON EAST COAST',650,47,1090,63,KY)],False),('Yemek',461,[('HALCYON EAST COAST',650,48,1090,64,KY)],False),('Yatak',799,[('NIGHT HERON',716,46,1022,64,(44,48,150))],False),('Gozlem',1136,[('HALCYON EAST COAST',650,47,1090,64,KY)],True)):
    if not SEC or ad in SEC: vagon(ad,y0,yz,ky)
