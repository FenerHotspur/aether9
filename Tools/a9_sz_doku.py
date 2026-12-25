# Soyuz 11 iniş aracı (alternatif tarih görevi): palet, göstergeler, lambalar -> T_SZ_Atlas.png (RGBA, 2048). Yazılar Rusça ve gerçek adlardır; panel düzeni 1971'in yaklaşık görünüşüdür, birebir kopya değildir.
# Alfa: < .5 metal (pürüz .2+a*.8), >= .5 metal değil (pürüz (a-.5)*2).
import cairocffi as c,math,numpy as np,cv2
N=2048;s=c.ImageSurface(c.FORMAT_ARGB32,N,N);k=c.Context(s);al=np.full((N,N),.81,np.float32)
def rgb(h): h=h.lstrip('#');return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def dik(x,y,w,h,r,a=None):
    k.set_source_rgb(*rgb(r));k.rectangle(x,y,w,h);k.fill()
    if a is not None: al[int(y):int(y+h),int(x):int(x+w)]=a
def yazi(t,x,y,b,r='#E4DFCE',o=.5,ar=0,f='Fira Sans Medium'):
    k.save();k.select_font_face(f);k.set_font_size(b);k.translate(x,y);k.set_source_rgb(*rgb(r));w=sum(k.text_extents(q)[4]+ar for q in t)-ar;q0=-w*o
    for q in t:
        if q in'→←': k.select_font_face('DejaVu Sans')
        k.move_to(q0,b*.35);k.show_text(q);q0+=k.text_extents(q)[4]+ar
    k.restore()
def ciz(p,r='#E4DFCE',w=2): k.set_source_rgb(*rgb(r));k.set_line_width(w);k.move_to(*p[0]);[k.line_to(*q) for q in p[1:]];k.stroke()
dik(0,0,N,N,'#5A6B62',.81)
PALET=dict(PANEL=('#6E7F76',.5+.55/2),PANEL2=('#59675F',.5+.6/2),KREM=('#B9B49C',.5+.6/2),GRI=('#7D807B',.5+.55/2),KOYU=('#2B2E2D',.5+.55/2),ALU=('#B2B5B4',.18),ALUK=('#575B5C',.26),SIYAH=('#191A19',.5+.4/2),LASTIK=('#232424',.5+.85/2),
 KEPLIN=('#8C9180',.5+.95/2),KEPLIN2=('#7A8070',.5+.95/2),KUMAS=('#4F5A52',.5+.95/2),KAYIS=('#C9C3AE',.5+.9/2),SARI=('#C99A25',.5+.45/2),KIRMIZI=('#9E2B22',.5+.45/2),PIRINC=('#A5874A',.2),TURUNCU=('#B4622A',.5+.5/2),BEYAZ=('#D8D5C8',.5+.5/2),DIS=('#0B0B0B',.99),ZEMIN=('#565C55',.5+.85/2),MAVI=('#2F5872',.5+.5/2))
PX={}
for i,(a,(r,p)) in enumerate(PALET.items()): x,y=1536+(i%16)*32,1984+(i//16)*32;dik(x,y,32,32,r,p);PX[a]=((x+16)/N,1-(y+16)/N)
D=384
def yuz(n): x,y=(n%4)*D+D/2,(n//4)*D+D/2;dik(x-D/2,y-D/2,D,D,'#121312',.5+.5/2);return x,y,D/2
def kadran(n,ad,birim,say,ara,bant=(),a0=-135,a1=135):
    x,y,R=yuz(n);m=len(say)-1
    for a,b,r in bant: k.set_source_rgb(*rgb(r));k.set_line_width(12);k.arc(x,y,R*.90,math.radians(a-90),math.radians(b-90));k.stroke()
    for i in range(m*ara+1):
        a=math.radians(a0+(a1-a0)*i/(m*ara)-90);u=i%ara==0;r1=R*(.78 if u else .86);ciz([(x+math.cos(a)*r1,y+math.sin(a)*r1),(x+math.cos(a)*R*.95,y+math.sin(a)*R*.95)],w=5 if u else 2.4)
    for i,t in enumerate(say): a=math.radians(a0+(a1-a0)*i/m-90);yazi(t,x+math.cos(a)*R*.62,y+math.sin(a)*R*.62,40)
    k.select_font_face('Fira Sans Medium');k.set_font_size(30);w=k.text_extents(ad)[4]+len(ad);yazi(ad,x,y-R*.27,30*min(1,R*.78/w),ar=1);yazi(birim,x,y+R*.34,22)
kadran(0,'ДАВЛЕНИЕ СА','мм рт. ст.',['0','200','400','600','800','1000'],4,[(-135,-16,'#9E2B22'),(-16,30,'#C99A25'),(30,110,'#4E8E4A')])      # iniş aracı basıncı
kadran(1,'ДАВЛЕНИЕ БО','мм рт. ст.',['0','200','400','600','800','1000'],4)                                                                     # yörünge bölmesi
kadran(2,'КИСЛОРОД','мм рт. ст.',['0','80','160','240','320'],4,[(-135,-34,'#9E2B22'),(-34,68,'#4E8E4A')])
x,y,R=yuz(3)                                                                       # saat
for i in range(60): a=math.radians(i*6-90);u=i%5==0;ciz([(x+math.cos(a)*R*(.80 if u else .88),y+math.sin(a)*R*(.80 if u else .88)),(x+math.cos(a)*R*.95,y+math.sin(a)*R*.95)],w=6 if u else 2.4)
for i in range(12): a=math.radians(i*30-90);yazi(str(i or 12),x+math.cos(a)*R*.64,y+math.sin(a)*R*.64,44)
yazi('МОСКВА',x,y+R*.30,24,ar=1)
kadran(4,'ТЕМПЕРАТУРА','°C',['0','10','20','30','40'],5,[(0,68,'#4E8E4A')])
kadran(5,'ПЕРЕГРУЗКА','g',['0','2','4','6','8','10'],4)
kadran(6,'ВЫСОТА','км',['0','50','100','150','200'],5)
x,y,R=yuz(7);k.set_source_rgb(*rgb('#1D2A25'));k.arc(x,y,R*.98,0,7);k.fill();[ciz([(x-R*.9*(i%2==0)-R*.3*(i%2),y+R*.2*(i-4)),(x+R*.9*(i%2==0)+R*.3*(i%2),y+R*.2*(i-4))],'#3E5A4E',2) for i in range(9)];ciz([(x,y-R),(x,y+R)],'#3E5A4E',2)       # optik görüş
# yer küresi: enlem boylam çizgileri ve kaba kıyılar (el çizimi, göstermelik)
X,Y,W,H=1536,0,512,256;dik(X,Y,W,H,'#3E6B84',.5+.45/2);k.save();k.rectangle(X,Y,W,H);k.clip()
LAND=[[(-168,66),(-125,70),(-95,72),(-65,60),(-55,50),(-70,43),(-81,27),(-97,20),(-83,9),(-78,8),(-105,20),(-118,33),(-125,48),(-150,60)],[(-80,8),(-60,10),(-35,-6),(-40,-22),(-58,-38),(-68,-54),(-73,-45),(-71,-18),(-81,-5)],[(-10,36),(0,50),(8,58),(5,62),(25,71),(60,70),(100,77),(140,72),(180,68),(160,60),(142,54),(135,44),(122,38),(120,28),(108,18),(104,2),(98,14),(88,22),(78,8),(72,20),(58,25),(44,12),(38,30),(28,37),(15,40)],[(-17,14),(-6,35),(12,36),(32,31),(43,11),(51,11),(40,-5),(35,-22),(20,-35),(12,-15),(9,4),(-8,5)],[(114,-22),(130,-12),(142,-11),(153,-27),(146,-39),(130,-32),(116,-34)]]
for L in LAND: k.set_source_rgb(*rgb('#A79A6B'));[k.line_to(X+(a+180)/360*W,Y+(90-b)/180*H) for a,b in L];k.close_path();k.fill()
[ciz([(X+i*W/12,Y),(X+i*W/12,Y+H)],'#22343E',1) for i in range(13)];[ciz([(X,Y+i*H/6),(X+W,Y+i*H/6)],'#22343E',1) for i in range(7)];k.restore();al[Y:Y+H,X:X+W]=.5+.35/2
# lamba tabloları: 8 göz, 256x96. Yanma oyunda malzemeyle.
LAMBA=['ЛЮК ОТКРЫТ','УТЕЧКА ВОЗДУХА','СПУСК','РАЗДЕЛЕНИЕ','ДВИГАТЕЛЬ','ПАРАШЮТ','СВЯЗЬ','КЛАПАН ЗАКРЫТ'];LP=[]
for i,t in enumerate(LAMBA):
    x,y=1536+(i%2)*256,272+(i//2)*100;dik(x,y,252,96,'#CFC7AC',.5+.5/2);L=t.split(' ');[yazi(q,x+126,y+48+(j-(len(L)-1)/2)*34,31,'#1C1B18',ar=1) for j,q in enumerate(L)];LP.append((x,y,252,96))
# plakalar
def levha(x,y,w,h,L,r='#59675F',t='#E4DFCE',b=30): dik(x,y,w,h,r,.5+.55/2);[yazi(q,x+w/2,y+h*(i+.5)/len(L),b,t,ar=1.5) for i,q in enumerate(L)]
P_={}
for n,(x,y,w,h,L,o) in dict(KLAPAN=(0,784,512,96,['РУЧНОЙ КЛАПАН'],{}),YON=(0,884,512,96,['ЗАКРЫТО   →'],dict(r='#9E2B22')),LUK=(0,984,512,96,['ОТКР.  ←   →  ЗАКР.'],{}),SVYAZ=(516,784,300,96,['СВЯЗЬ'],{}),SVET=(516,884,300,96,['СВЕТ'],{}),VOZD=(516,984,300,96,['ВОЗДУХ'],{}),YANTAR=(820,784,420,96,['ЯНТАРЬ'],dict(r='#2B2E2D')),DISPLAY=(820,884,420,196,['КОНТРОЛЬ','СПУСКА'],{}),RAZ=(1244,784,288,96,['ПИТАНИЕ'],{})).items(): levha(x,y,w,h,L,**o);P_[n]=(x,y,w,h)
# kontrol listesi kâğıdı
CX,CY=1244,884;dik(CX,CY,288,380,'#DAD3BC',.97);yazi('СПУСК',CX+144,CY+26,30,'#26241F',ar=3)
for i,t in enumerate(['1  ЛЮК ЗАКРЫТЬ','2  ОБОРОТОВ: 6,5','3  БО 160 мм — ПРОВЕРКА','4  РАССТЫКОВКА','5  ОРИЕНТАЦИЯ','6  ДВИГАТЕЛЬ','7  РАЗДЕЛЕНИЕ','8  ПАРАШЮТ']): yazi(t,CX+16,CY+70+i*38,21,'#26241F',o=0)
YK=dict(PALET=PX,N=N,D=D,LAMBA=LP,PLAKA=P_,KURE=(X,Y,W,H),LISTE=(CX,CY,288,380))
if __name__=='__main__':
    b=np.ndarray((N,N,4),np.uint8,buffer=s.get_data()).copy();r=np.random.default_rng(11);f=b[:,:,:3].astype(np.float32);f+=cv2.GaussianBlur(r.normal(0,1,(N,N)).astype(np.float32),(0,0),1.3)[:,:,None]*3.5
    b[:,:,:3]=np.clip(f,0,255);b[:,:,3]=np.clip(al*255,0,255);cv2.imwrite('Kaynak_Varliklar/Historic/Soyuz/Doku/T_SZ_Atlas.png',b);cv2.imwrite('/tmp/sz_atlas.jpg',cv2.resize(b[:,:,:3],(1100,1100),interpolation=cv2.INTER_AREA))
