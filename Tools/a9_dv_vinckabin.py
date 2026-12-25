# Vinç operatörünün kabini (sahibin tanker ve vinç paketi 05-06), kaldırma yükleri ve halat -> Paket/Dis/SM_DV_{VincKabin,VincKol,Halat,Yuk1,Yuk2,Yuk3,Santiye}.fbx + T_DV_VincKabin.png.  python3 Tools/a9_dv_vinckabin.py
# Kabin ekseni: kulenin merkezi (SM_DV_VincUst ile aynı). Göstergeler yeniden çizildi: BOOM ANGLE, LOAD, RADIUS, LOAD LIMIT %; oyunda gerçek değeri gösterir. Halat: 1 m, +X boyunca; oyun uzatır.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
kb=open('/home/claude/aether9/Tools/a9_dv_kabin.py',encoding='utf-8').read();exec(kb[kb.index("def ac("):kb.index("S=cv2")]);exec(kb[kb.index("def yaz("):kb.index("yaz(r,780")])
S=cv2.imread(G_+'38_vinc_kabin.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(140,150,146,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
Q=4;W_,H_=1000,260;im=Image.new('RGB',(W_*Q,H_*Q),(146,154,146));d=ImageDraw.Draw(im)
GO=dict(aci=(140,140,96,'BOOM ANGLE','DEG',[0,15,30,45,60,75,90]),yuk=(380,140,96,'LOAD','TONS',[0,5,10,15,20,25,30]),yaricap=(620,140,96,'RADIUS','METRES',[0,4,8,12,16,20,24]),sinir=(860,140,96,'LOAD LIMIT','PERCENT',[0,20,40,60,80,100,120]))
for ad,(x,y,R_,s,b,N) in GO.items():
    C=lambda k,c:d.ellipse([(x-R_*k)*Q,(y-R_*k)*Q,(x+R_*k)*Q,(y+R_*k)*Q],fill=c);C(1.05,(66,66,66));C(1.,(188,190,190));C(.93,(90,92,94));C(.9,(20,21,22));n=len(N)-1
    if ad=='sinir': d.arc([(x-R_*.86)*Q,(y-R_*.86)*Q,(x+R_*.86)*Q,(y+R_*.86)*Q],-225+270*85/120,-225+270*100/120,fill=(214,150,30),width=8*Q);d.arc([(x-R_*.86)*Q,(y-R_*.86)*Q,(x+R_*.86)*Q,(y+R_*.86)*Q],-225+270*100/120,45,fill=(196,40,30),width=8*Q)
    for i in range(n*5+1):
        t=math.radians(225-270*i/(n*5));u=i%5==0;k0=.66 if u else .74;d.line([((x+R_*k*math.cos(t))*Q,(y-R_*k*math.sin(t))*Q) for k in(k0,.84)],fill=(226,224,208),width=(2 if u else 1)*Q)
        if u: d.text(((x+R_*.51*math.cos(t))*Q,(y-R_*.51*math.sin(t))*Q),str(N[i//5]),font=F_(17*Q),fill=(230,228,214),anchor='mm')
    d.text((x*Q,(y+R_*.40)*Q),b,font=F_(12*Q),fill=(226,224,208),anchor='mm');d.rectangle([(x-74)*Q,12*Q,(x+74)*Q,34*Q],fill=(28,29,30));d.text((x*Q,23*Q),s,font=F_(18*Q),fill=(214,212,200),anchor='mm')
t=np.asarray(im.resize((W_,H_),Image.LANCZOS))[:,:,::-1].astype('f')+gur(H_,W_,1.1,6)+gur(H_,W_,16,60);as_=gur(H_,W_,2.4,4.6)>2.2;t=np.where(as_&(t.mean(2,keepdims=True)>110),np.float32((52,72,96)),t);koy('panel',t,0,0)
im=Image.new('RGB',(700*2,440*2),(24,24,23));d=ImageDraw.Draw(im);d.rectangle([10,10,1389,869],outline=(178,150,84),width=6);d.text((700,64),'CAPE HALCYON  HEAVY LIFT',font=F_(66),fill=(196,168,98),anchor='mm');d.text((700,138),'MOBILE CRANE MC-1200   21 M BOOM',font=F_(48),fill=(196,168,98),anchor='mm')
cap=lambda r:min(150.,150*3.0/max(r-1.45,.5)**1.18)
for i,r_ in enumerate((5,6,8,10,12,14,16,18,20,22)): x=190+(i//5)*680;y=290+(i%5)*92;d.text((x,y),'%d M'%r_,font=F_(56),fill=(196,168,98),anchor='mm');d.text((x+280,y),'%.1f T'%cap(r_),font=F_(56),fill=(220,196,130),anchor='mm')
[d.text((190+k*680+o,212),s,font=F_(38),fill=(150,128,74),anchor='mm') for k in(0,1) for o,s in((0,'RADIUS'),(280,'LOAD LIMIT'))];d.text((700,790),'ON OUTRIGGERS. STOP WHEN THE WIND IS ABOVE 9 M/S.',font=F_(36),fill=(196,168,98),anchor='mm');t=np.asarray(im.resize((700,440),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(440,700,5,.8));koy('tablo',t,1004,0)
koy('konsol',ac(S,[(1170,960),(1830,880),(2120,1180),(1330,1370)],800,420),0,264);koy('duvar',ac(S,[(1560,760),(1850,770),(1860,860),(1560,840)],400,200),804,444);koy('telsiz',ac(S,[(1445,660),(1790,645),(1790,745),(1455,775)],400,130),1208,444);koy('zem',ac(S,[(560,1220),(880,1220),(880,1420),(560,1420)],400,300),1612,444)
for i,(ad,c) in enumerate(dict(yesil=(142,152,142),siyah=(28,28,28),celik=(120,122,120),kirmizi=(120,30,30),sari=(206,140,40),koyu=(48,50,50),turuncu=(236,110,40),pas=(116,80,56),beton=(150,148,138),ahsap=(150,118,78),govde=(150,60,40)).items()): koy(ad,np.float32(c[::-1])*(1+gur(110,110,4,.45)),(i%16)*116,770)
cv2.imwrite(K+'T_DV_VincKabin.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_VincKabin'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
UV4=((0,1),(1,1),(1,0),(0,0));Y0,Y1=.37,1.43;XF=3.30
# --- kabin
q([(1.0,Y1,.16),(1.0,Y0,.16),(XF,Y0,.16),(XF,Y1,.16)],[bol('zem',*v) for v in UV4])
q([(2.86,Y1,.80),(2.86,Y0,.80),(2.98,Y0,1.08),(2.98,Y1,1.08)],[bol('panel',*v) for v in UV4]);q([(2.98,Y1,1.08),(2.98,Y0,1.08),(XF-.06,Y0,1.10),(XF-.06,Y1,1.10)],[bol('yesil',.5,.5)]*4);q([(3.05,Y1,.16),(3.05,Y0,.16),(2.88,Y0,.80),(2.88,Y1,.80)],[bol('koyu',.5,.5)]*4)
ku((2.35,.50,.46),(.86,.24,.56),'yesil',yz={4:'konsol'});ku((2.35,1.33,.46),(.86,.18,.56),'yesil')
q([(3.0,Y0,.16),(1.0,Y0,.16),(1.0,Y0,.98),(3.0,Y0,.98)],[bol('duvar',*v) for v in((1,1),(0,1),(0,0),(1,0))]);q([(1.0,Y1,.16),(3.2,Y1,.16),(3.2,Y1,.90),(1.0,Y1,.90)],[bol('duvar',*v) for v in UV4]);q([(2.72,Y0+.012,.62),(1.98,Y0+.012,.62),(1.98,Y0+.012,.97),(2.72,Y0+.012,.97)][::1],[bol('tablo',*v) for v in((0,1),(1,1),(1,0),(0,0))])
q([(1.0,Y0,.16),(1.0,Y1,.16),(1.0,Y1,1.84),(1.0,Y0,1.84)],[bol('yesil',.5,.5)]*4);q([(1.0,Y0,1.84),(1.0,Y1,1.84),(3.10,Y1,1.84),(3.10,Y0,1.84)],[bol('koyu',.5,.5)]*4)
for y in(Y0,Y1): bo((XF,y,1.0),(3.10,y,1.84),.032,'yesil',7);bo((XF,y,.16),(XF,y,1.0),.03,'yesil',6);bo((2.25,y,.95),(2.25,y,1.84),.028,'yesil',6);bo((1.0,y,1.84),(3.10,y,1.84),.034,'yesil',6);bo((1.0,y,.96),(XF,y,.98),.024,'siyah',6)
bo((3.10,Y0,1.84),(3.10,Y1,1.84),.034,'yesil',6);bo((XF,Y0,1.0),(XF,Y1,1.0),.026,'siyah',6);bo((3.29,.80,1.02),(3.20,.62,1.46),.006,'koyu',4);ku((3.04,.56,1.19),(.16,.26,.11),'siyah',yz={1:'telsiz'});boru([(2.95,.66,1.16),(2.88,.68,1.06),(2.86,.70,.98),(2.90,.72,.92)],.006,'siyah',5)
ku((1.62,.9,.42),(.46,.50,.12),'koyu');ku((1.36,.9,.86),(.12,.48,.70),'koyu');bit('SM_DV_VincKabin')
for i in range(4): ku((0,0,.012+i*.016),(.10-i*.016,.10-i*.016,.014),'siyah')
bo((0,0,.05),(0,0,.30),.0075,'celik',8);bo((0,0,.29),(0,0,.345),.026,'kirmizi',14,.024);bit('SM_DV_VincKol')
bo((0,0,0),(1,0,0),.016,'koyu',6);bit('SM_DV_Halat')
# --- yükler: merkez, kancanın takıldığı nokta (üstte); z aşağı eksi
def sapan(P,h):                                                  # dört kollu sapan
    for p in P: bo((0,0,0),p,.013,'koyu',5)
    bo((0,-.03,0),(0,.03,0),.07,'celik',12)
sapan([(sx*2.2,sy*.45,-2.0) for sx in(-1,1) for sy in(-1,1)],2);[ku((0,-.5+j*.25,-2.12-k*.24),(6.0,.20,.22),'pas') for j in range(5) for k in range(3)];[ku((sx*2.2,0,-2.42),(.06,1.36,.86),'koyu') for sx in(-1,1)];bit('SM_DV_Yuk1')    # çelik kiriş demeti: 15 kiriş, 4,2 t
sapan([(sx*1.2,sy*.9,-1.7) for sx in(-1,1) for sy in(-1,1)],2);ku((0,0,-2.65),(2.6,2.0,1.9),'ahsap');[ku((sx*1.0,0,-2.65),(.14,2.06,1.96),'pas') for sx in(-1,0,1)];ku((0,0,-3.66),(2.7,2.1,.12),'ahsap');bit('SM_DV_Yuk2')                                              # makine sandığı: 6,8 t
sapan([(sx*1.6,sy*.6,-1.8) for sx in(-1,1) for sy in(-1,1)],2);ku((0,0,-2.55),(4.4,1.6,1.5),'yesil');[ku((x,.81,-2.55),(.5,.02,.9),'koyu') for x in(-1.5,-.7,.7,1.5)];[ku((x,-.81,-2.55),(.5,.02,.9),'koyu') for x in(-1.5,-.7,.7,1.5)];bo((1.2,0,-1.8),(1.2,0,-1.45),.14,'pas',12);ku((0,0,-3.36),(4.5,1.7,.14),'koyu');bit('SM_DV_Yuk3')      # jeneratör: 11,5 t
# --- şantiye: temel, kolonlar, üç hedef alanı (kendi merkezi)
ku((0,0,.03),(9,14,.18),'beton');[(ku((x,y,2.0),(.22,.22,3.9),'govde'),ku((x,y,.14),(.5,.5,.05),'koyu')) for x in(-3.6,3.6) for y in(-6.,0,6.)];[ku((x,0,3.95),(.18,12.2,.24),'govde') for x in(-3.6,3.6)];ku((0,-6.,3.95),(7.2,.18,.24),'govde')
for y in(-3.6,.4,4.4):
    for a,b,c,e in((-3.,y-1.5,3.,y-1.4),(-3.,y+1.4,3.,y+1.5),(-3.,y-1.5,-2.9,y+1.5),(2.9,y-1.5,3.,y+1.5)): q([(a,b,.125),(c,b,.125),(c,e,.125),(a,e,.125)],[bol('sari',.5,.5)]*4)
bit('SM_DV_Santiye');print({k:(round(Y1-(Y1-Y0)*v[0]/W_,4),round(1.08-.28*v[1]/H_,4),round(2.98-.12*v[1]/H_,4),round(v[2]/W_*(Y1-Y0),4)) for k,v in GO.items()})
