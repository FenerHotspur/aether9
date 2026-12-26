# DEMİRYOLU (sahibin 26 Aralık 22:10 paftaları): hat parçası -> Paket/Hava/SM_HV_MkDmHat.fbx + T_HV_MkDmHat.png   python3 Tools/a9_dm_hat.py
# Metre; +X hat boyu, sıfır: parçanın başı, hattın ortası, balastın üstü. Parça 9,6 m (16 travers); ray üstü z = 0,205.
import sys;sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_mk_kit.py',encoding='utf-8').read();exec(kit_[:kit_.index("if 'Dis' in AR:")])
i_=kit_.index('\ndef torna(');exec(kit_[i_:kit_.index("if 'San' in AR:")])
D_=R_+'Paketler_2612/demiryolu/asil/'
s=bas('MkDmHat',2048);I=cv2.imread(D_+'07_hat.jpg').astype('f');k_=213.;x0,x1=134,1161;yc=482
P=I[115:850,x0-20:x1+20].copy();n=1027;a=np.linspace(0,1,40)[None,:,None];T=P[:,20:20+n].copy()          # dikişsiz: sağ kenar, sol kenarın öncesine erir
T[:,n-20:]=T[:,n-20:]*(1-a[:,20:])+P[:,0:20]*a[:,20:]
T=cv2.resize(T,(1360,round(735*1360/n)),interpolation=cv2.INTER_CUBIC);H_=T.shape[0];s.koy('plan',T,0,0,225)
Y=lambda y:.0+(yc-y)/k_                                                         # pafta satırı -> metre (yukarı +y)
C=np.vstack([P[4:86,20:20+n],P[4:86,20:20+n][::-1],P[4:86,20:20+n]]);s.koy('sev',cv2.resize(C,(1360,326)),0,H_+4,235)      # balast şevi
z_=cv2.imread(R_+'Paket/Orman/T_OY_Orman_Zemin.png').astype('f');z_=np.tile(z_,(2,3,1))[:420,:1360];t_=cv2.imread(R_+'Paket/Orman/T_OY_Toprak.png').astype('f');kum=np.full((420,1360,3),(150,176,192),'f')+cv2.GaussianBlur(rg.normal(0,1,(420,1360)).astype('f'),(0,0),1.2)[...,None]*16
m_=np.clip((np.linspace(1.25,-1.6,420)[:,None]+cv2.GaussianBlur(rg.normal(0,1,(420,1360)).astype('f'),(0,0),18)*26)*2.2+.5,0,1)[...,None];s.koy('yer',kum*m_+z_*(1-m_),0,H_+334,245)      # şevin dibinde kum, dışa doğru ot
yr=round(H_+758);J=cv2.imread(D_+'07_hat.jpg');E_=cv2.imread(D_+'06_hat_donanim.jpg')
s.koy('bas',cv2.resize(J[313:329,140:640],(680,40),interpolation=cv2.INTER_CUBIC),1364,94,60)
s.koy('govde',cv2.resize(J[388:430,1360:1800],(680,90),interpolation=cv2.INTER_CUBIC),1364,0,185);s.koy('taban',cv2.resize(J[330:344,140:640],(680,40),interpolation=cv2.INTER_CUBIC),1364,138,200);s.koy('travers',cv2.resize(J[376:590,171:224],(214,860),interpolation=cv2.INTER_CUBIC),1364,182,215);s.koy('lama',kes(J,1808,388,2006,432,420,110),1582,182,190)
L=4.8;TX=[(169+35-0-x0+128.3*i-35)/n*L for i in range(8)];tw=57/n*L;r_=np.random.default_rng(3)
uvp=lambda x,y,f:s.u('plan',(1-x/L) if f else x/L,((yc-115)-y*k_)/735.)
def serit(X0,X1,y0,y1,z0,z1,f,o): s.q([(o+X0,y0,z0),(o+X1,y0,z0),(o+X1,y1,z1),(o+X0,y1,z1)],[uvp(X0 if not f else X0,y0,f),uvp(X1,y0,f),uvp(X1,y1,f),uvp(X0,y1,f)])
ty0,ty1=Y(754),Y(210);top=.045
for t in range(2):
    f=t==1;o=t*L;tx=[(L-x-tw) if f else x for x in TX];tx=sorted(tx)
    e=[0.]
    for x in tx: e+=[x,x+tw]
    e.append(L)
    for i in range(len(e)-1):
        a_,b_=e[i],e[i+1]
        if i%2==0:
            for y0,y1,za,zb in((-1.68,ty0-.02,-.03,.0),(ty0-.02,-.80,.0,.0),(-.80,0,.0,-.012),(0,.80,-.012,.0),(.80,ty1+.02,.0,.0),(ty1+.02,1.70,.0,-.03)): serit(a_,b_,y0,y1,za,zb,f,o)
        else:
            serit(a_,b_,-1.68,ty0,-.03,-.004,f,o);serit(a_,b_,ty1,1.70,-.004,-.03,f,o);dz=top+r_.uniform(-.006,.006);serit(a_,b_,ty0,ty1,dz,dz,f,o)
            q=lambda P,U:s.q(P,[s.u('travers',*u) for u in U])
            q([(o+a_,ty1,-.02),(o+a_,ty0,-.02),(o+a_,ty0,dz),(o+a_,ty1,dz)],((0,0),(0,1),(.18,1),(.18,0)));q([(o+b_,ty0,-.02),(o+b_,ty1,-.02),(o+b_,ty1,dz),(o+b_,ty0,dz)],((1,1),(1,0),(.82,0),(.82,1)))
            q([(o+a_,ty0,-.02),(o+b_,ty0,-.02),(o+b_,ty0,dz),(o+a_,ty0,dz)],((0,.99),(1,.99),(1,.93),(0,.93)));q([(o+b_,ty1,-.02),(o+a_,ty1,-.02),(o+a_,ty1,dz),(o+b_,ty1,dz)],((0,.01),(1,.01),(1,.07),(0,.07)))
    # şev ve hat boyu yeri
    for g in(-1,1):
        def yan(Y0,Z0,Y1,Z1,ad,v0,v1):
            m=4
            for i in range(m):
                a_,b_=o+L*i/m,o+L*(i+1)/m;U=[(i/m,v0),((i+1)/m,v0),((i+1)/m,v1),(i/m,v1)];U=[(1-u,v) for u,v in U] if f else U;Q=[(a_,g*Y0,Z0),(b_,g*Y0,Z0),(b_,g*Y1,Z1),(a_,g*Y1,Z1)];U=[s.u(ad,*u) for u in U];s.q(Q[::-1] if g>0 else Q[::-1],U[::-1]) if g<0 else s.q(Q,U)
        yan(1.69,-.03,2.62,-.40,'sev',0,1);yan(2.62,-.40,4.6,-.47,'yer',0,.5);yan(4.6,-.47,7.6,-.60,'yer',.5,1)
# raylar: 132 RE kesiti (mantar 76 mm, taban 152 mm, boy 181 mm; bir kısmı seletin içinde)
for y in(Y(642),Y(322)):
    y=math.copysign(.7535,y);b=top;pr=[(-.076,b+.002,'taban',0),(-.074,b+.012,'taban',.3),(-.012,b+.034,'govde',.9),(-.009,b+.105,'govde',.35),(-.036,b+.122,'govde',.2),(-.037,b+.150,'bas',0),(-.028,b+.160,'bas',.15),(.028,b+.160,'bas',.85),(.037,b+.150,'bas',1),(.036,b+.122,'govde',.2),(.009,b+.105,'govde',.35),(.012,b+.034,'govde',.9),(.074,b+.012,'taban',.3),(.076,b+.002,'taban',0)]
    for (a0,c0,t0,v0),(a1,c1,t1,v1) in zip(pr,pr[1:]):
        ad=t1 if a0<0 else t0;ad='bas' if abs(a0)<.0375 and abs(a1)<.0375 and c0>b+.14 and c1>b+.14 else ad
        if ad=='bas': v0,v1=(a0+.037)/.074,(a1+.037)/.074
        for i in range(2): s.q([(i*L,y+a0,c0),(i*L+L,y+a0,c0),(i*L+L,y+a1,c1),(i*L,y+a1,c1)][::-1],[s.u(ad,0,v0),s.u(ad,1,v0),s.u(ad,1,v1),s.u(ad,0,v1)][::-1])
    xj=4.9 if y<0 else 9.0                                                        # bağlantı: iki yüzde lama ve dört cıvata
    for g in(-1,1):
        s.q([(xj-.45,y+g*.040,b+.030),(xj+.45,y+g*.040,b+.030),(xj+.45,y+g*.022,b+.112),(xj-.45,y+g*.022,b+.112)][::g*-1 or 1],[s.u('lama',*u) for u in((0,1),(1,1),(1,0),(0,0))][::g*-1 or 1])
s.yaz('SM_HV_MkDmHat')
