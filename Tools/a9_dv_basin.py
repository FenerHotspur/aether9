# Basın yeri ve otopark eşyası (sahibin ek paketi, 04 ve 05 numaralı resimler) -> Paket/Dis/SM_DV_Basin.fbx + SM_DV_Saat.fbx + T_DV_Basin.png.  python3 Tools/a9_dv_basin.py
# Tünel ekseni, metre: +x çıkış (roket x=330'da tam karşıda), +y sol. Saatin rakamları ayrı parçadır: uv.x = basamak, uv.y = çubuk; oyun gerçek geri sayımı yazar.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(im,k,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
S26=cv2.imread(G_+'26_saat_tribun.jpg');S25=cv2.imread(G_+'25_otopark.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
# --- saat yüzü: yanan rakamlar silinir, pencerelerin içi temiz koyu sac olur
f=ac(S26,[(138,400),(1047,374),(1047,660),(152,750)],1200,400).astype('f');koyu_=lambda h,w:np.float32((37,42,41))+gur(h,w,1.2,7)+gur(h,w,14,60)
for x0,x1,y0,y1 in((170,297,54,274),(312,437,54,274),(520,643,54,272),(658,783,54,272),(861,986,54,272),(1000,1122,54,272),(36,150,120,200),(452,502,84,240),(797,845,84,240)):
    m=np.zeros(f.shape[:2],'f');m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),1.2 if y1-y0>200 else 7)[...,None];t=f.copy();t[y0:y1,x0:x1]=koyu_(y1-y0,x1-x0);f=f*(1-m)+t*m
k=np.clip((f[...,2]-f[...,1]-10)/20,0,1)*(np.mgrid[:400,:1200][0]<296)*(f.mean(2)<95);g_=f.mean(2,keepdims=True)*np.float32((.98,1.02,1.));f=f*(1-k[...,None])+g_*k[...,None]
koy('saat',f,0,0)
# --- içecek otomatı: gerçek marka silinir, uydurma yazılar düzelir
def yaz(t,x,y,s,b,c,Q=4):
    im=Image.new('L',(t.shape[1]*Q,t.shape[0]*Q),0);ImageDraw.Draw(im).text((x*Q,y*Q),s,font=F_(b*Q),fill=255,anchor='mm');a=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f')[...,None]/255*.88;return t*(1-a)+np.float32(c[::-1])*a
S_=ac(S25,[(1057,472),(1216,480),(1218,875),(1062,857)],450,630).astype('f')
for y0,y1 in((22,40),(102,122)): S_[y0:y1,120:350]=S_[y0:y1,34:64].mean((0,1))*.0+np.float32((205,220,226))+gur(y1-y0,230,1.,5)
S_=yaz(S_,232,31,'ICE   COLD',19,(160,40,34));S_=yaz(S_,232,112,'10   CENTS',19,(160,40,34));koy('oto',S_,0,404)
t=ac(S25,[(1216,480),(1278,463),(1278,862),(1218,875)],240,630).astype('f');h_=190-78;t[78:190,44:]=t[205:205+h_,44:];m=np.linspace(0,1,24)[:,None,None];t[178:202]=t[178:202]*m+t[293:317]*(1-m);koy('otoyan',t,454,404)
koy('ototep',ac(S25,[(1066,468),(1124,453),(1270,462),(1214,476)],240,160),454,1038)
n=ac(S25,[(1307,663),(1428,672),(1430,915),(1307,898)],360,630).astype('f');g=np.float32((178,204,214))+gur(180,204,1.2,6)
g=yaz(g,102,18,'THE HALCYON HERALD',19,(30,28,26));g[32:34]=70;g=yaz(g,102,52,'MOON SHIP',30,(24,22,20));g=yaz(g,102,82,'FLIES TODAY',27,(24,22,20));g[100:172,64:140]=np.float32((92,98,100))+gur(72,76,4,30);cv2.line(g,(102,168),(102,112),(214,220,222),7)
for x in(6,148): 
    for y in range(102,172,6): g[y:y+2,x:x+50]=g[y:y+2,x:x+50]*.62
n[64:244,83:287]=g*.80;koy('gazete',n,698,404);koy('gazyan',ac(S25,[(1430,700),(1476,680),(1475,888),(1430,912)],180,420).astype('f')*.0+cv2.resize(ac(S25,[(1430,800),(1474,785),(1474,885),(1430,908)],180,210),(180,420)).astype('f'),1062,404);koy('kumbara',ac(S25,[(1343,583),(1392,588),(1392,664),(1346,655)],180,200),1062,828)
koy('baret',ac(S25,[(2036,533),(2228,546),(2223,675),(2030,659)],480,320),1204,0);koy('lox',ac(S25,[(2282,551),(2478,565),(2468,695),(2275,682)],480,320),1204,324);koy('dirg',ac(S25,[(2116,680),(2134,681),(2125,915),(2106,913)],50,600),1690,0)
koy('stop',ac(S25,[(1930,1003),(2380,1062),(2385,1108),(1915,1056)],900,110),0,1204);koy('stopu',ac(S25,[(1950,997),(2360,1050),(2360,1060),(1935,1006)],900,60),0,1318)
w_=ac(S26,[(1015,981),(1655,1064),(1640,1083),(980,1000)],900,60);koy('ahsap',w_,0,1382);koy('ray',ac(S26,[(1255,540),(1868,565),(1866,585),(1255,559)],900,50),0,1446);koy('boru',ac(S26,[(1257,582),(1268,582),(1268,650),(1257,650)],60,300),1744,0);koy('sac',ac(S26,[(450,735),(615,715),(615,775),(500,788)],400,180),904,1204);koy('kiris',ac(S26,[(642,730),(662,728),(738,1100),(716,1104)],60,600),1808,0)
koy('mavi',ac(S26,[(84,402),(134,404),(146,738),(94,732)],110,500),1872,0);koy('beton',np.float32((128,140,144))+gur(300,300,1.1,16)+gur(300,300,9,90),1308,1204);t=np.float32((52,92,146))*(1+cv2.resize(gur(300,60,1.,.5)[...,0],(60,300))[...,None]*.5+cv2.GaussianBlur(rg.normal(0,1,(300,60)).astype('f'),(0,0),sigmaX=.8,sigmaY=30)[...,None]*1.6);koy('tahtam',t,1872,504)
for i,(ad,c) in enumerate(dict(beyaz=(214,214,206),siyah=(34,34,35),celik=(130,134,136),mercek=(26,46,44),pas=(96,62,44)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.22)),i*94,1500,60 if ad=='mercek' else 255)
cv2.imwrite(K+'T_DV_Basin.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Basin'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def yer(b,x,y,yaw,z=0.):                                                  # b'den sonra eklenenleri yerine taşır
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
    for i in range(b,len(V)): a,e,h=V[i];V[i]=(x+a*c-e*s,y+a*s+e*c,h+z)
def golge(w,h,x=0,y=0): q([(x-w/2,y-h/2,.013),(x+w/2,y-h/2,.013),(x+w/2,y+h/2,.013),(x-w/2,y+h/2,.013)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge')
KW,KH_,KB=5.2,1.733,1.95;SAAT=(86.,-20.,0.)                              # saat: genişlik, boy, alt kenar; yer ve dönüş
P_=lambda u,v,x=0.:(x,KW/2-u/1200*KW,KB+KH_-v/400*KH_)
def saat():
    q([P_(1200,400),P_(1200,0),P_(0,0),P_(0,400)],[bol('saat',*v) for v in((1,1),(1,0),(0,0),(0,1))]);d=.42;y,z0,z1=KW/2,KB,KB+KH_
    for s in(-1,1): q([(0,s*y,z0),(d,s*y,z0),(d,s*y,z1),(0,s*y,z1)][::-s],[bol('mavi',*v) for v in((0,1),(1,1),(1,0),(0,0))][::-s])
    q([(0,-y,z1),(d,-y,z1),(d,y,z1),(0,y,z1)],[bol('mavi',*v) for v in((0,0),(1,0),(1,1),(0,1))]);q([(d,-y,z0),(d,y,z0),(d,y,z1),(d,-y,z1)],[bol('sac',*v) for v in((0,1),(1,1),(1,0),(0,0))]);q([(0,y,z0),(d,y,z0),(d,-y,z0),(0,-y,z0)],[bol('sac',.5,.5)]*4)
    [ku((-.03,0,z),(.06,KW+.04,.07),'mavi',cev=True) for z in(z0+.03,z1-.03)];[ku((-.03,s*(y-.02),(z0+z1)/2),(.06,.06,KH_),'mavi') for s in(-1,1)]
    p=[(-y+.25,z0),(y-.25,z0),(.75,z0-.46),(-.75,z0-.46)]
    for x,o in((.03,1),(.39,-1)): q([(x,a,b) for a,b in p][::o],[bol('sac',(a+y)/KW,(z0-b)/.5) for a,b in p][::o])
    for i in range(1,4): a,b=p[i],p[(i+1)%4];q([(.03,*a),(.39,*a),(.39,*b),(.03,*b)],[bol('sac',*v) for v in((0,0),(.2,0),(.2,1),(0,1))])
    ku((.21,0,.10),(1.7,2.7,.22),'beton');ku((.21,0,.85),(.55,.62,1.4),'beton');C=[(.21+a*.70,b*1.10,.24) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];T=[(.21+a*.24,b*.42,z0-.44) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4): j=(i+1)%4;bo(C[i],T[i],.062,'kiris',4);bo(C[i],C[j],.055,'kiris',4);bo(T[i],T[j],.045,'kiris',4);M_=lambda a,b,t:tuple(np.array(a)*(1-t)+np.array(b)*t);bo(C[i],M_(C[j],T[j],.92),.026,'kiris',4);bo(C[j],M_(C[i],T[i],.92),.026,'kiris',4)
    ku((-.09,.12,.95),(.06,.20,.26),'sac');boru([(-.09,.12,.82),(-.12,.14,.5),(-.3,.3,.24),(-.55,.6,.23)],.014,'siyah',5)
    for a in(.0,.14,.28): boru([(.2,y-.5-a+.6*t-.3,z0-(.02+(.36-a*.4)*4*t*(1-t))) for t in np.linspace(0,1,9)],.013,'siyah',4)
    golge(3.2,4.4,.2)
def rakam():
    KS=[176,314,523,660,864,1003];uz=17.;b_=lambda c,p:q([P_(*a,x=-.012) for a in p][::-1],[c]*len(p),'DV_Saat')
    for i,x0 in enumerate(KS):
        g=lambda a,y:(x0+(260-y)/193*15+a,y);w=96.;y0,y1,y2=67.,163.,260.;t=uz;o=2.5
        S=[[g(o,y0),g(w-o,y0),g(w-t-o,y0+t),g(t+o,y0+t)],[g(w,y0+o),g(w,y1-o),g(w-t,y1-t/2-o),g(w-t,y0+t+o)],[g(w,y1+o),g(w,y2-o),g(w-t,y2-t-o),g(w-t,y1+t/2+o)],[g(t+o,y2-t),g(w-t-o,y2-t),g(w-o,y2),g(o,y2)],[g(0,y1+o),g(t,y1+t/2+o),g(t,y2-t-o),g(0,y2-o)],[g(0,y0+o),g(t,y0+t+o),g(t,y1-t/2-o),g(0,y1-o)],[g(o+3,y1),g(t,y1-t/2),g(w-t,y1-t/2),g(w-o-3,y1),g(w-t,y1+t/2),g(t,y1+t/2)]]
        [b_(((i+.5)/16,(j+.5)/8),p) for j,p in enumerate(S)]
    kare=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    b_((6.5/16,.5/8),kare(56,153,126,171));[b_((7.5/16,.5/8),kare(x,y,x+17,y+19)) for x,y in((469,108),(467,199),(811,109),(810,198))]
saat();yer(0,*SAAT);n0=len(V)
# --- tribün: basın roketi (+x) seyreder, saat karşılarındadır
b=len(V);L_=4.0
for i in range(3):                                                       # sıralar: oturak ve ayak tahtası; öne (+x) doğru alçalır
    x,z=-.75*i,.46+.42*i
    for o in(-.10,.10): ku((x+o,0,z),(.185,L_,.045),'ahsap',cev=True,yz={2:'ray',3:'ray'})
    if i<2: [ku((x-.42+o,0,z-.05),(.17,L_-.2,.04),'ahsap',cev=True) for o in(-.09,.09)]
    for y in(-1.85,0,1.85): bo((x,y,0),(x,y,z-.02),.030,'boru',8);ku((x,y,.012),(.16,.16,.02),'pas')
    bo((x,-1.85,z-.10),(x,1.85,z-.10),.024,'boru',6)
for y in(-1.85,0,1.85): bo((.02,y,.14),(-2.05,y,.14),.024,'boru',6);bo((-2.05,y,0),(-2.05,y,2.32),.030,'boru',8);bo((-1.5,y,1.2),(-2.05,y,1.2),.024,'boru',6);ku((-2.05,y,.012),(.16,.16,.02),'pas')
for s in(-1,1): bo((-2.05,s*1.85,.2),(-2.05,0,1.2),.020,'boru',6);bo((-2.05,s*1.85,1.2),(-2.05,0,.2),.020,'boru',6);y=s*2.0;bo((.18,y,0),(.18,y,1.25),.030,'boru',8);bo((-.95,y,0),(-.95,y,1.85),.030,'boru',8);bo((-2.05,y,0),(-2.05,y,2.32),.030,'boru',8);bo((.22,y,.70),(-2.05,y,1.78),.024,'boru',6);e=math.atan2(1.08,2.27);D=np.array([[math.cos(e),0,math.sin(e)],[0,1,0],[-math.sin(e),0,math.cos(e)]]);ku((-.92,y+s*.045,1.74),(2.60,.045,.13),'ray',D=D)
bo((-2.05,-2.,1.78),(-2.05,2.,1.78),.024,'boru',6);ku((-2.1,0,2.28),(.045,4.2,.14),'ray');golge(3.2,5.,-.9);yer(b,66.5,-20.,0)
# --- film kameraları: roketin ayağına bakar
def kamera(govde,mag,e):
    H=1.32
    for i in range(3):
        t=i*2*math.pi/3+.5;d=np.array((math.cos(t),math.sin(t),0));v=np.array((-d[1],d[0],0));a=d*.52;c=d*.07+(0,0,H-.05);[bo(a+v*.012+(0,0,.03),c+v*o,.013,'tahtam',6) for o in(-.045,.045)];m_=a*.55+c*.45;ku(m_,(.10,.10,.05),'siyah',D=np.array([[d[0],v[0],0],[d[1],v[1],0],[0,0,1]]));bo((0,0,.035),a+(0,0,.03),.014,'tahtam',4);bo(a+(0,0,.0),a+(0,0,.07),.018,'siyah',6)
    bo((0,0,H-.09),(0,0,H),.085,'siyah',14);bo((0,0,H),(0,0,H+.09),.055,'siyah',12);D=np.array([[math.cos(e),0,-math.sin(e)],[0,1,0],[math.sin(e),0,math.cos(e)]]);J=lambda x,y,z:np.array((0,0,H+.12))+D@np.array((x,y,z))
    ku(J(0,0,.0),(.26,.12,.03),'siyah',D=D);ku(J(-.02,0,.13),(.20,.12,.21),govde,D=D);bo(J(-.09,-.055,.33),J(-.09,.055,.33),.105,mag,20);bo(J(.05,-.058,.36),J(.05,.058,.36),.105,mag,20);ku(J(-.02,0,.345),(.14,.104,.205),mag,D=D);[bo(J(x,-.068,z),J(x,-.055,z),.022,'siyah' if mag=='beyaz' else 'celik',10) for x,z in((-.09,.33),(.05,.36),(-.05,.15),(.03,.10))]
    for x0,x1,r0,r1,ad in((.08,.14,.05,.055,'siyah'),(.14,.30,.058,.062,'beyaz'),(.30,.36,.066,.066,'siyah'),(.36,.40,.066,.066,'beyaz'),(.40,.44,.066,.066,'siyah'),(.44,.66,.068,.088,'beyaz'),(.66,.72,.092,.092,'siyah')): bo(J(x0,0,.13),J(x1,0,.13),r0,ad,18,r1)
    bo(J(.70,0,.13),J(.722,0,.13),.080,'mercek',18);bo(J(-.12,.03,.18),J(-.20,.03,.18),.022,'siyah',10);bo(J(-.05,.08,-.0),J(-.42,.16,-.14),.009,'celik',5);bo(J(-.42,.16,-.14),J(-.52,.18,-.18),.017,'siyah',6);boru([J(-.12,-.03,.04),(-.22,-.05,H-.2),(-.16,-.04,.5),(-.3,-.1,.02)],.006,'siyah',4);golge(1.3,1.3)
b=len(V);kamera('beyaz','beyaz',.10);yer(b,73.,-15.,2);b=len(V);kamera('siyah','siyah',.10);yer(b,73.4,-23.6,-2)
# --- içecek otomatı ve gazetelik: kulübenin yanında, yola (-y) bakar; ikisi beton tabla üstünde
b=len(V);ku((.55,.1,.06),(2.5,1.1,.12),'beton');ku((0,.10,1.03),(.76,.62,1.70),'otoyan',yz={3:'oto',4:'ototep',2:'otoyan'});ku((0,.12,.155),(.72,.56,.07),'pas');ku((1.0,.12,.60),(.50,.44,.92),'gazyan',yz={3:'gazete',4:'sac'});ku((.96,.10,1.20),(.24,.24,.28),'gazyan',yz={3:'kumbara',4:'sac'});bo((1.08,.06,1.13),(1.17,.06,1.13),.018,'celik',8);golge(3.3,2.,.5);yer(b,22.6,7.5,0)
# --- bisiklet parkı
b=len(V);W=1.7
for s in(-1,1):
    x=s*W/2;boru([(x,-.36,.12),(x,-.30,.45),(x,-.14,.80),(x,-.05,.86),(x,.05,.86),(x,.14,.80),(x,.30,.45),(x,.36,.12)],.027,'boru',8);bo((x,-.36,.14),(x,.36,.14),.024,'boru',8);[ku((x,t*.36,.05),(.24,.18,.12),'beton') for t in(-1,1)]
for y,z in((0,.87),(-.36,.15),(.36,.15),(0,.16)): bo((-W/2,y,z),(W/2,y,z),.024,'boru',8)
[bo((x+o,0,.16),(x+o,0,.87),.012,'boru',6) for x in(-.54,-.18,.18,.54) for o in(-.045,.045)];golge(2.3,1.5);yer(b,16.6,8.9,0)
# --- tekerlek takozları ve levhalar
for x,y,yw in[(56.1+3*k,y,90) for k in range(13) for y in(47.4,82.2)]:
    b=len(V);p=[(-.09,0),(.09,0),(.085,.08),(.055,.14),(-.055,.14),(-.085,.08)]
    for (a0,z0),(a1,z1) in zip(p[1:],p[2:]+p[:1]): u_='stopu' if z0>.1 and z1>.1 else 'stop';q([(a0,-.9,z0),(a0,.9,z0),(a1,.9,z1),(a1,-.9,z1)],[bol(u_,*v) for v in((0,1),(1,1),(1,0),(0,0))])
    for s in(-1,1): q([(a,s*.9,z) for a,z in p][::-s],[bol('stop',.02+.03*i,.5) for i in range(6)]);
    golge(.5,2.1);yer(b,x,y,yw)
def levha(ad,x,y,yw):
    b=len(V);ku((0,0,.62),(.05,.05,1.30),'dirg');ku((0,0,.012),(.18,.18,.02),'pas');w,h,c=.38,.255,.045;p=[(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)];q([(-.032,-a,1.42+z) for a,z in p][::1],[bol(ad,(a/w+1)/2,(1-z/h)/2) for a,z in p]);q([(-.029,-a,1.42+z) for a,z in p][::-1],[bol('sac',(a/w+1)/2,(1-z/h)/2) for a,z in p]);bo((0,0,1.27),(0,0,1.71),.024,'dirg',4);yer(b,x,y,yw)
levha('baret',24.2,-3.4,8);levha('lox',145.2,-5.2,0);fbx('SM_DV_Basin')
V.clear();F.clear();U.clear();M.clear();rakam();yer(0,*SAAT);fbx('SM_DV_Saat')
