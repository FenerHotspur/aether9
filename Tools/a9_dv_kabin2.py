# Tankerin sürücü yeri (sahibin tanker ve vinç paketi 02-03) -> Paket/Dis/SM_DV_{Kabin2,Direksiyon2,Vites2}.fbx + T_DV_Kabin2.png; ibre minibüsünkidir.  python3 Tools/a9_dv_kabin2.py
# Eksen: a9_dv_tanker.py ile aynı (+X ön, +Y sol, ön dingil x=0). Göstergeler yeniden çizildi: hız, devir, hava, yakıt, ısı; hepsi oyundaki gerçek değeri gösterir. Gerçek kurum levhası silindi.
import bpy,bmesh,math,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
s_=open('/home/claude/aether9/Tools/a9_dv_esya.py',encoding='utf-8').read();exec(s_[s_.index("R='/home"):s_.index("O=2576/1600")])
kb=open('/home/claude/aether9/Tools/a9_dv_kabin.py',encoding='utf-8').read();exec(kb[kb.index("def ac("):kb.index("S=cv2")]);exec(kb[kb.index("def yaz("):kb.index("yaz(r,780")])
S=cv2.imread(G_+'41_tanker_kabin.jpg');Kl=cv2.imread(G_+'40_tanker_koltuk.jpg');A=np.zeros((2048,2048,4),'uint8');A[:]=(196,204,206,255);Y={}
exec(s_[s_.index("def koy("):s_.index("koy('tel_on'")]);gur=lambda h,w,s,g:cv2.GaussianBlur(rg.normal(0,1,(h,w)).astype('f'),(0,0),s)[...,None]*g
r=ac(S,[(1068,700),(2382,712),(2374,942),(1062,908)],1200,220).astype('f')
def sil(x0,y0,x1,y1):                                              # levha ve yazıyı çevresinin boyasıyla ört
    m=np.zeros(r.shape[:2],'f');m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),2.5)[...,None];b=np.median(r[150:200,690:760].reshape(-1,3),0);f=b+gur(220,1200,1.2,6)+gur(220,1200,18,60);r[:]=r*(1-m)+f*m
sil(768,50,968,152);sil(208,82,336,122)
cv2.rectangle(r,(778,60),(950,140),(176,182,182),-1);cv2.rectangle(r,(778,60),(950,140),(96,100,100),2);yaz(r,864,80,'CAPE HALCYON',20,(30,40,60));yaz(r,864,102,'FUEL SERVICE',18,(40,40,42));yaz(r,864,124,'VEHICLE 69-0412',17,(40,40,42));yaz(r,272,102,'JP-4 / RP-1 ONLY',15,(40,40,44));koy('sag',r,0,0)
Q=4;W_=680;im=Image.new('RGB',(W_*Q,220*Q),(206,204,194));d=ImageDraw.Draw(im);d.rounded_rectangle([120*Q,8*Q,668*Q,212*Q],26*Q,outline=(130,128,120),width=3*Q)
GO=dict(yakit=(178,62,42,'FUEL','E','F'),isi=(178,158,42,'TEMP','C','H'),hiz=(308,110,84,'MPH','',''),devir=(490,110,84,'RPM x100','',''),hava=(616,62,42,'AIR PSI','0','150'))
for ad,(x,y,R_,s,a,b) in GO.items():
    C=lambda k,c:d.ellipse([(x-R_*k)*Q,(y-R_*k)*Q,(x+R_*k)*Q,(y+R_*k)*Q],fill=c);C(1.06,(70,70,70));C(1.,(200,202,202));C(.93,(96,98,100));C(.9,(20,21,22));bu=ad in('hiz','devir');n=8 if bu else 4
    for i in range(n*5+1):
        t=math.radians(225-270*i/(n*5)) if bu else math.radians(150-120*i/(n*5));u=i%5==0;k0=.66 if u else .74;d.line([((x+R_*k*math.cos(t))*Q,(y-R_*k*math.sin(t))*Q) for k in(k0,.84)],fill=(226,224,208),width=(2 if u else 1)*Q)
        if bu and u: d.text(((x+R_*.52*math.cos(t))*Q,(y-R_*.52*math.sin(t))*Q),str(i*2 if ad=='hiz' else i),font=F_(15*Q),fill=(230,228,214),anchor='mm')
    d.text((x*Q,(y+R_*(.62 if not bu else .40))*Q),s,font=F_((11 if not bu else 12)*Q),fill=(226,224,208),anchor='mm')
    if a: d.text(((x-R_*.62)*Q,(y+R_*.02)*Q),a,font=F_(11*Q),fill=(226,224,208),anchor='mm');d.text(((x+R_*.60)*Q,(y+R_*.02)*Q),b,font=F_(11*Q),fill=(226,224,208),anchor='mm')
for x,y,s in((60,60,'LIGHTS'),(60,150,'WIPERS'),(616,160,'IGNITION')): d.rectangle([(x-36)*Q,(y-30)*Q,(x+36)*Q,(y-14)*Q],fill=(30,30,30));d.text((x*Q,(y-22)*Q),s,font=F_(13*Q),fill=(214,212,200),anchor='mm');d.ellipse([(x-15)*Q,(y-8)*Q,(x+15)*Q,(y+22)*Q],fill=(168,170,170));d.ellipse([(x-10)*Q,(y-3)*Q,(x+10)*Q,(y+17)*Q],fill=(34,34,35))
t=np.asarray(im.resize((W_,220),Image.LANCZOS))[:,:,::-1].astype('f');t=t+gur(220,W_,1.1,5)+gur(220,W_,20,60)*(t.mean(2,keepdims=True)>120);as_=gur(220,W_,2.2,4.)>2.3;t=np.where(as_&(t.mean(2,keepdims=True)>150),np.float32((60,70,84)),t);koy('sol',t,1204,0)
koy('ped',ac(S,[(1090,590),(1960,590),(2380,690),(1060,690)],1200,120),0,224);koy('kapi',ac(S,[(2410,720),(2570,640),(2570,1440),(2410,1240)],300,420),1204,224);koy('mat',ac(S,[(1660,1130),(2070,1130),(2180,1430),(1650,1430)],400,300),1508,224)
koy('sirt',ac(Kl,[(720,190),(1860,290),(1810,900),(650,690)],640,380),0,348);koy('otur',ac(Kl,[(640,740),(1760,950),(1400,1040),(320,810)],640,240),0,732);koy('tavan',ac(S,[(300,4),(2300,4),(2300,30),(300,26)],600,60),644,648);koy('on',ac(Kl,[(300,850),(1350,1090),(1340,1240),(310,960)],640,130),0,976)
for i,(ad,c) in enumerate(dict(siyah=(26,26,27),krom=(180,182,182),beyaz=(206,206,198),deri=(66,58,54),lastik=(38,37,36),kirmizi=(150,30,24)).items()): koy(ad,np.float32(c[::-1])*(1+gur(90,90,4,.25)),700+i*94,724)
cv2.imwrite(K+'T_DV_Kabin2.png',A)
exec(s_[s_.index("V=[];F=[];U=[];M=[]"):s_.index("rz=lambda")].replace("'DV_Esya'","'DV_Kabin2'"));exec(s_[s_.index("def fbx(ad)"):s_.index("fbx('SM_DV_Sokak')")])
def bit(ad): fbx(ad);V.clear();F.clear();U.clear();M.clear()
UV4=((0,1),(1,1),(1,0),(0,0));yb=.88;xg=lambda z:-.72+.06*(1.56-z);Z0,Z1=1.32,1.56;yo=yb-1.76*680/1880
q([(xg(Z0),yb,Z0),(xg(Z0),yo,Z0),(xg(Z1),yo,Z1),(xg(Z1),yb,Z1)],[bol('sol',*v) for v in UV4]);q([(xg(Z0),yo,Z0),(xg(Z0),-yb,Z0),(xg(Z1),-yb,Z1),(xg(Z1),yo,Z1)],[bol('sag',*v) for v in UV4])
pr=[(-.715,1.555),(-.765,1.57),(-.775,1.60),(-.745,1.63),(-.68,1.645),(-.60,1.65)]
for i,((x0,z0),(x1,z1)) in enumerate(zip(pr,pr[1:])): q([(x0,yb,z0),(x0,-yb,z0),(x1,-yb,z1),(x1,yb,z1)],[bol('ped',0,1-i/5),bol('ped',1,1-i/5),bol('ped',1,1-(i+1)/5),bol('ped',0,1-(i+1)/5)])
q([(xg(Z0),yb,Z0),(-.50,yb,1.16),(-.50,-yb,1.16),(xg(Z0),-yb,Z0)],[bol('siyah',.5,.5)]*4);q([(-.44,.95,.86),(-.44,-.95,.86),(-.44,-.95,1.58),(-.44,.95,1.58)],[bol('siyah',.5,.5)]*4)
for y0,y1 in((.95,0),(0,-.95)): q([(-1.62,y0,.87),(-1.62,y1,.87),(-.44,y1,.87),(-.44,y0,.87)],[bol('mat',*v) for v in UV4])
ku((-.80,0,.93),(.80,.40,.13),'lastik');ku((-.62,0,1.02),(.36,.34,.10),'lastik')
for y,w,h in((.62,.08,.06),(.46,.09,.06),(.28,.055,.17)): ku((-.56,y,1.0),(.03,w,h),'lastik');bo((-.54,y,1.02),(-.47,y,1.2),.008,'krom',5)
bo((-.74,.12,1.33),(-.80,.12,1.27),.012,'krom',6);bo((-.80,.12,1.27),(-.80,.12,1.21),.004,'krom',4);ku((-.80,.12,1.185),(.004,.022,.05),'krom')
for s in(-1,1):
    bo((-.62,s*.94,1.66),(-.90,s*.78,2.12),.036,'beyaz',8);bo((-1.60,s*.95,1.64),(-1.56,s*.78,2.12),.055,'beyaz',6);bo((-.62,s*.95,1.655),(-1.62,s*.95,1.645),.028,'beyaz',6);bo((-.90,s*.78,2.12),(-1.58,s*.77,2.12),.036,'beyaz',6);bo((-.86,s*.87,1.66),(-.98,s*.78,2.10),.010,'siyah',6)
    P=[(-.44,s*.97,.86),(-1.62,s*.97,.86),(-1.62,s*.945,1.65),(-.56,s*.945,1.66)];uv=[bol('kapi',*v) for v in((0,1),(1,1),(1,0),(0,0))];q(P if s<0 else P[::-1],uv if s<0 else uv[::-1])
    bo((-1.15,s*.95,1.38),(-1.15,s*.90,1.38),.022,'krom',10);bo((-1.15,s*.90,1.38),(-1.05,s*.90,1.31),.009,'krom',6);bo((-1.05,s*.90,1.31),(-1.05,s*.85,1.31),.016,'siyah',8);ku((-1.30,s*.91,1.46),(.28,.05,.035),'siyah')
    ku((-.95,s*1.20,1.85),(.05,.16,.34),'krom');boru([(-1.05,s*.80,2.10),(-.95,s*1.20,2.09),(-.95,s*1.20,1.62),(-.75,s*.96,1.58)],.011,'krom',6);ku((-1.0,s*.40,2.10),(.025,.46,.13),'beyaz')
q([(-.90,.78,2.12),(-1.62,.78,2.12),(-1.62,-.78,2.12),(-.90,-.78,2.12)][::-1],[bol('tavan',*v) for v in((0,0),(0,1),(1,1),(1,0))][::-1]);bo((-.90,-.78,2.12),(-.90,.78,2.12),.04,'beyaz',6);bo((-.62,-.94,1.655),(-.62,.94,1.655),.022,'siyah',6);bo((-.62,0,1.655),(-.90,0,2.12),.018,'krom',6);ku((-.98,0,2.02),(.02,.26,.07),'siyah')
[bo((-.61,y,1.675),(-.64,y+.44,1.70),.007,'krom',4) for y in(-.72,.12)]
q([(-1.62,.95,.86),(-1.62,-.95,.86),(-1.60,-.95,1.66),(-1.60,.95,1.66)][::-1],[bol('beyaz',.5,.5)]*4);bo((-1.60,-.5,2.05),(-1.60,.5,2.05),.03,'beyaz',5);[bo((-1.60,s*.52,1.66),(-1.57,s*.5,2.1),.04,'beyaz',5) for s in(-1,1)]
# kaput: camdan görünen beyaz sac
q([(-.62,.90,1.63),(-.62,-.90,1.63),(.74,-.84,1.50),(.74,.84,1.50)],[bol('beyaz',.1,.1),bol('beyaz',.9,.1),bol('beyaz',.9,.9),bol('beyaz',.1,.9)])
for s in(-1,1): bo((.60,s*1.04,1.47),(.70,s*1.04,1.47),.062,'krom',12);q([(-.6,s*.90,1.63),(.74,s*.84,1.50),(.74,s*1.06,1.41),(-.6,s*1.05,1.41)][::-s],[bol('beyaz',.5,.5)]*4)
# boydan boya koltuk
ku((-1.24,0,1.06),(.46,1.60,.24),'deri',yz={1:'on'});ku((-1.23,0,1.21),(.50,1.62,.12),'deri',yz={4:'otur'});e=math.radians(-10);D=np.array([[math.cos(e),0,math.sin(e)],[0,1,0],[-math.sin(e),0,math.cos(e)]]);ku((-1.50,0,1.50),(.11,1.62,.56),'deri',yz={0:'sirt'},D=D)
bo((-.70,.42,1.31),(-.93,.42,1.450),.032,'siyah',10);bo((-.86,.45,1.405),(-.86,.66,1.425),.006,'krom',5);bo((-.86,.62,1.422),(-.86,.70,1.427),.011,'siyah',6);bit('SM_DV_Kabin2')
n=44;TW=.245;C=lambda t,r=TW,x=0.:(x,r*math.cos(t),r*math.sin(t));boru([C(2*math.pi*j/n) for j in range(n+1)],.0135,'siyah',8);bo((.06,0,0),(-.010,0,0),.058,'siyah',20);bo((-.010,0,0),(-.022,0,0),.050,'lastik',20,.040)
for t in(math.pi/2,math.pi*7/6,math.pi*11/6): bo((.0,.04*math.cos(t),.04*math.sin(t)),C(t,TW-.006),.016,'siyah',7,.010)
bit('SM_DV_Direksiyon2')
for i in range(5): ku((0,0,.01+i*.018),(.16-i*.022,.16-i*.022,.016),'lastik')
bo((0,0,.05),(-.06,.02,.44),.009,'krom',8);bo((-.06,.02,.44),(-.066,.022,.50),.030,'siyah',14,.026);bo((-.066,.022,.50),(-.067,.022,.504),.020,'kirmizi',14);bit('SM_DV_Vites2')
print('göstergeler',{k:(round(yb-1.76*v[0]/1880,4),round(Z1-.24*v[1]/220,4),round(v[2]/1880*1.76,4)) for k,v in GO.items()})
