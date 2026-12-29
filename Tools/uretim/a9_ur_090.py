"""A9_SPACE_090 kurtarma sepeti, sahibin resminden (Kurtarma_sahip/090). Ölçek: üst çember, bugün satılan 2-3 kişilik kurtarma ağının 50 inçlik (1,27 m) genişliğine oturtuldu; 1960'ların ölçüsü bulunamadı, tahmindir."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from a9_ur import *
RU,RA,ZU,ZA=.555,.450,.80,.035;RD=lambda z:RA+(RU-RA)*(z-ZA)/(ZU-ZA)
P3=lambda a,z,d=0.:V(((RD(z)+d)*C(a),(RD(z)+d)*S(a),z))
def kur():
    CE=(.36,.345,.315)
    mal=dict(celik=malzeme('celik',CE,.38,1.,('firca',30.,500.),.12,cizik=.5,olcek=1.5,kirk=.35,kir=(.16,.085,.04)),taban=malzeme('taban',(.38,.36,.33),.46,1.,None,.16,cizik=.7,olcek=2,kirk=.5,kir=(.17,.10,.055),kab=2),halat=malzeme('halat',(.55,.475,.35),.90,0.,('halat',.0062,.030),.16,olcek=2,kirk=.35),sari=malzeme('sari',(.62,.375,.035),.50,0.,('bez',.0016,5.,.0011),.10,cizik=.25,olcek=1.5,kirk=.22,kir=(.22,.14,.05)),
        serit=malzeme('serit',(.40,.265,.055),.88,0.,('dokuma',.0028,.0050,0,None),.12,olcek=3),tel=malzeme('tel',(.30,.29,.265),.42,1.,('teltel',.0055,.045),olcek=2),dovme=malzeme('dovme',(.27,.26,.24),.44,1.,None,.16,cizik=.3,olcek=3,kirk=.35,kab=2))
    g=Parca('SM_A9_SPACE_090_Sepet');n=64;H=8;hal=lambda r,z:[(r*C(2*pi*i/n),r*S(2*pi*i/n),z) for i in range(n)]
    g.boru(hal(RU,ZU),.0165,'celik',14,True);g.boru(hal(RA,ZA),.0165,'celik',14,True);g.boru(hal(RA+.004,.012),.012,'celik',10,True)
    for k in range(H):
        a=2*pi*k/H+pi/8*0;A,B=P3(a,ZA),P3(a,ZU);d=(B-A).normalized();g.boru([A+(B-A)*i/6 for i in range(7)],.0150,'celik',12,uc=False,yan=(-S(a),C(a),0))
        for p,s in((A,1),(B,-1)): g.torna([(.0152,.030),(.0185,.020),(.0215,.010),(.0225,.0)],'celik',14,p+d*s*.004,d*s)
    # taban: preslenmiş kabartmalı sac, gerçek delikler
    R0=RA-.012;zt=lambda r:ZA+.004+.010*math.exp(-((r-.27)/.018)**2)+.006*math.exp(-((r-.385)/.014)**2)-.004*(r>.40);hol=[(.0,.0)]+[(.145*C(q*pi/3),.145*S(q*pi/3)) for q in range(6)]+[(.335*C(q*pi/4+pi/8),.335*S(q*pi/4+pi/8)) for q in range(8)]
    # sac, delikleri açık halka ızgarasından: delik çevresindeki hücreler deliğe oturur
    def sac(z0,ters):
        # halkalar arası parçalar: deliksiz bölgeler torna, delikli bölgeler düz levha
        rr=[(.185,zt(.185)-ZA+z0)]+[(r,zt(r)-ZA+z0) for r in np.linspace(.225,.300,12)];rr2=[(r,zt(r)-ZA+z0) for r in np.linspace(.370,R0,9)];[g.torna(q if not ters else q[::-1],'taban',72,(0,0,0)) for q in(rr,rr2)]
    sac(ZA,0);sac(ZA-.003,1)
    dai=lambda r,N,x=0,y=0:[(x+r*C(2*pi*i/N),y+r*S(2*pi*i/N)) for i in range(N)]
    g.levha(dai(.1855,72),[dai(.0125,16,x,y) for x,y in hol[:7]],.003,'taban',1.,lambda q:q+V((0,0,ZA+.0025)),.0004);g.levha(dai(.3705,72),[dai(.2995,72)]+[dai(.0125,16,x,y) for x,y in hol[7:]],.003,'taban',1.,lambda q:q+V((0,0,ZA+.0035)),.0004)
    for k in range(4): a=pi*k/4;g.kutu((0,0,ZA-.012),(2*(RA-.004),.030,.012),'celik',.7,Matrix.Rotation(a,3,'Z'))
    # ağ: iki yönde dolanan halat, her kesişimde düğüm
    m=28;K=7;zb,zy=ZA+.030,ZU-.030;dz=(zy-zb)/K
    ag=lambda j,i:P3(2*pi*(j/2)/m,zb+dz*i,.0165+.004)
    for s in(-1,1):
        for q in range(m):
            L=[]
            for i in range(K):
                p0,p1=ag(2*q+s*i,i),ag(2*q+s*(i+1),i+1);nd=V((p0.x,p0.y,0)).normalized()
                for f in(0,.33,.67): L.append(p0.lerp(p1,f)+nd*(s*.0035*(1 if f==0 else .2)-.006*S(pi*f))-V((0,0,.004*S(pi*f))))
            L.append(ag(2*q+s*K,K));g.boru(L,.0062,'halat',5,uc=False,yo=.62)
    for i in range(1,K):
        for q in range(m):
            p=ag(2*q+(i%2),i);nd=V((p.x,p.y,0)).normalized();t=nd.cross(V((0,0,1)));
            for s in(-1,1): e=(t*s+V((0,0,.95))).normalized();w=nd.cross(e);g.boru([p+nd*.0100*C(u)+w*.0098*S(u)+e*s*.0045*S(u*.5) for u in np.linspace(0,2*pi,7)[:-1]],.0058,'halat',4,True,yo=.55)
    for z,i in((ZA,0),(ZU,K)):      # çembere bağlanan iki sarımlı ilmekler
        for q in range(m):
            a=2*pi*(q+(.5 if i%2 else 0))/m;p=V((RD(z)*C(a),RD(z)*S(a),z));nd=V((C(a),S(a),0));t=V((-S(a),C(a),0));u=np.linspace(0,4*pi,14);g.boru([p+(nd*C(w)+V((0,0,1))*S(w))*.0225+t*(w/(4*pi)-.5)*.022 for w in u],.0060,'halat',5,uc=False,yo=.55)
            b=ag(2*q+(i%2),i);g.boru([p+nd*.022,p.lerp(b,.5)+nd*.013,b],.0060,'halat',6,uc=False,yo=.55)
    # yüzdürme yastığı: dört yay, uçları büzgülü, dikişli; ortasında kolon
    for k in range(4):
        a0,a1=2*pi*k/4+pi/4+.115,2*pi*(k+1)/4+pi/4-.115;N=54;L=[];rr=[]
        for i in range(N+1):
            f=i/N;a=a0+(a1-a0)*f;L.append(((RU+.004)*C(a),(RU+.004)*S(a),ZU+.004));e=min(f,1-f)*(a1-a0)*RU;r=.056*(1-.42*math.exp(-(e/.010)**2));r*=1-.045*math.exp(-((f-.5)*(a1-a0)*RU/.030)**4)+.010*S(i*1.9+k)*S(i*.63);rr.append(r)
        g.boru(L,rr,'sari',26,yo=1.);sg=[]
        for i in range(2,N-1): f=i/N;a=a0+(a1-a0)*f;r=rr[i]+.0006;sg.append(((RU+.004+r*C(-.35))*C(a),(RU+.004+r*C(-.35))*S(a),ZU+.004+r*S(-.35)))
        g.boru(sg,.0024,'sari',5,yo=1.2);am=(a0+a1)/2      # dikiş fitili
        def F(u,v,am=am,ek=0.): w=2*pi*v;a=am+(u-.5)*.046/RU;r=.0572+ek;return ((RU+.004+r*C(w))*C(a),(RU+.004+r*C(w))*S(a),ZU+.004+r*S(w)),(w*r,(u-.5)*.046)
        g.yuzey(lambda u,v:F(u,1-v),4,28,'serit',1.4)
        for q in(-1,1): g.yuzey(lambda u,v,q=q:F(.5+q*.5+(.0 if v<0 else 0),1-v,ek=0.) if 0 else F(u,1-v,ek=-.0025),1,28,'serit',.2) if q>0 else None
    # dört çelik halat, uçları sıkma yüksüklü; hepsi kancada toplanır
    TZ=1.455;nes=[g]
    for k in range(4):
        a=pi/4+k*pi/2;B=V((RU*C(a),RU*S(a),ZU+.018));T=V((.017*C(a),.017*S(a),TZ));d=(T-B).normalized();t=V((-S(a),C(a),0));g.boru([B+t*.022*S(w)*1+(V((0,0,1)).cross(t))*0+V((C(a),S(a),0))*0+V((0,0,-.018))+(V((C(a),S(a),0))*C(w)+V((0,0,1))*S(w))*.0215*1. for w in np.linspace(0,2*pi,17)[:-1]] if 0 else [B-V((0,0,.018))+(V((C(a),S(a),0))*C(w)+V((0,0,1))*S(w))*.0225 for w in np.linspace(0,2*pi,17)[:-1]],.0055,'tel',8,True,yo=1.4)
        U=B+d*.10;[g.boru([B+V((C(a),S(a),0))*0+t*s*.012+V((0,0,.002)),B+d*.05+t*s*.013,U+t*s*.004],.0055,'tel',8,uc=False,yo=1.4) for s in(-1,1)];g.torna([(0,0),(.0115,0),(.0128,.003),(.0128,.058),(.0115,.061),(0,.061)],'dovme',18,U-d*.012,d,1.4)
        W=T-d*.135;g.boru([U+d*.04+(W-U-d*.04)*i/8 for i in range(9)],.0055,'tel',10,uc=False,yo=1.2);g.torna([(0,0),(.0115,0),(.0128,.003),(.0128,.058),(.0115,.061),(0,.061)],'dovme',18,W-d*.012,d,1.4);u2=d.cross(t);g.boru([W+d*.045+t*s_*.0,W+d*.075+t*.011,W+d*.115+t*.014,W+d*.140+t*.008,W+d*.147,W+d*.140-t*.008,W+d*.115-t*.014,W+d*.075-t*.011,W+d*.045] if 0 else [W+d*.045,W+d*.075+u2*.011,W+d*.112+u2*.0155,W+d*.140+u2*.010,W+d*.150,W+d*.140-u2*.010,W+d*.112-u2*.0155,W+d*.075-u2*.011,W+d*.045],.0055,'tel',8,uc=False,yo=1.4)
    # kanca: kalınlığı değişen dövme gövde; fırdöndü ve mandal ayrı parça
    k=Parca('SM_A9_SPACE_090_Kanca',(0,0,TZ+.175));kp=[(0,.175,.0125),(0,.150,.0135),(-.006,.128,.0155),(-.024,.104,.0175),(-.040,.076,.0195),(-.045,.046,.0215),(-.036,.018,.0225),(-.014,.0,.0225),(.012,-.0,.0215),(.033,.013,.0190),(.045,.034,.0160),(.049,.056,.0125),(.053,.074,.0085),(.057,.084,.0040)]
    x=np.array(kp);w=np.linspace(0,len(kp)-1,40);cr=lambda c:np.array([ (lambda i,f:(lambda a,b,c_,d:.5*((2*b)+(-a+c_)*f+(2*a-5*b+4*c_-d)*f*f+(-a+3*b-3*c_+d)*f**3))(x[max(i-1,0),c],x[i,c],x[min(i+1,len(kp)-1),c],x[min(i+2,len(kp)-1),c]))(min(int(q),len(kp)-2),q-min(int(q),len(kp)-2)) for q in w]);X_,Z_,R_=cr(0),cr(1),cr(2);k.boru([(a,0,TZ-.012+b) for a,b in zip(X_,Z_)],R_,'dovme',18,yo=1.6,yan=(0,1,0));k.torna([(0,0),(.0130,0),(.0215,.004),(.0215,.020),(.0125,.022),(.0125,.040)],'dovme',28,(0,0,TZ+.150),(0,0,1),1.6)
    for s in(-1,1): k.kutu((-.003,s*.0125,TZ+.105),(.024,.005,.034),'dovme',1.6,pah=.002)
    f=Parca('SM_A9_SPACE_090_Firdondu',(0,0,TZ+.185));f.torna([(0,0),(.0245,0),(.0285,.004),(.0285,.016),(.0245,.020),(.0132,.020)],'dovme',32,(0,0,TZ+.182),(0,0,1),1.6);f.torna([(.0132,.0),(.0150,.0),(.0150,.012),(.0,.0125)],'dovme',6,(0,0,TZ+.202),(0,0,1),1.8)
    yb=[(-.024,.192)]+[(-.034,.204),(-.0365,.225),(-.036,.250)]+[(-.036*C(q),.262+.036*S(q)) for q in np.linspace(.1,pi-.1,15)]+[(.036,.250),(.0365,.225),(.034,.204),(.024,.192)];f.boru([(a,0,TZ+b) for a,b in yb],.0098,'dovme',16,yo=1.6)
    l=Parca('SM_A9_SPACE_090_Mandal',(-.001,0,TZ+.110));L=[(-.001,.110),(.016,.092),(.033,.075),(.050,.056)];l.boru([(a,0,TZ+b) for a,b in L],[.0085,.0078,.0070,.0058],'dovme',10,yo=1.8,ez=1.25,yan=(1,0,1));l.torna([(0,-.0175),(.0062,-.0175),(.0062,.0175),(0,.0175)],'dovme',16,(-.001,0,TZ+.110),(0,1,0),1.8);l.boru([(-.006+.0075*C(q),(q/(6*pi)-.5)*.016,TZ+.110+.0075*S(q)) for q in np.linspace(0,6*pi,31)],.0013,'celik',5,yo=1.4)
    nes+=[k,f,l];ob=[q.nesne(mal) for q in nes];cx=[ucx(ob[0],0,[(RA*C(q*pi/6),RA*S(q*pi/6),z) for q in range(12) for z in(0.,ZA+.006)])]
    for q in range(8):
        a,b=q*pi/4,(q+1)*pi/4;cx.append(ucx(ob[0],q+1,[((RD(z)+d)*C(c)*1.03,(RD(z)+d)*S(c)*1.03,z) for c in(a,b) for z in(ZA,ZU) for d in(0,.03)]+[((RU+d)*C(c)*1.03,(RU+d)*S(c)*1.03,ZU+.055) for c in(a,b) for d in(-.03,.055)]))
    cx.append(ucx(ob[1],0,kutu8((0,0,TZ+.07),(.12,.045,.20))));return ob,cx,mal
KART=dict(id='A9_SPACE_090',ad='Kurtarma sepeti',kaynak_resim='Kaynak_Varliklar/Uzay/Kurtarma_sahip/090_kurtarma_sepeti.jpg',donem='1960-1969')
if __name__=='__main__': calis('A9_SPACE_090',kur,KOK+'/Kaynak_Varliklar/Uretim/A9_SPACE_090',KART,[(0,4,(0,0,0),4.6,75),(30,28,(0,0,0),4.6,75),(12,8,(0,0,.62),1.1,75)],int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 4096)
