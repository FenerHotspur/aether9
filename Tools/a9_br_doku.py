# Brifing odası dokuları: dolap, masa, yazı tahtası, koltuk derisi sahibin 25 Aralık eşya resimlerinden açılır; tahtadaki formüller doğru yazılır. Duvar, lambri, karo formülle.  python3 Tools/a9_br_doku.py
import cv2,glob,math,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/aether9/';P2=R+'Kaynak_Varliklar/Paketler_2412/esya_1969/asil/buyuk/';K=R+'Kaynak_Varliklar/Paket/Brifing/';os.makedirs(K,exist_ok=True);rg=np.random.default_rng(31)
yf=R+'Content/Slate/Fonts/';FN=([f for f in glob.glob(yf+'*') if 'ondensed' in f] or glob.glob(yf+'Archivo-Medium*'))[0];EL='/tmp/fnt/el.ttf';F_=lambda b,f=FN:ImageFont.truetype(f,int(b))   # EL: Patrick Hand (OFL), npm @fontsource/patrick-hand
def n_(h,w,k,q=4):                                                        # kenarı kendine bağlanan gürültü
    a=rg.normal(0,1,(h//q,w//q)).astype('f');p=int(k*3)+2;a=cv2.GaussianBlur(np.pad(a,p,'wrap'),(0,0),k)[p:-p,p:-p]*k*3.5;return cv2.resize(np.pad(a,1,'wrap'),(w+2*q,h+2*q),interpolation=cv2.INTER_CUBIC)[q:-q,q:-q]
kay=lambda n,a:cv2.imwrite(K+n,np.clip(a,0,255).astype('uint8'))
# duvar 3,2 x 2,88 m: 40x20 boyalı briket; altta koyu yeşil, üstte açık yeşil
h,w=1024,1024;yy,xx=np.mgrid[:h,:w].astype('f');X=xx/w*3.2;Z=(1-yy/h)*2.88;s=np.floor(Z/.192);u=(X+(s%2)*.2)/.4;fu=np.minimum(u%1,1-u%1)*.4;fv=np.minimum(Z/.192%1,1-Z/.192%1)*.192;d=np.minimum(fu,fv);der=np.clip(1-d/.007,0,1)
bl=rg.normal(0,1,(16,9))[s.astype(int)%16,np.floor(u).astype(int)%8];ust=Z>1.17;c=np.where(ust[...,None],np.float32((150,170,158)),np.float32((84,108,96)));cz=np.abs(Z-1.17)<.012;c[cz]=(46,60,54)
c=c*(1+.022*bl+.030*n_(h,w,30)+.022*n_(h,w,2)+.012*n_(h,w,.8,2))[...,None]*(1-.34*der)[...,None];k=np.clip(1-Z/.35,0,1)**1.5*(.5+.35*n_(h,w,8));c=c*(1-.55*k.clip(0,1))[...,None]+np.float32((40,46,50))*(.55*k.clip(0,1))[...,None]
ch=(np.clip(n_(h,w,1.2)+.6*n_(h,w,12)-2.6,0,1)*3).clip(0,1)[...,None];c=c*(1-ch)+np.float32((128,136,138))*ch;L=(Z<.10);c[L]=np.float32((34,36,38))*(1+.1*n_(h,w,6)[L])[...,None];kay('T_BR_Duvar.png',c)
# lambri 1,6 m: 10 cm tahtalar
X=xx/w*1.6;b=np.floor(X/.1).astype(int);f=np.minimum(X/.1%1,1-X/.1%1)*.1;ton=rg.normal(0,1,16)[b];kv=rg.random(16)[b]*300;g=np.zeros((h,w),'f')
for q_,a_ in((90,.5),(210,.3),(420,.2)): g+=a_*np.sin((X/.1%1)*q_*.12+kv+2.2*n_(h,w,16)+1.1*n_(h,w,40))
ln=cv2.resize(cv2.GaussianBlur(rg.normal(0,1,(24,w)).astype('f'),(0,0),.8),(w,h),interpolation=cv2.INTER_CUBIC)*2;c=np.float32((42,66,104))*(1+.10*ton+.09*g+.07*ln+.04*n_(h,w,30))[...,None]*(1-.75*np.clip(1-f/.004,0,1))[...,None];kay('T_BR_Ahsap.png',c)
# karo 2,4 m: 30 cm vinil, yönü döner damar, yürüme izi
X=xx/w*2.4;Y=yy/h*2.4;i,j=np.floor(X/.3).astype(int),np.floor(Y/.3).astype(int);f=np.minimum(np.minimum(X/.3%1,1-X/.3%1),np.minimum(Y/.3%1,1-Y/.3%1))*.3
a=cv2.GaussianBlur(np.pad(rg.normal(0,1,(h,w)).astype('f'),40,'wrap'),(0,0),9,sigmaY=.9)[40:-40,40:-40]*7;a2=np.rot90(a);dm=np.where((i+j)%2==0,a,a2);c=np.float32((126,146,152))*(1+.03*rg.normal(0,1,(8,8))[j,i]+.055*dm+.03*n_(h,w,25))[...,None]*(1-.45*np.clip(1-f/.0022,0,1))[...,None]
k=np.clip(.28+.22*n_(h,w,34)+.10*n_(h,w,9),0,.65)[...,None];c=c*(1-k)+np.float32((62,76,84))*k;[cv2.line(c,(int(x),int(y)),(int(x+30*math.cos(t)),int(y+30*math.sin(t))),(48,52,54),1,cv2.LINE_AA) for x,y,t in rg.random((26,3))*(980,980,6.3)];kay('T_BR_Karo.png',c)
# ---- eşya atlası
A=np.full((2048,2048,3),128,'uint8');Y_={}
def koy(ad,t,x,y): t=np.clip(t,0,255).astype('uint8');A[y:y+t.shape[0],x:x+t.shape[1]]=t;Y_[ad]=(x,y,t.shape[1],t.shape[0])
def ac(ad,ko,en,boy,o): return cv2.warpPerspective(cv2.imread(P2+ad+'.jpg'),cv2.getPerspectiveTransform(np.float32(ko)*o,np.float32([(0,0),(en,0),(en,boy),(0,boy)])),(en,boy),flags=cv2.INTER_AREA)
# tahta
o=1.449;t=cv2.imread(P2+'13_tahta.jpg')[int(122*o):int(850*o),int(348*o):int(1430*o)].copy();g=lambda x,y:(int((x-348)*o),int((y-122)*o));m=np.zeros(t.shape[:2],'uint8')
for a_,b_ in(((945,520),(1330,690)),((735,248),(900,312)),((436,350),(500,379)),((444,442),(492,472)),((440,562),(496,592)),((446,593),(494,610)),((608,295),(668,318)),((1136,682),(1160,706)),((1005,695),(1028,717))): cv2.rectangle(m,g(*a_),g(*b_),255,-1)
kr=cv2.medianBlur(t,61);ks=cv2.GaussianBlur(m.astype('f')/255,(0,0),5)[...,None];dk=t.astype('f')-cv2.GaussianBlur(t,(0,0),30);kum=np.roll(dk,(-330,-40),(0,1))*0+rg.normal(0,2.2,t.shape[:2])[...,None]+n_(t.shape[0]//4*4+4,t.shape[1]//4*4+4,5)[:t.shape[0],:t.shape[1],None]*2;t=t*(1-ks)+(kr+kum)*ks
S=3;im=Image.new('L',(t.shape[1]*S,t.shape[0]*S),0);d=ImageDraw.Draw(im);Q=lambda x,y:tuple(v*S for v in g(x,y));yz=lambda s_,x,y,b,an='lm':d.text(Q(x,y),s_,font=F_(b*o*S,EL),fill=235,anchor=an);cz=lambda *p,k=2.2:d.line([Q(*v) for v in p],fill=235,width=int(k*S))
cz((744,288),(753,268),(762,288),(744,288));yz('v = Ve ln ( m0 / mf )',766,278,30);yz('orbit  185 km',960,540,24)
yz('v =',960,578,30);cz((1002,584),(1008,596),(1016,560),(1090,560));yz('GM / r',1020,580,27);yz('=  7.79 km/s',1100,578,27)
yz('v =',960,628,30);cz((1002,634),(1008,646),(1016,608),(1168,608));yz('GM (2/r – 1/a)',1020,628,27);yz('=  10.93 km/s',1178,628,27);yz('TLI:  10.93 – 7.79 = 3.14 km/s',1000,668,25);cz((1132,684),(1262,686));yz('First',469,601,20,'mm')
q=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f')/255;q=cv2.GaussianBlur(q,(0,0),.7)*np.clip(.86+.30*rg.normal(0,1,q.shape),.35,1);t=t*(1-.85*q[...,None])+np.float32((214,222,220))*.85*q[...,None];koy('tahta',cv2.resize(t.astype('f'),(1392,936),interpolation=cv2.INTER_AREA),0,0)
kl=cv2.imread(P2+'13_tahta.jpg')[int(864*o):int(882*o),int(330*o):int(1450*o)];koy('tepsi',cv2.resize(kl,(1392,28)),0,940)
# dolap, masa
o=2.304;D='09_dolap';koy('dolapon',ac(D,[(342,542),(560,514),(558,680),(343,716)],420,290,o),1396,0);koy('dolapyan',ac(D,[(165,122),(328,156),(332,934),(178,804)],420,820,o),1396,294);t=ac(D,[(350,870),(550,840),(552,868),(350,900)],210,40,o);koy('dolapboy',t,1820,0)
o=1.728;D='10_masa';koy('masasol',ac(D,[(384,494),(588,468),(588,790),(389,826)],300,470,o),0,972);koy('masasag',ac(D,[(982,418),(1138,398),(1134,684),(977,712)],300,470,o),304,972);koy('masaorta',ac(D,[(608,463),(958,418),(957,466),(610,511)],520,96,o),608,972);koy('masayan',ac(D,[(196,412),(354,490),(364,846),(208,716)],420,420,o),608,1072)
koy('boya',ac(D,[(396,700),(580,684),(580,780),(396,812)],200,140,o),1032,1072)
h,w=300,560;c=np.float32((52,72,74))*(1+.05*n_(h,w,20)+.03*n_(h,w,1.5))[...,None];[cv2.circle(c,(int(x),int(y)),24,(48,60,84),2,cv2.LINE_AA) for x,y in((120,190),(158,200),(430,90))];c=cv2.GaussianBlur(c.astype('f'),(0,0),.8);[cv2.line(c,(int(x),int(y)),(int(x+l*60),int(y+20*l)),(70,90,92),1,cv2.LINE_AA) for x,y,l in rg.random((22,3))*(500,280,1)];koy('ust',c,1032,1216)
t=cv2.imread(P2+'11_koltuk.jpg');H_,W_=t.shape[:2];koy('deri',cv2.resize(t[int(.185*H_):int(.31*H_),int(.24*W_):int(.52*W_)],(420,300),interpolation=cv2.INTER_AREA).astype('f')*np.float32((.62,.86,.66))*.95,1596,1216)
# kâğıtlar
def kagit(w,h,ciz,ton=(218,226,228)):
    im=Image.new('RGB',(w*2,h*2),ton[::-1]);ciz(ImageDraw.Draw(im),w*2,h*2);t=np.asarray(im.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f');q=n_(h//4*4+4,w//4*4+4,18)[:h,:w];return t*(1+.03*q)[...,None]
IN=(38,40,46);KR=(150,34,26)
def plan(d,w,h):
    d.text((w/2,46),'CAPE HALCYON   –   LAUNCH COMPLEX 9',font=F_(34),fill=IN,anchor='mm');d.text((w/2,100),'FLIGHT PLAN,  FIRST THREE HOURS',font=F_(44),fill=IN,anchor='mm');d.line([(30,136),(w-30,136)],fill=IN,width=3)
    for i,(a,b,c) in enumerate((('T – 3:10','CREW LEAVES SUIT ROOM','walk, van, lift'),('T – 2:40','CREW IN, HATCH CLOSED',''),('T + 0:00','LIFT-OFF',''),('T + 2:42','FIRST STAGE OFF','about 4 g just before'),('T + 11:40','EARTH ORBIT','185 km, 7.79 km/s'),('T + 2 h 44','ENGINE ON FOR THE MOON','+ 3.14 km/s'),('T + 3 h 20','TURN, DOCK, PULL LANDER OUT',''))):
        y=182+i*74;d.text((40,y),a,font=F_(34),fill=KR if i==2 else IN,anchor='lm');d.text((230,y),b,font=F_(36),fill=IN,anchor='lm');d.text((230,y+32),c,font=F_(26,EL),fill=(40,60,130),anchor='lm')
        d.rectangle([w-70,y-16,w-38,y+16],outline=IN,width=3)
koy('plan',kagit(420,360,plan),0,1450)
def harita(d,w,h):
    mk=cv2.imread(R+'Kaynak_Varliklar/Dunya/T_A9_Dunya_Yuzey.jpg');mk=cv2.resize(mk,(w-60,h-120),interpolation=cv2.INTER_AREA).astype(int);kara=(mk[:,:,2]>mk[:,:,0]*1.02);im=Image.fromarray(np.where(kara[...,None],np.uint8((176,190,160)),np.uint8((206,218,222))).astype('uint8'));d._image.paste(im,(30,80))
    P=lambda lo,la:(30+(lo+180)/360*(w-60),80+(90-la)/180*(h-120));[d.line([P(l,-90),P(l,90)],fill=(150,160,160),width=1) for l in range(-150,180,30)];[d.line([P(-180,l),P(180,l)],fill=(150,160,160),width=1) for l in range(-60,90,30)]
    d.text((w/2,42),'GROUND TRACK,  ORBITS 1 AND 2',font=F_(36),fill=IN,anchor='mm')
    # yer izi: eğim 32,5; dönem 88,2 dk; Dünya 88,2 dakikada 22,1 derece döner; başlangıç Cape Halcyon 28,5 K
    i=math.radians(32.5);u0=math.asin(math.sin(math.radians(28.5))/math.sin(i));lo0=-80.6-math.degrees(math.atan2(math.cos(i)*math.sin(u0),math.cos(u0)));on=None
    for k in range(1441):
        u=u0+k/720*2*math.pi;la=math.degrees(math.asin(math.sin(i)*math.sin(u)));lo=lo0+math.degrees(math.atan2(math.cos(i)*math.sin(u),math.cos(u)))-22.1*k/720;p=P((lo+180)%360-180,la)
        if on and abs(p[0]-on[0])<w/3: d.line([on,p],fill=KR,width=4)
        on=p
    p=P(-80.6,28.5);d.ellipse([p[0]-9,p[1]-9,p[0]+9,p[1]+9],outline=IN,width=4);d.text((p[0]+14,p[1]-30),'PAD',font=F_(28),fill=IN,anchor='lm')
im_=[None]
class _D: pass
def kagit2(w,h,f,ton):
    im=Image.new('RGB',(w*2,h*2),ton);d=ImageDraw.Draw(im);d._image=im;f(d,w*2,h*2);return np.asarray(im.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(1+.03*n_(h//4*4+4,w//4*4+4,18)[:h,:w])[...,None]
koy('harita',kagit2(620,360,harita,(226,224,212)),424,1450)
def mavi(d,w,h):
    Bz=(206,220,236);d.rectangle([14,14,w-14,h-14],outline=Bz,width=3)
    # LC-9 planı: kale, halka yol, tünel, kapı 3 (oyundaki yerleşim: tünel ağzı roketten 330 m)
    c=(w*.62,h*.45);r=h*.30;d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],outline=Bz,width=3);d.ellipse([c[0]-r-10,c[1]-r-10,c[0]+r+10,c[1]+r+10],outline=Bz,width=2);d.rectangle([c[0]-34,c[1]-26,c[0]+34,c[1]+26],outline=Bz,width=4);d.line([c,(c[0]+90,c[1]+h*.42)],fill=Bz,width=3)
    d.rectangle([w*.16,h*.62,w*.38,h*.68],outline=Bz,width=3);d.line([(w*.38,h*.65),(c[0]-r-5,c[1]+20)],fill=Bz,width=2);[d.line([(w*.44,h*(.1+.1*k)),(w*.44,h*(.15+.1*k))],fill=Bz,width=2) for k in range(7)]
    for s_,x,y in(('PAD',c[0],c[1]-46),('EXIT TUNNEL',w*.27,h*.58),('GATE 3',w*.44,h*.86),('330 m',w*.47,h*.52)): d.text((x,y),s_,font=F_(26),fill=Bz,anchor='mm')
    d.rectangle([w*.70,h*.82,w-14,h-14],outline=Bz,width=3);d.text((w*.85,h*.88),'LAUNCH COMPLEX 9',font=F_(26),fill=Bz,anchor='mm');d.text((w*.85,h*.94),'SITE PLAN',font=F_(22),fill=Bz,anchor='mm')
koy('mavi',kagit2(480,360,mavi,(30,62,122)),1048,1520)
def form(d,w,h):
    d.text((24,34),'CREW BRIEFING',font=F_(40),fill=IN,anchor='lm')
    for i,s_ in enumerate(('1  route to the pad','2  abort modes','3  suit check','4  questions?')): d.text((24,96+i*52),s_,font=F_(38,EL),fill=(40,60,130),anchor='lm');d.line([(20,118+i*52),(w-20,118+i*52)],fill=(170,180,190),width=1)
koy('form',kagit2(200,150,form,(232,230,220)),1532,1520)
# telefon kadranı
S=4;im=Image.new('RGB',(200*S,200*S),(22,22,24));d=ImageDraw.Draw(im);c=100*S;d.ellipse([4*S,4*S,196*S,196*S],fill=(30,30,32));
for i in range(10):
    a=math.radians(-60-i*30);x,y=c+72*S*math.cos(a),c+72*S*math.sin(a);d.ellipse([x-15*S,y-15*S,x+15*S,y+15*S],fill=(214,210,196));d.text((x,y),str((i+1)%10),font=F_(20*S),fill=(24,24,24),anchor='mm')
d.ellipse([c-40*S,c-40*S,c+40*S,c+40*S],fill=(206,202,188));d.text((c,c-8*S),'BRIEFING',font=F_(14*S),fill=(30,30,30),anchor='mm');d.text((c,c+12*S),'4-117',font=F_(20*S),fill=(30,30,30),anchor='mm');koy('kadran',np.asarray(im.resize((200,200),Image.LANCZOS))[:,:,::-1],1736,1520)
# düz renkler: 96 piksel kareler
RK=dict(celik=(150,152,150),koyu=(26,26,28),siyah=(30,30,32),yesil=(46,86,60),krem=(216,206,184),kagit=(222,218,204),kirmizi=(140,26,20),mavi_k=(40,58,96),sari=(196,150,50),kurek=(186,186,180),kahve=(52,30,18),cam=(150,160,158),zarf=(196,172,124),mantar=(150,108,68))
for i,(ad,c) in enumerate(RK.items()): koy(ad,np.full((96,96,3),c[::-1],'f')*(1+.035*n_(96,96,6)+.02*n_(96,96,1))[...,None],i*100,1900)
kay('T_BR_Esya.png',A);import json;json.dump(Y_,open(K+'yer.json','w'))
s=open(R+'Tools/a9_tn_yuzey.py').read();i=s.index('for d,n');j=s.index(' in((')+4;kod=s[i:j]+"(('Brifing','BR_Duvar',2.0,.42,.35,1),('Brifing','BR_Ahsap',1.4,.40,.3,1),('Brifing','BR_Karo',1.0,.34,.5,1),('Brifing','BR_Esya',1.0,.40,.35,0))):"+s[s.index(':\n',i)+1:];P=R+'Kaynak_Varliklar/Paket/';exec(kod)
