# Minibüs, sahibin resminden birebir -> Paket/Tunel/SM_TN_Van.fbx + T_TN_Van.png (A: boya 1, cam 0).  python3 Tools/a9_tn_minibus.py
# Yöntem: resmin kamerası 15 simetrik noktadan çözüldü (sapma ~2 piksel); gövde bu ölçülerle kuruldu; resim aynı kameradan yüzeye geri yansıtıldı. NASA yazıları silindi, yerine Cape Halcyon. +X ön, +Y aracın solu, metre, ön teker x=0.
import bpy,bmesh,math,glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Tunel/';rg=np.random.default_rng(5);yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0]
RS=cv2.imread(R+'Kaynak_Varliklar/Paketler_2412/saha_1969/asil/buyuk/minibus.jpg');S=RS.shape[1]/1600
KAM=(3423.662568,3.845022,-0.035440,0.002376,6.994007,6.977857,1.524840)
def proj(X):
    f,yaw,pit,rol,*c=KAM;cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit);fw=np.array((cy*cp,sy*cp,sp));r=np.array((sy,-cy,0.));u=np.cross(r,fw);A=np.cos(rol)*r+np.sin(rol)*u;B=-np.sin(rol)*r+np.cos(rol)*u;d=np.asarray(X,float)-c;w=d@fw;return np.stack([800+f*(d@A)/w,600-f*(d@B)/w],-1)*S
def al(X): q=proj(X).astype('f');return cv2.remap(RS,q[...,0],q[...,1],cv2.INTER_CUBIC).astype('f')
I=lambda z,a,b:np.interp(z,a,b)
yz=lambda z:I(z,(.30,.42,.60,.95,1.10,1.36,1.60,1.945,2.0),(.90,.915,.945,.965,.955,.920,.875,.807,.79))              # yan yüzün yarı eni
xe=lambda z:I(z,(.40,.55,.68,.95,1.05,1.13,1.25,1.342,1.40,1.93,1.96),(.49,.515,.521,.530,.522,.542,.450,.363,.212,-.154,-.19))   # ön yüz, |y|=0,8'de
ye=lambda z:I(z,(1.3,1.41,1.93),(.80,.862,.785));rx=lambda z:I(z,(.5,1.05,1.36,1.42,1.93),(.17,.19,.17,.10,.09))
xr=lambda z:I(z,(.40,.95,1.36,1.945),(-3.40,-3.43,-3.40,-3.30))
LK,LY,LR=.26,3.55,.20;UT=.80+LK+LY+LR+.80                                                                            # çevre: ön yarım .80, köşe, yan, arka köşe, arka yarım
def yuzey(u,z):                                                          # u: ön ortadan sola doğru çevre; negatif = aracın sağı
    s=np.sign(u)+(u==0);a=np.abs(u);e=ye(z);W=yz(z);X0=xe(z);r=rx(z);xs=X0-r;xb=xr(z);xk=xb+.13
    t1=np.clip(a/.80,0,1);t2=np.clip((a-.80)/LK,0,1)*np.pi/2;t3=np.clip((a-.80-LK)/LY,0,1);t4=np.clip((a-.80-LK-LY)/LR,0,1)*np.pi/2;t5=np.clip((a-.80-LK-LY-LR)/.80,0,1)
    x=np.where(a<=.80,X0+.040*(1-t1**2),np.where(a<=.80+LK,xs+r*np.cos(t2),np.where(a<=.80+LK+LY,xs+(xk-xs)*t3,np.where(a<=.80+LK+LY+LR,xk-.13*np.sin(t4),xb-.02*(1-(1-t5)**2)))))
    y=np.where(a<=.80,e*t1,np.where(a<=.80+LK,e+(W-e)*np.sin(t2),np.where(a<=.80+LK+LY,W-.035*np.clip((t3-.8)/.2,0,1)**2,np.where(a<=.80+LK+LY+LR,(W-.035)-.13*(1-np.cos(t4)),(W-.165)*(1-t5)))))
    return np.stack([x,s*y,z*np.ones_like(x)],-1)
Z0,Z1=.40,1.965;AW,AH=2048,560
# ---- doku: atlasın her noktası yüzeydeki yerinden resme bakar
def ax(x,z): xs=xe(z)-rx(z);return .80+LK+(xs-x)/(xs-xr(z)-.13)*LY                                                    # yan yüzde x -> u
uu,zz=np.meshgrid(np.linspace(-1.06,UT-.8,AW),np.linspace(Z1,Z0,AH));P=yuzey(uu,zz);G=al(P);PU=AW/(UT+.26);pk=lambda u:int((u+1.06)*AW/(UT+.26));pz=lambda z:int((Z1-z)/(Z1-Z0)*AH)
def yatay(x0,x1,z0,z1,g=6):                                              # satır satır iki yanın rengiyle doldur: yatay kıvrımlar korunur
    for j in range(max(pz(z1),0),min(pz(z0),AH)):
        z=Z1-(j+.5)/AH*(Z1-Z0);a,b=pk(float(ax(x0,z))),pk(float(ax(x1,z)));l=G[j,a-g:a].mean(0);r=G[j,b:b+g].mean(0);t=np.linspace(0,1,b-a)[:,None];G[j,a:b]=l*(1-t)+r*t+cv2.GaussianBlur(rg.normal(0,1,(1,b-a)),(0,0),1.)[0][:,None]*2.
yatay(-.27,-.735,.935,1.295);yatay(.055,-.27,1.115,1.225);yatay(-.255,-.69,.825,.905)      # amblem ve yazılar
yatay(-.335,-.615,1.440,1.640);yatay(-.165,-.615,1.345,1.440)                                                        # ayna (kendi modeli var)
for a,b in((-.90,-1.16),(-2.95,-3.16)): yatay(a,b,1.925,1.965)
j=pz(1.90);  # yağmur oluğunun üstü tavanla birleşir
u0,u1=pk(ax(-3.30,1.0)),AW                                                # arka: yan yüzün son rengi uzar
for k in range(u0,u1): G[:,k]=G[:,u0-1]*(1-min((k-u0)/60,1)*0)
ln=pk(ax(-3.30,1.0));kl=cv2.GaussianBlur(G[:,ln-4:ln].mean(1,keepdims=True),(0,0),3);ka,kb=pz(1.12),pz(.965);kl[ka:kb]=kl[ka-3:ka].mean(0)*(1-np.linspace(0,1,kb-ka)[:,None,None])+kl[kb:kb+3].mean(0)*np.linspace(0,1,kb-ka)[:,None,None];G[:,ln:]=kl
sol=pk(-.83);G[:,:sol]=G[:,pk(.83)+(np.arange(sol)[::-1])]               # aracın sağ ön köşesi resimde arkada kalır: solun aynası
def isaret(T,sag):                                                        # Cape Halcyon: kendi amblemimiz (yalıçapkını), "409", yazı
    Q=6;im=Image.new('RGBA',(AW//2*Q//2,AH*Q//2),(0,0,0,0));q=Q/2
    im=Image.new('RGBA',(700*3,AH*3),(0,0,0,0));d=ImageDraw.Draw(im);u0=pk(.95);f=lambda x,z:((pk(float(ax(x,z)))-u0)*3,pz(z)*3)
    kx,ky=AW/(UT+.26)*3,AH/(Z1-Z0)*3;D=lambda cx,cz,r,c,**k:d.ellipse([cx-r*kx,cz-r*ky,cx+r*kx,cz+r*ky],fill=c,**k)
    cx,cz=f(-.49,1.115);D(cx,cz,.165,(34,52,78,255));D(cx,cz,.152,(222,220,208,255));D(cx,cz,.146,(34,52,78,255));m=-1 if sag else 1
    L=lambda pts,c:d.polygon([(cx+m*x*kx,cz-y*ky) for x,y in pts],fill=c)
    L([(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)],(226,224,212,255));L([(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)],(196,116,40,255));d.ellipse([cx+m*-.036*kx-5,cz-.050*ky-5,cx+m*-.036*kx+5,cz-.050*ky+5],fill=(34,52,78,255))
    F_=lambda h:ImageFont.truetype(FN,int(h*ky));orta=lambda s,x,z,h,c:d.text(f(x,z),s,font=F_(h),fill=c,anchor='mm')
    if sag: im2=im
    def yazi(s,x,z,h):
        w=Image.new('RGBA',im.size,(0,0,0,0));e=ImageDraw.Draw(w);p=f(x,z);e.text(p,s,font=F_(h),fill=(52,54,56,255),anchor='mm')
        if sag: w=w.transform(w.size,Image.AFFINE,(-1,0,2*p[0],0,1,0))
        im.alpha_composite(w)
    yazi('LC-9  409',-.105,1.17,.085);yazi('CAPE HALCYON',-.49,.915,.062);yazi('FOR OFFICIAL USE ONLY',-.47,.858,.036)
    a=cv2.resize(np.asarray(im).astype('f'),(700,AH),interpolation=cv2.INTER_AREA);as_=cv2.GaussianBlur(rg.normal(0,1,(AH,700)).astype('f'),(0,0),1.3)*3.2;al_=a[:,:,3:]/255*np.clip(1.25-.35*np.maximum(as_-.9,0)*3,.15,.96)[...,None]
    bg=T[:,u0:u0+700];T[:,u0:u0+700]=bg*(1-al_)+a[:,:,2::-1]*al_*np.clip(bg.mean(2,keepdims=True)/205,.75,1.1)
def camlar(): 
    X,Y,Zz=P[...,0],np.abs(P[...,1]),P[...,2];m=np.ones((AH,AW),'uint8')*255
    m[(np.abs(uu)<.80)&(Zz>1.422)&(Zz<1.912)&(np.abs(uu)/.80*ye(Zz)<ye(Zz)-.030)]=0
    po=np.array([(pk(float(ax(x,z))),pz(z)) for x,z in((.02,1.46),(-.245,1.855),(-.78,1.865),(-.805,1.84),(-.795,1.47),(-.765,1.437),(.03,1.437))]);cv2.fillPoly(m,[po],0);return m
cm=camlar();Gs=G.copy();isaret(G,False);isaret(Gs,True);A=np.zeros((2048,2048,4),'uint8');A[:]=(60,60,60,255);Y={}
def koy(ad,t,x,y,a=255): t=np.clip(t,0,255).astype('uint8');h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=t;A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
koy('sol',G,0,0,cm);koy('sag',Gs,0,564,cm)
W_=.375;y_,z_=0,0;x,z=np.meshgrid(np.linspace(W_,-W_,440),np.linspace(.36+W_,.36-W_,440));t=al(np.stack([x,np.full_like(x,.90),z],-1));
rr=np.hypot(x,z-.36);t2=al(np.stack([x-.022*np.clip((.235-rr)/.05,0,1),np.full_like(x,.90),z],-1));koy('tek',t2,0,1130)
x,z=np.meshgrid(np.linspace(-.335,-3.57,1300),np.linspace(2.345,2.13,86));t=al(np.stack([x,np.full_like(x,.55),z],-1))
k=lambda v:int((-.335-v)/(3.235)*1300)
for a,b,c in((-1.17,-1.42,-1.95),(-3.22,-3.46,-2.60)): i0,i1=k(a),k(b);q=k(c);t[:,i0:i1]=t[:,q:q+i1-i0]
koy('ray',t,450,1130)
q=np.float32([(750+180/2,150+603/2),(750+285/2,150+607/2),(750+283/2,150+757/2),(750+190/2,150+752/2)])*S;koy('ayna',cv2.warpPerspective(RS,cv2.getPerspectiveTransform(q,np.float32([(0,0),(150,0),(150,200),(0,200)])),(150,200)),450,1226)
y,z=np.meshgrid(np.linspace(-.985,.985,1300),np.linspace(.555,.405,100));xt=lambda y:.645-.125*(np.abs(y)/.965)**3.2;koy('tampon',al(np.stack([xt(y),y,z],-1)),700,1226)
def lamba(s,x): y,z=np.meshgrid(np.linspace(-.165,.165,200),np.linspace(.165,-.165,200));return al(np.stack([np.full_like(y,x),y+s,z+.915],-1))
koy('lamsag',lamba(-.752,.547),610,1330);koy('lamsol',lamba(.752,.547),814,1330)
# arka: çift kapı, iki pencere (resimde görünmez; aynı boyadan)
w,h=700,560;yy,xx=np.mgrid[:h,:w].astype('f');t=np.repeat(cv2.GaussianBlur(G[:,ln:ln+8].mean(1,keepdims=True),(0,0),3),w,1)*(1+.012*cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),6)[...,None]*8);t=t.copy();mk=np.full((h,w),255,'uint8')
[(cv2.circle(t,(int(a*w),pz(1.04)),22,(120,124,126),-1,cv2.LINE_AA),cv2.circle(t,(int(a*w),pz(1.04)),18,(26,20,130),-1,cv2.LINE_AA)) for a in(.035,.965)]
for a in(.13,.53): cv2.rectangle(t,(int(a*w),pz(1.82)),(int((a+.34)*w),pz(1.45)),(40,42,42),-1);cv2.rectangle(t,(int(a*w)+7,pz(1.82)+7),(int((a+.34)*w)-7,pz(1.45)-7),(58,58,54),-1);cv2.rectangle(mk,(int(a*w)+7,pz(1.82)+7),(int((a+.34)*w)-7,pz(1.45)-7),0,-1)
cv2.line(t,(w//2,pz(1.90)),(w//2,pz(.48)),(70,72,74),3,cv2.LINE_AA);[cv2.line(t,(int(a*w),pz(1.90)),(int(a*w),pz(.48)),(120,124,126),2,cv2.LINE_AA) for a in(.07,.93)];cv2.rectangle(t,(int(.53*w),pz(1.20)),(int(.60*w),pz(1.16)),(120,124,126),-1)
im=Image.fromarray(t.clip(0,255).astype('uint8')[:,:,::-1]);d=ImageDraw.Draw(im);d.text((int(.30*w),pz(1.10)),'CAPE HALCYON',font=ImageFont.truetype(FN,34),fill=(52,54,56),anchor='mm');d.rectangle([int(.41*w),pz(.74),int(.59*w),pz(.62)],fill=(206,184,96),outline=(60,56,40),width=3);d.text((w//2,pz(.68)),'CH 0409',font=ImageFont.truetype(FN,34),fill=(34,36,44),anchor='mm');koy('arka',np.asarray(im)[:,:,::-1],1340,1484,mk) if 0 else koy('arka',np.asarray(im)[:,:,::-1],1340,1480,mk)
bt=G[pz(1.70):pz(1.45),pk(ax(-1.6,1.6)):pk(ax(-2.8,1.6))];koy('tavan',np.clip(cv2.resize(bt,(600,200)),0,255),700,1540)
for i,(ad,c) in enumerate(dict(boya=(212,213,208),celik=(150,152,152),koyu=(24,24,24),lastik=(40,38,36),kirmizi=(128,16,14),direk=(196,192,182)).items()): koy(ad,np.full((90,90,3),c[::-1],'f')*(1+.03*cv2.GaussianBlur(rg.normal(0,1,(90,90)).astype('f'),(0,0),3)[...,None]*4),i*94,1600)
cv2.imwrite(K+'T_TN_Van.png',A)
# ---- model
V=[];F=[];U=[];M=[]
def q(p,uv,m='TN_Van'): b=len(V);V.extend([tuple(map(float,v)) for v in p]);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m)
def bol(ad,a,b,k=2): x,y,w,h=Y[ad];return ((x+k+min(max(a,0),1)*(w-2*k))/2048,(y+k+min(max(b,0),1)*(h-2*k))/2048)
us=np.r_[np.linspace(0,.8,14),.8+LK*np.linspace(.125,1,8),.80+LK+LY*np.linspace(1/84,1,84),.80+LK+LY+LR*np.linspace(.2,1,5),UT-.8+.8*np.linspace(.25,1,4)];zs=np.r_[np.linspace(.40,.80,15),np.linspace(.84,1.36,14),np.linspace(1.40,1.945,12)]
ARK=((-.025,.375,.415),(-2.705,.365,.415))
for s in(1,-1):
    UU,ZZ=np.meshgrid(us,zs);H=yuzey(UU*s,ZZ);kes=np.zeros(UU.shape,bool);yn=(UU>.80+LK*.45)&(UU<.80+LK+LY+.01)
    for cx,cz,r in ARK:
        dx,dz=H[...,0]-cx,H[...,2]-cz;d=np.hypot(dx,dz);it=yn&(d<r)&(d>r-.036);k_=np.where(it,r/np.maximum(d,1e-6),1);H[...,0]=cx+dx*k_;H[...,2]=cz+dz*k_;kes|=yn&(d<=r-.036)
    sil=(H[...,2]<.485)&(H[...,0]<-.42)&(H[...,0]>-2.29)&yn;H[sil,2]=np.maximum(H[sil,2],.415+0*H[sil,2])
    def uv(u,p):
        if u>UT-.8+.001: return bol('arka',.5-p[1]/1.86,(Z1-p[2])/(Z1-Z0))
        z=p[2]
        if .80+LK<=u<=.80+LK+LY: u=float(ax(p[0],z))
        return bol('sol' if s>0 else 'sag',((u if s>0 or u>.83 else -u)+1.06)/(UT+.26),(Z1-z)/(Z1-Z0),1)
    for j in range(len(zs)-1):
        for i in range(len(us)-1):
            ij=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if any(kes[a] for a in ij): continue
            p=[H[a] for a in ij];ar=us[i]>=UT-.8-.001;g=[bol('arka',.5-v[1]/1.86,(Z1-v[2])/(Z1-Z0)) if ar else uv(min(us[a[1]],UT-.8),v) for v,a in zip(p,ij)]
            q(p if s>0 else p[::-1],g if s>0 else g[::-1])
    # çamurluk içi: kemer bandı ve kör kutu
    for cx,cz,r in ARK:
        for k in range(24):
            f0,f1=[math.radians(-4+188*t/24) for t in(k,k+1)];W=lambda f,dy:(cx+r*math.cos(f),s*(float(yz(cz+r*math.sin(f)))-dy),max(cz+r*math.sin(f),.36));p=[W(f0,0),W(f1,0),W(f1,.34),W(f0,.34)];ren=[bol('boya',.5,.5)]*2+[bol('koyu',.5,.5)]*2;q(p if s<0 else p[::-1],ren if s<0 else ren[::-1])
        c=[(cx+r*math.cos(t),s*.60,max(cz+r*math.sin(t),.36)) for t in np.linspace(0,math.pi,16)];q(c if s<0 else c[::-1],[bol('koyu',.5,.5)]*16)
def ku(c,s,ad,m='TN_Van',yz_={}):
    c=np.array(c,float);s=np.array(s,float)/2
    for no,(ax_,sg) in enumerate([(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]):
        n=np.zeros(3);n[ax_]=sg;up=np.array((0,0,1.)) if ax_<2 else np.array((0,1.,0));r=np.cross(up,n);q([c+(n+i*r+j*up)*s for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],[bol(yz_.get(no,ad),(i+1)/2,(1-j)/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],m)
def bo(a,b,r,ad,k=8,m='TN_Van'):
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);w=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));w/=np.linalg.norm(w);v=np.cross(t,w);c=lambda e,j:e+r*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v)
    for j in range(k): q([c(a,j),c(a,j+1),c(b,j+1),c(b,j)],[bol(ad,j/k,1),bol(ad,(j+1)/k,1),bol(ad,(j+1)/k,0),bol(ad,j/k,0)],m)
    q([c(b,j) for j in range(k)],[bol(ad,.5,.5)]*k,m);q([c(a,j) for j in range(k)][::-1],[bol(ad,.5,.5)]*k,m)
# tavan: oluk dudağı, sonra bombe
ut=np.r_[us,(2*UT-us[::-1])[1:-1]]
def cev(o,dz):                                                            # tavan halkası: oluk çizgisinden ortaya
    B=yuzey(us,np.full_like(us,1.945));m=np.array((-1.72,0,0));out=[]
    for p in B: v=p-np.array((-1.72,0,1.945));out.append(np.array((-1.72+v[0]*o,v[1]*o,1.945+dz)))
    return out
H_=[(1.0,0),(1.013,-.004),(1.013,.010),(.996,.020),(.965,.048),(.90,.078),(.75,.102),(.45,.116),(.15,.12),(0.,.12)];CE=[cev(*h) for h in H_]
for a,b in zip(CE,CE[1:]):
    for i in range(len(us)-1):
        for s in(1,-1):
            p=[a[i],a[i+1],b[i+1],b[i]];p=[v*np.array((1,s,1)) for v in p];g=[bol('tavan',(.6-v[0])/4.2,.5+v[1]*.4) for v in p]
            if np.linalg.norm(b[i+1]-b[i])<1e-4: p,g=p[:3],g[:3]
            q(p if s>0 else p[::-1],g if s>0 else g[::-1])
ku((-1.35,0,.42),(3.3,1.45,.10),'koyu');ku((-1.4,.35,.36),(.9,.22,.10),'koyu');bo((-2.5,.62,.40),(-3.55,.66,.40),.028,'celik',10);ku((.25,0,.40),(.5,1.2,.10),'koyu');[bo((x,-.7,.355),(x,.7,.355),.045,'koyu',8) for x in(0,-2.746)]
# tampon ön: resimden; arka: sade
n=28;pr=[(-.035,.550),(0.,.545),(.012,.530),(.0,.505),(.006,.46),(-.002,.42),(-.04,.408)]
for (d0,z0),(d1,z1) in zip(pr,pr[1:]):
    for i in range(n):
        y0,y1=-.965+1.93*i/n,-.965+1.93*(i+1)/n;f=lambda y,d,z:(float(xt(np.array(y)))+d,y,z);t=lambda y,z:bol('tampon',(y+.985)/1.97,(.555-z)/.15);p=[f(y0,d0,z0),f(y1,d0,z0),f(y1,d1,z1),f(y0,d1,z1)];q(p[::-1],[t(y0,z0),t(y1,z0),t(y1,z1),t(y0,z1)][::-1])
for s in(1,-1):
    for i in range(6):                                                    # uç yana kıvrılır
        g=lambda t:(float(xt(np.array(.965)))-.17*t,s*(.965+.018*math.sin(t*math.pi/2)));a,b=g(i/6),g((i+1)/6);p=[(*a,.415),(*b,.415),(*b,.545),(*a,.545)];w=[bol('tampon',(.96 if s>0 else .04)+.0*i,v) for v in(.9,.9,.08,.08)];q(p if s>0 else p[::-1],w if s>0 else w[::-1])
ku((-3.50,0,.54),(.09,1.86,.13),'celik');[ku((-3.42,s*.90,.54),(.16,.07,.13),'celik') for s in(1,-1)]
# farlar: krom çerçeve ve bombeli cam, yüzü resimden
for s,ad in((-1,'lamsag'),(1,'lamsol')):
    pr=[(.155,-.05),(.158,.0),(.150,.030),(.128,.046),(.112,.040),(.104,.030),(.080,.046),(.045,.057),(.0,.062)];k=28
    for (r0,h0),(r1,h1) in zip(pr,pr[1:]):
        for j in range(k):
            C=lambda f,r,h:(.555+h,s*.752+r*math.cos(f),.915+r*math.sin(f));T=lambda f,r:bol(ad,.5+r*math.cos(f)/.33,.5-r*math.sin(f)/.33);f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k;p=[C(f0,r0,h0),C(f1,r0,h0),C(f1,r1,h1),C(f0,r1,h1)];t=[T(f0,r0),T(f1,r0),T(f1,r1),T(f0,r1)]
            if r1==0: p,t=p[:3],t[:3]
            q(p,t)
# tekerler
pr=[(.300,-.24),(.345,-.215),(.357,-.17),(.357,-.05),(.350,-.022),(.325,-.004),(.285,.0),(.245,-.006),(.232,-.004),(.222,-.020),(.205,-.050),(.165,-.062),(.142,-.050),(.128,-.030),(.105,-.018),(.060,-.006),(.0,.004)];k=40
for wx in(0,-2.746):
    for s in(1,-1):
        for (r0,h0),(r1,h1) in zip(pr,pr[1:]):
            for j in range(k):
                f0,f1=2*math.pi*j/k,2*math.pi*(j+1)/k;C=lambda f,r,h:(wx+r*math.cos(f),s*(.905+h),.357+r*math.sin(f));T=lambda f,r:bol('tek',.5-r*math.cos(f)/.75,.5-r*math.sin(f)/.75) if h1>-.10 and r1<.352 else bol('lastik',.1+.8*((j*.37)%1),.5)
                p=[C(f0,r0,h0),C(f1,r0,h0),C(f1,r1,h1),C(f0,r1,h1)];t=[T(f0,r0),T(f1,r0),T(f1,r1),T(f0,r1)]
                if r1==0: p,t=p[:3],t[:3]
                q(p if s<0 else p[::-1],t if s<0 else t[::-1])
        c=[(wx+.30*math.cos(f),s*.665,.357+.30*math.sin(f)) for f in np.arange(k)*2*math.pi/k];q(c if s>0 else c[::-1],[bol('koyu',.5,.5)]*k)
# aynalar, silecekler, kol
for s in(1,-1):
    ku((-.36,s*1.10,1.50),(.045,.155,.205),'celik',yz_={0:'ayna',1:'koyu'});bo((-.20,s*.93,1.375),(-.345,s*1.09,1.48),.010,'celik');bo((-.21,s*.92,1.40),(-.345,s*1.05,1.52),.007,'celik',6)
    bo((-.72,s*.955,1.295),(-.86,s*.955,1.290),.011,'celik');[bo((x,s*.93,1.293),(x,s*.958,1.293),.012,'celik',6) for x in(-.725,-.855)]
for y in(.33,-.46): a=np.array((.300,y,1.375));b=np.array((.225,y-.17,1.450));bo(a,b,.007,'celik',6);bo(b+np.array((.004,.12,-.012)),b+np.array((-.004,-.24,.012)),.007,'koyu',5)
# portbagaj ve merdiven
for x in(-1.0,-3.02):
    for s in(1,-1): ku((x,s*.80,2.15),(.085,.045,.37),'direk');ku((x,s*.815,1.965),(.15,.05,.09),'direk')
    ku((x,0,2.085),(.05,1.60,.05),'direk')
for (x0,x1,z0,z1,v0,v1) in((-.38,-3.56,2.135,2.215,.60,.995),(-.335,-3.44,2.232,2.322,.10,.52)):
    for y in(.55,.20):
        L=(x0+x1)/2;l=x0-x1
        for s in(1,-1):
            p=[(x0,y+s*.016,z0),(x1,y+s*.016,z0),(x1,y+s*.016,z1),(x0,y+s*.016,z1)];g=[bol('ray',(-.335-v[0])/3.235,v1 if v[2]==z0 else v0) for v in p];ters=np.cross(np.subtract(p[1],p[0]),np.subtract(p[3],p[0]))[1]*s<0;q(p[::-1] if ters else p,g[::-1] if ters else g)
        for z,o in((z1,1),(z0,-1)): p=[(x0,y-.016,z),(x0,y+.016,z),(x1,y+.016,z),(x1,y-.016,z)];q(p if o>0 else p[::-1],[bol('celik',.4,.4)]*4)
        for x,o in((x0,1),(x1,-1)): ku((x+o*.012,y,(z0+z1)/2),(.05,.040,z1-z0+.012),'koyu' if o>0 else 'celik')
    [bo((x,.20,(z0+z1)/2),(x,.55,(z0+z1)/2),.014,'celik',8) for x in np.arange(x0-.15,x1,-.305)]
q([(-3.95,-1.35,.012),(1.05,-1.35,.012),(1.05,1.35,.012),(-3.95,1.35,.012)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge')
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_TN_Van');me.from_pydata([tuple(100*c for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.05);[x.__setattr__('smooth',True) for x in b.faces];[e.__setattr__('smooth',e.calc_face_angle(0)<.85) for e in b.edges];b.to_mesh(me);b.free()
o=bpy.data.objects.new('SM_TN_Van',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_TN_Van.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('üçgen',sum(len(p.vertices)-2 for p in me.polygons),ml)
