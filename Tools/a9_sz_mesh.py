# Soyuz 7K-OKS iniş aracının içi (alternatif tarih görevi). python3 Tools/a9_sz_mesh.py [pisir|bak|hepsi] [boyut] [örnek]
# cm. Eksenler mürettebatın bakışına göre: +X göğsün önü (kapak yönü), +Y sağ, +Z baş yönü. Isı kalkanı x=0, kapak x=196. Ölçü: çap 2,2 m, boy 2,1 m; şişme 4 m3 (yayımlanmış). İç düzen yaklaşıktır, sahibinin çizimleri kullanılmadı.
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from a9_sz_doku import YK
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'a9_mc_mesh.py'),encoding='utf-8').read().split('# ---------------------------------------------------------------- pencere bölmesi')[0]
exec(src.replace('from a9_mc_doku import YK','pass'))
D='Kaynak_Varliklar/Historic/Soyuz/';NN=YK['N'];GOZ=V((50,-54,34));rnd=__import__('random').Random(71)
uvk=lambda r,u,v:px(r[0]+r[2]*u,r[1]+r[3]*v)                 # atlas dikdörtgeninde (u sağa, v aşağı)
# ---------------------------------------------------------------- kabuk: çan biçimi, içi kaplama yastıkları
PROF=[(8,98),(30,104),(60,103),(90,97),(120,87),(150,72),(172,56),(184,44),(190,38)]
def yarici(x):
    for (a,r),(b,q) in zip(PROF,PROF[1:]):
        if x<=b: t=max(0,(x-a)/(b-a));return r+(q-r)*t
    return PROF[-1][1]
def duvar(x,a,o=0.): r=yarici(x)-o;return V((x,math.sin(a)*r,math.cos(a)*r))         # a=0 baş yönü, +90 sağ
PEN=[(78,math.radians(q)) for q in(-88,88)]                                       # iki yuvarlak pencere
nx_,na_=30,72
for i in range(nx_):
    for j in range(na_):
        x0,x1=8+182*i/nx_,8+182*(i+1)/nx_;a0,a1=2*pi*j/na_,2*pi*(j+1)/na_;m_=duvar((x0+x1)/2,(a0+a1)/2)
        if any((m_-duvar(*p)).length<12.5 for p in PEN): continue
        g.yuz([duvar(x0,a0),duvar(x0,a1),duvar(x1,a1),duvar(x1,a0)],'KUMAS')
g.don((8,0,0),(-1,0,0),[(0,98),(5,90),(8,60),(9,0)],'KUMAS',48)
# kaplama: dikişli yastık dilimleri
X_=[14,46,78,110,140,164]
for i,(xa,xb) in enumerate(zip(X_,X_[1:])):
    n_=20 if i<3 else 16 if i<4 else 12
    for j in range(n_):
        a=2*pi*(j+.5)/n_;xm=(xa+xb)/2;p=duvar(xm,a,1.0)
        if any((p-duvar(*q)).length<27 for q in PEN): continue
        t=(duvar(xb,a)-duvar(xa,a)).normalized();w=V((0,math.cos(a),-math.sin(a)));n=t.cross(w).normalized();m=M((t,w,n)).transposed()
        g.yastik(p,(xb-xa+1.0,2*pi*yarici(xm)/n_+1.0,4.2),'KEPLIN' if (i+j)%5 else 'KEPLIN2',m,3.2,5.2)
        [civata(g,p+t*s_*(xb-xa)*.0+w*q*(2*pi*yarici(xm)/n_)*.0-n*0,-n if n.dot(p*-1)<0 else n,.0001) for s_,q in()]
for x in(46,110,164):                                   # taşıyıcı kuşaklar
    R=[duvar(x,2*pi*q/64,3.2) for q in range(65)]
    g.boru(R,2.0,'PANEL2',8,False)
# pencereler: kalın çerçeve, cam oyunda ayrı
def cerceve(x,a):
    p=duvar(x,a);n=V((0,-math.sin(a),-math.cos(a)));t=(duvar(x+4,a)-duvar(x-4,a)).normalized();n=(n-t*n.dot(t)).normalized();o=p-n*7
    g.don(o,n,[(0,10.4),(9,10.4),(10.4,11),(11.4,12.6),(11.2,15.4),(9.6,16.6),(4,17),(0,17)],'PANEL',40);g.don(o,n,[(1.2,10.3),(1.2,9.6),(2.4,9.4),(2.4,10.2)],'LASTIK',40)
    for q in range(12): b=2*pi*q/12;e=n.orthogonal().normalized();f=n.cross(e);civata(g,o+n*10.9+(e*math.cos(b)+f*math.sin(b))*14.2,n,.8)
    return o,n
PC=[cerceve(*q) for q in PEN]
# ---------------------------------------------------------------- kapak çerçevesi (x=190), kapak ve çark ayrı mesh
KX=188.
g.don((KX+2,0,0),(-1,0,0),[(0,30),(5,30.4),(6.5,32),(6.8,37),(4,40),(0,40)],'GRI',56);g.don((KX+2,0,0),(-1,0,0),[(5.2,31.4),(6.9,31.0),(7.1,30.2),(5.4,29.8)],'LASTIK',56)
for q in range(8): a=2*pi*(q+.5)/8;p=V((KX-5,math.cos(a)*34.6,math.sin(a)*34.6));g.kutu(p,(5,5.2,3.2),'ALU',M.Rotation(-a,3,'X') if 0 else None,.5);g.sil(p+V((-3,0,0)),p+V((-5.4,0,0)),1.2,'ALUK',12)
# ---------------------------------------------------------------- üç koltuk: yelpaze, ayaklar birbirine yakın değil; yatak kabuğu, minder, kemer
def koltuk(y,aci,ad):
    m=M.Rotation(aci,3,'X');T=lambda x,yy,z:V((0,y,0))+m@V((x,yy,z))
    for q,(z,b,w) in enumerate(((36,26,30),(12,24,38),(-12,24,38),(-34,20,36))): g.yastik(T(18+(2 if q==0 else 0),0,z),(9,w,b),'KUMAS',m,2.8,2.4);[g.yastik(T(23,s_*(w/2-1),z),(15,6,b),'KUMAS',m,2.6,2.4) for s_ in(-1,1)]
    g.izgara([[T(13-abs(s_)*0,s_*22,zz) for s_ in(-1,-.6,-.2,.2,.6,1)] for zz in(52,30,0,-30,-48)],'ALUK');g.izgara([[T(13+f*14,s_*22.6,zz) for f in(0,1)] for zz in(-48,0,52) for s_ in(1,)],'PANEL2')
    for s_ in(-1,1): g.izgara([[T(13,s_*22.4,zz),T(27,s_*24.6,zz)] for zz in(-46,-10,20,50)],'PANEL2');g.boru([T(27,s_*24.6,zz) for zz in(-46,-10,20,50)],1.1,'ALUK',8)
    for s_ in(-1,1): g.boru([T(25,s_*9,46),T(33,s_*9.5,26),T(33,s_*7.5,2),T(29,s_*3,-14)],1.7 if 0 else 1.5,'KAYIS',6)
    g.sil(T(33,0,-14),T(35.5,0,-14),4.2,'ALU',24);g.sil(T(35.4,0,-14),T(36.4,0,-14),2.6,'KIRMIZI',20)
    g.sil(T(10,0,20),T(-2,0,20),5,'ALUK',16)
    g.kutu(T(34,0,-52),(26,34,6),'KUMAS',m,2)
KOL=[(0,0),(-62,math.radians(13)),(62,math.radians(-13))]
for q,(y,a) in enumerate(KOL): koltuk(y,a,q)
# ---------------------------------------------------------------- ana panel: gövdeye dik, komutanın önünde 92 x 46
PX_=118.;PH=(-34.,8.);PW=46.
def pn(a,b,o=0.): return V((PX_-o+(b+13)*.10,a,b))           # a sağa, b yukarı, o yüze doğru
PNN=V((-1,0,.10)).normalized()
g.izgara([[pn(a,b) for a in[-PW+2*PW*q/24 for q in range(25)]] for b in[PH[0]+(PH[1]-PH[0])*q/12 for q in range(13)]],'PANEL')
for (a,b,w,h) in((0,PH[1]+1,2*PW+4,2.4),(0,PH[0]-1,2*PW+4,2.4)): g.kutu(pn(a,b,1),(5,w,h),'PANEL2',None,.7)
for a in(-PW-1,PW+1): g.kutu(pn(a,-13,1),(5,2.4,PH[1]-PH[0]+4),'PANEL2',None,.7)
g.kutu((PX_+13,0,-13),(22,2*PW-2,PH[1]-PH[0]-2),'KOYU',None,1.5)
for a in(-44,-15,15,44):
    for b in(PH[0]+2,PH[1]-2): civata(g,pn(a,b),PNN,.9)
KD={}
def pusula(ad,a,b,r,i,n=36):
    x,y=(i%4)*YK['D']+YK['D']/2,(i//4)*YK['D']+YK['D']/2;R=YK['D']/2;rr=r*.93;KD[ad]=(a,b,r)
    g.yuz([pn(a+math.cos(t)*rr,b+math.sin(t)*rr,.35) for t in[2*pi*k/n for k in range(n)]],[px(x+math.cos(t)*R*.985,y-math.sin(t)*R*.985) for t in[2*pi*k/n for k in range(n)]])
    g.don(pn(a,b),PNN,[(0,r+.6),(.9,r+.5),(1.7,r-.05),(1.6,r-.35),(.35,rr)],'KOYU',n)
    for t in(.25,.75,1.25,1.75): civata(g,pn(a+math.cos(t*pi)*(r+1.2),b+math.sin(t*pi)*(r+1.2)),PNN,.5)
pusula('basinc',-36,-1,6.6,0);pusula('bo',-36,-18,5.6,1);pusula('oksijen',-22.5,-18,5.6,2);pusula('saat',-21.5,-1,6.0,3);pusula('g',22.5,-18,5.6,5);pusula('irtifa',36,-18,5.6,6)
# küre: sağ üstte yuvarlak pencerede dönen yer küresi (ayrı mesh)
KU=(29.5,-1.,7.4);g.don(pn(KU[0],KU[1]),PNN,[(0,8.6),(1.4,8.4),(2.0,7.6),(1.2,7.2),(-1.5,7.2)],'ALUK',40);g.don(pn(KU[0],KU[1],-1.4),PNN,[(0,7.3),(-9,7.3),(-9,0)],'SIYAH',32)
# lamba tabloları: orta, 2 x 4; oyun tek tek yakar (ayrı mesh: SM_SZ_Lamba)
LY=[]
for i in range(8): a,b=-6.4+(i%2)*12.8,4.2-(i//2)*5.4;LY.append((a,b));g.kutu(pn(a,b,.3),(1.2,12.2,4.9),'KOYU',None,.3)
def plaka(ad,a,b,w,h,o=.12,u=None): r=YK['PLAKA'][ad] if isinstance(ad,str) else ad;P=[(a-w/2,b-h/2),(a+w/2,b-h/2),(a+w/2,b+h/2),(a-w/2,b+h/2)];g.yuz([pn(*p,o) for p in P],[uvk(r,0,1),uvk(r,1,1),uvk(r,1,0),uvk(r,0,0)])
plaka('YANTAR',0,-15.6,20,4.4)
# optik görüş ekranı (Vzor yeri): ortada altta yuvarlak buzlu cam
x,y=(7%4)*384+192,384+192;n=40;g.yuz([pn(math.cos(t)*7.4,-25.6+math.sin(t)*7.4,.3) for t in[2*pi*k/n for k in range(n)]],[px(x+math.cos(t)*190,y-math.sin(t)*190) for t in[2*pi*k/n for k in range(n)]]);g.don(pn(0,-25.6),PNN,[(0,8.6),(2.6,8.4),(3.2,7.8),(.3,7.4)],'LASTIK',n)
# anahtarlar
def salter(a,b,u='ALU'): g.don(pn(a,b),PNN,[(0,1.5),(.5,1.4),(.6,.9),(.6,0)],'ALUK',12);p=pn(a,b,.5);g.sil(p,p+PNN*2.3+V((0,0,1.0)),.42,u,8)
for j,b in enumerate((-29.5,)):
    for i in range(7): salter(-41+i*4.2,b);salter(16+i*4.2,b,'KIRMIZI' if i==6 else 'ALU')
plaka('SVET',-34,-25.2,9,2.6);plaka('VOZD',-22,-25.2,9,2.6);plaka('SVYAZ',21,-25.2,9,2.6);plaka('RAZ',33,-25.2,9,2.6)
g.boru([pn(-46,10,0),pn(-46,15,6),pn(46,15,6),pn(46,10,0)],1.4,'PANEL2',10)      # tutunma çubuğu
# panelin iki yanında kutular, borular, kablolar
for s_ in(-1,1):
    g.kutu((112,s_*64,-26),(30,26,30),'PANEL2',M.Rotation(s_*.25,3,'Z'),2);g.kutu((96,s_*68,-30),(1.2,20,22),'PANEL',M.Rotation(s_*.25,3,'Z'),.4)
    for q in range(4): p=V((97,s_*(62+q*4.2),-22));g.sil(p,p+V((-3,0,0)),1.3,'ALUK',12)
    for q,(u,r) in enumerate((('SIYAH',.9),('KAYIS',.7),('SIYAH',.6),('MAVI',.7),('SIYAH',1.1))): g.boru([duvar(20,s_*(2.2+q*.05),8),duvar(60,s_*(2.15+q*.05),7.5),duvar(96,s_*(2.0+q*.06),8),V((112,s_*(50+q*2),-38)),V((126,s_*(30+q*2),-24))],r,u,8)
    g.kutu(duvar(60,s_*2.55,14),(52,24,16),'GRI',M.Rotation(-s_*2.55+pi,3,'X'),2.5)
    g.boru([duvar(120,s_*.7,6),duvar(120,s_*.7,12),duvar(150,s_*.55,12),duvar(150,s_*.55,6)],1.2,'SARI',10)                                              # tutamak
# kumanda kolları: komutanın iki yanında
for s_ in(-1,1): p=V((62,s_*27,-10));g.kutu(p,(10,7,12),'PANEL2',None,1.2);g.don(p+V((0,0,6)),(0,0,1),[(0,3),(1.6,2.8),(2.6,1.4),(6,1.2),(9,1.9),(14,2.0),(16,1.2),(16.4,0)],'SIYAH',18)
# baş üstü: hava tüpleri, lambalar, yük filesi
for q in(-1,1): g.sil((26,q*30,84),(74,q*30,86),6.4,'PANEL2',24,2.4);[g.boru([V((x,q*30+math.cos(t)*6.9,85+math.sin(t)*6.9)) for t in[2*pi*z/20 for z in range(21)]],.7,'ALU',6,False) for x in(38,62)]
LB=[(100,s_*40,58) for s_ in(-1,1)]
for p in LB: p=V(p);n=(V((40,0,0))-p).normalized();g.don(p-n*3,n,[(0,0),(0,6),(4,7),(5,6.4)],'GRI',28);g.don(p-n*3,n,[(3.6,0),(3.6,6.2)],'BEYAZ',28)
def ag(m0,w,h,n):                                         # yük filesi
    e=(duvar(96,.9,9)-duvar(56,.9,9));
g.yastik(duvar(52,2*pi-1.05,13),(34,26,16),'KEPLIN2',None,2.6,2.4);g.yastik(duvar(48,1.05,13),(38,24,17),'KAYIS',None,2.6,2.4)
for s_ in(-1,1):
    for q in range(5): g.boru([duvar(34+q*9,s_*(.72+z*.11),19+4*math.sin(z/6*pi)*0+2) for z in range(7)],.28,'KAYIS',5)
    for z in range(7): g.boru([duvar(34+q*9,s_*(.72+z*.11),21) for q in range(5)],.28,'KAYIS',5)
# elle çevrilen valf (1971'den sonra eklenen): sol koltuğun önünde, panelin sol kenarında
VA=V((101,-58,-6));VN=(GOZ-VA).normalized();g.sil(VA-VN*16,VA-VN*2,3.2,'ALUK',20);g.don(VA-VN*3,VN,[(0,5.4),(2,5.4),(2.6,4.6),(2.6,0)],'PANEL2',28);g.boru([VA-VN*10,VA-VN*12+V((6,-14,-4)),duvar(112,-1.75,5)],2.2,'ALU',12)
e=VN.cross(V((0,0,1))).normalized();e=-e if e.y<0 else e;f=e.cross(VN);f=f if f.z>0 else -f
for ad,dz,w in(('KLAPAN',10.4,17),('YON',-10.4,17)):
    r=YK['PLAKA'][ad];o=VA+f*dz-VN*2;h=w*r[3]/r[2];g.yuz([o-e*w/2-f*h/2,o+e*w/2-f*h/2,o+e*w/2+f*h/2,o-e*w/2+f*h/2],[uvk(r,0,1),uvk(r,1,1),uvk(r,1,0),uvk(r,0,0)]);g.kutu(o-VN*.6,(1,w+1.2,h+1.2),'KOYU',M((VN,e,f)).transposed(),.3)
g.boru([VA+f*10-VN*4,VA-f*10-VN*4],1.2,'PANEL2',8)
# kapak yazısı: çerçevenin altında
r=YK['PLAKA']['LUK'];g.yuz([V((KX-5.2,-12,-43.5)),V((KX-5.2,12,-43.5)),V((KX-5.2,12,-39.0)),V((KX-5.2,-12,-39.0))],[uvk(r,0,1),uvk(r,1,1),uvk(r,1,0),uvk(r,0,0)])
# kontrol listesi: sol dizin önünde, lastikle panele asılı
r=YK['LISTE'];o=V((92,-33,-27));lm_=M.Rotation(math.radians(-14),3,'Y')@M.Rotation(math.radians(6),3,'X');P=[o+lm_@V((0,a,b)) for a,b in((-9,-12),(9,-12),(9,12),(-9,12))];g.kutu(o+lm_@V((.6,0,0)),(.8,19,25),'KOYU',lm_,.3);g.yuz([p-V((.1,0,0)) for p in P],[uvk(r,0,1),uvk(r,1,1),uvk(r,1,0),uvk(r,0,0)]);g.boru([o+lm_@V((0,0,12)),pn(-33,-33,2)],.18,'KAYIS',4)
# dış karanlık kabuk
g.don((-6,0,0),(1,0,0),[(0,0),(0,118),(70,118),(130,104),(180,72),(200,52),(202,0)],'DIS',32)
sabit=g.yaz('SM_SZ_Kabin')
def tek(ad,f_): h=G();f_(h);return h.yaz(ad)
def f_(h): h.yuz([(-.55,.5,-2.4),(-.55,-.5,-2.4),(-.55,-.24,8.6),(-.55,0,9.4),(-.55,.24,8.6)],'BEYAZ');h.don((-.2,0,0),(-1,0,0),[(0,1.3),(.6,1.2),(.8,.8),(.8,0)],'SIYAH',16)
ibre=tek('SM_SZ_Ibre',f_)
def f_(h):                                                 # kapak: pivot merkez, -X içeri bakar
    h.don((0,0,0),(-1,0,0),[(0,0),(0,29.6),(4,29.6),(6,28),(6.6,20),(8.4,16),(8.8,0)],'PANEL',56)
    for q in range(6): a=2*pi*q/6;h.boru([(-7,math.cos(a)*9,math.sin(a)*9),(-6.4,math.cos(a)*27,math.sin(a)*27)],1.3,'ALUK',8)
    h.sil((-8,0,0),(-14,0,0),3.4,'ALU',24)
kapak=tek('SM_SZ_Kapak',f_)
def f_(h):                                                 # kapak çarkı: X ekseninde döner
    h.boru([(0,math.cos(t)*14,math.sin(t)*14) for t in[2*pi*z/40 for z in range(41)]],1.3,'ALUK',12,False);[h.boru([(0,0,0),(0,math.cos(a)*14,math.sin(a)*14)],1.0,'ALUK',10) for a in[2*pi*q/3+.5 for q in range(3)]];h.sil((3,0,0),(-2.4,0,0),3.0,'ALU',24);h.sil((0,0,14),(-6,0,14),1.5,'SIYAH',16)
cark=tek('SM_SZ_Cark',f_)
def f_(h): h.boru([(0,math.cos(t)*7.2,math.sin(t)*7.2) for t in[2*pi*z/36 for z in range(37)]],1.05,'KIRMIZI',12,False);[h.boru([(0,0,0),(0,math.cos(a)*7.2,math.sin(a)*7.2)],.8,'KIRMIZI',10) for a in[2*pi*q/4 for q in range(4)]];h.sil((2,0,0),(-2,0,0),2.2,'ALU',20)
vana=tek('SM_SZ_Vana',f_)
def f_(h):
    X0,Y0,W0,H0=YK['KURE'];n=40;m_=20
    for i_ in range(n):
        for j in range(m_):
            P=[];U=[]
            for a,b in((i_,j),(i_+1,j),(i_+1,j+1),(i_,j+1)): t=2*pi*a/n;e_=pi*b/m_-pi/2;P.append(V((math.cos(e_)*math.cos(t),math.cos(e_)*math.sin(t),math.sin(e_)))*7.0);U.append(px(X0+(1-a/n)*W0,Y0+H0-b/m_*H0))
            h.yuz(P,U)
kure=tek('SM_SZ_Kure',f_)
LAM=[]
for i,rr in enumerate(YK['LAMBA']):
    def f_(h,r=rr): P=[(-.55,-5.6,-2.15),(-.55,5.6,-2.15),(-.55,5.6,2.15),(-.55,-5.6,2.15)];h.yuz(P,[uvk(r,0,1),uvk(r,1,1),uvk(r,1,0),uvk(r,0,0)]);h.kutu((-.2,0,0),(.6,11.4,4.5),'KOYU',None,.15)
    LAM.append(tek('SM_SZ_Lamba%d'%i,f_))
C=G()
for o,n in PC: e=n.orthogonal().normalized();f2=n.cross(e);R=[(math.cos(2*pi*q/36),math.sin(2*pi*q/36)) for q in range(36)];C.yuz([o+n*1.8+(e*a+f2*b)*10.2 for a,b in R],[(.5+a*.5,.5+b*.5) for a,b in R])
cam=C.yaz('SM_SZ_Cam')
C=G()
for o,n in PC: e=n.orthogonal().normalized();f2=n.cross(e);C.yuz([o-n*40+(e*a+f2*b)*70 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,0),(1,0),(1,1),(0,1)])
dis=C.yaz('SM_SZ_Dis')
json.dump(dict(goz=list(GOZ),ibre={k:list(pn(a,b,.5))+[r] for k,(a,b,r) in KD.items()},pnn=list(PNN),kure=list(pn(KU[0],KU[1],-2.0)),lamba=[list(pn(a,b,1.0)) for a,b in LY],kapak=[KX-4,0,0],cark=[KX-20,0,0],vana=list(VA+VN*1.0),vana_n=list(VN),lambalar=[list(p) for p in LB],pencere=[[list(o),list(n)] for o,n in PC]),open(D+'Belge/yerlesim.json','w'),indent=1)
HEP=[sabit,cam,dis,ibre,kapak,cark,vana,kure]+LAM
def malzeme(o,ad): m=bpy.data.materials.get(ad) or bpy.data.materials.new(ad);o.data.materials.clear();o.data.materials.append(m)
for o in HEP: malzeme(o,'M_SZ_Cam' if o is cam else 'M_SZ_Dis' if o is dis else 'M_SZ_Kabin' if o is sabit else 'M_SZ_Lamba' if o in LAM else 'M_SZ_Parca')
print({o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in HEP})
[bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects) if o not in HEP]
if __name__=='__main__' and len(sys.argv)>1: exec(open('Tools/a9_sz_pisir.py',encoding='utf-8').read())
