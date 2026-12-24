# Aether9 UE5 Asset Pack (sahibin paketi, 24.12.2026): ortak atlas (renk + malzeme türü), ORM + yıpranma döşemesi, yaprak atlası, ekran atlası.
import cairocffi as c,math,numpy as np,cv2
rng=np.random.default_rng(9);N=2048;s=c.ImageSurface(c.FORMAT_ARGB32,N,N);k=c.Context(s);al=np.full((N,N),.5+.6/2,np.float32)
def rgb(h): h=h.lstrip('#');return [int(h[i:i+2],16)/255 for i in(0,2,4)]
def dik(x,y,w,h,r,a=None,K=None):
    K=K or k;K.set_source_rgb(*(rgb(r) if isinstance(r,str) else r));K.rectangle(x,y,w,h);K.fill()
    if a is not None: al[int(y):int(y+h),int(x):int(x+w)]=a
def yazi(t,x,y,b,r='#23272B',o=.5,ar=0,K=None):
    K=K or k;K.select_font_face('Barlow Condensed SemiBold',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_NORMAL);K.set_font_size(b);K.set_source_rgb(*rgb(r));w=sum(K.text_extents(q)[4]+ar for q in t)-ar;x-=w*o
    for q in t: K.move_to(x,y+b*.35);K.show_text(q);x+=K.text_extents(q)[4]+ar
    return w
# alfa: < .5 metal (pürüz .2+a*.8), >= .5 metal değil. Boyalar kırık beyaz/gri: parlak bilim kurgu beyazı değil.
PALET=dict(BOYA=('#B9B8AE',.5+.55/2),GRI=('#7F837F',.5+.56/2),KOYU=('#3A3D40',.5+.52/2),CELIK=('#A7A9A8',.16),FIRCA=('#8B8E8E',.24),ALU=('#B9BCBD',.12),PIRINC=('#A98444',.14),SIYAH=('#1C1C1D',.5+.45/2),LASTIK=('#232425',.5+.85/2),MAVI=('#2C5F9A',.5+.45/2),YESIL=('#2F7A45',.5+.45/2),SARI=('#CFA21C',.5+.5/2),MOR=('#66418A',.5+.45/2),TURKUAZ=('#2C8C8E',.5+.45/2),KIRMIZI=('#A62B22',.5+.45/2),TURUNCU=('#C4661C',.5+.5/2),AHSAP=('#8A6A45',.5+.75/2),PLASTIK=('#C9C8C0',.5+.5/2),KUTU=('#3C5C86',.5+.55/2),TOPRAK=('#4A3524',.5+.95/2),FOLYO=('#C3C5C6',.10),BEZ=('#8F8A7A',.5+.95/2),BAKIR=('#9A5A38',.16),BEYAZ=('#DAD8CF',.5+.5/2))
PX={}
for i,(ad,(r,a)) in enumerate(PALET.items()): x,y=(i%16)*64,(i//16)*64;dik(x,y,64,64,r,a);PX[ad]=((x+32)/N,1-(y+32)/N)
AT={}
def yer(ad,x,y,w,h): AT[ad]=(x,y,w,h);return x,y,w,h
# ölçü saatleri 256 px: beyaz yüz
GOS=[('PRESSURE','bar',10),('WATER','L/min',6),('OXYGEN','%',10),('TEMP','°C',6),('LEVEL','%',4),('CURRENT','A',5)]
for i,(t,b,n) in enumerate(GOS):
    x,y,w,h=yer('GOS%d'%i,1024+(i%4)*256,(i//4)*256,256,256);dik(x,y,w,h,'#E4E1D6',.5+.4/2);cx,cy=x+128,y+128
    for j in range(n*5+1):
        a=math.radians(-225+270*j/(n*5));u=j%5==0;r=118;q=98 if u else 106;k.set_source_rgb(*(rgb('#A62B22') if j>n*4.2 else rgb('#1E2124')));k.set_line_width(5 if u else 2);k.move_to(cx+math.cos(a)*q,cy+math.sin(a)*q);k.line_to(cx+math.cos(a)*r,cy+math.sin(a)*r);k.stroke()
    yazi(t,cx,cy+44,28);yazi(b,cx,cy+72,24);k.arc(cx,cy,7,0,7);k.fill()
# etiketler 512x128: gerçek işlev, uydurma yazı yok
ET=['AETHER9','WORKSHOP 01','AGRO-BAY 02','ECLSS 03','DRINKING WATER','GREY WATER','BRINE','OXYGEN','NITROGEN','CO2 SCRUBBER','OXYGEN GENERATOR','WATER FILTER','ICE EXTRACTOR','NUTRIENTS','SEED VAULT','FROZEN FOOD','FOOD DRYER','VACUUM PACKER','BATTERY TESTER','METAL SHOP','3D PRINTER','SPARE PARTS','CAUTION  HOT','CAUTION  HIGH VOLTAGE','EMERGENCY OXYGEN','LOCK OUT BEFORE SERVICE','HAZ','CONDENSER']
for i,t in enumerate(ET):
    x,y,w,h=yer(t,(i%4)*512,576+(i//4)*100,508,96)
    if t=='HAZ':
        dik(x,y,w,h,'#1D1D1F',.5+.5/2);k.save();k.rectangle(x,y,w,h);k.clip();k.set_source_rgb(*rgb('#CFA21C'))
        for q in range(-2,14): k.move_to(x+q*48,y+h);k.line_to(x+q*48+24,y+h);k.line_to(x+q*48+72,y);k.line_to(x+q*48+48,y);k.fill()
        k.restore();continue
    sr='CAUTION' in t or 'LOCK' in t;b='#CFA21C' if sr else '#A62B22' if 'EMERG' in t else '#B9B8AE';dik(x,y,w,h,b,.5+.55/2);yazi(t,x+w/2,y+h/2,54 if len(t)<15 else 40,'#F0E9DA' if 'EMERG' in t else '#23272B',ar=2)
# çekmece etiketleri, pano deliği, ızgara, düğme yüzü
x,y,w,h=yer('DELIK',0,1300,512,512);dik(x,y,w,h,'#7F837F',.24)
for i in range(16):
    for j in range(16): k.set_source_rgb(.07,.07,.08);k.arc(x+16+i*32,y+16+j*32,5,0,7);k.fill()
x,y,w,h=yer('IZGARA',512,1300,512,512);dik(x,y,w,h,'#6E7272',.24)
for i in range(8):
    for j in range(16): dik(x+8+i*64,y+6+j*32,50,20,'#0D0E0F')
x,y,w,h=yer('KUTULAR',1024,1300,512,512);dik(x,y,w,h,'#2F4C73',.5+.5/2)
for i in range(4):
    for j in range(6): dik(x+6+i*127,y+6+j*84,118,74,'#3E608F');dik(x+30+i*127,y+16+j*84,70,22,'#E4E1D6');yazi('%s%d'%('ABCDEF'[j],i+1),x+65+i*127,y+27+j*84,18);dik(x+38+i*127,y+52+j*84,54,12,'#1C1C1D')
x,y,w,h=yer('DEVRE',1536,1300,256,256);dik(x,y,w,h,'#2C6B45',.5+.4/2)
for q in range(60):
    a,b=rng.integers(8,230,2);r=['#1C1C1D','#C4A24A','#A7A9A8','#8A3A22'][q%4];dik(x+a,y+b,int(rng.integers(6,34)),int(rng.integers(6,20)),r)
x,y,w,h=yer('SIVI',1792,1300,256,512)
for j in range(512): dik(x,y+j,w,1,(.18-.1*j/512,.36-.12*j/512,.42-.1*j/512))
al[y:y+h,x:x+w]=.5+.05
x,y,w,h=yer('KANAT',1536,1556,256,256);dik(x,y,w,h,'#4A4E50',.24)
for j in range(16): dik(x,y+j*16,w,6,'#17181A')
x,y,w,h=yer('YOSUN',0,1816,512,232)
for j in range(232): dik(x,y+j,w,1,(.10+.10*j/232,.34+.16*j/232,.06))
al[y:y+h,x:x+w]=.5+.05
exec(open('Tools/a9_pk_kagit.py').read())
b=np.ndarray((N,N,4),np.uint8,buffer=s.get_data()).copy();b[:,:,:3]=np.clip(b[:,:,:3].astype(np.float32)+cv2.GaussianBlur(rng.normal(0,1,(N,N)).astype(np.float32),(0,0),1.)[:,:,None]*2.4,0,255);b[:,:,3]=np.clip(al*255,0,255)
D='Kaynak_Varliklar/Paket/Doku/'
if __name__=='__main__':
    cv2.imwrite(D+'T_A9_PK_Atlas.png',b);cv2.imwrite('/tmp/pk_atlas.jpg',cv2.resize(b[:,:,:3],(1100,1100),interpolation=cv2.INTER_AREA))
    # yıpranma döşemesi 1024, dikişsiz: R oyuk/kir (AO), G pürüz, B metal (boyası kalkmış yer). ORM dizilimi.
    n=1024;f=lambda sg:(lambda q:(q-q.mean())/q.std())(np.fft.ifft2(np.fft.fft2(rng.normal(0,1,(n,n)))*np.exp(-2*(np.pi*sg)**2*(np.fft.fftfreq(n)[:,None]**2+np.fft.fftfreq(n)[None]**2))).real)
    b1,b2,b3=f(48),f(9),f(2.2);ciz=np.zeros((n,n),np.float32)
    for q in range(260):
        a,e=rng.integers(0,n,2);t=rng.uniform(0,np.pi);L=rng.uniform(10,130);p=[(int(a+i*n),int(e+j*n),int(a+math.cos(t)*L+i*n),int(e+math.sin(t)*L+j*n)) for i in(-1,0,1) for j in(-1,0,1)];[cv2.line(ciz,(u[0],u[1]),(u[2],u[3]),float(rng.uniform(.25,1)),1,cv2.LINE_AA) for u in p]
    chip=np.clip((b2*.8+b3*.45+b1*.7-2.25)*2.2,0,1);R_=np.clip(.90-.10*np.clip(b1+b2*.5,0,3)*.5,0,1);G_=np.clip(.5+.10*b1+.07*b2+.05*b3+.12*ciz,0,1);B_=np.clip(np.maximum(chip,ciz*.55),0,1)
    cv2.imwrite(D+'T_A9_PK_Yipranma_ORM.png',(np.dstack([B_,G_,R_])*255).astype(np.uint8))
    hh=-chip*1.2-ciz*.4+b3*.08;nx=(np.roll(hh,1,1)-np.roll(hh,-1,1));ny=(np.roll(hh,1,0)-np.roll(hh,-1,0));nz=np.ones_like(nx)*2.4;L=np.sqrt(nx*nx+ny*ny+nz*nz);cv2.imwrite(D+'T_A9_PK_Yipranma_N.png',((np.dstack([nz/L,ny/L,nx/L])*.5+.5)*255).astype(np.uint8))
    # yaprak atlası 1024: 4x4 hücre, saydamlıklı
    S2=c.ImageSurface(c.FORMAT_ARGB32,1024,1024);Y=c.Context(S2)
    def yaprak(i,r,sek,damar='#A9BF7A'):
        ox,oy=(i%4)*256,(i//4)*256;Y.save();Y.translate(ox+128,oy+250);P=[]
        for q in range(121): t=q/120;P.append((sek(t),-t*240))
        Y.move_to(0,0);[Y.line_to(w,y) for w,y in P];[Y.line_to(-w,y) for w,y in P[::-1]];Y.close_path();g=c.LinearGradient(0,0,0,-240);a=np.array(rgb(r));g.add_color_stop_rgb(0,*(a*.72));g.add_color_stop_rgb(.6,*a);g.add_color_stop_rgb(1,*np.minimum(a*1.18,1));Y.set_source(g);Y.fill_preserve();Y.clip();Y.set_source_rgba(*rgb(damar),.75);Y.set_line_width(5);Y.move_to(0,4);Y.line_to(0,-236);Y.stroke();Y.set_line_width(2)
        for q in range(2,12): t=q/12;w=sek(min(t+.1,1))*.94;[(Y.move_to(0,-t*240+6),Y.curve_to(z*w*.4,-t*240-8,z*w*.8,-t*240-22,z*w,-t*240-32),Y.stroke()) for z in(-1,1)]
        Y.restore()
    sn=lambda t:math.sin(math.pi*min(max(t,0),1))
    yaprak(0,'#4F7F35',lambda t:78*sn(t**.8)**.8)                                                         # patates
    yaprak(1,'#4C8436',lambda t:70*sn(t**.75)*(.62+.38*abs(math.sin(t*15))))                                # domates: dilimli
    yaprak(2,'#8FBF4A',lambda t:(108+9*math.sin(t*46)+5*math.sin(t*91))*sn(t**.62)**.55)                    # marul
    yaprak(3,'#3D7431',lambda t:84*sn(t**.7)**.7)                                                         # ıspanak
    yaprak(4,'#5E9A44',lambda t:46*sn(t**.7)*(.35+.65*abs(math.sin(t*26))))                                  # havuç: ince dilimli
    yaprak(5,'#5D9440',lambda t:66*sn(t**1.2)**.8*(.8+.2*abs(math.sin(t*12))))                               # turp
    yaprak(6,'#477F38',lambda t:88*sn(t**.8)**.7*(.90+.10*abs(math.sin(t*24))))                              # çilek
    yaprak(7,'#3F7D35',lambda t:60*sn(t**.85)**.9)                                                        # biber
    yaprak(8,'#5B8F3E',lambda t:112*sn(t**.7)**.6*(.86+.14*abs(math.sin(t*8))))                              # salatalık
    yaprak(9,'#57933B',lambda t:64*sn(t**.8)**.8)                                                         # fesleğen
    yaprak(10,'#3E6E30',lambda t:52*sn(t**.95))                                                           # cüce ağaç
    def kare(i,r): Y.set_source_rgb(*rgb(r));Y.rectangle((i%4)*256,(i//4)*256,256,256);Y.fill()
    [kare(i,r) for i,r in((11,'#6C8A4A'),(12,'#B8291E'),(13,'#C9771F'),(14,'#7A5A3C'),(15,'#5E9A3A'))]          # sap, kırmızı meyve, turuncu, kabuk, yeşil meyve
    q=np.ndarray((1024,1024,4),np.uint8,buffer=S2.get_data()).copy().astype(np.float32);a=q[:,:,3:]/255;ren=np.where(a>.02,q[:,:,:3]/np.maximum(a,.02),0);m=(a[:,:,0]>.5).astype(np.uint8)
    _,lb=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.nonzero(m);tab=np.zeros((lb.max()+1,2),int);tab[lb[ys,xs]]=np.c_[ys,xs];ren=ren[tab[lb][:,:,0],tab[lb][:,:,1]]      # saydam yere en yakın yaprak rengi taşınır
    cv2.imwrite(D+'T_A9_PK_Yaprak.png',np.dstack([np.clip(ren,0,255),q[:,:,3]]).astype(np.uint8));cv2.imwrite('/tmp/pk_yaprak.jpg',(ren*a+40*(1-a)).astype(np.uint8))
    # ekran atlası 1024x512: 0 yeşil osiloskop, 1 mavi sayısal, 2 devre şeması, 3 çizelge; alt şerit: durum lambası
    S3=c.ImageSurface(c.FORMAT_ARGB32,1024,512);E=c.Context(S3);dik(0,0,1024,512,'#040605',K=E)
    def cz(p,r,w=2.5): E.set_source_rgb(*rgb(r));E.set_line_width(w);E.move_to(*p[0]);[E.line_to(*q) for q in p[1:]];E.stroke()
    [cz([(10+i*23.5,10),(10+i*23.5,220)],'#0E3A1C',1.2) for i in range(11)];[cz([(10,10+i*26),(245,10+i*26)],'#0E3A1C',1.2) for i in range(9)];cz([(10+i,115-60*math.sin(i*.107)*math.exp(-((i-120)/170)**2)) for i in range(235)],'#4BE07A',3.5)
    dik(256,0,256,230,'#071017',K=E);yazi('FLOW',276,36,26,'#5FB6D8',0,K=E);yazi('PRESSURE',276,86,26,'#5FB6D8',0,K=E);yazi('TEMP',276,136,26,'#5FB6D8',0,K=E);cz([(276,200)]+[(276+i*4,200-18*abs(math.sin(i*.3))) for i in range(54)],'#5FB6D8')
    dik(512,0,256,230,'#06131F',K=E);[cz([(530+i*30,20),(530+i*30,210)],'#123048',1) for i in range(8)];[cz(p,'#8FC7E8',2.5) for p in([(540,60),(600,60),(600,110),(690,110)],[(600,110),(600,170),(740,170)],[(690,90),(690,130),(730,130),(730,90),(690,90)],[(540,150),(570,150),(570,190),(540,190),(540,150)])]
    dik(768,0,256,230,'#0A0F0C',K=E);[dik(790+i*36,205-h,24,h,r,K=E) for i,(h,r) in enumerate(((120,'#4BE07A'),(90,'#4BE07A'),(150,'#4BE07A'),(60,'#E0A53A'),(110,'#4BE07A'),(35,'#D8432F')))];cz([(784,206),(1008,206)],'#7FA58A',2)
    dik(0,256,1024,256,'#FFFFFF',K=E);cv2.imwrite(D+'T_A9_PK_Ekran.png',np.ndarray((512,1024,4),np.uint8,buffer=S3.get_data())[:,:,:3])
