# Mars yerleşimi, gerçek hacimle: pist, yaşam modülü, tünel, sera, ISRU, reaktör, kule, iniş aracı, gezici, sondaj. python3 Tools/a9_mus_mesh.py [önizleme.jpg]
# cm, Unreal ekseni, +X ön, pivot yerin ortası. Ölçüler kurgusal ama insan boyuna göre: kapı 200 cm.
import os,sys
_d=os.path.dirname(os.path.abspath(__file__));_arg=sys.argv[1] if len(sys.argv)>1 else ''
exec(open(_d+'/a9_alet_mesh.py',encoding='utf-8').read().split('# --- osiloskop')[0]);exec(open(_d+'/a9_mus_yer.py',encoding='utf-8').read())
D=os.path.dirname(_d)+'/Kaynak_Varliklar/Mars/';V=Vector;pi=math.pi;c_,s_=math.cos,math.sin
BEYAZ,CELIK,KOYU,ALTIN,BAKIR,SIYAH,SARI,PAS=range(8)
def px(R,u,v): R=YER[R] if isinstance(R,str) else R;return ((R[0]+2+u*(R[2]-4))/2048,1-(R[1]+2+(1-v)*(R[3]-4))/2048)
def pal(k,t=.5): return ((k+.1+.8*(t%1))/8,1-(1955+80*((t*3.7)%1))/2048)
class N(M):
    def renk(s,n): return lambda p,no:pal(n,p.x*.013+p.y*.017+p.z*.011)
def yuz(m,P,uv,bak=None,ic=False,yum=False):
    f=m.b.faces.new([m.b.verts.new(p) for p in P]);f.normal_update();f.smooth=yum
    for l,u in zip(f.loops,uv): l[m.uv].uv=u
    if bak is not None and (f.normal.dot(f.calc_center_median()-V(bak))<0)!=ic: f.normal_flip()
def tk(a): a=a%2;return a if a<=1 else 2-a              # aynalı yineleme: dikiş görünmez
def donel(m,O,eks,P,uv,n=32,a0=0,a1=2*pi,ic=False):      # eksen çevresinde profil; P: (eksen boyu, yarıçap); uv(açı payı, profil payı)
    e=V(eks).normalized();y=V((0,0,1)).cross(e).normalized() if abs(e.z)<.9 else V((1,0,0));z=e.cross(y);O=V(O);L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+math.dist(a,b))
    H=[[O+e*x+(y*c_(a0+(a1-a0)*k/n)+z*s_(a0+(a1-a0)*k/n))*r for k in range(n+1)] for x,r in P]
    for j in range(len(P)-1):
        if L[-1]==0: continue
        for k in range(n):
            q=[H[j][k],H[j][k+1],H[j+1][k+1],H[j+1][k]];U=[uv(k/n,L[j]/L[-1]),uv((k+1)/n,L[j]/L[-1]),uv((k+1)/n,L[j+1]/L[-1]),uv(k/n,L[j+1]/L[-1])]
            if P[j][1]<1e-6: q,U=q[1:],U[1:]
            elif P[j+1][1]<1e-6: q,U=q[:3],U[:3]
            d=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0]))
            if d.length<1e-6: continue
            w=O+e*((P[j][0]+P[j+1][0])/2);duzl=abs(P[j][0]-P[j+1][0])<1e-6
            yuz(m,q,U,(w-e*50*(1 if P[j][1]>P[j+1][1] else 1) if duzl and x_on(P,j) else w+e*50 if duzl else w),ic,True)
def x_on(P,j): return P[j][0]>sum(p[0] for p in P)/len(P)
def kiris(m,a,c,w,h,rk):
    a,c=V(a),V(c);d=(c-a).normalized();y=V((0,0,1)).cross(d).normalized() if abs(d.z)<.95 else V((0,1,0)).cross(d).normalized();z=d.cross(y);H=[[p+y*s*w/2+z*t*h/2 for s,t in((-1,-1),(1,-1),(1,1),(-1,1))] for p in(a,c)];o=(a+c)/2
    for i in range(4): yuz(m,[H[0][i],H[0][(i+1)%4],H[1][(i+1)%4],H[1][i]],[pal(rk,.1+i*.2),pal(rk,.2+i*.2),pal(rk,.25+i*.2),pal(rk,.15+i*.2)],o)
    for q in H: yuz(m,q,[pal(rk,.3)]*4,o)
def kutuR(m,x0,x1,y0,y1,z0,z1,R,rk=CELIK):               # altı yüz; R: {'x','X','y','Y','Z'} -> bölge adı
    o=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    for k,P in dict(X=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],x=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],Y=[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],y=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],Z=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],z=[(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0)]).items():
        r=R.get(k,R.get('*'));yuz(m,P,([px(r,1,0),px(r,0,0),px(r,0,1),px(r,1,1)] if k in 'xXyY' else [px(r,0,0),px(r,1,0),px(r,1,1),px(r,0,1)]) if r else [pal(rk,t) for t in(.2,.4,.6,.5)],o)
def bacak(m,ust,ayak,r=5,pr=22,yan=None):
    u,a=V(ust),V(ayak);o=u.lerp(a,.55);m.sil(u,o,r*1.3,r*1.2,BEYAZ,12);m.sil(o,a+V((0,0,5)),r*.8,r*.75,CELIK,10);m.sil(o-(a-u).normalized()*3,o+(a-u).normalized()*3,r*1.6,None,KOYU,12);m.sil(a+V((0,0,4)),a,pr*.8,pr,PAS,24)
    if yan: m.sil(V(yan),u.lerp(a,.66),r*.6,r*.55,CELIK,8)
def halka(m,x,r,w,rk,z,y=0): donel(m,(x-w/2,y,z),(1,0,0),[(0,r*.9),(0,r),(w,r),(w,r*.9)],lambda a,t:pal(rk,a*5),36)
def civata(m,x,r,z,n=16):
    for k in range(n): a=(k+.5)*2*pi/n;m.sil((x-1,r*c_(a),z+r*s_(a)),(x+2,r*c_(a),z+r*s_(a)),2.4,None,KOYU,6)
def deri(ad,kat=2): return lambda a,t,ad=ad:px(ad,.02+.96*t,tk(a*2*kat+.35))
def pist():                                              # 20 m çaplı sinterlenmiş pist
    m=N();R=1000.;n=48;r0=.955*R*.845
    for j,(a,b) in enumerate(((0,.34),(.34,.67),(.67,1))):
        for k in range(n):
            t0,t1=k*2*pi/n,(k+1)*2*pi/n;P=[(r0*q*c_(t),r0*q*s_(t),6.) for q,t in((a,t0),(b,t0),(b,t1),(a,t1))];P=P[1:] if j==0 and a==0 else P;yuz(m,P if len(P)==3 else P,[px('PISTA',.5+p[0]/r0*.478,.5+p[1]/r0*.478) for p in P],(0,0,-99))
    for k in range(n):
        t0,t1=k*2*pi/n,(k+1)*2*pi/n
        for (ra,za),(rb,zb),v0,v1 in(((r0,6),(r0+18,10),0,.1),((r0+18,10),(r0+95,46),.1,.7),((r0+95,46),(r0+150,40),.7,1.),((r0+150,40),(R+70,-170),1.,0.)): yuz(m,[(ra*c_(t0),ra*s_(t0),za),(ra*c_(t1),ra*s_(t1),za),(rb*c_(t1),rb*s_(t1),zb),(rb*c_(t0),rb*s_(t0),zb)],[px('BETON',tk(k*.5),v0),px('BETON',tk(k*.5+.5),v0),px('BETON',tk(k*.5+.5),v1),px('BETON',tk(k*.5),v1)],(0,0,-400),False,True)
    for k in range(12): a=(k+.5)*pi/6;p=V(((r0+122)*c_(a),(r0+122)*s_(a),43));m.sil(p,p+V((0,0,9)),9,7,KOYU,12);m.sil(p+V((0,0,9)),p+V((0,0,14)),5,3.5,SARI,12)
    return m
def ev():                                                # yaşam modülü, 9 m uzun, 3.8 m çaplı
    m=N();r,z=190.,265.;donel(m,(-430,0,z),(1,0,0),[(0,r),(430,r)],deri('DERI2'),40);donel(m,(0,0,z),(1,0,0),[(0,r),(430,r)],deri('DERI1'),40)
    for x,rk in((-430,CELIK),(-215,CELIK),(0,CELIK),(215,CELIK),(430,CELIK)): halka(m,x,r+7,16,rk,z)
    for s in(-1,1):                                      # uçlar: bombeli koni, kapak
        donel(m,(s*438,0,z),(s,0,0),[(0,r-2),(26,r-34),(34,r-52)],lambda a,t:px('BEYAZ',.1+.8*tk(a*12),.1+.8*t),40);R=r-50;P=[(s*474,R*c_(k*2*pi/32),z+R*s_(k*2*pi/32)) for k in range(32)];yuz(m,P,[px('KAPAK',.5-s*-.44*p[1]/R*1.0 if s>0 else .5-.44*p[1]/R,.44+.42*(p[2]-z)/R) for p in P],(0,0,z))
        halka(m,s*472,R+9,10,BAKIR,z);civata(m,s*474,R+18,z,12)
    for x,s in((-330,-1),(-330,1),(330,-1),(330,1)): bacak(m,(x,s*160,z-95),(x*1.12,s*300,0),7,34,(x*.8,s*120,z-150))
    for s in(-1,1):                                      # çatıda toprak torbaları, yanda ızgara, tank, altın yalıtım
        for i in range(4):
            x=-370+i*190
            for a in(48,82) if s>0 else (98,132): t=math.radians(a);o=V((x,(r+24)*c_(t),z+(r+24)*s_(t)));b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=16,v_segments=10,radius=1);b.transform(Matrix.Translation(o)@Matrix.Rotation(t-pi/2,4,'X')@Matrix.Diagonal((92,48,26,1)));[setattr(f,'smooth',True) for f in b.faces];b.normal_update();m.ekle(b,lambda p,n_,o=o:px('CANTA',tk((p.x-o.x)/184+.5),tk((p.y-o.y)/110+.5)))
        kutuR(m,-190,-40,*sorted((s*196,s*222)),z-70,z+20,{'y' if s<0 else 'Y':'IZGARA'});kutuR(m,40,190,*sorted((s*194,s*232)),z-60,z+30,{'*':'ALTIN'})
    for s in(-1,): kiris(m,(250,s*170,z+90),(250,s*420,z+140),6,6,CELIK);kiris(m,(390,s*170,z+90),(390,s*420,z+140),6,6,CELIK);P=[(215,s*230,z+108),(425,s*230,z+108),(425,s*470,z+156),(215,s*470,z+156)];yuz(m,P,[px('GUNES',0,0),px('GUNES',1,0),px('GUNES',1,1),px('GUNES',0,1)],(300,s*300,-900));yuz(m,[V(p)-V((0,0,3)) for p in P],[pal(KOYU)]*4,(300,s*300,9000))
    for s in(-1,1): kiris(m,(488,s*38,160),(620,s*42,0),5,8,CELIK)
    for i in range(6): t=(i+.6)/6;kutuR(m,488+132*t-14,488+132*t+14,-40,40,160-160*t-2,160-160*t+2,{},KOYU)
    m.sil((380,60,z+170),(380,60,z+215),5,4,CELIK,10);donel(m,(380,60,z+235),(.7,0,.7),[(0,2),(4,20),(16,40)],lambda a,t:pal(BEYAZ,a),24);donel(m,(380,60,z+235),(.7,0,.7),[(1,2),(5,20),(16,40)],lambda a,t:pal(CELIK,a),24,ic=True);return m
def tunel():                                             # geçiş tüneli, 6 m
    m=N();r,z=130.,265.
    for x0,x1,ad in((-300,-50,'DERI1'),(50,300,'DERI2')): donel(m,(x0,0,z),(1,0,0),[(0,r),(x1-x0,r)],deri(ad),36)
    P=[];
    for i in range(9): P+=[(i*12.5,r+2),(i*12.5+6,r+12)] if i<8 else [(100,r+2)]
    donel(m,(-50,0,z),(1,0,0),P,lambda a,t:px('KORUK',.2+.6*t,tk(a*4)),36)
    for x in(-300,-240,-52,52,240,300): halka(m,x,r+(16 if abs(x)==300 else 7),14,CELIK,z)
    for s in(-1,1):
        civata(m,s*300,r+9,z,16);R=r-14;P=[(s*300,R*c_(k*2*pi/28),z+R*s_(k*2*pi/28)) for k in range(28)];yuz(m,P,[px('KAPAK',.5+.44*p[1]/R,.44+.42*(p[2]-z)/R) for p in P],(0,0,z))
        for x in(-230,-80,90,230): bacak(m,(x,s*100,z-85),(x,s*170,0),5,20,(x,s*70,z-105))
    return m
def sera():                                              # jeodezik sera, 9 m çaplı
    m=N();c=N();EK=set();R=450.;H=330.;n=10;K=[(1.,0.),(.93,.40),(.68,.76),(.30,.97),(0.,1.03)];P=[[V((R*q*c_((k+.5*(j%2))*2*pi/n),R*q*s_((k+.5*(j%2))*2*pi/n),50+H*h)) for k in range(n)] for j,(q,h) in enumerate(K)];o=V((0,0,60))
    for j in range(4):
        for k in range(n):
            a,b=P[j][k],P[j][(k+1)%n];u=P[j+1][k if j%2==0 else (k+1)%n] if j<3 else P[4][0]
            T=[[a,b,u]]
            if j<3: v=P[j+1][(k+1)%n] if j%2==0 else P[j+1][(k+2)%n];T.append([b,v,u])
            for q in T:
                if j>=2 or (j==0 and k==0): yuz(m,q,[px('BEYAZ',.05,.05),px('BEYAZ',.95,.05),px('BEYAZ',.5,.95)],o)
                else: yuz(c,[p.lerp(o,.006) for p in q],[(0,0)]*3,o)
                for x,y in((0,1),(1,2),(2,0)): 
                    e_=frozenset((tuple(round(t) for t in q[x]),tuple(round(t) for t in q[y])))
                    if e_ not in EK: EK.add(e_);kiris(m,q[x],q[y],9,12,CELIK)
            if j<4: d=(a-o).normalized();m.sil(a-d*4,a+d*9,15,12,CELIK,10)
    for k in range(20):                                  # temel halkası
        a,b=k*pi/10,(k+1)*pi/10;f=lambda t,r,z:V((r*c_(t),r*s_(t),z));yuz(m,[f(a,R+26,0),f(b,R+26,0),f(b,R+16,54),f(a,R+16,54)],[px('BETON',tk(k*.5),0),px('BETON',tk(k*.5+.5),0),px('BETON',tk(k*.5+.5),1),px('BETON',tk(k*.5),1)],(0,0,20));yuz(m,[f(a,R+16,54),f(b,R+16,54),f(b,R-14,54),f(a,R-14,54)],[pal(BEYAZ,.2)]*4,(0,0,-99))
        if k%2: p=f(a,R+34,0);kutuR(m,p.x-14,p.x+14,p.y-14,p.y+14,0,30,{},KOYU)
    yuz(m,[V((R*c_(k*pi/16),R*s_(k*pi/16),8)) for k in range(32)],[pal(KOYU,.4)]*32,(0,0,-99))
    for r,h0 in((330,60),(210,60)):                      # içerde katlı raflar
        for k in range(12):
            a0,a1=(k+.06)*pi/6,(k+.94)*pi/6
            for z in((60,130,200) if r>300 else (60,140,220,285)): f=lambda t,q,z:V((q*c_(t),q*s_(t),z));yuz(m,[f(a0,r,z),f(a1,r,z),f(a1,r,z+52),f(a0,r,z+52)],[px('BITKI',0,.02),px('BITKI',.5,.02),px('BITKI',.5,.36),px('BITKI',0,.36)],(0,0,z));yuz(m,[f(a0,r-44,z),f(a1,r-44,z),f(a1,r-44,z+52),f(a0,r-44,z+52)],[px('BITKI',0,.02),px('BITKI',.5,.02),px('BITKI',.5,.36),px('BITKI',0,.36)],(0,0,z),True);yuz(m,[f(a0,r,z+34),f(a1,r,z+34),f(a1,r-44,z+34),f(a0,r-44,z+34)],[px('BITKI',0,.44),px('BITKI',.5,.44),px('BITKI',.5,.62),px('BITKI',0,.62)],(0,0,-99))
    r,z,X=92.,150.,R-40;donel(m,(X,0,z),(1,0,0),[(0,r),(150,r)],deri('DERI2',1),28);halka(m,X+150,r+8,12,CELIK,z);Q=[(X+154,(r-4)*c_(k*2*pi/28),z+(r-4)*s_(k*2*pi/28)) for k in range(28)];yuz(m,Q,[px('KAPAK',.5+.44*p[1]/r,.44+.42*(p[2]-z)/r) for p in Q],(0,0,z))
    for s in(-1,1): kutuR(m,X+60,X+100,s*50-12,s*50+12,0,72,{},CELIK)
    kiris(m,(X+158,-34,56),(X+250,-34,0),5,8,CELIK);kiris(m,(X+158,34,56),(X+250,34,0),5,8,CELIK);return m,c
def isru():                                              # oksijen ve metan tesisi, 6 x 4 m kızak
    m=N();X,Y=300.,200.
    for z,rk in((14,PAS),(150,CELIK)):
        for s in(-1,1): kiris(m,(-X,s*Y,z),(X,s*Y,z),14,22,rk);kiris(m,(s*X,-Y,z),(s*X,Y,z),14,22,rk)
    for x in(-X,-100,100,X):
        for s in(-1,1): kiris(m,(x,s*Y,0),(x,s*Y,160),13,13,CELIK)
        kiris(m,(x,-Y,14),(x,Y,14),10,14,PAS)
    for s,y in((-1,-105),(1,95)):
        donel(m,(195,y,150),(0,0,1),[(-96,0),(-82,48),(-48,83),(0,96),(48,83),(82,48),(96,0)],lambda a,t:px('KUYE',tk(a*6),.02+.96*t),28);halka_=donel(m,(195,y,146),(0,0,1),[(0,97),(0,100),(8,100),(8,97)],lambda a,t:pal(KOYU,a*4),28);m.sil((195,y,244),(195,y,262),14,12,CELIK,14)
        for k in range(4): a=k*pi/2+.8;kiris(m,(195+80*c_(a),y+80*s_(a),100),(195+88*c_(a),y+88*s_(a),14),7,7,CELIK)
    for x,y,r,h in((-20,-70,48,330),(-160,90,36,270),(-215,-95,30,200),(60,70,26,170)): donel(m,(x,y,24),(0,0,1),[(0,r*.6),(14,r),(h-30,r),(h-10,r*.72),(h,r*.2),(h,0)],lambda a,t:px('KULE',.03+.40*tk(a*4),.35+.62*t),24);[donel(m,(x,y,24+h*q),(0,0,1),[(0,r),(0,r+3.5),(7,r+3.5),(7,r)],lambda a,t:pal(KOYU,a*3),24) for q in(.12,.42,.72)];m.sil((x,y,24+h),(x,y,40+h),9,8,CELIK,12)
    B=lambda P,r=7,rk=CELIK:m.yol(P,r,rk,10)
    B([(-20,-70,366),(-20,-70,392),(-20,-40,404),(-20,30,404),(-160,60,404),(-160,90,392),(-160,90,300)]);B([(195,-105,262),(195,-105,300),(120,-105,308),(-20,-105,308),(-20,-112,300)]);B([(195,95,262),(195,95,288),(100,95,294),(60,80,290),(60,70,200)]);B([(-215,-95,232),(-215,-95,276),(-160,-20,280),(-160,60,280)]);B([(-270,170,40),(60,170,40),(230,170,40)],6,CELIK);B([(-270,-160,60),(80,-160,60)],5,BAKIR)
    for x,y,z in((120,-105,308),(-60,170,40),(100,95,294)): m.sil((x,y,z),(x,y,z+18),2,None,CELIK,8);donel(m,(x,y,z+18),(0,0,1),[(0,10),(0,13),(3,13),(3,10)],lambda a,t:pal(SARI,a),16)
    P=[(X+8,-150,96),(X+8,110,96),(X+8,110,166),(X+8,-150,166)];yuz(m,P,[px('LEVHA',1,.30),px('LEVHA',0,.30),px('LEVHA',0,1),px('LEVHA',1,1)],(0,0,130));kutuR(m,-X-26,-X-6,-90,60,40,140,{'x':'IZGARA'});kutuR(m,X-4,X+7,-154,114,92,170,{},CELIK)
    for s in(-1,1): kiris(m,(-240,s*(Y-4),160),(-240,s*(Y-4),250),4,4,SARI);kiris(m,(-120,s*(Y-4),160),(-120,s*(Y-4),250),4,4,SARI);kiris(m,(-240,s*(Y-4),250),(-120,s*(Y-4),250),4,4,SARI);kiris(m,(-240,s*(Y-4),205),(-120,s*(Y-4),205),4,4,SARI)
    return m
def reaktor():                                           # Kilopower türü, 4.2 m yüksek
    m=N();donel(m,(0,0,95),(0,0,1),[(0,60),(0,78),(150,78),(150,60)],lambda a,t:px('REAKTOR',.03+.94*tk(a*4),max(0,min(1,(t*186-18)/150))),36);donel(m,(0,0,245),(0,0,1),[(0,78),(0,88),(12,88),(12,0)],lambda a,t:pal(CELIK,a*5),36);donel(m,(0,0,60),(0,0,1),[(0,30),(35,64)],lambda a,t:pal(KOYU,a*5),28)
    for k in range(8): a=(k+.5)*pi/4;x,y=56*c_(a),56*s_(a);donel(m,(x,y,257),(0,0,1),[(0,15),(0,18),(62,18),(66,11),(100,11)],lambda q,t,k=k:px('MOTOR',.06+.20*tk(q*2)+.25*(k%3),.02+.96*t),12);m.yol([(x*1.2,y*1.2,250),(x*1.32,y*1.32,290),(x*1.1,y*1.1,350)],2.2,BAKIR,6)
    m.sil((0,0,250),(0,0,372),13,9,CELIK,14);n=12
    for k in range(n):
        a,b=k*2*pi/n,(k+1)*2*pi/n;p=lambda t,r,z:V((r*c_(t),r*s_(t),z));I,Q=(18,362),(255,420);P=[p(a+.03,*I),p(a+.03,*Q),p(b-.03,*Q),p(b-.03,*I)];U=[px('KANAT',.3,.1),px('KANAT',.05,.9),px('KANAT',.95,.9),px('KANAT',.7,.1)];yuz(m,P,U,(0,0,-900));yuz(m,[q-V((0,0,3)) for q in P],U,(0,0,9000));kiris(m,p(a,12,358),p(a,262,421),4,7,CELIK);kiris(m,p(a,40,330),p(a,150,390),2.5,2.5,CELIK)
        for r_,z_ in((255,420),(170,397),(95,378)): kiris(m,p(a,r_,z_),p(b,r_,z_),2.5,3.5,CELIK)
    for k in range(4): a=k*pi/2+pi/4;e=V((c_(a),s_(a),0));bacak(m,e*76+V((0,0,130)),e*190,6,24,e*62+V((0,0,78)));t=V((-e.y,e.x,0));kiris(m,e*80+V((0,0,92)),e*80+t*60+V((0,0,92)),6,8,KOYU);kiris(m,e*80+V((0,0,92)),e*80-t*60+V((0,0,92)),6,8,KOYU)
    m.yol([(70,0,85),(120,10,30),(180,40,6),(250,20,5),(330,60,5),(400,30,5),(470,60,5)],6,BAKIR,8);kutuR(m,100,150,-60,-30,0,26,{'*':'KUTU'});return m
def kule():                                              # telsiz kulesi, 9 m
    m=N();a_,b_,H=130.,62.,520.;p=lambda k,t:V(((1,1,-1,-1)[k%4]*(a_+(b_-a_)*t),(1,-1,-1,1)[k%4]*(a_+(b_-a_)*t),30+H*t))
    for k in range(4):
        kiris(m,p(k,0),p(k,1),13,13,CELIK);kutuR(m,p(k,0).x-34,p(k,0).x+34,p(k,0).y-34,p(k,0).y+34,0,30,{'*':'BETON'})
        for i in range(6): t0,t1=i/6,(i+1)/6;kiris(m,p(k,t0),p(k+1,t1),6,6,CELIK);kiris(m,p(k+1,t0),p(k,t1),6,6,CELIK);kiris(m,p(k,t1),p(k+1,t1),7,7,CELIK if i else PAS)
    kutuR(m,-92,92,-92,92,H+30,H+40,{},CELIK);kutuR(m,72,104,-40,30,150,240,{'X':'KUTU'})
    for k in range(4): A,B=V(((1,1,-1,-1)[k]*88,(1,-1,-1,1)[k]*88,0)),V(((1,-1,-1,1)[k]*88,(-1,-1,1,1)[k]*88,0));[kiris(m,A+V((0,0,H+z)),B+V((0,0,H+z)),4,4,CELIK) for z in(90,130)];kiris(m,A+V((0,0,H+40)),A+V((0,0,H+132)),5,5,CELIK)
    donel(m,(0,0,H+40),(0,0,1),[(0,42),(26,40),(60,28),(96,26),(96,0)],lambda a,t:px('BEYAZ',tk(a*6),t),24);e=V((.72,0,.69));o=V((20,0,H+190));m.sil((0,0,H+130),o-e*10,22,16,CELIK,16);Pk=[(22*(r/150)**2*3,r) for r in(0,30,60,90,120,150)]
    donel(m,o,e,Pk,lambda a,t:px('BEYAZ',tk(a*8),.1+.8*t),36,ic=True);donel(m,o-e*3,e,Pk,lambda a,t:pal(CELIK,a*6),36)
    y=V((0,1,0));z=e.cross(y);f=o+e*104
    for k in range(3): a=k*2*pi/3;kiris(m,o+e*52+(y*c_(a)+z*s_(a))*132,f,4,4,CELIK)
    m.sil(f-e*4,f+e*18,12,9,CELIK,14)
    for s,h in((1,260),(-1,190)): kiris(m,(0,s*80,H-40),(0,s*150,H-20),6,6,CELIK);m.sil((0,s*150,H-30),(0,s*150,H-30+h),2.2,1.2,CELIK,6)
    return m
def inis():                                              # Mars iniş aracı, 10 m
    m=N();donel(m,(0,0,190),(0,0,1),[(0,215),(150,222)],lambda a,t:px('YANIK',tk(a*6),t),44);donel(m,(0,0,340),(0,0,1),[(0,222),(0,240),(18,240),(18,236)],lambda a,t:pal(KOYU,a*7),44);donel(m,(0,0,358),(0,0,1),[(0,236),(190,232)],lambda a,t:px('GOVDE',tk(a*4),t),44);donel(m,(0,0,548),(0,0,1),[(0,232),(0,238),(12,238),(12,230)],lambda a,t:pal(CELIK,a*7),44)
    donel(m,(0,0,560),(0,0,1),[(0,230),(120,176),(240,112),(300,78)],lambda a,t:px('KONI',tk(a*4),t),44);donel(m,(0,0,860),(0,0,1),[(0,84),(16,84),(26,58),(34,54),(34,0)],lambda a,t:pal(BEYAZ,a*7),36);donel(m,(0,0,190),(0,0,1),[(0,215),(-8,120),(-8,0)],lambda a,t:pal(KOYU,a*7),36)
    for k in range(4):
        a=k*pi/2+pi/4;e=V((c_(a),s_(a),0));t=V((-e.y,e.x,0));bacak(m,e*222+V((0,0,320)),e*430,10,48,e*205+V((0,0,205)));[m.sil(e*205+t*s*80+V((0,0,205)),(e*222+V((0,0,320))).lerp(e*430,.66),6,5.5,CELIK,8) for s in(-1,1)]
        a=k*pi/2;e=V((c_(a),s_(a),0));o=e*110;donel(m,o+V((0,0,186)),(0,0,-1),[(0,22),(18,24),(36,36),(80,58),(104,64)],lambda q,t:pal(KOYU if t<.4 else BAKIR,q*3),24);donel(m,o+V((0,0,186)),(0,0,-1),[(20,20),(80,55),(104,62)],lambda q,t:pal(SIYAH,q*3),24,ic=True);donel(m,e*236+V((0,0,215)),(0,0,1),[(0,0),(8,24),(24,30),(80,30),(96,24),(104,0)],lambda q,t:pal(CELIK,q*4),18)
    for k in range(4):                                   # tutum iticileri
        a=k*pi/2+.35;e=V((c_(a),s_(a),0));o=e*222+V((0,0,600));m.sil(o-e*20,o+e*8,17,14,BEYAZ,12);t=V((-e.y,e.x,0));[m.sil(o+e*4+d*10,o+e*4+d*26,4,9,KOYU,12) for d in(t,-t,V((0,0,1)))]
    a=0.0;R=238.
    for s in(-1,1): kiris(m,(R+4,s*22,560),(R+64,s*22,12),5,8,CELIK)
    for i in range(17): t=(i+.5)/17;m.sil((R+4+60*t,-22,560-548*t),(R+4+60*t,22,560-548*t),2.2,None,CELIK,8)
    m.sil((-60,120,790),(-90,180,840),5,4,CELIK,8);donel(m,(-92,184,846),(-.5,.7,.5),[(0,2),(5,22),(18,44)],lambda a,t:pal(BEYAZ,a),20,ic=True);donel(m,(-92,184,844),(-.5,.7,.5),[(0,2),(5,22),(18,44)],lambda a,t:pal(CELIK,a),20);return m
def gezici():                                            # basınçlı gezici, 6 m; altı teker ayrı değil (park hâli)
    m=N();S=[(-310,78,110,150,300,70),(-290,92,118,140,322,95),(120,92,118,140,322,95),(175,86,112,140,306,88),(300,46,70,150,210,52)]
    kes=lambda x,w,W,z0,z1,u:[V((x,-w*.78,z0)),V((x,-W,z0+(z1-z0)*.34)),V((x,-W,z0+(z1-z0)*.66)),V((x,-u*.80,z1)),V((x,u*.80,z1)),V((x,W,z0+(z1-z0)*.66)),V((x,W,z0+(z1-z0)*.34)),V((x,w*.78,z0))]
    H=[kes(*q) for q in S];o=(-40,0,220);VV=[.02,.30,.62,.98]
    for j in range(4):
        for k in range(8):
            q=[H[j][k],H[j+1][k],H[j+1][(k+1)%8],H[j][(k+1)%8]];yan=k in(0,1,2,4,5,6);x0,x1=S[j][0],S[j+1][0]
            if j==3 and k!=7: U=[px('CAM',.02+.96*(q[0].y+118)/236,.02+.96*(p.z-150)/160) if 0 else px('CAM',min(.98,max(.02,.5+p.y/250)),min(.98,max(.02,(p.z-140)/170))) for p in q]
            elif yan and j in(1,): kk=k if k<3 else 6-k;va,vb=(VV[kk],VV[kk+1]) if k<3 else (VV[kk+1],VV[kk]);U=[px('YAN',.01,va),px('YAN',.99,va),px('YAN',.99,vb),px('YAN',.01,vb)]
            elif k==3: U=[px('BEYAZ',0,0),px('BEYAZ',1,0),px('BEYAZ',1,1),px('BEYAZ',0,1)]
            else: U=[pal(BEYAZ if k!=7 else KOYU,.2+k*.1)]*4
            yuz(m,q,U,o)
    yuz(m,H[0],[px('KAPAK',.5+p.y/260,.5+(p.z-225)/200) for p in H[0]],o);yuz(m,H[4],[px('CAM',.5+p.y/200,.4+(p.z-180)/160) for p in H[4]],o)
    for j in(1,2,3):
        for k in range(8): kiris(m,H[j][k],H[j][(k+1)%8],5,6,CELIK)
    for k in range(7): kiris(m,H[3][k],H[4][k],5,6,BEYAZ)
    kutuR(m,-260,-60,-70,70,330,336,{'Z':'GUNES'},CELIK);m.sil((60,0,322),(60,0,360),10,7,CELIK,12);e=V((.6,0,.8));donel(m,(60,0,368),e,[(0,3),(5,24),(20,48)],lambda a,t:pal(BEYAZ,a*3),28,ic=True);donel(m,V((60,0,368))-e*2,e,[(0,3),(5,24),(20,48)],lambda a,t:pal(CELIK,a*3),28)
    for y in(-60,60): m.sil((140,y,318),(140,y,410),1.2,.7,CELIK,6)
    for s in(-1,1):
        for x in(-235,-30,215):
            y=s*140;c=V((x,y,66));w=34.;pr=[(-w,30),(-w,52),(-w*.86,62),(-w*.4,66),(w*.4,66),(w*.86,62),(w,52),(w,30)];donel(m,c,(0,1,0),pr,lambda a,t:px('LASTIK',.1+.8*tk(t*2),tk(a*8)),32)
            for q in(-1,1): P=[c+V((40*c_(k*pi/14),q*(w-9),40*s_(k*pi/14))) for k in range(28)];yuz(m,P,[px('JANT',.40+.24*(p.x-x)/40,.44+.27*(p.z-66)/40) for p in P],c);donel(m,c+V((0,q*(w-9),0)),(0,q,0),[(0,40),(9,52)],lambda a,t:pal(KOYU,a*5),28,ic=True)
            kiris(m,c-V((0,s*20,0)),(x*.9,s*64,150),13,16,CELIK);m.sil((x*.9+30,s*60,158),c+V((18,-s*30,16)),6,5,CELIK,10)
        kiris(m,(-250,s*58,140),(230,s*58,140),14,16,KOYU);donel(m,(20,s*96,120),(1,0,0),[(0,0),(6,18),(18,22),(80,22),(92,18),(98,0)],lambda a,t:pal(CELIK,a*4),18)
    A=[V((300,-40,150)),V((345,-55,215)),V((400,-60,130)),V((400,-60,95))];[m.sil(a,b,7,6,CELIK,12) for a,b in zip(A,A[1:])];[m.sil(a-V((0,9,0)),a+V((0,9,0)),10,None,KOYU,14) for a in A[:3]];kutuR(m,386,414,-76,-44,72,96,{},KOYU);return m
def sondaj():                                            # sondaj ve ölçüm istasyonu, 3.4 m
    m=N();P=[(-120,-90),(40,-110),(170,-40),(170,60),(40,110),(-120,90)]
    for a,b in zip(P,P[1:]+P[:1]): kiris(m,(*a,40),(*b,40),12,20,CELIK)
    for a,b in(((-120,-90),(40,110)),((-120,90),(40,-110)),((40,-110),(40,110)),((40,0),(170,0))): kiris(m,(*a,38),(*b,38),8,12,KOYU)
    for x,y in((-120,-90),(-120,90),(170,0)): e=V((x,y,0)).normalized();bacak(m,V((x,y,52)),V((x,y,0))+e*46,5,20)
    for s in(-1,1): kiris(m,(-60,s*13,44),(-60,s*13,372),8,12,CELIK)
    for i in range(8): kiris(m,(-60,-13,70+i*40),(-60,13,70+i*40),4,5,CELIK)
    kutuR(m,-72,-44,-22,22,360,392,{},CELIK);m.sil((-90,0,240),(-90,0,310),13,13,CELIK,16);m.sil((-90,0,310),(-90,0,330),9,7,KOYU,14);kutuR(m,-104,-62,-18,18,208,242,{},BEYAZ);m.sil((-90,0,10),(-90,0,210),4,None,CELIK,10);H_=[(-90+11*c_(t*.55),11*s_(t*.55),14+t*1.45) for t in range(130)];m.yol(H_,2.2,PAS,6)
    for i in range(3):
        for j in range(3): x,y=4+i*22,-26+j*22;donel(m,(x,y,46),(0,0,1),[(0,9.5),(112,9.5),(116,8),(116,0)],lambda a,t:px('TUP',.05+.24*tk(a*2),.36+.62*t),14)
    for z in(70,130): [kiris(m,a,b,4,5,CELIK) for a,b in(((-9,-39,z),(61,-39,z)),((61,-39,z),(61,31,z)),((61,31,z),(-9,31,z)),((-9,31,z),(-9,-39,z)))]
    kutuR(m,-46,-20,50,86,46,96,{'*':'ALTIN'});kutuR(m,70,104,52,84,46,92,{'*':'ALTIN'});kutuR(m,-40,-14,-84,-50,46,104,{'x':'KUTU','y':'KUTU'},CELIK)
    m.sil((112,0,44),(112,0,280),5,3.6,CELIK,12);kiris(m,(112,-56,262),(112,56,262),4,4,CELIK)
    for i in range(5): m.sil((112,-56,240+i*8),(112,-56,244+i*8),10,8,BEYAZ,14);m.sil((112,20,176+i*8),(112,20,180+i*8),12,9,BEYAZ,14)
    m.sil((112,56,262),(112,56,292),1.6,None,CELIK,8);[m.sil((112,56,288),(112+20*c_(k*2*pi/3),56+20*s_(k*2*pi/3),288),1,None,CELIK,6) for k in range(3)];[m.sil((112+20*c_(k*2*pi/3),56+20*s_(k*2*pi/3),284),(112+20*c_(k*2*pi/3),56+20*s_(k*2*pi/3),292),5,2,KOYU,10) for k in range(3)]
    Q=[V((140,-34,90)),V((140,34,90)),V((176,34,150)),V((176,-34,150))];Q=[V((190,-36,74)),V((190,36,74)),V((140,36,128)),V((140,-36,128))];yuz(m,Q,[px('PANEL2',0,0),px('PANEL2',1,0),px('PANEL2',1,1),px('PANEL2',0,1)],(100,0,60));yuz(m,[q-V((2,0,2)) for q in Q],[pal(KOYU)]*4,(400,0,300));m.sil((160,0,48),(163,0,98),4,3,CELIK,10)
    donel(m,(250,120,8),(0,0,1),[(0,34),(8,38),(20,36),(34,22),(40,0)],lambda a,t:pal(BAKIR,a*5+t),28);[m.sil((250+34*c_(k*2*pi/3),120+34*s_(k*2*pi/3),14),(250+44*c_(k*2*pi/3),120+44*s_(k*2*pi/3),0),2.4,2,CELIK,8) for k in range(3)];m.yol([(100,60,46),(130,90,10),(170,130,4),(205,110,4),(222,120,12)],2.2,BAKIR,6);return m
def kalkis():                                            # drone kalkış levhası, sahibin işareti
    m=N();n=32;R=88.;f=lambda k,r,z:(r*c_(k*2*pi/n),r*s_(k*2*pi/n),z);P=[f(k,R,5) for k in range(n)];yuz(m,P,[px('HEDEF',.5+p[1]/R*.47,.5+p[0]/R*.47) for p in P],(0,0,-99));donel(m,(0,0,0),(0,0,1),[(-14,98),(3,96),(5,88)],lambda a,t:pal(KOYU,a*6),n)
    for k in range(4): a=k*pi/2+pi/4;p=V((98*c_(a),98*s_(a),0));m.sil(p,p+V((0,0,9)),5,4,KOYU,10);m.sil(p+V((0,0,9)),p+V((0,0,12)),3,2,SARI,10)
    return m
L=dict(Kalkis=kalkis,Pist=pist,Ev=ev,Tunel=tunel,Sera=sera,Isru=isru,Reaktor=reaktor,Kule=kule,Inis=inis,Gezici=gezici,Sondaj=sondaj);sc=bpy.context.scene;yer=dict(Kalkis=(1300,700),Pist=(0,0),Inis=(0,0),Ev=(1900,-300),Tunel=(1130,-1750),Sera=(2700,900),Isru=(1100,1500),Reaktor=(2500,-1500),Kule=(3300,-500),Gezici=(700,-1350),Sondaj=(700,1950))
for ad,f in L.items():
    q=f();q=q if isinstance(q,tuple) else (q,)
    for x,ek,mt in zip(q,('','Cam'),('M_MR_Us','M_MR_UsCam')):
        o=x.yaz(ad+ek);o.name=o.data.name='SM_MU_'+ad+ek;o.data.materials[0]=bpy.data.materials.get(mt) or bpy.data.materials.new(mt);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        bpy.ops.export_scene.fbx(filepath=D+'Modeller/SM_MU_%s.fbx'%(ad+ek),use_selection=True,apply_unit_scale=False,global_scale=.01,axis_forward='X',axis_up='Z',mesh_smooth_type='FACE',use_tspace=False,bake_anim=False);X,Y=yer[ad];o.location=(X,-Y,6 if ad=='Inis' else 0)
if _arg:
    a=bpy.data.materials['M_MR_Us'];a.use_nodes=True;Nn=a.node_tree;bs=Nn.nodes['Principled BSDF'];t=Nn.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(D+'Doku/T_MU_Us.png');Nn.links.new(t.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.6
    g=bpy.data.materials['M_MR_UsCam'];g.use_nodes=True;b=g.node_tree.nodes['Principled BSDF'];b.inputs['Alpha'].default_value=.18;b.inputs['Base Color'].default_value=(.7,.75,.8,1)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.30,.20,1);l=bpy.data.lights.new('s','SUN');l.energy=3.4;l.color=(1,.9,.78);l.angle=.01;q=bpy.data.objects.new('s',l);q.rotation_euler=(.8,.25,.9);sc.collection.objects.link(q)
    bpy.ops.mesh.primitive_plane_add(size=60000);pm=bpy.data.materials.new('yer');pm.use_nodes=True;pm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.32,.15,.08,1);pm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1;bpy.context.object.data.materials.append(pm)
    sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.render.resolution_x=1500;sc.render.resolution_y=780;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG'
    for i,(e,t_,ln) in enumerate((((-1900,2300,1300),(1500,-150,150),32),((3900,3000,900),(1500,0,150),34))):
        cd=bpy.data.cameras.new('c');cm=bpy.data.objects.new('c',cd);e,t_=V((e[0],-e[1],e[2])),V((t_[0],-t_[1],t_[2]));cm.location=e;cm.rotation_euler=(t_-e).to_track_quat('-Z','Y').to_euler();cd.lens=ln;cd.clip_end=99999;sc.collection.objects.link(cm);sc.camera=cm;sc.render.filepath=_arg.replace('.jpg','_%d.jpg'%i);bpy.ops.render.render(write_still=True)
