# HALCYON PARK, 1960'lar: kıvrılan beton yol, meydan, dökme lambalar, ip lambaları, yeşil banklar, tel çöp, beyaz bahçe masası (sahibin resimleri: Paketler_2612/park60). -> Paket/Kasaba/SM_KB_Park.fbx + T_KB_Park.png.   python3 Tools/a9_pk_park.py [bak]
# Kasabanın ekseni (metre, +X eve doğru, +Y sol). Yerler A9ExpeditionTown.cpp'deki Park dizileriyle aynı.
import bpy,math,sys,numpy as np,cv2
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Kasaba/';P6=R_+'Paketler_2612/park60/asil/4k/';rg=np.random.default_rng(1968);N=2048;A=np.zeros((N,N,4),'uint8');A[:]=(90,100,100,200);Y={}
im=lambda p:cv2.imread(p).astype('f')
I1=im(P6+'01_1968_city_park_canopy_evening_4k.png');k=3840/1344.;c=cv2.warpPerspective(I1,cv2.getPerspectiveTransform(np.float32([(600*k,628*k),(850*k,622*k),(1010*k,712*k),(690*k,722*k)]),np.float32([(0,0),(1000,0),(1000,1000),(0,1000)])),(1000,1000),flags=cv2.INTER_CUBIC)
# 1960'ların kaldırım betonu, 3 m x 3 m: süpürge izi, ince kum, su ve yaprak lekesi, kılcal çatlak. Resimden yalnız düşük kontrastlı leke alınır.
c=c/np.maximum(cv2.GaussianBlur(c,(0,0),70),1);c=cv2.GaussianBlur(c.mean(2),(0,0),2.2);gn=lambda sx,sy:(lambda a:a/a.std())(cv2.GaussianBlur(rg.normal(0,1,(1000,1000)).astype('f'),(0,0),sigmaX=sx,sigmaY=sy))
lk=gn(60,60);le=np.clip(gn(26,34)*.8-.7,0,1);kum=gn(.7,.7);su=gn(9,.7);ck=np.clip(rg.normal(0,1,(1000,1000)).astype('f')-3.0,0,1);ck=cv2.GaussianBlur(ck,(0,0),1.1);ck/=ck.max()
g_=1+(c-1)*.16+.050*lk+.030*kum+.022*su-.10*le-.42*np.clip(ck*1.6,0,1);c=np.float32((112,126,134))*g_[...,None]*(1+np.float32((-.006,0,.008))*lk[...,None])
for _ in range(5):                                                           # kılcal çatlaklar
    p=rg.uniform(0,1000,2);a=rg.uniform(0,6.3);Q=[p.copy()]
    for _ in range(int(rg.integers(14,34))): a+=rg.normal(0,.42);p=p+14*np.array((math.cos(a),math.sin(a)));Q.append(p.copy())
    m=np.zeros((1000,1000),'uint8');cv2.polylines(m,[np.int32(np.array(Q)*8)],False,255,1,cv2.LINE_AA,3);c*=(1-.55*cv2.GaussianBlur(m.astype('f')/255,(0,0),.6))[...,None]
A[0:1000,0:1000,:3]=c.clip(0,255);A[0:1000,0:1000,3]=235;Y['yol']=(0,0,1000,1000)
G=im(R_+'Paketler_2612/park/asil/4k/06_deep_city_park_pbr_ground_2x2_4k.png');t=cv2.resize(G[1100:2150,10:1900],(1000,556),interpolation=cv2.INTER_AREA);A[1004:1560,0:1000,:3]=np.clip(t*1.15,0,255);A[1004:1560,0:1000,3]=235;Y['toprak']=(0,1004,1000,556)
L5=im(P6+'05_1960s_1970s_park_street_lamps_kit_4k.png');t=cv2.resize(L5[300:600,345:530],(256,400),interpolation=cv2.INTER_CUBIC);A[0:400,1004:1260,:3]=np.clip(t*1.12+14,0,255);A[0:400,1004:1260,3]=30;Y['kure']=(1004,0,256,400)
E6=im(P6+'06_1960s_1970s_park_plaza_props_kit_4k.png');t=E6[1010-0:1100,500:900] if 0 else None
def duz(ad,c,i,a=190,s=.05,lif=0):
    t=np.float32(c[::-1])*(1+s*cv2.GaussianBlur(rg.normal(0,1,(120,120)).astype('f'),(0,0),7)[...,None]*8);t=t*(1+(.10*cv2.GaussianBlur(rg.normal(0,1,(120,120)).astype('f'),(0,0),sigmaX=26,sigmaY=.8)*12)[...,None]) if lif else t;x,y=1270+(i%6)*124,(i//6)*124;A[y:y+120,x:x+120,:3]=t.clip(0,255);A[y:y+120,x:x+120,3]=a;Y[ad]=(x,y,120,120)
for i,z in enumerate((('yesil',(38,84,68),140,.05,1),('dokum',(34,36,36),120,.04,0),('koyu',(30,30,30),180,.03,0),('direk',(118,98,76),215,.05,1),('beyaz',(214,212,202),130,.03,0),('gri',(120,126,126),130,.05,0),('lamba',(255,214,150),30,.0,0),('ampul',(255,206,128),25,.0,0),('duy',(40,34,28),170,.03,0),('derz',(92,92,82),230,.06,0))): duz(z[0],z[1],i,z[2],z[3],z[4])
cv2.imwrite(K+'T_KB_Park.png',A)
MT=['KB_Park'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")]);_a=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(_a[_a.index("def tor("):_a.index("def ",_a.index("def tor(")+9)])
def bol(ad,a,b,k=1.5): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/N,(y+k+min(max(b,0),1)*(h-2*k))/N)
def parca(ad,p,olc,a0,b0,ay=1): return bol(ad,a0+(p[0])/olc,b0+(p[1])/olc)
# ---- yol: düzgün eğri boyunca 2,2 m'lik döşemeler
PN=np.float64([(117,10.3),(117.3,14),(119.5,18.2),(122.6,21.4),(127,24.5),(132.5,26.2),(138.5,27.0),(144,29.6),(147.6,34.6),(149,41),(149,49)])
def egri(P,n=14):
    o=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for j in range(n): t=j/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
E=egri(PN);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]);at=lambda u:np.array([np.interp(u,s,E[:,0]),np.interp(u,s,E[:,1])]);MER=np.array((127.,24.5));RM=6.2;W=1.7;ZY=.045
OL_=4.6
def levha(P,z=ZY):                                                                   # P: köşeler; üst yüz + kenar
    P=[np.array(p,float) for p in P];m=sum(P)/len(P);u=(P[1]-P[0])/np.linalg.norm(P[1]-P[0]);w=np.array((-u[1],u[0]));a0,b0=rg.uniform(.45,.55,2) if max(np.linalg.norm(p-m) for p in P)>1.35 else rg.uniform(.42,.58,2);uv=[(a0+(p-m)@u/OL_,b0+(p-m)@w/OL_) for p in P];ar=sum(P[i][0]*P[(i+1)%len(P)][1]-P[i][1]*P[(i+1)%len(P)][0] for i in range(len(P)));Q=list(zip(P,uv));Q=Q if ar>0 else Q[::-1];q([(p[0],p[1],z) for p,_ in Q],[bol('yol',*t) for _,t in Q])
    for i in range(len(Q)): a,b=Q[i],Q[(i+1)%len(Q)];q([(a[0][0],a[0][1],z-.09),(b[0][0],b[0][1],z-.09),(b[0][0],b[0][1],z),(a[0][0],a[0][1],z)],[bol('yol',*a[1]),bol('yol',*b[1]),bol('yol',b[1][0],b[1][1]+.015),bol('yol',a[1][0],a[1][1]+.015)])
def nok(u,y): p=at(u);d=at(min(u+.2,s[-1]))-at(max(u-.2,0));d/=np.linalg.norm(d);return p+y*np.array((-d[1],d[0]))
u=0.
while u<s[-1]-.3:
    v=min(u+2.2,s[-1]);g_=.008
    if np.linalg.norm(at((u+v)/2)-MER)>RM-.2:
        for a,b in((-W,-.008),(.008,W)): levha([nok(u+g_,a),nok(u+g_,b),nok(v-g_,b),nok(v-g_,a)])
    u=v
for r0,r1,n in((1.9,3.4,12),(3.4,4.8,18),(4.8,RM,24)):                                # meydan
    for i in range(n): a,b=2*math.pi*i/n+.004,2*math.pi*(i+1)/n-.004;levha([MER+r0*np.array((math.cos(a),math.sin(a))),MER+(r1-.012)*np.array((math.cos(a),math.sin(a))),MER+(r1-.012)*np.array((math.cos(b),math.sin(b))),MER+r0*np.array((math.cos(b),math.sin(b)))],ZY+.002)
def yatak(x,y,rx,ry,a=0.,z=.05,n=22,kenar=True):                                       # toprak yatak: hafif kabarık, kenarı gürültülü
    f=rg.uniform(.90,1.10,n);H=[(x+math.cos(a)*rx*f[i]*math.cos(t)-math.sin(a)*ry*f[i]*math.sin(t),y+math.sin(a)*rx*f[i]*math.cos(t)+math.cos(a)*ry*f[i]*math.sin(t)) for i,t in enumerate(np.linspace(0,2*math.pi,n,endpoint=False))];uvf=lambda p:bol('toprak',.5+(p[0]-x)/6.2,.5+(p[1]-y)/3.6)
    for i in range(n): p,r=H[i],H[(i+1)%n];mi=lambda p,k,z_:(x+(p[0]-x)*k,y+(p[1]-y)*k,z_);q([mi(p,1,-.035),mi(r,1,-.035),mi(r,.7,z),mi(p,.7,z)],[uvf(p),uvf(r),uvf(mi(r,.7,0)),uvf(mi(p,.7,0))]);q([mi(p,.7,z),mi(r,.7,z),(x,y,z+.04)],[uvf(mi(p,.7,0)),uvf(mi(r,.7,0)),uvf((x,y))])
yatak(127,24.5,1.95,1.95,0,.10)
AG=[(111.8,20.5),(136.2,17.2),(121.6,34.6),(143.6,20.8),(134.2,37.2),(113.2,37.),(143.8,43.6),(153.6,36.)]
for x,y in AG: yatak(x,y,1.7,1.5,rg.uniform(0,3),.03)
for x,y,rx,ry,a in((119.6,28.6,2.6,1.1,.9),(134.6,30.6,2.8,1.1,.15),(124.6,15.6,2.6,1.1,.75),(141.2,33.4,2.4,1.,.7)): yatak(x,y,rx,ry,a,.05)
# ---- eşya
def yer(f_,x,y,a,*z):
    n=len(V);f_(*z);c,s1=math.cos(a),math.sin(a);V[n:]=[(x+p[0]*c-p[1]*s1,y+p[0]*s1+p[1]*c,p[2]) for p in V[n:]]
def lamba():                                                                         # oluklu dökme direk, buzlu cam küre (resim 04)
    tor((0,0,.0),(0,0,1),[(0,.20),(.10,.20),(.12,.17),(.16,.185),(.22,.17),(.26,.12),(.42,.13),(.55,.105),(.62,.115),(.66,.07),(.70,.068),(1.9,.056),(2.75,.050),(2.78,.066),(2.84,.066),(2.88,.050),(3.02,.055),(3.10,.09),(3.13,.12),(3.16,.12)],'dokum',12);boru([(-.26,0,2.70),(.26,0,2.70)],.012,'dokum',6)
    n=14;PR=[(3.16,.085),(3.22,.130),(3.30,.172),(3.40,.190),(3.50,.182),(3.57,.150),(3.60,.120),(3.62,.128),(3.68,.100),(3.74,.055)]
    for i in range(len(PR)-1):
        for j in range(n): a,b=2*math.pi*j/n,2*math.pi*(j+1)/n;(z0,r0),(z1,r1)=PR[i],PR[i+1];ua=lambda t:.5+.46*math.sin(t)*.9;q([(r0*math.cos(a),r0*math.sin(a),z0),(r0*math.cos(b),r0*math.sin(b),z0),(r1*math.cos(b),r1*math.sin(b),z1),(r1*math.cos(a),r1*math.sin(a),z1)],[bol('kure',ua(a),1-(z0-3.16)/.58),bol('kure',ua(b),1-(z0-3.16)/.58),bol('kure',ua(b),1-(z1-3.16)/.58),bol('kure',ua(a),1-(z1-3.16)/.58)])
    tor((0,0,3.73),(0,0,1),[(0,.058),(.02,.05),(.04,.02),(.07,.028),(.10,.012),(.15,.003)],'dokum',10)
def bank():                                                                          # yeşil lataları, kıvrım kollu dökme ayakları (resim 03)
    for i in range(5): ku((0,-.20+.098*i,.435+.006*abs(i-2)),(1.72,.080,.026),'yesil')
    for i in range(5): ku((0,.262+.028*i,.545+.092*i),(1.72,.026,.074),'yesil')
    for s1 in(-1,1):
        x=s1*.86;boru([(x,-.27,0),(x,-.23,.10),(x,-.25,.26),(x,-.22,.42),(x,0,.415),(x,.22,.42),(x,.28,.60),(x,.39,1.00)],.021,'dokum',6);boru([(x,.34,0),(x,.27,.14),(x,.24,.28),(x,.22,.42)],.021,'dokum',6);boru([(x,-.21,.42),(x,-.26,.52),(x,-.25,.62),(x,-.18,.665),(x,.05,.655),(x,.29,.68)],.018,'dokum',6)
        for cy,cz,r0 in((-.15,.55,.075),(.02,.55,.065),(.0,.27,.10)): boru([(x,cy+(r0*(1-t/9.))*math.cos(t),cz+(r0*(1-t/9.))*math.sin(t)) for t in np.linspace(0,7.4,12)],.009,'dokum',4)
        ku((x,-.27,.012),(.07,.10,.024),'dokum');ku((x,.35,.012),(.07,.10,.024),'dokum')
    boru([(-.86,.0,.16),(.86,.0,.16)],.008,'dokum',4)
def cop():
    for i in range(24): a=2*math.pi*i/24;boru([(.17*math.cos(a),.17*math.sin(a),.02),(.225*math.cos(a),.225*math.sin(a),.74)],.006 if i%4 else .013,'gri',4)
    for z,r1 in((.03,.172),(.26,.188),(.50,.206),(.745,.228)): boru([(r1*math.cos(t),r1*math.sin(t),z) for t in np.linspace(0,2*math.pi,19)],.011,'gri',5)
    tor((0,0,.03),(0,0,1),[(0,.165),(.42,.180),(.42,.0)],'koyu',14)
def masa():
    tor((0,0,.70),(0,0,1),[(0,.36),(.006,.385),(.022,.385),(.026,.36),(.022,.0)],'beyaz',24)
    for i in range(3): a=2.094*i;boru([(r1*math.cos(a),r1*math.sin(a),z) for r1,z in((.20,.70),(.13,.52),(.12,.36),(.20,.16),(.34,.02))],.011,'beyaz',5)
    tor((0,0,.34),(0,0,1),[(0,.13),(.012,.14),(.024,.13)],'beyaz',14)
def iskemle():
    tor((0,0,.44),(0,0,1),[(0,.18),(.006,.205),(.020,.205),(.024,.18),(.02,.0)],'beyaz',18)
    for x,y in((.15,.15),(-.15,.15),(.15,-.15),(-.15,-.15)): boru([(x*.9,y*.9,.44),(x*.85,y*.85,.24),(x*1.35,y*1.35,.0)],.009,'beyaz',5)
    boru([(-.16,.12,.44),(-.19,.17,.66),(-.16,.20,.84),(0,.215,.93),(.16,.20,.84),(.19,.17,.66),(.16,.12,.44)],.010,'beyaz',6)
    for s1 in(-1,1): boru([(0,.15,.52),(s1*.07,.17,.66),(s1*.10,.19,.76),(s1*.05,.20,.83),(s1*.01,.20,.77)],.006,'beyaz',4)
LB=[(119.6,12.6),(116.8,20.4),(131.6,30.4),(131.4,20.2),(140.6,24.9),(145.9,37.6)]
for x,y in LB: yer(lamba,x,y,0.)
BN=[(127+5.3*math.cos(a),24.5+5.3*math.sin(a),a-math.pi/2) for a in(1.15,2.35,5.0,5.75)]+[(136.4,28.9,.12),(141.3,25.4,3.5),(120.7,16.0,-.95)]
for x,y,a in BN: yer(bank,x,y,a)
for x,y in((123.6,30.4),(139.2,29.6),(119.2,14.6)): yer(cop,x,y,0.)
for x,y in((123.2,27.0),(130.9,22.6)): yer(masa,x,y,.3);yer(iskemle,x+.62,y+.1,-1.4);yer(iskemle,x-.60,y-.16,1.7)
# ip lambaları: direkten direğe, 55 cm'de bir ampul
DR=[(120.4,25.6),(125.6,31.8),(133.8,24.4),(129.,17.4)]
for x,y in DR: tor((x,y,-.2),(0,0,1),[(0,.075),(4.5,.055),(4.51,.0)],'direk',8)
def tel(a,b,zz,sark):
    a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a);n=max(6,int(L/.55));T=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,zz-sark*(1-(2*t-1)**2)) for t in np.linspace(0,1,n+1)];boru(T,.007,'koyu',4)
    for p in T[1:-1]: tor((p[0],p[1],p[2]),(0,0,-1),[(0,.013),(.045,.014)],'duy',6);tor((p[0],p[1],p[2]-.045),(0,0,-1),[(0,.013),(.025,.028),(.05,.031),(.072,.018),(.08,.0)],'ampul',7)
for i,j in((0,1),(1,2),(2,3),(3,0),(0,2)): tel(DR[i],DR[j],4.25-.14*(i%2),.75)
print('park',sum(len(f)-2 for f in F),'LB',LB,'BN',[(round(a,2),round(b,2)) for a,b,_ in BN]);yaz_('SM_KB_Park')
if 'bak' in sys.argv: exec(open('/tmp/x/pbak.py').read())
