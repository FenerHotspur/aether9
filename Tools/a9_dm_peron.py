# PERON (sahibin 26 Aralık paftası 04, bölüm 1): 9,6 m'lik parça, istasyon meydanı ve uç rampası -> SM_HV_MkDmPeron, SM_HV_MkDmMeydan   python3 Tools/a9_dm_peron.py
# Metre; x hat boyunca, hat ortası y = 0, peron -y tarafında 1,75 m'den başlar; z = 0 peronun üstü.
import sys;sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_dm_e8.py',encoding='utf-8').read();exec(kit_[:kit_.index("S=cv2.resize(")])
G=cv2.imread(D_+'04_peron_sundurma_ambar.jpg');o=1.7173
def duzle(Q,w,h): return cv2.warpPerspective(G,cv2.getPerspectiveTransform(np.float32(Q)*o,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC)
ust=duzle([(941,184),(1307,111.5),(1430,146),(1046,238)],3000,1000);n=rg.normal(0,1,ust.shape[:2]).astype('f');ust=np.clip(ust.astype('f')+(cv2.GaussianBlur(n,(0,0),1.1)*7+cv2.GaussianBlur(n,(0,0),4)*16)[...,None],0,255).astype(np.uint8)
yanb=cv2.resize(G[round(199*o):round(247*o),round(82*o):round(830*o)],(3000,200),interpolation=cv2.INTER_CUBIC)
def yap(ad,f):
    s=bas(ad,4096);s.koy('ust',ust,0,0,225);s.koy('yanb',yanb,0,1004,225);asf=np.clip(np.float32((92,94,96))[None,None]*(1+.10*cv2.resize(rg.normal(0,1,(40,40)).astype('f'),(1000,1000),interpolation=cv2.INTER_CUBIC)[...,None]+.12*rg.normal(0,1,(1000,1000,1))),0,255);s.koy('asf',asf.astype(np.uint8),0,1210,235);s.koy('kum',np.clip(np.float32((128,160,176))[None,None]*(1+.06*cv2.resize(rg.normal(0,1,(30,30)).astype('f'),(1000,1000),interpolation=cv2.INTER_CUBIC)[...,None]+.09*rg.normal(0,1,(1000,1000,1))),0,255).astype(np.uint8),1004,1210,240);f(s);s.yaz('SM_HV_'+ad)
W0,W1=1.75,5.75
def peron(s):
    L=9.6;s.q([(0,-W0,0),(0,-W1,0),(L,-W1,0),(L,-W0,0)][::-1],[s.u('ust',0,.995),s.u('ust',0,0),s.u('ust',.998,0),s.u('ust',.998,.995)][::-1]);s.q([(L,-W0,0),(0,-W0,0),(0,-W0,-.34),(L,-W0,-.34)],[s.u('yanb',*q) for q in((.998,0),(0,0),(0,1),(.998,1))]);s.q([(L,-W0,0),(0,-W0,0),(0,-W0,-.34),(L,-W0,-.34)][::-1],[s.u('yanb',*q) for q in((.998,0),(0,0),(0,1),(.998,1))][::-1])
yap('MkDmPeron',peron)
def meydan(s):
    # 0..106 m boyunca, peronun arkasından 40 m derine; uçlarda ve arkada orman zeminine iner (-.90)
    xs=[-7,0]+[9.6*i for i in range(1,12)]+[112.6];ys=[W1,8.6,18.2,24,30,36,42]
    zz=lambda x,y:-.90 if x<-1 or x>106.5 or y>41 else 0.
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            a,b,c,d=xs[i],xs[i+1],ys[j],ys[j+1];kn=i==0 or i==len(xs)-2 or j==len(ys)-2;ad='kum' if kn else 'ust' if ys[j]<18 else 'asf'
            u=lambda x,y:s.u(ad,(x-a)/(b-a)*.96+.02,(y-c)/(d-c)*(.78 if ad=='ust' else .96)+.01);P=[(a,-c,zz(a,c)),(b,-c,zz(b,c)),(b,-d,zz(b,d)),(a,-d,zz(a,d))];s.q(P[::-1],[u(a,c),u(b,c),u(b,d),u(a,d)][::-1])
    for x,x2 in((0,-7),(105.6,112.6)):                                           # peronun ucundaki rampa
        P=[(x,-W0,0),(x,-W1,0),(x2,-W1,-.90),(x2,-W0-1.2,-.90)];P=P if x>50 else P[::-1];U=[s.u('kum',*q) for q in((0,0),(0,1),(1,1),(1,0))];s.q(P,U if x>50 else U[::-1])
yap('MkDmMeydan',meydan)
