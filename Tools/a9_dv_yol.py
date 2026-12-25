# Üs planı: ara cadde, otopark, yürüyüş yolları, basın alanı, yakıt sahası, hendek, bayrak, barikat -> Paket/Dis/SM_DV_Yollar.fbx + SM_DV_Bayrak.fbx + T_DV_Yollar.png.  python3 Tools/a9_dv_yol.py
# Düzen kaynağı: NASA KSC-66C-5748 (1966, MSO binası): bina caddeye paralel, iki yanı araba dolu, girişe kısa yol çıkar, yol boyunca yağmur hendeği. Tünel ekseni, metre: +x roket, +y sol.
import json,bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")]);A=np.zeros((2048,2048,4),'uint8');A[:]=(150,154,152,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
def catlak(t,n,k):
    h,w=t.shape[:2]
    for _ in range(n):
        x,y,a=rg.uniform(0,w),rg.uniform(0,h),rg.uniform(0,6.3);P=[(x,y)]
        for _ in range(int(rg.integers(8,26))): a+=rg.normal(0,.5);x+=math.cos(a)*14;y+=math.sin(a)*14;P.append((x,y))
        cv2.polylines(t,[np.int32(P)],False,k,int(rg.integers(1,3)),cv2.LINE_AA)
def zemin(h,w,c,a=16,b=120): return np.float32(c[::-1])+gur(h,w,1.,a)+gur(h,w,3.,a*1.6)+gur(h,w,26,b*2)
t=np.ascontiguousarray(zemin(700,700,(112,110,104)));catlak(t,16,(58,60,62));f_=np.load(K+'yol_foto.npz');koy('asf',cv2.resize(f_['A'],(700,700),interpolation=cv2.INTER_AREA).astype('f'),0,0)
t=np.ascontiguousarray(zemin(700,700,(104,102,97)));catlak(t,10,(56,58,60))
for _ in range(16): cv2.ellipse(t,(int(rg.uniform(40,660)),int(rg.uniform(40,660))),(int(rg.uniform(8,26)),int(rg.uniform(6,18))),0,0,360,(62,64,66),-1,cv2.LINE_AA)
koy('park',cv2.GaussianBlur(t,(0,0),.8),704,0);t=np.ascontiguousarray(zemin(400,400,(166,160,148),9,90));cv2.rectangle(t,(0,0),(399,399),(112,116,118),4);catlak(t,2,(110,112,114));_m=json.load(open(K+'T_DV_Mahalle.json'));_x,_y,_w,_h=_m['Y']['kaldirim'];_k=cv2.imread(K+'T_DV_Mahalle.png')[_y:_y+_h,_x:_x+_w];koy('beton',cv2.resize(_k,(400,400),interpolation=cv2.INTER_AREA).astype('f'),1408,0);koy('kum',zemin(400,400,(172,158,126),22,120),0,704);t=zemin(400,400,(158,150,132),46,70);koy('cakil',t,404,704)
t=zemin(400,400,(70,86,40),26,120);koy('hendek',t,808,704);as_=np.clip(.78+gur(120,300,2.,1.1),.15,1.);koy('beyaz',np.float32((206,210,212))*as_+np.float32((98,102,106))*(1-as_),1212,704);koy('sari',np.float32((52,166,206))*as_+np.float32((98,102,106))*(1-as_),1212,828)
def tab(w,h,bg,sat):
    im=Image.new('RGB',(w*3,h*3),bg);d=ImageDraw.Draw(im);d.rectangle([12,12,w*3-13,h*3-13],outline=sat[0][3],width=8)
    for s,y,b,c in sat: d.text((w*1.5,y*3),s,font=F_(b*3),fill=c,anchor='mm')
    return np.asarray(im.resize((w,h),Image.LANCZOS))[:,:,::-1].astype('f')+gur(h,w,1.2,5)
koy('tehlike',tab(420,220,(208,204,190),[('PAD DANGER AREA',52,58,(156,30,24)),('NO VEHICLES OR PERSONNEL',112,34,(40,42,46)),('BEYOND THIS POINT',150,34,(40,42,46)),('CREW VAN ONLY',192,32,(156,30,24))]),0,1108)
koy('yon',tab(420,300,(38,66,52),[('MISSION CONTROL   <',52,46,(224,220,204)),('AIRFIELD   <',118,46,(224,220,204)),('PRESS SITE   >',184,46,(224,220,204)),('RANGE TRACKING   >',250,46,(224,220,204))]),424,1108);koy('cadde',tab(300,90,(38,66,52),[('KINGFISHER AVE',46,44,(224,220,204))]),848,1108);koy('basin',tab(300,160,(208,204,190),[('PRESS SITE',48,56,(34,52,78)),('BADGES MUST BE WORN',112,30,(40,42,46))]),848,1202)
koy('hiz',tab(150,200,(214,210,198),[('SPEED',40,40,(30,30,32)),('LIMIT',80,40,(30,30,32)),('15',146,84,(30,30,32))]),1152,1108);koy('oto',tab(420,120,(208,204,190),[('LAUNCH TEAM PARKING',42,44,(34,52,78)),('DAY SHIFT 0600 - 1800',90,30,(40,42,46))]),0,1412)
b=np.zeros((90,480,3),'f');xx=np.mgrid[:90,:480];m=(((xx[1]+xx[0])//60)%2)[...,None];koy('barikat',np.float32((50,110,206))*m+np.float32((206,212,214))*(1-m)+gur(90,480,1.5,14),424,1412)
im=Image.new('RGB',(960,600),(228,224,210));d=ImageDraw.Draw(im);d.rectangle([0,0,960,150],fill=(34,52,78));d.rectangle([0,450,960,600],fill=(34,52,78));L=lambda p,c:d.polygon([(480+x*1500,300-y*1500) for x,y in p],fill=c)
L([(-.125,.030),(-.060,.048),(-.030,.066),(.004,.064),(.026,.042),(.040,.010),(.070,-.060),(.086,-.098),(.060,-.080),(.030,-.052),(-.004,-.034),(-.030,-.010),(-.050,.026)],(34,52,78));L([(-.010,.030),(.060,.105),(.066,.050),(.050,.000),(.020,-.010)],(196,116,40));koy('bayrak',np.asarray(im.resize((480,300),Image.LANCZOS))[:,:,::-1].astype('f'),1306,1108)
for i,(ad,c) in enumerate(dict(celik=(140,142,140),ahsap=(150,130,100),koyu=(44,44,44),kahve=(116,84,52),kirmizi=(160,34,26),mavi=(58,92,130)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.35)),i*94,1540)
koy('asfB',cv2.resize(f_['B'],(700,400),interpolation=cv2.INTER_AREA).astype('f'),0,1642)
s1=np.rot90(f_['sari'][:640]).astype('f');koy('cizgiS',cv2.resize(s1,(640,40)),704,1642);g1=s1.mean(2,keepdims=True);koy('cizgiB',cv2.resize(np.where(s1[...,2:]-s1[...,:1]>40,g1*np.float32((1.18,1.22,1.24)),s1),(640,40)),704,1684)
s2=cv2.resize(s1,(640,52));koy('boya',np.vstack([s2,s2[::-1,::-1],s2[:,::-1],s2[::-1]]),704,1728)          # geniş sarı boya: dur çizgisi, ok, yazı, bordür
t=zemin(120,240,(70,58,46),20,60);[cv2.rectangle(t,(10+i*19,12),(20+i*19,108),(14,16,18),-1) for i in range(12)];koy('izgara',t,1348,1642)
t=zemin(160,160,(92,72,54),14,60);cv2.circle(t,(80,80),74,(50,60,72),4,cv2.LINE_AA);[cv2.circle(t,(80,80),r_,(44,52,64),2,cv2.LINE_AA) for r_ in(56,38,20)];[cv2.line(t,(80,80),(int(80+72*math.cos(a)),int(80+72*math.sin(a))),(44,52,64),2,cv2.LINE_AA) for a in np.arange(0,6.28,.524)];koy('kapak',t,1592,1642)
koy('cukur',cv2.resize(f_['cukur'],(400,464),interpolation=cv2.INTER_AREA).astype('f'),1560,640)
cv2.imwrite(K+'T_DV_Yollar.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Yollar'"));exec(s_[s_.index("def zem("):s_.index("fbx('SM_DV_Sokak')")].replace('duz(x,y)','duzB(x,y)'))
def duz(x0,x1,y0,y1,ad,z=.02,adim=7.):                                   # doku tekrar etmesin diye kareler çevrilir
    nx,ny=max(1,round((x1-x0)/adim)),max(1,round((y1-y0)/adim))
    for i in range(nx):
        for j in range(ny): a,b,c,d_=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*j/ny,y0+(y1-y0)*(j+1)/ny;k=(i*3+j*5)%4;uv=[(0,1),(1,1),(1,0),(0,0)];q([(a,c,z),(b,c,z),(b,d_,z),(a,d_,z)],[bol(ad,*v) for v in uv[k:]+uv[:k]])
def cizgi(x0,x1,y0,y1,ad='beyaz',z=.034): L=max(x1-x0,y1-y0);n=max(1,round(L/2.4));[q([(x0+(x1-x0)*i/n*(x1-x0>y1-y0),y0+(y1-y0)*i/n*(x1-x0<=y1-y0),z),((x0+(x1-x0)*(i+1)/n) if x1-x0>y1-y0 else x1,y0+(y1-y0)*i/n*(x1-x0<=y1-y0),z),((x0+(x1-x0)*(i+1)/n) if x1-x0>y1-y0 else x1,y1 if x1-x0>y1-y0 else y0+(y1-y0)*(i+1)/n,z),(x0+(x1-x0)*i/n*(x1-x0>y1-y0),y1 if x1-x0>y1-y0 else y0+(y1-y0)*(i+1)/n,z)],[bol(ad,*v) for v in(((0,1),(1,1),(1,0),(0,0)) if x1-x0>y1-y0 else ((0,0),(0,1),(1,1),(1,0)))]) for i in range(n)]
def yol(x0,x1,y0,y1,z=.02,mod=4.6):                                      # tam genişlik fotoğraf şeridi; modüller sırayla ve çevrilerek
    X=x1-x0>y1-y0;L=(x1-x0) if X else (y1-y0);n=max(1,round(L/mod));r_=np.random.default_rng(int(abs(x0*7+y0*13)))
    for i in range(n):
        ad='asfB' if r_.random()<.33 else 'asf';fx=r_.random()<.5
        for j in(0,1):
            for k in(0,1):
                P=[];T=[]
                for a,b in((j,k),(j+1,k),(j+1,k+1),(j,k+1)):
                    l=(i+a/2)*L/n;w=b/2;P.append((x0+l,y0+(y1-y0)*w,z) if X else (x0+(x1-x0)*w,y0+l,z));T.append(bol(ad,1-w if fx else w,1-a/2))
                q(P if X else P[::-1],T if X else T[::-1])
def boy(x0,x1,y0,y1,ad='cizgiS',z=.036,u=(0,1)):                         # boya şeridi; doku boyuna
    X=x1-x0>=y1-y0;L=max(x1-x0,y1-y0);n=max(1,round(L/2.2))
    for i in range(n):
        a,b=i/n,(i+1)/n;t=(i%2)*.5 if n>1 else 0;o=(t,t+.5) if n>1 else u
        P=[(x0+(x1-x0)*a,y0),(x0+(x1-x0)*b,y0),(x0+(x1-x0)*b,y1),(x0+(x1-x0)*a,y1)] if X else [(x1,y0+(y1-y0)*a),(x1,y0+(y1-y0)*b),(x0,y0+(y1-y0)*b),(x0,y0+(y1-y0)*a)];q([(*p,z) for p in P],[bol(ad,*v) for v in((o[0],1),(o[1],1),(o[1],0),(o[0],0))])
def kesik(x0,x1,y0,y1,dolu=3.05,adim=12.2,ad='cizgiS'):                  # ABD ölçüsü: 10 ft çizgi, 30 ft boşluk
    X=x1-x0>y1-y0;t=x0 if X else y0;e=x1 if X else y1
    while t<e: boy(*((t,min(t+dolu,e),y0,y1) if X else (x0,x1,t,min(t+dolu,e))),ad);t+=adim
def sekil(P,x,y,yon,z=.037):                                             # çokgenler: a ileri, b sola; yon derece
    c,s=math.cos(math.radians(yon)),math.sin(math.radians(yon));A_=np.array([p for k in P for p in k]);lo,hi=A_.min(0),A_.max(0)
    for k in P: q([(x+a*c-b*s,y+a*s+b*c,z) for a,b in k],[bol('boya',(a-lo[0])/max(hi[0]-lo[0],.1),(b-lo[1])/max(hi[1]-lo[1],.1)) for a,b in k])
def yazi(m,x,y,yon,boyu=2.4,en=2.3):                                    # yola yazı: sürücüye göre uzatılmış
    bpy.ops.wm.read_factory_settings(use_empty=True);cu=bpy.data.curves.new('t','FONT');cu.body=m;cu.resolution_u=3;cu.align_x='CENTER';o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=np.array([p.co[:2] for p in me.vertices]);lo,hi=v.min(0),v.max(0);v=(v-(lo+hi)/2)/(hi-lo)
    sekil([[(v[i][1]*boyu,-v[i][0]*en) for i in p.vertices] for p in me.polygons],x,y,yon)
def ok(x,y,yon,kol=('d',)):
    P=[[(-1.5,-.07),(.7 if 'd' in kol else .2,-.07),(.7 if 'd' in kol else .2,.07),(-1.5,.07)]]
    if 'd' in kol: P.append([(.7,-.28),(1.5,0),(.7,.28)])
    for s in [k for c_,k in(('l',1),('r',-1)) if c_ in kol]: k_=[[(-.2,.07*s),(.06,.07*s),(.06,.62*s),(-.2,.62*s)],[(-.42,.62*s),(.28,.62*s),(-.07,1.12*s)]];P+=k_ if s>0 else [z[::-1] for z in k_]
    sekil(P,x,y,yon)
def bordur(x,y0,y1,boya=()):                                             # y boyunca bordür taşı; boya: sarı aralıklar
    n=max(1,round((y1-y0)/1.8))
    for i in range(n): a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n;s_y=any(u<=(a+b)/2<=v for u,v in boya);ku((x,(a+b)/2,.05),(.16,b-a-.012,.14),'beton',yz={4:'boya',0:'boya',1:'boya'} if s_y else {})
def kaldirim(x0,x1,y0,y1): n=max(1,round(max(x1-x0,y1-y0)/2));ku(((x0+x1)/2,(y0+y1)/2,.05),(x1-x0,y1-y0,.12),'beton',yz={4:None});duz(x0,x1,y0,y1,'beton',.112,min(2.2,min(x1-x0,y1-y0)))
def levha(ad,x,y,yw,w,h,z=1.7,cift=False,dirk=2):                        # yüzü yerel -x'e bakar
    c,s=math.cos(math.radians(yw)),math.sin(math.radians(yw));P=lambda a,b,z_:(x+a*c-b*s,y+a*s+b*c,z_)
    for o in((-w*.4,w*.4) if dirk==2 else (0,)): bo(P(.03,o,0),P(.03,o,z+h/2),.03,'celik',6)
    q([P(-.01,w/2,z-h/2),P(-.01,-w/2,z-h/2),P(-.01,-w/2,z+h/2),P(-.01,w/2,z+h/2)],[bol(ad,*v) for v in((0,1),(1,1),(1,0),(0,0))]);q([P(.01,-w/2,z-h/2),P(.01,w/2,z-h/2),P(.01,w/2,z+h/2),P(.01,-w/2,z+h/2)],[bol(ad if cift else 'celik',*v) for v in((0,1),(1,1),(1,0),(0,0))])
# --- ana yolun kum omuzları ve Kingfisher Caddesi
for a,b in((30,43),(51.5,145),(153,200)): duz(a,b,3.9,5.1,'kum',.012,6)
for a,b in((30,43),(51.5,96),(102,145),(153,200)): duz(a,b,-3.8,-2.6,'kum',.012,6)
for y0,y1 in((-74,-2.6),(3.9,176)): yol(44,50.5,y0,y1);duz(42.8,44,y0,y1,'kum',.012,6);duz(50.5,51.7,y0,y1,'kum',.012,6);[boy(47.25+o-.055,47.25+o+.055,y0+3 if y0>0 else y0,y1-9 if y0>0 else y1-3) for o in(-.13,.13)]
k=36;q([(47.25+10.5*math.cos(2*math.pi*j/k),184+10.5*math.sin(2*math.pi*j/k),.018) for j in range(k)],[bol('asf',.5+.5*math.cos(2*math.pi*j/k),.5+.5*math.sin(2*math.pi*j/k)) for j in range(k)]);q([(47.25+3.6*math.cos(2*math.pi*j/k),184+3.6*math.sin(2*math.pi*j/k),.03) for j in range(k)],[bol('kum',.5+.5*math.cos(2*math.pi*j/k),.5+.5*math.sin(2*math.pi*j/k)) for j in range(k)])
# --- ana yol: tek sarı çizgi ve yanında kesik çizgi, beyaz kenarlar
yol(31,200,-2.6,3.9)
for a,b in((31,43),(54.6,95),(103,145),(153,200)): boy(a,b,.60,.71);kesik(a+1,b,.42,.53)
for a,b in((31,43.4),(51.2,200)): boy(a,b,3.70,3.80,'cizgiB')
for a,b in((31,43.4),(51.2,95.4),(102.6,145.4),(152.6,200)): boy(a,b,-2.50,-2.40,'cizgiB')
# --- kavşak: dur çizgileri, STOP, yaya geçitleri, oklar, boyalı bordür, ızgara
boy(44.25,47.0,6.6,7.15,'boya');boy(47.5,50.25,-5.85,-5.3,'boya');boy(41.6,42.15,-2.35,.45,'boya');yazi('STOP',45.65,9.7,-90,2.4,2.0);yazi('STOP',48.85,-8.4,90,2.4,2.0);yazi('STOP',39.2,-.95,0,2.4,2.0)
for y0,y1 in((4.35,6.05),(-4.85,-3.15)): [boy(x,x+.36,y0,y1,'boya') for x in np.arange(44.35,50.2,.74)]
[boy(51.9,53.6,y,y+.36,'boya') for y in np.arange(-2.2,3.6,.74)]
ok(45.65,14.2,-90,('d','l','r'));ok(48.85,-12.9,90,('d','l','r'));ok(35.6,-.95,0,('d','l','r'));yazi('15',58.6,-.95,0,2.4,1.3);yazi('SPEED',61.6,-.95,0,1.6,2.1);yazi('15',45.65,36.6,-90,2.4,1.3);yazi('SPEED',45.65,33.6,-90,1.6,2.1)
bordur(43.88,6.4,118,((6.4,16),));bordur(43.88,-46,-5.2,((-16,-5.2),));[bordur(50.62,a,b,((6.4,16),(51.4,53.4),(59.6,61.6))) for a,b in((6.4,53.4),(59.8,70.4),(76.6,121.2))];bordur(50.62,-46,-5.2,((-16,-5.2),))
[kaldirim(41.7,42.8,a,b) for a,b in((8,40),)]
for x,y in((44.32,17.2),(50.18,17.2),(44.32,-17.2),(50.18,-17.2),(44.32,60),(50.18,95)): q([(x-.24,y-.5,.034),(x+.24,y-.5,.034),(x+.24,y+.5,.034),(x-.24,y+.5,.034)],[bol('izgara',*v) for v in((0,1),(0,0),(1,0),(1,1))])
for x,y in((46.,26.),(48.7,78.),(46.,-30.),(70.,-1.2),(88.,2.4)): k=20;q([(x+.38*math.cos(2*math.pi*j/k),y+.38*math.sin(2*math.pi*j/k),.035) for j in range(k)],[bol('kapak',.5+.46*math.cos(2*math.pi*j/k),.5+.46*math.sin(2*math.pi*j/k)) for j in range(k)])
# --- çelik bariyer: sete çıkan yolun sağı, ahşap dikmeli
prof=[(0,.46),(.05,.50),(.05,.56),(0,.61),(.05,.66),(.05,.72),(0,.76)]
for x in np.arange(105,133,2.): ku((x,-4.46,.32),(.15,.2,.95),'ahsap');[q([(x,-4.34+a0,z0),(x+2,-4.34+a0,z0),(x+2,-4.34+a1,z1),(x,-4.34+a1,z1)],[bol('celik',*v) for v in((0,1),(1,1),(1,0),(0,0))]) for (a0,z0),(a1,z1) in zip(prof,prof[1:])]
ku((133,-4.46,.32),(.15,.2,.95),'ahsap')
# --- çukurlar: tankerin ve taşıyıcıların döndüğü yerler; oyunda tekerlek girince sarsar (A9ExpeditionWalk.cpp, Pothole)
CUK=((70.,123.0,20),(88.4,126.0,200),(100.4,-22.,95),(60.,-50.6,-10),(149.,-12.,80),(54.6,125.8,150))
for no,(x,y,a) in enumerate(CUK):
    c_,s_n=math.cos(math.radians(a)),math.sin(math.radians(a));g_=np.random.default_rng(no);k=22;R_=[g_.uniform(.80,.98) for _ in range(k)];P=[]
    for j in range(k): t=2*math.pi*j/k;P.append((R_[j]*math.cos(t),R_[j]*math.sin(t)))
    q([(x+(u*.94)*c_-(v*1.09)*s_n,y+(u*.94)*s_n+(v*1.09)*c_,.031) for u,v in P],[bol('cukur',.5+.5*u,.5-.5*v) for u,v in P])
    for i in range(9): u,v=g_.normal(0,.75),g_.normal(0,.75);r=g_.uniform(.012,.032);ku((x+u,y+v,.03+r*.5),(r*2,r*1.5,r*1.3),'beton',D=np.array([[math.cos(i),-math.sin(i),0],[math.sin(i),math.cos(i),0],[0,0,1]]))
# --- kırılmış bordür köşesi: park girişini kesen kamyonların işi; demiri dışarıda
g_=np.random.default_rng(5)
for i in range(46): u,v=g_.normal(0,.22),g_.normal(0,.55);r=g_.uniform(.012,.06)*(1 if i>5 else 1.8);a=i*1.3;ku((50.62+u,59.2+v,.025+r*.55),(r*2,r*1.6,r*1.4),'beton',D=np.array([[math.cos(a),-math.sin(a)*.9,.3],[math.sin(a),math.cos(a),-.2],[.1,.25,.95]]))
for y,z in((59.75,.07),(59.72,.03)): bo((50.62,y,z),(50.58,y-.38,z+.05),.008,'kahve',6)
# --- apronda park edilmez alanı
for u in((97.4,100.6,128,128.12),(97.4,100.6,132.88,133),(97.4,97.52,128,133),(100.48,100.6,128,133)): boy(*u,'cizgiS',.038)
[sekil([[(0,0),(3.0,1.1),(3.0,1.24),(0,.14)]],97.5,y,0,.038) for y in np.arange(128.2,131.8,.8)]
# --- otopark: dört sıra, iki geçit; gündüz vardiyası
duz(54,96,46,83,'park',.024);[duz(51.6,54,y,y+6,'asf',.022) for y in(53.5,70.5)]
for x in np.arange(54.6,96,3.0): [cizgi(x-.05,x+.05,y0,y1) for y0,y1 in((47.6,53.2),(59.2,64.7),(64.9,70.4),(76.4,82.0))]
cizgi(54.6,95.6,64.72,64.88);[(ku((96.1,64.5,.07),(.2,37,.16),'beton'),ku((75,45.9,.07),(42.4,.2,.16),'beton'))]
kaldirim(54,96,83.2,85.0);kaldirim(79.6,82.4,85.0,86.9);kaldirim(51.7,53.4,8,46);kaldirim(51.7,53.4,83.2,86);levha('oto',53.2,51.6,0,1.8,.52,1.9)
# --- bayrak direği ve ağaç tarhları
FX_,FY=88.5,87.0;ku((FX_,FY,.12),(2.2,2.2,.3),'beton');bo((FX_,FY,.2),(FX_,FY,12.),.07,'celik',10,.04);bo((FX_,FY,12.),(FX_,FY,12.2),.11,'sari',10)
[(ku((x,87.4,.12),(2.4,2.4,.24),'beton',yz={4:'kum'})) for x in(58,64,70)]
# --- yağmur hendeği (yolun solunda) ve menfez ağızları
for a,b in((52.5,144),):
    for (y0,z0),(y1,z1) in zip([(6.2,.0),(6.9,.22),(7.6,.02),(8.6,.02),(9.3,.22),(10.2,.0)],[(6.9,.22),(7.6,.02),(8.6,.02),(9.3,.22),(10.2,.0)]):
        for x in np.arange(a,b,6): x1=min(x+6,b);q([(x,y0,z0),(x1,y0,z0),(x1,y1,z1),(x,y1,z1)],[bol('hendek',*v) for v in((0,1),(1,1),(1,0),(0,0))])
    [ku((x,8.1,.18),(.3,3.4,.42),'beton') for x in(a,b)]
# --- basın alanı
duz(56,90,-32,-8,'cakil',.02);duz(66,72,-8,-3.8,'cakil',.018);[bo((x,y,0),(x,y,.8),.05,'ahsap',6) for x in np.arange(56,91,4.25) for y in(-32,-8) if not(y==-8 and 65<x<73)];levha('basin',65.2,-6.2,0,1.3,.70,1.6)
[boru([(73,-15+k*-8.6,.03),(70,-17-k*5,.03),(66,-26,.03),(60.5,-27.5,.03)],.018,'koyu',4) for k in(0,1)];ku((59.5,-28,.35),(.8,.6,.7),'mavi')
for i,(x,y,a) in enumerate(((70.6,-13.2,.2),(70.2,-11.8,-.3),(71.2,-25.8,.1),(69.6,-27.2,.5))):  # katlanır sandalyeler
    D=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);J=lambda p:np.array((x,y,.02))+D@np.array(p);ku(J((0,0,.44)),(.42,.44,.03),'ahsap',D=D);ku(J((-.22,0,.72)),(.03,.44,.24),'ahsap',D=D);[(bo(J((-.2,s*.2,.84)),J((.2,s*.2,0)),.012,'celik',4),bo(J((.18,s*.2,.44)),J((-.22,s*.2,0)),.012,'celik',4)) for s in(-1,1)]
# --- izleme istasyonu ve trafo yolu, hava alanı yolu, yakıt sahası
yol(50.5,96,-52,-46.5);yol(96,102,-52,-2.6);yol(50.5,122,121.5,127.5);boy(98.95,99.05,-45,-4);boy(52,95,-49.3,-49.2);duz(97,122,127.5,133.5,'beton',.022,4.5);kesik(53,121,124.45,124.55)
k=30;q([(128.3+8.6*math.cos(2*math.pi*j/k),124.5+8.6*math.sin(2*math.pi*j/k),.018) for j in range(k)],[bol('asf',.5+.5*math.cos(2*math.pi*j/k),.5+.5*math.sin(2*math.pi*j/k)) for j in range(k)])
yol(146,152,-20,-2.6);duz(136,164,-46,-20,'beton',.03,5.);[ku((x,-33,.12),(.3,26,.24),'beton') for x in(136,164)];ku((150,-46,.12),(28,.3,.24),'beton')
# --- yön levhaları, hız sınırı, cadde adı, barikat
levha('yon',40.6,-5.4,0,2.1,1.5,2.0);levha('hiz',33.,5.7,0,.6,.8,1.9,dirk=1);levha('cadde',43.2,6.0,90,1.2,.36,2.6,True,1)
for y in(2.9,): ku((137,y,.95),(.06,2.2,.28),'barikat',yz={2:'ahsap',3:'ahsap',4:'ahsap',5:'ahsap'});ku((137,y,.55),(.06,2.2,.2),'barikat',yz={2:'ahsap',3:'ahsap',4:'ahsap',5:'ahsap'});[bo((137+a*.32,y+s*.95,0),(137,y+s*.95,1.1),.028,'ahsap',4) for a in(-1,1) for s in(-1,1)]
levha('tehlike',136.6,-4.6,0,2.0,1.05,1.7)
# --- insan izleri: mola masası, öğle yemeği kutusu, termos, asılı ceket, unutulmuş baret
MX,MY=59.5,28.;ku((MX,MY,.74),(1.8,.75,.05),'ahsap');[(ku((MX,MY+s*.68,.44),(1.8,.28,.04),'ahsap'),[bo((MX+k*.65,MY+s*.72,0),(MX+k*.65,MY+s*.2,.74),.035,'ahsap',4) for k in(-1,1)]) for s in(-1,1)]
ku((MX-.3,MY+.1,.84),(.32,.17,.15),'kirmizi');bo((MX+.15,MY-.1,.765),(MX+.15,MY-.1,1.04),.045,'mavi',12);bo((MX+.15,MY-.1,1.04),(MX+.15,MY-.1,1.10),.036,'celik',12);bo((MX+.35,MY+.05,.765),(MX+.35,MY+.05,.84),.035,'beyaz',10);bo((MX+.7,MY-.66,.46),(MX+.7,MY-.66,.56),.15,'sari',14,.09);bo((MX+.7,MY-.66,.46),(MX+.7,MY-.66,.475),.19,'sari',14)
kaldirim(53.4,63,26.6,29.4);fbx('SM_DV_Yollar')
V.clear();F.clear();U.clear();M.clear();n,m_=14,6                         # bayrak: uv yanında x, dalgalanmayı malzeme yapar
for i in range(n):
    for j in range(m_): P=[(i/n*3.0,0,-j/m_*1.9),((i+1)/n*3.0,0,-j/m_*1.9),((i+1)/n*3.0,0,-(j+1)/m_*1.9),(i/n*3.0,0,-(j+1)/m_*1.9)];q(P,[bol('bayrak',a/n,b/m_) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))],'DV_Bayrak')
fbx('SM_DV_Bayrak')
