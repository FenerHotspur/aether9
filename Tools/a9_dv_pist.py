# Helikopter pisti, küçük uçuş kulesi, açık bakım sundurması, rüzgâr tulumu direği (sahibin ek paketi 03) -> Paket/Dis/SM_DV_Pist.fbx + SM_DV_Tulum.fbx + T_DV_Pist.png.  python3 Tools/a9_dv_pist.py
# Kendi ekseni, metre: pist ortası (0,0); seyirci -y tarafında, x sağ. Tulumun menteşesi merkezde, +x'e uzanır (rüzgârın gittiği yön).
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(im,k,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
S=cv2.imread(G_+'27_helipist_kule.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
# pist: H'nin dört köşesi ve beyaz halkanın yuvarlaklığından tam üstten görünüm
h=1.11;c=np.array((.0174,.0022));N=900;k=N/2/(1.6417*1.06);D=(np.float32([(-.5,-h/2),(.5,-h/2),(.5,h/2),(-.5,h/2)])-c)*k+N/2;koy('pist',cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32([(710,977),(980,945),(1132,1022),(850,1063)]),np.float32(D)),(N,N),flags=cv2.INTER_CUBIC),0,0)
d_=ac(S,[(1537,558),(1779,540),(1777,868),(1535,888)],500,560).astype('f');k=d_[18:206,58:138];k=np.hstack([k,k[:,::-1],k,k[:,::-1]])[:,:236];m=np.zeros(d_.shape[:2],'f');m[18:206,142:378]=1;m=cv2.GaussianBlur(m,(0,0),3)[...,None];t=d_.copy();t[18:206,142:378]=k;d_=d_*(1-m)+t*m
im=Image.new('RGBA',(2000,2240),(0,0,0,0));d=ImageDraw.Draw(im);cX,cZ,R_=1008,440,320;E_=lambda k,c:d.ellipse([cX-R_*k,cZ-R_*k,cX+R_*k,cZ+R_*k],fill=c);E_(1,(34,52,78,255));E_(.93,(222,220,208,255));E_(.895,(34,52,78,255));L=lambda p,c:d.polygon([(cX+x/.165*R_,cZ-y/.165*R_) for x,y in p],fill=c)
L([(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)],(226,224,212,255));L([(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)],(196,116,40,255))
a_=np.asarray(im.resize((500,560),Image.LANCZOS)).astype('f');k=a_[...,3:]/255*.90;d_=d_*(1-k)+a_[...,2::-1]*k;koy('duvar',d_[:,:460],904,0);b=d_[:,6:66];koy('duvar2',np.hstack([b,b[:,::-1]]*4)[:, :460],1368,0)
koy('cam',ac(S,[(1357,338),(1531,362),(1533,467),(1380,441)],400,240),904,564,40);koy('cati',ac(S,[(1890,702),(2213,668),(2374,775),(2045,812)],500,320),1308,564);koy('oluk',ac(S,[(1785,812),(1895,792),(1895,870),(1785,890)],300,240),0,904);koy('kenar',ac(S,[(1540,335),(1800,318),(1800,332),(1540,350)],400,50),304,904)
koy('direk',ac(S,[(2028,830),(2042,830),(2040,1025),(2026,1025)],50,500),1812,564);koy('basamak',np.float32((74,88,100))*(1+gur(120,120,2,.5)),304,958);koy('asfalt',np.float32((106,110,110))+gur(400,400,1.,16)+gur(400,400,14,120),428,958);koy('beton',np.float32((140,150,154))+gur(300,300,1.1,14)+gur(300,300,9,80),832,958)
koy('bant',ac(S,[(298,500),(314,500),(330,820),(314,820)],50,900),1866,564);koy('bez1',ac(S,[(345,425),(384,424),(386,484),(345,486)],150,200),1136,958);koy('bez2',ac(S,[(392,426),(420,436),(405,478),(392,480)],150,200),1290,958);koy('varilk',ac(S,[(1790,905),(1822,905),(1822,955),(1790,955)],140,180),1444,958);koy('varilm',ac(S,[(1830,900),(1856,900),(1856,950),(1830,950)],140,180),1588,958)
for i,(ad,c) in enumerate(dict(ray=(150,128,112),siyah=(40,42,42),celik=(134,138,138),kirmizi=(158,30,24),yesil=(86,108,84),beyaz=(206,204,192),turuncu=(196,78,40),sari=(204,160,34)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.3)),i*94,1364)
cv2.imwrite(K+'T_DV_Pist.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Pist'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def pl(p,ad,uv=((0,1),(1,1),(1,0),(0,0))): q(p,[bol(ad,*v) for v in uv])
# zemin ve pist
for i in range(-3,7):
    for j in range(-2,3): x,y=i*7.,j*7.+3;pl([(x,y,.05),(x+7,y,.05),(x+7,y+7,.05),(x,y+7,.05)],'asfalt',((0,1),(1,1),(1,0),(0,0)) if (i+j)%2 else ((1,0),(0,0),(0,1),(1,1)))
RP=11.;k=48;C_=[(RP*math.cos(2*math.pi*j/k),RP*math.sin(2*math.pi*j/k)) for j in range(k)];q([(x,y,.14) for x,y in C_],[bol('pist',.5+x/RP*.485,.5-y/RP*.485) for x,y in C_])
for j in range(k): a,b=C_[j],C_[(j+1)%k];pl([(*a,.0),(*b,.0),(*b,.14),(*a,.14)],'beton')
for j in range(8): t=(j+.5)*math.pi/4;x,y=11.5*math.cos(t),11.5*math.sin(t);bo((x,y,.05),(x,y,.22),.10,'sari',10,.07);bo((x,y,.22),(x,y,.42),.075,'cam',10,.04)
# kule: 5,2 x 5,2 m; ön yüz -y
TX,TY,W=14.5,14.5,2.6;Z1,Z2,Z3,Z4=5.2,6.15,7.95,8.6
ku((TX,TY-1.2,.12),(8.5,9.5,.2),'beton');ku((TX,TY,Z1/2),(2*W,2*W,Z1),'duvar2',yz={3:'duvar'});ku((TX,TY,Z1+.02),(2*W+2.6,2*W+2.6,.16),'basamak',yz={0:'kenar',1:'kenar',2:'kenar',3:'kenar'});w=W-.15;ku((TX,TY,(Z1+Z2)/2),(2*w,2*w,Z2-Z1),'kenar')
for i in range(4):                                                       # dışa yatık camlar
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][i];r=lambda x,y,z:(TX+x*c-y*s,TY+x*s+y*c,z);o=.55;pl([r(-w,-w,Z2),r(w,-w,Z2),r(w+o,-w-o,Z3),r(-w-o,-w-o,Z3)],'cam');bo(r(-w,-w,Z2),r(-w-o,-w-o,Z3),.09,'beyaz',4)
    rb=W+1.25
    for a in np.linspace(-rb,rb,6): bo(r(a,-rb,Z1),r(a,-rb,Z1+1.1),.028,'ray',5)
    [bo(r(-rb,-rb,Z1+z),r(rb,-rb,Z1+z),.028,'ray',5) for z in(.4,.75,1.1)]
    rt=w+.5
    for a in np.linspace(-rt,rt,6): bo(r(a,-rt,Z4),r(a,-rt,Z4+1.),.025,'ray',5)
    [bo(r(-rt,-rt,Z4+z),r(rt,-rt,Z4+z),.025,'ray',5) for z in(.5,1.)];bo(r(-W,-W,Z1-1.1),r(-rb+.1,-rb+.1,Z1-.05),.06,'ray',4);bo(r(W*.5,-W,Z1-1.),r(W*.5,-rb+.1,Z1-.05),.06,'ray',4)
    bo(r(-rt,-rt,Z4),r(-rt,-rt,Z4+1.35),.05,'siyah',6);ku(r(-rt,-rt,Z4+1.55),(.50,.34,.42),'siyah')
ku((TX,TY,(Z3+Z4)/2+.02),(2*w+1.5,2*w+1.5,Z4-Z3),'kenar',yz={4:'beton'})
for x,y,l,r_ in((-1.5,1.,3.6,.02),(.4,.6,4.6,.035),(-.2,1.4,2.6,.02)): bo((TX+x,TY+y,Z4),(TX+x,TY+y,Z4+l),r_,'celik',5)
bo((TX+1.7,TY,Z4),(TX+1.7,TY,Z4+2.3),.03,'celik',5);bo((TX+1.35,TY,Z4+2.2),(TX+2.05,TY,Z4+2.2),.018,'celik',4);ku((TX+1.25,TY,Z4+2.2),(.24,.02,.2),'celik')
for o in(-.2,.2): bo((TX+.6+o,TY-W-.2,Z1),(TX+.6+o,TY-w-.62,Z4+1.),.022,'ray',5)
for i in range(11): t=(i+.5)/11;bo((TX+.4,TY-W-.2-.27*t,Z1+(Z4-Z1)*t),(TX+.8,TY-W-.2-.27*t,Z1+(Z4-Z1)*t),.014,'ray',4)
bo((TX+W-.6,TY-W-.06,1.2),(TX+W-.6,TY-W-.06,Z1),.03,'celik',5)
# merdiven: solda sahanlığa çıkar
SX=TX-W-.75;zs=3.0;ku((SX,TY+1.4,zs),(1.4,1.6,.1),'basamak');[bo((x,y,.1),(x,y,zs),.06,'ray',4) for x in(SX-.6,SX+.6) for y in(TY+.7,TY+2.1)]
for i in range(15): t=i/15;ku((SX,TY+.6-4.0*(1-t)+.1,.2+(zs-.2)*t),(1.2,.27,.04),'basamak')
for s in(-1,1): x=SX+s*.62;bo((x,TY-3.4,.15),(x,TY+.6,zs),.06,'ray',4);bo((x,TY-3.4,1.1),(x,TY+.6,zs+.95),.025,'ray',5);[bo((x,TY-3.4+4*t,.15+(zs-.15)*t),(x,TY-3.4+4*t,1.1+(zs-.15)*t),.02,'ray',4) for t in(0,.33,.66,1)]
bo((SX-.68,TY+.6,zs+.95),(SX-.68,TY+2.15,zs+.95),.025,'ray',5);bo((SX-.68,TY+2.15,zs),(SX-.68,TY+2.15,zs+.95),.025,'ray',5);bo((SX-.68,TY+2.15,zs+.95),(SX+.62,TY+2.15,zs+.95),.025,'ray',5)
# sundurma
HX,HY,wx,wy=27.,13.,4.2,3.0;h0,h1=3.0,4.3;ku((HX,HY,.1),(2*wx+.6,2*wy+.6,.16),'beton')
for x in(-wx,0,wx):
    for y in(-wy,wy): bo((HX+x,HY+y,.1),(HX+x,HY+y,h0),.12,'direk',4)
    bo((HX+x,HY-wy,h0),(HX+x,HY+wy,h0),.09,'direk',4);bo((HX+x,HY,h0),(HX+x,HY,h1),.07,'direk',4);[bo((HX+x,HY+s*wy,h0),(HX+x,HY,h1),.08,'direk',4) for s in(-1,1)]
for y in(-wy,wy): bo((HX-wx,HY+y,h0),(HX+wx,HY+y,h0),.09,'direk',4)
for s in(-1,1): e=1.16;p=[(HX-wx-.4,HY+s*wy*e,h0-.05),(HX+wx+.4,HY+s*wy*e,h0-.05),(HX+wx+.4,HY,h1+.12),(HX-wx-.4,HY,h1+.12)];pl(p if s<0 else p[::-1],'cati',((0,1),(1,1),(1,0),(0,0)) if s<0 else ((0,0),(1,0),(1,1),(0,1)))
for x0,x1 in((-wx,0),(0,wx)): pl([(HX+x0,HY+wy-.1,.2),(HX+x1,HY+wy-.1,.2),(HX+x1,HY+wy-.1,2.4),(HX+x0,HY+wy-.1,2.4)],'oluk')
pl([(HX+wx-.1,HY+wy,.2),(HX+wx-.1,HY-wy+2,.2),(HX+wx-.1,HY-wy+2,2.4),(HX+wx-.1,HY+wy,2.4)],'oluk')
for i,(x,ad) in enumerate(((-3.4,'varilk'),(-2.75,'varilm'),(-2.1,'varilk'))): bo((HX+x,HY+2.2,.18),(HX+x,HY+2.2,1.06),.29,ad,20)
ku((HX+1.4,HY+2.3,.75),(1.5,.6,1.1),'kirmizi');[bo((HX+3.7,HY+.6+o,.2),(HX+3.7,HY+.6+o,.85),.09,'kirmizi',10) for o in(0,.4)];ku((HX-.6,HY+2.2,.6),(.9,.5,.06),'celik');ku((HX-.6,HY+2.2,1.0),(.9,.5,.06),'celik');[bo((HX-.6+a,HY+2.2+b,.18),(HX-.6+a,HY+2.2+b,1.0),.02,'celik',4) for a in(-.42,.42) for b in(-.22,.22)]
for x in(-3.2,.2): bo((HX+x,HY-wy-.8,.05),(HX+x,HY-wy-.8,1.1),.07,'sari',8)
# tulum direği
PX,PY=-13.,11.;bo((PX,PY,.0),(PX,PY,1.0),.32,'turuncu',8,.14);bo((PX,PY,.9),(PX,PY,7.6),.085,'bant',10,.06);[bo((PX,PY,7.6),(PX+a,PY,7.55),.015,'celik',4) for a in(-.7,.7)];[bo((PX+a,PY,7.54),(PX+a,PY,7.36),.03,'turuncu',8,.08) for a in(-.7,-.3,.3,.7)];bo((PX,PY,7.6),(PX,PY,7.9),.07,'kirmizi',10);ku((PX,PY-.16,1.7),(.36,.24,.62),'celik');ku((PX,PY,.03),(1.2,1.2,.1),'beton');fbx('SM_DV_Pist')
V.clear();F.clear();U.clear();M.clear();n=20;P=[];x,z,a=.35,0.,0.
for i in range(n+1): P.append((x,z,.42-.24*i/n,a));a=-math.radians(48)*min(1,(i+1)/12);l=2.9/n;x+=l*math.cos(a);z+=l*math.sin(a)
kk=18
def hal(p,j,w=1.): x,z,r,a=p;f=2*math.pi*j/kk;r*=w*(1+.035*math.sin(f*3+x*5));y_,z_=r*math.cos(f),r*math.sin(f);return (x-z_*math.sin(a),y_,z+z_*math.cos(a))
for i in range(n):
    ad='bez1' if (i*5//n)%2==0 else 'bez2'
    for j in range(kk): u0,u1=abs(j/kk*2-1),abs((j+1)/kk*2-1);v0,v1=(i%4)/4,(i%4+1)/4;q([hal(P[i],j),hal(P[i],j+1),hal(P[i+1],j+1),hal(P[i+1],j)],[bol(ad,v0,u0),bol(ad,v0,u1),bol(ad,v1,u1),bol(ad,v1,u0)])
[bo((0,0,z),(.36,0,z),.018,'celik',4) for z in(-.4,0,.4)];[bo(hal(P[0],j,1.01),hal(P[0],j+1,1.01),.014,'celik',4) for j in range(kk)];fbx('SM_DV_Tulum')
