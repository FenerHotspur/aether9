# Evlerin önü (sahibin renkli dünya paketi: begonvil, renkli bisikletler) -> Paket/Dis/SM_DV_EvBahceA.fbx, SM_DV_EvBahceB.fbx, SM_DV_BisikletRaf.fbx. Doku: T_DV_Renk (a9_dv_renk.py).
#   python3 Tools/a9_dv_evbahce.py        Eksen evle aynı (a9_dv_mahalle.py): ön duvar y=0, ön taraf -y, taş yol x -0.75..0.65, araç yeri x 6.1..11.4.
k_=open('/home/claude/aether9/Tools/a9_dv_renk.py',encoding='utf-8').read();exec(k_[:k_.index("# ================ MOLA")].replace("cv2.imwrite(","(lambda *a:0)("))
def tek(z,r,c,s): n=22;P=[(c[0]+r*math.cos(2*math.pi*i/n),c[1],c[2]+r*math.sin(2*math.pi*i/n)) for i in range(n+1)];[bo(a,b,s,z,6) for a,b in zip(P,P[1:])]
def bisiklet(ad,sepet=False,cocuk=1.):                                     # x boyunca, tekerlek ekseni y; 1960'ların dolgun lastikli şehir bisikleti
    n0=len(V);R=.33
    for x in(-.52,.52):
        tek('koyu',R-.022,(x,0,R),.022);tek('celik',R-.050,(x,0,R),.010);bo((x,-.045,R),(x,.045,R),.022,'celik',8)
        for i in range(12): a=2*math.pi*i/12;bo((x,(.02,-.02)[i%2],R),(x+(R-.05)*math.cos(a),0,R+(R-.05)*math.sin(a)),.0022,'celik',3)
        P=[(x+(R+.030)*math.cos(t),0,R+(R+.030)*math.sin(t)) for t in np.linspace((.10,.35)[x>0]*math.pi,(1.0,.92)[x>0]*math.pi,9)];[bo(a,b,.024,ad,6) for a,b in zip(P,P[1:])]
    k=(-.06,0,.30);s=(-.20,0,.72);g=(.36,0,.80);g2=(.385,0,.70)
    for a,b,r in((k,s,.016),(s,(g[0]-.01,0,g[2]-.02),.015),(k,g2,.019),((-.10,0,.42),(.375,0,.74),.012)): bo(a,b,r,ad,8)
    for y in(-.05,.05): bo((-.52,y,R),(k[0],y*.6,k[2]),.010,ad,6);bo((-.52,y,R),(s[0]+.02,y*.4,s[2]-.04),.009,ad,6);bo((.52,y,R),(.42,y*.8,.68),.012,ad,6)
    bo((.42,0,.66),(.35,0,.94),.017,ad,8);bo((.35,-.05,.96),(.35,.05,.96),.013,'celik',6);[boru([(.35,y*.05,.96),(.37,y*.16,1.02),(.22,y*.29,1.00),(.12,y*.30,.985)],.011,'celik',6) for y in(1,-1)];[bo((.20,y*.292,.998),(.10,y*.302,.982),.017,'krem',8) for y in(1,-1)]
    bo((-.20,0,.70),(-.235,0,.84),.013,'celik',6);lat((-.27,0,.835),[(.001,0,1),(.105,.005,.9),(.115,.035,.6),(.085,.060,.3),(.001,.066,0)],'koyu',12);bo((-.20,0,.868),(-.06,0,.862),.030,'koyu',8,.014)
    bo((k[0],-.05,k[2]),(k[0],-.062,k[2]),.085,'celik',16);[bo((k[0],y*.07,k[2]),(k[0]+y*.12,y*.07,k[2]-y*.11),.009,'celik',5) for y in(1,-1)];[ku((k[0]+y*.12,y*.11,k[2]-y*.11),(.085,.06,.02),'koyu') for y in(1,-1)]
    bo((-.40,-.055,R+.012),(-.06,-.055,.375),.011,ad,6);bo((.41,0,.80),(.47,0,.80),.040,'celik',12,.032);bo((-.80,0,.52),(-.83,0,.52),.026,'kirmizi',8)
    if sepet:
        for z in(.80,.90,1.0): [bo(a,b,.006,'saksi',4) for a,b in zip([(.48,-.15,z),(.74,-.15,z),(.74,.15,z),(.48,.15,z)],[(.74,-.15,z),(.74,.15,z),(.48,.15,z),(.48,-.15,z)])]
        [bo((x,y,.79),(x,y,1.0),.005,'saksi',4) for x in np.linspace(.48,.74,6) for y in(-.15,.15)];[bo((x,y,.79),(x,y,1.0),.005,'saksi',4) for y in np.linspace(-.15,.15,6) for x in(.48,.74)];ku((.61,0,.79),(.26,.30,.012),'saksi');n=len(V);cicek(.11,.12,.0,('sari','begonvil'),10,.45)
        for i in range(n,len(V)): V[i]=(V[i][0]+.61,V[i][1],V[i][2]+.90)
    bo((-.10,.03,.29),(-.02,.24,.01),.009,'celik',5);D=np.array(((1,0,0),(0,math.cos(.10),math.sin(.10)),(0,-math.sin(.10),math.cos(.10))))   # ayağına yaslı
    for i in range(n0,len(V)): V[i]=tuple(D@np.array(V[i])*cocuk)
def tarh(x0,x1,y,c1,c2):                                                  # pencere altı çiçek tarhı: beyaz taş kenar, toprak, kümeler
    ku(((x0+x1)/2,y,.05),(x1-x0,.74,.14),'toprak');n=round((x1-x0)/.30)
    for i in range(n): x=x0+(x1-x0)*(i+.5)/n;ku((x,y-.40+rg.normal(0,.012),.07),(.26,.12,.18),'beyaz')
    for x in(x0,x1): [ku((x,y+o,.07),(.12,.24,.18),'beyaz') for o in(-.24,.04,.30)]
    m=round((x1-x0)/.62)
    for i in range(m): yer(lambda:cicek(.30,.36,0,(c1,c2)[i%2],13,.8),x0+(x1-x0)*(i+.5)/m,y+rg.normal(0,.04),rg.uniform(0,6),.12)
def begonvil(cic,x0,x1,kx):                                               # kafes, gövde ve saçaktan sarkan begonvil
    for x in(kx-.30,kx,kx+.30): bo((x,-.07,.10),(x,-.07,2.30),.012,'beyaz',4)
    for z in(.5,.95,1.4,1.85,2.25): bo((kx-.36,-.085,z),(kx+.36,-.085,z),.011,'beyaz',4)
    boru([(kx-.05,-.20,.0),(kx+.05,-.14,.55),(kx-.10,-.13,1.1),(kx+.04,-.14,1.7),(kx-.02,-.30,2.2),(kx-.3,-.72,2.42)],.024,'toprak',6);boru([(kx-.10,-.13,1.1),(kx+.22,-.13,1.6),(kx+.1,-.2,2.2)],.014,'toprak',5)
    for z,r in((.75,.17),(1.10,.24),(1.48,.27),(1.86,.29),(2.18,.27)): yer(lambda:cicek(r,r*1.05,0,cic,int(26*r/.25),.8),kx+rg.normal(0,.05),-.20,0.,z)
    n=max(2,round((x1-x0)/.42))
    for i in range(n):
        x=x0+(x1-x0)*i/(n-1);r=.20+.10*math.sin(1.3*i+.6)**2;yer(lambda:cicek(r,r,0,cic,15,.6),x,-.74,0.,2.44)
        if i%2: yer(lambda:cicek(r*.62,.30,0,cic,10,.4),x+.1,-.80,0.,2.10)
def ip(x0,x1,y):                                                          # çamaşır ipi: iki direk, havlular, bir iş tulumu
    [(bo((x,y,-.1),(x,y,1.95),.030,'beyaz',8),bo((x,y-.38,1.90),(x,y+.38,1.90),.020,'beyaz',6)) for x in(x0,x1)]
    for o in(-.34,.34): P=[(x0+(x1-x0)*t,y+o,1.90-.10*math.sin(math.pi*t)) for t in np.linspace(0,1,9)];[bo(a,b,.004,'celik',3) for a,b in zip(P,P[1:])]
    def bez(xa,w,h,ad,o=-.34,ad2=None):
        n=10;m=6;Z=lambda x:1.90-.10*math.sin(math.pi*(x-x0)/(x1-x0));f=lambda i,j:(xa+w*i/n,y+o+.045*math.sin(i*1.7+xa*3)*(j/m)+.012*math.sin(i*3.1),Z(xa+w*i/n)-h*j/m)
        for j in range(m):
            for i in range(n): iki([f(i,j+1),f(i+1,j+1),f(i+1,j),f(i,j)],ad2 if ad2 and j%2 else ad)
        [ku((xa+w*t,y+o,Z(xa+w*t)+.02),(.014,.022,.07),'saksi') for t in(.08,.92)]
    bez(x0+.25,.62,.92,'turkuaz',ad2='krem');bez(x0+1.02,.55,.80,'sari');bez(x0+1.72,.60,.95,'beyaz',ad2='kirmizi');bez(x0+.40,.50,.62,'pembe',.34)
    xa=x0+1.15;z=1.83;[iki(P_,'mavi') for P_ in([(xa,y+.34,z-.62),(xa+.52,y+.34,z-.62),(xa+.52,y+.34,z),(xa,y+.34,z)],[(xa,y+.34,z-1.30),(xa+.24,y+.36,z-1.30),(xa+.25,y+.34,z-.62),(xa,y+.34,z-.62)],[(xa+.28,y+.32,z-1.30),(xa+.52,y+.34,z-1.30),(xa+.52,y+.34,z-.62),(xa+.27,y+.34,z-.62)],[(xa-.20,y+.34,z-.52),(xa,y+.34,z-.20),(xa,y+.34,z),(xa-.05,y+.34,z)],[(xa+.52,y+.34,z-.20),(xa+.72,y+.34,z-.52),(xa+.57,y+.34,z),(xa+.52,y+.34,z)])];iki([(xa+.05,y+.332,z-.22),(xa+.17,y+.332,z-.22),(xa+.17,y+.332,z-.10),(xa+.05,y+.332,z-.10)],'beyaz')
def bit(ad): fbx(ad);print(ad,len(V),'köşe',sum(len(f)-2 for f in F),'üçgen');V.clear();F.clear();U.clear();M.clear()
begonvil(('begonvil','pembe'),2.2,5.9,5.55);tarh(-5.55,-2.1,-.52,('kirmizi','sari'),('kadife','beyaz'));yer(lambda:masa('kirmizi','beyaz'),3.4,-3.9,.5);yer(lambda:bisiklet('kirmizi',True),2.2,-1.35,.16);yer(lambda:bisiklet('sari',False,.72),3.75,-1.55,-.35);[yer(lambda:saksi(c),x,-1.0,0.,0.) for x,c in((-1.18,'pembe'),(1.22,'kadife'))];yer(lambda:kutu_('turkuaz'),4.4,-3.2,.6);bit('SM_DV_EvBahceA')
begonvil(('begonvil','kirmizi'),3.,5.9,5.55);tarh(-5.55,-2.1,-.52,('begonvil','pembe'),('sari','beyaz'));ip(-5.4,-2.5,-4.0);yer(lambda:bisiklet('turkuaz',True),2.3,-1.4,-.12);yer(bank,2.9,-3.6,-math.pi/2+.2);[yer(lambda:saksi(c),x,-1.0,0.,0.) for x,c in((-1.18,('kirmizi','sari')),(1.22,'pembe'))];lat((-1.9,-4.5,0),[(.001,0,1),(.17,0,1),(.24,.24,.4),(.255,.25,.3),(.235,.24,.2),(.17,.03,.1),(.001,.025,0)],'saksi',14);bit('SM_DV_EvBahceB')
ku((0,0,-.03),(3.6,2.0,.12),'beton');[(bo((x,-.35,0),(x,-.35,.52),.020,'celik',6),bo((x,-.35,.52),(x+.0,-.10,.52),.020,'celik',6),bo((x,-.10,.52),(x,-.10,0),.020,'celik',6)) for x in np.arange(-1.6,1.7,.2)];[bo((-1.65,y,.03),(1.65,y,.03),.022,'celik',6) for y in(-.35,-.10)]
for x,c,b in((-1.3,'mavi',0),(-.7,'kirmizi',1),(-.1,'sari',0),(.5,'turkuaz',1),(1.3,'turuncu',0)): yer(lambda:bisiklet(c,b),x,.22,-math.pi/2,.03)
bit('SM_DV_BisikletRaf')
