# Kitaplık dokusu: sırtlar ve kapaklar sahibin gemi kitaplığı resminden düzleştirilir; etiketlere gerçek adlar yazılır. Çıktı RGBA 2048 (alfa: .5 ışır, 1 metal, 0 mat) + yer.json
import cv2,json,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Kaynak_Varliklar/'
a=cv2.imread(K+'Paketler_2412/arsiv/resim/A9_AR_Gemi_Kitaplik.jpg');rg=np.random.default_rng(7)
# ad (sırt), yazar, resimdeki sırt: x0,x1,üst,alt sol,alt sağ ; etiketin yeri (0-1)
KT=[('THE ODYSSEY','HOMER',(437,497,342,686,686),(.21,.31)),('THE REPUBLIC','PLATO',(500,560,357,686,686),(.20,.31)),('MEDITATIONS','M. AURELIUS',(563,619,399,686,686),(.20,.31)),
('DIVINE COMEDY','DANTE',(623,670,421,686,687),(.20,.32)),('GULLIVER','SWIFT',(674,711,427,686,687),(.20,.31)),('PRIDE AND PREJUDICE','AUSTEN',(714,745,411,687,688),(.19,.31)),('ROBINSON CRUSOE','DEFOE',(750,780,412,688,688),(.20,.31)),
('DON QUIXOTE','CERVANTES',(1050,1082,456,692,692),(.20,.32)),('FRANKENSTEIN','SHELLEY',(1086,1118,463,692,692),(.19,.32)),('ALICE','CARROLL',(1122,1149,482,693,693),(.19,.33)),
('LES MISERABLES','HUGO',(439,500,947,1264,1254),(.19,.31)),('MOBY-DICK','MELVILLE',(504,545,940,1250,1243),(.19,.31)),('WAR AND PEACE','TOLSTOY',(550,609,920,1238,1230),(.22,.34)),('CRIME AND PUNISHMENT','DOSTOEVSKY',(614,668,933,1220,1213),(.19,.32)),
('TWENTY THOUSAND LEAGUES','VERNE',(675,722,926,1204,1198),(.18,.36)),('DRACULA','STOKER',(728,778,898,1192,1184),(.18,.30)),('SHERLOCK HOLMES','DOYLE',(1035,1063,876,1108,1105),(.19,.32)),('THE TIME MACHINE','WELLS',(1067,1097,872,1101,1097),(.20,.33)),('WAR OF THE WORLDS','WELLS',(1105,1138,866,1093,1089),(.20,.32))]
S=2048;A=np.zeros((S,S,4),np.uint8);A[...,:3]=(120,124,126);Y={}
def warp(q,w,h): return cv2.warpPerspective(a,cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h),flags=cv2.INTER_CUBIC)
def koy(ad,im,x,y,m=0):
    h,w=im.shape[:2];A[y:y+h,x:x+w,:3]=im;A[y:y+h,x:x+w,3]=m;Y[ad]=[x,y,w,h]
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',n)
for i,(ad,yz,(x0,x1,t,b0,b1),(e0,e1)) in enumerate(KT):
    w,h=124,660;c=warp([(x0,t),(x1,t),(x1,b1),(x0,b0)],w,h);c=cv2.addWeighted(c,1.45,cv2.GaussianBlur(c,(0,0),3),-.45,0)
    c=np.clip(c*1.18,0,255).astype(np.uint8);y0,y1=int(e0*h)-8,int(e1*h)+10
    koyu=np.array([(30,22,74),(26,34,26),(44,26,18)][i%3],np.float32);p=c[y0:y1,5:w-5].astype(np.float32);g=cv2.GaussianBlur(p.mean(2),(0,0),9)[...,None];p=koyu*(.45+.75*g/max(1,g.mean()))+rg.normal(0,3,p.shape);c[y0:y1,5:w-5]=np.clip(p,0,255)
    for y in(y0+2,y1-4): c[y:y+2,8:w-8]=(96,160,196)
    im=Image.fromarray(c[...,::-1]);d=ImageDraw.Draw(im);L=[];s=''
    for k in ad.split():
        if s and len(s+' '+k)>10: L.append(s);s=k
        else: s=(s+' '+k).strip()
    L.append(s);n=min(19,int((w-20)/max(len(q) for q in L)/.80),int((y1-y0-26)/len(L)/1.1));f=F(n);yy=(y0+y1)/2-6-(len(L)*n*1.12)/2
    for q in L: d.text((w/2,yy),q,font=f,fill=(214,178,104),anchor='mt');yy+=n*1.12
    d.text((w/2,y1-16),yz,font=F(min(10,int((w-24)/len(yz)/.78))),fill=(196,160,92),anchor='mt');c=np.asarray(im)[...,::-1]
    koy('s%d'%i,c,4+(i%10)*128,4+(i//10)*668)
def yama(c,P,dx):                                          # pleksi çubuğunun üstüne yandaki deri
    m=np.zeros(c.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(P)],255);m=cv2.GaussianBlur(m,(0,0),5)[...,None]/255.;return c*(1-m)+np.roll(c,-dx,1)*m
koy('kapak0',np.clip(yama(warp([(872,480),(976,497),(1029,688),(926,690)],370,640)[:612].repeat(1,0),[(115,-9),(165,-9),(20,520),(-9,620),(-9,500)],95)*1.1,0,255).astype(np.uint8),1290,4);koy('kapak1',np.clip(yama(warp([(884,934),(957,928),(1009,1105),(936,1128)],370,640),[(120,-9),(182,-9),(182,20),(10,395),(-9,395),(-9,330)],100)*1.15,0,255).astype(np.uint8),1668,4)
k=np.zeros((400,370,3),np.float32)+(150,190,214);k*=(1+rg.normal(0,.05,(400,1,1)))*(1-.25*rg.random((400,1,1))**4);koy('sayfa',np.clip(k,0,255).astype(np.uint8),1290,650)
koy('levha',warp([(606,730),(699,728),(699,757),(606,758)],186,58),1668,650,0);koy('etiket',warp([(1059,228),(1132,246),(1130,272),(1057,253)],146,52),1860,650,0)
def yuzey(w,h,r,s,yon): 
    g=rg.normal(0,1,(h,w)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),sigmaX=18 if yon else 2,sigmaY=.6 if yon else 2);b=cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype(np.float32),(0,0),40);b/=b.std();g/=g.std();return np.clip(np.array(r,np.float32)*(1+s*g+.035*b)[...,None],0,255).astype(np.uint8)
m=yuzey(600,300,(140,144,146),.035,1);koy('metal',m,4,1344,255)
p=yuzey(760,560,(196,206,208),.010,0)
for x in(18,742):
    for y in(18,280,542): cv2.circle(p,(x,y),7,(120,124,126),-1,cv2.LINE_AA);cv2.circle(p,(x,y),7,(70,74,76),1,cv2.LINE_AA);cv2.line(p,(x-4,y-2),(x+4,y+2),(60,62,64),1,cv2.LINE_AA)
cv2.rectangle(p,(3,3),(756,556),(90,94,96),2)
for _ in range(60): x,y=rg.integers(0,760),rg.integers(330,560);cv2.line(p,(x,y),(x+int(rg.integers(4,40)),y+int(rg.integers(-3,3))),(150,156,160),1,cv2.LINE_AA)
koy('panel',p,612,1344)
koy('ic',yuzey(560,400,(118,128,134),.02,1),1380,1344,0)
koy('isik',np.full((60,300,3),(214,238,255),np.uint8),1668,730,128);koy('kulp',yuzey(200,200,(92,62,38),.03,0),1668,800)
koy('bez',yuzey(170,200,(60,64,66),.05,0),1874,800)
os.makedirs(K+'Lab/Doku',exist_ok=True);cv2.imwrite(K+'Lab/Doku/T_LB_Kitaplik.png',A);json.dump(dict(yer=Y,ad=[k[0] for k in KT]),open(K+'Lab/Doku/kitap.json','w'))
