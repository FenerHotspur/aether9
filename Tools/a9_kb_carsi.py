# PORT HALCYON, caddenin başındaki bitişik dükkânlar (sahibin cadde resmi, 26 Aralık 17:00): boyası dökülen tuğla, çizgili tenteler, asılı emaye tabelalar, dolu vitrinler, alüminyum saçak.
# -> Paket/Kasaba/SM_KB_{CarsiA,CarsiB,CarsiC}.fbx + T_KB_Carsi.png.   python3 Tools/a9_kb_carsi.py [bak]     Eksen a9_kb_kose.py ile aynı: ön yüz -Y'ye bakar, y=0. Tabela adları kurgu.
import bpy,math,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();s0=open('/home/claude/aether9/Tools/a9_oy_orman.py',encoding='utf-8').read();exec(s0[:s0.index("KD='/home")])
R_='/home/claude/aether9/Kaynak_Varliklar/';K=R_+'Paket/Kasaba/';rg=np.random.default_rng(1964);NX,NY=4096,2048;A=np.zeros((NY,NX,4),'uint8');A[:]=(110,116,118,200);Y={};FT='/home/claude/aether9/Content/Slate/Fonts/BarlowCondensed-Medium.ttf';FB='/root/.fonts/barlow-condensed-latin-600-normal.ttf'
def g(h,w,sx,sy=None):
    sy=sy or sx;f=np.fft.rfft2(rg.normal(0,1,(h,w)));a=np.fft.irfft2(f*np.exp(-2*np.pi**2*((np.fft.rfftfreq(w)[None]*sx)**2+(np.fft.fftfreq(h)[:,None]*sy)**2)),s=(h,w)).astype('f');return (a-a.mean())/a.std()
def kp(ad,t,x,y,a=215):
    h,w=t.shape[:2];A[y:y+h,x:x+w,:3]=np.clip(t[...,:3],0,255);A[y:y+h,x:x+w,3]=a;Y[ad]=(x,y,w,h)
# ---- boyalı tuğla: 3,2 x 1,8 m = 960 x 540 (300 piksel/m); 12 sıra. boya: boyanın rengi, dok: dökülme payı (altından kırmızı tuğla ve harç çıkar)
def tugla(ad,boya,dok,x,y,sac=.0):
    h,w=540,960;sr=24;H_=h/sr;L=w/16.;t=np.zeros((h,w,3),'f');yk=np.zeros((h,w),'f');yy,xx=np.mgrid[0:h,0:w].astype('f');s=np.floor(yy/H_);u=xx/L+.5*(s%2);i=np.floor(u);fu=(u-i)*L;fv=yy-s*H_;ken=np.minimum(np.minimum(fu,L-fu),np.minimum(fv,H_-fv))+.35*g(h,w,2.2)
    m=np.clip((ken-1.5)/1.3,0,1);rn=rg.random((sr,17));ka=rn[s.astype(int)%sr,(i.astype(int))%16];kz=np.float32((62,82,150))*(.72+.5*ka)[...,None]*(1+.07*g(h,w,1.4))[...,None];ha=np.float32((158,168,176))*(1+.06*g(h,w,1.2))[...,None];alt=ha*(1-m[...,None])+kz*m[...,None]
    bo=np.float32(boya[::-1])*(1+.030*g(h,w,1.3)+.030*g(h,w,40)+.045*(ka-.5)*m)[...,None];bo*=(.74+.26*np.clip((ken-.2)/2.4,0,1))[...,None]
    lz=cv2.Sobel(np.clip(ken,0,5),cv2.CV_32F,0,1,ksize=3)/8.;bo*=(1+.13*np.clip(lz,-1,1))[...,None]                                       # üstten gelen ışık: üst kenar açık, alt kenar koyu
    ak=np.clip(g(h,w,5,90)*.6+g(h,w,30,120)*.4-.35,0,1.2);bo=bo*(1-.15*ak[...,None]*np.float32((1.25,1.05,.85)))                                       # yağmur izi, is
    d=np.clip((g(h,w,34)*.62+g(h,w,7)*.5+g(h,w,2)*.22+.25*(ka-.5)-dok)*3.6,0,1);d=(d*(.35+.65*m))[...,None];ke=np.clip(cv2.GaussianBlur(d[...,0],(0,0),1.6)-d[...,0],0,1)[...,None];kp(ad,(bo*(1-d)+alt*d)*(1-.5*ke),x,y)
tugla('krem',(226,216,188),1.75,0,0);tugla('ak',(222,224,218),1.95,964,0);tugla('ten',(196,164,138),2.3,1928,0);tugla('mavi',(168,192,196),1.9,2892,0)
# ---- tente: x boyunca çizgi, y boyunca solma. 1,9 m x (1,7 kumaş + etek)
def tente(ad,a,b,n,x,y):
    h,w=300,480;yy,xx=np.mgrid[0:h,0:w].astype('f');c=((xx/w*n)%1<.5)[...,None];t=np.where(c,np.float32(a[::-1]),np.float32(b[::-1]))*(1+.02*g(h,w,1.)+.05*g(h,w,40,60))[...,None];t*=(1.03-.07*np.abs(np.sin(xx/w*np.pi*4))**6)[...,None];t=t*(1-.13*np.clip(g(h,w,4,80)*.6-.2,0,1)[...,None]*np.float32((1.2,1.,.8)));kp(ad,t,x,y)
tente('t_bej',(232,222,200),(196,180,156),14,0,544);tente('t_kahve',(228,218,198),(112,78,58),5,484,544);tente('t_yesil',(226,224,208),(44,108,96),5,968,544)
# ---- vitrin: 3,2 x 2,4 m; içeride raflar ve mallar, camda karşı kaldırımın soluk yansıması. alfa 44 = cam (akşam içeriden yanar)
FO=cv2.imread(R_+'Paketler_2612/florida70/asil/04_carsi.jpg')                         # camdaki yansıma: sahibin cadde resminin karşı kaldırımı
def vitrin(ad,x,y,cins,tohum):
    r=np.random.default_rng(tohum);h,w=480,640;t=np.zeros((h,w,3),'f');t[:]=np.float32((30,36,42));yy,xx=np.mgrid[0:h,0:w].astype('f');t*=(1.25-.7*yy/h)[...,None]
    PR=dict(kumas=((168,60,52),(214,190,140),(66,98,132),(222,214,200),(120,140,96),(196,130,70)),ayak=((92,56,36),(44,36,32),(150,104,66),(196,178,150)),ilac=((226,226,216),(178,44,40),(60,112,128),(214,186,96),(92,140,104)),ber=((210,206,196),(70,104,118),(168,48,44)),tv=((120,84,52),(62,58,54),(170,160,142),(94,66,44)))[cins]
    for rf in range(4):                                                         # arkadan öne raflar
        z=int(h*(.30+.17*rf));de=.45+.15*rf;cv2.rectangle(t,(18,z),(w-18,z+5+rf),(52*de,72*de,92*de),-1);p=26
        while p<w-50:
            c=np.float32(PR[int(r.integers(len(PR)))][::-1])*de*r.uniform(.55,1.);bw=int(r.integers(14,54) if cins!='tv' else r.integers(60,110));bh=int(h*r.uniform(.05,.13));y0=z-bh
            if cins=='ayak': cv2.ellipse(t,(p+bw//2,z-6),(bw//2,6),0,0,360,c.tolist(),-1,cv2.LINE_AA);cv2.ellipse(t,(p+bw//4,z-12),(bw//4,9),0,0,360,c.tolist(),-1,cv2.LINE_AA)
            elif cins=='ilac' and r.random()<.6: cv2.rectangle(t,(p,y0+8),(p+bw//2,z-1),c.tolist(),-1,cv2.LINE_AA);cv2.rectangle(t,(p+bw//6,y0),(p+bw//3,y0+8),(c*.6).tolist(),-1)
            elif cins=='tv': cv2.rectangle(t,(p,y0-10),(p+bw,z-1),c.tolist(),-1);cv2.rectangle(t,(p+6,y0-3),(p+int(bw*.70),z-8),(82*de,92*de,88*de),-1);cv2.circle(t,(p+int(bw*.85),y0+8),4,(150*de,160*de,170*de),-1,cv2.LINE_AA)
            else: cv2.rectangle(t,(p,y0),(p+bw,z-1),c.tolist(),-1);cv2.line(t,(p,y0),(p+bw,y0),(c*1.35).tolist(),2)
            p+=bw+int(r.integers(3,20))
    if 0:                                                       # mankenler
        for px,c in((150,(150,64,58)),(430,(196,176,120))):
            c=np.float32(c[::-1]);cv2.fillPoly(t,[np.int32([(px-26,190),(px+26,190),(px+20,262),(px+46,408),(px-46,408),(px-20,262)])],(c*.8).tolist(),cv2.LINE_AA);cv2.fillPoly(t,[np.int32([(px-26,190),(px,190),(px-2,262),(px-10,408),(px-46,408),(px-20,262)])],c.tolist(),cv2.LINE_AA);cv2.circle(t,(px,160),17,(140,160,184),-1,cv2.LINE_AA);cv2.rectangle(t,(px-6,172),(px+6,192),(130,150,172),-1)
    if 0:
        for px in(170,430): cv2.rectangle(t,(px-50,210),(px+50,320),(46,42,120),-1);cv2.rectangle(t,(px-36,130),(px+36,214),(50,46,132),-1);cv2.rectangle(t,(px-64,300),(px+64,336),(150,156,160),-1);cv2.rectangle(t,(px-9,336),(px+9,430),(140,146,150),-1)
    t=cv2.GaussianBlur(t,(0,0),1.5)*np.float32((.62,.66,.70));gr_=t.mean(2,keepdims=True);t=gr_+(t-gr_)*.72                                      # içerisi loş; mallar camın arkasında kalır
    a0,b0,a1,b1=((430,330,1230,930),(1010,430,1810,1030),(300,300,1100,900),(700,400,1500,1000),(1180,380,1980,980))[tohum%5];ya=cv2.resize(FO[b0:b1,a0:a1][:,::-1] if tohum%2 else FO[b0:b1,a0:a1],(w,h),interpolation=cv2.INTER_AREA).astype('f');ya=cv2.GaussianBlur(ya,(0,0),1.8)
    k=(.20+.16*np.clip(1-yy/h*1.4,0,1)+.07*np.sin(xx/w*4+tohum))[...,None];t=t*(1-.55*k)+ya*k+g(h,w,1.)[...,None]*1.2;kp(ad,t,x,y,44)
for i,(ad,c) in enumerate((('v_kumas','kumas'),('v_ayak','ayak'),('v_ilac','ilac'),('v_ber','ber'),('v_tv','tv'))): vitrin(ad,i*644,848,c,30+i)
# ---- üst kat penceresi (ahşap, ortası kayıtlı, stor perde) ve dükkân kapısı
def pencere(x,y):
    h,w=420,220;t=np.zeros((h,w,3),'f');t[:]=(60,56,50);t*=(1.3-.5*np.linspace(0,1,h))[:,None,None];t[:150]=np.float32((168,190,200))*(1+.04*g(150,w,3,30))[...,None];t[146:152]*=.7;yy,xx=np.mgrid[0:h,0:w];t+=np.float32((60,48,38))*np.clip(np.sin(xx/60.+yy/90.),0,1)[...,None];al=np.full((h,w),44)
    for a in((0,0,w,14),(0,h-16,w,h),(0,0,14,h),(w-14,0,w,h),(0,204,w,218),(w//2-4,0,w//2+4,h)): t[a[1]:a[3],a[0]:a[2]]=np.float32((206,216,220))*(1+.03*g(h,w,2)[a[1]:a[3],a[0]:a[2]])[...,None];al[a[1]:a[3],a[0]:a[2]]=200
    t[14:20,14:w-14]*=.5;t[218:223,14:w-14]*=.5;kp('pencere',t,x,y);A[y:y+h,x:x+w,3]=al
pencere(3224,848)
def kapi(x,y):
    h,w=480,210;t=np.float32((150,154,154))*(1+.03*g(h,w,2,40))[...,None]*np.ones((h,w,3),'f');al=np.full((h,w),130);yy,xx=np.mgrid[0:h,0:w]
    ic=np.float32((40,44,48))*(1.4-.8*yy/h)[...,None]+np.float32((62,56,50))*np.clip(np.sin(xx/46.+yy/120.+1),0,1)[...,None];t[20:400,22:w-22]=ic[20:400,22:w-22];al[20:400,22:w-22]=44;t[20:26,22:w-22]*=.5;t[245:262,22:w-22]=np.float32((172,178,180));al[245:262,22:w-22]=130;t[300:352,62:148]=np.float32((206,214,216));I=Image.fromarray(np.clip(t,0,255).astype('uint8')[:,:,::-1]);ImageDraw.Draw(I).text((105,326),'OPEN',font=ImageFont.truetype(FB,38),fill=(164,34,30),anchor='mm');kp('kapi',np.asarray(I)[:,:,::-1].astype('f'),x,y);A[y:y+h,x:x+w,3]=al;A[y+300:y+352,x+62:x+148,3]=200
kapi(3448,848)
# ---- emaye tabelalar: kenarı paslı, harfi elle çizilmiş gibi
def tab(ad,w,h,x,y,zem,L,cer=(238,214,150),kad=None):
    S=2;I=Image.new('RGB',(w*S,h*S),zem);d=ImageDraw.Draw(I)
    if kad:
        for k,c in kad: d.rectangle([0,int(k[0]*h*S),w*S,int(k[1]*h*S)],fill=c)
    d.rectangle([6*S,6*S,(w-7)*S,(h-7)*S],outline=cer,width=3*S)
    for s,cx,cy,bo,re in L: d.text((cx*w*S,cy*h*S),s,font=ImageFont.truetype(FB,int(bo*S)),fill=re,anchor='mm')
    t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f');t=t*(.94+.03*g(h,w,1.5)+.05*g(h,w,40))[...,None];yy,xx=np.mgrid[0:h,0:w];ke=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy));ps=np.clip((g(h,w,4)*.6+g(h,w,12)*.6-1.6+np.clip(1-ke/14.,0,1)*1.1)*1.6,0,.9)[...,None];kp(ad,t*(1-ps)+np.float32((46,72,112))*ps,x,y,150)
kr=(240,234,216);KZ=(152,34,28);BE=(236,232,220);YS=(30,74,66);LA=(38,58,92)
tab('s_kumas',520,150,0,1332,(48,74,104),(('GULFSTREAM',.5,.32,66,kr),('DRY GOODS',.5,.70,58,kr)));tab('s_ayak',420,300,524,1332,KZ,(('PORT',.5,.20,62,kr),('SHOE REPAIR',.5,.50,84,kr),('WHILE YOU WAIT',.5,.80,46,kr)))
tab('s_ilac',300,230,948,1332,BE,(('Suncoast',.5,.30,76,LA),('PHARMACY',.5,.68,70,KZ)),(120,130,140));tab('s_ber',330,240,1252,1332,BE,(('DOWNTOWN',.5,.165,54,kr),('BARBER',.5,.50,84,kr),('SHOP',.5,.835,56,kr)),(240,236,220),(((0,.33),KZ),((.33,.67),YS),((.67,1),KZ)))
tab('s_ofis',420,110,1586,1332,BE,(('J. R. WINDHAM  INSURANCE',.5,.33,38,LA),('UPSTAIRS',.5,.72,36,KZ)),(120,130,140));tab('s_tv',560,180,2010,1332,BE,(('EARL\'S RADIO & TELEVISION',.5,.35,50,KZ),('SALES  -  REPAIR  -  TUBES TESTED',.5,.72,36,LA)),(150,150,150))
tab('s_cam',300,80,2574,1332,(60,64,66),(('EST. 1926',.5,.5,54,(214,190,120)),),(214,190,120))
tab('a1',150,200,2574,1416,(224,206,160),(('SUMMER',.5,.22,40,KZ),('SALE',.5,.48,62,KZ),('ALL WEEK',.5,.78,30,LA)),KZ);tab('a2',150,200,2728,1416,(214,224,220),(('SPLASHDOWN',.5,.20,25,LA),('SPECIAL',.5,.38,38,LA),('29c',.5,.70,74,KZ)),LA)
def duz(ad,c,i,a=190,s=.05): x,y=2900+(i%10)*112,1340+(i//10)*112;t=np.float32(c[::-1])*(1+s*g(108,108,2)+s*g(108,108,16))[...,None];A[y:y+108,x:x+108,:3]=t.clip(0,255);A[y:y+108,x:x+108,3]=a;Y[ad]=(x,y,108,108)
for i,z in enumerate((('celik',(168,172,172),120),('koyu',(44,46,48),160),('beton',(168,162,150),220),('zift',(96,94,90),230),('kremd',(218,206,178),205),('akd',(214,216,210),205),('tend',(176,144,120),210),('mavid',(154,178,182),205),('lamba',(255,214,150),30),('karo',(74,90,92),120),('bordo',(116,44,40),170))): duz(*z[:2],i,z[2])
yv=np.linspace(0,1,120);sac=np.float32((176,180,182))[None,None]*(.72+.36*np.abs(np.sin(yv*np.pi*4)))[:,None,None]*(1+.03*g(120,500,30,2))[...,None];kp('sacak',sac,2010,1520,110);kp('sacalt',np.float32((158,164,166))*(.80+.2*np.abs(np.sin(np.linspace(0,1,500)*np.pi*20)))[None,:,None]*np.ones((200,1,1),'f'),2900,1650,120)
# ---- yan duvarlara boyanmış, güneşte solmuş duvar yazıları (tuğlanın üstünde, boyayla birlikte dökülür)
def duvaryazi(ad,zem,x,y,L,cer):
    a,b,w,h=Y[zem];t=np.hstack([A[b:b+h,a:a+w,:3]]*1).astype('f');w2,h2=1200,400;t=cv2.resize(np.vstack([np.hstack([t,t])]*2)[:int(h*2),:int(w*2)],(w2*2,h2*2),interpolation=cv2.INTER_AREA)[:h2,:w2]      # 9 x 3 m; tuğla ölçüsü yakın kalır
    I=Image.new('RGB',(w2*2,h2*2),(0,0,0));M=Image.new('L',(w2*2,h2*2),0);d=ImageDraw.Draw(I);m=ImageDraw.Draw(M)
    d.rectangle([20,20,w2*2-20,h2*2-20],fill=cer[0]);m.rectangle([20,20,w2*2-20,h2*2-20],fill=215);d.rectangle([44,44,w2*2-44,h2*2-44],outline=cer[1],width=10)
    for s,cx,cy,bo,re,f in L: d.text((cx*w2*2,cy*h2*2),s,font=ImageFont.truetype(f,bo*2),fill=re,anchor='mm')
    i=np.asarray(I.resize((w2,h2),Image.LANCZOS))[:,:,::-1].astype('f');k=np.asarray(M.resize((w2,h2),Image.LANCZOS)).astype('f')/255;l=t.mean(2);dk=np.clip((l/np.maximum(cv2.GaussianBlur(l,(0,0),9),1)),.45,1.3)[...,None];as_=np.clip(1.02+.20*g(h2,w2,26,60)+.17*g(h2,w2,3),.10,1);kir=((t[...,2]-t[...,0])>70)[...,None]*1.
    k=(k*as_)[...,None]*(1-.9*kir);kp(ad,t*(1-k)+(i*.86+22)*dk*k,x,y,215)
duvaryazi('duv0','krem',0,1644,(('PORT HALCYON',.5,.30,128,(236,226,200),FB),('FLORIDA',.5,.56,64,(230,190,96),FB),('YOU CAN SEE IT FROM HERE',.5,.80,50,(236,226,200),FT)),((40,74,92),(230,190,96)))
duvaryazi('duv1','ten',1204,1644,(('GULFSTREAM DRY GOODS',.5,.27,88,(46,58,84),FB),('WORK CLOTHES   HATS   PATIENCE',.5,.55,56,(150,44,34),FB),('SINCE 1926',.5,.79,48,(46,58,84),FT)),((226,212,178),(150,44,34)))
cv2.imwrite(K+'T_KB_Carsi.png',A)
if 'doku' in sys.argv: cv2.imwrite('/tmp/x/carsi_doku.jpg',cv2.resize(A[:1800,:,:3],(2048,900),interpolation=cv2.INTER_AREA));sys.exit()
# ================ MODEL
MT=['KB_Carsi'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);exec(s0[s0.index("def yaz_(ad,u1=None):"):s0.index("L=24.\n")])
_k=open('/home/claude/aether9/Tools/a9_kb_kose.py',encoding='utf-8').read();exec(_k[_k.index("def bol(ad,a,b,g=1.5)"):_k.index("say=lambda")].replace("cati(x0,x1,d,z,ad='beton'","cati_(x0,x1,d,z,ad='beton'"))
BX,BZ=3.2,1.8
def duvar(ad,x0,x1,z0,z1,D=(),y=0.):                                               # delikli tuğla yüz: D = (x0,x1,z0,z1)
    xs=sorted({x0,x1,*[v for d in D for v in d[:2]]});zs=sorted({z0,z1,*[v for d in D for v in d[2:]]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):
            if any(p<=a+1e-6 and b<=r+1e-6 and s<=c+1e-6 and d<=t+1e-6 for p,r,s,t in D): continue
            p=a
            while p<b-1e-6:
                e=min(b,(math.floor(p/BX+1e-6)+1)*BX);k=c
                while k<d-1e-6:
                    f=min(d,(math.floor(k/BZ+1e-6)+1)*BZ);u0=p/BX-math.floor(p/BX+1e-6);u1=u0+(e-p)/BX;v0=k/BZ-math.floor(k/BZ+1e-6);v1=v0+(f-k)/BZ;q([(p,y,k),(e,y,k),(e,y,f),(p,y,f)],[bol(ad,u0,1-v0),bol(ad,u1,1-v0),bol(ad,u1,1-v1),bol(ad,u0,1-v1)]);k=f
                p=e
def oyuk(d,g_,ren,alt='beton'):                                                     # açıklığın söveleri
    a,b,c,e=d;k=((0,0),(1,0),(1,1),(0,1))
    q([(a,0,c),(a,g_,c),(a,g_,e),(a,0,e)],[bol(ren,*t) for t in k]);q([(b,g_,c),(b,0,c),(b,0,e),(b,g_,e)],[bol(ren,*t) for t in k]);q([(a,g_,e),(b,g_,e),(b,0,e),(a,0,e)],[bol(ren,*t) for t in k]);q([(a,0,c),(b,0,c),(b,g_,c),(a,g_,c)],[bol(alt,*t) for t in k])
def kor(ad,a0,b0,u,v): x,y,w,h=Y[ad];return None
def dukkan(x0,x1,v,ren,kx,tab_='karo',ust=2.95):                                   # vitrin sırası: ortada içeri çekik kapı, eğik yan camlar, altta karo etek, alüminyum çerçeve
    e=.55;kw=.52;g_=1.15;on_=lambda P,Q,z0,z1,ad,a0=0.,a1=1.:q([(P[0],P[1],z0),(Q[0],Q[1],z0),(Q[0],Q[1],z1),(P[0],P[1],z1)],[bol(ad,a0,1),bol(ad,a1,1),bol(ad,a1,0),bol(ad,a0,0)])
    PL=[(x0,.10),(kx-1.05,.10),(kx-kw,g_),(kx+kw,g_),(kx+1.05,.10),(x1,.10)]
    for i,(P,Q) in enumerate(zip(PL,PL[1:])):
        if i==2: on_(P,Q,.03,ust,'kapi');continue
        L=math.hypot(Q[0]-P[0],Q[1]-P[1]);on_(P,Q,.0,e,tab_,0,min(1,L));f=min(L/3.2,1.);a=.0 if i<2 else 1-f;on_(P,Q,e,ust,v,a,a+f)
        t=np.array((Q[0]-P[0],Q[1]-P[1]))/L;nn=np.array((t[1],-t[0]))*.035
        for z,k in((e,.07),(ust-.05,.09)): on_(tuple(np.array(P)+nn),tuple(np.array(Q)+nn),z,z+k,'celik');q([(P[0]+nn[0],P[1]+nn[1],z+k),(Q[0]+nn[0],Q[1]+nn[1],z+k),(Q[0],Q[1],z+k),(P[0],P[1],z+k)],[bol('celik',*s) for s in((0,0),(1,0),(1,1),(0,1))])
        n=max(1,round(L/1.7))
        for j in range(n+1): p=np.array(P)+t*L*j/n;boru([(p[0]+nn[0],p[1]+nn[1],e),(p[0]+nn[0],p[1]+nn[1],ust)],.030,'celik',5)
    q([(kx-1.05,.10,.035),(kx+1.05,.10,.035),(kx+kw,g_,.035),(kx-kw,g_,.035)],[bol('beton',*s) for s in((0,1),(1,1),(.8,0),(.2,0))]);q([(kx-kw,g_,ust),(kx+kw,g_,ust),(kx+1.05,.10,ust),(kx-1.05,.10,ust)],[bol(ren,*s) for s in((.2,0),(.8,0),(1,1),(0,1))])
    q([(x0,.10,ust),(x1,.10,ust),(x1,0,ust),(x0,0,ust)],[bol(ren,*s) for s in((0,0),(1,0),(1,1),(0,1))])
def asili(ad,x,z,w,h,cik=.35):                                                      # duvara dik asılı çift yüzlü tabela
    y0,y1=-cik,-cik-w
    U_=[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))];q([(x-.045,y0,z),(x-.045,y1,z),(x-.045,y1,z+h),(x-.045,y0,z+h)],U_);q([(x+.045,y1,z),(x+.045,y0,z),(x+.045,y0,z+h),(x+.045,y1,z+h)],U_)      # her iki yanından düz okunur
    for a,b,c,d in((y0,z,y1,z),(y1,z,y1,z+h),(y1,z+h,y0,z+h),(y0,z+h,y0,z)): boru([(x,a,b),(x,c,d)],.048,'koyu',4)
    boru([(x,.02,z+h+.10),(x,y1-.05,z+h+.10)],.022,'koyu',6);[boru([(x,y_,z+h),(x,y_,z+h+.10)],.010,'koyu',4) for y_ in(y0-.08,y1+.08)];boru([(x,.0,z+h+.75),(x,y1+.15,z+h+.11)],.008,'koyu',4)
def duztab(ad,x,z,w,h,y=-.06): ku((x,y/2,z+h/2),(w,-y,h),'koyu');q([(x-w/2,y-.004,z),(x+w/2,y-.004,z),(x+w/2,y-.004,z+h),(x-w/2,y-.004,z+h)],[bol(ad,*t) for t in((0,1),(1,1),(1,0),(0,0))])
def silme(x0,x1,z,ren,k=1.,dis=True):                                              # korniş: üç kademe ve diş sırası
    for dz,cy,hh in((0,.10,.10),(.10,.18,.09),(.19,.30,.12)): ku(((x0+x1)/2,-cy*k/2,z+dz*k+hh*k/2),(x1-x0+.02,cy*k,hh*k),ren)
    if dis:
        n=int((x1-x0)/.34)
        for i in range(n): ku((x0+(i+.5)*(x1-x0)/n,-.07*k,z-.07*k),(.13,.14*k,.14*k),ren)
def kabuk(x0,x1,d,h,ad,ren,sol=True,sag=True,hs=None,hd=None):                      # yan ve arka duvar, çatı, parapet
    if sol: dose(ad,(x0,d,0),(0,-1,0),(0,0,1),d,h,BX,BZ)
    if sag: dose(ad,(x1,0,0),(0,1,0),(0,0,1),d,h,BX,BZ)
    dose(ad,(x1,d,0),(-1,0,0),(0,0,1),x1-x0,h,BX,BZ);z=h-.45;dose('zift',(x0,0,z),(1,0,0),(0,1,0),x1-x0,d,2.4,2.4)
    for c,s in((((x0+x1)/2,.13,h+.03),(x1-x0+.04,.34,.10)),(((x0+x1)/2,d-.13,h+.03),(x1-x0+.04,.34,.10)),((x0+.13,d/2,h+.03),(.34,d,.10)),((x1-.13,d/2,h+.03),(.34,d,.10))): ku(c,s,'beton')
    for (a,b),(c,e) in(((x0,.26),(x1,.26)),((x0+.26,d),(x0+.26,0)),((x1-.26,0),(x1-.26,d))): q([(c,e,z),(a,b,z),(a,b,h),(c,e,h)],[bol(ren,*t) for t in((0,1),(1,1),(1,0),(0,0))])
    ku(((x0+x1)/2+.8,d*.55,z+.45),(1.5,1.2,.9),'celik');tor(((x0+x1)/2-1.2,d*.35,z),(0,0,1),[(0,.10),(.8,.10),(.82,.16),(.95,.02)],'celik',8)
exec(open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read().split("def tor(")[0][:0]);_a=open('/home/claude/aether9/Tools/a9_sl_alet.py',encoding='utf-8').read();exec(_a[_a.index("def tor("):_a.index("def ",_a.index("def tor(")+9)])
def panel(x0,x1,z0,z1,ren): [ku(c,s,ren) for c,s in((((x0+x1)/2,-.03,z0),(x1-x0,.07,.07)),(((x0+x1)/2,-.03,z1),(x1-x0,.07,.07)),((x0,-.03,(z0+z1)/2),(.07,.07,z1-z0)),((x1,-.03,(z0+z1)/2),(.07,.07,z1-z0)))]
say=lambda:sum(len(f)-2 for f in F);D_=11.5
# ---- A (sola dizilen, 19 m): ten rengi tuğla kumaşçı 9,6 m + beyaz tuğla ayakkabı tamircisi 9,4 m
x0,xm,x1=-9.5,.1,9.5;UZ=3.0
d1=(x0+.55,xm-.45,.0,UZ);duvar('ten',x0,xm,0,6.0,(d1,));dukkan(d1[0],d1[1],'v_kumas','tend',-4.75);panel(x0+1.0,xm-.9,4.35,5.10,'tend');silme(x0,xm,5.52,'tend',.62);tente(x0+.35,xm-.25,3.62,1.75,.86,'t_bej');duztab('s_kumas',-4.75,4.42,2.35,.62)
d2=(xm+.45,x1-.55,.0,UZ);duvar('ak',xm,x1,0,5.45,(d2,));dukkan(d2[0],d2[1],'v_ayak','akd',4.8);panel(xm+.9,x1-1.0,4.05,4.60,'akd');silme(xm,x1,4.98,'akd',.55,False);tente(xm+.25,x1-.35,3.56,1.65,.80,'t_kahve');asili('s_ayak',7.7,3.95,1.55,1.10,.45)
P=[(x0-.006,10.2,2.0),(x0-.006,1.2,2.0),(x0-.006,1.2,5.0),(x0-.006,10.2,5.0)];q(P,[bol('duv1',*t) for t in((0,1),(1,1),(1,0),(0,0))])
duztab('a1',-8.1,1.35,.42,.56,.09);kabuk(x0,xm,D_,6.0,'ten','tend');kabuk(xm,x1,D_-1,5.45,'ak','akd',False);print('carsiA',say());yaz_('SM_KB_CarsiA')
# ---- B (sağa, 19 m): krem eczane 6,4 m + iki katlı krem tuğla: berber ve üst kat ofisleri 12,6 m
xm=-3.1;d1=(x0+.45,xm-.40,.0,UZ);duvar('krem',x0,xm,0,5.3,(d1,));dukkan(d1[0],d1[1],'v_ilac','kremd',-6.3);silme(x0,xm,4.86,'kremd',.5,False);tente(x0+.25,xm-.2,3.52,1.6,.80,'t_yesil');duztab('s_ilac',-7.3,3.72,1.25,.96)
PW=[(xm+1.25+i*2.55,xm+2.35+i*2.55,5.05,7.05) for i in range(4)]+[];PW.append((xm+1.25+4*2.55-.35,xm+2.35+4*2.55-.35,5.05,7.05)) if 0 else None
d2=(xm+.5,xm+6.0,.0,UZ);d3=(xm+6.6,x1-.55,.0,UZ);duvar('krem',xm,x1,0,8.9,(d2,d3,*PW));dukkan(d2[0],d2[1],'v_ber','kremd',xm+3.2);dukkan(d3[0],d3[1],'v_tv' if 0 else 'v_kumas','kremd',xm+9.4)
for d in PW:
    oyuk(d,.16,'kremd');q([(d[0],.16,d[2]),(d[1],.16,d[2]),(d[1],.16,d[3]),(d[0],.16,d[3])],[bol('pencere',*t) for t in((0,1),(1,1),(1,0),(0,0))]);ku(((d[0]+d[1])/2,-.05,d[2]-.05),(d[1]-d[0]+.22,.24,.10),'kremd');ku(((d[0]+d[1])/2,-.03,d[3]+.12),(d[1]-d[0]+.30,.10,.24),'kremd')
silme(xm,x1,8.30,'kremd',1.05);ku(((xm+x1)/2,-.05,7.72),(x1-xm,.11,.10),'kremd');ku(((xm+x1)/2,-.05,4.62),(x1-xm,.11,.12),'kremd')
z=3.42;q([(xm+.2,-2.1,z+.26),(x1-.2,-2.1,z+.26),(x1-.2,0,z+.26),(xm+.2,0,z+.26)],[bol('zift',*t) for t in((0,1),(1,1),(1,0),(0,0))]);q([(xm+.2,0,z),(x1-.2,0,z),(x1-.2,-2.1,z),(xm+.2,-2.1,z)],[bol('sacalt',*t) for t in((0,0),(1,0),(1,1),(0,1))]);q([(xm+.2,-2.1,z),(x1-.2,-2.1,z),(x1-.2,-2.1,z+.26),(xm+.2,-2.1,z+.26)],[bol('sacak',*t) for t in((0,1),(1,1),(1,0),(0,0))])
for x,s in((xm+.2,-1),(x1-.2,1)): P=[(x,0,z),(x,-2.1,z),(x,-2.1,z+.26),(x,0,z+.26)];q(P if s<0 else [(x,-2.1,z),(x,0,z),(x,0,z+.26),(x,-2.1,z+.26)],[bol('sacak',*t) for t in((0,1),(.2,1),(.2,0),(0,0))])
for i in range(5): x=xm+.6+i*(x1-xm-1.2)/4;boru([(x,0,4.75),(x,-1.85,z+.26)],.013,'celik',5)                      # saçağı duvardan tutan çubuklar
for x in(xm+2.,xm+6.2,xm+10.4): tor((x,-1.05,z-.004),(0,0,-1),[(0,.14),(.02,.13),(.03,0)],'lamba',12)
asili('s_ber',xm+1.0,3.80,1.32,.96,.75);duztab('s_ofis',xm+8.4,3.86,2.1,.55);duztab('a2',xm+7.1,1.3,.42,.56,.09)
tor((xm+.28,-.14,1.45),(0,0,1),[(0,.05),(.02,.09),(.09,.09),(.10,.065),(.66,.065),(.67,.09),(.74,.09),(.80,.05),(.82,0)],'celik',12);[boru([(xm+.28+.070*math.cos(a+t*3.9),-.14+.070*math.sin(a+t*3.9),1.56+.54*t) for t in np.linspace(0,1,9)],.013,c,4) for a,c in((0,'bordo'),(2.1,'mavid'),(4.2,'bordo'))]      # berber direği
q([(x1+.006,1.1,4.4),(x1+.006,10.4,4.4),(x1+.006,10.4,7.5),(x1+.006,1.1,7.5)],[bol('duv0',*t) for t in((0,1),(1,1),(1,0),(0,0))])
kabuk(x0,xm,D_-1.5,5.3,'krem','kremd',True,False);kabuk(xm,x1,D_,8.9,'krem','kremd');print('carsiB',say());yaz_('SM_KB_CarsiB')
# ---- C (6,8 m): açık mavi tuğla, radyo ve televizyon tamircisi (bakkal ile hırdavatçının arası)
x0,x1=-3.4,3.4;d1=(x0+.45,x1-.45,.0,UZ);duvar('mavi',x0,x1,0,5.6,(d1,));dukkan(d1[0],d1[1],'v_tv','mavid',.9);panel(x0+.8,x1-.8,4.50,5.02,'mavid');silme(x0,x1,5.18,'mavid',.45,False);tente(x0+.25,x1-.25,3.56,1.6,.80,'t_kahve');duztab('s_tv',0,3.70,3.3,.70)
boru([(1.8,4,5.1),(1.8,4,8.6)],.025,'celik',6);[boru([(1.8-w_,4,z_),(1.8+w_,4,z_)],.010,'celik',4) for w_,z_ in((.9,8.5),(.75,8.25),(.62,8.0),(.5,7.75))]
kabuk(x0,x1,9.,5.6,'mavi','mavid');print('carsiC',say());yaz_('SM_KB_CarsiC')

if 'bak' in sys.argv:
    sc=bpy.context.scene;m=bpy.data.materials.new('b');m.use_nodes=True;n=m.node_tree;x=n.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(K+'T_KB_Carsi.png');x.image.alpha_mode='CHANNEL_PACKED';b_=n.nodes['Principled BSDF'];b_.inputs['Roughness'].default_value=.8;n.links.new(x.outputs[0],b_.inputs[0])
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for ad,px in(('CarsiA',0),('CarsiB',19.05),('CarsiC',32.4)):
        bpy.ops.import_scene.fbx(filepath=K+'SM_KB_%s.fbx'%ad);o=[o for o in bpy.context.selected_objects if o.type=='MESH'][0];o.location.x=px;o.data.materials.clear();o.data.materials.append(m)
    pl=bpy.data.meshes.new('z');pl.from_pydata([(-60,-60,0),(90,-60,0),(90,60,0),(-60,60,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('z');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.33,.31,.28,1);pl.materials.append(gm);sc.collection.objects.link(bpy.data.objects.new('z',pl))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.72,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8;l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=4.2;l.data.angle=.01;l.rotation_euler=(math.radians(38),math.radians(16),0);sc.collection.objects.link(l)
    c=bpy.data.cameras.new('c');c.lens=26;c.clip_end=500;q_=bpy.data.objects.new('c',c);sc.collection.objects.link(q_);sc.camera=q_;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=1280,720;sc.view_settings.view_transform='Standard';J=[]
    for i,(P,yaw,pi_) in enumerate((((-10.5,-8.,1.7),-52,4),((16.,-10.5,1.7),-6,8))): q_.location=P;q_.rotation_euler=(math.radians(90+pi_),0,math.radians(yaw));sc.render.filepath='/tmp/x/ca%d.png'%i;bpy.ops.render.render(write_still=True);J.append(cv2.imread('/tmp/x/ca%d.png'%i))
    cv2.imwrite('/tmp/x/ca.jpg',np.vstack(J))
