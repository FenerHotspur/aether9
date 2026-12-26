# Üssün servis otobüsü (sahibin otobüs paketi ve iç mekân paketi 2, resim 07) -> Paket/Dis/SM_DV_{Otobus,Kabin3,Direksiyon3,Vites3,Durak}.fbx + T_DV_Otobus.png.  python3 Tools/a9_dv_otobus.py
# Eksen: +X ön, +Y aracın solu, metre, ön dingil x=0, arka dingil -5,2; boy 9,6, en 2,44, yükseklik 2,95. Yolcu kapısı sağda, ön dingilin önünde. Gövde kendi tasarımımız: gerçek marka ve NASA işareti yok.
# Kabin3 içeriden görünen bütün otobüstür: şoför yeri, on altı koltuk sırası, tutamaklar, arka sıra. Göstergeler oyundaki gerçek değeri gösterir.
import bpy,bmesh,math,glob,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
kb=open('/home/claude/aether9/Tools/a9_dv_kabin.py',encoding='utf-8').read();exec(kb[kb.index("def yaz("):kb.index("yaz(r,780")])
A=np.zeros((2048,2048,4),'uint8');A[:]=(120,124,126,200);Y={};exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);rg=np.random.default_rng(9)
gur=lambda h,w,s,g:(lambda a:a/a.std()*g)(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s))[...,None]
KREM,ALU,KIR,MAV=(226,222,206),(168,172,172),(172,40,32),(28,72,130)
# ================ dış yüz: yan, ön ve arka görünüş 200 piksel/metre çizilir, sonra yıpratılır
XF,XB,ZA,ZU=1.72,-7.25,.30,2.60;Q=3;PX=200
def yan(sag):
    w,h=int((XF-XB)*PX),int((ZU-ZA)*PX);I=Image.new('RGB',(w*Q,h*Q),KREM);G=Image.new('L',(w*Q,h*Q),110);d=ImageDraw.Draw(I);g=ImageDraw.Draw(G)
    X=lambda x:((XF-x) if not sag else (x-XB))*PX*Q;Z=lambda z:(ZU-z)*PX*Q
    def dk(x0,z0,x1,z1,c,p=None,r=0): b=[min(X(x0),X(x1)),Z(z1),max(X(x0),X(x1)),Z(z0)];(d.rounded_rectangle(b,r*PX*Q,fill=c) if r else d.rectangle(b,fill=c));p is not None and(g.rounded_rectangle(b,r*PX*Q,fill=p) if r else g.rectangle(b,fill=p))
    dk(XF,ZA,XB,1.02,ALU,60)
    for z in np.arange(.36,1.02,.055): dk(XF,z,XB,z+.012,(112,116,117));dk(XF,z+.014,XB,z+.022,(212,214,213))
    dk(XF,1.02,XB,1.13,MAV);dk(XF,1.17,XB,1.215,KIR)
    for x in np.arange(XB+.1,XF,.62): [d.ellipse([X(x)-2*Q,Z(z)-2*Q,X(x)+2*Q,Z(z)+2*Q],fill=(186,184,172)) for z in np.arange(1.26,2.6,.09)]
    def cam(x0,x1,z0=1.42,z1=2.16,bol_=True):
        dk(x0+.03,z0-.03,x1-.03,z1+.03,(150,154,154),40,.10);dk(x0+.06,z0,x1-.06,z1,(26,34,36),12,.08);c=(x0+x1)/2
        for u in range(3): dk(x0+.10+u*.3,z0+.02,x0+.34+u*.3,z0+.24,(34,50,58) if u%2 else (28,56,50))
        d.polygon([(X(x0+.25),Z(z1-.02)),(X(x0+.45),Z(z1-.02)),(X(x0+.25),Z(z0+.02)),(X(x0+.08),Z(z0+.02))],fill=(44,54,58));bol_ and dk(c-.012,z0,c+.012,z1,(150,154,154),40)
    kp=[] if not sag else [(.72,1.56),(-3.9,-3.05)]
    for x1 in np.arange(XF-1.40,XB+.6,-1.12):
        x0=x1-1.08
        if any(a<x1 and x0<b for a,b in kp): continue
        cam(x0,x1)
    if not sag: cam(.42,1.62,1.36,2.22)
    for a,b in kp:                                                         # katlanan kapı
        dk(a-.05,.40,b+.05,2.32,(60,66,68),90);[(dk(u,.46,v,2.26,(196,196,184),100),dk(u+.06,.62,v-.06,1.24,(28,36,38),12,.05),dk(u+.06,1.34,v-.06,2.16,(28,36,38),12,.05)) for u,v in((a,(a+b)/2-.01),((a+b)/2+.01,b))]
    for x in np.arange(XF-1.5,XB+.7,-1.12): dk(x-1.0,2.30,x-.06,2.44,(30,40,46),14,.03)
    f=F_(.19*PX*Q);d.text((X(-1.75),Z(1.30)),'CAPE HALCYON',font=f,fill=(34,48,76),anchor='mm');d.text((X(-5.2),Z(1.30)),'CREW SHUTTLE  9',font=F_(.14*PX*Q),fill=(34,48,76),anchor='mm')
    for xa in(0,-5.2):                                                     # çamurluk ağzı
        d.ellipse([X(xa)-.60*PX*Q,Z(.50)-.60*PX*Q,X(xa)+.60*PX*Q,Z(.50)+.60*PX*Q],fill=(196,198,196));d.ellipse([X(xa)-.56*PX*Q,Z(.50)-.56*PX*Q,X(xa)+.56*PX*Q,Z(.50)+.56*PX*Q],fill=(14,14,15));g.ellipse([X(xa)-.56*PX*Q,Z(.50)-.56*PX*Q,X(xa)+.56*PX*Q,Z(.50)+.56*PX*Q],fill=240)
    dk(-3.0 if not sag else -2.9,.52,-2.3 if not sag else -2.2,.94,(150,154,154));dk(-6.9,.50,-6.1,.96,(84,88,90));[dk(-6.86,z,-6.14,z+.02,(40,42,44)) for z in np.arange(.54,.95,.05)]
    for x in(XF-.1,-3.4,XB+.12): dk(x-.05,1.05,x+.05,1.10,(220,120,30) if x>-7 else (170,20,16),20)
    return np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f'),np.asarray(G.resize((w,h),Image.LANCZOS)).astype('f')
def yas(t,p,alt=.9):                                                       # yağmur izi, toz, çizik
    h,w=t.shape[:2];y=np.mgrid[:h,:w][0]/h;iz=np.clip(cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=2,sigmaY=60)*24-1.2,0,1.6);toz=np.clip((y-.62)/.38,0,1)**1.6*(1+.5*gur(h,w,30,1.)[...,0]);t=t*(1+gur(h,w,1,.012)+gur(h,w,26,.022));t=t*(1-.10*iz)[...,None];k=np.clip(toz*.42*alt,0,.6)[...,None];return t*(1-k)+np.float32((112,136,150))*k,np.clip(p+150*k[...,0],0,255)
def koyp(ad,t,p,x,y): koy(ad,t,x,y);h,w=t.shape[:2];A[y:y+h,x:x+w,3]=p if np.isscalar(p) else p.astype('uint8')
for i,s in enumerate((0,1)): t,p=yan(s);t,p=yas(t,p);koyp('yan%d'%s,t,p,0,i*464)
ZT=2.95;W2=1.22
def ucyuz(arka):
    w,h=int(2*W2*PX),int((ZT-ZA)*PX);I=Image.new('RGB',(w*Q,h*Q),KREM);G=Image.new('L',(w*Q,h*Q),110);d=ImageDraw.Draw(I);g=ImageDraw.Draw(G);X=lambda y:(W2-y if arka else y+W2)*PX*Q;Z=lambda z:(ZT-z)*PX*Q      # öne bakana göre: +Y solda... aynası arkada
    def dk(a,z0,b,z1,c,p=None,r=0): B=[min(X(a),X(b)),Z(z1),max(X(a),X(b)),Z(z0)];(d.rounded_rectangle(B,r*PX*Q,fill=c) if r else d.rectangle(B,fill=c));p is not None and(g.rounded_rectangle(B,r*PX*Q,fill=p) if r else g.rectangle(B,fill=p))
    dk(-W2,ZA,W2,1.02,ALU,70);dk(-W2,1.02,W2,1.13,MAV);dk(-W2,1.17,W2,1.215,KIR);da=lambda y,z,r,c,p=30:(d.ellipse([X(y)-r*PX*Q,Z(z)-r*PX*Q,X(y)+r*PX*Q,Z(z)+r*PX*Q],fill=c),g.ellipse([X(y)-r*PX*Q,Z(z)-r*PX*Q,X(y)+r*PX*Q,Z(z)+r*PX*Q],fill=p))
    if not arka:
        dk(-1.10,1.36,1.10,2.36,(58,62,63),120,.12);[dk(s*.02,1.41,s*1.05,2.31,(30,40,43),10,.09) for s in(-1,1)];[d.line([(X(s*.12),Z(1.38)),(X(s*.72),Z(1.95))],fill=(16,16,17),width=5*Q) for s in(-1,1)];d.polygon([(X(.85),Z(2.29)),(X(.62),Z(2.29)),(X(.30),Z(1.44)),(X(.52),Z(1.44))],fill=(48,60,64))
        dk(-.74,2.44,.74,2.68,(16,17,18),20,.03);d.text((X(0),Z(2.56)),'PAD 9',font=F_(.21*PX*Q),fill=(240,226,168),anchor='mm')
        for s in(-1,1): dk(s*.62,.70,s*1.06,.94,(206,208,206),30,.10);[(da(s*y,.82,.095,(120,124,124)),da(s*y,.82,.078,(236,236,222),14)) for y in(.735,.945)];da(s*1.13,.82,.05,(226,122,26))
        dk(-.42,.72,.42,.92,(120,124,125),60,.02);[dk(-.40,z,.40,z+.016,(48,50,52)) for z in np.arange(.735,.91,.034)];dk(-.17,.955,.17,1.005,(236,234,220));d.text((X(0),Z(.98)),'CH  0009',font=F_(.048*PX*Q),fill=(30,40,60),anchor='mm')
    else:
        dk(-.72,1.50,.72,2.20,(150,154,154),40,.12);dk(-.68,1.54,.68,2.16,(28,36,38),12,.10);dk(-.80,.48,.80,.98,(120,124,125),80,.03);[dk(-.76,z,.76,z+.02,(40,42,44)) for z in np.arange(.53,.95,.05)];[(da(s*1.02,z,.07,c)) for s in(-1,1) for z,c in((1.32,(170,20,16)),(1.50,(226,122,26)))];d.text((X(0),Z(1.32)),'KEEP BACK. WE BRAKE FOR HERONS.',font=F_(.085*PX*Q),fill=(34,48,76),anchor='mm');dk(-.17,2.40,.17,2.52,(16,17,18));d.text((X(0),Z(2.46)),'9',font=F_(.10*PX*Q),fill=(240,226,168),anchor='mm')
    return np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f'),np.asarray(G.resize((w,h),Image.LANCZOS)).astype('f')
for i in(0,1): t,p=ucyuz(i);t,p=yas(t,p,.7);koyp('uc%d'%i,t,p,i*492,928)
# ================ iç: göstergeler (tankerinkiyle aynı çizim), düğme levhası, zemin, koltuk, tavan
k2=open('/home/claude/aether9/Tools/a9_dv_kabin2.py',encoding='utf-8').read();exec(k2[k2.index("Q=4;W_=680"):k2.index("koy('sol',t,1204,0)")].replace("(206,204,194)","(120,130,132)").replace("mean(2,keepdims=True)>120","mean(2,keepdims=True)>90"));koyp('pan',t,120,984,928)
im=Image.new('RGB',(560*3,220*3),(120,130,132));d=ImageDraw.Draw(im)
for i in range(7):
    x=(50+i*46)*3;y=150*3;d.ellipse([x-24,y-24,x+24,y+24],fill=(168,170,170));d.ellipse([x-14,y-14,x+14,y+14],fill=(40,41,42));d.text((x,y+44),('LIGHT','DOME','SIGN','HEAT','FAN','WIPE','HORN')[i],font=F_(30),fill=(226,226,214),anchor='mm')
d.rectangle([40*3,24*3,330*3,104*3],fill=(26,27,28));d.text((185*3,46*3),'CAPE HALCYON  TRANSPORT',font=F_(66),fill=(226,226,214),anchor='mm');d.text((185*3,80*3),'BUS 9   DO NOT EXCEED 45 MPH',font=F_(54),fill=(236,190,90),anchor='mm')
for i,c in enumerate(((190,40,30),(214,150,40),(60,140,80))): x=(390+i*50)*3;d.ellipse([x-42,120-42+60,x+42,120+42+60],fill=(168,170,170));d.ellipse([x-30,150,x+30,210],fill=c)
t=np.asarray(im.resize((560,220),Image.LANCZOS))[:,:,::-1].astype('f');koyp('dug',t*(1+gur(220,560,1.1,.02)+gur(220,560,18,.05)),120,984,1152)
ol=np.zeros((300,300,3),'f');ol[:]=(46,45,44);ol[(np.mgrid[:300,:300][1]%10)<4]=(24,24,24);kk=np.clip(gur(300,300,14,1.)-.7,0,1);ol=ol*(1-kk*.4)+np.float32((92,112,126))*kk*.4;koyp('mat',ol*(1+gur(300,300,1,.06)),190,1672,928)
def deri(c): t=np.float32(c[::-1])*(1+gur(150,300,30,.07)+gur(150,300,1.2,.03));x=np.mgrid[:150,:300][1];t=t*(1-.30*np.exp(-(((x%50)-25)/1.6)**2))[...,None];k=np.clip(cv2.GaussianBlur(rg.normal(0,1,(150,300)).astype('f'),(0,0),sigmaX=5,sigmaY=1)*4-1.9,0,.5)[...,None];return t*(1-k)+np.float32((150,160,166))*k
koyp('kmavi',deri((44,92,132)),90,1548,1232);koyp('kyesil',deri((38,118,98)),90,1548,1386);koyp('ksiyah',deri((34,33,33)),90,984,1376)
tv=np.float32(KREM[::-1])*np.float32((.90,.93,.95))*(1+gur(200,556,34,.05)+gur(200,556,1,.012));tv[:,::92]*=.72;tv[:,1::92]*=.86;[cv2.circle(tv,(x,y),2,(150,160,164),-1) for x in range(8,556,92) for y in range(10,200,22)];koyp('tav',tv,110,984,1530)
yn=np.float32(KREM[::-1])*np.float32((.84,.90,.93))*(1+gur(150,556,20,.06)+gur(150,556,1,.02));yn[-26:]*=.45;yn[-28:-26]*=1.7;koyp('ic',yn,130,984,1734)
for i,(ad,c,p) in enumerate((('krem',KREM,110),('alu',ALU,70),('krom',(186,190,190),24),('siyah',(26,26,27),110),('lastik',(34,34,34),220),('kayis',(104,60,34),150),('gri',(104,116,118),120),('kirmizi',(170,34,26),60),('turuncu',(222,124,30),40),('bej',(196,180,146),160),('isik',(255,246,220),20),('koyu',(56,60,62),130))): koyp(ad,np.float32(c[::-1])*(1+gur(90,90,14,.05)+gur(90,90,1,.02)),p,4+94*(i%10),1480+94*(i//10))
def lev(ad,x,y,w,h,zem_,L,p=140):
    im=Image.new('RGB',(w*3,h*3),zem_);d=ImageDraw.Draw(im);[d.text((w*1.5,py*h*3),s,font=F_(k*3),fill=c,anchor='mm') for s,py,k,c in L];koyp(ad,np.asarray(im.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(h,w,9,.04)),p,x,y)
lev('kart1',4,1672,300,100,(236,214,160),(('ROUTE 1   HANGAR B  -  PAD 9',.30,20,(40,44,60)),('Next stop: probably the Moon',.70,17,(150,40,30))))
lev('kart2',310,1672,300,100,(214,226,222),(('PLEASE REMAIN SEATED',.30,21,(30,70,60)),('until the driver remembers the brakes',.70,15,(40,44,60))))
lev('kutu',616,1672,150,100,(232,228,212),(('EXACT CHANGE ONLY',.28,14,(160,34,26)),('There is no fare.',.56,14,(40,44,60)),('We just like change.',.80,12,(40,44,60))))
lev('cizel',772,1672,200,260,(240,236,222),(('PAD SHUTTLE',.08,22,(30,40,60)),('0600  Hangar B',.22,14,(60,60,64)),('0615  Admin',.31,14,(60,60,64)),('0630  Pad 9',.40,14,(60,60,64)),('0645  Lake (if warm)',.49,14,(60,60,64)),('0700  Hangar B',.58,14,(60,60,64)),('0715  Coffee',.67,14,(150,40,30)),('0730  Still coffee',.76,14,(150,40,30)),('Frank drives Tue',.91,14,(50,60,140))))
lev('durak',4,1776,240,260,(238,236,226),(('BUS',.20,64,(28,72,130)),('STOP',.45,64,(28,72,130)),('CAPE HALCYON',.68,22,(40,44,60)),('Every 15 minutes, give or take 40',.84,13,(150,40,30))))
cv2.imwrite(K+'T_DV_Otobus.png',A)
# ================ geometri
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Otobus'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
UV4=((0,1),(1,1),(1,0),(0,0));PR=[(.30,1.20),(1.02,1.22),(1.40,1.22),(2.20,1.15),(2.42,1.09),(2.60,1.00)];TP=[(1.00,2.60),(.84,2.76),(.62,2.86),(.34,2.93),(0,2.95)];hw=lambda z:float(np.interp(z,[p[0] for p in PR],[p[1] for p in PR]));cz=lambda y:float(np.interp(-abs(y),[-p[0] for p in TP],[p[1] for p in TP]))
XS=list(np.linspace(XF,XB,10))
for s in(1,-1):
    ad='yan0' if s>0 else 'yan1'
    for x0,x1 in zip(XS,XS[1:]):
        for (z0,h0),(z1,h1) in zip(PR,PR[1:]):
            u=lambda x:(XF-x)/(XF-XB) if s>0 else (x-XB)/(XF-XB);v=lambda z:(ZU-z)/(ZU-ZA);P=[(x1,s*h0,z0),(x0,s*h0,z0),(x0,s*h1,z1),(x1,s*h1,z1)];T=[bol(ad,u(p[0]),v(p[2]),1) for p in P];q(P[::-1 if s>0 else 1],T[::-1 if s>0 else 1])
        for (a0,z0),(a1,z1) in zip(TP,TP[1:]): P=[(x1,s*a0,z0),(x0,s*a0,z0),(x0,s*a1,z1),(x1,s*a1,z1)];q(P[::-1 if s>0 else 1],[bol('krem',*v_) for v_ in UV4])
KL=[-W2,-1.0,-.55,0,.55,1.0,W2]
for ar,X0,sg in((0,XF,1),(1,XB,-1)):                                       # ön ve arka yüz: köşeleri yuvarlak, camı yatık
    der=lambda c:.36*(1-(abs(c)/W2)**3.2)*(1. if not ar else .55);yat=lambda z:float(np.interp(z,(.3,1.35,2.36,2.70),(0,0,.17,.24)))*(1. if not ar else .5)
    ZL=[.30,1.02,1.36,1.85,2.36,2.70];gr=[[(X0+sg*max(der(c)-yat(z)*(der(c)/.36 if der(c)<.36 else 1),0),c/W2*hw(min(z,2.6)),z if z<2.6 else 2.6+(cz(c/W2)-2.6)*.55) for c in KL] for z in ZL]+[[(X0,c/W2,cz(c/W2)) for c in KL]]
    for i in range(len(gr)-1):
        for j in range(len(KL)-1):
            P=[gr[i][j],gr[i][j+1],gr[i+1][j+1],gr[i+1][j]];uv=[bol('uc%d'%ar,((W2-c)/(2*W2) if ar else (c+W2)/(2*W2)),(ZT-(ZL[k] if k<len(ZL) else 2.95))/(ZT-ZA)) for c,k in((KL[j],i),(KL[j+1],i),(KL[j+1],i+1),(KL[j],i+1))];q(P[::sg],uv[::sg])
    x=X0+sg*(.40 if not ar else .23);bo((x,-.98,.40),(x,.98,.40),.085,'krom',10);[bo((x,s*.98,.40),(X0+sg*.02,s*1.21,.40),.085,'krom',10) for s in(1,-1)]
q([(XF,-1.2,.32),(XF,1.2,.32),(XB,1.2,.32),(XB,-1.2,.32)],[bol('siyah',.5,.5)]*4)
for xa in(0,-5.2):
    for s in(1,-1):
        yy=s*(1.225);t=np.array((0,s,0));c=np.array((xa,yy,.50));bo(c-t*.27,c-t*.015,.50,'lastik',26);bo(c-t*.015,c,.46,'lastik',26,.44);bo(c-t*.01,c+t*.008,.30,'krem',22,.28);bo(c+t*.008,c+t*.05,.13,'alu',14,.10);[bo(c+t*.008+np.array((.20*math.cos(a),0,.20*math.sin(a))),c+t*.03+np.array((.20*math.cos(a),0,.20*math.sin(a))),.018,'krom',6) for a in np.arange(0,6.2,.785)]
for s in(1,-1): boru([(1.70,s*1.15,2.32),(1.96,s*1.42,2.30),(1.96,s*1.42,1.62),(1.78,s*1.20,1.40)],.012,'krom',6);ku((1.95,s*1.44,1.96),(.06,.17,.42),'krom')
[ku((XF-.10,y,cz(y)+.03),(.10,.12,.06),'turuncu') for y in(-.28,0,.28)];ku((XB+.7,0,2.99),(1.1,1.3,.12),'krem');bo((XB+.3,-.9,.42),(XB-.12,-.9,.38),.05,'koyu',10)
bit('SM_DV_Otobus')
# ================ içi
ZF=.86;ih=lambda z:hw(z)-.055
for x0,x1 in zip(np.linspace(1.62,-7.1,9),np.linspace(1.62,-7.1,9)[1:]):
    for y0,y1 in((-1.15,-.30),(-.30,.30),(.30,1.15)): q([(x1,y0,ZF),(x0,y0,ZF),(x0,y1,ZF),(x1,y1,ZF)],[bol('mat',*v) for v in((0,0),(1,0),(1,1),(0,1))])
[ku((-2.7,s*.30,ZF+.006),(8.7,.03,.012),'alu') for s in(1,-1)]
KAP=(.72,1.56);BL=[1.62]+list(np.arange(.32,-7.0,-1.12))+[-7.1]
for s in(1,-1):
    sg=1 if s>0 else -1
    def pan(x0,x1,z0,z1,ad,uv=None): P=[(x0,s*ih(z0),z0),(x1,s*ih(z0),z0),(x1,s*ih(z1),z1),(x0,s*ih(z1),z1)];T=[bol(ad,*v) for v in(uv or UV4)];q(P[::-sg],T[::-sg])
    for x0,x1 in zip(BL,BL[1:]):
        kapi=s<0 and x0>1.5
        if not kapi: pan(x0,x1,ZF,1.40,'ic')
        pan(x0,x1,2.18,2.42,'tav',((0,.5),(1,.5),(1,.1),(0,.1)));kir=.05
        if not kapi: ku(((x0+x1)/2,s*ih(1.41),1.41),(x0-x1,.05,.035),'alu');ku(((x0+x1)/2,s*ih(2.17),2.17),(x0-x1,.05,.03),'alu');x0-x1>.9 and ku(((x0+x1)/2,s*ih(1.95),1.95),(x0-x1-.05,.02,.02),'alu')
        for x in(x0,): bo((x,s*ih(1.40),1.40),(x,s*ih(2.20),2.20),.045,'krem',6)
        if not kapi and x0-x1>.9: xm=(x0+x1)/2;bo((xm,s*ih(1.42),1.42),(xm,s*ih(1.95),1.95),.012,'alu',4);bo((xm-.02,s*(ih(1.6)-.01),1.62),(xm-.02,s*(ih(1.6)-.01),1.70),.010,'krom',5)
    for i in range(6):                                                     # kavisli tavan
        a0,a1=i/6,(i+1)/6;ar=lambda t:(s*ih(2.42)*math.cos(t*math.pi/2),2.42+.40*math.sin(t*math.pi/2))
        for k in range(8): x0,x1=1.62-8.72*k/8,1.62-8.72*(k+1)/8;(y0,z0),(y1,z1)=ar(a0),ar(a1);P=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)];T=[bol('tav',u,v) for u,v in((0,a0),(1,a0),(1,a1),(0,a1))];q(P[::-sg],T[::-sg])
    bo((.3,s*.46,2.50),(-6.7,s*.46,2.50),.016,'krom',8);[bo((x,s*.46,2.50),(x,s*.46,2.80),.010,'krom',5) for x in np.arange(0,-6.9,-1.1)]
    for x in np.arange(-.35,-6.6,-.62): boru([(x,s*.46+.045*math.sin(2*math.pi*j/10)*(1 if j<11 else 0),2.36-.115*math.cos(2*math.pi*j/10)) for j in range(11)],.009,'kayis',5);ku((x,s*.46,2.485),(.035,.045,.04),'alu')
    for k,x in enumerate((-.9,-3.1,-5.4)): P=[(x+.42,s*.985,2.46),(x-.42,s*.985,2.46),(x-.42,s*.86,2.63),(x+.42,s*.86,2.63)];ad='kart1' if (k+(s>0))%2 else 'kart2';T=[bol(ad,(u if s>0 else 1-u),v) for u,v in((0,1),(1,1),(1,0),(0,0))];T=T if s<0 else [bol(ad,u,v) for u,v in((0,1),(1,1),(1,0),(0,0))];q(P[::sg],(T if s>0 else [bol(ad,1-u,v) for u,v in((0,1),(1,1),(1,0),(0,0))])[::sg])
    for x in np.arange(-.7,-6.8,-1.5): bo((x,s*.80,2.70),(x,s*.79,2.67),.075,'krom',14);bo((x,s*.79,2.67),(x,s*.785,2.655),.058,'isik',14,.03)
    # koltuklar
    for i,x in enumerate(np.arange(-.40,-6.4,-.80)):
        c=('kmavi','kyesil')[(i+(s<0))%2];y=s*.70;e=math.radians(-9);D=np.array([[math.cos(e),0,math.sin(e)],[0,1,0],[-math.sin(e),0,math.cos(e)]]);ku((x,y,ZF+.42),(.44,.80,.11),c);ku((x,y,ZF+.35),(.42,.76,.04),'koyu');ku((x-.24,y,ZF+.74),(.075,.80,.58),c,D=D);ku((x-.285,y,ZF+.74),(.012,.78,.56),'gri',D=D)
        [boru([(x+o,y-s*.34,ZF+.34),(x+o,y-s*.34,ZF)],.014,'gri',6) for o in(-.18,.18)];tt=np.array((x-.295,y,ZF+1.035));boru([tt+np.array(v) for v in((.03,-.40,-.10),(.0,-.40,0),(0,-.10,0),(0,.0,.028),(0,.10,0),(0,.40,0),(.03,.40,-.10))],.013,'krom',7)
c='kmavi';ku((-6.78,0,ZF+.42),(.52,2.16,.14),c);ku((-7.02,0,ZF+.80),(.10,2.16,.66),c);ku((-6.80,0,ZF+.17),(.46,2.16,.34),'gri')
def ark(P,ad): q(P,[bol(ad,*v) for v in UV4])
ark([(-7.1,1.17,ZF),(-7.1,-1.17,ZF),(-7.1,-1.13,1.62),(-7.1,1.13,1.62)][::-1],'ic');ark([(-7.1,1.09,2.18),(-7.1,-1.09,2.18),(-7.1,-.6,2.80),(-7.1,.6,2.80)][::-1],'krem');[ark([(-7.1,s*1.14,1.62),(-7.1,s*.72,1.62),(-7.1,s*.72,2.18),(-7.1,s*1.09,2.18)][::(-1 if s>0 else 1)],'krem') for s in(1,-1)];boru([(-7.09,-.72,1.62),(-7.09,.72,1.62),(-7.09,.72,2.18),(-7.09,-.72,2.18),(-7.09,-.72,1.62)],.018,'siyah',6)
# ön: gösterge paneli, cam çerçevesi, şoför yeri
yb=.97;yo=yb-.70;ys=yo-.58;xg=lambda z:1.60+.07*(z-1.48)/.24;Z0,Z1=1.48,1.72
q([(xg(Z0),yb,Z0),(xg(Z0),yo,Z0),(xg(Z1),yo,Z1),(xg(Z1),yb,Z1)],[bol('pan',*v) for v in UV4]);q([(xg(Z0),yo,Z0),(xg(Z0),ys,Z0),(xg(Z1),ys,Z1),(xg(Z1),yo,Z1)],[bol('dug',*v) for v in UV4])
for y0,y1 in((1.16,yb),(ys,-1.16)): q([(xg(Z0),y0,Z0),(xg(Z0),y1,Z0),(xg(Z1),y1,Z1),(xg(Z1),y0,Z1)],[bol('gri',*v) for v in UV4])
q([(xg(Z1)-.03,1.16,Z1+.02),(xg(Z1)-.03,-1.16,Z1+.02),(2.02,-1.05,1.60),(2.02,1.05,1.60)],[bol('gri',*v) for v in UV4]);bo((xg(Z1)-.02,1.16,Z1+.008),(xg(Z1)-.02,-1.16,Z1+.008),.022,'siyah',8)
q([(1.56,1.16,ZF),(1.56,-1.16,ZF),(xg(Z0),-1.16,Z0),(xg(Z0),1.16,Z0)],[bol('koyu',*v) for v in UV4])
CM=lambda y,z:(XF+.36*(1-(abs(y)/W2)**3.2)-float(np.interp(z,(1.35,2.36,2.7),(0,.17,.24)))-.05,y,z)
for y in(-1.08,0,1.08): bo(CM(y,1.56),CM(y,2.40),.035 if y else .026,'krem' if y else 'siyah',8)
YL=np.linspace(-1.08,1.08,9);boru([CM(y,1.58) for y in YL],.024,'siyah',6);boru([CM(y,2.38) for y in YL],.03,'siyah',6)
for a,b in zip(YL,YL[1:]): P=[CM(a,2.38),CM(b,2.38),(1.62,b/1.08*.93,cz(b/1.08*.93)-.10),(1.62,a/1.08*.93,cz(a/1.08*.93)-.10)];q(P[::-1] if 0 else P,[bol('krem',*v) for v in UV4])
[boru([(CM(s*.15,1.60)[0]+.02,s*.15,1.60),(CM(s*.7,1.98)[0]+.02,s*.72,1.98)],.008,'siyah',5) for s in(1,-1)];ku((1.72,.58,2.36),(.02,.80,.16),'koyu');ku((1.60,-.10,2.34),(.03,.42,.12),'krom');[bo((xg(Z0)+.0,s,2.2),(xg(Z0),s,2.21),.001,'siyah',4) for s in()]
# yan perde duvarı ve şoför koltuğu
ku((.30,.70,ZF+.45),(.04,.86,.90),'gri');boru([(.30,.28,ZF),(.30,.28,2.62)],.018,'krom',8);boru([(.30,1.10,ZF+1.15),(.30,.28,ZF+1.15)],.016,'krom',8);bo((.95,.62,ZF),(.95,.62,ZF+.36),.07,'koyu',12);[tor_ for tor_ in()];[boru([(.95+.15*math.cos(t),.62+.15*math.sin(t),ZF+.10+.02*t/1.57) for t in np.arange(0,9.5,.52)],.010,'koyu',5)]
ku((.95,.62,ZF+.44),(.48,.50,.13),'ksiyah');e=math.radians(-12);D=np.array([[math.cos(e),0,math.sin(e)],[0,1,0],[-math.sin(e),0,math.cos(e)]]);ku((.68,.62,ZF+.80),(.10,.50,.62),'ksiyah',D=D)
for y,w,h in((.80,.08,.07),(.62,.10,.07),(.42,.06,.20)): ku((1.50,y,ZF+.12),(.03,w,h),'lastik');bo((1.52,y,ZF+.14),(1.55,y,ZF+.3),.008,'krom',5)
bo((1.56,.62,1.30),(1.43,.62,1.55),.032,'siyah',10);bo((1.47,.65,1.50),(1.44,.86,1.53),.007,'krom',5);bo((1.44,.84,1.53),(1.44,.90,1.535),.012,'siyah',6)
bo((1.58,.14,1.42),(1.50,.10,1.50),.010,'krom',6);ku((1.49,.10,1.52),(.03,.03,.09),'kirmizi')      # kapı kolu
ku((1.53,-.30,ZF+.42),(.24,.22,.84),'gri');ku((1.50,-.30,ZF+.90),(.16,.20,.14),'krom');q([(1.405,-.20,ZF+.52),(1.405,-.40,ZF+.52),(1.405,-.40,ZF+.66),(1.405,-.20,ZF+.66)],[bol('kutu',*v) for v in UV4])
xq=1.585;q([(xq,-.36,1.50),(xq,-.56,1.50),(xq+.05,-.56,1.76),(xq+.05,-.36,1.76)],[bol('cizel',*v) for v in UV4]);ku((xq+.045,-.46,1.765),(.02,.10,.03),'krom')
bo((1.56,.05,2.02),(1.50,.05,2.02),.09,'krom',18,.08);bo((1.56,.05,1.74),(1.56,.05,1.95),.012,'krom',6);[boru([(1.49,.05+.085*math.cos(t),2.02+.085*math.sin(t)),(1.485,.05-.085*math.cos(t),2.02-.085*math.sin(t))],.003,'krom',4) for t in np.arange(0,3.1,.4)]      # vantilatör
ku((1.57,-.05,1.40),(.05,.18,.07),'koyu');ku((1.545,-.05,1.40),(.01,.05,.05),'krom');ku((1.55,.10,1.36),(.04,.05,.09),'siyah');boru([(1.55,.10,1.31),(1.52,.07,1.16),(1.53,.0,1.10),(1.55,-.05,1.2),(1.56,-.05,1.36)],.007,'siyah',5)
# yolcu kapısı: iki kanat, camlı; basamaklar, tutunma borusu
a,b=KAP
for u,v in((a,(a+b)/2),((a+b)/2,b)):
    y=-ih(1.2);[ku(((u+v)/2,y,z),(v-u-.02,.035,h),'krem') for z,h in((.92,.16),(1.34,.10),(2.20,.10))];[bo((x,y,.84),(x,-ih(2.2),2.24),.024,'krem',6) for x in(u+.02,v-.02)]
boru([(a+.02,-1.02,ZF+.55),(a+.02,-.90,ZF+1.0),(a+.02,-.90,ZF+1.0)],.015,'krom',7) if 0 else boru([(a-.02,-1.10,ZF+.75),(a-.02,-.52,ZF+.95),(a-.02,-.48,ZF)],.017,'krom',8);boru([(a-.02,-.48,ZF),(a-.02,-.48,2.66)],.017,'krom',8)
q([(b,-.62,ZF+.003),(a,-.62,ZF+.003),(a,-1.16,ZF+.003),(b,-1.16,ZF+.003)],[bol('alu',*v) for v in UV4]);ku(((a+b)/2,-.62,ZF+.004),(b-a,.03,.012),'turuncu')
for s in(1,-1): boru([(1.70,s*1.15,2.32),(1.96,s*1.42,2.30),(1.96,s*1.42,1.62),(1.78,s*1.20,1.40)],.012,'krom',6);ku((1.95,s*1.44,1.96),(.06,.17,.42),'krom')
bit('SM_DV_Kabin3')
n=48;TW=.255;C=lambda t,r=TW,x=0.:(x,r*math.cos(t),r*math.sin(t));boru([C(2*math.pi*j/n) for j in range(n+1)],.0145,'siyah',8);bo((.06,0,0),(-.012,0,0),.062,'siyah',20);bo((-.012,0,0),(-.024,0,0),.052,'koyu',20,.040)
for t in(math.pi/2,math.pi*7/6,math.pi*11/6): bo((.0,.04*math.cos(t),.04*math.sin(t)),C(t,TW-.006),.017,'siyah',7,.011)
bit('SM_DV_Direksiyon3')
for i in range(5): ku((0,0,.01+i*.02),(.20-i*.026,.20-i*.026,.018),'lastik')
bo((0,0,.06),(.10,.05,.52),.010,'krom',8);bo((.10,.05,.52),(.112,.056,.575),.030,'siyah',14,.028);bo((.112,.056,.575),(.113,.056,.580),.020,'krem',14);bit('SM_DV_Vites3')
# ================ durak: saçak, sıra, levha (boyu x, yola bakan yüzü +y)
for x in(-1.4,1.4):
    for y in(-.62,.62): bo((x,y,0),(x,y,2.30),.035,'krem',8)
ku((0,0,2.36),(3.2,1.7,.05),'krem');ku((0,.84,2.33),(3.2,.05,.16),'turuncu');[ku((0,y,2.30),(3.1,.05,.07),'alu') for y in(-.62,.62)];[ku((x,-.62,1.2),(.02,.02,1.6),'alu') for x in(-.7,0,.7)];[ku((0,-.62,z),(2.8,.03,.04),'alu') for z in(.42,1.95)]
[ku((0,-.36+.115*i,.46),(2.1,.10,.03),'kayis') for i in range(4)];[ku((0,-.44,.66+.13*i),(2.1,.03,.10),'kayis') for i in range(2)];[ku((x,-.22,.23),(.06,.40,.44),'gri') for x in(-.8,.8)]
bo((1.95,.55,0),(1.95,.55,2.45),.026,'krom',8);q([(1.72,.58,1.90),(2.18,.58,1.90),(2.18,.58,2.40),(1.72,.58,2.40)][::-1],[bol('durak',*v) for v in((0,0),(1,0),(1,1),(0,1))]);ku((1.95,.565,2.15),(.46,.02,.50),'alu');q([(1.72,.552,1.90),(2.18,.552,1.90),(2.18,.552,2.40),(1.72,.552,2.40)],[bol('durak',*v) for v in UV4]);bo((-1.15,.40,0),(-1.15,.40,.72),.20,'turuncu',16)
# cep: caddenin yanında 14 m'lik beton, bordürü ve sarı çizgisi (yola bakan yüzü +y)
for i in range(7): x0=-7.5+2*i;q([(x0+.01,1.35,.03),(x0+1.99,1.35,.03),(x0+1.99,4.75,.03),(x0+.01,4.75,.03)],[bol('gri',*v) for v in UV4]);ku((x0+1,1.27,.07),(1.98,.16,.14),'alu' if i%2 else 'turuncu');q([(x0+.01,-1.2,.10),(x0+1.99,-1.2,.10),(x0+1.99,1.2,.10),(x0+.01,1.2,.10)],[bol('ic',v[0],.1+.5*v[1]) for v in UV4])
q([(-7.5,-1.2,0),(6.5,-1.2,0),(6.5,-1.2,.10),(-7.5,-1.2,.10)],[bol('gri',*v) for v in UV4]);[q([(x,-1.2,0),(x,1.2,0),(x,1.2,.10),(x,-1.2,.10)][::k],[bol('gri',*v) for v in UV4][::k]) for x,k in((-7.5,-1),(6.5,1))];[q([(x-.05,1.5,.034),(x+.05,1.5,.034),(x+.05,4.6,.034),(x-.05,4.6,.034)],[bol('turuncu',*v) for v in UV4]) for x in(-7.2,6.2)]
bit('SM_DV_Durak');pm=680/.70
print('göstergeler',{k:(round(yb-v[0]/pm,4),round(Z1-(Z1-Z0)*v[1]/220,4),round(xg(Z1-(Z1-Z0)*v[1]/220)-.004,4),round(v[2]/pm/.0702*1.0,3)) for k,v in GO.items()})
