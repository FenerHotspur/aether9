# Kasaba: personel evi, lojman 14-B, postane (sahibin 25 Aralık konut paketi 04-06) -> Paket/Dis/SM_DV_{Ev,Lojman,Postane}.fbx + T_DV_Kasaba.png.  python3 Tools/a9_dv_kasaba.py
# Kendi eksenleri, metre: ön yüz -y (x sağ), orta x=0, ön duvar y=0. Cepheler resimden düzleştirildi; NASA işaretleri silindi, Cape Halcyon yazıldı.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(S,k,w,h): return cv2.warpPerspective(S,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
P_,L_,E_=[cv2.imread(G_+f) for f in('30_postane.jpg','31_lojman.jpg','32_ev.jpg')];A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
def yaz(t,x,y,s,h,c,Q=4):
    im=Image.new('L',(t.shape[1]*Q,t.shape[0]*Q),0);ImageDraw.Draw(im).text((x*Q,y*Q),s,font=F_(h*Q),fill=255,anchor='mm');a=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f')[...,None]/255;g=np.roll(a,(2,2),(0,1));t[:]=t*(1-.35*g);t[:]=t*(1-a)+np.float32(c[::-1])*a
def amblem(t,cx,cy,R_):
    Q=4;im=Image.new('RGBA',(t.shape[1]*Q,t.shape[0]*Q),(0,0,0,0));d=ImageDraw.Draw(im);C=lambda k,c:d.ellipse([(cx-R_*k)*Q,(cy-R_*k)*Q,(cx+R_*k)*Q,(cy+R_*k)*Q],fill=c);C(1,(34,52,78,255));C(.93,(222,220,208,255));C(.895,(34,52,78,255));L=lambda p,c:d.polygon([((cx+x/.165*R_)*Q,(cy-y/.165*R_)*Q) for x,y in p],fill=c)
    L([(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)],(226,224,212,255));L([(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)],(196,116,40,255));a=np.asarray(im.resize((t.shape[1],t.shape[0]),Image.LANCZOS)).astype('f');k=a[...,3:]/255*.94;t[:]=t*(1-k)+a[...,2::-1]*k
# postane
t=ac(P_,[(364,642),(1640,692),(1636,806),(366,717)],1000,110).astype('f');b=t[:, 20:200];bb=np.hstack([b,b[:,::-1]]*3)[:,:760];m=cv2.GaussianBlur(np.pad(np.ones((110,700),'f'),((0,0),(250,50))),(1,1),0);m=cv2.GaussianBlur(m,(0,0),8)[...,None];t[:,240:]=t[:,240:]*(1-m[:,240:])+np.hstack([bb]*1)[:,:760]*m[:,240:];yaz(t,520,42,'POST OFFICE  *  COMMISSARY  *  ADMINISTRATION',44,(74,64,56));yaz(t,520,86,'CAPE HALCYON  *  BUILDING 104',28,(74,64,56));koy('p_sac',t,0,0)
t=ac(P_,[(505,732),(1742,800),(1745,1172),(508,1010)],1000,330).astype('f');cxy=cv2.perspectiveTransform(np.float32([[(1173,899)]]),cv2.getPerspectiveTransform(np.float32([(505,732),(1742,800),(1745,1172),(508,1010)]),np.float32([(0,0),(1000,0),(1000,330),(0,330)])))[0,0];cx_,cy_=int(cxy[0]),int(cxy[1]);w_,h_=42,52;m=np.zeros(t.shape[:2],'f');m[cy_-h_:cy_+h_,cx_-w_:cx_+w_]=1;m=cv2.GaussianBlur(m,(0,0),2.)[...,None];r=np.broadcast_to(t[cy_+h_+6:cy_+h_+26,cx_-26:cx_+26].mean((0,1)),t.shape)+gur(330,1000,1.3,4);t=t*(1-m)+r*m;amblem(t,cx_,cy_,33);koy('p_on',t,0,114)
koy('p_ust',ac(P_,[(497,542),(1745,577),(1742,676),(500,624)],1000,96),0,448);koy('p_yan',ac(P_,[(1750,580),(2252,532),(2243,962),(1748,1168)],620,330),1004,114);koy('p_kal',ac(P_,[(560,1060),(900,1112),(740,1170),(430,1100)],300,200),1004,0);koy('p_cati',ac(P_,[(900,520),(1600,520),(1640,545),(860,540)],300,108),1308,0)
# lojman
koy('l_ust',ac(L_,[(1092,476),(2232,384),(2228,615),(1094,786)],1000,230),0,548);koy('l_alt',ac(L_,[(1094,838),(2222,660),(2222,888),(1096,1188)],1000,240),0,782);koy('l_uc',ac(L_,[(622,440),(1062,466),(1062,790),(622,742)],420,260),1004,448);koy('l_ucalt',ac(L_,[(1000,812),(1062,828),(1062,1180),(1000,1150)],110,260),1428,448);koy('l_tug',ac(L_,[(228,428),(382,440),(398,1085),(242,1062)],160,520),1628,0);koy('l_saca',ac(L_,[(620,394),(1055,424),(1055,462),(620,430)],420,40),1004,712);koy('l_cakil',ac(L_,[(1250,400),(1500,385),(1420,340),(1250,350)],260,200),1628,524);koy('l_hava',ac(L_,[(1040,272),(1138,266),(1138,372),(1040,380)],160,170),1792,0);koy('l_izg',ac(L_,[(914,272),(984,272),(984,378),(914,372)],140,170),1792,174)
# ev
koy('e_sol',ac(E_,[(277,585),(851,604),(854,953),(289,896)],560,330),1004,756);koy('e_tug',ac(E_,[(1174,560),(1516,556),(1515,998),(1174,966)],330,430),0,1026);koy('e_kapi',ac(E_,[(947,606),(1113,606),(1114,936),(950,918)],170,330),1568,756);koy('e_car',ac(E_,[(1522,600),(1840,616),(1838,930),(1521,998)],400,330),334,1026);koy('e_cati',ac(E_,[(640,398),(1790,346),(1520,540),(215,566)],900,300),738,1090);koy('e_kal',ac(E_,[(2140,570),(2272,420),(2272,575),(2140,576)],200,200),334,1360);koy('e_dolap',ac(E_,[(1965,625),(2280,618),(2280,915),(1962,898)],300,280),538,1394);koy('e_oluk',ac(E_,[(300,566),(1060,568),(1060,582),(300,582)],560,24),842,1394);koy('e_siva',ac(E_,[(540,610),(660,614),(660,700),(540,700)],200,150),842,1422)
koy('beton',np.float32((140,148,152))+gur(300,300,1.,10)+gur(300,300,12,90),1046,1394)
for i,(ad,c) in enumerate(dict(celik=(146,148,146),koyu=(46,44,42),beyaz=(212,210,200),krem=(206,198,172),mavi=(38,66,112),kahve=(110,82,54)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.3)),1350+i*94,1394)
cv2.imwrite(K+'T_DV_Kasaba.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Kasaba'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")])
import json;_j=json.load(open(K+'T_DV_Mahalle.json'));MY,MOL,MAY=_j['Y'],_j['OL'],_j['AY'];exec(open('/home/claude/aether9/Tools/a9_dv_kapla.py',encoding='utf-8').read())
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
UV4=((0,1),(1,1),(1,0),(0,0))
def on(x0,x1,z0,z1,ad,y=0.,uv=UV4): q([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[bol(ad,*v) for v in uv])       # -y'ye bakan
def yan(y0,y1,z0,z1,ad,x,s=1,uv=UV4): q([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)][::s],[bol(ad,*v) for v in uv][::s])     # s=1: +x'e bakan
def ust(x0,x1,y0,y1,z,ad): q([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[bol(ad,*v) for v in UV4])
def arka(x0,x1,z0,z1,ad,y): q([(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)],[bol(ad,*v) for v in UV4])
# ---- postane 18 x 13 m
W,D,H=9.,13.,5.1;on(-W,W,.0,3.2,'p_on');on(-W,W,3.2,H,'p_ust');yan(0,8.4,0,H-.5,'p_yan',W+.02)
kapla([(W,0,0),(W,D,0),(W,D,H),(W,0,H)],'krem');kapla([(-W,D,0),(-W,0,0),(-W,0,H),(-W,D,H)],'krem');kapla([(W,D,0),(-W,D,0),(-W,D,H),(W,D,H)],'krem')
for a,b in(((W+.03,0),(W+.03,D)),((-W-.03,D),(-W-.03,0)),((W,D+.03),(-W,D+.03))): kapla([(*a,.1),(*b,.1),(*b,.42),(*a,.42)],'temel',o=(0,0,.1));kapla([(*a,H-.55),(*b,H-.55),(*b,H),(*a,H)],'kalip');ust(-W,W,0,D,H-.25,'p_cati')
on(-W-1.2,W-.9,3.0,3.95,'p_sac',-1.7);ust(-W-1.2,W-.9,-1.7,0,3.95,'p_cati');q([(-W-1.2,0,3.),(W-.9,0,3.),(W-.9,-1.7,3.),(-W-1.2,-1.7,3.)],[bol('beton',.5,.5)]*4);yan(-1.7,0,3.,3.95,'beton',W-.9);yan(-1.7,0,3.,3.95,'beton',-W-1.2,-1)
for a in(-W-.1,W+.1): ku((a,D/2,H),(.3,D+.3,.25),'beton')
for b in(-.1,D+.1): ku((0,b,H),(2*W+.3,.3,.25),'beton')
kaplakutu((0,D/2-1.6,.05),(2*W+7,D+6.2,.12),'kaldirim',yok=(5,))
ku((-1,5,H+.4),(1.6,1.2,1.0),'l_hava');bo((4,7,H-.2),(4,7,H+.7),.08,'celik',8);bo((-W-1.7,-2.4,.1),(-W-1.7,-2.4,9.),.055,'celik',10,.035);bo((-W-1.7,-2.4,9.),(-W-1.7,-2.4,9.15),.09,'celik',10)
bit('SM_DV_Postane')
# ---- lojman 25 x 10 m, iki kat; galeri önde
W,D,H,G0=12.5,10.,6.5,3.25;on(-W,W-1.2,.0,G0,'l_alt');on(-W,W-1.2,G0,H,'l_ust');arka(-W,W,0,G0,'l_alt',D);arka(-W,W,G0,H,'l_ust',D)
for s,x in((-1,-W),(1,W-1.2)):
    n=5
    for i in range(n): u=[i%2,1-i%2];yan(D*i/n,D*(i+1)/n,0,G0,'l_ucalt',x,s,((u[0],1),(u[1],1),(u[1],0),(u[0],0)))
    yan(0,D,G0,H,'l_uc',x,s,UV4 if s>0 else ((1,1),(0,1),(0,0),(1,0)))
ku((0,4.2,H+.12),(2*W+.6,D+2.4,.34),'l_saca',yz={4:'l_cakil',5:'beton'});ku((W-.45,-.4,H/2),(.9,1.6,H),'l_tug');ku((-W-1.9,1.,H/2),(.7,2.0,H),'l_tug');ku((-1.0,-.75,G0-.05),(2*W-1.5,1.5,.16),'basamak' if 0 else 'celik')
for x in np.linspace(-W,W-1.4,14): bo((x,-1.45,G0),(x,-1.45,G0+1.05),.025,'celik',5)
[bo((-W,-1.45,G0+z),(W-1.4,-1.45,G0+z),.025,'celik',5) for z in(.55,1.05)];[bo((x,-1.35,0),(x,-1.35,G0-.1),.08,'celik',4) for x in(-W+.2,-3.,6.)]
for i in range(17): t=i/17;ku((-W-.75,-4.3+4.3*t,.15+(G0-.15)*t),(1.2,.28,.05),'celik')
for x in(-W-1.38,-W-.12): bo((x,-4.4,.1),(x,.1,G0),.07,'celik',4);bo((x,-4.4,1.1),(x,.1,G0+1.),.025,'celik',5);[bo((x,-4.4+4.5*t,.1+(G0-.1)*t),(x,-4.4+4.5*t,1.1+(G0-.1)*t),.02,'celik',4) for t in(0,.25,.5,.75,1)]
ku((-W-.8,1.0,G0-.05),(1.6,2.0,.14),'celik');[ku((x,-.45,.13),(1.5,.9,.26),'beton') for x in(-W+.6,-1.6,W-2.2)];ku((-1,-2.6,.03),(2*W+3,5.4,.10),'beton')
for x,y in((-5,4),(4,5)): ku((x,y,H+.85),(2.2,1.4,1.2),'l_hava',yz={1:'l_izg',2:'l_izg'});ku((x+1.7,y,H+.7),(1.,.7,.8),'celik')
bit('SM_DV_Lojman')
# ---- ev: 12 m gövde + 5 m araba sundurması
on(-6,-1,0,2.55,'e_sol');on(-1,1.1,.15,2.55,'e_kapi',1.2);on(1.1,6,0,2.55,'e_tug');yan(0,1.2,0,2.55,'e_siva',-1);yan(0,1.2,0,2.55,'e_tug',1.1,-1);yan(0,8,0,2.55,'e_car',6);yan(0,8,0,2.55,'e_siva',-6,-1);arka(-6,6,0,2.55,'e_sol',8);ku((.05,.3,.08),(2.3,2.0,.18),'beton');ku((-.2,-1.,.04),(1.4,.7,.1),'beton');bo((-.75,-.05,.1),(-.75,-.05,2.5),.05,'beyaz',4)
z0,zr=2.5,4.3
def cati(x0,x1,y0,y1,zr): m=(y0+y1)/2;q([(x0,y0,z0),(x1,y0,z0),(x1,m,zr),(x0,m,zr)],[bol('e_cati',*v) for v in UV4]);q([(x1,y1,z0),(x0,y1,z0),(x0,m,zr),(x1,m,zr)],[bol('e_cati',*v) for v in UV4]);[q([(x,y0+.3,z0),(x,y1-.3,z0),(x,m,zr-.12)][::s],[bol('e_kal',*v) for v in((0,1),(1,1),(.5,0))][::s]) for x,s in((x0+.25,-1),(x1-.25,1))];on(x0,x1,z0-.12,z0,'e_oluk',y0);[ (bo((x,y0,z0-.03),(x,m,zr-.03),.07,'krem',4),bo((x,y1,z0-.03),(x,m,zr-.03),.07,'krem',4)) for x in(x0,x1)];q([(x0,y1,z0-.02),(x1,y1,z0-.02),(x1,y0,z0-.02),(x0,y0,z0-.02)],[bol('krem',.5,.5)]*4)
cati(-6.5,6.4,-.7,8.6,4.3);cati(6.2,11.6,.6,7.6,3.75);on(6,11.2,0,2.5,'e_dolap',5.);yan(5,7.3,0,2.5,'e_siva',11.2);[bo((11.1,y,0),(11.1,y,2.5),.05,'beyaz',4) for y in(.9,3.)];bo((8.6,.9,2.42),(11.1,.9,2.42),.06,'krem',4)
for i in range(3):
    for j in range(5): ust(6.1+i*1.75,6.1+(i+1)*1.75,-6.5+j*2.3,-6.5+(j+1)*2.3,.045,'beton')
[ust(-.9,.5,-6.5+j*1.28,-6.5+(j+1)*1.28,.045,'beton') for j in range(4)];bo((5.2,-6.,0),(5.2,-6.,1.05),.05,'kahve',4);ku((5.2,-6.,1.18),(.2,.5,.2),'beyaz');bo((5.2,-6.25,1.27),(5.2,-5.75,1.27),.1,'beyaz',12);ku((5.32,-5.9,1.3),(.02,.14,.08),'mavi');bit('SM_DV_Ev')
