# E8 YOLCU LOKOMOTİFİ (sahibin 26 Aralık paftası 14) -> Paket/Hava/SM_HV_MkDmE8.fbx + T_HV_MkDmE8.png   python3 Tools/a9_dm_e8.py
# Metre; +X burun, z = 0 ray üstü, sıfır: gövdenin ortası. Yazılar kurgusal: HALCYON EAST COAST, HEC (gerçek demiryolu adı kullanılmaz).
import sys;sys.argv=['x','hic']
kit_=open('/home/claude/aether9/Tools/a9_mk_kit.py',encoding='utf-8').read();exec(kit_[:kit_.index("if 'Dis' in AR:")])
i_=kit_.index('\ndef torna(');exec(kit_[i_:kit_.index("if 'San' in AR:")])
from PIL import Image,ImageDraw,ImageFont
import glob
D_=R_+'Paketler_2612/demiryolu/asil/';I=cv2.imread(D_+'14_e8.jpg')
# pafta pikseli: yan görünüş x 57 (körük) .. 945 (tampon), ray üstü y 885; gövde 3,05 m en, 1033 numara burunda. Boy 17,2 m (paftadaki oran).
k_=17.2/888;X=lambda p:(p-501)*k_;Z=lambda p:(885-p)*k_
F_=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans-Bold.' in f][0]
def sil_(t,x0,y0,x1,y1):                                                       # yazıyı altındaki boyayla kapat (dikey geçiş)
    a=t[y0-9:y0-2,x0:x1].astype('f').mean(0,keepdims=True);g=cv2.GaussianBlur(a,(41,1),0)*np.linspace(1,.97,y1-y0)[:,None,None];g+=cv2.GaussianBlur(rg.normal(0,1,(y1-y0,x1-x0)).astype('f'),(0,0),6)[...,None]*18;t[y0:y1,x0:x1]=np.clip(g+rg.normal(0,1.6,(y1-y0,x1-x0,1)),0,255)
def yaz_(t,s_,x0,y0,x1,y1,renk,ara=0,olcek=4):                                 # aralıklı harf, kutuya sığar
    f=ImageFont.truetype(F_,200);W=[f.getbbox(c)[2] for c in s_];tw=sum(W)+ara*200*(len(s_)-1);im=Image.new('L',(int(tw)+20,260),0);d=ImageDraw.Draw(im);x=0
    for c,w in zip(s_,W): d.text((x,0),c,font=f,fill=255);x+=w+ara*200
    b=im.getbbox();m=cv2.resize(np.array(im.crop(b)),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype('f')[...,None]/255;m*=.90+.10*cv2.resize(rg.random((8,60)).astype('f'),(x1-x0,y1-y0))[...,None];t[y0:y1,x0:x1]=np.clip(t[y0:y1,x0:x1]*(1-m)+np.float32(renk)*m,0,255)
S=cv2.resize(I[596:906,50:970],(920*3,310*3),interpolation=cv2.INTER_CUBIC);sx=lambda p:round((p-50)*3);sy=lambda p:round((p-596)*3)
sil_(S,sx(294),sy(742),sx(657),sy(762));yaz_(S,'HALCYON EAST COAST',sx(300),sy(745),sx(652),sy(759),(38,42,44),.16)
Fr=cv2.resize(I[505:1000,1015:1345],(330*3,495*3),interpolation=cv2.INTER_CUBIC);fx=lambda p:round((p-1015)*3);fy=lambda p:round((p-505)*3)
cv2.circle(Fr,(fx(1181.5),fy(770.5)),62,(44,186,236),-1,cv2.LINE_AA);cv2.circle(Fr,(fx(1181.5),fy(770.5)),70,(112,84,66),7,cv2.LINE_AA);cv2.circle(Fr,(fx(1181.5),fy(770.5)),60,(196,206,204),3,cv2.LINE_AA);yaz_(Fr,'HEC',fx(1181.5)-47,fy(770.5)-23,fx(1181.5)+47,fy(770.5)+23,(112,84,66))
Rr=cv2.resize(I[520:1000,1405:1735],(990,1440),interpolation=cv2.INTER_CUBIC)
s=bas('MkDmE8',4096)
s.koy('yan',S[:sy(816)],0,0,120);A_=S[sy(812):sy(890)].copy();A_[cv2.dilate((A_.min(2)>138).astype('uint8'),np.ones((9,9)))>0]=(26,28,30);s.koy('alt',A_,0,sy(816)+4,215);y0=sy(816)+4+(sy(890)-sy(812))+4
s.koy('on',Fr[:fy(955)],0,y0,95);s.koy('arka',Rr[:round((950-520)*3)],994,y0,140);s.koy('dam',cv2.resize(I[629:640,110:560],(2000,90),interpolation=cv2.INTER_CUBIC),1990,y0,205);s.koy('kizil',cv2.resize(I[630:646,600:720],(560,110),interpolation=cv2.INTER_CUBIC),1990,y0+94,110);s.koy('sarid',cv2.resize(I[700:735,430:530],(400,140),interpolation=cv2.INTER_CUBIC),2560,y0+94,110)
s.koy('korna',cv2.resize(I[516:536,1130:1152],(120,110)),2964,y0+94,90);s.koy('oluk',cv2.resize(I[768:800,380:470],(720,256),interpolation=cv2.INTER_CUBIC),1990,y0+240,90)
s.renk('tel',(52,54,56),150);s.renk('altk',(38,36,34),225);s.renk('kop',(74,52,42),210)
# gövde kesiti (yarım): z -> yarım en. Düz yan 3,05 m; dam yayı arka görünüşten: 905..1735 px = 3,05 m'ye göre
HW=1.525;ZT=[Z(816),Z(700),Z(664),Z(655),Z(646),Z(638),Z(631),Z(626)];YT=[HW,HW,HW,HW*.965,HW*.87,HW*.66,HW*.34,0.]
kesit=[(-HW,ZT[0])]+[(-y,z) for y,z in zip(YT[1:],ZT[1:])]+[(y,z) for y,z in list(zip(YT,ZT))[::-1][1:]]
u_yan=lambda x,z:s.u('yan',(x/k_+501-50)/920.,min(max((885-z/k_-596)/220.,0),.995))
def govde_(xs,olc):                                                            # x kesitleri; olc(x)->(en, üst) çarpanı ve z kesmesi
    H=[]
    for x in xs:
        e,zu=olc(x);H.append([(x,y*e,ZT[0]+(z-ZT[0])*zu) for y,z in kesit])
    return H
XB=X(76);XK=X(735);xs=np.linspace(XB,XK,15);H=govde_(xs,lambda x:(1,1));m=len(kesit)
for i in range(len(H)-1):
    for j in range(m-1):
        P=[H[i][j],H[i+1][j],H[i+1][j+1],H[i][j+1]];zc=max(p[2] for p in P)
        if zc<=ZT[3]+1e-6: s.q(P[::-1],[u_yan(p[0],p[2]) for p in P][::-1])
        else:
            w=lambda p:s.u('dam' if p[0]<X(590)+.02 else 'kizil',min(max((p[0]-(XB if P[0][0]<X(588) else X(590)))/((X(590)-XB) if P[0][0]<X(588) else (X(840)-X(590))),0),1),.5+p[1]/HW*.46)
            ad='dam' if (P[0][0]+P[1][0])/2<X(588) else 'kizil';lo,hi=(XB,X(590)) if ad=='dam' else (X(590),X(860))
            s.q(P[::-1],[s.u(ad,min(max((p[0]-lo)/(hi-lo),0),1),.5+p[1]/HW*.46) for p in P][::-1])
# burun ve kabin: yan profil (üst çizgi) ile önden görünüş arasında yüzey. Kesitler z'de değil, "derinlik": her yükseklikte burun yarım elips
prof=[(626,735),(627,800),(631,824),(637,836),(648,845),(662,852),(667,862),(669,880),(673,905),(680,920),(692,928),(710,932),(740,935),(770,938),(800,940),(816,941)]      # (pafta satırı, burnun ucu)
def ucx(z): r_=885-z/k_;return X(float(np.interp(r_,[p[0] for p in prof],[p[1] for p in prof])))
def ene(z): return float(np.interp(z,ZT,YT))
zz=[Z(816),Z(790),Z(765),Z(740),Z(718),Z(700),Z(688),Z(678),Z(671),Z(667),Z(662),Z(655),Z(648),Z(641),Z(635),Z(630),Z(626.5)];n=20;G=[]
for z in zz:
    e=ene(z);xu=ucx(z);cam=float(np.clip((z-Z(676))/(Z(660)-Z(676)),0,1));xb=X(846)*(1-cam)+(xu-46*k_)*cam;L=[];us=2.35                 # süper elips: burun yuvarlak, kabin daha köşeli
    L.append((XK,-e,z))
    for a in np.linspace(-math.pi/2,math.pi/2,n+1): L.append((xb+(xu-xb)*abs(math.cos(a))**(2/us),math.copysign(abs(math.sin(a))**(2/us),math.sin(a))*e,z))
    L.append((XK,e,z));G.append(L)
u_on=lambda p:s.u('on',.5+p[1]/HW*(309/2)/330.+.5/330,min(max((885+30-p[2]/k_*1.0-505-0)/450.,0),.999))
zon=lambda z:885-z/k_                                                          # önden görünüşün satırı: yanınki ile ölçek farkı
fo=lambda z:float(np.interp(zon(z),[626,667,706,742,816,885],[533,602,667,723,818,950]))
for i in range(len(G)-1):
    for j in range(n+2):
        P=[G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]];N=np.cross(np.subtract(P[1],P[0]),np.subtract(P[3],P[0]));N/=np.linalg.norm(N)+1e-9;yan=j in(0,n+1) or max(p[0] for p in P)<(X(884) if max(p[2] for p in P)<Z(681) else X(836))
        U=[u_yan(p[0],p[2]) if yan else s.u('on',(1181.5+p[1]/HW*154-1015)/330.,min((fo(p[2])-505)/450.,.999)) for p in P];s.q(P,U)
# arka yüz, körük
P=[(XB,y,z) for y,z in kesit];ar=lambda y,z:s.u('arka',(1570-y/HW*152-1405)/330.,(float(np.interp(885-z/k_,[626,816],[533,818]))-520)/430.);s.q(P,[ar(p[1],p[2]) for p in P])
kutu(s,(X(57),-.62,Z(812)),(XB,.62,Z(655)),{'x-':('arka',(1500-1405)/330.,(565-520)/430.,(1640-1405)/330.,(840-520)/430.)},'altk')
# alt takım: tablanın altı, iki boji (yan resim), depo; ortada kara
kutu(s,(XB,-1.40,Z(828)),(X(850),1.40,Z(816)),{},'altk');kutu(s,(X(850),-1.05,Z(860)),(X(934),1.05,Z(816)),{},'altk')
u_alt=lambda x,z:s.u('alt',(x/k_+501-50)/920.,(885-z/k_-812)/78.)
def levha(x0,x1,z0,z1,y):
    for g in(-1,1): P=[(x0,g*y,z0),(x1,g*y,z0),(x1,g*y,z1),(x0,g*y,z1)];U=[u_alt(p[0],p[2]) for p in P];s.q(P if g<0 else P[::-1],U if g<0 else U[::-1])
r=.50
for x0,x1,tek in((100,383,(140,325)),(632,892,(678,862))):
    kutu(s,(X(x0),-1.26,Z(876)),(X(x1),1.26,Z(818)),{'y-':('alt',(x0-50)/920.,(818-812)/78.,(x1-50)/920.,(876-812)/78.),'y+':('alt',(x1-50)/920.,(818-812)/78.,(x0-50)/920.,(876-812)/78.)},'altk')
    for tx in list(tek)+[sum(tek)/2]:
        for g in(-1,1): torna((X(tx),g*.70,r),(0,g,0),[(0,.02),(0,r+.028),(.022,r+.028),(.024,r),(.13,r-.006),(.131,.02)],lambda a,i:('kop' if i in(1,2) else 'celik',.5+.4*math.cos(a),.2+.12*i),22)
        s.boru([(X(tx),-.72,r),(X(tx),.72,r)],.09,'altk',8)
for x0,x1,z0,z1,y in((383,540,866,820,1.30),(540,632,866,828,1.22)):
    torna((X(x0),0,(Z(z0)+Z(z1))/2),(1,0,0),[(0,.05),(.02,.40),(X(x1)-X(x0)-.02,.40),(X(x1)-X(x0),.05)],m_:=(lambda a,i:('altk',.5+.4*math.cos(a),.2+.2*i)),12)
    kutu(s,(X(x0),-y,Z(z0)),(X(x1),y,Z(z1)),{'y-':('alt',(x0-50)/920.,(z1-812)/78.,(x1-50)/920.,(z0-812)/78.),'y+':('alt',(x1-50)/920.,(z1-812)/78.,(x0-50)/920.,(z0-812)/78.)},'altk')
# mahmuz (ön pulluk), kancalar, basamaklar
P0=[(X(912),-1.38,Z(816)),(X(938),-.9,Z(816)),(X(941),0,Z(816)),(X(938),.9,Z(816)),(X(912),1.38,Z(816))];P1=[(X(925),-1.30,Z(876)),(X(945),-.85,Z(876)),(X(948),0,Z(876)),(X(945),.85,Z(876)),(X(925),1.30,Z(876))]
for a,b,c,d in zip(P0,P0[1:],P1[1:],P1): s.q([a,b,c,d],[s.u('on',(1181.5+p[1]/HW*154-1015)/330.,((818 if p[2]>Z(830) else 950)-505)/450.) for p in(a,b,c,d)])
for g,x in((1,X(941)),(-1,X(62))): kutu(s,(min(x,x+g*.42),-.13,.72),(max(x,x+g*.42),.13,1.02),{},'kop');kutu(s,(min(x+g*.42,x+g*.62),-.20,.68),(max(x+g*.42,x+g*.62),.16,1.06),{},'kop')
for px in(85,204,743,):
    for g in(-1,1):
        for q_ in(-.20,.20): s.boru([(X(px)+q_,g*1.50,Z(816)),(X(px)+q_,g*1.50,Z(862))],.016,'altk',5)
        for pz in(832,846,861): kutu(s,(X(px)-.21,min(g*1.38,g*1.52),Z(pz)-.01),(X(px)+.21,max(g*1.38,g*1.52),Z(pz)+.01),{},'altk')
# dam: vantilatörler, kızak kapaklar, kornalar, korkuluk
for px,rr,h in((122,.30,.05),(208,.42,.06),(372,.30,.07),(420,.42,.05),(537,.30,.07),(338,.24,.06)): torna((X(px),0,Z(627)-.03),(0,0,1),[(0,rr),(h,rr),(h+.02,rr*.85),(h+.02,.02)],lambda a,i:('dam',.5+.05*math.cos(a),.5+.4*math.sin(a)),16)
for a_,b_ in((246,368),(592,714)): kutu(s,(X(a_),-.62,Z(628)-.03),(X(b_),.62,Z(616)),{},'dam')
for g,h in((-.42,.0),(.42,-.05)):
    for d in(1,-1): torna((X(776)+d*.02,g,Z(620)+h+.10),(d,0,0),[(0,.022),(.20,.030),(.32,.075),(.33,.080),(.31,.01)],lambda a,i:('korna',.5+.3*math.cos(a),.5+.3*math.sin(a)),12)
    s.boru([(X(776),g,Z(632)),(X(776),g,Z(620)+h+.10)],.02,'kizil',6)
for g in(-1,1): s.boru([(X(738),g*1.55,Z(816)),(X(738),g*1.57,Z(790)),(X(738),g*1.57,Z(660)),(X(738),g*1.52,Z(655))],.014,'tel',5);s.boru([(X(768),g*1.55,Z(816)),(X(768),g*1.57,Z(790)),(X(768),g*1.57,Z(660)),(X(768),g*1.52,Z(655))],.014,'tel',5)
torna((X(880),0,Z(676)),(1,0,0),[(0,.20),(.70,.270),(.93,.268),(.945,.240),(.92,.225),(.91,.01)],lambda a,i:('on',(1181.5+26*(0,1,1,.92,.86,0)[i]*math.cos(a)-1015)/330.,(622-26*(0,1,1,.92,.86,0)[i]*math.sin(a)*-1*-1-505)/450.) if i>1 else ('sarid',.5+.4*math.cos(a),.5),22)
s.yaz('SM_HV_MkDmE8')
