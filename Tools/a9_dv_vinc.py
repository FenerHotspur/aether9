# 150 tonluk kafes bomlu gezer vinç (sahibin tanker ve vinç paketi 04) -> Paket/Dis/SM_DV_{VincAlt,VincUst,VincBom,VincKanca}.fbx + T_DV_Vinc.png.  python3 Tools/a9_dv_vinc.py
# Yöntem tankerle aynı: kamera 19 noktadan çözüldü (sapma en çok 2,5 piksel). +X ön, +Y sol, metre, birinci dingil x=0. Dört parça ayrı döner:
#   VincAlt: taşıyıcı. VincUst: kule, merkezi (-7.95,0,2.05). VincBom: menteşe merkezde, +X boyunca (oyun açıyı verir). VincKanca: makaranın altından asılır, merkezi kanca bloğunun tepesi.
# Resimdeki bom 10,7 m ana parçadır; araya iki kafes parça eklendi: 21 m (kafes vinçlerde bom böyle uzatılır).
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
tk=open('/home/claude/aether9/Tools/a9_dv_tanker.py',encoding='utf-8').read()
KAM=(3988.852136,-2.418133,0.102006,0.002102,20.977889,21.647352,1.891222);exec(tk[tk.index("def proj(X)"):tk.index("S=cv2.imread")])
S=cv2.imread(G_+'39_vinc.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(60,170,214,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
exec(tk[tk.index("def doldur("):tk.index("t=S.astype")])
t=S.astype('f');h,w=t.shape[:2];m=np.zeros((h,w),'uint8')
for P in([(1980,888),(2052,888),(2052,932),(1980,932)],[(1980,945),(2055,945),(2055,995),(1980,995)],[(1992,1005),(2045,1005),(2045,1078),(1992,1078)],[(715,1160),(745,1160),(745,1178),(715,1178)]): cv2.fillPoly(m,[np.int32(P)],1)
t=doldur(t,m>0);t[m>0]+=(gur(h,w,2,8)+gur(h,w,12,40))[m>0]
bg=((t.max(2)-t.min(2)<12)&(t.mean(2)>165)).astype('uint8');bg=cv2.morphologyEx(bg,cv2.MORPH_OPEN,np.ones((5,5)));n_,Lb,st,_=cv2.connectedComponentsWithStats(bg);B_=set(np.unique(np.r_[Lb[0],Lb[-1],Lb[:,0],Lb[:,-1]]))-{0};dis=cv2.dilate(np.isin(Lb,list(B_)).astype('uint8'),np.ones((5,5)))>0
OX,OY,SK=570,840,1.32;t=t[OY:OY+590,OX:OX+1520];koy('foto',cv2.resize(np.clip(doldur(t,dis[OY:OY+590,OX:OX+1520]),0,255),None,fx=SK,fy=SK,interpolation=cv2.INTER_CUBIC),0,0,225);FW,FH=int(1520*SK),int(590*SK)
def ac(im,k,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC)
koy('bas',ac(S,[(650,150),(752,170),(712,205),(610,190)],260,160),0,FH+8);koy('blok',ac(S,[(548,545),(650,545),(650,690),(548,690)],220,300),264,FH+8);koy('tambur',ac(S,[(1745,890),(1800,890),(1800,930),(1745,930)],200,150),488,FH+8)
def yazi(ad,W,H,x,y,L,z): im=Image.new('RGB',(W,H),z[::-1]);d=ImageDraw.Draw(im);[d.text(p,s,font=F_(b),fill=r,anchor='mm') for p,s,b,r in L];a=np.asarray(im)[:,:,::-1].astype('f');k=(cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype('f'),(0,0),1.6)>.40)[...,None];koy(ad,np.where(k,np.float32(z),a)*(1+gur(H,W,9,.4)),x,y,235)
yazi('agir',300,300,692,FH+8,[((150,60),'HALCYON',58,(214,214,206)),((150,150),'MAX LOAD',44,(214,214,206)),((150,205),'150 TONS',44,(214,214,206))],(62,64,66))
b=np.float32((44,150,196))+gur(300,300,1.2,9)+gur(300,300,20,150)
for _ in range(40): x=int(rg.integers(3,294));y=int(rg.integers(0,230));k=int(rg.integers(10,70));a=np.linspace(1,0,k)[:,None,None]*float(rg.uniform(.2,.6));b[y:y+k,x:x+3]=b[y:y+k,x:x+3]*(1-a)+np.float32((36,58,92))*a
koy('sari',b,996,FH+8)
im=np.zeros((60,600,3),'f');yy,xx=np.mgrid[:60,:600];im[:]=np.where((((xx+yy)//30)%2)[...,None]>0,np.float32((40,150,196)),np.float32((34,34,34)));koy('serit',im*(1+gur(60,600,4,.4)),1300,FH+8)
for i,(ad,c) in enumerate(dict(celik=(74,76,80),koyu=(34,34,35),krom=(140,142,142),lastik=(44,42,40),cam=(58,72,80),pas=(104,76,56),amber=(214,120,20),halat=(58,54,50)).items()): koy(ad,np.float32(c[::-1])*(1+gur(110,110,4,.5)),1300+(i%6)*116,FH+74+(i//6)*116)
cv2.imwrite(K+'T_DV_Vinc.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Vinc'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def fu(P): p=(proj(np.array(P,float))-(OX,OY))*SK;return [(min(max(a,1),FW-2)/2048,min(max(b,1),FH-2)/2048) for a,b in p]
def ara(a,b,n): return [np.array(a,float)*(1-i/n)+np.array(b,float)*i/n for i in range(n+1)]
def yuz(P,uv=None): uv=uv or fu(P);q(P,uv)
def iki(P,uv=None):                                              # sol yan (+y) resimden, sağ yan aynası. P dışarıdan bakınca saatin tersi
    P=[tuple(p) for p in P];uv=uv or fu(P);q(P,uv);R_=[(a,-b,c) for a,b,c in P];q(R_[::-1],uv[::-1])
def yan(x0,x1,z0,z1,y,n=6,k=2,Z0=None):                          # düz sol yüz: x0 arka, x1 ön
    for i in range(n):
        for j in range(k): a,b=x1+(x0-x1)*i/n,x1+(x0-x1)*(i+1)/n;c,d=z0+(z1-z0)*j/k,z0+(z1-z0)*(j+1)/k;iki([(a,y,c),(b,y,c),(b,y,d),(a,y,d)])
def ust(x0,x1,y,z,ad): q([(x0,-y,z),(x1,-y,z),(x1,y,z),(x0,y,z)],[bol(ad,*v) for v in((0,0),(1,0),(1,1),(0,1))])
def ark(x,y,z0,z1,ad): q([(x,y,z0),(x,-y,z0),(x,-y,z1),(x,y,z1)],[bol(ad,*v) for v in((0,1),(1,1),(1,0),(0,0))])
def bit(ad,o=(0,0,0)): V[:]=[(a-o[0],b-o[1],c-o[2]) for a,b,c in V];fbx(ad);V.clear();F.clear();U.clear();M.clear()
# ================= taşıyıcı
Ys=1.45;KB=[(.66,.84,2.40),(1.03,.84,2.45),(1.25,.84,2.42),(1.56,.83,2.32),(1.79,.83,2.26),(2.50,.82,2.12),(2.64,.82,2.02)]     # z, arka x, ön x
for (z,b,o),(z2,b2,o2) in zip(KB,KB[1:]):
    a,c=ara((o,Ys,z),(b,Ys,z),4),ara((o2,Ys,z2),(b2,Ys,z2),4);[iki([a[i],a[i+1],c[i+1],c[i]]) for i in range(4)]
    a,c=ara((o,-Ys,z),(o,Ys,z),8),ara((o2,-Ys,z2),(o2,Ys,z2),8);[yuz([a[i],a[i+1],c[i+1],c[i]]) for i in range(8)]
ust(.82,2.02,Ys,2.66,'sari');ark(.84,Ys,1.7,2.65,'sari')
for a,b in zip(ara((2.50,-1.47,.88),(2.50,1.47,.88),8),ara((2.50,-1.47,.88),(2.50,1.47,.88),8)[1:]): yuz([a,b,b+(0,0,.36),a+(0,0,.36)])
ku((2.2,0,1.06),(.58,2.93,.35),'celik',{0:None});q([(2.45,-1.4,.66),(2.45,1.4,.66),(-12.1,1.4,.66),(-12.1,-1.4,.66)][::-1],[bol('koyu',.5,.5)]*4)
# motor kapağı ve güverte
yan(-2.13,.76,1.77,2.25,Ys,6,1);ust(-2.13,.80,Ys,2.255,'sari');ark(-2.2,Ys,1.77,2.25,'sari')
yan(-12.05,.95,1.40,1.76,Ys,16,1);ust(-12.05,.95,Ys,1.762,'celik');ark(-12.05,Ys,.7,1.76,'celik')
bo((-1.75,-.55,2.25),(-1.75,-.55,2.85),.17,'pas',12);boru([(-1.75,-.55,2.8),(-1.75,-.55,3.05),(-1.82,-.55,3.2)],.075,'koyu',8);bo((-.10,.45,2.46),(-1.45,.45,2.46),.20,'sari',14)
[bo((x,.45,2.25),(x,.45,2.35),.05,'koyu',6) for x in(-.4,-1.2)];bo((-7.95,0,1.76),(-7.95,0,2.05),1.24,'koyu',28)
# teker yuvası: iki yanda, tekerlerin arasındaki sac
Dg=(0,-1.69,-4.555,-6.22,-8.891,-10.558);rt=.67
for x0,x1 in((.72,.95),(-3.86,-2.42),(-8.16,-6.95),(-12.05,-11.25)): yan(x0,x1,.62,1.40,Ys,2,2)
for x0,x1 in((-2.42,.72),(-6.95,-3.86),(-11.25,-8.16)): iki([(x1,Ys,1.40),(x0,Ys,1.40),(x0,.8,1.40),(x1,.8,1.40)][::-1],[bol('koyu',.5,.5)]*4);iki([(x1,.8,.6),(x0,.8,.6),(x0,.8,1.4),(x1,.8,1.4)],[bol('koyu',.5,.5)]*4)
def teker(x):
    k=26
    for s in(-1,1):
        bo((x,s*.98,rt),(x,s*1.38,rt),rt,'lastik',k);c=lambda r,y,j:(x+r*math.cos(2*math.pi*j/k),y,rt+r*math.sin(2*math.pi*j/k));Rr=[(rt,1.38),(rt*.93,1.425),(rt*.60,1.42),(rt*.40,1.388),(rt*.2,1.40),(.001,1.42)]
        for j in range(k):
            for (r1,ya),(r2,yb) in zip(Rr,Rr[1:]): P=[c(r1,ya,j),c(r2,yb,j),c(r2,yb,j+1),c(r1,ya,j+1)];uv=fu(P) if r1<rt*.99 else [bol('lastik',.5,.5)]*4;P=[(a,s*b,e) for a,b,e in P];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
[teker(x) for x in Dg];[bo((x,-1.,rt),(x,1.,rt),.09,'koyu',8) for x in Dg]
for x in(-3.12,-12.32):                                         # ayaklar: açık durumda, 2,7 m yana
    for s in(-1,1): ku((x,s*2.05,1.0),(.34,1.5,.30),'celik');ku((x,s*2.75,1.0),(.42,.42,.9),'serit');bo((x,s*2.75,.55),(x,s*2.75,.14),.10,'krom',10);bo((x,s*2.75,.14),(x,s*2.75,.05),.34,'celik',16);ku((x,s*2.75,.025),(1.1,1.1,.05),'pas')
for s in(-1,1): bo((1.62,s*1.52,2.45),(1.62,s*1.52,1.95),.09,'koyu',8);boru([(1.5,s*1.44,2.52),(1.62,s*1.52,2.5),(1.62,s*1.52,1.9),(1.4,s*1.44,1.84)],.014,'koyu',5);bo((1.35,s*.7,2.65),(1.35,s*.7,2.84),.085,'amber',12);ku((1.62,s*1.50,.47),(.5,.10,.05),'celik')
q([(-13.4,-1.9,.012),(3.2,-1.9,.012),(3.2,1.9,.012),(-13.4,1.9,.012)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge');bit('SM_DV_VincAlt')
# ================= kule
Zt=[(2.17,2.40),(2.40,2.95),(2.95,3.88)];on=lambda z:-4.62-.02*(z-2.2)-(.22 if z>2.95 else .0)*(z-2.95)/.93
for z,z2 in Zt:                                                  # operatör kabini, solda: y .35-1.45
    a,c=ara((on(z),Ys,z),(-7.28,Ys,z),6),ara((on(z2),Ys,z2),(-7.28,Ys,z2),6);[q([a[i],a[i+1],c[i+1],c[i]],fu([a[i],a[i+1],c[i+1],c[i]])) for i in range(6)]
    a,c=ara((on(z),.35,z),(on(z),Ys,z),4),ara((on(z2),.35,z2),(on(z2),Ys,z2),4);[yuz([a[i],a[i+1],c[i+1],c[i]]) for i in range(4)]
q([(-7.28,.35,3.89),(-4.84,.35,3.89),(-4.84,Ys,3.89),(-7.28,Ys,3.89)],[bol('sari',*v) for v in((0,0),(1,0),(1,1),(0,1))]);q([(-7.28,.35,2.2),(-4.7,.35,2.2),(-4.85,.35,3.89),(-7.28,.35,3.89)],[bol('cam',.5,.5)]*4);q([(-7.28,Ys,2.2),(-7.28,.35,2.2),(-7.28,.35,3.89),(-7.28,Ys,3.89)],[bol('sari',.5,.5)]*4)
xs=np.linspace(-7.28,-10.5,7)
for x,x2 in zip(xs,xs[1:]):
    for z,z2 in((2.36,3.0),(3.0,3.58)): P=[(x,Ys,z),(x2,Ys,z),(x2,Ys,z2),(x,Ys,z2)];q(P,fu(P));q([(a,-b,c) for a,b,c in P][::-1],fu(P)[::-1])
for x0,x1 in((-7.28,-4.95),): P=[(x1,-Ys,2.2),(x0,-Ys,2.2),(x0,-Ys,3.1),(x1,-Ys,3.1)][::-1];q(P,[bol('sari',*v) for v in((0,0),(1,0),(1,1),(0,1))]);q([(x0,-Ys,3.1),(x1,-Ys,3.1),(x1,-.35,3.1),(x0,-.35,3.1)],[bol('sari',.5,.5)]*4);q([(x1,-Ys,2.2),(x1,-.35,2.2),(x1,-.35,3.1),(x1,-Ys,3.1)],[bol('sari',.5,.5)]*4)
q([(-10.5,-Ys,3.58),(-7.28,-Ys,3.58),(-7.28,Ys,3.58),(-10.5,Ys,3.58)],[bol('sari',*v) for v in((0,0),(1,0),(1,1),(0,1))]);ku((-8.1,0,2.16),(7.2,2.86,.16),'koyu');ku((-6.0,-.28,2.6),(1.2,.06,1.0),'celik');ku((-6.0,.28,2.6),(1.2,.06,1.0),'celik')
for x in(-8.7,-9.8): bo((x,-.62,3.9),(x,.62,3.9),.30,'tambur',18);[bo((x,s*.62,3.9),(x,s*.67,3.9),.42,'celik',18) for s in(-1,1)]
ark(-10.5,Ys,2.3,3.58,'sari')
def kutu(x0,x1,z0,z1):                                         # karşı ağırlık
    P=[(x1,Ys,z0),(x0,Ys,z0),(x0,Ys,z1),(x1,Ys,z1)];q(P,fu(P));q([(a,-b,c) for a,b,c in P][::-1],fu(P)[::-1]);ark(x0,Ys,z0,z1,'celik');ark(x1,-Ys,z0,z1,'celik');ust(x0,x1,Ys,z1,'celik')
for z0,z1 in((2.17,2.45),(2.47,3.12),(3.14,3.72),(3.74,4.33)): kutu(-13.38,-11.80,z0,z1)
ku((-11.2,0,2.5),(1.3,1.6,.4),'celik');q([(-13.39,1.2,2.55),(-13.39,-1.2,2.55),(-13.39,-1.2,4.2),(-13.39,1.2,4.2)],[bol('agir',*v) for v in((0,1),(1,1),(1,0),(0,0))])
for s in(-1,1):
    q([(x,s*1.462,z) for x,z in((-12.0,3.18),(-13.2,3.18),(-13.2,4.25),(-12.0,4.25))][::s],[bol('agir',*v) for v in(((0,1),(1,1),(1,0),(0,0)) if s>0 else ((1,1),(0,1),(0,0),(1,0)))][::s])
    boru([(-8.75,s*.62,3.58),(-11.15,s*.62,6.60)],.10,'celik',4);boru([(-11.15,s*.62,6.6),(-11.05,s*.62,3.58)],.07,'celik',4);boru([(-7.35,s*1.85,2.25),(-7.35,s*1.85,3.25),(-11.1,s*1.85,3.25),(-11.1,s*1.85,2.25)],.022,'sari',5);bo((-7.35,s*1.85,2.75),(-11.1,s*1.85,2.75),.016,'sari',5);[bo((x,s*1.85,2.25),(x,s*1.85,3.25),.018,'sari',5) for x in(-8.3,-9.2,-10.2)];ku((-9.2,s*1.65,2.22),(3.9,.42,.05),'celik')
for f in(.25,.5,.75): bo((-8.75-2.4*f,-.62,3.58+3.02*f),(-8.75-2.4*f,.62,3.58+3.02*f),.05,'celik',4)
bo((-11.15,-.72,6.6),(-11.15,.72,6.6),.17,'koyu',14);[bo((-4.9,y,3.9),(-4.9,y,4.05),.06,'krom',8) for y in(.6,1.25)];bit('SM_DV_VincUst',(-7.95,0,2.05))
# ================= bom: menteşe merkezde, +X, 21 m
L_=21.;gen=lambda x:.42+.33*min(x/3.2,1) if x<3.2 else .75-.33*max(0,(x-17.8)/3.2);yk=lambda x:.12+.62*min(x/3.2,1) if x<3.2 else .74-.40*max(0,(x-17.8)/3.2)
X_=list(np.linspace(.6,3.2,3))+list(np.linspace(3.2,17.8,13))[1:]+list(np.linspace(17.8,20.4,3))[1:];K4=lambda x:[(x,s*gen(x),t*yk(x)) for s,t in((1,1),(1,-1),(-1,-1),(-1,1))]
for a,b in zip(X_,X_[1:]): [bo(p,r,.055,'celik',6) for p,r in zip(K4(a),K4(b))]
for i,(a,b) in enumerate(zip(X_,X_[1:])):
    A4,B4=K4(a),K4(b)
    for k in range(4): e=(k+1)%4;bo(A4[k],B4[e],.024,'celik',4) if i%2 else bo(A4[e],B4[k],.024,'celik',4);bo(A4[k],A4[e],.022,'celik',4)
for s in(-1,1): q([(-.25,s*.44,-.25),(1.4,s*.50,-.42),(1.4,s*.50,.42),(-.25,s*.44,.25)][::-s],[bol('celik',*v) for v in((0,0),(1,0),(1,1),(0,1))][::-s]);q([(-.25,s*.41,-.25),(1.4,s*.47,-.42),(1.4,s*.47,.42),(-.25,s*.41,.25)][::s],[bol('koyu',.5,.5)]*4);q([(19.6,s*.48,-.45),(21.5,s*.48,-.55),(21.9,s*.48,.15),(21.2,s*.48,.55),(19.6,s*.48,.50)][::-s],[bol('bas',*v) for v in((0,1),(.7,1),(1,.5),(.8,0),(0,0))][::-s]);q([(19.6,s*.44,-.45),(21.5,s*.44,-.55),(21.9,s*.44,.15),(21.2,s*.44,.55),(19.6,s*.44,.50)][::s],[bol('koyu',.5,.5)]*5)
bo((0,-.5,0),(0,.5,0),.16,'krom',14)
for x,z in((21.1,-.15),(20.7,.35)): [bo((x,y-.05,z),(x,y+.05,z),.36,'koyu',18) for y in(-.27,-.09,.09,.27)]
bit('SM_DV_VincBom')
ku((0,0,-.55),(.50,.62,1.10),'blok',yz={0:'blok',1:'blok',4:'celik',5:'celik'});[bo((0,y-.05,-.25),(0,y+.05,-.25),.33,'koyu',16) for y in(-.2,0,.2)];bo((0,0,-1.1),(0,0,-1.35),.09,'krom',10)
boru([(0,0,-1.35),(0,.06,-1.52),(0,.22,-1.68),(0,.22,-1.90),(0,.05,-2.04),(0,-.14,-1.98),(0,-.22,-1.80)],.075,'pas',10);bo((0,-.22,-1.80),(0,-.23,-1.66),.055,'pas',8,.02);bit('SM_DV_VincKanca')
