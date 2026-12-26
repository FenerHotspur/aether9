# Orman yolu (sahibin orman yolu paketi, 25 Aralık 16:44): 24 m'lik asfalt ve toprak parçaları, orman kümeleri, direk, çit, levha -> Paket/Orman/SM_OY_*.fbx + T_OY_*.png.  python3 Tools/a9_oy_orman.py
# Parça ekseni, metre: +X gidiş yönü, x 0..24; +Y sol; yolun ortası y=0. Oyun bu parçaları yolcunun çevresinde dizer (A9ExpeditionTrail.cpp).
import bpy,bmesh,math,os,json,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);O=1.
exec(s_[s_.index("def ac("):s_.index("A=np.zeros")]);A=np.zeros((2048,2048,4),'uint8');A[:]=(96,98,98,200);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
KD='/home/claude/aether9/Kaynak_Varliklar/Paket/Dis/';K=os.environ.get('A9_OY','/home/claude/aether9/Kaynak_Varliklar/Paket/Orman/');os.makedirs(K,exist_ok=True);G_L='/home/claude/aether9/Kaynak_Varliklar/Paketler_2412/orman_yolu/asil/'
im=lambda n:cv2.imread(glob.glob(G_L+n+'_*')[0]);S1,S2,S3=im('01'),im('02'),im('03')
g_=open('/home/claude/aether9/Tools/a9_dv_gol.py',encoding='utf-8').read();exec(g_[g_.index("def dose("):g_.index("cv2.imwrite(K+'T_DV_GolKum")])
def boyuna(t,w=60):                                                       # yalnız gidiş yönünde dikişsiz (dikey eksen)
    t=t.astype('f');h=t.shape[0];k=np.linspace(0,1,w)[:,None,None];t[:w]=t[:w]*k+t[h-w:]*(1-k);return t[:h-w]
# --- asfalt: iki şerit 6,4 m; ortası resim 02 sol üst, kenarı sağ alt (ufalanan omuz). Doku: yatay 9 m, dikey 6 m
W=1024;as_=boyuna(S2[4:372,4:300],50);as2=boyuna(S2[4:372,368:664],50);ke=boyuna(S2[384:752,680:1340],50);bant=boyuna(S2[4:372,306:366],50)
H0=as_.shape[0];kuru=lambda t,w_:cv2.resize(t.astype('uint8'),(w_,1024),interpolation=cv2.INTER_CUBIC).astype('f')
yol=np.zeros((1024,1024,3),'f');px=1024/9.
sol=int(1.3*px);ser=int(3.2*px)
def yan(t,k,w=60):                                                        # yan yana iki kopya: ikincisi boyuna kaydırılır, araları karışır (ayna izi olmasın)
    u=np.roll(t,k,0);g=np.linspace(0,1,w)[None,:,None];m_=t[:,-w:]*(1-g)+u[:,:w]*g;return np.hstack([t[:,:-w],m_,u[:,w:]])
a1=kuru(yan(as_,H0//2)[:,:520],ser+20);a2=kuru(yan(as2,H0//3)[:,60:580],ser+20);kn=kuru(ke,int(3.4*px));o=512
esit=lambda t:t/cv2.GaussianBlur(t,(0,0),90).clip(8,None)*np.float32((122,126,128))
yol[:,o-ser-20:o]=esit(a1);yol[:,o:o+ser+20]=esit(a2);kr=int(3.4*px*.30)
def kar(dst,src,x0,ters):                                                 # omuz: asfalttan çakıla
    src=src[:,::-1] if ters else src;w=src.shape[1];x1=x0+w;a=max(0,-x0);b=min(w,1024-x0);m=np.ones((1024,w,1),'f');g=np.linspace(0,1,70)[None,:,None];m[:,-70:] if ters else 0
    if ters: m[:,w-70:]=1-g
    else: m[:,:70]=g
    d=dst[:,x0+a:x0+b];dst[:,x0+a:x0+b]=d*(1-m[:,a:b])+src[:,a:b]*m[:,a:b]
kar(yol,kn,o+ser-kr-10,False);kar(yol,kn[::-1],o-ser+kr+10-kn.shape[1],True)
b=kuru(bant,int(.16*px*1.5));mk=((b[...,2]-b[...,0])>55).astype('f');mk=cv2.GaussianBlur(mk,(0,0),1.)[...,None];x0=o-b.shape[1]//2;ks=np.zeros((1024,1,1),'f');ks[:512]=1;yol[:,x0:x0+b.shape[1]]=yol[:,x0:x0+b.shape[1]]*(1-mk*ks)+b*mk*ks    # kesik sarı çizgi: 3 m dolu 3 m boş
for x in(o-ser+34,o+ser-34):                                              # aşınmış beyaz kenar çizgisi
    w=11;m=np.clip((cv2.GaussianBlur(rg.normal(0,1,(1024,w)).astype('f'),(0,0),2.5)*4+.35)*1.6,0,.82)[...,None];yol[:,x-w//2:x-w//2+w]=yol[:,x-w//2:x-w//2+w]*(1-m)+np.float32((188,194,196))*m
cv2.imwrite(K+'T_OY_Asfalt.png',yol.clip(0,255).astype('uint8'))
# --- toprak: 3,6 m iz, ortada ot; doku 6 x 4 m. Kuru iz sağ üst; kenar iğne yaprak sol alt
to=boyuna(S2[4:372,680:1338],50);t=kuru(to,int(1024*3.9/6));cm=boyuna(S2[384:752,4:120],50);cm=kuru(cm,220);cm2=kuru(boyuna(S2[384:752,520:664],50),240);top=np.zeros((1024,1024,3),'f');x0=(1024-t.shape[1])//2;top[:]=np.median(t.reshape(-1,3),0);top[:,x0:x0+t.shape[1]]=t
def ker(src,x0,ters): kar(top,src,x0,ters)
ker(cm,-10,True);ker(cm2,1024-230,False);cv2.imwrite(K+'T_OY_Toprak.png',top.clip(0,255).astype('uint8'))
cv2.imwrite(K+'T_OY_Orman_Zemin.png',dose(np.vstack([S2[384:752,520:664],S2[384:752,520:664][::-1]]).repeat(1,1) if False else cv2.resize(S2[384:752,520:664],(620,620),interpolation=cv2.INTER_CUBIC),512,110))
# --- YENİ YOL (sahibin isteği, 25 Aralık 18:01: "beyaz ve yeni bir sayfa açmak gibi olsun hayatta"; 18:02: "güneşli rengarenk bir bisiklet yolculuğu"):
# 1960'ların kabuklu açık betonu yeni dökülmüş, çizgiler taze; yanında çim ve beyaz kum. Yukarıdaki çatlak asfalt T_OY_AsfaltEski olarak durur (eski, bırakılmış yerler için).
import shutil;shutil.copy(K+'T_OY_Asfalt.png','/tmp/T_OY_AsfaltEski.png')
def donr(n,sg,sy=None):                                                    # dikişsiz gürültü, 0 ortalama 1 sapma
    f=np.fft.fftfreq(n)[:,None],np.fft.fftfreq(n)[None];sy=sy or sg;b=np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(n,n)))*np.exp(-2*math.pi**2*((f[0]*sy)**2+(f[1]*sg)**2))).real;return (b/b.std()).astype('f')
def cim(n,adet,boy,seed):                                                 # tepeden taze çim: kısa yapraklar, uçları güneşli; dikişsiz
    r0=np.random.default_rng(seed);t=np.zeros((n,n,3),'f');t[:]=np.float32((38,86,56))*(1+.16*donr(n,30))[...,None]
    for k in range(adet):
        x,y=r0.uniform(0,n,2);a=r0.uniform(0,2*math.pi);L=boy*r0.uniform(.5,1.3);u=k/adet;c=np.float32((40,112,72))*(1-u)+np.float32((74,186,128))*u;c=c*r0.uniform(.75,1.15)+np.float32((0,10,34))*(r0.random()<.12)*r0.uniform(.4,1.3);e=(x+L*math.cos(a),y+L*math.sin(a))
        for ox in(-n,0,n):
            if -L<x+ox<n+L:
                for oy in(-n,0,n):
                    if -L<y+oy<n+L: cv2.line(t,(int((x+ox)*8),int((y+oy)*8)),(int((e[0]+ox)*8),int((e[1]+oy)*8)),tuple(map(float,c)),1+(k%5==0),cv2.LINE_AA if t.dtype==np.uint8 else 8,3)
    return cv2.GaussianBlur(t,(0,0),.55)
CM=cim(1024,60000,15,5);CM=CM.mean(2,keepdims=True)*.20+CM*np.float32((.80,.78,.86));cv2.imwrite(K+'T_OY_Orman_Zemin.png',cv2.resize(CM,(512,512),interpolation=cv2.INTER_AREA).clip(0,255).astype('uint8'))
kum_=np.float32((196,214,224))*(1+.045*donr(1024,1.)+.035*donr(1024,9)+.03*donr(1024,40))[...,None]
sed=donr(1024,1.4);kum_=kum_*(1-np.clip(sed-2.3,0,1)*.35)[...,None]+np.float32((246,248,250))*(np.clip(-sed-2.4,0,1)*.8)[...,None]      # kabuk kırıkları
be=np.float32((190,198,200))*(1+.030*donr(1024,.9)+.018*donr(1024,4)+.020*donr(1024,70,160))[...,None];ag=donr(1024,1.2);be=be*(1-np.clip(ag-2.2,0,1)*.28)[...,None]+np.float32((222,228,232))*(np.clip(-ag-2.3,0,1)*.6)[...,None]
xm=(np.arange(1024)-512)/px;tek=sum(np.exp(-((np.abs(xm)-c)/.34)**2) for c in(.85,2.35));be*=(1-.045*tek)[None,:,None]
for yk in(0,): be[yk:yk+3]*=.62;be[yk+3:yk+6]*=1.05                        # genleşme derzi, 6 m'de bir
def boya(x,w,renk,y0=0,y1=1024): m=(.94-np.clip(donr(1024,1.)[y0:y1,x-w//2:x-w//2+w]-2.1,0,.5))[...,None];be[y0:y1,x-w//2:x-w//2+w]=be[y0:y1,x-w//2:x-w//2+w]*(1-m)+np.float32(renk)*m
boya(512,15,(36,176,244),0,512);boya(512-ser+30,13,(250,252,252));boya(512+ser-30,13,(250,252,252))
def sinir(xk,g,gen): return np.clip((np.abs(xm)[None,:]-(xk+gen*donr(1024,14)))/g+.5,0,1)[...,None]
m1=sinir(3.30,.03,.006);m2=sinir(3.86,.10,.085);yol=be*(1-m1)+kum_*m1;yol=yol*(1-m2)+cv2.resize(CM,(1024,1024))*m2;cv2.imwrite(K+'T_OY_Asfalt.png',yol.clip(0,255).astype('uint8'))
xt=(np.arange(1024)-512)/1024*6;iz=sum(np.exp(-((np.abs(xt)-.80)/.17)**4) for _ in(0,));dis=(np.sin(np.arange(1024)/1024*2*math.pi*56)[:,None]*np.sin((np.abs(xt)[None]-.8)*62))*iz[None]
tp=kum_*(1-.075*iz[None,:,None]+.035*dis[...,None]);orta=np.clip(1-np.abs(xt)/.34+.35*donr(1024,10),0,1);orta=np.clip(orta*1.4,0,1)[...,None];tp=tp*(1-orta*.85)+CM*orta*.85
m3=np.clip((np.abs(xt)[None]-(1.52+.10*donr(1024,16)))/.14+.5,0,1)[...,None];cv2.imwrite(K+'T_OY_Toprak.png',(tp*(1-m3)+CM*m3).clip(0,255).astype('uint8'))
# --- eşya atlası (resim 01)
D=lambda x0,y0,x1,y1,w,h:ac(S1,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],w,h)
koy('direk',D(140,120,170,680,160,1500),0,0,225);koy('kol',ac(S1,[(66,98),(255,118),(255,132),(66,112)],900,70),164,0,225);koy('seramik',D(76,78,86,96,60,100),1070,0,40);koy('oluk',ac(S1,[(262,505),(408,498),(408,540),(262,552)],700,190),164,74,130);koy('dikme',D(254,622,284,690,140,320),164,268,225);koy('beton',D(684,600,712,684,200,560),308,268,225);koy('cubuk',ac(S1,[(705,518),(995,538),(995,552),(705,532)],1100,60),900,268,150);koy('levha',D(1090,376,1170,458,360,360),900,332,130);koy('levdik',D(1124,470,1134,680,50,500),1264,332,140);koy('kutu',D(1218,484,1268,552,300,400),1318,332,220);koy('kutdik',D(1220,560,1238,680,90,420),1622,332,225);koy('cati',ac(S1,[(1198,452),(1262,450),(1274,472),(1200,474)],300,120),1716,332,220)
for i,(ad,c) in enumerate(dict(tel=(40,40,42),pas=(98,58,38),su=(60,64,58)).items()): koy(ad,np.float32(c[::-1])*(1+gur(80,80,2,.4)),512+i*84,268)
def yazi(ad,L,x,y,w,h,z):
    I=Image.new('RGB',(w*2,h*2),z);d=ImageDraw.Draw(I);[d.text((w,py*h*2),s,font=F_(yk*2),fill=(44,44,42),anchor='mm') for s,py,yk in L];t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')*(1+gur(h,w,1.5,.5)+gur(h,w,14,2.));p=np.clip((cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),5)*11-1.5)*2,0,1)[...,None]*.7;koy(ad,t*(1-p)+np.float32((40,66,104))*p,x,y,150)
yazi('l_gol',(('ULUMAY',.30,66),('LAGOON',.56,66),('2 MI',.82,48)),0,1510,360,300,(196,196,184));yazi('l_yol',(('PAVEMENT',.34,58),('ENDS',.66,72)),364,1510,360,300,(206,164,46));yazi('l_us',(('CAPE HALCYON',.36,44),('GATE 3',.68,58)),728,1510,360,300,(196,196,184))
cv2.imwrite(K+'T_OY_Esya.png',A)
# --- bitki atlası: temiz kesilmiş çizimler (T_DV_Bitki, T_DV_GolBitki) tek dokuda
SB=cv2.imread(KD+'T_DV_Bitki.png',-1);SG=cv2.imread(KD+'T_DV_GolBitki.png',-1);JB=json.load(open(KD+'bitki.json'));JG=json.load(open(KD+'golbitki.json'))
AL=[('Cam1','B',.9),('Cam2','B',.9),('Palm1','B',.8),('Palm2','B',.85),('Palm3','B',.85),('Mese','G',1.),('Cam','G',.72),('Uzum','G',.8),('Pal1','G',.9),('Pal2','G',.8),('Sabal1','B',1.),('Sabal2','B',1.),('Cali1','B',1.),('Cali2','B',1.),('Cali4','B',1.),('Yulaf1','G',.9),('Yulaf2','G',.9),('Ot1','B',1.),('Ot2','B',1.)]
AB=np.zeros((2048,2048,4),'uint8');AB[...,:3]=(30,66,54);YB={};xx=yy=2;sh=0;PR=[]
for ad,k,f in AL: x,y,w,h,m=(JB if k=='B' else JG)[ad];t=cv2.resize((SB if k=='B' else SG)[y:y+h,x:x+w],None,fx=f,fy=f,interpolation=cv2.INTER_AREA);PR.append((ad,t,m))
for ad,t,m in sorted(PR,key=lambda p:-p[1].shape[0]):
    h,w=t.shape[:2]
    if xx+w>2046: xx=2;yy+=sh+6;sh=0
    if yy+h>2046: print('SIGMADI',ad);continue
    AB[yy:yy+h,xx:xx+w]=t;YB[ad]=(xx,yy,w,h,m);xx+=w+6;sh=max(sh,h)
# yaban çiçekleri: Florida yol kenarı. Çim kümesinin üstüne saplar ve taç yapraklar (3 kat büyük çizilip küçültülür)
def cicek(ad,w,h,m,ton,adet,ob,sek):
    global xx,yy,sh
    k=3;I=Image.new('RGBA',(w*k,h*k),(0,0,0,0));d_=ImageDraw.Draw(I);r0=np.random.default_rng(len(ad)*31+adet);W_,H_=w*k,h*k
    for _ in range(420):                                                   # yapraklar
        x=r0.normal(.5,.19)*W_;L=H_*r0.uniform(.22,.55);e=x+r0.normal(0,.10)*W_;g=r0.uniform(.75,1.25);d_.line([(x,H_-2),((x+e)/2+r0.normal(0,6),H_-L*.6),(e,H_-L)],fill=(int(50*g),int(92*g),int(34*g),255),width=int(r0.uniform(3,7)))
    F_c=[]
    for _ in range(adet): F_c.append((r0.normal(.5,.20),r0.uniform(.30,.93),r0.uniform(.75,1.2)))
    for fx,fy,fs in sorted(F_c,key=lambda q_:q_[1]*0+q_[2]):
        X=np.clip(fx,.08,.92)*W_;Z=H_*(1-fy*(1-abs(fx-.5)*.5));d_.line([(X+(W_/2-X)*.25,H_-2),(X,Z)],fill=(74,122,46,255),width=4);R=ob*k*fs;t1=ton[r0.integers(len(ton))]
        if sek=='basak':                                                   # acı bakla: başak
            for j in range(15):
                f=j/14;rr=R*(.62-.42*f);yk=Z+R*4.2*(1-f)-R*1.0
                for s_x in(-1,0,1): g=r0.uniform(.8,1.2);cx_=X+s_x*rr*.8;d_.ellipse([cx_-rr*.55,yk-rr*.5,cx_+rr*.55,yk+rr*.45],fill=tuple(int(min(255,c*g*(1+.25*f))) for c in t1)+(255,))
            continue
        ya=r0.uniform(.45,.95);n=8 if sek=='papatya' else 5;a0=r0.random()*6
        for j in range(n):
            a=a0+2*math.pi*j/n;P=[];g=r0.uniform(.86,1.12)*(1-.12*math.sin(a))
            for v,b_ in((.12,0),(.55,.30),(.92,.27),(1.02,.0),(.92,-.27),(.55,-.30)): b2=b_*(1.0 if n==8 else 1.5);P.append((X+R*(v*math.cos(a)-b2*math.sin(a)),Z+R*ya*(v*math.sin(a)+b2*math.cos(a))))
            d_.polygon(P,fill=tuple(int(min(255,c*g)) for c in t1)+(255,))
            if ad=='Gail': P=[(X+R*(v*math.cos(a)-b_*math.sin(a)),Z+R*ya*(v*math.sin(a)+b_*math.cos(a))) for v,b_ in((.94,.20),(1.04,0),(.94,-.20),(.74,-.22),(.74,.22))];d_.polygon(P,fill=(255,206,40,255))
        o_=R*(.30 if n==8 else .16);d_.ellipse([X-o_,Z-o_*ya,X+o_,Z+o_*ya],fill=(120,62,24,255) if ad=='Gail' else (206,132,20,255) if n==8 else (250,232,120,255))
    t=np.asarray(I.resize((w,h),Image.LANCZOS))[:,:,[2,1,0,3]].copy();t[...,:3][t[...,3]<8]=(44,120,62)
    if xx+w>2046: xx=2;yy+=sh+6;sh=0
    AB[yy:yy+h,xx:xx+w]=t;YB[ad]=(xx,yy,w,h,m);xx+=w+6;sh=max(sh,h)
yy+=sh+6;xx=2;sh=0
cicek('Koro',420,230,.62,[(255,204,20),(255,218,52),(250,190,12)],46,10,'papatya');cicek('Gail',420,230,.60,[(222,44,24),(236,70,28),(206,32,34)],42,11,'papatya');cicek('Floks',420,210,.50,[(255,92,160),(238,70,190),(255,170,206),(255,244,250),(214,60,120)],95,7,'bes');cicek('Bakla',420,270,.72,[(92,84,226),(120,96,240),(150,110,236)],26,9,'basak')
# kelebek kanatları (sol yarı gövdede): kral, kükürt sarısı, mavi
def kanat(ad,ana,kenar):
    global xx,sh
    I=Image.new('RGBA',(288,384),(0,0,0,0));d_=ImageDraw.Draw(I);U_=[(4,190),(60,60),(190,14),(272,40),(262,120),(200,184),(110,206),(4,206)];A_=[(4,200),(110,200),(196,226),(214,300),(160,362),(84,344),(24,262)]
    for P,z in((A_,.90),(U_,1.)):
        d_.polygon(P,fill=kenar+(255,));c=np.mean(P,0);d_.polygon([tuple(c+(np.array(p)-c)*.80) for p in P],fill=tuple(int(v*z) for v in ana)+(255,))
        for p in P[1:-1]: d_.line([P[0],tuple(c+(np.array(p)-c)*.9)],fill=kenar+(255,),width=5)
    d_.rectangle([0,168,12,280],fill=(30,24,20,255));t=np.asarray(I.resize((96,128),Image.LANCZOS))[:,:,[2,1,0,3]].copy();t[...,:3][t[...,3]<8]=ana[::-1];AB[yy:yy+128,xx:xx+96]=t;YB[ad]=(xx,yy,96,128,.05);xx+=102
kanat('Kel0',(240,120,20),(34,22,16));kanat('Kel1',(255,226,70),(214,170,30));kanat('Kel2',(70,140,236),(24,40,84))
assert yy+sh<2046,yy+sh
print('orman atlası',yy+sh);cv2.imwrite(K+'T_OY_Bitki.png',AB)
# --- modeller
MT=['OY_Esya'];kod=s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("m='DV_Esya'","m=None").replace("U.append(uv);M.append(m)","U.append(uv);M.append(m or MT[0])");exec(kod);UV4=((0,1),(1,1),(1,0),(0,0))
def yaz_(ad,u1=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(ad);me.from_pydata([tuple(100*float(c) for c in p) for p in V],[],F);ml=sorted(set(M));[me.materials.append(bpy.data.materials.new(x)) for x in ml];me.polygons.foreach_set('material_index',[ml.index(x) for x in M]);l=me.uv_layers.new(name='UV0');l.data.foreach_set('uv',np.float32([c for k in U for (a,b) in k for c in(a,1-b)]))
    if u1 is not None: l=me.uv_layers.new(name='UV1');l.data.foreach_set('uv',np.float32([c for f in F for i in f for c in u1[i]]))
    me.polygons.foreach_set('use_smooth',[u1 is None and False]*len(F));o=bpy.data.objects.new(ad,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=K+ad+'.fbx',use_selection=True,axis_forward='-Y',axis_up='Z',global_scale=.01,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',mesh_smooth_type='FACE',bake_anim=False,path_mode='STRIP');print(ad,'üçgen',sum(len(f)-2 for f in F),ml);V.clear();F.clear();U.clear();M.clear()
L=24.
def zemin(ad,mat,gen,boy,prof,dis):                                       # yol şeridi ve iki yanda orman tabanı; iki ucu 40 cm taşar (viraj derzini örter)
    ys=[p[0] for p in prof]
    for i in range(12):
        x0,x1=L*i/12-(.4 if i==0 else 0),L*(i+1)/12+(.4 if i==11 else 0)
        for (y0,z0),(y1,z1) in zip(prof,prof[1:]): MT[0]=mat;q([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],[(.5-y0/gen,-x0/boy),(.5-y0/gen,-x1/boy),(.5-y1/gen,-x1/boy),(.5-y1/gen,-x0/boy)])
    MT[0]='OY_Taban'
    for s in(1,-1):
        yk=[abs(prof[0][0])-.35,7.5,11.,18.,30.,52.];zk=[prof[0][1]-.02,.0,-.10,-.05,.10,.0]
        for i in range(4):
            x0,x1=6.*i-(.4 if i==0 else 0),6.*(i+1)+(.4 if i==3 else 0)
            for a in range(5): P=[(x0,s*yk[a],zk[a]),(x1,s*yk[a],zk[a]),(x1,s*yk[a+1],zk[a+1]),(x0,s*yk[a+1],zk[a+1])];uv=[(p[0]/3.,p[1]/3.) for p in P];q(P if s>0 else P[::-1],uv if s>0 else uv[::-1])
    yaz_(ad)
zemin('SM_OY_Asfalt','OY_Asfalt',9.,6.,[(-4.5,.02),(-3.2,.07),(0,.12),(3.2,.07),(4.5,.02)],0)
zemin('SM_OY_Toprak','OY_Toprak',6.,4.,[(-3.,.055),(-1.45,.050),(-1.10,.030),(-.80,.022),(-.50,.032),(-.20,.055),(.20,.055),(.50,.032),(.80,.022),(1.10,.030),(1.45,.050),(3.,.055)],0)
U1=[]
GOV=[];GTUM=[];KUM=False;GKAL={'Cam1':.20,'Cam2':.20,'Cam':.20,'Mese':.42,'Palm1':.17,'Palm2':.17,'Palm3':.17}
def dik(ad,x,y,z,b,yaw,n=2,eg=0.):
    if ad in('Cam1','Cam2','Cam') and 8<y<15 and n==2: GOV[-1:]and GOV[-1].append((float(x),float(y)))
    if globals().get('KUM') and ad in GKAL and 5<y<30.5: GTUM[-1].append((float(x),float(y),GKAL[ad]*b)); n=max(n,2)      # ormanın içinde yürünür: arka ağaçlar da çapraz iki yüzlü, gövdesi çarpar (27 Aralık 2026)
    X_,Y_,W1,H1,m=YB[ad];g=m*b*W1/H1;fa=r.random()
    for k in range(n):
        f=yaw+math.pi*k/n;d=(math.cos(f),math.sin(f));b0=len(V);uv=[]
        for u,v in((0,0),(1,0),(1,1),(0,1)): V.append((x+g*(u-.5)*d[0]+eg*v,y+g*(u-.5)*d[1],z-.08+v*m*b));uv.append(((X_+1.5+u*(W1-3))/2048,(Y_+H1-1.5-v*(H1-3))/2048));U1.append((v*m*b/5,fa))
        F.append((b0,b0+1,b0+2,b0+3));U.append(uv);M.append('OY_Bitki')
def kelebek(x,y,z,tur,yon):                                                # iki kanat; UV1.x < 0: kanat ucu payı (malzeme çırpar), UV1.y evre
    X_,Y_,W1,H1,_=YB['Kel%d'%tur];fa=r.random();g,l_=.052,.068;d1=(math.cos(yon),math.sin(yon));n1=(-d1[1],d1[0])
    for s in(1,-1):
        b0=len(V);uv=[]
        for u,v in((0,0),(1,0),(1,1),(0,1)): V.append((x+s*g*u*n1[0]+l_*(v-.5)*d1[0],y+s*g*u*n1[1]+l_*(v-.5)*d1[1],z));uv.append(((X_+1+u*(W1-2))/2048,(Y_+H1-1-v*(H1-2))/2048));U1.append((-1.-u,fa))
        F.append((b0,b0+1,b0+2,b0+3));U.append(uv);M.append('OY_Bitki')
# altı küme, her biri 24 m; +Y yanı içindir, sağ yanda döndürülerek kullanılır. y yolun ortasından ölçülür.
for v_ in range(6):
    r=np.random.default_rng(100+v_)
    GOV.append([]);GTUM.append([]);KUM=True
    for x in np.arange(.6,24,1.25): dik(r.choice(['Ot1','Ot2','Yulaf2','Yulaf1'],p=[.72,.1,.1,.08]),x+r.uniform(-.4,.4),r.uniform(5.0,7.2),0,r.uniform(.45,.9),r.random()*3)
    for x in np.arange(.8,24,2.1): dik(r.choice(['Pal1','Pal2','Sabal1','Sabal2']),x+r.uniform(-.7,.7),r.uniform(7.4,10.5),0,r.uniform(.8,1.25),r.random()*3)
    for x in np.arange(.5,24,2.4): dik(r.choice(['Uzum','Cali1','Cali2','Cali4']),x+r.uniform(-.8,.8),r.uniform(9.5,14),0,r.uniform(1.1,1.7),r.random()*3)
    for k in range(3 if v_%3 else 2): dik(r.choice(['Palm2','Palm3','Palm1'],p=[.4,.4,.2]),r.uniform(1,23),r.uniform(8.2,13),0,r.uniform(.75,1.05),r.random()*3)
    for k in range(4 if v_ in(0,3) else 3): dik(r.choice(['Cam1','Cam2','Cam']),r.uniform(1,23),r.uniform(9.5,17),0,r.uniform(.95,1.25),r.random()*3)
    if v_ in(1,2,4,5): dik('Mese',r.uniform(6,18),r.uniform(9.0,10.5),0,r.uniform(1.05,1.3),r.uniform(-.4,.4)+math.pi/2*0,2)    # dalları yolun üstüne uzanır
    for x in np.arange(1,24,3.1): dik(r.choice(['Mese','Uzum','Cam2','Palm1'],p=[.5,.2,.2,.1]),x+r.uniform(-1,1),r.uniform(17,23),0,r.uniform(1.0,1.6) if True else 1,r.uniform(-.25,.25),1)
    for x in np.arange(2,24,5.): dik(r.choice(['Cam1','Cam','Mese']),x,r.uniform(24,30),0,r.uniform(1.0,1.3),r.uniform(-.2,.2),1)
    for x in np.arange(.5,24,1.05):                                        # yaban çiçeği şeridi: öbek öbek renk
        for y0,b0_ in((5.1,.9),(6.2,1.05)):
            if r.random()<.78: dik(['Koro','Gail','Floks','Bakla'][int((v_*1.7+x/5.2+y0*.6+r.uniform(-.5,.5))%4)],x+r.uniform(-.4,.4),y0+r.uniform(-.55,.6),0,r.uniform(.75,1.15)*b0_,r.random()*3)
    for _ in range(5): kelebek(r.uniform(1,23),r.uniform(3.2,7.),r.uniform(.8,1.9),int(r.integers(3)),r.random()*6.28)
    for k,x in enumerate(np.arange(1.2,24,2.4)): dik(['Uzum','Cali1','Cali2','Cali4'][k%4],x+r.uniform(-.3,.3),r.uniform(31,34),0,r.uniform(3.0,3.8),r.uniform(-.15,.15),1)   # arka çalı duvarı: gövdelerin altından ufuk görünmesin
    yaz_('SM_OY_Kume%d'%v_,U1);U1.clear()
open('/home/claude/aether9/Source/Aether9/Private/Expedition/A9TrailTrees.inl','w',encoding='utf-8').write('// Tools/a9_oy_orman.py yazar: her orman kümesinde yola yakın çam gövdeleri (parça ekseni, m).\nconst TArray<FVector2D> TrailTrees[6] = {\n'+''.join('\t{ '+', '.join('{ %.2f, %.2f }'%t for t in g)+' },\n' for g in GOV)+'};\n// Bütün gövdeler (x, y, yarıçap): ormana girince çarpılır.\nconst TArray<FVector> TrailTrunks[6] = {\n'+''.join('\t{ '+', '.join('{ %.2f, %.2f, %.2f }'%t for t in g)+' },\n' for g in GTUM)+'};\n');GOV.append([]);KUM=False
# --- direk (10,5 m), teller 48 m aralıkla sarkar; kazıklı dikenli tel çit 24 m
MT[0]='OY_Esya';bo((0,0,-.3),(0,0,10.2),.15,'direk',12,.115);ku((0,0,9.35),(.10,2.6,.13),'kol')
for y in(-1.15,-.55,.55,1.15): bo((0,y,9.42),(0,y,9.50),.018,'pas',6);bo((0,y,9.50),(0,y,9.62),.055,'seramik',10,.035)
for s in(1,-1): bo((.06,s*.75,9.30),(.06,0,8.75),.016,'pas',5)
yaz_('SM_OY_Direk')
for y in(-1.15,-.55,.55,1.15): boru([(48*t,y,9.62-1.1*4*t*(1-t)) for t in np.linspace(0,1,17)],.012,'tel',4)
yaz_('SM_OY_Tel')
r=np.random.default_rng(5)
for i in range(8): x=1.5+3*i;bo((x+r.normal(0,.03),r.normal(0,.03),-.2),(x+r.normal(0,.05),r.normal(0,.05),1.25+r.uniform(-.08,.08)),.065,'dikme',8)
for z in(.45,.80,1.12): boru([(x,0,z-.03*math.sin(math.pi*((x-1.5)/3%1))) for x in np.arange(0,24.1,1.5)],.004,'tel',3)
yaz_('SM_OY_Cit')
# --- tek parçalar: kilometre taşı, levhalar, çağrı kutusu, bariyer, menfez, çelik korkuluk
ku((0,0,.42),(.18,.18,1.0),'beton');yaz_('SM_OY_Tas')
for ad,l in(('Gol','l_gol'),('Son','l_yol'),('Us','l_us')): ku((0,0,1.15),(.05,.07,2.3),'levdik');ku((-.045,0,2.15),(.012,.90,.76),'levha',{1:l});yaz_('SM_OY_Levha'+ad)
ku((0,0,.65),(.10,.10,1.3),'kutdik');ku((0,0,1.58),(.36,.42,.56),'kutu');q([(-.24,-.27,1.86),(-.24,.27,1.86),(.24,.27,1.98),(.24,-.27,1.98)][::-1],[bol('cati',*v) for v in UV4]);yaz_('SM_OY_Kutu')
ku((0,-3.9,.62),(.16,.16,1.24),'cubuk');ku((0,.2,1.12),(.10,8.2,.12),'cubuk');ku((0,-4.5,1.12),(.34,.40,.34),'pas');bo((0,-3.8,.35),(0,-1.4,1.08),.045,'cubuk',6);ku((0,4.2,.52),(.18,.18,1.04),'beton');yaz_('SM_OY_Bariyer')

# --- tekerin kaldırdığı toz: dört köşesi aynı noktada, malzeme kameraya çevirip büyütür
MT[0]='OY_Duman';q([(0,-.001,-.001),(0,.001,-.001),(0,.001,.001),(0,-.001,.001)],[(0,1),(1,1),(1,0),(0,0)]);yaz_('SM_OY_Duman')
# --- Ulumay Lagünü: x=0 kıyı çizgisi, +X suya doğru. Kumsal ve sığlık TrailUp ile aynı eğri; su ufka gider
kz=lambda x:-.05*max(0,min(1,(-62-x)/8.))-.9*(lambda t:t*t*(3-2*t))(min(1,max(0,(x+74)/134.)))
MT[0]='OY_Kum';xs=[-80,-74,-60,-45,-30,-18,-9,0,9,20,35,60,100,160];ys=[-420,-200,-110,-60,-30,-14,-5,5,14,30,60,110,200,420]
for a,b in zip(xs,xs[1:]):
    for c,d in zip(ys,ys[1:]): e=lambda x,y:kz(x)+(.12*math.sin(x*.13+y*.07)*math.sin(y*.05) if abs(y)>62 and x<-8 else 0);q([(a,c,e(a,c)),(b,c,e(b,c)),(b,d,e(b,d)),(a,d,e(a,d))],[(p_[0]/4.,p_[1]/4.) for p_ in((a,c),(b,c),(b,d),(a,d))])
yaz_('SM_OY_GolKum')
MT[0]='OY_Su';wz=kz(0);xs=[-3,20,60,160,500,1500,4200];ys=[-4200,-1500,-500,-160,-60,0,60,160,500,1500,4200]
for a,b in zip(xs,xs[1:]):
    for c,d in zip(ys,ys[1:]): q([(a,c,wz),(b,c,wz),(b,d,wz),(a,d,wz)],[(a,c),(b,c),(b,d),(a,d)])
yaz_('SM_OY_GolSu')
r=np.random.default_rng(900)
for s in(1,-1):
    for y in np.arange(8,330,3.4): dik(r.choice(['Mese','Cam1','Cam2','Palm1','Palm2']),-88+r.uniform(-9,9)+.02*y,s*(y+r.uniform(-1,1)),0,r.uniform(.95,1.35),r.random()*3)
    for y in np.arange(6.5,330,2.2): dik(r.choice(['Pal1','Pal2','Uzum','Cali1','Cali2']),-77+r.uniform(-4,4),s*(y+r.uniform(-.8,.8)),0,r.uniform(.9,1.5),r.random()*3)
    for y in np.arange(9,300,1.5): x=r.uniform(-70,-16);dik(r.choice(['Yulaf1','Yulaf2','Ot1','Ot2']),x,s*(y+r.uniform(-.6,.6)+4),kz(x),r.uniform(.7,1.2),r.random()*3)
for y in np.arange(-60,60,.8):                                                # ormanın bittiği çizgi: kumla çim ot öbekleriyle karışır
    if abs(y)>2.2: dik(r.choice(['Ot1','Yulaf1','Pal1','Ot2'],p=[.5,.25,.1,.15]),-71.5+r.uniform(-2.6,2.6),y+r.uniform(-.4,.4),-.02,r.uniform(.6,1.1),r.random()*3)
for x,y in((-34,11),(-41,-13),(-26,24),(-30,-31),(-22,-52),(-37,47),(-20,78),(-28,-88),(-24,120),(-31,-140)): dik(r.choice(['Palm2','Palm3','Sabal1']) if abs(y)<60 else 'Palm1',x,y,kz(x),r.uniform(.8,1.1),r.random()*3,2,r.uniform(.2,.9))
yaz_('SM_OY_GolKiyi',U1);U1.clear()
