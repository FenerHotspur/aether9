# PORT HALCYON, ana caddenin yolu, kaldırımı, sokak eşyası (sahibin şehir paketi, resim 02) -> Paket/Kasaba/SM_KB_{Yol,Esya}.fbx + T_KB_Sokak.png.   python3 Tools/a9_kb_sokak.py
# Kasabanın ekseni, metre: +X üsten eve doğru, +Y sol. Cadde y=0; binalar A9ExpeditionTown.cpp'de aynı eksende dizilir. Yol -150..260, çarşı 0..120.
import bpy,math,sys,numpy as np,cv2
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Kasaba/';I2=cv2.imread(R_+'Paketler_2612/sehir/asil/02_sokak.jpg');rg=np.random.default_rng(1967);A=np.zeros((1024,1024,4),'uint8');A[:]=(120,128,130,200);Y={}
def al(ad,p,x,y,w,h,a=190):
    t=cv2.warpPerspective(I2,cv2.getPerspectiveTransform(np.float32(p),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC).astype('f');t+= (t-cv2.GaussianBlur(t,(0,0),1.5))*.8;A[y:y+h,x:x+w,:3]=t.clip(0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
al('tel_on',[(76,286),(243,286),(243,676),(80,678)],0,0,250,560);al('tel_yan',[(246,290),(296,285),(296,655),(250,676)],254,0,110,560);al('pompa',[(349,404),(436,396),(438,674),(347,668)],368,0,180,560);al('dolap',[(653,392),(806,397),(797,684),(652,660)],552,0,300,560);al('posta',[(1142,480),(1224,486),(1221,624),(1140,612)],856,0,160,270);al('isik',[(1016,182),(1080,184),(1078,384),(1016,382)],856,274,120,340);al('gaz',[(377,320),(434,320),(434,380),(377,380)],0,564,150,150)
def duz(ad,c,i,a=190,s=.05):
    t=np.float32(c[::-1])*(1+s*cv2.GaussianBlur(rg.normal(0,1,(90,90)).astype('f'),(0,0),7)[...,None]*8);x,y=154+(i%8)*94,564+(i//8)*94;A[y:y+90,x:x+90,:3]=t.clip(0,255);A[y:y+90,x:x+90,3]=a;Y[ad]=(x,y,90,90)
for i,(ad,c,a) in enumerate((('kirmizi',(158,40,32),150),('mavi',(60,92,140),170),('gri',(140,144,142),130),('sari',(206,162,52),170),('koyu',(46,46,46),160),('ahsap',(126,106,84),215),('beyaz',(212,208,196),180),('pas',(104,72,56),210),('yesil',(58,96,76),180),('lamba',(255,220,160),30),('beton',(150,146,136),220))): duz(ad,c,i,a)
cv2.imwrite(K+'T_KB_Sokak.png',A)
MT=['KB_Sokak'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")]);_a=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(_a[_a.index("def tor("):_a.index("def ",_a.index("def tor(")+9)])
def bol(ad,a,b,k=1.5): x,y,w,h=Y[ad];return((x+k+min(max(a,0),1)*(w-2*k))/1024,(y+k+min(max(b,0),1)*(h-2*k))/1024)
D4=((0,1),(1,1),(1,0),(0,0))
# ================ yol
CR=(-6.,126.);YB=0.;X0,X1=-156.,264.;st=6.
def serit(ya,yb,za,zb,mt,uvf):
    MT[0]=mt
    for i in range(int((X1-X0)/st)): a,b=X0+st*i,X0+st*(i+1);P=[(a,ya,za),(b,ya,za),(b,yb,zb),(a,yb,zb)];f_=yu if uvf is not yu and not CR[0]-.1<(a+b)/2<CR[1]+.1 else uvf;q(P,[f_(p[0],p[1]) for p in P])
yu=lambda x,y:(.5-y/9.,-x/8.);du=lambda x,y:(x/3.,y/3.)
kenar=lambda x,y:(.16+(4.5-abs(y))/9.,-x/8.) if -6.01<x<126.01 else yu(x,y)      # çarşıda yolun otlu kenarı yoktur: asfalt park şeridine kesintisiz geçer
for a,b,za,zb in((-4.5,-3.2,.02,.05),(-3.2,0,.05,.10),(0,3.2,.10,.05),(3.2,4.5,.05,.02)): serit(a,b,za,zb,'EV_Yol',yu if abs(a+b)<6 else kenar)
# çarşı: park şeridi, bordür, kaldırım
MT[0]='EV_Yol'
for s in(1,-1):
    for i in range(int((CR[1]-CR[0])/6)):
        a,b=CR[0]+6*i,CR[0]+6*(i+1);P=[(a,s*4.5,.02),(b,s*4.5,.02),(b,s*7.6,.0),(a,s*7.6,.0)];uv=[(.16+(abs(p[1])-4.5)/9.,-p[0]/8.) for p in P];P,uv=(P,uv) if s>0 else (P[::-1],uv[::-1]);q(P,uv)
MT[0]='EV_Cim'
for s in(1,-1):
    for a,b in((X0,CR[0]),(CR[1],X1)):
        n=round((b-a)/6)
        for i in range(n): u,v=a+(b-a)*i/n,a+(b-a)*(i+1)/n;P=[(u,s*4.5,.02),(v,s*4.5,.02),(v,s*10.3,-.03),(u,s*10.3,-.03)];P=P if s>0 else P[::-1];q(P,[du(*p[:2]) for p in P])
    for x in np.arange(X0-60,X1+60,12.):
        for y0,y1 in((10.3,22),(22,34),(34,46),(46,70),(70,120)): P=[(x,s*y0,-.03),(x+12,s*y0,-.03),(x+12,s*y1,-.03),(x,s*y1,-.03)];P=P if s>0 else P[::-1];q(P,[du(*p[:2]) for p in P])
# park yerleri: dükkân önü çakıl ve beton (yer, x aralığı, y aralığı)
MT[0]='EV_Cakil'
for xa,xb,ya,yb in((10,29,10.3,30),(57,76,10.3,34),(78,107,10.3,30),(18,38,-32,-10.3),(39,62,-34,-10.3),(92,120,-30,-10.3)):
    for x in np.arange(xa,xb-.1,(xb-xa)/3): 
        for y in np.arange(ya,yb-.1,(yb-ya)/3): P=[(x,y,-.012),(x+(xb-xa)/3,y,-.012),(x+(xb-xa)/3,y+(yb-ya)/3,-.012),(x,y+(yb-ya)/3,-.012)];q(P,[du(*p[:2]) for p in P])
Yk=Y;MT[0]='KB_Bina';import json
YB_=(504,504,400,400);kb=lambda a,b:((YB_[0]+2+(a%1)*(YB_[2]-4))/2048,(YB_[1]+2+(b%1)*(YB_[3]-4))/2048)
for s in(1,-1):                                                             # bordür ve kaldırım: 2 m'lik beton döşemeler, araç girişlerinde alçalır
    for i in range(int((CR[1]-CR[0])/2)):
        a=CR[0]+2*i;b=a+2;m=a+1;gir=any(p<m<r_ for p,r_ in(((58,63),(70,75),(79,84),(101,106)) if s>0 else ((20,36),(41,46),(55,60),(94,100))));h=.03 if gir else .12;k=(i*7+(s>0)*3)%4
        uv=[(.02+.23*k+.0,.02),(.02+.23*k+.22,.02),(.02+.23*k+.22,.30),(.02+.23*k,.30)];P=[(a+.012,s*7.75,h),(b-.012,s*7.75,h),(b-.012,s*10.3,h),(a+.012,s*10.3,h)];P,u=(P,uv) if s>0 else (P[::-1],uv[::-1]);q(P,[kb(*z) for z in u])
        P=[(a+.012,s*7.6,h),(b-.012,s*7.6,h),(b-.012,s*7.75,h),(a+.012,s*7.75,h)];P,u=(P,uv) if s>0 else (P[::-1],uv[::-1]);q(P,[kb(z[0],.5+z[1]*.2) for z in u]);P=[(b,s*7.6,-.02),(a,s*7.6,-.02),(a,s*7.6,h),(b,s*7.6,h)];P,u=(P[::-1],uv[::-1]) if s<0 else (P,uv);q(P[::1],[kb(z[0],.7+z[1]*.2) for z in u])
print('yol',sum(len(f)-2 for f in F));yaz_('SM_KB_Yol')
# ================ sokak eşyası: kasabanın ekseninde yerinde
MT[0]='KB_Sokak'
def yer(f_,x,y,a):
    n=len(V);f_();c,s=math.cos(a),math.sin(a);V[n:]=[(x+p[0]*c-p[1]*s,y+p[0]*s+p[1]*c,p[2]) for p in V[n:]]
def yuz(ad,x0,x1,y,z0,z1): q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[bol(ad,*t) for t in D4])
def telefon():
    ku((0,.45,.06),(.92,.92,.12),'beton');yuz('tel_on',-.45,.45,0,.12,2.35);q([(-.45,.9,.12),(-.45,0,.12),(-.45,0,2.35),(-.45,.9,2.35)],[bol('tel_yan',*t) for t in D4]);q([(.45,0,.12),(.45,.9,.12),(.45,.9,2.35),(.45,0,2.35)],[bol('tel_yan',*t) for t in D4]);q([(.45,.9,.12),(-.45,.9,.12),(-.45,.9,2.35),(.45,.9,2.35)],[bol('tel_yan',*t) for t in D4]);ku((0,.45,2.40),(1.0,1.0,.10),'gri');ku((0,-.02,2.22),(.7,.03,.16),'lamba')
def pompa(): ku((0,.22,.06),(.62,.5,.12),'koyu');yuz('pompa',-.29,.29,0,.12,1.72);ku((0,.225,.92),(.575,.44,1.60),'kirmizi');tor((0,.22,1.72),(0,0,1),[(0,.07),(.12,.06),(.14,.12),(.26,.20),(.40,.20),(.52,.12),(.54,.02)],'beyaz',14);yuz('gaz',-.17,.17,.02,1.86,2.22);boru([(.30,.22,1.2),(.42,.18,.9),(.44,.15,.45),(.38,.14,.30),(.33,.18,.55),(.31,.20,1.0)],.018,'koyu',6)
def musluk(): tor((0,0,0),(0,0,1),[(0,.17),(.05,.17),(.06,.12),(.42,.115),(.44,.15),(.49,.15),(.56,.11),(.62,.05),(.66,.03)],'kirmizi',12);[tor((s*.10,0,.36),(s,0,0),[(0,.05),(.08,.055),(.10,.03)],'kirmizi',8) for s in(1,-1)]
def dolap(): yuz('dolap',-.48,.48,0,.04,1.86);ku((0,.36,.95),(.955,.70,1.82),'kirmizi')
def posta(): yuz('posta',-.30,.30,-.29,.34,1.02);ku((0,0,.68),(.60,.57,.68),'mavi');tor((-.30,0,1.02),(1,0,0),[(0,.0),(.001,.285),(.599,.285),(.60,.0)],'mavi',20);[ku((s*.25,t*.24,.17),(.05,.05,.34),'mavi') for s in(1,-1) for t in(1,-1)]
def bank(): [ku((0,-.18+.12*i,.45),(1.7,.10,.04),'ahsap') for i in range(4)];[ku((0,.26+.02*i,.60+.13*i),(1.7,.04,.10),'ahsap') for i in range(3)];[(ku((s*.7,.04,.22),(.06,.5,.42),'koyu'),ku((s*.7,.28,.66),(.06,.06,.5),'koyu')) for s in(1,-1)]
def cop(): tor((0,0,0),(0,0,1),[(0,.24),(.70,.26),(.72,.29),(.78,.29),(.90,.16),(.92,.02)],'yesil',14)
def lamba():                                                                # ahşap direk, eğri kol, sıcak lamba (resim 09)
    tor((0,0,-.2),(0,0,1),[(0,.15),(9.2,.105)],'ahsap',9);boru([(0,0,6.7),(0,-.7,7.15),(0,-1.6,7.35),(0,-2.4,7.35)],.030,'gri',6);tor((0,-2.55,7.40),(0,0,-1),[(0,.06),(.05,.16),(.12,.22),(.13,.20)],'gri',12);tor((0,-2.55,7.28),(0,0,-1),[(0,.17),(.07,.14),(.11,.03)],'lamba',12);ku((0,0,8.7),(1.9,.10,.12),'ahsap');[tor((s*.8,0,8.76),(0,0,1),[(0,.04),(.12,.045),(.14,.02)],'gri',6) for s in(1,-1)];tor((0,.24,7.6),(0,0,1),[(0,.0),(.01,.17),(.7,.17),(.74,.05)],'gri',10)
X=lambda *L:[yer(f,x,y,math.radians(a)) for f,x,y,a in L]
X((telefon,54.4,9.4,0),(posta,41.6,8.3,0),(dolap,32.6,9.95,0),(bank,44.0,9.6,0),(cop,42.6,8.35,0),(musluk,25.4,8.2,0),(bank,87.,-9.6,180),(musluk,66.,-8.2,0),(cop,79.,-8.35,0),(pompa,46.6,-15.4,90),(pompa,49.4,-15.4,90),(dolap,35.3,-14.5,180),(dolap,79.6,16.5,0),(bank,65.,11.2,0))
X(*[(lamba,x,8.25,0) for x in(2,42.4,64,96,124)],*[(lamba,x,-8.25,180) for x in(16,49,80,110)])
for z,e in((8.86,.8),(8.86,-.8)):                                            # direkler arası sarkan teller
    for xs,yy in(((2,42.4,64,96,124),8.25),((16,49,80,110),-8.25)):
        for a,b in zip(xs,xs[1:]): n=8;T=[(a+(b-a)*i/n+0*e,yy,z-.75*(1-(2*i/n-1)**2)) for i in range(n+1)];T=[(t[0],t[1]+e*.0,t[2]+(.0 if e>0 else -.10)) for t in T];boru(T,.011,'koyu',4)
# kavşaktaki asılı trafik ışığı (x = 0)
boru([(0.,-8.02,6.1),(0.,-4,5.75),(0.,0,5.62),(0.,4,5.75),(0.,8.02,6.1)],.013,'koyu',5);[tor((0,s*8.02,-.2),(0,0,1),[(0,.12),(6.4,.08)],'gri',8) for s in(1,-1)]
ku((0,0,5.0),(.30,.30,1.02),'sari')
for a in range(4): n=len(V);yuz('isik',-.17,.17,-.165,4.49,5.51);c,s=math.cos(a*math.pi/2),math.sin(a*math.pi/2);V[n:]=[(p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2]) for p in V[n:]]
bo((0,0,5.5),(0,0,5.63),.02,'koyu',5)
# park yerleri: ağarmış beyaz çizgiler ve sayaçlar (sahibin cadde resmi)
def sayac_(): tor((0,0,0),(0,0,1),[(0,.12),(.03,.12),(.05,.035),(1.02,.030),(1.03,.055),(1.10,.075),(1.22,.080),(1.26,.066),(1.32,.088),(1.42,.090),(1.50,.066),(1.54,0)],'gri',12);ku((0,.082,1.41),(.10,.02,.07),'koyu');ku((0,.080,1.18),(.05,.02,.05),'koyu')
for s in(1,-1):
    for i in range(16):
        x=-3.4+6.2*i
        if any(a-.4<x<b+.4 for a,b in(((58,63),(70,75),(79,84),(101,106)) if s>0 else ((20,36),(41,46),(55,60),(89,130)))): continue
        P=[(x-.05,s*4.75,.030),(x+.05,s*4.75,.030),(x+.05,s*7.45,.014),(x-.05,s*7.45,.014)];q(P if s>0 else P[::-1],[bol('beyaz',*t) for t in(((0,0),(1,0),(1,1),(0,1)) if s>0 else ((0,1),(1,1),(1,0),(0,0)))]);yer(sayac_,x+.9,s*7.98,0 if s<0 else math.pi)
print('eşya',sum(len(f)-2 for f in F));yaz_('SM_KB_Esya')
MT[0]='KB_ParkCim'                                                          # Halcyon Park'ın çimi: 1 m'lik kareler; ağaç gölgesi Tools/a9_ev_isik.py ParkCim kb ile pişer
for i in range(52):
    for j in range(41): x,y=106.5+i*.99,10.32+j*.99;P=[(x,y,-.006),(x+.99,y,-.006),(x+.99,y+.99,-.006),(x,y+.99,-.006)];q(P,[(p[0]/2.6,p[1]/2.6) for p in P])
yaz_('SM_KB_ParkCim')
# ağaçlar: Tools/a9_ev_tarla.py -> SM_EV_Kasaba
