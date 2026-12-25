# Beton görev kontrol binası (sahibin dış mekân paketi 08) -> Paket/Dis/SM_DV_Kontrol.fbx + T_DV_Kontrol.png.  python3 Tools/a9_dv_kontrol.py
# Kendi ekseni, metre: 36 x 24 m, üç kat 13 m; ön yüz -y (x sağ). NASA yazısı yerine Cape Halcyon.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(k,w,h): return cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32(k)*1.44,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
S=cv2.imread(G_+'08_kontrol.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
koy('ust',ac([(588,454),(832,450),(832,510),(588,516)],560,150),0,0,60);koy('alt',ac([(556,602),(810,594),(810,650),(556,660)],560,130),0,154,60);koy('oluk',ac([(560,748),(812,732),(812,832),(560,868)],560,260),0,288)
koy('kor',ac([(505,374),(850,370),(850,402),(505,434)],700,70),564,0);koy('egim',ac([(570,412),(842,409),(856,444),(586,448)],560,80),564,74);koy('egima',ac([(586,519),(834,514),(858,548),(566,568)],560,100),564,158);koy('izgara',ac([(865,434),(890,434),(890,543),(865,545)],90,380),1268,0)
t=ac([(268,592),(342,588),(342,700),(268,706)],360,400).astype('f');koy('dbeton',t*(np.float32((148,158,164))/t.mean((0,1))),564,262);koy('kapi',ac([(958,772),(1122,752),(1122,826),(958,838)],420,190),928,262);koy('demirk',ac([(301,766),(332,763),(332,822),(301,827)],110,200),1362,0);koy('hava',ac([(590,299),(688,299),(688,358),(590,360)],300,200),928,456);koy('boruk',ac([(694,324),(850,324),(850,348),(694,350)],480,80),928,660);koy('seritb',ac([(560,672),(812,662),(812,680),(560,694)],560,50),0,552)
t=np.hstack([ac([(1012,590),(1118,582),(1118,600),(1012,608)],340,80)]*2).astype('f');y=ac([(826,592),(1122,580),(1122,664),(826,688)],720,260).astype('f');b=y[70:250,8:52];b=np.hstack([b,b[:,::-1]]*9)[:,:700];b=np.vstack([b,b[::-1]])[:260];m=cv2.GaussianBlur(np.pad(np.ones((216,660),'f'),((22,22),(30,30))),(0,0),7)[...,None];y=y*(1-m)+np.pad(b,((0,0),(0,20),(0,0)),'edge')*m
def yaz(t,x,y,s,h,Q=4):
    im=Image.new('L',(t.shape[1]*Q,t.shape[0]*Q),0);ImageDraw.Draw(im).text((x*Q,y*Q),s,font=F_(h*Q),fill=255,anchor='mm');a=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f')[...,None]/255
    g=np.roll(a,(3,3),(0,1));t[:]=t*(1-.45*g);t[:]=t*(1-a)+np.float32((64,66,66))*a
yaz(y,390,78,'CAPE  HALCYON',74);yaz(y,390,168,'MISSION  CONTROL',74);r=62
im=Image.new('RGBA',(720*3,780),(0,0,0,0));d=ImageDraw.Draw(im);cX,cZ,R_=84*3,122*3,60*3;E_=lambda k,c:d.ellipse([cX-R_*k,cZ-R_*k,cX+R_*k,cZ+R_*k],fill=c);E_(1,(34,52,78,255));E_(.93,(222,220,208,255));E_(.895,(34,52,78,255));L=lambda p,c:d.polygon([(cX+x/.165*R_,cZ-q_/.165*R_) for x,q_ in p],fill=c)
L([(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)],(226,224,212,255));L([(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)],(196,116,40,255));a_=np.asarray(im.resize((720,260),Image.LANCZOS)).astype('f');k=a_[...,3:]/255*.92;y=y*(1-k)+a_[...,2::-1]*k;koy('yazi',y,1290,456)
koy('zemin',np.float32((138,150,154))+gur(300,300,1.,12)+gur(300,300,12,90),0,606)
for i,(ad,c) in enumerate(dict(celik=(140,142,142),koyu=(48,48,48),cati=(120,118,112)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.3)),304+i*94,672)
cv2.imwrite(K+'T_DV_Kontrol.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Kontrol'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
W,De,Z1,Z2,Z3=18.,12.,4.6,8.0,13.0;YZ=[(1,0,W,De),(0,1,De,W),(-1,0,W,De),(0,-1,De,W)]
def f_(i):                                                               # i. cephenin yerel ekseni: u sağa, v dışa
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][i];d=De if i%2==0 else W;return lambda u,v,z:(u*c+(d+v)*s,u*s-(d+v)*c,z)
import json;_j=json.load(open(K+'T_DV_Mahalle.json'));MY,MOL,MAY=_j['Y'],_j['OL'],_j['AY'];exec(open('/home/claude/aether9/Tools/a9_dv_kapla.py',encoding='utf-8').read())
_ku=ku
def ku(c,s,ad,yz={},**x):                                                # düz beton: kalıp izli, gerçek ölçüde (sahibin mimari paketi)
    if ad!='dbeton': return _ku(c,s,ad,yz,**x)
    kaplakutu(c,s,'kalip',yok=tuple(yz)+(5,));[_ku(c,s,v,{k:(v if k==n else None) for k in range(6)}) for n,v in yz.items() if v]
def pl(r,u0,u1,z0,z1,ad,v=0.,v1=None,uv=(0,1)):
    v1=v if v1 is None else v1;P=[r(u0,v,z0),r(u1,v,z0),r(u1,v1,z1),r(u0,v1,z1)]
    if ad=='dbeton': return kapla(P,'kalip')
    q([r(u0,v,z0),r(u1,v,z0),r(u1,v1,z1),r(u0,v1,z1)],[bol(ad,uv[0],1),bol(ad,uv[1],1),bol(ad,uv[1],0),bol(ad,uv[0],0)])
def kt(r,u0,u1,v0,v1,z0,z1,ad): a,b=np.array(r((u0+u1)/2,(v0+v1)/2,(z0+z1)/2)),np.abs(np.array(r(u1,v1,z1))-np.array(r(u0,v0,z0)));ku(a,b,ad)
for i in range(4):
    r=f_(i);h=W if i%2==0 else De;n=6 if i%2==0 else 4;b=2*h/n
    for k in range(n):
        u0=-h+k*b
        if not(i==0 and k in(3,4)): pl(r,u0,u0+b,.0,Z1-.6,'oluk',-.6);pl(r,u0,u0+b,Z1-.6,Z1+.5,'seritb',-.3);pl(r,u0,u0+b,Z1+.5,Z2-.5,'alt',-.7)
        if not(i==0 and k==4): kt(r,u0-.35,u0+.35,-1.,-.1,0,Z2,'dbeton')
    kt(r,h-.7,h,-1.,-.1,0,Z2,'dbeton');ku((0,0,Z2-.2),(2*W-.6,2*De-.6,.7),'kor') if i==0 else None
    pl(r,-h,h,Z2-.2,Z3,'dbeton',.0);[pl(r,-h+j*2*h/3,-h+(j+1)*2*h/3,Z3-1.4,Z3,'kor',.06) for j in range(3)];q([r(-h,.06,Z3-1.4),r(h,.06,Z3-1.4),r(h,0,Z3-1.4),r(-h,0,Z3-1.4)][::-1],[bol('koyu',.5,.5)]*4)
    m=3 if i%2==0 else 2;g=2*h/m
    for k in range(m):                                                   # öne taşan pencere kutuları
        a0,a1=-h+k*g+1.1,-h+(k+1)*g-1.1;zb0,zb1,zw0,zw1=Z2+.1,Z3-1.5,Z2+1.35,Z3-2.55;D=1.5
        pl(r,a0+.6,a1-.6,zw0,zw1,'ust',.35);q([r(a0,.0,zb1),r(a0+.0,D,zw1+.25),r(a1,D,zw1+.25),r(a1,0,zb1)],[bol('egim',*t) for t in((0,0),(0,1),(1,1),(1,0))]);pl(r,a0,a1,zw1,zw1+.25,'kor',D);pl(r,a0,a1,zw0-.25,zw0,'kor',D);q([r(a0,.0,zb0),r(a1,0,zb0),r(a1,D,zw0-.25),r(a0,D,zw0-.25)],[bol('egima',*t) for t in((0,1),(1,1),(1,0),(0,0))])
        q([r(a0,D,zw0),r(a1,D,zw0),r(a1-.6,.35,zw0),r(a0+.6,.35,zw0)],[bol('egim',*t) for t in((0,1),(1,1),(1,0),(0,0))]);q([r(a0,D,zw1),r(a0+.6,.35,zw1),r(a1-.6,.35,zw1),r(a1,D,zw1)],[bol('koyu',.5,.5)]*4)
        for u,s in((a0,1),(a1,-1)):
            p=[r(u,0,zb0),r(u,D,zw0-.25),r(u,D,zw1+.25),r(u,0,zb1)];kapla(p if s>0 else p[::-1],'kalip');p=[r(u,D,zw0),r(u,D,zw1),r(u+s*.6,.35,zw1),r(u+s*.6,.35,zw0)];kapla(p if s<0 else p[::-1],'kalip')
        if k: pl(r,-h+k*g-.8,-h+k*g+.8,Z2+.3,Z3-1.5,'izgara',.03)
ku((0,0,Z2/2),(2*W-3.7,2*De-3.7,Z2-.1),'koyu');r=f_(0);kt(r,1,11,-1.6,4.,0,.54,'zemin');pl(r,0,12,Z1+.3,Z2-.4,'yazi',-.25);kt(r,-.35,.35,-1,-.1,0,Z2,'dbeton');pl(r,0,12,Z1-.6,Z1+.3,'kor',-.25);pl(r,1.,11.,.55,Z1-.6,'kapi',-1.6);[kt(r,u0,u1,-1.7,-.4,0,Z1-.5,'dbeton') for u0,u1 in((0,1.),(11.,12.))];q([r(1,4.,.55),r(11,4.,.55),r(11,-1.6,.55),r(1,-1.6,.55)],[bol('zemin',*t) for t in((0,0),(1,0),(1,1),(0,1))])
[kt(r,.6,11.4,4.+.4*j,4.4+.4*j,0,.42-.14*j,'zemin') for j in range(3)];kt(r,-1.,13.,-.2,7.,Z1-.75,Z1-.15,'kor');[kt(r,u-.18,u+.18,v-.18,v+.18,0,Z1-.7,'koyu') for u in(-.3,12.3) for v in(1.2,6.2)]
[kt(r,u0,u1,4.2,6.8,0,.75,'dbeton') for u0,u1 in((-4.,-.6),(12.6,16.))]
q([(-W,-De,Z3-.35),(W,-De,Z3-.35),(W,De,Z3-.35),(-W,De,Z3-.35)],[bol('cati',.5,.5)]*4)
for i in range(4): r=f_(i);h=W if i%2==0 else De;q([r(h,-.4,Z3-.35),r(-h,-.4,Z3-.35),r(-h,-.4,Z3),r(h,-.4,Z3)],[bol('kor',*t) for t in((0,1),(1,1),(1,0),(0,0))]);q([r(-h,0,Z3),r(h,0,Z3),r(h,-.4,Z3),r(-h,-.4,Z3)],[bol('kor',*t) for t in((0,1),(1,1),(1,0),(0,0))])
# çatı: makine dairesi, havalandırma, merdiven kuleleri, antenler
ku((1.5,2,Z3+1.6),(9,7,3.8),'dbeton');ku((-7,-3,Z3+1.0),(5.4,3,2.6),'hava');ku((-.8,-4.2,Z3+.6),(7.2,1.1,1.1),'boruk');ku((8,-3.5,Z3+.6),(5,1.1,1.1),'boruk');bo((-1,2,Z3+3.4),(-1,2,Z3+5.2),.5,'celik',14,.65);bo((3,2,Z3+3.4),(3,2,Z3+4.1),.8,'celik',14)
for sx in(-1,1): ku((sx*(W-2.2),-1.5,Z3+1.2),(3.4,5,3.0),'dbeton',yz={3:'demirk'});ku((sx*(W-1.2),1.5,(Z3+1)/2),(3.4,6,Z3+1.5),'dbeton') if sx<0 else None;bo((sx*(W-4),4,Z3-.3),(sx*(W-4),4,Z3+4.2),.04,'celik',5)
for x,y in((-W+3,5.),(W-3.5,-6.)): bo((x,y,Z3-.3),(x,y,Z3+1.6),.07,'celik',6);bo((x,y,Z3+1.6),(x-.3,y-.5,Z3+1.9),.12,'celik',16,.85)
q([(-W-5,-De-10,.05),(W+5,-De-10,.05),(W+5,-De+1,.05),(-W-5,-De+1,.05)],[bol('zemin',*t) for t in((0,0),(1,0),(1,1),(0,1))]);fbx('SM_DV_Kontrol')
