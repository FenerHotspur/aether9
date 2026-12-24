# ITV-01 uçuş güvertesinin sahibin resimlerine göre yapılmış parçaları: koltuk, çift ekranlı terminal, şalter ve lamba panoları.
# a9_iv_mesh.py içinden exec edilir (k, lathe, boru, kure, serit, mesh, kose hazır; metre). Canlı yüzler IV_Canli: uv = 1024x512 çizim yüzeyi.
import importlib.util as _iu
_s=_iu.spec_from_file_location('ivd',os.path.join(BURA,'a9_iv_ares_doku.py'));_d=_iu.module_from_spec(_s);_s.loader.exec_module(_d);AR,PPM=_d.R,_d.PPM
DERI,ARES,CANLI,CELIK='IV_Deri','IV_Ares','IV_Canli','IV_Celik'
def yuz(M,w,h,uv,m,bom=0.,n=1):                                                                  # yerel XY yüzü; bom: ekran bombesi
    V=[];F=[];U=[];x,y,q,r,X,Y=uv
    for j in range(n+1):
        for i in range(n+1): u,v=i/n,j/n;V.append(tuple(M@Vector(((u-.5)*w,(v-.5)*h,bom*(1-(2*u-1)**2)*(1-(2*v-1)**2)))))
    for j in range(n):
        for i in range(n): F.append((j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i));U.append([((x+q*a)/X,1-(y+r*(1-b))/Y) for a,b in((i/n,j/n),((i+1)/n,j/n),((i+1)/n,(j+1)/n),(i/n,(j+1)/n))])
    o=mesh('y%d'%random.randrange(9**9),V,F,U,0,[m],smooth=n>1);o['ic']=list(M@Vector((0,0,.6)));return o
def at(ad): return (*AR[ad],2048.,1024.)
def rt(x,y,w,h): return (x,y,w,h,1024.,512.)
def yer(o,M): o.matrix_world=M@o.matrix_world;return o
def vida(M,r=.0052): yer(lathe('v%d'%random.randrange(9**9),[(.0001,.0030,0),(r*.8,.0030,.4),(r,.0018,.6),(r,0,1)],10,[CELIK]),M)
def levhaA(M,ad,w=None,h=None):                                                                    # ayrı panel: pahlı gövde, dokulu yüz, dört vida
    x,y,q,r=AR[ad];w=w or q/PPM;h=h or r/PPM;o=k((0,0,0),(w,h,.012),'IV_Pano',pah=.003);o.matrix_world=M@T(0,0,.001);yuz(M@T(0,0,.0074),w-.005,h-.005,at(ad),ARES)
    for a in(-1,1):
        for b in(-1,1): vida(M@T(a*(w/2-.011),b*(h/2-.011),.0074))
def tumblr(M,ac=1,kafes=True):
    yer(lathe('n%d'%random.randrange(9**9),[(.0001,.0045,0),(.0085,.0045,.4),(.0100,.0030,.6),(.0100,0,1)],6,[CELIK]),M);a=.44*ac;d=Vector((0,S(a),C(a)));p=Vector((0,0,.003))
    boru(M@p,M@(p+d*.020),.0026,CELIK,8);kure(M@(p+d*.022),.0044,CELIK,8)
    if kafes:
        for s in(-1,1): P=[Vector((s*.0235,-.024,0)),Vector((s*.0235,-.021,.019)),Vector((s*.0235,.021,.019)),Vector((s*.0235,.024,0))];[boru(M@a_,M@b_,.0022,CELIK,6) for a_,b_ in zip(P,P[1:])];[kure(M@q_,.0022,CELIK,6) for q_ in P[1:3]]
def topuz(M,a,r=.021):
    yer(lathe('t%d'%random.randrange(9**9),[(.0001,.018,0),(r*.80,.018,.3),(r*.92,.015,.5),(r,.004,.8),(r*1.08,0,1)],22,[KOYU]),M);R_=M@Matrix.Rotation(-a,4,'Z');o=k((0,0,0),(r*.62,r*1.9,.014),KOYU,pah=.003);o.matrix_world=R_@T(0,0,.020);o=k((0,0,0),(.0022,r*.85,.001),KREM,pah=0);o.matrix_world=R_@T(0,r*.48,.0272)
def kapakli(M):                                                                                   # kırmızı koruma kapağı
    o=k((0,0,0),(.026,.060,.010),KOYU,pah=.002);o.matrix_world=M@T(0,0,.004);o=k((0,0,0),(.024,.056,.022),KIR,pah=.005,seg=3);o.matrix_world=M@T(0,-.002,.020)@Matrix.Rotation(.06,4,'X');[boru(M@Vector((s*.012,.026,.014)),M@Vector((s*.016,.026,.014)),.005,CELIK,10) for s in(-1,1)]
def salterler(M,ad,durum):
    levhaA(M,ad);[tumblr(M@T((i-2)*57./PPM,-(109-88)/PPM,.0074),d) for i,d in enumerate(durum)]
def secici(M,acilar): levhaA(M,'KN');[topuz(M@T((62+i*114-176)/PPM,-(100-88)/PPM,.0074),a) for i,a in enumerate(acilar)]
def kritik(M): levhaA(M,'KR');[kapakli(M@T((u-88)/PPM,-(92-88)/PPM,.0074)) for u in(48,128)]
def lambalar(M):                                                                                    # 6x2 ışıklı düğme; içindeki yazı ve ışık oyundan çizilir
    levhaA(M,'LP')
    for j in range(2):
        for i in range(6): N=M@T((i-2.5)*.0755,.029-j*.064,.0074);o=k((0,0,0),(.066,.052,.012),KOYU,pah=.004);o.matrix_world=N@T(0,0,.004);yuz(N@T(0,0,.0108),.056,.042,rt(8+i*168,320+j*92,160,84),CANLI,.002,4)
def crt(M,bolge,isim):                                                                              # terminal: derin çerçeve, bombeli tüp, isim levhası, parlaklık düğmesi
    w,h=.440,.400;yz=lambda a,b,r,z:[tuple(M@Vector((y_,z_+.022,z))) for y_,z_ in kose(a,b,r)]
    dis=[tuple(M@Vector((y_,z_,z))) for z in(-.02,) for y_,z_ in kose(w,h,.020)]
    L_=[dis,[tuple(M@Vector((y_,z_,.030))) for y_,z_ in kose(w,h,.020)],[tuple(M@Vector((y_,z_,.034))) for y_,z_ in kose(w-.010,h-.010,.018)],yz(.372,.286,.030,.034),yz(.330,.246,.026,.012)]
    o=serit(L_,'IV_Pano');o['ic']=list(M@Vector((0,0,.8)));yuz(M@T(0,.022,.009),.330,.246,bolge,CANLI,.012,10)
    [vida(M@T(a*(w/2-.018),b*(h/2-.018),.034),.0085) for a in(-1,1) for b in(-1,1)];[vida(M@T(a*(w/2-.018),b*.07,.034),.005) for a in(-1,1) for b in(-1,1)]
    x,y,q,r=AR[isim];o=k((0,0,0),(.130,.026,.003),ALU,pah=.001);o.matrix_world=M@T(-.10,-.160,.0355);yuz(M@T(-.10,-.160,.0372),.128,.024,at(isim),ARES);topuz(M@T(.125,-.160,.034),.5,.013);tumblr(M@T(.060,-.160,.034),1,False)
def koltukA(x,y):                                                                                    # siyah deri, metal yan levhalar, beş noktalı kemer (resim 07)
    zf=-H1/2+.09;E=lambda c,s_,m,r=(0,0,0),p=.03,g=4:k((x+c[0],y+c[1],zf+c[2]),s_,m,r,p,g)
    for s in(-1,1):                                                                                 # raylar, ayaklar, makas
        E((.02,s*.21,.03),(.62,.045,.030),CELIK,p=.004,g=2);[E((dx,s*.21,.055),(.09,.030,.045),CELIK,p=.005,g=2) for dx in(-.24,.27)];[vida(Matrix.Translation((x+dx,y+s*.21,zf+.046)),.010) for dx in(-.17,.20)]
        boru((x-.20,y+s*.205,zf+.07),(x+.10,y+s*.205,zf+.33),.013,CELIK);boru((x+.24,y+s*.195,zf+.07),(x-.06,y+s*.195,zf+.33),.013,CELIK)
        E((.03,s*.245,.375),(.52,.014,.085),CELIK,p=.004,g=2);[vida(Matrix.Translation((x-.18+i*.10,y+s*.252,zf+.375))@Matrix.Rotation(-s*pi/2,4,'X'),.007) for i in range(5)]
        E((-.27,s*.245,.46),(.17,.016,.22),CELIK,(0,-.15,0),.03,3);yer(lathe('mf%d'%random.randrange(9**9),[(.0001,.012,0),(.030,.012,.4),(.044,.006,.6),(.044,0,1)],20,[ALU]),Matrix.Translation((x-.25,y+s*.253,zf+.44))@Matrix.Rotation(-s*pi/2,4,'X'))
        E((-.385,s*.232,.80),(.055,.016,.58),CELIK,(0,-.20,0),.004,2)
        E((.06,s*.165,.475),(.50,.135,.125),DERI,(0,-.07,0),.050,5)                              # bacak yastıkları
        E((-.292,s*.178,.82),(.150,.115,.60),DERI,(0,-.20,0),.045,5)                             # yan destek
    E((.02,0,.405),(.50,.47,.025),CELIK,p=.004,g=2);E((.03,0,.452),(.48,.215,.090),KUMAS,(0,-.07,0),.024,3);E((-.40,0,.80),(.025,.46,.62),CELIK,(0,-.20,0),.004,2)
    for i in range(4): E((-.295-i*.0295,0,.585+i*.145),(.095,.255,.140),KUMAS,(0,-.20,0),.022,3)
    E((-.40,0,1.105),(.080,.400,.070),DERI,(0,-.20,0),.030,4);E((-.465,0,1.17),(.022,.11,.12),CELIK,(0,-.20,0),.004,2);E((-.455,0,1.295),(.110,.300,.175),DERI,(0,-.20,0),.045,5);E((-.515,0,1.290),(.030,.310,.165),CELIK,(0,-.20,0),.006,2)
    def kemer(P,g=.046):
        P=[Vector((x+a,y+b,zf+c_)) for a,b,c_ in P];V=[];n=len(P)
        for i,p in enumerate(P): t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized();q=Vector((0,1,0));q=(q-t*q.dot(t)).normalized() if abs(t.y)<.9 else Vector((1,0,0));V.append((p-q*g/2,p+q*g/2))
        for i in range(n-1): o=mesh('km%d'%random.randrange(9**9),[tuple(V[i][0]),tuple(V[i][1]),tuple(V[i+1][1]),tuple(V[i+1][0])],[(0,1,2,3),(3,2,1,0)],[[(0,0),(1,0),(1,1),(0,1)]]*2,0,['IV_Kemer'],smooth=False)
    for s in(-1,1):
        kemer([(-.40,s*.10,1.150),(-.352,s*.105,1.120),(-.290,s*.100,.95),(-.232,s*.080,.74),(-.180,s*.030,.565)]);kemer([(-.26,s*.235,.455),(-.225,s*.165,.555),(-.170,s*.035,.545)]);o=k((x-.262,y+s*.092,zf+.86),(.008,.060,.040),ALU,(0,-.20,0),.002);o=k((x-.215,y+s*.13,zf+.562),(.030,.010,.050),ALU,(0,.5,0),.002)
    kemer([(-.150,0,.545),(-.02,0,.512),(.12,0,.508)],.040);yer(lathe('tk',[(.0001,.022,0),(.020,.022,.3),(.034,.014,.6),(.036,0,1)],24,[ALU]),Matrix.Translation((x-.172,y,zf+.548))@Matrix.Rotation(.75,4,'Y'));o=k((0,0,0),(.052,.012,.008),CELIK,pah=.002);o.matrix_world=Matrix.Translation((x-.160,y,zf+.568))@Matrix.Rotation(.75,4,'Y')
def orta(M):
    M=M@T(0,0,.007);crt(M@T(-.225,.062,.0),rt(0,0,408,304),'N1');crt(M@T(.225,.062,.0),rt(416,0,408,304),'N2')
    lambalar(M@T(0,-.212,.004)) if 0 else None
    [salterler(M@T(s*.605,.150,.004),a,d) for s,a,d in((-1,'SW1',(1,1,1,1,-1)),(1,'SW3',(1,1,-1,1,1)))];secici(M@T(-.605,-.030,.004),(.35,-.6,.0));kritik(M@T(.525,-.030,.004));topuz(M@T(.665,-.030,.004),.8,.019)
    lambalar(M@T(0,-.222,.004))
def yan(M):
    M=M@T(0,0,.007);s=1 if (M@Vector((0,0,0))).y>0 else -1
    if s<0: salterler(M@T(-.33,.15,.004),'SW2',(1,1,1,1,1));secici(M@T(.02,.15,.004),(-.35,.2,.6));crt(M@T(.30,-.02,0) if 0 else M@T(.33,.0,0),rt(0,0,408,304),'N1');levhaA(M@T(-.25,-.08,.004),'N3',.33,.076)
    else: crt(M@T(-.33,.0,0),rt(416,0,408,304),'N2');salterler(M@T(.02,.15,.004),'SW2',(1,1,1,1,1));secici(M@T(.36,.15,.004),(.2,.5,-.4));levhaA(M@T(.18,-.08,.004),'PR',.382,.118)
