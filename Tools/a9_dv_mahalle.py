# Mahalle (sahibin 25 Aralık mimari paketi: kaldırım, kalıp izli beton, duvar, kapı, pencere, çatı) -> Paket/Dis/SM_DV_{EvA..EvD,Blok}.fbx + T_DV_Mahalle.png + T_DV_Mahalle.json
#   python3 Tools/a9_dv_mahalle.py     (atlas ve yer düzeni; a9_dv_kontrol.py ile a9_dv_kasaba.py kalıp betonu buradan alır)
# Kendi eksenleri, metre: ön yüz -y (x sağ), ön duvar y=0. Duvar dokuları gerçek ölçüde döşenir; pencere girintisi, jaluzi, denizlik, kapı, oluk, sayaç ve çatı kenarı gerçek üçgendir. Ayak izi eski evle aynı: çarpışma değişmez.
import bpy,bmesh,math,json,glob,numpy as np,cv2,os
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
AS='/home/claude/aether9/Kaynak_Varliklar/Paketler_2512/mimari/asil/';rg=np.random.default_rng(1969);OKU=lambda f:cv2.imread(AS+f+'.jpg').astype('f')
kes=lambda S,k,w,h:cv2.resize(S[k[1]:k[3],k[0]:k[2]],(w,h),interpolation=cv2.INTER_AREA)
ac=lambda S,k,w,h:cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g*(1 if s<2 else s*1.8)
def esit(t,s=60,k=.8):                                              # geniş ışık farkını al: gölge ve parlaklık döşemede leke olmasın
    g=cv2.GaussianBlur(cv2.copyMakeBorder(t,200,200,200,200,cv2.BORDER_REFLECT),(0,0),s)[200:-200,200:-200];return t*(1-k)+t*(t.mean((0,1))/g)*k
def dikis(t,b=.12,ek=1):                                            # kenarı karşı kenarla karıştır
    n=int(t.shape[ek]*b);t=np.moveaxis(t,ek,0);a=np.linspace(0,1,n)[:,None,None]**1.;o=t[:-n].copy();o[:n]=t[:n]*a+t[-n:]*(1-a);return np.moveaxis(o,0,ek)
A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={};px=py=ph=0
DK={}
def koy(ad,t,a=255): DK[ad]=np.clip(t,0,255)
def yerlestir():                                                    # yüksekten alçağa raf düzeni; her karonun çevresi 4 px kendi kenarıyla dolar
    raf=[]
    for ad in sorted(DK,key=lambda k:-DK[k].shape[0]):
        t=DK[ad];h,w=t.shape[:2]
        for r in raf:
            if r[2]+w+8<=2048 and h<=r[1]: break
        else: r=[sum(z[1]+8 for z in raf),h,0];raf.append(r)
        x,y=r[2]+4,r[0]+4;r[2]+=w+8;assert y+h<=2044,(ad,y+h);A[y-4:y+h+4,x-4:x+w+4,:3]=np.pad(t,((4,4),(4,4),(0,0)),'edge');Y[ad]=(x,y,w,h)
    print('atlas dolu',sum(z[1]+8 for z in raf))
D,W_,K_,C_,B_,S_=[OKU(f) for f in('duvar','pencere','kapi','cati','beton','kaldirim')]
nane=esit(D[815:1226,41:869],50);nane=cv2.resize(nane,(512,256),interpolation=cv2.INTER_AREA);L=nane.mean(2,keepdims=True)/nane.mean()
b=esit(B_,120,.35)
koy('kalip',cv2.resize(cv2.imread('/home/claude/aether9/Kaynak_Varliklar/Paket/Yuzey2/kalip.png'),(896,502),interpolation=cv2.INTER_AREA).astype('f')*1.12)      # sahibin 26 Aralık karşıdan resmi
ks=ac(S_,[(985,452),(1590,158),(2368,583),(1722,985)],512,512);ks=esit(ks,26,.88);ks*=np.float32((146,158,164))/ks.mean((0,1));k_=np.minimum.reduce(np.broadcast_arrays(np.arange(512)[:,None],511-np.arange(512)[:,None],np.arange(512)[None],511-np.arange(512)[None])).astype('f')[...,None];ks*=.52+.48*np.clip(k_/7,0,1);koy('kaldirim',ks)
koy('denizlik',kes(W_,(90,1058,655,1120),440,56))
siva=np.vstack([dikis(esit(W_[1196:1446,x:x+1150],60)) for x in(20,700,1300)]);n=siva.shape[0]//3
for i in(1,2): z=i*n;r_=14;a=np.linspace(0,1,2*r_)[:,None,None];siva[z-r_:z+r_]=siva[z-r_-1:z-r_]*(1-a)*.0+cv2.GaussianBlur(siva[z-60:z+60],(0,0),2.2)[60-r_:60+r_]
koy('siva',cv2.resize(siva,(640,480),interpolation=cv2.INTER_AREA));koy('nane',nane);koy('krem',np.float32((178,212,226))*L**.9+gur(256,512,.8,2.5))
koy('kapl',kes(esit(D[185:605,8:1270],70,.6),(0,0,1262,420),640,214))
# çatı: üç dilli asfalt kiremit gerçek ölçüde (sıra 12,7 cm, dil 30,5 cm); renk, tane ve solma sahibin resminden
prn=C_[640:940,120:1000].reshape(-1,3);w,h,sr=768,480,12;t=np.zeros((h,w,3),'f');renk=np.percentile(prn,np.linspace(12,88,24),axis=0).astype('f');sh=h//sr
tane=cv2.resize(C_[880:1000,300:700]-cv2.GaussianBlur(C_[880:1000,300:700],(0,0),6),(400,120));tane=np.tile(np.hstack([tane,tane[:,::-1]]),(4,1,1))[:h,:w]
for j in range(sr):
    o=(j%3)*32+(j%2)*48
    for i in range(-1,9):
        x0=i*96+o;c=renk[rg.integers(6,20)]*rg.uniform(.90,1.10);m=np.zeros((sh,96,3),'f')+c;m*=np.linspace(.86,1.08,sh)[:,None,None];m[-3:]*=.80;kr=rg.uniform(0,3);yk=np.arange(sh)
        for x in range(96):
            X=(x0+x)%w;t[j*sh:(j+1)*sh,X]=m[:,x]
        t[j*sh+3:(j+1)*sh,(x0)%w]=c*.38;t[j*sh+3:(j+1)*sh,(x0+1)%w]=c*.55
    t[j*sh:j*sh+3]*=np.array((.34,.48,.72))[:,None,None]
koy('kiremit',t+tane*.75)
for ad,k in(('kapi1',(256,196,722,1224)),('kapi2',(1060,204,1517,1226)),('kapi3',(1858,196,2318,1222))): koy(ad,kes(K_,k,260,580))
koy('cam1',kes(W_,(146,378,640,1030),390,520));koy('cam2',kes(W_,(884,374,1356,876),400,424));t=kes(W_,(1612,384,2418,1024),560,448);koy('cam3',t*.62+t.mean((0,1))*.10)
koy('basamak',kes(K_,(80,1292,790,1398),420,64));koy('temel',kes(D,(10,1240,1790,1392),1024,88));koy('sayac',kes(D,(1722,450,1892,688),170,238))
koy('oluk',ac(C_,[(0,1372),(1195,1048),(1185,1118),(0,1440)],560,40)*1.0);koy('alin',ac(C_,[(1290,1112),(1960,1254),(1938,1346),(1262,1184)],560,60))
im=Image.new('L',(1200,420),0);d=ImageDraw.Draw(im);[d.text((600,y),s,font=F_(b_),fill=255,anchor='mm') for s,y,b_ in(('BLDG 14-B',150,170),('PERSONNEL QUARTERS',320,74))];a=np.asarray(im.resize((400,140),Image.LANCZOS)).astype('f')[...,None]/255*np.clip(.86+gur(140,400,2.,.3),.4,1)
z=np.float32((172,205,220))*np.ones((140,400,1),'f')+gur(140,400,1.,4);koy('yazi',z*(1-a)+np.float32((96,70,52))*a)
t=np.zeros((90,300,3),'f')+np.float32((36,48,66));[cv2.line(t,(int(x),int(y)),(int(x+l*math.cos(q_)),int(y+l*math.sin(q_))),tuple(float(v)*f for v in(70,110,170)),1,cv2.LINE_AA) for x,y,l,q_,f in zip(rg.uniform(0,300,420),rg.uniform(0,90,420),rg.uniform(14,40,420),rg.uniform(0,3.14,420),rg.uniform(.6,1.15,420))];koy('igne',t)
for ad,c,g in(('galv',(150,154,155),.10),('alu',(176,180,184),.05),('koyu',(40,38,36),.2),('beyaz',(208,203,190),.08),('pirinc',(120,98,56),.2),('kehribar',(190,120,24),.1),('pas',(120,74,46),.4),('kahve',(110,82,54),.2),('mavi',(38,66,112),.1),('kremd',(214,200,170),.06),('klima',(170,168,156),.08)): koy(ad,np.float32(c[::-1])*(1+gur(72,72,3,g)))
yerlestir()
for ad in('cam1','cam2','cam3'):                                     # cam pürüzsüz, çerçeve ve sinek teli mat
    x,y,w,h=Y[ad];g=A[y:y+h,x:x+w,:3].astype('f').mean(2);A[y:y+h,x:x+w,3]=np.clip((g-70)*3.2+(60 if ad!='cam3' else 20),20,235)
# ------------------------------------------------ yapı taşları
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Mahalle'"))
OL=dict(nane=(1.62,.81),krem=(1.62,.81),siva=(1.8,1.35),kapl=(2.4,.80),kiremit=(2.44,1.524),kalip=(5.6,2.9),temel=(3.5,.30),kaldirim=(1.52,1.52),oluk=(2.2,.16),alin=(2.4,.2))
AY=dict(siva=(1,1),kapl=(1,0),kalip=(1,1),temel=(1,0),oluk=(1,0),alin=(1,0))      # aynalanarak döşenenler
json.dump(dict(Y=Y,OL=OL,AY=AY),open(K+'T_DV_Mahalle.json','w'));cv2.imwrite(K+'T_DV_Mahalle.png',A)
DOSE='''
def kapla(P,ad,m='DV_Mahalle',eu=None,o=None):
    """düzlem çokgeni (dışarıdan bakınca saat tersine) gerçek ölçüde döşe: her karo ayrı kesilir"""
    P=np.array(P,float);N=np.cross(P[1]-P[0],P[2]-P[0]);N/=np.linalg.norm(N)
    if eu is None: eu=np.cross((0,0,1.),N) if abs(N[2])<.95 else np.array((1.,0,0))
    eu=np.array(eu,float);eu/=np.linalg.norm(eu);ev=np.cross(N,eu);o=np.zeros(3) if o is None else np.array(o,float);T=np.stack([(P-o)@eu,(P-o)@ev],1);d0=(P[0]-o)@N;tw,th=MOL[ad];x,y,w,h=MY[ad];ax,ay=MAY.get(ad,(0,0))
    def kirp(Q,a,c,s):
        R=[]
        for i in range(len(Q)):
            p,r=Q[i-1],Q[i];fp,fr=s*(p[a]-c),s*(r[a]-c)
            if fp*fr<0: t=fp/(fp-fr);R.append(p+(r-p)*t)
            if fr>=0: R.append(r)
        return R
    for i in range(int(np.floor(T[:,0].min()/tw+1e-6)),int(np.ceil(T[:,0].max()/tw-1e-6))):
        for j in range(int(np.floor(T[:,1].min()/th+1e-6)),int(np.ceil(T[:,1].max()/th-1e-6))):
            Q=list(T)
            for a,c,s in((0,i*tw,1),(0,(i+1)*tw,-1),(1,j*th,1),(1,(j+1)*th,-1)):
                Q=kirp(Q,a,c,s)
                if len(Q)<3: break
            if len(Q)<3: continue
            Q=np.array(Q);k=np.r_[True,np.linalg.norm(np.diff(Q,axis=0),axis=1)>1e-4];Q=Q[k]
            if len(Q)<3 or abs(sum(Q[z-1][0]*Q[z][1]-Q[z][0]*Q[z-1][1] for z in range(len(Q))))<2e-3: continue
            u=Q[:,0]/tw-i;v=1-(Q[:,1]/th-j)
            if ax and i%2: u=1-u
            if ay and j%2: v=1-v
            q([o+eu*a+ev*c+N*d0 for a,c in Q],[((x+1.5+min(max(a,0),1)*(w-3))/2048,(y+1.5+min(max(c,0),1)*(h-3))/2048) for a,c in zip(u,v)],m)
def kaplakutu(c,s,ad,m='DV_Mahalle',yok=()):
    c=np.array(c,float);s=np.array(s,float)/2
    for no,(ax,sg) in enumerate([(0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)]):
        if no in yok: continue
        n=np.zeros(3);n[ax]=sg;up=np.array((0,0,1.)) if ax<2 else np.array((0,1.,0));r=np.cross(up,n);kapla([c+(n+i*r+j*up)*s for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],ad,m)
'''
open(K+'../../../Tools/a9_dv_kapla.py','w',encoding='utf-8').write("# a9_dv_mahalle.py yazar: gerçek ölçüde döşeme (MY, MOL, MAY = T_DV_Mahalle.json). Elle değiştirme.\n"+DOSE)
MY,MOL,MAY=Y,OL,AY;exec(DOSE)
def duvar(o,eu,L,z0,z1,ad,delik=(),temel=True,mat=None):
    """dikey duvar: o başlangıç, eu sağa birim (dışarıdan bakınca). delik: (u0,u1,z0,z1,tür). ad: ad ya da z bölgeleri [(z0,z1,ad)]"""
    o=np.array(o,float);eu=np.array((*eu,0.));n=np.cross(eu,(0,0,1.));pt=lambda u,z,v=0.:o+eu*u+np.array((0,0,z))+n*v;BZ=ad if isinstance(ad,list) else [(z0,z1,ad)]
    for a0,a1,ad_ in BZ:
        zs=sorted({a0,a1,*[z for d_ in delik for z in d_[2:4] if a0<z<a1]})
        for b0,b1 in zip(zs,zs[1:]):
            u=0.
            for d_ in sorted([d_ for d_ in delik if d_[2]<b1-1e-6 and d_[3]>b0+1e-6])+[(L,L,0,0,'')]:
                if d_[0]-u>.004: kapla([pt(u,b0),pt(d_[0],b0),pt(d_[0],b1),pt(u,b1)],ad_)
                u=d_[1]
    if temel:
        u=0.
        for d_ in sorted([d_ for d_ in delik if d_[2]<.3])+[(L,L)]:
            if d_[0]-u>.01: kapla([pt(u,z0-.12,.035),pt(d_[0],z0-.12,.035),pt(d_[0],z0+.22,.035),pt(u,z0+.22,.035)],'temel',o=pt(0,z0-.12,0));kapla([pt(u,z0+.22,.035),pt(d_[0],z0+.22,.035),pt(d_[0],z0+.22),pt(u,z0+.22)],'denizlik1')
            u=d_[1]
    kut=lambda u0,u1,z_0,z_1,v0,v1,ad_:ku(pt((u0+u1)/2,(z_0+z_1)/2,(v0+v1)/2),(abs(eu[0])*(u1-u0)+abs(n[0])*(v1-v0),abs(eu[1])*(u1-u0)+abs(n[1])*(v1-v0),z_1-z_0),ad_)
    for u0,u1,a0,a1,tur in delik:
        if tur=='bos': continue
        g=.11 if tur!='kapi' else .09;kr=('siva','.')[0]
        for p in((pt(u0,a0),pt(u0,a0,-g),pt(u0,a1,-g),pt(u0,a1)),(pt(u1,a0,-g),pt(u1,a0),pt(u1,a1),pt(u1,a1,-g)),(pt(u0,a1,-g),pt(u1,a1,-g),pt(u1,a1),pt(u0,a1)),(pt(u0,a0),pt(u1,a0),pt(u1,a0,-g),pt(u0,a0,-g))): kapla(p,'siva1')
        im_=lambda ad_,v,x0=0,x1=1,y0=0,y1=1,U0=None,U1=None,Z0=None,Z1=None:q([pt(U0 if U0 is not None else u0,Z0 if Z0 is not None else a0,v),pt(U1 if U1 is not None else u1,Z0 if Z0 is not None else a0,v),pt(U1 if U1 is not None else u1,Z1 if Z1 is not None else a1,v),pt(U0 if U0 is not None else u0,Z1 if Z1 is not None else a1,v)],[bol(ad_,*t) for t in((x0,y1),(x1,y1),(x1,y0),(x0,y0))])
        if tur.startswith('kapi'):
            im_(tur,-g+.01);cx=u0+(u1-u0)*(.145 if tur!='kapi3' else .87);
            if tur!='kapi2': bo(pt(cx,a0+(a1-a0)*.435,-g),pt(cx,a0+(a1-a0)*.435,-g+.075),.030,'pirinc',10)
            else: kut(cx-.07,cx-.03,a0+.85,a0+1.05,-g,-g+.05,'alu')
            for e0,e1,f0,f1 in((u0,u0+.045,a0,a1),(u1-.045,u1,a0,a1),(u0,u1,a1-.045,a1)): kut(e0,e1,f0,f1,-g,-g+.03,dict(kapi1='turk',kapi2='alu',kapi3='gri')[tur])
        else:
            kut(u0-.07,u1+.07,a0-.10,a0,-g+.02,.075,'denizlik');w=u1-u0;h=a1-a0
            if tur=='cam1':
                im_('koyu',-g);n_=11
                for k in range(n_):
                    zt=a1-.06-(h-.10)*k/n_;zb=zt-(h-.10)/n_*1.08;y0=.055+.915*k/n_;q([pt(u0+.03,zb,-g+.075),pt(u1-.03,zb,-g+.075),pt(u1-.03,zt,-g+.02),pt(u0+.03,zt,-g+.02)],[bol('cam1',*t) for t in((.03,y0+.080),(.97,y0+.080),(.97,y0+.012),(.03,y0+.012))])
            else: im_(tur,-g+.01)
            ce=[(u0,u0+.035,a0,a1),(u1-.035,u1,a0,a1),(u0,u1,a0,a0+.035),(u0,u1,a1-.04,a1)]+([(u0+w*x-.02,u0+w*x+.02,a0,a1) for x in((.52,) if tur=='cam2' else (.133,.852) if tur=='cam3' else ())])
            for e in ce: kut(*e,-g,-g+.045 if tur!='cam1' else -g+.085,'alu')
Y['denizlik1']=Y['denizlik'];OL['denizlik1']=(1.4,.18);x,y,w,h=Y['siva'];Y['siva1']=(x+40,y+40,200,200);OL['siva1']=(.56,.56);AY['siva1']=(1,1)
x,y,w,h=Y['kapi1'];Y['turk']=(x+2,y+80,14,400);x,y,w,h=Y['kapi3'];Y['gri']=(x+2,y+80,8,400)
def fener(c,s=1):                                                    # duvar feneri, dışa -y
    x,y,z=c;bo((x,y,z),(x,y-.02,z),.05,'koyu',12);bo((x,y-.02,z),(x,y-.14,z-.02),.014,'koyu',6);bo((x,y-.14,z-.02),(x,y-.14,z+.05),.022,'koyu',8,.040);bo((x,y-.14,z+.05),(x,y-.14,z+.20),.048,'kehribar',6,.072);bo((x,y-.14,z+.20),(x,y-.14,z+.26),.092,'koyu',6,.03);bo((x,y-.14,z+.26),(x,y-.14,z+.31),.010,'koyu',6,.003)
def lamba(c): x,y,z=c;bo((x,y,z),(x,y-.03,z),.055,'pirinc',12);bo((x,y-.03,z),(x,y-.10,z),.022,'pirinc',8);bo((x,y-.10,z+.035),(x,y-.10,z-.02),.048,'pirinc',12);bo((x,y-.10,z-.02),(x,y-.10,z-.13),.036,'beyaz',10,.032)
def oluk(x0,x1,y,z,s=-1):                                            # yağmur oluğu, içinde kuru iğne; ucunda iniş borusu
    n=8;P=[(s*(.075-.075*math.cos(a)) if 0 else s*(.085+.085*math.cos(math.pi-a)),-.085*math.sin(a)) for a in np.linspace(0,math.pi,n)];kk=max(1,round((x1-x0)/2.2))
    for i in range(kk):
        a,b_=x0+(x1-x0)*i/kk,x0+(x1-x0)*(i+1)/kk
        for j in range(n-1):
            p=[(a,y+P[j][0],z+P[j][1]),(b_,y+P[j][0],z+P[j][1]),(b_,y+P[j+1][0],z+P[j+1][1]),(a,y+P[j+1][0],z+P[j+1][1])];t=[bol('oluk',*v) for v in((0,j/(n-1)),(1,j/(n-1)),(1,(j+1)/(n-1)),(0,(j+1)/(n-1)))];q(p if s>0 else p[::-1],t if s>0 else t[::-1]);q(p[::-1] if s>0 else p,t[::-1] if s>0 else t)
        q([(a,y+s*.02,z-.030),(b_,y+s*.02,z-.030),(b_,y+s*.15,z-.030),(a,y+s*.15,z-.030)][::(1 if s>0 else -1)],[bol('igne',*v) for v in((0,0),(1,0),(1,1),(0,1))][::(1 if s>0 else -1)]);kaplakutu(((a+b_)/2,y+s*.172,z),(b_-a,.014,.02),'oluk')
def catı(x0,x1,y0,y1,z0,zr,ic=('kapl',.35)):
    m=(y0+y1)/2;k=.05
    kapla([(x0,y0,z0),(x1,y0,z0),(x1,m,zr),(x0,m,zr)],'kiremit',o=(0,y0,z0));kapla([(x1,y1,z0),(x0,y1,z0),(x0,m,zr),(x1,m,zr)],'kiremit',o=(0,y1,z0))
    q([(x0,y0,z0-k),(x1,y0,z0-k),(x1,y0,z0),(x0,y0,z0)],[bol('koyu',.5,.5)]*4);q([(x1,y1,z0-k),(x0,y1,z0-k),(x0,y1,z0),(x1,y1,z0)],[bol('koyu',.5,.5)]*4)
    n=round((x1-x0)/.30)                                               # mahya: üst üste binen kapaklar
    for i in range(n):
        a,b_=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;e=(zr-z0)/(m-y0);w=.15
        for s in(-1,1): p=[(a,m+s*w,zr-w*e+.022),(b_+.02,m+s*w,zr-w*e+.012),(b_+.02,m,zr+.022),(a,m,zr+.034)];q(p if s<0 else p[::-1],[bol('kiremit',*t) for t in((.02+.1*(i%7),.24),(.10+.1*(i%7),.24),(.10+.1*(i%7),.175),(.02+.1*(i%7),.175))][::1 if s<0 else -1])
    for y,s in((y0,-1),(y1,1)):                                        # saçak alnı ve altı
        p=[(x0,y,z0-.05-.17),(x1,y,z0-.05-.17),(x1,y,z0-.05),(x0,y,z0-.05)];kapla(p if s<0 else [p[1],p[0],p[3],p[2]],'alin',o=(0,0,z0-.22))
    q([(x0,y1,z0-.22),(x1,y1,z0-.22),(x1,y0,z0-.22),(x0,y0,z0-.22)],[bol('beyaz',.2,.5),bol('beyaz',.8,.5),bol('beyaz',.8,.6),bol('beyaz',.2,.6)])
    for x,s in((x0,-1),(x1,1)):                                        # kalkan: rüzgâr tahtası, içerde ahşap kaplama, menfez
        for a,b_ in(((y0,z0),(m,zr)),((y1,z0),(m,zr))):
            p=[(x,a[0],a[1]-.20),(x,b_[0],b_[1]-.20),(x,b_[0],b_[1]-.02),(x,a[0],a[1]-.02)];n_=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]));p=p if n_[0]*s>0 else [p[1],p[0],p[3],p[2]];q(p,[bol('alin',*t) for t in((0,1),(1,1),(1,0),(0,0))])
            r=[(x-s*.03,a[0],a[1]-.20),(x-s*.03,b_[0],b_[1]-.20),(x,b_[0],b_[1]-.20),(x,a[0],a[1]-.20)];q(r,[bol('beyaz',.5,.5)]*4);q(r[::-1],[bol('beyaz',.5,.5)]*4)
        g=x-s*ic[1];P=[(g,y0+.45,z0-.2),(g,y1-.45,z0-.2),(g,m,zr-.10)];kapla(P if s>0 else [P[1],P[0],P[2]],ic[0]);ku((g+s*.015,m,z0+(zr-z0)*.52),(.03,.62,.42),'kapi3v')
x,y,w,h=Y['kapi3'];Y['kapi3v']=(x+int(w*.18),y+int(h*.635),int(w*.63),int(h*.255))
def baca(x,y,z,h=.62): bo((x,y,z-.10),(x,y,z+.16),.17,'pas',16,.085);bo((x,y,z+.14),(x,y,z+h),.062,'galv',14);bo((x,y,z+.16),(x,y,z+.18),.10,'galv',14);bo((x,y,z+h),(x,y,z+h+.02),.115,'galv',16);bo((x,y,z+h+.02),(x,y,z+h+.09),.080,'koyu',14);bo((x,y,z+h+.09),(x,y,z+h+.13),.120,'galv',16,.06)
def sayac(x,y0,n,z=1.1,ust=2.3):                                       # x yüzünde (n: +1/-1) sayaç kutusu ve borular
    q([(x+n*.13,y0-.17*n,z),(x+n*.13,y0+.17*n,z),(x+n*.13,y0+.17*n,z+.48),(x+n*.13,y0-.17*n,z+.48)],[bol('sayac',*t) for t in((0,1),(1,1),(1,0),(0,0))]);ku((x+n*.063,y0,z+.24),(.125,.34,.48),'galv');bo((x+n*.05,y0,z+.48),(x+n*.05,y0,ust),.030,'galv',10);bo((x+n*.05,y0+.26*n,z+.10),(x+n*.05,y0+.26*n,ust),.017,'galv',8);bo((x+n*.05,y0+.06,-.1),(x+n*.05,y0+.06,z),.020,'galv',8);ku((x+n*.05,y0+.26*n,z+.14),(.08,.07,.15),'galv');[ku((x+n*.05,y0,h),(.09,.10,.03),'pas') for h in(z+.75,.5)]
def klima(x,y,z,n=(0,-1)): kaplakutu((x+n[0]*.16,y+n[1]*.16,z),(.62 if n[1] else .34,.34 if n[1] else .62,.40),'klima1');[ku((x+n[0]*.335,y+n[1]*.335,z-.15+i*.05),(.54 if n[1] else .012,.012 if n[1] else .54,.014),'koyu') for i in range(7)]
Y['klima1']=Y['klima'];OL['klima1']=(.7,.7)
def tasyol(x0,x1,y0,y1,nx,ny,z=.045):                                  # plakalar: arası 2 cm açık, her biri çevrilmiş, biri hafif oynamış
    for i in range(nx):
        for j in range(ny):
            a,b_,c,d_=x0+(x1-x0)*i/nx+.01,x0+(x1-x0)*(i+1)/nx-.01,y0+(y1-y0)*j/ny+.01,y0+(y1-y0)*(j+1)/ny-.01;k=int(rg.integers(4));t=[(0,1),(1,1),(1,0),(0,0)];dz=rg.normal(0,.004,4);P=[(a,c,z+dz[0]),(b_,c,z+dz[1]),(b_,d_,z+dz[2]),(a,d_,z+dz[3])];q(P,[bol('kaldirim',*v) for v in t[k:]+t[:k]])
            for p,r in zip(P,P[1:]+P[:1]): q([(p[0],p[1],p[2]-.06),(r[0],r[1],r[2]-.06),r,p],[bol('temel',*v) for v in((.4,.9),(.5,.9),(.5,.6),(.4,.6))])
def posta(x,y): bo((x,y,0),(x,y,1.05),.05,'kahve',4);ku((x,y,1.18),(.2,.5,.2),'beyaz');bo((x,y-.25,1.27),(x,y+.25,1.27),.1,'beyaz',12);ku((x+.12,y+.1,1.3),(.02,.14,.08),'mavi')
exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
# ------------------------------------------------ dört ev: aynı plan, ayrı boya, kapı ve pencere
def ev(ad,ana,sag_,kapi,sol_p,sag_p,kap):
    H=2.5;yb=[(0,.92,'kapl'),(.92,H,sag_)] if kap else sag_
    duvar((-6,0,0),(1,0),5,0,H,ana,sol_p);duvar((1.1,0,0),(1,0),4.9,0,H,yb,sag_p)
    duvar((-1,1.2,0),(1,0),2.1,.17,H,ana,[(.62,1.58,.17,2.30,kapi)],False);duvar((-1,0,0),(0,1),1.2,0,H,ana,(),False);duvar((1.1,1.2,0),(0,-1),1.2,0,H,ana,(),False)      # giriş girintisi
    duvar((6,0,0),(0,1),8,0,H,sag_,[(1.2,2.1,1.0,2.15,'cam1'),(5.6,6.5,.08,2.16,'kapi3')]);duvar((-6,8,0),(0,-1),8,0,H,ana,[(1.4,2.4,1.1,2.1,'cam2'),(5.2,6.1,1.1,2.15,'cam1')])
    duvar((6,8,0),(-1,0),12,0,H,ana,[(1.2,2.2,1.1,2.1,'cam2'),(4.2,5.15,.08,2.18,'kapi2'),(7.,9.,.75,2.15,'cam3'),(10.2,11.1,1.0,2.15,'cam1')])
    kaplakutu((.05,.3,.085),(2.3,2.0,.17),'kaldirim',yok=(5,));kaplakutu((.05,-.95,.035),(1.7,.60,.11),'kaldirim',yok=(5,));q([(-1.1,-.705,0),(1.2,-.705,0),(1.2,-.705,.172),(-1.1,-.705,.172)],[bol('basamak',*t) for t in((0,1),(1,1),(1,0),(0,0))])
    bo((-.75,-.05,.17),(-.75,-.05,2.3),.045,'beyaz',4);(fener if kapi=='kapi1' else lamba)((-.62,1.2,1.75));sayac(-6,3.6,-1,1.15,2.3);klima(-1.75,0,1.25) if any(d[4]=='cam3' for d in sol_p) else klima(2.,0,.62)
    bo((5.7,-.02,.55),(5.7,-.09,.55),.02,'pirinc',8);bo((5.7,-.09,.57),(5.7,-.09,.49),.022,'pirinc',8)                                   # bahçe musluğu
    catı(-6.5,6.4,-.7,8.6,2.5,4.3);catı(6.2,11.6,.6,7.6,2.32,3.60);oluk(-6.5,6.1,-.7,2.47);oluk(-6.5,6.3,8.6,2.47,1);[boru([(x,-.62,2.40),(x,-.12,2.15),(x,-.07,.18),(x+.02,-.32,.08)],.035,'galv',8) for x in(-5.88,)];baca(-2.9,2.0,3.60);baca(2.6,5.9,3.62,.42)
    duvar((6,5.,0),(1,0),5.2,0,2.12,ana,[(1.9,2.8,.06,2.06,'kapi3')]);duvar((11.2,5,0),(0,1),2.3,0,2.12,sag_);duvar((11.2,7.3,0),(-1,0),5.2,0,2.12,ana);[bo((11.1,y,0),(11.1,y,2.12),.05,'beyaz',4) for y in(.9,3.)];bo((8.6,.9,2.05),(11.1,.9,2.05),.055,'beyaz',4)
    tasyol(6.1,11.35,-6.5,5.,3,7);tasyol(-.75,.65,-6.5,-1.3,1,4);posta(5.2,-6.);bit('SM_DV_'+ad)
P3=[(.9,3.1,.72,2.12,'cam3')];J=lambda *u:[(a,a+.95,.95,2.12,'cam1') for a in u];S2=lambda *u:[(a,a+1.05,1.05,2.10,'cam2') for a in u]
ev('EvA','nane','krem','kapi1',P3,J(.7)+S2(3.),False);ev('EvB','krem','siva','kapi2',J(.7,3.2),P3,False);ev('EvC','siva','nane','kapi1',S2(.6)+J(3.),[(1.3,3.5,.95,2.12,'cam3')],True);ev('EvD','nane','krem','kapi2',P3,S2(.6)+J(3.1),True)
# ------------------------------------------------ lojman 14-B: 25 x 10 m, iki kat, önde galeri; ölçü ve merdiven eskisiyle aynı
W,De,H,G0=12.5,10.,6.5,3.25;L=2*W-1.2;bir=[]
for k in range(5): u=.55+k*4.72;bir+=[(u,u+.92,'k'),(u+1.45,u+2.6,'s'),(u+3.05,u+3.95,'j')]
for z,ad in((0,'nane'),(G0,'krem')):
    d_=[(a,b_,z+(.10 if t=='k' else .95),z+(2.20 if t=='k' else 2.15),dict(k='kapi3' if z==0 else 'kapi2',s='cam2',j='cam1')[t]) for a,b_,t in bir];o=(-W,0,0)
    duvar(o,(1,0),L,z,z+G0,ad,d_,z==0);duvar((W,De,0),(-1,0),2*W,z,z+G0,ad,[(1.+k*3.,2.05+k*3.,z+1.05,z+2.1,'cam2' if k%2 else 'cam1') for k in range(8)],z==0)
    duvar((-W,De,0),(0,-1),De,z,z+G0,ad,(),z==0);duvar((W-1.2,0,0),(0,1),De,z,z+G0,ad,(),z==0);[lamba((-W+a-.22,0,z+1.9)) for a,b_,t in bir if t=='k'];[klima(-W+a+.57,0,z+.62) for i,(a,b_,t) in enumerate(bir) if t=='s' and (i//3+int(z))%2==0]
q([(-W-.02,7.4,3.9),(-W-.02,3.4,3.9),(-W-.02,3.4,5.3),(-W-.02,7.4,5.3)],[bol('yazi',*t) for t in((0,1),(1,1),(1,0),(0,0))])
kaplakutu((0,4.2,H+.12),(2*W+.6,De+2.4,.34),'kalip',yok=(4,));q([(-W-.3,-2.,H+.29),(W+.3,-2.,H+.29),(W+.3,10.4,H+.29),(-W-.3,10.4,H+.29)],[bol('kaldirim',*t) for t in((.1,.9),(.9,.9),(.9,.1),(.1,.1))]);kaplakutu((W-.45,-.4,H/2),(.9,1.6,H),'kalip',yok=(5,));kaplakutu((-W-1.9,1.,H/2),(.7,2.0,H),'kalip',yok=(5,));kaplakutu((-1.0,-.75,G0-.05),(2*W-1.5,1.5,.16),'kalip')
for x in np.linspace(-W,W-1.4,14): bo((x,-1.45,G0),(x,-1.45,G0+1.05),.022,'galv',6)
[bo((-W,-1.45,G0+z),(W-1.4,-1.45,G0+z),.022,'galv',6) for z in(.55,1.05)];[bo((x,-1.35,0),(x,-1.35,G0-.1),.07,'beyaz',4) for x in(-W+.2,-6.,-.5,5.)]
for x in np.arange(-W+.2,W-1.5,.18): bo((x,-1.45,G0+.06),(x,-1.45,G0+1.03),.007,'galv',4)
for i in range(17): t=i/17;ku((-W-.75,-4.3+4.3*t,.15+(G0-.15)*t),(1.2,.28,.05),'galv')
for x in(-W-1.38,-W-.12): bo((x,-4.4,.1),(x,.1,G0),.07,'galv',4);bo((x,-4.4,1.1),(x,.1,G0+1.),.022,'galv',6);[bo((x,-4.4+4.5*t,.1+(G0-.1)*t),(x,-4.4+4.5*t,1.1+(G0-.1)*t),.02,'galv',5) for t in(0,.25,.5,.75,1)]
kaplakutu((-W-.8,1.0,G0-.05),(1.6,2.0,.14),'kalip');tasyol(-W-2.5,W+.5,-5.3,0.,15,3,.08);sayac(-W,1.6,-1,1.2,3.0)
for x,y in((-5,4),(4,5)): kaplakutu((x,y,H+.85),(2.2,1.4,1.2),'klima1');[ku((x,y-.71,H+.45+i*.1),(1.9,.02,.03),'koyu') for i in range(8)];ku((x+1.7,y,H+.7),(1.,.7,.8),'galv')
bit('SM_DV_Blok')
