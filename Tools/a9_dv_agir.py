# Paletli taşıyıcı + çakıl yolu ve izleme kamerası (taban, boyun, baş; oyunda roketi izler). Sahibin ek paketi 01 ve 06 -> Paket/Dis/SM_DV_{Paletli,OptikTaban,OptikBoyun,OptikBas}.fbx + T_DV_Agir.png
# Kendi merkezleri, metre. Boyun ve baş +X'e bakar; baş y ekseninde döner (menteşe merkezde). python3 Tools/a9_dv_agir.py
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
def ac(im,k,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(k),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_AREA)
S29=cv2.imread(G_+'29_paletli.jpg');S24=cv2.imread(G_+'24_kamera_helyum_tanker.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
koy('yan',ac(S29,[(1420,560),(1835,480),(1835,640),(1440,752)],1000,300),0,0);koy('on',ac(S29,[(530,562),(1038,628),(1038,800),(530,712)],1000,300),0,304)
k=ac(S29,[(1046,634),(1368,628),(1366,752),(1046,748)],640,260).astype('f');k[0:60,30:130]=k[0:60,140:240][:,::-1];koy('kose',k,1004,0)
koy('ust',ac(S29,[(880,497),(1490,398),(1835,478),(1310,562)],640,460),1004,264);koy('palet',ac(S29,[(1300,905),(1730,800),(1748,925),(1335,1068)],1000,300),0,608);koy('pabuc',ac(S29,[(1232,900),(1328,918),(1338,1062),(1232,1030)],250,340),1004,728);koy('pabucu',ac(S29,[(1262,900),(1570,788),(1690,800),(1365,925)],250,620).astype('f')*.0+np.tile(cv2.resize(ac(S29,[(1232,985),(1328,1008),(1335,1060),(1232,1030)],250,60),(250,62)),(10,1,1)).astype('f'),1258,728)
g=ac(S29,[(640,930),(960,920),(990,1035),(650,1040)],380,380).astype('f');g=g/cv2.GaussianBlur(g.mean(2),(0,0),50)[...,None]*128;koy('cakil',np.hstack([g,g[:,::-1]]),1512,728) if 0 else koy('cakil',g,1512,728)
koy('kabon',ac(S29,[(328,512),(384,520),(396,622),(342,612)],200,300),1648,0);koy('kabyan',ac(S29,[(390,520),(480,503),(482,598),(424,626)],260,300),1648,304)
b=np.float32((190,202,204))+gur(400,400,1.1,9)+gur(400,400,25,160)
for _ in range(26):
    x=int(rg.integers(4,394));y=int(rg.integers(0,300));h=int(rg.integers(30,150));a=np.linspace(1,0,h)[:,None,None]*float(rg.uniform(.15,.5));b[y:y+h,x:x+3]=b[y:y+h,x:x+3]*(1-a[:min(h,400-y)])+np.float32((52,88,132))*a[:min(h,400-y)] if y+h<=400 else b[y:y+h,x:x+3]
koy('beyaz',b,0,912);koy('kutu',ac(S24,[(345,642),(546,624),(546,700),(345,717)],500,200),404,912);koy('bacak',ac(S24,[(414,780),(431,780),(427,1140),(404,1140)],50,600),908,912)
koy('cam1',ac(S24,[(304,367),(394,367),(394,467),(304,467)],240,240),404,1116);koy('cam2',ac(S24,[(591,239),(667,239),(667,332),(591,332)],240,240),648,1116);koy('gri',np.float32((134,142,142))+gur(200,200,1.1,9)+gur(200,200,14,90),0,1316)
im=Image.new('L',(1500,150),0);ImageDraw.Draw(im).text((750,78),'HALCYON RANGE OPTICS   STATION 4',font=F_(92),fill=255,anchor='mm');t=np.asarray(im.resize((500,50),Image.LANCZOS)).astype('f')[...,None]/255*.85;koy('yazi',b[300:350,:].repeat(2,1)[:, :500]*(1-t)+30*t,204,1360)
for i,(ad,c) in enumerate(dict(siyah=(32,33,34),celik=(120,124,124),pas=(92,64,48),sari=(196,152,30),koyu=(58,60,60)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.25)),204+i*94,1414)
cv2.imwrite(K+'T_DV_Agir.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Agir'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
UV4=((0,1),(1,1),(1,0),(0,0))
def pl(p,ad,uv=UV4): q(p,[bol(ad,*v) for v in uv])
# ================= paletli taşıyıcı: 40 x 35 m, güverte 7,2 m
def palet(cx,cy):
    L_,W_,H_=12.4,2.3,3.0;y0,y1=cy-W_/2,cy+W_/2;P=[(-6.2,1.0),(-5.7,.35),(-4.9,.06),(4.9,.06),(5.7,.35),(6.2,1.0),(6.1,1.75),(5.3,2.35),(2.6,2.95),(-2.6,2.95),(-5.3,2.35),(-6.1,1.75)]
    for s,yy in((-1,y0),(1,y1)): p=[(cx+x,yy,z) for x,z in P];uv=[bol('palet',.5+s*-x/12.6,1-z/3.05) for x,z in P];q(p[::1] if s<0 else p[::-1],uv if s<0 else uv[::-1])
    n=0.
    for (xa,za),(xb,zb) in zip(P,P[1:]+P[:1]): l=math.hypot(xb-xa,zb-za);v0=(n%4.4)/9.;v1=min(1,v0+l/9.);n+=l;q([(cx+xa,y0,za),(cx+xa,y1,za),(cx+xb,y1,zb),(cx+xb,y0,zb)],[bol('pabucu',0,v0),bol('pabucu',1,v0),bol('pabucu',1,v1),bol('pabucu',0,v1)])
    N=int(L_/.62)
    for i in range(N): x=cx-5.0+10.0*i/(N-1);zt=2.95 if abs(x-cx)<2.6 else 2.95-(abs(x-cx)-2.6)*.222;ku((x,cy,zt+.03),(.40,W_+.12,.10),'pas');
    for s in(-1,1): [ku((cx+s*(6.22-.06*abs(j)),cy,1.05+j*.42),(.10,W_+.12,.34),'pas') for j in(-1,0,1)]
for sx in(-1,1):
    for sy in(-1,1):
        cx,cy=sx*13.7,sy*13.2;[palet(cx,cy+o) for o in(-2.45,2.45)];ku((cx,cy,2.2),(5.0,2.4,1.5),'koyu');bo((cx,cy,2.6),(cx,cy,4.6),1.15,'gri',18);[bo((cx-3.,cy+o,2.35),(cx+3.,cy+o,2.35),.32,'gri',10) for o in(-.55,.55)];bo((cx-sx*2.5,cy-sy*1.6,3.2),(cx-sx*8.,cy-sy*3.5,4.1),.28,'celik',10)
        ku((cx,cy,5.75),(6.4,6.2,2.5),'kose',yz={4:'gri',5:'koyu'});bo((cx+sx*1.2,cy+sy*1.2,6.9),(cx+sx*1.2,cy+sy*1.2,9.0),.62,'beyaz',18);bo((cx+sx*1.2,cy+sy*1.2,6.95),(cx+sx*1.2,cy+sy*1.2,7.25),.95,'gri',18)
        ku((cx,cy+sy*4.1,4.65),(8.4,2.0,.10),'koyu')
        for x in np.linspace(-4.1,4.1,7): bo((cx+x,cy+sy*5.05,4.7),(cx+x,cy+sy*5.05,5.8),.035,'beyaz',4)
        [bo((cx-4.1,cy+sy*5.05,z),(cx+4.1,cy+sy*5.05,z),.035,'beyaz',4) for z in(5.25,5.8)]
ku((0,0,5.6),(24,19.5,2.6),'koyu',yz={0:'on',1:'on',2:'yan',3:'yan'});pl([(-13.,-10.5,7.10),(13.,-10.5,7.10),(13.,10.5,7.10),(-13.,10.5,7.10)],'ust')
for s in(-1,1):                                                          # uçlardaki açık kafes ve yan yürüyüş yolları
    for x in(13.,17.0): ku((s*x,0,6.75),(.55,26,.5),'gri',cev=True)
    for y in(-10.5,0,10.5): ku((s*15,y,6.75),(4.4,.5,.5),'gri')
    for y0,y1 in((-10.5,0),(0,10.5)): bo((s*13,y0,6.8),(s*17,y1,6.8),.22,'gri',4);bo((s*13,y1,6.8),(s*17,y0,6.8),.22,'gri',4)
    ku((s*16.8,0,5.3),(.3,20,2.3),'on',yz={2:'gri',3:'gri',4:'gri'});ku((s*17.9,0,4.4),(1.8,20,.10),'koyu')
    for y in np.linspace(-10,10,13): bo((s*18.75,y,4.4),(s*18.75,y,5.5),.035,'beyaz',4)
    [bo((s*18.75,-10,z),(s*18.75,10,z),.035,'beyaz',4) for z in(4.95,5.5)];ku((0,s*10.7,4.5),(19,1.9,.10),'koyu')
    for x in np.linspace(-9.4,9.4,12): bo((x,s*11.6,4.5),(x,s*11.6,5.6),.035,'beyaz',4)
    [bo((-9.4,s*11.6,z),(9.4,s*11.6,z),.035,'beyaz',4) for z in(5.05,5.6)];[bo((-10,s*(9.9+.0*i),3.7+.32*i),(10,s*(9.9),3.7+.32*i),.12,'gri',8) for i in(0,1)]
    for o in(-.45,.45): boru([(4+o,s*10.1,5.6),(4+o,s*10.1,7.7),(4.15+o,s*10.3,8.0),(4.3+o,s*10.7,8.2)],.20,'pas',10)
    kx,ky=s*18.6,-s*15.8;ku((kx,ky,6.1),(2.6,2.4,2.9),'kabyan',yz={0 if s>0 else 1:'kabon',4:'beyaz',5:'koyu'});ku((kx,ky,7.62),(2.8,2.6,.12),'beyaz');bo((kx,ky,7.65),(kx,ky,7.95),.12,'sari',8);ku((s*17.6,-s*14.6,4.6),(3.,2.,.12),'koyu')
for i in range(-4,5):                                                    # çakıl yolu, uçları çimene karışsın diye saha rengi gerekmez: kenarı alçalır
    for j in range(-2,2): x0,x1,y0,y1=i*13-6.5,i*13+6.5,j*10.,j*10.+10.;pl([(x0,y0,.05),(x1,y0,.05),(x1,y1,.05),(x0,y1,.05)],'cakil',UV4 if (i+j)%2 else ((1,1),(0,1),(0,0),(1,0)))
bit('SM_DV_Paletli')
# ================= izleme kamerası
def yuvar(c,a,r,ad,uv,k=26):                                            # +x'e bakan daire, resimden
    q([(c[0],c[1]-r*math.cos(2*math.pi*j/k),c[2]+r*math.sin(2*math.pi*j/k)) for j in range(k)][::-1],[bol(uv,.5+.5*math.cos(2*math.pi*j/k),.5-.5*math.sin(2*math.pi*j/k)) for j in range(k)][::-1])
C=[(a*1.25,b*1.25,.42) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];T=[(a*.60,b*.60,2.92) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];mx=lambda a,b,t:tuple(np.array(a)*(1-t)+np.array(b)*t)
for i in range(4):
    j=(i+1)%4;bo(C[i],T[i],.085,'bacak',4);bo(C[i],C[j],.060,'bacak',4);bo(mx(C[i],T[i],.72),mx(C[j],T[j],.72),.045,'bacak',4);bo(C[i],mx(C[j],T[j],.70),.040,'bacak',4);bo(C[j],mx(C[i],T[i],.70),.040,'bacak',4);d=np.array(C[i])*(1.10,1.10,0);bo(d,d+(0,0,.80),.030,'pas',8);bo(d,d+(0,0,.035),.17,'pas',16);bo(d+(-.12,0,.80),d+(.12,0,.80),.013,'pas',5);bo(d+(0,0,.32),d+(0,0,.52),.075,'beyaz',8)
    e=np.array(C[i])*(2.3,2.3,0);bo(e+(0,0,.03),mx(C[i],T[i],.86),.010,'celik',4);ku(e+(0,0,.015),(.22,.22,.03),'pas')
for o in(-.2,.2): bo((1.42,o,.25),(.72,o,2.9),.028,'bacak',6)
for i in range(10): t=(i+.5)/10;bo((1.42-.70*t,-.2,.25+2.65*t),(1.42-.70*t,.2,.25+2.65*t),.017,'bacak',5)
bo((0,0,2.88),(0,0,2.98),.86,'beyaz',28);bo((0,0,2.98),(0,0,3.30),.60,'beyaz',24,.52);[ku((.68*math.cos(t),.68*math.sin(t),3.05),(.22,.04,.16),'beyaz',D=np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])) for t in np.arange(8)*math.pi/4]
ku((0,0,3.67),(1.30,1.50,.74),'kutu',yz={4:'beyaz',5:'beyaz'});ku((-.1,1.05,3.7),(.55,.60,.80),'beyaz')
def carh(c,r): k=20;boru([(c[0],c[1]+r*math.cos(t),c[2]+r*math.sin(t)) for t in np.arange(k+1)*2*math.pi/k],.022,'beyaz',6);[bo(c,(c[0],c[1]+r*math.cos(t),c[2]+r*math.sin(t)),.014,'beyaz',5) for t in(.5,2.6,4.7)];bo((c[0]-.12,c[1],c[2]),(c[0]+.03,c[1],c[2]),.035,'celik',10)
bo((0,0,4.04),(0,0,4.12),.52,'koyu',28);golge=[(x*2.6,y*2.6,.02) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];q(golge,[(0,0),(1,0),(1,1),(0,1)],'TN_Golge');bit('SM_DV_OptikTaban')
# boyun: merkez z=4,12; menteşe 1,15 yukarıda
MZ=1.15;ku((0,0,.24),(1.05,1.25,.46),'beyaz')
for s in(-1,1):
    p=[(-.42,.42),(.42,.42),(.20,MZ+.15),(-.20,MZ+.15)]
    for yy,o in((s*.60,-s),(s*.42,s)): q([(x,yy,z) for x,z in p][::int(o)],[bol('beyaz',.5+x,1-z/1.4) for x,z in p][::int(o)])
    for i in range(4): a,b_=p[i],p[(i+1)%4];q([(a[0],.42*s,a[1]),(a[0],.60*s,a[1]),(b_[0],.60*s,b_[1]),(b_[0],.42*s,b_[1])],[bol('beyaz',*v) for v in((0,0),(.2,0),(.2,1),(0,1))])
carh((.60,-.35,.26),.18);boru([(-.3,.62,.2),(-.55,.9,-.25),(-.3,.95,-.3)],.03,'siyah',6);bit('SM_DV_OptikBoyun')
# baş: dört teleskop, +x'e bakar
def tup(x0,x1,y,z,r,cam,kap='siyah'):
    bo((x0,y,z),(x1-.35,y,z),r*.90,'beyaz',26);k=26;bo((x1-.42,y,z),(x1-.01,y,z),r,'beyaz',k);[bo((x,y,z),(x+.05,y,z),r*.98,'gri',k) for x in np.linspace(x0+.12,x1-.75,3)];yuvar((x1,y,z),0,r,None,cam);bo((x0-.16,y,z),(x0,y,z),r*.55,'gri',16)
bo((0,-1.0,0),(0,1.0,0),.24,'gri',20);ku((0,0,0),(.55,.72,.62),'beyaz');ku((0,0,.40),(1.25,1.30,.12),'beyaz',yz={0:'yazi',1:'yazi',4:'gri'})
tup(-1.05,.95,-1.12,-.10,.36,'cam1');tup(-.75,1.05,.62,.86,.34,'cam2');ku((-.1,-1.12,-.50),(1.3,.5,.08),'gri');ku((.1,.62,.49),(1.0,.4,.10),'gri');bo((-.62,-.30,.78),(.50,-.30,.78),.29,'beyaz',24);[bo((x,-.30,.78),(x+.05,-.30,.78),.31,'gri',24) for x in(-.55,-.2,.15,.42)]
ku((.02,1.18,-.02),(.62,.55,.55),'beyaz');bo((.33,1.18,.0),(.60,1.18,.0),.20,'gri',18);bo((.60,1.18,.0),(1.12,1.18,.0),.15,'siyah',20,.17);yuvar((1.125,1.18,0),0,.165,None,'cam2');boru([(-.9,-1.0,-.4),(-.9,-.5,-.8),(-.3,-.3,-.6)],.02,'siyah',5);bit('SM_DV_OptikBas')
