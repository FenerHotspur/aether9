# RENKLİ DÜNYA (sahibin 26 Aralık 2026 paketi, resim 04 ve 05): Hangar B'nin kapısından görünen mola bahçesi ve renk kodlu boru köşesi.
# -> Paket/Dis/SM_DV_Bahce.fbx, SM_DV_Borular.fbx + T_DV_Renk.png (1024).  python3 Tools/a9_dv_renk.py     Eksen: ortası 0,0, metre, z yukarı. İşaretler Cape Halcyon.
import bpy,bmesh,math,glob,json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
A=np.zeros((2048,2048,4),'uint8');A[:]=(120,126,130,255);Y={};gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")])
def boya(ad,c,x,y,w=240,h=240,p=175,kir=.05,asin=.10):                     # güneşte biraz solmuş boya; kenarlarında aşınma
    t=np.float32(c[::-1])*(1+gur(h,w,1.2,.06)+gur(h,w,22,1.6*kir/.05*.5));m=np.clip(gur(h,w,3,3.)[...,0]-(1.75-asin),0,1)[...,None];t=t*(1-m)+np.float32((150,156,158))*m;koy(ad,t,x,y,p)
RENK=dict(kirmizi=(206,38,32),beyaz=(238,234,222),turkuaz=(38,164,176),sari=(244,196,44),mavi=(30,92,182),gok=(142,190,220),turuncu=(240,104,28),saksi=(184,88,52),pembe=(232,64,132),kadife=(248,142,20),yaprak=(70,128,38),yaprak2=(104,158,52),celik=(158,164,166),beton=(186,182,170),koyu=(44,46,48),toprak=(84,58,40),begonvil=(214,28,112),krem=(236,222,184))
for i,(k,c) in enumerate(RENK.items()): boya(k,c,(i%8)*250,(i//8)*250,p=120 if k in('kirmizi','mavi','sari','celik') else 200,asin=.35 if k in('kirmizi','mavi','sari') else .0)
im=Image.new('RGB',(900,560),(28,72,150));d=ImageDraw.Draw(im);d.rounded_rectangle([14,14,886,546],26,outline=(240,238,228),width=8);d.rectangle([22,22,878,190],fill=(240,238,228));d.text((450,108),'CAPE HALCYON',font=F_(118),fill=(28,72,150),anchor='mm')
[d.text((450,y),t,font=F_(b),fill=(240,238,228),anchor='mm') for t,y,b in(('SUPPORT YARD  SECTOR 4',256,70),('WATER  NITROGEN  FIRE',344,60))];d.line([250,452,650,452],fill=(240,238,228),width=30);d.polygon([(180,452),(270,398),(270,506)],fill=(240,238,228));koy('levha',np.asarray(im)[:,:,::-1]*(1+gur(560,900,20,.5)*.4),0,760,120)
im=Image.new('RGB',(600,150),(240,238,228));d=ImageDraw.Draw(im);d.text((300,75),'HALCYON GARDEN',font=F_(64),fill=(30,92,120),anchor='mm');koy('bahce',np.asarray(im)[:,:,::-1],920,760,200)
cv2.imwrite(K+'T_DV_Renk.png',cv2.resize(A,(1024,1024),interpolation=cv2.INTER_AREA))
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Renk'"));exec(s_[s_.index("def fbx("):s_.index("fbx('SM_DV_Sokak')")]);UV4=((0,1),(1,1),(1,0),(0,0))
def don(a): c,s=math.cos(a),math.sin(a);return np.array(((c,-s,0),(s,c,0),(0,0,1.)))
def yer(fn,x,y,a=0.,z=0.,*k):
    n=len(V);fn(*k);D=don(a)
    for i in range(n,len(V)): p=D@np.array(V[i]);V[i]=(p[0]+x,p[1]+y,p[2]+z)
def iki(P,ad): u=[bol(ad,*v) for v in UV4][:len(P)];q(P,u);q(P[::-1],u[::-1])
def semsiye(a,b):                                                         # çizgili güneş şemsiyesi: 16 dilim, kenarında sallanan etek
    bo((0,0,0),(0,0,2.52),.024,'beyaz',8);bo((0,0,2.50),(0,0,2.60),.04,'beyaz',8,.01);n=16;c=lambda r,z,j:(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),z)
    for j in range(n):
        ad=(a,b)[j%2]
        for r0,z0,r1,z1 in((.03,2.50,.60,2.38),(.60,2.38,1.18,2.06)): iki([c(r0,z0,j),c(r1,z1,j),c(r1,z1,j+1),c(r0,z0,j+1)],ad)
        m=c(1.19,1.87,j+.5);iki([c(1.18,2.06,j),c(1.19,1.92,j),m,c(1.18,2.06,j+1)],ad);iki([m,c(1.19,1.92,j+1),c(1.18,2.06,j+1)],ad)
        if j%2==0: bo(c(.05,2.20,j),c(.80,2.27,j),.007,'celik',4)
def masa(a,b):
    lat((0,0,0),[(.56,.725,1),(.58,.74,.9),(.58,.765,.6),(.55,.775,.3),(.001,.775,0)],'beton',24);lat((0,0,0),[(.30,0,1),(.28,.03,.8),(.06,.07,.5),(.05,.72,0)],'beton',14);semsiye(a,b)
    for k in range(4):
        t=math.pi/2*k+.4;c,s=math.cos(t),math.sin(t);n=len(V);ku((.92,0,.44),(.30,.95,.05),'gok');[ku((.92,o,.21),(.22,.05,.42),'beton') for o in(-.32,.32)];D=don(t)
        for i in range(n,len(V)): V[i]=tuple(D@np.array(V[i]))
def bank():                                                               # beyaz ve açık mavi çıtalı bank
    for i in range(4): ku((-.17+.115*i,0,.45),(.095,1.7,.03),('gok','beyaz')[i%2])
    for i in range(3): ku((-.27-.035*i,0,.60+.13*i),(.03,1.7,.10),('beyaz','gok')[i%2])
    for s in(1,-1): ku((0,s*.72,.22),(.46,.08,.44),'beyaz');bo((-.22,s*.72,.40),(-.36,s*.72,.94),.03,'beyaz',6)
def cicek(R_,h,z,cic,n,sey=1.):                                           # yapraktan bir küme, üstünde çiçek başları
    for k in range(int(60*sey)):
        t,f=rg.uniform(0,6.283),math.acos(rg.uniform(.02,1));p=np.array((R_*math.sin(f)*math.cos(t),R_*math.sin(f)*math.sin(t),z+h*math.cos(f)))*1.;nn=np.array((math.sin(f)*math.cos(t),math.sin(f)*math.sin(t),math.cos(f)+.3));nn/=np.linalg.norm(nn);a=np.cross(nn,(0,0,1.) if abs(nn[2])<.9 else (1.,0,0));a/=np.linalg.norm(a);b=np.cross(nn,a);w=rg.uniform(.05,.09);r=rg.uniform(0,6.28);a,b=a*math.cos(r)+b*math.sin(r),b*math.cos(r)-a*math.sin(r);iki([tuple(p-a*w*.4-b*w),tuple(p+a*w*.4-b*w*.2),tuple(p+b*w*1.2),tuple(p-a*w*.6+b*w*.1)],('yaprak','yaprak2')[k%2])
    for k in range(n):
        t,f=rg.uniform(0,6.283),math.acos(rg.uniform(.12,1));p=(1.10*R_*math.sin(f)*math.cos(t),1.10*R_*math.sin(f)*math.sin(t),z+1.10*h*math.cos(f));r=rg.uniform(.030,.048);lat(p,[(.001,-r*.5,1),(r,.0,.6),(r*.8,r*.6,.3),(.001,r*.8,0)],cic if isinstance(cic,str) else cic[k%len(cic)],6)
def saksi(cic,s=1.): lat((0,0,0),[(.001,.0,1),(.17*s,.0,1),(.235*s,.36*s,.3),(.26*s,.36*s,.25),(.26*s,.42*s,.1),(.23*s,.42*s,.05),(.22*s,.38*s,0),(.001,.38*s,0)],'saksi',16);cicek(.27*s,.27*s,.40*s,cic,int(20*s))
def kutu_(ad): ku((0,0,.17),(.50,.30,.30),ad);ku((0,0,.345),(.52,.32,.05),'beyaz');bo((-.2,.17,.30),(.2,.17,.30),.008,'celik',5);ku((0,.155,.30),(.07,.02,.06),'celik')
def cit(x0,y0,x1,y1):                                                     # beyaz çıtalı alçak çit
    t=np.array((x1-x0,y1-y0));L=np.linalg.norm(t);t/=L;a=math.atan2(t[1],t[0]);D=don(a);n=int(L/.125)
    for i in range(n+1): c=np.array((x0,y0))+t*L*i/n;ku((c[0],c[1],.32),(.07,.02,.60),'beyaz',D=D)
    for z in(.18,.46): m=np.array((x0+x1,y0+y1))/2;ku((m[0],m[1],z),(L,.035,.06),'beyaz',D=D)
def huni(): lat((0,0,0),[(.001,0,1),(.19,0,1),(.19,.03,.95),(.13,.035,.9),(.035,.70,.05),(.001,.71,0)],'turuncu',12);lat((0,0,.0),[(.101,.24,1),(.083,.36,0)],'beyaz',12)
# ================ MOLA BAHÇESİ 11 x 8 m
[ku((x,y,-.19),(2.18,1.98,.44),'beton') for x in np.arange(-4.4,4.5,2.2) for y in(-3,-1,1,3)]
for x,y,a,b,t in((-3.2,-1.7,'kirmizi','beyaz',.2),(.2,-1.9,'turkuaz','krem',.9),(3.4,-1.5,'kirmizi','beyaz',.5),(-1.6,1.5,'turkuaz','krem',.1),(1.9,1.7,'kirmizi','beyaz',1.2)): yer(lambda:masa(a,b),x,y,t,.03)
for x,y,a in((-5.0,.4,0.),(-4.9,2.5,0.),(4.95,1.3,math.pi),(-.2,3.55,-math.pi/2)): yer(bank,x,y,a,.03)
for x,y,c,s in((-5.1,-3.5,'kadife',1.25),(-4.4,-3.6,'pembe',1.),(5.1,-3.5,'pembe',1.25),(4.45,-3.6,'kadife',1.),(-1.6,3.6,'kadife',1.1),(1.3,3.6,'pembe',1.1),(5.1,2.7,('kirmizi','sari'),1.2)): yer(lambda:saksi(c,s),x,y,0.,.03)
yer(lambda:kutu_('kirmizi'),-3.2+.92*math.cos(.6),-1.7+.92*math.sin(.6),.8,.50);yer(lambda:kutu_('mavi'),1.0,-1.2,.3,.03);yer(lambda:kutu_('turkuaz'),1.9,1.75,.2,.80)
cit(-5.4,4.25,5.4,4.25);cit(5.7,-3.9,5.7,3.9);ku((0,4.75,-.12),(10.8,.85,.34),'toprak');ku((6.15,0,-.12),(.8,7.8,.34),'toprak')
for i in range(9): yer(lambda:cicek(.42,.50,.06,(('begonvil','pembe'),('kirmizi','sari'),('kadife','sari'))[i%3],16,1.1),-4.8+1.2*i,4.78)
for i in range(6): yer(lambda:cicek(.40,.48,.06,(('kirmizi','sari'),('begonvil','kadife'))[i%2],14,1.),6.15,-3.2+1.28*i)
for x in(-5.6,-3.6): bo((x,4.6,0),(x,4.6,2.5),.05,'beyaz',8)                # begonvilli kemer
bo((-5.6,4.6,2.5),(-3.6,4.6,2.5),.05,'beyaz',8)
for i in range(9): t=i/8;yer(lambda:cicek(.34,.30,0,('begonvil','pembe'),15,.8),-5.6+2*t,4.6,0.,2.42 if 0<i<8 else 1.6)
[yer(lambda:cicek(.30,.42,0,'begonvil',12,.8),x,4.6,0.,z) for x in(-5.6,-3.6) for z in(.5,1.1,1.9)]
ku((-4.6,4.52,2.05),(1.2,.04,.30),'beyaz');q([(-5.18,4.495,1.92),(-4.02,4.495,1.92),(-4.02,4.495,2.18),(-5.18,4.495,2.18)],[bol('bahce',*v) for v in UV4])
[yer(huni,-5.6+.0*i,-4.6-1.1*i) for i in range(4)];fbx('SM_DV_Bahce')
V.clear();F.clear();U.clear();M.clear()
# ================ RENK KODLU BORULAR: su mavi, yangın kırmızı, azot sarı; rüzgâr çorabı, sarı musluk, levha
for y,ad,r in((-.55,'mavi',.13),(0,'kirmizi',.11),(.50,'sari',.09)):
    boru([(-6.5,y,-.3),(-6.5,y,.62),(5.2,y,.62),(5.2,y,-.3)],r,ad,14)
    for x in(-3.6,-.2,3.2): bo((x-.02,y,.62),(x+.02,y,.62),r+.055,ad,14);bo((x+.05,y,.62),(x+.09,y,.62),r+.055,ad,14);[bo((x-.05,y+(r+.03)*math.cos(t),.62+(r+.03)*math.sin(t)),(x+.12,y+(r+.03)*math.cos(t),.62+(r+.03)*math.sin(t)),.010,'celik',5) for t in np.arange(0,6.28,.785)]
for x in(-5.2,-2.0,1.4,4.4): ku((x,0,.10),(.34,1.7,.62),'beton');[ku((x,y,.62-r-.03),(.12,.22,.05),'celik') for y,r in((-.55,.13),(0,.11),(.5,.09))]
def vana(x,y,r,ad): bo((x,y,.62),(x,y,.62+r+.16),.055,ad,10);lat((x,y,.62+r+.10),[(.001,0,1),(.09,0,.9),(.09,.05,.5),(.001,.05,0)],ad,12);bo((x,y,.62+r+.15),(x,y,.62+r+.34),.013,'celik',6);z=.62+r+.32;[bo((x+.14*math.cos(k*.524),y+.14*math.sin(k*.524),z),(x+.14*math.cos((k+1)*.524),y+.14*math.sin((k+1)*.524),z),.014,ad,6) for k in range(12)];[bo((x,y,z),(x+.14*math.cos(k*1.571),y+.14*math.sin(k*1.571),z),.009,ad,5) for k in range(4)]
vana(-1.2,-.55,.13,'mavi');vana(.6,0,.11,'kirmizi');vana(2.3,.5,.09,'sari')
def saat(x,y,r): bo((x,y,.62+r),(x,y,.62+r+.20),.012,'celik',6);bo((x-.03,y,.62+r+.28),(x+.03,y,.62+r+.28),.085,'koyu',16);bo((x-.034,y,.62+r+.28),(x-.031,y,.62+r+.28),.075,'beyaz',16);ku((x-.037,y+.012,.62+r+.30),(.003,.010,.06),'kirmizi')
saat(-2.7,-.55,.13);saat(-.6,0,.11);saat(3.7,.5,.09)
def musluk(): lat((0,0,0),[(.19,0,1),(.19,.05,.95),(.115,.06,.9),(.105,.48,.4),(.15,.50,.38),(.15,.54,.35),(.125,.56,.3),(.10,.68,.12),(.03,.72,.05),(.03,.77,0),(.001,.77,0)],'sari',18);[(bo((0,0,.40),(s*.20*c,s*.20*(1-c),.40),.062,'sari',12),bo((s*.20*c,s*.20*(1-c),.40),(s*.235*c,s*.235*(1-c),.40),.045,'celik',6)) for s in(1,-1) for c in(1,0)]
yer(musluk,-3.0,-2.6);ku((-3.0,-2.6,-.16),(1.0,1.0,.36),'beton')
for s in(1,-1): ku((1.2+s*.72,-2.5,.75),(.09,.09,1.9),'beyaz')
ku((1.2,-2.53,1.35),(1.80,.04,1.12),'mavi');q([(.30,-2.555,.79),(2.10,-2.555,.79),(2.10,-2.555,1.91),(.30,-2.555,1.91)],[bol('levha',*v) for v in UV4])
bo((6.3,1.6,-.3),(6.3,1.6,5.8),.055,'beyaz',10,.04);lat((6.3,1.6,5.8),[(.06,0,1),(.08,.05,.6),(.001,.12,0)],'sari',10);ku((6.3,1.6,-.14),(.9,.9,.36),'beton')
P=[(6.3-.10,1.6,5.62,.40),(5.55,1.62,5.60,.375),(4.85,1.66,5.50,.345),(4.2,1.72,5.30,.31),(3.6,1.80,5.02,.27),(3.05,1.88,4.66,.23)]
for i,(a,b) in enumerate(zip(P,P[1:])):                                   # rüzgâr çorabı: turuncu beyaz, ucu sarkık
    n=14
    for j in range(n):
        f=lambda p,j:(p[0]+(.25*p[3])*math.sin(2*math.pi*j/n)*(i>1),p[1]+p[3]*math.cos(2*math.pi*j/n),p[2]+p[3]*math.sin(2*math.pi*j/n));iki([f(a,j),f(b,j),f(b,j+1),f(a,j+1)],('turuncu','beyaz')[i%2])
[bo((6.3,1.6,5.62+.40*math.sin(t)),(6.2,1.6+.40*math.cos(t),5.62+.40*math.sin(t)),.010,'celik',5) for t in(.4,1.57,2.7,4.7)]
fbx('SM_DV_Borular')
