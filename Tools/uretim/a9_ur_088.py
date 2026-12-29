"""A9_SPACE_088 paraşüt bağlantı göbeği, sahibin resminden (Kaynak_Varliklar/Uzay/Kurtarma_sahip/088). Ölçek: kolon 5 cm kabul edildi, öteki ölçüler resimdeki orandan."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from a9_ur import *
Q=.00067;X=lambda x,y,d=0.:V(((x-348)*Q,d,(560-y)*Q+.12))
CEL=(.36,.345,.32)
def kur():
    mal=dict(plaka=malzeme('plaka',CEL,.34,1.,('halka',900.,-.21),.08,cizik=.5,olcek=3,kirk=.18),dovme=malzeme('dovme',(.29,.275,.25),.42,1.,None,.14,cizik=.35,olcek=4,kirk=.4,kab=2.),firca=malzeme('firca',CEL,.32,1.,('firca',40.,1400.),.08,cizik=.4,olcek=3,kirk=.2),
        kolon=malzeme('kolon',(.47,.125,.042),.86,0.,('dokuma',.0021,.0042,.0062,(.62,.55,.42)),.14,olcek=3,kirk=.25),iplik=malzeme('iplik',(.60,.52,.38),.85,0.,('halat',.0011,.004),olcek=4),tel=malzeme('tel',(.33,.32,.29),.38,1.,('teltel',.0026,.022),olcek=4),pirinc=malzeme('pirinc',(.42,.28,.11),.35,1.,None,olcek=4))
    g=Parca('SM_A9_SPACE_088_Gobek');N=V((0,1,0))
    def pim(p,r,b,nes=g,yo=1.6):      # eksen y; başlı pim, ucunda kopilya
        nes.torna([(0,-b/2-.006),(r*1.45,-b/2-.006),(r*1.6,-b/2-.004),(r*1.6,-b/2),(r,-b/2),(r,b/2+.007),(r*.85,b/2+.009),(0,b/2+.009)],'dovme',20,p,(0,1,0),yo)
    def kopilya(p,ek,r,nes=g):
        ek=V(ek).normalized();y=V((0,1,0));o=V(p);nes.boru([o-ek*r*1.1,o+ek*r*1.1,o+ek*(r*1.1+.006)+y*.0032,o+ek*(r*1.1+.011)+y*.002,o+ek*(r*1.1+.012)-y*.0012,o+ek*(r*1.1+.006)-y*.0032,o+ek*r*1.1-y*.0004],.0011,'firca',6);[nes.boru([o-ek*r*1.0,o-ek*(r*1.1+.004)+y*s*.001,o-ek*(r*1.1+.010)+y*s*.006],.0010,'firca',6) for s in(-1,1)]
    # üçgen plaka: köşeleri pimlerin çevresinde yuvarlak; üç kolon yuvası
    Pk=[(348,318),(268,468),(428,468)];rr=39;H=[]
    for (cx,cy),(a0,a1) in zip(Pk,((205,335),(335-240,215),(-35,85))):
        a0,a1=(205,335) if cy<400 else ((85,205) if cx<348 else (-25,95));H+=[(cx+rr*C(math.radians(a)),cy+rr*S(math.radians(a))) for a in np.linspace(a0,a1,14)]
    m=np.mean(H,0);H.sort(key=lambda q:math.atan2(q[1]-m[1],q[0]-m[0]))
    def yuva(cx,cy,w,h,a,r=5):
        L=[];a=math.radians(a)
        for sx,sy,b in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): L+=[(sx*(w/2-r)+r*C(math.radians(b+t)),sy*(h/2-r)+r*S(math.radians(b+t))) for t in(0,30,60,90)]
        return [(cx+x*C(a)-y*S(a),cy+x*S(a)+y*C(a)) for x,y in L]
    xz=lambda L:[((x-348)*Q,(560-y)*Q+.12) for x,y in L];dai=lambda c,r:[(c[0]+r*C(t*pi/10),c[1]+r*S(t*pi/10)) for t in range(20)]
    g.levha(xz(H),[xz(yuva(348,482,80,14,0)),xz(yuva(285,386,54,15,-62)),xz(yuva(411,386,54,15,62))]+[xz(dai(c,13)) for c in Pk],.016,'plaka',1.5,lambda q:V((q.x,-q.z,q.y)),.0014)
    def kol(a,b,gen,d,kal=.007,ac=.0):      # iki yanaklı bağlantı kolu a pimi -> b pimi
        A,B=V(a),V(b);t=(B-A);L=t.length;t.normalize();u=V((0,1,0)).cross(t)
        for s in(-1,1):
            dl=[(gen/2*C(q),gen/2*S(q)) for q in np.linspace(pi/2,3*pi/2,14)]+[(L+gen/2*.92*C(q),gen/2*.92*S(q)) for q in np.linspace(-pi/2,pi/2,14)];g.levha(dl,[[(.0088*C(q*pi/9),.0088*S(q*pi/9)) for q in range(18)]],kal,'firca',1.4,lambda q,s=s:A+t*q.x+u*q.y+V((0,s*(d+kal/2),0))+V((0,q.z,0)),.0012)
    def anahtar(nes,p,yon,gen,boy,r,govde='dovme',kop=1):      # U kilit: pim p'de, kavis yon tarafına
        p=V(p);t=V(yon).normalized();u=V((0,1,0)).cross(t);y=V((0,1,0));L=[];w=gen/2
        L=[p-t*.004+u*w]+[p+t*(boy-w)*k/4+u*w for k in range(5)]+[p+t*(boy-w)+t*w*S(a)+u*w*C(a) for a in np.linspace(.0,pi,17)[1:-1]]+[p+t*(boy-w)*k/4-u*w for k in range(4,-1,-1)]+[p-t*.004-u*w];nes.boru(L,r,'dovme',14,yo=1.5)
        for s in(-1,1): nes.torna([(0,-r*1.25),(r*1.35,-r*1.25),(r*1.55,-r),(r*1.55,r),(r*1.35,r*1.25),(0,r*1.25)],'dovme',20,p+u*s*w,u,1.5)
        nes.torna([(0,-w-r*2.2),(r*1.05,-w-r*2.2),(r*1.2,-w-r*1.9),(r*1.2,-w-r*1.2),(r*.82,-w-r*1.2),(r*.82,w+r*2.4),(0,w+r*2.5)],'dovme',18,p,u,1.5)
        if kop: o=p+u*(w+r*1.95);nes.boru([o-t*.006,o+t*.006,o+t*.012+y*.003,o+t*.017,o+t*.012-y*.003,o+t*.006],.0011,'firca',6);[nes.boru([o-t*.005,o-t*.012+y*q*.0045],.001,'firca',6) for q in(-1,1)]
    ust=X(348,200);kol(X(348,318),ust,50*Q,.0085);pim(X(348,318),.0085,.036);kopilya(X(348,318)+N*.0215,(-.5,0,.86),.0085)
    al=[(X(268,468),X(185,520)),(X(428,468),X(511,520))]
    for (a,b),s in zip(al,(-1,1)): kol(a,b,46*Q,.0085);pim(a,.0085,.036);kopilya(a+N*.0215,(s*.35,0,.94),.0085)
    # kolon halkaları: yuvadan geçip iki kat iner; kutu dikişi gerçek iplik
    def kolon(tepe,dip,gen,k=.0021,yo=1.3,kalin=.006):
        A,B=V(tepe),V(dip);t=(B-A);L=t.length;t.normalize();y=V((0,1,0));u=y.cross(t);w=[];
        for a in np.linspace(pi,0,9): w.append((-S(a)*.0075,C(a)*.0105))
        w+=[(L*f,.0105+(kalin-.0105)*min(1,f*3)) for f in np.linspace(.08,.86,10)]
        for a in np.linspace(0,pi,11): w.append((L*.90+S(a)*.012,C(a)*.0105))
        w+=[(L*f,-(.0105+(kalin-.0105)*min(1,f*3))) for f in np.linspace(.86,.08,10)]
        n=len(w);s_=[0.]
        for i in range(n): a,b=w[i],w[(i+1)%n];s_.append(s_[-1]+math.hypot(a[0]-b[0],a[1]-b[1]))
        def F(i,j,dis): 
            a=w[i%n];b,c=w[(i+1)%n],w[(i-1)%n];tx,ty=b[0]-c[0],b[1]-c[1];q=math.hypot(tx,ty);nx,ny=ty/q,-tx/q;nx,ny=-nx,-ny;q=(j/6-.5)*gen;inc=1-.35*abs(j/6-.5)**6*64*.0;return A+t*(a[0]+nx*k*dis*.5)+y*(a[1]+ny*k*dis*.5)+u*q
        for dis in(1,-1):
            v=[F(i,j,dis) for i in range(n) for j in range(7)];f=[];uu=[]
            for i in range(n):
                for j in range(6):
                    q=(i*7+j,((i+1)%n)*7+j,((i+1)%n)*7+j+1,i*7+j+1);r=[(s_[i],(j/6-.5)*gen),(s_[i+1],(j/6-.5)*gen),(s_[i+1],((j+1)/6-.5)*gen),(s_[i],((j+1)/6-.5)*gen)];f.append(q if dis<0 else q[::-1]);uu.append(r if dis<0 else r[::-1])
            g.ekle(v,f,uu,'kolon',yo)
        for j in(0,6):
            v=[F(i,j,d) for i in range(n) for d in(1,-1)];f=[];uu=[]
            for i in range(n): q=(i*2,((i+1)%n)*2,((i+1)%n)*2+1,i*2+1);f.append(q if j else q[::-1]);r=[(s_[i],gen/2),(s_[i+1],gen/2),(s_[i+1],gen/2+k),(s_[i],gen/2+k)];uu.append(r if j else r[::-1])
            g.ekle(v,f,uu,'kolon',yo)
        return A,t,u,y,L
    A,t,u,y,L=kolon(X(348,488),X(348,655),77*Q)
    for s in(-1,1):
        z=lambda a,b:A+t*a+u*b+y*s*(.006+.0021/2+.0004);a0,a1,b=L*.34,L*.76,.0175;k=[(a0,-b),(a0,b),(a1,b),(a1,-b)]
        for p,q in((0,1),(1,2),(2,3),(3,0),(0,2),(1,3)):
            P0,P1=V(z(*k[p])),V(z(*k[q]));n=max(3,int((P1-P0).length/.0052))      # tek tek ilmek
            for i in range(n): a,b2=P0.lerp(P1,(i+.10)/n),P0.lerp(P1,(i+.90)/n);m2=(a+b2)/2+y*s*.0007;g.boru([a-y*s*.0008,a.lerp(m2,.4)+y*s*.0003,m2,b2.lerp(m2,.4)+y*s*.0003,b2-y*s*.0008],.00075,'iplik',5,uc=False,yo=.8)
    # kesici kapsüller: gövde, iki yarım kelepçe, cıvata, ateşleme teli
    for s,(a,b),(ya,yb) in((-1,(238,296),(198,398)),(1,(458,296),(498,398))) and []: pass
    for s in(-1,1):
        T_=X(348+s*110,288);D_=X(348+s*150,400);e=(D_-T_).normalized();u=V((0,1,0)).cross(e);L=(D_-T_).length
        g.torna([(0,0),(.0150,0),(.0168,.0015),(.0168,L*.60),(.0150,L*.615),(.0150,L*.86),(.0158,L*.87),(.0158,L*.94),(.0135,L*.96),(.0060,L*.962),(.0052,L*1.12),(.0042,L*1.13),(.0042,L*1.22),(0,L*1.22)],'firca',36,T_,e,1.5)
        o=T_+e*L*.46;g.torna([(.0169,-.013),(.0205,-.013),(.0205,.013),(.0169,.013)],'firca',36,o,e,1.5)
        for q in(-1,1):
            for d in(-1,1): g.kutu(o+u*q*.0275+V((0,d*.0045,0)),(.017,.0055,.026),'firca',1.5,Matrix((u*q,V((0,1,0)),e*-q)).transposed())
            c=o+u*q*.0290;g.torna([(0,-.0125),(.0052,-.0125),(.0052,-.008),(.0028,-.008),(.0028,.012),(0,.012)],'dovme',6,c,(0,1,0),2.);g.torna([(0,.0075),(.0052,.0075),(.0052,.012),(0,.012)],'dovme',6,c,(0,1,0),2.)
        ic=o-u*s*(-1)*.034 if 0 else (o+u*.034 if (o+u*.034-X(348,400)).length<(o-u*.034-X(348,400)).length else o-u*.034);kolon(ic.lerp(X(348+s*63,386),1.),ic,40*Q,.0019,1.2,.0045)
        b=al[0 if s<0 else 1][1];yo2=(b-al[0 if s<0 else 1][0]).normalized();uc_=b+yo2*.018+V((-s*0,0,.018));bas=D_+e*L*.20;g.boru([bas,bas+e*.02,bas.lerp(uc_,.55)+V((s*.004,0,0)),uc_],.0026,'tel',10,yo=1.5);[g.boru([uc_+V((.0095*C(q),j*.0045,.0095*S(q)))+yo2*.0 for q in np.linspace(0,2*pi,15)[:-1]],.0014,'tel',6,True,yo=1.) for j in(-1,0,1)]
    nes=[g];anahtar(g,ust,(0,0,1),56*Q,112*Q,.0078)
    for (a,b) in al: anahtar(g,b,(b-a),56*Q,78*Q,.0078)
    # alt kilit ayrı parça: pimi çıkar, kolon serbest kalır (oyunda E)
    k=Parca('SM_A9_SPACE_088_Kilit',X(348,735));anahtar(k,X(348,735),(0,0,1),78*Q,98*Q,.0085,kop=0);nes.append(k)
    p=Parca('SM_A9_SPACE_088_Kopilya',X(348,735)+V((.034+.0085*1.95,0,0)));o=p.o;p.boru([o-V((0,0,.007)),o+V((0,0,.007)),o+V((0,.003,.014)),o+V((0,0,.020)),o+V((0,-.003,.014)),o+V((0,0,.007))],.0012,'firca',6);[p.boru([o-V((0,0,.006)),o+V((0,q*.0045,-.014))],.0011,'firca',6) for q in(-1,1)];nes.append(p)
    ob=[q.nesne(mal) for q in nes];cx=[ucx(ob[0],0,kutu8(X(348,410),(.20,.036,.15))),ucx(ob[0],1,kutu8(X(348,200)+V((0,0,.03)),(.055,.03,.10))),ucx(ob[0],2,kutu8(X(200,530),(.075,.03,.07))),ucx(ob[0],3,kutu8(X(496,530),(.075,.03,.07))),ucx(ob[0],4,kutu8(X(348,575),(.052,.024,.11))),ucx(ob[1],0,kutu8(X(348,700),(.09,.03,.09)))];return ob,cx,mal
KART=dict(id='A9_SPACE_088',ad='Paraşüt bağlantı göbeği ve kesiciler',kaynak_resim='Kaynak_Varliklar/Uzay/Kurtarma_sahip/088_parasut_baglantisi.jpg',donem='1960-1969')
if __name__=='__main__': calis('A9_SPACE_088',kur,KOK+'/Kaynak_Varliklar/Uretim/A9_SPACE_088',KART,[(0,4,(0,0,0),5.2,75),(32,18,(0,0,0),5.2,75),(-20,15,(.0,0,-.35),1.9,75)],int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 4096)
