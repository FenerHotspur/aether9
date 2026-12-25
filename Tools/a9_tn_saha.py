# Tünel ağzının önündeki saha -> Paket/Tunel/SM_TN_Saha.fbx + T_TN_Saha.png (A: boya 1, cam 0) + T_TN_Tel.png (örgü tel, A kaplama). Eksen: tünel yerel, +x çıkış, +y sol, metre.
# Kapı 3 kulübesi, tel örgü ve açık kapı, projektör kulesi, sıvı oksijen küresi (gerçeği gibi: çift cidarlı, buharı üstten atar). Kendi çizimimiz.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';K=R+'Kaynak_Varliklar/Paket/Tunel/';rg=np.random.default_rng(12);yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0]
n_=lambda h,w,k,q=4:cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(h//q+2,w//q+2)).astype('f'),(0,0),k),(w,h),interpolation=cv2.INTER_CUBIC)*k*3.5
fo=lambda s:ImageFont.truetype(FN,int(s))
def eskit(im,m,dip=.35,pas=1.,akis=1.):                                    # kir, pas akması, dökülen boya
    a=np.asarray(im).astype('f')[:,:,:3];h,w=a.shape[:2];z=1-np.linspace(0,1,h)[:,None];mk=np.asarray(m)/255.
    a=a*(1+.035*n_(h,w,22))[...,None];ak=cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(4,w//3+1)).astype('f'),(0,0),2.),(w,h))*2.4;ak=np.clip(ak-.9,0,1)*.30*akis*(.4+.6*z);a=a*(1-(ak*mk)[...,None])+np.float32((92,70,52))*(ak*mk)[...,None]
    k=np.clip((dip-z)/dip,0,1)**1.6*(.5+.4*n_(h,w,7))*mk;a=a*(1-.6*k.clip(0,1)[...,None])+np.float32((88,78,62))*(.6*k.clip(0,1))[...,None]
    c=(np.clip(n_(h,w,.8,2)+.55*n_(h,w,11)-2.55,0,1)*3).clip(0,1)*pas*mk;a=a*(1-c[...,None])+np.float32((98,56,34))*(.8+.3*n_(h,w,2))[...,None]*c[...,None]
    return np.dstack([a[:,:,::-1],mk*255*(1-.5*c)]).clip(0,255).astype('uint8')
P=250;BZ,GW,GD=2.5,3.2,2.6;GRI=(136,146,146);CIZ=(74,80,80)
def duvar(en,tip):
    im=Image.new('RGB',(int(en*P),int(BZ*P)),GRI);m=Image.new('L',im.size,255);d=ImageDraw.Draw(im);e=ImageDraw.Draw(m);q=lambda x0,z0,x1,z1:[x0*P,(BZ-z1)*P,x1*P,(BZ-z0)*P]
    def cam(x0,x1,z0=1.05,z1=1.95,b=2):
        d.rectangle(q(x0-.05,z0-.05,x1+.05,z1+.05),fill=(168,173,172),outline=(60,64,64),width=2)
        for i in range(b): u=(x1-x0)/b;r=q(x0+i*u+.02,z0,x0+(i+1)*u-.02,z1);d.rectangle(r,fill=(30,36,38));e.rectangle(r,fill=0)
        d.rectangle(q(x0-.08,z0-.09,x1+.08,z0-.05),fill=(120,126,125))
    for x in np.arange(.8,en,.8): d.line(q(x,0,x,BZ),fill=CIZ,width=2)
    d.rectangle(q(0,0,en,.10),fill=(92,96,94))
    if tip==0:
        cam(.20,.98);cam(2.28,3.02);d.rectangle(q(1.12,.04,2.08,2.10),fill=(118,128,128),outline=(48,52,52),width=4);d.rectangle(q(1.18,.08,2.02,2.05),outline=(92,100,100),width=2);r=q(1.36,1.15,1.84,1.80);d.rectangle([r[0]-6,r[1]-6,r[2]+6,r[3]+6],fill=(150,156,155));d.rectangle(r,fill=(30,36,38));e.rectangle(r,fill=0)
        d.rectangle(q(1.21,.98,1.27,1.14),fill=(150,128,70));d.rounded_rectangle(q(.55,2.17,2.65,2.43),6,fill=(206,205,194),outline=(112,74,50),width=3);d.text(((1.6)*P,(BZ-2.30)*P),'GATE 3  –  SECURITY',font=fo(.17*P),fill=(40,52,72),anchor='mm')
    elif tip==1: cam(.20,1.22);cam(1.42,2.42);d.rectangle(q(.35,.28,.75,.78),fill=(126,134,133),outline=(60,64,64),width=3)
    else: cam(.8,1.8);d.rectangle(q(.1,.3,.5,.9),fill=(126,134,133),outline=(60,64,64),width=3);[d.rectangle(q(.12,.36+i*.1,.48,.38+i*.1),fill=(66,70,70)) for i in range(5)]
    return eskit(im,m)
A=np.zeros((2048,2048,4),'uint8');A[:]=(120,126,126,255);Y={}
def koy(ad,t,x,y): A[y:y+t.shape[0],x:x+t.shape[1]]=t;Y[ad]=(x,y,t.shape[1],t.shape[0])
koy('on',duvar(GW,0),0,0);koy('yan',duvar(GD,1),804,0)
t=eskit(Image.new('RGB',(586,625),(148,151,146)),Image.new('L',(586,625),255),.01,.5,0);koy('dam',t,1460,0)
# küre: silindirik açılım, u çevre
im=Image.new('RGB',(2048,700),(208,206,196));d=ImageDraw.Draw(im)
for i in range(12): d.line([i*2048/12+(0),0,i*2048/12,700],fill=(168,165,154),width=2)
for v in(110,235,360,480,600): d.line([0,v,2048,v],fill=(172,169,158),width=3)
for u in(250,1155): d.text((u,196),'LOX',font=fo(120),fill=(44,46,48),anchor='mm');d.text((u,270),'LIQUID OXYGEN',font=fo(48),fill=(44,46,48),anchor='mm');d.text((u,316),'NO OIL  –  NO FLAME',font=fo(26),fill=(140,34,26),anchor='mm')
koy('kure',eskit(im,Image.new('L',im.size,255),.25,.16,1.1),0,629)
def duz(c,w,h,**k): return eskit(Image.new('RGB',(w,h),c),Image.new('L',(w,h),255),**k)
koy('celik',duz((132,136,136),500,340,dip=.01,pas=.9,akis=.3),0,1333);koy('beton',duz((150,147,136),500,340,dip=.3,pas=.25,akis=.4),504,1333);koy('sari',duz((196,160,42),200,340,dip=.3,pas=.8),1008,1333)
im=Image.new('RGB',(640,300),(208,206,194));d=ImageDraw.Draw(im);d.rectangle([6,6,633,293],outline=(126,30,24),width=8);d.text((320,112),'RESTRICTED AREA',font=fo(84),fill=(136,30,24),anchor='mm');d.text((320,212),'AUTHORIZED PERSONNEL ONLY',font=fo(46),fill=(34,36,38),anchor='mm');koy('lev',eskit(im,Image.new('L',im.size,255),.1,1.),1212,1333)
im=Image.new('RGB',(300,300),(92,96,98));d=ImageDraw.Draw(im);[d.ellipse([10+i,10+i,290-i,290-i],fill=tuple(int(v) for v in np.array((150,156,158))+(i*.55))) for i in range(0,130,4)];koy('far',np.dstack([np.asarray(im)[:,:,::-1],np.full((300,300),60,'uint8')]),0,1680)
koy('kirmizi',duz((150,26,20),200,300,dip=.01,pas=.1,akis=0),304,1680)
cv2.imwrite(K+'T_TN_Saha.png',A)
S=8;t=np.zeros((256*S,256*S),'uint8');[cv2.line(t,(int((i-1)*128*S),0),(int((i+1)*128*S),256*S),255,int(9*S)) for i in range(-1,4)];[cv2.line(t,(int((i+1)*128*S),0),(int((i-1)*128*S),256*S),255,int(9*S)) for i in range(-1,4)]
t=cv2.resize(t,(256,256),interpolation=cv2.INTER_AREA);cv2.imwrite(K+'T_TN_Tel.png',np.dstack([np.full((256,256),v,'uint8') for v in(146,143,138)]+[t]))
V=[];F=[];U=[];M=[]
def q(p,uv,m='TN_Saha'): b=len(V);V.extend([tuple(map(float,v)) for v in p]);F.append(tuple(range(b,b+len(p))));U.append(uv);M.append(m)
def bol(ad,a,b): x,y,w,h=Y[ad];return ((x+3+min(max(a,0),1)*(w-6))/2048,(y+3+min(max(b,0),1)*(h-6))/2048)
def ku(c,s,ad,R3=None,yz={},pm=1.):                                       # kutu; yz: yüz no -> bölge (tam örter)
    c=np.array(c,float);s=np.array(s)/2;R3=np.eye(3) if R3 is None else R3;o=rg.random(2)*.4
    for no,(ax,sg) in enumerate([(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]):
        n=np.zeros(3);n[ax]=sg;up=np.array((0,0,1.)) if ax<2 else np.array((0,1.,0));r=np.cross(up,n)
        P4=[(-1,-1),(1,-1),(1,1),(-1,1)];p=[c+R3@((n+a*r+b*up)*s) for a,b in P4];wr,wu=2*abs(r@s),2*abs(up@s)
        q(p,[bol(yz[no],(a+1)/2,(1-b)/2) for a,b in P4] if no in yz else [bol(ad,(o[0]+(a+1)/2*wr*.25/pm)%1.0001 if wr*.25/pm<.55 else (a+1)/2,(o[1]+(1-b)/2*wu*.25/pm) if wu*.25/pm<.55 else (1-b)/2) for a,b in P4])
def bo(a,b,r,ad='celik',k=6):
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);w=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0));w/=np.linalg.norm(w);v=np.cross(t,w);o=rg.random();L=min(np.linalg.norm(b-a)*.2,.95);c=lambda e,j:e+r*(math.cos(2*math.pi*j/k)*w+math.sin(2*math.pi*j/k)*v)
    for j in range(k): q([c(a,j),c(a,j+1),c(b,j+1),c(b,j)],[bol(ad,o*.7+.3*j/k,0),bol(ad,o*.7+.3*(j+1)/k,0),bol(ad,o*.7+.3*(j+1)/k,L),bol(ad,o*.7+.3*j/k,L)])
    if r>=.07: q([c(b,j) for j in range(k)],[bol(ad,.5,.5)]*k);q([c(a,j) for j in range(k)][::-1],[bol(ad,.5,.5)]*k)
def tor(P,r,ad='celik',k=6): [bo(a,b,r,ad,k) for a,b in zip(P,P[1:])]
def cember(c,R_,r,n=20,a0=0,a1=2*math.pi,ad='celik'): tor([(c[0]+R_*math.cos(a0+(a1-a0)*i/n),c[1]+R_*math.sin(a0+(a1-a0)*i/n),c[2]) for i in range(n+1)],r,ad,4)
def golge(cx,cy,w,h): q([(cx-w/2,cy-h/2,.028),(cx+w/2,cy-h/2,.028),(cx+w/2,cy+h/2,.028),(cx-w/2,cy+h/2,.028)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge')
# --- kulübe: ön yüzü yola (-y) bakar
gx,gy=19.6,7.4;golge(gx,gy,6.6,5.8);ku((gx,gy,.07),(GW+1.2,GD+1.2,.18),'beton');[ku((gx+a*(GW/2+.36),gy-(GD/2+.36),.075),(.5,.5,.186),'sari') for a in(-1,1)]
ku((gx,gy,.16+BZ/2),(GW,GD,BZ),'dam',yz={3:'on',0:'yan',1:'yan',2:'on'});V_=len(F)
ku((gx,gy,.16+BZ+.07),(GW+.8,GD+.8,.16),'dam');ku((gx,gy,.16+BZ+.17),(GW+.5,GD+.5,.05),'dam')
bo((gx+.4,gy-.6,2.86),(gx+.4,gy-.6,2.96),.10,k=12);bo((gx+.4,gy-.6,2.96),(gx+.4,gy-.6,3.18),.075,'kirmizi',12);[tor([(gx+.4+.09*math.cos(a),gy-.6+.09*math.sin(a),2.95),(gx+.4+.09*math.cos(a),gy-.6+.09*math.sin(a),3.16),(gx+.4,gy-.6,3.24)],.006,k=4) for a in np.arange(6)*math.pi/3]
bo((gx-1.3,gy+.9,2.8),(gx-1.3,gy+.9,3.9),.018);ku((gx-1.3,gy+.9,3.9),(.08,.14,.22),'dam');ku((gx-GW/2-.22,gy-.3,1.45),(.44,.62,.40),'dam');[ku((gx-GW/2-.445,gy-.3,1.30+i*.05),(.012,.54,.02),'celik') for i in range(7)]
ku((gx-.62,gy-GD/2-.05,1.05),(.15,.09,.26),'dam');ku((gx+.68,gy-GD/2-.04,1.05),(.18,.08,.28),'kirmizi');tor([(gx+.62,gy-GD/2-.03,.2),(gx+.62,gy-GD/2-.03,.9)],.014)
# --- tel örgü: x=25 boyunca, yol açıklığı -4.4..4.4; kapı kanatları dışa açık
FX=25.;H=2.5
def tel(a,b,z0=.10,z1=H,levha=None):
    a,b=np.array(a),np.array(b);L=np.linalg.norm(b-a);p=[(*a,z0),(*b,z0),(*b,z1),(*a,z1)];s=1/.16;q(p,[(0,(z1-z0)*s),(L*s,(z1-z0)*s),(L*s,0),(0,0)],'TN_Tel')
    if levha is not None:
        o=(a+b)/2;t=(b-a)/L;n=np.array((t[1],-t[0]))*levha
        for sg in(1,-1): e=n*.03*sg;l=[(*(o+e+t*u*.62*sg*levha),1.62+w*.29) for u,w in((-1,-1),(1,-1),(1,1),(-1,1))];q(l,[bol('lev',*v) for v in((0,1),(1,1),(1,0),(0,0))])
def direk(x,y,kol=True):
    bo((x,y,-.1),(x,y,H+.05),.038,k=8);ku((x,y,.03),(.34,.34,.12),'beton')
    if kol: [bo((x,y,H),(x+s*.30,y,H+.38),.018,k=5) for s in(-1,1)]
for s in(-1,1):
    ys=[s*(4.5+3.05*i) for i in range(14)]
    for i,y in enumerate(ys):
        direk(FX,y)
        if i+1<len(ys):
            y2=ys[i+1];tel((FX,y),(FX,y2),levha=1 if i in(1,6) else None);[bo((FX,y,z),(FX,y2,z),.021,k=6) for z in(.14,H)]
            for sg in(-1,1): [bo((FX+sg*.30*f,y,H+.38*f),(FX+sg*.30*f,y2,H+.38*f),.0045,k=3) for f in(.35,.68,1.)]
    a=math.radians(97 if s>0 else 93);h=np.array((FX+.05,s*4.42));u=np.array((math.sin(a),s*-math.cos(a)));e=h+u*4.2;h3=lambda p,z:(*p,z)
    [bo(h3(h,z),h3(e,z),.024,k=6) for z in(.16,1.28,H-.1)];[bo(h3(h+u*4.2*f,.16),h3(h+u*4.2*f,H-.1),.026,k=6) for f in(0,.5,1)];bo(h3(h,.16),h3(h+u*2.1,1.28),.012,k=4);bo(h3(h+u*2.1,1.28),h3(h,H-.1),.012,k=4);bo(h3(h+u*2.1,.16),h3(e,1.28),.012,k=4);tel(h+u*.02,e,.17,H-.1,levha=s)
# --- projektör kulesi
def kule(cx,cy,h=17.,yon=180.):
    golge(cx,cy,7,7);b=lambda z:2.1-1.05*z/h;kos=[(-1,-1),(1,-1),(1,1),(-1,1)];zs=[0,3.0,5.8,8.4,10.8,13.0,15.1,h];Q=lambda i,z:(cx+kos[i%4][0]*b(z),cy+kos[i%4][1]*b(z),z+.3)
    for i in range(4):
        ku((cx+kos[i][0]*2.1,cy+kos[i][1]*2.1,.1),(.9,.9,.45),'beton');bo(Q(i,0),Q(i,h),.085,k=6)
        for z0,z1 in zip(zs,zs[1:]): bo(Q(i,z0),Q(i+1,z1),.034,k=4);bo(Q(i+1,z0),Q(i,z1),.034,k=4);bo(Q(i,z1),Q(i+1,z1),.042,k=4)
    z=h+.35;ku((cx,cy,z),(3.4,3.4,.10),'celik');K4=[(cx+a*1.7,cy+c*1.7) for a,c in kos]
    for i in range(4):
        [bo((*K4[i],z+d_),(*K4[(i+1)%4],z+d_),.02,k=4) for d_ in(.55,1.05)];[bo((*(np.array(K4[i])*(1-f)+np.array(K4[(i+1)%4])*f),z),(*(np.array(K4[i])*(1-f)+np.array(K4[(i+1)%4])*f),z+1.05),.02,k=4) for f in(0,.5)]
    [bo((cx+o,cy+1.05-.0,.4),(cx+o,cy+.55,z),.02,k=4) for o in(-.2,.2)];[bo((cx-.2,cy+1.05-.5*i/54,.6+i*.31),(cx+.2,cy+1.05-.5*i/54,.6+i*.31),.012,k=3) for i in range(54)]
    a=math.radians(yon);f=np.array((math.cos(a),math.sin(a),-.28));f/=np.linalg.norm(f);r=np.array((-math.sin(a),math.cos(a),0));u=np.cross(f,r);u=u if u[2]>0 else -u
    for j in range(3):
        zz=z+1.2+j*.85;bo(np.array((cx,cy,zz))-2.0*r+f*1.2,np.array((cx,cy,zz))+2.0*r+f*1.2,.04)
        for i in range(4):
            c=np.array((cx,cy,zz))+r*(i-1.5)*1.0+f*1.45;n=16;hal=[(0,.10),(.12,.26),(.30,.36),(.36,.37)];C=lambda t,s_,k_:c+f*(s_-.1)+k_*(math.cos(t)*r+math.sin(t)*u)
            sr=1 if np.dot(np.cross(r,u),f)>0 else -1
            for (s0,k0),(s1,k1) in zip(hal,hal[1:]):
                for g in range(n): t0,t1=2*math.pi*g/n,2*math.pi*(g+1)/n;p=[C(t0,s0,k0),C(t1,s0,k0),C(t1,s1,k1),C(t0,s1,k1)];q(p if sr>0 else p[::-1],[bol('dam',.2+.02*g,.4+.1*s0)]*4)
            on=[C(2*math.pi*g/n*sr,.34,.35) for g in range(n)];q(on,[bol('far',.5+.5*math.cos(2*math.pi*g/n),.5-.5*math.sin(2*math.pi*g/n)) for g in range(n)])
    [bo(np.array((cx,cy,z))+r*o+f*.9,np.array((cx,cy,z+3.1))+r*o+f*1.2,.05) for o in(-1.9,0,1.9)]
kule(38,-21);
# --- sıvı oksijen küresi: basık küre, 8 ayak
def kure(cx,cy,rx=5.2,rz=3.7,zc=6.1):
    golge(cx,cy,15,15);n,m=40,20;C=lambda i,j:(cx+rx*math.sin(math.pi*j/m)*math.cos(2*math.pi*i/n),cy+rx*math.sin(math.pi*j/m)*math.sin(2*math.pi*i/n),zc+rz*math.cos(math.pi*j/m))
    x,y,w,h=Y['kure'];uv=lambda i,j:((x+2+(((i/n)*2) if i<=n else 0)/2*(w-4))/2048,(y+2+j/m*(h-4))/2048)
    for j in range(m):
        for i in range(n):
            P4=[(i,j+1),(i+1,j+1),(i+1,j),(i,j)];P4=P4[1:] if False else P4;P4=[P4[0],P4[1],P4[2]] if j==0 else [P4[0],P4[2],P4[3]] if j==m-1 else P4;q([C(*k) for k in P4],[uv(*k) for k in P4])
    L=[(cx+(rx-.15)*math.cos(math.pi*(i+.5)/4),cy+(rx-.15)*math.sin(math.pi*(i+.5)/4)) for i in range(8)]
    for i,p in enumerate(L):
        ku((*p,.05),(1.3,1.3,.45),'beton');bo((*p,.2),(*p,zc+.5),.28,'dam',12);o=L[(i+1)%8];bo((*p,.7),(*o,zc-1.6),.05,'dam');bo((*o,.7),(*p,zc-1.6),.05,'dam')
    zt=zc+rz;cember((cx,cy,zt+.75),2.3,.025);cember((cx,cy,zt+.35),2.3,.018);cember((cx,cy,zt-.28),2.3,.06);[bo((cx+2.3*math.cos(a),cy+2.3*math.sin(a),zt-.35),(cx+2.3*math.cos(a),cy+2.3*math.sin(a),zt+.75),.022,k=4) for a in np.arange(14)*math.pi/7]
    bo((cx,cy,zt-.1),(cx,cy,zt+1.9),.11,k=10);bo((cx,cy,zt+1.9),(cx,cy,zt+2.1),.20,k=10);bo((cx+.9,cy,zt-.1),(cx+.9,cy,zt+.7),.07,k=8)
    a=math.radians(270);e=np.array((math.cos(a),math.sin(a),0));r=np.array((-e[1],e[0],0));B=np.array((cx,cy,0))+e*(rx+.55)
    [bo(B+r*o+(0,0,.2),B+r*o+(0,0,zt+.9),.03,k=5) for o in(-.25,.25)];[bo(B-r*.25+(0,0,.5+.3*i),B+r*.25+(0,0,.5+.3*i),.014,k=4) for i in range(int((zt+.2)/.3))]
    for z in np.arange(2.8,zt+.9,1.1): tor([tuple(B+r*.25+(0,0,z))]+[tuple(B+e*(.38+.38*math.sin(t))*1+r*(.38*math.cos(t))+(0,0,z)) for t in np.linspace(0,math.pi,8)]+[tuple(B-r*.25+(0,0,z))],.014,k=4)
    bo(B+(0,0,zt-.3),np.array((cx,cy,zt-.3))+e*2.2,.06);ku(tuple((B+np.array((cx,cy,0))+e*2.2)/2+(0,0,zt-.25)),(2.6,1.0,.05),'celik',R3=np.array([[e[0],r[0],0],[e[1],r[1],0],[0,0,1.]]))
    for o in(-1.2,0,1.2): tor([(cx+o,cy,zc-rz+.3),(cx+o,cy,1.0),(cx+o,cy-6.6,1.0),(cx+o,cy-6.6,.0)],.13,'dam',10);cember((cx+o,cy-3.2,1.55),.24,.022,14,ad='kirmizi');bo((cx+o,cy-3.2,1.1),(cx+o,cy-3.2,1.55),.03);ku((cx+o,cy-3.2,1.05),(.36,.36,.36),'celik')
kure(150,-32)
z_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(z_[z_.index('def zem('):z_.index('def fbx(ad)')]);V[:]=[(p[0],p[1],p[2]+zem(p[0],p[1])) for p in V]      # rampaya doğru yükselen araziye oturur
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('SM_TN_Saha');me.from_pydata([tuple(100*c for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.05);[x.__setattr__('smooth',True) for x in b.faces];[e.__setattr__('smooth',e.calc_face_angle(0)<.95) for e in b.edges];b.to_mesh(me);b.free()
o=bpy.data.objects.new('SM_TN_Saha',me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=K+'SM_TN_Saha.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print('üçgen',sum(len(p.vertices)-2 for p in me.polygons))
