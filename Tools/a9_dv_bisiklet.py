# Üs bisikleti (sahibin bisiklet paketi, 25 Aralık): titanyum kadro, deri sele, iki krom far, ön ve arka bagaj, gidonda hız göstergesi kutusu -> Paket/Dis/SM_BK_{Kadro,Catal,Teker,Krank,Pedal,Tas}.fbx + T_DV_Bisiklet2.png
# Eksen: ön tekerin yere değdiği nokta 0,0,0; +X ön, +Y sol, metre. Catal'ın sıfırı gidon ekseninde (HeadPivot), Teker ve Krank'ınki göbekte. Ölçüler A9BikeSim.h ve A9ExpeditionBike.cpp ile aynı.  python3 Tools/a9_dv_bisiklet.py
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);O=1.
exec(s_[s_.index("def ac("):s_.index("A=np.zeros")]);A=np.zeros((2048,2048,4),'uint8');A[:]=(120,126,130,120);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
im=lambda n:cv2.resize(cv2.imread(glob.glob('/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/bisiklet/asil/%s_*'%n)[0]),(2576,1449),interpolation=cv2.INTER_CUBIC)
S4,S1=im('04'),im('01')
def ayna(t): return np.hstack([t,t[:,::-1]])
def firca(c,h,w,g=.05,l=60): n=cv2.blur(rg.normal(0,1,(h,w)).astype('f'),(l,1));return np.float32(c[::-1])*(1+n[...,None]*g*math.sqrt(l)*.5+gur(h,w,9,.5))
koy('titan',firca((158,150,138),200,600),0,0,70);koy('alu',firca((150,153,154),200,600),604,0,50);koy('krom',cv2.GaussianBlur(ac(S4,[(1548,290),(1600,285),(1600,400),(1548,395)],200,200),(0,0),2),1208,0,8)
koy('deri',ayna(ac(S4,[(905,285),(1035,285),(1035,330),(905,325)],300,200)),1412,0,60);koy('tutamak',firca((96,52,32),200,300,.08,8)*(1+gur(200,300,2,.4)),0,204,90)
t=firca((34,34,35),200,512,.05,6);[cv2.line(t,(i*32+(16 if j%2 else 0),j*20),(i*32+(16 if j%2 else 0)+10,j*20+18),(14,14,15),5) for i in range(17) for j in range(3,7)];koy('lastik',t,304,204,235)
koy('kablo',ac(S4,[(660,480),(930,480),(930,512),(660,510)],400,120).astype('f'),820,204,150);koy('kayis',firca((120,66,40),100,300,.05,5),1224,204,120);koy('siyah',firca((30,30,31),100,300,.05,5),1528,204,110);koy('kirmizi',firca((150,26,22),60,60),1832,204,30);koy('amber',firca((226,130,26),60,60),1896,204,20);koy('zincir',firca((70,64,56),60,120,.1,3),1960-128,268,100)
def yazi(ad,s,w,h,b,x,y,c=(26,26,28),bg='titan',a=70):
    u=Y[bg];t=A[u[1]:u[1]+min(h,u[3]),u[0]:u[0]+min(w,u[2]),:3];t=cv2.resize(t,(w,h));I=Image.fromarray(t[:,:,::-1]);d=ImageDraw.Draw(I);d.text((w/2,h/2),s,font=F_(b),fill=c,anchor='mm');koy(ad,np.asarray(I)[:,:,::-1],x,y,a)
yazi('ad','CAPE HALCYON',600,64,46,0,410);yazi('no','UTILITY VEHICLE No. 042-C',900,64,44,604,410)
# hız göstergesi: 0-30 mil/sa, ibre oyunda; kutunun yüzü
Q=4;W_,H_=680,460;I=Image.new('RGB',(W_*2,H_*2),(176,178,178));d=ImageDraw.Draw(I);cx,cy,R_=460,460,340
for k,c in((1.05,(90,92,94)),(1.0,(206,208,208)),(.92,(70,72,74)),(.89,(20,21,23))): d.ellipse([cx-R_*k,cy-R_*k,cx+R_*k,cy+R_*k],fill=c)
for i in range(31):
    a=math.radians(225-270*i/30);u=i%5==0;d.line([(cx+R_*k*math.cos(a),cy-R_*k*math.sin(a)) for k in(.64 if u else .73,.83)],fill=(230,228,214),width=9 if u else 4)
    if u: d.text((cx+R_*.48*math.cos(a),cy-R_*.48*math.sin(a)),str(i),font=F_(66),fill=(232,230,216),anchor='mm')
d.text((cx,cy-100),'MPH',font=F_(40),fill=(214,212,200),anchor='mm');d.rectangle([cx-96,cy+176,cx+96,cy+230],fill=(8,8,9),outline=(120,120,120),width=3);[d.text((cx-76+i*38,cy+203),c,font=F_(46),fill=(236,234,222) if i<4 else (214,60,44),anchor='mm') for i,c in enumerate('04127')]
for x,s in((950,'HEADLAMPS'),(1190,'AUX PWR')): d.rectangle([x-104,640,x+104,700],fill=(206,200,178),outline=(60,60,60),width=3);d.text((x,670),s,font=F_(40),fill=(30,30,32),anchor='mm')
[(d.ellipse([x-20,y-20,x+20,y+20],fill=(120,122,124)),d.line([x-13,y-9,x+13,y+9],fill=(50,50,52),width=6)) for x in(50,1310) for y in(50,870)]
koy('kutu',np.asarray(I.resize((W_,H_),Image.LANCZOS))[:,:,::-1].astype('f')*(1+cv2.blur(rg.normal(0,1,(H_,W_)).astype('f'),(50,1))[...,None]*.12),0,480,45)
cv2.imwrite(K+'T_DV_Bisiklet2.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Bisiklet2'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")]);UV4=((0,1),(1,1),(1,0),(0,0))
def bit(ad,o=(0,0,0)): V[:]=[tuple(np.array(p)-np.array(o)) for p in V];fbx(ad);V.clear();F.clear();U.clear();M.clear()
def tup(P,r,ad,k=10,uc=True,yaz_=None):                                   # yumuşak boru: köşede gönyeli; r sayı ya da liste
    P=[np.array(p,float) for p in P];n=len(P);r=[r]*n if np.isscalar(r) else r;T=[(P[min(i+1,n-1)]-P[max(i-1,0)]) for i in range(n)];T=[t/np.linalg.norm(t) for t in T];w=np.cross(T[0],(0,1,0) if abs(T[0][1])<.9 else (0,0,1));w/=np.linalg.norm(w);H=[]
    for i in range(n): w=w-T[i]*w.dot(T[i]);w/=np.linalg.norm(w);v=np.cross(T[i],w);H.append([P[i]+r[i]*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v) for j in range(k)])
    L=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(P,P[1:])]);L=L/L[-1]
    for i in range(n-1):
        for j in range(k): g=(j+1)%k;a,b=[abs(2*((j+e)/k)-1) for e in(0,1)];q([H[i][j],H[i][g],H[i+1][g],H[i+1][j]],[bol(ad,L[i],a),bol(ad,L[i],b),bol(ad,L[i+1],b),bol(ad,L[i+1],a)])
    if uc: q(H[0][::-1],[bol(ad,.02,.5)]*k);q(H[-1],[bol(ad,.98,.5)]*k)
def egri(P,n=6):                                                         # Catmull-Rom
    P=[np.array(p,float) for p in P];Q_=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q_)-2):
        a,b,c,d_=Q_[i-1:i+3]
        for t in np.arange(n)/n: o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d_)*t*t+(-a+3*b-3*c+d_)*t**3))
    return o+[P[-1]]
ay=lambda P:[(x,-y,z) for x,y,z in P]
def don2(P,ek,R0,ad,k,ec=(0,1,0)):                                       # y ekseninde döndürülmüş kesit: (y,r,v)
    for (y0,r0,v0),(y1,r1,v1) in zip(P,P[1:]):
        for j in range(k): a,b=2*math.pi*j/k,2*math.pi*(j+1)/k;C=lambda f,r,y:(ek[0]+r*math.cos(f),ek[1]+y,ek[2]+r*math.sin(f));u0,u1=j/k*R0%1,((j+1)/k*R0-1e-6)%1;u1=1 if u1<u0 else u1;q([C(a,r0,y0),C(a,r1,y1),C(b,r1,y1),C(b,r0,y0)],[bol(ad,u0,v0),bol(ad,u0,v1),bol(ad,u1,v1),bol(ad,u1,v0)])
WR=.335;BB=(-.68,0,.29);RX=-1.10
# ------------------------------------------------------------------ teker (göbek 0): 26 x 1,75
don2([(math.sin(a)*.0235,.3115+math.cos(a)*.0235,.5+.5*math.sin(a)*1.0) for a in np.linspace(-2.35,2.35,11)],(0,0,0),12,'lastik',36)
don2([(-.0165,.296,.1),(-.0165,.281,.4),(-.008,.272,.5),(.008,.272,.5),(.0165,.281,.6),(.0165,.296,.9)],(0,0,0),6,'alu',36)
don2([(-.05,.004,0),(-.05,.012,.2),(-.036,.012,.3),(-.034,.030,.4),(-.029,.030,.5),(-.027,.016,.5),(.027,.016,.5),(.029,.030,.6),(.034,.030,.7),(.036,.012,.8),(.05,.012,.9),(.05,.004,1)],(0,0,0),1,'krom',16)
for i in range(36):
    s=1 if i%2 else -1;a=2*math.pi*i/36;h=a+s*(1 if i%4<2 else -1)*1.05;bo((.029*math.cos(h),s*.031,.029*math.sin(h)),(.273*math.cos(a),s*.004,.273*math.sin(a)),.0011,'krom',3)
bo((0,0,-.274),(0,0,-.243),.003,'siyah',5);bit('SM_BK_Teker')
# ------------------------------------------------------------------ krank ve pedal
don2([(.040,.004,0),(.040,.020,.3),(.052,.022,.5),(.052,.004,1)],(0,-.09,0),1,'krom',14)
k=46;yk=-.052
for i in range(k):                                                       # aynakol: dişli çember, beş kollu
    a,b,c_=[2*math.pi*(i+e)/k for e in(0,.5,1)];P=lambda f,r,y:(r*math.cos(f),y,r*math.sin(f))
    for y,sg in((yk-.002,-1),(yk+.002,1)):
        o=[P(a,.092,y),P(b,.098,y),P(c_,.092,y),P(c_,.074,y),P(a,.074,y)];q(o if sg<0 else o[::-1],[bol('alu',.5+e[0]*4,.5+e[2]*4) for e in(o if sg<0 else o[::-1])])
for i in range(5): a=2*math.pi*i/5+.3;bo((.012*math.cos(a),yk,.012*math.sin(a)),(.078*math.cos(a),yk,.078*math.sin(a)),.007,'alu',6)
bo((0,-.10,0),(0,.10,0),.009,'krom',8)
for s in(1,-1): tup([(0,-s*.092,s*.012),(0,-s*.098,-s*.05),(0,-s*.104,-s*.170)],[.015,.0115,.0105],'alu',8);bo((0,-s*.095,0),(0,-s*.108,0),.014,'krom',10)
bit('SM_BK_Krank')
for y in(-.045,.045): ku((0,y,0),(.082,.006,.020),'alu')
for x in(-.038,.038): ku((x,0,0),(.007,.096,.020),'alu');[ku((x,y,.012),(.007,.006,.006),'alu') for y in np.linspace(-.036,.036,5)]
bo((0,-.05,0),(0,.05,0),.008,'krom',8);[ku((x,0,0),(.002,.036,.012),'amber') for x in(-.042,.042)];bit('SM_BK_Pedal')
# ------------------------------------------------------------------ kadro
HT,HB=np.array((-.225,0,.785)),np.array((-.158,0,.600));ST=np.array((-.862,0,.800))
bo(HB,HT,.0205,'titan',14);[bo(p-(HT-HB)*e,p+(HT-HB)*e,.0245,'alu',14) for p,e in((HB,.05),(HT,.05))]
TT0,TT1=np.array((-.848,0,.755)),np.array((-.214,0,.752));DT0,DT1=np.array((-.170,0,.632)),np.array(BB)
def etiket(a,b,r,ad,k=14):                                               # yazılı boru: yazı iki yanda okunur
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);w=np.array((0,1.,0));v=np.cross(t,w)
    for s in(1,-1):
        for j in range(4):
            f0,f1=[(-.6+.3*(j+e)) for e in(0,1)];c=lambda e,f:e+r*1.012*(s*math.cos(f)*w+math.sin(f)*v*1.);up=np.sign(v[2]) or 1;y=[.5-up*f/1.2 for f in(f0,f1)];L_,R__=(1,0) if s*(b-a)[0]>0 else (0,1);q([c(a,f0),c(b,f0),c(b,f1),c(a,f1)],[bol(ad,L_,y[0]),bol(ad,R__,y[0]),bol(ad,R__,y[1]),bol(ad,L_,y[1])])
tup([TT0,TT1],.0155,'titan',12);etiket(TT0+(TT1-TT0)*.55,TT0+(TT1-TT0)*.88,.0155,'ad');tup([DT0,DT1],.0175,'titan',12);etiket(DT0+(DT1-DT0)*.92,DT0+(DT1-DT0)*.22,.0175,'no')
tup([BB,ST],.0150,'titan',12);bo((BB[0],-.036,BB[2]),(BB[0],.036,BB[2]),.0215,'titan',14)
for s in(1,-1):
    tup(egri([(BB[0]-.02,s*.022,BB[2]),(-.80,s*.036,.302),(RX+.02,s*.058,WR)],4),.0095,'titan',8);tup(egri([(ST[0]+.006,s*.012,ST[2]-.045),(-.93,s*.034,.66),(RX+.012,s*.058,WR+.012)],4),.0075,'titan',8);ku((RX+.008,s*.058,WR),(.05,.006,.045),'titan')
bo(ST,(-.905,0,.945),.0125,'alu',12);bo(ST-(0,0,.012),ST+np.array((-.003,0,.012)),.0195,'krom',12)
# sele: deri, burnu dar arkası geniş; altında iki sarmal yay
SZ=.985;N_=14;K_=9;G=[]
for i in range(N_):
    u=i/(N_-1);x=-.762-.272*u;w=.018+.078*max(0,(u-.28)/.72)**1.25+.008*math.sin(math.pi*u);z=SZ+.014*(1-u)*.4+.020*u**2-.012*math.sin(math.pi*u);dr=.055*(1-.35*u)
    G.append([(x+(.012 if i==0 else 0)*(1-abs(e)),e*w*(1 if abs(e)<.8 else 1.02),z-dr*max(0,abs(e)-.45)**1.6*2.2) for e in np.linspace(-1,1,K_)])
for i in range(N_-1):
    for j in range(K_-1): q([G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],[bol('deri',a/(N_-1),b/(K_-1)) for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j))])
q(G[-1],[bol('deri',.98,j/(K_-1)) for j in range(K_)]);q(G[0][::-1],[bol('deri',.02,j/(K_-1)) for j in range(K_)])
for s in(1,-1):
    tup([(-1.005+.018*math.cos(t),s*.055+.018*math.sin(t),.905+.075*t/(2*math.pi*5)) for t in np.linspace(0,2*math.pi*5,56)],.0028,'siyah',5);tup(egri([(-.775,s*.012,SZ-.022),(-.88,s*.022,.945),(-1.005,s*.050,.905)],4),.0045,'siyah',6);bo((-1.02,s*.07,SZ+.006),(-1.02,s*.07,SZ+.011),.008,'krom',8)
bo((-.905,-.03,.945),(-.905,.03,.945),.013,'siyah',10)
def bagaj(x0,x1,z,w,ax,az,ad='alu'):
    e=.03;hx=[(x0,-w+e),(x0,w-e),(x0+e,w),(x1-e,w),(x1,w-e),(x1,-w+e),(x1-e,-w),(x0+e,-w),(x0,-w+e)];tup([(x,y,z) for x,y in hx],.0062,ad,7);[bo((x0+.01,y,z),(x1-.01,y,z),.0045,ad,6) for y in np.linspace(-w*.5,w*.5,3)]
    for s in(1,-1): [bo((x,s*w,z),(ax,s*.062,az+.02),.0052,ad,6) for x in((x0*.75+x1*.25),(x0*.25+x1*.75))]
def bobin(x,z,rx,ry,to):                                                 # sarılmış kablo ve iki kayış
    g=np.random.default_rng(to)
    for i in range(11): a,b=g.uniform(.72,1.,2);f=g.uniform(0,6.28);tup([(x+rx*a*math.cos(t+f)+g.normal(0,.002),ry*b*math.sin(t+f),z+.008+i*.0034+.003*math.sin(3*t+f)) for t in np.linspace(0,2*math.pi,19)],.0042,'kablo',5,False)
    for dx,ad in((-.055,'kayis'),(.06,'kayis')): tup(egri([(x+dx,-ry*1.05,z-.012),(x+dx,-ry*.9,z+.040),(x+dx,0,z+.052),(x+dx,ry*.9,z+.040),(x+dx,ry*1.05,z-.012)],4),.0075,ad,5)
bagaj(-1.31,-.93,.735,.075,RX,WR);bobin(-1.12,.738,.155,.070,3)
[tup([(-1.03,s*.085,.73),(-1.045,s*.085,.45)],.007,'kayis',4) for s in(1,)];ku((-1.318,.0,.700),(.018,.075,.034),'siyah');ku((-1.328,0,.700),(.004,.058,.024),'kirmizi')
[bo((-.945,s*.05,.735),(-.90,s*.018,.70),.005,'alu',6) for s in(1,-1)]
# zincir koruması ve zincir (sağda)
yc=-.052;ust=[(-.60,.402),(-.70,.405),(-1.08,.372),(-1.135,.345)];alt=[(-.575,.345),(-.60,.372),(-.70,.378),(-1.08,.350)]
for y in(yc-.012,yc-.0135):
    for (a,b),(c_,d_) in zip(zip(ust,ust[1:]),zip(alt[1:]+[alt[-1]],alt[2:]+[(-1.12,.338)]*2)): o=[(a[0],y,a[1]),(b[0],y,b[1]),(d_[0],y,d_[1]),(c_[0],y,c_[1])];q(o if y>yc-.013 else o[::-1],[bol('alu',*k) for k in UV4])
for (x0,z0),(x1,z1) in(((-.68,.385),(-1.10,.371)),((-.68,.197),(-1.10,.299))):
    n=24
    for i in range(n): a,b=[np.array((x0+(x1-x0)*t,yc,z0+(z1-z0)*t)) for t in(i/n,(i+.62)/n)];ku((a+b)/2,(abs(x1-x0)/n*.8,.006 if i%2 else .009,.008),'zincir')
don2([(-.004,.036,.2),(.004,.036,.8)],(RX,yc,WR),1,'zincir',18);bo((-.70,.03,.27),(-.76,.15,.012),.0055,'alu',7);bo((-.76,.15,.012),(-.775,.19,.010),.007,'siyah',7)
bit('SM_BK_Kadro')
# ------------------------------------------------------------------ çatal, gidon, farlar, ön bagaj
HP=(-.196,0,.70);ax=np.array((-.342,0,.940))
for s in(1,-1): tup(egri([(-.150,s*.030,.590),(-.128,s*.050,.545),(-.082,s*.058,.44),(-.012,s*.060,.345)],5),[.0135]*6+[.0125]*5+[.0105]*5,'titan',10);ku((0,s*.060,WR),(.026,.007,.034),'titan')
tup([(-.150,-.036,.592),(-.150,.036,.592)],.016,'titan',10);bo(HT,HT+ax*.05,.0165,'krom',14);bo(HT+ax*.05,HT+ax*.20,.0125,'alu',14)
SC=HT+ax*.215;BC=np.array((-.165,0,1.075));tup(egri([HT+ax*.17,SC+np.array((.03,0,.02)),BC],5),[.0145]*5+[.0165]*6,'alu',12);bo(BC-(0,.026,0),BC+np.array((0,.026,0)),.0215,'alu',14);[bo(BC+np.array((.012,y,.016)),BC+np.array((.014,y,.027)),.0048,'krom',8) for y in(-.017,.017)]
GP=[(-.165,0,1.075),(-.163,.050,1.076),(-.150,.100,1.092),(-.142,.150,1.118),(-.150,.200,1.132),(-.180,.245,1.130),(-.215,.275,1.126),(-.268,.325,1.121)]
for f in(lambda P:P,ay):
    g=egri(f(GP),6);tup(g[:-5],.0112,'alu',12);t0,t1=[np.array(f([p])[0]) for p in((-.205,.266,1.127),(-.292,.348,1.119))];tup([t0,t0+(t1-t0)*.06,t0+(t1-t0)*.5,t0+(t1-t0)*.95,t1],[.0150,.0165,.0160,.0170,.0140],'tutamak',14)
    for u in np.linspace(.04,.10,2): c_=t0+(t1-t0)*u;bo(c_,c_+(t1-t0)*.02,.0172,'kayis',12)
    c0=np.array(f([(-.176,.241,1.130)])[0]);sg=np.sign(c0[1]);bo(c0-np.array((.006,-.007*sg,0)),c0+np.array((.006,-.007*sg,0)),.0165,'alu',12)     # fren kolu
    tup(egri([c0+np.array((.022,0,-.010)),c0+np.array((.032,.03*sg,-.020)),c0+np.array((-.005,.085*sg,-.030)),c0+np.array((-.052,.128*sg,-.034))],5),[.0060]*13+[.0050]*2+[.0066],'krom',7);bo(c0+np.array((.008,0,-.004)),c0+np.array((.026,0,-.010)),.0095,'alu',8)
    tup(egri([c0+np.array((.024,-.012*sg,-.012)),c0+np.array((.055,-.075*sg,.012)),c0+np.array((.060,-.17*sg,-.045)),(-.120,.018*sg,.93),(-.118,.012*sg,.70)],6),.0026,'siyah',5,False)
# gösterge kutusu: yüzü sürücüye 48 derece eğik; göstergenin ortası DialAt
D0=np.array((-.146,.034,1.168));n_=np.array((-math.cos(math.radians(48)),0,math.sin(math.radians(48))));u_=np.array((0,-1.,0));v_=np.cross(n_,u_);v_*=np.sign(v_[2]);W2,H2=.130,.088;px=W2/680;c0=D0-u_*(230-340)*px-v_*(230-230)*px-n_*.0015
P=[c0+u_*a*W2/2+v_*b*H2/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];q(P,[bol('kutu',*k) for k in UV4]);B_=[p-n_*.042-v_*.0 for p in P]
for i in range(4): j=(i+1)%4;q([P[j],P[i],B_[i],B_[j]],[bol('alu',*k) for k in UV4])
q(B_[::-1],[bol('alu',*k) for k in UV4])
at=lambda x,y:c0+u_*(x-340)*px+v_*(230-y)*px
for i in range(20): a,b=[2*math.pi*(i+e)/20 for e in(0,1)];R1,R2=.0335,.0315;h=n_*.0045;C=lambda f,r,k:D0+(u_*math.cos(f)+v_*math.sin(f))*r+h*k-n_*.0015;q([C(a,R1,0),C(b,R1,0),C(b,R2,1),C(a,R2,1)],[bol('krom',i/20,1),bol('krom',(i+1)/20,1),bol('krom',(i+1)/20,0),bol('krom',i/20,0)]);q([C(a,R2,1),C(b,R2,1),C(b,.0300,0),C(a,.0300,0)],[bol('krom',i/20,0)]*4)
bo(at(535,120),at(535,120)+n_*.005,.0095,'kayis',14);lat((0,0,0),[(0,0,0)],'amber');tup([at(535,120)+n_*.005,at(535,120)+n_*.011,at(535,120)+n_*.014],[.0075,.0068,.003],'amber',12)
for x in(475,595): bo(at(x,262),at(x,262)+n_*.004,.0055,'krom',8);tup([at(x,262)+n_*.004,at(x,262)+n_*.017+v_*.005],[.0020,.0030],'krom',7)
[tup([BC+np.array((.004,y,.012)),c0-n_*.036+u_*(-y)*1.0],.0055,'alu',6) for y in(-.045,.045)]
# zil sağda, vites kolu solda durur gibi değil: tek vites; yalnız zil
z0=np.array((-.150,-.196,1.146));lat(tuple(z0),[(.0,.020,0),(.010,.019,.2),(.017,.014,.5),(.019,.006,.8),(.019,.0,1)],'krom',14);lat(tuple(z0),[(.019,.006,.8),(.017,.0,1)],'krom',14);tup([z0+np.array((-.012,.004,.004)),z0+np.array((-.034,.010,.008))],[.0022,.0040],'krom',6)
# iki krom far
for y in(-.052,.052):
    n=len(V);lat((0,0,0),[(.0,-.046,0),(.022,-.041,.2),(.036,-.026,.45),(.041,-.004,.7),(.0425,.006,.8),(.0425,.012,.85),(.0385,.014,.9)],'krom',18);k=18;q([(math.cos(2*math.pi*j/k)*.0385,math.sin(2*math.pi*j/k)*.0385,.013) for j in range(k)],[bol('krom',.5+.4*math.cos(2*math.pi*j/k),.5+.4*math.sin(2*math.pi*j/k)) for j in range(k)])
    for i in range(n,len(V)): x_,y_,z_=V[i];V[i]=(-.075+z_,y+y_,.900-x_)
    tup([(-.080,y,.858),(-.090,y,.820),(-.150,y*.5,.79)],.0055,'alu',6);tup(egri([(-.12,y,.905),(-.150,y*.8,.93),(-.17,y*.5,.98)],4),.0028,'siyah',5,False)
bagaj(-.115,.205,.690,.115,0,WR);bobin(.045,.693,.130,.098,8);tup([(-.115,-.06,.690),(-.128,-.06,.745),(-.128,.06,.745),(-.115,.06,.690)],.006,'alu',6);bo((-.112,0,.69),(-.150,0,.61),.006,'alu',6)
bit('SM_BK_Catal',HP)
# ------------------------------------------------------------------ taş (yarıçap 1)
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.)
for f_ in bm.faces: q([(v.co.x*(1+.18*math.sin(v.index*2.1)),v.co.y*(.8+.15*math.sin(v.index*1.3)),max(v.co.z*.8,-.15)) for v in f_.verts],[bol('alu',.5+v.co.x*.3,.5+v.co.y*.3) for v in f_.verts])
bit('SM_BK_Tas')
