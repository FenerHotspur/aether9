# Yüksek basınçlı helyum/azot tüp römorku (sahibin ek paketi 06) -> Paket/Dis/SM_DV_Romork.fbx + T_DV_Romork.png.  python3 Tools/a9_dv_romork.py
# Kendi ekseni, metre: +x ön (vana dolabı), seyirci -y tarafında; tekerler x=-3,9. Helyum yakıt deposunu basınçlandırır, azot kollardaki havayı süpürür: gerçekte de rampada bu iş için durur.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(im,k,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
S=cv2.imread(G_+'24_kamera_helyum_tanker.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
koy('t0',ac(S,[(862,617),(1268,679),(1268,762),(862,672)],1100,170),0,0);koy('t1',ac(S,[(862,694),(1268,770),(1268,850),(862,756)],1100,170),0,174);koy('t2',ac(S,[(862,776),(1268,866),(1268,942),(862,840)],1100,170),0,348)
def doldur(t,x0,x1,y0,y1): k=np.linspace(0,1,x1-x0)[None,:,None];m=np.zeros(t.shape[:2],'f');m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),2)[...,None];r=t.copy();r[y0:y1,x0:x1]=t[y0:y1,max(x0-8,0):x0].mean(1,keepdims=True)*(1-k)+t[y0:y1,x1:x1+8].mean(1,keepdims=True)*k+gur(y1-y0,x1-x0,1.,3);t[:]=t*(1-m)+r*m
def yaz(t,x,y,s,b,c=(46,48,50),Q=4): im=Image.new('L',(t.shape[1]*Q,t.shape[0]*Q),0);ImageDraw.Draw(im).text((x*Q,y*Q),s,font=F_(b*Q),fill=255,anchor='mm');a=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f')[...,None]/255*.85;t[:]=t*(1-a)+np.float32(c[::-1])*a
f=ac(S,[(1434,747),(1656,705),(1657,962),(1437,993)],520,600).astype('f');doldur(f,18,150,28,150);doldur(f,14,222,150,330);yaz(f,120,92,'CAPE HALCYON',34);yaz(f,120,150,'HELIUM  NITROGEN',30);yaz(f,120,190,'HIGH PRESSURE GAS',26,(150,34,28));yaz(f,120,226,'NO SMOKING',26,(150,34,28));koy('dolap',f,1104,0)
g=ac(S,[(1373,722),(1431,747),(1434,992),(1373,964)],170,600).astype('f');doldur(g,12,140,110,240);koy('dolyan',g,1628,0);koy('arka',ac(S,[(738,640),(804,617),(804,834),(740,815)],240,560),1804,0);koy('sasi',ac(S,[(918,862),(1262,938),(1262,972),(918,896)],1100,110),0,522);koy('teker',ac(S,[(786,888),(868,892),(868,1020),(786,1012)],260,260),1104,604)
koy('beyaz',np.float32((196,206,208))+gur(300,300,1.1,8)+gur(300,300,20,130),1368,604);koy('kapak',ac(S,[(1656,730),(1700,738),(1700,958),(1656,985)],120,560),1672,604)
for i,(ad,c) in enumerate(dict(siyah=(34,34,35),celik=(130,134,136),koyu=(62,62,60),sari=(206,120,30),lastik=(38,37,36),kirmizi=(170,34,26)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.3)),i*94,640)
cv2.imwrite(K+'T_DV_Romork.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Romork'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def tup(y,z,r,ad,x0=-3.9,x1=4.3,k=18):
    kes=[(x0-.32,.10),(x0-.24,.55),(x0-.10,.88),(x0,1.),(x1,1.),(x1+.10,.88),(x1+.24,.55),(x1+.32,.10)];ux=lambda x:min(max((x-x0)/(x1-x0),0),1)
    for (xa,ra),(xb,rb) in zip(kes,kes[1:]):
        for j in range(k):
            a0,a1=2*math.pi*j/k,2*math.pi*(j+1)/k;v=lambda a:.5-.5*math.sin(a) ;P=lambda x,q_,a:(x,y-r*q_*math.cos(a),z+r*q_*math.sin(a));m=lambda x:ux(x)
            q([P(xa,ra,a0),P(xb,rb,a0),P(xb,rb,a1),P(xa,ra,a1)],[bol(ad,m(xa),v(a0)),bol(ad,m(xb),v(a0)),bol(ad,m(xb),v(a1)),bol(ad,m(xa),v(a1))])
r=.36;Z=[2.98,2.22,1.46]
for i,z in enumerate(Z): [tup(y,z,r,'t%d'%i) for y in(-.80,0,.80)]
for x in(-3.2,3.4):
    for y in(-1.2,1.2): bo((x,y,.95),(x,y,3.3),.045,'beyaz',5)
    for z in(3.36,2.6,1.84): bo((x,-1.2,z),(x,1.2,z),.045,'beyaz',5)
    [bo((x,y+.37*math.cos(t0),z+.375*math.sin(t0)),(x,y+.375*math.cos(t0+.6),z+.375*math.sin(t0+.6)),.022,'celik',4) for y in(-.8,) for z in Z for t0 in np.arange(1.4,4.8,.6)]
for y in(-.9,.9): ku((.3,y,.92),(11.6,.14,.26),'sasi')
ku((.3,0,1.05),(11.4,1.7,.05),'koyu')
ku((-5.0,0,2.25),(1.0,2.35,2.35),'arka',yz={4:'beyaz',5:'koyu'});ku((-5.7,0,1.05),(.5,2.4,.12),'beyaz')
ku((5.35,0,2.2),(1.3,2.35,2.3),'dolyan',yz={0:'dolap',4:'beyaz',5:'koyu'});q([(6.0,1.17,1.1),(6.75,1.45,1.1),(6.75,1.45,3.3),(6.0,1.17,3.3)],[bol('kapak',*v) for v in((0,1),(1,1),(1,0),(0,0))]);ku((6.5,0,1.0),(1.3,2.5,.12),'beyaz')
for x,y in((-5.2,-1.0),(5.2,-1.0),(5.6,1.0)): bo((x,y,3.36),(x,y,3.52),.07,'sari',10)
for x in(-4.6,-3.25):
    for s in(-1,1):
        bo((x,s*.62,.52),(x,s*1.20,.52),.52,'lastik',26);yy=s*1.205;q([(x+.50*math.cos(2*math.pi*j/26)*-s,yy,.52+.50*math.sin(2*math.pi*j/26)) for j in range(26)][::1],[bol('teker',.5-.47*math.cos(2*math.pi*j/26),.5-.47*math.sin(2*math.pi*j/26)) for j in range(26)])
        a=[(x+.62*math.cos(t),.55+.62*math.sin(t)) for t in np.linspace(.25,math.pi-.25,8)]
        for (xa,za),(xb,zb) in zip(a,a[1:]): q([(xa,s*.6,za),(xa,s*1.26,za),(xb,s*1.26,zb),(xb,s*.6,zb)],[bol('celik',.5,.5)]*4)
    bo((x,-.7,.52),(x,.7,.52),.09,'koyu',8)
for s in(-1,1): bo((4.2,s*.85,.1),(4.2,s*.85,.95),.07,'koyu',6);ku((4.2,s*.85,.05),(.36,.36,.10),'koyu');bo((4.2,s*.85,.55),(3.3,s*.4,.9),.03,'celik',5)
bo((4.2,-.85,.5),(4.2,.85,.5),.03,'celik',5);q([(-6.6,-1.9,.02),(7.2,-1.9,.02),(7.2,1.9,.02),(-6.6,1.9,.02)],[(0,0),(1,0),(1,1),(0,1)],'TN_Golge');fbx('SM_DV_Romork')
