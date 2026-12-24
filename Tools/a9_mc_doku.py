# Mars kokpiti (sahibin MarsCockpit kütüphanesi, 24.12.2026): gösterge yüzleri, panel yazıları, palet -> T_MC_Atlas.png (RGBA, 2048).
# Alfa: < .5 metal (pürüz .2+a*.8), >= .5 metal değil (pürüz (a-.5)*2). Yazılar kütüphanenin belgesinden; resimdeki bozuk yazılar kullanılmadı.
import cairocffi as c,math,numpy as np,cv2
N=2048;s=c.ImageSurface(c.FORMAT_ARGB32,N,N);k=c.Context(s);al=np.full((N,N),.5+.62/2,np.float32)
def rgb(h): h=h.lstrip('#');return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def dik(x,y,w,h,r,a=None):
    k.set_source_rgb(*(rgb(r) if isinstance(r,str) else r));k.rectangle(x,y,w,h);k.fill()
    if a is not None: al[int(y):int(y+h),int(x):int(x+w)]=a
def yazi(t,x,y,b,r='#D8D4C6',o=.5,kal=True,dn=0,ar=0):
    tr_=r=='#26241F'
    k.save();k.select_font_face('Barlow Condensed SemiBold' if all(ord(q)<256 for q in t) and not tr_ else 'Barlow Condensed',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_NORMAL);k.set_font_size(b);k.translate(x,y);k.rotate(dn);k.set_source_rgb(*rgb(r))
    w=sum(k.text_extents(q)[4]+ar for q in t)-ar;q0=-w*o
    for q in t: k.move_to(q0,b*.35);k.show_text(q);q0+=k.text_extents(q)[4]+ar
    k.restore();return w
def cizgi(p,r='#D8D4C6',w=2):
    k.set_source_rgb(*rgb(r));k.set_line_width(w);k.move_to(*p[0]);[k.line_to(*q) for q in p[1:]];k.stroke()
PALET=dict(BOYA=('#5C656E',.5+.60/2),KOYU=('#2E3238',.5+.55/2),ALU=('#B4B8BB',.18),ALUK=('#4A4E54',.26),SIYAH=('#1A1918',.5+.36/2),LASTIK=('#202124',.5+.82/2),KUMAS=('#2B2C2B',.5+.92/2),KAPITONE=('#8E8878',.5+.93/2),KREM=('#1F2022',.5+.42/2),DERI=('#1C1D1F',.5+.38/2),KIRMIZI=('#A32222',.5+.40/2),SARI=('#C99A18',.5+.60/2),TUS=('#36363A',.5+.5/2),BEZ=('#A39B87',.5+.95/2),ZEMIN=('#3A3F42',.5+.85/2),KAYIS=('#6B5A38',.5+.9/2),BEYAZ=('#C9C6BB',.5+.55/2),ALUM=('#8D9296',.30),DIS=('#8A7A68',.5+.9/2))
# palet: alt sağda 32'lik kareler
PX={}
for i,(ad,(r,a)) in enumerate(PALET.items()): x,y=1536+(i%16)*32,256+(i//16)*32;dik(x,y,32,32,r,a);PX[ad]=((x+16)/N,1-(y+16)/N)
# --- sekiz gösterge, 384'er piksel. -135..+135 derece
D=384
def kadran(n,ad,birim,say,ara,alt=0,bant=(),yaz=None):
    x,y=(n%4)*D+D/2,(n//4)*D+D/2;R=D/2;dik(x-R,y-R,D,D,'#141517',.5+.7/2)
    for a,b,r in bant: k.set_source_rgb(*rgb(r));k.set_line_width(11);k.arc(x,y,R*.90,math.radians(a-90),math.radians(b-90));k.stroke()
    m=len(say)-1
    for i in range(m*ara+1):
        a=math.radians(-135+270*i/(m*ara)-90);u=i%ara==0;r1=R*(.80 if u else .87);cizgi([(x+math.cos(a)*r1,y+math.sin(a)*r1),(x+math.cos(a)*R*.95,y+math.sin(a)*R*.95)],w=5 if u else 2.2)
    for i,t in enumerate(say): a=math.radians(-135+270*i/m-90);yazi(t,x+math.cos(a)*R*.66,y+math.sin(a)*R*.66,38)
    yazi(ad,x,y-R*.27,27,ar=1);yazi(birim,x,y+R*.32,25)
kadran(0,'ALTITUDE','m x 1000',['0','1','2','3','4','5'],10,bant=[(-135,-118.8,'#C98A1C')])
kadran(1,'VERTICAL SPEED','m/s',['-150','-120','-90','-60','-30','0','+30'],6)
kadran(3,'THRUST','% OF 400 kN',['0','20','40','60','80','100'],10)
kadran(4,'OUTSIDE PRESSURE','mbar',['0','2','4','6','8','10','12'],4)
kadran(5,'OUTSIDE TEMP','\u00b0C',['-140','-110','-80','-50','-20','10','40'],6,bant=[(-135,-45,'#3C6E9E'),(105,135,'#C98A1C')])
kadran(7,'PROPELLANT','%',['0','20','40','60','80','100'],10,bant=[(-135,-102.6,'#B32626')])
def bos(n): x,y=(n%4)*D+D/2,(n//4)*D+D/2;dik(x-D/2,y-D/2,D,D,'#141517',.5+.7/2);return x,y,D/2
x,y,R=bos(2)                                                    # yatay hız: çapraz ibreler
for g in range(-6,7): u=R*.13*g;w=5 if g%2==0 else 2.2;l=16 if g%2==0 else 9;cizgi([(x+u,y-l),(x+u,y+l)],w=w);cizgi([(x-l,y+u),(x+l,y+u)],w=w)
cizgi([(x-R*.80,y),(x+R*.80,y)],w=2);cizgi([(x,y-R*.80),(x,y+R*.80)],w=2);k.set_source_rgb(*rgb('#4E8E4A'));k.set_line_width(5);k.rectangle(x-R*.045,y-R*.045,R*.09,R*.09);k.stroke()
for t,a,b in(('60',.88,0),('60',-.88,0),('60',0,.88),('60',0,-.88)): yazi(t,x+a*R,y+b*R,26)
yazi('HORIZONTAL',x-R*.44,y-R*.50,27,ar=1);yazi('SPEED',x+R*.40,y-R*.50,27,ar=1);yazi('m/s',x+R*.45,y+R*.45,25)
x,y,R=bos(6)                                                    # rüzgâr gülü (araca göre) ve hız halkası
for i in range(36): a=math.radians(i*10-90);u=i%3==0;cizgi([(x+math.cos(a)*R*(.82 if u else .88),y+math.sin(a)*R*(.82 if u else .88)),(x+math.cos(a)*R*.95,y+math.sin(a)*R*.95)],w=5 if u else 2.2)
for t,a in(('NOSE',0),('R',90),('TAIL',180),('L',270)): b=math.radians(a-90);yazi(t,x+math.cos(b)*R*.66,y+math.sin(b)*R*.66,30)
yazi('WIND FROM',x,y+R*.30,26,ar=1)
# --- durum küresi (512x256): üst açık, alt koyu; 10 derecede çizgi
X,Y,W,H=1536,0,512,256;dik(X,Y,W,H/2,'#B9B6AB',.5+.6/2);dik(X,Y+H/2,W,H/2,'#1D1D1F',.5+.6/2)
for e in range(-80,81,10):
    y=Y+H/2-e/180*H;r='#1D1D1F' if e>0 else '#D8D4C6'
    for a in range(0,360,30): x=X+a/360*W;l=W/36 if e%30 else W/24;cizgi([(x-l*.5,y),(x+l*.5,y)] if x>X else [(x,y),(x+l*.5,y)],r,1.4)
    if e%30==0 and e: [yazi(str(abs(e)),X+a/360*W+16,y-6,11,r) for a in range(0,360,30)]
for a in range(0,360,30): x=max(X+1,X+a/360*W);cizgi([(x,Y),(x,Y+H/2)],'#1D1D1F',1.2);cizgi([(x,Y+H/2),(x,Y+H)],'#D8D4C6',1.2)
cizgi([(X,Y+H/2),(X+W,Y+H/2)],'#C26A1E',3)
# --- ana panel 244 x 52 cm -> 2048 x 436
Q=2048/244.;PY=768
def panel(x,y,w,h,r='#5C656E'): dik(x,y,w,h,r,.5+.62/2)
panel(0,PY,2048,436)
def ana(a,b): return (a+122)*Q,PY+(52-b)*Q                      # a: sağa cm, b: alttan cm
def etiket(t,a,b,b2=1.9): yazi(t,*ana(a,b),b2*Q,ar=1.2)
def oluk(a0,a1,b0,b1):                                          # panel parçalarının arası
    p,q=ana(a0,b1),ana(a1,b0);k.set_source_rgb(.16,.18,.2);k.set_line_width(3);k.rectangle(p[0],p[1],q[0]-p[0],q[1]-p[1]);k.stroke()
PARCA=((-103,-28,1,51),(28,103,1,51),(-26,26,1,51))
for r in PARCA: oluk(*r)
etiket('LANDING RADAR',41.5,42.6);etiket('TERRAIN MAP',66.5,42.6);etiket('FLIGHT PATH',91.5,42.6)

def sira(ad,a0,b,L,ara,ust=3.0):
    a1=a0+ara*(len(L)-1);p,q=ana(a0-ara*.42,b+ust+1.4),ana(a1+ara*.42,b+ust+1.4);cizgi([(p[0],p[1]+9),(p[0],p[1]),(q[0],q[1]),(q[0],q[1]+9)],w=2);w=yazi(ad,(p[0]+q[0])/2,p[1],0.1);dik((p[0]+q[0])/2-len(ad)*4.6-6,p[1]-9,len(ad)*9.2+12,18,'#5C656E');yazi(ad,(p[0]+q[0])/2,p[1],17,ar=1)
    for i,t in enumerate(L): x,y=ana(a0+i*ara,b);yazi(t,x,y-ust*Q*.92,12.5);yazi('OFF',x,y+ust*Q*.95,10,'#B9B6AA')
SIRA=[('ENGINE VALVES',-99,6.4,['FUEL A','FUEL B','OXID A','OXID B'],5.0),('LEGS',-75,6.4,['LOCK 1','LOCK 2','LOCK 3'],5.0),('RADAR',49.8,45.2,['POWER','BEAM','TEST'],4.2),('PUMPS',74.8,45.2,['COOL A','COOL B','WATER'],4.2)]
[sira(*z) for z in SIRA]
def levha(a,b,w,h,L,r='#C9C2AE',t='#26241F'):
    x,y=ana(a,b);dik(x-w*Q/2,y-h*Q/2,w*Q,h*Q,r,.24);[yazi(q,x,y-h*Q/2+h*Q*(i+.5)/len(L),h*Q/len(L)*.72,t,ar=.6) for i,q in enumerate(L)]
# baş üstü 190 x 60 -> 1216 x 384 ; sigortalar 88 x 60 -> 640 x 436 ; yan paneller 92 x 32 -> 736 x 256
OY=PY+440;Q2=1216/190.;panel(0,OY,1216,384)
GR=['CABIN LIGHTS','CABIN AIR','WATER','POWER A','POWER B','RADIO','HEATERS']
for i,t in enumerate(GR):
    x0=(8+i*26)*Q2;w=22*Q2;y0=OY+30;yazi(t,x0+w/2,y0,17,ar=1);cizgi([(x0,y0+22),(x0,y0+14),(x0+w*.02,y0+14)],w=2);cizgi([(x0,y0+14),(x0+w,y0+14),(x0+w,y0+22)],w=2)
    for j in range(2):
        for q in range(3): yazi(str(q+1),x0+(3+q*8)*Q2,y0+(17+j*24)*Q2,13);yazi('ON',x0+(3+q*8)*Q2,y0+(5+j*24)*Q2,11)
yazi('OVERHEAD PANEL   NOT USED DURING LANDING',608,OY+366,15,ar=2)
BX=1216;panel(BX,OY,832,384);Qb=832/110.
yazi('CIRCUIT BREAKERS',BX+416,OY+20,22,ar=2)
for i,t in enumerate(['MAIN A','MAIN B','PUMPS','VALVES','RADAR','RADIO','LAMPS','HEAT']): yazi(t,BX+60,OY+(8.5+i*5.4)*Qb,15,o=0) if 0 else yazi(t,BX+8,OY+(8.5+i*5.4)*Qb,15,o=0)
SY=OY+388;panel(0,SY,736,256);panel(740,SY,736,256)
yazi('STATUS',368,SY+22,22,ar=2);yazi('CREW COMMUNICATION',740+368,SY+22,22,ar=2)
for i,t in enumerate(['VOLUME','EARTH','CREW','HANDSET']): yazi(t,740+(12+i*22)*8,SY+88,17,ar=1)
# gaz ölçeği (34x44 -> 272x352? dar şerit), uyarı çizgisi, tabelalar, tuş takımı
TX=1480
panel(TX,SY,280,256,'#8D9296');al[int(SY):int(SY+256),TX:TX+280]=.30
for i in range(12): y=SY+236-i*19.6;cizgi([(TX+110,y),(TX+(170 if i%2==0 else 140),y)],'#1D1D1F',3);i%2 or yazi(str(i*10),TX+205,y,22,'#1D1D1F')
for i in range(-2,14): k.save();k.rectangle(TX+4,SY+4,40,248);k.clip();k.set_source_rgb(*rgb('#C99A18' if i%2 else '#1D1D1F'));k.move_to(TX,SY+i*22);k.line_to(TX+44,SY+i*22-40);k.line_to(TX+44,SY+i*22-18);k.line_to(TX,SY+i*22+22);k.fill();k.restore()
HX=1764;dik(HX,SY,284,60,'#141517',.5+.6/2);yazi('AETHER9',HX+142,SY+20,34);yazi('A9-MDV-1042-R03',HX+142,SY+46,17)
for i in range(12): k.save();k.rectangle(HX,SY+64,284,40);k.clip();k.set_source_rgb(*rgb('#C99A18' if i%2 else '#1D1D1F'));x=HX-30+i*28;k.move_to(x,SY+104);k.line_to(x+28,SY+104);k.line_to(x+58,SY+64);k.line_to(x+30,SY+64);k.fill();k.restore()
dik(HX,SY+108,284,36,'#A32222',.5+.5/2);yazi('ABORT   F',HX+142,SY+126,28,'#F0E9DA',ar=3)
# tuşlar 5x4, 56'şar piksel
TT=['VERB','7','8','9','CLR','NOUN','4','5','6','PRO','+','1','2','3','KEY','-','0','.','ENT','RSET']
for i,t in enumerate(TT): x,y=1536+(i%5)*56,330+(i//5)*56;dik(x,y,54,54,'#36363A',.5+.5/2);yazi(t,x+27,y+27,26 if len(t)<2 else 17)
LX,LY=1824,330;dik(LX,LY,150,200,'#DDD6C2',.5+.9/2);yazi('MDV-04 ARES',LX+75,LY+13,15,'#26241F',ar=1);yazi('\u0130N\u0130\u015e L\u0130STES\u0130',LX+75,LY+30,15,'#26241F',ar=1);cizgi([(LX+10,LY+41),(LX+140,LY+41)],'#26241F',1.2)
for i,t in enumerate(['ITV-01 AYRILMA','PARA\u015e\u00dcT: YOK','\u0130T\u0130\u015e: 400 kN MAX','YAKIT: 8 TON','AYAKLAR K\u0130L\u0130TL\u0130','HIZ 3 m/s ALTI','LAMBA: CONTACT']): k.set_source_rgb(*rgb('#26241F'));k.set_line_width(1.2);k.rectangle(LX+12,LY+52+i*20,10,10);k.stroke();yazi(t,LX+29,LY+57+i*20,13,'#26241F',o=0);i<1 and cizgi([(LX+13,LY+57),(LX+17,LY+61),(LX+25,LY+49)],'#2F4F8F',2)
PX_,PY_=1480,540;dik(PX_,PY_,0,0,'#A98444')
LEV=(1536,556,284,84);dik(*LEV,'#A98444',.24);yazi("BU K\u00dcRE 1969'DA AY'A G\u0130TT\u0130.",LEV[0]+142,LEV[1]+25,25,'#1E1912',ar=.8);yazi('\u015e\u0130MD\u0130 YEN\u0130DEN U\u00c7UYOR.',LEV[0]+142,LEV[1]+59,25,'#1E1912',ar=.8)
YK=dict(LEV=LEV,LISTE=(LX,LY),SIRA=SIRA,PALET=PX,N=N,D=D,PY=PY,OY=OY,SY=SY,BX=BX,TX=TX,HX=HX,KURE=(1536,0,512,256),TUS=(1536,330,56))
if __name__=='__main__':
    b=np.ndarray((N,N,4),np.uint8,buffer=s.get_data()).copy()
    n=cv2.GaussianBlur(np.random.default_rng(4).normal(0,1,(N,N)).astype(np.float32),(0,0),1.2)*2.2
    b[:,:,:3]=np.clip(b[:,:,:3]+n[:,:,None],0,255);
    # yıpranma: boya yalnız panel kenarında, parça arasında ve elin gidip geldiği yerde kalkar; altından astar, en derinde alüminyum çıkar
    R_=np.random.default_rng(12);bl=lambda g:cv2.GaussianBlur(R_.normal(0,1,(N,N)).astype(np.float32),(0,0),g);nz=lambda a:(a-a.mean())/a.std()
    gr=nz(bl(2.2))*.6+nz(bl(6.))*.5+nz(bl(22.))*.45
    pn_=np.zeros((N,N),np.uint8)
    for x,y,w,h in((0,PY,2048,436),(0,OY,1216,384),(BX,OY,832,384),(0,SY,736,256),(740,SY,736,256)): pn_[int(y):int(y+h),int(x):int(x+w)]=1
    renk=np.array([0x6E,0x65,0x5C],np.float32);boya=(np.abs(b[:,:,:3].astype(np.float32)-renk).max(2)<16)&(pn_>0)            # yalnız boyalı yüzey: yazı ve kadran sağlam kalır
    kn=np.zeros((N,N),np.uint8);kn[int(PY):int(PY+436),:]=0
    for a0,a1,b0,b1 in PARCA: p,q=ana(a0,b1),ana(a1,b0);cv2.rectangle(kn,(int(p[0]),int(p[1])),(int(q[0]),int(q[1])),1,2)
    for x,y,w,h in((0,OY,1216,384),(BX,OY,832,384),(0,SY,736,256),(740,SY,736,256)): cv2.rectangle(kn,(int(x)+2,int(y)+2),(int(x+w)-3,int(y+h)-3),1,2)
    for ad_,a0,b0,L_,ar_ in SIRA:
        for k_ in range(len(L_)): p=ana(a0+k_*ar_,b0);cv2.circle(kn,(int(p[0]),int(p[1])),5,1,-1)
    uz=cv2.distanceTransform(1-kn,cv2.DIST_L2,5);es=2.35-1.75*np.exp(-uz/9.);as_=boya&(gr>es);der=boya&(gr>es+.38)
    as_y=cv2.GaussianBlur(as_.astype(np.float32),(0,0),.8)[:,:,None]*boya[:,:,None];b[:,:,:3]=np.clip(b[:,:,:3]*(1-as_y)+np.array([120,150,150],np.float32)*as_y,0,255);b[der,:3]=(182,180,174);al[der]=.22
    kir=np.clip(nz(bl(40.))*.5+.3,0,1)*.13*(pn_>0);b[:,:,:3]=np.clip(b[:,:,:3]*(1-kir[:,:,None]*np.array([1.25,1.05,.85])),0,255)
    b[:,:,3]=np.clip(al*255,0,255);cv2.imwrite('Kaynak_Varliklar/MarsKokpit/Doku/T_MC_Atlas.png',b);cv2.imwrite('/tmp/atlas.jpg',cv2.resize(b[:,:,:3],(1400,1400),interpolation=cv2.INTER_AREA))
