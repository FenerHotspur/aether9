# Minibüsün sürücü yeri (sahibin 25 Aralık iç mekân paketi 01-03) -> Paket/Dis/SM_DV_{Kabin,Direksiyon,Ibre,Vites}.fbx + T_DV_Kabin.png.  python3 Tools/a9_dv_kabin.py
# Eksen: a9_tn_minibus.py ile aynı (+X ön, +Y sol, ön teker x=0). Direksiyon, ibre ve vites kendi merkezinde. Göstergeler yeniden çizildi: resimdeki ibreler donuktu, oyunda gerçek değeri gösterirler.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(S,k,w,h): return cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
S=cv2.imread(G_+'35_gosterge.jpg');I_=cv2.imread(G_+'33_minibus_ic.jpg');Kl=cv2.imread(G_+'34_koltuk.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
# sağ yarı resimden: radyo, çekmeceler, torpido (NASA silinir)
r=ac(S,[(1296,590),(2470,540),(2440,770),(1296,860)],1000,240).astype('f');b=np.median(r[60:180,520:700].reshape(-1,3),0);m=np.zeros((240,1000),'f');m[34:214,640:926]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None];f=b+gur(240,1000,1.2,6)+gur(240,1000,18,60);r=r*(1-m)+f*m
def yaz(t,x,y,s,h,c,Q=4):
    im=Image.new('L',(t.shape[1]*Q,t.shape[0]*Q),0);ImageDraw.Draw(im).text((x*Q,y*Q),s,font=F_(h*Q),fill=255,anchor='mm');a=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f')[...,None]/255*.9;t[:]=t*(1-a)+np.float32(c[::-1])*a
yaz(r,780,96,'CAPE HALCYON',40,(44,58,80));yaz(r,780,146,'UTILITY VEHICLE 12',28,(52,54,56));koy('sag',r,1004,0)
# sol yarı: gösterge tablosu; HIZ mil/saat, 0-80
Q=4;im=Image.new('RGB',(1000*Q,240*Q),(203,201,190));d=ImageDraw.Draw(im);d.rounded_rectangle([20*Q,8*Q,980*Q,176*Q],30*Q,outline=(120,118,110),width=3*Q)
GO=dict(yakit=(120,80,50,'FUEL','E','F'),isi=(262,80,50,'TEMP','C','H'),hiz=(500,92,84,'MPH','',''),yag=(738,80,50,'OIL','L','H'),amp=(880,80,50,'AMPS','D','C'))
for ad,(x,y,R_,s,a,b) in GO.items():
    C=lambda k,c:d.ellipse([(x-R_*k)*Q,(y-R_*k)*Q,(x+R_*k)*Q,(y+R_*k)*Q],fill=c);C(1.06,(70,70,70));C(1.,(206,208,208));C(.93,(96,98,100));C(.9,(20,21,22));n=8 if ad=='hiz' else 4
    for i in range(n*5+1):
        t=math.radians(225-270*i/(n*5)) if ad=='hiz' else math.radians(150-120*i/(n*5));u=i%5==0;k0=.66 if u else .74;d.line([((x+R_*k*math.cos(t))*Q,(y-R_*k*math.sin(t))*Q) for k in(k0,.84)],fill=(226,224,208),width=(2 if u else 1)*Q)
        if ad=='hiz' and u: d.text(((x+R_*.52*math.cos(t))*Q,(y-R_*.52*math.sin(t))*Q),str(i*2),font=F_(15*Q),fill=(230,228,214),anchor='mm')
    d.text((x*Q,(y+R_*(.62 if ad!='hiz' else .40))*Q),s,font=F_((12 if ad!='hiz' else 13)*Q),fill=(226,224,208),anchor='mm')
    if a: d.text(((x-R_*.62)*Q,(y+R_*.02)*Q),a,font=F_(13*Q),fill=(226,224,208),anchor='mm');d.text(((x+R_*.62)*Q,(y+R_*.02)*Q),b,font=F_(13*Q),fill=(226,224,208),anchor='mm')
for x,s in((130,'LIGHTS'),(240,'WIPERS'),(350,'IGNITION'),(640,'CHOKE'),(750,'HEATER'),(860,'DEFROST')): d.rectangle([(x-38)*Q,184*Q,(x+38)*Q,200*Q],fill=(30,30,30));d.text((x*Q,192*Q),s,font=F_(13*Q),fill=(214,212,200),anchor='mm');d.ellipse([(x-15)*Q,204*Q,(x+15)*Q,234*Q],fill=(168,170,170));d.ellipse([(x-10)*Q,209*Q,(x+10)*Q,229*Q],fill=(34,34,35))
t=np.asarray(im.resize((1000,240),Image.LANCZOS))[:,:,::-1].astype('f');t=t+gur(240,1000,1.1,5)+gur(240,1000,20,60)*(t.mean(2,keepdims=True)>120);as_=gur(240,1000,2.2,4.)>2.35;t=np.where(as_&(t.mean(2,keepdims=True)>150),np.float32((58,82,104)),t);koy('sol',t,0,0)
S[448:518,1446:1610]=S[448:518,1282:1446][:,::-1];S=S.copy();p=ac(S,[(1300,415),(2380,440),(2440,560),(1300,570)],1000,130);# göğsün üstü: güneşte solmuş koyu yeşil dolgulu vinil; deri damarı, dikiş, buğu çözücünün ızgarası (resimdeki çatlak her yerde yineleniyordu)
def vinil(w,h,dik=True):
    n=rg.normal(0,1,(h,w)).astype('f');d=cv2.GaussianBlur(n,(0,0),1.1)*2.6+cv2.GaussianBlur(n,(0,0),2.6)*4.;t=np.float32((50,58,54))*(1+.10*d+.10*cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),sigmaX=90,sigmaY=30)*50)[...,None]
    t+=np.float32((16,18,17))*np.linspace(0,1,h)[:,None,None]
    if dik: [cv2.line(t,(x,12),(x+7,12),(92,104,100),2,cv2.LINE_AA) for x in range(4,w,13)];cv2.line(t,(0,17),(w,17),(26,30,28),2,cv2.LINE_AA)
    return t
koy('ped',vinil(1000,130),0,244);t=vinil(1000,60,False)
for x0 in(110,380,650):
    for x in range(x0,x0+230,11): cv2.line(t,(x,14),(x+3,46),(12,13,13),5,cv2.LINE_AA);cv2.line(t,(x+5,14),(x+8,46),(84,94,90),1,cv2.LINE_AA)
koy('pedu',t,0,378);koy('kapi',ac(S,[(2330,810),(2530,700),(2560,1200),(2340,1190)],300,420),1004,244);koy('mat',ac(S,[(1770,1020),(2090,1010),(2130,1200),(1800,1240)],400,300),1308,244)
koy('sirt',ac(Kl,[(420,250),(830,240),(990,900),(500,1010)],320,400),0,442);koy('otur',ac(Kl,[(490,1010),(980,920),(1270,1040),(780,1160)],400,240),324,442);koy('duvar',ac(I_,[(1950,250),(2050,210),(2050,420),(1960,440)],300,300),728,668);koy('tavan',ac(I_,[(960,30),(1580,30),(1500,92),(1050,92)],600,120),324,686);koy('kutu',ac(I_,[(5,640),(420,600),(420,740),(5,790)],400,200),1032,668);koy('zem',ac(I_,[(1050,1190),(1520,1190),(1640,1440),(930,1440)],400,300),1436,548)
for i,(ad,c) in enumerate(dict(siyah=(26,26,27),krom=(186,188,188),krem=(200,198,186),deri=(74,64,56),lastik=(40,40,40),turuncu=(236,110,40)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.25)),i*94,980)
cv2.imwrite(K+'T_DV_Kabin.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Kabin'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def kir(a,b,w,d,ad,yon=(1,0,0)):                                             # köşeleri yuvarlak kutu kesitli direk: w enine, d derinliğine
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);v=np.array(yon,float);v-=t*v.dot(t);v/=np.linalg.norm(v);u=np.cross(t,v);ke=[(math.copysign(abs(math.cos(f))**.55,math.cos(f))*w/2,math.copysign(abs(math.sin(f))**.55,math.sin(f))*d/2) for f in np.linspace(0,2*math.pi,17)[:-1]];n=len(ke)
    for j in range(n):
        (x0,y0),(x1,y1)=ke[j],ke[(j+1)%n];q([a+u*x0+v*y0,a+u*x1+v*y1,b+u*x1+v*y1,b+u*x0+v*y0],[bol(ad,.1+.8*j/n,1),bol(ad,.1+.8*(j+1)/n,1),bol(ad,.1+.8*(j+1)/n,0),bol(ad,.1+.8*j/n,0)])
def simit(R0,r0,ad,n=72,k=12,a0=0.,a1=2*math.pi,x=0.,tirtik=0.):                # sürekli halka; tırtık: parmak oyukları içe bakar
    P=lambda i,j:(lambda A,B,rr:(x+rr*math.sin(B),(R0+rr*math.cos(B))*math.cos(A),(R0+rr*math.cos(B))*math.sin(A)))(a0+(a1-a0)*i/n,2*math.pi*j/k,r0*(1+tirtik*max(0,-math.cos(2*math.pi*j/k))*math.cos((a1-a0)*i/n*36)))
    for i in range(n):
        for j in range(k): q([P(i,j),P(i,j+1),P(i+1,j+1),P(i+1,j)],[bol(ad,(j%k)/k,.2),bol(ad,(j+1)/k,.2),bol(ad,(j+1)/k,.8),bol(ad,j/k,.8)])
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
UV4=((0,1),(1,1),(1,0),(0,0))
# --- ön göğüs: yüzü geriye (-x) bakar; sürücü sol (+y)
yb=.80;xg=lambda z:-.06+.10*(1.29-z)
q([(xg(1.05),yb,1.05),(xg(1.05),0,1.05),(xg(1.29),0,1.29),(xg(1.29),yb,1.29)],[bol('sol',*v) for v in UV4]);q([(xg(1.05),0,1.05),(xg(1.05),-yb,1.05),(xg(1.29),-yb,1.29),(xg(1.29),0,1.29)],[bol('sag',*v) for v in UV4])
pr=[(-.055,1.285),(-.095,1.30),(-.105,1.335),(-.075,1.365),(.0,1.38),(.22,1.385)]
for i,((x0,z0),(x1,z1)) in enumerate(zip(pr,pr[1:])):
    ad='ped' if i<3 else 'pedu';v0,v1=(1-i/3,1-(i+1)/3) if i<3 else (1-(i-3)/2,1-(i-2)/2)
    for a,b,f0,f1 in((yb,0,1,0),(0,-yb,0,1)): q([(x0,a,z0),(x0,b,z0),(x1,b,z1),(x1,a,z1)],[bol(ad,f0,v0),bol(ad,f1,v0),bol(ad,f1,v1),bol(ad,f0,v1)])
q([(-.04,yb,1.05),(.12,yb,.9),(.12,-yb,.9),(-.04,-yb,1.05)][::-1],[bol('siyah',.5,.5)]*4);q([(.24,yb+.06,.62),(.24,-yb-.06,.62),(.24,-yb-.06,1.42),(.24,yb+.06,1.42)],[bol('siyah',.5,.5)]*4)
# --- zemin, tünel, pedallar
for y0,y1 in((.86,.0),(.0,-.86)): q([(-1.15,y0,.60),(-1.15,y1,.60),(.24,y1,.60),(.24,y0,.60)],[bol('mat',*v) for v in UV4])
q([(-3.35,.86,.60),(-3.35,-.86,.60),(-1.15,-.86,.60),(-1.15,.86,.60)],[bol('zem',*v) for v in UV4]);ku((-.25,0,.66),(.75,.34,.16),'lastik')
for y,w,h in((.62,.07,.06),(.50,.09,.06),(.32,.05,.16)): ku((.10,y,.72),(.03,w,h),'lastik');bo((.12,y,.74),(.20,y,.92),.008,'krom',5)
# --- kaput içi direkler, tavan, kapılar (camlar açık bırakılır)
for s in(-1,1):
    kir((.20,s*.80,1.40),(-.15,s*.70,1.92),.050,.034,'krem',(1,0,0));kir((.185,s*.775,1.40),(-.158,s*.676,1.915),.010,.022,'siyah',(1,0,0));bo((-.98,s*.86,1.42),(-.98,s*.76,1.92),.045,'krem',6);kir((.20,s*.815,1.405),(-3.35,s*.875,1.405),.030,.056,'krem',(0,1,0));bo((-.15,s*.70,1.92),(-3.3,s*.76,1.92),.035,'krem',6)
    P=[(.24,s*.86,.60),(-.98,s*.87,.60),(-.98,s*.87,1.42),(.22,s*.82,1.42)];uv=[bol('kapi',*v) for v in((0,1),(1,1),(1,0),(0,0))];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
    for i in range(4):
        x0,x1=-.98-i*.59,-.98-(i+1)*.59
        for z0,z1,y0,y1 in((.60,1.42,.87,.87),(1.42,1.92,.87,.77)): P=[(x0,s*y0,z0),(x1,s*y0,z0),(x1,s*y1,z1),(x0,s*y1,z1)];uv=[bol('duvar',*v) for v in((0,1),(1,1),(1,0),(0,0))];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
        bo((x0,s*.85,.6),(x0,s*.85,1.42),.03,'krem',4)
    ku((-2.2,s*.66,.98),(1.7,.36,.03),'krom');ku((-2.2,s*.66,1.38),(1.7,.36,.03),'krom');[bo((x,s*.5,.6),(x,s*.5,1.55),.018,'krom',4) for x in(-1.36,-3.04)];ku((-1.75,s*.66,1.10),(.55,.26,.2),'kutu');ku((-2.55,s*.66,1.50),(.5,.26,.2),'kutu')
    bo((-.55,s*.84,1.18),(-.50,s*.80,1.18),.02,'krom',8);bo((-.50,s*.80,1.18),(-.42,s*.80,1.10),.008,'krom',5)
    ku((.10,s*1.06,1.55),(.03,.14,.26),'krom');bo((.12,s*.84,1.42),(.11,s*1.06,1.55),.01,'krom',5)
for i in range(6): x0,x1=-.15-i*.53,-.15-(i+1)*.53;q([(x0,.74,1.92),(x1,.74,1.92),(x1,0,1.955),(x0,0,1.955)][::-1],[bol('tavan',*v) for v in((0,0),(0,.5),(.5,.5),(.5,0))]);q([(x0,0,1.955),(x1,0,1.955),(x1,-.74,1.92),(x0,-.74,1.92)][::-1],[bol('tavan',*v) for v in((.5,0),(.5,.5),(1,.5),(1,0))])
bo((-.15,-.70,1.92),(-.15,.70,1.92),.036,'krem',6);kir((.20,-.80,1.395),(.20,.80,1.395),.034,.022,'siyah',(0,0,1));kir((.20,0,1.40),(-.15,0,1.93),.022,.018,'krem',(1,0,0));q([(-3.35,.87,.6),(-3.35,-.87,.6),(-3.35,-.77,1.95),(-3.35,.77,1.95)][::-1],[bol('duvar',*v) for v in((1,1),(0,1),(0,0),(1,0))])
ku((-.19,.42,1.88),(.02,.42,.13),'krem');ku((-.17,0,1.80),(.02,.24,.07),'siyah');[(bo((.222,y,1.415),(.195,y+.24,1.445),.0045,'krom',6),kir((.198,y+.05,1.440),(.192,y+.45,1.452),.006,.012,'siyah',(0,0,1))) for y in(-.62,.10)]
# --- koltuklar ve tel bölme
for y in(-.42,.42):
    ku((-.75,y,.80),(.44,.46,.36),'krem');ku((-.74,y,1.02),(.50,.50,.13),'deri',yz={4:'otur'});e=math.radians(-12);D=np.array([[math.cos(e),0,math.sin(e)],[0,1,0],[-math.sin(e),0,math.cos(e)]]);ku((-1.03,y,1.34),(.11,.48,.60),'deri',yz={0:'sirt'},D=D)
for y in np.linspace(-.84,.84,15): bo((-1.16,y,.6),(-1.16,y,1.90),.004,'siyah',3)
[bo((-1.16,-.84,z),(-1.16,.84,z),.004,'siyah',3) for z in np.linspace(.7,1.85,10)];[bo((-1.16,y,.6),(-1.16,y,1.92),.016,'krom',4) for y in(-.84,-.22,.22,.84)]
bo((-.03,.42,1.12),(-.20,.42,1.262),.03,'siyah',10);q([(.24,.86,.60),(.24,-.86,.60),(.24,-.86,1.42),(.24,.86,1.42)],[bol('siyah',.5,.5)]*4);q([(-3.35,.9,.59),(.3,.9,.59),(.3,-.9,.59),(-3.35,-.9,.59)][::-1],[bol('siyah',.5,.5)]*4);boru([(-.45,.12,.62),(-.52,.12,.86)],.014,'krom',6);bit('SM_DV_Kabin')
# --- direksiyon: +x sürücüden öteye; düzlemi y-z
n=40;TW=.215;C=lambda t,r=TW,x=0.:(x,r*math.cos(t),r*math.sin(t));simit(TW,.0128,'siyah',n=144,k=14,tirtik=.16);simit(.150,.0045,'krom',n=48,k=8,a0=math.pi,x=.004);bo((.06,0,0),(-.012,0,0),.05,'siyah',32);bo((-.012,0,0),(-.024,0,0),.036,'krom',32,.030)
for t in(.12,math.pi-.12): bo((.0,.03*math.cos(t),.03*math.sin(t)),C(t,TW-.005),.013,'siyah',12,.009);bo((-.008,.05*math.cos(t),.05*math.sin(t)),(-.008,.15*math.cos(t),.15*math.sin(t)),.005,'krom',4)
bit('SM_DV_Direksiyon')
q([(0,-.0022,-.010),(0,-.0006,.05),(0,.0006,.05),(0,.0022,-.010)][::-1],[bol('turuncu',.5,.5)]*4);bo((.002,0,0),(-.002,0,0),.005,'siyah',10);bit('SM_DV_Ibre')      # birim: hız göstergesi boyu .05 m
for i in range(4): ku((0,0,.01+i*.018),(.13-i*.022,.13-i*.022,.016),'lastik')
bo((0,0,.05),(-.03,0,.30),.008,'krom',8);bo((-.03,0,.30),(-.034,0,.345),.026,'siyah',14,.022);bit('SM_DV_Vites')
print('göstergeler',{k:(round(yb*(1-v[0]/1000),4),round(1.29-.24*v[1]/240,4),round(v[2]/1000*yb,4)) for k,v in GO.items()})
