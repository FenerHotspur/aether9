# Beyaz odanın eşyası (a9_ks_mesh.py içinden). Her parçanın bir işi var: 1960'ların sonu, gemiye binmeden önceki son oda. Ölçüler metre; r kolun, x kapsüle doğru.
# Oda içi yüzeyler ED_Ic* yuvalarını kullanır: ışıkları önceden hesaplanmış haritadan gelir (dış güneş girmez).
wa=-yk;iy=lambda d:wa+kap*d;ey=lambda d:yk-kap*d                          # iy: raf duvarından içeri, ey: kapsül duvarından içeri
def pahli(c,b,n,pah=.008,rz=0.):                                          # kenarı kırık kutu
    c=Vector(c);h=[q/2 for q in b];R=Matrix.Rotation(rz,3,'Z');k=lambda x,y,z:tuple(c+R@Vector((x,y,z)));X,Y_,Z_=h;p_=min(pah,X*.45,Y_*.45,Z_*.45);a=[(X-p_,Y_),(X,Y_-p_),(X,-Y_+p_),(X-p_,-Y_),(-X+p_,-Y_),(-X,-Y_+p_),(-X,Y_-p_),(-X+p_,Y_)][::-1]
    ic=[(q*(1-p_/X),w*(1-p_/Y_)) for q,w in a];H=[[k(q,w,-Z_) for q,w in ic],[k(q,w,-Z_+p_) for q,w in a],[k(q,w,Z_-p_) for q,w in a],[k(q,w,Z_) for q,w in ic]]
    for i in range(3):
        for j in range(8): g=(j+1)%8;r.yuz([H[i][j],H[i][g],H[i+1][g],H[i+1][j]],n)
    r.yuz(H[0][::-1],n,[(0,0)]*8);r.yuz(H[3],n,[(0,0)]*8)
def vida(c,n,R_=.007): c,n=Vector(c),Vector(n);r.boru(c,c+n*.003,R_,'ED_IcCelik',8);r.yuz([tuple(c+n*.0032+(n.orthogonal().normalized()*C(q*pi/4)+n.cross(n.orthogonal().normalized())*S(q*pi/4))*R_) for q in range(8)],'ED_IcCelik',[(0,0)]*8)
def kordon(a,b,sar,R_,ince,n):                                            # sarmal telefon kablosu
    a,b=Vector(a),Vector(b);d=b-a;x=d.orthogonal().normalized();y=d.normalized().cross(x);L=[]
    for i in range(sar*8+1): t=i/(sar*8);L.append(a+d*t+Vector((0,0,-.16*4*t*(1-t)))+x*R_*C(i*pi/4)+y*R_*S(i*pi/4))
    for p,q in zip(L,L[1:]): r.boru(p,q,ince,n,5)
def bavul(c,w,d,h,n,kulp=True):                                           # malzeme sandığı: kapak çizgisi, köşe demiri, iki mandal, kulp
    x,y,z=c;pahli((x,y,z+h*.36),(w,d,h*.70),n,.012);pahli((x,y,z+h*.86),(w,d,h*.27),n,.012);r.kutu((x,y,z+h*.718),(w-.012,d-.012,h*.03),'ED_IcKoyu');on=y+kap*d/2
    for s in(-1,1):
        r.kutu((x+s*w*.30,on+kap*.005,z+h*.72),(.030,.010,.060),'ED_IcCelik');r.kutu((x+s*w*.30,on+kap*.012,z+h*.745),(.020,.008,.022),'ED_IcCelik')
        for q in(.05,.95): r.kutu((x+s*(w/2-.022),on+kap*.001,z+h*q+(.018 if q<.5 else -.018)),(.050,.006,.044),'ED_IcCelik')
    if kulp: r.hat([(x-.055,on,z+h*.45),(x-.055,on+kap*.028,z+h*.42),(x+.055,on+kap*.028,z+h*.42),(x+.055,on,z+h*.45)],.006,'ED_IcKoyu',8)
def yama(c,R_,on,ge,yu,n,ust=.0,N1=14,N2=10,us=3.2):                      # kürenin üstünde yuvarlatılmış dikdörtgen yama (vizör)
    c,on=Vector(c),Vector(on).normalized();sag=Vector((0,0,1)).cross(on).normalized();G=[]
    for i in range(N1+1):
        L=[]
        for j in range(N2+1):
            u,v=2*i/N1-1,2*j/N2-1;m=max(abs(u),abs(v));k=1. if m<1e-6 else m/((abs(u)**us+abs(v)**us)**(1/us));u,v=u*k*ge,v*k*yu+ust;L.append(tuple(c+(on*(C(u)*C(v))+sag*(S(u)*C(v))+Vector((0,0,1))*S(v))*R_))
        G.append(L)
    for i in range(N1):
        for j in range(N2): r.yuz([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],n)
def migfer(c,on,ren):
    c=Vector(c);r.top(c,.150,'ED_IcBeyaz',32,20);yama(c,.1535,on,.98,.60,'ED_IcKoyu',.02);yama(c,.1560,on,.88,.50,'ED_IcCam',.02);r.halka(c+Vector((0,0,-.128)),.108,.013,'ED_IcCelik',32,8);r.halka(c+Vector((0,0,-.112)),.112,.008,ren,32,6)
    s=Vector((0,0,1)).cross(Vector(on).normalized())
    for k in(-1,1): r.boru(c+s*k*.146,c+s*k*.162,.030,'ED_IcCelik',18);r.boru(c+s*k*.162,c+s*k*.168,.018,ren,14)
def rulo(c,R_,ic,g,n,ax=(1,0,0)): c,ax=Vector(c),Vector(ax);r.boru(c-ax*g/2,c+ax*g/2,R_,n,24);r.boru(c-ax*(g/2+.001),c+ax*(g/2+.001),ic,'ED_IcKoyu',18)
# --- duvar: dolgu panellerin üst ve alt fitili, çıtçıtlar, çıta vidaları
for s in(-1,1):
    for h in(.205,1.22,2.33):
        for a,b in(((R0+.03,TA-.03),(TB+.03,R1-.03)) if s==kap else((R0+.03,R1-.03),)):
            if b-a>.2: r.boru((a,s*(YA-.010),h),(b,s*(YA-.010),h),.014,'ED_IcBeyaz',10)
    for i in range(6):
        x=R0+.02+i*(R1-R0-.04)/5
        if s==kap and TA<x<TB: continue
        for j in range(6): vida((x,s*(YA-.046),.30+j*.38),(0,-s,0))
    for i in range(20):
        x=R0+.25+i*.41
        if s==kap and TA-.05<x<TB+.05: continue
        for h in(.262,1.165,1.275,2.275): r.top((x,s*(YA-.006),h),.010,'ED_IcCelik',10,6)
# --- zemin: levha birleşim çıtaları, vidalar, ağzın önünde kauçuk paspas, eşik
for i in range(1,5):
    x=R0+i*1.64;pahli((x,0,.004),(.045,YA*2-.1,.008),'ED_IcCelik',.002)
    for j in range(8): vida((x,-1.4+j*.4,.008),(0,0,1),.006)
pahli((SH,yk-kap*.95,.008),(1.25,.46,.016),'ED_IcKoyu',.006);[r.kutu((SH-.57+i*.0475,yk-kap*.95,.018),(.018,.42,.006),'ED_IcKoyu') for i in range(25)]
pahli((R0+.02,0,.012),(.16,1.04,.024),'ED_IcCelik',.006)
for s in(-1,1): r.boru((R0+.012,s*.515,.03),(R0+.012,s*.515,2.07),.015,'ED_IcKoyu',10)
r.boru((R0+.012,-.515,2.07),(R0+.012,.515,2.07),.015,'ED_IcKoyu',10)
# --- tavan: lambaların gövdesi, tüpleri, ızgarası, borusu ve bağlantı kutusu
for i in range(3):
    x=R0+1.4+i*2.6
    for s in(-1,1): r.boru((x-.66,s*.045,YU-.118),(x+.66,s*.045,YU-.118),.016,'ED_LambaBeyaz',14);r.kutu((x+s*.715,0,YU-.095),(.035,.20,.07),'ED_IcBeyaz')
    for k in range(15): r.kutu((x-.63+k*.09,0,YU-.140),(.003,.17,.022),'ED_IcBeyaz')
    for s in(-1,1): r.kutu((x,s*.085,YU-.140),(1.30,.003,.024),'ED_IcBeyaz')
    pahli((x+1.05,0,YU-.03),(.11,.11,.05),'ED_IcCelik');[vida((x+1.05+a*.04,b*.04,YU-.056),(0,0,-1),.005) for a in(-1,1) for b in(-1,1)]
r.boru((R0+.1,0,YU-.022),(R1-.1,0,YU-.022),.013,'ED_IcCelik',12);[r.kutu((R0+.5+i*.8,0,YU-.020),(.022,.075,.036),'ED_IcCelik') for i in range(10)]
# --- temiz hava: esnek boru, kelepçeler, üfleç; ağız tarafında kablo tavası
hy=iy(.24)
for i in range(118): x=R0+.15+i*.066;r.boru((x,hy,YU-.17),(x+.033,hy,YU-.17),.108,'ED_IcCelik',22,.122);r.boru((x+.033,hy,YU-.17),(x+.066,hy,YU-.17),.122,'ED_IcCelik',22,.108)
for x in(R0+.6,R0+2.5,R0+4.4,R0+6.3,R0+7.9): r.kutu((x,hy,YU-.012),(.035,.27,.024),'ED_IcCelik');r.halka((x,hy,YU-.17),.128,.006,'ED_IcCelik',28,6,'y') if False else [r.boru((x-.012,hy,YU-.17),(x+.012,hy,YU-.17),.127,'ED_IcKoyu',28)]
for x in(R0+1.5,R0+5.4): r.boru((x,hy,YU-.28),(x,hy+kap*.02,YU-.36),.10,'ED_IcCelik',22,.13);[r.kutu((x,hy+kap*(.02+(k-2)*.042),YU-.362),(.23,.004,.02),'ED_IcKoyu') for k in range(5)]
for a,b in((R0+.1,R1-.1),):
    for s in(0,.24): r.kutu(((a+b)/2,ey(.08+s),YU-.10),(b-a,.004,.055),'ED_IcCelik')
    for i in range(27): r.kutu((a+.15+i*.29,ey(.20),YU-.125),(.022,.24,.004),'ED_IcCelik')
    for j,(rr_,n) in enumerate(((.014,'ED_IcKoyu'),(.010,'ED_IcTuruncu'),(.018,'ED_IcKoyu'),(.008,'ED_IcKrem'),(.012,'ED_IcKoyu'),(.010,'ED_IcBeyaz'))):
        L=[(a+(b-a)*k/9,ey(.115+j*.034)+.006*S(k*1.9+j*2.2),YU-.122+rr_) for k in range(10)];r.hat(L,rr_,n,10)
for x in(TA-.12,R0+2.4): r.hat([(x,ey(.10),YU-.12),(x,ey(.035),YU-.17),(x,ey(.032),1.72)],.010,'ED_IcKoyu',10);[r.kutu((x,ey(.022),h),(.05,.016,.022),'ED_IcCelik') for h in(1.85,2.1)]
# --- raf: ayak rayları, kollar, dudak, emniyet kayışı
rx=R0+4.6;ry=iy(.24)
for z in(.95,1.55):
    pahli((rx,ry,z),(2.3,.40,.022),'ED_IcCelik',.004);r.kutu((rx,iy(.445),z+.018),(2.3,.006,.058),'ED_IcCelik')
    for x in(-1.05,0,1.05): r.yuz([(rx+x,iy(.05),z-.012),(rx+x,iy(.40),z-.012),(rx+x,iy(.05),z-.17)],'ED_IcCelik',[(0,0)]*3);r.kutu((rx+x,iy(.045),z-.09),(.034,.008,.17),'ED_IcCelik')
for x in(-1.05,0,1.05): r.kutu((rx+x,iy(.036),1.35),(.040,.022,1.30),'ED_IcCelik');[r.kutu((rx+x,iy(.0475),.80+k*.075),(.012,.003,.030),'ED_IcKoyu') for k in range(16)]
r.hat([(rx-1.14,iy(.43),1.10),(rx-.4,iy(.455),1.085),(rx+.4,iy(.455),1.085),(rx+1.14,iy(.43),1.10)],.007,'ED_IcTuruncu',8)
for (x,w,h,n) in((-.93,.36,.22,'ED_IcGri'),(-.48,.32,.27,'ED_IcBeyaz'),(-.02,.42,.17,'ED_IcKrem'),(.44,.26,.21,'ED_IcTuruncu'),(.86,.34,.25,'ED_IcGri')): bavul((rx+x,ry,.962),w,.29,h,n)
rulo((rx-.08,ry,1.185),.050,.028,.05,'ED_IcGri',(0,0,1));rulo((rx+.06,ry+kap*.05,1.180),.045,.026,.048,'ED_IcKrem',(0,0,1))
for i,ren in enumerate(('ED_IcKirmizi','ED_IcGri','ED_IcTuruncu')): migfer((rx-.72+i*.55,ry+kap*.02,1.708),(.35-.3*i,kap,-.05),ren)
bavul((rx+.92,ry,1.562),.30,.27,.18,'ED_IcBeyaz')
for x,k in((-.93,'oksijen'),(.44,'kanca')): etiket(r,k,(rx+x,ry+kap*.150,1.035),(0,kap,0),.13,arka=False)
# --- raf altı: taşınabilir havalandırma çantaları (astronot yürürken elinde taşır), hortumlu, göstergeli
def havacanta(c,rz=0.):
    x,y,z=c;pahli((x,y,z+.17),(.40,.20,.34),'ED_IcCelik',.022);r.hat([(x-.10,y,z+.34),(x-.10,y,z+.385),(x+.10,y,z+.385),(x+.10,y,z+.34)],.011,'ED_IcKoyu',12);o_=y+kap*.10
    r.boru((x-.10,o_,z+.24),(x-.10,o_+kap*.018,z+.24),.046,'ED_IcKoyu',28);r.boru((x-.10,o_+kap*.018,z+.24),(x-.10,o_+kap*.0185,z+.24),.040,'ED_IcBeyaz',28);r.kart((x-.10,o_+kap*.0192,z+.24),Vector((0,0,1)).cross(Vector((0,kap,0))),(0,0,1),.002,.034,'ED_IcKoyu',(0,0,1,1))
    for q in(0,1): r.boru((x+.05+q*.09,o_,z+.24),(x+.05+q*.09,o_+kap*.035,z+.24),.024,'ED_IcCelik',18);r.halka((x+.05+q*.09,o_+kap*.030,z+.24),.024,.005,'ED_IcKirmizi' if q else 'ED_IcMavi',20,6,'x')
    return Vector((x+.05,o_+kap*.035,z+.24)),Vector((x+.14,o_+kap*.035,z+.24))
def hortum(L,R_,n='ED_IcKoyu'):                                           # boğumlu hortum: eğri boyunca halkalar
    V=[Vector(q) for q in L];P_=[]
    for i in range(len(V)-1):
        a,b,c,d=V[max(i-1,0)],V[i],V[i+1],V[min(i+2,len(V)-1)]
        for k in range(16): t=k/16;P_.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    P_.append(V[-1])
    for i,(a,b) in enumerate(zip(P_,P_[1:])): r.boru(a,b,R_*(1. if i%2 else .84),n,14,R_*(.84 if i%2 else 1.))
for i in range(2):
    x=rx-.72+i*.62;a,b=havacanta((x,ry,.02));hortum([a,a+Vector((.02,kap*.10,-.03)),a+Vector((.12,kap*.16,-.18)),(x+.32,iy(.52),.03),(x+.10,iy(.60),.03),(x-.12,iy(.50),.03),b+Vector((-.12,kap*.10,-.16)),b],.017,'ED_IcMavi' if i else 'ED_IcKoyu')
# --- oturma: boru ayaklı, dikişli minderli
bx=R0+.98;by=iy(.32)
pahli((bx,by,.435),(1.36,.44,.03),'ED_IcCelik',.006)
for i in range(3): pahli((bx-.445+i*.445,by,.482),(.435,.42,.075),'ED_IcMavi',.026);r.top((bx-.445+i*.445,by,.520),.011,'ED_IcMavi',12,6)
for x in(-.60,.60): r.hat([(bx+x,by-.19,.42),(bx+x,by-.19,.018),(bx+x,by+.19,.018),(bx+x,by+.19,.42)],.016,'ED_IcCelik',14)
r.boru((bx-.60,by,.10),(bx+.60,by,.10),.012,'ED_IcCelik',12);migfer((bx+.50,by,.665),(-.8,kap*.7,0),'ED_IcGri')
# --- telefon, yazı tahtası, kontrol listesi, yangın söndürücü, atık, bant ruloları, eldivenler
tx=R0+3.05;pahli((tx,ey(.055),1.46),(.20,.10,.27),'ED_IcGri',.016);r.boru((tx,ey(.105),1.43),(tx,ey(.115),1.43),.042,'ED_IcKoyu',26);[r.boru((tx+.030*C(q*.52),ey(.113),1.43+.030*S(q*.52)),(tx+.030*C(q*.52),ey(.117),1.43+.030*S(q*.52)),.0055,'ED_IcBeyaz',10) for q in range(10)]
for s in(-1,1): r.boru((tx+s*.085,ey(.115),1.575),(tx+s*.085,ey(.150),1.575),.030,'ED_IcKoyu',20,.026)
r.boru((tx-.085,ey(.140),1.590),(tx+.085,ey(.140),1.590),.015,'ED_IcKoyu',16);kordon((tx-.085,ey(.13),1.56),(tx-.07,ey(.07),1.33),16,.011,.0028,'ED_IcKoyu');etiket(r,'oksijen',(tx,ey(.004),1.72),(0,-kap,0),.20,arka=False)
for i,(x,z,e) in enumerate(((R0+2.4,1.45,.0),(R0+2.05,1.40,.06))):
    pahli((x,ey(.022),z),(.235,.008,.32),'ED_IcKoyu',.003);sg=Vector((0,0,1)).cross(Vector((0,-kap,0)));r.kart((x,ey(.0275),z-.01),sg,(e,0,1),.205,.275,'ED_IcKagit',(0,0,1,1));r.kutu((x,ey(.032),z+.145),(.10,.014,.026),'ED_IcCelik')
    for k in range(13): r.kart((x-.012*(k%3),ey(.0282),z+.095-k*.017),sg,(e,0,1),.15-.022*(k%3),.0032,'ED_IcKoyu',(0,0,1,1))
yx=R1-.42;r.boru((yx,ey(.12),.62),(yx,ey(.12),1.02),.066,'ED_IcKirmizi',28);r.top((yx,ey(.12),1.02),.066,'ED_IcKirmizi',28,12);r.boru((yx,ey(.12),1.07),(yx,ey(.12),1.13),.018,'ED_IcCelik',14);r.kutu((yx,ey(.165),1.135),(.022,.12,.012),'ED_IcCelik');r.boru((yx+.03,ey(.12),1.10),(yx+.045,ey(.12),1.10),.019,'ED_IcBeyaz',18)
hortum([(yx-.02,ey(.12),1.10),(yx-.10,ey(.14),1.09),(yx-.115,ey(.14),.95),(yx-.085,ey(.135),.72)],.010);r.kutu((yx,ey(.045),.95),(.05,.05,.02),'ED_IcCelik');r.halka((yx,ey(.12),.80),.068,.004,'ED_IcCelik',28,6);etiket(r,'yanici',(yx,ey(.004),1.40),(0,-kap,0),.24,arka=False)
cx,cy=R1-.36,iy(.34);r.boru((cx,cy,.0),(cx,cy,.46),.135,'ED_IcGri',30,.165);r.halka((cx,cy,.46),.165,.008,'ED_IcCelik',32,8);r.boru((cx,cy,.40),(cx,cy,.401),.155,'ED_IcBeyaz',26)
for i in range(4): rulo((R1-.052,-.55+i*.16*1.,1.52),.052,.030,.040+.008*(i%2),('ED_IcGri','ED_IcKrem','ED_IcKoyu','ED_IcTuruncu')[i],(1,0,0))
r.boru((R1-.008,-.63,1.555),(R1-.10,-.63,1.555),.006,'ED_IcCelik',8);pahli((R1-.012,-.31,1.72),(.024,.98,.05),'ED_IcCelik',.004)
for i in range(5): r.hat([(R1-.03,-.70+i*.195,1.72),(R1-.075,-.70+i*.195,1.70),(R1-.075,-.70+i*.195,1.675),(R1-.055,-.70+i*.195,1.668)],.005,'ED_IcCelik',8)
def tulum(x,y,z,n):                                                       # askıdaki önlük: kıvrımlı kumaş
    for k in range(18):
        for j in range(12):
            def q(k,j): t=k/18;v=j/12;g=(.13+.10*min(1,v*5))*(1.+.10*v);kv=.016*S(t*31+v*2.)*(.3+v)+.008*S(t*67);return (x-.05-kv-.05*S(pi*t)*min(1,v*4),y+(t-.5)*2*g,z-v*.92-.02*C((t-.5)*pi)*(1-v))
            r.yuz([q(k,j),q(k+1,j),q(k+1,j+1),q(k,j+1)],n)
tulum(R1-.035,-.505,1.68,'ED_IcBeyaz');tulum(R1-.035,-.02,1.68,'ED_IcBeyaz')
# --- kapsül ağzının çevresi: tutamaklar, cıvata halkası, çalışma lambası, aletler
for s in(-1,1): r.hat([(SH+s*.60,ey(.01),1.92),(SH+s*.60,ey(.065),1.92),(SH+s*.60,ey(.065),1.62),(SH+s*.60,ey(.01),1.62)],.013,'ED_IcSari',14)
for k in range(24): a=2*pi*k/24;vida((SH+.645*C(a),ey(.001),zc+.645*S(a)),(0,-kap,0),.009) if abs(C(a))<.99 and .5<zc+.645*S(a)<1.76 else None
r.hat([(SH-.62,ey(.02),2.02),(SH-.62,ey(.16),2.04),(SH-.50,ey(.24),2.00)],.007,'ED_IcCelik',10);r.boru((SH-.50,ey(.24),2.00),(SH-.44,ey(.30),1.94),.030,'ED_IcCelik',24,.062);r.top((SH-.455,ey(.285),1.955),.030,'ED_LambaBeyaz',16,10)
pahli((SH,ey(.42),.330),(.98,.53,.020),'ED_IcKoyu',.006);[r.kutu((SH-.45+i*.06,ey(.42),.343),(.012,.49,.006),'ED_IcCelik') for i in range(16)]
